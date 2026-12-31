"""Private, two-seat A05–08 rehearsal on a completed opening trial."""
from contextlib import closing
from hashlib import sha256
import argparse
import json
from pathlib import Path
import sqlite3

from rehearse import SEATS, path_for, record

PROMPTS = {
    "change": ("A05", "One scale. Seven wakes and a cake, or eight after an hour at the beam? Carry orders for a pot instead."),
    "board": ("A05", "Twelve singles, eight hooked doubles and a plain double. Who still needs a bed? A clerk offers meals for names."),
    "delivery": ("A05", "Ask for an introduction, take the kitchen errand or follow the mark on the returned lids."),
    "shelf": ("A06", "A lid scrapes under the stones. Leave it in view with empty hands. Who can see the receiver?"),
    "cord": ("A06", "Will you wait where you are if I tell you to? Each visitor answers separately."),
    "trail": ("A06", "The clerk saw a face, not a destination. Draw him off, take the public path or lead him to the doors?"),
    "wash": ("A07", "The line rides on stone. Take strain and protect it in the same wash. Call for help from inside if invited."),
    "door": ("A07", "Who needs an unseen route? Who needs tools? Seek permission at one door or stay outside."),
    "claim": ("A08", "The mark is on the blade. The handles belong to the workers. Seek a witnessed settlement or face a search."),
    "bench": ("A08", "Keep four working saws. P1 serves wet wood then marquetry. P2 serves a pair without a setting iron then a generalist. Return one of each specialty and two general blades."),
    "search": ("A08", "The carrier pins a pack. The runner heads for the blind turn. Screen a partner, tip a bundle or concede the view."),
    "terms": ("A08", "Which household agreed in confidence? Record only an actual agreement. A public disclosure cannot be withdrawn."),
}
OPTIONS = {
    "change": "cake beam orders",
    "board": "plain hooked single question turn",
    "delivery": "intro errand mark",
    "shelf": "lid parasol wages wait",
    "cord": "promise decline",
    "trail": "decoy direct",
    "wash": "strain apron ballast line",
    "door": "west east",
    "claim": "sample compare guarantee contest divide",
    "search": "screen disarm tip",
}


def menu(s, seat):
    beat = s["beat"]
    route = s["next"][seat]
    if route == "wake":
        return ["away"]
    if PROMPTS[beat][0] in ("A05", "A06") and route == "A07":
        return ["observe"]
    if beat == "bench":
        if seat == "p1":
            return ["coarse-setfine", "coarse-fine", "coarse-borrow", "contest"]
        return ["setgeneral-general", "setfine-general", "general-general", "contest"]
    if beat == "terms":
        return [*s["contacts"][seat], "disclose", "pass"]
    choices = OPTIONS[beat].split()
    if beat == "board" and seat == s["mill_hour"] and set(s["next"].values()) == {"A05"}:
        return ["grind"]
    if beat == "delivery" and s["names_disclosed"]:
        choices.remove("intro")
    if beat == "wash":
        if not s["rope"]["cleat"]:
            choices.remove("line")
        if seat in s["invited"]:
            choices.append("call")
    if beat == "door" and seat not in s["invited"]:
        return ["observe", "pass"]
    if beat == "search" and s["tipped"]:
        choices.remove("tip")
    if beat == "claim":
        if not s["contacts"][seat]:
            choices.remove("sample")
        if not any(s["contacts"].values()):
            choices.remove("contest")
        missing = s["case_overboard"] and not s["case_recovered"]
        if missing:
            choices.append("recover")
        if missing or not all(s["contacts"].values()):
            choices.remove("divide")
    return choices + ["pass"]


def apply(s, seq, beat, p1, p2):
    if not beat or beat != s["beat"] or seq != s["seq"] + 1:
        raise ValueError("Wrong sequence or beat")
    moves = dict(zip(SEATS, (p1, p2)))
    if any(act not in menu(s, seat) for seat, act in moves.items()):
        raise ValueError("Out of reach")
    s["seq"] = seq
    s["beat"] = resolve(s, beat, moves)


