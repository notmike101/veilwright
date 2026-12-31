"""Synthetic A01–B12 runs. No game saves, player data, or timed play claims."""
from contextlib import closing
import json
import secrets
import sqlite3
import subprocess
import sys
import unittest

import afternoon
import days
from rehearse import HERE, path_for
from test_afternoon import opening

EVENING = """a_model pour drop
a_model angle pour
a_model pour untie
a_model pass pass
a_report damage walk
a_access lamp lamp
a_fit window tension
a_view pella fold
a_board inspect wages
a_watch board ladder
a_post warning pass
a_date runner order
a_send crew town
a_done spare_line beds
a_first crew crew"""
MORNING = """b_chain weight look
b_crew return runners
b_paper sieve hem
b_tub single unload
b_tub double lower
b_tub boat raise
b_copy wall retire
b_sale sling brakes
b_listen sol gardeners
b_draft two pass
b_room guard hatch
b_record seal seal"""
EAST = """r_path east backing
r_fork boot support
r_answer repeat answer
r_bank shore rear
r_hearth heel paddle
r_shares wages bargain
r_price gift repair
r_joint right left
r_method split pass
r_crew bows planks
r_order margins relay"""
HOME = """h_bank contact watch
h_meet host cover
h_rooms tubs gate
h_route face chair
h_route gear punt
h_move east_loft pass
h_move west_vines pass
h_debt teeth hook
h_signal cloth lookout
h_count floors hosts
h_shift wake relief"""


