"""Check the proposed B03 blocking as a graph. No engine movement is inferred."""
from collections import defaultdict
import json
from math import dist, isfinite
from pathlib import Path
import unittest

from morning import PROMPTS, menu

YARD = json.loads(Path(__file__).with_name("yard.json").read_text(encoding="utf8"))


def reachable(start, closed):
    edges = defaultdict(set)
    for edge, (a, b) in YARD["links"].items():
        if edge not in closed:
            edges[a].add(b)
            edges[b].add(a)
    seen, todo = set(), [start]
    while todo:
        node = todo.pop()
        seen.add(node)
        todo.extend(edges[node] - seen)
    return seen


class Yard(unittest.TestCase):
    def test_routes(self):
        points = YARD["markers"]
        self.assertTrue(all(len(p) == 3 and all(map(isfinite, p)) for p in points.values()))
        self.assertGreater(dist(points["p1"], points["p2"]), 1)
        for a, b in YARD["links"].values():
            self.assertGreater(dist(points[a], points[b]), 0)
        self.assertEqual(len(YARD["exchanges"]), 3)
        blocked = set()
        for turn, exchange in enumerate(YARD["exchanges"]):
            actors = [exchange[k] for k in ("dealer", "netter", "porter")]
            self.assertEqual(len(set(actors) & points.keys()), 3)
            for beat, targets in YARD["actions"].items():
                self.assertEqual(PROMPTS[beat][0], YARD["scene"])
                s = {"beat": beat, "morning": {"round": turn}}
                legal = set(menu(s, "p1")) - {"pass"}
                if turn == 2:
                    self.assertEqual(legal, set(targets))
                for seat in ("p1", "p2"):
                    paths = reachable(seat, blocked if beat == "b_yard" else set())
                    self.assertTrue({targets[move] for move in legal} <= paths)
            blocked.update(exchange["block"])
            self.assertTrue(blocked <= YARD["links"].keys())
            self.assertNotIn("back", reachable("p1", blocked))
        self.assertNotIn("exit", reachable("p2", blocked))
        self.assertIn("shafts", reachable("p1", {"climb", "door", "under"}))


if __name__ == "__main__":
    unittest.main()
