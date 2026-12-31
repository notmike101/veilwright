"""GM-only opening rehearsal. One local referee commits both intentions together."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3

HERE = Path(__file__).resolve().parent
FLOW = json.loads((HERE / "flow.json").read_text(encoding="utf8"))
BEATS = FLOW["beats"]
SEATS = ("p1", "p2")
# A modified script or menu needs a fresh trial, never a silent reinterpretation.
EDITION = sha256((Path(__file__).read_text(encoding="utf8") +
                  json.dumps(FLOW, sort_keys=True)).encode()).hexdigest()


def start():
    return dict(beat="parts", seq=0, position=dict.fromkeys(SEATS, "apron"),
                trials=[], calls=[], heard=[], opened=False, available=True,
                holder="sol", slots={}, seen={seat: [] for seat in SEATS})


def menu(s, seat):
    """Restrict actions to the seat's own reach, prior custody and actual equipment."""
    beat = s["beat"]
    pos = s["position"][seat]
    at = BEATS[beat]["at"]
    choices = list(at)
    if beat == "drop":
        return [a for a, mark in at.items() if pos == "stage" or mark in (None, pos, "stage")]
    if beat == "snag":
        if pos not in ("shelf", "drum", "fork"):
            return ["wait"]
        choices = [a for a, mark in at.items() if mark in (None, pos)]
        if pos == "drum":
            choices = ["wedge", "wait"] if s["broken"] else ["brake", "smash", "wait"]
        if pos == "shelf" and s["west_disarmed"]:
            choices.remove("throw")
        if pos != "fork" and not s["barred"]:
            choices.append("advance")
    if beat == "table":
        choices.remove("last" if s["available"] else "patch")
    if beat == "custody":
        if s["holder"] == "sol":
            return ["snatch", "pass"]
        if s["holder"] != seat:
            return ["pass"]
        choices.remove("snatch")
    return choices


def one_claim(moves):
    claims = [(seat, act) for seat, act in moves.items() if act != "pass"]
    if len(claims) > 1:
        raise ValueError("Resolve competing claims before recording")
    return claims[0] if claims else (None, "pass")


def listen(s, words, audience):
    s["heard"].append(dict(seq=s["seq"], words=words, listeners=audience))


def lost_coil(s):
    s.update(hand="hurt", lead="stamp", rope={"company": 1, "lost": 1, "cleat": 0},
             short="lost", masks="withdrew", barred=False)
    return "sight"


