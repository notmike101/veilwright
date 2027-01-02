"""Exercise the three independent corner streams without running native tools."""
from copy import deepcopy
import unittest
from xml.etree import ElementTree as ET

import convert


class CornerStreams(unittest.TestCase):
    def test_triangle_inputs(self):
        corners = [(0,0,0, 1,0,0, 0,0), (1,0,0, 0,1,0, 1,0), (0,1,0, 0,0,1, 0,1)]
        tree = ET.fromstring(convert.collada("tri", corners, range(3)))
        tri = tree.find(".//{*}triangles")
        tri.find("{*}p").text = "0 1 0 1 2 1 2 0 2"
        expected = convert.streams(tree, "tri")
        self.assertEqual(expected["NORMAL"], [(0,1,0), (0,0,1), (1,0,0)])
        normal = tri.find("{*}input[@semantic='NORMAL']")
        for field, value in (("offset", "0"), ("offset", "3"), ("offset", "-1"),
                             ("semantic", "VERTEX"), ("semantic", "COLOR")):
            with self.subTest(field=field, value=value):
                bad = deepcopy(tree)
                bad.find(".//{*}input[@semantic='NORMAL']").set(field, value)
                with self.assertRaises(ValueError):
                    convert.streams(bad, "tri")
        # Input declaration order is independent of corner index order.
        tri.remove(normal)
        tri.insert(0, normal)
        self.assertEqual(convert.streams(tree, "tri", prepare=True), expected)
