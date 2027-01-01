# Testing, limits and recovery

## JavaScript checks

Use Node 24.22.1, npm and Python 3.12 as `python` on PATH with assertions enabled. From the repository root run

```sh
npm ci --ignore-scripts
npm run check
```

The lockfile pins the development tools. Both `@notmike101/eslint-config-js` and `@notmike101/eslint-config-jsdoc` apply to all JavaScript including tests and the config itself. Use named JSDoc types for records. `npm run lint` runs `eslint . --max-warnings 0`. Any warning fails the check. The only project-specific exclusion is the private scratch directory `.local/`. Keep all authored JavaScript outside it.

ESLint 9.39.5 satisfies the shared presets and the declared peer range of eslint-plugin-import 2.32.0. npm marks this ESLint version unsupported. Recheck that plugin's peer range before upgrading the set. The runtime itself uses only Node built-ins.

The read-only GitHub Actions job runs lint, the synthetic Node rehearsal and `npm run test:offline` on pushes and pull requests. The offline tests use only the Python standard library for [batch plans and branching](batch.md), [receipt correlation](receipts.md) and [rejoin metadata](rejoin.md). It never needs game data, player inputs or a live inference service. The [native regression test](probe.md#verify-the-native-save) runs separately with private, locally captured files. A green CI run alone cannot verify DOS2.

## Repeat the checks

Run the [mailbox rehearsal](bridge.md#repeat-the-rehearsal) locally with Lua 5.4 bindings and a mock worker. Both this check and the CPU model test are separate from JavaScript CI.

Run `node test/rehearsal.mjs` from the repository root. Every action starts the real CLI in a separate process. The test uses a unique temporary directory and clears the optional model configuration for its child processes. A mock HTTP listener binds only to loopback. No DOS2 install is required.

For a separate, silent Windows speech check, use Windows PowerShell 5.1 from the project root.

```powershell
powershell.exe -NoProfile -NonInteractive -File .\voice.ps1
```

The script writes or replaces only `.local/voice-test.wav`. It uses the default installed Windows desktop voice and checks the WAV header and minimum length. It does not play sound or open a microphone. If the speech engine is unavailable, use the text cues and check installed desktop voices in a normal interactive Windows account. Keep speech test files local. Use only original voices or voices licensed for the intended distribution.

## Initial evidence

These are the original baseline measurements. Later tests cover [scene preparation](probe.md), [live GM notification and save reload](live.md#live-test-record) and [local on-demand speech](speech.md).

| Check | Result | Limits |
| --- | --- | --- |
| Installed game | DE 3.6.117.3735 launched. Game Master showed Prepare Campaign, Play Campaign and Load. The game exited | No lobby, mod installation or save load |
| Profile safety | Preflight backup, postflight file comparison and profile-index restoration. Original profile contents verified | No multiplayer rollback tested |
| Rehearsal | Six offline events took 298 ms total in one run, including process launches | Synthetic actions. Timing varies |
| Delayed model | Local mock triggered an authored fallback in 1,514 ms | No throughput claim for a real model |
| Persistence | A choice on day one changed day two after a process restart. Day three closed once under duplicate delivery | SQLite history only |
| Failure cases | Conflicts, gaps, stale day, invalid actor/action, stopped state, invalid reply, timeout, concurrent retries and stop during inference exercised | No reliable game delivery yet |
| Windows speech | A 3.52 s mono PCM WAV at 22,050 Hz rendered in 153 ms in one run. Signal present | File check only. No player playback or quality judgment |

No paid model service is called by the rehearsal. Development time, inference electricity, game licensing and potential asset production are separate costs. The test durations are sample measurements, not guaranteed budgets.

## Operator controls

- Run `node gm.mjs status` in the same working directory to see the next session, latest accepted sequence, counters and stop state.
- Run `node gm.mjs stop` to latch the rehearsal off. Wait for outstanding commands to exit. A stopped command returns an error. The game, if running separately, continues.
- Inspect status and the last accepted sequence before `node gm.mjs resume`. This clears the stop latch. It does not roll back state or reopen a finished rehearsal.
- A checkpoint mismatch means the event sequence or day disagrees with the database. Verify the working directory. Never change sequence numbers simply to force acceptance.
- If SQLite is locked, stop other writers and retry the original input. If storage is corrupt or full, stop, preserve the database and any companion files together after processes exit, then recover into a new directory from a known-good copy. Avoid active databases in sync folders.

## Before allocating a native trial

For a migrated checkout, first record the absolute working directory and verify every worktree pointer, source root, interpreter, tool, cache, temporary directory and output destination against the current local volume. Reject stale absolute destinations, including paths embedded inside old recovery manifests. Preserve the original manifest byte for byte. Compare a separate, reviewed inventory by root role and relative path against current hashes before trusting it. Never follow a historical path to another drive.

On a single C volume, count the project, game, editor, profiles, staging, archives and recovery writes together. Measure actual free bytes again before the run. The size of a retained backup is neither the peak write estimate nor permission to create a second copy. Offline source checks allocate zero native staging, native archive and native restoration bytes. Their dependencies, caches and temporary ledgers still use space. A native run needs fresh measured bounds in all three categories.

Work privately, with the editor, game and sync writers idle. Resolve each destination including junction targets first. The mounted project leaves consume space on the backing volume. Account separately for the installation, Documents, temporary build space, profiles, caches, archives and restore staging. Neither spare room on another volume nor expected cleanup counts towards recovery.

1. Pin a retained recovery manifest and its SHA-256 from the previous successful rollback. Verify the retained originals against it. Check the live game and editor file versions **and** executable hashes. Rebuild the entire live manifest from the same roots and compare paths and hashes, including profiles, settings, saves and dependencies. Stop on extra, missing or changed files, links, unreadable paths, a different version or a missing restore source. A new legitimate save needs a newly reviewed baseline. Never revert it to make the comparison pass.
2. Before writing anything, budget each physical destination once in integer bytes. Include the maximum simultaneous unpacked build, mutable snapshots, temporary copies, journal and cache growth under staging. Add worst-case archive copies and enough room for verified replacement files alongside their originals. Include allocation overhead and other concurrent writers. Unknown sizes or shared backing capacity mean stop. Use a separate reserve for the backing store if using a virtual volume.
3. For direct local drive roots run the following in PowerShell 7 once per volume, supplying the three measured upper bounds. Record the output with UTC time in the private trial report. A missing row, unresolved mount, failed check or unknown figure blocks the run. Leave at least 3 GiB after peak, preferably 8 GiB. Do not count existing retained backups again.

```powershell
function Measure-VeilwrightReserve($Root, $Stage, $Archive, $Restore) {
    if ($Root -notmatch '^[A-Za-z]:\\$') { throw 'Use a verified local drive root' }
    foreach ($n in @($Stage, $Archive, $Restore)) {
        if (($n -isnot [int] -and $n -isnot [long]) -or $n -lt 0) { throw 'Unknown allocation' }
    }
    $free = [IO.DriveInfo]::new($Root).AvailableFreeSpace
    $peak = [decimal]$Stage + $Archive + $Restore
    $margin = $free - $peak
    [pscustomobject]@{
        UTC = [datetime]::UtcNow.ToString('o')
        Root = $Root
        Free = $free
        Staging = $Stage
        Archives = $Archive
        Restoration = $Restore
        Peak = $peak
        PostPeakMargin = $margin
    }
    if ($margin -lt 3GB) { throw 'Insufficient recovery reserve' }
    if ($margin -lt 8GB) { Write-Warning 'Below preferred reserve' }
}
```

4. Only after all checks pass, snapshot just the mutable test targets and current profiles and settings into a fresh private directory. Hash each copy. Reuse the verified immutable baseline read-only. Preserve every remaining verified recovery set. Never start a full-copy backup automatically. Recheck free bytes before staging, build, package, launch, archive and restore with the remaining allocations. Record the minimum sampled free bytes per volume and the sample times. Label unobserved intervals explicitly. Two endpoint readings cannot establish a continuous low-water mark.
5. Stop new work if headroom falls short. Preserve the rollback window. Close writers, archive only attributable deltas, restore only known test mutations from verified copies and compare the entire inventory again. If an unexpected newer file appears, preserve both versions and investigate before replacing anything. Verify links, processes and both firewall policy stores independently. Keep manifests and reports private.

## Single-volume rollback budget

Sample free bytes throughout the source gate. Volume-wide differences include unrelated writes and can miss allocations between samples. They cannot set the native budget.

This opening rehearsal example rounds each file to 4,096-byte clusters. Replace these figures with current measured bounds before scheduling a native run.

| Allocation | Illustrative bytes | Basis |
| --- | ---: | --- |
| Staging | 1,361,559,552 | Input tree 560,492,544 plus trial output 211,906,560 plus a conservative 589,160,448 allowance for mutable document and editor copies |
| Archive | 24,285,184 | One additional input ZIP |
| Replacement workspace | 4,516,081,664 | Room for every recoverable file alongside its target without creating another backup |
| Simultaneous subtotal | 5,901,926,400 | Before cache growth, additional evidence archives, other writers and filesystem overhead |

This is a planning scenario. Count a retained file again only when another copy will coexist. Unknown cache growth, missing snapshots or unverified payloads block launch. Never extrapolate a whole campaign by multiplying the opening footprint.

Complete hashing before isolation. Measure restoration and verification separately. The prior trial used 36 minutes of automatic protection with a hard limit of 45 minutes from first mutation. Begin cleanup by minute 25 or earlier if closing, restoration, full rehash and independent checks need more than the remaining eleven minutes. Use the earlier deadline. Never extend a guard to complete a test.

## Two-seat transport boundary

The [direct connection preflight](live.md) can reject unsafe configurations. It cannot prove runtime isolation. The historical LAN procedure is outside loopback-only scope. Use offline paired decisions and separately authorized standalone preparation for host-side checks. Neither establishes client isolation or simultaneous occupancy.

An actual pair needs a supported GM direct-IP mode with platform transport absent, no LAN discovery, no saved destination or relay, and verified loopback-only traffic in both directions for all three processes. Prove containment independently before hosting. A hidden listing, an inbound-only rule and a loopback destination are insufficient. If the runtime enables P2P or containment cannot be established, stop before a lobby. Even a separately authorized isolated lab needs a supported connection method and the same evidence. Never substitute a server ID.

## Native save plan

The game owns the actual characters, inventory, combat and geometry. The external GM owns only story facts and delivery history. Prove the following procedure in disposable saves before real play.

1. Stop new decisions, wait for outstanding effects and check both clients agree. Save into a new native slot. Keep the previous slot.
2. Record a private checkpoint with the save identity, add-on versions, campaign branch and last acknowledged event. Close the writer and copy the matching database alongside the save backup. Verify both copies.
3. Reload into a test profile and compare the game marker to the checkpoint before accepting input. A mismatch stops automation. If the party chooses an older save, make a new branch from its matching checkpoint. Never apply future knowledge to an earlier save.
4. If a crash leaves the result of an action uncertain, inspect the actual game state before retrying. Never grant a reward twice. Keep a paired fallback save from each session boundary.

The availability and persistence of a suitable native marker still need testing. The rehearsal's day and sequence are insufficient to identify a real save.

## Publication checklist

This is a public repository. Only publish authored source, documentation, synthetic tests and original assets with known rights. Inspect every staged path and diff, including metadata embedded in media. Keep game archives, third-party mods, executable tools, models, private endpoints, player data, recordings, credentials and local backups out of history. The root ignore list is deliberately narrow. Extend it for individual new source formats after review.

Separate campaign spoilers under `gm-only/`. The label warns readers and provides no access control. Keep titles, filenames, change summaries and player packages free of undiscovered material where possible. Verify the pushed revision matches the audited local commit after each milestone.
