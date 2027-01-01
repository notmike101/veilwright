"""Synthetic two-seat checks of the offline finale."""
import json
import unittest

import finale


def state(outcome="palm", locations=("north", "north"), gap=3):
    return dict(beat=finale.FIRST, finale={}, slots=dict(shoe="held", proof="sealed", shelter="hidden"),
                seen={"p1": [], "p2": []}, holder="p1", available=True, case_overboard=False,
                rise=dict(location=dict(zip(("p1", "p2"), locations))),
                impact=dict(outcome=outcome, delivered=3 if outcome == "palm" else 0,
                            stage_lost=outcome == "slip", displaced=[], missing=[], injuries=[]),
                morning=dict(account=dict(public=False, breach=False, supported=True,
                                          permissions={"p1": "seal", "p2": "seal"}, words="private phrase")),
                relay=dict(shortfall=gap))


def play(s, *pairs):
    for pair in pairs:
        moves = dict(zip(("p1", "p2"), pair.split(), strict=True))
        for seat, move in moves.items():
            if s["rise"]["location"][seat] == "away":
                assert move == "away"
            elif move not in finale.menu(s, seat):
                raise AssertionError((s["beat"], seat, move))
        s["beat"] = finale.resolve(s, moves)
    return s["finale"]


COAT = ("wear thread", "place seed")
VISIT = (*COAT, "crew cook", "hear pass")
DRILL = ("stop yield", "hide wait", "repeat inspect")
SHOW = ("fen drill", "public private", "water wood")


class FinalTest(unittest.TestCase):
    def test_three_versions_and_checkpoint(self):
        s = state()
        f = play(s, *VISIT, *DRILL, "share pass", "fen drill")
        resumed = json.loads(json.dumps(s))
        self.assertTrue(f["mended"])
        self.assertFalse(s["seen"]["p1"])
        self.assertEqual(s["seen"]["p2"], ["fen_woke_sol_with_a_seed"])
        play(s, *SHOW[1:])
        play(resumed, *SHOW[1:])
        self.assertEqual(s, resumed)
        self.assertIsNone(s["beat"])
        self.assertEqual(s["slots"]["account"], "chorus")
        self.assertEqual(f["versions"], ["drill", "fen", "water"])
        self.assertEqual(f["tellings"][1]["audience"], "one private keeper")
        self.assertNotIn("private phrase", json.dumps(f))

    def test_every_landing_can_end_quietly(self):
        endings = set()
        for outcome in finale.CLAIMANTS:
            s = state(outcome)
            f = play(s, *(["pass pass"] * 11))
            self.assertEqual(s["slots"]["account"], "silent")
            self.assertFalse(f["tellings"])
            self.assertEqual(sum(f["due"].values()), 12)
            self.assertEqual(f["unassigned"], 9 if outcome == "palm" else 0)
            endings.add(f["epilogue"][0])
        self.assertEqual(len(endings), 6)

    def test_past_terms_and_no_double_spend(self):
        for gap in range(4):
            for priority in ("cook_first", "crew_first"):
                s = state(gap=gap)
                f = play(s, *COAT, "cook crew", f"{priority} {priority}")
                self.assertEqual(sum(f["paid"].values()), 9)
                self.assertEqual(sum(f["due"].values()), gap)
                self.assertEqual(f["due"]["cook" if priority == "cook_first" else "crew"], 0)
                self.assertEqual(f["hearing"] is None, gap == 0)
        s = state()
        f = play(s, *COAT, "cook crew", "crew_first cook_first")
        self.assertEqual(f["unassigned"], 9)
        self.assertEqual(sum(f["paid"].values()), 0)

    def test_no_cash_for_damp_wood_or_second_day_of_work(self):
        s = state("root", gap=1)
        s["relay"]["terms"] = {"p1": "repair", "p2": "pass"}
        play(s, *COAT, "crew cook")
        self.assertNotIn("crew_first", finale.menu(s, "p1"))
        self.assertNotIn("sort", finale.menu(s, "p1"))
        f = play(s, "meal sort")
        self.assertEqual(f["sorting"], ["p2"])
        self.assertEqual(f["due"], {"crew": 7, "maker": 0, "cook": 3})

    def test_no_implicit_transfer_or_forced_invitation(self):
        s = state()
        play(s, "wear thread")
        self.assertNotIn("stool", finale.menu(s, "p2"))
        self.assertIn("stool", finale.menu(s, "p1"))
        s["slots"]["shoe"] = "lost"
        self.assertNotIn("stool", finale.menu(s, "p1"))
        f = play(s, "names place", "crew cook", "hear pass", *DRILL, "pass pass")
        self.assertFalse(f["mended"])
        self.assertNotIn("fen", finale.menu(s, "p2"))
        self.assertNotIn("correction", finale.menu(s, "p1"))

    def test_repeated_and_withdrawn_versions(self):
        for room, count, withheld in (("public private", 2, {}), ("withdraw private", 1, {"p1": "fen"})):
            s = state()
            f = play(s, *VISIT, *DRILL, "pass pass", "fen fen", room, "guest tip")
            self.assertEqual(len(f["tellings"]), count)
            self.assertEqual(s["slots"]["account"], "single")
            self.assertEqual(f["withheld"], withheld)

    def test_public_account_limited_by_permission_and_breach(self):
        s = state()
        play(s, *VISIT, *DRILL, "promise pass")
        s["slots"]["proof"] = "open"
        a = s["morning"]["account"]
        a.update(public=True, breach=True, permissions={"p1": "post", "p2": "post"})
        self.assertNotIn("correction", finale.menu(s, "p1"))
        a.update(breach=False, words="public line")
        a["permissions"]["p2"] = "seal"
        self.assertNotIn("correction", finale.menu(s, "p1"))
        a["permissions"]["p2"] = "post"
        play(s, "correction old", "private private", "water tip")
        self.assertEqual(s["slots"]["account"], "pair")
        self.assertEqual(s["finale"]["tellings"][0]["words"], "public line")

    def test_physical_interlock_and_sight_slit(self):
        s = state()
        f = play(s, *VISIT, "lock stop", "slit hide", "repeat inspect", "share pass", *SHOW)
        self.assertEqual(f["cover"], "share")
        self.assertEqual(f["equipment"]["f_glove"]["p1"], "lock")
        self.assertEqual(s["slots"]["account"], "chorus")

    def test_each_failed_safety_check_blocks_certification(self):
        for j, bad in enumerate(("stop pull", "hide pull", "repeat obey")):
            s = state()
            checks = list(DRILL)
            checks[j] = bad
            play(s, *VISIT, *checks)
            self.assertNotIn("share", finale.menu(s, "p1"))
            play(s, "decline pass")
            self.assertNotIn("drill", finale.menu(s, "p2"))

    def test_two_banks_do_not_combine_and_away_cannot_consent(self):
        s = state(locations=("north", "south"))
        f = play(s, "wear pass", "place pass", "crew cook", "hear pass", *DRILL, "pass pass")
        self.assertFalse(f["mended"] or f["compared"] or any(f["tests"].values()))
        self.assertNotIn("fen", finale.menu(s, "p2"))
        play(s, "fen old", "private private", "water wood")
        self.assertEqual(s["slots"]["account"], "pair")
        self.assertEqual([t["bank"] for t in f["tellings"]], ["north", "south"])
        s = state(locations=("away", "north"))
        play(s, *(["away pass"] * 11))
        self.assertEqual(s["slots"]["account"], "silent")


if __name__ == "__main__":
    unittest.main()
