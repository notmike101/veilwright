"""Run both packaged scripts in separate Lua states with simulated DOS2 bindings."""
from pathlib import Path
from unittest.mock import Mock, patch
import hashlib
import json
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import wave

from lupa.lua54 import LuaRuntime

BASE = Path(__file__).resolve().parents[1]
SCRIPT = (BASE / "story/BootstrapServer.lua").read_text()
CLIENT = (BASE / "story/BootstrapClient.lua").read_text()
DELIVERY = (BASE / "story/Delivery.lua").read_text()
sys.path.insert(0, str(BASE))
import bridge


def runtime(box):
    lua = LuaRuntime(unpack_returned_tuples=True)
    game = lua.globals()

    def path(name):
        assert re.fullmatch(r"Veilwright/(arm|request|reply|dispatch|client|stage|(?:sent|seen)-[a-f0-9-]{36})\.txt", name)
        return box / name.split("/")[1]

    def load(name):
        try:
            return path(name).read_text()
        except (FileNotFoundError, PermissionError):
            return None

    def save(name, data):
        path(name).write_text(data)
        return True

    game.loadFile, game.saveFile = load, save
    game.isFile = lambda name: path(name).is_file()
    game.delivery = lua.execute(DELIVERY)
    lua.execute("""
        now, owner, kind, shown, flags = 0, 8, 1, {}, {}
        characters = {
            actor={MyGuid="12345678-0000-0000-0000-000000000001", UserID=65537, IsPlayer=true},
            other={MyGuid="12345678-0000-0000-0000-000000000002", UserID=131073, IsPlayer=true}
        }
        local function on(name, n, phase, fn) _G[name] = fn end
        local function event(name) return { Subscribe=function(_, fn) _G[name]=fn end } end
        local function zero() return 0 end
        local function one() return 1 end
        Ext = {
            RegisterNetListener=function(channel, fn) _G[channel]=fn end,
            Require=function(path) assert(path=="Delivery.lua"); return delivery end,
            Net={PlayerHasExtender=function(id)
                return id==characters.actor.MyGuid or id==characters.other.MyGuid
            end},
            Entity={GetCharacter=function(key) return characters[key] end},
            Osiris={RegisterListener=on, IsCallable=function() return true end},
            IO={LoadFile=loadFile, SaveFile=saveFile, IsFile=isFile},
            Events={Tick=event("Tick"), SessionLoading=event("SessionLoading"),
                    GameStateChanged=event("GameStateChanged")},
            Utils={MonotonicTime=function() return now end}
        }
        Osi = {
            CharacterGameMaster=function(a) return a == "gm" and 1 or 0 end,
            CharacterIsPlayer=one, CharacterIsControlled=one,
            CharacterGetReservedUserID=function() return owner end,
            ItemIsLocked=function(i) return i == "locked" and 1 or 0 end,
            ItemIsInInventory=zero, ItemIsContainer=one, ItemIsDestructible=function() return kind end,
            ObjectGetFlag=function(a,f) return flags[a..f] or 0 end,
            ObjectSetFlag=function(a,f) flags[a..f]=1 end,
            ShowNotification=function() error("Party notification attempted") end
        }
    """)
    return lua, game


def client(box, actor, game):
    lua, player = runtime(box)
    player.actor = actor
    lua.execute("""
        manager={IsDisconnecting=false, ClientPlayerData={{CharacterNetId=actor}}}
        Ext.Client={GetGameState=function() return "Running" end}
        Ext.Entity.GetPlayerManager=function() return manager end
        Ext.UI={GetByPath=function(path)
            assert(path=="Public/Game/GUI/notification.swf")
            if missing then return nil end
            return {GetRoot=function() return {setNotification=function(text, sound, duration, normal)
                assert(sound=="" and duration==4 and normal)
                table.insert(shown, actor.." "..text)
            end} end}
        end}
    """)
    lua.execute(CLIENT)
    sender = player.characters[actor].UserID
    player.Ext.Net.PostMessageToServer = lambda channel, msg: game[channel](channel, msg, sender)
    return player


def host(box, outbound=None):
    lua, game = runtime(box)
    lua.execute(SCRIPT)
    player = client(box, "actor", game)

    def send(actor, channel, msg):
        assert actor == game.characters.actor.MyGuid
        player[channel](channel, msg, -65536)
        for n in range(1, len(player.shown) + 1):
            game.shown[n] = player.shown[n]

    game.Ext.Net.PostMessageToClient = outbound or send
    game.SessionLoading()
    game.GameModeStarted("GameMaster", 0)
    return game


