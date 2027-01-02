"""Synthetic attributes only. No historical templates required by CI."""
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"environments"))
import physics_bank as bank


def synthetic():
    doc = ET.Element("save")
    region = ET.SubElement(doc, "region", id="PhysicsBank")
    node = ET.SubElement(region, "node", id="PhysicsBank")
    resource = ET.SubElement(node, "node", id="Resource")
    for key in ("Localized", "Name", "ID", "Template", "SourceFile"):
        ET.SubElement(resource, "attribute", id=key, value="fixture")
    return ET.tostring(doc)


class Bank(unittest.TestCase):
    def test_unique_slots(self):
        paths = set()
        for scene in bank.handoff.visits.build()[0]["scenes"]:
            for kind in bank.TEMPLATES:
                key = scene["scene"] + kind
                xml, record = bank.registration(synthetic(), "Public/Example", scene["scene"], kind, key)
                self.assertEqual(bank.read_bank(ET.fromstring(xml)), record)
                self.assertEqual(record["ID"], key)
                self.assertEqual(record["SourceFile"], record["Template"]+".bullet")
                self.assertNotIn(b"fixture", xml)
                paths.add(record["SourceFile"].lower())
        self.assertEqual(len(paths), 104)

    def test_wrong_region_and_missing_reference(self):
        for bad in (synthetic().replace(b"PhysicsBank", b"VisualBank"),
                    synthetic().replace(b"SourceFile", b"other"),
                    synthetic().replace(b"SourceFile", b"ID")):
            with self.assertRaises(ValueError):
                bank.registration(bad,"Public/Example","A02","VW_Walk","test")
