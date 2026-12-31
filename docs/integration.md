# From a rehearsal to a DOS2 Game Master

The [offline preparation test](probe.md) passed in an actual GM scene. A separate [source-built probe](live.md#verify-native-compilation) compiled inside a fresh GM preparation campaign. A [live test](live.md#live-test-record) then confirmed an automatic host response on the adventurer client and a synchronized save reload.

## Checking a saved level twice

Keep the test offline in **Game Master → Prepare Campaign**. Use a dedicated disposable campaign, a fresh level cache and a single verified copy of the package. Store two separate captures outside the game’s discovery paths. Include the saved campaign metadata as `campaign.lsf`, active session metadata as `active.lsf`, `GMScenes.lsf`, `LevelCache/` and that preparation’s generated `Story/` directory. Preserve timestamps. Exit to the main menu between captures. Select the same campaign, open Scenes, then right-click its single card and choose **Load Scene Level**. Check the visual before collecting the second capture.

Run these checks with the matching revision of the level and its staged editor project. The public example has fewer actors than the current private production build. Never mix a saved cache with a revised level just because the name matches.

```powershell
./test/preparation.ps1 -Scene -ToolsPath $tools -CapturePath $first
./test/preparation.ps1 -Scene -ToolsPath $tools -CapturePath $second -EarlierCapture $first
```

Each pass compares the saved and active metadata for that run, checks the expected module and object identities, and matches the generated rules against the source. The second requires a later compiler log and equal SHA-256 hashes for the saved scene list and the named level. The time check guards against accidentally using the first capture twice. Keep the original files and observe the actual reload, since timestamps alone cannot establish a new run.

The six-encounter build passed both checks. Two negative controls failed as expected, one with the same log twice and one with a damaged scene list. The metadata version changed between runs. The global cache also changed, including level references, flags and timer fields. Keep it in each capture for diagnosis. The authored scene comparison deliberately excludes runtime globals. Player decisions, pending movement and one-shot effects require a separate test from a running game save.

## Current offline production test

The first tested package in this comparison contains three connected areas, six short encounter prototypes and an optional interaction. A fresh 217-file package rebuilt byte for byte. Two original props were visible in DOS2. The official editor recorded 16 actions on the longer route, including an incorrect object and a repeated interaction after completion. Eight movement callbacks arrived. A second fresh preview took a different opening route. Replaying the longer trace through a separate local database recovered six decisions after restart and suppressed all six retries.

The longer route took 278.875 seconds from starting preview to resolution, including automation overhead. The final repeat and the alternate run are excluded. This is a regression measurement with a known solution. For pacing, time two players together from first control to resolution, record their chosen route, and exclude setup, interruptions and retries. Do not add simultaneous player times or alternative paths. The 20–30 minute segment and three full eight-hour sessions remain unverified.

The package includes an original 1.58-second WAV. The official story compiler accepted the named resource literal without an explicit GUIDSTRING cast. A detached compiler had accepted syntax the native compiler rejected. Rebuild the story before previewing so an earlier compiled copy cannot produce a misleading result. One matching HUD sound call appeared on the direct route and none on the control. The run was muted. Check audible output, overlap and recipient isolation separately. Only use party-safe material for native cues.

### Seven-encounter editor run

A later build added a seventh encounter and a second original sound on the same level. The official editor compiled the revised story with zero story errors and warnings. A different path took 285 seconds including automation overhead. The trace matched 14 interactions, two required NPC arrivals in the final encounter and one outcome. An attempted extra press did not register, so the final repeat check is open. The path skipped the new sound trigger. Resource and package checks alone cannot confirm playback.

A follow-up change combined two competing messages. The resulting 219-file package passed detached compilation and readback. Rebuild and preview the changed messages in the official editor, then repeat the solo preparation reload check with this build. Test the other audio path and an in-progress save separately. Keep private delivery off pending recipient isolation tests.

## Tools and roles

| Component | Job | Evidence boundary |
| --- | --- | --- |
| DOS2 Definitive Edition | Host the GM campaign and run the adventurer clients | Verified preparation, reload and same-machine hosting for two adventurers |
| Norbyte LSLib | Convert detached GM resources between binary, JSON and XML formats | Confirmed conversion and game readback on a single stock room. No live connection |
| The Divinity Engine 2 Definitive Edition | Build a GM add-on, playable levels, story goals and sound resources | [Steam editor setup](https://docs.larian.com/Setup:_Editor_Steam). Separate tool and editor data required |
| Osiris | Match events and conditions to game actions on the server | [DE scripting support](https://docs.larian.com/Definitive_Edition#GM_Story_Scripting). [First rule](live.md) compiled in the game. Verify each event in GM play |
| Norbyte Script Extender for DOS2 | Bridge between game scripting and an external local process | Version 60 ran in three processes. [One adventurer rejoined](bridge.md#silent-rejoin-trial). The targeted path timed out before caption dispatch |
| Veilwright | Maintain campaign facts, handle rules and choose authored cues | Synthetic sessions and one host action observed from native snapshots |

The editor is for the creator. Keep the original installation, saves and player profiles separate from development. Never install a second game's extender. A native extension affects the whole game process, including ordinary campaigns, so establish rollback and verify the release against the exact game build before installing one.

## Build a disposable room

Steam installed the official editor (build 4412109, DE executable 3.6.51.9303) and data DLC 717550 for the test machine. The DE editor launched, accepted the installed DefEd/Data directory and displayed Game Master in its project browser. Both Story Editor and the game compiled the scene goal. The tested package came from LSLib. The editor's Publish window remains untested. Only the separate bridge trial used a temporary extender.

Budget around 7.4 GiB for the [editor tool](https://steamdb.info/app/664400/depots/) and [editor data](https://steamdb.info/depot/717550/) together, plus space for project sources and builds. Verify actual sizes in Steam. The [DE launch option](https://steamdb.info/app/664400/config/) uses the editor under DefEd. Confirm access through the owner's Steam library before downloading.

1. In Steam, check the game's DLC list for **Divinity Engine 2 Data** and the Tools library for **The Divinity Engine 2 Definitive Edition**. Check available disk space before downloading. Point the DE editor at the game's `DefEd/Data` folder. Opening Classic data by mistake invalidates the test.
2. Create a new [add-on project](https://docs.larian.com/Working_with_projects) with **Game Master** as its target. Keep the new project ID and version stable while testing. Avoid overrides to shared game data.
3. Create a small, original level. Enable **Is Game Master Level**. Give it a simple floor, one entry point and two paths around a prop. Add the appropriate start or AI seeder trigger and generate the AI, material and vision grids. Test navigation, line of sight, collision, camera clearance and where both players arrive. See [Larian's FAQ](https://docs.larian.com/Frequently_Asked_Questions) and [GM level guidance](https://forums.larian.com/ubbthreads.php?Number=611819&ubb=showflat).
4. A custom overview is a separate 2D travel image. [Overview](https://docs.larian.com/Overview) describes PNG and JPG imports and pins. A pin can point to a scene. A rendered overview or a Blender model alone cannot supply playable terrain. Validate any original mesh through the editor's import, materials, scale and collision pipeline before multiplying assets.
5. Author one story goal. In Osiris a goal listens for an event, checks conditions and performs calls. Use [GameStarted](https://docs.larian.com/Osiris/API/GameStarted) to check initialization and reload. Log one [CharacterUsedItem](https://docs.larian.com/Osiris/API/CharacterUsedItem) for a specific reusable test prop, scoped to this level and a participant. Confirm the interaction actually completed. Avoid consumables because cancellation can complicate the event.
6. For party-safe diagnostics only, answer with a short [ShowNotification](https://docs.larian.com/Osiris/API/ShowNotification) to the initiating character. Separately test [SetOnStage](https://docs.larian.com/Osiris/API/SetOnStage) on a disposable prop with a known initial state. Compile the story and inspect errors before packaging.
7. [Publish locally](https://docs.larian.com/Publish_project_window). From **Game Master → Prepare Campaign**, create a new disposable campaign, enable only the test add-on and select the new scene. Never use a personal save for a smoke test. Record the add-on version and load order.

## Custom level checkpoint

**Expanded sequence.** Two more editor runs traversed one continuous level with six interaction objects and two residents. Seven uses produced six calls and one suppressed repeat. One route completed both NPC movements. The other bypassed the first encounter and changed the second NPC's response. The 128-file package includes new lighting settings and original thumbnails. Solo preparation compiled the exact goal with zero errors and warnings and a 1,559,977-byte story. Two new vignette PNGs survived saving byte for byte. The native picker loaded the expanded level and saved it through a dedicated directory junction. Its active session and campaign matched. Six interaction targets and two residents retained their exact identifiers. The first picker preview was white and the terrain was too bright. After rendering the map and adjusting the atmosphere, the scene card and GM map displayed terrain and the floor was legible. A fresh launch reopened the previous scene with a matching saved cache. The GM imported an original PNG, displayed it with a test caption and saved it. Both saved image copies matched the source. The checks reject an unchanged seed map and a swapped preview. Terrain edges, illustration contrast and actual player presentation still need review. The editor sequences and the separate two-client bridge trial used different packages.

**First editor preview.** An actor walked across newly generated navigation grids and used three distinct objects in a new GM level. Two fresh runs exercised different outcomes. Across five uses, the editor log showed three notifications addressed to the acting character, three matching actor flags and eight global flag events. Two further uses produced no second notification. The two outcomes also survived separate offline database restarts when replayed from the logs. There is no live database handoff for this scene yet.

**First solo build.** With all loose editor project links detached, DOS2 loaded the 80-file add-on in **Prepare Campaign**. Its story compiler produced 1,552,551 bytes with zero errors and zero warnings. The custom level appeared in Level Templates, bound to a map pin and opened through **Scenes → Load Scene Level**. The original mesh was visible in the game. After **Save Campaign** and exit, the campaign and active session files matched byte for byte. The saved scene pointed to the expected level cache. All three story targets kept their original IDs. The picker preview was blank and the terrain appeared too bright. Both need an art pass.

**Limits.** The editor proves the interactions. The game proves loading, rendering and saving. A controlled adventurer still has to trigger this particular goal in Play Campaign. The original image and WAV passed a separate package and extraction test. Neither has been presented to a player. Generated game resources stay private. Build details and captures are described in the spoiler-marked GM directory.

## Overview rehearsal

Use [the clean PNG](../assets/overview.png) for the first overview import. The 1600 × 1000 board has a lower gate, two distinct routes and a shared destination. Try pins around 50% across and 78% down, 22% and 50%, 78% and 50%, then 50% and 20%. These are visual guides relative to the image. Check cropping and pin size in DOS2 before linking a scene. The compass is decorative. Neither ink on a route nor a model choice authorizes movement.

To regenerate the art, use Blender 5.2.1 in a fresh background process from the project root. The script resets its own scene and creates the geometry, materials, camera and lights without external assets.

```sh
blender --background --factory-startup --threads 6 --python-exit-code 1 --python assets/overview.py
```

The script replaces `.local/overview.blend`, `.local/render.png` and `assets/overview.png`. Save manual edits separately before rerunning it. Only the last file is the distribution image. Its metadata excludes the local scene path. The Blender scene is editable and reproducible from source. It is a miniature, with no DOS2 collision or pathfinding. For original game props the [official item guide](https://docs.larian.com/My_first%3A_Item) describes GR2 models, DDS textures and editor material assignment. Verify conversion and scale with a single static prop first.

## Second window test

See [the event and delivery checklist](live.md#live-acceptance-test) for the native rule, expected IDs and failure cases. The static check can run without launching either game client.

[Larian support describes the two-instance test](https://forums.larian.com/ubbthreads.php?Number=675903&ubb=showflat) using the DE executable twice and separate profiles. Use an isolated network with no outside participants. LAN discovery can expose a lobby to other devices. Disable online access for the session and verify isolation before hosting. Never post connection details or send invitations during this test.

1. Start one GM host and one player client under different disposable profiles. Select **Game Master → Play Campaign** on the player and use the isolated LAN session. Check that both clients load the same version. Confirm that only the intended player occupies a slot.
2. Trigger the test prop from the player window. Record one server event, one targeted response and the visible result in the other window. A response visible only to the GM fails this test. Repeat with a second adventurer and compare both displays. The current notification failed this test.
3. Repeat after a native save, full exit and reload. Test connection loss between decision and presentation. Check that reconnect never duplicates a reward or rewinds a later action.
4. Test one peaceful scene transition and one small encounter. Check initiative, hostility, peaceful resolution, late arrival and a party split. The native GM controls are useful reference points. An automated scene change or encounter command must be observed on both ends before it counts as supported.

### Next isolated acceptance test

1. With fresh authorization for the temporary extender and inbound isolation, prepare one disposable GM host and two independent local clients. Disable discovery and relay. Verify the effective block before hosting and close all clients before rollback. Stop if isolated direct connections cannot be established.
2. Start with identical package hashes and compare the disposable host and client profiles before the first join. Enable the test add-on in the host campaign UI. Save a new slot and run the [read-only dependency comparison](rejoin.md). The two-adventurer save now includes the outer declaration. Recheck the second client's main module. Verify the effect of profile alignment with an actual new join.
3. Use synthetic markers safe for everyone. Test a client-side display path before relying on recipient filtering. Have A act while B observes. Match the request ID and intended actor to the subtitle on A. Check that B receives no private reply. Repeat with roles reversed on a fresh eligible action. Test shared state separately. A host dispatch alone cannot prove either result.
4. Request one newly synthesized diagnostic line locally. Verify the intended client receives the matching subtitle and plays the audio once. Require a client receipt and independent playback evidence. Shared desktop sound cannot establish which client played it. Retest muted or timed out with subtitles available.
5. Drop one client, reload and rejoin. Reject repeated effects, cues and audio, then require a fresh action to succeed. Compare the save generation and event history. Keep logs private. Restore profiles, packages and the original firewall state and verify each against its baseline.

## Bridge experiment

The [one-shot bridge](bridge.md) exchanged files with a separate local model process during play. The fixed native notification above used a different add-on. Keep these results separate, especially for reload and duplicate checks.

The independent [speech rehearsal](speech.md) accepts a synthetic GM decision and renders a local WAV. A future bridge must still deliver approved cues, subtitles and audio to the intended player, suppress replays and support a muted client.

The tested bridge uses [file I/O](https://github.com/Norbyte/ositools/blob/master/ScriptExtender/Lua/Libs/IO.inl). For the shared-machine diagnostic receipt, see [the protocol](bridge.md#two-adventurers) and the underlying [server messaging](https://github.com/Norbyte/ositools/blob/master/ScriptExtender/Lua/Libs/ServerNet.inl) and [client messaging](https://github.com/Norbyte/ositools/blob/master/ScriptExtender/Lua/Libs/ClientNet.inl).

Use a single outstanding request for the first test. Include protocol version, campaign ID, save generation, sequence, intended recipient and an allowed cue ID. Ignore partial writes. Reject mismatched generations, unknown actors and stale replies. Store the pending cue until the targeted client acknowledges it. Only allow game calls compiled into the add-on. Never interpret arbitrary Lua, paths, console strings or model output as commands. Keep all undiscovered facts on the host.

If the bridge is unavailable, native story goals can still run prebuilt interactions. Report that limit. Do not replace it with unattended mouse clicks on the player's desktop.

## Audio

[DE sound modding](https://docs.larian.com/Definitive_Edition#Sound_Modding) documents WAV resources and story calls. Import one original, rights-cleared line as a sound resource and compare [CharacterPlayHUDSoundResource](https://docs.larian.com/Osiris/API/CharacterPlayHUDSoundResource) with a scene sound. Match a subtitle to the cue ID. Test audibility, volume, overlap, speaker location, missing resources and a muted player on a separate client. A file generated on the host does not automatically travel to a remote player. Use a packaged diagnostic sound to test the route. Generate narrative dialogue on demand. Live generated voice needs a separate verified delivery path.
