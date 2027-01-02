"""Synthetic PCM only. No native worker or private files needed."""
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "test"))
import voice_manifest as lab


def clip(index):
    data = io.BytesIO()
    with wave.open(data, "wb") as f:
        f.setparams((1, 2, 44100, 441, "NONE", ""))
        f.writeframes(bytes((index, 0))*441)
    return data.getvalue()


class Manifest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        data = [clip(i) for i in range(1, 4)]
        self.ref, self.fixed, self.stream = data
        for name, raw in zip(("ref0", "v0-0-0", "z0-0"), data):
            (self.root/f"{name}.wav").write_bytes(raw)
        self.meta = self.root/"ref0.json"
        self.meta.write_bytes(lab.canonical(dict(
            voice="ref0", sha256=lab.sha(self.ref), transcript=lab.REF, language="en",
            generator=lab.MING, seed=735, origin="synthetic design", approved=False)))
        self.enterContext(patch.object(lab, "ROOT", self.root))
        self.enterContext(patch.object(lab, "TAKES", (("sample", 10, *map(lab.sha, data)),)))
        self.out, self.pin = self.build()
        self.row = json.loads((self.out/"manifest.json").read_bytes())["cues"][0]

    def build(self):
        return lab.materialize(self.root, self.root)

    def test_pins_and_deadline(self):
        self.assertEqual(self.build()[1], self.pin)
        with self.assertRaises(ValueError):
            lab.read_take(self.root/"ref0.wav", lab.sha(self.ref), 9)
        (self.root/"v0-0-0.wav").write_bytes(self.stream)
        with self.assertRaises(ValueError):
            self.build()
        (self.root/"v0-0-0.wav").write_bytes(self.fixed)
        self.meta.write_text('{"approved":true}')
        with self.assertRaises(ValueError):
            self.build()

    def test_release(self):
        voice = self.row["reference_id"]
        grants = dict(approved_voices={voice}, approved_takes={lab.sha(lab.canonical(self.row))},
                      current=lambda: True)

        def select(**changes):
            return lab.shared_take(self.out, self.pin, "sample", **(grants | changes))

        self.assertEqual(select(), self.fixed)
        self.assertIsNone(select(approved_voices=set()))
        self.assertIsNone(select(approved_takes={lab.sha(self.stream)}))
        self.assertIsNone(select(current=lambda: 1))
        self.assertIsNone(select(current=iter((True, False)).__next__))
        (self.out/f"{lab.sha(self.fixed)}.wav").write_bytes(self.stream)
        self.assertIsNone(select())
        (self.out/"manifest.json").write_text("{}")
        self.assertIsNone(select())

    def test_revocation_during_read(self):
        read = lab.read_take
        for grant in ("approved_voices", "approved_takes"):
            with self.subTest(grant=grant):
                grants = dict(approved_voices={self.row["reference_id"]},
                              approved_takes={lab.sha(lab.canonical(self.row))})

                def revoke(*args):
                    result = read(*args)
                    grants[grant].clear()
                    return result

                with patch.object(lab, "read_take", side_effect=revoke) as reader:
                    self.assertIsNone(lab.shared_take(self.out, self.pin, "sample",
                                                      current=lambda: True, **grants))
                    reader.assert_called_once()

    def test_failed_visibility_and_malformed_audio(self):
        grants = dict(approved_voices={self.row["reference_id"]},
                      approved_takes={lab.sha(lab.canonical(self.row))})

        def unavailable():
            raise TimeoutError

        self.assertIsNone(lab.shared_take(self.out, self.pin, "sample", current=unavailable, **grants))
        with patch.object(lab, "read_take", side_effect=struct.error("short header")) as reader:
            self.assertIsNone(lab.shared_take(self.out, self.pin, "sample", current=lambda: True, **grants))
            reader.assert_called_once()
