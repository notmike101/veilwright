# GM only · first native room

**Spoilers.** This is the playable mechanical core of [scene 1](book.md), a short preview. The full three-exchange crisis, characters, dialogue, losses and return visit still need staging. Use the two Blender boards to plan sightlines. The native room uses its own dimensions and assets.

## What to play

Enter from the south. West and east are separate routes past a tilted tide gauge. A crossover leads to the north control. The initial build uses two working containers as interaction proxies. They can still generate ordinary loot. Replace those before balancing.

| Fresh preview | Action | Consequence |
| --- | --- | --- |
| A | Use the west container, then east, then west again | Launch and ledger secured separately. Two private lines, no third line. The gate remains free |
| B | Use the north lever first, then the west container | Catch both at once and hold the gate. One private line. West cannot claim a second rescue |

[The Osiris goal](VW_A01.txt) registers the three item UUIDs on editor startup or new Game Master play. It requires a controlled player, excludes the GM and inventory items, checks the world flags and addresses the actor directly. A world flag closes each action for the party. A separate object flag identifies the character who did it. The lever sets the gate flag and both recovery flags. It does not grant the actor the two other private observations. The gate consequence is currently a stored fact. There is no gate animation or physical blockage yet.

## Private authoring workspace

Use Windows, PowerShell 7.3+, Python 3.12, [the installed DE editor and DLC](../docs/integration.md#build-a-disposable-room) and LSLib 1.20.4. Start in the checkout. Set `$data` to the licensed game's absolute `DefEd/Data` path. Work from an empty test campaign. Back up and hash the existing profiles, campaign inventory and game settings first. Check free space and stop if a target already belongs to another project.

The public files describe the authored additions. A fresh clone lacks the private, editor-generated seed, generated grids, game data and captures. The current scripts deliberately check one exact seed. To start independently, create a new GM-only add-on named VWStage01 in the DE editor, make a basic 64 × 64 level called VW_A01 with **Is Game Master Level** enabled, keep the four starts, and place one CONT_Humans_Citz_Chest_A at approximately (4.429, 0, 6.605), scale 1 and no rotation. Save and close. Record the actual module and seed item IDs. A new editor project will assign new IDs. Update the folder and item references consistently in the GM scripts, goal and both PowerShell checks for that copy. Never rename another installed module to satisfy the checks.

The tested project folder is `VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b`. Within each of `Mods`, `Public`, `Projects` and `Editor/Mods`, copy **only that folder** into matching subdirectories under `.local/studio/initial` and `.local/studio/data`. Keep the initial snapshot immutable. Compare relative file paths and SHA-256 hashes before archiving the four originals outside game discovery. The editor and game must be closed. Never link a whole parent, replace existing paths or link any ordinary profile or save.

### Generate and stage

```powershell
$tools = (Resolve-Path .local/phase2/lslib/Packed/Tools).Path
python -B gm-only/dial.py
./gm-only/layout.ps1 -DataPath $data
```

[The mesh generator](dial.py) writes an original Y-up Collada model, converts to GR2 and back, and checks for one geometry with 1,284 triangles. Back up manual changes to the three `VW_Dial*` working files first. [Layout](layout.ps1) generates a new private `layout-*/payload` tree. It uses the installed Shared template index locally, checks the seed, moves the terrain origin to (−8, 0, −8), writes 52 placements and reads their IDs, transforms and template references back. The seed remains in place for 53 total. Only the printed payload belongs in the working copy. Never copy the extracted reference directory.

The dial uses a custom root template and VisualBank entry. A simple instance override reverted to the stock visual on reopening. The final mesh has 3,852 vertices, 16-bit indices and one material slot. The stone material and provisional pillar collision are references to locally installed resources. Only the original generator and binding instructions are public. Replace that collision proxy and check the camera, edge clearance and paths for two adventurers before release.

With the editor closed and a verified backup, overlay the payload by relative path onto a fresh working copy of the seed in `.local/studio/data`. Only the terrain placement should replace an existing seed file. Keep bracketed resource names literal. Put `gm-only/VW_A01.txt` in `Mods/<folder>/Story/RawFiles/Goals/` unchanged. Avoid copying compiled stories between projects.

```powershell
./gm-only/links.ps1 -DataPath $data -Action Attach
```

The [junction helper](links.ps1) checks each parent and resolved target. Run it in a shell that can see the desktop processes. It exposes the four project leaves under the game's Data tree. Open the official editor and check the original dial and both approaches. In the AI panel choose full generation, confirm the 130 × 130 grid and click **the panel's own save button**. Saving the level alone left stale grids in this trial. Verify AI, material, vision and navigation outputs on disk. The measured sizes were 1,134, 4,509, 28,578 and 119 bytes respectively. Changes to geometry invalidate those reference sizes.

### Build and play in the editor

Open Story Editor from the scroll icon. Generate definitions, then use **Build & Reload** (Ctrl+F7). Require both a successful build and a story reload. Use game preview with a controlled actor. Capture the private Osiris trace after route A as `.local/studio/pair.log`. Reset the preview state, reload the level (Ctrl+F8 in this run), play route B and keep its trace as `.local/studio/alternate.log`. Keep these traces out of Git. Save, close the editor and confirm it exited. If shutdown stalls, preserve the working tree and logs and verify no writer before attempting recovery. Do not detach while the editor is running.

```powershell
./gm-only/links.ps1 -DataPath $data -Action Detach
python -B gm-only/preview.py
python -B gm-only/check.py
./test/story.ps1 -DataPath $data -ToolsPath $tools -Package -Scene
```

[Replay](preview.py) checks exact event order, acting character, target, text and flags against the authored goal. In two real previews five uses produced three targeted notifications, three actor flags, eight global flag events and two suppressed repeats. The two observed outcomes feed separate temporary SQLite histories as `both` and `bar`. Closing and reopening each database preserves the result and rejects duplicate commits. This is an offline translation with a synthetic actor. The live game does not write that database yet.

### Package, bind and verify

The story test checks the GM target, rejects a deliberately broken notification call, then validates the real goal. [The file list](payload.ps1) excludes editor metadata outside the runtime module, generated stories, source models and unrelated files. The tested PAK held 80 entries. Listing, extracting and comparing every file to its source passed. Keep the PAK private because the inputs include licensed resources. The scene and bridge are separate packages.

1. Confirm there are no attached loose project directories. Copy the verified package into an unoccupied filename in the DE user Mods directory. Record its hash. Use **Game Master → Prepare Campaign** and create a fresh disposable campaign with only this add-on enabled. Do not host.
2. Add a map pin, right-click it, bind a new level and select VW_A01 under Level Templates. Choose **Apply**, open **Scenes**, right-click the card and select **Load Scene Level**. Wait for the objects to finish streaming. The test showed the custom model and both approaches. The thumbnail was white and the floor too bright. Rebuild the preview and tune terrain materials and exposure before player review.
3. Save Campaign. Keep the native compilation files as described in [the preparation capture](../docs/live.md#verify-native-compilation). After a clean exit compare the campaign and active session trees. In a fresh private capture directory keep their final matching metadata as `campaign.lsf` and `active.lsf`, the captured `Story/`, the campaign's `GMScenes.lsf` and its `LevelCache/`. Point `$capture` at that directory.

```powershell
./test/preparation.ps1 -CapturePath $capture -ToolsPath $tools -Scene
```

The game compiled one exact goal with zero errors and warnings, producing a 1,552,551-byte story. The saved card referenced one matching level cache. All three UUID and template pairs survived. A detached negative control changed one UUID and correctly failed the check. This says nothing yet about a new client joining or a save restoring running rules.

Archive the exact temporary PAK, new campaign and matching temporary session outside game discovery. Verify paths, creation times and hashes before removing only those copies. Compare any generated debug profile to the baseline. Restore only settings changed by the test from verified backups. Check that all four links are absent and physical project files remain. The completed solo test left 11 settings and 18 game files matching original hashes, with all 178 original campaign files unchanged in size and modification time.

Next verify [isolated multiplayer](../docs/integration.md#next-isolated-acceptance-test), then build the timed crisis, gate blockage and altered return. Keep the [separate media check](media.md) independent until there is a registered sound resource and visible vignette on a player client.
