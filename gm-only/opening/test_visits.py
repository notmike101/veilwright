"""Inspect the complete emitted course without game resources or an editor."""
from hashlib import sha256
from itertools import combinations, product
import json
from math import dist
import unittest
from xml.etree import ElementTree as ET

import afternoon_controls
import day_one
import day_three
import evening_controls
from invitations import SEATS, STOPS, offers, take
import morning_controls
import readiness
import refuge_controls
import relay_controls
import third_a
import third_b
import third_c
from test_day_two import Continuous
from test_goals import EmittedGoal
from visit_examples import EXAMPLES
import visits


class Visits(EmittedGoal, unittest.TestCase):
    test_spacing = Continuous.test_two_approaches_on_flat_floor

    @classmethod
    def setUpClass(cls):
        cls.plan, cls.text = visits.build()
        parser = cls("test_spacing")
        parser.parse(cls.text)
        cls.rules, cls.bindings, cls.triggers = parser.rules, parser.bindings, parser.triggers

    def test_readback(self):
        files = day_one.sources(visits.build)
        self.assertEqual(files, day_one.sources(visits.build))
        data = files.pop("manifest.json")
        self.assertEqual(sha256(data).hexdigest(),
                         "fa1bf5cbfe61ac75d188fbee3528862a0d2e142f299fe2b453bf2c95c82a1800")
        manifest = json.loads(data)
        self.assertEqual(manifest.pop("sha256"), {k: sha256(v).hexdigest() for k, v in files.items()})
        self.assertEqual(manifest, self.plan)
        self.assertEqual(files.pop("Story/RawFiles/Goals/VW_All52.txt"),
                         self.text.replace("\n", "\r\n").encode("ascii"))
        self.assertEqual(self.plan["placements"][:234], day_three.build()[0]["placements"])
        points = list(self.plan["starts"])
        for row in self.plan["placements"]:
            uid, key = row["id"], row["key"]
            item = ET.fromstring(files.pop(f"Levels/VW_All52/Items/{uid}.lsx"))
            fields = {a.get("id"): a.get("value") for a in item.iter("attribute")}
            self.assertEqual(fields["MapKey"], uid)
            self.assertEqual(self.bindings[uid], key)
            self.assertEqual(fields["LevelName"], "VW_All52")
            self.assertEqual(fields["DisplayName"], row["label"])
            self.assertEqual(fields["CanBeMoved"], "False")
            self.assertEqual(fields["CanBePickedUp"], "False")
            self.assertEqual(self.triggers[key], {"PUZ_Lever_Floor_A_" + fields["TemplateName"]})
            xyz = list(map(float, fields["Position"].split()))
            self.assertEqual(xyz, row["at"])
            self.assertTrue(2 <= xyz[0] <= 94 and xyz[1] == 0 and 2 <= xyz[2] <= 142)
            points.append(xyz)
        self.assertFalse(files)
        self.assertTrue(all(dist(a, b) >= 2 for a, b in combinations(points, 2)))
        report = readiness.campaign_coverage()
        self.assertEqual((report["mapped"], report["mapped_core"], report["mapped_optional"]), (52, 36, 16))
        self.assertEqual((report["controls"], report["uses"]), (369, 1445))
        self.assertEqual(report["opening_archive_scope"], 4)
        self.assertEqual(report["evidence"], "source only")
        self.assertFalse(report["missing_core"] or report["missing_optional"])
        for change in ({"controls": []}, {"scene": "X01"}, {"next": "A01"}):
            plan, text = visits.build()
            plan["scenes"][-1].update(change)
            with self.assertRaises(ValueError):
                readiness.campaign_coverage(lambda: (plan, text))

    def visit(self, code, lead, blocked, withdraw=False):
        key = code.lower() + "_"
        self.use(3, key + "enter", False)
        self.use(lead, key + "enter")
        self.use(3-lead, key + "enter", False)
        moves, result = EXAMPLES[code]
        for i, action in enumerate(("pass",) if withdraw else moves):
            seat = lead if i % 2 == 0 else 3-lead
            self.use(1, blocked, False)
            self.use(2, blocked, False)
            self.use(3-seat, key + action, False)
            self.use(3, key + action, False)
            self.use(seat, key + action)
            self.assertIn(f"{code}_Choice{i//2}_{action}", self.flags[seat])
            if withdraw:
                break
            self.flags = list(map(set, json.loads(json.dumps(list(map(sorted, self.flags))))))
        self.use(3, key + "return", False)
        self.use(3-lead, key + "return")
        self.assertIn(code + ("_Withdrawn" if withdraw else "_Settled"), self.flags[0])
        for seat, marker in product((1, 2), self.rules):
            if marker.startswith(key):
                self.use(seat, marker, False)
        if withdraw:
            self.assertNotIn(code + "_T4", self.flags[0])
            return
        for name, value in result.items():
            if isinstance(value, bool):
                self.assertEqual(code + "_" + name in self.flags[0], value)
            elif name == "trainer":
                self.assertIn("C14_trainer_Partner", self.flags[0])
                self.assertIn("C14_Choice1_gate", self.flags[3-lead])
            elif isinstance(value, str):
                self.assertIn(code + "_" + name + "_" + value, self.flags[0])

    def test_unopened_core_matches_release(self):
        # Evaluate only the extra locks under a no-visit, no-escort history.
        previous = Visits("test_spacing")
        previous.parse(day_three.build()[1])
        locks = {code + "_Enter" for code in STOPS} | STOPS.keys() | {"C01_Escort"}
        for marker, baseline in previous.rules.items():
            actual = []
            for guards, effects in self.rules[marker]:
                if any(name in locks and positive for _, name, positive in guards):
                    continue
                actual.append(([g for g in guards if g[1] not in locks], effects))
            self.assertEqual(actual, baseline, marker)

    def test_three_days(self):
        paths = (((1, "bank"), (2, "shelf"), (1, "stage"), (2, "catch"), (2, "model"),
                  (1, "model"), (1, "wardrobe")) + afternoon_controls.ROUTES["intact"]
                 + evening_controls.ROUTES["crew"] + ((1, "b01_dawn"), (2, "b01_dawn"))
                 + morning_controls.ROUTES["sealed"] + relay_controls.ROUTES["split"]
                 + refuge_controls.ROUTES["refusal"] + ((1, "c01_dawn"), (2, "c01_dawn"))
                 + third_a.ROUTES["refusal"] + third_b.ROUTES["refusal"] + third_c.ROUTES["chorus"])
        windows = {"stage": ["X01"], "a05_beam": ["X02"], "a09_dipper": ["A13", "X03"],
                   "a10_hold": ["A14"], "b05_east": ["B13", "B14"], "b06_shore": ["Y01", "Y02", "Y03"],
                   "c02_close": ["C13"], "c09_coat": ["C14", "Z01", "Z02", "Z03", "Z04"]}
        self.assertEqual(set(EXAMPLES), STOPS.keys())
        for lead, mode in product((1, 2), ("bypass", "north", "south", "withdraw")):
            self.flags = [set() for _ in range(4)]
            seen = set()
            for player, marker in paths:
                seat = player if lead == 1 else 3-player
                if mode != "bypass":
                    for code in windows.get(marker, ()):
                        if (code == "C13" and mode != "south" or
                                mode == "south" and code in ("C14", "Z01", "Z02", "Z03")):
                            self.use(lead, code.lower() + "_enter", False)
                            continue
                        self.visit(code, lead, marker, mode == "withdraw")
                        seen.add(code)
                if marker == "b06_shore":
                    self.use(lead, "b06_crew", mode in ("north", "south"))
                    self.use(lead, "b06_home", False)
                    self.use(lead, "b06_crew", False)
                if marker == "c01_steps" and mode in ("south", "north"):
                    marker = "c01_south" if mode == "south" else "c01_mats"
                    if mode == "north":
                        self.use(seat, marker)
                        self.use(seat, "c02_keeper", False)
                        self.use(3-seat, "c02_keeper")
                        continue
                if marker == "c07_leave":
                    self.use(lead, "c07_deck", mode in ("north", "south"))
                    self.assertNotIn("C07_Dry", self.flags[0])
                self.use(seat, marker)
            self.assertEqual(self.flags[0] & STOPS.keys(), seen)
            self.assertEqual(len(seen), {"bypass": 0, "north": 15, "south": 12, "withdraw": 15}[mode])
            self.assertIn("Q9_Chorus", self.flags[0])
            self.assertFalse(self.flags[3])
            for seat, key in product((1, 2), self.rules):
                self.use(seat, key, False)

    def test_optional_decision_tables(self):
        # Compare every legal two-exchange tuple with the live offline menu,
        # including the same choices with and without inherited resources.
        total = 0
        for code, (beat, *_) in STOPS.items():
            for wheel, deck, learned, guide in product(*[
                    (False, True) if code == target else (False,)
                    for target in ("X03", "Y03", "Z03", "Z03")]):
                prior = {}
                flags = {code + "_Enter"}
                for source, field, value in (("X01", "wheel", wheel), ("Y01", "deck", deck),
                                             ("Z01", "learned", learned), ("Z02", "guide", guide)):
                    if value:
                        flags.add(source + "_" + field)
                        prior[source] = {field: True}
                state = dict(beat=beat, optional=prior, impact={"missing": []},
                             rise={"location": dict.fromkeys(SEATS, "south" if code == "C13" else "north")},
                             evening={"access": dict.fromkeys(SEATS, "lamp")})
                first = offers(state)[code]["actions"]
                for a, b in product(first["p1"], first["p2"]):
                    mid = dict(state, optional=prior.copy())
                    take(mid, code, {"p1": a, "p2": b})
                    last = offers(mid)[code]["actions"]
                    for c, d in product(last["p1"], last["p2"]):
                        trial = dict(mid, optional=prior.copy())
                        self.flags = [flags.copy(), {"Member", code + "_Lead"}, {"Member"}, set()]
                        prefix = code.lower() + "_"
                        self.use(1, prefix + a)
                        self.use(2, prefix + b)
                        self.use(1, prefix + c)
                        try:
                            take(trial, code, {"p1": c, "p2": d})
                        except ValueError as error:
                            self.assertEqual(code, "X03")
                            self.assertIn(str(error), ("Agree on one road", "One delivery only"))
                            self.use(2, prefix + d, False)
                            self.use(2, prefix + "pass")
                            continue
                        self.use(2, prefix + d)
                        self.assertIn(code + "_T4", self.flags[0])
                        for name, value in trial["optional"][code].items():
                            if isinstance(value, bool):
                                self.assertEqual(code + "_" + name in self.flags[0], value)
                            if isinstance(value, str):
                                if name == "trainer":
                                    value = "Lead" if value == "p1" else "Partner"
                                self.assertIn(f"{code}_{name}_{value}", self.flags[0])
                        for seat, choice in enumerate((c, d), 1):
                            self.assertIn(f"{code}_Choice1_{choice}", self.flags[seat])
                        if code == "X03" and "cart" not in trial["optional"][code]:
                            self.assertFalse({"X03_cart_crew", "X03_cart_household"} & self.flags[0])
                        total += 1
        self.assertEqual(total, 3117)

    def test_missing_permissions_and_recovery(self):
        def at(*world):
            self.flags = [set(world), {"Member"}, {"Member"}, set()]

        at("A08")
        self.use(1, "x03_enter")
        self.use(2, "a13_enter", False)
        self.use(1, "x03_carry", False)
        self.use(1, "x03_trellis")
        self.use(2, "x03_pass")
        self.use(1, "x03_bars")
        self.use(2, "x03_trough", False)
        self.use(2, "x03_crew")
        self.use(2, "x03_return")
        self.assertNotIn("X03_cart_crew", self.flags[0])
        self.use(1, "a13_enter")
        self.use(1, "a13_return")
        self.use(1, "a09_plan")

        at("B05", "B05_East")
        self.use(1, "y03_enter")
        self.use(1, "y03_brush")
        self.use(2, "y03_pass")
        self.use(1, "y03_lower")
        self.use(2, "y03_ask", False)
        self.use(2, "y03_promise", False)
        self.use(2, "y03_return")
        self.use(1, "y01_enter", False)
        self.use(1, "y02_enter", False)
        self.use(1, "b06_shore")

        at("C08", "Q8_Missing")
        for key in ("z01_enter", "z02_enter", "z03_enter"):
            self.use(1, key, False)
        self.use(1, "z04_enter")
        self.use(2, "z04_return")
        self.use(2, "c09_dry")
        at("C08", "Q8_None")
        self.use(1, "z03_enter")
        self.use(1, "z03_pass")
        self.use(2, "z03_pass")
        self.use(1, "z03_challenge", False)
        self.use(1, "z03_cup", False)
        self.use(1, "z03_return")
        self.use(1, "z02_enter", False)
        self.use(1, "c14_enter")
        self.use(1, "c14_return")

    def test_reservations(self):
        self.flags = [{"B05", "B05_Town", "X03_cart_household"}, {"Member"}, {"Member"}, set()]
        self.use(1, "b06_home")
        self.use(2, "b06_home", False)
        self.use(2, "b06_crew", False)
        self.flags[0] = {"B05", "B05_Town", "X03_cart_crew"}
        self.use(2, "b06_crew", False)
        self.flags[0] = {"A09"}
        self.use(1, "a14_enter", False)
        self.use(2, "a10_lamp")
        self.use(1, "a14_enter")
        self.use(1, "a10_fold", False)
        self.use(1, "a14_return")
        self.use(2, "a10_hold")
        self.use(1, "a14_enter", False)
