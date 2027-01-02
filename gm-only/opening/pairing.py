"""Synthetic host pairing only. Never accept mailbox files or client-supplied facts."""
from itertools import product
from dataclasses import dataclass
from hashlib import sha256
import hmac
import json
import re
import secrets
import time
from uuid import UUID

import engagement
import goals
import journey
from pressure import SEATS, require

# Pin the exact expanded split-level raw goal, independently of the diagnostic add-on.
GOAL = "5b8a15287b61849967ff5901a5d0612f4179b881f645fa88e9e9de8df0df936a"


@dataclass(frozen=True, repr=False)
class Binding:
    guid: str
    user: int
    owner: int


def roster(seats):
    require(type(seats) is dict and seats.keys() == set(SEATS))
    pair = tuple(seats[s] for s in SEATS)
    for seat in pair:
        require(type(seat) is Binding and type(seat.guid) is str and str(UUID(seat.guid)) == seat.guid)
        require(UUID(seat.guid).int and all(type(x) is int and x >= 0 for x in (seat.user, seat.owner)))
    require(all(len({getattr(s, k) for s in pair}) == 2 for k in ("guid", "user", "owner")))
    return pair


def encode(data):
    return json.dumps(data, separators=(",", ":"), allow_nan=False).encode("ascii")


def journal(db):
    tables = db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    require(tables == [("engagement",)])
    edition = engagement.version()
    rows = []
    for seq, raw, stamp in db.execute("SELECT seq,entry,edition FROM engagement ORDER BY seq"):
        require(seq == len(rows)+1 and stamp == edition)
        rows.append(json.loads(raw))
    require(rows)
    return rows


def checkpoint(rows, save, branch, bindings):
    """Private pin. New connections may change transport IDs, never character order."""
    require(type(save) is bytes and save and type(branch) is str and re.fullmatch("[0-9a-f]{32}", branch))
    return sha256(encode(["mock-v1", GOAL, engagement.version(), branch, sha256(save).hexdigest(),
                          [s.guid for s in bindings], rows])).hexdigest()


@dataclass(frozen=True, repr=False)
class Observed:
    """Trusted host fixture only. Never deserialize speech or client data into this type."""
    actor: Binding
    pin: str
    beat: str
    action: str


def record_pair(db, save, branch, seats, seq, observations):
    """Commit one jointly observed turn. Text, absent seats and model guesses cannot vote."""
    require(type(observations) is dict and observations.keys() <= set(SEATS))
    if any(type(observations.get(s)) is not Observed for s in SEATS):
        return "clarify"
    require(type(seq) is int and seq > 0 and not db.in_transaction)
    left, right = (observations[s] for s in SEATS)
    require(all(type(value) is str for value in (left.pin, right.pin, left.beat, right.beat)))
    require(left.beat == right.beat)
    with db:
        db.execute("BEGIN IMMEDIATE")
        bindings = roster(seats)
        require(roster({s: observations[s].actor for s in SEATS}) == bindings)
        rows = journal(db)
        require(seq <= len(rows)+1)
        prior = rows[:seq-1]
        require(left.pin == right.pin == checkpoint(prior, save, branch, bindings))
        view = options_for(prior)
        moves = [left.action, right.action]
        require(all(type(a) is str for a in moves) and moves in view["turns"].get(left.beat, ()))
        event = [seq, view["scene"], "turn", left.beat, *moves]
        if seq <= len(rows):
            require(rows[seq-1] == event)
            engagement.replay(rows)
            return "duplicate"
        db.execute("INSERT INTO engagement VALUES (?,?,?)", (seq, json.dumps(event), engagement.version()))
        return "recorded"


