"""Compare two private editor logs with the goal and round-trip their outcomes."""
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

rows = re.findall(r'^DB_VW_A01\("([\da-f-]{36})", "VW_A01_(\w+)", "([^"]+)"\);$',
                  (here / "VW_A01.txt").read_text(encoding="utf-8"), re.M)
assert len(rows) == 3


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
        flags = re.findall(r'--> ObjectSetFlag\( (.*?VW_A01_.*?) \) \[DIV call\]', block)
        if n < responses:
            _, key, line = rows[order[n]]
            target = f"(GUIDSTRING)(CHARACTERGUID){actor}"
            assert calls == [f'{target}, (STRING)"{line}"']
            assert flags == [f'{target}, (STRING)"VW_A01_{key}", 0']
        else:
            assert not calls and not flags
    events = re.findall(r'>>> event GlobalFlagSet\("VW_A01_(\w+)"\)', data[1])
    assert events == changes
    outcome = "bar" if "GateHeld" in events else "both"
    with tempfile.TemporaryDirectory(dir=studio) as directory:
        path = Path(directory) / "trial.sqlite"
        event = (1, "steps", outcome, "p1")
        with closing(sqlite3.connect(path)) as db:
            state = record(db, *event)
        with closing(sqlite3.connect(path)) as db:
            assert record(db, *event) == {"duplicate": 1} and record(db) == state
            assert state["launch"] and state["roll"] and state["gate_held"] == ("GateHeld" in events)


check("pair.log", [0, 1, 0], 2, ["Launch", "Ledger", "Both"])
check("alternate.log", [2, 0], 1, ["Crossbar", "GateHeld", "Launch", "Ledger", "Both"])
print("Two native previews matched five uses, three targeted calls, eight flag events and two suppressed repeats.")
