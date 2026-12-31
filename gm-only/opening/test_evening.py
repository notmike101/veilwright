"""Direct two-seat checks for the last four main scenes of day one."""
from copy import deepcopy
import unittest

from evening import FIRST, menu, resolve


class Evening(unittest.TestCase):
    def setUp(self):
        self.e = {}
        self.s = dict(evening=self.e, beat=FIRST, seen={"p1": [], "p2": []},
                      contacts={"p1": ["east"], "p2": []}, agreements={"p1": "east"},
                      next={"p1": "A09", "p2": "A09"}, slots={"shelter": "trusted"})

    def play(self, *turns):
        for turn in turns:
            beat, first, second = turn.split()
            self.assertEqual(self.s["beat"], beat)
            moves = dict(p1=first, p2=second)
            for seat, move in moves.items():
                legal = ["away"] if self.s["next"][seat] == "wake" else menu(self.s, seat)
                self.assertIn(move, legal)
            self.s["beat"] = resolve(self.s, moves)

    def reject(self, first, second):
        before = deepcopy(self.s)
        with self.assertRaises(ValueError):
            resolve(self.s, dict(p1=first, p2=second))
        self.assertEqual(before, self.s)

    def test_commit_only_work(self):
        self.reject("hold", "drop")
        self.reject("pour", "drawing")
        self.play("a_model pour drop", "a_model angle pour", "a_model pour untie")
        self.assertNotIn("angle", menu(self.s, "p1"))
        self.assertEqual(self.e["runs"], dict(drop="both_floors", angle="north_slip", untie="sticks_below_bridge"))
        self.play("a_model pass pass", "a_report damage walk")
        self.assertNotIn("current_bedding", self.s["seen"]["p1"])
        self.reject("runner", "lamp")
        self.play("a_access lamp lamp", "a_fit window reverse", "a_fit window tension")
        self.reject("show", "take")
        self.play("a_view pella fold", "a_board inspect wages")
        self.assertIn("survivor", self.s["seen"]["p1"])
        self.assertNotIn("survivor", self.s["seen"]["p2"])
        self.assertNotIn("escort", menu(self.s, "p2"))
        self.reject("escort", "approach")
        self.play("a_watch board ladder", "a_post warning pass", "a_date runner order", "a_send crew town")
        self.assertFalse(self.e["ladder_closed"])
        self.assertNotIn("warning", self.s["slots"])
        self.assertNotIn("spare_line", menu(self.s, "p2"))
        self.play("a_done spare_line beds")
        self.reject("crew", "town")
        self.reject("pass", "pass")
        self.play("a_first crew crew")
        self.assertIsNone(self.s["beat"])
        self.assertEqual(self.e["jobs"], {"spare_line":"p1", "beds":"p2"})
        self.assertEqual(self.s["slots"], {"shelter":"trusted", "warning":"crew"})

    def test_bypass_and_town_only(self):
        self.play("a_model drawing pass", "a_report pass pass", "a_access runner runner",
                  "a_fit window tension", "a_view take cuff", "a_board bar pass")
        self.assertEqual(self.e["runner_trips"], 2)
        self.assertTrue(self.e["pulley_barred"])
        self.assertNotIn("mooring_eyes", self.s["seen"]["p2"])
        self.assertNotIn("wind", menu(self.s, "p1"))
        self.play("a_clash ladder passenger", "a_clash intercept pass", "a_post empty pass",
                  "a_date pass chit", "a_send town town")
        self.reject("stairs", "stairs")
        self.play("a_done stairs landing")
        self.assertEqual(self.e["jobs"], {"stairs":"p1", "landing":"p2"})
        self.assertEqual(self.s["slots"]["warning"], "town")

    def test_withdrawn_and_defeat(self):
        self.s["next"]["p1"] = "wake"
        self.assertNotIn("pour", menu(self.s, "p2"))
        self.play("a_model away drawing", "a_report away pass", "a_access away pass",
                  "a_board away bar", *["a_clash away rail"] * 3, "a_date away runner",
                  "a_send away crew", "a_done away pass")
        self.assertEqual(self.e["posting"], "original")
        self.assertEqual(self.e["jobs"], {})
        self.assertEqual(self.s["seen"]["p1"], [])
        self.assertEqual(self.s["slots"]["warning"], "none")

    def test_no_assumed_prep(self):
        self.play("a_model pass pass", "a_report pass pass", "a_access pass pass",
                  "a_board pass pass", "a_date pass pass", "a_send pass pass")
        self.assertIsNone(self.s["beat"])
        self.assertEqual(self.e["jobs"], {})
        self.assertEqual(self.s["slots"]["warning"], "none")


if __name__ == "__main__":
    unittest.main()
