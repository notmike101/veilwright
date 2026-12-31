"""Private, offline paired rehearsal after A08. Never deliver a ledger to a player."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

import afternoon
import evening
import morning
import relay
import refuge
from rehearse import SEATS, path_for

# Each cut is earned by play. The morning starts only after both present seats return.
STAGES = {
    "evening": (evening, "warning", "B01"),
    "morning": (morning, "proof", "B05"),
    "relay": (relay, "rig", "B09"),
    "refuge": (refuge, "refuge", "C01"),
}
SOURCE = sha256()
for source in [__file__, *(module.__file__ for module, _, _ in STAGES.values())]:
    SOURCE.update(Path(source).read_text(encoding="utf8").encode() + b"\0")


def begin(s, name):
    s["chapter"] = name
    s[name] = {}
    s["beat"] = STAGES[name][0].FIRST


def menu(s, seat):
    if s["next"][seat] == "wake":
        return ["away"]
    if s["beat"] == "dawn":
        return ["ready"]
    return STAGES[s["chapter"]][0].menu(s, seat)


def apply(s, seq, beat, p1, p2):
    if not beat or beat != s["beat"] or seq != s["seq"] + 1:
        raise ValueError("Wrong turn")
    moves = dict(zip(SEATS, (p1, p2)))
    if any(act not in menu(s, seat) for seat, act in moves.items()):
        raise ValueError("Action unavailable")
    s["seq"] = seq
    if beat == "dawn":
        s["day"] = 2
        begin(s, "morning")
        return
    chapter = s["chapter"]
    module, slot, destination = STAGES[chapter]
    s["beat"] = module.resolve(s, moves)
    if s["beat"] is not None:
        if s["beat"] not in module.PROMPTS:
            raise ValueError("Unknown continuation")
        return
    if slot not in s["slots"]:
        raise ValueError("Incomplete cut")
    s["next"] = {seat: "wake" if where == "wake" else destination for seat, where in s["next"].items()}
    if chapter == "evening":
        s["beat"] = "dawn"
    elif chapter == "morning":
        begin(s, "relay")
    elif chapter == "relay":
        begin(s, "refuge")


def resume(db, turn=None):
    """Extend a completed trial without editing the opening or afternoon rows."""
    s, _ = afternoon.resume(db)
    if s["beat"] is not None:
        raise ValueError("Finish A08 first")
    s["day"] = 1
    begin(s, "evening")
    with db:
        db.execute("BEGIN IMMEDIATE")
        edition = SOURCE.copy()
        # Afternoon rows include the exact opening history and both earlier editions.
        previous = db.execute("SELECT seq,beat,p1,p2,edition FROM afternoon ORDER BY seq").fetchall()
        edition.update(json.dumps(previous).encode())
        digest = edition.hexdigest()
        db.execute("CREATE TABLE IF NOT EXISTS days (seq INTEGER PRIMARY KEY, beat TEXT NOT NULL,"
                   " p1 TEXT NOT NULL, p2 TEXT NOT NULL, edition TEXT NOT NULL)")
        rows = db.execute("SELECT seq,beat,p1,p2,edition FROM days ORDER BY seq").fetchall()
        for *row, saved in rows:
            if digest != saved:
                raise ValueError("Use the matching trial and edition")
            apply(s, *row)
        if turn is None:
            return s, "loaded"
        if len(turn) != 4 or type(turn[0]) is not int:
            raise ValueError("Both intentions and one sequence required")
        if any(row[:4] == turn for row in rows):
            return s, "duplicate"
        apply(s, *turn)
        db.execute("INSERT INTO days VALUES (?,?,?,?,?)", (*turn, digest))
        return s, "recorded"


def inspect(s):
    if s["beat"] is None:
        return s
    if s["beat"] == "dawn":
        scene, ask = "A12", "Stop here overnight. Check both seats and last completed jobs before resuming."
    else:
        scene, ask = STAGES[s["chapter"]][0].PROMPTS[s["beat"]]
    return dict(s, scene=scene, ask=ask, actions={seat: menu(s, seat) for seat in SEATS})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--trial", required=True)
    cli.add_argument("--record", nargs=4, metavar=("SEQ", "BEAT", "P1", "P2"))
    cli.add_argument("--gm", action="store_true")
    args = cli.parse_args()
    try:
        turn = (int(args.record[0]), *args.record[1:]) if args.record else None
        with closing(sqlite3.connect(path_for(args.trial).as_uri() + "?mode=rw", uri=True)) as db:
            state, status = resume(db, turn)
        output = dict(seq=state["seq"], status=status, complete=state["beat"] is None)
        if args.gm:
            output["gm"] = inspect(state)
        print(json.dumps(output, indent=2))
    except (ValueError, sqlite3.Error, OSError) as error:
        raise SystemExit("Check A08 completion, matching edition, sequence and both choices.") from error
