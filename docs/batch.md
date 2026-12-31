# Offline scene and quest batches

Use [batch.py](../batch.py) to check the bindings and consequences of multiple levels together, before opening an editor. Inputs are authored data. Outputs are a reviewable build plan, candidate Osiris source and a reconstruction of shared quest state. It does not write files, invoke the game, open the bridge, call a model or consume paid gameplay tokens.

## Reproduce the example

From the checkout root with Python 3.12 and no additional packages, run

```powershell
python -B batch.py plan test/batch.json
python -B batch.py goal test/batch.json
python -B batch.py replay test/batch.json test/trace.json
python -B test/batch.py
```

The [synthetic source](../test/batch.json) describes two levels, six placements, five quests and six triggers. The first command prints JSON with module-relative paths and dependencies before dependents. The second prints one ASCII goal with LF endings. The [trace](../test/trace.json) has seven numbered observations plus an exact retry. The four applied events have sequence numbers 2, 3, 6 and 7. The early action, competing selection, unavailable route and retry do not change state. The last command also tests the opposite selection, malformed input and byte equality after reordering. Run `npm run test:offline` to include client receipts and rejoin metadata.

A failed command exits 2 with a diagnostic on stderr and no partial output. Check the exit code before using stdout. To capture a candidate without overwriting a previous file, choose a fresh ignored path. This Python example preserves the exact bytes even on older PowerShell versions.

```python
from pathlib import Path
import subprocess
import sys

candidate = subprocess.check_output([sys.executable, "-B", "batch.py", "goal", "test/batch.json"])
path = Path(".local/review/VW_Batch.txt")
path.parent.mkdir(parents=True, exist_ok=True)
with path.open("xb") as output:
    output.write(candidate)
```

## Version 1 contract

Use one UTF-8 JSON file per batch, at most 1 MiB. Unknown fields and duplicate keys are errors. All object, quest and trigger IDs share a namespace. An ID or outcome is 1–32 lowercase ASCII letters, digits or single internal underscores, starting with a letter. Outcome labels may repeat. There is no expression, command, path or dialogue field.

| Object | Required fields and limits |
| --- | --- |
| Batch | Integer `version` equal to 1 and `scenes` with 1–128 entries. |
| Scene | Unique `level` matching `VW_[A-Z][A-Z0-9_]{0,27}`, `actors`, `items` and 1–256 `quests`. Maximum 512 quests in the batch. |
| Actors and items | Each is a map from ID to a unique nonzero lower-case hyphenated UUID. Use the placed instance ID, never the root template ID. Empty maps are valid. |
| Quest | `id`, `requires` and 1–32 `triggers`. The first eligible trigger completes the quest for both participants. |
| Prerequisites | A map from up to 16 quest IDs across any level to one required outcome each. `"*"` accepts any completed outcome. All must hold. An empty map enables the quest immediately. |
| Trigger | `id`, `event`, `target` and `outcome`. Use `see` for a local actor or `use` for a local item. An event and target pair can have only one binding. |

Missing prerequisites, loops, impossible combinations inherited through multiple parents and unknown results are errors. A choice can unlock exclusive children and an independent shared follow-up. In the example `return` requires a selection, so either branch may use it without completing its optional child. The validator can prove logical compatibility under these rules. It cannot prove a route is navigable, a target is still present or an earlier sight event will fire again.

## Replay and recovery

The plan's `revision` is SHA-256 of the sorted, two-space-indented ASCII JSON plan with a final LF before the revision field is added. It identifies the planned data, not a signed log or a compiled package. Save the revision with a detached test trace. Use the source revision and separate goal and package hashes for a native build.

A trace contains exactly `revision` and `events`. Each of 1–8192 observations contains exactly `seq` (integer starting at 1), `player` (`p1` or `p2`), `level`, `event` and `target`. Supply only already qualified, bound observations from the synthetic host. Neither a client nor a model supplies an outcome. Replaying the complete trace from scratch yields `facts` keyed by quest, the last unique `seq` and an `applied` list with sequence, player and trigger. Each qualifying result is permanent for that replay. Blocked observations advance the sequence without being queued. Gaps, changed retries, unknown bindings and revision mismatches fail closed. Preserve the original trace and investigate a mismatch before regenerating anything.

This is a pure reference calculation. It does not authenticate players or reconcile with a live save. The [Node rehearsal](runtime.md) and [Lua mailbox](bridge.md) have their own event formats and stores. Do not feed these JSON files to either.

## Native handoff

The plan lists required `Levels/<level>/Characters/<uuid>.lsf` and `Levels/<level>/Items/<uuid>.lsf` files relative to a single module. The candidate belongs at `Story/RawFiles/Goals/VW_Batch.txt` in a future disposable build. Its rules use `CharacterSawCharacter` or `CharacterUsedItem`, filter controlled living adventurers, match the exact placed UUID and test global flags. Each completion sets `VWQ_R_<quest>__<outcome>` followed by `VWQ_D_<quest>`. Reserve these names across the entire module. Do not combine separate batches that reuse IDs or carry flags to a changed revision without a migration check.

The candidate contains no notification or private text. Global flags are shared. No terrain, travel, AI grid, dialogue or player-specific presentation is generated. Sight is an event, so test a second approach when a prerequisite becomes true after first sight. Validate each mapped item actually generates a use event.

**Native acceptance is pending.** The existing [payload builder](../gm-only/payload.ps1) and [package test](../test/story.ps1) target a specific older fixture and goal. Neither consumes this output. Before enabling a new batch, match planned UUIDs to real placements and inventory the remaining editor dependencies separately. Adapt the package allowlist and broken-goal control to the batch. Compile, extract and compare the goal and all selected files. Follow the [native verification guide](engineering.md#import-package-and-check-a-native-fixture), then compare both routes against the replay after save and reload in a separately authorized test. The Python checks alone establish no native compatibility or measured playtime.
