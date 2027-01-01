"""Emit the bounded GM-only Q1 Osiris goal. No editor, engine or user data."""
from dataclasses import dataclass
import json
from pathlib import Path
from uuid import UUID, uuid5

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parents[1] / ".local/opening/goals/VW_Opening.txt"
NAMESPACE = UUID("3b9b2db1-8faf-48b1-b0a8-33a2e359a301")
PREFIX = "VW_Open_"
LEVER_TEMPLATE = "PUZ_Lever_Floor_A_b2caaad3-a783-43ea-a371-dcb77628823d"


def item_id(marker):
    return str(uuid5(NAMESPACE, "item:" + marker))


@dataclass(frozen=True)
class Use:
    marker: str
    world: str
    actor: str
    set_world: str
    set_actor: str
    public: str


# Space-separated flag names. A minus means the flag must still be absent.
RULES = (
    Use("apron", "-A01", "", "Stopped A01", "Member Stopped",
        "The song stops. The company lowers the cloth. Another adventurer can signal above or brake below."),
    Use("bank", "-A01", "", "Caught A01", "Member Caught",
        "The bank takes the weight. The pots are safe. Another adventurer can signal above or brake below."),
    Use("shelf", "A01 -A02", "-Member", "Signalled A02", "Member Signalled",
        "The masks see the trapped foot and lower their poles. Splice at the fork or leave both lines and inspect the wall."),
    Use("drum", "A01 -A02", "-Member", "Braked A02", "Member Braked",
        "The drum stops. The foot slips free. Splice at the fork or leave both lines and inspect the wall."),
    Use("fork", "A02 -Spliced -Stage -Post", "Member", "Spliced", "Spliced",
        "One length goes back into the show. One goes to the cleat. Compare the two sides of the wall."),
    Use("stage", "A02 -Stage", "Member -Post", "Stage", "Stage",
        "The painted ring lies flat. The wall hides the hauling post. Compare both views before trying the model."),
    Use("catch", "A02 -Post", "Member -Stage", "Post", "Post",
        "Upstream is clear. The wall hides the water below. Compare both views before trying the model."),
    Use("model", "Stage Post -Tree", "Member", "Tree", "Tree",
        "The tree lifts clear. The other adventurer can release the pebble here."),
    Use("model", "Tree -A03", "Member -Tree", "A03", "Pebble",
        "The pebble clears the door. At wardrobe keep the bag closed, open a hearing or send the bag away."),
    Use("wardrobe", "A03 -A04", "Member", "Q1_Held WithSol A04", "Closed",
        "The felt bag stays backstage. The morning rehearsal is over."),
    Use("shoe", "A03 -Proposed -A04", "Member", "Hearing Proposed", "Proposer",
        "A hearing is proposed. A second hand here opens the table. The closed bag ends the rehearsal instead."),
    Use("shoe", "Hearing -A04", "Member -Proposer", "Q1_Shared WithSol Opened A04", "Confirmed",
        "The company examines the tin patch together. The bag returns to wardrobe."),
    Use("send", "A03 -Proposed -A04", "Member", "Dispatch Proposed", "Proposer",
        "The courier waits. A second hand here sends the bag away. The closed bag keeps it backstage."),
    Use("send", "Dispatch -A04", "Member -Proposer", "Q1_Lost WithCourier Unavailable A04", "Confirmed",
        "The courier takes the bag out of reach. The old last remains."),
)


def checks(flags, actor=False):
    for token in flags.split():
        name = PREFIX + token.removeprefix("-")
        query = "ObjectGetFlag(_Actor, " if actor else "GlobalGetFlag("
        yield f'{query}"{name}", {int(not token.startswith("-"))})'


def rule_text(rule):
    tests = [
        f'CharacterUsedItemTemplate(_Actor, "{LEVER_TEMPLATE}", _Prop)',
        "CharacterGameMaster(_Actor, 0)",
        "CharacterIsPlayer(_Actor, 1)",
        "CharacterIsControlled(_Actor, 1)",
        "ItemIsInInventory(_Prop, 0)",
        "ItemIsLocked(_Prop, 0)",
        "GetUUID(_Prop, _ID)",
        f'DB_VW_Open_Key(_ID, "{rule.marker}")',
        *checks(rule.world), *checks(rule.actor, actor=True),
    ]
    calls = [f'ObjectSetFlag(_Actor, "{PREFIX}{name}", 0);' for name in rule.set_actor.split()]
    calls.extend(f'GlobalSetFlag("{PREFIX}{name}");' for name in rule.set_world.split())
    calls.append(f'ShowNotification(_Actor, "{rule.public}");')
    return "IF\n" + "\nAND\n".join(tests) + "\nTHEN\n" + "\n".join(calls)


def source():
    block = json.loads((HERE / "block.json").read_text(encoding="utf8"))
    if block["level"] != "VW_A_Open":
        raise ValueError("Recheck the level registration")
    markers = sorted({r.marker for r in RULES})
    if set(markers) - {"send"} - block["markers"].keys():
        raise ValueError("Unknown placement")
    return render("VW_A01", RULES)


def render(level, uses):
    """One registration procedure for a single physical level and its complete rule set."""
    if not level.isascii() or not level.isidentifier():
        raise ValueError("Invalid level")
    markers = sorted({r.marker for r in uses})
    header = f"""Version 1
SubGoalCombiner SGC_AND
INITSECTION
KBSECTION

IF
GameModeStarted("GameMaster", 0)
THEN
PROC_VW_Open_Register();

IF
GameStarted("{level}", 1)
THEN
PROC_VW_Open_Register();

PROC
PROC_VW_Open_Register()
THEN
"""
    bindings = "\n".join(f'DB_VW_Open_Key("{item_id(m)}", "{m}");' for m in markers)
    rules = "\n\n".join(map(rule_text, uses))
    return f"{header}{bindings}\n\n{rules}\n\nEXITSECTION\nENDEXITSECTION\n"


if __name__ == "__main__":
    text = source()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(text, encoding="ascii", newline="\r\n")
    print(f"Generated {OUTPUT.name} with {len(RULES)} guarded uses.")
