"""Private C05-C08 rehearsal. Preserve the B12 count and the closed crossing."""
FIRST = "i_above"
PROMPTS = {
    FIRST: ("C05", "One exchange above the inlet. Brace a willing file, rig the lost ladder's replacement or fasten the lead. Only confirm an empty, prevented run."),
    "i_turn": ("C05", "Last dry plank. Release on the caller's signal only with the lead fast and the bar seated. Who is still inside?"),
    "i_brush": ("C06", "A bucket circles twice. Offer dry sweepings or a sorting team, slip through the fuel pen or inspect the snag."),
    "i_loop": ("C06", "A seller drops the return loop. Show the snag, free the near end from the pen or haul with a partner."),
    "i_tree": ("C06", "The willow starts over. Prop it with the pen or give a helper the end if the stair goes."),
    "i_beds": ("C07", "The flour between the boards darkens. Divert the drip, build a raised walk or arrange a bed with consent. Try another repair with a partner testing the dry approach. A borrowed sorting platform cannot keep bedding dry."),
    "i_watch": ("C07", "The seam reaches the middle. Who takes the first watch and who relieves them? No names on the door."),
    "i_coat": ("C08", "Two halves and two blankets. Compare the tear and ask what each blanket held. A coat cannot answer for a person."),
    "i_search": ("C08", "Work from the last solid position. Locate a reply, then bring the person up to dry boards. A missed search stays open."),
}


def positions(s):
    """Assign anonymous tokens once, allowing multiple earlier arrivals from one door."""
    result = {}
    if set(s["residents"]) != {"east", "west"}:
        raise ValueError("Both occupied floors need a count")
    for door, n in s["residents"].items():
        gone = s["rise"]["departures"][door]
        if not 0 <= gone <= n <= 4:
            raise ValueError("Departure count disagrees with the occupied floor")
        rooms = [room for room, group in sorted(s["refuge"]["arrivals"].items())
                 if group["from"] == door for _ in range(group["count"])]
        places = [door] * (n - gone) + ["departed"] * gone + rooms
        if len(places) != 4:
            raise ValueError("Reconcile the earlier arrivals before the rise")
        for j, place in enumerate(places, 1):
            result[door[0].upper() + str(j)] = place
    return result


def menu(s, seat):
    beat, i, r = s["beat"], s["impact"], s["rise"]
    bank = r["location"][seat]
    options = ["pass"]
    if bank == "away":
        return ["away"]
    if beat in (FIRST, "i_turn"):
        places = positions(s) if beat == FIRST else i["locations"]
        if (beat == FIRST and r["prevented"] and not r["stranded"] and not r["injuries"]
                and not {"east", "west"}.intersection(places.values())):
            options.append("confirm")
        if bank == "north":
            if "east" in places.values():
                options.append("east")
            if "west" in places.values():
                if s["refuge"]["west_route"] or i.get("line"):
                    options.append("west")
                elif beat == FIRST and s["rope"]["cleat"]:
                    options.append("rig")
            if r["stranded"] and not i.get("walker"):
                options.append("reach")
            if s["slots"]["line"] == "shoe" and r["control"] != "paused":
                if beat == FIRST:
                    options += ["check"] if r["guide"] else ["throw", "catch"]
                elif i["fast"] and r["box"]:
                    options.append("release")
        if bank == "upstream":
            options += ["bedding", "worker"] if beat == FIRST else ["count", "order"]
            if beat == "i_turn" and i["worker"]:
                options.append("kit")
        if bank == "south":
            if r["punt_blocks"] and not i.get("passage"):
                options.append("shift")
            elif not r["child_found"] and not i.get("child"):
                options.append("coats")
    elif beat in ("i_brush", "i_loop", "i_tree"):
        if bank == "north":
            if beat == "i_brush":
                options += ["share", "sort", "creep", "inspect"]
            elif beat == "i_loop":
                options.append("haul")
                if i["approach"][seat] == "creep":
                    options.append("unloop")
                if i["approach"][seat] == "inspect":
                    options.append("show")
            else:
                options += ["prop", "helper"]
        elif beat == "i_brush":
            options.append("signal" if bank == "south" else "sweep")
    elif beat == "i_beds" and bank == "upstream":
        options += ["towpath", "inland"]
    elif beat == "i_beds" and bank in ("north", "south"):
        options += ["gutter", "walk", "repair", "test", "bunk" if bank == "north" else "curtain"]
        if bank == "north" and s.get("optional", {}).get("Y03", {}).get("loan"):
            options.append("platform")
    elif beat == "i_watch" and bank in ("north", "south"):
        options += ["tend", "relief"]
        if bank not in i["beds"]:
            options.append("dry")
    elif beat == "i_coat" and bank in ("north", "south") and seat not in i["drying"]:
        options += ["tear", "blankets"]
        if bank == "south":
            options.append("window")
    elif beat == "i_search" and bank == "north" and seat not in i["drying"]:
        if i["delay"]:
            options.append("clear")
        else:
            for token in i["missing"]:
                options.append(("lift_" if token in i["heard"] else "tap_") + token)
    return options


