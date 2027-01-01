"""GM only. Rehearse a fresh three-day route or continue a completed days trial."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

import afternoon
import days
import finale
import impact
import invitations
import rehearse
import rise
from rehearse import SEATS, path_for

LAST = {"rise": (rise, "line", "C05"), "impact": (impact, "loss", "C09"),
        "finale": (finale, "account", None)}
SOURCE = days.SOURCE.copy()
SOURCE.update(rehearse.EDITION.encode())
for file in (__file__, afternoon.__file__, invitations.__file__, rise.__file__, impact.__file__, finale.__file__):
    SOURCE.update(Path(file).read_text(encoding="utf8").encode() + b"\0")


def menu(s, seat):
    if s["next"][seat] == "wake":
        return ["away"]
    if s["beat"] == "sunrise":
        return ["ready"]
    return LAST[s["chapter"]][0].menu(s, seat)


def begin(s, chapter):
    s[chapter] = {}
    s.update(chapter=chapter, beat=LAST[chapter][0].FIRST)


def advance(s, opening, seq, beat, p1, p2):
    if not s["beat"] or seq != s["seq"] + 1:
        raise ValueError("Trial ended or out of sequence")
    moves = dict(zip(SEATS, (p1, p2)))
    if beat in invitations.STOPS:
        invitations.take(s, beat, moves)
        s["seq"] = seq
        return
    if beat != s["beat"] or s.get("detour"):
        raise ValueError("Finish the current exchange")
    chapter = s["chapter"]
    if chapter == "opening":
        # Reuse the original cut initialization without editing either historical edition.
        opening.append((len(opening) + 1, beat, p1, p2, rehearse.EDITION))
        rehearse.apply(s, seq, beat, p1, p2)
        if s["beat"] is None and set(s["next"].values()) != {"wake"}:
            with closing(sqlite3.connect(":memory:")) as scratch:
                rehearse.record(scratch)
                scratch.executemany("INSERT INTO rounds VALUES (?,?,?,?,?)", opening)
                scratch.commit()
                state, _ = afternoon.resume(scratch)
            state.pop("heard")  # Compact scratch ordinals exclude the detour turns.
            s.update(state, chapter="afternoon", seq=seq)
            s.pop("position")
            s.pop("exchange", None)
    elif chapter == "afternoon":
        afternoon.apply(s, seq, beat, p1, p2)
        if s["beat"] is None:
            days.begin(s, "evening")
    elif chapter in days.STAGES:
        days.apply(s, seq, beat, p1, p2)
        if beat == "r_path":
            cart = s["optional"].get("X03", {}).get("cart")
            if cart == "household" or (cart == "crew" and s["relay"]["east"]):
                s["relay"]["provisions"] = dict(recipient=cart, portions=8)
        if beat == "r_hearth" and s["relay"].get("provisions", {}).get("recipient") == "crew":
            s["relay"]["replacement"] = s["relay"]["dinner_lost"]
        if s["beat"] is None:
            s.update(chapter="overnight", beat="sunrise")
    else:
        if any(act not in menu(s, seat) for seat, act in moves.items()):
            raise ValueError("Action unavailable")
        s["seq"] = seq
        if beat == "sunrise":
            s["day"] = 3
            begin(s, "rise")
            return
        module, slot, destination = LAST[chapter]
        s["beat"] = module.resolve(s, moves)
        if s["beat"] is not None:
            if s["beat"] not in module.PROMPTS:
                raise ValueError("Unknown continuation")
            return
        if slot not in s["slots"]:
            raise ValueError("Incomplete cut")
        s["next"] = {seat: "wake" if where == "wake" else destination for seat, where in s["next"].items()}
        if destination:
            begin(s, "impact" if chapter == "rise" else "finale")


def inspect(s):
    if not s["beat"]:
        return s
    options = invitations.offers(s)
    if s.get("detour"):
        return dict(s, scene=s["detour"], invitations=options)
    if s["chapter"] == "opening":
        view = rehearse.inspect(s)
    elif s["chapter"] in days.STAGES:
        view = days.inspect(s)
    else:
        if s["beat"] == "sunrise":
            scene, ask = "B12", "Stop overnight. Confirm both present seats before advancing."
        else:
            book = afternoon if s["chapter"] == "afternoon" else LAST[s["chapter"]][0]
            scene, ask = book.PROMPTS[s["beat"]]
        choices = afternoon.menu if s["chapter"] == "afternoon" else menu
        view = dict(s, scene=scene, ask=ask, actions={seat: choices(s, seat) for seat in SEATS})
    return dict(view, invitations=options)


def resume(db, turn=None):
    tables = {t for t, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    edition = SOURCE.copy()
    if "days" in tables:
        s, _ = days.resume(db)
        if s["beat"] is not None:
            raise ValueError("Finish B12 first")
        previous = db.execute("SELECT * FROM days ORDER BY seq").fetchall()
        edition.update(json.dumps(previous).encode())
        s.update(chapter="overnight", beat="sunrise", optional={})
    elif tables - {"journey"}:
        raise ValueError("Use a new trial or a completed days ledger")
    else:
        s = dict(rehearse.start(), chapter="opening", day=1, optional={})
    digest = edition.hexdigest()
    opening = []
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS journey (seq INTEGER PRIMARY KEY, beat TEXT NOT NULL,"
                   " p1 TEXT NOT NULL, p2 TEXT NOT NULL, edition TEXT NOT NULL)")
        rows = db.execute("SELECT seq,beat,p1,p2,edition FROM journey ORDER BY seq").fetchall()
        for *row, saved in rows:
            if saved != digest:
                raise ValueError("Use the matching source and earlier decisions")
            advance(s, opening, *row)
        if turn is None:
            return s, "loaded"
        if len(turn) != 4 or type(turn[0]) is not int:
            raise ValueError("Need paired intentions and one sequence")
        if any(row[:4] == turn for row in rows):
            return s, "duplicate"
        advance(s, opening, *turn)
        db.execute("INSERT INTO journey VALUES (?,?,?,?,?)", (*turn, digest))
        return s, "recorded"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--trial", required=True)
    cli.add_argument("--record", nargs=4, metavar=("SEQ", "BEAT", "P1", "P2"))
    cli.add_argument("--gm", action="store_true")
    args = cli.parse_args()
    try:
        turn = (int(args.record[0]), *args.record[1:]) if args.record else None
        with closing(sqlite3.connect(path_for(args.trial))) as db:
            state, status = resume(db, turn)
        output = dict(seq=state["seq"], status=status, complete="account" in state["slots"],
                      stopped=state["beat"] is None)
        if args.gm:
            output["gm"] = inspect(state)
        print(json.dumps(output, indent=2))
    except (ValueError, sqlite3.Error, OSError) as error:
        raise SystemExit("Check trial, edition, current exchange and both intentions.") from error
