# GM only · Native rehearsal

**Historical preview at 04cab9c.** Use [the current import and two-player acceptance route](import.md) for the revised build. The tile, inventory and 242-file instructions below apply only to a separate checkout of that historical commit.

**Spoilers. Keep this off the player display.** This records the first official DE editor preview of the opening. Neither PAK belongs in the game. The physical level and module still reuse disposable IDs. A real release needs its own IDs and a clean scene cache.

## Observed in the engine

The starting point was production commit `157e3d9` and the original detached import from that revision. All 75 files in its editor copy matched before editing. Only the four project leaves were linked. No game client, lobby, extender or other player participated.

* DE editor 3.6.51.9303 loaded the original timber assembly and textured objects. The east approach and west table were distinguishable. The strong beam across the middle hides small objects and some actors at the default angle. The bright, flat ground is unfinished. Neither the individual normal and material channels nor foot clearances were instrumented. The editor reported serializer version differences, an off-module resource source-path warning and a CUDA cloth initialization failure. Resolve the resource warning before release.
* Render All Lightprobes produced four new textures and a probe record. Full generation in the AI panel produced a 130 × 130 grid. The panel's own Save wrote AI, material, portal and vision files of 533, 4,509, 119 and 7,774 bytes. AI generation reported 144 ms, vision 57 ms and material 11 ms. The previous room's 1,024-byte AI minimum would reject this smaller file. Keep that room's check intact. This level still needs height and barrier tests.
* Generate Definitions, Build and Reload succeeded. The native compiler logged zero errors and zero warnings. This count applies only to the story compiler. The 1,560,179-byte `story.div.osi` had SHA-256 `f89a4d2e67ec0bee9f5f3cb7c2642b3c1fd4e185db47aaa9d0e3858e406726da`. Reading back goal 65 recovered all 450 nonblank lines in order, including 11 UUID registrations and 14 guarded uses, after normalizing compiler variable names and event types.
* One preview avatar went from HUD X22 Y28 onto the front approach at X23 Y25, crossed to X29 Y26, reached X29 Y23 near the upper steps and arrived at X28 Y17 beside the foot of the alternate stairs. It returned to the start area. Those are observed route endpoints. They do not establish a step-by-step height profile or rule out shortcuts through scenery. Shelf and stage could open before enrollment. The first build gave random loot. Nothing was taken.
* The Shared chest's InventoryList contained RewardSmall. We overrode the list on the eleven instances, left the shared template intact, closed and reopened the level, and started a fresh preview. Using apron showed the correct A01 public notification and an empty inventory. Once the message cleared, closing and reopening it with the same avatar showed an empty chest without another visible response. The old Osiris log referred to a different level, so we discarded it as evidence. No direct DB write count, second seat, user authentication, saved progression, private delivery or remote audio is established.

The first preview ran approximately 10:12–10:17 Central including pauses for inspection. The corrected interaction was checked separately around 10:22. These are operator test windows. No minutes are credited toward the 24 hours of two-player play. The editor reopening verified persisted authoring data only.

## Reproduce with local licensed inputs

Follow [the detached import](import.md). Keep its `import-<nonce>` folder intact. Use the same verified local LSLib distribution and the exact matching manifest throughout a build. Different conversion runs may serialize equivalent placements differently. The current importer already writes the inventory fix. For the original trial it was applied to a separate copy after observing the defect.

1. With all programs closed, create a **new physical** `.local/studio/data` from the chosen import's Data. Never replace an existing tree. From the matching local Shared.pak use the verified extraction tool to read only `Public/Shared/Content/Assets/Items/[PAK]_Machines/_merged.lsf` to private scratch. Set `$reference` to that file. No stock data goes into Git.
2. For this temporary walking test run the following from the worktree root before attaching any links. Use the same Python executable as for import.

```powershell
& ./gm-only/opening/walk.ps1 -Phase2 ../phase2 -Reference $reference -Python $python
```

The writer references existing physics by ID, creates an invisible walkable root and checks 175 overlapping scaled floor instances. No original Bullet mesh is redistributed. The 37-box GR2 is still unbound. The workaround lacks wall, post and individual prop blockers. A clean detached rebuild independently matched all 203 instances by ID, template, name, position, rotation, scale and inventory-list shape.

3. Only under a separately approved isolation window, check for module conflicts, back up original files and verify effective isolation. Follow [the editor workflow](../native.md) for scoped links, lighting, grid generation, level save and story build. Use the [referee card](goals.md#referee-card). Close all clients, detach the links and verify restoration before the isolation expires.
4. With everything closed and the original import folder name in `$import`, run the following detached check. It validates the **same import**, the engine outputs and the emitted source. Use trusted project-generated files only.

```powershell
& ./gm-only/opening/native.ps1 -Import $import -Phase2 ../phase2 -Python $python
```

The tool extracts the authored goal from the actual story binary and compares it with the generated goal. It drops old probe textures, PNG cards, the seed world map, loose story sources, intermediate logs and editor metadata. The rehearsal output under `.local/opening/rehearsal-<nonce>` contains a 242-entry v13 PAK, a checksum list and a full extraction. [The writer](pack.ps1) verifies every path and extracted byte hash. The first private PAK was 6,602,661 bytes. A scratch copy with a seed grid, another with one inherited reward and another with both text copies changed behind the compiler were each rejected. Keep the rehearsal and derived inputs local.

## Remaining acceptance route

Replace the overlap approximation with final walk surfaces and blockers. Prove the avatar cannot cross the blind and can use both stairs without clipping, including two characters passing. Replace visible chest inventory interactions with readable in-world controls. Rebuild all dependent outputs. Use the green folded-map World Map Renderer with this level's actual bounds, then author all three scene images. Do not carry over the prior room's bounds or scene cards. Build a fresh complete package and verify new scene-cache IDs before testing the game. Rehearse [both roles and the proposal boundary](goals.md#referee-card), reload, replay and refuse. Only after those pass test the independent calendar transition. Keep personal cues disabled throughout.
