# Veilwright

**[Start with Across the Istra Sound](world/README.md)**, the original setting sourcebook and atlas. The guide is safe for players in Table Year 410. Playing in an earlier year? Open only your [traveller’s sheet by place and year](world/sheets.md). The modern atlas and histories reveal what happens later. For the current campaign, read [what to expect at the table](docs/players.md).

**For human referees · [Current campaign design](gm-only/README.md#current-campaign-design) contains major spoilers.** The complete working tabletop edition is published here. It gives a referee the manuscript, alternate routes, encounter notes and continuity checks for two adventurers. The plan budgets three eight-hour days. **24 hours is a design target.** A full timed playthrough is still needed.

## DOS2 development status

There is **no installable Divinity: Original Sin 2 — Definitive Edition campaign yet**. We’re adapting the tabletop edition to Game Master mode. The opening environment loaded in solo GM preparation, and a controlled actor’s position survived a save and reload. The first package omitted the quest rules. With the corrected package, the game compiled all 422 authored lines both on campaign creation and after a preparation reload. Two-player movement, live quest progression, save continuity during play and actual duration remain unverified.

### Earlier technical rehearsals

These separate test fixtures exercise individual features. Their results do not measure campaign playtime.

- [Native GM event](docs/live.md#live-test-record) · In two local DOS2 windows, a player opened a test chest. A host rule displayed a matching notification. Reuse after a synchronized save reload produced no duplicate.
- [Two local adventurers](docs/bridge.md#silent-rejoin-trial) · One disconnected and regained the same character. The other could trigger a fresh decision. Three local CPU selections took 156–172 ms without a microphone or paid API.
- [Private captions](docs/bridge.md#client-only-captions) · Private dialogue stays disabled. An earlier notification reached both screens. The replacement timed out before dispatch in all three live attempts. Its revision has passed simulations only. Remote audio and improvised dialogue remain unverified.
- [Native encounter prototypes](docs/integration.md#current-offline-production-test) · DOS2 reopened a six-encounter preparation save. A separate seven-encounter editor run took 4 minutes 45 seconds including automation.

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
