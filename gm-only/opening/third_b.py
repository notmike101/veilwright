"""GM only. C05-C08 at the north landing, with two agreed hands and no new crossing."""
from goals import Use

STATIONS = {
    "C05": {
        "c05_throw": ("Cast the messenger", 3, 3),
        "c05_catch": ("Draw the lead ashore", 10, 3),
        "c05_check": ("Check the fixed pickup", 7, 7),
        "c05_east": ("Brace the east plank", 13, 8),
        "c05_release": ("Release the seated bar", 10, 12),
        "c05_wait": ("Let the turn pass", 4, 13),
    },
    "C06": {
        "c06_share": ("Offer dry sweepings", 4, 3),
        "c06_pen": ("Creep behind the pen", 11, 4),
        "c06_free": ("Unloop the near end", 13, 9),
        "c06_hold": ("Haul to the bench", 4, 9),
        "c06_prop": ("Sacrifice the fuel pen", 11, 13),
        "c06_pass": ("Abandon the stair", 4, 13),
    },
    "C07": {
        "c07_gutter": ("Prop the shutter", 13, 3),
        "c07_repair": ("Raise the walk", 8, 5),
        "c07_test": ("Carry broth to the door", 3, 3),
        "c07_watch": ("Take first watch", 4, 10),
        "c07_relief": ("Take second watch", 12, 10),
        "c07_leave": ("Leave for the search", 8, 14),
    },
    "C08": {
        "c08_tear": ("Match the torn edges", 4, 3),
        "c08_ask": ("Ask about the blankets", 12, 3),
        "c08_clear": ("Clear the fallen stair", 8, 6),
        "c08_west": ("Tap the west ribs", 3, 8),
        "c08_east": ("Tap the east ribs", 13, 8),
        "c08_west_lift": ("Lift west to dry boards", 3, 12),
        "c08_east_lift": ("Lift east to dry boards", 13, 12),
        "c08_fold": ("Fold the coat", 8, 14),
    },
}

