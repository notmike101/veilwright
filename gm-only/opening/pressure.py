"""GM-only replay of adjudicated facts. Separate from the native interaction plan."""
import json
from pathlib import Path
import sys

BOOK = json.loads((Path(__file__).resolve().parents[1] / "design/inventory.json").read_bytes())
SCENES = {s["id"]: s for s in BOOK["scenes"]}
WINDOWS = BOOK["pressure"]
SEATS = ("p1", "p2")
FACTIONS = ("company", "landing", "households", "workers")


def require(ok):
    if not ok:
        raise ValueError("Contradictory or incomplete referee record")


def replay(events):
    """Replay a private JSON array. Reject the whole record on impossible transitions."""
    require(type(events) is list)
    past, cases, dead, stripped = {}, {}, {}, {}
    vey = "active"
    day = 1
    for seq, event in enumerate(events, 1):
        require(type(event) is list and len(event) >= 3 and type(event[0]) is int and event[0] == seq)
        require(all(type(v) is str and v and v == v.strip() and (v == v.casefold() or v in SCENES) for v in event[1:]))
        _, scene, action, *args = event
        require(scene in SCENES and SCENES[scene]["day"] >= day)
        day = SCENES[scene]["day"]
        present = scene in WINDOWS and WINDOWS[scene][3] and vey == "active"
        if action == "resolve":
            first, second, result, fate = args
            require(scene in WINDOWS and scene not in past)
            advantage = WINDOWS[scene][1]
            moves = dict(zip(SEATS, (first, second)))
            for seat, move in moves.items():
                require(move in ("fight", "treat", "refuse", "away"))
                require(seat not in dead or move == "away")
            engaged = set(moves.values()) & {"fight", "treat"}
            require(result in (engaged | {"lost", "local", "sent"} if engaged else {"pass"}))
            if result in engaged:
                stripped.setdefault(advantage, scene)
            if fate != "unchanged":
                require(present and fate in ("captured", "stood_down", "escaped"))
                if fate == "stood_down":
                    require("treat" in engaged and result in ("treat", "local") and len(stripped) >= 2)
                if fate == "captured":
                    require(result in engaged or result == "local")
                vey = fate
            past[scene] = dict(moves=moves, result=result, fate=fate)
        elif action == "deliver":
            origin, = args
            require(origin in past and past[origin]["result"] == "sent" and "received" not in past[origin])
            past[origin]["received"] = scene
            stripped.setdefault(WINDOWS[origin][1], scene)
        elif action == "death":
            victim, cause, fallback = args
            require(cause == "-" or cause in cases and cases[cause]["victim"] == victim)
            require(victim not in dead and victim != "-" and fallback != "-")
            if victim == "vey":
                require(present)
                vey = "dead"
            dead[victim] = dict(scene=scene, cause=cause, replacement=fallback)
        elif action == "harm":
            key, actor, other, victim, witness = args
            require("-" not in (key, victim) and key not in cases and victim not in dead)
            require(actor in SEATS and actor not in dead)
            require(other in ("accomplice", "protect", "dissent", "absent") and victim not in SEATS)
            partner = SEATS[1 - SEATS.index(actor)]
            require(partner not in dead or other == "absent")
            require(witness not in dead and witness not in SEATS + FACTIONS + ("evidence",))
            if "vey" in (victim, witness):
                require(present)
            cases[key] = dict(scene=scene, actor=actor, other=other, victim=victim, witness=witness,
                              responsible=[actor, partner] if other == "accomplice" else [actor],
                              reports={}, confirmed={}, repaired=[], rewards=[], exile={})
        else:
            key, *fields = args
            require(key in cases)
            case = cases[key]
            if action == "report":
                faction, source = fields
                require(faction in FACTIONS and faction not in case["reports"])
                witness = source == case["witness"] and source != "-" and source not in dead
                require((witness and (source != "vey" or present)) or source in case["reports"]
                        or (source == "evidence" and "proof" in case))
                case["reports"][faction] = source
            elif action == "evidence":
                proof, = fields
                require("proof" not in case and proof not in (case["witness"], "-"))
                case["proof"] = proof
            elif action == "confirm":
                faction, independent = fields
                require(faction in case["reports"] and faction not in case["confirmed"])
                require(independent not in case["responsible"])
                require(independent not in ("-", case["witness"], case.get("proof"), "evidence", *FACTIONS))
                case["confirmed"][faction] = independent
            elif action in ("repair", "reward"):
                faction, = fields
                field = "repaired" if action == "repair" else "rewards"
                require(faction in case["reports"] and faction not in case[field])
                require(action == "repair" or faction in case["confirmed"])
                case[field].append(faction)
            elif action == "exile":
                seat, a, b, c = fields
                require(seat in case["responsible"] and seat not in case["exile"] and seat not in dead)
                require(dead.get(case["victim"], {}).get("cause") == key and case["confirmed"])
                require("-" not in (a, b, c) and len({a, b, c}) == 3)
                case["exile"][seat] = [a, b, c]
            else:
                raise ValueError("Unknown referee action")

    party = {}
    for faction in FACTIONS:
        open_cases = [k for k, case in cases.items()
                      if faction in case["reports"] and faction not in case["repaired"]]
        party[faction] = dict(cases=open_cases, trade="cash" if open_cases else "ordinary",
                              access="escorted" if open_cases else "ordinary",
                              ally="withdrawn" if open_cases else "available")
    individual = {}
    for seat in SEATS:
        claims = {k: c for k, c in cases.items() if seat in c["responsible"]}
        individual[seat] = dict(rewards=[[k, f] for k, c in claims.items() for f in c["rewards"]],
                                exile=[k for k, c in claims.items() if seat in c["exile"]])
    return dict(vey=vey, stripped=stripped, resolutions=past, cases=cases, dead=dead,
                party=party, individual=individual)


if __name__ == "__main__":
    state = replay(json.load(sys.stdin))
    print("Accepted windows", len(state["resolutions"]), "cases", len(state["cases"]))
