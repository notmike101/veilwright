# Veilwright

> **Explore [Across the Istra Sound](world/README.md)**, the standalone world sourcebook and atlas. Everything in the reader’s guide is player-facing. [Referee guide · GM only, spoilers](gm-only/world/README.md).

An experimental local Game Master for two people playing **Divinity: Original Sin 2 — Definitive Edition**. The goal is an original campaign with playable maps, spoken dialogue, and choices that change later sessions.

**Live GM test passed with one adventurer.** In two local DOS2 windows, a player opened a chest placed by the GM. The host's [Osiris rule](story/VeilwrightProbe.txt) immediately displayed a matching notification on the player client. No duplicate appeared on reuse or when opening a different chest after a synchronized save reload. [Test procedure, evidence and limits](docs/live.md#live-test-record).

**One adventurer [disconnected and rejoined](docs/bridge.md#silent-rejoin-trial) while the other stayed connected.** The returning player regained the same character. Repeating an action after rejoin and again after a connected reload left the worker idle. The second player could still trigger a fresh decision. Three local CPU selections took 156–172 ms. No microphone or paid API was used.

**Private dialogue is blocked.** An earlier [native notification](docs/bridge.md#two-adventurers) appeared on both screens. The replacement [client-only path](docs/bridge.md#client-only-captions) timed out before dispatch in all three live attempts. A revised build passes simulated tests only. Local Windows speech playback succeeded previously. Remote audio, improvised dialogue and second-client rejoin remain open. No playable campaign or installer is included. Players can stay here and in [the player guide](docs/players.md). The public `gm-only/` directory contains spoilers.

**The campaign target is 24 hours of actual play across three eight-hour days.** The private GM scripts cover 60 sections and 15 major decisions. Six optional outlines sit outside that budget. [Seven short encounter prototypes](docs/integration.md#current-offline-production-test) now run on one native level. DOS2 saved and reopened the six-encounter build in solo GM preparation with all 16 interaction targets and five NPCs intact. A separate seven-encounter editor run took 4 minutes 45 seconds including automation overhead. Two-player pacing and full-session saves still need testing. New story material stays local.

## Try it in under a minute

Use Node.js 24.22.1, the tested version. Open a terminal at the project root and run

```sh
node test/rehearsal.mjs
```

No package install, game, account, model or microphone is required. The test plays through three simulated sessions in a temporary directory, starts a loopback-only fake model for failure tests, then removes its own temporary files. Expect two timing lines and a successful exit.

Watch for **Day two recalled the bypass**. One simulated player found another route. A different player saw the consequence on the next day after a process restart. This small test exercises the reason for keeping a world history outside model prompts.

## Rehearsal map

![A miniature gate leads by two bridges through either a colonnade or a grove to the far pavilion.](assets/overview.png)

This original tabletop model is a [test image for the GM overview](docs/integration.md#overview-rehearsal). It is separate from campaign locations. The three-dimensional source can be rebuilt in Blender. The stock pin tool worked in DOS2. Importing this particular board remains untested.

## What runs today

| Capability | Evidence |
| --- | --- |
| Inspect, bypass and remember actions | Tested through the command line, including fresh processes |
| Reject conflicting or out-of-order actions, stop and resume | Tested with replay, racing writers and a pending model call |
| Reply without spending hosted tokens | Default offline rules. Optional model selects one of two hints |
| Generate speech on demand | [Two local voices and subtitle fallback](docs/speech.md) verified from the CLI. One desktop playback call after a game event. No remote delivery yet |
| Prepare and reload a GM scene | Verified on DE 3.6.117.3735 with a stock level and the [detached file probe](docs/probe.md) |
| Build a custom level and test choices | [Four editor runs and two package revisions](docs/integration.md#custom-level-checkpoint) in solo preparation. Live multiplayer still pending |
| Package and compile a native event rule | [Verified in Prepare Campaign](docs/live.md#verify-native-compilation). Also verified at live startup |
| Respond to a live player action and reload a native save | [One controlled adventurer, two local instances](docs/live.md#live-test-record) |
| Choose a cue in a separate CPU process | [One rejoin and a connected reload](docs/bridge.md#silent-rejoin-trial) with extender 60. Private subtitles failed |
| Run automated encounters and deliver player audio | Integration work remains |

## Read next

- [Engineering guide](docs/engineering.md) maps the offline batch planner, receipt checks and native workflows to their test evidence.
- [Development checks](docs/operations.md#javascript-checks) explains the clean install, both ESLint presets, JSDoc and CI.
- [Players and hosts](docs/players.md) explains roles and what to expect.
- [Runtime and event protocol](docs/runtime.md) covers examples, validated actions, local model setup and limits.
- [Game and editor guide](docs/integration.md) covers the official editor, GM scripting, maps, sound and the first two-instance test.
- [Test evidence and recovery](docs/operations.md) covers measurements, stop controls, safe saves, rollback and publication.

This is an independent project. Bring your own game installation. Keep saves, logs, credentials, third-party assets and locally generated test audio outside the public source tree.
