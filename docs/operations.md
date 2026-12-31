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
