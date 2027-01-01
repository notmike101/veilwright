"""Full course. One physical level with returnable side visits."""
from dataclasses import replace
from itertools import product
import json
from math import dist

import day_one
import day_two
import day_three
import goals
from goals import Use
from invitations import STOPS
import third_a
import third_b
import third_c
from visit_labels import LABELS
from visit_rules import turns

LEVEL = "VW_All52"
# Anchor, open window. Defer approach until both actors have registered.
WINDOWS = {
    "approach": ("A03", "A02 -Stage -Post"),
    "depart": ("A05", "A04 -A05 -A05_Change"),
    "a_model": ("A09", "A08 -A09 -A09_Current"),
    "a_fit": ("A10", "A10_Access -A10 -A10_Taut"),
    "r_path": ("B05", "B04 -B05 -B05_Path"),
    "r_bank": ("B06", "B05 -B06 -B06_Shore -B06_Trial"),
    "c_gap": ("C02", "C01_South -C02 -C02_Called"),
    "f_coat": ("C09", "C08 -C09 -C09_Worn"),
}
EXTRA = {
    "B06": {"b06_crew": ("Unload eight crew portions", 7, 4),
            "b06_home": ("Unload eight household portions", 7, 12)},
    "C01": {"c01_south": ("Take the southern post", 3, 13),
            "c01_mats": ("Escort two walkers uphill", 8, 7)},
    "C07": {"c07_deck": ("Borrow the sorting floor", 8, 9)},
}
CARRY = (
    Use("b06_crew", "B05 -B06 B05_East X03_cart_crew -B06_Fed", "Member", "B06_Fed B06_Crew",
        "B06_Carrier", "Eight portions go to the east crew. Nothing remains on the cart."),
    Use("b06_home", "B05 -B06 X03_cart_household -B06_Fed", "Member", "B06_Fed B06_Home",
        "B06_Carrier", "The household receives all eight portions."),
    Use("c01_south", "B12 -C01 C01_Awake", "Member", "C01 C01_South",
        "C01_Guide", "Both visitors take the south post. Call the north crew from here."),
    Use("c01_mats", "B12 -C01 C01_Awake X02_trough X03_grain", "Member", "C01 C01_Mats",
        "C01_Escort", "Two people reach the mats. Leave the first gap call to your partner."),
    Use("c07_deck", "C06 -C07 Y03_loan -C07_Deck", "Member", "C07_Deck",
        "C07_Sorter", "The platform takes the sorting baskets. The bed still needs a dry floor."),
)


def idle(peers):
    # Set-only flags. Each visit is either unopened, in progress, or returned.
    # Earlier Y/Z stops cannot open after later numbered stops.
    for closed in product((False, True), repeat=len(peers)):
        yield " ".join(c if done else "-" + c + "_Enter" for c, done in zip(peers, closed))


def entries(code, peers):
    _, window = WINDOWS[STOPS[code][0]]
    if code in ("Z01", "Z02", "Z03"):
        window += " -Q8_Missing"
    if code in ("C14", "Z01", "Z02", "Z03"):
        window += " -C01_South"
    others = []
    for peer in peers:
        if peer == code or (peer > code and peer[0] == code[0] and
                            (code.startswith("Y") or peer <= "Z03" and code.startswith("Z"))):
            window += " -" + peer + "_Enter"
        else:
            others.append(peer)
    for guard in idle(others):
        yield Use(code.lower() + "_enter", (window + " " + guard).strip(), "Member",
                  code + "_Enter", code + "_Lead", "Choose first. Your companion answers. Return to withdraw.")


def core_rules(original):
    # Keep the released generator files untouched. Verify the assembled rows
    # against the complete released text before adding any new conditions.
    prior = [r for _, rows in day_two.batches() for r in rows]
    prior.extend(day_three.DAWN)
    prior.extend(replace(r, world=r.world + " C01_Awake") if r.marker in third_a.STATIONS["C01"]
                 else r for r in third_a.RULES)
    prior.extend(third_b.RULES)
    prior.extend(third_c.RULES)
    if goals.render(day_three.LEVEL, prior) != original:
        raise ValueError("Reconcile core rules before extending")
    return prior + list(CARRY)


def place(plan, scene, key, label, at):
    if not label.isascii() or not label.isprintable() or not label.strip():
        raise ValueError("Invalid label")
    if any(key == r["key"] or dist(at, r["at"]) < 2 for r in plan["placements"]):
        raise ValueError("Duplicate or overlapping item")
    scene["controls"].append(key)
    plan["placements"].append(dict(kind="item", scene=scene["scene"], key=key, id=goals.item_id(key),
                                   template=day_one.TEMPLATE, label=scene["scene"] + " - " + label,
                                   at=at, rotation=[0, 0, 0, 1], scale=0.78))


def build():
    plan, original = day_three.build()
    book = json.loads((goals.HERE.parent / "design/inventory.json").read_text(encoding="utf8"))
    optional = {s["id"]: s for s in book["scenes"] if not s["quest"]}
    if optional.keys() != STOPS.keys() or LABELS.keys() != STOPS.keys():
        raise ValueError("Incomplete optional inventory")
    core = {s["scene"]: s for s in plan["scenes"]}
    peers = {}
    for code, (beat, *_) in STOPS.items():
        peers.setdefault(WINDOWS[beat][0], []).append(code)
    for anchor, controls in EXTRA.items():
        z, x = divmod(list(core).index(anchor), 4)
        for key, (label, dx, dz) in controls.items():
            place(plan, core[anchor], key, label, [16*(3-x if z % 2 else x)+dx, 0, 16*z+dz])
    owners = {k: s for s, row in core.items() for k in row["controls"]}
    owners["fork"] = "A03"  # Still usable during the approach window.
    rules = []
    for rule in core_rules(original):
        if rule.marker == "c02_keeper":
            rule = replace(rule, actor=rule.actor + " -C01_Escort")
        for guard in idle(peers.get(owners[rule.marker], [])):
            rules.append(replace(rule, world=(rule.world + " " + guard).strip()))
    index = [0, 0, 0]
    for code, (beat, *_) in STOPS.items():
        row = optional[code]
        anchor = WINDOWS[beat][0]
        scene = dict(scene=code, site=row["site"], quest=None, anchor=anchor, next=anchor, controls=[])
        plan["scenes"].append(scene)
        day = row["day"] - 1
        z, x = divmod(index[day], 2)
        index[day] += 1
        title, moves = LABELS[code]
        if moves.keys() & {"enter", "pass", "return"}:
            raise ValueError("Reserved visit marker")
        labels = {"enter": title, **moves, "pass": "Pass this turn", "return": "Return to the crossing"}
        for i, (action, label) in enumerate(labels.items()):
            r, c = divmod(i, 4)
            place(plan, scene, code.lower() + "_" + action, label,
                  [64 + 16*x + 2 + 4*c, 0, 48*day + 16*z + 2 + 4*r])
        rules.extend(entries(code, peers[anchor]))
        rules.extend(turns(code))
    if {r.marker for r in rules} != {p["key"] for p in plan["placements"]}:
        raise ValueError("Unbound control")
    plan.update(level=LEVEL, extent=[96, 144], uses=len(rules))
    return plan, goals.render(LEVEL, rules)


if __name__ == "__main__":
    day_one.emit(build, "visits-", __doc__)
