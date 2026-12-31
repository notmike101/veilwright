"""Private two-seat morning rehearsal, B01–04. Record completed actions only."""
FIRST = "b_chain"
PROMPTS = {
    "b_chain": ("B01", "A hand slips under the low plank. Which chain runs back through the notch? Pulling tightens it."),
    "b_tools": ("B01", "The hand climbs out without the tools. Retrieve them in the shallows or keep walkers on the stair."),
    "b_crew": ("B01", "Who gets the one relief party tomorrow? Inspect the flat if free, or read the marks on the runners."),
    "b_paper": ("B02", "The skirt is coming apart in the paste tub. Who catches the writing? Hem or waist?"),
    "b_tub": ("B02", "A single hook for light, two for the catch, a boat for home. Pair each call with the right motion. A miss resets the tub."),
    "b_copy": ("B02", "Inspect the wall, ask a retired hand for the calls or compare the patched page against dark paper."),
    "b_sale": ("B03", "A drawer slides when the flat tips. Enter a permitted rubbing, secure the drawer and cart for one, or contest the sale."),
    "b_yard": ("B03", "Ramp barred. Turn the flat from the ladder and draw the cart pin together. Next the drawer traps a cuff, then the cart rolls."),
    "b_listen": ("B04", "Record only willing, private accounts. A shift mark puts a person at work, not at the lever."),
    "b_draft": ("B04", "Test one sentence. Two deaths, separate positions, or the old claim that the singer acted alone?"),
    "b_room": ("B04", "A serving hatch opens to the stair. Close the hatch and guard the door for a private deposit."),
    "b_record": ("B04", "Record each source's actual permission. Seal only with a willing keeper. A public line must omit living names."),
}

ACTIONS = {
    "b_chain": "look weight lift pull",
    "b_tools": "retrieve",
    "b_crew": "return bedding elsewhere runners",
    "b_paper": "sieve hem waist",
    "b_tub": "single double boat unload lower raise",
    "b_copy": "wall retire",
    "b_sale": "sling brakes rubbing grab",
    "b_yard": "turn pin danger",
    "b_listen": "sol gardeners pella iri drag tally",
    "b_draft": "two below alone",
    "b_room": "guard hatch",
    "b_record": "refuse",
}

CALLS = ({"single", "unload"}, {"double", "lower"}, {"boat", "raise"})
LINES = {
    "two": "Two died that night. Leave a second place in the song.",
    "below": "The singer was below. Another hand released the stone.",
    "alone": "The singer worked the release alone.",
}
ACCOUNTS = {
    "sol": "fen_mourned", "gardeners": "double_carry", "pella": "singer_below",
    "iri": "release_admitted", "drag": "loaded_catch", "tally": "paid_shift",
    "shoe": "familiar_phrase",
}


def menu(s, seat):
    beat, m = s["beat"], s["morning"]
    choices = ACTIONS[beat].split()
    if beat == "b_chain":
        if s.get("borrowed_pot"):
            choices.append("pot")
        if seat in s["evening"]["jobs"].values():
            choices.append("report")
    if beat == "b_crew" and m["low_board"]:
        choices.append("flat")
    if beat == "b_copy" and m["paper"] == "intact":
        choices.append("patch")
    if beat == "b_yard" and m["round"] == 2:
        choices += ["cut", "reverse"]
    if beat == "b_listen" and s["available"] and s["slots"]["shoe"] != "lost" and s["holder"] in (seat, "sol"):
        choices.append("shoe")
    if beat == "b_record" and m["draft"]:
        if m["sources"][seat] in ACCOUNTS:
            choices.append("post")
            if m["private"]:
                choices.append("seal")
        choices.append("leak")
    return choices + ["pass"]


def choose(actions, options):
    picks = actions.intersection(options)
    if len(picks) > 1:
        raise ValueError("Settle competing proposals")
    return next(iter(picks), None)


