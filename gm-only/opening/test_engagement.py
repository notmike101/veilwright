"""Source and paired referee rehearsals only. No engine or network."""
from contextlib import closing
import json
from pathlib import Path
import re
import shutil
import sqlite3
import tempfile
import unittest

import engagement as e
import goals
import journey
import opposition as source
import pressure
from test_journey import THROUGH, THIRD


def course(destructive=False):
    script = THROUGH + "\n" + THIRD
    if destructive:
        script = script.replace("b_sale sling brakes", "b_sale grab brakes\nb_yard turn pass\nb_yard turn pass\nb_yard turn cut")
    game = dict(journey.rehearse.start(), chapter="opening", day=1, optional={})
    opening = []
    for i, line in enumerate(script.splitlines(), 1):
        yield [journey.inspect(game)["scene"], "turn", *line.split()]
        journey.advance(game, opening, i, *line.split())


def request(code, seat="p1"):
    return [code, "request", seat, goals.item_id(e.marker(code))]


def numbered(rows):
    return [[i, *r] for i, r in enumerate(rows, 1)]


class Source(unittest.TestCase):
    def test_binary_seals(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (root/"a.lsf").write_bytes(b"synthetic")
        seal = root/"resources.json"
        seal.write_text(json.dumps({"a": source.cr.digest(b"synthetic")}), encoding="utf8")
        pin = source.cr.digest(seal.read_bytes())
        source.check_binaries(root, ["candidate/a.lsx"], pin)
        (root/"a.lsf").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            source.check_binaries(root, ["candidate/a.lsx"], pin)
        seal.write_text(json.dumps({"a": source.cr.digest(b"changed")}), encoding="utf8")
        with self.assertRaises(ValueError):
            source.check_binaries(root, ["candidate/a.lsx"], pin)

    def test_exact_source(self):
        files = source.sources()
        pin = source.cr.digest(files["manifest.json"])
        self.assertEqual(source.verify(files, pin), pin)
        self.assertEqual(files, source.sources())
        text = files[source.GOAL].decode()
        for code in pressure.WINDOWS:
            rule = source.request(code)
            self.assertEqual(text.count(rule), 1)
            self.assertIn("CharacterIsControlled(_Actor, 1)", rule)
            self.assertIn(f'ObjectGetFlag(_Actor, "VW_Open_Pressure_{code}", 0)', rule)
            self.assertEqual(rule.split("THEN\n")[1], f'ObjectSetFlag(_Actor, "VW_Open_Pressure_{code}", 0);')
        for name in [source.GOAL, next(k for k in files if k.startswith("Conditional/"))]:
            if name.endswith(".lsx"):
                with self.assertRaises(ValueError):
                    source.roundtrip(files[name], files[name].replace(b'IsPlayer" type="19" value="False"',
                                                                     b'IsPlayer" type="19" value="True"'))
            bad = dict(files)
            bad[name] = bad[name][:-12]
            with self.assertRaises(ValueError):
                source.verify(bad, pin)
            manifest = json.loads(files["manifest.json"])
            manifest["sha256"][name] = source.cr.digest(bad[name])
            bad["manifest.json"] = json.dumps(manifest).encode()
            with self.assertRaises(ValueError):
                source.verify(bad, pin)


class Rehearsal(unittest.TestCase):
    def test_all_windows_both_seat_orders(self):
        for first in e.SEATS:
            rows, seen = [], set()
            for row in course():
                scene = row[0]
                if scene in e.WINDOWS and scene not in seen:
                    seen.add(scene)
                    rows.append(request(scene, first))
                    rows.append(request(scene, "p2" if first == "p1" else "p1"))
                    status = "stood_down" if scene == "C04" else "unchanged"
                    rows.append([scene, "resolve", "treat", "treat", "treat", status])
                rows.append(row)
            s = e.replay(numbered(rows))
            self.assertEqual(s["ledger"]["vey"], "stood_down")
            self.assertEqual(len(s["game"]["slots"]), 9)
            self.assertEqual(seen, e.WINDOWS.keys())
            self.assertFalse(s["ledger"]["cases"] or s["skills"])
            self.assertFalse(s["game"]["beat"])

    def test_skill_and_death_survive_replay(self):
        rows = list(course())[:4] + [request("A02")]
        use = ["A02", "skill", "vey", "arrest"]
        rows.append(use)
        self.assertNotIn("skill", e.staging(e.replay(numbered(rows)), "A02"))
        for invalid in (use, request("A02"), request("A05"), ["A02", "skill", "lutt", "imprint"],
                        ["A02", "request", "p2", goals.item_id("drum")]):
            with self.assertRaises(ValueError):
                e.replay(numbered(rows + [invalid]))
        rows.append(["A02", "death", "vey", "-", "release"])
        rows.extend(r for r in list(course())[4:] if r[0] < "A11")
        rows.append(request("A11"))
        s = e.replay(numbered(rows))
        self.assertEqual(set(e.staging(s, "A11")), {"fallback"})
        with self.assertRaises(ValueError):
            e.replay(numbered(rows + [["A11", "skill", "vey", "arrest"]]))

    def test_cooldown_across_release(self):
        rows = []
        for row in course():
            if row[0] == "C03":
                rows.extend([request("C03"), ["C03", "skill", "vey", "arrest"]])
            if row[0] == "C04":
                break
            rows.append(row)
        rows.append(request("C04"))
        with self.assertRaises(ValueError):
            e.replay(numbered(rows + [["C04", "skill", "vey", "arrest"]]))

    def test_departed_partner_cannot_be_blamed(self):
        for i, partner in enumerate(e.SEATS):
            rows = list(course())[:14]
            rows[-1][3+i] = "leave"
            state = e.replay(numbered(rows))
            scene = journey.inspect(state["game"])["scene"]
            actor = e.SEATS[1-i]
            harm = [scene, "harm", "example", actor, "accomplice", "porter", "brake"]
            with self.assertRaises(ValueError):
                e.replay(numbered(rows+[harm]))
            harm[4] = "absent"
            e.replay(numbered(rows+[harm]))
            harm[3] = partner
            with self.assertRaises(ValueError):
                e.replay(numbered(rows+[harm]))

    def test_paired_forks(self):
        text = (goals.HERE.parent / "design/integration-delta.md").read_text(encoding="utf8")
        base = Path(self.enterContext(tempfile.TemporaryDirectory())) / "base.sqlite"
        common = numbered([r for r in course() if r[0] < "B03"])
        with closing(sqlite3.connect(base)) as db:
            for event in common:
                e.resume(db, event)
        for branch in ("destructive", "diplomatic"):
            path = base.with_name(branch + ".sqlite")
            shutil.copyfile(base, path)
            self.assertEqual(path.read_bytes(), base.read_bytes())
            block = text.split("### B03 " + branch + " rehearsal")[1].split("```json")[1].split("```")[0]
            facts = json.loads(block)
            rows = [request("B03")]
            prior = None
            for turn in course(branch == "destructive"):
                code = turn[0]
                if code < "B03":
                    continue
                if code != prior:
                    rows.extend(r[1:] for r in facts if r[1] == code)
                prior = code
                if code == "B07":
                    break
                rows.append(turn)
            with closing(sqlite3.connect(path)) as db:
                for event in numbered(rows)[:-1]:
                    event[0] += len(common)
                    before, _ = e.resume(db, event)
                self.assertEqual(e.terms(before["ledger"], "landing")["trade"], "ordinary")
                self.assertNotIn("credit", before["ledger"]["stripped"])
            last = [len(common)+len(rows), *rows[-1]]
            with closing(sqlite3.connect(path)) as db:
                saved, status = e.resume(db, last)
                self.assertEqual(status, "recorded")
                self.assertEqual(saved["ledger"], pressure.replay(facts))
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(e.resume(db, last), (saved, "duplicate"))
                with self.assertRaises(ValueError):
                    e.resume(db, [last[0], *request("B07")])
                self.assertEqual(e.resume(db), (saved, "loaded"))
                s = saved["ledger"]
                shared = e.terms(s, "landing")
                self.assertEqual(set(shared), {"access", "trade", "ally"})
                n = last[0]+1
                after, _ = e.resume(db, [n, "B07", "turn", "r_shares", "bargain", "wages"])
                seen = after["game"]["seen"]
                self.assertIn("nine_less_five", seen["p1"])
                self.assertIn("seven_promised", seen["p2"])
                self.assertNotIn("seven_promised", seen["p1"])
                loan = [n+1, "B07", "turn", "r_price", "pass", "loan"]
                if branch == "destructive":
                    self.assertEqual(saved["game"]["morning"]["record"], "chalk")
                    self.assertIn("paid_shift", seen["p2"])
                    self.assertNotIn("paid_shift", seen["p1"])
                    self.assertEqual(shared, dict(trade="cash", access="escorted", ally="withdrawn"))
                    self.assertEqual(s["individual"]["p1"]["rewards"], [["k1","company"]])
                    self.assertFalse(s["individual"]["p2"]["rewards"])
                    self.assertEqual(s["dead"]["porter"]["replacement"], "secure-load")
                    with self.assertRaises(ValueError):
                        e.resume(db, loan)
                    e.resume(db, [n+1, "B07", "turn", "r_price", "repair", "gift"])
                else:
                    self.assertFalse(s["cases"] or s["dead"])
                    self.assertEqual(s["stripped"], {"credit":"B07"})
                    self.assertTrue(saved["game"]["morning"]["cart_secured"])
                    e.resume(db, loan)
