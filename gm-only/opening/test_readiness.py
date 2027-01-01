"""Synthetic receipts only. Never use installed game data for failure tests."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import readiness


class Readiness(unittest.TestCase):
    def test_opening_only(self):
        report = readiness.coverage()
        self.assertEqual((report["core"], report["optional"]), (36, 16))
        self.assertEqual((report["mapped"], report["controls"], report["uses"]), (4, 11, 14))
        self.assertEqual((len(report["missing_core"]), len(report["missing_optional"])), (32, 16))
        result = subprocess.run([sys.executable, "-B", str(readiness.HERE / "readiness.py"), "--require-full"],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Incomplete native source coverage", result.stderr)

    def test_closed_readback(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        folder = Path(directory).resolve()
        tree = folder / "readback"
        tree.mkdir()
        data = tree / "sample"
        data.write_bytes(b"fixture")
        manifest = folder / "SHA256SUMS"
        line = sha256(b"fixture").hexdigest() + "  sample\n"
        manifest.write_text(line, encoding="ascii")
        self.assertEqual(readiness.check_readback(folder), 1)
        for bad in (line * 2, line.replace("sample", "../sample"), "", "bad  sample"):
            manifest.write_text(bad, encoding="ascii")
            with self.assertRaises(ValueError):
                readiness.check_readback(folder)
        manifest.write_text(line, encoding="ascii")
        data.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            readiness.check_readback(folder)
        data.write_bytes(b"fixture")
        (tree / "extra").write_bytes(b"extra")
        with self.assertRaises(ValueError):
            readiness.check_readback(folder)
