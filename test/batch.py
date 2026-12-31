"""Run the planner CLI against two synthetic levels and disposable mutations."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).absolute().parent
BATCH = HERE / "batch.json"
TRACE = HERE / "trace.json"
if not __debug__:
    raise SystemExit("Run without optimization")


def run(*args, error=None):
    proc = subprocess.run([sys.executable, "-B", str(HERE.parent / "batch.py"), *args],
                          capture_output=True, timeout=10)
    if error:
        assert proc.returncode == 2 and not proc.stdout and error.encode() in proc.stderr, proc.stderr
        assert b"Traceback" not in proc.stderr
    else:
        assert proc.returncode == 0 and not proc.stderr, proc.stderr
    return proc.stdout


def exercise(path):
    source = json.loads(BATCH.read_bytes())
    trace = json.loads(TRACE.read_bytes())
    plan = run("plan", BATCH)
    batch = json.loads(plan)
    assert batch.pop("revision") == trace["revision"] == sha256(
        (json.dumps(batch, indent=2, sort_keys=True) + "\n").encode()).hexdigest()
    assert len(batch["placements"]) == 6
    assert batch["placements"][0]["path"] == "Levels/VW_TEST_A/Characters/00000000-0000-4000-8000-000000000001.lsf"
    assert [q["id"] for q in batch["quests"]] == ["contact", "select", "deliver", "release", "return"]
    goal = run("goal", BATCH)
    assert goal.isascii() and b"\r" not in goal and goal.endswith(b"EXITSECTION\nENDEXITSECTION\n")
    assert goal.count(b"CharacterGameMaster(_Actor, 0)") == 6
    assert goal.count(b"CharacterUsedItem(") == 5 and goal.count(b"CharacterSawCharacter(") == 1
    assert goal.count(b"GlobalSetFlag(") == 12 and b"ShowNotification" not in goal
    for placement in batch["placements"]:
        assert goal.count(Path(placement["path"]).stem.encode()) == 1
    for result, quest in (("VWQ_R_select__right", "release"), ("VWQ_R_select__left", "deliver"),
                          ("VWQ_D_select", "return")):
        assert (f'GlobalGetFlag("{result}", 1)\nAND\nGlobalGetFlag("VWQ_D_{quest}", 0)\nTHEN').encode() in goal

    reordered = deepcopy(source)
    reordered["scenes"].reverse()
    for scene in reordered["scenes"]:
        scene["quests"].reverse()
        scene["items"] = dict(reversed(scene["items"].items()))
        for quest in scene["quests"]:
            quest["triggers"].reverse()
    path.write_text(json.dumps(reordered), encoding="utf-8")
    assert run("plan", path) == plan and run("goal", path) == goal

    left = json.loads(run("replay", BATCH, TRACE))
    assert left["seq"] == 7 and [a["seq"] for a in left["applied"]] == [2, 3, 6, 7]
    assert left["facts"] == {"contact": "present", "select": "left", "deliver": "used", "return": "closed"}
    assert run("replay", path, TRACE) == run("replay", BATCH, TRACE)
    right = deepcopy(trace)
    right["events"][2]["target"] = right["events"][-1]["target"] = "control_b"
    path.write_text(json.dumps(right), encoding="utf-8")
    result = json.loads(run("replay", BATCH, path))
    assert result["facts"] == {"contact": "present", "select": "right", "release": "used", "return": "closed"}
    assert [a["seq"] for a in result["applied"]] == [2, 3, 5, 7]

    for raw, error in [(b'{"version":1,"ver\\u0073ion":1}', "duplicate JSON key"),
                       (b"\xff", "UTF-8"), (b" " * 1048577, "1 MiB"), (b"{", "property name")]:
        path.write_bytes(raw)
        run("plan", path, error=error)
    for keys, value, error in [
        ("version", True, "integer version"), ("scenes", [], "expected 1"),
        ("scenes 0 level", "../test", "invalid level"), ("scenes 0 level", "VW_TEST_B", "duplicate level"),
        ("scenes 0 actors observer", "0" * 36, "UUID"),
        ("scenes 0 items control_a", source["scenes"][0]["actors"]["observer"], "unique canonical"),
        ("scenes 0 quests 0 id", "observer", "duplicate ID"),
        ("scenes 0 quests 0 triggers 0 target", "control_a", "wrong kind"),
        ("scenes 0 quests 1 triggers 0 target", "finish", "missing local target"),
        ("scenes 0 quests 1 triggers 0 id", "beta", "duplicate ID"),
        ("scenes 0 quests 1 triggers 0 target", "control_b", "ambiguous"),
        ("scenes 0 quests 1 triggers 0 event", "run", "unknown event"),
        ("scenes 0 quests 1 triggers 0 outcome", 'a");', "invalid identifier"),
        ("scenes 0 quests 0 command", "run", "expected exactly"),
        ("scenes 0 quests 0 requires", {"return": "*"}, "dependency cycle"),
        ("scenes 1 quests 2 requires", {"deliver": "*", "release": "*"}, "incompatible"),
        ("scenes 1 quests 2 requires", {"missing": "*"}, "missing prerequisite"),
        ("scenes 1 quests 2 requires", {"select": "other"}, "unknown outcome"),
        ("revision", "stale", "revision"), ("events 0 seq", True, "invalid sequence"),
        ("events 0 player", "gm", "invalid sequence"), ("events 0 seq", 2, "sequence gap"),
        ("events 7 player", "p2", "conflicting replay"), ("events 1 level", "VW_TEST_B", "unbound"),
        ("events 0 target", [], "unbound"), ("events 2 outcome", "right", "expected exactly"),
    ]:
        is_trace = keys.startswith(("revision", "events"))
        obj = cursor = deepcopy(trace if is_trace else source)
        *parents, last = keys.split()
        for key in parents:
            cursor = cursor[int(key) if key.isdigit() else key]
        cursor[last] = value
        path.write_text(json.dumps(obj), encoding="utf-8")
        run(*(("replay", BATCH, path) if is_trace else ("plan", path)), error=error)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="planner-") as scratch:
        exercise(Path(scratch) / "mutation.json")
    print("Synthetic batch CLI passed both routes, deterministic goal, dependency and replay checks.")
