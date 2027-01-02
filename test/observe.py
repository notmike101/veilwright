"""Exercise a one-shot observer and actual bridge client in isolated synthetic Lua states."""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import tempfile

from mailbox import BASE, client, runtime

sys.path.insert(0, str(BASE / "gm-only/opening"))
import engagement
import goals
from pairing import Binding, Pair, journal
from test_journey import THROUGH

OBSERVE = (goals.HERE / "Observe.lua").read_text(encoding="ascii")
ITEM = goals.item_id("pressure_a02")
FLAG = "VW_Open_Pressure_A02"
SAVE = b"synthetic save"


def exchange(box, db, seat, case):
    lua, host = runtime(box)
    target, other = ("actor", "other") if seat == "p1" else ("other", "actor")
    clients = {who: client(box, who, host) for who in ("actor", "other")}
    seats = {key: Binding(ch.MyGuid, ch.UserID, owner) for key, ch, owner in (
        ("p1", host.characters.actor, 8), ("p2", host.characters.other, 9))}
    host.owner = 8 if seat == "p1" else 9
    pair = Pair(db, SAVE, "a"*32, seats)
    ticket = pair.arm(db, SAVE, seats)
    observer = lua.execute(OBSERVE, ticket, ITEM, FLAG)
    host.GameModeStarted("GameMaster", int(case == "editor"))
    frames = []
    host.Ext.Net.PostMessageToClient = lambda *frame: frames.append(frame)
    if case == "stale":
        host.flags[target + FLAG] = 1
    elif case == "locked":
        host.Osi.ItemIsLocked = lambda _: 1
    elif case == "inventory":
        host.Osi.ItemIsInInventory = lambda _: 1
    elif case == "uncontrolled":
        host.Osi.CharacterIsControlled = lambda _: 0
    observer.before(target, "wrong" if case == "wrong" else ITEM)
    # Only this fixture plays the role of the native story.
    if case != "unchanged":
        host.flags[(other if case == "wrong-flag" else target) + FLAG] = 1
    observer.after(other if case == "switch" else target, "wrong" if case == "swap" else ITEM)
    if case in ("editor", "stale", "unchanged", "wrong-flag", "wrong", "locked", "inventory",
                "uncontrolled", "switch", "swap"):
        assert not frames and observer.take() is None
        return

    destination, channel, header = frames.pop()
    assert destination == host.characters[target].MyGuid and channel == "VW_Offer"
    assert header.split()[-1] == ticket
    clients[other].VW_Offer(channel, header, -65536)
    host.VW_Ready("VW_Ready", header, host.characters[other].UserID)
    host.VW_Ready("VW_Ready", header + " ", host.characters[target].UserID)
    assert observer.take() is None
    if case == "expired":
        host.now = 1500
    clients[target].VW_Offer(channel, header, -65536)
    if case == "disconnect":
        host.UserDisconnected()
    elif case == "transfer":
        host.CharacterReservedUserIDChanged(target)
    elif case == "reload":
        host.SessionLoading()
    elif case == "changed":
        host.owner += 1
    elif case == "sender":
        host.characters[target].UserID += 1
    elif case == "lost":
        host.flags[target + FLAG] = 0
    elif case == "late":
        host.now = 1500
    host.Tick()
    result = observer.take()
    host.VW_Ready("VW_Ready", header, host.characters[target].UserID)
    assert observer.take() is None and not frames and all(not len(c.shown) for c in clients.values())
    if case != "good":
        assert result is None
        return
    assert result == (header, host.characters[target].UserID, host.owner, ITEM, FLAG)
    proof = pair.attest(*result)
    assert pair.commit(db, SAVE, seats, proof) == "recorded"
    assert pair.commit(db, SAVE, seats, proof) == "duplicate"
    state, _ = engagement.resume(db)
    assert state["requests"] == {"A02": [seat]} and not state["ledger"]["resolutions"]
    return seats


