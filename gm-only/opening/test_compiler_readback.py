"""Synthetic text receipts only. No binary, native process or installed resources."""
from copy import deepcopy
from hashlib import sha256
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from uuid import uuid4

import compiler_readback as reader
import day_one
import visits


def record(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


class SyntheticReceipts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        cls.manifest = cls.root / "manifest.json"
        cls.receipt = cls.root / "synthetic.json"
        files = day_one.sources(visits.build)
        cls.manifest.write_bytes(files["manifest.json"])
        goal = cls.root / "Story/RawFiles/Goals/VW_All52.txt"
        goal.parent.mkdir(parents=True)
        raw = files["Story/RawFiles/Goals/VW_All52.txt"]
        goal.write_bytes(raw)
        script = raw.decode("ascii").replace("\r\n", "\n")
        kb = script.split("KBSECTION\n")[1].split("EXITSECTION")[0]
        cls.generated = 'Goal(91).Title("VW_All52");\nGoal(91) {\nINIT {}\nKB {\n' + kb + '}\nEXIT {}\n}\n'
        variables = {"_Actor": "_Var1", "_Prop": "_Var2", "_ID": "_Var3"}
        bound = re.sub(r"\b_(?:Actor|Prop|ID)\b", lambda m: variables[m[0]], script)
        cls.export = (bound
                      .replace("CharacterUsedItemTemplate(_Var1,", "CharacterUsedItemTemplate((CHARACTERGUID)_Var1,")
                      .replace(", _Var2)\nAND", ", (ITEMGUID)_Var2)\nAND"))
        cls.log = 'SetGoalTitle("VW_All52")\n0 error(s), 0 warning(s). Compilation ended.\n'
        cls.trigger = time.time_ns() - 10000000
        cls.run_id = str(uuid4())
        module = dict(name="VW52Trial", uuid="34b874c9-554b-4ffc-9142-f422a6bacfde",
                      folder="VW52Trial_34b874c9-554b-4ffc-9142-f422a6bacfde", version=268435456)
        outputs = {}
        for field, filename, data in (("generated", "generated.div", cls.generated), ("log", "Log.txt", cls.log)):
            payload = data.encode()
            (cls.root / filename).write_bytes(payload)
            outputs[field] = dict(record(payload), write_ns=cls.trigger + 2)
        # A fake digest is enough to exercise linkage. Never create or open an OSI.
        outputs["binary"] = dict(sha256="ab" * 32, bytes=123456, write_ns=cls.trigger + 3)
        (cls.root / "export.txt").write_bytes(cls.export.encode())
        cls.good = dict(kind="synthetic", run=cls.run_id, trigger_ns=cls.trigger, observed_ns=cls.trigger + 4,
                        copied_ns=cls.trigger + 5, module=module, dependencies=[module.copy()],
                        goal_sha256=sha256(raw).hexdigest(), goals=["VW_All52"], outputs=outputs,
                        export=dict(record(cls.export.encode()), from_sha256="ab" * 32))

    def verify(self, receipt):
        self.receipt.write_text(json.dumps(receipt), encoding="utf8")
        return reader.verify(self.manifest, self.receipt, self.run_id, self.trigger, synthetic=True)

    def test_cli_mode_and_identity(self):
        self.assertIn("synthetic", self.verify(self.good))
        cmd = [sys.executable, "-B", reader.__file__, str(self.manifest), str(self.receipt),
               "--run", self.run_id, "--trigger-ns", str(self.trigger)]
        for extra, expected in (([], 1), (["--synthetic"], 0), (["--synthetic", "--run", str(uuid4())], 1)):
            output = subprocess.run(cmd + extra, capture_output=True, text=True)
            self.assertEqual(output.returncode, expected, output.stderr)
            if not expected:
                self.assertIn("369 bindings, 1445 uses", output.stdout)
                self.assertIn("Binary not inspected", output.stdout)

    def test_receipt_failures(self):
        for path, bad in (
            ("module.uuid", str(uuid4())), ("module.version", 0), ("dependencies", []),
            ("dependencies", self.good["dependencies"] * 2), ("dependencies.0.folder", "old"),
            ("goals", ["VW_Opening"]), ("goals", ["VW_All52"] * 2), ("goal_sha256", "ac" * 32),
            ("trigger_ns", self.trigger - 1), ("outputs.generated.write_ns", self.trigger),
            ("outputs.binary.write_ns", self.trigger + 1), ("outputs.binary.bytes", 326),
            ("outputs.log.write_ns", self.trigger + 5), ("copied_ns", self.trigger + 2),
            ("observed_ns", time.time_ns() * 2), ("export.from_sha256", "cd" * 32),
            ("outputs.generated.sha256", "ae" * 32), ("export.bytes", 0), ("outputs", {}),
        ):
            receipt = deepcopy(self.good)
            *parts, key = path.split(".")
            target = receipt
            for part in parts:
                target = target[int(part) if part.isdigit() else part]
            target[key] = bad
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.verify(receipt)

    def test_exact_error_variable_traces(self):
        create = '>>> call CreateVariable("Error")'
        assign = '>>> call SetVariableType("Error, 4")'
        traces = (create + "\r\n" + assign + "\r\n") * 5
        script, kb = reader.source(self.manifest)

        def check(extra):
            reader.check_text(script, kb, self.generated, self.export, traces + extra + self.log)

        check("")
        check(assign + "\n" + create + "\n")
        for line in (create + " suffix", assign + " ", " " + create, '>>> call CreateVariable("Error", 1)',
                     '>>> call SetVariableType("Error, 4", 5)', '>>> call SetVariableType("Error, 5")',
                     "Warning: unresolved reference", "Error: invalid event", assign + " Warning: missing"):
            with self.subTest(line=line), self.assertRaisesRegex(reader.Rejected, "Unexpected diagnostic"):
                check(line + "\n")

    def test_semantic_changes_with_fresh_digests(self):
        g = self.generated
        declarations = [line for line in g.splitlines() if line.startswith('DB_VW_Open_Key("')]
        a, b = declarations[:2]
        blocks = g.split("\nIF\nCharacterUsedItemTemplate(")
        blocks[2], blocks[3] = blocks[3], blocks[2]
        for name, field, damaged in (
            ("generated.div", "generated", g + g),
            ("generated.div", "generated", g.replace(a, b)),
            ("generated.div", "generated", g.replace(a + "\n" + b, b + "\n" + a)),
            ("generated.div", "generated", g.replace("Goal(91) {", "Goal(92) {")),
            ("generated.div", "generated", g.replace("VW_All52", "VW_Opening")),
            ("generated.div", "generated", g.replace("CharacterIsPlayer(_Actor, 1)", "CharacterIsPlayer(_Actor, 0)", 1)),
            ("generated.div", "generated", "\nIF\nCharacterUsedItemTemplate(".join(blocks)),
            ("generated.div", "generated", g[:-18]),
            ("export.txt", "export", self.export[:-20]),
            ("export.txt", "export", self.export.replace("VW_Open_Proposed", "VW_Open_Var2osed", 1)),
            ("export.txt", "export", self.export.replace("_Var3", "_Var2", 1)),
            ("Log.txt", "log", self.log * 2),
            ("Log.txt", "log", self.log.replace("0 warning", "1 warning")),
            ("Log.txt", "log", self.log.replace("0 error", "10 error")),
            ("Log.txt", "log", "Warning: unresolved symbol\n" + self.log),
            ("Log.txt", "log", self.log.replace("VW_All52", "VeilwrightProbe")),
        ):
            file = self.root / name
            clean = file.read_bytes()
            self.assertNotEqual(damaged.encode(), clean)
            receipt = deepcopy(self.good)
            info = receipt["export"] if field == "export" else receipt["outputs"][field]
            info.update(record(damaged.encode()))
            try:
                file.write_bytes(damaged.encode())
                with self.subTest(field=field), self.assertRaises(ValueError):
                    self.verify(receipt)
            finally:
                file.write_bytes(clean)

    def test_incomplete_or_duplicate_inputs(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            json.loads('{"run":"x","run":"y"}', object_pairs_hook=reader.unique)
        invalid = self.root / "other.json"
        invalid.write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "manifest"):
            reader.source(invalid)
        with self.assertRaises(FileNotFoundError):
            reader.verify(self.manifest, self.root / "absent", self.run_id, self.trigger, synthetic=True)
        raw = self.root / "Story/RawFiles/Goals/VW_All52.txt"
        clean = raw.read_bytes()
        try:
            raw.write_bytes(clean[:-1])
            with self.assertRaisesRegex(ValueError, "raw goal"):
                reader.source(self.manifest)
        finally:
            raw.write_bytes(clean)
