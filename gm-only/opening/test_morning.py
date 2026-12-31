"""Synthetic morning scenes. The caller owns the ledger and checks both menus."""
import unittest

from morning import FIRST, PROMPTS, menu, resolve


class Morning(unittest.TestCase):
    def setUp(self):
        self.s = dict(beat=FIRST, morning={}, evening={"jobs": {"beds": "p2"}},
                      slots={"warning": "town", "shoe": "held"}, seen={"p1": [], "p2": []},
                      available=True, holder="p1", borrowed_pot=True)

    def play(self, *turns):
        for turn in turns:
            first, second = turn.split()
            for seat, act in (("p1", first), ("p2", second)):
                self.assertIn(act, menu(self.s, seat))
            self.s["beat"] = resolve(self.s, dict(p1=first, p2=second))
        return self.s["morning"]

    def to_listen(self):
        self.play("weight look", "return runners", "sieve hem", "single unload", "double lower",
                  "boat raise", "wall retire", "sling brakes")
        self.assertEqual(self.s["beat"], "b_listen")

    def test_seal(self):
        self.to_listen()
        m = self.play("sol gardeners", "two pass", "guard hatch", "seal seal")
        self.assertEqual((m["crew"], m["step"], m["record"]), ("return", 3, "redacted"))
        self.assertEqual(self.s["slots"]["proof"], "sealed")
        self.assertEqual(m["account"]["audience"], "keeper")
        self.assertIn("fen_mourned", self.s["seen"]["p1"])
        self.assertNotIn("fen_mourned", self.s["seen"]["p2"])
        self.assertIsNone(self.s["beat"])

    def test_disclosure_without_consent(self):
        self.to_listen()
        self.play("pella iri", "below pass", "guard pass")
        self.assertNotIn("seal", menu(self.s, "p1"))
        m = self.play("leak refuse")
        self.assertTrue(m["account"]["breach"] and m["account"]["public"])
        self.assertTrue(m["account"]["supported"])
        self.assertEqual(self.s["slots"]["proof"], "thin")

    def test_open(self):
        self.to_listen()
        m = self.play("pella iri", "below pass", "pass pass", "post post")
        self.assertEqual((self.s["slots"]["proof"], m["account"]["audience"]), ("open", "board"))
        self.assertNotIn("release_admitted", self.s["seen"]["p1"])

    def test_paid_shift_and_object_cannot_prove_operator(self):
        self.to_listen()
        self.assertNotIn("shoe", menu(self.s, "p2"))
        m = self.play("shoe tally", "below pass", "guard hatch", "post post")
        self.assertFalse(m["account"]["supported"])
        self.assertTrue(m["account"]["public"])
        self.assertEqual(self.s["slots"]["proof"], "thin")

    def test_stock_and_repair(self):
        self.s["borrowed_pot"] = False
        self.assertNotIn("pot", menu(self.s, "p1"))
        self.assertNotIn("report", menu(self.s, "p1"))
        with self.assertRaises(ValueError):
            self.play("weight pull")
        m = self.play("pull report", "retrieve pass")
        self.assertTrue(m["low_board"])
        self.assertFalse(m["tools_lost"])
        self.assertEqual(self.s["seen"], {"p1": [], "p2": ["beds"]})
        with self.assertRaises(ValueError):
            self.play("return bedding")
        self.play("bedding flat")
        self.assertEqual(m["crew"], "bedding")

    def test_conflict_and_recovery(self):
        self.s.update(available=False, holder="courier")
        self.s["slots"]["shoe"] = "lost"
        m = self.play("pot pass", "bedding pass", "sieve hem", "double lower",
                      "unload single", "raise boat", "patch retire", "grab pass")
        self.assertEqual(m["misses"], ["boat_slipped", "passenger_fell"])
        self.assertNotIn("cut", menu(self.s, "p1"))
        self.play("turn pass", "pin pass", "cut danger")
        self.assertEqual(m["record"], "chalk")
        self.assertNotIn("paid_shift", self.s["seen"]["p2"])
        self.assertNotIn("shoe", menu(self.s, "p1"))

    def test_unsupported_or_withheld(self):
        self.to_listen()
        self.play("sol sol", "two pass", "hatch guard")
        m = self.play("seal seal")
        self.assertEqual(self.s["slots"]["proof"], "thin")
        self.assertFalse(m["account"]["supported"])

    def test_private_refusal(self):
        self.to_listen()
        self.play("gardeners sol", "two pass", "guard hatch")
        m = self.play("seal refuse")
        self.assertTrue(m["account"]["supported"])
        self.assertIsNone(m["account"]["audience"])
        self.assertEqual(self.s["slots"]["proof"], "thin")

    def test_all_refused(self):
        scenes = []
        for _ in range(9):
            scenes.append(PROMPTS[self.s["beat"]][0])
            m = self.play("pass pass")
        self.assertIsNone(self.s["beat"])
        self.assertEqual(set(scenes), {"B01", "B02", "B03", "B04"})
        self.assertEqual((m["crew"], m["record"], self.s["slots"]["proof"]), ("elsewhere", "gone", "thin"))
        self.assertTrue(m["hawker_helped"])
        self.assertFalse(m["low_board"] or m["account"]["public"])


if __name__ == "__main__":
    unittest.main()
