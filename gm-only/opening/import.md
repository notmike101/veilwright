# GM only · Opening import checkpoint

**Offline inspection only. Do not install this PAK.** The detached working copy uses the existing VWStage01 module UUID and VW_A01 physical seed for the logical VW_A_Open design. It would conflict with earlier test projects or saves under those IDs. No test here required an installed game process, a live profile, hosting or a network connection. Keep every generated file private. The seed and material records include licensed local data.

## Build from the worktree root

1. Follow [the structural export](deck.md) and [the workshop export](export.md) including the atlas. Leave the DAEs under `.local/opening/geometry` and `.local/opening/deck` with their PNGs and bounds. Retain any manual edits separately. Conversion replaces the matching scratch model pairs, and [the goal writer](goals.py) replaces its own generated text. Use fresh scratch for changed bindings.
2. Use PowerShell 7.3+, Python 3.12 with Pillow (tested with 13.0.0), and [the pinned LSLib tree](convert.md). Select the read-only private studio described in [the earlier scene notes](../native.md). The build requires the pristine 30-file `initial` tree, the Shared template index under `ref`, the earlier physical `data` copy with the dial visual, a civilian and the three-slot VW_A03_01 PBR seed. Never point it at a game installation. A source checkout alone cannot reproduce licensed inputs.
3. For `$cache` choose a known-good private `story-*` scratch directory from [the earlier static check](../../test/story.ps1) for the same DE build. Only its `Mods/Shared` and `Mods/GameMaster` metadata, raw headers, whitelists and goals are read. No player campaign or save is an input. `$python` is the selected Python executable. The relative paths below assume the original private project and isolated production worktree layout.

```powershell
$studio = (Resolve-Path ../studio).Path
$tools = (Resolve-Path ../phase2/lslib/Packed/Tools).Path
& ./gm-only/opening/import.ps1 -Studio $studio -Tools $tools -Cache $cache -Python $python
```

[import.ps1](import.ps1) verifies the tool distribution before loading LSLib, runs [conversion](convert.py), [binding checks](bindings.py) and [two-avatar tests](test_goals.py). It opens a new `.local/opening/import-<nonce>` scratch directory. [The static check](static.ps1) operates on copies, checks module type, audience and revision, forces a bad notification arity to prove the source was read, restores the exact authored goal and requires zero diagnostics. This is LSLib check-only mode. It does not create a game-compiled story.

Use only the final directory printed **after** the inspection succeeds. Failed intermediate directories may contain partial files. Never copy the compiler or extraction tree to a game. The table lists the outputs.

| Location | What to inspect |
| --- | --- |
| `.local/opening/bindings/manifest.json` | 42 identifiers. Five visual/root pairs, three texture entries, one material, 28 placements. Four original starts retain their slot IDs. Other IDs derive from a fixed project namespace. The logical quest and eleven control IDs match the generated registrations. |
| `Data` under the printed directory | Detached editor candidate with seed Editor and Projects data, new Mods placements and Public assets. The eight named civilian proxies reference two stock templates. Their role names and intended costumes need visual review. |
| `VW_DeckCollision.GR2` beside Data | 37-box geometry aligned with the deck. See `.local/opening/deck/bounds.json` for bounds. This is **unbound**. There is no cooked physics resource. |
| `inspection-only.pak` and `SHA256SUMS` | 70 files from Mods and Public only. The writer uses explicit relative paths because the CLI directory scan excluded this hidden parent. The package is version 13. A separate list and extraction via Divine matched every path and hash. |
| `compiler` and `readback` | Temporary independent checks. Exclude from distribution and backups. |

## Coordinates and dependencies

Map Blender `(east,north,up)` to `(24+east, up, 24−north)` on the unshifted seed terrain. Use a positive yaw around Y in radians for the model roots. The stored reference pose must put the asymmetric shelf east and the worktable west. The X compensation belongs in the [converter](convert.md). Read the final written file through GR2Reader before any post-load basis transform. The build checks the complete 16-bit index stream, model and mesh names, per-vertex position and UV0, Y up and metres. All five rendered meshes total 41,860 triangles. The collision geometry adds 444 outside the package.

The workshop maps are 1024-square RGBA8 DDS candidates with eleven mip levels each. Normal X occupies alpha. The physical map uses metal, roughness and constant occlusion. Base colour alone is marked sRGB. Inspect tangent handedness, highlights, mip bleed and channel interpretation in the editor. The package references the local Shared Base_PBR shader and checks its three enabled parameters by ID. It relies on the game for the shader itself. There are no copied Shared asset banks in the package.

[The placement plan](bindings.py) checks the support height and centre separation of the instances. This does not prove footprint clearance. The singer stands beside the stool. The handler and masks leave space around the wheel. The wardrobe and shoe controls sit on opposite sides of the table. The send control lies farther west. Eleven scaled chest proxies let the rules distinguish uses. The [native trial](native.md) exposed an inherited reward table. The writer now emits and checks an empty inventory list on each instance. Verify interaction range and replace the proxies before shipping. The prop itself is static and always displayed in this inspection copy. Hide it until earned in a playable version.

Two independent builds produced 28 byte-identical payload files. All 42 regenerated LSF files differed in serialization. Decoding each pair using LSLib `ResourceUtils.LoadResource` and saving as LSX with the same DE parameters yielded 42 identical XML pairs. Use the per-build checksums to verify extraction. To compare revisions, compare path sets, decode any changed LSF to LSX in separate private scratch files, then compare their hashes. Treat any unexplained change as a failed comparison.

## Next gate requires the editor

1. With fresh authorization, preserve the seed and use a disposable isolated module copy. Ensure the old module is undiscoverable and the new one alone resolves. Stop on any ID conflict. Do not overwrite a project or use a live save.
2. Verify asset links, origin, winding, visible faces, PBR slots, the east shelf and west table. Cook or recreate the collision boxes, register physics and bind the correct root. Add prop collision where appropriate. Keep the viewing slot open. Verify that the climb, rear descent and side exits are wide enough for both characters.
3. Regenerate AI, material and vision grids, navigation portals, lighting and map images. Existing seed grids and thumbnails predate the geometry. Recheck starts 0 and 1, move any obstructed proxy and save the new level. Verify all 28 placements against the manifest. Compile and inspect the native story diagnostics, then repackage only the freshly generated game payload. Check a new scene cache against all controls and actors.
4. Use [the two-character acceptance route](goals.md#referee-card) with fresh authorization for any live test. Try one character twice, swap roles, refuse a pending proposal, disconnect before confirmation and replay a prior event after a save/reload. Verify one shared outcome and no duplicate. Pause on a missing player. Prove independent human control separately. All current notifications must be safe to overhear.
5. Preserve evidence of the exact build, route, times and outcome. Close disposable clients, detach scoped links, compare the pre-test inventory and restore altered temporary settings. No tested minutes, audio delivery, privacy or native save continuity are claimed by the offline build.
