"""Shared cue integration with synthetic pipes and no speech model."""
from importlib.util import find_spec
from io import BytesIO
from pathlib import Path
import hashlib
import json
import sqlite3
import tempfile
import wave
import struct
import sys
import threading
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"environments"))
import delivery
import zonos_pipe as z


class Warm(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE cues(id TEXT PRIMARY KEY, fingerprint BLOB NOT NULL)")
        self.scene = next(delivery.lines())[0]
        self.role = delivery.perform.voice_role(self.scene)
        self.synth = Mock()
        self.proc = Mock(stdin=BytesIO(), stdout=BytesIO(bytes(4)))
        self.proc.poll.return_value = None
        self.launch = self.enterContext(patch.object(z.subprocess, "Popen", return_value=self.proc))
        self.enterContext(patch.object(z, "_verify"))
        self.enterContext(patch.object(z, "_references", return_value=({"identity":"ref1"}, b"refs")))
        self.grants = {"identity"}
        self.session = z.WarmSession({self.role:"identity"}, self.grants)
        self.addCleanup(self.session.close)
        self.outputs = []
        self.stop = threading.Event()
        self.active = True

    def start(self):
        return self.session.start(Path("."), "worker", Path("."), "pin")

    def cue(self, seq=1, **changes):
        args = dict(generation="a"*32, sequence=seq, visible=lambda *args: self.active,
                    subtitle=self.outputs.append, emit=self.fail, session=self.session,
                    stream_sink=self.outputs.append, stop=self.stop)
        return delivery.deliver(self.db, self.synth, self.scene, 1, **(args | changes))

    def tearDown(self):
        self.synth.render.assert_not_called()

    def test_authority_and_replay(self):
        self.assertFalse(self.session.ready)
        self.assertTrue(self.start())
        self.assertTrue(self.start())
        self.launch.assert_called_once()
        for flag in (False, None, 1):
            self.assertEqual(self.cue(visible=lambda *args: flag), "suppressed")
        self.assertEqual(self.outputs, [])
        with patch.object(z, "stream_shared") as stream:
            for i, (cast, approved) in enumerate([({}, {"identity"}), ({self.role:"identity"}, set()),
                                                 ({self.role:"other"}, {"other"})], 1):
                session = z.WarmSession(cast, approved)
                with patch.object(z.subprocess, "Popen", return_value=Mock(
                        stdin=BytesIO(), stdout=BytesIO(bytes(4)))) as launch:
                    launch.return_value.poll.return_value = None
                    self.assertTrue(session.start(Path("."), "worker", Path("."), "pin"))
                    self.assertEqual(self.cue(i, session=session, stop=threading.Event()), "subtitle")
                    session.close()
            stream.assert_not_called()
            def send(proc, slot, text, stop, current, emit):
                self.assertEqual(slot, "ref1")
                self.assertEqual(self.cue(5, stop=threading.Event()), "busy")
                emit(b"first")
                self.active = False
                emit(b"lost")
                return "stale"
            stream.side_effect = send
            self.assertEqual(self.cue(4), "interrupted")
            self.active = True
            self.assertEqual(self.cue(4), "duplicate")
            self.assertEqual([x for x in self.outputs if isinstance(x, bytes)], [b"first"])

    def test_partial_wiring_is_terminal_subtitle(self):
        session = Mock()
        for seq, changes in enumerate((dict(stream_sink=None), dict(stop=None),
                                       dict(session=None), dict(stream_sink=1), dict(stop=False)), 1):
            args = dict(session=session) | changes
            self.assertEqual(self.cue(seq, **args), "subtitle")
            self.assertEqual(self.cue(seq), "duplicate")
        session.deliver.assert_not_called()
        self.assertEqual(len(self.outputs), 5)
        self.assertTrue(all(isinstance(x, str) for x in self.outputs))

    def test_adapter_failure_consumes_receipt_without_fallback(self):
        session = Mock()
        saved = []
        def broken(role, text, *, current, emit, stop):
            saved.append(emit)
            emit(b"first")
            raise RuntimeError("private failure details")
        session.deliver.side_effect = broken
        self.assertEqual(self.cue(session=session), "interrupted")
        self.assertTrue(self.stop.is_set())
        saved[0](b"late")
        self.assertEqual(self.outputs[1:], [b"first"])
        self.assertEqual(self.cue(), "duplicate")
        session.deliver.side_effect = RuntimeError("private failure details")
        self.assertEqual(self.cue(2, session=session, stop=threading.Event()), "adapter-error")
        self.assertEqual(self.cue(2), "duplicate")
        session.deliver.side_effect = None
        for seq, invalid in enumerate(("stream", "ready", None, ["private"], {"message":"private"}), 3):
            session.deliver.return_value = invalid
            self.assertEqual(self.cue(seq, session=session, stop=threading.Event()), "adapter-error")
            self.assertEqual(self.cue(seq), "duplicate")
        self.assertEqual(len(self.outputs), 8)
        self.assertNotIn("private", repr(self.outputs))

    def test_preload_failure_and_close(self):
        self.proc.stdout = BytesIO(b"")
        self.assertFalse(self.start())
        self.assertTrue(self.session.closed)
        self.assertFalse(self.start())
        self.assertTrue(self.proc.stdin.closed)
        self.assertEqual(self.cue(), "subtitle")

    def test_failed_wait_keeps_cleanup_pending(self):
        self.assertTrue(self.start())
        self.proc.wait.side_effect = [z.subprocess.TimeoutExpired("worker", 2), 1]
        self.assertIs(self.session.close(), False)
        self.assertTrue(self.session.closed)
        self.assertTrue(self.session.cleanup_pending)
        self.assertTrue(self.proc.stdin.closed and self.proc.stdout.closed)
        self.assertFalse(self.start())
        self.assertEqual(self.cue(), "subtitle")
        self.proc.wait.assert_called_once_with(timeout=2)
        self.assertIs(self.session.close(), True)
        self.assertFalse(self.session.cleanup_pending)
        self.assertTrue(self.session.close())
        self.assertEqual(self.proc.wait.call_count, 2)

    def test_changed_binding_retires_old_worker(self):
        self.assertTrue(self.start())
        self.assertFalse(self.session.start(Path("."), "worker", Path("."), "changed"))
        self.assertTrue(self.session.closed)
        self.assertFalse(self.session.ready)
        self.assertFalse(self.start())
        with patch.object(z, "stream_shared") as stream:
            self.assertEqual(self.cue(), "subtitle")
            stream.assert_not_called()
        self.launch.assert_called_once()
        self.proc.wait.assert_called_once_with(timeout=2)

    def test_rebind_inside_sink_stops_next_chunk(self):
        self.assertTrue(self.start())
        rebound = []
        def sink(chunk):
            self.outputs.append(chunk)
            rebound.append(self.session.start(Path("."), "worker", Path("."), "changed"))

        def stream(proc, slot, text, stop, current, emit):
            emit(b"first")
            emit(b"late")
            return "stale"

        with patch.object(z, "stream_shared", side_effect=stream):
            self.assertEqual(self.cue(stream_sink=sink), "interrupted")
        self.assertEqual(rebound, [False])
        self.assertEqual(self.outputs[1:], [b"first"])
        self.assertTrue(self.session.closed)
        self.assertFalse(self.session.cleanup_pending)
        self.proc.wait.assert_called_once_with(timeout=2)

    def test_dead_worker(self):
        self.assertTrue(self.start())
        self.proc.poll.return_value = 8
        self.assertEqual(self.cue(), "subtitle")
        self.assertTrue(self.session.closed)
        self.proc.wait.assert_called_once()

    def test_deadline_after_emission(self):
        self.assertTrue(self.start())
        with patch.object(z.threading, "Timer") as timer, patch.object(z, "stream_shared") as stream:
            def stall(proc, slot, text, stop, current, emit):
                emit(b"first")
                seconds, expire = timer.call_args.args
                self.assertEqual(seconds, 4)
                expire()
                emit(b"late")
                raise BrokenPipeError
            stream.side_effect = stall
            self.assertEqual(self.cue(), "interrupted")
            self.assertEqual(self.outputs[1:], [b"first"])
            self.assertTrue(self.session.closed)
            self.assertTrue(self.proc.stdout.closed)
            self.assertEqual(self.cue(2, stop=threading.Event()), "subtitle")

    @unittest.skipUnless(find_spec("numpy"), "PCM requires numpy")
    def test_cancel_and_fresh_on_same_pipe(self):
        frame = struct.pack("<if", 1, .25)
        self.proc.stdout = BytesIO(bytes(4)+frame+struct.pack("<i", -1)+frame+bytes(4))
        self.assertTrue(self.start())
        self.assertEqual(self.cue(stream_sink=lambda pcm:self.stop.set()), "interrupted")
        self.assertEqual(self.cue(2, stop=threading.Event()), "stream")
        self.assertEqual(self.outputs[-1].tolist(), [.25])
        self.assertTrue(self.proc.stdin.getvalue().endswith(b"Y"))
        self.assertTrue(self.session.ready)

    def test_revoke_during_generation(self):
        self.assertTrue(self.start())
        def revoke(proc, slot, text, stop, current, emit):
            emit(b"first")
            self.grants.clear()
            emit(b"revoked")
            return "stale"
        with patch.object(z, "stream_shared", side_effect=revoke) as stream:
            self.assertEqual(self.cue(), "interrupted")
            self.assertEqual(self.outputs[1:], [b"first"])
            self.assertEqual(self.cue(2, stop=threading.Event()), "subtitle")
            stream.assert_called_once()

@unittest.skipUnless(find_spec("numpy"), "PCM requires numpy")
class References(unittest.TestCase):
    def test_exact_slot_identity_and_bytes(self):
        local = Path(__file__).resolve().parents[2] / ".local"
        local.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=local) as directory:
            root = Path(directory)
            rows = []
            for i in range(3):
                data = BytesIO()
                with wave.open(data, "wb") as wav:
                    wav.setparams((1, 2, 44100, 44100, "NONE", ""))
                    wav.writeframes(struct.pack("<h", i+1)*44100)
                sha = hashlib.sha256(data.getvalue()).hexdigest()
                path = root/(sha+".wav")
                path.write_bytes(data.getvalue())
                identity = dict(slot=f"ref{i}", origin="synthetic design",
                                reference=dict(sha256=sha, frames=44100))
                key = hashlib.sha256(json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                rows.append(dict(identity=identity, reference_id=key))

            def pin():
                raw = json.dumps(dict(cues=rows)).encode()
                (root/"manifest.json").write_bytes(raw)
                return hashlib.sha256(raw).hexdigest()

            expected = pin()
            slots, pcm = z._references(root, expected)
            self.assertEqual(slots[key], "ref2")
            self.assertEqual(len(pcm), 3*(4+44100*4))
            with self.assertRaises(ValueError):
                z._references(root, "wrong")
            rows.reverse()
            with self.assertRaises(ValueError):
                z._references(root, pin())
            rows.reverse()
            rows[-1]["reference_id"] = rows[0]["reference_id"]
            with self.assertRaises(ValueError):
                z._references(root, pin())
            rows[-1]["reference_id"] = key
            path.write_bytes(b"replacement")
            with self.assertRaises(ValueError):
                z._references(root, pin())
