"""GM only. B01-B04 physical actions for the two original party members."""
from goals import Use


STATIONS = {
    "B01": {
        "b01_watch": ("Take the night report", 3, 3),
        "b01_weight": ("Stand on the river end", 12, 5),
        "b01_pot": ("Thread the pot handle", 8, 5),
        "b01_pull": ("Haul against the notch", 3, 7),
        "b01_retrieve": ("Wade for the tools", 12, 9),
        "b01_return": ("Send a return crew", 3, 13),
        "b01_beds": ("Reserve bedding hands", 8, 13),
        "b01_release": ("Let the crew take work", 13, 13),
    },
    "B02": {
        "b02_sieve": ("Catch the loose strips", 4, 4),
        "b02_hem": ("Ease the hem free", 12, 4),
        "b02_hook": ("Single hook - unload", 3, 9),
        "b02_double": ("Double hook - lower", 8, 9),
        "b02_boat": ("Boat - raise", 13, 9),
        "b02_memory": ("Ask a retired fly hand", 5, 13),
        "b02_pass": ("Return the tub", 11, 13),
    },
    "B03": {
        "b03_sling": ("Sling the drawer", 3, 4),
        "b03_brake": ("Find brake hands", 13, 4),
        "b03_rub": ("Request a covered rubbing", 8, 3),
        "b03_grab": ("Contest the sale", 4, 8),
        "b03_turn": ("Turn from the ladder", 3, 13),
        "b03_pin": ("Draw the cart pin", 13, 13),
        "b03_cut": ("Cut the trapped cuff", 12, 8),
        "b03_leave": ("Stand clear of the cart", 8, 13),
    },
    "B04": {
        "b04_tally": ("Compare the shift mark", 8, 3),
        "b04_sol": ("Request the first account", 3, 6),
        "b04_gardeners": ("Seek a separate count", 13, 6),
        "b04_pella": ("Ask below the wall", 3, 9),
        "b04_iri": ("Ask above the wall", 13, 9),
        "b04_seal": ("Secure a private deposit", 3, 13),
        "b04_post": ("Authorize an edited line", 13, 13),
        "b04_refuse": ("Leave the line unused", 8, 13),
    },
}


