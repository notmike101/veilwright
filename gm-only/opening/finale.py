"""GM-only C09–12. Separate what was offered, authorized, heard and paid."""
FIRST = "f_coat"
PROMPTS = {
    "f_coat": ("C09", "A wet needle, a kink of thread. Put an arm through the black sleeve, tension the thread or compare the two cuts."),
    "f_return": ("C09", "Sol wants room for one sentence. Offer a place, return a dry coat, ask about the pocket or demand five names. A stool may stay quiet."),
    "f_bills": ("C10", "The thumbprints at the foot of two bills look alike. Take the crew promise, the cook's charge or the household claim."),
    "f_price": ("C10", "Agree who takes the first counters. A meal feeds eight tonight. It cannot pay yesterday's cook. Who will ask again at the next crossing?"),
    "f_glove": ("C11", "The start board latches up. A glove slips underneath. Call a stop. Will the operator yield or lock the chain?"),
    "f_blind": ("C11", "Hide the answering ladle with a coat in mid-pull. Wait, cut a sight slit or travel blind?"),
    "f_handover": ("C11", "Repeat a good order for a substitute. Will the new hand look underneath before taking the strain?"),
    "f_wages": ("C11", "An apprentice asks what a safe refusal earns. Share a shift, promise to ask for wages or decline."),
    "f_offer": ("C12", "Two seats stand together. Offer one version to a willing keeper, or put the scrap away. Whose word is it?"),
    "f_room": ("C12", "Use only the offered detail. Ask permission again at the door for a private keeper or an open room. Anyone can withdraw."),
    "f_bowl": ("C12", "A sleeve rustles. Take water or wood, tip the bowl or bring it to a guest. What would you still trust the other to hold? Stop on the action."),
}
ACTIONS = {
    "f_coat": "wear thread compare",
    "f_return": "dry",
    "f_bills": "crew cook household",
    "f_price": "hear meal",
    "f_glove": "stop yield lock pull",
    "f_blind": "hide wait slit pull",
    "f_handover": "repeat inspect obey",
    "f_wages": "decline",
    "f_offer": "old",
    "f_room": "",
    "f_bowl": "water wood tip guest",
}

CLAIMANTS = {
    "palm": "shed keepers",
    "slip": "company and north ferry",
    "bridge": "gardeners of the torn span",
    "loose": "owners of scattered wood",
    "root": "owners of the joined remainder",
    "held": "households who furnished the alternative",
}
CURRENTS = {
    "palm": "The buyer offers winter boxes. Which household will take one across the broken sheds?",
    "slip": "An apprentice chalks an open stage on dry boards. Ask who lends the first plank.",
    "bridge": "The inn slings a hammock for the last ferry guest. Leave the north leaf closed.",
    "loose": "A woman counts a new chicken run among the lost lengths. Who pays for the fence already mended?",
    "root": "One end of the wood still moves with the other. Who stands watch over the joined lengths tonight?",
    "held": "A boy calls the warning a false alarm under a sound roof. Where should they store the gear?",
}
ACCOUNTS = {
    "silent": "Two breakfast places stand ready. Leave the door shut and let earlier talk travel on its own.",
    "single": "Ask the keeper to show one detail again within the same room. Who could correct the smallest mistake?",
    "pair": "Give each version its own leaf. Ask each keeper separately which detail deserves a pupil.",
    "chorus": "Keep the differences. Have each keeper choose what remains in that room even when the chairs go back.",
}


def table(s):
    # Sol has one coat. Place him at the first occupied landing in this
    # order. Nobody crosses the river or leaves an upstream watch here.
    banks = s["rise"]["location"]
    bank = next((b for b in ("north", "south") if b in banks.values()), None)
    return [p for p, b in banks.items() if b == bank]


def together(s):
    banks = set(s["rise"]["location"].values())
    return len(banks) == 1 and banks <= {"north", "south"}


