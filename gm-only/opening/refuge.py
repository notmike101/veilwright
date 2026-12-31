"""B09–12. Keep the true count separate from what any visitor can attest."""
FIRST = "h_bank"
PROMPTS = {
    FIRST: ("B09", "Follow the pot prints, use an agreed contact or ask the watcher whose entrance he is counting."),
    "h_meet": ("B09", "Who can offer the watcher honest work? Who brings a host under cover? A shout alerts the overseer."),
    "h_rooms": ("B10", "Clear tubs for four loft beds. Relieve the vineyard gate for four more. A damaged nursery also needs a replacement."),
    "h_route": ("B10", "Test the chair and choose its facing in private. Record arm only for an agreed public walk. Is the ladder gone? Who carries tools?"),
    "h_move": ("B10", "Move only confirmed arrivals. One household per trip, four beds per room. Check the knee, ladder, privacy and tools."),
    "h_debt": ("B11", "Do the teeth fit? What does the repeated hook mean? Let the claimant put a grievance in her own name."),
    "h_porch": ("B11", "The bearer is grappled. The runner reaches for a cord. The second exchange brings workers, then the book leaves by the gate."),
    "h_signal": ("B12", "The rain eats a voice. Try the post from inside or the cloth from the lookout. A wall hides the booth."),
    "h_count": ("B12", "Count people, not dishes. The cook has a spare. Compare the occupied floors against confirmed arrivals."),
    "h_shift": ("B12", "Who relieves an exhausted volunteer and who wakes the operator? A warning is not a move."),
}
OPTIONS = {
    FIRST: "prints washer watch",
    "h_meet": "job cover host alarm",
    "h_rooms": "tubs gate relief",
    "h_route": "chair face arm punt gear",
    "h_debt": "teeth hook hearing",
    "h_porch": "strap queue hearing",
    "h_signal": "voice lookout cloth",
    "h_count": "cups",
    "h_shift": "relief wake",
}


def menu(s, seat):
    h, beat = s["refuge"], s["beat"]
    if beat == "h_move":
        choices = ["pass"]
        if seat not in h["admitted"]:
            return choices
        for door, count in s["residents"].items():
            if not count:
                continue
            if door == "west" and not (h["west_route"] and h["private"]):
                continue
            if door == "east" and (not h["gear"] or (count == 1 and not h["passenger"])):
                continue
            for room in h["rooms"]:
                if room not in h["arrivals"]:
                    choices.append(door + "_" + room)
        return choices
    choices = OPTIONS[beat].split()
    if beat == FIRST and seat in s["agreements"]:
        choices.append("contact")
    if beat == "h_meet" and h["approach"][seat] not in ("prints", "washer", "contact"):
        choices.remove("host")
    if beat == "h_rooms":
        if not s["relay"]["shade_torn"]:
            choices.remove("relief")
    if beat == "h_route":
        choices = [a for a in choices if a not in h["work"]]
        if seat not in h["admitted"]:
            choices = [action for action in choices if action not in ("face", "arm")]
        if "gear" in choices and s["case_overboard"] and not s["case_recovered"]:
            choices.remove("gear")
    if beat == "h_porch" and h["round"] == 1:
        choices.remove("queue")
    if beat == "h_signal" and seat in h["admitted"]:
        choices.append("post")
    if beat == "h_count":
        if seat in h["admitted"]:
            choices.append("floors")
        if h["arrivals"]:
            choices.append("hosts")
    return choices + ["pass"]


