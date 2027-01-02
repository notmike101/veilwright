"""Referee-side continuity checks, independent of player delivery."""
import json
import re
import unittest
from pathlib import Path

import pressure as p
import visits


def route(first, second, win, ending="unchanged"):
    return [[i, scene, "resolve", first, second, win, ending if scene == "C04" else "unchanged"]
            for i, scene in enumerate(p.WINDOWS, 1)]


def events(*rows):
    return [[i, *row.split()] for i, row in enumerate(rows, 1)]


class Pressure(unittest.TestCase):
    def test_anchors_and_pacing(self):
        scenes = {s["scene"]: s for s in visits.build()[0]["scenes"]}
        self.assertEqual(set(scenes), p.SCENES.keys())
        pages = Path(p.__file__).resolve().parents[1] / "design"
        script = (pages / "clasp.md").read_text(encoding="utf8")
        self.assertEqual(re.findall(r"^### ([ABC]\d\d) ", script, re.M), list(p.WINDOWS))
        for day in "ABC":
            core = {k: r for k, r in p.SCENES.items() if k.startswith(day) and r["quest"]}
            minutes = 0
            for k, r in core.items():
                duration = sum(r["minutes"].values())
                if k not in p.WINDOWS:
                    self.assertNotIn("combat", r["minutes"])
                    continue
                slot, front, anchor, available = p.WINDOWS[k]
                self.assertIn(anchor, scenes[k]["controls"])
                self.assertIn(front, {"trail", "credit", "clamp"})
                self.assertIs(type(available), bool)
                self.assertLessEqual(slot + 10, duration)
                minutes += slot
            self.assertEqual(minutes, 160)
            self.assertEqual(sum(sum(s["minutes"].values()) for s in core.values()), 480)

    def test_opposed_and_peaceful_payoffs_both_orders(self):
        for method, fate in (("treat", "stood_down"), ("fight", "captured")):
            for pair in ((method, "away"), ("refuse", method), (method, method)):
                rows = route(*pair, method, fate)
                state = p.replay(json.loads(json.dumps(rows)))
                self.assertEqual(state["vey"], fate)
                self.assertEqual(state["stripped"], dict(trail="A02", credit="A05", clamp="B05"))
                self.assertEqual(p.replay(rows[:10])["stripped"], state["stripped"])
                self.assertFalse(state["cases"])
                self.assertEqual(len(state["resolutions"]), 15)
                with self.assertRaises(ValueError):
                    p.replay(rows + [rows[-1]])

    def test_dealing_with_the_person_does_not_remove_an_unrelated_front(self):
        early = p.replay(events("A02 resolve fight away local captured"))
        self.assertEqual(early["vey"], "captured")
        self.assertFalse(early["stripped"])
        rows = route("treat", "refuse", "local", "stood_down")
        rows[0][-2] = rows[1][-2] = "treat"
        s = p.replay(rows)
        self.assertEqual(s["vey"], "stood_down")
        self.assertEqual(set(s["stripped"]), {"trail", "credit"})
        rows[12][3] = "fight"
        with self.assertRaises(ValueError):
            p.replay(rows)

    def test_refusal_and_loss_do_not_award_victories(self):
        for pair, result in [(("refuse", "away"), "pass"), (("treat", "fight"), "lost")]:
            rows = route(*pair, result)
            self.assertEqual(p.replay(rows)["stripped"], {})
            rows[12][-1] = "stood_down"
            with self.assertRaises(ValueError):
                p.replay(rows)
        with self.assertRaises(ValueError):
            p.replay(route("treat", "refuse", "fight"))

    def test_report_travel_and_personal_liability(self):
        for culprit, partner in (p.SEATS, p.SEATS[::-1]):
            for reaction in ("accomplice", "protect", "absent", "dissent"):
                rows = events(f"A02 harm first {culprit} {reaction} sol lutt",
                              "A02 death sol first dresser", "A11 report first company lutt",
                              "B07 report first landing company", "B07 confirm first landing tally",
                              "B11 reward first landing", f"C10 exile first {culprit} a b c",
                              "C10 repair first company")
                self.assertEqual(p.replay(rows[:2])["party"]["company"]["trade"], "ordinary")
                self.assertEqual(p.replay(rows[:3])["party"]["company"]["trade"], "cash")
                s = p.replay(json.loads(json.dumps(rows)))
                self.assertEqual(s["dead"]["sol"]["replacement"], "dresser")
                self.assertEqual(s["party"]["company"]["access"], "ordinary")
                self.assertEqual(s["party"]["landing"]["ally"], "withdrawn")
                self.assertEqual(s["party"]["landing"]["access"], "escorted")
                self.assertEqual(s["party"]["workers"]["trade"], "ordinary")
                self.assertEqual(s["individual"][culprit]["exile"], ["first"])
                self.assertTrue(s["individual"][culprit]["rewards"])
                self.assertEqual(bool(s["individual"][partner]["rewards"]), reaction == "accomplice")

    def test_confirmation_excludes_only_responsible_seats(self):
        for culprit, partner in (p.SEATS, p.SEATS[::-1]):
            for reaction in ("accomplice", "protect", "absent", "dissent"):
                for source in (culprit, partner, "tally"):
                    with self.subTest(culprit=culprit, reaction=reaction, source=source):
                        rows = events(f"A02 harm first {culprit} {reaction} sol lutt",
                                      "A11 report first company lutt",
                                      f"A11 confirm first company {source}")
                        if source == culprit or (source == partner and reaction == "accomplice"):
                            with self.assertRaises(ValueError):
                                p.replay(rows)
                        else:
                            case = p.replay(rows)["cases"]["first"]
                            self.assertEqual(case["confirmed"], {"company": source})

    def test_multiple_claims_and_no_magic_knowledge(self):
        rows = events("A02 harm one p1 dissent sol lutt", "A05 death lutt - ledger",
                      "A08 evidence one seal", "A11 report one workers evidence",
                      "B05 harm two p2 protect iri -", "B07 evidence two record",
                      "B07 report two workers evidence", "C01 repair one workers")
        self.assertEqual(p.replay(rows)["party"]["workers"]["cases"], ["two"])
        for prefix, tail in [(2, "A05 report one company lutt"), (2, "A05 report one landing company"),
                             (2, "A05 reward one workers"), (5, "B05 report two landing -"),
                             (5, "B05 death lutt - another"), (7, "B07 death iri one cable"),
                             (7, "B07 exile one p1 a b c"), (8, "C01 repair one workers")]:
            with self.assertRaises(ValueError):
                p.replay(rows[:prefix] + [[prefix + 1, *tail.split()]])

    def test_destructive_course_retains_costs_after_day_changes(self):
        rows = []
        for scene in p.WINDOWS:
            if scene == "A02":
                rows.extend(["A02 harm first p1 absent vey lutt", "A02 death vey first free-hand",
                             "A02 report first company lutt"])
            if scene == "B07":
                rows.extend(["B07 report first landing company", "B07 confirm first landing cap",
                             "B07 reward first landing", "B07 harm second p2 accomplice kett clerk",
                             "B07 death kett second fund-shift", "B07 report second workers clerk"])
            if scene == "C03":
                rows.extend(["C03 repair first company", "C03 confirm second workers roster",
                             "C03 reward second workers", "C03 exile first p1 reed ash fir"])
            rows.append(scene + (" resolve away fight local unchanged" if scene >= "C03" else " resolve fight away local unchanged"))
        s = p.replay(events(*rows))
        self.assertEqual(s, json.loads(json.dumps(s)))
        self.assertEqual(s["vey"], "dead")
        self.assertEqual(len(s["resolutions"]), 15)
        self.assertEqual(len(s["individual"]["p1"]["rewards"]), 2)
        self.assertEqual(s["individual"]["p2"]["rewards"], [["second", "workers"]])
        self.assertEqual(s["individual"]["p2"]["exile"], [])
        self.assertEqual(s["party"]["landing"]["access"], "escorted")
        self.assertEqual(s["party"]["company"]["trade"], "ordinary")
        self.assertEqual(s["dead"]["kett"]["replacement"], "fund-shift")

    def test_dawn_detour_and_one_resolution_per_visit(self):
        rows = events("B09 resolve away treat sent unchanged", "B03 resolve fight away lost unchanged",
                      "B05 deliver B09")
        self.assertEqual(p.replay(rows)["stripped"], {"trail": "B05"})
        with self.assertRaises(ValueError):
            p.replay(rows + [[4, *rows[0][1:]]])

    def test_delivery_and_partial_success(self):
        rows = events("A02 resolve treat away sent unchanged", "A05 resolve fight refuse local unchanged",
                      "A06 deliver A02")
        self.assertEqual(p.replay(rows[:2])["stripped"], {})
        self.assertEqual(p.replay(rows)["stripped"], {"trail": "A06"})
        for origin in ("A02", "A05", "B03"):
            with self.assertRaises(ValueError):
                p.replay(rows + [[4, "A06", "deliver", origin]])

    def test_false_evidence_and_impossible_history(self):
        harm = "A02 harm first p1 dissent sol -"
        proof = [harm, "A02 evidence first tally", "A05 report first landing evidence"]
        for rows in ([harm.replace("first", "-")], [harm, "A02 death sol first -"],
                     ["B11 death iri - hand", "A02 resolve fight away fight unchanged"],
                     ["A02 resolve fight away fight captured", "A11 harm first p1 protect iri vey"],
                     [*proof, "A05 reward first landing"], [*proof, "A05 confirm first landing tally"],
                     [*proof, "A05 confirm first workers seal"],
                     [*proof, "A05 confirm first landing seal", "A06 death sol - dresser",
                      "A08 exile first p1 a b c"]):
            with self.assertRaises(ValueError):
                p.replay(events(*rows))

    def test_one_story_repeated_is_not_corroboration(self):
        rows = events("A02 harm one p1 protect sol lutt", "A02 report one company lutt",
                      "A05 report one landing company", "A06 confirm one company tally")
        for tail in ("A06 reward one landing", "A06 confirm one landing lutt",
                     "A06 confirm one landing company", "A06 exile one p2 ash fir oak"):
            with self.assertRaises(ValueError):
                p.replay(rows + [[5, *tail.split()]])

    def test_no_resurrection_or_remote_capture(self):
        rows = events("A02 death vey - release", "A02 resolve fight treat fight unchanged",
                      "A05 resolve treat away treat captured")
        self.assertEqual(p.replay(rows[:2])["vey"], "dead")
        for invalid in [rows, events("A05 death vey - release"),
                        events("A02 death p1 - escort", "A02 resolve fight away fight unchanged"),
                        events("A02 resolve treat away treat stood_down"),
                        events("A02 death sol - dresser", "A02 harm case p2 protect sol iri")]:
            with self.assertRaises(ValueError):
                p.replay(invalid)
        gone = route("treat", "away", "treat", "stood_down")
        gone[0][-1] = "captured"
        with self.assertRaises(ValueError):
            p.replay(gone)
