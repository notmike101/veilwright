# GM only · Opening import checkpoint

**Offline inspection only. Do not install this PAK.** The detached working copy uses the existing VWStage01 module UUID and VW_A01 physical seed for the logical VW_A_Open design. It would conflict with earlier test projects or saves under those IDs. The offline build below does not require an installed game process, a live profile, hosting or a network connection. Keep every generated file private. The seed and material records include licensed local data.

## Build from the worktree root

1. Render [the three scene cards](cards.md) or verify the committed PNGs. Follow [the structural export](deck.md) and [the workshop export](export.md) including the atlas. Leave the DAEs under `.local/opening/geometry` and `.local/opening/deck` with their PNGs and bounds. Retain any manual edits separately. Conversion replaces the matching scratch model pairs, and [the goal writer](goals.py) replaces its own generated text. Use fresh scratch for changed bindings.
2. Use PowerShell 7.3+, Python 3.12 with Pillow (tested with 13.0.0), and [the pinned LSLib tree](convert.md). Select the read-only private studio described in [the earlier scene notes](../native.md). The build requires the pristine 30-file `initial` tree, the Shared template index under `ref`, the earlier physical `data` copy with the dial visual, the verified A01 floor lever, a civilian and the three-slot VW_A03_01 PBR seed. Never point it at a game installation. A source checkout alone cannot reproduce licensed inputs.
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
| `.local/opening/bindings-v2/manifest.json` | 42 identifiers. Five visual/root pairs, three texture entries, one material, 28 placements. Four original starts retain their slot IDs. Other IDs derive from a fixed project namespace. The logical quest and eleven control IDs match the generated registrations. |
| `Data` under the printed directory | Detached editor candidate with seed Editor and Projects data, new Mods placements and Public assets. The eight named civilian proxies reference two stock templates. The additional invisible barrier anchor is colocated with the deck. Their role names and intended costumes need visual review. |
| `VW_DeckCollision.GR2` beside Data | 49-box geometry aligned with the deck. See `.local/opening/deck/bounds.json` for bounds. This is **unbound**. There is no cooked physics resource. |
| `inspection-only.pak` and `SHA256SUMS` | 63 files from Mods and Public only. Seed map, probe images, AI and vision grids are excluded. The writer uses explicit relative paths because the CLI directory scan excluded this hidden parent. The package is version 13. A separate list and extraction via Divine matched every path and hash. |
| `compiler` and `readback` | Temporary independent checks. Exclude from distribution and backups. |

## Coordinates and dependencies

Map Blender `(east,north,up)` to `(24+east, up, 24−north)` on the unshifted seed terrain. Use a positive yaw around Y in radians for the model roots. The stored reference pose must put the asymmetric shelf east and the worktable west. The X compensation belongs in the [converter](convert.md). Read the final written file through GR2Reader before any post-load basis transform. The build checks the complete 16-bit index stream, model and mesh names, per-vertex position and UV0, Y up and metres. All five rendered meshes total 70,814 triangles. The unbound 588-triangle box study is for comparison. Use the two separate Cook inputs below.

The workshop maps are 1024-square RGBA8 DDS candidates with eleven mip levels each. Normal X occupies alpha. The physical map uses metal, roughness and constant occlusion. Base colour alone is marked sRGB. Inspect tangent handedness, highlights, mip bleed and channel interpretation in the editor. The package references the local Shared Base_PBR shader and checks its three enabled parameters by ID. It relies on the game for the shader itself. There are no copied Shared asset banks in the package.

[The placement plan](bindings.py) checks the support height and centre separation of the instances. This does not prove footprint clearance. The singer stands beside the stool. The handler and masks leave space around the wheel. The wardrobe and shoe controls sit on opposite sides of the table. The send control lies farther west. Eleven named floor levers inherit action type 8 from the local Shared template. Both pick-up and movement are disabled. Each rule checks the template event and the exact instance. Confirm the action names on hover and repeated pulls in the new game build. These levers can move mechanically on a rejected turn. Read the committed flags for the outcome.

## Check the batch before opening an editor

