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
        if request is None:
            pipe.send(True)
            continue
        sid, line = request[:2]
        speed = request[2] if len(request)==3 else 1.0
        # The native lexicon can silently skip words. Fail the whole spoken line instead.
        if not re.fullmatch(r"[A-Za-z]+(?:[,.!?]? [A-Za-z]+)*[.!?]?", line) or any(
                word not in vocabulary for word in re.findall("[a-z]+", line.lower())):
            pipe.send(None)
            continue
        try:
            result = render(model, sid, line, speed)
        except ValueError:
            # Preserve the loaded voice after one invalid line.
            pipe.send(None)
            continue
        rate, pcm, _, _ = result
        pipe.send((rate, pcm))


def reserve(db, cue, sid, text):
    fingerprint = hashlib.sha256(f"{sid}\n{text}".encode()).digest()
    with db:
        if db.execute("INSERT OR IGNORE INTO cues VALUES (?, ?)", (cue, fingerprint)).rowcount:
            return "new"
        old, = db.execute("SELECT fingerprint FROM cues WHERE id = ?", (cue,)).fetchone()
        return "duplicate" if old == fingerprint else "conflict"


class Synth:
    """One serialized CPU worker. A timeout discards the pipe and its late results."""
    process = None

    def close(self):
        if self.process is not None:
            self.pipe.close()
            if self.process.pid:
                self.process.terminate()
                self.process.join(1)
            self.process = None

    def start(self):
        """Optionally load before a scene. No speech or cue reservation."""
        if self.process is None:
            self.pipe, child = mp.Pipe()
            self.process = mp.Process(target=worker, args=(child,), daemon=True)
            try:
                self.process.start()
            finally:
                child.close()

    def prepare(self):
        """Optional loading barrier during setup, before any cue or subtitle."""
        try:
            self.start()
            self.pipe.send(None)
            if self.pipe.poll(15) and self.pipe.recv() is True:
                return True
        except (EOFError, OSError, RuntimeError):
            pass
        self.close()
        return False

    def render(self, sid, text, speed=1.0):
        try:
            self.start()
            self.pipe.send((sid, text, speed))
            if not self.pipe.poll(4):
                raise TimeoutError
            return self.pipe.recv()
        except (EOFError, OSError, RuntimeError):
            self.close()
            return None


def stream_shared(model, state, text, stop, current, emit):
    """Serial trusted shared-only sink. Do not substitute another voice mid-line."""
    if (stop.is_set() or current() is not True or not isinstance(text, str)
            or not 1 <= len(text) <= 160 or not text.isprintable() or not text.strip()
            or model.sample_rate != 24000):
        return "suppressed"
    import numpy as np

    frames = 0
    try:
        for chunk in model.generate_audio_stream(state, text, stop=stop):
            samples = chunk.detach().cpu().numpy().reshape(-1)
            frames += len(samples)
            if not len(samples) or frames > 30 * 24000 or not np.isfinite(samples).all():
                return "invalid"
            pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
            if stop.is_set() or current() is not True:
                return "stale"
            emit(pcm)
        if stop.is_set() or current() is not True:
            return "stale"
        return "complete" if frames else "subtitle"
    finally:
        stop.set()


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    ROOT.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(ROOT / "receipts.sqlite", timeout=0.2)
    db.execute("CREATE TABLE IF NOT EXISTS cues(id TEXT PRIMARY KEY, fingerprint BLOB NOT NULL)")
    synth = Synth()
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
            result = synth.render(sid, text)
            if result:
                rate, pcm = result
                try:
                    name = hashlib.sha256(cue.encode()).hexdigest() + ".wav"
                    with (ROOT / name).open("xb") as file, wave.open(file, "wb") as audio:
                        audio.setparams((1, 2, rate, 0, "NONE", ""))
                        audio.writeframes(pcm)
                    reply.update(status="ready", file=name)
                except (OSError, wave.Error):
                    pass
            print(json.dumps(reply), flush=True)
    finally:
        synth.close()
        db.close()


if __name__ == "__main__":
    main()
