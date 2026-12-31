"""GM-only regression cases. No player output, game files or real campaign saves."""
from contextlib import closing
import json
import secrets
import sqlite3
import subprocess
import sys
import unittest

from rehearse import BEATS, FLOW, HERE, SEATS, inspect, path_for, record


class Opening(unittest.TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(sqlite3.connect(":memory:")))

    def play(self, script):
        s, _ = record(self.db)
        for line in script.strip().splitlines():
            beat, first, second = line.split()
            s, status = record(self.db, (s["seq"] + 1, beat, first, second))
            self.assertEqual(status, "recorded")
            self.assertEqual(record(self.db), (s, "loaded"))
        return s

    def reject(self, *turn):
        before = record(self.db)
        with self.assertRaises(ValueError):
            record(self.db, turn)
        self.assertEqual(record(self.db), before)

    def test_bindings(self):
        inv = json.loads((HERE.parent / "design/inventory.json").read_text(encoding="utf8"))
        block = json.loads((HERE / "block.json").read_text(encoding="utf8"))
        quest = next(q for q in inv["quests"] if q["id"] == FLOW["quest"])
        self.assertEqual((quest["cut"], quest["slot"]), (FLOW["cut"], FLOW["slot"]))
        self.assertEqual(set(quest["values"]), {"lost", "held", "shared"})
        self.assertEqual(quest["unattended"], "held")
        zones = {s["id"]: set(s["markers"]) for s in block["scenes"]}
        used = {}
        for beat in BEATS.values():
            used.setdefault(beat["scene"], set()).update(set(beat["at"].values()) - {None})
        self.assertEqual(used, zones)
        self.assertEqual(set(used), {s["id"] for s in inv["scenes"] if s["quest"] == quest["id"]})

    def test_joint(self):
        s = self.play("""
            parts bridge thunder
            lift stop east
            shadow lamp screens
            find pass carry
            approach climb duck
            snag signal wait
            paint guide pan
        """)
        self.assertEqual((s["breakfast"], s["dye"], s["signature"]), ("earned", "salvaged", ["p2"]))
        self.reject(8, "divide", "credit", "splice")
        s = self.play("""
            divide credit credit
            sight heels post
            rig tar tassel
            rig braid tar
            slot call open
            slot cover call
            visit teach pass
            table patch ask
            trial tap lift
            trial tap pass
            hearing invite invite
        """)
        self.assertEqual(s["rope"]["cleat"], 2)
        self.assertTrue(s["credit"] and s["dusk_offer"] and s["lesson"])
        self.assertNotIn("inlet", s["seen"]["p2"])
        self.assertTrue(s["trials"][0]["jam"] and s["trials"][1]["clear"])
        self.assertEqual(s["calls"], [{"receiver":"p2", "result":"words"}, {"receiver":"p1", "result":"cue"}])
        self.assertEqual(s["comparisons"], ["hiss", "answer"])
        self.assertEqual(len(s["heard"]), 3)
        self.assertEqual([x["words"] for x in s["heard"]],
                         ["Wrong foot, love.", "You've put me after the comic again.", "Make me light!"])
        self.assertEqual(s["heard"][1]["listeners"], list(SEATS))
        self.assertIn("company", s["heard"][2]["listeners"])
        self.assertEqual(s["slots"], {})
        self.reject(19, "custody", "destroy", "keep")
        end = self.play("custody pass return\ndepart yard inlet")
        self.assertEqual(end["slots"], {"shoe":"shared"})
        self.assertEqual(end["next"], {"p1":"A05", "p2":"A07"})
        self.assertEqual(end["holder"], "sol")
        self.reject(21, "depart", "leave", "leave")
        self.assertEqual(record(self.db, (18, "hearing", "invite", "invite")), (end, "duplicate"))

    def test_pressure(self):
        s = self.play("parts watch watch\nlift west east")
        self.reject(3, "drop", "brace", "lower")
        self.assertEqual(inspect(s)["warning"], BEATS["drop"]["warning"][0])
        self.play("""
            drop lower brace
            find carry pass
            approach climb duck
            snag throw smash
        """)
        self.reject(7, "snag", "advance", "brake")
        s = self.play("""
            snag advance wedge
            divide splice pass
            sight post heels
            rig braid tar
            slot pass pass
            visit press teach
            table ask patch
            trial tap pass
            trial tap pass
            hearing invite invite
            custody destroy pass
            depart inlet inlet
        """)
        self.assertTrue(s["broken"] and s["splice"] and s["opened"])
        self.assertFalse(s["available"] or s["dusk_offer"] or s["lesson"])
        self.assertEqual((s["masks"], s["hand"], s["rope"]["cleat"]), ("yield", "free", 1))
        self.assertEqual((s["slots"]["shoe"], s["holder"], len(s["heard"])), ("lost", None, 4))

    def test_unattended(self):
        s = self.play("""
            parts watch watch
            lift below below
            drop wait wait
            drop wait wait
            drop wait wait
            find pass pass
            approach pass pass
            sight pass pass
            rig pass pass
            slot pass pass
            visit pass pass
            table pass pass
            trial pass pass
            hearing pass pass
            custody pass pass
            depart leave leave
        """)
        self.assertTrue(s["wrist_hurt"] and s["bank_broken"])
        self.assertEqual((s["hand"], s["lead"], s["breakfast"]), ("hurt", "stamp", "lost"))
        self.assertEqual((s["slots"], s["holder"], len(s["heard"])), ({"shoe":"held"}, "sol", 1))
        self.assertEqual(set(s["next"].values()), {"wake"})

    def test_absence(self):
        self.play("""
            parts watch watch
            lift below seam
            drop pull rip
            find pass remove
            approach climb duck
            snag wait wait
        """)
        self.reject(7, "snag", "advance", "wait")
        self.play("""
            snag wait wait
            snag wait wait
            sight pass pass
            rig pass pass
            slot pass pass
            visit pass pass
        """)
        self.reject(13, "table", "patch", "ask")
        self.play("table last ask")
        self.reject(14, "trial", "tap", "lift")
        s = self.play("depart leave yard")
        self.assertEqual((s["cloth"], s["wrist_hurt"], s["hand"]), ("torn", False, "hurt"))
        self.assertEqual((s["slots"]["shoe"], s["holder"], len(s["heard"])), ("lost", "courier", 1))

    def test_disagreement(self):
        self.play("parts watch watch\nlift stop below\nshadow pass pass")
        self.reject(4, "find", "carry", "remove")
        self.play("""
            find pass pass
            approach duck climb
            snag advance wait
            snag free wait
            divide pass pass
            sight pass pass
            rig pass pass
            slot pass pass
            visit pass pass
            table ask patch
            trial tap pass
            trial pass pass
            hearing pass invite
        """)
        self.reject(16, "custody", "snatch", "snatch")
        s = self.play("custody pass snatch\ndepart yard yard")
        self.assertEqual((s["holder"], s["witness"], s["slots"]["shoe"]), ("p2", "sol", "held"))
        self.assertTrue(s["return_requested"])
        self.assertFalse(s["opened"])
        self.assertTrue(all(h["listeners"] == list(SEATS) for h in s["heard"]))

    def test_rejection(self):
        self.reject(0, "parts", "watch", "watch")
        self.reject(2, "parts", "watch", "watch")
        self.reject(1, "parts", "watch", "anything")
        self.reject(1, "lift", "stop", "west")
        self.play("parts bridge thunder")
        self.reject(1, "parts", "thunder", "bridge")
        self.reject(True, "parts", "bridge", "thunder")
        self.reject(2, "lift", "west")
        self.db.execute("UPDATE rounds SET edition='unknown'")
        self.db.commit()
        with self.assertRaises(ValueError):
            record(self.db)
        for name in ("../trial", "a/b", ".local", "x.sqlite", "x:y"):
            with self.assertRaises(ValueError):
                path_for(name)

    def test_cli(self):
        trial = "test-" + secrets.token_hex(7)
        path = path_for(trial)
        self.assertFalse(path.exists())
        self.addCleanup(path.unlink, missing_ok=True)

        def run(*args):
            return subprocess.run([sys.executable, "-B", str(HERE / "rehearse.py"), "--trial", trial, *args],
                                  capture_output=True, text=True, check=False)

        turn = ("--record", "1", "parts", "watch", "thunder")
        self.assertEqual(json.loads(run(*turn).stdout), {"seq":1, "complete":False, "status":"recorded"})
        self.assertEqual(json.loads(run(*turn).stdout)["status"], "duplicate")
        self.assertNotEqual(run("--record", "2", "lift", "stop").returncode, 0)
        self.assertNotEqual(run("--record", "2", "lift", "stop", "send-message").returncode, 0)
        self.assertEqual(json.loads(run().stdout), {"seq":1, "complete":False, "status":"loaded"})
        self.assertEqual(json.loads(run("--gm").stdout)["gm"]["parts"]["p2"], "thunder")


if __name__ == "__main__":
    unittest.main()
