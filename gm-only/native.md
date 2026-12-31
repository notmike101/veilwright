# GM only · two connected encounters

**Spoilers.** This is a short mechanical preview of [scenes 1 and 2](book.md) on one continuous native level. Allow roughly 2–5 minutes for the present route. The 25 and 45 minute design budgets require the full timed crisis, investigation, dialogue, losses and return visit. Never count a branch or a repeat as extra play time. Use the two Blender boards to plan sightlines. The native room uses its own dimensions and assets.

## What to play

Enter from the south. West and east are separate routes past a tilted tide gauge. A crossover leads to the north control. The initial build uses two working containers as interaction proxies. They can still generate ordinary loot. Replace those before balancing.

| Fresh preview | Action | Consequence |
| --- | --- | --- |
| A | Use the west container, then east, then west again | Launch and ledger secured separately. Two notifications, no third line. The gate remains free |
| B | Use the north lever first, then the west container | Catch both at once and hold the gate. One notification. West cannot claim a second rescue |

[The Osiris goal](VW_A01.txt) registers six item UUIDs and two resident UUIDs on editor startup or new Game Master play. It requires a controlled player, excludes the GM and inventory items, checks the world flags and addresses the actor directly. A world flag closes each action for the party. A separate object flag identifies the character who did it. The lever sets the gate flag and both recovery flags. It does not grant the actor the two other private observations. The second resident responds to the gate state. There is no gate animation or physical blockage yet.

### Second area

Follow the widened crossing north. On first sight each civilian receives an authored name. Nel moves clear when the launch is secured. The first loft interaction commits the earlier outcome, including a bypass. Orr moves to brace the gate only if it carries the extra load. Otherwise he describes the delayed bell. The two readings set a split flag when combined. Each actor can check each side once until the inspection closes. The closing control cuts off further readings.

| Fresh preview | Sequence | Expected trace |
| --- | --- | --- |
| C | Bar, west reading, east reading, close, west again | Four notifications, two completed moves and a suppressed repeat |
| D | Walk past the first controls, east reading, close | Two notifications, neither rescue flag, alternate reply and no completed move |

The live bridge trial showed that an actor argument does not guarantee a private subtitle. All current lines must be safe to overhear. The actor flags record actions, never knowledge exclusive to one human. The two civilian appearances use licensed templates by reference. Their names, placement, blocking and scripted reactions are original. No custom character meshes or delivered voices yet.

## Private authoring workspace