RULES = (
    # Only a finished job earns credit. A mere call the previous night buys nothing.
    Use("b01_watch", "A12 -B01 -B01_Report Q3_Crew", "Member", "B01_Report B01_LineReady", "B01_Heard",
        "The spare line stayed dry. One coil is ready. The low boarding plank bucks under a heel."),
    Use("b01_watch", "A12 -B01 -B01_Report Q3_Town", "Member", "B01_Report B01_StairClear", "B01_Heard",
        "The cart is clear of the stair. A hand slips below the rocking plank."),
    Use("b01_watch", "A12 -B01 -B01_Report Q3_None", "Member", "B01_Report B01_Unprepared", "B01_Heard",
        "Nobody finished a job last night. A voice calls from under the boarding plank."),
    Use("b01_weight", "A12 -B01 B01_Report -B01_Jam -B01_Low", "Member", "B01_Low", "B01_Weighted",
        "The loop opens. The hand rolls free. Two little hooks are painted under the plank."),
    Use("b01_pot", "A12 -B01 B01_Report A05_Pot -B01_Jam -B01_Low", "Member A05_Carrier",
        "B01_Low B01_Handle", "B01_Levered",
        "The borrowed pot handle slips through the loop. The chain falls loose. Return the pot to the cook."),
    Use("b01_pull", "A12 -B01 B01_Report -B01_Jam -B01_Low", "Member", "B01_Jam", "B01_Pulled",
        "The notch snaps shut. The landing hand climbs out soaked. A hammer glints in the shallows."),
    Use("b01_retrieve", "A12 -B01 B01_Jam -B01_Low", "Member", "B01_Low B01_ToolsBack", "B01_Waded",
        "With the tools back the ferrier frees the plank. The high chain still runs to the stage."),
    Use("b01_return", "A12 -B01 B01_Low", "Member", "B01_ReturnCrew B01", "B01_Sent",
        "The reply goes east. Tomorrow the hands are due back here. Others must move the bedding."),
    Use("b01_beds", "A12 -B01 B01_Report", "Member", "B01_BeddingCrew B01", "B01_Reserved",
        "The hawker waves walkers up the stair. The hands stay for bedding. No return crew goes east."),
    Use("b01_release", "A12 -B01 B01_Report", "Member", "B01_Elsewhere B01", "B01_Released",
        "The day hires take other work. The hawker sees the landing hand safe. Follow the runners uphill."),

    Use("b02_sieve", "B01 -B02 -B02_Sieve", "Member", "B02_Sieve", "B02_Catcher",
        "Ink spreads on the sieve. Another hand can lift the hem before it runs."),
    Use("b02_hem", "B01 -B02 B02_Sieve -B02_Intact", "Member -B02_Catcher", "B02_Intact", "B02_Lifter",
        "Three strips survive. Hooks face the net and a boat floats upside down. Try the painted weights."),
    Use("b02_hook", "B01 -B02 B02_Intact -B02_Light", "Member B02_Catcher", "B02_Light", "B02_Unloaded",
        "A single hook. The weights come away. The other hand can lower the empty net."),
    Use("b02_double", "B01 -B02 B02_Light -B02_Down", "Member B02_Lifter", "B02_Down", "B02_Lowered",
        "The double hook drops the net around the little boat. Put the weights back on."),
    Use("b02_boat", "B01 -B02 B02_Down", "Member B02_Catcher", "B02_Calls B02_NewInk B02", "B02_Raised",
        "The boat rises. The ink of one chain crosses a fresh yellow patch. Who added it?"),
    Use("b02_memory", "B01 -B02", "Member", "B02_Calls B02_Oral B02", "B02_Listener",
        "A retired hand sings three calls. Take off weight, lower the net, lift the passenger."),
    Use("b02_pass", "B01 -B02", "Member", "B02_NoCopy B02", "B02_Left",
        "The cook takes back the bath. Below the stairs a dealer is rolling out the scenery."),

    Use("b03_sling", "B02 -B03 -B03_Sling -B03_Dispute", "Member", "B03_Sling", "B03_Holds",
        "The drawer hangs in the sling. Another visitor must find hands for the brake."),
    Use("b03_brake", "B02 -B03 B03_Sling", "Member -B03_Holds", "B03_Rubbing B03_Secured B03", "B03_Braked",
        "The cart stands level. The dealer allows one covered impression. All other entries stay covered."),
    Use("b03_rub", "B02 -B03 -B03_Dispute -B03_Sling", "Member", "B03_Rubbing B03", "B03_Copied",
        "The dealer masks the other lines. One shift mark shows through."),
    Use("b03_grab", "B02 -B03 -B03_Dispute -B03_Sling", "Member", "B03_Dispute", "B03_Contested",
        "A cudgel bars the ramp. The flat drops. A sleeve catches between the drawer and the rail."),
    Use("b03_turn", "B02 -B03 B03_Dispute -B03_Turn", "Member", "B03_Turn", "B03_AtLadder",
        "The flat turns on its edge. Someone at the cart can draw the pin."),
    Use("b03_pin", "B02 -B03 B03_Turn", "Member -B03_AtLadder", "B03_TermsPending B03", "B03_Uncoupled",
        "The shafts come free. The porters will talk terms. The book remains shut."),
    Use("b03_cut", "B02 -B03 B03_Dispute", "Member -B03_AtLadder", "B03_Chalk B03", "B03_Rescued",
        "The sleeve tears cleanly. A porter turns the drawer over. A chalk charge survives underneath."),
    Use("b03_leave", "B02 -B03", "Member", "B03_Gone B03", "B03_Withdrew",
        "The porters take the cart to market. Willing witnesses can still give an account."),

    # A mark only attests to a shift. The two independent pairs support different sentences.
    Use("b04_tally", "B03 -B04 B03_Rubbing -B04_Mark", "Member", "B04_Mark", "B04_Compared",
        "The rubbing fits the tally. A shift gives no proof of who stood at the lever."),
    Use("b04_tally", "B03 -B04 B03_Chalk -B04_Mark", "Member", "B04_Mark", "B04_Compared",
        "The mark under the drawer fits the tally. It cannot place a hand at the release."),
    Use("b04_sol", "B03 -B04 -B04_First", "Member", "B04_First B04_Count", "B04_Listener",
        "One interview ends. A second visitor can check the count separately."),
    Use("b04_gardeners", "B03 -B04 B04_Count -B04_Pair", "Member -B04_Listener",
        "B04_Pair B04_Two", "B04_Listener",
        "Two interviews are complete. The owners will consider the same edited sentence."),
    Use("b04_pella", "B03 -B04 -B04_First", "Member", "B04_First B04_Places", "B04_Listener",
        "One interview ends. Send the other visitor to check the sightline from above."),
    Use("b04_iri", "B03 -B04 B04_Places -B04_Pair", "Member -B04_Listener",
        "B04_Pair B04_Below", "B04_Listener",
        "The two accounts have been compared. Ask each owner how the words may travel."),
    Use("b04_seal", "B03 -B04 B04_Pair -B04_Proposed", "Member B04_Listener",
        "B04_Proposed B04_Hatch", "B04_Authorized",
        "The hatch clicks shut. A second permission and a guard at the door are still needed."),
    Use("b04_seal", "B03 -B04 B04_Hatch", "Member B04_Listener -B04_Authorized",
        "B04_Guard B04_Keeper Q4_Sealed B04", "B04_Authorized",
        "The door is guarded. The keeper takes a folded leaf. Nothing goes to the board."),
    Use("b04_post", "B03 -B04 B04_Pair -B04_Proposed", "Member B04_Listener",
        "B04_Proposed B04_Edited", "B04_Authorized",
        "Living names and directions have been removed. A second permission is still needed."),
    Use("b04_post", "B03 -B04 B04_Edited", "Member B04_Listener -B04_Authorized",
        "B04_Posted Q4_Open B04", "B04_Authorized",
        "The agreed line goes up without a living name. The keeper puts the other papers away."),
    Use("b04_refuse", "B03 -B04", "Member", "B04_Withheld Q4_Thin B04", "B04_Refused",
        "The page stays blank. No one can carry a correction on another person's behalf."),
)


