# From a rehearsal to a DOS2 Game Master

The [offline preparation test](probe.md) passed in an actual GM scene. A separate [source-built probe](live.md#verify-native-compilation) compiled inside a fresh GM preparation campaign. A [live test](live.md#live-test-record) then confirmed an automatic host response on the adventurer client and a synchronized save reload.

## Tools and roles

| Component | Job | Evidence boundary |
| --- | --- | --- |
| DOS2 Definitive Edition | Host the GM campaign and run the adventurer clients | Verified preparation, scene reload and a second save. Multiplayer hosting remains to be tested |
| Norbyte LSLib | Convert detached GM resources between binary, JSON and XML formats | Confirmed conversion and game readback on a single stock room. No live connection |
| The Divinity Engine 2 Definitive Edition | Build a GM add-on, playable levels, story goals and sound resources | [Steam editor setup](https://docs.larian.com/Setup:_Editor_Steam). Separate tool and editor data required |
| Osiris | Match events and conditions to game actions on the server | [DE scripting support](https://docs.larian.com/Definitive_Edition#GM_Story_Scripting). [First rule](live.md) compiled in the game. Verify each event in GM play |
| Norbyte Script Extender for DOS2 | Candidate bridge between game scripting and an external local process | [DOS2 Lua documentation](https://github.com/Norbyte/ositools/blob/master/Docs/LuaAPIDocs.md). Compatibility and client requirements untested |
| Veilwright | Maintain campaign facts, handle rules and choose authored cues | Synthetic sessions and one host action observed from native snapshots |

The editor is for the creator. Keep the original installation, saves and player profiles separate from development. Never install a second game's extender. A native extension affects the whole game process, including ordinary campaigns, so establish rollback and verify the release against the exact game build before installing one.

## Build a disposable room

Steam installed the official editor (build 4412109, DE executable 3.6.51.9303) and data DLC 717550 for the test machine. The DE editor launched, accepted the installed DefEd/Data directory and displayed Game Master in its project browser. We used the game's built-in compiler for the probe. The editor's own build and publish workflow still needs validation. No Script Extender was installed.

Budget around 7.4 GiB for the [editor tool](https://steamdb.info/app/664400/depots/) and [editor data](https://steamdb.info/depot/717550/) together, plus space for project sources and builds. Verify actual sizes in Steam. The [DE launch option](https://steamdb.info/app/664400/config/) uses the editor under DefEd. Confirm access through the owner's Steam library before downloading.

1. In Steam, check the game's DLC list for **Divinity Engine 2 Data** and the Tools library for **The Divinity Engine 2 Definitive Edition**. Check available disk space before downloading. Point the DE editor at the game's `DefEd/Data` folder. Opening Classic data by mistake invalidates the test.
2. Create a new [add-on project](https://docs.larian.com/Working_with_projects) with **Game Master** as its target. Keep the new project ID and version stable while testing. Avoid overrides to shared game data.
3. Create a small, original level. Enable **Is Game Master Level**. Give it a simple floor, one entry point and two paths around a prop. Add the appropriate start or AI seeder trigger and generate the AI, material and vision grids. Test navigation, line of sight, collision, camera clearance and where both players arrive. See [Larian's FAQ](https://docs.larian.com/Frequently_Asked_Questions) and [GM level guidance](https://forums.larian.com/ubbthreads.php?Number=611819&ubb=showflat).
4. A custom overview is a separate 2D travel image. [Overview](https://docs.larian.com/Overview) describes PNG and JPG imports and pins. A pin can point to a scene. A rendered overview or a Blender model alone cannot supply playable terrain. Validate any original mesh through the editor's import, materials, scale and collision pipeline before multiplying assets.
5. Author one story goal. In Osiris a goal listens for an event, checks conditions and performs calls. Use [GameStarted](https://docs.larian.com/Osiris/API/GameStarted) to check initialization and reload. Log one [CharacterUsedItem](https://docs.larian.com/Osiris/API/CharacterUsedItem) for a specific reusable test prop, scoped to this level and a participant. Confirm the interaction actually completed. Avoid consumables because cancellation can complicate the event.
6. First answer with a short [ShowNotification](https://docs.larian.com/Osiris/API/ShowNotification) to the initiating character. Separately test [SetOnStage](https://docs.larian.com/Osiris/API/SetOnStage) on a disposable prop with a known initial state. Compile the story and inspect errors before packaging.
7. [Publish locally](https://docs.larian.com/Publish_project_window). From **Game Master → Prepare Campaign**, create a new disposable campaign, enable only the test add-on and select the new scene. Never use a personal save for a smoke test. Record the add-on version and load order.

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
2. Trigger the test prop from the player window. Record one server event, one targeted response and the visible result in the other window. A response visible only to the GM fails this test. Add a second adventurer later to check audience separation.
3. Repeat after a native save, full exit and reload. Test connection loss between decision and presentation. Check that reconnect never duplicates a reward or rewinds a later action.
4. Test one peaceful scene transition and one small encounter. Check initiative, hostility, peaceful resolution, late arrival and a party split. The native GM controls are useful reference points. An automated scene change or encounter command must be observed on both ends before it counts as supported.

## Bridge experiment

The [one-shot bridge](bridge.md) now packages a server Lua script and exchanges files with a separate local model process in a rehearsal. In-game testing of that route is pending. The fixed native notification above used a different add-on.

The independent [speech rehearsal](speech.md) accepts a synthetic GM decision and renders a local WAV. A future bridge must still deliver approved cues, subtitles and audio to the intended player, suppress replays and support a muted client.

With the native notification verified for one adventurer, check whether the exact DOS2 extender build can receive the event on the server, write a short structured message in its sandbox and read back a response. Relevant upstream code includes [file I/O](https://github.com/Norbyte/ositools/blob/master/ScriptExtender/Lua/Libs/IO.inl), [server messaging](https://github.com/Norbyte/ositools/blob/master/ScriptExtender/Lua/Libs/ServerNet.inl) and [client messaging](https://github.com/Norbyte/ositools/blob/master/ScriptExtender/Lua/Libs/ClientNet.inl).

Use a single outstanding request for the first test. Include protocol version, campaign ID, save generation, sequence, intended recipient and an allowed cue ID. Ignore partial writes. Reject mismatched generations, unknown actors and stale replies. Store the pending cue until the targeted client acknowledges it. Only allow game calls compiled into the add-on. Never interpret arbitrary Lua, paths, console strings or model output as commands. Keep all undiscovered facts on the host.

If the bridge is unavailable, native story goals can still run prebuilt interactions. Report that limit. Do not replace it with unattended mouse clicks on the player's desktop.

## Audio

[DE sound modding](https://docs.larian.com/Definitive_Edition#Sound_Modding) documents WAV resources and story calls. Import one original, rights-cleared line as a sound resource and compare [CharacterPlayHUDSoundResource](https://docs.larian.com/Osiris/API/CharacterPlayHUDSoundResource) with a scene sound. Match a subtitle to the cue ID. Test audibility, volume, overlap, speaker location, missing resources and a muted player on a separate client. A file generated on the host does not automatically travel to a remote player. Use a packaged diagnostic sound to test the route. Generate narrative dialogue on demand. Live generated voice needs a separate verified delivery path.