def resolve(s, moves):
    h, beat = s["refuge"], s["beat"]
    a = set(moves.values()) - {"away", "pass"}
    if beat == FIRST:
        h["targeted"] = s["slots"]["shelter"] == "exposed" or s["evening"].get("approach") == "public"
        h["approach"] = moves
        for seat, act in moves.items():
            if act == "watch":
                s["seen"][seat].append("door_watch" if h["targeted"] else "cargo_watch")
        return "h_meet"
    if beat == "h_meet":
        h["alarm"] = "alarm" in a
        h["private"] = not h["alarm"] and (not h["targeted"] or bool(a & {"job", "cover"}))
        h["admitted"] = [seat for seat, act in moves.items() if act == "host"]
        h.update(rooms=[], arrivals={}, work={}, visits=0)
        return "h_rooms"
    if beat == "h_rooms":
        if "tubs" in a:
            h["rooms"].append("loft")
        if "gate" in a and (not s["relay"]["shade_torn"] or "relief" in a):
            h["rooms"].append("vines")
        h["hosts"] = moves
        return "h_route"
    if beat == "h_route":
        if a and moves["p1"] == moves["p2"]:
            raise ValueError("Name a single owner for each task")
        h["visits"] += 1
        h["work"].update({task: seat for seat, task in moves.items() if task in a})
        work = h["work"]
        if h["visits"] == 1 and a:
            return "h_route"
        h["passenger"] = "arm" in work or (h["private"] and {"chair", "face"} <= work.keys())
        h["west_route"] = s["wash"] == 1 or "punt" in work
        h["gear"] = "gear" in work
        return "h_move"
    if beat == "h_move":
        # No speculative relocation. Each token represents one witnessed arrival group.
        if len(a) > 1:
            raise ValueError("Take one group around the turn at a time")
        if a:
            door, room = a.pop().split("_")
            n = s["residents"][door]
            if door == "east" and not h["passenger"]:
                n -= 1
            if n < 1:
                raise ValueError("A consenting passenger needs a usable chair")
            s["residents"][door] -= n
            h["arrivals"][room] = {"from": door, "count": n}
            if len(h["arrivals"]) < len(h["rooms"]) and any(len(menu(s, p)) > 1 for p in moves):
                return "h_move"
        # Without visitors Pella can still act, but only on the intact, unwatched route.
        if (not h["admitted"] and not h["targeted"] and not h["alarm"]
                and s["wash"] == 1 and not s["relay"]["shade_torn"]):
            h["arrivals"]["vines"] = {"from": "west", "count": s["residents"]["west"], "escort": "pella"}
            s["residents"]["west"] = 0
        return "h_debt"
    if beat == "h_debt":
        for seat, act in moves.items():
            if act in ("teeth", "hook"):
                s["seen"][seat].append("two_match" if act == "teeth" else "voluntary_departure")
        h["hearing"] = "hearing" in a or a == {"teeth", "hook"}
        h["book"] = "porch"
        if h["hearing"]:
            return "h_signal"
        h.update(round=1, loose=False)
        return "h_porch"
    if beat == "h_porch":
        h["loose"] |= "strap" in a
        if "hearing" in a or ("queue" in a and h["loose"]):
            h.update(book="loft", hearing="hearing" in a)
            return "h_signal"
        if h["round"] == 3:
            h["book"] = "taken"
            return "h_signal"
        h["round"] += 1
        return "h_porch"
    if beat == "h_signal":
        h["signal"] = "post" if "post" in a else "cloth" if a == {"cloth", "lookout"} else None
        return "h_count"
    if beat == "h_count":
        h["checked"] = a == {"floors", "hosts"}
        for seat, act in moves.items():
            if act == "hosts":
                s["seen"][seat].append("arrived_" + str(sum(group["count"] for group in h["arrivals"].values())))
            if act == "floors":
                s["seen"][seat].append("remaining_" + str(sum(s["residents"].values())))
        return "h_shift"
    if beat == "h_shift":
        h["shift"] = moves
        h["remaining"] = sum(s["residents"].values())
        if h["remaining"] + sum(group["count"] for group in h["arrivals"].values()) != 8:
            raise ValueError("Reconcile the actual people")
        s["slots"]["refuge"] = {0: "clear", 8: "full"}.get(h["remaining"], "half")
        return None
    raise ValueError("Unknown visit")
