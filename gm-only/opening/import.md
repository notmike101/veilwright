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
| `VW_DeckCollision.GR2` beside Data | 37-box geometry aligned with the deck. See `.local/opening/deck/bounds.json` for bounds. This is **unbound**. There is no cooked physics resource. |
| `inspection-only.pak` and `SHA256SUMS` | 63 files from Mods and Public only. Seed map, probe images, AI and vision grids are excluded. The writer uses explicit relative paths because the CLI directory scan excluded this hidden parent. The package is version 13. A separate list and extraction via Divine matched every path and hash. |
| `compiler` and `readback` | Temporary independent checks. Exclude from distribution and backups. |

## Coordinates and dependencies

Map Blender `(east,north,up)` to `(24+east, up, 24−north)` on the unshifted seed terrain. Use a positive yaw around Y in radians for the model roots. The stored reference pose must put the asymmetric shelf east and the worktable west. The X compensation belongs in the [converter](convert.md). Read the final written file through GR2Reader before any post-load basis transform. The build checks the complete 16-bit index stream, model and mesh names, per-vertex position and UV0, Y up and metres. All five rendered meshes total 42,364 triangles. The legacy 444-triangle box study is for comparison. Use the two separate Cook inputs below.

The workshop maps are 1024-square RGBA8 DDS candidates with eleven mip levels each. Normal X occupies alpha. The physical map uses metal, roughness and constant occlusion. Base colour alone is marked sRGB. Inspect tangent handedness, highlights, mip bleed and channel interpretation in the editor. The package references the local Shared Base_PBR shader and checks its three enabled parameters by ID. It relies on the game for the shader itself. There are no copied Shared asset banks in the package.

[The placement plan](bindings.py) checks the support height and centre separation of the instances. This does not prove footprint clearance. The singer stands beside the stool. The handler and masks leave space around the wheel. The wardrobe and shoe controls sit on opposite sides of the table. The send control lies farther west. Eleven named floor levers inherit action type 8 from the local Shared template. Both pick-up and movement are disabled. Each rule checks the template event and the exact instance. Confirm the action names on hover and repeated pulls in the new game build. These levers can move mechanically on a rejected turn. Read the committed flags for the outcome.

## Check the batch before opening an editor

The [geometry builder](physics.py) welds outward-facing triangles at authored boundaries, drops interior faces and checks opposite edge pairs and signed volume. Both shells are Y-up metres at world (24,0,24) with identity rotation and unit scale. Preserve the local origin. Each comes as OBJ, DAE and GR2 in `Cook`. Compare their hashes with `Cook/physics.json`. They are source models. A GR2 file cannot serve as a cooked physics binary.

| Static mesh | Geometry | Target |
| --- | --- | --- |
| VW_Walk | 27 volumes, 2,204 triangles. Filled front and side steps, platform, climb, upper landing and descent. | VW_Deck with WalkOn enabled |
| VW_Barriers | 14 volumes, 1,824 triangles. Four posts, four wall sectors around the open slot, pier, table and four prop envelopes. | Invisible VW_Barriers with WalkOn disabled |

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

The script runs the DE utility once with `-i` against the new two-file directory. On this revision, the resulting SEBD files preserved all 1,104 vertices and 2,204 oriented triangles of VW_Walk and all 930 vertices and 1,824 oriented triangles of VW_Barriers. The Bullet sources reproduced byte for byte across three corrected builds. SEBD metadata varied. Preserve hashes for the specific chosen pair. The [negative tests](test_cook.py) rejected wrong versions, truncation, bad counts, changed poses or scale, reflection, reversed winding and invalid indices in memory for each shell.

Readback is specific to these single-shape DE outputs. It compares float32 positions, orientation and triangle multiplicity despite index reordering, plus observed identity pose and scale fields. It does not validate the entire acceleration tree, simulate contacts, register game resources or prove traversal. A layout change must stop packaging until examined. For a detached editor workspace, include `cook.py` beside `native.ps1`. The compiled package check reuses the same geometry verification on the final installed-format copies.

[bullet-source]: https://deb.debian.org/debian/pool/main/b/bullet/bullet_3.24+dfsg.orig.tar.xz
[bullet-manifest]: https://deb.debian.org/debian/pool/main/b/bullet/bullet_3.24+dfsg-2.dsc
[bullet-license]: https://github.com/bulletphysics/bullet3/blob/3.24/LICENSE.txt

## Next isolated editor pass

1. Only with separate authorization, use a clean editor workspace with no matching module or active saves. Preserve the earlier studio separately. Copy this edition's Data into the empty physical `.local/studio/data` in that workspace. Follow the [project link and cleanup procedure](../native.md). Do not run the old tile writer. The card PNGs are already in the level. The seed grids in the working tree are strictly for initial editing.
2. Stage just the two verified `.bullet` sources under the disposable project's `Public/<module>/Assets/Physics` directory. Import them separately in Resource Manager, allow the editor to cook them, and verify the resulting `.bin` geometry. Never prepopulate an editor test with the offline `.bin` files. Keep the central opening and stair profile. Avoid one convex hull. Inspect each resulting physical resource and bind to its target above. The [compiled check](native.ps1) expects individual PhysicsBank records in the module's existing asset bank. Its expected `Assets/Physics/<name>.bullet` source field and adjacent SEBD `.bin` payload follow local Shared references. Verify the editor's actual output conventions before accepting them. If formats or paths differ, inspect and update the allowlist against observed outputs. Never rename geometry into a physics file or use a different PhysX version to satisfy this check.
3. Check materials, blade orientation, handle reach and both stair heights. Regenerate all lighting probes. Use full AI generation and the **AI panel's Save** for AI, material, navigation portals and vision. Save the level. Render [the actual 4096-square map](cards.md) from final bounds. Generate story definitions, build and reload with zero diagnostics. Close editor and detach. Preserve the fresh outputs. If saving changed other resources, inspect those differences before packaging.
4. Use `& ./gm-only/opening/native.ps1 -Import $import -Phase2 ../phase2 -Python $python -Compiled`. The untested compiled route checks registrations, the expected local cook format, native story readback, fresh grids, map and lighting and the 77-entry allowlist. Treat serialization or naming differences as a review stop. The editor must supply real outputs before this can succeed. Inspect the new game-side scene cache before accepting any playable build.

## Two-avatar acceptance on the exact compiled revision

Record the package SHA-256, module revision, scene-cache ID, AI grid hash and build time. Use two disposable adventurers under local isolation only. Verify [the guarded route and its refusal](goals.md#referee-card), including handoff of a repeated lever to the other character. Reject any inventory UI or unintended loot.

At the 1.40 m upper approach (centre X 29.12, near Z 21.55), check the actual AI cell edges and choose the narrowest traversable join. Walk A onto that tile and request normal movement by B through the same join. Record both positions and whether B waits or paths around on legal ground. Walk A clear onto the wider deck. B must pass and both must reach the alternate exit unassisted. Reject clipping, teleport, reset and GM relocation. Reverse the order on the return. If only the occupied attempt blocks, compare the dynamic footprint with the empty tile. If the empty tile fails too, inspect step heights and slope, then check the grid-panel save and timestamps against this exact package.

At the existing proposal boundary save and reload. Check both identities, positions within the same walkable cells and retained flags. Perform an ordinary movement or inspection and confirm the proposer cannot self-confirm. The other character must be able to confirm once. Verify replay after reload. Record only observed evidence and actual elapsed play. Defer the independent calendar fixture until these checks pass.
