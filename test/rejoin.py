"""Read only the module declarations of a copied DE bridge trial."""

import argparse
from pathlib import Path
from uuid import UUID
import xml.etree.ElementTree as ET


def one(node, path):
    result, = node.findall(path)
    return result


def field(node, key):
    value = one(node, f"attribute[@id='{key}']").attrib["value"]
    if not value or value != value.strip():
        raise ValueError
    return value


def module(node):
    uid = field(node, "UUID").lower()
    parsed = UUID(uid)
    version = field(node, "Version")
    if str(parsed) != uid or not parsed.int:
        raise ValueError
    if not version.isascii() or not version.isdecimal() or int(version) > 0xFFFFFFFF:
        raise ValueError
    return uid, (field(node, "Folder"), int(version))


def section(xml, region, *ids):
    if "<!DOCTYPE" in xml:
        raise ValueError
    root = ET.fromstring(xml)
    if root.tag != "save":
        raise ValueError
    node = one(root, f"region[@id='{region}']")
    for name in ids:
        node = one(node, f"node[@id='{name}']")
        node = one(node, "children")
    return node


def modules(parent, key):
    rows = one(one(parent, f"node[@id='{key}']"), "children")
    result = {}
    folders = set()
    for row in rows:
        if row.tag != "node" or row.get("id") != "ModuleShortDesc":
            raise ValueError
        uid, details = module(row)
        folder = details[0].casefold()
        if uid in result or folder in folders:
            raise ValueError
        result[uid] = details
        folders.add(folder)
    if not result:
        raise ValueError
    return result


def campaign(xml):
    config = section(xml, "Config", "Config")
    info = one(config, "node[@id='ModuleInfo']")
    main = modules(config, "MainGMMod")
    deps = modules(config, "Dependencies")
    if field(info, "Type") != "GMCampaign" or len(main) != 1 or main.keys() & deps.keys():
        raise ValueError
    return module(info), main, deps


def compare(outer, embedded, active):
    settings = section(outer, "MetaData", "MetaData", "MetaData", "ModuleSettings")
    if settings.find("node[@id='ModOrder']") is not None:
        raise ValueError
    saved = modules(settings, "Mods")
    info, main, deps = campaign(embedded)
    original, original_main, original_deps = campaign(active)
    issues = []
    if info[0] != original[0] or info[1][0] != original[1][0]:
        issues.append("Campaign UUID or folder differs")

    def check(label, expected, actual):
        for index, (uid, (folder, version)) in enumerate(expected.items(), 1):
            if uid not in actual:
                issues.append(f"{label} #{index} missing UUID")
                continue
            if folder != actual[uid][0]:
                issues.append(f"{label} #{index} folder differs")
            if version != actual[uid][1]:
                issues.append(f"{label} #{index} version differs")
        if [u for u in expected if u in actual] != [u for u in actual if u in expected]:
            issues.append(f"{label} relative list order differs")

    check("Embedded main GM", original_main, main)
    check("Embedded dependency", original_deps, deps)
    if deps.keys() - original_deps.keys():
        issues.append("Embedded campaign has additional dependency UUIDs")
    check("Outer main GM", main, saved)
    check("Outer dependency", deps, saved)
    return issues, len(saved), len(deps), info[1][1] != original[1][1]


def rehearse(outer, embedded, active):
    # Only model the single omission observed in the disposable trial. No save output.
    if compare(outer, embedded, active)[0] != ["Outer dependency #1 missing UUID"]:
        raise ValueError
    root = ET.fromstring(outer)
    rows = one(root, ".//node[@id='ModuleSettings']/children/node[@id='Mods']/children")
    config = section(embedded, "Config", "Config")
    rows.append(one(config, "node[@id='Dependencies']/children/node[@id='ModuleShortDesc']"))
    return compare(ET.tostring(root, encoding="unicode"), embedded, active)


def self_test():
    def row(n):
        return (f'<node id="ModuleShortDesc"><attribute id="UUID" value="{UUID(int=n)}"/>'
                f'<attribute id="Folder" value="M{n}"/><attribute id="Version" value="1"/></node>')

    def wrap(name, body):
        return f'<node id="{name}"><children>{body}</children></node>'

    def save(name, body):
        return f'<save><region id="{name}">{wrap(name, body)}</region></save>'

    def outer(rows):
        return save("MetaData", wrap("MetaData", wrap("ModuleSettings", wrap("Mods", rows))))

    info = row(5).replace("ModuleShortDesc", "ModuleInfo").replace(
        "</node>", '<attribute id="Type" value="GMCampaign"/></node>')
    source = save("Config", info + wrap("MainGMMod", row(1)) + wrap("Dependencies", row(2) + row(3)))
    base = row(1) + row(4)
    good = outer(base + row(2) + row(3))
    assert compare(good, source, source) == ([], 4, 2, False)
    single = source.replace(row(3), "")
    assert rehearse(outer(base), single, single) == ([], 3, 1, False)
    assert compare(outer(base + row(3)), source, source)[0] == ["Outer dependency #1 missing UUID"]
    swapped = outer(base + row(3) + row(2))
    assert compare(swapped, source, source)[0] == ["Outer dependency relative list order differs"]
    assert compare(good.replace("M2", "Other"), source, source)[0] == ["Outer dependency #1 folder differs"]
    changed = source.replace('value="1"', 'value="2"')
    assert "Embedded dependency #1 version differs" in compare(good, source, changed)[0]
    revised = source.replace('value="1"', 'value="2"', 1)
    assert compare(good, revised, source) == ([], 4, 2, True)
    for invalid in ("<save>", outer(base + row(1)), good.replace("UUID", "Missing"),
                    good.replace("M2", ""), good.replace('value="1"', 'value="-1"'),
                    good.replace(str(UUID(int=2)), "invalid")):
        try:
            compare(invalid, source, source)
        except (ValueError, ET.ParseError):
            continue
        raise AssertionError("Malformed input passed")
    print("Synthetic metadata checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rehearse", action="store_true", help="Model a single missing dependency in memory.")
    parser.add_argument("trial", nargs="?", type=Path, help="Copied trial directory. Omit to run self-test.")
    args = parser.parse_args()
    trial = args.trial
    if trial is None:
        if args.rehearse:
            parser.error("Rehearsal requires a trial")
        if not __debug__:
            parser.error("Run self-test without Python optimization")
        self_test()
    else:
        try:
            check = rehearse if args.rehearse else compare
            issues, count, required, changed = check(*(
                (trial / name).read_text(encoding="utf-8-sig") for name in (
                    "compare/meta.lsf.lsx", "compare/gmactivecampaignsession/meta.lsf.lsx", "active.lsx"
                )
            ))
        except (OSError, ET.ParseError, ValueError, KeyError):
            parser.error("Missing, invalid or ambiguous bridge trial metadata")
        if check is rehearse:
            print("Simulation only. The actual save remains unchanged.")
        print(f"Outer modules {count}, embedded dependencies {required}")
        if changed:
            print("Campaign revision differs (informational)")
        for issue in issues:
            print(issue)
        if issues:
            raise SystemExit(1)
        print("Required module declarations agree")
