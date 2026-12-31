"""GM-only second half of day one. The referee records completed physical acts."""
FIRST = "a_model"
PROMPTS = {
    FIRST: ("A09", "Put two corks behind the bluff. One pours, the other works the model. Or consult the drawing and stop."),
    "a_report": ("A09", "Who reports damage alone? Who walks the high side with Iri without identifying a sleeper?"),
    "a_access": ("A10", "A guest is asleep behind the cloth. Examine it by lamp, arrange the hearth with consent or send a runner both ways."),
    "a_fit": ("A10", "Sight stair, bluff and ladder in order while a partner holds tension. Which way do the letters read?"),
    "a_view": ("A10", "Ask Pella alone, check the spare cuff, show the structure, close the fold, return the painting or take it."),
    "a_board": ("A11", "Fresh paint crosses an old clearance cut. Ask for inspection, discuss lost wages or bar the posting."),
    "a_clash": ("A11", "The board moves east, takes its first nail, then faces the stairs. A passenger is climbing. Who reaches the post?"),
    "a_watch": ("A11", "Two paid hands. Board, ladder or approach? An invited resident may walk with a guard."),
    "a_post": ("A11", "Put up the assurance, add a warning or explain an empty post. Who reads it?"),
    "a_date": ("A12", "Three discs go dark. Compare the freight chit to the dates, question the runner or read the work order."),
    "a_send": ("A12", "Reach a crew post or town responder. A message by itself gets no work done."),
    "a_done": ("A12", "Which distinct jobs did listeners actually finish tonight? Pass on a promise or an unanswered call."),
    "a_first": ("A12", "Which side finished first? For a true tie agree on the first watch."),
}

MODEL = {"hold": "midbar", "drop": "both_floors", "front": "short_of_west",
         "angle": "north_slip", "slip": "rule_twisted", "loops": "snagged_mat",
         "untie": "sticks_below_bridge"}
TASKS = {"crew": ("spare_line", "sweep"), "town": ("beds", "stairs", "cart", "landing")}
OPTIONS = {
    "a_report": "walk",
    "a_access": "lamp hearth runner",
    "a_fit": "window tension reverse",
    "a_view": "pella cuff show fold return take",
    "a_board": "inspect wages bar",
    "a_clash": "rail ladder hoop passenger",
    "a_watch": "board ladder approach",
    "a_post": "original warning empty",
    "a_date": "chit runner order",
    "a_send": "crew town",
    "a_first": "crew town",
}


def menu(s, seat):
    e, beat = s["evening"], s["beat"]
    if beat == FIRST:
        remaining = [test for test in MODEL if test not in e.get("runs", {})]
        if "wake" in s["next"].values() or not remaining:
            return ["drawing", "pass"]
        return ["drawing", "pour", *remaining, "pass"]
    if beat == "a_done":
        return [*TASKS.get(e["listeners"][seat], ()), "pass"]
    choices = OPTIONS[beat].split()
    if beat == "a_report" and e.get("runs"):
        choices.append("damage")
    if beat == "a_fit" and e["access"][seat] == "pass":
        return ["pass"]
    if beat == "a_view":
        if e["access"][seat] == "pass":
            return ["pella", "cuff", "pass"]
        if not e["located_fold"]:
            choices.remove("show")
    if beat in ("a_board", "a_clash") and (s["contacts"][seat] or
            {"frames_and_fire", "current_bedding", "both_floors"}.intersection(s["seen"][seat])):
        choices.append("challenge")
    if beat == "a_clash":
        if e["round"] == 2 and e["route"][seat] == "rail":
            choices.append("wind")
        if e["route"][seat] == "ladder" and e["passenger_safe"]:
            choices.append("intercept")
    if beat == "a_watch" and seat in s["agreements"]:
        choices.append("escort")
    return choices + ["pass"]