class Days(unittest.TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(sqlite3.connect(":memory:")))

    def start(self, route="yard yard", loss=False):
        seq = opening(self.db, route, rope=True)["seq"]
        script = ["change orders cake", "board plain hooked", "delivery intro mark", "shelf lid wages",
                  "cord promise promise"]
        script += ["wash pass pass"] * 2 if loss else ["wash strain line"]
        script += ["door west east", "claim sample compare", "terms west east"]
        if route != "yard yard":
            script = ["wash away pass", "wash away pass", "door away observe", "claim away guarantee", "terms away pass"]
        for line in script:
            seq += 1
            afternoon.resume(self.db, (seq, *line.split()))
        return seq

    def play(self, script):
        s, _ = days.resume(self.db)
        for line in script.splitlines():
            turn = (s["seq"] + 1, *line.split())
            s, status = days.resume(self.db, turn)
            self.assertEqual(status, "recorded")
            self.assertEqual(days.resume(self.db), (s, "loaded"))
        return s

    def reject(self, line):
        before, _ = days.resume(self.db)
        with self.assertRaises(ValueError):
            days.resume(self.db, (before["seq"] + 1, *line.split()))
        self.assertEqual(days.resume(self.db), (before, "loaded"))

    def test_two_days(self):
        seq = self.start()
        original = afternoon.resume(self.db)[0]
        night = self.play(EVENING)
        self.assertEqual((night["day"], night["beat"]), (1, "dawn"))
        self.assertNotIn("survivor", night["seen"]["p2"])
        self.reject("dawn ready pass")
        self.reject("b_chain pull pass")
        morning = self.play("dawn ready ready\n" + MORNING)
        self.assertEqual(morning["morning"]["first_watch"], "crew")
        self.assertEqual(morning["morning"]["account"]["audience"], "keeper")
        self.assertNotIn("double_carry", morning["seen"]["p1"])
        done = self.play(EAST + "\n" + HOME)
        self.assertEqual(done["slots"], dict(shoe="lost", shelter="trusted", warning="crew",
                                             proof="sealed", rig="split", refuge="clear"))
        self.assertEqual(done["rope"], original["rope"])
        self.assertEqual(done["residents"], {"east": 0, "west": 0})
        self.assertEqual(done["refuge"]["remaining"], 0)
        self.assertEqual(done["next"], {"p1": "C01", "p2": "C01"})
        self.assertEqual(done["relay"]["shortfall"], 0)
        for turn in ((seq+1, "a_model", "pour", "drop"), (night["seq"]+1, "dawn", "ready", "ready")):
            self.assertEqual(days.resume(self.db, turn), (done, "duplicate"))
        self.assertEqual(afternoon.resume(self.db)[0], original)
        self.reject("dawn ready ready")

    def test_withdrawal(self):
        self.start("leave inlet")
        self.reject("a_model drawing pass")
        s, _ = days.resume(self.db)
        while s["beat"]:
            self.assertEqual(days.menu(s, "p1"), ["away"])
            move = "ready" if s["beat"] == "dawn" else "pass"
            s = self.play(s["beat"] + " away " + move)
            self.assertLess(s["seq"], 80)
        self.assertEqual(s["next"]["p1"], "wake")
        self.assertEqual(s["refuge"]["remaining"], 8)
        self.assertEqual([s["slots"][slot] for slot in ("warning", "proof", "rig", "refuge")],
                         ["none", "thin", "bare", "full"])

    def test_upstream_receipt(self):
        self.start()
        self.play(EVENING + "\ndawn ready ready\n" + MORNING)
        self.play("r_path town backing\nr_fork cut pass\nr_answer runner pass\nr_bank sketch pass\n"
                  "r_shares pass pass\nr_price share pass\nr_joint left right\nr_reply sketch pass\n"
                  "r_method split split\nr_crew bows planks")
        self.reject("r_order band margins")
        self.reject("r_order relay margins")
        s = self.play("r_order pass margins\nh_bank contact watch\nh_meet host cover\nh_rooms tubs gate")
        self.assertEqual(s["slots"]["rig"], "bare")
        self.assertEqual(s["refuge"]["rooms"], ["loft"])
        self.assertTrue(s["relay"]["sent"] and not s["relay"]["reply"])
        self.play("h_route gear pass\nh_route pass pass")
        self.reject("h_move west_vines pass")
        end = self.play("h_move east_loft pass\nh_debt hearing pass\nh_signal voice pass\n"
                        "h_count hosts cups\nh_shift pass pass")
        self.assertEqual(end["residents"], {"west": 4, "east": 1})
        self.assertEqual(end["refuge"]["remaining"], 5)
        self.assertFalse(end["refuge"]["checked"])
        self.assertEqual(end["slots"]["refuge"], "half")

    def test_unavailable_property(self):
        self.start(loss=True)
        self.play(EVENING + "\ndawn ready ready\n" + MORNING + "\n" + EAST)
        self.play("h_bank contact prints\nh_meet host job\nh_rooms gate tubs")
        self.reject("h_route chair gear")
        self.play("h_route face chair\nh_route pass pass")
        self.reject("h_move west_loft pass")
        self.reject("h_move east_loft pass")

    def test_consent_and_address(self):
        self.start()
        self.play(EVENING + "\ndawn ready ready\n" + MORNING + "\n" + EAST + "\nh_bank contact pass")
        self.reject("h_meet pass host")
        self.play("h_meet host alarm\nh_rooms tubs gate")
        self.reject("h_route gear gear")
        self.reject("h_route chair face")
        self.play("h_route face chair\nh_route gear punt")
        self.reject("h_move west_vines pass")
        self.reject("h_move pass east_loft")
        s = self.play("h_move east_loft pass")
        self.assertEqual(s["residents"], {"east": 1, "west": 4})
        self.assertEqual(s["refuge"]["arrivals"]["loft"]["count"], 3)
        self.play("h_debt pass pass\nh_porch strap pass\nh_porch queue pass")
        self.reject("h_signal pass post")
        self.play("h_signal post pass")
        self.reject("h_count hosts floors")
        end = self.play("h_count floors hosts\nh_shift pass relief")
        self.assertEqual(end["refuge"]["remaining"], 5)
        self.assertIn("remaining_5", end["seen"]["p1"])
        self.assertNotIn("remaining_5", end["seen"]["p2"])

    def test_missing_trial(self):
        self.start()
        self.play(EVENING + "\ndawn ready ready\n" + MORNING + "\nr_path town pass\nr_fork pass pass\n"
                  "r_answer pass pass\nr_bank pass pass\nr_shares pass pass\nr_price share pass\n"
                  "r_joint pass pass\nr_method shoe pass")
        self.reject("r_crew cradle guide")
        s = self.play("r_trial pass pass\nr_crew cradle guide\nr_order lookout escape")
        self.assertEqual(s["slots"]["rig"], "bare")

    def test_completions(self):
        self.start()
        self.play(EVENING + "\ndawn ready ready\n" + MORNING)
        self.play("r_path town pass\nr_fork pole pass\nr_answer runner pass\nr_bank basket rail\n"
                  "r_shares bargain wages\nr_price challenge pass\nr_chest gate vote\nr_joint left right\n"
                  "r_reply confirmed pass")
        for method, work, order in [
            ("shoe", "cradle guide", "lookout escape"),
            ("wing", "shoulders lifters", "slip test"),
            ("split", "bows planks", "margins band"),
        ]:
            with self.subTest(method=method), closing(sqlite3.connect(":memory:")) as copy:
                self.db.backup(copy)
                s, _ = days.resume(copy)
                for line in ("r_method " + method + " pass", "r_crew " + work, "r_order " + order):
                    s, _ = days.resume(copy, (s["seq"]+1, *line.split()))
                self.assertEqual(s["slots"]["rig"], method)
                self.assertLess(s["relay"]["dispatch_seq"], s["relay"]["reply_seq"])
                self.assertEqual(s["relay"]["shortfall"], 3)
                self.assertEqual(s["residents"], {"east": 4, "west": 4})

    def test_history(self):
        with self.assertRaises(ValueError):
            days.resume(self.db)
        seq = self.start()
        with self.assertRaises(ValueError):
            days.resume(self.db, (seq+2, "a_model", "drawing", "pass"))
        self.play("a_model drawing pass")
        with self.assertRaises(ValueError):
            days.resume(self.db, (seq+1, "a_model", "pass", "drawing"))
        self.db.execute("UPDATE afternoon SET p2='pass' WHERE beat='board'")
        self.db.commit()
        with self.assertRaises(ValueError):
            days.resume(self.db)

    def test_cli(self):
        self.start()
        n = self.play(EVENING)["seq"] + 1
        trial = "test-" + secrets.token_hex(7)
        path = path_for(trial)
        self.assertFalse(path.exists())
        self.addCleanup(path.unlink, missing_ok=True)
        with closing(sqlite3.connect(path)) as db:
            self.db.backup(db)
        cmd = [sys.executable, "-B", str(HERE / "days.py"), "--trial", trial]
        turn = ["--record", str(n), "dawn", "ready", "ready"]
        for args, status in ((turn, "recorded"), ([], "loaded"), (turn, "duplicate")):
            self.assertEqual(json.loads(subprocess.check_output(cmd + args)),
                             {"seq": n, "status": status, "complete": False})
        self.assertEqual(json.loads(subprocess.check_output(cmd + ["--gm"]))["gm"]["day"], 2)

    def test_bindings(self):
        inv = json.loads((HERE.parent / "design/inventory.json").read_text(encoding="utf8"))
        for module, slot, _ in days.STAGES.values():
            q = next(item for item in inv["quests"] if item["slot"] == slot)
            self.assertEqual({p[0] for p in module.PROMPTS.values()},
                             {item["id"] for item in inv["scenes"] if item["quest"] == q["id"]})


if __name__ == "__main__":
    unittest.main()
