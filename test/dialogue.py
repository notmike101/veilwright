"""Exercise the real speech CLI against synthetic cues. Private models stay local."""
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
import wave

SOURCE = Path(__file__).resolve().parents[1] / "speech.py"
ROOT = SOURCE.parent / ".local" / "voice"


def run(requests, source=SOURCE):
    data = "".join(json.dumps(row) + "\n" for row in requests)
    result = subprocess.run([sys.executable, str(source)], input=data, text=True,
                            capture_output=True, check=True, timeout=18)
    replies = [json.loads(s) for s in result.stdout.splitlines()]
    assert len(requests) == len(replies)
    return replies


def check():
    key = uuid.uuid4().hex
    number = random.choice(["Three", "Four", "Five", "Seven"])
    color = random.choice(["blue", "green", "red", "yellow"])
    line = f"{number} {color} blocks. Please check the box."
    a = dict(id=key, voice="a", text=line)
    b = dict(a, id=key + ".b", voice="b")
    c = dict(a, id=key + ".c", voice="c")
    d = dict(a, id=key + ".d", voice="d")
    unknown = dict(b, id=key + ".unknown", text="Please check the zzzzzzz.")
    bad = [dict(a, id="../bad"), dict(a, voice="e"), dict(a, text="a" * 161),
           dict(a, text="a\nb"), []]
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        event = json.dumps(dict(seq=1, day=1, actor="p1", action="inspect"))
        env = {k: v for k, v in os.environ.items() if not k.startswith("VEIL_MODEL")}
        command = ["node", str(SOURCE.with_name("gm.mjs")), "event", event]
        decision, replay = [json.loads(subprocess.check_output(
            command, cwd=folder, env=env, timeout=5)) for _ in range(2)]
        assert decision["cue"] == "inspect" and replay["duplicate"] and "text" not in replay
        gm = dict(a, id=key + ".p1.1", text=decision["text"])
    start = time.perf_counter()
    rows = run([a, b, c, d, gm, a, dict(a, voice="b"), unknown, *bad])
    statuses = [row["status"] for row in rows]
    assert statuses == ["ready"] * 5 + ["duplicate", "conflict", "subtitle"] + ["invalid"] * len(bad), statuses
    assert rows[7] == dict(id=unknown["id"], text=unknown["text"], status="subtitle")
    clips = []
    for request, reply in zip([a, b, c, d, gm], rows[:5], strict=True):
        assert request["text"] == reply["text"]
        name = hashlib.sha256(request["id"].encode()).hexdigest() + ".wav"
        assert reply["file"] == name
        path = ROOT / name
        with wave.open(str(path), "rb") as audio:
            assert (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) == (1, 2, 24000)
            clips.append(audio.readframes(audio.getnframes()))
        path.unlink()
    assert all(clips) and len(set(clips[:4])) == 4
    print(f"Four voices, validation and subtitle fallback passed in {time.perf_counter()-start:.2f}s.")
    assert [r["status"] for r in run([a, b, c, d, unknown])] == ["duplicate"] * 5
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        isolated = shutil.copyfile(SOURCE, Path(folder) / SOURCE.name)
        assert run([a], isolated) == [dict(id=key, text=line, status="subtitle")]
        assert run([a], isolated)[0]["status"] == "duplicate"
        stalled = SOURCE.read_text().replace("def worker(pipe):", "def worker(pipe):\n    time.sleep(12)")
        isolated.write_text(stalled)
        start = time.perf_counter()
        assert run([b], isolated) == [dict(id=b["id"], text=line, status="subtitle")]
        elapsed = time.perf_counter() - start
        assert 4 <= elapsed < 8, elapsed
    print(f"Restart, missing model and replay checks passed. Stalled worker fallback in {elapsed:.2f}s.")


def warm():
    """Separate fixed workload. Do not count model loading against an active cue."""
    sys.path.insert(0, str(SOURCE.parent))
    import speech

    synth = speech.Synth()
    try:
        start = time.perf_counter()
        assert synth.prepare()
        print(f"Worker prepared in {time.perf_counter()-start:.3f}s")
        clips = set()
        for voice in "abcd":
            start = time.perf_counter()
            result = synth.render(speech.VOICES[voice], "Three blue blocks. Please check the box.")
            print(f"{voice} {time.perf_counter()-start:.3f}s")
            assert result and result[0] == 24000 and result[1]
            clips.add(hashlib.sha256(result[1]).digest())
        assert len(clips) == 4
        assert synth.render(3, "Unknown zzzzzzz.") is None
    finally:
        synth.close()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    if sys.argv[1:] == ["--warm"]:
        warm()
    else:
        check()
