"""Private two-seat high water checks. No native runtime, recordings or saves."""
import json
import unittest

import impact


def start(line="shoe", north="north", other="north", **overrides):
    rise = dict(location={"p1": north, "p2": other}, control="kett", guide=True, box=True,
                injuries=[], linked=False, prevented=False, secure=True, stranded=False,
                departures={"east": 2, "west": 0}, fender=line == "wing",
                child_found=False, punt_blocks=True)
    rise.update(overrides)
    return dict(beat=impact.FIRST, impact={}, rise=rise, seen={"p1": [], "p2": []},
                slots={"line": line}, residents={"east": 4, "west": 0}, rope={"cleat": 1},
                refuge={"arrivals": {"vines": {"from": "west", "count": 4, "escort": "pella"}},
                        "west_route": True})


def step(s, one="pass", two="pass"):
    moves = {"p1": one, "p2": two}
    for seat, act in moves.items():
        if act not in impact.menu(s, seat):
            raise ValueError(f"{s['beat']} unavailable {act} at {seat}")
    s["beat"] = impact.resolve(s, moves)


def refuse(s):
    for _ in range(12):
        if s["beat"] is None:
            return s["slots"]["loss"]
        step(s)
    raise AssertionError("An unanswered call must expire")


class ImpactTests(unittest.TestCase):
    def test_default_cut_and_no_automatic_death(self):
        s = start()
        self.assertEqual(refuse(s), "missing")
        i = s["impact"]
        self.assertEqual((i["outcome"], i["delivered"]), ("palm", 3))
        self.assertEqual((i["missing"], i["displaced"]), (["E1"], ["E2"]))
        self.assertEqual(i["last_known"], {"E1": "east"})
        self.assertEqual(s["residents"], {"east": 4, "west": 0})
        self.assertEqual(sorted(i["locations"].values()), ["bluff", "departed", "departed",
                                                            "unlocated"] + ["vines"] * 4)

    def test_one_exchange_per_reach_and_no_duplicate_spending(self):
        s = start(departures={"east": 0, "west": 0})
        s["refuge"].update(west_route=False, arrivals={})
        s["residents"]["west"] = 4
        with self.assertRaises(ValueError):
            step(s, "west")
        step(s, "rig", "rig")
        self.assertEqual(s["rope"]["cleat"], 0)
        step(s, "west", "east")
        step(s, "creep", "inspect")
        step(s, "unloop")
        self.assertEqual(refuse(s), "none")
        i = s["impact"]
        self.assertEqual(set(i["locations"].values()), {"shore", "bluff"})
        self.assertEqual((i["brush"], i["sheds_broken"]), ("escaped", True))
        self.assertEqual(s["residents"], {"east": 4, "west": 4})

    def test_lost_ladder_without_gear(self):
        s = start()
        s["rope"]["cleat"] = 0
        s["refuge"].update(west_route=False, arrivals={})
        s["residents"]["west"] = 4
        self.assertFalse({"west", "rig"}.intersection(impact.menu(s, "p1")))
        self.assertEqual(refuse(s), "missing")
        self.assertEqual(s["impact"]["missing"], ["E1", "W1"])

    def test_manual_lead_needs_both_ends_and_an_open_box(self):
        for other, box, release, expected in (("pass", True, "pass", "bridge"),
                                               ("catch", False, "pass", "bridge"),
                                               ("catch", True, "pass", "bridge"),
                                               ("catch", True, "release", "palm")):
            s = start(guide=False, control="visitors", box=box)
            step(s, "throw", other)
            self.assertEqual("release" in impact.menu(s, "p2"), other == "catch" and box)
            step(s, "east", release)
            self.assertEqual(s["impact"]["outcome"], expected)
            self.assertEqual(refuse(s), "none")

    def test_search_after_fallen_stair_survives_restart(self):
        s = start()
        for _ in range(5):
            step(s)
        step(s, "walk", "gutter")
        step(s, "tend", "relief")
        step(s, "tear", "blankets")
        self.assertTrue(s["impact"]["coat_checked"])
        self.assertEqual(s["impact"]["missing"], ["E1"])
        with self.assertRaises(ValueError):
            step(s, "lift_E1")
        step(s, "clear")
        step(s, "tap_E1", "tap_E1")
        replay = json.loads(json.dumps(s))
        for version in (s, replay):
            step(version, "lift_E1", "lift_E1")
            self.assertEqual(version["slots"]["loss"], "scattered")
            self.assertEqual(version["impact"]["injuries"], ["E1"])
            self.assertEqual(version["impact"]["recovered"], ["E1"])
            self.assertEqual(version["impact"]["missing"], [])
        self.assertEqual(s, replay)

    def test_separate_banks_and_committed_dryer(self):
        s = start(other="south")
        with self.assertRaises(ValueError):
            step(s, "pass", "east")
        step(s, "pass", "shift")
        step(s, "pass", "coats")
        step(s, "share")
        step(s, "pass", "curtain")
        step(s, "dry", "tend")
        self.assertEqual(impact.menu(s, "p1"), ["pass"])
        step(s, "pass", "blankets")
        self.assertFalse(s["impact"]["coat_checked"])
        self.assertEqual(s["seen"], {"p1": [], "p2": ["upper_room"]})
        self.assertEqual(impact.menu(s, "p1"), ["pass"])
        self.assertEqual(impact.menu(s, "p2"), ["pass"])
        self.assertEqual(refuse(s), "missing")

    def test_pause_is_not_a_standing_order(self):
        s = start("wild", control="paused")
        self.assertNotIn("check", impact.menu(s, "p1"))
        step(s, "east")
        self.assertNotIn("release", impact.menu(s, "p2"))
        step(s)
        self.assertEqual((s["impact"]["delivered"], s["impact"]["outcome"]), (0, "bridge"))

    def test_two_halves_need_same_room_and_no_remote_signal(self):
        s = start(other="south")
        step(s, "east")
        step(s)
        step(s, "sort")
        step(s, "bunk", "curtain")
        step(s, "tend", "relief")
        step(s, "tear", "blankets")
        self.assertFalse(s["impact"]["coat_checked"])
        self.assertEqual(s["impact"]["watches"], {"north": {"tend": "p1"}, "south": {"relief": "p2"}})

    def test_away_and_mismatched_census(self):
        s = start(north="away", other="away")
        for _ in range(6):
            step(s, "away", "away")
        self.assertEqual(s["slots"]["loss"], "missing")
        s = start()
        s["residents"]["west"] = 1
        with self.assertRaisesRegex(ValueError, "earlier arrivals"):
            step(s)

    def test_prevention_only_shortens_safe_routes(self):
        s = start("wild", "upstream", "upstream", prevented=True, departures={"east": 0, "west": 0})
        self.assertNotIn("confirm", impact.menu(s, "p1"))
        step(s, "worker", "bedding")
        step(s, "kit", "order")
        self.assertTrue(s["impact"]["kit"])
        self.assertEqual(refuse(s), "scattered")
        s = start("wild", "upstream", "upstream", prevented=True, departures={"east": 0, "west": 0})
        s["residents"]["east"] = 0
        s["refuge"]["arrivals"]["loft"] = {"from": "east", "count": 4}
        step(s, "confirm", "confirm")
        self.assertIsNone(s["beat"])
        self.assertEqual((s["impact"]["outcome"], s["slots"]["loss"]), ("held", "none"))

    def test_nonbanking_routes_and_independent_casualties(self):
        for course, flags, expected, loss in [
            ("wing", {}, "slip", "none"), ("split", {}, "loose", "none"),
            ("split", {"linked": True}, "root", "scattered"),
            ("wild", {"stranded": True}, "bridge", "missing"),
            ("wild", {"injuries": ["p1"]}, "bridge", "scattered")]:
            s = start(course, **flags)
            step(s, "east")
            self.assertEqual(refuse(s), loss)
            self.assertEqual((s["impact"]["outcome"], s["impact"]["delivered"]), (expected, 0))
            self.assertEqual(s["impact"]["stage_lost"], course == "wing")


if __name__ == "__main__":
    unittest.main()
