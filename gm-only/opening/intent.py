"""Private GM proposal protocol. Only the trusted host can supply a checkpoint or confirm."""
import secrets
import time

from pairing import checkpoint, encode, journal, options_for, roster
from pressure import SEATS, require


class IntentRound:
    """One serial host round. Only isolated request bytes go to a future local selector."""

    def __init__(self, db, save, branch, seats, expected, beat):
        rows = journal(db)
        self._bindings = roster(seats)
        self._pin = checkpoint(rows, save, branch, self._bindings)
        require(self._pin == expected)
        view = options_for(rows)
        require(type(beat) is str and beat in view["turns"])
        self._prefix = (len(rows)+1, view["scene"], "turn", beat)
        self._pairs = view["turns"][beat]
        self._answers = None
        self._proposal = None

    def requests(self, intentions):
        require(self._answers is None and type(intentions) is dict and intentions.keys() == set(SEATS))
        requests, answers = {}, {}
        for i, seat in enumerate(SEATS):
            text = intentions[seat]
            require(type(text) is str and 0 < len(text) <= 256 and text.isprintable() and text.strip())
            ticket = secrets.token_hex(16)
            choices = sorted({pair[i] for pair in self._pairs})
            requests[seat] = encode(dict(ticket=ticket, intent=text, choices=choices))
            answers[seat] = {encode([ticket, action]): action for action in choices}
        self._answers = answers
        self._deadline = time.monotonic() + 1.5
        return requests

    def suggest(self, replies):
        """Match exact canonical bytes without parsing arbitrary generated JSON."""
        answers = self._answers
        self._answers = {}
        if (not answers or time.monotonic() >= self._deadline or type(replies) is not dict
                or replies.keys() != set(SEATS)):
            return None
        pair = []
        for seat in SEATS:
            raw = replies[seat]
            if type(raw) is not bytes or len(raw) > 128 or raw not in answers[seat]:
                return None
            pair.append(answers[seat][raw])
        if pair not in self._pairs:
            return None
        self._proposal = tuple(pair)
        return self._proposal

    def confirmed_turn(self, db, save, branch, seats, observed):
        """Host-only, independent observations in seat order. Never writes the journal."""
        pair = self._proposal
        self._proposal = None
        require(pair and type(observed) is dict and observed.keys() == set(SEATS))
        require(all(type(observed[s]) is str and observed[s] == a for s, a in zip(SEATS, pair)))
        bindings = roster(seats)
        require(bindings == self._bindings and checkpoint(journal(db), save, branch, bindings) == self._pin)
        return [*self._prefix, *pair]
