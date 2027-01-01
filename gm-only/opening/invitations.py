"""GM-only short routes. Each is offered once at a physical crossing in the main route."""
from rehearse import SEATS

# Each exchange costs one intention per present seat. The second window closes the route.
STOPS = {
    "X01": ("approach", "Bank the screen before the dancer falls. What draws the calf?",
            "soil horns salt", "Clear the lane or let the cow break the wheel?", "clear barrow"),
    "X02": ("depart", "Where does a leaf sent through the spring come out? Change the fork?",
            "trough leaf", "Set opposite weights. The singer lends a spoon from the ledge.", "up east down west plate"),
    "A13": ("a_model", "Will the bird follow wooden feet to a chair by the draught?",
            "chair feet sun", "The second tie goes. Who takes the weight?", "back straps bottom"),
    "X03": ("a_model", "Get the herd out without losing next year's fruit. Ask the dancers or carry grain.",
            "trellis carry", "Which way to pasture? Leaving the herd costs fruit. Reserve one working cart for crew or household.", "bars trough crew household"),
    "A14": ("a_fit", "Who bought six tellings and who bought bowls?",
            "suppers bowls", "Hire the performer separately or insult the table?", "hire insult"),
    "B13": ("r_path", "An old hoofprint sinks. Bring the herd together or lay a broad plank?",
            "herd plank", "Lift before the runners pass, flood the salt or take meat.", "lift trench hunt"),
    "B14": ("r_path", "Where will the ice drain? Cut across the tiles or divert towards the nursery?",
            "tiles nursery", "Free the stones. Warn before a blow.", "pits wood blow"),
    "Y01": ("r_bank", "Fix the shutter while the chair rises. Who has its weight?",
            "stool chair", "Who will teach from the portable floor?", "pupil dismiss"),
    "Y02": ("r_bank", "Which diagonal takes the pantry roof? The merchant will trade a pin.",
            "high_left low_left low_right", "Guide the helper past the crock or tear the wall?", "guide crock tear"),
    "Y03": ("r_bank", "The whistle drops. Take the weight on brush before lowering the room.",
            "brush ditch", "Lower it now. Ask the class for a loan or promise the floor elsewhere.", "lower ask promise"),
    "C13": ("c_gap", "The guest indicates a hatch. Fix the box step or have independent staff test the loop?",
            "hatch step loop", "Arrange a second closed bed or undertake the drying.", "dry terms"),
    "C14": ("f_coat", "The cat cuts off the gate. Draw it off with a shawl or advance abreast?",
            "shawl advance", "Who takes responsibility for the uphill stride?", "gate grapes"),
    "Z01": ("f_coat", "Try the wet paper. Watch the pool as the hand closes.",
            "paper pool cut", "Follow the wet strand or leave the cuff slack?", "trace"),
    "Z02": ("f_coat", "Peti has the plate. Draw Lant's blade with a shadow while someone intercepts.",
            "shadow plate", "Unwrap the shears. Take the guide away or offer tomorrow's meeting.", "guide meeting"),
    "Z03": ("f_coat", "First closing. Lift the rim together or brace the palm against the second fold.",
            "coat slide spar", "Stop the punch even if the bed is safe. Offer the missing guide as proof.", "stone challenge"),
    "Z04": ("f_coat", "Each sibling shows the same marked pictures. Which detail do you inspect?",
            "ink mirror dog", "The scratch leaves two possibilities. Decide independently.", "copy ask decline"),
}


def present(s, code, seat):
    if s.get("next", {}).get(seat) == "wake":
        return False
    if code == "A14":
        return s["evening"]["access"][seat] in ("lamp", "hearth")
    if code[0] in "CZ":
        where = s["rise"]["location"][seat]
        if code == "Z04":
            return where in ("north", "south")
        return where == ("south" if code == "C13" else "north")
    return True


