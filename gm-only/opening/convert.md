# GM only · Offline GR2 round trip

[convert.py](convert.py) makes six local static model candidates from project-authored DAE files. No game, editor, network, user profile or running session is involved. It uses the same DOS2 DE conversion path as [dial.py](../dial.py).

## Run

Use the reviewed [LSLib 1.20.4 release](../../docs/probe.md#capture-a-local-fixture). Its phase directory must contain `ExportTool-v1.20.4.zip` and a clean extraction under `lslib/Packed/Tools/`. The script checks the pinned archive SHA-256 and compares the file list and contents of all 49 tool files against that archive before invoking Divine.

From the repository root, build the four [workshop DAEs](export.md) in `.local/opening/geometry/` and the two deck DAEs in `.local/opening/deck/`. Preserve any manual edits to the generated outputs before running this command.

```text
python -B gm-only/opening/convert.py
```

The default tool directory is `.local/phase2/`. In a sibling production worktree with the verified directory one level above it, append `--phase2 ../phase2`. Append `--group geometry` or `--group deck` to select one batch. The converter works in a temporary directory inside `.local/opening/converted/` and replaces each matched pair of `<stem>.GR2` and `<stem>-check.dae` files there after that model passes. A later failure can leave an earlier pair updated. Stop downstream builds on a failed run.

## Results on the six authored meshes

The mesh name and readback node name equal the file stem. Readback XML IDs use `<stem>-geom` and `<stem>-node`. Each GR2 has a single mesh and a placeholder model named `Unnamed`. A later VisualBank preparation step needs to name that model and select indices as in [layout.ps1](../layout.ps1). There are no assigned engine resource UUIDs at this stage.

| Stem | GR2 vertices | Triangles | X × Y × Z in metres |
|---|---:|---:|---|
| VW_Drum | 17,471 | 17,902 | 1.568 × 1.015 × 1.183491 |
| VW_Model | 9,836 | 5,890 | 1.810 × 1.250 × 0.979 |
| VW_Shoe | 9,584 | 8,276 | 0.129581 × 0.243918 × 0.314964 |
| VW_Stool | 10,687 | 6,756 | 0.436 × 0.450768 × 0.436 |
| VW_Deck | 58,940 | 31,990 | 64 × 5.920 × 64 |
| VW_DeckCollision | 1,176 | 588 | 25.5 × 5.920 × 25.5 |

Direct inspection with LSLib GR2Utils reported one unit per metre, Y up, and identity initial placement. With X east, Y up and Z south, the visual runs from (−32, 0, −32) to (32, 5.92, 32). The proxy extends only to ±12.75 on X and Z. These are model-space measurements. The returned XML omits the explicit up-axis and uses default units, so the script compares positions directly. The collision candidate is geometry only. It has no physics binding or verified walkability.

## Why the scratch DAE differs

A direct Divine round trip mirrored the asymmetric X bounds and reversed triangle winding. The script negates X in positions and normals and reverses winding in a temporary DAE. The intermediate GR2 now matches the authoring frame **when decoded with GR2Utils.LoadModel**. That call applies a post-load reflection. The [binding step](import.md) writes its result and checks the final file with the raw GR2 reader, which skips that reflection. Compare the raw deck and shelf positions with the level controls in the editor before trusting the in-game orientation. GR2 stores the inverted V coordinate, and Divine reverses that step on readback.

In the unadjusted conversion, half-float UV storage collapsed 212 narrow triangles on two scribed rings and reversed one triangle on the bench. The script predicts the effect of storing U and 1−V at that precision. For each affected triangle it splits just one UV corner and chooses the smallest successful shift among four neighbouring samples. This preserves the neighbouring faces, original texture tile and geometry. It changes the vertex counts on those two meshes. The source DAEs remain unchanged.

All 42,808 triangles passed an ordered corner comparison on a repeat run. The largest absolute component errors were below 0.00000051 m for positions, 0.000265 for normals and 0.000395 for UVs. The script rejects errors above 0.000002 m, 0.005 and 0.0007 respectively. It also checks finite streams, triangle counts, index ranges, positive UV area and unchanged atlas cell. An in-memory test with a bad triangle count failed as expected. The checks assume the project's single-mesh, single-UV layout.

Native shader bindings, physics, model placement and player visibility still require separate testing. A successful file conversion cannot establish any of them.
