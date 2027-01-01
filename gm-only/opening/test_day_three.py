"""Read generated flags, triggers and LSX independently of the authoring rows."""
from hashlib import sha256
from itertools import product
import json
import unittest

import day_one
import day_two
import day_three
import morning_controls
import relay_controls
import refuge_controls
import readiness
import third_a
import third_b
import third_c
from test_day_two import Continuous


class DayThree(Continuous, unittest.TestCase):
    def setUp(self):
        self.plan, text = day_three.build()
        self.parse(text)

    def night(self, rig="split", arrival="refusal", watch="crew"):
        self.start(evening=watch)
        self.play(morning_controls.ROUTES["sealed"])
        self.play(relay_controls.ROUTES[rig])
        self.play(refuge_controls.ROUTES[arrival])

    def dawn(self, flip=False):
        self.play(((1, "c01_dawn"), (2, "c01_dawn")), flip)

    def test_sources(self):
        self.check_sources(day_three.build, "VW_Days123", 3, 234, 303)
        for builder, digest in (
                (day_two.build, "37195c2d567c5d0f366a8667a4dc0a94f248c0afd933223b679b229da1ea63eb"),
                (day_three.build, "8925e0741096126d6fffb2bd3dfb6d6ccc9530f994d7ea3a8120341cfc3a69eb")):
            self.assertEqual(sha256(day_one.sources(builder)["manifest.json"]).hexdigest(), digest)
        previous, old_goal = day_two.build()
        self.assertEqual(previous["placements"], self.plan["placements"][:151])
        self.assertIn(old_goal.split("IF\nCharacterUsedItemTemplate(", 1)[1].split("EXITSECTION")[0], self.text)
        report = readiness.campaign_coverage(day_three.build)
        self.assertEqual((report["mapped"], report["controls"], report["uses"]), (36, 234, 303))
        self.assertEqual(report["missing_core"], [])
        self.assertEqual((report["opening_archive_scope"], len(report["missing_optional"])), (4, 16))

    def test_transitions(self):
        self.start()
        previous = "B12"
        for scene in self.plan["scenes"][24:]:
            for key in scene["controls"]:
                for guards, _ in self.rules[key]:
                    self.assertIn((False, previous, True), guards)
                    self.assertIn((False, scene["scene"], False), guards)
                    self.assertIn((True, "Member", True), guards)
                for seat in (1, 2, 3):
                    self.use(seat, key, False)
            previous = scene["scene"]
        self.night(watch="town")
        self.use(3, "c01_dawn", False)
        self.use(1, "c01_dawn")
        self.flags = [set(s) for s in json.loads(json.dumps(list(map(sorted, self.flags))))]
        self.use(1, "c01_dawn", False)
        self.use(2, "c01_steps", False)
        self.use(2, "c01_dawn")
        self.use(2, "c01_dawn", False)
        self.use(1, "b12_sleep", False)
        self.use(2, "c01_porter", False)
        self.use(1, "c01_coat")
        self.use(1, "c01_fare", False)
        self.use(2, "c01_fare")

    def test_routes(self):
        for line, loss, final, flip in product(third_a.ROUTES, ("refusal", "missing", "recovered"),
                                               third_c.ROUTES, (False, True)):
            if loss != "refusal" and line != "shoe":
                continue
            self.night()
            history = [s.copy() for s in self.flags]
            self.dawn(flip)
            for routes, choice in ((third_a.ROUTES, line), (third_b.ROUTES, loss), (third_c.ROUTES, final)):
                for seat, key in routes[choice]:
                    self.use(3, key, False)
                    self.use(3 - seat if flip else seat, key)
            expected = ({"miss": "Split", "prevent": "Wild", "refusal": "Wild"}.get(line, line.title()),
                        "Missing" if loss == "missing" else
                        "Scattered" if loss == "recovered" or line == "miss" else "None",
                        "Silent" if final == "refusal" else final.title())
            self.assertEqual({flag for flag in self.flags[0] - history[0] if flag.startswith("Q")},
                             {f"Q{i}_{value}" for i, value in enumerate(expected, 7)})
            self.assertTrue(all(old <= new for old, new in zip(history, self.flags)))
            self.assertIn("C12", self.flags[0])
            for seat, key in product((1, 2), self.rules):
                self.use(seat, key, False)

    def test_prior_terms_and_no_phantom_payment(self):
        for terms, debt in (("split", "Square"), ("repair", "DueOne"), ("bare", "DueThree")):
            self.start()
            self.play(morning_controls.ROUTES["sealed"])
            if terms == "repair":
                self.play(relay_controls.ROUTES["bare"][:3])
                self.play(((1, "b07_price"), (2, "b07_wages"), (1, "b07_repair"),
                           (2, "b07_leave"), (1, "b08_bare")))
            else:
                self.play(relay_controls.ROUTES[terms])
            self.play(refuge_controls.ROUTES["refusal"])
            self.dawn()
            self.play(third_a.ROUTES["shoe"])
            before = [s.copy() for s in self.flags]
            for release in (False, True):
                self.flags = [s.copy() for s in before]
                self.play(third_b.ROUTES["missing" if release else "refusal"])
                self.play(((1, "c09_dry"), (1, "c10_crew")))
                self.use(1, "c10_cook", False)
                self.use(2, "c10_cook")
                self.use(1, "c10_pay", release)
                self.use(1, "c10_sign", False)
                self.use(2, "c10_sign", release)
                self.use(2, "c10_sign", False)
                self.assertEqual(self.flags[0] & {"C10_Square", "C10_DueOne", "C10_DueThree"},
                                 {"C10_" + debt} if release else set())
                self.use(1, "c10_hear", not release)

    def test_overnight_positions_and_recovery(self):
        for arrival, lost in (("both", set()), ("west", {"East"}), ("refusal", {"East", "West"})):
            self.night("shoe", arrival)
            self.dawn()
            self.play(third_a.ROUTES["refusal"])
            self.assertIn("Q7_Shoe", self.flags[0])
            self.use(1, "c05_throw", False)
            self.use(1, "c05_check")
            self.use(1, "c05_east", False)
            self.use(2, "c05_release")
            self.assertEqual({s for s in ("East", "West") if "C05_Lost" + s in self.flags[0]}, lost)
            self.play(((1, "c06_pass"), (2, "c07_leave")))
            self.use(1, "c08_east", False)
            self.use(1, "c08_clear")
            for side in sorted(lost):
                key = "c08_" + side.lower()
                self.use(1, key)
                self.use(1, key + "_lift", False)
                self.use(2, key + "_lift")
                self.use(2, key + "_lift", False)
            self.use(2, "c08_fold")
            self.assertIn("Q8_Scattered" if lost else "Q8_None", self.flags[0])

    def test_withdrawal_and_final_ownership(self):
        self.night("bare")
        self.dawn()
        self.play(third_a.ROUTES["prevent"])
        self.play(third_b.ROUTES["refusal"])
        self.assertIn("C05_Held", self.flags[0])
        self.play(((1, "c09_names"), (2, "c10_hear"), (1, "c11_leave"), (2, "c12_old")))
        for key in ("c12_keep", "c12_pass", "c12_end"):
            self.use(1, key, False)
        self.use(2, "c12_pass")
        for key in ("c12_place", "c12_drill", "c12_keep"):
            self.use(1, key, False)
        self.use(2, "c12_pass", False)
        self.use(1, "c12_pass")
        self.use(1, "c12_water")
        self.use(1, "c12_wood", False)
        self.use(2, "c12_wood")
        self.assertIn("Q9_Single", self.flags[0])
