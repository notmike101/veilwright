# Engineering guide

Start in the checkout root. Examples use PowerShell 7.3+, Node 24.22.1 and Python 3.12 with assertions enabled. Use only synthetic events and detached, trusted test captures. Keep private dependencies, saves, models, generated packages and logs in this checkout's ignored `.local/`. Follow the [contributor rules](../AGENTS.md) and [recovery checklist](operations.md). These procedures grant no permission to install software, change network settings or host a session.

## Pick the right check

| Task | Start here | Evidence |
| --- | --- | --- |
| Validate a batch of scenes | [Batch planner](batch.md) and [test source](../test/batch.json) | Placement paths, ordered goals and replayed quest outcomes |
| Diagnose a client report | [Receipt checker](receipts.md) | Correlation and gaps in one copied attempt |
| Check CLI state and retries | [Rehearsal](../test/rehearsal.mjs) and [runtime](runtime.md) | Local commits, conflict handling and stop behavior |
| Rebuild an editor fixture | [GM-only authoring notes](../gm-only/native.md) and [package checks](../test/story.ps1) | Static validation and exact PAK contents |
| Compare saved authoring data | [Probe](probe.md) and [preparation checker](../test/preparation.ps1) | Offline readback against matching captures |
| Check recipients or reconnect | [Bridge](bridge.md) and [save comparison](rejoin.md) | Simulated transport or declared dependencies |
| Check optional speech | [Speech contract](speech.md) and [dialogue test](../test/dialogue.py) | Local synthesis and fallback |

