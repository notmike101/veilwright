"""Validate the GM book against its design inventory. No save, network or model."""
from collections import Counter
import json
from pathlib import Path
import re

BOOK = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Use Python with assertions enabled")


def unique(pairs):
    result = dict(pairs)
    assert len(result) == len(pairs), "repeated JSON field"
    return result


data = json.loads((BOOK / "inventory.json").read_text(encoding="utf-8"), object_pairs_hook=unique)
assert data["edition"] == 1 and data["seats"] == 2
pages = {p.name: p.read_text(encoding="utf-8") for p in BOOK.glob("*.md")}
sections = {}
for file, page in pages.items():
    for link in re.findall(r"\]\(([^)]+)\)", page):
        path, _, fragment = link.partition("#")
        target = (BOOK / (path or file)).resolve()
        assert target.is_relative_to(BOOK.parents[1]) and target.is_file(), (file, link)
        if fragment:
            heads = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
            assert fragment in [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in heads], link
    for part in re.split(r"^## (?=[A-Z]\d\d \| )", page, flags=re.M)[1:]:
        header, timing, body = part.split("\n", 2)
        sid = header[:3]
        assert sid not in sections and timing.startswith("`") and timing.endswith("`"), sid
        beats = re.findall(r"^(?:\*\*)?([123])\. ", body, re.M)
        assert beats == ["1", "2", "3"], (sid, beats)
        entries = [e.split() for e in timing[1:-1].split(" / ")]
        sections[sid] = file, unique([(k, int(v)) for k, v in entries]), body

scenes = unique([(s["id"], s) for s in data["scenes"]])
assert set(scenes) == set(sections)
quests = data["quests"]
assert len(quests) == len({q["slot"] for q in quests}) == 9
for n, q in enumerate(quests):
    cut = "ABC"[n // 3] + f"{4 * (1 + n % 3):02}"
    assert q["id"] == f"Q{n+1}" and q["cut"] == cut
    labels = re.findall(r"`" + q["slot"] + r"=([a-z|]+)`", sections[cut][2])
    options = [value for group in labels for value in group.split("|")]
    assert sorted(options) == sorted(set(q["values"])) and len(options) == len(q["values"]), cut
    assert q["unattended"] in options and f'`{q["slot"]}={q["unattended"]}`' in pages["wake.md"], cut
    assert q["affected"] and all(s == "wake" or s in scenes and s > cut for s in q["affected"])

for sid, scene in scenes.items():
    file, minutes, _ = sections[sid]
    assert scene["file"] == file and scene["minutes"] == minutes, sid
    assert minutes.keys() <= {"combat", "field", "puzzle", "rescue", "social", "stealth"}
    assert all(type(v) is int and v > 0 and v % 5 == 0 for v in scene["minutes"].values())
    assert scene["site"] in data["sites"] and scene["role"] in data["roles"] and scene["objective"].strip()
    d = scene["day"]
    assert type(d) is int and 1 <= d <= 3 and sid[0] in ("ABC"[d-1], "XYZ"[d-1])
    if sid[0] in "ABC" and int(sid[1:]) <= 12:
        assert scene["quest"] == f"Q{3*(d-1) + (int(sid[1:])+3)//4}"
    else:
        assert scene["quest"] is None

assert len(data["shortcuts"]) == 3
for day, route in enumerate(data["shortcuts"], 1):
    assert route["day"] == day
    core = {f'{"ABC"[day-1]}{i:02}' for i in range(1, 13)}
    reserve = {s for s in scenes if scenes[s]["day"] == day} - core
    assert len(reserve) == (5, 5, 6)[day - 1]
    omitted, extras = set(route["omit"]), set(route["replace"])
    assert len(omitted) == len(route["omit"]) and omitted <= core
    assert len(extras) == len(route["replace"]) and extras <= reserve
    assert route["skip"].keys() <= core - omitted
    mix = Counter()
    for sid in core:
        mix.update(scenes[sid]["minutes"])
    spare = sum(sum(scenes[s]["minutes"].values()) for s in reserve)
    saved = sum(sum(scenes[s]["minutes"].values()) for s in omitted)
    saved += sum(scenes[s]["minutes"][kind] for s, kind in route["skip"].items())
    added = sum(sum(scenes[s]["minutes"].values()) for s in extras)
    assert mix.total() == 480 and saved == added
    print(f"Day {day} planned {mix.total()}, shortcut {480-saved} + {added}, separate options {spare}")
    print(dict(sorted(mix.items())))
print(f"{len(quests)} quests, {len(scenes)} scenes, {3*len(scenes)} beats. Design checks only.")

# A replacement spends the same scene clock on either course.
windows = data["pressure"]
parts = re.split(r"^### ([ABC]\d\d) ", pages["clasp.md"], flags=re.M)
assert parts[1::2] == sorted(windows) == list(windows)
for sid, body in zip(parts[1::2], parts[2::2]):
    minutes, front, anchor, possible = windows[sid]
    total = sum(scenes[sid]["minutes"].values())
    assert re.search(rf"^\*\*{minutes} of {total}(?: minutes)? · {front}\.\*\*", body, re.M), sid
    assert all(f"**{label}.**" in body for label in ("Fight", "Peace", "After")), sid
for prefix in "ABC":
    assert sum(w[0] for sid, w in windows.items() if sid.startswith(prefix)) == 160
print("15 paired alternatives inside the base clocks. Estimated tactical ceiling 480 minutes across the core.")
