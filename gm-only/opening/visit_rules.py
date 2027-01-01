"""Compile the referee's two exchanges into guarded, actor-owned lever uses."""
from functools import cache

from goals import Use
from invitations import SEATS, STOPS, take
from visit_labels import LABELS

# Dependencies are checked when each player acts. Only a working wheel can
# change the result for otherwise identical legal inputs (X03 cart allocation).
REQUIRES = {("X03", "carry"): "X01_wheel", ("Y03", "ask"): "Y01_deck",
            ("Y03", "promise"): "Y01_deck", ("Z03", "challenge"): "Z02_guide",
            ("Z03", "cup"): "Z01_learned"}


def result(code, choices, wheel):
    prior = {"X01": {"wheel": wheel}, "Y01": {"deck": True},
             "Z01": {"learned": True}, "Z02": {"guide": True}}
    # Only earlier stops can affect offers, including the Y/Z ordering checks.
    state = dict(beat=STOPS[code][0], optional={k: v for k, v in prior.items() if k < code},
                 evening={"access": dict.fromkeys(SEATS, "lamp")},
                 rise={"location": dict.fromkeys(SEATS, "south" if code == "C13" else "north")},
                 impact={"missing": []})
    for pair in (choices[:2], choices[2:]):
        take(state, code, dict(zip(SEATS, pair)))
    facts = []
    for key, value in state["optional"][code].items():
        if value is True:
            facts.append(key)
        elif key == "trainer" and value:
            facts.append("trainer_" + ("Lead" if value == SEATS[0] else "Partner"))
        elif isinstance(value, str):
            facts.append(key + "_" + value)
        # Individual choices already live on the acting object, never in a cue.
    return tuple(facts)


def cases(code, axes, last, wheel, prefix=()):
    """Collapse equal continuations. Each earlier turn sets exactly one choice."""
    if len(prefix) == 3:
        if code == "X03" and {prefix[2], last} in ({"bars", "trough"}, {"crew", "household"}):
            return ()  # Other seat can retry with a compatible intention.
        return (((), result(code, prefix + (last,), wheel)),)
    choices = axes[len(prefix)]
    groups = {}
    for move in choices:
        tail = cases(code, axes, last, wheel, prefix + (move,))
        groups.setdefault(tail, []).append(move)
    rows = []
    for tail, matches in groups.items():
        stem = f"{code}_P{len(prefix)}_"
        tests = ((stem + matches[0],) if len(matches) == 1 else
                 tuple("-" + stem + move for move in choices if move not in matches))
        rows.extend((tests + guards, facts) for guards, facts in tail)
    return tuple(rows)


# Only shared consequences go in notifications. Never announce an individual purchase.
CUES = {
    "X01": ("wheel", "The cow clears the lane. Keep the cart.", "The wheel buckles. Move the grain on foot."),
    "X02": ("dance", "The weights balance. The sun turns.", "The plate stays dark."),
    "X03": ("meal", "Both stores survive. The kitchen can serve.", "One store is short. No spare meal."),
    "A13": ("cliff", "The second tie holds under load.", "The cliff comes down with the tie."),
    "A14": ("hot_meal", "A separate fee buys a hot supper.", "The bowls go back cold."),
    "B13": ("alive", "The herd moves clear of the salt.", "Count the loss before the runners pass."),
    "B14": ("crops", "The stones give. The thaw reaches the beds.", "Ice holds across the beds."),
    "Y01": ("deck", "The class can lend the portable floor.", "No portable floor is available."),
    "Y02": ("injury", "A helper needs care under the pantry roof.", "The helper reaches the garden safely."),
    "Y03": ("loan", "The class lends its floor for sorting.", "Leave without a borrowed floor."),
    "C13": ("route_broken_box", "The box step is still broken.", "The guest has another way upstairs."),
    "C14": ("escaped", "The gate swings clear of the cat.", "The gate is still cut off."),
    "Z01": ("learned", "You can brace the next fold with a cup.", "The fold closes too fast to follow."),
    "Z02": ("guide", "The missing guide can challenge the print.", "No guide to challenge the press."),
    "Z03": ("print", "The punch stops. Keep the sheet.", "The sheet goes under the punch."),
    "Z04": ("", "", "Each visitor keeps their own answer."),
}


@cache
def turns(code):
    first = STOPS[code][2].split() + ["pass"]
    last = STOPS[code][4].split() + ["pass"]
    if code == "Z03":
        last.append("cup")
    if set(first + last) != set(LABELS[code][1]) | {"pass"}:
        raise ValueError("Incomplete visit labels")
    rules = []
    key = code.lower() + "_"
    for step, actions in enumerate((first, first, last, last)):
        actor = "Member " + ("" if step % 2 == 0 else "-") + code + "_Lead"
        stage = code + ("_Enter" if not step else f"_T{step}")
        for action in actions:
            guards = [stage, f"-{code}_T{step+1}", "-" + code]
            if (code, action) in REQUIRES:
                guards.append(REQUIRES[code, action])
            write = f"{code}_T{step+1}"
            if step < 3 and code != "Z04":
                write += f" {code}_P{step}_{action}"
            personal = f"{code}_Choice{step // 2}_{action}"
            if step < 3:
                rules.append(Use(key + action, " ".join(guards), actor, write, personal,
                                 ("Your companion acts next.", "The first hand may act again.",
                                  "Your companion may answer or pass.")[step]))
                continue
            for wheel in ((False, True) if code == "X03" else (True,)):
                check = guards.copy()
                if code == "X03":
                    check.append("X01_wheel" if wheel else "-X01_wheel")
                early = first if wheel else [m for m in first if m != "carry"]
                for tests, facts in cases(code, (early, early, last), action, wheel):
                    effects = " ".join([write] + [code + "_" + f for f in facts])
                    flag, yes, no = CUES[code]
                    cue = yes if flag in facts else no
                    rules.append(Use(key + action, " ".join([*check, *tests]), actor, effects,
                                     personal, cue + " Take the return path."))
    for condition, outcome, cue in (
            ("_T4", "Settled", "Back at the crossing. Both choices stand."),
            ("_Enter -" + code + "_T4", "Withdrawn", "Back at the crossing. No bargain was made.")):
        rules.append(Use(key + "return", code + condition + " -" + code, "Member",
                         code + " " + code + "_" + outcome, code + "_Returned", cue))
    return tuple(rules)
