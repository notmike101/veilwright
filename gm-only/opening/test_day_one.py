"""Inspect emitted Osiris, numeric LSX and quest outcomes without an engine."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
import unittest
from uuid import UUID, uuid5
from xml.etree import ElementTree as ET

import afternoon_controls as afternoon
import day_one
import evening_controls as evening
import readiness
from test_goals import EmittedGoal


class Course(EmittedGoal):
    def morning(self, result):
        self.flags = [set(), set(), set(), set()]
        for seat, key in ((1, "bank"), (2, "shelf"), (1, "stage"), (2, "catch"),
                          (2, "model"), (1, "model")):
            self.use(seat, key)
        key = {"Held": "wardrobe", "Shared": "shoe", "Lost": "send"}[result]
        self.use(1, key)
        if result != "Held":
            self.use(2, key)

    def test_all_reachable_controls(self):
        # After a cut, forget only flags that no remaining guard can observe.
        scenes = deepcopy(self.plan["scenes"])
        # The last A02 handle is usable after its cut until either A03 sight is taken.
        scenes[1]["controls"].remove("fork")
        scenes[2]["controls"].append("fork")
        frontier = {(frozenset(),) * 3}
        visited = set()
        for i, scene in enumerate(scenes):
            future = [key for later in scenes[i+1:] for key in later["controls"]]
            keep = [set(), set(), set()]
            for key in future:
                for guards, _ in self.rules[key]:
                    for personal, flag, _ in guards:
                        for slot in ((1, 2) if personal else (0,)):
                            keep[slot].add(flag)
            # Histories with identical current guards share the same local search.
            # Reattach dormant facts on exit. The emitted language only sets flags.
            reads = [set(), set(), set()]
            for key in scene["controls"]:
                for guards, _ in self.rules[key]:
                    for personal, flag, _ in guards:
                        for slot in ((1, 2) if personal else (0,)):
                            reads[slot].add(flag)
            exits = {}
            following = set()
            for history in frontier:
                entry = tuple(flags & used for flags, used in zip(history, reads))
                if entry not in exits:
                    exits[entry] = set(self.explore(scene, entry, keep, visited))
                    self.assertTrue(exits[entry])
                dormant = tuple(flags & live for flags, live in zip(history, keep))
                for result in exits[entry]:
                    following.add(tuple(x | y for x, y in zip(dormant, result)))
            frontier = following
            self.assertTrue(frontier)
        self.assertEqual(len(visited), self.plan["uses"])

    def explore(self, scene, entry, keep, visited):
        pending = [entry]
        seen = set()
        while pending:
            flags = pending.pop()
            if flags in seen:
                continue
            seen.add(flags)
            enabled = 0
            for seat, key in product((1, 2), scene["controls"]):
                matches = [n for n, (guards, _) in enumerate(self.rules[key])
                           if all((name in flags[seat if personal else 0]) == value
                                  for personal, name, value in guards)]
                if not matches:
                    continue
                self.assertEqual(len(matches), 1, key)
                enabled += 1
                visited.add((key, matches[0]))
                self.flags = [set(group) for group in flags]
                self.use(seat, key)
                self.assertNotEqual(self.flags, list(flags))
                if scene["scene"] in self.flags[0]:
                    for player, marker in product((1, 2), scene["controls"]):
                        self.use(player, marker, False)
                    yield tuple(frozenset(group & live) for group, live in zip(self.flags, keep))
                else:
                    pending.append(tuple(map(frozenset, self.flags)))
            self.assertGreater(enabled, 0, (scene["scene"], flags))


class DayOne(Course, unittest.TestCase):
    def setUp(self):
        self.plan, text = day_one.build()
        self.parse(text)

    def test_course(self):
        report = readiness.campaign_coverage(day_one.build)
        self.assertEqual((report["mapped"], report["controls"], report["uses"]), (12, 60, 65))
        self.assertEqual(report["opening_archive_scope"], 4)
        self.assertEqual(len(report["missing_core"]), 24)
        self.assertEqual(len(report["missing_optional"]), 16)
        self.assertIn('GameStarted("VW_Day01", 1)', self.text)
        self.assertNotIn('GameStarted("VW_A01", 1)', self.text)
        self.assertEqual(self.text.count("CharacterUsedItemTemplate("), 65)
        self.assertEqual(self.text.count("ShowNotification("), 65)
        self.assertEqual(self.text.count("DB_VW_Open_Key("), 60 + 65)
        self.assertEqual(self.text.count("PROC_VW_Open_Register();"), 2)
        files = day_one.sources()
        self.assertEqual(files, day_one.sources())
        manifest = json.loads(files.pop("manifest.json"))
        self.assertEqual(manifest.pop("sha256"), {n: sha256(b).hexdigest() for n, b in files.items()})
        self.assertEqual(manifest, self.plan)
        raw = files.pop("Story/RawFiles/Goals/VW_Day01.txt")
        self.assertEqual(raw, self.text.replace("\n", "\r\n").encode("ascii"))
        self.assertEqual(len(files), 60)
        owners = {}
        for i, scene in enumerate(manifest["scenes"], 1):
            self.assertEqual(scene["scene"], f"A{i:02d}")
            self.assertEqual(scene["next"], f"A{i+1:02d}" if i < 12 else None)
            for key in scene["controls"]:
                self.assertNotIn(key, owners)
                owners[key] = scene["scene"]
        self.assertEqual(owners.keys(), self.rules.keys())
        for row in manifest["placements"]:
            key, uid = row["key"], row["id"]
            self.assertEqual(uid, str(uuid5(UUID("3b9b2db1-8faf-48b1-b0a8-33a2e359a301"), "item:" + key)))
            self.assertEqual(self.bindings[uid], key)
            self.assertEqual(owners[key], row["scene"])
            root = ET.fromstring(files[f"Levels/VW_Day01/Items/{uid}.lsx"])
            item, = root.findall(".//node[@id='GameObjects']")
            self.assertIsNone(item.find(".//node[@id='InventoryList']"))
            attrs = {x.get("id"): (int(x.get("type")), x.get("value")) for x in item.iter("attribute")}
            self.assertEqual(attrs["Type"], (22, "item"))
            self.assertEqual(attrs["MapKey"], (22, uid))
            self.assertEqual(attrs["LevelName"], (22, manifest["level"]))
            self.assertEqual(attrs["TemplateName"], (22, "b2caaad3-a783-43ea-a371-dcb77628823d"))
            self.assertEqual(self.triggers[key], {"PUZ_Lever_Floor_A_" + attrs["TemplateName"][1]})
            self.assertEqual(attrs["DisplayName"], (28, row["label"]))
            self.assertEqual(attrs["CanBeMoved"], (19, "False"))
            self.assertEqual(attrs["CanBePickedUp"], (19, "False"))
            self.assertEqual(attrs["Position"], (12, " ".join(map(str, row["at"]))))
            self.assertEqual(attrs["RotationQuat"], (13, "0 0 0 1"))
            self.assertEqual(attrs["Scale"], (6, "0.78"))
            x, y, z = row["at"]
            self.assertTrue(2 <= x <= 62 and y == 0 and 2 <= z <= 46)
            index = int(row["scene"][1:]) - 1
            self.assertEqual((x // 16, z // 16), (3 - index % 4 if index // 4 == 1 else index % 4, index // 4))

    def test_bad_inputs(self):
        for field, value in (("world", "A03 -A05"), ("actor", ""), ("actor", "Member Unknown"),
                             ("set_world", "A11"), ("marker", "apron"), ("public", 'bad"call')):
            bad = replace(afternoon.RULES[0], **{field: value})
            with self.subTest(field=field), self.assertRaises(ValueError):
                day_one.build((day_one.BATCHES[0], (afternoon.STATIONS, (bad, *afternoon.RULES[1:])),
                               day_one.BATCHES[2]))
        for v in [("", 2, 3), ("Invalid", 3, 99), ("Collision", 6, 3)]:
            groups = deepcopy(day_one.BATCHES)
            groups[1][0]["A05"]["a05_cake"] = v
            with self.assertRaises(ValueError):
                day_one.build(groups)

    def test_connected_outcomes(self):
        seen = set()
        count = 0
        for q1, a, e, flip in product(("Held", "Shared", "Lost"), afternoon.ROUTES, evening.ROUTES, (False, True)):
            self.morning(q1)
            q2 = {"intact": "Trusted", "single": "Trusted", "exposed": "Exposed"}.get(a, "Hidden")
            q3 = {"crew": "Crew", "town": "Town"}.get(e, "None")
            for seat, key in afternoon.ROUTES[a] + evening.ROUTES[e]:
                if key == "a11_escort" and q2 != "Trusted":
                    self.use(3 - seat if flip else seat, key, False)
                    break
                self.use(3, key, False)
                self.use(3 - seat if flip else seat, key)
                self.use(3 - seat if flip else seat, key, False)
            else:
                self.assertTrue({f"A{i:02d}" for i in range(1, 13)} <= self.flags[0])
                expected = {f"Q1_{q1}", f"Q2_{q2}", f"Q3_{q3}"}
                self.assertEqual({f for f in self.flags[0] if f.startswith("Q")}, expected)
                for seat, key in product((1, 2), self.rules):
                    self.use(seat, key, False)
                self.assertFalse(self.flags[3])
                seen.add((q1, q2, q3))
                count += 1
        self.assertEqual((count, len(seen)), (132, 27))

    def test_custody_and_recovery(self):
        self.morning("Held")
        self.use(1, "a09_plan", False)
        for seat, marker in afternoon.ROUTES["recovered"]:
            if marker == "a08_recover":
                self.use(1, "a08_keep", False)
                self.use(2, "a08_sign", False)
            if marker == "a08_sign":
                self.use(1, marker, False)
            self.use(seat, marker)
        self.assertTrue({"A07_Lost", "A08_Recovered", "A08_Four", "A08_Debt"} <= self.flags[0])
        self.use(1, "a08_recover", False)
        for seat, marker in evening.ROUTES["crew"]:
            if marker == "a12_line":
                self.use(2, marker, False)
            self.use(seat, marker)
