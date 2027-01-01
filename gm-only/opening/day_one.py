"""Generate the standalone Day 1 control course as text only. No installed resources."""
import argparse
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import re
import tempfile
from xml.etree import ElementTree as ET

import afternoon_controls
import evening_controls
import goals

LEVEL = "VW_Day01"
TEMPLATE = goals.LEVER_TEMPLATE.rsplit("_", 1)[1]
# Registration for the whole day replaces, never supplements, the opening-only goal.
MORNING = {
    "A01": {"apron": ("Call a halt", 5, 9), "bank": ("Brace the bank", 11, 9)},
    "A02": {"shelf": ("Signal from above", 4, 5), "drum": ("Brake below", 12, 5),
            "fork": ("Splice the line", 8, 12)},
    "A03": {"stage": ("Check the ring", 3, 4), "catch": ("Check the hauling post", 13, 4),
            "model": ("Work the model", 8, 11)},
    "A04": {"wardrobe": ("Keep the bag closed", 8, 11), "shoe": ("Call or confirm a hearing", 4, 5),
            "send": ("Send by courier", 12, 5)},
}
BATCHES = ((MORNING, goals.RULES), (afternoon_controls.STATIONS, afternoon_controls.RULES),
           (evening_controls.STATIONS, evening_controls.RULES))


