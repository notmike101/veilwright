"""B05–08. The work order records preparations. Nothing here operates the rig."""

FIRST = "r_path"
PROMPTS = {
    FIRST: ("B05", "Follow the stands east or stay at the slip? A white sleeve vanishes against spray. Who supplies a dark backing?"),
    "r_fork": ("B05", "The long arm forces the short one up. Free the boot with support, lift clear or sacrifice the nursery shade."),
    "r_answer": ("B05", "Repeat two dips and return the final position. A runner can carry a conditional split offer now. A reply comes later."),
    "r_bank": ("B06", "One visitor watches the bank, the other the rear log. In town, inspect the sketch or try the basket behind the rail."),
    "r_hearth": ("B06", "A hearth tips as a cook reaches for a purse. Warn both people or protect dinner and retrieve the purse together."),
    "r_shares": ("B07", "Nine counters at full delivery. Ask separately about food and the maker, or what the crew was promised."),
    "r_price": ("B07", "Who accepts the shortfall? Agree future work, share the recovery risk, try for the tools or leave them."),
    "r_chest": ("B07", "The hook bars the plank. The coil moves from chest to skiff to shore. Which way can a partner get around?"),
    "r_joint": ("B07", "Take the strain off both ends of the sample. Pulling tight locks it. Ask who will work in the rain."),
    "r_reply": ("B08", "Allow the actual out-and-back trip. Did a willing crew confirm the order or did only a sketch come back?"),
    "r_method": ("B08", "Choose a method to rehearse. Ask a worker to take one essential part away, then recheck both stations."),
    "r_trial": ("B08", "At the cradle use a separate basket and clear the escape. The live sweep stays slack."),
    "r_crew": ("B08", "Confirm staffed stations, escape gear and actual trials. Guide means a tested fixed pickup. Leave unfinished jobs open."),
    "r_order": ("B08", "Verify the actual delivery and return, or leave the rehearsal incomplete. Never release a working line."),
}


def menu(s, seat):
    r, beat = s["relay"], s["beat"]
    if beat == FIRST:
        actions = ["east", "town", "backing"]
    elif beat == "r_fork":
        actions = ["pole", "boot", "support", "cut", "mend"]
    elif beat == "r_answer":
        actions = ["repeat", "answer", "wrong", "runner"]
    elif beat == "r_bank":
        actions = ["shore", "rear", "cancel"] if r["east"] else ["sketch", "basket", "rail"]
    elif beat == "r_hearth":
        actions = ["warn", "pour", "paddle"]
        if "spare_line" in s["evening"]["jobs"]:
            actions.append("heel")
    elif beat == "r_shares":
        actions = ["bargain", "wages"]
    elif beat == "r_price":
        actions = ["share", "challenge", "loan"]
        if r["accounts"]:
            actions += ["repair", "gift"]
    elif beat == "r_chest":
        actions = ["back", "gate", "vote", "loan"]
    elif beat == "r_joint":
        actions = ["left", "right", "pull", "decline"]
    elif beat == "r_reply":
        actions = ["confirmed", "sketch"]
    elif beat == "r_method":
        actions = ["split", "wing", "shoe", "bare"]
    elif beat == "r_trial":
        actions = ["basket", "rail"]
    elif beat == "r_crew":
        actions = {"split": ["bows", "planks"], "wing": ["shoulders", "lifters"],
                   "shoe": ["cradle", "guide"]}[r["method"]]
    elif beat == "r_order":
        actions = {"split": ["margins", "band", "relay"], "wing": ["slip", "test"],
                   "shoe": ["lookout", "escape"]}[r["method"]]
        if r["method"] == "split":
            if not (r["east"] or r["reply"]):
                actions.remove("band")
            if not (r["signal"] and r["east"]):
                actions.remove("relay")
    else:
        raise ValueError("Unknown station")
    return actions + ["pass"]