def audience(box):
    frames = []
    game = host(box, lambda *frame: frames.append(frame))
    a, b = (client(box, actor, game) for actor in ("actor", "other"))
    receipt = box / "client.txt"
    user_b = b.characters.other.UserID

    def dispatch(actor, ticket, cue="A"):
        receipt.unlink(missing_ok=True)
        (box / "arm.txt").write_text(ticket * 32)
        game.CharacterUsedItem(actor, "box")
        request = (box / "request.txt").read_text()
        assert request.split()[2] == ticket * 32
        (box / "reply.txt").write_text(request + " " + cue)
        game.Tick()
        recipient, channel, header = frames.pop()
        assert recipient == game.characters[actor].MyGuid and channel == "VW_Offer"
        return header

    header = dispatch("actor", "a")
    stage = box / "stage.txt"
    assert stage.read_text() == "loaded"
    b.VW_Offer("VW_Offer", header, -65536)
    assert stage.read_text() == "target"
    a.VW_Offer("VW_Offer", header, user_b)
    assert stage.read_text() == "sender"
    a.VW_Offer("VW_Offer", "../", -65536)
    assert stage.read_text() == "frame"
    a.VW_Offer("VW_Offer", header.replace(" 65537 ", " 65538 "), -65536)
    assert stage.read_text() == "owner"
    game.VW_Ready("VW_Ready", header, user_b)
    game.Tick()
    assert not frames and not receipt.exists()
    a.VW_Offer("VW_Offer", header, -65536)
    game.Tick()
    assert stage.read_text() == "ready"
    assert frames == [(game.characters.actor.MyGuid, "VW_Cue", header + " A")]
    _, channel, msg = frames.pop()
    game.VW_Shown("VW_Shown", header, user_b)
    game.Tick()
    assert not receipt.exists()
    for wrong in (msg + "\n", header + " Z", "../", header + " AA"):
        a.VW_Cue(channel, wrong, -65536)
    b.VW_Cue(channel, msg, -65536)
    assert not len(a.shown) and not len(b.shown)
    a.VW_Cue(channel, msg, -65536)
    a.VW_Cue(channel, msg, -65536)
    game.Tick()
    assert len(a.shown) == 1 and not len(b.shown) and receipt.read_text() == (box / "reply.txt").read_text()
    assert stage.read_text() == "shown"
    a = client(box, "actor", game)
    a.VW_Offer("VW_Offer", header, -65536)
    assert stage.read_text() == "sequence"
    a.VW_Cue(channel, msg, -65536)
    assert not len(a.shown)

    second = dispatch("other", "b", "B")
    b.VW_Offer("VW_Offer", second, -65536)
    game.Tick()
    assert frames.pop() == (game.characters.other.MyGuid, "VW_Cue", second + " B")
    b.VW_Cue(channel, second + " B", -65536)
    game.VW_Shown("VW_Shown", header, user_b)
    game.Tick()
    assert len(b.shown) == 1 and "VW-R002B" in b.shown[1] and not len(a.shown)
    assert receipt.read_text() == (box / "reply.txt").read_text()

    # Fresh host and client Lua states, same durable counters and a new eligible event.
    for case in ("disconnect", "split", "owner", "reload", "late", "ui", "write", "drop", "good"):
        game = host(box, lambda *frame: frames.append(frame))
        a = client(box, "actor", game)
        fresh = dispatch("actor", "c")
        assert int(fresh.split()[2]) > int(header.split()[2])
        header = fresh
        if case == "write":
            a.Ext.IO.SaveFile = lambda *_: False
        elif case == "split":
            a.manager.ClientPlayerData[2] = a.manager.ClientPlayerData[1]
        a.VW_Offer("VW_Offer", fresh, -65536)
        if case == "disconnect":
            game.UserDisconnected()
        game.Tick()
        if case in ("disconnect", "write", "split"):
            assert not frames and not receipt.exists()
            continue
        _, channel, msg = frames.pop()
        if case == "owner":
            a.characters.actor.UserID = user_b
        elif case == "reload":
            a.SessionLoading()
        elif case == "late":
            a.now = 1500
        elif case == "ui":
            a.missing = True
        elif case == "drop":
            a.manager.IsDisconnecting = True
        a.VW_Cue(channel, msg, -65536)
        game.Tick()
        assert len(a.shown) == int(case == "good") and receipt.exists() == (case == "good")
    print("Two simulated clients passed cross-delivery, receipt identity, restart and failure checks")


