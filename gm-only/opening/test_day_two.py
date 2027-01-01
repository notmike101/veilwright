"""Independent byte, placement, flag and route checks for the continuous two-day course."""
from dataclasses import replace
from hashlib import sha256
from itertools import combinations, product
import json
from math import dist
import unittest
from uuid import UUID, uuid5
from xml.etree import ElementTree as ET

import afternoon_controls
import day_one
import day_two
import evening_controls
import morning_controls
import readiness
import refuge_controls
import relay_controls
from test_day_one import Course


class Continuous(Course):
    def play(self, path, flip=False):
        for seat, key in path:
            self.use(3 - seat if flip else seat, key)

    def start(self, afternoon="intact", evening="crew"):
        self.morning("Held")
        self.play(afternoon_controls.ROUTES[afternoon])
        self.play(evening_controls.ROUTES[evening])
        self.use(1, "b01_dawn")
        self.use(2, "b01_dawn")

    def check_sources(self, builder, level, days, controls, uses):
        files = day_one.sources(builder)
        self.assertEqual(files, day_one.sources(builder))
        manifest = json.loads(files.pop("manifest.json"))
        self.assertEqual(manifest.pop("sha256"), {k: sha256(v).hexdigest() for k, v in files.items()})
        self.assertEqual(manifest, self.plan)
        goal = files.pop(f"Story/RawFiles/Goals/{level}.txt")
        self.assertEqual(goal, self.text.replace("\n", "\r\n").encode("ascii"))
        self.assertEqual(self.text.count(f'GameStarted("{level}", 1)'), 1)
        self.assertEqual(self.text.count("CharacterUsedItemTemplate("), uses)
        self.assertEqual(len(files), controls)
        self.assertEqual(manifest["extent"], [64, days*48])
        self.assertEqual(len(self.bindings), len(files))
        for i, scene in enumerate(manifest["scenes"]):
            self.assertEqual(scene["scene"], "ABC"[i//12] + f"{i%12+1:02d}")
            self.assertEqual(scene["next"], manifest["scenes"][i+1]["scene"] if i < days*12-1 else None)
        points = list(manifest["starts"])
        for row in manifest["placements"]:
            uid = str(uuid5(UUID("3b9b2db1-8faf-48b1-b0a8-33a2e359a301"), "item:" + row["key"]))
            key = self.bindings[uid]
            self.assertEqual(key, row["key"])
            root = ET.fromstring(files.pop(f"Levels/{level}/Items/{uid}.lsx"))
            item, = root.findall(".//node[@id='GameObjects']")
            fields = {a.get("id"): a.get("value") for a in item.iter("attribute")}
            self.assertEqual(fields["MapKey"], uid)
            self.assertEqual(fields["LevelName"], level)
            self.assertEqual(fields["Type"], "item")
            self.assertEqual(self.triggers[key], {"PUZ_Lever_Floor_A_" + fields["TemplateName"]})
            self.assertEqual(fields["TemplateName"], "b2caaad3-a783-43ea-a371-dcb77628823d")
            self.assertEqual(fields["CanBePickedUp"], "False")
            self.assertEqual(fields["CanBeMoved"], "False")
            self.assertEqual(fields["DisplayName"], row["label"])
            self.assertEqual(fields["RotationQuat"], "0 0 0 1")
            self.assertEqual(fields["Scale"], "0.78")
            x, y, z = map(float, fields["Position"].split())
            points.append([x, y, z])
            self.assertEqual(points[-1], row["at"])
            index = 4*int(z//16) + (int(x//16) if z//16 % 2 == 0 else 3-int(x//16))
            self.assertEqual(y, 0)
            self.assertTrue(2 <= x <= 62 and 2 <= z <= days*48-2)
            self.assertEqual(row["scene"], manifest["scenes"][index]["scene"])
            self.assertIn(key, manifest["scenes"][index]["controls"])
        self.assertFalse(files)
        self.assertTrue(all(dist(a, b) >= 2 for a, b in combinations(points, 2)))

    def test_two_approaches_on_flat_floor(self):
        # A conservative source check only. No engine AI grid or animations here.
        # Sample half-metre centres with one metre clear of each fixed point.
        width, depth = self.plan["extent"]
        free = set(product(range(2, 2*width-1), range(2, 2*depth-1)))
        sites = []
        for row in self.plan["placements"]:
            x, _, z = row["at"]
            cx, cz = 2*x, 2*z
            nearby = {(i, j): (i-cx)**2 + (j-cz)**2
                      for i in range(int(cx)-3, int(cx)+4) for j in range(int(cz)-3, int(cz)+4)}
            # Leave half a sample in reserve between cardinal neighbours.
            free.difference_update(p for p, d in nearby.items() if d < 2.5**2)
            sites.append((row["key"], {p for p, d in nearby.items() if d <= 3**2}))
        starts = [(x*2, z*2) for x, _, z in self.plan["starts"]]
        reached = set()
        pending = starts[:1]
        while pending:
            x, z = pending.pop()
            if (x, z) in free:
                free.remove((x, z))
                reached.add((x, z))
                pending.extend(((x-1, z), (x+1, z), (x, z-1), (x, z+1)))
        self.assertTrue(set(starts) <= reached)
        for key, nearby in sites:
            self.assertTrue(any(dist(a, b) >= 3 for a, b in combinations(reached & nearby, 2)), key)


class DayTwo(Continuous, unittest.TestCase):
    def setUp(self):
        self.plan, text = day_two.build()
        self.parse(text)

    def test_source_readback(self):
        # Compare all previously emitted files, not just the registration count.
        previous = day_one.sources()
        self.assertEqual(sha256(previous["manifest.json"]).hexdigest(),
                         "32120f2d1967b352f1e393bed1bcc92f985fc54f40a6f1329e3199bd5d7eb022")
        original, _ = day_one.build()
        self.assertEqual(self.plan["placements"][:60], original["placements"])
        self.check_sources(day_two.build, "VW_Days12", 2, 151, 175)
        report = readiness.campaign_coverage(day_two.build)
        self.assertEqual((report["mapped"], report["controls"], report["uses"]), (24, 151, 175))
        self.assertEqual(report["missing_core"], [f"C{i:02d}" for i in range(1, 13)])
        self.assertEqual((report["opening_archive_scope"], len(report["missing_optional"])), (4, 16))

    def test_invalid_extensions(self):
        for change in (dict(world="A11 -B01"), dict(actor=""), dict(world="A12 -B01 A05_Carrier"),
                       dict(set_world="A12"), dict(marker="b02_sieve"), dict(public='unsafe"')):
            altered = (replace(morning_controls.RULES[0], **change), *morning_controls.RULES[1:])
            batches = day_one.BATCHES + ((morning_controls.STATIONS, altered),
                                         (relay_controls.STATIONS, relay_controls.RULES),
                                         (refuge_controls.STATIONS, refuge_controls.RULES))
            with self.subTest(change=change), self.assertRaises(ValueError):
                day_one.build(batches, level=day_two.LEVEL, through=2)

    def test_overnight_and_personal_custody(self):
        self.morning("Shared")
        self.play(afternoon_controls.ROUTES["refusal"])
        self.use(1, "b01_dawn", False)
        self.play(evening_controls.ROUTES["unanswered"])
        for seat in (1, 2):
            for key in self.rules:
                if key.startswith("b") and key[1].isdigit() and key != "b01_dawn":
                    self.use(seat, key, False)
        self.use(3, "b01_dawn", False)
        self.use(2, "b01_dawn")
        snapshot = json.dumps([sorted(group) for group in self.flags])
        self.flags = [set(group) for group in json.loads(snapshot)]
        self.use(2, "b01_dawn", False)
        self.use(1, "b01_watch", False)
        self.use(1, "b01_dawn")
        self.use(2, "b01_dawn", False)
        self.use(2, "a12_cart", False)
        self.use(1, "b01_watch")
        self.assertIn("B01_Unprepared", self.flags[0])
        self.use(1, "b01_pot", False)
        self.play(morning_controls.ROUTES["pot_only"][1:])
        self.assertIn("B01_Handle", self.flags[0])

    def test_six_results(self):
        # Each retained outcome is achievable with intact stock. Separate tests exercise losses.
        outcomes = set()
        endings = {"Trusted": "a08_terms", "Exposed": "a08_open", "Hidden": "a08_refuse"}
        for first, shelter, watch, proof, rig, arrival, flip in product(
                ("Held", "Lost", "Shared"), endings, ("crew", "town", "decline"),
                ("sealed", "open", "decline"), ("split", "wing", "shoe", "bare"),
                ("both", "west", "refusal"), (True, False)):
            self.morning(first)
            self.play(afternoon_controls.ROUTES["intact"][:-1], flip)
            self.use(2 if flip else 1, endings[shelter])
            self.play(evening_controls.ROUTES[watch], flip)
            self.play(((1, "b01_dawn"), (2, "b01_dawn")), flip)
            self.play(morning_controls.ROUTES[proof], flip)
            self.assertIn({"crew": "B01_LineReady", "town": "B01_StairClear",
                           "decline": "B01_Unprepared"}[watch], self.flags[0])
            self.play(relay_controls.ROUTES[rig], flip)
            path = "wing_" + arrival if rig == "wing" and arrival != "refusal" else arrival
            self.play(refuge_controls.ROUTES[path], flip)
            expected = (first, shelter, "None" if watch == "decline" else watch.title(),
                        "Thin" if proof == "decline" else proof.title(), rig.title(),
                        {"both": "Clear", "west": "Half", "refusal": "Full"}[arrival])
            self.assertEqual({f for f in self.flags[0] if f.startswith("Q")},
                             {f"Q{i}_{v}" for i, v in enumerate(expected, 1)})
            self.assertIn("B12", self.flags[0])
            self.assertFalse(self.flags[3])
            outcomes.add(expected)
        self.assertEqual(len(outcomes), 972)

    def test_distinct_authority_and_earned_tools(self):
        for watch in ("crew", "town"):
            self.start(evening=watch)
            route = morning_controls.ROUTES["sealed"]
            self.play(route[:-1])
            self.use(1, "b04_seal", False)
            self.use(2, "b04_post", False)
            self.use(2, "b04_seal")
            self.use(1, "b04_refuse", False)
            for seat, key in relay_controls.ROUTES["heel"]:
                if key == "b06_heel" and watch == "town":
                    self.use(seat, key, False)
                    break
                if key in ("b06_paddle", "b07_gift", "b08_margins"):
                    self.use(3 - seat, key, False)
                self.use(seat, key)
            self.assertEqual("B06_LineUsed" in self.flags[0], watch == "crew")

    def test_loss_recovery_and_final_count(self):
        for path in ("refusal", "recovered"):
            self.start(path)
            self.play(morning_controls.ROUTES["salvage"])
            self.play(relay_controls.ROUTES["wing"])
            self.use(1, "b09_agreed", False)
            self.play(((1, "b09_prints"), (1, "b09_host"), (2, "b10_tubs")))
            self.use(2, "b10_arm", False)
            self.use(1, "b10_arm")
            self.use(1, "b10_east", path == "recovered")
            self.use(1, "b10_east", False)
            self.use(2, "b10_gate", False)
            self.use(1, "b10_relief")
            self.use(1, "b10_gate", False)
            self.use(2, "b10_gate")
            self.use(1, "b10_west", False)
            self.use(2, "b10_punt")
            self.use(2, "b10_west", False)
            self.use(1, "b10_west")
            self.play(((2, "b10_end"), (1, "b11_hear"), (1, "b12_sleep")))
            self.assertIn("Q6_Clear" if path == "recovered" else "Q6_Half", self.flags[0])
            for player, marker in product((1, 2), self.rules):
                self.use(player, marker, False)

    def test_inaction_and_previous_exposure(self):
        for path in ("exposed", "intact"):
            self.start(path)
            self.play(morning_controls.ROUTES["decline"])
            self.play(relay_controls.ROUTES["bare"])
            before = [s.copy() for s in self.flags]
            self.play(refuge_controls.ROUTES["independent"])
            self.assertIn("Q6_Half" if path == "intact" else "Q6_Full", self.flags[0])
            self.assertNotIn("B09_Alarm", self.flags[0])
            self.flags = before
            if path == "intact":
                self.use(2, "b09_agreed", False)
                self.play(refuge_controls.ROUTES["trusted"])
                self.assertIn("Q6_Half", self.flags[0])
            else:
                self.use(1, "b09_prints")
                self.use(1, "b09_host", False)
                self.use(1, "b09_job", False)
                self.use(2, "b09_job")
                self.use(2, "b09_host", False)
                self.use(1, "b09_host")