def offers(s):
    available = {}
    done = s["optional"]
    for code, (anchor, ask, first, finish, last) in STOPS.items():
        if anchor != s["beat"] or code in done or s.get("detour", code) != code:
            continue
        if (code[0] == "Y" and any(code < other <= "Y03" for other in done) or
                code[0] == "Z" and any(code < other <= "Z03" for other in done)):
            continue
        if code in ("Z01", "Z02", "Z03") and s["impact"]["missing"]:
            continue
        if not any(present(s, code, p) for p in SEATS):
            continue
        choices = (last if s.get("detour") else first).split()
        if code == "Z03" and "challenge" in choices and not done.get("Z02", {}).get("guide"):
            choices.remove("challenge")
        if code == "Z03" and s.get("detour") and done.get("Z01", {}).get("learned"):
            choices.append("cup")
        if code == "X03" and "carry" in choices and not done.get("X01", {}).get("wheel"):
            choices.remove("carry")
        if code == "Y03" and not done.get("Y01", {}).get("deck"):
            choices = [c for c in choices if c not in ("ask", "promise")]
        actions = {}
        for seat in SEATS:
            if s.get("next", {}).get(seat) == "wake":
                actions[seat] = ["away"]
            else:
                actions[seat] = choices + ["pass"] if present(s, code, seat) else ["elsewhere"]
        available[code] = dict(ask=finish if s.get("detour") else ask, actions=actions)
    return available


def take(s, code, moves):
    offer = offers(s).get(code)
    if not offer or any(act not in offer["actions"][seat] for seat, act in moves.items()):
        raise ValueError("Invitation closed or action out of reach")
    if "detour" not in s:
        s.update(detour=code, attempt=moves)
        return
    s.pop("detour")
    first = s.pop("attempt")
    here = [p for p in SEATS if present(s, code, p)]
    a, b = set(first.values()), set(moves.values())
    done = s["optional"]
    result = done[code] = dict(witnesses=here, first=first, last=moves)
    if code == "X01":
        result.update(wheel="clear" in b, windfalls={"soil", "salt"} <= a)
    elif code == "X02":
        sun = {"up", "down"} <= b or {"east", "west"} <= b
        result.update(dance=sun or "plate" in b, trough="trough" in a,
                      flooded="trough" not in a and bool(b & {"up", "east"}))
    elif code == "X03":
        if {"bars", "trough"} <= b:
            raise ValueError("Agree on one road")
        if {"crew", "household"} <= b:
            raise ValueError("One delivery only")
        grain = "trough" not in b or list(first.values()).count("carry") == 2
        fruit = "trough" in b or ("bars" in b and "trellis" in a)
        result.update(grain=grain, fruit=fruit, meal=grain and fruit)
        if grain and fruit and done.get("X01", {}).get("wheel") and b & {"crew", "household"}:
            result["cart"] = "crew" if "crew" in b else "household"
    elif code == "A13":
        result.update(bench={"chair", "feet"} <= a, cliff="bottom" in b or {"back", "straps"} <= b)
    elif code == "A14":
        result.update(hot_meal={"suppers", "bowls"} <= a and "hire" in b and "insult" not in b)
    elif code == "B13":
        lifted = "lift" in b and bool(a & {"herd", "plank"})
        result.update(alive="hunt" not in b and (lifted or "trench" in b), salt="trench" not in b)
    elif code == "B14":
        thaw = {"pits", "wood"} <= b
        result.update(grafts=not thaw or "tiles" in a or "nursery" not in a,
                      leaves=not thaw or bool(a & {"tiles", "nursery"}), broken="blow" in b, crops=thaw)
    elif code == "Y01":
        result.update(deck=bool(a & {"chair", "stool"}) and "pupil" in b and "dismiss" not in b)
    elif code == "Y02":
        diagonal = {"high_left", "low_right"} <= a
        result.update(wall="tear" not in b, injury="tear" not in b and not (diagonal and {"guide", "crock"} <= b))
    elif code == "Y03":
        stable = "brush" in a and "lower" in b
        result.update(stable=stable, loan=stable and "ask" in b, promised="promise" in b)
    elif code == "C13":
        result.update(route="hatch" if "hatch" in a else "box" if "step" in a else "staff" if "loop" in a else "broken_box",
                      drying=[p for p in here if moves[p] == "dry"], terms="terms" in b)
    elif code == "C14":
        escaped = "shawl" in a or list(first.values()).count("advance") == 2
        result.update(escaped=escaped, trainer=next((p for p in here if escaped and moves[p] == "gate"), None))
    elif code == "Z01":
        result.update(slack="cut" in a, learned={"paper", "pool"} <= a and "trace" in b)
    elif code == "Z02":
        result.update(plate={"shadow", "plate"} <= a, guide="guide" in b, meeting="meeting" in b)
    elif code == "Z03":
        flat = {"coat", "slide"} <= a or "spar" in a or "cup" in b
        result.update(split="spar" in a, flat=flat, print=flat and bool(b & {"stone", "challenge"}))
    elif code == "Z04":
        result.update(purchases={p: moves[p] for p in here}, retouch=[p for p in here if first[p] == "ink"])