def menu(s, seat):
    beat, f = s["beat"], s["finale"]
    if s["rise"]["location"][seat] == "away":
        return ["away"]
    if s["rise"]["location"][seat] == "upstream" and beat not in ("f_offer", "f_room", "f_bowl"):
        return ["pass"]
    if beat in (FIRST, "f_return") and seat not in table(s):
        return ["pass"]
    choices = ACTIONS[beat].split()
    if beat == "f_return" and seat in f["table"]:
        choices += ["place", "seed", "names"]
        if s["available"] and s["slots"]["shoe"] != "lost" and s["holder"] in (seat, "sol"):
            choices.append("stool")
    if beat == "f_price":
        if f["compared"] and f["proceeds"]:
            choices += ["crew_first", "cook_first"]
        if (s["impact"]["outcome"] in ("loose", "root", "slip", "bridge")
                and s["relay"].get("terms", {}).get(seat) != "repair"):
            choices.append("sort")
    if beat == "f_wages" and all(f["tests"].values()):
        choices += ["share", "promise"]
    if beat == "f_offer":
        if f["sol"] == "invited" and seat in f["table"]:
            choices.append("fen")
        if all(f["tests"].values()):
            choices.append("drill")
        account = s["morning"]["account"]
        if (s["slots"]["proof"] == "open" and account["supported"] and account["public"]
                and not account["breach"] and account["words"]
                and all(account["permissions"].get(p) == "post" for p in ("p1", "p2"))):
            choices.append("correction")
    if beat == "f_room" and seat in f["offers"]:
        choices += ["public", "private", "withdraw"]
    return choices + ["pass"]


def price(s, moves):
    f = s["finale"]
    f["answers"] = dict(moves)
    f["supper"] = sorted({s["rise"]["location"][p] for p, act in moves.items() if act == "meal"})
    # B07 replaces a two-counter maker claim with work and/or forgives one wage.
    gap = s["relay"]["shortfall"]
    owed = {"crew": 7 - int(gap in (0, 2)), "cook": 3, "maker": 2 if gap >= 2 else 0}
    f["claims"] = owed
    left = f["proceeds"]
    votes = set(moves.values())
    paid = dict.fromkeys(owed, 0)
    if f["compared"] and votes in ({"crew_first"}, {"cook_first"}):
        order = ("crew", "cook", "maker") if "crew_first" in votes else ("cook", "maker", "crew")
        for creditor in order:
            paid[creditor] = min(owed[creditor], left)
            left -= paid[creditor]
    f["paid"] = paid
    f["unassigned"] = left
    f["due"] = {key: owed[key] - paid[key] for key in owed}
    f["hearing"] = ("next open crossing" if "hear" in votes else "time unagreed") if any(f["due"].values()) else None
    f["sorting"] = [seat for seat, act in moves.items() if act == "sort"]  # Contingent, no cash.


def room(s, moves):
    f = s["finale"]
    words = {
        "fen": "Leave a place for Fen Rain.",
        "drill": "Anyone can stop a lift. Keep the ladle in sight. A new hand looks again.",
        "old": "The singer worked the release alone.",
        "correction": s["morning"]["account"]["words"],
    }
    f["tellings"] = []
    f["withheld"] = {}
    for seat, version in f["offers"].items():
        audience = moves[seat]
        if audience not in ("public", "private"):
            f["withheld"][seat] = version
            continue
        # Consent covers this sanitized version and this room only. No previous
        # witnesses or listeners are implicitly invited into the room.
        f["tellings"].append(dict(version=version, words=words[version], seat=seat,
                                  bank=s["rise"]["location"][seat],
                                  audience="invited room" if audience == "public" else "one private keeper",
                                  witness={"fen": "Sol", "drill": "operators", "old": "old slip",
                                           "correction": "authorized board copy"}[version]))