def build(batches=BATCHES, *, level=LEVEL, through=1):
    """Lay out a serpentine course in metres. Keep actions and placements inseparable."""
    book = json.loads((goals.HERE.parent / "design/inventory.json").read_text(encoding="utf8"))
    day = [s for s in book["scenes"] if s["day"] <= through and s["quest"]]
    cuts = {q["cut"]: q for q in book["quests"]}
    if [s["id"] for s in day] != [scene for group, _ in batches for scene in group]:
        raise ValueError("Missing or reordered scene")
    rows, scenes, uses = [], [], []
    owners = {}
    for group, rules in batches:
        for scene, stations in group.items():
            i = len(scenes)
            z, x = divmod(i, 4)
            if z % 2:
                x = 3 - x
            row = day[i]
            scenes.append(dict(scene=scene, site=row["site"], quest=row["quest"],
                               next=day[i+1]["id"] if i+1 < len(day) else None,
                               controls=list(stations)))
            if not stations:
                raise ValueError("Empty scene")
            for key, (label, dx, dz) in stations.items():
                if (key in owners or not re.fullmatch("[a-z][a-z0-9_]*", key)
                        or (i >= 4 and not key.startswith(scene.lower() + "_"))):
                    raise ValueError("Invalid marker ownership")
                if not label.strip() or not label.isprintable() or not all(
                        type(n) in (int, float) and 2 <= n <= 14 for n in (dx, dz)):
                    raise ValueError("Invalid control parameters")
                at = [16*x+dx, 0, 16*z+dz]
                if any(dist(at, other["at"]) < 2 for other in rows):
                    raise ValueError("Overlapping controls")
                owners[key] = scene
                rows.append(dict(kind="item", scene=scene, key=key, id=goals.item_id(key),
                                 template=TEMPLATE, label=scene + " - " + label, at=at,
                                 rotation=[0, 0, 0, 1], scale=0.78))
        if {key for station in group.values() for key in station} != {r.marker for r in rules}:
            raise ValueError("Unbound station or action")
        uses.extend(rules)
    order = [row["id"] for row in day]
    validate_rules(uses, owners, cuts, dict(zip(order[1:], order)))
    text = goals.render(level, uses)
    plan = dict(level=level, unit="metre", axes="east up south", extent=[64, max(64, 16*((len(day)+3)//4))],
                starts=[[5, 0, 3], [11, 0, 3], [5, 0, 5], [11, 0, 5]],
                scenes=scenes, placements=rows, uses=len(uses))
    return plan, text


def validate_rules(uses, owners, cuts, predecessor):
    known_world = {name for rule in uses for name in rule.set_world.split()}
    known_actor = {name for rule in uses for name in rule.set_actor.split()}
    outcomes = {}
    completed = set()
    for rule in uses:
        scene = owners[rule.marker]
        if (not rule.public.strip() or not rule.public.isascii() or not rule.public.isprintable()
                or '"' in rule.public or "\\" in rule.public):
            raise ValueError("Unsafe public cue")
        for field, writing in ((rule.world, False), (rule.actor, False),
                               (rule.set_world, True), (rule.set_actor, True)):
            for token in field.split():
                if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*" if writing else r"-?[A-Za-z][A-Za-z0-9_]*", token):
                    raise ValueError("Unsafe flag")
        if (any(f.lstrip("-") not in known_world for f in rule.world.split())
                or any(f.lstrip("-") not in known_actor for f in rule.actor.split())):
            raise ValueError("Unknown guard or wrong flag scope")
        if scene in MORNING:
            continue
        guards = set(rule.world.split())
        flags = set(rule.set_world.split())
        actors = set(rule.set_actor.split())
        previous = predecessor[scene]
        if not {previous, "-" + scene} <= guards or "Member" not in rule.actor.split():
            raise ValueError("Missing transition or party guard")
        allowed = set()
        if scene in cuts and scene in flags:
            quest = cuts[scene]
            allowed = {quest["id"] + "_" + value.title() for value in quest["values"]}
            if len(flags & allowed) != 1:
                raise ValueError("Need exactly one outcome")
            outcomes.setdefault(scene, set()).update(flags & allowed)
        if any(not f.startswith(scene + "_") for f in (flags - allowed - {scene}) | actors):
            raise ValueError("Cross-scene write")
        if scene in flags:
            completed.add(scene)
        if not ({"-" + f for f in flags} & guards or
                {"-" + f for f in actors} & set(rule.actor.split())):
            raise ValueError("Repeatable action")
    if completed != set(owners.values()) - MORNING.keys():
        raise ValueError("Unfinishable station")
    for scene in completed & cuts.keys():
        if len(outcomes[scene]) != len(cuts[scene]["values"]):
            raise ValueError("Missing quest alternative")


def item_xml(row, level=LEVEL):
    """Original DE numeric LSX source. Layer membership belongs to the destination editor."""
    root = ET.Element("save")
    ET.SubElement(root, "version", major="3", minor="6", revision="6", build="0",
                  lslib_meta="v1,bswap_guids,lsf_keys_adjacency")
    region = ET.SubElement(root, "region", id="Templates")
    templates = ET.SubElement(region, "node", id="Templates")
    item = ET.SubElement(ET.SubElement(templates, "children"), "node", id="GameObjects")

    def attr(node, key, kind, value, **extra):
        ET.SubElement(node, "attribute", id=key, type=str(kind), value=str(value), **extra)

    attr(item, "MapKey", 22, row["id"])
    attr(item, "Name", 23, "VW_item_" + row["key"])
    attr(item, "LevelName", 22, level)
    attr(item, "Type", 22, "item")
    attr(item, "TemplateName", 22, row["template"])
    attr(item, "DisplayName", 28, row["label"], handle="ResStr_" + row["id"].replace("-", ""))
    for key in ("CanBeMoved", "CanBePickedUp"):
        attr(item, key, 19, "False")
    transform = ET.SubElement(ET.SubElement(item, "children"), "node", id="Transform")
    attr(transform, "Scale", 6, row["scale"])
    attr(transform, "Position", 12, " ".join(map(str, row["at"])))
    attr(transform, "RotationQuat", 13, " ".join(map(str, row["rotation"])))
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def sources(builder=build):
    plan, text = builder()
    level = plan["level"]
    files = {f"Story/RawFiles/Goals/{level}.txt": text.replace("\n", "\r\n").encode("ascii")}
    for row in plan["placements"]:
        files[f"Levels/{level}/Items/{row['id']}.lsx"] = item_xml(row, level)
    plan["sha256"] = {name: sha256(data).hexdigest() for name, data in files.items()}
    files["manifest.json"] = (json.dumps(plan, indent=2) + "\n").encode()
    return files


def emit(builder, prefix, description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--write-source", action="store_true")
    files = sources(builder)
    if parser.parse_args().write_source:
        private = goals.HERE.parents[1] / ".local"
        if private.resolve() != private or private.is_junction():
            raise SystemExit("Use physical private storage")
        private.mkdir(exist_ok=True)
        dest = Path(tempfile.mkdtemp(prefix=prefix, dir=private))
        for name, data in files.items():
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as output:
                output.write(data)
        print(dest.name)
    print(len(files), "text sources including manifest,", sum(map(len, files.values())), "bytes")


if __name__ == "__main__":
    emit(build, "day-one-", __doc__)