Use Windows, PowerShell 7.3+, Python 3.12, [the installed DE editor and DLC](../docs/integration.md#build-a-disposable-room) and LSLib 1.20.4. Start in the checkout. Set `$data` to the licensed game's absolute `DefEd/Data` path. Work from an empty test campaign. Back up and hash the existing profiles, campaign inventory and game settings first. Check free space and stop if a target already belongs to another project.

The public files describe the authored additions. A fresh clone lacks the private, editor-generated seed, generated grids, game data and captures. The current scripts deliberately check one exact seed. To start independently, create a new GM-only add-on named VWStage01 in the DE editor, make a basic 64 × 64 level called VW_A01 with **Is Game Master Level** enabled, keep the four starts, and place one CONT_Humans_Citz_Chest_A at approximately (4.429, 0, 6.605), scale 1 and no rotation. Save and close. Record the actual module and seed item IDs. A new editor project will assign new IDs. Update the folder and item references consistently in the GM scripts, goal and both PowerShell checks for that copy. Never rename another installed module to satisfy the checks.

The tested project folder is `VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b`. Within each of `Mods`, `Public`, `Projects` and `Editor/Mods`, copy **only that folder** into matching subdirectories under `.local/studio/initial` and `.local/studio/data`. Keep the initial snapshot immutable. Compare relative file paths and SHA-256 hashes before archiving the four originals outside game discovery. The editor and game must be closed. Never link a whole parent, replace existing paths or link any ordinary profile or save.

### Generate and stage

```powershell
$tools = (Resolve-Path .local/phase2/lslib/Packed/Tools).Path
blender --background --factory-startup --python-exit-code 1 --python gm-only/scene.py -- --cards
python -B gm-only/dial.py
./gm-only/layout.ps1 -DataPath $data
```

[The mesh generator](dial.py) writes an original Y-up Collada model, converts to GR2 and back, and checks for one geometry with 1,284 triangles. Back up manual changes to the three `VW_Dial*` working files first. [Layout](layout.ps1) generates a new private `layout-*/payload` tree. It uses the installed Shared template index locally, checks the seed, moves the terrain origin to (−8, 0, −8), sets the night atmosphere, writes 97 item placements and two residents and reads their IDs, transforms and template references back. The seed remains in place for 98 items. The Blender command writes five original views and editable scenes under `.local/studio/sequence/cards`. The published [cards](cards/) contain only the reviewed PNGs. The layout uses the two thumbnails and banner. Put copies of first.png and second.png named VW_first.png and VW_second.png in the disposable GM active session, use Reload Assets and save the campaign. Verify the saved image hashes against the renders. Check art selection and framing in the vignette UI separately. Only the printed payload belongs in the working copy. Never copy the extracted reference directory.

The dial uses a custom root template and VisualBank entry. A simple instance override reverted to the stock visual on reopening. The final mesh has 3,852 vertices, 16-bit indices and one material slot. The stone material and provisional pillar collision are references to locally installed resources. Only the original generator and binding instructions are public. Replace that collision proxy and check the camera, edge clearance and paths for two adventurers before release.

With the editor closed and a verified backup, overlay the payload by relative path onto a fresh working copy of the seed in `.local/studio/data`. Review changes to the terrain placement, level meta.lsb and three preview images against the seed before replacing them. Keep bracketed resource names literal. Put `gm-only/VW_A01.txt` in `Mods/<folder>/Story/RawFiles/Goals/` unchanged. Avoid copying compiled stories between projects.

```powershell
./gm-only/links.ps1 -DataPath $data -Action Attach
```

The [junction helper](links.ps1) checks each parent and resolved target. Run it in a shell that can see the desktop processes. It exposes the four project leaves under the game's Data tree. Open the official editor and check the original dial and both approaches. In the AI panel choose full generation, confirm the 130 × 130 grid and click **the panel's own save button**. Saving the level alone left stale grids in this trial. Verify AI, material, vision and navigation outputs on disk. The first build's measured sizes were 1,134, 4,509, 28,578 and 119 bytes respectively. Changes to geometry invalidate those reference sizes.

### Render the scene map

After saving the geometry and grids, keep the bounds computed by the editor. Reapplying the layout metadata would restore the seed bounds. The [editor thumbnail](https://docs.larian.com/Working_with_levels#Adding_a_custom_level_thumbnail) is separate from the map shown on the game scene card.

In **World Map Renderer** (green folded map on the toolbar), click the plus below **Render All** to add a MiniMap. Use 4096 × 4096, no hidden objects and these bounds for this layout only.

| Corner | X | Y | Z |
| --- | ---: | ---: | ---: |
| Min | −10.991144 | −10 | −8.50 |
| Max | 26 | 20 | 44 |

Choose **Render All**. The renderer wrote `WorldMap/MiniMap.dds` and `WorldMap/MiniMap.lsb` even when the unnamed panel preset was discarded. The saved map had width and height 52.5, WorldX 7.50443 and WorldZ 17.75. Packaging rejects either file if it still matches the seed under `.local/studio/initial`. This catches an untouched template. Check framing visually in the actual game after each layout change.

### Build and play in the editor

Open Story Editor from the scroll icon. Generate definitions, then use **Build & Reload** (Ctrl+F7). Require both a successful build and a story reload. Use game preview with a controlled actor. Capture the private Osiris trace after route A as `.local/studio/pair.log`. Reset the preview state, reload the level (Ctrl+F8 in this run), play route B and keep its trace as `.local/studio/alternate.log`. These two traces are historical controls. For the expanded build save fresh C and D traces under `.local/studio/sequence/route.log` and `.local/studio/sequence/bypass.log` respectively, resetting the world between runs. Keep these traces out of Git. Save, close the editor and confirm it exited. If shutdown stalls, preserve the working tree and logs and verify no writer before attempting recovery. Do not detach while the editor is running.

```powershell
./gm-only/links.ps1 -DataPath $data -Action Detach
python -B gm-only/preview.py
python -B gm-only/check.py
./test/story.ps1 -DataPath $data -ToolsPath $tools -Package -Scene
```

[Replay](preview.py) checks exact event order, acting character, target, text and flags against the authored goal. The four editor traces cover 12 uses, nine notification calls and three suppressed repeats. The new traces check both names, alternative reactions and move completion events. They add `bar → split` and `neither → east` to the earlier single-decision controls. Closing and reopening each database preserves the result and rejects duplicate commits. This is an offline translation with a synthetic actor. The live game does not write that database yet.

### Package, bind and verify

The story test checks the GM target, rejects a deliberately broken notification call, then validates the real goal. [The file list](payload.ps1) excludes editor metadata outside the runtime module, generated stories, source models and unrelated files. The expanded PAK held 128 entries. Listing, extracting and comparing every file to its source passed. Keep the PAK private because the inputs include licensed resources. The scene and bridge are separate packages.

1. Confirm there are no attached loose project directories. Copy the verified package into an unoccupied filename in the DE user Mods directory. Record its hash. Use **Game Master → Prepare Campaign** and create a fresh disposable campaign with only this add-on enabled. Do not host.
2. Add a map pin, right-click it, bind a new level and select VW_A01 under Level Templates. Choose **Apply**, open **Scenes**, right-click the card and select **Load Scene Level**. Wait for the objects to finish streaming. The test showed the custom model and both approaches. The thumbnail was white and the floor too bright. Rebuild the preview and tune terrain materials and exposure before player review.
3. Save Campaign. Keep the native compilation files as described in [the preparation capture](../docs/live.md#verify-native-compilation). After a clean exit compare the campaign and active session trees. In a fresh private capture directory keep their final matching metadata as `campaign.lsf` and `active.lsf`, the captured `Story/`, the campaign's `GMScenes.lsf` and its `LevelCache/`. Point `$capture` at that directory.

```powershell
./test/preparation.ps1 -CapturePath $capture -ToolsPath $tools -Scene
```

The earlier 80-entry build compiled one exact goal with zero errors and warnings, producing a 1,552,551-byte story. The saved card referenced one matching level cache. All three UUID and template pairs survived. A detached negative control changed one UUID and correctly failed the check. This says nothing yet about a new client joining or a save restoring running rules.

The first expanded preparation saved an unbound campaign. Capture the two matching metadata files, the saved GMScenes.lsf and Story as above. Run `./test/preparation.ps1 -CapturePath $capture -ToolsPath $tools -Scene -Unbound` only for an empty scene list. This passed with one exact goal, zero errors and warnings and a 1,559,977-byte story. Both original images survived saving. The new lighting and routes were previewed in the editor. A separate disposable copy then passed the bound check. In **Scenes**, right-click the empty list, choose **Create New Scene**, name the card, filter for VW_A01 and choose **Apply**. Right-click the card and choose **Load Scene Level**. After streaming, use **Save Campaign**. This works without adding a map pin. Verify the active session against the campaign by path and hash, capture the new level cache and rerun without `-Unbound`.

The first bound 128-file package SHA-256 was `40cc04add922ac46e709e6c46bf6af71776bfdf472ce842fc35fda73f2a57dcf`. A clean rebuild matched. The compiler output was again 1,559,977 bytes. All six interaction and two resident UUID/template pairs matched. Changing one resident UUID in a separate cache copy failed the test. The junction saved to the project volume, and both vignette images retained their hashes. This verifies the authored starting state only. A running save with party choices still needs a playthrough.

The custom model and set appeared. Both picker and map showed white despite the three PNG files. The editor's WorldMap/MiniMap.dds still matched the original seed. The selected atmosphere left the terrain visibly overexposed. The second bound package used the new map and night atmosphere. Its SHA-256 was `32677ba6226007108248329b4424d9a2c3c27a5341748a68202ed9e2938f0cc7`. The rebuild matched. A new solo preparation launch reopened the earlier scene with byte-identical level cache. The scene card and GM map now showed the terrain. Warm pools of light were distinct on the cooler ground. The edges still need dressing and the map includes some empty perimeter. The [illustration check](media.md#saved-gm-illustration) passed on the new save.

Archive the exact temporary PAK, new campaign and matching temporary session outside game discovery. Verify paths, creation times and hashes before removing only those copies. Compare any generated debug profile to the baseline. Restore only settings changed by the test from verified backups. Check that all four links are absent and physical project files remain. The completed solo test left 11 settings and 18 game files matching original hashes, with all 178 original campaign files unchanged in size and modification time.

Next verify [isolated multiplayer](../docs/integration.md#next-isolated-acceptance-test), then build the timed crisis, gate blockage and altered return. Keep the [separate media check](media.md) independent until there is a registered sound resource and visible vignette on a player client.
