"""Spoiler-free output for local GM continuity, CLI and asset checks."""
from contextlib import closing
from itertools import product
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

from continuity import BEATS, CAST, record

here = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Enable Python assertions")


def reject(db, *args):
    before = record(db)
    try:
        record(db, *args)
    except ValueError:
        assert record(db) == before
    else:
        raise AssertionError("Accepted an invalid event")


def routes():
    count = 0
    for vow, exit, help_site, refuge in product(*(BEATS[k] for k in ("pledge", "outlet", "salvage", "refuge"))):
        route = dict(pledge=vow, outlet=exit, salvage=help_site, refuge=refuge)
        with closing(sqlite3.connect(":memory:")) as db:
            for seq, (key, values) in enumerate(BEATS.items(), 1):
                value = route.get(key, values[count % len(values)])
                state = record(db, seq, key, value, "both")
                assert state["day"] == min(3, 1 + seq // 5)
            hit = {"breach": ["homes"], "split": ["archive", "beds"]}.get(exit, [exit])
            assert state["damaged"] == hit
            assert state["gate_held"] == (state["facts"]["steps"] == "bar")
            if state["gate_held"]:
                assert state["launch"] and state["roll"]
            assert state["mitigated"] == ([help_site] if help_site in hit else [])
            assert (state["vow"] == "broken") == (vow in hit)
            assert (state["evacuation"] == "rescue") == ("homes" in hit and refuge == "refuse")
            assert state["next"] is None and not state["options"]
            reject(db, 16, "absent", "nel", "both")
        count += 1
    return count


def restart():
    with tempfile.TemporaryDirectory() as work:
        fixture = Path(work) / "gm-only"
        fixture.mkdir()
        script = shutil.copy(here / "continuity.py", fixture)

        def run(*args):
            return json.loads(subprocess.check_output([sys.executable, "-B", script, *map(str, args)],
                                                      timeout=8))

        assert run()["seq"] == 0
        for index, npc in enumerate(CAST, 1):
            run("--record", index, "absent", npc, "none")
        dbfile = fixture.parent / ".local/campaign.sqlite"
        with closing(sqlite3.connect(dbfile)) as db:
            reject(db, 5, "absent", CAST[0], "none")
            reject(db, 6, "steps", "both", "p2")
            reject(db, 5, "proof", "lost", "both")
            reject(db, 5, "steps", "invent", "both")
            reject(db, 5, "steps", "both", "outsider")
        for seq, (key, values) in enumerate(BEATS.items(), len(CAST) + 1):
            result = "lend" if key == "custody" else values[-1]
            event = ("--record", seq, key, result, "p1" if key == "steps" else "none")
            state = run(*event)
            if key in ("pledge", "watch", "redress"):
                assert state == run() and not state["available"] and state["guide"] == "marks"
                assert state["witnesses"] == {"p1": [["steps", "neither"]], "p2": []}
                assert run(*event) == {"duplicate": seq}
        with closing(sqlite3.connect(dbfile)) as db:
            reject(db, 5, "steps", "launch", "p1")
        assert run()["crew"] == "wreck" and run()["evacuation"] == "rescue"


def verify_png(path, width=1440, height=1080):
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n" and data[16:24] == width.to_bytes(4, "big") + height.to_bytes(4, "big")
    offset = 8
    while offset < len(data):
        kind = data[offset+4:offset+8]
        assert kind in (b"IHDR", b"sRGB", b"gAMA", b"cHRM", b"IDAT", b"IEND")
        offset += 12 + int.from_bytes(data[offset:offset+4], "big")
    assert kind == b"IEND" and offset == len(data)
    return data


book = (here / "book.md").read_text(encoding="utf-8")
scenes = re.split(r"^### (\d+) · (\w+) · (\d+) minutes$", book, flags=re.M)
assert scenes[2::4] == list(BEATS)
assert list(map(int, scenes[1::4])) == list(range(1, len(BEATS) + 1))
for start in range(3):
    assert sum(map(int, scenes[3::4][start*5:start*5+5])) == 240
for key, section in zip(BEATS, scenes[4::4], strict=True):
    assert set(BEATS[key]) <= set(re.findall(r"`(\w+)`", section)), key
assert verify_png(here / "room-01.png") != verify_png(here / "room-01b.png")
cards = here / "cards"
for name, size in (("thumbnail", 540), ("templateThumbnail", 240)):
    verify_png(cards / (name + ".png"), size, size)
verify_png(cards / "banner.png", 1560, 620)
assert verify_png(cards / "first.png", 1440, 900) != verify_png(cards / "second.png", 1440, 900)
restart()
print(f"Passed seven original images, fresh process continuity, rejected inputs and {routes()} route combinations.")