def resolve(s, beat, moves):
    actions = set(moves.values())
    if beat == "change":
        spending = [p for p in SEATS if moves[p] in ("cake", "beam")]
        if len(spending) > 1:
            raise ValueError("One shared scale")
        s.update(wakes=8 if "beam" in actions else 7 if "cake" in actions else 0,
                 mill_hour=spending[0] if "beam" in actions else None,
                 cake="cake" in actions, borrowed_pot="orders" in actions)
        return "board"
    if beat == "board":
        s["names_disclosed"] = "turn" in actions
        for seat, move in moves.items():
            if move in ("plain", "hooked", "single"):
                s["seen"][seat].append({"plain": "bed_reserved", "hooked": "eight_left", "single": "bench_meal"}[move])
            if move == "question":
                s["seen"][seat].append("advance_disputed")
        return "delivery"
    if beat == "delivery":
        s.update(leads=moves, exchange=0)
        return "shelf"
    if beat == "shelf":
        s["exchange"] += 1
        if "lid" in actions:
            s["description"] = s["exchange"] != 2 and not actions.intersection(("parasol", "wages"))
            return "cord"
        if s["exchange"] < 3 and "wait" in actions:
            return "shelf"
        return "wash"
    if beat == "cord":
        s["invited"] = [p for p in SEATS if moves[p] == "promise"]
        return "trail" if s["description"] else "wash"
    if beat == "trail":
        if "direct" in actions and "decoy" not in actions:
            s["located"].append("clerk")
        return "wash"
    if beat == "wash":
        s["wash"] += 1
        repairs = actions.intersection(("apron", "ballast", "line"))
        if len(repairs) > 1:
            raise ValueError("Agree on the one repair")
        if "call" in actions and not repairs:
            repairs.add("apron")
        if repairs and actions.intersection(("strain", "call")):
            s["secured"] = repairs.pop()
            if s["secured"] == "line":
                s["rope"]["cleat"] -= 1
                s["rope"]["floor"] = 1
            return "door"
        if s["wash"] == 1:
            return "wash"
        s["case_overboard"] = True
        return "door"
    if beat == "door":
        for seat, door in moves.items():
            if door in ("east", "west"):
                s["contacts"][seat].append(door)
                s["seen"][seat].append("tools" if door == "east" else "unseen_route")
            elif door == "observe":
                s["seen"][seat].append("frames_and_fire")
        return "claim"
    if beat == "claim":
        if "recover" in actions:
            if actions - {"recover", "pass", "away"}:
                raise ValueError("Finish recovery before negotiating")
            s["case_recovered"] = True
            return "claim"
        if "divide" in actions:
            if actions != {"divide"}:
                raise ValueError("Both must take the bench")
            s["divisions"] = []
            return "bench"
        if "contest" in actions and "guarantee" in actions:
            raise ValueError("Settle competing offers")
        if "guarantee" in actions or actions == {"sample", "compare"}:
            s["settlement"] = "guarantee" if "guarantee" in actions else "neutral_inspection"
            return "terms"
        if "contest" in actions:
            s["settlement"] = "buyer_lost"
            return "terms"
        s.update(runner=0, tipped=False)
        return "search"
    if beat == "bench":
        if "contest" in actions:
            s["settlement"] = "buyer_lost"
            return "terms"
        # Exactly one set general must go to the third pair. A second fine would
        # leave the claimant without a fine blade, even with a loaned iron.
        works = moves["p2"] == "setgeneral-general" and moves["p1"] != "coarse-fine"
        s["divisions"].append(dict(allocations=moves, works=works))
        if not works:
            return "bench"
        s["settlement"] = "four_with_guarantor"
        s["iron_loan"] = moves["p1"] == "coarse-borrow"
        return "terms"
    if beat == "search":
        if actions == {"screen", "disarm"}:
            s["settlement"] = "yielded"
            return "terms"
        if "tip" in actions:
            s["tipped"] = True
            return "search"
        s["runner"] += 1
        if s["runner"] < 3:
            return "search"
        s["located"].append("runner")
        return "terms"
    if beat == "terms":
        s["agreements"] = {p: door for p, door in moves.items() if door in ("east", "west")}
        if "disclose" in actions:
            s["located"].append("public")
        s["next"] = {seat: "wake" if route == "wake" else "A09" for seat, route in s["next"].items()}
        s["slots"]["shelter"] = "exposed" if s["located"] else "trusted" if s["agreements"] else "hidden"
        return None
    raise ValueError("Unknown beat")


def resume(db, turn=None):
    """A second ledger in the same local trial, bound to its exact opening choices."""
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='rounds'").fetchone():
        raise ValueError("Missing opening")
    s, _ = record(db)
    if s["beat"] is not None:
        raise ValueError("Finish the opening first")
    if set(s["next"].values()) == {"wake"}:
        raise ValueError("Use the unattended calendar")
    opening = db.execute("SELECT seq,beat,p1,p2,edition FROM rounds ORDER BY seq").fetchall()
    edition = sha256((Path(__file__).read_text(encoding="utf8") + json.dumps(opening)).encode()).hexdigest()
    s["opening_position"] = s.pop("position")
    s.pop("exchange", None)
    s.update(beat="change" if "A05" in s["next"].values() else "wash",
             wash=0, secured=None, case_overboard=False, case_recovered=False,
             contacts={p: [] for p in SEATS},
             invited=[], located=[], description=False, residents={"east": 4, "west": 4})
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS afternoon (seq INTEGER PRIMARY KEY, beat TEXT NOT NULL,"
                   " p1 TEXT NOT NULL, p2 TEXT NOT NULL, edition TEXT NOT NULL)")
        rows = db.execute("SELECT seq,beat,p1,p2,edition FROM afternoon ORDER BY seq").fetchall()
        for *row, saved in rows:
            if edition != saved:
                raise ValueError("Use the matching trial and edition")
            apply(s, *row)
        if turn is None:
            return s, "loaded"
        if len(turn) != 4 or type(turn[0]) is not int:
            raise ValueError("Expected both seats")
        if any(row[:4] == turn for row in rows):
            return s, "duplicate"
        apply(s, *turn)
        db.execute("INSERT INTO afternoon VALUES (?,?,?,?,?)", (*turn, edition))
        return s, "recorded"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--trial", required=True)
    cli.add_argument("--record", nargs=4, metavar=("SEQ", "BEAT", "P1", "P2"))
    cli.add_argument("--gm", action="store_true")
    args = cli.parse_args()
    try:
        path = path_for(args.trial)
        turn = (int(args.record[0]), *args.record[1:]) if args.record else None
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as db:
            state, status = resume(db, turn)
        output = dict(seq=state["seq"], status=status, complete=state["beat"] is None)
        if args.gm:
            output["gm"] = state
            if state["beat"]:
                state["scene"], state["ask"] = PROMPTS[state["beat"]]
                state["actions"] = {seat: menu(state, seat) for seat in SEATS}
        print(json.dumps(output, indent=2))
    except (ValueError, sqlite3.Error, OSError) as error:
        raise SystemExit("Check completed trial, route, edition and both choices.") from error
