"""Local CPU synthesis for short approved subtitles. No audio device or network."""
import hashlib
import json
import multiprocessing as mp
from pathlib import Path
import re
import sqlite3
import sys
import time
import wave

ROOT = Path(__file__).resolve().parent / ".local" / "voice"
VOICES = {"a": 3, "b": 13, "c": 6, "d": 17}
MODELS = {
    "kitten": ("kitten-nano-en-v0_8-int8", "model.int8.onnx", (0, 1)),
    "kokoro": ("kokoro-multi-lang-v1_0", "model.onnx", (VOICES["a"], VOICES["b"])),
}


def load_model(engine):
    import sherpa_onnx as s

    folder, filename, _ = MODELS[engine]
    root = ROOT / folder
    args = dict(model=str(root / filename), voices=str(root / "voices.bin"),
                tokens=str(root / "tokens.txt"),
                lexicon=str(ROOT / MODELS["kokoro"][0] / "lexicon-us-en.txt"))
    if engine == "kitten":
        config = s.OfflineTtsKittenModelConfig(**args)
    else:
        config = s.OfflineTtsKokoroModelConfig(**args, lang="en-us")
    model = s.OfflineTtsModelConfig(**{engine: config}, num_threads=2, provider="cpu")
    return s.OfflineTts(s.OfflineTtsConfig(model=model, max_num_sentences=1))


def render(model, sid, line, speed=1.0):
    import numpy as np

    start = time.perf_counter()
    first = None

    def receive(samples, progress):
        nonlocal first
        if first is None and len(samples):
            first = time.perf_counter() - start
        return 1

    audio = model.generate(line, sid=sid, speed=speed, callback=receive)
    elapsed = time.perf_counter() - start
    samples = np.asarray(audio.samples)
    if (not 0 < len(samples) <= audio.sample_rate * 30 or not np.isfinite(samples).all()
            or np.max(np.abs(samples)) < 0.01):
        raise ValueError("Invalid audio")
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
    return audio.sample_rate, pcm, first, elapsed


def worker(pipe):
    root = ROOT / MODELS["kokoro"][0]
    with (root / "tokens.txt").open(encoding="utf8") as tokens:
        known = {line.rsplit(" ", 1)[0] for line in tokens}
    vocabulary = set()
    with (root / "lexicon-us-en.txt").open(encoding="utf8") as lexicon:
        for row in lexicon:
            parts = row.split()
            if len(parts) > 1 and known.issuperset(parts[1:]):
                vocabulary.add(parts[0])
    model = load_model("kokoro")
    while True:
        request = pipe.recv()
        sid, line = request[:2]
        speed = request[2] if len(request)==3 else 1.0
        # The native lexicon can silently skip words. Fail the whole spoken line instead.
        if not re.fullmatch(r"[A-Za-z]+(?:[,.!?]? [A-Za-z]+)*[.!?]?", line) or any(
                word not in vocabulary for word in re.findall("[a-z]+", line.lower())):
            pipe.send(None)
            continue
        rate, pcm, _, _ = render(model, sid, line, speed)
        pipe.send((rate, pcm))


def reserve(db, cue, sid, text):
    fingerprint = hashlib.sha256(f"{sid}\n{text}".encode()).digest()
    with db:
        if db.execute("INSERT OR IGNORE INTO cues VALUES (?, ?)", (cue, fingerprint)).rowcount:
            return "new"
        old, = db.execute("SELECT fingerprint FROM cues WHERE id = ?", (cue,)).fetchone()
        return "duplicate" if old == fingerprint else "conflict"


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    ROOT.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(ROOT / "receipts.sqlite", timeout=0.2)
    db.execute("CREATE TABLE IF NOT EXISTS cues(id TEXT PRIMARY KEY, fingerprint BLOB NOT NULL)")
    process = None
    try:
        for raw in sys.stdin:
            try:
                request = json.loads(raw)
                cue, voice, text = request["id"], request["voice"], request["text"]
                if (set(request) != {"id", "voice", "text"} or not isinstance(cue, str)
                        or not re.fullmatch("[a-z0-9.-]{1,80}", cue)
                        or voice not in VOICES or not isinstance(text, str)
                        or not 1 <= len(text) <= 160 or not text.isprintable() or not text.strip()):
                    raise ValueError
                sid = VOICES[voice]
                status = reserve(db, cue, sid, text)
            except (ValueError, KeyError, TypeError, RecursionError):
                print('{"status":"invalid"}', flush=True)
                continue
            if status != "new":
                print(json.dumps(dict(id=cue, status=status)), flush=True)
                continue
            reply = dict(id=cue, status="subtitle", text=text)
            try:
                if process is None:
                    pipe, child = mp.Pipe()
                    process = mp.Process(target=worker, args=(child,), daemon=True)
                    process.start()
                    child.close()
                pipe.send((sid, text))
                if not pipe.poll(4):
                    raise TimeoutError
                result = pipe.recv()
                if result:
                    rate, pcm = result
                    name = hashlib.sha256(cue.encode()).hexdigest() + ".wav"
                    with (ROOT / name).open("xb") as file, wave.open(file, "wb") as audio:
                        audio.setparams((1, 2, rate, 0, "NONE", ""))
                        audio.writeframes(pcm)
                    reply.update(status="ready", file=name)
            except (EOFError, OSError, RuntimeError, wave.Error):
                if process is not None and process.pid:
                    process.terminate()
                    process.join(1)
                process = None
            print(json.dumps(reply), flush=True)
    finally:
        if process is not None:
            process.terminate()
            process.join(1)
        db.close()


if __name__ == "__main__":
    main()
