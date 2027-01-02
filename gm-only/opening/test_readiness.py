"""Synthetic receipts only. Never use installed game data for failure tests."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import mock
import unittest

import day_one
import readiness


class Readiness(unittest.TestCase):
    def test_opening_only(self):
        report = readiness.coverage()
        self.assertEqual((report["core"], report["optional"]), (36, 16))
        self.assertEqual((report["mapped"], report["controls"], report["uses"]), (4, 11, 14))
        self.assertEqual((len(report["missing_core"]), len(report["missing_optional"])), (32, 16))
        result = subprocess.run([sys.executable, "-B", str(readiness.HERE / "readiness.py"), "--require-full", "--core-only"],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Incomplete native source coverage", result.stderr)

    def test_core_successors_and_terminal(self):
        plan, text = readiness.visits.build()
        core = [s for s in plan["scenes"] if s["quest"]]
        self.assertEqual(len(core), 36)
        self.assertEqual([s["next"] for s in core], [s["scene"] for s in core[1:]] + [None])
        self.assertEqual(readiness.campaign_coverage(lambda: (plan, text))["mapped"], 52)
        for index, target in ((0, "nonexistent-test-only"), (0, None), (0, core[2]["scene"]),
                              (0, core[0]["scene"]), (-1, core[0]["scene"]), (0, [])):
            with self.subTest(index=index, target=target):
                row = core[index]
                saved = row["next"]
                row["next"] = target
                with self.assertRaisesRegex(ValueError, "core successor"):
                    readiness.campaign_coverage(lambda: (plan, text))
                row["next"] = saved
        del core[-1]["next"]
        with self.assertRaisesRegex(ValueError, "core successor"):
            readiness.campaign_coverage(lambda: (plan, text))

    def test_partial_course_reports_known_missing_successor(self):
        plan, text = day_one.build()
        expected = readiness.campaign_coverage(lambda: (plan, text))
        self.assertEqual((expected["mapped_core"], len(expected["missing_core"])), (12, 24))
        target = readiness.day_three.build()[0]["scenes"][12]["scene"]
        plan["scenes"][-1]["next"] = target
        self.assertIn(target, expected["missing_core"])
        self.assertEqual(readiness.campaign_coverage(lambda: (plan, text)), expected)
        plan["scenes"][-1]["next"] = "nonexistent-test-only"
        with self.assertRaisesRegex(ValueError, "core successor"):
            readiness.campaign_coverage(lambda: (plan, text))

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

    def test_control_ownership_change(self):
        """A control marker reassigned to another scene fails ownership reconciliation."""
        changed = dict(readiness.CONTROLS, A02=("shelf", "apron", "fork"))
        with mock.patch.object(readiness, "CONTROLS", changed):
            with self.assertRaisesRegex(ValueError, "Check control ownership"):
                readiness.coverage()

    def test_incomplete_inventory(self):
        """An inventory missing optional stops fails before any cut is mapped."""
        directory = self.enterContext(tempfile.TemporaryDirectory())
        root = Path(directory).resolve()
        (root / "design").mkdir()
        opening = root / "opening"
        opening.mkdir()
        scenes = [{"id": f"A0{i}", "quest": "Q1"} for i in range(1, 5)]
        scenes += [{"id": f"X{i:02d}", "quest": ""} for i in range(1, 16)]
        book = root / "design" / "inventory.json"
        book.write_text(json.dumps({"scenes": scenes}), encoding="utf8")
        layout = opening / "block.json"
        layout.write_text(json.dumps({"scenes": [{"id": f"A0{i}"} for i in range(1, 5)]}),
                          encoding="utf8")
        with mock.patch.object(readiness, "HERE", opening):
            with self.assertRaisesRegex(ValueError, "Reconcile invitation IDs and inventory"):
                readiness.coverage()

    def capture_fixture(self, *, mutate_body=False, repeat_title=False, mismatched_packages=False):
        """Build a synthetic capture root; only the requested fault is wrong."""
        directory = self.enterContext(tempfile.TemporaryDirectory())
        root = Path(directory).resolve()
        rehearsal = root / ".local" / "opening" / "rehearsal-fixture"
        tree = rehearsal / "readback"
        tree.mkdir(parents=True)
        text = readiness.source()
        payload = text.encode("ascii")
        (tree / "VW_Opening.txt").write_bytes(payload)
        lines = [f"{sha256(payload).hexdigest()}  VW_Opening.txt"]
        for index in range(76):
            data = f"sample {index}".encode("ascii")
            name = f"sample-{index:02d}.bin"
            (tree / name).write_bytes(data)
            lines.append(f"{sha256(data).hexdigest()}  {name}")
        (rehearsal / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="ascii")
        package = b"rehearsal package"
        (rehearsal / "native-rehearsal.pak").write_bytes(package)
        (root / "archive.pak").write_bytes(b"mismatched copy" if mismatched_packages else package)
        body = text.split("KBSECTION\n", 1)[1].split("\nEXITSECTION", 1)[0]
        body_lines = [line.strip() for line in body.splitlines() if line.strip()]
        if mutate_body:
            body_lines[len(body_lines) // 2] += " !"
        title = '.Title("VW_Opening");'
        goal = [title, "KB", "captured", *body_lines, "trailer", "EXIT"]
        if repeat_title:
            goal.append(title)
        story = root / "prepared-story"
        story.mkdir()
        (story / "story_generated.div").write_text("\n".join(goal) + "\n", encoding="utf8")
        return root

    def test_altered_goal_body(self):
        """A captured goal whose knowledge base lines drift from source is rejected."""
        root = self.capture_fixture(mutate_body=True)
        with self.assertRaisesRegex(ValueError, "Captured knowledge base differs from source"):
            readiness.capture(root)

    def test_duplicate_goal_titles(self):
        """A capture script repeating the opening title is rejected."""
        root = self.capture_fixture(repeat_title=True)
        with self.assertRaisesRegex(ValueError, "Missing or repeated captured goal"):
            readiness.capture(root)

    def test_mismatched_packages(self):
        """Two archived packages with different digests are rejected."""
        root = self.capture_fixture(mismatched_packages=True)
        with self.assertRaisesRegex(ValueError, "Expected two matching archived packages"):
            readiness.capture(root)

    def test_missing_readback_file(self):
        """A manifest entry with no file on disk fails the readback comparison."""
        directory = self.enterContext(tempfile.TemporaryDirectory())
        folder = Path(directory).resolve()
        tree = folder / "readback"
        tree.mkdir()
        present = b"fixture"
        (tree / "sample").write_bytes(present)
        manifest = folder / "SHA256SUMS"
        ghost = sha256(b"absent").hexdigest()
        manifest.write_text(f"{sha256(present).hexdigest()}  sample\n{ghost}  ghost\n",
                            encoding="ascii")
        with self.assertRaisesRegex(ValueError, "Archived readback differs from manifest"):
            readiness.check_readback(folder)