def resolve(s, moves):
    """Resolve one shared interval. No output, timers or effects outside this state."""
    actions = set(moves.values())
    beat = s["beat"]
    if beat == "parts":
        s["parts"] = moves
        return "lift"
    if beat == "lift":
        s["exchange"] = 0
        s["wrist_hurt"] = False
        s["bank_broken"] = False
        for seat, act in moves.items():
            s["seen"][seat].append({"below": "tipping", "stop": "tipping", "west": "loop",
                                    "east": "cut_end", "seam": "stitches"}[act])
        if "stop" in actions:
            s.update(lift="stopped", pots="safe", cloth="intact")
            return "shadow"
        return "drop"
    if beat == "drop":
        s["exchange"] += 1
        caught = bool({"brace", "lower"} & actions)
        saved = caught or bool({"pull", "rip"} & actions)
        if not saved and s["exchange"] < 3:
            return "drop"
        s.update(lift="caught" if caught else "fell", wrist_hurt=not saved,
                 bank_broken=not caught, pots="safe" if caught else "spilled",
                 cloth="torn" if "rip" in actions else "intact",
                 breakfast="lost" if not caught else "kept")
        return "find"
    if beat == "shadow":
        success = actions == {"screens", "lamp"}
        s.update(children_invited="invite" in actions,
                 shadow="giant" if success else "declined" if actions == {"pass"} else "visible",
                 breakfast="earned" if success else "unearned")
        return "find"
    if beat == "find":
        seat, act = one_claim(moves)
        listen(s, "Wrong foot, love.", list(SEATS))
        if act == "carry":
            s["holder"] = seat
        if act == "remove":
            s.update(holder="courier", available=False)
        return "approach"
    if beat == "approach":
        s.update(exchange=0, broken=False, west_disarmed=False, barred=False)
        for seat, act in moves.items():
            if act != "pass":
                s["seen"][seat].append("prints" if act == "climb" else "snag")
        if actions != {"pass"}:
            return "snag"
        return lost_coil(s)
    if beat == "snag":
        if "smash" in actions and "brake" in actions:
            raise ValueError("Resolve incompatible treadle uses")
        s["exchange"] += 1
        if "smash" in actions:
            s["broken"] = True
        if "throw" in actions:
            s["west_disarmed"] = True
        s["barred"] = not (s["west_disarmed"] or s["broken"])
        if actions & {"signal", "brake", "wedge", "free"}:
            s.update(hand="free", lead="cleat", short="company", barred=False,
                     masks="yield" if s["broken"] or s["west_disarmed"] else "stand_down")
            if s["exchange"] == 1 and s["masks"] == "stand_down":
                return "paint"
            return "divide"
        if s["exchange"] < 3:
            return "snag"
        return lost_coil(s)
    if beat == "paint":
        s["dye"] = ("salvaged" if actions == {"guide", "pan"} else
                    "blocked" if "chalk" in actions else "streaked")
        if s["dye"] == "salvaged":
            s["signature"] = [seat for seat in SEATS if s["parts"][seat] == "thunder"]
        return "divide"
    if beat == "divide":
        offers = actions - {"pass"}
        if len(offers) > 1:
            raise ValueError("Settle the competing allocations")
        plan = next(iter(offers), "company")
        sent = {"company": 0, "splice": 1, "credit": 2}[plan]
        s.update(rope={"company": 2 - sent, "lost": 0, "cleat": sent},
                 splice=plan == "splice", credit=plan == "credit")
        return "sight"
    if beat == "sight":
        for seat, act in moves.items():
            if act == "heels":
                s["seen"][seat] += ["inlet", "flat_ring", "bay_hidden"]
            elif act == "post":
                s["seen"][seat] += ["upstream", "catch_rack", "inlet_hidden"]
        return "rig"
    if beat == "rig":
        if actions != {"pass"}:
            clear = actions == {"braid", "tar"}
            s["trials"].append(dict(cords=moves, clear=clear, scarf="tassel" in actions,
                                    tree="braid" in actions, jam="tar" in actions and not clear))
            if len(s["trials"]) == 1 and not clear:
                return "rig"
        return "slot"
    if beat == "slot":
        if "call" in actions and actions & {"open", "cover"}:
            receiver = next(p for p in SEATS if moves[p] != "call")
            s["calls"].append(dict(receiver=receiver, result="words" if "open" in actions else "cue"))
            if len(s["calls"]) == 1:
                return "slot"
        return "visit"
    if beat == "visit":
        s.update(crew_admitted=actions != {"pass"}, dusk_offer="press" not in actions,
                 lesson="teach" in actions and "press" not in actions)
        return "table"
    if beat == "table":
        s.update(request_heard="ask" in actions, patch_identified="patch" in actions,
                 size_only="last" in actions, comparisons=[])
        return "trial" if s["available"] else "depart"
    if beat == "trial":
        if "tap" in actions:
            if "lift" in actions:
                s["comparisons"].append("hiss")
            else:
                s["comparisons"].append("answer")
                answer(s, list(SEATS))
            if len(s["comparisons"]) == 1:
                return "trial"
        return "hearing"
    if beat == "hearing":
        if actions == {"invite"}:
            s["opened"] = True
            answer(s, [*SEATS, "sol", "company"])
        return "custody"
    if beat == "custody":
        seat, act = one_claim(moves)
        if act == "return":
            s["holder"] = "sol"
        if act == "snatch":
            s.update(holder=seat, witness="sol", return_requested=True)
        if act in ("remove", "destroy"):
            s.update(available=False, holder="courier" if act == "remove" else None)
        return "depart"
    if beat == "depart":
        s["slots"][FLOW["slot"]] = "lost" if not s["available"] else "shared" if s["opened"] else "held"
        s["next"] = {seat: {"yard": "A05", "inlet": "A07", "leave": "wake"}[act]
                     for seat, act in moves.items()}
        return None
    raise ValueError("Unknown beat")


