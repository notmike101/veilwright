"""Paired rehearsal across all three days. Timings belong to playtests."""
from contextlib import closing
import json
import secrets
import sqlite3
import subprocess
import sys
import unittest

import journey
import test_days as t
from test_days import EVENING, MORNING, EAST, HOME

START = """parts watch watch
lift stop east
shadow lamp screens
find remove pass
approach climb duck
snag signal wait
paint guide pan
divide splice pass
sight post heels
rig pass pass
slot pass pass
visit teach pass
table last ask
depart yard yard
change orders cake
board plain hooked
delivery intro mark
shelf lid wages
cord promise promise
wash strain line
door west east
claim sample compare
terms west east"""
THROUGH = "\n".join((START, EVENING, "dawn ready ready", MORNING, EAST, HOME))
THIRD = """sunrise ready ready
c_fare room slippers
c_path north north
c_gap gardener walkers
c_signal washing board
c_order answer pass
c_bread pay pass
c_shape margins teams
c_commit split pass
i_above pass pass
i_turn pass pass
i_brush share pass
i_beds gutter walk
i_watch tend relief
i_coat tear blankets
f_coat wear thread
f_return place seed
f_bills crew cook
f_price hear pass
f_glove stop yield
f_blind hide wait
f_handover repeat inspect
f_wages share pass
f_offer fen drill
f_room public private
f_bowl water wood"""
SIDE = {
    "approach": ["X01 soil salt", "X01 clear pass"],
    "depart": ["X02 trough leaf", "X02 up down"],
    "a_model": ["A13 chair feet", "A13 back straps", "X03 trellis pass", "X03 bars crew"],
    "a_fit": ["A14 bowls suppers", "A14 hire pass"],
    "r_path": ["B13 herd plank", "B13 lift pass", "B14 tiles pass", "B14 pits wood"],
    "r_bank": ["Y01 stool chair", "Y01 pupil pass", "Y02 high_left low_right", "Y02 guide crock",
               "Y03 brush pass", "Y03 lower ask"],
    "f_coat": ["C14 shawl pass", "C14 gate pass", "Z01 paper pool", "Z01 trace pass",
               "Z02 shadow plate", "Z02 guide pass", "Z03 coat slide", "Z03 challenge pass",
               "Z04 ink dog", "Z04 copy decline"],
}