The [geometry builder](physics.py) welds outward-facing triangles at authored boundaries, drops interior faces and checks opposite edge pairs and signed volume. Both shells are Y-up metres at world (24,0,24) with identity rotation and unit scale. Preserve the local origin. Each comes as OBJ, DAE and GR2 in `Cook`. Compare their hashes with `Cook/physics.json`. They are source models. A GR2 file cannot serve as a cooked physics binary.

| Static mesh | Geometry | Target |
| --- | --- | --- |
| VW_Walk | 27 volumes, 2,204 triangles. Filled front and side steps, platform, climb, upper landing and descent. | VW_Deck with WalkOn enabled |
| VW_Barriers | 26 volumes, 9,152 triangles. Four posts, four wall sectors around the open slot, pier, table, six benches, two return rails, four perimeter runs and four prop envelopes. | Invisible VW_Barriers with WalkOn disabled |

The [placement check](physics.py) uses a 10 cm grid, a 35 cm avatar radius at solid obstacles, 58 cm between avatar and handle centres, 70 cm between actor centres and a rise strictly below 18 cm. All four starts were connected to a level approach within 1 m of each handle with the eight actors standing still. This estimate lacks native slopes, interaction reach, movement reservations and two simultaneous characters. The separate [sightline test](deck.md) checks camera obstruction in the revised Blender structure.

Set `$import` to the final folder's leaf name, including the `import-` prefix. Keep the original folder untouched. The test makes a private scratch copy, accepts an intact batch and rejects missing binding, modified physics geometry, altered source art and wrong story text.

```powershell
& ./gm-only/opening/test_native.ps1 -Import $import -Phase2 ../phase2 -Python $python
```

## Native preflight on fb220fe

The DE 3.6.51.9303 editor opened the isolated revision on 2026-12-31. Resource Manager showed nine entries in the project package, covering the five visuals, three textures and material. The viewport showed the structure and floor levers. This leaves final scale, material response, camera clearance and interaction reach unverified. The editor also logged serializer-version, CUDA cloth and source-path warnings. The following zero diagnostics apply only to story compilation.

**Story passed.** Generate Definitions and Build Story (Ctrl+F7) reported zero errors and warnings and the editor confirmed reload. The 1,559,577-byte `story.div.osi` had SHA-256 `97101819abf5ebf7061cd9b2ae92ca11302b3d055d93e4aa02a6ea1372875278`. LSLib read exactly one `VW_Opening` goal. All 422 nonempty lines matched the staged source in order with the compiler variable normalization in [native.ps1](native.ps1). Keep this output private as build evidence. Recompile in the final workspace once the resources are bound.

**Physics blocked.** In Resource Manager select the current module → Assets → VWStage01 → Add Resource → Physics. The only filter, “Physics files”, showed no matches in the verified `Cook` directory for either mesh. No file was forced through that filter. No final grids, lighting, map or installable package were generated. No player client ran. This pass measured zero minutes of gameplay.

