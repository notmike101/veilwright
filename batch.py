"""Offline DOS2 GM batch planner. Inputs select closed rules, never script text."""
import argparse
from graphlib import CycleError, TopologicalSorter
import hashlib
import json
from pathlib import Path
import re
import sys
from uuid import UUID


EVENTS = {"use": "CharacterUsedItem", "see": "CharacterSawCharacter"}
MAX_BYTES = 1_048_576


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def read(path):
    if not path.is_file():
        raise ValueError("expected a regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("file exceeds 1 MiB")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def fields(value, keys, where):
    if not isinstance(value, dict) or value.keys() != set(keys.split()):
        raise ValueError(f"{where}: expected exactly {keys}")


def rows(value, where, maximum):
    if not isinstance(value, list) or not 1 <= len(value) <= maximum:
        raise ValueError(f"{where}: expected 1 to {maximum} entries")
    return value


def identifier(value, where):
    if not isinstance(value, str) or len(value) > 32 or not re.fullmatch(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*", value):
        raise ValueError(f"{where}: invalid identifier")
    return value


def flag(quest, result):
    return f"VWQ_D_{quest}" if result == "*" else f"VWQ_R_{quest}__{result}"


def ordered(quests):
    """Prove the conjunction for each quest admits at least one prior history."""
    graph = {}
    for key, quest in sorted(quests.items()):
        deps = quest["requires"]
        for parent, choice in deps.items():
            identifier(parent, key)
            if parent not in quests:
                raise ValueError(f"{key}: missing prerequisite {parent}")
            if choice != "*" and choice not in {t["outcome"] for t in quests[parent]["triggers"]}:
                raise ValueError(f"{key}: unknown outcome for {parent}")
        graph[key] = sorted(deps)
    try:
        keys = list(TopologicalSorter(graph).static_order())
    except CycleError as error:
        raise ValueError("quest dependency cycle: " + " -> ".join(error.args[1])) from None

    required = {}
    for key in keys:
        specific = {}
        for parent in graph[key]:
            choices = {**required[parent], parent: quests[key]["requires"][parent]}
            for other, choice in choices.items():
                if choice != "*" and specific.setdefault(other, choice) != choice:
                    raise ValueError(f"{key}: incompatible outcomes for {other}")
        required[key] = specific
    return [quests[key] for key in keys]


def plan(source):
    fields(source, "version scenes", "batch")
    if type(source["version"]) is not int or source["version"] != 1:
        raise ValueError("expected integer version 1")
    names, guids, levels, bindings = set(), set(), set(), set()
    quests, placements = {}, []

    def claim(value, where):
        key = identifier(value, where)
        if key in names:
            raise ValueError(f"{where}: duplicate ID {key}")
        names.add(key)
        return key

    for index, scene in enumerate(rows(source["scenes"], "scenes", 128)):
        fields(scene, "level actors items quests", f"scene {index}")
        level = scene["level"]
        if not isinstance(level, str) or not re.fullmatch(r"VW_[A-Z][A-Z0-9_]{0,27}", level):
            raise ValueError(f"scene {index}: invalid level")
        if level in levels:
            raise ValueError(f"duplicate level {level}")
        levels.add(level)
        for group, directory in (("actors", "Characters"), ("items", "Items")):
            objects = scene[group]
            if not isinstance(objects, dict):
                raise ValueError(f"{level}: expected {group} map")
            for key, uid in objects.items():
                claim(key, level)
                if not isinstance(uid, str) or not re.fullmatch(r"[0-9a-f-]{36}", uid):
                    raise ValueError(f"{key}: invalid UUID")
                parsed = UUID(uid)
                if not parsed.int or str(parsed) != uid or uid in guids:
                    raise ValueError(f"{key}: expected unique canonical nonzero UUID")
                guids.add(uid)
                placements.append({"id": key, "path": f"Levels/{level}/{directory}/{uid}.lsf"})
        for quest in rows(scene["quests"], level, 256):
            fields(quest, "id requires triggers", level)
            key = claim(quest["id"], level)
            deps = quest["requires"]
            if not isinstance(deps, dict) or len(deps) > 16:
                raise ValueError(f"{key}: expected at most 16 prerequisites")
            for choice in deps.values():
                if choice != "*":
                    identifier(choice, key)
            triggers = rows(quest["triggers"], key, 32)
            for trigger in triggers:
                fields(trigger, "id event target outcome", key)
                label = claim(trigger["id"], key)
                event = trigger["event"]
                if not isinstance(event, str) or event not in EVENTS:
                    raise ValueError(f"{label}: unknown event")
                target = identifier(trigger["target"], label)
                objects = scene["actors" if event == "see" else "items"]
                if target not in objects:
                    raise ValueError(f"{label}: wrong kind or missing local target {target}")
                if (event, target) in bindings:
                    raise ValueError(f"{label}: ambiguous event and target")
                bindings.add((event, target))
                identifier(trigger["outcome"], label)
            quests[key] = dict(quest, level=level, triggers=sorted(triggers, key=lambda t: t["id"]))
            if len(quests) > 512:
                raise ValueError("batch exceeds 512 quests")
    result = {"version": 1, "goal": "Story/RawFiles/Goals/VW_Batch.txt",
              "placements": sorted(placements, key=lambda p: p["path"]), "quests": ordered(quests)}
    result["revision"] = hashlib.sha256(encode(result)).hexdigest()
    return result


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")


def goal(batch):
    """Render one candidate goal using only validated identifiers and native operations."""
    ids = {p["id"]: Path(p["path"]).stem for p in batch["placements"]}
    lines = ["Version 1", "SubGoalCombiner SGC_AND", "INITSECTION", "KBSECTION", "",
             "IF", 'GameModeStarted("GameMaster", 0)', "THEN", "DB_VW_BatchEnabled(1);", ""]
    for level in sorted({q["level"] for q in batch["quests"]}):
        lines.extend(["IF", f'GameStarted("{level}", 1)', "THEN", "DB_VW_BatchEnabled(1);", ""])
    for quest in batch["quests"]:
        key = quest["id"]
        for trigger in quest["triggers"]:
            checks = [f'{EVENTS[trigger["event"]]}(_Actor, _Target)', "DB_VW_BatchEnabled(1)",
                      "CharacterGameMaster(_Actor, 0)", "CharacterIsPlayer(_Actor, 1)",
                      "CharacterIsControlled(_Actor, 1)", "CharacterIsDead(_Actor, 0)"]
            checks.append("CharacterIsPlayer(_Target, 0)" if trigger["event"] == "see"
                          else "ItemIsInInventory(_Target, 0)")
            checks.extend(["GetUUID(_Target, _ID)", f'_ID == "{ids[trigger["target"]]}"'])
            checks.extend(f'GlobalGetFlag("{flag(parent, choice)}", 1)'
                          for parent, choice in sorted(quest["requires"].items()))
            done = flag(key, "*")
            result = flag(key, trigger["outcome"])
            checks.append(f'GlobalGetFlag("{done}", 0)')
            lines.extend(["IF", "\nAND\n".join(checks), "THEN", f'GlobalSetFlag("{result}");',
                          f'GlobalSetFlag("{done}");', ""])
    return ("\n".join(lines) + "EXITSECTION\nENDEXITSECTION\n").encode("ascii")


def replay(batch, trace):
    """Recompute shared quest state from a bounded recorded event sequence."""
    fields(trace, "revision events", "trace")
    if trace["revision"] != batch["revision"]:
        raise ValueError("trace revision does not match batch")
    lookup = {(q["level"], t["event"], t["target"]): (q, t)
              for q in batch["quests"] for t in q["triggers"]}
    history, facts, applied = {}, {}, []
    for event in rows(trace["events"], "events", 8192):
        fields(event, "seq player level event target", "event")
        seq = event["seq"]
        if type(seq) is not int or seq < 1 or event["player"] not in ("p1", "p2"):
            raise ValueError("invalid sequence or player")
        if seq in history:
            if history[seq] != event:
                raise ValueError(f"conflicting replay at {seq}")
            continue
        if seq != len(history) + 1:
            raise ValueError(f"sequence gap at {seq}")
        history[seq] = event
        binding = (event["level"], event["event"], event["target"])
        if not all(isinstance(v, str) for v in binding) or binding not in lookup:
            raise ValueError(f"unbound event at {seq}")
        quest, trigger = lookup[binding]
        key = quest["id"]
        if key in facts or not all(k in facts and v in ("*", facts[k]) for k, v in quest["requires"].items()):
            continue
        facts[key] = trigger["outcome"]
        applied.append({"seq": seq, "player": event["player"], "trigger": trigger["id"]})
    return {"revision": batch["revision"], "seq": len(history), "facts": facts, "applied": applied}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("plan", "goal", "replay"))
    parser.add_argument("batch", type=Path)
    parser.add_argument("trace", type=Path, nargs="?")
    args = parser.parse_args()
    if (args.operation == "replay") != bool(args.trace):
        parser.error("only replay requires a trace")
    try:
        build = plan(read(args.batch))
        if args.operation == "replay":
            output = encode(replay(build, read(args.trace)))
        else:
            output = goal(build) if args.operation == "goal" else encode(build)
    except (OSError, RecursionError, UnicodeError):
        parser.error("cannot read bounded UTF-8 input")
    except ValueError as error:
        parser.error(str(error))
    sys.stdout.buffer.write(output)