def finish(s, moves):
    f, impact, slots = s["finale"], s["impact"], s["slots"]
    f["bowl"] = dict(moves)
    if together(s) and set(moves.values()) == {"water", "wood"}:
        f["tellings"].append(dict(version="water", words=None, seat="both",
                                  bank=s["rise"]["location"]["p1"], audience="one willing guest",
                                  witness="operators of the bowl"))
    versions = sorted({entry["version"] for entry in f["tellings"]})
    f["versions"] = versions
    slots["account"] = ("silent", "single", "pair", "chorus")[min(len(versions), 3)]
    after = [CURRENTS[impact["outcome"]], ACCOUNTS[slots["account"]]]
    if impact["stage_lost"] and impact["outcome"] != "slip":
        after.append("A player marks the floor of an inn for the company without a stage.")
    if impact["missing"]:
        after.append("Begin the search at each last sighting. Keep a dry blanket ready. Assume no death.")
    if impact["injuries"]:
        after.append("Ask who takes the injured workers' shifts and what work those helpers must leave undone.")
    if impact["displaced"]:
        after.append("Find supper and beds for those who cannot go home. Check the promised boards first.")
    if not any((impact["missing"], impact["injuries"], impact["displaced"])):
        after.append("Someone leaves a warm meal at the landing and goes before anyone asks a name.")
    if slots["shelter"] == "exposed":
        after.append("Pella warns Jori privately and looks for a season's work away from the company.")
    if s["case_overboard"] and not s.get("case_recovered"):
        after.append("Ask the smith which job must wait for the lost tools.")
    elif s.get("settlement") == "four_with_guarantor":
        after.append("The smith sets out four blades. Who waits for a turn?")
    if "fen" in versions:
        after.append("Sol embroiders the agreed sentence inside the cuff.")
    elif f["sol"] == "left":
        after.append("Leave the last stitch open. Sol has taken the needle.")
    else:
        after.append("Sol keeps the second stool at his own table.")
    if f["cover"] == "share":
        after.append("The apprentice learns the stop with one shift protected. Ask who shares the next.")
    elif f["cover"] == "promise":
        after.append("A promise buys no wages. Offer Iri the first shift at the cost of a house payment if present.")
    else:
        after.append("The apprentice leaves the peg empty. Who else can afford to call a halt?")
    if f["sorting"]:
        after.append("Check dry lengths with a willing buyer before entering even one salvage counter.")
    if f["supper"]:
        after.append("Set eight bowls out at each offered table. Yesterday's credit stays on its own bill.")
    if f["due"]["cook"]:
        after.append("The cook folds the unpaid bill into the empty breadcloth.")
    if s["rise"].get("on_mats"):
        after.append("Two walkers slept on the high ledge. Keep them out of the queue. Who returns their mats?")
    if impact.get("sorting_deck"):
        after.append("The class needs its floor back. Whose work can move to a windowsill?")
    if s["relay"].get("replacement"):
        after.append("Eight ate from the cart. The old bill still stands.")
    side = s.get("optional", {})
    if "Z03" in side:
        after.append("Hang the print in a willing doorway." if side["Z03"]["print"] else
                     "Lay the sheet on the mill floor. Let two hands prick a new sky.")
    if side.get("C14", {}).get("trainer"):
        after.append("The gate is shut. Who shows a tame bird its first uphill stride?")
    f["epilogue"] = after


def resolve(s, moves):
    beat, f = s["beat"], s["finale"]
    acts = set(moves.values())
    if beat == FIRST:
        f.update(table=table(s), coat=dict(moves),
                 mended=together(s) and acts == {"wear", "thread"})
        return "f_return"
    if beat == "f_return":
        f.update(returns=dict(moves), stool="quiet" if "stool" in acts else "unused",
                 sol="left" if "names" in acts else "invited" if "place" in acts else "own_table")
        if "names" in acts:
            f["mended"] = False
        for seat, act in moves.items():
            if act == "seed" and f["sol"] != "left":
                s["seen"][seat].append("fen_woke_sol_with_a_seed")
            if f["coat"][seat] == "compare" and seat in f["table"]:
                s["seen"][seat].append("different_sleeve_cuts")
        return "f_bills"
    if beat == "f_bills":
        i = s["impact"]
        f.update(bills=dict(moves), compared=together(s) and acts == {"crew", "cook"},
                 household=CLAIMANTS[i["outcome"]], proceeds=3 * i["delivered"] if i["outcome"] == "palm" else 0)
        return "f_price"
    if beat == "f_price":
        price(s, moves)
        f.update(tests={}, equipment={})
        return "f_glove"
    if beat in ("f_glove", "f_blind", "f_handover"):
        pairs, following = {
            "f_glove": (({"stop", "yield"}, {"stop", "lock"}), "f_blind"),
            "f_blind": (({"hide", "wait"}, {"hide", "slit"}), "f_handover"),
            "f_handover": (({"repeat", "inspect"},), "f_wages"),
        }[beat]
        f["equipment"][beat] = dict(moves)
        f["tests"][beat] = together(s) and acts in pairs
        return following
    if beat == "f_wages":
        f["wages"] = dict(moves)
        f["cover"] = "share" if "share" in acts else "promise" if "promise" in acts else "none"
        return "f_offer"
    if beat == "f_offer":
        f["offers"] = {p: a for p, a in moves.items() if a not in ("away", "pass")}
        return "f_room"
    if beat == "f_room":
        room(s, moves)
        return "f_bowl"
    if beat == "f_bowl":
        finish(s, moves)
        return None
    raise ValueError("Unknown finale beat")