def strike(s, released):
    i, r, course = s["impact"], s["rise"], s["slots"]["line"]
    if r["prevented"]:
        outcome = "held"
    elif course == "split":
        outcome = "root" if r["linked"] or not r["secure"] else "loose"
    elif r["fender"]:
        outcome = "slip"
    elif course == "shoe" and released and i["fast"] and r["box"]:
        outcome = "palm"
    else:
        outcome = "bridge"
    i.update(outcome=outcome, delivered=3 if outcome == "palm" else 0,
             stage_lost=r["fender"] or course == "wing", crossing_damaged=outcome in ("bridge", "root"),
             sheds_broken=outcome == "palm", last_known={}, missing=[], displaced=[], injuries=list(r["injuries"]),
             delay=False, brush="unattended", pen_lost=False, heard=[], recovered=[], beds={}, drying=[])
    if outcome == "root":
        i["injuries"].append("root_hand")
    if r["stranded"] and not i.get("walker"):
        i["last_known"]["walker"] = "north_leaf"
        i["missing"].append("walker")
    for door in ("east", "west"):
        exposed = [token for token, place in i["locations"].items() if place == door]
        if outcome == "palm" and exposed:
            token = exposed.pop(0)
            i["last_known"][token] = door
            i["locations"][token] = "unlocated"
            i["missing"].append(token)
        for token in exposed:
            i["locations"][token] = "bluff"
            i["displaced"].append(token)


def finish(s):
    i = s["impact"]
    s["slots"]["loss"] = ("missing" if i["missing"] else
                          "scattered" if i["displaced"] or i["injuries"] else "none")
    return None


def resolve(s, moves):
    beat, i, r = s["beat"], s["impact"], s["rise"]
    actions = set(moves.values()) - {"pass", "away"}
    if beat in (FIRST, "i_turn"):
        if beat == FIRST:
            i.update(locations=positions(s), line=False, bedding="bedding" in actions, worker="worker" in actions,
                     fast=s["slots"]["line"] == "shoe" and (
                         (r["guide"] and ("check" in actions or r["control"] == "kett"))
                         or {"throw", "catch"} <= actions))
            if actions == {"confirm"} and "pass" not in moves.values():
                strike(s, False)
                return finish(s)
            if "rig" in actions:
                s["rope"]["cleat"] -= 1
                i["line"] = True
        i["passage"] = not r["punt_blocks"] or i.get("passage", False) or "shift" in actions
        i["child"] = r["child_found"] or i.get("child", False) or "coats" in actions
        if "coats" in actions:
            for seat, action in moves.items():
                if action == "coats":
                    s["seen"][seat].append("upper_room")
        if "reach" in actions:
            i["walker"] = "north"
        for token, place in i["locations"].items():
            if place in actions and place in ("east", "west"):
                i["locations"][token] = "shore" if place == "east" else "bluff"
        if beat == FIRST:
            return "i_turn"
        i["kit"] = "kit" in actions
        i["upstream"] = {p: act for p, act in moves.items() if act in ("count", "order")}
        strike(s, "release" in actions or r["control"] == "kett")
        return "i_brush" if "north" in r["location"].values() else "i_beds"

    if beat == "i_brush":
        if {"share", "sort"} <= actions:
            raise ValueError("Settle one bargain for the same catch")
        i["approach"] = moves
        if not actions.intersection(("share", "sort")):
            return "i_loop"
        i["brush"] = "share" if "share" in actions else "sort"
        return "i_beds"
    if beat == "i_loop":
        if "unloop" in actions:
            i["brush"] = "escaped"
        elif "show" in actions or list(moves.values()).count("haul") == 2:
            i["brush"] = "bench"
        else:
            return "i_tree"
        return "i_beds"
    if beat == "i_tree":
        i["pen_lost"] = "prop" in actions
        i["brush"] = "propped" if i["pen_lost"] else "fallen"
        i["delay"] = not i["pen_lost"] and "helper" not in actions
        return "i_beds"
    if beat == "i_beds":
        i["off_queue"] = r.get("on_mats", 0)
        # Test is a witnessed successful dry walk, never a remote endorsement.
        i["repair_tested"] = actions == {"repair", "test"} and len(set(r["location"].values())) == 1
        i["return_route"] = {}
        if "platform" in actions:
            i["sorting_deck"] = [p for p, move in moves.items() if move == "platform"]
        for seat, action in moves.items():
            if action in ("towpath", "inland"):
                i["return_route"][seat] = action
            elif action in ("repair", "test"):
                if i["repair_tested"]:
                    i["beds"][r["location"][seat]] = ["repair"]
            elif action in actions and action != "platform":
                beds = i["beds"].setdefault(r["location"][seat], [])
                if action not in beds:
                    beds.append(action)
        return "i_watch"
    if beat == "i_watch":
        i["watches"] = {}
        for seat, action in moves.items():
            bank = r["location"][seat]
            if action == "dry":
                i["drying"].append(seat)
            elif action in actions:
                i["watches"].setdefault(bank, {}).setdefault(action, seat)
        i["beds_lost"] = sorted(set(r["location"].values()).intersection(("north", "south"))
                                - i["beds"].keys() - {r["location"][p] for p in i["drying"]})
        return "i_coat"
    if beat == "i_coat":
        i["coat_checked"] = {"tear", "blankets"} <= actions and len(set(r["location"].values())) == 1
        for seat, action in moves.items():
            if action == "window":
                s["seen"][seat].append("bluff_occupied" if "bluff" in i["locations"].values() else "no_hand_seen")
        i["search_turns"] = 3
        return "i_search" if i["missing"] else finish(s)
    if beat == "i_search":
        if "clear" in actions:
            i["delay"] = False
        for token in i["missing"][:]:
            if "tap_" + token in actions:
                i["heard"].append(token)
            if "lift_" + token in actions:
                i["missing"].remove(token)
                i["recovered"].append(token)
                i["injuries"].append(token)
                if token in i["locations"]:
                    i["locations"][token] = "dry_boards"
                else:
                    i["walker"] = "north"
        i["search_turns"] -= 1
        if i["missing"] and i["search_turns"] and actions:
            return "i_search"
        return finish(s)
    raise ValueError("Unknown impact beat")
