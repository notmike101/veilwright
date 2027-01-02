"""GM only. Audit source coverage and optional detached receipts without invoking native tools."""
import argparse
from hashlib import file_digest
import json
import os
from pathlib import Path
import re

import day_three
import visits
from convert import physical, verified_tool
from goals import HERE, RULES, source
from invitations import STOPS

CONTROLS = {"A01": ("apron", "bank"), "A02": ("shelf", "drum", "fork"),
            "A03": ("stage", "catch", "model"), "A04": ("wardrobe", "shoe", "send")}


def _inventory():
    return json.loads((HERE.parent / "design/inventory.json").read_text(encoding="utf8"))


def coverage():
    """Scope of the retained opening build only, independent of newer source."""
    return _opening(_inventory())


def _opening(book):
    layout = json.loads((HERE / "block.json").read_text(encoding="utf8"))
    core = {row["id"] for row in book["scenes"] if row["quest"]}
    optional = {row["id"] for row in book["scenes"] if not row["quest"]}
    if optional != STOPS.keys() or len(core | optional) != len(book["scenes"]):
        raise ValueError("Reconcile invitation IDs and inventory")
    mapped = {row["id"] for row in book["scenes"] if row["quest"] == "Q1"}
    if mapped != CONTROLS.keys() or mapped != {row["id"] for row in layout["scenes"]}:
        raise ValueError("Check opening cut against the inventory and level")
    controls = [marker for group in CONTROLS.values() for marker in group]
    if len(set(controls)) != len(controls) or set(controls) != {r.marker for r in RULES}:
        raise ValueError("Check control ownership")
    for row in layout["scenes"]:
        # The courier handle is deliberately offset from the wardrobe.
        if set(CONTROLS[row["id"]]) - {"send"} - set(row["markers"]):
            raise ValueError("Control assigned to the wrong scene")
    return dict(core=len(core), optional=len(optional), mapped=len(mapped), controls=len(controls),
                uses=len(RULES), missing_core=sorted(core - mapped), missing_optional=sorted(optional))


def campaign_coverage(builder=visits.build):
    """Count one continuous course. Historical builds overlap it."""
    book = _inventory()
    opening = _opening(book)
    plan, text = builder()
    names = [scene["scene"] for scene in plan["scenes"]]
    course = [row["id"] for row in book["scenes"] if row["quest"]]
    core = set(course)
    successors = dict(zip(course, course[1:] + [None]))
    optional = set(opening["missing_optional"])
    owners = [(row["scene"], key) for row in plan["scenes"] for key in row["controls"]]
    if (len({key for _, key in owners}) != len(owners)
            or len(set(names)) != len(names) or set(names) - core - optional
            or any(not s["controls"] for s in plan["scenes"])
            or sorted(owners) != sorted((p["scene"], p["key"]) for p in plan["placements"])):
        raise ValueError("Invalid coverage or control ownership")
    # A historical cut can end locally or point at its still-unmapped continuation.
    last = next((code for code in reversed(course) if code in names), None)
    for scene in plan["scenes"]:
        code = scene["scene"]
        if code in core:
            allowed = (successors[code], None) if code == last else (successors[code],)
            if "next" not in scene or scene["next"] not in allowed:
                raise ValueError("Invalid core successor")
        else:
            anchor = visits.WINDOWS[STOPS[code][0]][0]
            required = {"enter", "pass", "return"} | set(visits.LABELS[code][1])
            if (scene.get("anchor") != anchor or scene.get("next") != anchor or anchor not in names
                    or set(scene["controls"]) != {code.lower() + "_" + a for a in required}):
                raise ValueError("Missing visit, action or return")
    bindings = re.findall(r'DB_VW_Open_Key\("([a-f0-9-]+)", "(\w+)"\);', text)
    placements = [(row["id"], row["key"]) for row in plan["placements"]]
    events = re.findall(r'DB_VW_Open_Key\(_ID, "(\w+)"\)', text)
    if (names[:len(CONTROLS)] != list(CONTROLS) or sorted(bindings) != sorted(placements)
            or len(set(uid for uid, _ in bindings)) != len(placements)
            or set(events) != {key for _, key in placements} or len(events) != plan["uses"]):
        raise ValueError("Missing generated action, registration or instance")
    return dict(opening, mapped=len(names), controls=len(placements), uses=len(events),
                missing_core=sorted(core - set(names)), missing_optional=sorted(optional - set(names)),
                mapped_core=len(core.intersection(names)), mapped_optional=len(optional.intersection(names)),
                opening_archive_scope=opening["mapped"], evidence="source only")