def resolve(s, moves):
    beat, m = s["beat"], s["morning"]
    actions = set(moves.values())
    if beat == "b_chain":
        if "pull" in actions and actions.intersection(("weight", "pot", "lift")):
            raise ValueError("Resolve the conflicting loads first")
        for seat, action in moves.items():
            if action == "look":
                s["seen"][seat].append("separate_chains")
            if action == "report":
                s["seen"][seat].extend(job for job, owner in s["evening"]["jobs"].items() if owner == seat)
        m.update(first_watch=s["slots"]["warning"], low_board=bool(actions.intersection(("weight", "pot", "lift"))),
                 tools_lost="pull" in actions)
        if m["tools_lost"]:
            return "b_tools"
        m["hawker_helped"] = not m["low_board"]
        return "b_crew"
    if beat == "b_tools":
        m["low_board"] = "retrieve" in actions
        m["tools_lost"] = not m["low_board"]
        return "b_crew"
    if beat == "b_crew":
        m["crew"] = choose(actions, ("return", "bedding", "elsewhere")) or "elsewhere"
        for seat, action in moves.items():
            if action in ("flat", "runners"):
                s["seen"][seat].append("paired_hooks")
        return "b_paper"
    if beat == "b_paper":
        m["paper"] = "intact" if actions == {"sieve", "hem"} else "twisted" if "waist" in actions else "pulp"
        if m["paper"] == "intact":
            for seat, action in moves.items():
                s["seen"][seat].append("call_marks" if action == "sieve" else "net_drawings")
            m.update(step=0, misses=[])
            return "b_tub"
        return "b_copy"
    if beat == "b_tub":
        if actions <= {"pass", "away"}:
            return "b_copy"
        if actions == CALLS[m["step"]]:
            m["step"] += 1
        else:
            m["misses"].append("boat_slipped" if m["step"] == 0 else "passenger_fell")
            m["step"] = 0
        return "b_copy" if m["step"] == 3 or len(m["misses"]) == 2 else "b_tub"
    if beat == "b_copy":
        for seat, action in moves.items():
            if action in ("wall", "retire", "patch"):
                s["seen"][seat].append({"wall": "solid_wall", "retire": "old_calls", "patch": "recent_ink"}[action])
        return "b_sale"
    if beat == "b_sale":
        if "grab" in actions:
            m["round"] = 0
            return "b_yard"
        m["cart_secured"] = actions == {"sling", "brakes"}
        m["record"] = "redacted" if m["cart_secured"] or "rubbing" in actions else "gone"
        for seat, action in moves.items():
            if m["cart_secured"] or action == "rubbing":
                s["seen"][seat].append("paid_shift")
        return "b_listen"
    if beat == "b_yard":
        if actions.intersection(("cut", "reverse")):
            m["record"] = "chalk"
            for seat, action in moves.items():
                if action in ("cut", "reverse"):
                    s["seen"][seat].append("paid_shift")
        elif actions == {"turn", "pin"} or "danger" in actions:
            m["record"] = "terms_pending"
        else:
            m["round"] += 1
            if m["round"] < 3:
                return "b_yard"
            m["record"] = "gone"
        return "b_listen"
    if beat == "b_listen":
        m["sources"] = moves
        for seat, source in moves.items():
            if source in ACCOUNTS:
                s["seen"][seat].append(ACCOUNTS[source])
        return "b_draft"
    if beat == "b_draft":
        m["draft"] = choose(actions, LINES)
        return "b_room"
    if beat == "b_room":
        m["private"] = actions == {"guard", "hatch"}
        return "b_record"
    if beat == "b_record":
        claim = m["draft"]
        sources = set(m["sources"].values())
        supported = ((claim == "two" and sources == {"sol", "gardeners"}) or
                     (claim == "below" and sources == {"pella", "iri"}))
        posted = actions == {"post"} or "leak" in actions
        sealed = actions == {"seal"} and m["private"] and supported
        m["account"] = dict(words=LINES.get(claim), permissions=moves, supported=supported,
                            public=posted, breach="leak" in actions,
                            audience="board" if posted else "keeper" if sealed else None)
        # A leak has an audience but does not grant permission to use corroboration.
        s["slots"]["proof"] = "open" if actions == {"post"} and supported else "sealed" if sealed else "thin"
        return None
    raise ValueError("Unknown morning beat")
