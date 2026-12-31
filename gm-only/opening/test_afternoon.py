"""Two-seat continuation through the second cut, all local synthetic inputs."""
from contextlib import closing
import json
import secrets
import sqlite3
import subprocess
import sys
import unittest

from afternoon import PROMPTS, resume
from rehearse import HERE, path_for, record


def opening(db, routes, rope=False):
    turns = ["parts watch watch", "lift stop east", "shadow lamp screens", "find remove pass"]
    turns += ["approach climb duck", "snag signal wait", "paint guide pan", "divide splice pass"] if rope else ["approach pass pass"]
    turns += ["sight post heels", "rig pass pass", "slot pass pass", "visit teach pass", "table last ask", "depart " + routes]
    for seq, line in enumerate(turns, 1):
        s, _ = record(db, (seq, *line.split()))
    return s


class Afternoon(unittest.TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(sqlite3.connect(":memory:")))

    def cli_trial(self):
        trial = "test-" + secrets.token_hex(7)
        path = path_for(trial)
        self.assertFalse(path.exists())
        self.addCleanup(path.unlink, missing_ok=True)
        return path, [sys.executable, "-B", str(HERE / "afternoon.py"), "--trial", trial]

    def play(self, *lines):
        s, _ = resume(self.db)
        for line in lines:
            turn = (s["seq"] + 1, *line.split())
            s, status = resume(self.db, turn)
            self.assertEqual(status, "recorded")
            self.assertEqual(resume(self.db), (s, "loaded"))
            self.assertEqual(resume(self.db, turn), (s, "duplicate"))
        return s

    def reject(self, line):
        s, _ = resume(self.db)
        with self.assertRaises(ValueError):
            resume(self.db, (s["seq"] + 1, *line.split()))
        self.assertEqual(resume(self.db), (s, "loaded"))

    def test_private(self):
        before = opening(self.db, "yard yard", True)
        self.reject("change cake beam")
        self.play("change orders beam")
        self.reject("board plain turn")
        s = self.play("board plain grind", "delivery intro mark", "shelf lid parasol", "cord promise promise")
        self.assertEqual((s["wakes"], s["mill_hour"], s["borrowed_pot"]), (8, "p2", True))
        self.assertIn("bed_reserved", s["seen"]["p1"])
        self.assertNotIn("bed_reserved", s["seen"]["p2"])
        self.reject("wash line ballast")
        s = self.play("wash line strain", "door west east", "claim sample compare")
        self.assertEqual((s["rope"]["cleat"], s["rope"]["floor"]), (0, 1))
        self.reject("terms east west")
        end = self.play("terms west east")
        self.assertEqual(end["slots"], {"shoe": "lost", "shelter": "trusted"})
        self.assertEqual(end["residents"], {"west": 4, "east": 4})
        self.assertEqual(end["settlement"], "neutral_inspection")
        self.assertEqual(record(self.db)[0], before)
        self.assertEqual(resume(self.db, (before["seq"]+1, "change", "orders", "beam")), (end, "duplicate"))
        self.reject("terms disclose disclose")

    def test_finite_stock(self):
        opening(self.db, "yard yard")
        self.play("change cake orders", "board question plain", "delivery intro errand",
                  "shelf lid wages", "cord promise promise", "wash strain ballast", "door east west")
        self.reject("claim recover pass")
        self.reject("claim divide guarantee")
        self.play("claim divide divide", "bench coarse-setfine setfine-general",
                  "bench coarse-fine setgeneral-general")
        self.reject("bench general-general coarse-setfine")
        s = self.play("bench coarse-borrow setgeneral-general", "terms disclose west")
        self.assertEqual([d["works"] for d in s["divisions"]], [False, False, True])
        self.assertTrue(s["iron_loan"])
        self.assertEqual((s["slots"]["shelter"], s["located"]), ("exposed", ["public"]))

    def missing_case(self):
        opening(self.db, "yard yard")
        s = self.play("change cake orders", "board question plain", "delivery intro errand",
                      "shelf lid wages", "cord promise promise", "wash pass pass", "wash pass pass",
                      "door east west")
        self.assertTrue(s["case_overboard"])
        self.reject("claim divide divide")
        self.reject("bench coarse-setfine setgeneral-general")
        return s["seq"]

    def test_declined_recovery(self):
        self.missing_case()
        s = self.play("claim contest pass", "terms east west")
        self.assertTrue(s["case_overboard"])
        self.assertFalse(s["case_recovered"])
        self.assertEqual(s["settlement"], "buyer_lost")
        self.assertNotIn("divisions", s)

    def test_recovered_stock(self):
        seq = self.missing_case()
        self.reject("claim recover guarantee")
        s = self.play("claim recover pass")
        self.assertTrue(s["case_overboard"] and s["case_recovered"])
        path, cmd = self.cli_trial()
        with closing(sqlite3.connect(path)) as db:
            self.db.backup(db)
        retry = [*cmd, "--record", str(seq + 1), "claim", "recover", "pass"]
        self.assertEqual(json.loads(subprocess.check_output(retry))["status"], "duplicate")
        self.db = self.enterContext(closing(sqlite3.connect(path)))
        self.reject("claim pass recover")
        end = self.play("claim divide divide", "bench coarse-setfine setgeneral-general", "terms east west")
        self.assertEqual(end["settlement"], "four_with_guarantor")
        self.assertEqual(resume(self.db, (seq + 1, "claim", "recover", "pass")), (end, "duplicate"))

    def test_distinct_witnesses(self):
        opening(self.db, "yard inlet")
        self.reject("change cake orders")
        self.play("change cake observe", "board turn observe")
        self.reject("delivery intro observe")
        s = self.play("delivery errand observe", "shelf lid observe", "cord promise observe")
        self.assertTrue(s["names_disclosed"] and s["description"])
        self.assertEqual(s["located"], [])
        self.play("trail direct observe", "wash call pass")
        self.reject("door east west")
        s = self.play("door east observe", "claim guarantee pass", "terms east pass")
        self.assertEqual((s["agreements"], s["located"]), ({"p1": "east"}, ["clerk"]))
        self.assertEqual(s["slots"]["shelter"], "exposed")

    def test_short_route(self):
        opening(self.db, "inlet inlet")
        self.reject("wash line strain")
        self.play("wash pass strain", "wash apron strain", "door observe observe")
        self.reject("claim sample compare")
        self.play("claim pass pass", "search tip pass")
        self.reject("search pass tip")
        s = self.play("search screen disarm", "terms pass pass")
        self.assertEqual((s["slots"]["shelter"], s["wash"], s["secured"]), ("hidden", 2, "apron"))
        self.assertNotIn("wakes", s)

    def test_public_sighting(self):
        opening(self.db, "leave yard")
        self.reject("change pass orders")
        s = self.play("change away orders", "board away hooked", "delivery away mark",
                      "shelf away wait", "shelf away lid", "cord away decline")
        self.assertFalse(s["description"])
        self.reject("wash away call")
        s = self.play("wash away pass", "wash away pass", "door away observe", "claim away pass",
                      "search away pass", "search away pass", "search away pass", "terms away pass")
        self.assertTrue(s["case_overboard"])
        self.assertEqual(s["located"], ["runner"])
        self.assertEqual(s["next"], {"p1":"wake", "p2":"A09"})
        self.assertEqual(s["slots"]["shelter"], "exposed")

    def test_boundaries(self):
        with self.assertRaises(ValueError):
            resume(self.db)
        self.assertFalse(self.db.execute("SELECT name FROM sqlite_master").fetchall())
        record(self.db, (1, "parts", "watch", "watch"))
        with self.assertRaises(ValueError):
            resume(self.db)
        opening(self.db, "leave leave")
        with self.assertRaises(ValueError):
            resume(self.db)
        inventory = json.loads((HERE.parent / "design/inventory.json").read_text(encoding="utf8"))
        self.assertEqual({scene for scene, _ in PROMPTS.values()},
                         {s["id"] for s in inventory["scenes"] if s["quest"] == "Q2"})

    def test_rewritten_history(self):
        opening(self.db, "yard yard")
        self.play("change orders pass")
        self.db.execute("UPDATE rounds SET p1='thunder' WHERE seq=1")
        self.db.commit()
        with self.assertRaises(ValueError):
            resume(self.db)

    def test_cli(self):
        path, cmd = self.cli_trial()
        with closing(sqlite3.connect(path)) as db:
            seq = opening(db, "inlet inlet")["seq"] + 1
        turn = ["--record", str(seq), "wash", "strain", "ballast"]
        for args, status in ((turn, "recorded"), ([], "loaded"), (turn, "duplicate")):
            out = json.loads(subprocess.check_output(cmd + args))
            self.assertEqual(out, dict(seq=seq, status=status, complete=False))
        self.assertEqual(json.loads(subprocess.check_output(cmd + ["--gm"]))["gm"]["beat"], "door")


if __name__ == "__main__":
    unittest.main()
