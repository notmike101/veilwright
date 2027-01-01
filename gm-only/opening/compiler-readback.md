# GM only · Expanded candidate compiler evidence

The [expanded course](visits.md) has a dedicated offline verifier. It reads a source manifest, its sibling raw goal and detached UTF-8 text evidence. It never loads a binary or runs a native tool. Run with Python 3.12 from the repository root.

```powershell
python -B gm-only/opening/compiler_readback.py $manifest $receipt --run $run --trigger-ns $trigger
python -B -m unittest discover -s gm-only/opening -p test_compiler_readback.py
```

Use the independent trial record for the random UUID and UTC Unix nanosecond trigger. Record them **before** requesting a fresh compile. Never derive them from the receipt being tested. Exit 0 means consistent detached text and receipt data only. Exit 1 rejects the capture. Require an independent operator check of the real module, binary, timestamps and capture process. A self-reported hash cannot authenticate a binary or prove a launch.

## Capture contract for a separately authorized trial

Keep everything in a new private directory. Record file identity, length, last-write time and SHA-256 at the original location before copying while the writer is open. Require stable files and completed compilation. Recheck after copy and reject a change or reused output. Filesystem times on detached copies have no authority. Preserve all bytes, including line endings.

- `generated.div` is the complete freshly generated story text with exactly one target title and matching numeric goal block. Leave stock goals in place.
- `Log.txt` is the complete single compilation log. Require the target title and a single clean summary. The known empty debug footer is accepted. Do not splice logs or remove warnings.
- `export.txt` is a separate MakeScript export of the complete target goal from the freshly read binary, including the header and exit. Adapt the reader procedure in native.ps1 during the authorized trial. Enumerate all matching goals first. Never substitute the raw input or generated text.
- `receipt.json` contains the fields below. The example is a schema sketch with placeholder values, not a passing capture. File names are fixed relative to the receipt. SHA-256 values are lowercase hex. Integers are exact, without floating-point conversion.

```json
{
  "kind": "detached",
  "run": "<independently recorded UUID>",
  "trigger_ns": 0,
  "observed_ns": 0,
  "copied_ns": 0,
  "module": {
    "name": "VW52Trial",
    "uuid": "34b874c9-554b-4ffc-9142-f422a6bacfde",
    "folder": "VW52Trial_34b874c9-554b-4ffc-9142-f422a6bacfde",
    "version": 268435456
  },
  "dependencies": ["<replace with the actual matching dependency object>"],
  "goals": ["VW_All52"],
  "goal_sha256": "b1cca183cf3bd4d568fd98008c592f70bcfa760dc862fe5f2de1a7146ab17ba8",
  "outputs": {
    "generated": {"write_ns": 0, "bytes": 0, "sha256": "..."},
    "binary": {"write_ns": 0, "bytes": 0, "sha256": "..."},
    "log": {"write_ns": 0, "bytes": 0, "sha256": "..."}
  },
  "export": {"from_sha256": "...", "bytes": 0, "sha256": "..."}
}
```

Read module identity from the actual module metadata. Collect every matching trial dependency from the resolved compile input list, or the matching campaign and session metadata if available. Require exactly one, with the same four fields as module. Do not manufacture a dependency by copying the expected identity. If the editor cannot supply that evidence, retain the partial capture and leave acceptance blocked. The goals array contains every matching target from binary enumeration. The export's from_sha256 identifies the exact binary used by that reader.

Each original output must have been written strictly after trigger and at or before observation. Binary time cannot precede generated text. Copy completion follows observation. A missing value, future time or ambiguous timestamp fails closed. Synthetic tests use a different kind and require the explicit --synthetic switch. They exercise the real candidate bytes with simulated captures. They do not measure engine capacity.

## Comparison rules

The verifier pins the manifest and goal separately from the receipt. It normalizes CRLF to LF, strips horizontal line indentation and trailing spaces, discards blank lines and joins remaining lines with LF without a terminal newline. The KB excludes section markers. The binding block comprises the 369 ordered declarations following the registration procedure. The rules block contains every remaining KB line, including all 1,445 uses. The complete KB includes initialization events and the procedure. Their expected hashes live in compiler_readback.py. Only the exported script allows the known compiler variable spellings outside quoted strings. No sorting, case folding, event substitution or removal of unknown lines is permitted.

The tests recompute receipt digests after changing rule order, binding identity, guards, variable names and log diagnostics. The earlier opening and probe validators cannot certify this edition. A successful comparison does not establish physical item resolution, runtime delivery, saves or multiplayer behavior.