def failures(box):
    arm = box / "arm.txt"
    request = box / "request.txt"
    reply = box / "reply.txt"
    for invalid in ("../", "00000000-0000-0000-0000-000000000000", "missing extender"):
        game = host(box)
        if invalid == "missing extender":
            game.Ext.Net.PlayerHasExtender = lambda _: False
        else:
            game.characters.actor.MyGuid = invalid
        arm.write_text("a" * 32)
        game.CharacterUsedItem("actor", "box")
        assert arm.read_text() == "a" * 32 and not request.exists()
        assert not game.flags["actorVW_E002"]
    for case in ("timeout", "disconnect", "reload", "owner", "transfer", "unload"):
        game = host(box)
        arm.write_text("../" + "a" * 29)
        game.CharacterUsedItem("actor", "box")
        arm.write_text("a" * 32)
        game.CharacterUsedItem("gm", "box")
        game.CharacterUsedItem("actor", "locked")
        game.GameModeStarted("GameMaster", 1)
        game.CharacterUsedItem("actor", "box")
        assert arm.read_text() == "a" * 32 and not request.exists()
        game.GameModeStarted("GameMaster", 0)
        game.CharacterUsedItem("actor", "box")
        original = request.read_text()
        assert original == "VW1 lab " + "a" * 32 + " 1 owner VW-E002 1"
        game.CharacterUsedItem("other", "box")
        assert arm.read_text() == "-" and not game.flags["otherVW_E002"]
        for invalid in (original, original + " C", original + " A\n../", original.replace("owner", "other") + " A",
                        original.replace("a" * 32, "b" * 32) + " A"):
            reply.write_text(invalid)
            game.now += 50
            game.Tick()
        assert len(game.shown) == 0
        if case == "disconnect":
            game.UserDisconnected()
        elif case == "reload":
            game.SessionLoading()
            game.GameModeStarted("GameMaster", 0)
        elif case == "owner":
            game.owner = 9
        elif case == "transfer":
            game.CharacterReservedUserIDChanged("actor")
        elif case == "unload":
            game.Ext.Osiris.IsCallable = lambda: False
        else:
            game.now = 2000
        reply.write_text(original + " A")
        game.now += 50
        game.Tick()
        game.Tick()
        game.Tick()
        game.CharacterUsedItem("actor", "box")
        assert len(game.shown) == int(case == "timeout")
        if case == "timeout":
            assert "VW-F002" in game.shown[1]
        request.unlink()
        reply.unlink()
        (box / "client.txt").unlink(missing_ok=True)
    print("Passed invalid frames, eligibility, timeout, disconnect, reload and ownership changes")


def exchange(root, box, kind, mock):
    game = host(box)
    game.kind = kind
    command = [sys.executable, str(root / "bridge.py")] + (["--mock"] if mock else [])
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as child:
        try:
            deadline = time.monotonic() + 12
            while game.loadFile("Veilwright/arm.txt") in (None, "-"):
                assert child.poll() is None and time.monotonic() < deadline
                time.sleep(0.015)
            if mock:
                other = subprocess.run(command, capture_output=True, text=True, timeout=3)
                assert other.returncode and "Mailbox busy" in other.stderr
                if sys.platform == "win32":
                    (box / "busy").chmod(stat.S_IREAD)
                    assert (box / "busy").stat().st_file_attributes & stat.FILE_ATTRIBUTE_READONLY
                (box / "request.txt").write_text("VW1 lab ../")
                time.sleep(0.08)
                assert child.poll() is None and not (box / "reply.txt").exists()
            start = time.monotonic()
            game.CharacterUsedItem("actor", "box")
            while not len(game.shown) and time.monotonic() < deadline:
                game.now = int((time.monotonic() - start) * 1000)
                game.Tick()
                time.sleep(0.005)
            cue = "A" if mock or kind else "B"
            game.Tick()
            assert len(game.shown) == 1 and game.shown[1].startswith(f"actor VW-E002 / VW-R002{cue} ")
            assert (box / "dispatch.txt").read_bytes() == (box / "reply.txt").read_bytes()
            assert (box / "client.txt").read_bytes() == (box / "reply.txt").read_bytes()
            elapsed = game.now
            output, _ = child.communicate(timeout=6)
            assert child.returncode == 0 and "Host dispatched" in output
            assert not (box / "busy").exists() and (box / "arm.txt").read_bytes() == b"-"
            game.SessionLoading()
            game.GameModeStarted("GameMaster", 0)
            (box / "arm.txt").write_text("f" * 32)
            game.CharacterUsedItem("actor", "box")
            game.Tick()
            assert len(game.shown) == 1 and (box / "arm.txt").read_text() == "f" * 32
            print(output.strip().replace("\n", " "), f"simulated_ms={elapsed}")
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
            (box / "arm.txt").write_text("-")
            (box / "client.txt").unlink(missing_ok=True)


