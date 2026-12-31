"""Replay private editor logs and round-trip each route through the decision store."""
from contextlib import closing
from pathlib import Path
import re
import sqlite3
import tempfile

from continuity import record

here = Path(__file__).resolve().parent
studio = here.parent / ".local/studio"
if not __debug__:
    raise SystemExit("Enable assertions")

goal = (here / "VW_A01.txt").read_text(encoding="utf-8")
rows = re.findall(r'^DB_VW_A0[12]\("([\da-f-]{36})", "(VW_A0[12]_\w+)", "([^"]+)"\);$', goal, re.M)
assert len(rows) == len({row[0] for row in rows}) == 6
residents = re.findall(r'DB_VW_Resident\("([\da-f-]{36})", "(\w+)"\)', goal)
assert len(residents) == len({uid for uid, _ in residents}) == 2


def check(log, order, responses, changes):
    data = (studio / log).read_text(encoding="utf-8", errors="replace")
    data = data.rsplit('>>> event GameStarted("VW_A01", 1)', 1)
    assert len(data) == 2
    uses = re.split(r'>>> event CharacterUsedItem\(\(CHARACTERGUID\)([^,]+), \(ITEMGUID\).*?([a-f0-9-]{36})\)',
                    data[1])
    assert uses[2::3] == [rows[i][0] for i in order]
    assert len(set(uses[1::3])) == 1
    for n, (actor, block) in enumerate(zip(uses[1::3], uses[3::3], strict=True)):
        calls = re.findall(r'--> ShowNotification\( (.*?) \) \[DIV call\]', block)
        flags = re.findall(r'--> ObjectSetFlag\( (.*?VW_A0[12]_.*?) \) \[DIV call\]', block)
        if n < responses:
            _, key, line = rows[order[n]]
            target = f"(GUIDSTRING)(CHARACTERGUID){actor}"
            assert calls == [f'{target}, (STRING)"{line}"']
            assert flags == [f'{target}, (STRING)"{key}", 0']
        else:
            assert not calls and not flags
    events = re.findall(r'>>> event GlobalFlagSet\("VW_A0[12]_(\w+)"\)', data[1])
    assert events == changes
    outcome = "bar" if "GateHeld" in events else "both" if "Both" in events else "neither"
    decisions = [(1, "steps", outcome, "p1")]
    if "Entered" in events:
        for uid, name in residents:
            assert data[1].count(f'CharacterSetCustomName( (GUIDSTRING)(CHARACTERGUID)VW_{name}_{uid}, (STRING)"{name}" )') == 1
        movements = re.findall(r'>>> event StoryEvent\(.*?, "(VW_PilotSafe|VW_Brace)"\)', data[1])
        assert movements == (["VW_PilotSafe", "VW_Brace"] if outcome == "bar" else [])
        replies = re.findall(r'DisplayText\(_Keeper, "([^"]+)"\)', goal)
        assert [line in data[1] for line in replies] == [outcome == "bar", outcome != "bar"]
        decisions.append((2, "soundings", "split" if "Split" in events else "east", "p1"))
    with tempfile.TemporaryDirectory(dir=studio) as directory:
        path = Path(directory) / "trial.sqlite"
        with closing(sqlite3.connect(path)) as db:
            for event in decisions:
                state = record(db, *event)
        with closing(sqlite3.connect(path)) as db:
            for event in decisions:
                assert record(db, *event) == {"duplicate": event[0]}
            assert record(db) == state
            assert state["launch"] == ("Launch" in events) and state["roll"] == ("Ledger" in events)
            assert state["gate_held"] == ("GateHeld" in events)


check("pair.log", [0, 1, 0], 2, ["Launch", "Ledger", "Both"])
check("alternate.log", [2, 0], 1, ["Crossbar", "GateHeld", "Launch", "Ledger", "Both"])
check("sequence/route.log", [2, 3, 4, 5, 3], 4, ["Crossbar", "GateHeld", "Launch", "Ledger",
      "Both", "Entered", "West", "East", "Split", "Closed"])
check("sequence/bypass.log", [4, 5], 2, ["Entered", "East", "Closed"])
print("Four previews matched 12 uses, nine calls, three suppressed repeats and two NPC routes.")
