"""C01–04 paired rehearsals. No game files or clocks."""
from copy import deepcopy
import unittest

import rise


DECLINE = "pass pass"
DAWN = ("room slippers", "north north", "gardener walkers", "washing board", "answer pass")


class Rise(unittest.TestCase):
    def setUp(self):
        self.s = dict(beat=rise.FIRST, rise={}, slots={"rig": "split"}, evening={"jobs": {}},
                      residents={"east": 4, "west": 0}, seen={"p1": [], "p2": []},
                      refuge={"arrivals": {"vines": {"from": "west", "count": 4, "escort": "pella"}}},
                      relay=dict(signal=True, east=True, willing=True, kit=True, shortfall=0,
                                 basket_test=False, delivery={"p1": "margins", "p2": "relay"}))

    def play(self, *pairs):
        for pair in pairs:
            moves = dict(zip(("p1", "p2"), pair.split(), strict=True))
            self.assertIn(self.s["beat"], rise.PROMPTS)
            for seat, act in moves.items():
                self.assertIn(act, rise.menu(self.s, seat))
            self.s["beat"] = rise.resolve(self.s, moves)
        return self.s["rise"]

    def test_repeat_and_acknowledgement(self):
        r = self.play(*DAWN, "pay pass", "margins teams", "split pass")
        self.assertIsNone(self.s["beat"])
        self.assertEqual(self.s["slots"]["line"], "split")
        self.assertEqual(self.s["seen"], {"p1": ["two_sleeves"], "p2": ["white_patch"]})
        self.assertEqual((r["slippers"], r["departures"]), ("p2", {"east": 2, "west": 0}))
        self.assertEqual(self.s["residents"]["east"], 4)
        self.assertTrue(r["answered"] and r["secure"] and r["closed"])
        self.assertFalse(r["linked"])

    def test_no_acknowledgement_no_split(self):
        self.play(*DAWN[:4], DECLINE, DECLINE, "margins teams")
        self.assertNotIn("split", rise.menu(self.s, "p1"))
        self.play(DECLINE)
        self.assertEqual(self.s["slots"]["line"], "wild")

    def test_contingency_stands_if_unopposed(self):
        self.s["relay"]["delivery"]["p2"] = "band"
        self.s["relay"]["signal"] = False
        r = self.play(*([DECLINE] * 8))
        self.assertEqual(self.s["slots"]["line"], "split")
        self.assertTrue(r["contingency"] and r["baggage_lost"])
        self.assertFalse(r["sleeper_safe"] or r["answered"])

    def test_local_hold_beats_standing_order(self):
        self.s["relay"]["delivery"]["p2"] = "band"
        r = self.play(DECLINE, "upstream south", "exit socket", "band pass",
                      "hold coats", DECLINE, "teams pass", DECLINE)
        self.assertTrue(r["child_found"])
        self.assertFalse(r["punt_blocks"] or r["contingency"])
        self.assertEqual(self.s["slots"]["line"], "wild")

    def test_prevention_needs_two_anchors_a_crew_and_a_check(self):
        self.s["slots"]["rig"] = "bare"
        self.s["relay"].update(willing=False, kit=False)
        original = self.s
        for gap, signal, order, expected in (
                ("recruit pass", "saddle stay", "checked pass", True),
                (DECLINE, "saddle stay", "checked pass", False),
                ("recruit pass", "saddle saddle", "checked pass", False),
                ("recruit pass", "saddle stay", DECLINE, False)):
            self.s = deepcopy(original)
            r = self.play(DECLINE, "upstream upstream", gap, signal, order, DECLINE)
            self.assertEqual(r["prevented"], expected)
            self.assertNotIn("bar", rise.menu(self.s, "p1"))
            self.play("flood pass" if expected else DECLINE, DECLINE)
            self.assertEqual(self.s["slots"]["line"], "wild")

    def test_bare_crew_gets_no_unearned_order(self):
        self.s["slots"]["rig"] = "bare"
        self.s["relay"].update(delivery={}, willing=False)
        self.play(DECLINE, "upstream north", "recruit walkers", DECLINE, DECLINE, "plank pay", "teams margins")
        self.assertNotIn("split", rise.menu(self.s, "p1"))
        self.assertNotIn("shoe", rise.menu(self.s, "p2"))

    def test_pause_beats_foreman_without_emptying_the_sheds(self):
        self.s["slots"]["rig"] = "shoe"
        self.s["relay"]["basket_test"] = True
        r = self.play(*DAWN, "blanket pass", "bar caller")
        self.assertNotIn("shoe", rise.menu(self.s, "p2"))
        self.play(DECLINE)
        self.assertEqual((r["control"], self.s["slots"]["line"]), ("paused", "wild"))
        self.assertEqual(self.s["residents"]["east"], 4)

    def test_foreman_keeps_prepared_order_if_unopposed(self):
        self.s["slots"]["rig"] = "shoe"
        self.s["relay"]["basket_test"] = True
        r = self.play(*([DECLINE] * 8))
        self.assertTrue(r["box"] and r["guide"])
        self.assertEqual((r["control"], self.s["slots"]["line"]), ("kett", "shoe"))

    def test_rail_has_a_real_cost_and_a_rescue(self):
        original = self.s
        for reply, injuries in ((DECLINE, ["p2"]), ("hand pass", []), ("pass climb", [])):
            self.s = deepcopy(original)
            r = self.play(*DAWN, "challenge pass", "pass rail", reply, "braces slip", "wing pass")
            self.assertEqual(r["injuries"], injuries)
            self.assertTrue(r["dropped"] and r["fender"] and r["paint_lost"])
            self.assertEqual(self.s["slots"]["line"], "wing")

    def test_wedge_stops_the_box(self):
        self.s["slots"]["rig"] = "shoe"
        r = self.play(*DAWN, "challenge pass", "pass box", "pass wedge", "bar caller")
        self.assertFalse(r["box"])
        self.assertNotIn("shoe", rise.menu(self.s, "p1"))

    def test_last_passage_and_missed_link(self):
        r = self.play("fare shoulder", "north upstream", "hold exit", DECLINE, DECLINE,
                      DECLINE, "margins teams", "pass miss")
        self.assertTrue(r["stranded"] and r["linked"])
        self.assertFalse(r["secure"] or r["baggage_lost"])

    def test_dawn_recruitment_needs_real_exit_and_prior_clearance(self):
        self.s["slots"]["rig"] = "bare"
        self.s["relay"].update(willing=False, delivery={"p1": "margins", "p2": "pass"})
        r = self.play(DECLINE, "upstream upstream", "recruit exit", DECLINE,
                      DECLINE, DECLINE, "teams pass", "split pass")
        self.assertTrue(r["split_ready"] and not r["answered"])
        self.assertEqual(self.s["slots"]["line"], "split")

    def test_absent_operator_cannot_complete_pair(self):
        self.s["slots"]["rig"] = "bare"
        self.s["relay"].update(willing=False, shortfall=3, delivery={})
        for action in ("fare", "north", "walkers", "washing", "answer", "pay", "bar"):
            self.s["beat"] = rise.resolve(self.s, {"p1": action, "p2": "away"})
        self.assertNotIn("shoe", rise.menu(self.s, "p1"))
        self.assertEqual(self.s["rise"]["wage_bond"], 3)
        self.assertEqual(self.s["rise"]["location"]["p2"], "away")

    def test_unprepared_shoe_consumes_the_last_baggage_trip(self):
        self.s["slots"]["rig"] = "bare"
        r = self.play("shoulder fare", "porter north", *DAWN[2:], "pay pass", "bar caller", "shoe pass")
        self.assertTrue(r["baggage_lost"] and r["box"] and not r["guide"])
        self.assertEqual(self.s["slots"]["line"], "shoe")

    def test_no_double_custody_or_incompatible_orders(self):
        with self.assertRaises(ValueError):
            self.play("slippers slippers")
        self.play(*DAWN, DECLINE, "braces slip")
        with self.assertRaises(ValueError):
            self.play("split wing")
        self.assertNotIn("line", self.s["slots"])


if __name__ == "__main__":
    unittest.main()
