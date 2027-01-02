"""Emit a separate split-level goal, request controls and conditional actor sources."""
import argparse
import json
from math import dist
from pathlib import Path
import re
import sys
from tempfile import mkdtemp
from xml.etree import ElementTree as ET

import bindings
import compiler_readback as cr
import day_one
import engagement as play
import goals
import visits
from pressure import WINDOWS, require

sys.path.insert(0, str(goals.HERE.parent / "environments"))
import banks
import handoff
import reaches

GOAL = "Story/RawFiles/Goals/VW_Pressure.txt"


def actor_xml(row, level):
    # Share the item writer's numeric DE transform and translated label layout.
    doc = ET.fromstring(day_one.item_xml(row, level))
    obj = doc.find(".//node[@id='GameObjects']")
    obj.find("attribute[@id='Type']").set("value", "character")
    obj.find("attribute[@id='Name']").set("value", "VW_cast_" + row["key"])
    for old, new in (("CanBeMoved", "IsGlobal"), ("CanBePickedUp", "IsPlayer")):
        obj.find(f"attribute[@id='{old}']").set("id", new)
    return ET.tostring(doc, encoding="utf-8", xml_declaration=True)


def request(code):
    # The opening partners have not both acquired Member at A02.
    previous = "B12" if code == "C01" else code[0] + f"{int(code[1:])-1:02}"
    flag = "Pressure_" + code
    actor = ("" if code == "A02" else "Member ") + "-" + flag
    window = previous + " -" + code + (" C01_Awake" if code == "C01" else "")
    use = goals.Use(play.marker(code), window, actor, "", flag, "")
    body, tail = goals.rule_text(use).rsplit("\n", 1)
    require(tail == 'ShowNotification(_Actor, "");')
    return body


def combined(plan, original):
    levels = [{"level": "VW_Bank_" + row["scene"]} for row in plan["scenes"]]
    split = handoff.story(original, levels)
    before, sep, after = split.partition("\n\nIF\nCharacterUsedItemTemplate(")
    require(sep and split.count("CharacterUsedItemTemplate(") == 1445)
    keys = [play.marker(c) for c in WINDOWS]
    extra = "\n".join(f'DB_VW_Open_Key("{goals.item_id(k)}", "{k}");' for k in keys)
    body, end = (before + "\n" + extra + sep + after).split("\n\nEXITSECTION")
    return body + "\n\n" + "\n\n".join(map(request, WINDOWS)) + "\n\nEXITSECTION" + end


