"""Private day-two table read. Synthesizes from synthetic history, never plays audio."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import uuid
import wave

from continuity import describe


def instructions(state):
    """Direct the actors from visible equipment and the public pledge alone."""
    if state["next"] != "return":
        return []
    place = {"homes": "houses", "archive": "books", "beds": "oysters",
             "none": "people"}[state["facts"]["pledge"]]
    lift = "boat" if state["launch"] else "crane"
    order = "Bring the book." if state["roll"] else "Count the doors."
    lines = []
    if state["guide"] == "nel":
        lines.append(("a", f"Take the {lift}. Keep the rope tight."))
    if "fen" in state["available"]:
        lines.append(("b", f"Start with the {place}. {order}"))
    return lines


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    work = root / ".local/voice"
    run = uuid.uuid4().hex
    requests = []
    for outcome, pledge in (("both", "homes"), ("neither", "archive")):
        history = [("steps", outcome, "both"), ("soundings", "skip", "none"),
                   ("custody", "lend", "both"), ("proof", "lost", "none"),
                   ("pledge", pledge, "both")]
        lines = instructions(describe(history))
        assert not instructions(describe(history[:-1]))
        assert not instructions(describe(history + [("absent", k, "none") for k in ("nel", "fen")]))
        assert [voice for voice, text in lines] == ["a", "b"]
        for voice, text in lines:
            requests.append(dict(id=f"read.{run}.{len(requests)}", voice=voice, text=text))
    assert len(set(row["text"] for row in requests)) == 4
    start = time.perf_counter()
    output = subprocess.run([sys.executable, root / "speech.py"],
                            input="".join(json.dumps(r) + "\n" for r in requests * 2),
                            text=True, capture_output=True, check=True, timeout=24)
    elapsed = time.perf_counter() - start
    rows = [json.loads(line) for line in output.stdout.splitlines()]
    assert len(rows) == 8 and all(row["status"] == "duplicate" for row in rows[4:])
    fingerprints = set()
    seconds = 0
    for cue, row in zip(requests, rows[:4], strict=True):
        name = hashlib.sha256(cue["id"].encode()).hexdigest() + ".wav"
        assert row == dict(status="ready", id=cue["id"], text=cue["text"], file=name)
        path = work / name
        with wave.open(str(path), "rb") as audio:
            assert (audio.getnchannels(), audio.getframerate(), audio.getsampwidth()) == (1, 24000, 2)
            seconds += audio.getnframes() / 24000
            fingerprints.add(hashlib.sha256(audio.readframes(audio.getnframes())).digest())
        path.unlink()
    assert len(fingerprints) == 4
    print(f"Four distinct clips ({seconds:.2f}s) in {elapsed:.2f}s. Two voices, two branches, no replay.")
