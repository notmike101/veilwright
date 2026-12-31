# Veilwright

An experimental local Game Master for two people playing **Divinity: Original Sin 2 — Definitive Edition**. The goal is an original campaign with playable maps, spoken dialogue, and choices that change later sessions.

**Current milestone · a scene changed in DOS2.** In a disposable Game Master campaign, Veilwright detected an added character in two saved snapshots. Its offline rule staged a storm. After a supervised file swap and restart, the host displayed the new scene title and rain with both characters present. DOS2 saved the result again. [Read the test record](docs/probe.md).

This works in **Prepare Campaign**. Live player events, automatic delivery during play and multiplayer saves remain untested. No playable campaign or installer is included. Players can stay on this page and in [the player guide](docs/players.md). The `gm-only/` directory is public and reserved for spoilers.

**Live integration progress.** A [native Osiris rule](docs/live.md) for a player-triggered notification now passes a static check against the installed DE story definitions. A deliberately untargeted variant fails. Building a usable package and confirming delivery in a local session remain open.

## Try it in under a minute

Use Node.js 24.22.1, the tested version. Open a terminal at the project root and run

```sh
node test/rehearsal.mjs
```

No package install, game, account, model or microphone is required. The test plays through three simulated sessions in a temporary directory, starts a loopback-only fake model for failure tests, then removes its own temporary files. Expect two timing lines and a successful exit.

Watch for **Day two recalled the bypass**. One simulated player found another route. A different player saw the consequence on the next day after a process restart. This small test exercises the reason for keeping a world history outside model prompts.

## Rehearsal map

![A miniature gate leads by two bridges through either a colonnade or a grove to the far pavilion.](assets/overview.png)

This original tabletop model is a [test image for the GM overview](docs/integration.md#overview-rehearsal). It is separate from campaign locations. The three-dimensional source can be rebuilt in Blender. The stock pin tool worked in DOS2. Importing this board and building playable terrain still require verification.

## What runs today

| Capability | Evidence |
| --- | --- |
| Inspect, bypass and remember actions | Tested through the command line, including fresh processes |
| Reject conflicting or out-of-order actions, stop and resume | Tested with replay, racing writers and a pending model call |
| Reply without spending hosted tokens | Default offline rules. Optional model selects one of two hints |
| Generate speech without a microphone | Separate Windows WAV test, local file only |
| Prepare and reload a GM scene | Verified on DE 3.6.117.3735 with a stock level and the [detached file probe](docs/probe.md) |
| Check native event and addressed notification signatures | Tested with the [local story check](docs/live.md#repeat-the-static-check). No live delivery yet |
| Observe players in DOS2, run encounters, deliver audio on another client, resume a native save | Integration work remains |

## Read next

- [Development checks](docs/operations.md#javascript-checks) explains the clean install, both ESLint presets, JSDoc and CI.
- [Players and hosts](docs/players.md) explains roles and what to expect.
- [Runtime and event protocol](docs/runtime.md) covers examples, validated actions, local model setup and limits.
- [Game and editor guide](docs/integration.md) covers the official editor, GM scripting, maps, sound and the first two-instance test.
- [Test evidence and recovery](docs/operations.md) covers measurements, stop controls, safe saves, rollback and publication.

This is an independent project. Bring your own game installation. Keep saves, logs, credentials, third-party assets and locally generated test audio outside the public source tree.