def answer(s, listeners):
    words = ["You've put me after the comic again.", "Make me light!", "Wait till I've finished chewing."]
    listen(s, words[len(s["heard"]) - 1], listeners)


def apply(s, seq, beat, first, second):
    if seq != s["seq"] + 1 or not beat or beat != s["beat"]:
        raise ValueError("Check sequence and current beat")
    moves = dict(zip(SEATS, (first, second)))
    if any(act not in menu(s, seat) for seat, act in moves.items()):
        raise ValueError("Invalid or unreachable action")
    s["seq"] = seq
    for seat, act in moves.items():
        mark = BEATS[beat]["at"][act]
        if mark is not None:
            s["position"][seat] = "wardrobe" if mark == "shoe" else mark
    s["beat"] = resolve(s, moves)


def record(db, pair=None):
    """One referee, two seat columns. Rebuild before accepting even an exact retry."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS rounds (seq INTEGER PRIMARY KEY, beat TEXT NOT NULL,"
                   " p1 TEXT NOT NULL, p2 TEXT NOT NULL, edition TEXT NOT NULL)")
        s = start()
        rows = db.execute("SELECT seq,beat,p1,p2,edition FROM rounds ORDER BY seq").fetchall()
        for *row, edition in rows:
            if edition != EDITION:
                raise ValueError("Use the matching edition")
            apply(s, *row)
        if pair is not None:
            if len(pair) != 4 or type(pair[0]) is not int:
                raise ValueError("Both seats and one sequence are required")
            if any(row[:4] == pair for row in rows):
                return s, "duplicate"
            apply(s, *pair)
            db.execute("INSERT INTO rounds VALUES (?,?,?,?,?)", (*pair, EDITION))
        return s, "recorded" if pair else "loaded"


def inspect(s):
    if not s["beat"]:
        return s
    spec = BEATS[s["beat"]]
    view = dict(s, scene=spec["scene"], ask=spec["ask"],
                actions={seat: menu(s, seat) for seat in SEATS})
    if "warning" in spec:
        view["warning"] = spec["warning"][s["exchange"]]
    return view


def path_for(trial):
    if not re.fullmatch("[a-z][a-z0-9-]{0,23}", trial):
        raise ValueError("Use a short lowercase trial ID")
    private = HERE.parents[1] / ".local"
    folder = private / "flow"
    path = folder / f"trial-{trial}.sqlite"
    for entry in (private, folder, path):
        if entry.is_symlink() or entry.is_junction():
            raise ValueError("Use physical project storage")
    folder.mkdir(parents=True, exist_ok=True)
    return path


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--trial", required=True)
    cli.add_argument("--record", nargs=4, metavar=("SEQ", "BEAT", "P1", "P2"))
    cli.add_argument("--gm", action="store_true", help="Print private GM-only notes and legal moves")
    args = cli.parse_args()
    try:
        pair = None
        if args.record:
            pair = (int(args.record[0]), *args.record[1:])
        with closing(sqlite3.connect(path_for(args.trial))) as db:
            state, status = record(db, pair)
        output = dict(seq=state["seq"], status=status, complete=state["beat"] is None)
        if args.gm:
            output["gm"] = inspect(state)
        print(json.dumps(output, indent=2))
    except (ValueError, sqlite3.Error, OSError) as error:
        raise SystemExit("Could not apply paired turn. Check trial, edition and legal choices.") from error