def playback(root):
    """Check response binding and PCM limits with no sound device or speech engine."""
    key = "client." + "a" * 32
    name = hashlib.sha256(key.encode()).hexdigest() + ".wav"
    voice = root / ".local/voice"
    voice.mkdir()
    audio = voice / name
    with wave.open(str(audio), "wb") as out:
        out.setparams((1, 2, 24000, 0, "NONE", ""))
        out.writeframes(b"\xe8\x03" * 32)
    response = dict(id=key, status="ready", file=name, text="Lift it softly.")
    device = Mock(SND_MEMORY=4, SND_NODEFAULT=2)
    with patch.object(bridge, "ROOT", root / ".local/bridge"), patch.dict(sys.modules, winsound=device), \
            patch.object(subprocess, "run") as process:
        process.return_value.stdout = json.dumps(response)
        assert not bridge.speak("a" * 32, "B")
        device.PlaySound.assert_not_called()
        assert bridge.speak("a" * 32, "A")
        pcm, flags = device.PlaySound.call_args.args
        assert flags == 6 and pcm.endswith(b"\x64\x00" * 32)
        audio.write_bytes(audio.read_bytes()[:-2])
        try:
            bridge.speak("a" * 32, "A")
        except ValueError:
            pass
        else:
            raise AssertionError("Truncated audio accepted")
        device.PlaySound.assert_called_once()


def replay(root):
    """Mock-only regression: replayed receipts never trigger a second playback.

    speech.py reserve() answers a repeated cue with duplicate (same fingerprint)
    or conflict (changed text) and no file, while the old valid WAV remains on
    disk. bridge.speak() must return False without invoking the device.
    """
    generation = "b" * 32
    key = "client." + generation
    name = hashlib.sha256(key.encode()).hexdigest() + ".wav"
    voice = root / ".local/voice"
    audio = voice / name
    with wave.open(str(audio), "wb") as out:
        out.setparams((1, 2, 24000, 0, "NONE", ""))
        out.writeframes(b"\xe8\x03" * 32)
    original = audio.read_bytes()
    ready = dict(id=key, status="ready", text="Lift it softly.", file=name)
    device = Mock(SND_MEMORY=4, SND_NODEFAULT=2)
    before = sorted(path.relative_to(root).as_posix() for path in root.rglob("*"))
    with patch.object(bridge, "ROOT", root / ".local/bridge"), patch.dict(sys.modules, winsound=device), \
            patch.object(subprocess, "run") as process:
        process.return_value.stdout = json.dumps(ready)
        assert bridge.speak(generation, "A") is True
        device.PlaySound.assert_called_once()
        for status in ("duplicate", "conflict"):
            process.return_value.stdout = json.dumps(dict(id=key, status=status))
            assert bridge.speak(generation, "A") is False
        # Fail closed on a receipt that binds another generation or another cue.
        for wrong in (dict(ready, id="client." + "c" * 32), dict(ready, text="Lift it firmly.")):
            process.return_value.stdout = json.dumps(wrong)
            assert bridge.speak(generation, "A") is False
        assert device.PlaySound.call_count == 1
    assert audio.read_bytes() == original
    assert sorted(path.relative_to(root).as_posix() for path in root.rglob("*")) == before
    print("Mock-only replay checks passed: one playback, no extra files, closed on wrong receipt")


def benchmark():
    model = bridge.Narrator()
    outputs = set()
    for noun in ("boxes", "lanterns"):
        prompt = f"Write one short sentence about two wooden {noun} on a table."
        start = time.monotonic()
        tokens = [int(logits.argmax()) for logits in model.generate(prompt, limit=24)]
        answer = model.tokenizer.decode(tokens).strip()
        assert len(answer.split()) >= 3 and answer not in prompt and answer not in outputs
        outputs.add(answer)
        print(f"Private continuation tokens={len(tokens)} elapsed_ms={(time.monotonic()-start)*1000:.1f}")


if __name__ == "__main__":
    bridge.ROOT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=bridge.ROOT) as folder:
        root = Path(folder)
        shutil.copyfile(BASE / "bridge.py", root / "bridge.py")
        box = root / ".local/bridge/mailbox"
        box.mkdir(parents=True)
        playback(root)
        replay(root)
        with tempfile.TemporaryDirectory(dir=root) as isolated:
            audience(Path(isolated))
        failures(box)
        exchange(root, box, 1, True)
        if "--model" in sys.argv:
            model = box.parent / "model"
            model.mkdir()
            for name in bridge.HASHES:
                (model / name).hardlink_to(bridge.MODEL / name)
            for kind in (1, 0):
                exchange(root, box, kind, False)
            benchmark()
