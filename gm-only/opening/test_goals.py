"""Check the emitted opening goal's guards and finite flag paths without the game."""
from itertools import product
import json
import re
import unittest
from uuid import UUID, uuid5

from goals import HERE, OUTPUT, source


class EmittedGoal:
    def parse(self, text):
        self.text = text
        self.bindings = dict(re.findall(r'DB_VW_Open_Key\("([a-f0-9-]+)", "(\w+)"\);', self.text))
        self.rules = {}
        # Read the generated conditions and calls, independently of the author's Use rows.
        self.triggers = {}
        for section in self.text.split("\nIF\nCharacterUsedItemTemplate(")[1:]:
            event, section = section.split("\nAND\n", 1)
            template = re.fullmatch(r'_Actor, "([^"]+)", _Prop\)', event)[1]
            tests, calls = section.split("\n\n", 1)[0].split("\nTHEN\n")
            parts = tests.split("\nAND\n")
            self.assertEqual(parts[:6], [
                "CharacterGameMaster(_Actor, 0)", "CharacterIsPlayer(_Actor, 1)",
                "CharacterIsControlled(_Actor, 1)",
                "ItemIsInInventory(_Prop, 0)", "ItemIsLocked(_Prop, 0)", "GetUUID(_Prop, _ID)",
            ])
            marker = re.fullmatch(r'DB_VW_Open_Key\(_ID, "(\w+)"\)', parts[6])[1]
            self.triggers.setdefault(marker, set()).add(template)
            guards = []
            for line in parts[7:]:
                kind, name, value = re.fullmatch(
                    r'(GlobalGetFlag\(|ObjectGetFlag\(_Actor, )"VW_Open_(\w+)", ([01])\)', line).groups()
                guards.append((kind.startswith("Object"), name, value == "1"))
            *writes, message = calls.splitlines()
            self.assertRegex(message, r'^ShowNotification\(_Actor, "[^"]+"\);$')
            effects = []
            for line in writes:
                scope, name, suffix = re.fullmatch(
                    r'(GlobalSetFlag\(|ObjectSetFlag\(_Actor, )"VW_Open_(\w+)"(, 0)?\);', line).groups()
                self.assertEqual(bool(suffix), scope.startswith("Object"))
                effects.append((bool(suffix), name))
            self.rules.setdefault(marker, []).append((guards, effects))
        self.assertEqual(set(self.rules), set(self.bindings.values()))

    def use(self, seat, marker, expect=True):
        """Assume an eligible use. A second same-event rule must not fire after a write."""
        applicable = 0
        for guards, writes in self.rules[marker]:
            if all((name in self.flags[seat if actor else 0]) == value
                   for actor, name, value in guards):
                applicable += 1
                for actor, name in writes:
                    self.flags[seat if actor else 0].add(name)
        self.assertEqual(applicable, int(expect), (seat, marker, self.flags))


class OpeningGoal(EmittedGoal, unittest.TestCase):
    def setUp(self):
        self.parse(source())

    def test_source(self):
        if OUTPUT.exists():
            self.assertEqual(OUTPUT.read_text(encoding="ascii"), self.text)
        self.assertEqual(self.text, source())
        self.assertIn('GameStarted("VW_A01", 1)', self.text)
        self.assertEqual(self.text.count("CharacterUsedItemTemplate("), 14)
        self.assertNotIn("CharacterUsedItem(", self.text)
        self.assertNotIn("ItemIsContainer(", self.text)
        self.assertEqual(self.text.count("ShowNotification("), 14)
        namespace = UUID("3b9b2db1-8faf-48b1-b0a8-33a2e359a301")
        controls = "apron bank shelf drum fork stage catch model wardrobe shoe send".split()
        self.assertEqual(self.bindings, {str(uuid5(namespace, "item:" + m)): m for m in controls})
        book = json.loads((HERE.parent / "design/inventory.json").read_text(encoding="utf8"))
        q = next(q for q in book["quests"] if q["id"] == "Q1")
        self.assertEqual((q["cut"], q["slot"]), ("A04", "shoe"))
        self.assertEqual({f"Q1_{v.title()}" for v in q["values"]},
                         set(re.findall(r'GlobalSetFlag\("VW_Open_(Q1_\w+)"\);', self.text)))

    def test_levers(self):
        lever = "PUZ_Lever_Floor_A_b2caaad3-a783-43ea-a371-dcb77628823d"
        accepted = {(template, uid): marker for uid, marker in self.bindings.items()
                    for template in self.triggers[marker]}
        self.assertEqual(accepted, {(lever, uid): marker for uid, marker in self.bindings.items()})
        self.assertNotIn((lever, str(UUID(int=0))), accepted)
        for uid in self.bindings:
            self.assertNotIn(("wrong_template", uid), accepted)

    def test_paths(self):
        outcomes = {"wardrobe":"Held", "shoe":"Shared", "send":"Lost",
                    "shoe_then_hold":"Held", "send_then_hold":"Held"}
        routes = product(("apron", "bank"), ("shelf", "drum"), (True, False),
                         ("stage", "catch"), (1, 2), (1, 2), (1, 2), outcomes)
        count = 0
        for first, second, splice, sight, observer, lift, proposer, end in routes:
            world = set()
            self.flags = [world, set(), set(), set()]
            self.use(2, second, False)
            self.use(1, first)
            self.use(1, second, False)
            self.use(2, first, False)
            self.use(2, second)
            self.use(3, "fork", False)
            if splice:
                self.use(1, "fork")
            self.use(observer, sight)
            self.use(2, "fork", False)
            self.use(observer, "catch" if sight == "stage" else "stage", False)
            self.use(1, "model", False)
            self.use(3 - observer, "catch" if sight == "stage" else "stage")
            self.use(lift, "model")
            self.use(lift, "model", False)
            self.use(1, "wardrobe", False)
            self.use(3 - lift, "model")
            self.use(3, "shoe", False)
            self.assertEqual("Spliced" in world, splice)
            if end != "wardrobe":
                proposal = end.split("_")[0]
                self.use(proposer, proposal)
                self.use(proposer, proposal, False)
                self.use(3, proposal, False)
                self.use(3 - proposer, "send" if proposal == "shoe" else "shoe", False)
                self.assertFalse({"A04", "Opened", "Unavailable"} & world)
            self.use(3 - proposer, "wardrobe" if outcomes[end] == "Held" else end)
            self.assertTrue({"A01", "A02", "A03", "A04"} <= world)
            self.assertEqual({name for name in world if name.startswith("Q1_")}, {"Q1_" + outcomes[end]})
            self.assertEqual("Opened" in world, outcomes[end] == "Shared")
            self.assertEqual("Unavailable" in world, outcomes[end] == "Lost")
            self.assertEqual("WithCourier" in world, outcomes[end] == "Lost")
            self.assertEqual("WithSol" in world, outcomes[end] != "Lost")
            self.assertFalse(self.flags[3])
            for seat, marker in product((1, 2), self.rules):
                self.use(seat, marker, False)
            count += 1
        self.assertEqual(count, 640)


if __name__ == "__main__":
    unittest.main()
