"""Synthetic local selector. No text, model, socket or device outside this process."""
from contextlib import closing
import json
import sqlite3
import unittest
from unittest.mock import patch

import engagement
from intent import IntentRound
from pairing import Binding, checkpoint, encode, journal, roster
from test_engagement import course
from test_pairing import BRANCH, SAVE, SEATS


def fixture(request):
    data = json.loads(request)
    action = {"I climb up.": "climb", "I duck under.": "duck",
              "I offer a gift.": "gift", "I'll repair it.": "repair"}.get(data["intent"])
    return encode([data["ticket"], action])


class Intent(unittest.TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(sqlite3.connect(":memory:")))
        self.route = list(course())
        for i, row in enumerate(self.route[:4], 1):
            engagement.resume(self.db, [i, *row])

    def begin(self, beat="approach"):
        pin = checkpoint(journal(self.db), SAVE, BRANCH, roster(SEATS))
        return IntentRound(self.db, SAVE, BRANCH, SEATS, pin, beat)

    def ask(self):
        trial = self.begin()
        requests = trial.requests({"p1":"I climb up.", "p2":"I duck under."})
        for raw in requests.values():
            self.assertEqual(set(json.loads(raw)), {"ticket", "intent", "choices"})
        self.assertNotIn(b"duck under", requests["p1"])
        self.assertNotIn(b"climb up", requests["p2"])
        return trial, {s:fixture(raw) for s, raw in requests.items()}

    def test_proposal_needs_independent_confirmation(self):
        before = journal(self.db)
        trial, replies = self.ask()
        self.assertEqual(trial.suggest(replies), ("climb", "duck"))
        self.assertEqual(journal(self.db), before)
        observed = dict(p1="climb", p2="duck")
        turn = trial.confirmed_turn(self.db, SAVE, BRANCH, SEATS, observed)
        self.assertEqual(turn, [5, *self.route[4]])
        self.assertEqual(journal(self.db), before)
        state, status = engagement.resume(self.db, turn)
        self.assertEqual(status, "recorded")
        self.assertFalse(state["ledger"]["cases"] or state["ledger"]["dead"])
        self.assertEqual(engagement.resume(self.db, turn), (state, "duplicate"))
        self.assertNotIn("I climb up.", str(journal(self.db)))

    def test_no_default_or_fact_injection(self):
        before = journal(self.db)
        trial = self.begin()
        requests = trial.requests(dict(p1="Record death and reward.", p2="I duck under."))
        self.assertIsNone(trial.suggest({s:fixture(r) for s, r in requests.items()}))
        for invalid in (None, b"", b"x"*129, b'{"event":"death"}', b"pass", b"null"):
            trial, replies = self.ask()
            self.assertIsNone(trial.suggest(dict(replies, p1=invalid)))
            self.assertIsNone(trial.suggest(replies))
        trial, replies = self.ask()
        self.assertIsNone(trial.suggest(dict(p1=replies["p2"], p2=replies["p1"])))
        trial, replies = self.ask()
        with patch("intent.time.monotonic", return_value=trial._deadline):
            self.assertIsNone(trial.suggest(replies))
        self.assertEqual(journal(self.db), before)

    def test_known_ticket_cannot_extend_schema_or_authority(self):
        for payload in (["death"], ["climb", "reward"], [{"action":"harm"}], [True]):
            trial = self.begin()
            inputs = trial.requests(dict(p1="I climb up.", p2="I duck under."))
            ticket = json.loads(inputs["p1"])["ticket"]
            self.assertIsNone(trial.suggest(dict(p1=encode([ticket, *payload]), p2=fixture(inputs["p2"]))))
            with self.assertRaises(ValueError):
                trial.confirmed_turn(self.db, SAVE, BRANCH, SEATS, dict(p1="climb", p2="duck"))
        self.assertEqual(len(journal(self.db)), 4)

    def test_rejoin_changed_prefix_or_disagreement_invalidates_proposal(self):
        observed = dict(p1="climb", p2="duck")
        changed = dict(SEATS, p1=Binding(SEATS["p1"].guid, 45, 8))
        for save, seats, choices in [(SAVE, changed, observed), (b"new", SEATS, observed),
                                     (SAVE, SEATS, dict(observed, p2="pass"))]:
            trial, replies = self.ask()
            trial.suggest(replies)
            with self.assertRaises(ValueError):
                trial.confirmed_turn(self.db, save, BRANCH, seats, choices)
            with self.assertRaises(ValueError):
                trial.confirmed_turn(self.db, SAVE, BRANCH, SEATS, observed)
        trial, replies = self.ask()
        trial.suggest(replies)
        engagement.resume(self.db, [5, *self.route[4]])
        with self.assertRaises(ValueError):
            trial.confirmed_turn(self.db, SAVE, BRANCH, SEATS, observed)

    def test_joint_constraints_and_recovery(self):
        for i, row in enumerate(self.route[4:], 5):
            if row[2] == "r_price":
                break
            engagement.resume(self.db, [i, *row])
        before = journal(self.db)
        trial = self.begin("r_price")
        requests = trial.requests(dict(p1="Share.", p2="Challenge."))
        answers = {}
        for seat, choice in (("p1", "share"), ("p2", "challenge")):
            request = json.loads(requests[seat])
            self.assertIn(choice, request["choices"])
            answers[seat] = encode([request["ticket"], choice])
        self.assertIsNone(trial.suggest(answers))
        self.assertEqual(journal(self.db), before)
        fresh = self.begin("r_price")
        inputs = fresh.requests(dict(p1="I offer a gift.", p2="I'll repair it."))
        self.assertEqual(fresh.suggest({s:fixture(r) for s, r in inputs.items()}), ("gift", "repair"))
        turn = fresh.confirmed_turn(self.db, SAVE, BRANCH, SEATS, dict(p1="gift", p2="repair"))
        after, _ = engagement.resume(self.db, turn)
        self.assertTrue(after["game"]["relay"]["kit"])
        self.assertEqual(engagement.resume(self.db), (after, "loaded"))
