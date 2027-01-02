"""Build a private source ZIP and rehearse its observer against simulated game calls."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import sqlite3
import tempfile
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import observe
import mailbox
import opposition
import pairing
from opposition import handoff
from pressure import require


def package(root, pin, path):
    handoff.inspect(root.name, pin)
    files = opposition.sources()
    opposition.verify(files, sha256(files["manifest.json"]).hexdigest())
    require(sha256(files[opposition.GOAL]).hexdigest() == pairing.GOAL)
    windows = json.loads(files["manifest.json"])["windows"]
    controls = []
    for scene in handoff.load(root / "bind/project.json")["levels"]:
        row = handoff.load(root / "bind" / (scene + ".json"))
        controls.extend((item["id"], item["key"]) for item in row["items"])
        if scene in windows:
            w = windows[scene]
            require(w["level"] == row["level"] and w["anchor"] in {i["id"] for i in row["items"]})
            require(w["pendingPhysics"] == {role: row["resources"][part]["physics"]
                                            for role, part in (("walk", "floor"), ("blocking", "barrier"))})
            controls.append((w["control"]["id"], w["control"]["key"]))
    keys = re.findall(r'^DB_VW_Open_Key\("([\w-]+)", "(\w+)"\);$', files[opposition.GOAL].decode(), re.M)
    require(len(controls) == 384 and sorted(keys) == sorted(controls))
    for name in ("BootstrapClient.lua", "Delivery.lua"):
        files["observer/" + name] = (mailbox.BASE / "story" / name).read_bytes()
    files["observer/Observe.lua"] = (observe.goals.HERE / "Observe.lua").read_bytes()
    # The expanded goal replaces the older raw goal. Neither bootstrap nor actors auto-install.
    receipt = (root / "inventory.json").read_bytes()
    require(sha256(receipt).hexdigest() == pin)
    assets = json.loads(receipt)
    for key in assets:
        name = PurePosixPath(key)
        require(name.as_posix() == key and name.parts[0] in ("assets", "source", "bind")
                and ".." not in name.parts and not any(c in key for c in ":\\"))
    del assets["bind/VWReach23.txt"]
    require(not assets.keys() & files.keys())
    expected = {**assets, **{k: sha256(v).hexdigest() for k, v in files.items()}}
    with ZipFile(path, "x") as archive:
        for key in sorted(expected):
            data = files[key] if key in files else (root / key).read_bytes()
            require(sha256(data).hexdigest() == expected[key])
            archive.writestr(ZipInfo(key), data, compress_type=ZIP_DEFLATED)
    return expected


def readback(archive, expected):
    require(archive.namelist() == sorted(expected))
    for key, digest in expected.items():
        require(sha256(archive.read(key)).hexdigest() == digest)


def rehearse(archive, folder, seat):
    window = json.loads(archive.read("manifest.json"))["windows"]["A02"]
    item = window["control"]["id"]
    flag = window["flag"]
    assert item == observe.ITEM and flag == observe.FLAG
    path = folder / "journal.db"
    branch = "a"*32
    def lua(name):
        return archive.read("observer/" + name + ".lua").decode()
    with closing(sqlite3.connect(path)) as db:
        for i, turn in enumerate(observe.THROUGH.splitlines()[:4], 1):
            observe.engagement.resume(db, [i, "A01", "turn", *turn.split()])
        with patch.multiple(mailbox, CLIENT=lua("BootstrapClient"), DELIVERY=lua("Delivery")), \
                patch.multiple(observe, OBSERVE=lua("Observe"), ITEM=item, FLAG=flag):
            seats = observe.exchange(folder, db, seat, "good")
        rows = pairing.journal(db)
        assert rows[-1] == [5, "A02", "request", seat, item]
        # A request is not an action. These separate observations are trusted host fixtures.
        pin = pairing.checkpoint(rows, observe.SAVE, branch, pairing.roster(seats))
        pair = {s: pairing.Observed(seats[s], pin, "approach", move)
                for s, move in (("p1", "duck"), ("p2", "pass"))}
        args = observe.SAVE, branch, seats, 6
        assert pairing.record_pair(db, *args, {"p1": pair["p1"]}) == "clarify"
        assert pairing.journal(db) == rows
        assert pairing.record_pair(db, *args, pair) == "recorded"
        state = observe.engagement.resume(db)[0]
        assert state["game"]["beat"] == "snag" and state["seq"] == 6
    with closing(sqlite3.connect(path)) as db:
        assert pairing.record_pair(db, *args, pair) == "duplicate"
        assert observe.engagement.resume(db)[0] == state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run")
    parser.add_argument("sha256")
    args = parser.parse_args()
    require(__debug__ and re.fullmatch("handoff-[a-z0-9_]+", args.run))
    folder = Path(tempfile.mkdtemp(dir=handoff.ROOT, prefix="linked-"))
    path = folder / "source.zip"
    expected = package(handoff.ROOT / args.run, args.sha256, path)
    with ZipFile(path) as archive:
        readback(archive, expected)
        for wrong in (dict(expected, extra=""), {**expected, opposition.GOAL: "0"*64}):
            try:
                readback(archive, wrong)
            except ValueError:
                continue
            raise AssertionError("Accepted mismatched source inventory")
        for seat in ("p1", "p2"):
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                rehearse(archive, Path(tmp), seat)
    print(path, handoff.digest(path), len(expected), path.stat().st_size)
    print("Two simulated senders passed separately. No native compilation or delivery.")


if __name__ == "__main__":
    main()
