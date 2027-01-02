"""Quarantined registrations only. No Bullet or PhysX output, editor or deployment."""
import argparse
import re
from pathlib import Path
from tempfile import mkdtemp
from xml.etree import ElementTree as ET

from detached import ID, ROOT, attrs, digest, expect, load, one, physical, require
import handoff
import convert

# The two historical hand-authored inputs stay in the operator's private workspace.
TEMPLATES = {
    "VW_Walk": "44d0c737849764bf2151f3bd488cb171aac699abb343061a46f70e07933ba02a",
    "VW_Barriers": "d0b26b72dfd7af4811fc3234357730e08dd00aac829d73ac302359d49c857db5",
}


def read_bank(doc):
    region, = doc.findall("region")
    require(region.get("id") == "PhysicsBank", "bank region")
    return attrs(one(one(region, "PhysicsBank"), "Resource"))


def registration(template, public, code, kind, uid):
    name = code + "_" + kind
    stem = public + "/Assets/Physics/" + name
    values = dict(ID=uid, Localized="False", Name=name, SourceFile=stem+".bullet", Template=stem)
    doc = ET.fromstring(template)
    require(read_bank(doc).keys() == values.keys(), "bank schema")
    for a in one(doc, "Resource").findall("attribute"):
        a.set("value", values[a.get("id")])
    require(read_bank(doc) == values, "bank values")
    return ET.tostring(doc, encoding="utf-8", xml_declaration=True), values


def inputs(base, pin, fixtures):
    require(digest(base/"inspection.json") == pin, "detached input pin")
    receipt = load(base/"inspection.json")
    pending = receipt["missingPhysics"]
    require(receipt["release"] is False and len(pending) == 104, "unexpected coverage")
    templates = {}
    for kind, expected in TEMPLATES.items():
        path = fixtures/(kind+".lsx")
        require(digest(path) == expected, "wrong bank fixture")
        templates[kind] = path.read_bytes()
    manifest = base/"contacts/manifest.json"
    require(digest(manifest) == receipt["decoded"]["manifest.json"], "changed contact manifest")
    contacts = load(manifest)
    require(len(contacts) == 104 and set(contacts) == set(pending.values()), "contacts")
    roots = {}
    for key, seal in receipt["files"].items():
        if "/RootTemplates/" not in key:
            continue
        match = re.fullmatch(r"(Public/[a-zA-Z0-9]+_"+ID+r")/RootTemplates/("+ID+r")\.lsf", key)
        require(match and digest(base/"fragments"/key) == seal, "root input")
        public, root = match.groups()
        decoded = base/"decode"/(root+".lsx")
        require(digest(decoded) == receipt["decoded"][decoded.name], "decoded root")
        obj = attrs(one(ET.parse(decoded), "GameObjects"))
        expect(obj, MapKey=root, Type="item")
        uid = obj["PhysicsTemplate"]
        if uid:
            require(uid in pending and uid not in roots, "duplicate or unknown reference")
            roots[uid] = public, root, obj["WalkOn"]
    require(roots.keys() == pending.keys() and len({r[0] for r in roots.values()}) == 1, "root coverage")
    codes = {s["scene"] for s in handoff.visits.build()[0]["scenes"]}
    for code in sorted(codes):
        for kind, template in templates.items():
            walk = kind == "VW_Walk"
            slot = code+"/"+kind+".vwx"
            contact = contacts[slot]
            uid = contact["physics"]
            role = "floor" if walk else "barrier"
            require(uid == handoff.uid(f"VW_{code}_{role}/physics") and pending[uid] == slot, "slot")
            public, root, mode = roots[uid]
            role_name = "Floor" if walk else "barrier"
            require(root == handoff.uid(f"VW_{code}_{role_name}/root") and mode == str(walk), "root role")
            require(digest(base/"contacts"/slot) == contact["sha256"] == receipt["decoded"][slot], "contact")
            xml, values = registration(template, public, code, kind, uid)
            yield uid, xml, dict(root=root, source=slot, sha=contact["sha256"], values=values)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path)
    cli.add_argument("pin")
    cli.add_argument("fixtures", type=Path)
    cli.add_argument("--tools", type=Path)
    cli.add_argument("--check")
    args = cli.parse_args()
    rows = list(inputs(physical(args.base.absolute()), args.pin, physical(args.fixtures.absolute())))
    require(len(rows) == 104, "missing registrations")
    if args.check:
        require(re.fullmatch("banks-[0-9a-z_]+", args.check), "directory")
        root = physical(ROOT/args.check)
        hashes = load(root/"binary.json")
        require(set(hashes) == {uid for uid, _, _ in rows}, "binary IDs")
        for uid, xml, row in rows:
            require(physical(root/(uid+".lsx")).read_bytes() == xml, "source")
            require(digest(root/(uid+".lsf")) == hashes[uid].lower(), "binary")
            decoded = ET.parse(physical(root/(uid+".decoded.lsx")))
            require(read_bank(decoded) == row["values"], "decoded registration")
        handoff.write(root/"inspection.json", dict(release=False, cooked=0, input=args.pin,
                      missing=[uid for uid, _, _ in rows], records={uid:r for uid, _, r in rows}))
        print("Verified 104 registrations. Missing 104 cooks.", digest(root/"inspection.json"))
    else:
        tool = convert.verified_tool(args.tools.resolve(strict=True))
        ROOT.mkdir(exist_ok=True)
        root = Path(mkdtemp(prefix="banks-", dir=physical(ROOT)))
        for uid, xml, _ in rows:
            with (root/(uid+".lsx")).open("xb") as f:
                f.write(xml)
        print(tool.parent)
        print(root)


if __name__ == "__main__":
    main()
