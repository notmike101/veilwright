"""Private, referee-operated paired rehearsal. No engine, network or model calls."""
import argparse
from contextlib import closing
import json
import re
import sqlite3
import sys

import goals
import journey
import pressure
from pressure import require, WINDOWS, SEATS

HERE = goals.HERE
CAST = json.loads((HERE / "encounters.json").read_bytes())
FIELDS = {"actor", "role", "skill", "cost", "counter", "threat", "objective", "peaceful", "fallback"}
require(CAST.keys() == WINDOWS.keys())
for code, card in CAST.items():
    require(card.keys() == FIELDS and all(type(v) is str and v.strip() for v in card.values()))
    require(all(re.fullmatch("[a-z]+", card[k]) for k in ("actor", "skill")))
    require((card["actor"] == "vey") == WINDOWS[code][3])


def version():
    stamp = journey.SOURCE.copy()
    for name in ("engagement.py", "pressure.py", "encounters.json", "positions.json", "../design/inventory.json"):
        stamp.update((HERE / name).read_text(encoding="utf8").encode() + b"\0")
    return stamp.hexdigest()


def marker(code):
    require(code in WINDOWS)
    return "pressure_" + code.lower()


def active(state, code):
    """Only a candidate for staging. A referee must still confirm physical presence."""
    actor = CAST[code]["actor"]
    return actor not in state["dead"] and (actor != "vey" or state["vey"] == "active")


def terms(state, faction):
    """Only shared conditions. No case key, witness, private choice, or personal charge."""
    require(faction in pressure.FACTIONS)
    row = state["party"][faction]
    return {key: row[key] for key in ("trade", "access", "ally")}


def staging(state, code):
    """GM only. Withhold the whole proposed actor on loss or after resolution."""
    require(code in CAST)
    ledger = state["ledger"]
    card = CAST[code]
    if not active(ledger, code) or code in ledger["resolutions"]:
        return {"fallback": card["fallback"]}
    prepared = dict(card)
    if (code in state["skills"] or
            card["skill"] == "arrest" and ("clamp" in ledger["stripped"] or
                                            code == "C04" and state["skills"].get("C03") == "arrest")):
        for field in ("skill", "cost", "counter", "threat"):
            del prepared[field]
    return prepared


def replay(events):
    game = dict(journey.rehearse.start(), chapter="opening", day=1, optional={})
    opening, facts, requests, skills = [], [], {}, {}
    state = pressure.replay([])
    for number, event in enumerate(events, 1):
        require(type(event) is list and len(event) >= 4 and type(event[0]) is int and event[0] == number)
        require(all(type(x) is str and x for x in event[1:]))
        _, code, action, *args = event
        require(game["beat"] and journey.inspect(game)["scene"] == code)
        if action == "turn":
            beat, left, right = args
            require(not (set(SEATS) & state["dead"].keys()))  # Stop for a human succession ruling.
            if game["beat"] in ("r_price", "r_chest") and terms(state, "landing")["trade"] == "cash":
                require("loan" not in (left, right))
            journey.advance(game, opening, game["seq"] + 1, beat, left, right)
        elif action == "request":
            seat, control = args
            require(seat in SEATS and seat not in state["dead"] and game.get("next", {}).get(seat) != "wake")
            require(control == goals.item_id(marker(code)) and code not in state["resolutions"])
            callers = requests.setdefault(code, [])
            require(seat not in callers)
            callers.append(seat)
        elif action == "skill":
            actor, effect = args
            require(code in requests)
            actor_card = staging(dict(ledger=state, skills=skills), code)
            require(actor_card.get("actor") == actor and actor_card.get("skill") == effect)
            skills[code] = effect
        else:
            if action == "harm":
                require(len(args) == 5 and args[1] in SEATS)
                locations = game.get("next", {})
                require(locations.get(args[1]) != "wake")
                other = SEATS[1 - SEATS.index(args[1])]
                require(locations.get(other) != "wake" or args[2] == "absent")
            if action == "resolve":
                require(all(move == "away" or game.get("next", {}).get(seat) != "wake"
                            for seat, move in zip(SEATS, args)))
            if action == "resolve" and args[2:3] != ["pass"]:
                require(code in requests)
            facts.append([len(facts) + 1, code, action, *args])
            state = pressure.replay(facts)
    return dict(game=game, ledger=state, requests=requests, skills=skills, seq=len(events))


def resume(db, event=None):
    """One ordered SQLite stream pairs the journey and referee facts at every checkpoint."""
    stamp = version()
    with db:
        db.execute("BEGIN IMMEDIATE")
        tables = {t for t, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        require(tables <= {"engagement"})
        db.execute("CREATE TABLE IF NOT EXISTS engagement (seq INTEGER PRIMARY KEY, entry TEXT, edition TEXT)")
        rows = []
        for i, data, saved in db.execute("SELECT * FROM engagement ORDER BY seq"):
            require(saved == stamp and i == len(rows) + 1)
            rows.append(json.loads(data))
        if event is None:
            return replay(rows), "loaded"
        require(type(event) is list and event and type(event[0]) is int)
        if 1 <= event[0] <= len(rows) and rows[event[0]-1] == event:
            return replay(rows), "duplicate"
        result = replay(rows + [event])
        db.execute("INSERT INTO engagement VALUES (?,?,?)", (event[0], json.dumps(event), stamp))
        return result, "recorded"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", required=True)
    parser.add_argument("--append", action="store_true", help="Read one referee event from stdin")
    opt = parser.parse_args()
    try:
        with closing(sqlite3.connect(journey.path_for(opt.trial))) as db:
            result, status = resume(db, json.load(sys.stdin) if opt.append else None)
        print(json.dumps(dict(status=status, seq=result["seq"])))
    except (ValueError, sqlite3.Error, OSError):
        sys.exit("Rejected paired rehearsal. Check the edition, sequence, scene and evidence.")
