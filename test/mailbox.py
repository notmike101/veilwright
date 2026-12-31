"""Run the packaged server script's source against fake DOS2 bindings and a real worker."""
from pathlib import Path
from unittest.mock import Mock, patch
import hashlib
import json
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
sys.path.insert(0, str(BASE))
import bridge


def host(box):
    lua = LuaRuntime(unpack_returned_tuples=True)
    game = lua.globals()

    def path(name):
        assert name in {"Veilwright/" + stem + ".txt" for stem in ("arm", "request", "reply", "dispatch", "client")}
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
    lua.execute("""
        now, owner, kind, shown, flags = 0, 8, 1, {}, {}
        local function on(name, n, phase, fn) _G[name] = fn end
        local function event(name) return { Subscribe=function(_, fn) _G[name]=fn end } end
        local function zero() return 0 end
        local function one() return 1 end
        Ext = {
            RegisterNetListener=function(channel, fn) _G[channel]=fn end,
            Net={PostMessageToClient=function(actor,channel,msg)
                assert(actor=="actor" and channel=="VW_Cue")
                VW_Cue(channel,msg)
            end},
            Osiris={RegisterListener=on, IsCallable=function() return true end},
            IO={LoadFile=loadFile, SaveFile=saveFile},
            Events={Tick=event("Tick"), SessionLoading=event("SessionLoading")},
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
            ShowNotification=function(a,text) table.insert(shown,a.." "..text) end
        }
    """)
    lua.execute(SCRIPT)
    lua.execute((BASE / "story/BootstrapClient.lua").read_text())
    game.VW_Cue("VW_Cue", "../")
    assert not (box / "client.txt").exists()
    game.SessionLoading()
    game.GameModeStarted("GameMaster", 0)
    return game


def failures(box):
    arm = box / "arm.txt"
    request = box / "request.txt"
    reply = box / "reply.txt"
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
        game.CharacterUsedItem("actor", "box")
        assert len(game.shown) == int(case == "timeout")
        if case == "timeout":
            assert "VW-F002" in game.shown[1]
        request.unlink()
        reply.unlink()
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
