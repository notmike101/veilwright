"""GM-only first light, C01–04. Keep the B12 census intact for the search."""
FIRST = "c_fare"
PROMPTS = {
    FIRST: ("C01", "A ferrier tries to wake a sleeper before the collector sees the slippers under a pot. Offer a room or a shoulder, take the slippers or pay the fare. Denial risks a year's upkeep."),
    "c_path": ("C01", "Raise the plank. North or south before the bell? Pass to stay at the north landing. The three-kilometre walk upstream costs the last hour. A porter stays with the bags. Escort two willing walkers to offered mats and lose the next move."),
    "c_gap": ("C02", "Call the gardener and clear the walkers. The south apprentice can pull a packing board. Trying to hold a gap for one late walker risks stranding them. Upstream, recruit relief pairs or check the exit."),
    "c_signal": ("C02", "Two dips, then white laundry. Clear the washing and turn the dark board face-edge-face for a repeat. Upstream the old anchor lifts. Seat a new saddle and independent stay on sound ground, or inspect the band."),
    "c_order": ("C02", "White high, dip twice, hold high. Require an answer back west. At the boom test both anchors under load. At the inn follow a missing child's trail upstairs. The bell goes under."),
    "c_bread": ("C03", "Seven promises under a basket of cakes. Guarantee the unpaid balance, hang bedding to stop the release or challenge for the bar. South, the punt owner wants to cross for a child. Upstream check the dry plank."),
    "c_clash": ("C03", "Blind stair to box in two moves, call on the third. Take the bar or block the stair first, then wedge the socket. The guarded short rail has a peg below. Climb or lend a hand before letting go."),
    "c_shape": ("C04", "Three spoons nose to tail. Check both margins and the bow teams, lower braces and empty the slip, or set the bar and caller. An untested guide needs a second hand at the cost of baggage. If secured, send help to the flood."),
    "c_commit": ("C04", "Slack now. Call a split, cut locally, seat the wing or order the shoe. A missed link leaves a solid section. Without an order the foreman banks only if equipped and unaware of danger."),
}


def menu(s, seat):
    beat, r = s["beat"], s["rise"]
    if beat == FIRST:
        return ["room", "shoulder", "slippers", "fare", "pass"]
    if beat == "c_path":
        options = ["north", "south", "upstream", "porter", "pass"]
        side = s.get("optional", {})
        if side.get("X02", {}).get("trough") and side.get("X03", {}).get("grain"):
            options.append("escort")
        return options
    where = r["location"][seat]
    choices = ["pass"]
    if where == "away":
        return ["away"]
    if beat == "c_gap" and seat in r.get("uphill", []):
        return ["pass"]
    if where == "south":
        if beat == "c_gap":
            choices += ["socket", "walkers", "gardener"]
        elif beat in ("c_order", "c_bread") and not r["child_found"]:
            choices += ["coats", "keeper"]
        elif beat in ("c_shape", "c_commit") and r["punt_blocks"]:
            choices.append("shift")
        return choices

    if beat == "c_clash":
        if where == "north":
            if seat in r["hanging"]:
                choices.append("climb")
            elif r["hanging"]:
                choices.append("hand")
            elif r["round"] == 1:
                choices += ["take", "pack"] if r["corner"][seat] == "bench" else ["rail", "box"]
            elif r["round"] == 2 and seat in r["at_box"]:
                choices.append("wedge")
            choices.append("pay")
        return choices
    if beat == "c_shape" and r["prevented"]:
        return ["flood", "pass"]
    if beat == "c_commit":
        if r["prevented"]:
            return choices
        if r["split_ready"] and (where == "upstream" or r["answered"]):
            choices += ["split", "miss"]
        if where == "north":
            if r["frame"]:
                choices.append("wing")
            if r["box"] and r["control"] != "paused":
                choices.append("shoe")
        return choices
    if where == "upstream":
        return choices + {
            "c_gap": ["recruit", "exit"],
            "c_signal": ["saddle", "stay", "band"],
            "c_order": ["checked", "hold"],
            "c_bread": ["plank"],
            "c_shape": ["teams"],
        }[beat]
    choices += {
        "c_gap": ["gardener", "walkers", "hold"],
        "c_signal": ["washing", "board"],
        "c_order": ["answer"],
        "c_bread": ["pay", "challenge", "blanket"],
        "c_shape": ["margins", "braces", "slip", "bar", "caller"],
    }[beat]
    if beat == "c_shape" and s["slots"]["rig"] == "split":
        choices.append("teams")  # confirm the posted teams, never send new hands by flag
    return choices


def _clash(r, moves, actions):
    if "pay" in actions:
        r.update(crew=True, guaranteed=True, control="visitors")
    if r["round"] == 1:
        r["hanging"] = [seat for seat, act in moves.items() if act == "rail"]
        r["at_box"] = [seat for seat, act in moves.items() if act == "box"]
        if actions & {"take", "pack"} or r["hanging"]:
            r["control"] = "visitors" if "take" in actions else "open"
            r["dropped"] = bool(r["hanging"])
    elif r["hanging"]:
        for seat in r["hanging"]:
            if moves[seat] != "climb" and "hand" not in actions:
                r["injuries"].append(seat)
        r["hanging"] = []
    elif "wedge" in actions:
        r.update(wedged=True, control="open")
    if (r["control"] == "kett" and r["round"] < 3) or r["hanging"]:
        r["round"] += 1
        return "c_clash"
    return "c_shape"


