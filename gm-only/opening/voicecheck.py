"""Offline casting check. No microphones, delivery, real player inputs or playback."""
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
from uuid import uuid4
import wave

from rehearse import record

ROOT = Path(__file__).resolve().parents[2]
SPEECH = ROOT / "speech.py"
VOICES = ROOT / ".local" / "voice"


def sample(db, ending):
    choices = [("parts", "bridge", "thunder"), ("lift", "west", "east")]
    choices += [("drop","lower","brace")] if ending == "catch" else [("drop","wait","wait")]*3
    for seq, pair in enumerate(choices, 1):
        turn = (seq, *pair)
        state,status = record(db, turn)
        assert status == "recorded"
    assert state["beat"] == "find" and record(db, turn) == (state,"duplicate")
    # Only publicly visible facts from this synthetic checkpoint enter the speech path.
    return ("The " + ("cloth fell" if state["bank_broken"] else "lift held") + ".",
            "The pots are " + ("safe." if state["pots"] == "safe" else "on the ground."))


def main():
    if not __debug__:
        raise SystemExit("Enable assertions")
    session = uuid4().hex
    requests = []
    for ending, voices in (("catch","ab"), ("miss","cd")):
        with sqlite3.connect(":memory:") as db:
            lines = sample(db,ending)
        db.close()
        for line, voice in zip(lines, voices, strict=True):
            requests.append(dict(id=session+"."+voice, voice=voice, text=line))
    assert len({r["text"] for r in requests}) == 4
    start = time.monotonic()
    proc = subprocess.Popen([sys.executable, "-B", str(SPEECH)], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, text=True)
    try:
        raw, _ = proc.communicate("".join(json.dumps(r)+"\n" for r in requests+requests[:1]),timeout=26)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
        raise
    assert proc.returncode == 0
    reports = [json.loads(row) for row in raw.splitlines()]
    assert reports[-1] == dict(id=requests[0]["id"],status="duplicate")
    frames = []
    for item, response in zip(requests, reports[:-1], strict=True):
        assert item["id"] == response["id"] and item["text"] == response["text"]
        if response["status"] == "subtitle":
            continue
        label=sha256(item["id"].encode()).hexdigest()+".wav"
        assert response["status"] == "ready" and response["file"] == label
        path=VOICES / label
        with wave.open(str(path),"rb") as audio:
            assert (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) == (1,2,24000)
            frames.append(audio.getnframes())
        path.unlink()
    print(f"{len(frames)} generated, {4-len(frames)} subtitle only, 1 duplicate suppressed. "
          f"{sum(frames)/24000:.2f} seconds of speech in {time.monotonic()-start:.2f} seconds including startup.")


if __name__ == "__main__":
    main()
