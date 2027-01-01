"""Emit one continuous two-day control course. Use in place of the single-day level."""
from dataclasses import replace

import day_one
from goals import Use
import morning_controls as morning
import relay_controls as relay
import refuge_controls as refuge

LEVEL = "VW_Days12"
DAWN = (
    Use("b01_dawn", "A12 -B01 -B01_Waiting", "Member", "B01_Waiting", "B01_First",
        "One place is set. Wait for the other adventurer before opening the day."),
    Use("b01_dawn", "A12 -B01 B01_Waiting -B01_Awake", "Member -B01_First", "B01_Awake", "B01_Second",
        "Two places set. Take up the first watch where you left it."),
)


def batches():
    # A single level preserves the exact global and object flags, without a guessed
    # teleport API or a second registration procedure. B01 starts just south of A12.
    first = morning.STATIONS["B01"]
    if "b01_dawn" in first:
        raise ValueError("Reserved handoff control")
    stations = dict(morning.STATIONS, B01={"b01_dawn": ("Resume together", 8, 2), **first})
    rules = DAWN + tuple(replace(r, world=r.world + " B01_Awake") if r.marker in first else r
                         for r in morning.RULES)
    return day_one.BATCHES + ((stations, rules), (relay.STATIONS, relay.RULES),
                              (refuge.STATIONS, refuge.RULES))


def build():
    return day_one.build(batches(), level=LEVEL, through=2)


if __name__ == "__main__":
    day_one.emit(build, "day-two-", __doc__)
