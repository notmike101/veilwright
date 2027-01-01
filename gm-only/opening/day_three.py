"""Emit the continuous three-day core course. Replaces shorter source courses."""
from dataclasses import replace

import day_one
import day_two
from goals import Use
import third_a
import third_b
import third_c

LEVEL = "VW_Days123"
DAWN = (
    Use("c01_dawn", "B12 -C01 -C01_Waiting", "Member", "C01_Waiting", "C01_First",
        "One cup stands on the sill. Wait for your companion."),
    Use("c01_dawn", "B12 -C01 C01_Waiting -C01_Awake", "Member -C01_First",
        "C01_Awake", "C01_Second", "Two cups. Take the last watch together."),
)


def build():
    first = third_a.STATIONS["C01"]
    if "c01_dawn" in first:
        raise ValueError("Reserved handoff control")
    stations = dict(third_a.STATIONS, C01={"c01_dawn": ("Take the last watch", 8, 2), **first})
    rules = DAWN + tuple(replace(r, world=r.world + " C01_Awake") if r.marker in first else r
                         for r in third_a.RULES)
    batches = day_two.batches() + ((stations, rules), (third_b.STATIONS, third_b.RULES),
                                   (third_c.STATIONS, third_c.RULES))
    return day_one.build(batches, level=LEVEL, through=3)


if __name__ == "__main__":
    day_one.emit(build, "day-three-", __doc__)
