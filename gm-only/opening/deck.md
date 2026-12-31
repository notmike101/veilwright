# GM only · Structural set and collision study

Run [deck.py](deck.py) from the worktree root with Blender 5.2 on PATH. It rebuilds the structural parts of [setwork.py](setwork.py) in an empty background session and writes three files under `.local/opening/deck/`. It uses [block.json](block.json) for the markers and the [workshop exporter](export.md) for UV0, XML and checks. No render or game files are required.

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python gm-only/opening/deck.py
```

| File | Contents | Indexed corners | Triangles |
|---|---|---:|---:|
| VW_Deck.dae | Floorboards, skirt, fixed frame and trim, four approaches including upper flight and return, stone blind and pier, freestanding worktable | 6,072 | 3,036 |
| VW_DeckCollision.dae | 37 closed rectangular solids in one geometry | 888 | 444 |
| bounds.json | Level ID, origin, axes, mesh bounds, triangle counts and 37 individually named boxes with min and max corners | | |

Both meshes have the **same pivot at bank grade**. Place them at the same level origin with unit scale and zero rotation. Do not centre on the bounding box. The DAEs and JSON use metres in east, up, south order. Their common min is `[-8.67, 0, -6.764]` and max is `[7.035, 5.92, 3.4025]`. Blender and the marker file use east, north, up. Convert a marker `(x,y,z)` to `(x,z,-y)` once. The asymmetric table sits to the west at negative X. Verify that side after conversion. Use the workshop atlas with the visual only. Neither file binds materials or a physics resource.

## Placement notes in Blender metres

* Approach the front at x 0 from y −4, reaching the 0.48 m deck past y −2. Both lateral flights run along y −0.56 between |x| 6 and 7.035. Use the east flight to reach the lower lane.
* The upper route uses x 5.14. Enter at y 0.52, pass the 1.68 m shelf at y 3.2, descend to grade by y 6.764, then turn east **after** clearing the rails. The two trestles nearest this route stand at x 4.13. The blind blocks the direct north shortcut. Its free central opening spans x ±0.285 and z 1.704–2.125 across y 3.955–4.345.
* The table spans x −8.67 to −7.53, y 0.34 to 1.66. This narrower replacement for the studio table keeps the existing shoe target at (−8.1, 1, 0.85). The wardrobe marker underneath is a reference point. Stand west at (−9.15, 0.38) or south at (−8.1, −0.3). Sol's centre at x −9.12 has 0.45 m lateral clearance. Verify actual body radii, reach and crowding before using either stop.

## Evidence and limits

Two Blender 5.2.1 runs produced byte-identical DAEs and JSON. The script rechecks the XML, padded single-tile UVs, dimensions, all 32 stair and shelf board centres against collision heights, marker elevations except the table base, and both table approaches. Height samples spaced 1 mm apart along the front, lateral and upper tracks have consecutive changes below 0.18 m. The samples use a flat bank at zero wherever there is no box. The bank itself must be provided by the level.

The proxy intentionally fills the spaces under the table, stairs and platform. It closes plank seams and approximates the staggered blind as four blocks around its opening. Thin straps, rails, diagonal braces and overhead beams are visual only. Screens, loose equipment, fabric, actors and active objects stay separate. Use the box list if the physics importer needs individual shapes. Combining all corners into a single convex hull would close the routes.

These checks measure heights at points. They do not test actor capsules, AI grid generation, line of sight, pathfinding, native material assignment or collision binding. In an authorized native pass, inspect the front and west orientation, bake the grid, walk both directions on each flight, try two actors passing and confirm the blind stops a direct crossing.