def resolve(s, moves):
    e, beat = s["evening"], s["beat"]
    acts = set(moves.values()) - {"pass", "away"}
    if beat == FIRST:
        if acts <= {"drawing"}:
            for seat, act in moves.items():
                if act == "drawing":
                    s["seen"][seat].append("mooring_eyes")
            return "a_report"
        if "pour" not in acts or not acts.intersection(MODEL):
            raise ValueError("Pair one current with one experiment")
        test, = acts - {"pour"}
        e.setdefault("runs", {})[test] = MODEL[test]
        for seat in moves:
            s["seen"][seat].append(MODEL[test])
        return FIRST
    if beat == "a_report":
        e.update(report=moves, guest_willing=False, pulley_barred=False)
        for seat, act in moves.items():
            if act == "walk":
                s["seen"][seat].append("current_bedding")
        return "a_access"
    if beat == "a_access":
        if "runner" in acts and len(acts) > 1:
            raise ValueError("The cloth can only be in one place")
        e.update(access=moves, runner_trips=2 if "runner" in acts else 0,
                 guest_willing="lamp" in acts and "hearth" not in acts)
        return "a_fit" if acts else "a_board"
    if beat == "a_fit":
        if "reverse" in acts and not e.get("mirrored"):
            e["mirrored"] = True
            return "a_fit"
        e["located_fold"] = acts == {"window", "tension"}
        if e["located_fold"]:
            for seat in moves:
                s["seen"][seat].append("old_dressing_room")
        return "a_view"
    if beat == "a_view":
        claims = acts.intersection(("show", "fold", "return", "take"))
        if len(claims) > 1:
            raise ValueError("Agree on one disposition of the cloth")
        e.update(cloth=next(iter(claims), "unchanged"), pulley_barred="take" in acts)
        for seat, act in moves.items():
            if act in ("pella", "cuff"):
                s["seen"][seat].append("survivor" if act == "pella" else "third_cuff")
        return "a_board"
    if beat == "a_board":
        e.update(ladder_closed=True, board_guarded=False, posting="original")
        if "bar" in acts:
            e.update(round=1, route=dict.fromkeys(moves), passenger_safe=False)
            return "a_clash"
        return "a_watch" if "inspect" in acts or acts == {"challenge", "wages"} else "a_date"
    if beat == "a_clash":
        if "passenger" in acts:
            e["passenger_safe"] = True
        if acts == {"hoop", "challenge"}:
            return "a_watch"
        if acts.intersection(("wind", "intercept")):
            return "a_post"
        if e["round"] == 3 or not acts:
            return "a_date"
        e["route"] = moves
        e["round"] += 1
        return "a_clash"
    if beat == "a_watch":
        if {"approach", "escort"} <= acts:
            raise ValueError("Choose an escorted or a public watch at the approach")
        e.update(watches=moves, ladder_closed="ladder" not in acts, board_guarded="board" in acts,
                 approach="escort" if "escort" in acts else "public" if "approach" in acts else "resident")
        return "a_post"
    if beat == "a_post":
        if len(acts) > 1:
            raise ValueError("Agree on one posting")
        e["posting"] = next(iter(acts), "original")
        return "a_date"
    if beat == "a_date":
        for seat, act in moves.items():
            if act in ("runner", "order", "chit"):
                s["seen"][seat].append("three_sections" if act == "chit" else "anchor_fails_43")
        return "a_send"
    if beat == "a_send":
        e.update(listeners=moves, jobs={})
        if acts:
            return "a_done"
        s["slots"]["warning"] = "none"
        return None
    if beat == "a_done":
        if acts and moves["p1"] == moves["p2"]:
            raise ValueError("Credit a finished job only once")
        jobs = {task: seat for seat, task in moves.items() if task in acts}
        e["jobs"] = jobs
        sides = {e["listeners"][owner] for owner in jobs.values()}
        if len(sides) == 2:
            return "a_first"
        s["slots"]["warning"] = next(iter(sides), "none")
        return None
    if beat == "a_first":
        if len(acts) != 1:
            raise ValueError("Record exactly one first watch")
        s["slots"]["warning"] = acts.pop()
        return None
    raise ValueError("Unknown evening beat")