def positioning(data, item, positions):
    players = positions["players"]
    require(len(players) == 2 and all(at in item["approaches"] for at in players))
    require(positions["control"] in item["approaches"])
    reserved = list(data["actors"].values()) + [p["at"] for p in data["placements"]]
    for point in [*players, positions["control"], positions["actor"]]:
        x, y, z = point
        require(0 <= x < 26 and 0 <= z < 20)
        require(data["deck"][int(z//2)][int(x//2)] not in banks.BLOCKED)
        floor = 2 - data["drop"] * sum(min(1, max(0, z/2-i))
                                       for i, r in enumerate(data["deck"]) if "=" in r)
        require(abs(y-floor) < 0.0001 and all(dist(p, point) >= 1 for p in reserved))
        reserved.append(point)


def sources():
    base = day_one.sources(visits.build)
    require(cr.digest(base["manifest.json"]) == cr.MANIFEST)
    raw = base["Story/RawFiles/Goals/VW_All52.txt"]
    require(cr.digest(raw) == cr.GOAL)
    plan = json.loads(base["manifest.json"])
    script = combined(plan, raw.decode("ascii").replace("\r\n", "\n"))
    files = {GOAL: script.encode("ascii")}
    positions = json.loads((goals.HERE / "positions.json").read_bytes())
    require(positions.keys() == WINDOWS.keys())
    windows = {}
    for layout in reaches.layouts():
        code = layout[0]["scene"]
        if code not in WINDOWS:
            continue
        data, _ = banks.build(*layout)
        level = data["level"]
        card = play.CAST[code]
        _, front, key, _ = WINDOWS[code]
        anchor, = [p for p in data["placements"] if p["key"] == key]
        require(anchor["id"] == goals.item_id(key))
        pos = positions[code]
        positioning(data, anchor, pos)
        marker = play.marker(code)
        item = dict(key=marker, id=goals.item_id(marker), template=day_one.TEMPLATE,
                    label="Request a meeting", at=pos["control"], rotation=[0,0,0,1], scale=0.78)
        actor = dict(key=code+"_"+card["actor"], id=bindings.uid("cast/"+code+"/"+card["actor"]),
                     template=bindings.FEMALE if card["actor"] == "vey" else bindings.MALE,
                     label=card["role"], at=pos["actor"], rotation=[0,0,0,1], scale=1)
        files[f"Levels/{level}/Items/{item['id']}.lsx"] = day_one.item_xml(item, level)
        files[f"Conditional/{level}/Characters/{actor['id']}.lsx"] = actor_xml(actor, level)
        pending = {role: handoff.uid(f"VW_{code}_{part}/physics")
                   for role, part in (("walk", "floor"), ("blocking", "barrier"))}
        windows[code] = dict(anchor=anchor["id"], level=level, players=pos["players"], front=front,
                             pendingPhysics=pending,
                             control=item, actor=actor, encounter=card, flag=goals.PREFIX+"Pressure_"+code)
    require(windows.keys() == WINDOWS.keys())
    manifest = dict(release=False, base=cr.GOAL, edition=play.version(), windows=windows,
                    sha256={k: cr.digest(v) for k, v in files.items()})
    files["manifest.json"] = (json.dumps(manifest, sort_keys=True, indent=2)+"\n").encode()
    return files


def verify(files, pin):
    require(cr.digest(files["manifest.json"]) == pin)
    plan = json.loads(files["manifest.json"], object_pairs_hook=cr.unique)
    require(plan["release"] is False and plan["edition"] == play.version() and plan["base"] == cr.GOAL)
    require(plan["sha256"] == {k: cr.digest(v) for k,v in files.items() if k != "manifest.json"})
    text = files[GOAL].decode("ascii")
    base, original = visits.build()
    require(combined(base, original) == text and len(files) == 32)
    pairs = re.findall(r'^DB_VW_Open_Key\("([\w-]+)", "(\w+)"\);$', text, re.M)
    require(len({p[0] for p in pairs}) == len({p[1] for p in pairs}) == len(pairs) == 384)
    require(text.count("CharacterUsedItemTemplate(") == 1460 and text.count('GameStarted("VW_Bank_') == 52)
    require(plan["windows"].keys() == WINDOWS.keys())
    require(len({v for w in plan["windows"].values() for v in w["pendingPhysics"].values()}) == 30)
    for code, row in plan["windows"].items():
        level = "VW_Bank_" + code
        require(row["level"] == level and row["encounter"] == play.CAST[code])
        require((row["control"]["id"], play.marker(code)) in pairs)
        for key, folder, kind in (("control", f"Levels/{level}/Items", "item"),
                                  ("actor", f"Conditional/{level}/Characters", "character")):
            obj = row[key]
            root = ET.fromstring(files[f"{folder}/{obj['id']}.lsx"])
            a = cr.unique([(n.get("id"), n.get("value")) for n in root.iter("attribute")])
            require(a["LevelName"] == level and a["MapKey"] == obj["id"] and a["Type"] == kind)
            require(a["DisplayName"] == obj["label"] and a["TemplateName"] == obj["template"])
            require(list(map(float, a["Position"].split())) == obj["at"])
            if key == "actor":
                require(a["IsPlayer"] == a["IsGlobal"] == "False")
    return cr.digest(files["manifest.json"])


def attributes(payload):
    doc = ET.fromstring(payload)
    require(len(doc.findall(".//node[@id='GameObjects']")) == 1)
    return cr.unique([(a.get("id"), a.attrib) for a in doc.iter("attribute")])


def roundtrip(original, decoded):
    before, after = attributes(original), attributes(decoded)
    require(before.keys() == after.keys())
    for key, value in before.items():
        got = after[key]
        if key in ("Position", "RotationQuat", "Scale"):
            require(value["type"] == got["type"])
            require(dist(list(map(float, value["value"].split())), list(map(float, got["value"].split()))) < 1e-5)
        elif got != value:
            raise ValueError("Decoded attribute mismatch " + key)


def check_binaries(out, files, pin):
    receipt = out/"resources.json"
    require(handoff.digest(receipt) == pin.lower())
    expected = json.loads(receipt.read_bytes(), object_pairs_hook=cr.unique)
    require(set(expected) == {Path(k).stem for k in files if k.endswith(".lsx")})
    for key, digest in expected.items():
        require(handoff.digest(out/(key+".lsf")) == digest.lower())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write-source", action="store_true")
    mode.add_argument("--readback", nargs=2, metavar=("RUN", "SHA256"))
    opts = parser.parse_args()
    files = sources()
    signature = verify(files, cr.digest(files["manifest.json"]))
    if opts.readback:
        name, pin = opts.readback
        require(re.fullmatch("opposition-[a-z0-9_]+", name))
        out = handoff.mesh.physical(handoff.ROOT / name)
        check_binaries(out, files, pin)
        for key, payload in files.items():
            require(handoff.digest(out/key) == cr.digest(payload))
            if key.endswith(".lsx"):
                decoded = handoff.mesh.physical(out/Path(key).name)
                roundtrip(payload, decoded.read_bytes())
        print("Verified 30 decoded resources")
    if opts.write_source:
        root = handoff.ROOT
        require(root.resolve() == root and not root.is_junction())
        root.mkdir(exist_ok=True)
        out = Path(mkdtemp(dir=root, prefix="opposition-"))
        for key, payload in files.items():
            path = out / key
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(payload)
        require(verify({k: (out/k).read_bytes() for k in files}, signature) == signature)
        print(out.name)
    print("Source only", len(files), "files", sum(map(len,files.values())), "bytes", signature)
