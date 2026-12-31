# Veilwright

An experimental local Game Master for two people playing **Divinity: Original Sin 2 — Definitive Edition**. The goal is an original campaign with playable maps, spoken dialogue, and choices that change later sessions.

**Live GM test passed with one adventurer.** In two local DOS2 windows, a player opened a chest placed by the GM. The host's [Osiris rule](story/VeilwrightProbe.txt) immediately displayed a matching notification on the player client. No duplicate appeared on reuse or when opening a different chest after a synchronized save reload. [Test procedure, evidence and limits](docs/live.md#live-test-record).

**Two local adventurers completed a [connected reload](docs/bridge.md#two-adventurers).** A CPU model selected between two authored cues in 157 and 141 ms. Repeating the first character's action after reload produced no duplicate. The other character could still trigger a fresh response. Both screens showed that second subtitle, so all native notifications must be safe for the whole party. One on-demand voice completed a local Windows playback call. Remote audio, private delivery, improvised dialogue and reconnect remain open. No microphone or paid API was used.

The replacement [client-only caption path](docs/bridge.md#client-only-captions) passed an offline test with two simulated clients. It still needs live verification. No playable campaign or installer is included. Players can stay here and in [the player guide](docs/players.md). The public `gm-only/` directory contains spoilers.

The first production pass covers 15 main scenes and six optional encounters over three planned sessions. Two connected encounters now run on one level in the official editor. The game opened and saved both in solo preparation mode. All six interaction targets and two NPCs kept their IDs. The scene card and GM map now show the rendered terrain. The GM also saved an original illustration with a test caption. Player presentation and multiplayer progression remain unverified. The 12–18 hour budget is a design estimate. Most scenes still need implementation, and the campaign needs timed two-player playtests.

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
| Choose a cue in a separate CPU process | [Two adventurers across a connected reload](docs/bridge.md#two-adventurers) with extender 60. Private subtitles failed. Rejoin still open |
| Run automated encounters and deliver player audio | Integration work remains |

## Read next

- [Development checks](docs/operations.md#javascript-checks) explains the clean install, both ESLint presets, JSDoc and CI.
- [Players and hosts](docs/players.md) explains roles and what to expect.
- [Runtime and event protocol](docs/runtime.md) covers examples, validated actions, local model setup and limits.
- [Game and editor guide](docs/integration.md) covers the official editor, GM scripting, maps, sound and the first two-instance test.
- [Test evidence and recovery](docs/operations.md) covers measurements, stop controls, safe saves, rollback and publication.

This is an independent project. Bring your own game installation. Keep saves, logs, credentials, third-party assets and locally generated test audio outside the public source tree.