RULES = (
    Use("c05_throw", "C04 -C05 Q7_Shoe -Q5_Shoe -C05_Cast", "Member",
        "C05_Cast", "C05_Bow", "The light line lands at the inlet. Someone ashore must seat the lead."),
    Use("c05_catch", "C04 -C05 C05_Cast -C05_Fast", "Member -C05_Bow",
        "C05_Fast", "C05_Catcher", "The lead bites on the shore drag. Wait or release at the turn."),
    Use("c05_check", "C04 -C05 Q7_Shoe Q5_Shoe -C05_Fast", "Member",
        "C05_Fast", "C05_Checker", "The pickup holds. The other hand has time for the east plank."),
    Use("c05_east", "C04 -C05 C05_Fast Q5_Shoe -B10_East -C05_ClearEast", "Member -C05_Checker",
        "C05_ClearEast", "C05_Guide", "The last willing file from the east door reaches shore."),
    # Preserve the overnight floor flags. Each unemptied door costs one search.
    *(Use("c05_release", "C04 -C05 C05_Fast " + east + " " + west, "Member",
          "C05 C05_Palm" + loss, "C05_Operator", cue)
      for east, e in (("B10_East", False), ("C05_ClearEast", False), ("-B10_East -C05_ClearEast", True))
      for west, w in (("B10_West", False), ("-B10_West", True))
      for loss, cue in [((" C05_LostEast" if e else "") + (" C05_LostWest" if w else ""),
                         "Both sheds break. Search each occupied door." if e or w else
                         "The tow breaks both empty sheds. Everyone is clear.")]),
    *(Use("c05_wait", "C04 -C05 " + guard, "Member", "C05 C05_" + result, "C05_Witness", cue)
      for guard, result, cue in (
          ("Q7_Wild C02_Prevented", "Held", "The gravel floods but the boom holds."),
          ("Q7_Wild -C02_Prevented", "Bridge", "The north leaf tears free. Keep the crossing shut."),
          ("Q7_Shoe", "Bridge", "No release. The approach buckles. The crossing stays shut."),
          ("Q7_Wing", "Slip", "The fender turns the tow onto the empty slip. The stage is gone."),
          ("Q7_Split C04_Linked", "Root", "A joined length strikes a root. A hand needs care. Close the span."),
          ("Q7_Split -C04_Linked", "Loose", "Loose lengths pass beneath the closed span."))),
    Use("c06_share", "C05 -C06 -C06_Haul -C06_Hidden", "Member",
        "C06 C06_Share", "C06_Broker", "The sellers take dry sweepings and pull in the hurdles."),
    Use("c06_pen", "C05 -C06 -C06_Haul -C06_Hidden", "Member",
        "C06_Hidden", "C06_Scout", "Behind the pen you can reach the return loop."),
    Use("c06_free", "C05 -C06 C06_Hidden", "Member C06_Scout",
        "C06 C06_Escaped", "C06_Freed", "The catch slips loose. The willow springs back."),
    Use("c06_hold", "C05 -C06 -C06_Haul -C06_Hidden", "Member",
        "C06_Haul", "C06_First", "One end starts to rise. The bench needs a second hand."),
    Use("c06_hold", "C05 -C06 C06_Haul", "Member -C06_First",
        "C06 C06_Bench", "C06_Second", "Both ends reach the bench before the tree falls."),
    Use("c06_prop", "C05 -C06", "Member", "C06 C06_PenLost", "C06_Brace",
        "The tree holds. The dry fuel pen collapses under it."),
    Use("c06_pass", "C05 -C06", "Member", "C06 C06_Delay", "C06_Left",
        "The tree takes the stake. Clear the stair before a search."),
    Use("c07_gutter", "C06 -C07 -C07_Frame -C07_Dry", "Member", "C07_Dry", "C07_Gutter",
        "The strap drains into a bowl. The guest can sleep on the bench."),
    Use("c07_repair", "C06 -C07 -C07_Frame -C07_Dry", "Member", "C07_Frame", "C07_Builder",
        "The boards rise above the seam. Ask someone else to walk the route."),
    Use("c07_test", "C06 -C07 C07_Frame -C07_Dry", "Member -C07_Builder", "C07_Dry", "C07_Tester",
        "The bowl reaches the door without a jolt. The bed is dry."),
    Use("c07_watch", "C06 -C07 C07_Dry -C07_Watch", "Member", "C07_Watch", "C07_First",
        "One keeper takes the first watch. Who will relieve them?"),
    Use("c07_relief", "C06 -C07 C07_Watch", "Member -C07_First", "C07 C07_Cover", "C07_Second",
        "Both watches covered. The bedside marker stays inside."),
    Use("c07_leave", "C06 -C07 -C07_Dry", "Member", "C07 C07_BedLost", "C07_Left",
        "Water reaches the middle boards. Find another bed tonight."),
    Use("c07_leave", "C06 -C07 C07_Dry", "Member", "C07", "C07_Left",
        "The bench stays dry. The next watch still needs a keeper."),
    Use("c08_tear", "C07 -C08 -C08_Cloth", "Member", "C08_Cloth", "C08_Finder",
        "The nap runs the same way. What did the blankets actually hold?"),
    Use("c08_ask", "C07 -C08 C08_Cloth -C08_Checked", "Member -C08_Finder", "C08_Checked", "C08_Reader",
        "One bundle held tools. The coat alone proves nobody safe."),
    Use("c08_clear", "C07 -C08 C06_Delay -C08_Clear", "Member", "C08_Clear", "C08_Helper",
        "A helper takes the line. The dry stair opens again."),
    *(Use("c08_" + side.lower(), f"C07 -C08 C05_Lost{side} -C08_Heard{side} " + guard,
          "Member", "C08_Heard" + side, "C08_Tap" + side,
          "An answer comes from the " + side.lower() + " ribs. A partner can lower a loop.")
      for side in ("East", "West") for guard in ("-C06_Delay", "C08_Clear")),
    *(Use("c08_" + side.lower() + "_lift", f"C07 -C08 C08_Heard{side} -C08_Safe{side}",
          "Member -C08_Tap" + side, "C08_Safe" + side, "C08_Lift" + side,
          "One more person on dry boards. Keep a place for continuing care.")
      for side in ("East", "West")),
    *(Use("c08_fold", "C07 -C08 " + guard, "Member", "C08 Q8_" + result, "C08_Closed", cue)
      for guard, result, cue in (
          ("C05_Root", "Scattered", "Everyone is located. The injured hand still needs care."),
          ("-C05_Root -C05_LostEast -C05_LostWest", "None", "All accounted for. Count broken property separately."),
          ("C05_LostEast -C08_SafeEast", "Missing", "Keep the search open at the east door."),
          ("-C05_LostEast C05_LostWest -C08_SafeWest", "Missing", "Keep the search open at the west door."),
          ("C08_SafeEast C05_LostWest -C08_SafeWest", "Missing", "The west door still needs a search."),
          ("C08_SafeEast -C05_LostWest", "Scattered", "All accounted for. Keep the east beds warm."),
          ("C08_SafeWest -C05_LostEast", "Scattered", "All accounted for. Keep the west beds warm."),
          ("C08_SafeWest C08_SafeEast", "Scattered", "Both replies came home. The night watches matter."))),
)

_WAIT = ((1, "c05_wait"), (2, "c06_pass"), (1, "c07_leave"), (2, "c08_fold"))
_THROW = ((1, "c05_throw"), (2, "c05_catch"), (1, "c05_release"))
ROUTES = {
    "refusal": _WAIT,
    # Q7_Shoe without a fixed guide. Recovery below assumes both floors occupied.
    "missing": _THROW + _WAIT[1:],
    "recovered": _THROW + ((1, "c06_hold"), (2, "c06_hold"), (2, "c07_repair"), (1, "c07_test"),
                           (1, "c07_watch"), (2, "c07_relief"), (1, "c08_tear"), (2, "c08_ask"),
                           (1, "c08_east"), (2, "c08_west"), (2, "c08_east_lift"), (1, "c08_west_lift"),
                           (1, "c08_fold")),
    # Q7_Shoe with Q5_Shoe.
    "guided": ((1, "c05_check"), (2, "c05_release")) + _WAIT[1:],
}