def resolve(s, moves):
    beat, r = s["beat"], s["relay"]
    a = set(moves.values()) - {"pass", "away"}
    if beat == FIRST:
        if {"east", "town"} <= a:
            raise ValueError("Resolve a separated journey at the table")
        r.update(east="east" in a, backing="backing" in a)
        return "r_fork"
    if beat == "r_fork":
        r["shade_torn"] = "cut" in a and "mend" not in a
        r["keeper"] = not r["shade_torn"] and ("pole" in a or a in ({"boot", "support"}, {"cut", "mend"}))
        return "r_answer"
    if beat == "r_answer":
        r["signal"] = r["keeper"] and r["backing"] and a == {"repeat", "answer"}
        r["sent"] = "runner" in a
        if r["sent"]:
            r["dispatch_seq"] = s["seq"]
        r["reply"] = False
        return "r_bank"
    if beat == "r_bank":
        for seat, act in moves.items():
            if act not in ("pass", "away"):
                s["seen"][seat].append({"shore": "lifting_soil", "rear": "lifting_log",
                    "cancel": "shared_anchor", "basket": "sweep_arc", "rail": "pinch",
                    "sketch": "suspected_cracks"}[act])
        r["failure_observed"] = a == {"shore", "rear"} or "cancel" in a
        r["basket_test"] = a == {"basket", "rail"}
        return "r_hearth" if r["east"] else "r_shares"
    if beat == "r_hearth":
        if "warn" in a and "pour" in a:
            raise ValueError("Resolve the warning before tipping the pot")
        r["dinner_lost"] = not ("warn" in a or "heel" in a)
        r["hearth"] = moves
        r["purse_safe"] = bool({"warn", "paddle"} & a)
        return "r_shares"
    if beat == "r_shares":
        for seat, act in moves.items():
            if act in ("bargain", "wages"):
                s["seen"][seat].append("nine_less_five" if act == "bargain" else "seven_promised")
        r.update(accounts=a == {"bargain", "wages"}, shortfall=3, kit=False, willing=False)
        return "r_price"
    if beat == "r_price":
        if "challenge" in a:
            if len(a) != 1:
                raise ValueError("Choose bargaining or the contested route")
            r["exchange"] = 0
            return "r_chest"
        if len(a) > 1 and a != {"repair", "gift"}:
            raise ValueError("Agree on one settlement")
        r["terms"] = moves
        if "repair" in a:
            r["shortfall"] -= 2
        if "gift" in a:
            r["shortfall"] -= 1
        r["willing"] = r["kit"] = bool({"loan", "share"} & a) or r["shortfall"] == 0
        return "r_joint" if r["kit"] else "r_method"
    if beat == "r_chest":
        r["exchange"] += 1
        if "loan" in a or a == {"vote", "gate"}:
            r.update(kit=True, willing=True, terms=moves)
        elif a == {"back", "gate"}:
            r["kit"] = True
        elif a and r["exchange"] < 3:
            return "r_chest"
        return "r_joint" if r["kit"] else "r_method"
    if beat == "r_joint":
        r["joint"] = a == {"left", "right"}
        if "decline" in a:
            r["willing"] = False
        return "r_reply" if r["sent"] else "r_method"
    if beat == "r_reply":
        if len(a) > 1:
            raise ValueError("Resolve the reply first")
        r["reply"] = "confirmed" in a
        if r["reply"]:
            r["reply_seq"] = s["seq"]
        return "r_method"
    if beat == "r_method":
        if len(a) > 1:
            raise ValueError("Resolve the primary plan")
        r["method"] = next(iter(a), "bare")
        if r["method"] == "bare":
            s["slots"]["rig"] = "bare"
            return None
        if r["method"] == "shoe" and not r["basket_test"]:
            return "r_trial"
        return "r_crew"
    if beat == "r_trial":
        r["basket_test"] = a == {"basket", "rail"}
        return "r_crew"
    if beat == "r_crew":
        r["stations"] = moves
        return "r_order"
    if beat == "r_order":
        method = r["method"]
        stations = set(r["stations"].values())
        r["delivery"] = moves
        if method == "split":
            ready = (stations == {"bows", "planks"} and r.get("joint")
                     and a in ({"relay", "margins"}, {"band", "margins"}))
        elif method == "wing":
            ready = (stations == {"shoulders", "lifters"} and a == {"slip", "test"}
                     and r.get("joint"))
        else:
            ready = (stations == {"cradle", "guide"} and a == {"lookout", "escape"}
                     and r["basket_test"])
        s["slots"]["rig"] = method if ready and r["kit"] and r["willing"] else "bare"
        return None
    raise ValueError("Unknown order")