def resolve(s, moves):
    beat, r, prior, rig = s["beat"], s["rise"], s["relay"], s["slots"]["rig"]
    a = set(moves.values()) - {"away", "pass"}
    if beat == FIRST:
        owners = [p for p, act in moves.items() if act == "slippers"]
        if len(owners) > 1:
            raise ValueError("One pair, one keeper")
        r.update(slippers=next(iter(owners), None), fare_paid="fare" in a,
                 sleeper_safe=bool(a & {"room", "shoulder"}), offered=moves,
                 injuries=[], control="open", closed=False, child_found=False,
                 punt_blocks=True, guaranteed=False, wedged=False)
        return "c_path"
    if beat == "c_path":
        r["uphill"] = [p for p, act in moves.items() if act == "escort"]
        # One dry ledge. Agree on two willing walkers before committing the escort.
        r["on_mats"] = 2 if r["uphill"] else 0
        r["location"] = {p: "north" if act in ("pass", "porter", "escort") else act for p, act in moves.items()}
        jobs = s["evening"]["jobs"]
        r["baggage_lost"] = "porter" not in a and "landing" not in jobs and "shoulder" not in r["offered"].values()
        r["north_clear"] = "cart" in jobs or "porter" in a
        escorted = s["refuge"]["arrivals"].get("vines", {}).get("escort") == "pella"
        early = escorted and s["residents"] == {"east": 4, "west": 0}
        r["departures"] = {"east": 2 if early else 0, "west": 0}
        return "c_gap"
    if beat == "c_gap":
        # The senior hand acts independently. Forcing a late opening defeats the seating.
        r["stranded"] = "hold" in a and not a.intersection({"walkers", "gardener", "socket"})
        r["secure"] = "hold" not in a or bool(a & {"socket", "gardener"})
        r["keeper_called"] = "gardener" in a
        r["recruited"] = "recruit" in a
        r["exit"] = "exit" in a
        return "c_signal"
    if beat == "c_signal":
        r["repeat"] = a == {"washing", "board"} and prior["signal"]
        r["anchors"] = a == {"saddle", "stay"}
        r["band_seen"] = "band" in a
        for seat, act in moves.items():
            if act in ("washing", "board", "band"):
                s["seen"][seat].append({"washing": "two_sleeves", "board": "white_patch", "band": "band_under"}[act])
        return "c_order"
    if beat == "c_order":
        r.update(closed=True, answered=r["repeat"] and "answer" in a,
                 veto="hold" in a, crew=prior["willing"] or r["recruited"])
        r["prevented"] = r["anchors"] and "checked" in a and r["crew"]
        r["child_found"] = "coats" in a
        r["punt_blocks"] = not (r["child_found"] or "keeper" in a)
        return "c_bread"
    if beat == "c_bread":
        r["child_found"] |= "coats" in a
        r["punt_blocks"] &= not bool({"coats", "keeper"} & a)
        r["exit"] |= "plank" in a
        r["guaranteed"] = "pay" in a
        r["crew"] |= r["guaranteed"]
        r["control"] = "kett" if rig == "shoe" else "open"
        if "blanket" in a and sum(s["residents"].values()) > sum(r["departures"].values()):
            r["control"] = "paused"
        elif r["guaranteed"]:
            r["control"] = "visitors"
        elif "challenge" in a and not r["prevented"]:
            north = [p for p in sorted(moves) if r["location"][p] == "north"]
            r.update(round=1, corner=dict(zip(north, ("bench", "racks"))), control="kett", hanging=[])
            return "c_clash"
        return "c_shape"
    if beat == "c_clash":
        return _clash(r, moves, a)
    if beat == "c_shape":
        r["punt_blocks"] &= "shift" not in a
        r["flood_help"] = "flood" in a
        r["wage_bond"] = prior["shortfall"] if r["guaranteed"] and not prior["willing"] else 0
        # A fresh check in town cannot reach the boom without an agreed signal.
        posted = prior.get("east") or prior.get("reply")
        advance = rig == "split" or bool(posted and "margins" in prior.get("delivery", {}).values())
        r["margins"] = "margins" in a or advance
        r["teams"] = rig == "split" or ("teams" in a and r["recruited"] and r["exit"] and prior["kit"])
        r["split_ready"] = r["teams"] and advance and not r["veto"]
        r["frame"] = "braces" in a and ("slip" in a or rig == "wing")
        r["paint_lost"] = r["frame"] and rig != "wing"
        r["north_clear"] |= "slip" in a or rig == "wing"
        r["guide"] = rig == "shoe"
        r["box"] = r["crew"] and not r["wedged"] and (r["guide"] or a == {"bar", "caller"})
        if r["box"] and not r["guide"] and not prior["basket_test"]:
            r["baggage_lost"] = True
        return "c_commit"
    if beat == "c_commit":
        orders = a.intersection({"split", "miss", "wing", "shoe"})
        if len(orders) > 1:
            raise ValueError("Establish the first effective order")
        r["punt_blocks"] &= "shift" not in a
        band = r["split_ready"] and "band" in prior.get("delivery", {}).values()
        r.update(linked="miss" in a, fender="wing" in a, contingency=band)
        if r["prevented"]:
            line = "wild"
        elif band or orders & {"split", "miss"}:
            line = "split"
        elif "wing" in a:
            line = "wing"
        elif "shoe" in a or (r["box"] and r["control"] == "kett"):
            line = "shoe"
        else:
            line = "wild"
        s["slots"]["line"] = line
        return None
    raise ValueError("Unknown first-light action")