def reload_rearm(box, db, seat):
    """SessionLoading cancels a pending observation; rearming under the same seat and save rejects stale headers and proofs."""
    lua, host = runtime(box)
    target, other = ("actor", "other") if seat == "p1" else ("other", "actor")
    clients = {who: client(box, who, host) for who in ("actor", "other")}
    seats = {key: Binding(ch.MyGuid, ch.UserID, owner) for key, ch, owner in (
        ("p1", host.characters.actor, 8), ("p2", host.characters.other, 9))}
    host.owner = 8 if seat == "p1" else 9
    pair = Pair(db, SAVE, "a"*32, seats)
    ticket = pair.arm(db, SAVE, seats)
    observer = lua.execute(OBSERVE, ticket, ITEM, FLAG)
    host.GameModeStarted("GameMaster", 0)
    frames = []
    host.Ext.Net.PostMessageToClient = lambda *frame: frames.append(frame)
    observer.before(target, ITEM)
    # Only this fixture plays the role of the native story.
    host.flags[target + FLAG] = 1
    observer.after(target, ITEM)
    destination, channel, stale = frames.pop()
    assert destination == host.characters[target].MyGuid and channel == "VW_Offer"
    assert stale.split()[-1] == ticket
    host.SessionLoading()
    host.VW_Ready("VW_Ready", stale, host.characters[target].UserID)
    assert observer.take() is None
    # The local Pair needs explicit cancellation even after the Lua observer closed.
    stale_proof = pair.attest(stale, host.characters[target].UserID, host.owner, ITEM, FLAG)
    pair.cancel()
    fresh = Pair(db, SAVE, "a"*32, seats)
    assert (fresh.pin, fresh.number) == (pair.pin, pair.number)
    ticket = fresh.arm(db, SAVE, seats)
    assert len(journal(db)) == 4
    try:
        fresh.attest(stale, host.characters[target].UserID, host.owner, ITEM, FLAG)
    except ValueError:
        pass
    else:
        raise AssertionError("Canceled observation header accepted after rearm")
    try:
        fresh.commit(db, SAVE, seats, stale_proof)
    except ValueError:
        pass
    else:
        raise AssertionError("Proof from a canceled observation committed")
    assert len(journal(db)) == 4
    host.flags[target + FLAG] = 0
    observer = lua.execute(OBSERVE, ticket, ITEM, FLAG)
    host.GameModeStarted("GameMaster", 0)
    observer.before(target, ITEM)
    # Only this fixture plays the role of the native story.
    host.flags[target + FLAG] = 1
    observer.after(target, ITEM)
    destination, channel, header = frames.pop()
    assert destination == host.characters[target].MyGuid and channel == "VW_Offer"
    assert header.split()[-1] == ticket
    assert header != stale and header.split()[2] == str(int(stale.split()[2]) + 1)
    clients[other].VW_Offer(channel, header, -65536)
    host.VW_Ready("VW_Ready", header, host.characters[other].UserID)
    host.VW_Ready("VW_Ready", header + " ", host.characters[target].UserID)
    assert observer.take() is None
    clients[target].VW_Offer(channel, header, -65536)
    host.Tick()
    result = observer.take()
    host.VW_Ready("VW_Ready", header, host.characters[target].UserID)
    assert observer.take() is None and not frames and all(not len(c.shown) for c in clients.values())
    assert result == (header, host.characters[target].UserID, host.owner, ITEM, FLAG)
    proof = fresh.attest(*result)
    assert fresh.commit(db, SAVE, seats, proof) == "recorded"
    assert fresh.commit(db, SAVE, seats, proof) == "duplicate"
    rows = journal(db)
    assert len(rows) == 5 and rows[-1] == [5, "A02", "request", seat, ITEM]
    state, _ = engagement.resume(db)
    assert state["requests"] == {"A02": [seat]} and not state["ledger"]["resolutions"]

def main():
    if not __debug__:
        raise SystemExit("Enable Python assertions")
    with tempfile.TemporaryDirectory() as folder:
        for seat in ("p1", "p2"):
            for case in ("editor", "stale", "unchanged", "wrong-flag", "wrong", "locked", "inventory",
                         "uncontrolled", "switch", "swap", "disconnect", "transfer", "reload",
                         "changed", "sender", "lost", "expired", "late", "good"):
                with closing(sqlite3.connect(":memory:")) as db:
                    for i, turn in enumerate(THROUGH.splitlines()[:4], 1):
                        engagement.resume(db, [i, "A01", "turn", *turn.split()])
                    exchange(Path(folder), db, seat, case)
            with closing(sqlite3.connect(":memory:")) as db:
                for i, turn in enumerate(THROUGH.splitlines()[:4], 1):
                    engagement.resume(db, [i, "A01", "turn", *turn.split()])
                reload_rearm(Path(folder), db, seat)
    print("Simulated neutral requests passed for both seats. No game or UI delivery tested.")


if __name__ == "__main__":
    main()
