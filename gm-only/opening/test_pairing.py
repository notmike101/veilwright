"""No editor, network, player data or game files. Mock game observations only."""
from contextlib import closing
import json
import sqlite3
import unittest
from unittest.mock import patch

import engagement
from pairing import Binding, Pair, journal, roster, GOAL
from test_engagement import course
from opposition import sources, GOAL as FILE
from hashlib import sha256


SAVE = b"synthetic save"
BRANCH = "1"*32
SEATS = {"p1": Binding("12345678-0000-0000-0000-000000000001", 65537, 8),
         "p2": Binding("12345678-0000-0000-0000-000000000002", 131073, 9)}


def proof(pair, ticket, seats=SEATS, seat="p1"):
    owner = seats[seat]
    return pair.attest(f"{owner.guid} {owner.user} 2 {ticket}", owner.user, owner.owner,
                       pair.control, "VW_Open_Pressure_" + pair.code)


class Pairing(unittest.TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(sqlite3.connect(":memory:")))
        for i, row in enumerate(list(course())[:4], 1):
            engagement.resume(self.db, [i, *row])
        self.pair = Pair(self.db, SAVE, BRANCH, SEATS)
        self.ticket = self.pair.arm(self.db, SAVE, SEATS)

    def test_pinned_marker_and_no_private_journal_data(self):
        evidence = proof(self.pair, self.ticket)
        with self.assertRaises(ValueError):
            proof(self.pair, self.ticket, seat="p2")
        self.assertEqual(self.pair.commit(self.db, SAVE, SEATS, evidence), "recorded")
        self.assertEqual(self.pair.commit(self.db, SAVE, SEATS, evidence), "duplicate")
        self.assertEqual(journal(self.db)[-1], [5, "A02", "request", "p1", self.pair.control])
        state, _ = engagement.resume(self.db)
        self.assertEqual(state["requests"], {"A02":["p1"]})
        self.assertFalse(state["ledger"]["cases"] or state["ledger"]["resolutions"])
        twin = Pair(self.db, SAVE, BRANCH, SEATS)
        fresh = twin.arm(self.db, SAVE, SEATS)
        with self.assertRaises(ValueError):
            twin.commit(self.db, SAVE, SEATS, proof(twin, fresh))
        self.assertEqual(len(journal(self.db)), 5)
        self.assertEqual(sha256(sources()[FILE]).hexdigest(), GOAL)

    def test_changed_ledger_no_commit_even_at_same_length(self):
        evidence = proof(self.pair, self.ticket)
        self.db.execute("UPDATE engagement SET entry=? WHERE seq=4", (json.dumps([4, "A01","turn","find","pass","remove"]),))
        self.db.commit()
        with self.assertRaises(ValueError):
            self.pair.commit(self.db, SAVE, SEATS, evidence)
        self.assertEqual(len(journal(self.db)), 4)

    def test_wrong_fork_binding_and_rejoin(self):
        swapped = dict(p1=SEATS["p2"], p2=SEATS["p1"])
        pin = self.pair.pin
        for save, branch, seats in [(b"", BRANCH, SEATS), (b"changed", BRANCH, SEATS),
                                    (SAVE, "2"*32, SEATS), (SAVE, BRANCH, swapped)]:
            with self.assertRaises(ValueError):
                Pair(self.db, save, branch, seats, expected=pin)
        fresh = dict(SEATS, p2=Binding(SEATS["p2"].guid, 222222, 12))
        old = proof(self.pair, self.ticket, seat="p2")
        with self.assertRaises(ValueError):
            self.pair.commit(self.db, SAVE, fresh, old)
        again = Pair(self.db, SAVE, BRANCH, fresh, expected=pin)
        ticket = again.arm(self.db, SAVE, fresh)
        with self.assertRaises(ValueError):
            again.commit(self.db, SAVE, fresh, old)
        self.assertEqual(again.commit(self.db, SAVE, fresh, proof(again, ticket, fresh, "p2")), "recorded")
        self.assertEqual(journal(self.db)[-1][3], "p2")

    def test_missing_conflicting_or_stale_observations(self):
        pair = self.pair
        payload, mac = proof(pair, self.ticket)
        for evidence in (None, b"VW1 lab " + self.ticket.encode() + b" 1 owner VW-E002 0 A",
                         (payload.replace(b"A02", b"B03"), mac), (payload, bytes(32))):
            with self.assertRaises(ValueError):
                pair.commit(self.db, SAVE, SEATS, evidence)
        with patch("pairing.time.monotonic", return_value=pair.deadline):
            with self.assertRaises(ValueError):
                pair.commit(self.db, SAVE, SEATS, (payload,mac))
        pair.cancel()
        pair.arm(self.db, SAVE, SEATS)
        with self.assertRaises(ValueError):
            pair.commit(self.db, SAVE, SEATS, (payload,mac))
        self.assertEqual(len(journal(self.db)), 4)

    def test_ambiguous_or_incomplete_seat(self):
        a, b = SEATS.values()
        for other in (a, Binding(b.guid,a.user,b.owner), Binding(b.guid,b.user,a.owner),
                      Binding(b.guid,False,3), Binding("00000000-0000-0000-0000-000000000000",4,3)):
            with self.assertRaises(ValueError):
                roster(dict(p1=a,p2=other))
        with closing(sqlite3.connect(":memory:")) as empty:
            with self.assertRaises(ValueError):
                Pair(empty, SAVE, BRANCH, SEATS)
            self.assertFalse(empty.execute("SELECT name FROM sqlite_master").fetchall())

    def test_mismatched_sender_item_flag_and_sequence(self):
        pair = self.pair
        a, b = SEATS.values()
        header = f"{a.guid} {a.user} 8 {self.ticket}"
        flag = "VW_Open_Pressure_A02"
        for args in [(header, b.user,a.owner,pair.control,flag), (header,a.user,b.owner,pair.control,flag),
                     (header,a.user,a.owner,"drum",flag), (header,a.user,a.owner,pair.control,"VW_E002"),
                     (header.replace(" 8 "," 0 "),a.user,a.owner,pair.control,flag)]:
            with self.assertRaises(ValueError):
                pair.attest(*args)
        with self.assertRaises(ValueError):
            pair.arm(self.db, SAVE, SEATS)
        evidence = proof(pair,self.ticket)
        engagement.resume(self.db, [5,*list(course())[4]])
        with self.assertRaises(ValueError):
            pair.commit(self.db, SAVE, SEATS, evidence)