class Journey(unittest.TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(sqlite3.connect(":memory:")))
        self.scenes = set()

    def play(self, script, stops=None):
        s, _ = journey.resume(self.db)
        pending = dict(stops or {})
        for line in script.splitlines():
            for step in pending.pop(line.split()[0], []) + [line]:
                before = journey.inspect(s)
                self.scenes.add(before["scene"])
                code, p1, p2 = step.split()
                choices = before["invitations"].get(code, before)["actions"]
                self.assertIn(p1, choices["p1"], step)
                self.assertIn(p2, choices["p2"], step)
                turn = (s["seq"]+1, code, p1, p2)
                s, status = journey.resume(self.db, turn)
                self.assertEqual(status, "recorded")
                self.assertEqual(journey.resume(self.db, turn), (s, "duplicate"))
        return s

    def reject(self, line):
        before = journey.resume(self.db)
        with self.assertRaises(ValueError):
            journey.resume(self.db, (before[0]["seq"]+1, *line.split()))
        self.assertEqual(journey.resume(self.db), before)

    def test_complete_and_split_inventory(self):
        full = THROUGH.replace("r_hearth heel paddle", "r_hearth pass paddle")
        s = self.play(full + "\n" + THIRD.replace("i_beds gutter", "i_beds platform"), SIDE)
        self.assertIsNone(s["beat"])
        self.assertEqual(s["seq"], 129)
        self.assertEqual(s["relay"]["provisions"], dict(recipient="crew", portions=8))
        self.assertTrue(s["relay"]["dinner_lost"] and s["relay"]["replacement"])
        self.assertEqual(s["impact"]["sorting_deck"], ["p1"])
        self.assertEqual(s["impact"]["beds"]["north"], ["walk"])
        self.assertTrue(s["optional"]["Z03"]["print"])
        self.assertEqual(s["optional"]["Z04"]["retouch"], ["p1"])
        inventory = json.loads((journey.rehearse.HERE.parent / "design/inventory.json").read_text(encoding="utf8"))
        self.assertEqual(self.scenes, {row["id"] for row in inventory["scenes"]} - {"C13"})
        self.assertEqual(set(s["slots"]), {q["slot"] for q in inventory["quests"]})
        for q in inventory["quests"]:
            self.assertIn(s["slots"][q["slot"]], q["values"])
        self.reject("f_bowl water wood")
        self.reject("Z04 ink ink")

    def test_bank_reach_and_cost_of_a_new_route(self):
        self.play(THROUGH + "\nsunrise ready ready\nc_fare pass pass\nc_path escort south", SIDE)
        self.reject("C13 hatch elsewhere")
        self.play("C13 elsewhere hatch")
        self.reject("c_gap pass socket")
        s = self.play("C13 elsewhere dry")
        self.assertEqual(s["optional"]["C13"]["witnesses"], ["p2"])
        self.assertEqual(s["optional"]["C13"]["drying"], ["p2"])
        self.assertIn("C13", self.scenes)
        self.reject("C13 elsewhere loop")
        self.reject("c_gap walkers socket")
        self.finish_passing()
        s = journey.resume(self.db)[0]
        self.assertEqual(s["impact"]["off_queue"], 2)
        self.assertEqual(s["slots"]["account"], "silent")

    def finish_passing(self):
        s = journey.resume(self.db)[0]
        while s["beat"]:
            actions = journey.inspect(s)["actions"]
            pair = [next(a for a in ("away", "ready", "pass") if a in actions[p]) for p in journey.SEATS]
            s = self.play(" ".join([s["beat"], *pair]))
            self.assertLess(s["seq"], 160)

    def test_legacy_handoff_binds_earlier_choices(self):
        legacy = t.Days()
        legacy.db = self.db
        legacy.start()
        start = legacy.play("\n".join([EVENING, "dawn ready ready", MORNING, EAST, HOME]))
        self.reject("sunrise ready pass")
        self.reject("Y01 stool chair")
        s = self.play(THIRD)
        self.assertEqual(s["seq"], 99)
        self.assertEqual(s["slots"]["account"], "chorus")
        self.assertEqual(journey.days.resume(self.db)[0], start)
        self.db.execute("UPDATE days SET p1='pass' WHERE beat='h_shift'")
        self.db.commit()
        with self.assertRaisesRegex(ValueError, "earlier decisions"):
            journey.resume(self.db)

    def test_withdrawal(self):
        legacy = t.Days()
        legacy.db = self.db
        legacy.start("leave inlet")
        s = legacy.play("")
        while s["beat"]:
            s = legacy.play(s["beat"] + (" away ready" if s["beat"] == "dawn" else " away pass"))
        self.reject("sunrise ready ready")
        self.play("sunrise away ready")
        self.finish_passing()
        s = journey.resume(self.db)[0]
        self.assertEqual(s["next"]["p1"], "wake")
        self.assertEqual(s["slots"]["account"], "silent")

    def test_no_attendees(self):
        s = self.play(START.split("depart")[0] + "depart leave leave")
        self.assertIsNone(s["beat"])
        self.assertNotIn("account", s["slots"])
        self.reject("sunrise ready ready")

    def test_heard_ids_survive_costed_detour(self):
        prefix = START.split("table last")[0].replace("find remove", "find pass")
        s = self.play(prefix + "table patch ask\ntrial tap tap\ntrial tap tap\nhearing pass pass\ncustody pass pass", SIDE)
        self.assertEqual([row["seq"] for row in s["heard"]][-2:], [16, 17])
        self.assertEqual(self.play("depart yard yard")["heard"], s["heard"])

    def test_skipped_dependencies_and_missed_opportunities(self):
        self.play(THROUGH.split("a_model")[0])
        self.reject("X03 carry carry")
        self.play("X03 pass pass")
        self.reject("X03 bars trough")
        s = self.play("X03 bars crew")
        self.assertFalse(s["optional"]["X03"]["meal"])
        self.play("a_model" + THROUGH.split("a_model", 1)[1].split("r_bank")[0])
        self.play("Y03 brush pass")
        self.reject("Y03 lower ask")
        self.play("Y03 lower pass")
        self.reject("Y01 stool chair")
        self.play("r_bank" + THROUGH.split("r_bank", 1)[1] + "\nsunrise ready ready\nc_fare pass pass")
        self.reject("c_path escort pass")
        self.play("c_path upstream upstream")
        self.finish_passing()
        s = journey.resume(self.db)[0]
        self.assertFalse(s["finale"]["compared"])
        self.assertNotIn("Z03", s["optional"])

    def test_improvised_repair_needs_local_evidence(self):
        self.play(THROUGH + "\n" + THIRD.split("i_beds")[0])
        s = self.play("i_beds repair test")
        self.assertTrue(s["impact"]["repair_tested"])
        self.assertEqual(s["impact"]["beds"], {"north": ["repair"]})
        self.assertNotIn("dry", journey.menu(s, "p2"))
        self.play("i_watch tend relief\ni_coat tear blankets")
        self.play("Z03 pass pass")
        self.reject("Z03 challenge pass")
        self.reject("Z03 cup stone")
        s = self.play("Z03 stone pass")
        self.assertFalse(s["optional"]["Z03"]["print"])

    def test_no_remote_repair_or_retroactive_attendance(self):
        self.play(THROUGH + "\nsunrise ready ready\nc_fare pass pass\nc_path north south")
        s = journey.resume(self.db)[0]
        while s["beat"] != "i_beds":
            s = self.play(s["beat"] + " pass pass")
            self.assertLess(s["seq"], 95)
        s = self.play("i_beds repair test\ni_watch dry pass")
        self.assertFalse(s["impact"]["repair_tested"])
        self.assertEqual(s["impact"]["beds_lost"], ["south"])
        self.assertEqual(journey.menu(s, "p1"), ["pass"])

    def test_restart_mid_detour_rejects_shortcut_and_recovers(self):
        name = "detour-" + secrets.token_hex(7)
        path = journey.path_for(name)
        self.assertFalse(path.exists())
        self.addCleanup(path.unlink, missing_ok=True)
        with closing(sqlite3.connect(path)) as db:
            self.db = db
            anchor = self.play(START.split("approach")[0])
            pending = self.play("X01 soil pass")
        cmd = [sys.executable, "-B", str(journey.rehearse.HERE / "journey.py"), "--trial", name]
        seq = str(pending["seq"] + 1)
        # Neither jumping to the suspended exchange nor one invalid seat spends the turn.
        for action in ("approach climb duck", "X01 clear off-script"):
            result = subprocess.run(cmd + ["--record", seq, *action.split()], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
            self.assertNotIn(b"off-script", result.stderr)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(journey.resume(db), (pending, "loaded"))

        record = cmd + ["--record", seq, "X01", "pass", "pass"]
        for status in ("recorded", "duplicate"):
            self.assertEqual(json.loads(subprocess.check_output(record)),
                             dict(seq=int(seq), status=status, stopped=False, complete=False))
        with closing(sqlite3.connect(path)) as db:
            self.db = db
            recovered, _ = journey.resume(db)
            self.assertEqual(recovered["beat"], anchor["beat"])
            self.assertEqual(recovered["optional"]["X01"]["first"], {"p1":"soil", "p2":"pass"})
            self.assertFalse(recovered["optional"]["X01"]["wheel"])
            self.reject("X01 soil salt")
            continued = self.play("approach climb duck")
            self.assertEqual(continued["seq"], int(seq) + 1)
            self.assertEqual(continued["optional"], recovered["optional"])

    def test_cli_privacy_and_restart(self):
        name = "third-" + secrets.token_hex(7)
        path = journey.path_for(name)
        self.assertFalse(path.exists())
        self.addCleanup(path.unlink, missing_ok=True)
        with closing(sqlite3.connect(path)) as db:
            self.db = db
            self.play(THROUGH)
        cmd = [sys.executable, "-B", str(journey.rehearse.HERE / "journey.py"), "--trial", name]
        record = cmd + ["--record", "74", "sunrise", "ready", "ready"]
        self.assertEqual(json.loads(subprocess.check_output(record)),
                         dict(seq=74, status="recorded", stopped=False, complete=False))
        self.assertEqual(json.loads(subprocess.check_output(record))["status"], "duplicate")
        self.assertEqual(json.loads(subprocess.check_output(cmd + ["--gm"]))["gm"]["scene"], "C01")
        with closing(sqlite3.connect(path)) as db:
            db.execute("UPDATE journey SET edition='mismatch' WHERE seq=1")
            db.commit()
            with self.assertRaises(ValueError):
                journey.resume(db)