**Check the revision first.** The [larger builds](integration.md#current-offline-production-test) are historical observations. This public [payload](../gm-only/payload.ps1) expects 98 items and two residents on one level. Preparation checks six interaction targets and two residents. The [continuity check](../gm-only/check.py) expects 240 authored minutes per five decisions. Those figures neither reproduce the later six- and seven-encounter builds nor validate eight hours of play. GM-only links can reveal story content.

## Rehearse events and inference

```powershell
node test/rehearsal.mjs
python -B test/rejoin.py
python -B gm-only/check.py
```

Each runs independently without installed models or the game. The Node test starts [gm.mjs](../gm.mjs) in temporary directories with its own loopback mock. The Python checks exercise synthetic metadata and separate GM-only continuity and asset fixtures. For [CI parity](../.github/workflows/check.yml), run `npm ci --ignore-scripts` with the pinned packages available, then `npm run check`. Both ESLint presets apply with `--max-warnings 0`. CI runs the Node rehearsal and the three standard-library checks in `npm run test:offline` (planner, receipts and rejoin). Keep the GM-only check, optional dependencies and native tests separate.

For manual use, start with a fresh history and both `VEIL_MODEL_URL` and `VEIL_MODEL` unset.

```powershell
node gm.mjs status
node gm.mjs event '{"seq":1,"day":1,"actor":"p1","action":"inspect"}'
node gm.mjs stop
```

The working directory selects `.local/rehearsal.sqlite`. A successful event emits one JSON receipt. Identical retries suppress the cue. A crash between commit and printing can lose a displayed line. Wait for pending commands to exit and check status before `node gm.mjs resume`. The latch controls this history alone.

Only `other` can call the [optional model](runtime.md#optional-local-model). Use a verified local service with no forwarding. A private IP alone cannot establish where inference happens. The 1.5-second request accepts two authored choices and falls back to `observe` on failure. The separate [Python worker](../bridge.py) uses local CPU inference for style selection. Neither model decides progression.

## Replay the bridge and check audience

Use the [private bridge environment](bridge.md#repeat-the-rehearsal) with Lupa 2.6. Run the first test alone for silent simulation. The second also needs the [pinned CPU setup](bridge.md#repeat-with-a-real-cpu-model), verified weights and same-volume hard links.

```powershell
$bridge = '.local/bridge/venv/Scripts/python.exe'
& $bridge -B test/mailbox.py
& $bridge -B test/mailbox.py --model
```

[Mailbox tests](../test/mailbox.py) run the real [server](../story/BootstrapServer.lua), [client](../story/BootstrapClient.lua) and [counter logic](../story/Delivery.lua) with fake game bindings, clocks and playback. Expect rejection of wrong recipients, stale offers and forged acknowledgments. The model run adds timed selections and discards generated continuations. Running `bridge.py` directly arms a real mailbox. Keep it out of offline tests.

**Private delivery remains blocked.** Native notifications reached both screens. In the [silent trial](bridge.md#silent-rejoin-trial), A rejoined while B stayed connected. Requests were suppressed on reuse but no dispatch was confirmed. B's rejoin remains open. The revised handshake passed simulation only. A reserved sequence, dispatch and UI receipt indicate different stages. None proves who saw a caption. Observe both screens with distinct public markers under the [acceptance procedure](rejoin.md#acceptance-test-for-client-only-captions). Never fall back to a shared notification for a private cue.

## Compare a detached rejoin fixture

[rejoin.py](../test/rejoin.py) reads decoded UTF-8 copies. Set up a new trial with `active.lsx`, `compare/meta.lsf.lsx` and `compare/gmactivecampaignsession/meta.lsf.lsx`. For profile mode use `active.lsx` plus contemporaneous copies of `modsettings.lsx`, host first.

```powershell
$trial = '.local/trial'
python -B test/rejoin.py $trial
python -B test/rejoin.py $trial --profiles "$trial/host.lsx" "$trial/a.lsx" "$trial/b.lsx"
```

Check `$LASTEXITCODE` after each command. Zero means agreement, one a mismatch, two invalid or missing input. `--rehearse` models one missing outer dependency in memory only. Compare package hashes separately. Never edit a save to force a match. Reloading connected clients cannot establish rejoin.

## Import, package and check a native fixture

Windows requires licensed DOS2 Definitive Edition data and verified [LSLib 1.20.4 tools](probe.md#capture-a-local-fixture). Set `$data` to the absolute `DefEd/Data` directory containing `Shared.pak` and `GameMaster.pak`. The layout generators require this specific checkout-relative tools directory, including Divine.exe and StoryCompiler.exe.

```powershell
$tools = (Resolve-Path '.local/phase2/lslib/Packed/Tools').Path
$divine = Join-Path $tools 'Divine.exe'
```

**Pick one package per run.** [story.ps1](../test/story.ps1) writes a fresh `.local/story-*`. Require the broken control to fail, the restored goal to pass, and the listed package files to match extracted hashes. The last output line identifies the PAK.

| Command | Payload and scope |
| --- | --- |
| `./test/story.ps1 -DataPath $data -ToolsPath $tools -Package` | [Ordinary probe](live.md#repeat-the-static-check), metadata and raw goal |
| `./test/story.ps1 -DataPath $data -ToolsPath $tools -Package -Bridge` | Five files for Script Extender 60. The static compiler checks only the ordinary probe. Run the mailbox test too. |
| `./test/story.ps1 -DataPath $data -ToolsPath $tools -Package -Scene` | Private editor fixture below. Never include the whole workspace. |

Divine can silently produce an empty PAK when a parent of the checkout is hidden. Reject any listing mismatch. Use an authorized physical checkout outside hidden parents for packaging. Never bypass validation.

**Editor route only.** Requires Blender, official DE editor and Data DLC, matching private seed, immutable `.local/studio/initial` and editable `.local/studio/data`. A clone lacks the seed. A new editor project gets different IDs. Follow the [seed and import procedure](../gm-only/native.md#private-authoring-workspace) before rebuilding. Preserve manual edits.

```powershell
blender --background --factory-startup --python-exit-code 1 --python gm-only/scene.py -- --cards
python -B gm-only/dial.py
./gm-only/layout.ps1 -DataPath $data
```

Overlay only the printed payload and matching raw goal on a disposable working copy. The [link helper](../gm-only/links.ps1) exposes four project leaves. With backups verified and both programs closed, use `./gm-only/links.ps1 -DataPath $data -Action Attach`. In the editor regenerate and save the AI grid from its own panel, render the minimap, generate definitions and **Build & Reload**. Capture the [four preview traces](../gm-only/native.md#build-and-play-in-the-editor). Close the editor before `./gm-only/links.ps1 -DataPath $data -Action Detach`. Run `python -B gm-only/preview.py`, then package with `-Scene`. Never leave loose and packaged copies discoverable together.

**Verify preparation.** Follow [native capture](live.md#verify-native-compilation) for the ordinary probe or [bind the scene](../gm-only/native.md#package-bind-and-verify) in disposable Prepare Campaign. Copy generated `Story/` before exit and retain matching `campaign.lsf` and `active.lsf`. Bound scenes also need `GMScenes.lsf` and `LevelCache/`. Preserve timestamps.

```powershell
./test/preparation.ps1 -ToolsPath $tools -CapturePath .local/probe-capture
./test/preparation.ps1 -ToolsPath $tools -CapturePath .local/first -Scene
./test/preparation.ps1 -ToolsPath $tools -CapturePath .local/second -Scene -EarlierCapture .local/first
```

Use only the lines for the selected fixture. The [reopen check](integration.md#checking-a-saved-level-twice) requires a newer compiler log and equal scene and level hashes. It excludes runtime globals. Add `-Unbound` only to a single empty scene capture or `-Illustration` only to a bound [vignette capture](../gm-only/media.md#saved-gm-illustration). Preparation does not check the Lua bridge or prove live delivery.

For the independent [saved-scene replay](probe.md#verify-the-native-save) use four detached snapshots of the same disposable room.

```powershell
$lab = '.local/captures'
node test/probe.mjs $divine "$lab/before" "$lab/after" "$lab/storm" "$lab/native-resave"
```

This compares [probe.mjs](../probe.mjs) output against native readback and checks rejected inputs. It never tests a live event.

## Validate local speech silently

Use the separate [voice environment](speech.md#private-setup-on-windows) with Sherpa ONNX, NumPy, Kokoro weights and lexicon already present. Keep the bridge silent.

```powershell
$voice = '.local/voice/venv/Scripts/python.exe'
& $voice -B test/dialogue.py
& $voice -B test/voices.py kokoro
```

[Speech](../speech.py) accepts approved, single-line JSON requests by standard input. The [CLI test](../test/dialogue.py) checks fresh synthetic lines, WAVs, retries and subtitle fallback. Test WAVs are removed. `.local/voice/receipts.sqlite` retains IDs. The [benchmark](../test/voices.py) reports timing and digests. Add `--score` only with TinyASR. Word edits cannot measure acting or remote playback. Keep subtitles authoritative after the four-second synthesis limit. A successful Windows playback call cannot establish who heard the line.