def digest(path):
    with physical(path).open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def snapshots(root):
    verified_tool(root)
    rows = []
    for name in ("guard-start", "clear", "pair", "storm", "native-resave"):
        folder = physical(root / name)
        cache = physical(folder / "LevelCache")
        files = {p.name: digest(p) for p in cache.glob("*.lsf")}
        if len(files) != 2 or not any(n.startswith("GM_") for n in files):
            raise ValueError("Missing historical cache pair")
        rows.append((digest(folder / "GMScenes.lsf"), files))
    before, clear, pair, storm, saved = rows
    if (clear != pair or before[0] != clear[0] or before[1] == clear[1]
            or storm[1] != clear[1] or len({clear[0], storm[0], saved[0]}) != 3
            or any(row[1].keys() != clear[1].keys() for row in rows)):
        raise ValueError("Historical fixture relationships changed")
    return "verified converter bytes and snapshot relationships only"


def check_readback(folder):
    expected = {}
    for line in physical(folder / "SHA256SUMS").read_text(encoding="utf-8-sig").splitlines():
        checksum, name = line.split("  ", 1)
        if name in expected or not re.fullmatch("[a-fA-F0-9]{64}", checksum):
            raise ValueError("Invalid readback manifest")
        expected[name] = checksum.lower()
    tree = physical(folder / "readback")
    # Enumerate physical files. Never construct a path from a manifest entry.
    actual = {}
    pending = [tree]
    while pending:
        for p in pending.pop().iterdir():
            if p.is_symlink() or p.is_junction():
                raise ValueError("Unexpected readback link")
            if p.is_dir():
                pending.append(p)
            else:
                actual[p.relative_to(tree).as_posix()] = digest(p)
    if not actual or actual != expected:
        raise ValueError("Archived readback differs from manifest")
    return len(actual)


def capture(root):
    opening = physical(root / ".local/opening")
    rehearsal, = opening.glob("rehearsal-*")
    count = check_readback(physical(rehearsal))
    raw, = (rehearsal / "readback").rglob("VW_Opening.txt")
    text = source()
    if count != 77 or physical(raw).read_text(encoding="ascii") != text:
        raise ValueError("Wrong opening payload or source edition")
    packages = list(root.rglob("*.pak"))
    if (len(packages) != 2 or rehearsal / "native-rehearsal.pak" not in packages
            or not packages[0].stat().st_size or len({digest(p) for p in packages}) != 1):
        raise ValueError("Expected two matching archived packages")
    script = physical(root / "prepared-story/story_generated.div").read_text(encoding="utf8")
    title = '.Title("VW_Opening");'
    if script.count(title) != 1:
        raise ValueError("Missing or repeated captured goal")
    goal = script.split(title)[1].split(".Title(", 1)[0]
    body = text.split("KBSECTION\n", 1)[1].split("\nEXITSECTION", 1)[0]
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    actual = [line.strip() for line in goal.splitlines() if line.strip()]
    start = actual.index("KB") + 2
    if actual[start:actual.index("EXIT") - 1] != lines:
        raise ValueError("Captured knowledge base differs from source")
    return dict(readback_files=count, matching_packages=len(packages), body_lines=len(lines))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--phase2", type=Path)
    cli.add_argument("--capture", type=Path)
    cli.add_argument("--require-full", action="store_true")
    cli.add_argument("--core-only", action="store_true", help="Check the previous three-day edition")
    args = cli.parse_args()
    report = campaign_coverage(day_three.build if args.core_only else visits.build)
    if args.phase2:
        report["fixtures"] = snapshots(physical(Path(os.path.abspath(args.phase2))))
    if args.capture:
        report["archive"] = capture(physical(Path(os.path.abspath(args.capture))))
    print(json.dumps(report, indent=2))
    if args.require_full and (report["missing_core"] or report["missing_optional"]):
        raise SystemExit("Incomplete native source coverage")