class Pair:
    """One mock request against one frozen checkpoint. Rejoin requires its trusted pin."""

    def __init__(self, db, save, branch, seats, *, expected=None):
        self.bindings = roster(seats)
        rows = journal(db)
        self.pin = checkpoint(rows, save, branch, self.bindings)
        if expected is not None:
            require(self.pin == expected)
        self.branch = branch
        self.number = len(rows)+1
        state = engagement.replay(rows)
        self.code = journey.inspect(state["game"]).get("scene")
        require(self.code in engagement.WINDOWS and self.code not in state["ledger"]["resolutions"])
        self.control = goals.item_id(engagement.marker(self.code))
        self.key = secrets.token_bytes(32)
        self.ticket = self.accepted = self.pending = None
        self.deadline = 0

    def cancel(self):
        self.ticket = self.pending = None
        self.deadline = 0

    def arm(self, db, save, seats):
        require(self.ticket is None and self.accepted is None)
        require(roster(seats) == self.bindings and checkpoint(journal(db), save, self.branch, self.bindings) == self.pin)
        self.ticket = secrets.token_hex(16)
        self.deadline = time.monotonic() + 1.5
        return self.ticket

    def attest(self, header, sender, owner, item, flag):
        """Trusted host simulation only, after Observe.take. Never expose this as a listener."""
        require(self.ticket and self.pending is None and time.monotonic() < self.deadline)
        require(type(header) is str and len(header) <= 96)
        match = re.fullmatch(r"([0-9a-f-]{36}) (0|[1-9][0-9]*) ([1-9][0-9]{0,8}) ([a-f0-9]{32})", header)
        require(match and match[4] == self.ticket and type(sender) is int and type(owner) is int)
        require(sender == int(match[2]) and Binding(match[1], sender, owner) in self.bindings)
        require(item == self.control and flag == goals.PREFIX+"Pressure_"+self.code)
        payload = encode([self.pin, header, sender, owner, item, flag])
        self.pending = payload, hmac.digest(self.key, payload, "sha256")
        return self.pending

    def commit(self, db, save, seats, evidence):
        """Consume a locally attested transition atomically. No acknowledgement identifies the seat."""
        require(type(evidence) is tuple and len(evidence) == 2 and not db.in_transaction)
        payload, mac = evidence
        require(type(payload) is bytes and len(payload) <= 512 and type(mac) is bytes)
        require(hmac.compare_digest(hmac.digest(self.key, payload, "sha256"), mac))
        if roster(seats) != self.bindings:
            self.cancel()
            raise ValueError("Changed ownership")
        pin, header, sender, owner, item, flag = json.loads(payload)
        identity = Binding(header.split()[0], sender, owner)
        seat = SEATS[self.bindings.index(identity)]
        event = [self.number, self.code, "request", seat, self.control]
        with db:
            db.execute("BEGIN IMMEDIATE")
            rows = journal(db)
            require(checkpoint(rows[:self.number-1], save, self.branch, self.bindings) == self.pin == pin)
            if self.accepted is not None:
                require(self.accepted == mac and len(rows) >= self.number and rows[self.number-1] == event)
                return "duplicate"
            require(len(rows) == self.number-1 and self.pending == evidence)
            engagement.replay(rows+[event])
            require(time.monotonic() < self.deadline)
            db.execute("INSERT INTO engagement VALUES (?,?,?)",
                       (self.number, json.dumps(event), engagement.version()))
        self.accepted = mac
        self.cancel()
        return "recorded"


def turn_options(db):
    """Private GM preview. Replay each candidate against the same immutable journal prefix."""
    return options_for(journal(db))


def options_for(rows):
    game = engagement.replay(rows)["game"]
    view = journey.inspect(game)
    turns = {}
    result = dict(scene=view.get("scene"), seq=len(rows), turns=turns)
    if not game["beat"]:
        return result
    menus = {code: offer["actions"] for code, offer in view["invitations"].items()}
    if not game.get("detour"):
        menus[game["beat"]] = view["actions"]
    for beat, menu in menus.items():
        for left, right in product(*(menu[seat] for seat in SEATS)):
            event = [len(rows)+1, view["scene"], "turn", beat, left, right]
            try:
                engagement.replay(rows + [event])
            except ValueError:
                continue
            turns.setdefault(beat, []).append([left, right])
    return result


if __name__ == "__main__":
    import argparse
    from contextlib import closing
    import sqlite3

    parser = argparse.ArgumentParser(description="Preview valid paired turns for the referee only.")
    parser.add_argument("--trial", required=True)
    args = parser.parse_args()
    try:
        uri = journey.path_for(args.trial).as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            print(json.dumps(turn_options(db)))
    except (ValueError, sqlite3.Error, OSError):
        parser.error("Check the existing paired journal and edition.")