_BOARD = ((1, "b01_watch"), (2, "b01_weight"), (1, "b01_return"))
_TUB = ((1, "b02_sieve"), (2, "b02_hem"), (1, "b02_hook"), (2, "b02_double"), (1, "b02_boat"))
_COUNT = ((1, "b04_sol"), (2, "b04_gardeners"))
_PLACES = ((2, "b04_pella"), (1, "b04_iri"))

ROUTES = {
    "sealed": _BOARD + _TUB + ((1, "b03_sling"), (2, "b03_brake"), (1, "b04_tally")) + _COUNT
              + ((1, "b04_seal"), (2, "b04_seal")),
    "open": ((2, "b01_watch"), (1, "b01_pull"), (2, "b01_retrieve"), (1, "b01_beds"),
             (1, "b02_memory"), (1, "b03_grab"), (2, "b03_cut"), (2, "b04_tally"))
            + _PLACES + ((2, "b04_post"), (1, "b04_post")),
    "decline": ((1, "b01_watch"), (2, "b01_release"), (1, "b02_pass"), (2, "b03_leave"), (1, "b04_refuse")),
    "salvage": _BOARD + ((2, "b02_pass"), (2, "b03_grab"), (1, "b03_turn"), (2, "b03_pin"))
               + _COUNT + ((2, "b04_post"), (1, "b04_refuse")),
    "rubbing": _BOARD + ((1, "b02_memory"), (2, "b03_rub"), (2, "b04_tally"), (1, "b04_refuse")),
    # Requires yesterday's pot errand by the second seat.
    "pot_only": ((1, "b01_watch"), (2, "b01_pot"), (1, "b01_return"), (1, "b02_pass"),
                 (2, "b03_leave"), (2, "b04_refuse")),
}