The missing conversion was resolved in the offline pass below. [Larian's resource workflow][larian-physics] separates physics export from resource import. The local DE tools include `LSPakUtilityBulletToPhysX.exe`. Its presence proves neither input compatibility nor a successful conversion. A factory-startup check on Blender 5.2.1 exposed only `world_add` and `world_remove` among its rigid-body world operators. The [community exporter][bullet-exporter] documents a Blender 2.79 game-physics workflow and a default convex hull. It was neither installed nor tested. Reject any exporter that fills the opening or bridges the steps. Compare bounds, pivot, handedness and triangles against each original before testing the DE converter. Verify the actual resource paths after import.

The guard ran from 12:36:08.721 to 12:44:32.698 Central. Both firewall stores matched the six original application rules. The four editor junctions were detached and the test processes had exited. Nine editor writes were archived and restored. A second full SHA-256 inventory matched all 32,740 original game, editor and user files. All logs, project data and generated binaries stay outside Git.

[larian-physics]: https://docs.larian.com/My_first%3A_Item_-_Lootable_items
[bullet-exporter]: https://github.com/LaughingLeader-DOS2-Mods/dos2de_bullet_exporter

## Verified offline collision conversion

The original OBJ files remain the comparison standard. Run this **before** the next editor pass. The [exporter](export.cpp) creates one mass-zero body at identity pose per shell using Bullet's static triangle mesh. A direct export through this DE converter reflected Z without reversing triangle order. The exporter therefore negates Z once on input and retains the source winding. No Blender changes, game launch, physics add-on or installed library are needed.

Use a trusted **x64 MSVC developer prompt** with PowerShell 7, Python 3.12 and the local DE editor tools. Tested with MSVC 14.44.35207 and Windows SDK 10.0.26100.0. Set `$archive` to a local copy of [Debian's Bullet source archive][bullet-source] verified against its [source manifest][bullet-manifest]. Set `$utility` to the installed editor's `DefEd/LSPakUtilityBulletToPhysX.exe`. The [build script](cook.py) pins both SHA-256 hashes. It extracts only headers and C++ sources from the verified archive, compiles the core modules with the local compiler and runs no third-party build scripts. The [Bullet core license][bullet-license] is zlib. Preserve all original notices in the source archive. Keep external sources, linked binaries, converter output and build scratch private. The older MIT Blender add-on is unused.

```powershell
$inputShells = ".local/opening/$import/Cook"
& $python -B gm-only/opening/cook.py $inputShells --build $archive $utility
if ($LASTEXITCODE) { throw 'Discard this partial build' }
# Set $result to the exact printed Physics directory from the successful run.
& $python -B gm-only/opening/cook.py $inputShells --verify $result
if ($LASTEXITCODE) { throw 'Cook verification failed' }
& $python -B gm-only/opening/test_cook.py $inputShells $result
if ($LASTEXITCODE) { throw 'Negative checks failed' }
```

The script runs the DE utility once with `-i` against the new two-file directory. On this revision, the resulting SEBD files preserved all 1,104 vertices and 2,204 oriented triangles of VW_Walk and all 4,610 vertices and 9,152 oriented triangles of VW_Barriers. In the earlier study Bullet sources reproduced byte for byte across three corrected builds. SEBD metadata varied. Preserve hashes for the specific chosen pair. The [negative tests](test_cook.py) rejected wrong versions, truncation, bad counts, changed poses or scale, reflection, reversed winding and invalid indices in memory for each shell.

Readback is specific to these single-shape DE outputs. It compares float32 positions, orientation and triangle multiplicity despite index reordering, plus observed identity pose and scale fields. It does not validate the entire acceleration tree, simulate contacts, register game resources or prove traversal. A layout change must stop packaging until examined. For a detached editor workspace, include `cook.py` and `grid-check.ps1` beside `native.ps1`. The compiled package check reuses the same geometry verification on the final installed-format copies.

[bullet-source]: https://deb.debian.org/debian/pool/main/b/bullet/bullet_3.24+dfsg.orig.tar.xz
[bullet-manifest]: https://deb.debian.org/debian/pool/main/b/bullet/bullet_3.24+dfsg-2.dsc
[bullet-license]: https://github.com/bulletphysics/bullet3/blob/3.24/LICENSE.txt

## Native rehearsal on 2026-12-31

This rehearsal used production tree f72d8be with the minimap region correction in [native.ps1](native.ps1). The earlier failed picker attempt describes a different build. The successful path used the official command-line cooker and two explicit bank records. No OBJ, DAE or GR2 file went through the physics picker.

### Reproduce the detached build

1. Under approved isolation, copy the candidate Data into a new, empty physical `.local/studio/data` in a disposable workspace. Preserve the pristine import, cards, bindings, goals, tools and Cook inputs separately. Do not run the old tile writer or reuse a live module UUID in someone else's campaign.
2. Copy just the two verified Bullet files to the new module's `Public/<module>/Assets/Physics` folder. Run the pinned utility with `-i` on that folder, then run `cook.py $inputShells --verify $physics` with the new folder as `$physics`. Stop on any discrepancy. The first two SEBD outputs matched all 2,034 vertices and 4,028 oriented triangles. Use the current counts above when rebuilding.
3. Use LSLib's DE load/save settings on the detached copy. Create one LSF per ID in `Public/<module>/Content/Assets/[PAK]_VWStage01/<ID>.lsf`. In region and node `PhysicsBank`, add one child `Resource`. For stem `Public/<module>/Assets/Physics/<name>`, use ID (type 22), Localized False (19), Name (23), SourceFile `<stem>.bullet` (30) and Template `<stem>` (22). Set the matching root's empty PhysicsTemplate to that ID. Read both records back. Keep the sibling `.bin` at the same stem. The bullet sources stay outside the PAK.

| Name | PhysicsTemplate | WalkOn |
| --- | --- | --- |
| VW_Walk | `b5ecd0c4-fa77-4d8d-af5d-c0d16d22fe13` | true |
| VW_Barriers | `9052d0f6-c217-4343-b4a3-5dc2414e7602` | false |

4. Follow the [scoped link and cleanup procedure](../native.md). In DE editor 3.6.51.9303 the AI overlay showed the elevated walk area and blocked footprints. Full AI generation reported 169 ms, vision 54 ms and material 7 ms. Explicitly save the AI panel and level. Verify navigation portals and all four regenerated light-probe channels. Use World Map Renderer → Use Level → Render All at 4096 square. The 268-byte LSB exposes `WorldMapMetaData` as the region. Its X/Z centre was (30.26828, 30.41129) with a 68.46343 m span. Check camera coverage separately.
5. Generate definitions and build story (Ctrl+F7). Require editor reload. After exit and unlinking, run `& ./gm-only/opening/native.ps1 -Import $import -Phase2 ../phase2 -Python $python -Compiled`. The compiled goal matched 422 lines including 11 control IDs and 14 use events. Both editor and preparation story compilers reported zero errors and warnings. Other editor warnings about serialization, CUDA cloth and source paths remain separate. The 77-file readback passed and rebuilding the detached copy produced a byte-identical PAK. In a separate throwaway copy, replacing the LSB region name with the same-length `OtherMapMetaData` stopped packaging with `Missing native WorldMapMetaData region`. Only a checked rehearsal payload may enter a disposable trial. Never install the inspection build.

### Evidence and limits

| Artifact | Observed value |
| --- | --- |
| Module version and grid | 268435456, 130 × 130, 544 bytes, SHA-256 `DF447D79C7DAAB4678AE05227899DF29781869E558C802E43B5D122AD2B0EFC2` |
| Rehearsal PAK built 13:22:51 Central | 14,041,448 bytes, SHA-256 `433AFA6A08867FBC1D8A201169C5F373986CFE75F856501195F681650281FCD3` |
| Fresh preparation scene cache saved 13:33:25 Central | `VW_A01_e9124fbf-a0a2-71e3-f0ef-f37a955ddd3c.lsf`, 23,506 bytes, SHA-256 `F34424D5ED6F6B94D7E915CD65F9E4449C46F35CAF25E9CB1AA1CA2A6ABCD91D` |

One muted DOS2 DE 3.6.117.3735 instance loaded the new scene twice in Prepare Campaign. The first scene load at 13:31:02 to explicit save took 143 seconds including UI inspection and pauses. A possessed civilian reached the foot of the stairs, stood on the steps, operated the upper lever visibly and returned to the deck by ordinary movement. The lever returned to rest. This is no evidence of an accepted player turn. Check the player predicate and committed flags separately.

After moving back onto the steps, releasing control, saving, returning to the main menu and loading the same campaign and scene, the actor was still on the stairs. A second possessed civilian reached a lower tread while the first remained in place. In the before and after level caches, read each Character's Translate in X/Y/Z metres. A retained (29.378857, 1.25, 18.743423). B moved from (23.15, 0.48, 23.66) to (28.988434, 0.5, 17.702185). Both remained distinct. No GM relocation or reset was used.

**Hold for correction and retest.** The camera initially showed empty ground on both loads. Clicking the small minimap cluster found the set. Fix the initial focus, washed-out ground and small overhead preview. Compare saved Y against the highest walk triangle at local (X − 24, Z − 24). Tops were 1.0015 m and 0.3135 m respectively, leaving +0.2485 m and +0.1865 m differences. Check native cell samples, actor origin and visible soles from the side before changing the steps. Do not infer clipping or clearance from endpoints. Recheck rail and post contact, the alternate exit and the narrow landing with two actual adventurers.

No multiplayer lobby was opened. This measures no player campaign time. Prepare Campaign rewrote the shared level cache and cleared temporary compiler files on exit even with a new profile. Back those up before launch, copy the saved campaign and fresh compiler evidence privately before quitting, and compare against the complete original inventory after restoration. Never reuse this moved-actor cache as the launch state for fresh players.

### Story correction after native readback

**Reject the 433AFA6A build for quest tests.** The saved campaign had the right dependency and the profile enabled the add-on. Nevertheless, the preparation compiler capture contained 72 goals, zero named `VW_Opening` and no opening key registrations in its generated text. A successful compile can omit the entire quest. The earlier rehearsal shipped the editor binary but excluded the goal source. The package count alone cannot catch that substitution.

The revised [validator](native.ps1) checks the editor binary privately, includes the exact `Story/RawFiles/Goals/VW_Opening.txt` required by the manifest and excludes `Story/story.div.osi` from the PAK. This follows the [earlier scene packaging path](../payload.ps1). The other 76 extracted files matched the played build byte for byte. Two detached builds produced 13,640,439 bytes each with SHA-256 `043433308DC7956DEF80B5FD6C9E5D3ECBBB479EB929CADBBDD9DC2F7446E5C4`.

To reproduce the preparation check, use a clean campaign and verify module, cache and package identity. In **Create New Campaign → Add-ons** explicitly check the project module. It appeared unchecked even with the test profile configured. Copy the fresh Temp/Story directory into private scratch before quitting. Require a clean compiler log, exactly one goal title and matching generated text as in [the earlier preparation check](../../test/preparation.ps1). That script's `-Scene` switch targets the old VW_A01 goal. For this revision set `$capture` to the copied Story folder and run the following from the detached workspace after shutdown.

```powershell
& ./gm-only/opening/native.ps1 -Import $import -Phase2 ../phase2 -Python $python -Compiled -PreparationStory "$capture/story_generated.div.osi"
```

This read-only mode checks the captured binary for exactly one opening goal, all 422 lines and the exact control IDs. It does not establish provenance, freshness or a live turn. The failed game capture was rejected. A renamed copy of the editor binary served only as a positive parser control. Do not substitute it for a game capture. Require an actual preparation pass before testing avatar state or replay.

### Verified preparation and reload on the corrected package

With only the `04343330` rehearsal installed, the game compiled the new campaign, loaded the custom level from the scene picker and saved it. Returning to the title menu and loading that campaign through **Prepare Campaign** reopened the map and produced a second compilation 166 seconds after the first. That interval includes setup and inspection. It measures no adventurer playtime.

| Check | First preparation | Preparation reload |
| --- | --- | --- |
| Compiler log | One completion, no errors or warnings | Same |
| Goals in game binary | 73 total, one `VW_Opening` | Same |
| Detached validator on fresh capture | All 422 lines matched | All 422 lines matched |
| Saved and active session | One dependency at version 268435456 | Same module UUID, folder and version |

Both generated text files were byte-identical and contained the authored knowledge base once. The binary files were each 1,574,785 bytes with different hashes. Compare decoded rules as well as file length. The saved scene index and level cache matched the reloaded active session byte for byte. The campaign version advanced by one and the global cache changed. Neither proves player state persistence.

The GM view still needed centering and the ground and preview remained washed out. This run used the unchanged visual assets. The Steam client library was loaded and the application firewall blocks alone could not establish a relay-free loopback connection. We stopped before hosting. No adventurers joined. After exit the two firewall stores matched their baselines and the private 32,740-file inventory had zero differences. Keep game captures and archives out of Git.

## What the editor actually verified

On 31 December 2026 the previous lighting study (`a10c44f`, 173 private files) ran for 14 minutes 52 seconds under isolation. This was editor time only. The AI panel generated and saved the grids, navigation and vision. Ctrl+F7 produced a 1,559,577-byte binary with **422 matching lines, 11 registrations, 14 uses** and zero story warnings or errors. Serialization, out-of-grid targets, dummy tags, components and cloth warnings remain separate. The probe at (24,3,24) produced four textures. The approach was readable in play. A bright patch in edit mode disappeared after switching views.

* **Frame and controls.** The first play frame missed the action. A double-click on the portrait recovered it. After a level and story reload, edit mode showed a distant corner and play mode centred the avatar. Follow may have persisted. A click on the apron control produced the authored shared response after reload. A second click after expiry showed no new banner in the observed frame. This says nothing about persisted deduplication.
* **Movement.** Ordinary clicks went from HUD (22,28) to (24,27), (29,23), (29,18) and (30,17). A toe crossed a tread edge in an oblique view. A post and upper control obscured part of the return. Neither the integer HUD nor those views resolve a 19–25 cm sole discrepancy. No blanket offset was applied.
* **Map.** The avatar reached (30,2), beyond the proposed 10–38 square. Exposed black terrain was visible. Use Level rendered 4096 square centred at X 32, Z 31.65368 with span 65.69263. This covered the whole grid. The structure looked small and a separate rectangular mark needs inspection. The old framing check rejected it. The new validator rechecked a detached copy against the actual grid and reproduced the prior 77-file inspection package byte for byte (SHA-256 `687B0CC3F933DC66F4DF89A66D126997EF4419C4A991981E42CF5E2B1542E53F`).
* **Rollback.** Four links detached, nine files restored, two new files archived, both firewall stores matched and 32,740 original files rehashed with zero differences. No game clients or lobby ran. No gameplay time is credited.

## Next isolated checks

Keep the two candidates separate. Both use the same module and level identifiers. Never mount them together, reuse a previous cache or install an inspection PAK.

1. **Story control.** Use only the raw-goal rehearsal with SHA-256 `043433308DC7956DEF80B5FD6C9E5D3ECBBB479EB929CADBBDD9DC2F7446E5C4`. Use a fresh copy of the verified preparation. Check the actual host's compiler output against the same source and confirm the active scene, package and module version before testing any player action. Stop on a missing goal, changed IDs, compiler warnings or mismatched dependencies. A successful editor build or moving handle is insufficient.
2. **New environment.** Rebuild the [perimeter and stairs](deck.md) with the existing darker atmosphere, probe at (24,3,24) and four distinct start slots. Bind both new shells. Regenerate and save navigation, material, vision, lighting, story and map before packaging. Check all 422 lines again. The earlier map and grid are regression fixtures only.
3. **Map and focus.** In World Map Renderer select **Use Level**, add MiniMap and Render All at 4096 square. Keep the full grid. Verify orientation, route and marker readability, including the far turn and every start. Check for blank or rectangular artifacts. If an edge is missing, rerender from corrected bounds. Never repair metadata alone. Capture a cold first frame before touching camera, portrait or map, then compare after reload. Keep the [start override experiment](focus.md) separate. Reject a change that moves or collapses the two spawns.
4. **Contact.** For the recorded grid hash only, the 32-byte header gave version 4, 130 × 130, origin (−0.5,0,−0.5). Inflating zlib followed by LZ4 produced 270,400 bytes. The observed 16-byte cells, row-major, have a little-endian height word at offset 8 in quarter metres. In the 0.5 m cells (59,38) and (58,36), heights 5 and 2 exactly match the two saved Y coordinates. Across columns 58 and 59, rows 35–47, the highest overlapping tread rounded to 0.25 m predicted all 26 observed heights. Treat this as a local observation. Confirm side-on at rest and in motion. Avoid a blanket mesh offset. Include (28.75,20.25) as an additional X/Z trial point and inspect the transition to the upper landing.
5. **Isolation.** Prepare file inventories and private copies before any external writes. Use only the established local guard and an independently verified loopback route, with discovery, relay and LAN off. If no such route is available, stop before hosting. For a 36-minute guard begin rollback by minute 25 or earlier if the overall 45-minute cap requires it. Close clients before releasing the blocks. Verify both policy stores, links, hashes, profiles and processes. Do not renew a guard to finish a fixture. Defer the art pass or player fixture to a distinct coordinated window if necessary.

### Visual test before a new player run

The detached perimeter candidate has 77 editor workspace files. Its 174-file private archive round-tripped by path and SHA-256 with 11,356 oriented physics triangles intact. The compiled check stopped at missing native story as intended. No generated map, probe images or navigation portals are present. The four starts share a 10 cm sampled component with approaches to all eleven handles and the whole return lane. No sampled route reaches the boundary. These are offline results.

Use the [AI grid panel][ai-grid] to check both faces of the rope at X and Z 11.85 and 36.15. Try the middle, corners and every break in the visible rail from the inside. Check ordinary zoom and full orbit beside each barrier for exposed void. Require an unobstructed inner circuit and no path into the scenery. If the native grid leaks, paint the matching walk blockers, regenerate, save both the AI panel and level, reopen and retest. Check [level bounds][level-settings] independently.

[ai-grid]: https://docs.larian.com/AI_grid
[level-settings]: https://docs.larian.com/Level_settings_window

Run the read-only [grid check](grid-check.ps1) against the detached, regenerated file. Supply the same pinned Tools folder as for import. The check is specific to the earlier grid dimensions and origin. A changed layout requires a new survey.

```powershell
& ./gm-only/opening/grid-check.ps1 -Grid "$levelFolder/Ai/aigrid.data" -Tools $tools
& ./gm-only/opening/test_native.ps1 -Import $import -Phase2 ../phase2 -Python $python -Grid "$levelFolder/Ai/aigrid.data"
```

The compiled validator reads the actual map centre and extents. It requires a square 65–74 m wide, covering −0.5 through 64.5 on both axes. The upper limit allows the new backing to begin at −8. The optional grid fixture tests one accepted and six rejected framings, in addition to seven malformed build inputs. Stop and resurvey if the grid dimensions, control record or origin change.

On the story rehearsal, **224 of 224** adjacent cell pairs across the rejected 10–38 crop had exactly the same 16-byte records as ordinary ground at the second arrival. The 128-square seed was rejected. The records flag a crop risk, not a pathfinding result. Check the first arrival in particular. Its first word was 80 while the other three read zero. On the landing, cells (58,41) and (59,41) both read 1.75 m, but only the second had a nonzero first word. Inspect this pair on both sides of the control with the dynamic footprint overlay before choosing the limiting tile.

The new return runs from world Z 19.5 to 15. Nine 0.5 m treads descend in 0.167 m increments after a 0.177 m first drop. Nearest quarter-metre rounding predicts at most 0.086 m error on these treads if the observed sampling holds. Check both rails for excessive blocking. For a side view, keep the stair silhouette visible perpendicular to the run. Stop at both saved sample cells and the transition above. Compare soles and tread edges at rest, during ascent and on descent, alongside grid Y and saved actor Y. Reject visible hovering or sinking. Preserve the original meshes until these observations distinguish sampling from a visual alignment problem. Keep all captures private. The [transport preflight](../../docs/live.md#local-only-preflight-for-the-opening) is a separate prerequisite for live players.

## Expanded environment in standalone preparation

The detached environment trial used source `0f59260`, game 3.6.117.3735 and editor 3.6.51.9303. See the [recovery and storage preflight](../../docs/operations.md#before-allocating-a-native-trial) before another run. Keep the earlier story control separate.

* **Build.** Explicitly saved the 130 × 130 AI grid from its own panel. Generation reported 143 ms for AI, 53 ms for vision and 7 ms for materials. Four probe textures were written. Both collision shells read back with 2,204 and 9,152 oriented triangles. The independent 77-file package check passed. Both the editor build and a fresh standalone Prepare Campaign compile had zero story errors or warnings and retained all 422 authored lines. Separate editor warnings included components outside the grid. Compilation does not confirm delivery.
* **First view.** With only the trial add-on enabled, create a new folder and scene, select the level and double-click the new card. The first paused standalone GM view centered on the set before follow or map input. The editor opened at an empty corner. No alternate camera override was used. The 4,096-square map spanned −8 to 64.5 m on each axis. A hotspot, pale margins, black upper corners in the scene, unfinished props and incomplete stand-in costumes remain visible. Full bounds do not establish player readability.
* **Movement.** One possessed NPC descended, stopped and moved across a tread, walked to the southern rail, returned up the flight and circled the base without dragging or resetting. A request beyond that rail returned “Can't reach” and a closer approach stayed inside. Scenery now covers that approach, with dark areas still visible beyond. None of the 224 old boundary pairs matched the reference ground signature. Neither observation establishes the whole perimeter. The HUD coordinates moved with the camera while the actor stood still. Discard HUD-only actor coordinates.
* **Limits.** Saved stair samples were 1.50 and 1.25 m against authored 1.336 and 1.002 m. A side-facing actor showed toe overhang. A perpendicular stair view and saved actor heights remain outstanding. Start words were 80, 0, 0, 0. All eleven controls offered a cursor and an ordinary approach, some with visible arm movement. The NPC cannot exercise adventurer-only rules. No four-spawn, two-client or persistent progression result follows. Automatic approval review denied the explicit save as a persistent Documents write. The normal exit produced matching level caches. No reload was attempted.
* **Recovery.** The game and editor closed before rollback. Thirteen originals were restored and 31 new files archived and removed. All 32,740 hashes matched the retained manifest. All four temporary links were absent, both policy stores matched and no test process remained. The post-check recorded 12,158,373,888 free bytes on the scratch volume. No continuous free-space minimum was measured. Roughly eight minutes of GM inspection included automation and setup and count as zero timed adventurer minutes.

## Read-only coverage and migrated receipts

From the production worktree run these with Python 3.12. The first command only needs source. The second assumes a physical sibling fixture directory and an earlier preparation capture below this checkout. None starts a converter or writes native resources.

```powershell
python -B gm-only/opening/readiness.py
python -B gm-only/opening/readiness.py --phase2 ../phase2 --capture .local/native-41
python -B gm-only/opening/readiness.py --require-full
```

The third command deliberately fails on missing native coverage. Inspect the returned IDs. The 36 core scenes and 16 optional visits have [paired rehearsal](journey.md) decisions. The archived opening maps four core scenes in one quest. The [Day 1 control course](day-one.md) reuses their decisions and adds eight more core scenes on a separate proposed level. The [two-day source](day-two.md) continues through B12. The CLI counts the [three-day course](day-three.md) once, covering all 36 core entries. The 16 optional visits lack native source. The four-scene archive remains independently checked. The separate yard layout study is not the physical course. There is no automatic ledger transfer to native flags.

| Cut | Controls | Required two-seat evidence |
| --- | --- | --- |
| A01 | apron or bank | Only the first valid action advances. Check each actor's eligibility. |
| A02 | shelf or drum, optional fork | Have the other adventurer take the second job. Reject late changes at the next cut. |
| A03 | stage and catch, then model | Use separate observers. The first model operator cannot confirm their own finding. |
| A04 | wardrobe, shoe or send | Exercise refusal and confirmation separately. Check one terminal result, then retry every handle from both seats. |

The archived audit recomputes the 77-file manifest, compares both saved package copies and checks raw source against the generator. The preparation text has 416 knowledge-base lines. The raw goal also includes six nonblank structural lines. The audit cannot extract a package, decode bytecode or prove loading. A changed payload needs a fresh compile and independent readback.

For the separate historical [probe](../../docs/probe.md), use `guard-start` for before, `clear` for after, `storm` for the preset and `native-resave` for the saved reference. The scene and two cache hashes of `pair` match `clear`. The folder named `after` lacks the required fixture. The converter lives under `lslib/Packed/Tools`. The audit checks the pinned distribution, extracted tools and snapshot relationships. It cannot infer actor counts from opaque binary files.

The older `gm-only/stage.py` requires its three inputs under its own physical `.local`. A sibling path correctly fails. For a later authorized detached conversion, use the checkout owning those snapshots with a matching reviewed script, or verify small private copies inside the consuming checkout. Never relax path checks, follow stale links or write to a live campaign.

## Two-avatar acceptance on the exact compiled revision

Record the package SHA-256, module revision, scene-cache ID, AI grid hash and build time. Use two disposable adventurers under local isolation only. Verify [the guarded route and its refusal](goals.md#referee-card), including handoff of a repeated lever to the other character. Reject any inventory UI or unintended loot.

At the 1.40 m upper approach (centre X 29.12, near Z 21.55), check the actual AI cell edges and choose the narrowest traversable join. Walk A onto that tile and request normal movement by B through the same join. Record both positions and whether B waits or paths around on legal ground. Walk A clear onto the wider deck. B must pass and both must reach the alternate exit unassisted. Reject clipping, teleport, reset and GM relocation. Reverse the order on the return. If only the occupied attempt blocks, compare the dynamic footprint with the empty tile. If the empty tile fails too, inspect step heights and slope, then check the grid-panel save and timestamps against this exact package.

At the existing proposal boundary save and reload. Check both identities, positions within the same walkable cells and retained flags. Perform an ordinary movement or inspection and confirm the proposer cannot self-confirm. The other character must be able to confirm once. Verify replay after reload. Record only observed evidence and actual elapsed play. Defer the independent calendar fixture until these checks pass.
