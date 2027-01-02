"""Silent coverage of the trusted GM boundary, without model dependencies."""
from pathlib import Path
import sqlite3
import sys
import unittest
from threading import Event
from unittest.mock import Mock, call, patch

try:  # stdlib-only CI: streaming regressions need the voice environment's numpy
    import numpy as np
except ImportError:
    np = None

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

    def test_preload_barrier_does_not_extend_cues(self):
        synth = d.speech.Synth()
        synth.process = Mock()
        synth.pipe = Mock()
        synth.pipe.recv.return_value = True
        self.assertTrue(synth.prepare())
        synth.pipe.send.assert_called_once_with(None)
        synth.pipe.poll.assert_called_once_with(15)
        synth.pipe.recv.return_value = (24000, b'ab')
        self.assertEqual(synth.render(3, 'test'), (24000, b'ab'))
        synth.pipe.poll.assert_called_with(4)
        synth.pipe.poll.return_value = False
        self.assertFalse(synth.prepare())
        self.assertIsNone(synth.process)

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


class RequestsDone(Exception):
    """The fake pipe ran dry: the worker loop should exit through this."""


class FakePipe:
    """Minimal stand-in for the worker's end of a multiprocessing pipe."""

    def __init__(self, requests):
        self.requests = list(requests)
        self.sent = []

    def recv(self):
        if not self.requests:
            raise RequestsDone
        return self.requests.pop(0)

    def send(self, value):
        self.sent.append(value)


class WorkerWarmResilience(unittest.TestCase):
    """A warm worker survives one invalid render and keeps serving later lines."""

    def setUp(self):
        from tempfile import TemporaryDirectory
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name) / d.speech.MODELS["kokoro"][0]
        root.mkdir(parents=True)
        (root / "tokens.txt").write_text("hello 1\nhh 2\nah 3\nl 4\now 5\n", encoding="utf8")
        (root / "lexicon-us-en.txt").write_text("hello hh ah l ow\n", encoding="utf8")
        patcher = patch.object(d.speech, "ROOT", Path(directory.name))
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_worker(self, pipe):
        """The fake pipe is finite: the worker must exit through RequestsDone."""
        with self.assertRaises(RequestsDone):
            d.speech.worker(pipe)

    def test_invalid_render_keeps_worker_serving(self):
        model = object()
        good = (24000, b"\xff\x3f", 0.01, 0.02)
        pipe = FakePipe([None, (3, "hello.", 1.0), (4, "hello.", 0.93)])
        with patch.object(d.speech, "load_model", return_value=model) as load, \
                patch.object(d.speech, "render",
                             side_effect=[ValueError("Invalid audio"), good]) as render:
            self.run_worker(pipe)
        load.assert_called_once_with("kokoro")
        # The first invalid line reports None; the worker stays warm and serves the
        # second line with its own forwarded speed.
        self.assertEqual(pipe.sent, [True, None, (24000, b"\xff\x3f")])
        self.assertEqual(render.call_args_list,
                         [call(model, 3, "hello.", 1.0), call(model, 4, "hello.", 0.93)])

    def test_other_render_errors_still_stop_worker(self):
        model = object()
        pipe = FakePipe([(3, "hello.")])
        with patch.object(d.speech, "load_model", return_value=model), \
                patch.object(d.speech, "render", side_effect=RuntimeError("boom")), \
                self.assertRaisesRegex(RuntimeError, "boom"):
            d.speech.worker(pipe)
        self.assertEqual(pipe.sent, [])


class TinyTensor:
    """Minimal stand-in for one generated audio tensor chunk."""

    def __init__(self, values):
        self.values = np.asarray(values)

    def detach(self):
        return self

    def cpu(self):
        return self

    def numpy(self):
        return self.values


class StreamModel:
    """Replays fixed chunks and records the generator call. No model involved."""

    sample_rate = 24000

    def __init__(self, chunks):
        self.chunks = chunks
        self.calls = []

    def generate_audio_stream(self, state, text, stop=None):
        self.calls.append((state, text, stop))
        yield from self.chunks


@unittest.skipIf(np is None, "numpy missing; streaming tests need the voice environment")
class StreamLoop(unittest.TestCase):
    """Regressions of the real stream_shared loop with tiny tensor stubs."""

    def setUp(self):
        self.outputs = []
        self.stop = Event()

    def run_stream(self, model, text="hello.", current=lambda: True):
        return d.speech.stream_shared(model, None, text, self.stop, current,
                                      self.outputs.append)

    def test_complete_emits_only_expected_bytes(self):
        model = StreamModel([TinyTensor([0.5, -0.5, 1.5, -1.5]), TinyTensor([0.25])])
        self.assertEqual(self.run_stream(model), "complete")
        self.assertEqual(model.calls, [(None, "hello.", self.stop)])
        # Clipped and scaled to little-endian int16: 16383, -16383, 32767, -32767, 8191.
        self.assertEqual(self.outputs, [b"\xff\x3f\x01\xc0\xff\x7f\x01\x80", b"\xff\x1f"])
        self.assertTrue(self.stop.is_set())

    def test_empty_iterator_is_subtitle(self):
        model = StreamModel([])
        self.assertEqual(self.run_stream(model), "subtitle")
        self.assertEqual(self.outputs, [])
        self.assertTrue(self.stop.is_set())

    def test_empty_chunk_emits_nothing(self):
        model = StreamModel([TinyTensor([])])
        self.assertEqual(self.run_stream(model), "invalid")
        self.assertEqual(self.outputs, [])
        self.assertTrue(self.stop.is_set())

    def test_stop_after_first_chunk_is_stale(self):
        def chunks():
            yield TinyTensor([0.5])
            self.stop.set()
            yield TinyTensor([0.5])
        model = StreamModel(chunks())
        self.assertEqual(self.run_stream(model), "stale")
        self.assertEqual(self.outputs, [b"\xff\x3f"])
        self.assertTrue(self.stop.is_set())

    def test_ownership_flip_after_first_chunk_is_stale(self):
        owner = {"active": True}
        def chunks():
            yield TinyTensor([0.5])
            owner["active"] = False
            yield TinyTensor([0.5])
        model = StreamModel(chunks())
        status = self.run_stream(model, current=lambda: owner["active"])
        self.assertEqual(status, "stale")
        self.assertEqual(self.outputs, [b"\xff\x3f"])
        self.assertTrue(self.stop.is_set())

    def test_nan_chunk_is_invalid_and_stops(self):
        model = StreamModel([TinyTensor([0.5]), TinyTensor([0.5, float("nan")])])
        self.assertEqual(self.run_stream(model), "invalid")
        self.assertEqual(self.outputs, [b"\xff\x3f"])
        self.assertTrue(self.stop.is_set())

    def test_oversize_stream_is_invalid_and_stops(self):
        model = StreamModel([TinyTensor(np.zeros(30 * 24000 + 1, dtype="float32"))])
        self.assertEqual(self.run_stream(model), "invalid")
        self.assertEqual(self.outputs, [])
        self.assertTrue(self.stop.is_set())
