"""One local, non-authoritative decision for the disposable GM add-on."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import secrets
import stat
import subprocess
import time
import wave

ROOT = Path(__file__).resolve().parent / ".local" / "bridge"
BOX = ROOT / "mailbox"
MODEL = ROOT / "model"
HASHES = {
    "model_int8.onnx": "cb7375a212a6583cbd96eaa739142f3a1a0d17cbd51043c60f081ea5ce6d21e3",
    "tokenizer.json": "9ca9acddb6525a194ec8ac7a87f24fbba7232a9a15ffa1af0c1224fcd888e47c",
}


class Narrator:
    def __init__(self):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        for name, expected in HASHES.items():
            with (MODEL / name).open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                    raise ValueError("Unexpected local model file")
        self.tokenizer = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(MODEL / "model_int8.onnx"),
                                            sess_options=options, providers=["CPUExecutionProvider"])

    def generate(self, prompt, prefix="", limit=1):
        import numpy as np

        text = ("<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n"
                f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n{prefix}")
        ids = self.tokenizer.encode(text, add_special_tokens=False).ids
        cache = {i.name: np.empty((1, 5, 0, 64), np.float32) for i in self.session.get_inputs()[3:]}
        start = 0
        for _ in range(limit):
            end = start + len(ids)
            logits, *values = self.session.run(None, {
                "input_ids": np.array([ids], np.int64),
                "attention_mask": np.ones((1, end), np.int64),
                "position_ids": np.arange(start, end, dtype=np.int64)[None, :],
                **cache,
            })
            yield logits[0, -1]
            token = int(logits[0, -1].argmax())
            if token == 2:
                break
            ids = [token]
            cache = dict(zip(cache, values, strict=True))
            start = end

    def choose(self, breakable):
        word = "breakable" if breakable else "sturdy"
        prompt = ("You are narrating a tabletop game. A player opens a "
                  f"{word} chest. How should the player lift the lid?")
        scores = next(self.generate(prompt, "Lift it"))
        soft, firm = (float(scores[self.tokenizer.encode(w).ids[0]]) for w in (" softly", " firmly"))
        if not math.isfinite(soft) or not math.isfinite(firm):
            raise ValueError("Invalid scores")
        return "A" if soft > firm else "B"


def publish(name, value):
    temp = BOX / (name + ".tmp")
    with temp.open("xb") as stream:
        stream.write(value.encode("ascii"))
    temp.replace(BOX / name)


def wait_for(name, expected, seconds):
    path = BOX / name
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            if path.is_symlink() or path.is_junction():
                raise ValueError("Unexpected link")
            with path.open("rb") as stream:
                data = stream.read(129)
            for record in expected:
                if data == record.encode("ascii"):
                    return record
        except (FileNotFoundError, PermissionError):
            pass
        time.sleep(0.025)
    raise TimeoutError(f"No matching {name}")


def speak(generation, cue):
    """Play a quiet diagnostic on this Windows desktop only after a client receipt."""
    import winsound
    from array import array

    voice = ROOT.parent / "voice"
    if voice.is_junction() or voice.is_symlink():
        raise ValueError("Expected a physical voice directory")
    key = "client." + generation
    line = {"A": "Lift it softly.", "B": "Lift it firmly."}[cue]
    command = [voice / "venv/Scripts/python.exe", "-B", ROOT.parent.parent / "speech.py"]
    result = subprocess.run(command, input=json.dumps(dict(id=key, voice="a", text=line)) + "\n",
                            text=True, capture_output=True, check=True, timeout=10)
    name = hashlib.sha256(key.encode()).hexdigest() + ".wav"
    if json.loads(result.stdout) != dict(id=key, status="ready", text=line, file=name):
        return False
    path = voice / name
    if path.is_symlink() or path.stat().st_size > 480044:
        raise ValueError("Unexpected audio file")
    with wave.open(str(path)) as audio:
        if audio.getparams()[:3] != (1, 2, 24000) or not 0 < audio.getnframes() <= 240000:
            raise ValueError("Unexpected audio format")
        samples = array("h", audio.readframes(audio.getnframes()))
        if len(samples) != audio.getnframes():
            raise ValueError("Truncated audio")
    from io import BytesIO
    output = BytesIO()
    with wave.open(output, "wb") as quiet:
        quiet.setparams((1, 2, 24000, 0, "NONE", ""))
        quiet.writeframes(array("h", (int(x / 10) for x in samples)).tobytes())
    winsound.PlaySound(output.getvalue(), winsound.SND_MEMORY | winsound.SND_NODEFAULT)
    return True


def serve(model, play=False):
    generation = secrets.token_hex(16)
    prefix = f"VW1 lab {generation} 1 owner VW-E002 "
    publish("arm.txt", generation)
    print("armed", flush=True)
    request = wait_for("request.txt", (prefix + "0", prefix + "1"), 180)
    start = time.monotonic()
    cue = model.choose(request.endswith("1")) if model else "A"
    reply = request + " " + cue
    publish("reply.txt", reply)
    print(f"VW-E002 cue={cue} decision_ms={(time.monotonic() - start) * 1000:.1f}", flush=True)
    wait_for("dispatch.txt", [reply], 4)
    print("Host dispatched. Check the player display separately.")
    if play:
        try:
            wait_for("client.txt", [reply], 4)
            print("Matching client receipt", flush=True)
            if speak(generation, cue):
                print("Local playback returned")
                return
        except (TimeoutError, OSError, ValueError, RuntimeError, subprocess.SubprocessError, wave.Error):
            pass
        print("Subtitle only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mock", action="store_true", help="Use fixed cue A without model files")
    parser.add_argument("--speak", action="store_true", help="One quiet local Windows cue on verified receipt")
    args = parser.parse_args()
    for directory in (ROOT.parent, ROOT, BOX):
        if directory.is_symlink() or directory.is_junction():
            raise SystemExit("Expected a physical project directory")
        directory.mkdir(exist_ok=True)
    lock = BOX / "busy"
    try:
        lock.mkdir()
    except FileExistsError:
        raise SystemExit("Mailbox busy. Check for a running worker before recovering.")
    try:
        start_time = time.monotonic()
        narrator = None if args.mock else Narrator()
        print(f"{'mock' if args.mock else 'CPU'} ready_ms={(time.monotonic()-start_time)*1000:.1f}")
        serve(narrator, args.speak)
    finally:
        publish("arm.txt", "-")
        # Windows can mark a directory read-only while the game accesses its parent.
        attrs = getattr(lock.lstat(), "st_file_attributes", 0)
        if attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise RuntimeError("Unexpected lock link")
        if attrs & stat.FILE_ATTRIBUTE_READONLY:
            lock.chmod(stat.S_IWRITE)
        lock.rmdir()
