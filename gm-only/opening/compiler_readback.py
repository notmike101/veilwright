"""Check detached text evidence for the expanded candidate. Never open a story binary."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import time
from uuid import UUID

MANIFEST = "fa1bf5cbfe61ac75d188fbee3528862a0d2e142f299fe2b453bf2c95c82a1800"
GOAL = "b1cca183cf3bd4d568fd98008c592f70bcfa760dc862fe5f2de1a7146ab17ba8"
BINDINGS = "2705689695fe8556dd2c0c887838c2984b6c6c5796f4f74781116e5718607791"
RULES = "dc92636d2eb0e0b662d79d12d21ab8e5b8af3f7b7ec2ab7af050c35670916e4e"
KB = "81f6b66bf67a58c60a08cb8ea82a734f995ba9a7f03453579845bfee8ea2f97b"
LEVEL = "VW_All52"
MODULE = dict(name="VW52Trial", uuid="34b874c9-554b-4ffc-9142-f422a6bacfde", version=268435456)
MODULE["folder"] = MODULE["name"] + "_" + MODULE["uuid"]
VARIABLES = {"(CHARACTERGUID)_Var1": "_Actor", "(ITEMGUID)_Var2": "_Prop",
             "_Var1": "_Actor", "_Var2": "_Prop", "_Var3": "_ID"}
TOKEN = re.compile(r'"[^"]*"|\(CHARACTERGUID\)_Var1\b|\(ITEMGUID\)_Var2\b|\b_Var[123]\b')
SUMMARY = "0 error(s), 0 warning(s). Compilation ended."


class Rejected(ValueError):
    """Safe failure category without captured text or local paths."""


def require(ok, reason):
    if not ok:
        raise Rejected(reason)


def unique(pairs):
    out = dict(pairs)
    require(len(out) == len(pairs), "Duplicate JSON field")
    return out


def digest(data):
    return hashlib.sha256(data).hexdigest()


def rows(text):
    return [line.strip(" \t") for line in text.replace("\r\n", "\n").split("\n") if line.strip(" \t")]


def source(manifest):
    data = manifest.read_bytes()
    require(digest(data) == MANIFEST, "Unexpected source manifest")
    plan = json.loads(data, object_pairs_hook=unique)
    name = f"Story/RawFiles/Goals/{LEVEL}.txt"
    raw = (manifest.parent / name).read_bytes()
    require(plan["level"] == LEVEL and plan["sha256"][name] == digest(raw) == GOAL, "Wrong raw goal")
    script = rows(raw.decode("ascii"))
    kb = script[script.index("KBSECTION") + 1:script.index("EXITSECTION")]
    start = kb.index("PROC") + 3
    bindings, rules = kb[start:start + 369], kb[start + 369:]
    for section, pin in ((bindings, BINDINGS), (rules, RULES), (kb, KB)):
        require(digest("\n".join(section).encode("ascii")) == pin, "Ordered source digest mismatch")
    found = re.findall(r'DB_VW_Open_Key\("([0-9a-f-]+)", "(\w+)"\);', "\n".join(bindings))
    uses = re.findall(r'DB_VW_Open_Key\(_ID, "(\w+)"\)', "\n".join(rules))
    require(len(set(found)) == 369 and sorted(found) == sorted(
        (row["id"], row["key"]) for row in plan["placements"]), "Binding mismatch")
    require(len(uses) == plan["uses"] == 1445 and set(uses) == set(dict(found).values()),
            "Use mismatch")
    return script, kb


def check_text(script, kb, generated, exported, log):
    # Same empty INIT/EXIT contract as preparation.ps1, scoped to this exact goal ID.
    title = r'Goal\((\d+)\)\.Title\("VW_All52"\);'
    require(not re.search(r'\.Title\("(?:VW_Opening|VW_A01|VW_Days12|VW_Days123|VW_Day01|VeilwrightProbe)"\)',
                          generated), "Foreign trial goal")
    require(len(re.findall(r'\.Title\(\s*"VW_All52"\s*\)', generated)) == 1, "Goal count")
    match = re.search(title + r'\s*Goal\(\1\)\s*\{\s*INIT\s*\{\s*\}\s*KB\s*\{([^{}]*)\}'
                      r'\s*EXIT\s*\{\s*\}\s*\}', generated)
    require(match and rows(match[2]) == kb, "Generated KB mismatch")
    require(len(re.findall(r'\bGoal\(' + match[1] + r'\)\s*\{', generated)) == 1, "Duplicate goal ID")
    # MakeScript names compiler variables. Keep all quoted notification text byte-exact.
    normalized = TOKEN.sub(lambda m: VARIABLES.get(m[0], m[0]), exported)
    require(rows(normalized) == script, "Exported script mismatch")
    require(log.count('SetGoalTitle("VW_All52")') == 1 and log.count("Compilation ended.") == 1
            and rows(log).count(SUMMARY) == 1, "Missing or ambiguous clean compilation")
    require(rows(log.split(SUMMARY, 1)[1]) in ([], ["=== DEBUG HOOK 7 Logging ===",
                                                     "=== DEBUG HOOK 7 Logging End ==="]),
            "Unexpected trailing log output")
    # The compiler traces a variable literally named Error.
    traces = {'>>> call SetVariableType("Error, 4")', '>>> call CreateVariable("Error")'}
    other = "\n".join(line for line in log.replace("\r\n", "\n").split("\n") if line not in traces)
    other = other.replace(SUMMARY, "")
    require(not re.search(r'\b(?:warnings?|errors?|fatal|exception)\b', other, re.I),
            "Unexpected diagnostic")


def verify(manifest, receipt, run, trigger_ns, *, synthetic=False):
    script, kb = source(manifest)
    evidence = json.loads(receipt.read_bytes(), object_pairs_hook=unique)
    kind = "synthetic" if synthetic else "detached"
    require(evidence["kind"] == kind and str(UUID(run)) == run == evidence["run"], "Wrong run or mode")
    require(evidence["module"] == MODULE and type(evidence["module"]["version"]) is int
            and evidence["dependencies"] == [MODULE] and type(evidence["dependencies"][0]["version"]) is int
            and evidence["goals"] == [LEVEL] and evidence["goal_sha256"] == GOAL,
            "Module, target goal or dependency mismatch")
    observed, copied = evidence["observed_ns"], evidence["copied_ns"]
    require(all(type(t) is int for t in (trigger_ns, observed, copied, evidence["trigger_ns"]))
            and evidence["trigger_ns"] == trigger_ns and 0 < trigger_ns < observed <= copied <= time.time_ns(),
            "Invalid capture window")
    records = evidence["outputs"]
    require(records.keys() == {"generated", "binary", "log"}, "Missing or unexpected outputs")
    for entry in records.values():
        require(type(entry["write_ns"]) is int and trigger_ns < entry["write_ns"] <= observed
                and type(entry["bytes"]) is int and entry["bytes"] > 0
                and re.fullmatch("[0-9a-f]{64}", entry["sha256"]), "Stale or invalid output")
    binary = records["binary"]
    require(binary["write_ns"] >= records["generated"]["write_ns"] and binary["bytes"] > 326
            and binary["sha256"] != "0" * 64
            and binary["sha256"] == evidence["export"]["from_sha256"]
            and binary["sha256"] not in {
                "6eb3822e9cdef365ca066696380f097d02802b7aef20801f3442576bb2ef3ca9",
                "a08b18a627d88af174fb7df2fad645ee09eef6c6c0ccba0f4884c8d9abaeead9"},
            "Stale, incomplete or unrelated binary receipt")

    def read(name, record):
        data = (receipt.parent / name).read_bytes()
        require(len(data) == record["bytes"] and digest(data) == record["sha256"], "Evidence digest mismatch")
        return data.decode("utf-8-sig")

    check_text(script, kb, read("generated.div", records["generated"]),
               read("export.txt", evidence["export"]), read("Log.txt", records["log"]))
    return f"{kind} text evidence consistent: 369 bindings, 1445 uses. Binary not inspected."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--run", required=True)
    parser.add_argument("--trigger-ns", type=int, required=True)
    parser.add_argument("--synthetic", action="store_true")
    args = parser.parse_args()
    try:
        print(verify(args.manifest, args.receipt, args.run, args.trigger_ns, synthetic=args.synthetic))
    except Rejected as failure:
        parser.exit(1, f"Rejected: {failure}.\n")
    except (OSError, KeyError, ValueError, TypeError, AttributeError, IndexError):
        parser.exit(1, "Rejected incomplete or inconsistent compiler evidence.\n")
