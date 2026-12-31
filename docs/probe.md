# A host action that changes a saved DOS2 scene

**Result on Definitive Edition 3.6.117.3735** — a second NPC added by the GM triggered a local rule. In the reloaded scene, the host saw the title **Veilwright Storm**, darker lighting and visible rain. Both characters were still present. A subsequent native save retained the expected scene and both original character identifiers.

This is a reproducible authoring test. Veilwright reads detached copies after saving and writes a candidate in a separate work directory. An operator installs that one file with the game closed and opens the room again. The test did not run a player client, observe a live event, host a lobby, load a multiplayer save or use a language model. No game binaries were modified.

## What moved between programs

| Step | Evidence or invariant |
| --- | --- |
| GM preparation | One stock room and one character, then the same character and a second one. Scene definitions match byte for byte |
| Input adapter | Reads the matching room cache. Checks the character factory, unique creator IDs, level and one-to-two change. Identity survives reordering |
| Event | `{"seq":1,"day":1,"actor":"host","action":"reinforce"}` enters [the regular CLI](runtime.md) in a new work directory. No game IDs enter the decision |
| Rule | An authored storm cue selects the captured weather preset and supplies the new scene title |
| Output adapter | Changes only the title and atmosphere. Re-reads the binary and compares the entire decoded scene resource to the expected result |
| DOS2 | After a full quit and restart, the scene card and minimap showed the new title. The map pin kept its own original label. The 3D scene showed rain |
| Readback | A new save from DOS2 matched all decoded scene regions and both character IDs. No claim about unchanged inventory or combat state |

The first successful staging took 1,018 ms including conversions and child process startup. The rule CLI reported 9 ms internally. A clean-install replay took 1,028 ms and reported 7 ms internally. Those measurements exclude game loading, file deployment, operator actions and the final native verification. There are no hosted model calls or polling loops in this path.

## Capture a local fixture

Use Windows, Node 24.22.1 and the [upstream LSLib 1.20.4 release](https://github.com/Norbyte/lslib/releases/tag/v1.20.4). The tested ExportTool archive had SHA-256 `5e02368fb8acafda9b45acba37a3f3bf507fc3d65a083a159abbeab06337190e`. Check the upstream release digest and your download before using the included Divine.exe. Keep it outside tracked files. LSLib is a separate community utility. It is not the in-game Script Extender.

1. Back up the profile and settings. Inventory the current GM campaign directories under the Definitive Edition documents folder. Use **Game Master → Prepare Campaign → Create New Campaign**. Work only with the unique new directory in `GMCampaigns`. Do not use a personal campaign, an active session cache, a player save or files supplied by strangers.
2. Place a map pin, bind a new level and select **Beach - Creek**. Keep the English default scene name **New Level**. Open the scene card under **Assets → Scenes**. Keep Peace Mode paused. Add one City Guard with **Creatures & Items**. Cancel placement and check that only one entry is in **Encounters**.
3. Use **Save Campaign**, wait until writing stops and copy the entire new campaign folder to a private directory named `before`. Make copies outside the game tree. Repeat after placing one City Ranger to obtain `after`.
4. In **Mood Panel → Atmosphere → Rain**, select **Heavy Storm**. Save again and copy to `storm`. This teaches the adapter the local preset ID without distributing game data. It can check that only atmosphere differs, but the operator must verify the selected effect by name.
5. Reset atmosphere in the Mood Panel, save and quit the game. Check that `GMScenes.lsf` returns to the same SHA-256 as the clear two-character capture. Take a final complete backup of this clear state. Use that last clear copy for `after`. Preserve all snapshots unchanged.

## Run the probe

Start in the repository root with PowerShell. Replace the first path with your verified tool location. Keep all four local snapshots under the same private parent. Use a new working directory for every attempt.

```powershell
$divine = (Resolve-Path '.local/tools/Packed/Tools/Divine.exe').Path
$probe = (Resolve-Path 'probe.mjs').Path
$lab = (Resolve-Path '.local/captures').Path
$attempt = New-Item -ItemType Directory -Path (Join-Path $lab ([guid]::NewGuid().ToString()))
Push-Location $attempt.FullName
try {
    node $probe $divine "$lab/before" "$lab/after" "$lab/storm"
    if ($LASTEXITCODE) { throw 'Do not deploy this attempt' }
    Get-FileHash .local/GMScenes.lsf
} finally {
    Pop-Location
}
```

Require exit code zero, `staged: true`, `cue: "storm"` and the expected title. The only deliverable is `.local/GMScenes.lsf` under the attempt. Diagnostic conversions and the isolated SQLite history stay under `.local/probe-*`. The tool accepts only this narrow scene layout. It uses the dos2de converter with LSJ for inspection and LSX for writing. Direct LSJ re-encoding failed on the tested converter with a number-to-string cast error. The XML substitutions require exact default field formatting and a successful independent readback.

## Verify the native save

1. With all game processes closed, recheck the exact new campaign folder and the hashes of its clear scene file and matching level cache against the backup. Stop on any mismatch. Copy the staged file to a temporary name beside that scene file, verify the copy and replace only that disposable campaign's `GMScenes.lsf` by a same-directory rename. Preserve the full clear backup elsewhere. Never edit an active campaign session or a player save.
2. Restart DOS2, reopen the disposable campaign under **Prepare Campaign**, select **Scenes** and enter the room. Verify the title, both characters, lighting and rain. The overview pin is a separate resource. Do not change weather manually during this step.
3. Use **Save Campaign** again and copy the newly written campaign to `native-resave`. Run the following check from the repository root with the same variables.

```powershell
node test/probe.mjs $divine "$lab/before" "$lab/after" "$lab/storm" "$lab/native-resave"
```

The test runs the real entry point, checks rejection of an unchanged roster, absent weather delta, scene drift and an existing output. It rebuilds the expected resource and compares it to the independently saved game data. It removes only its own temporary test directory. Keep the original native snapshots private.

## Failure and recovery

- Each converter or rule call has a five-second timeout. The probe attempts each step once. It accepts source files up to 1 MiB and checks converted file sizes against 8 MiB before reading them. This is a limit for a tiny developer fixture, not a sandbox for untrusted input.
- A failed probe has no automatic link to DOS2. Leave the attempt alone and start in a fresh directory after checking the cause. Ignore any partial output after a crash. An existing staged file blocks another run there. A fresh build starts its own history and has no authority to award anything to a player.
- If a reload fails, quit the game, preserve the failed test folder separately and restore the complete clear backup of that disposable campaign. Never merge caches from different saves. Compare profile settings against the preflight backup and archive only work created by this test.
- During the observed test the temporary game settings and changed profile files were restored. All 11 original files matched both backups. The three pre-existing campaigns retained their 178 files, sizes and modification times. The new campaign and its active-session copy were archived outside the game tree.

## Next live test

There was no verified isolated LAN or second disposable profile in this run. [Larian's two-instance procedure](https://forums.larian.com/ubbthreads.php?Number=675903&ubb=showflat) uses distinct profiles and LAN access. Verify a local-only environment before opening any lobby. Start with an unmodified GM host and one local adventurer. Confirm a host cue on the adventurer screen, then use [a small DE story goal](integration.md#build-a-disposable-room) to catch one prop interaction and target one reply. Repeat after saving and reconnecting. Do not infer delivery from the host's UI. File staging belongs in preparation, never in the live event loop.
