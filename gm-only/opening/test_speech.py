"""Silent coverage of the trusted GM boundary, without model dependencies."""
from pathlib import Path
import sqlite3
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"environments"))
import delivery as d


class SharedSpeech(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE cues(id TEXT PRIMARY KEY, fingerprint BLOB NOT NULL)")
        self.outputs = []
        self.worker = Mock()
        self.worker.render.return_value = (24000, b"ab")
        self.scene = next(d.lines())[0]

    def call(self, index=1, seq=1, visible=lambda *args: True, **kwargs):
        return d.deliver(self.db, self.worker, self.scene, index, generation="f"*32,
                         sequence=seq, visible=visible, subtitle=self.outputs.append,
                         emit=self.outputs.append, **kwargs)

    def test_entire_cast(self):
        roles = set()
        for i, (scene, n, _, sid, text) in enumerate(d.lines(), 1):
            self.scene = scene
            self.assertEqual(self.call(n, i), "live")
            role = d.perform.voice_role(scene)
            self.worker.render.assert_called_with(sid, text, d.perform.PROFILES[role]["speed"])
            self.assertEqual(self.outputs[-2:], [text, b"ab"])
            if d.public_line(scene, 0, shared=True, present=True):
                if role not in roles:
                    self.assertEqual(self.call(0, 1000+i), "live")
                    profile = d.perform.PROFILES[role]
                    self.worker.render.assert_called_with(sid, profile["fallback"], profile["speed"])
                    roles.add(role)
        self.assertEqual(i, 138)
        self.assertEqual(roles, set(d.perform.SPEAKERS))
        self.assertEqual(len(set(d.perform.SPEAKERS.values())), 17)

    def test_stale_and_unknown(self):
        for flag in (False, None, 1, "yes"):
            self.assertEqual(self.call(visible=lambda *args: flag), "suppressed")
        self.assertEqual(self.call(True), "invalid")
        self.assertEqual(self.call(seq=True), "invalid")
        self.assertEqual(self.outputs, [])
        self.worker.render.assert_not_called()
        active = True
        def cancel(*args):
            nonlocal active
            active = False
            return 24000, b"ab"
        self.worker.render.side_effect = cancel
        self.assertEqual(self.call(visible=lambda *args: active), "stale")
        self.assertEqual(len(self.outputs), 1)
        self.assertEqual(self.call(), "duplicate")

    def test_one_owner(self):
        line = d.public_line(self.scene, 1, shared=True, present=True)
        role = d.perform.voice_role(self.scene)
        key = d.voice_key(role, line)
        self.assertNotEqual(key, d.voice_key("unrelated", line))
        for field, value in (("speaker", 99), ("text", "changed"), ("speed", 2)):
            self.assertNotEqual(key, d.voice_key(role, dict(line, **{field:value})))
        approved = {key:d.sha256(b"cd").hexdigest()}
        self.assertEqual(self.call(approved=approved, baked=b"cd"), "baked")
        self.assertEqual(self.outputs, [line["text"], b"cd"])
        self.assertEqual(self.call(), "duplicate")
        self.assertEqual(self.call(2), "conflict")
        self.assertEqual(self.call(seq=2, approved=approved, baked=b"xy"), "subtitle")
        self.worker.render.assert_not_called()
        self.worker.render.return_value = None
        self.assertEqual(self.call(seq=3), "subtitle")
        self.assertEqual(self.outputs[-2:], [line["text"]]*2)


    def test_closed_stream_does_not_start_worker(self):
        from threading import Event
        model = Mock(sample_rate=24000)
        stop = Event()
        for flag in (False, None, 1, 'yes'):
            self.assertEqual(d.speech.stream_shared(model, None, 'test', stop, lambda: flag,
                                                   self.outputs.append), 'suppressed')
        stop.set()
        self.assertEqual(d.speech.stream_shared(model, None, 'test', stop, lambda: True,
                                               self.outputs.append), 'suppressed')
        model.generate_audio_stream.assert_not_called()
        self.assertFalse(self.outputs)

    def test_worker_speed_and_timeout(self):
        synth = d.speech.Synth()
        synth.process = Mock()
        synth.pipe = Mock()
        synth.pipe.poll.return_value = False
        process = synth.process
        self.assertIsNone(synth.render(3, 'test', .93))
        synth.pipe.send.assert_called_once_with((3, 'test', .93))
        synth.pipe.recv.assert_not_called()
        process.terminate.assert_called_once()
        self.assertIsNone(synth.process)

    def test_restart_keeps_ownership(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            path = Path(directory) / "receipt.sqlite"
            self.db.close()
            self.db = sqlite3.connect(path)
            self.db.execute("CREATE TABLE cues(id TEXT PRIMARY KEY, fingerprint BLOB NOT NULL)")
            self.assertEqual(self.call(), "live")
            self.db.close()
            self.db = sqlite3.connect(path)
            try:
                self.assertEqual(self.call(), "duplicate")
                self.assertEqual(len(self.outputs), 2)
            finally:
                self.db.close()
