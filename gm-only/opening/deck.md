# GM only · Structural set and collision study

Run [deck.py](deck.py) from the worktree root with Blender 5.2 on PATH. It rebuilds the structural parts of [setwork.py](setwork.py) in an empty background session and writes three files under `.local/opening/deck/`. It uses [block.json](block.json) for the markers and the [workshop exporter](export.md) for UV0, XML and checks. No render or game files are required.

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 2 --python gm-only/opening/deck.py
```

| File | Contents | Indexed corners | Triangles |
|---|---|---:|---:|
| VW_Deck.dae | Floorboards, skirt, fixed frame and trim, four approaches including upper flight and return, stone blind and pier, freestanding worktable, paved court, six benches and [riverfront](quayside.py) | 58,940 | 31,990 |
| VW_DeckCollision.dae | 49 closed rectangular solids in one geometry | 1,176 | 588 |
| bounds.json | Level ID, origin, axes, mesh bounds, triangle counts and 49 classified boxes with corners, centres and full dimensions | | |

Both meshes have the **same pivot at bank grade**. Place them at the same level origin with unit scale and zero rotation. Do not centre on the bounding box. The DAEs and JSON use metres in east, up, south order. The visual extends to ±32 m east and south, the collision proxy to ±12.75 m. Both span 0–5.92 m vertically. Blender and the marker file use east, north, up. Convert a marker `(x,y,z)` to `(x,z,-y)` once. The asymmetric table sits to the west at negative X. Verify that side after conversion. Use the workshop atlas with the visual only. Neither file binds materials or a physics resource.

Run the [existing conversion](convert.md) again for the changed pair before regenerating any downstream import. Use this command from the worktree root when the verified private tools are in the sibling phase directory.

```text
python -B gm-only/opening/convert.py --phase2 ../phase2 --group deck
```

## Site review

After building the [four workshop meshes and maps](export.md) and the [placement manifest](import.md), run the command below. It stages the five DAEs from their exported vertices and maps, in Blender only. Inspect `.local/opening/geometry/VW_Site.png` against [the checked view](views/site.png). Run [audit.py](audit.py) with `--collect` only when all earlier renders are present.

```text
blender --background --factory-startup --disable-autoexec --offline-mode --python-exit-code 2 --python gm-only/opening/atlas.py -- --site
```

Keep the spectator aisle open. The brass strips point to the front steps and the seats turn the audience's sidelong view into a choice in [the table guide](table.md). Use the wet cloth, timber racks, houses and mooring as bearings. Beyond the rope, 19.85 m of scenery on each side screens the terrain edge. It has no authored walk surface. The water is a fabric-colour stand-in. The tree silhouettes and repeated roof profiles need another art pass. At the widest overview the backing itself has an edge. Reject exposed void at any ordinary player zoom or heading.

## Camera clearance

The native candidate replaces the two 9.12 m crossbeams with four 2.04 m lifting arms. The original side members and diagonal knees carry them in pairs. Each arm has an iron collar, two cheeks, an oak sheave and a brass pin. The open centre between the end caps is just under 5 m wide. The [studio study](setwork.py) still shows the earlier full spans.

The exporter compares both arrangements in memory. It casts 15 m rays towards north and south and 20° to either side of each, in 5° elevation increments from 40° through 75°. Four points represent small objects near the floor and two standing actors. In Blender coordinates those points are `(0,−1,0.72)`, `(0,0.45,0.72)`, `(0.95,0.4,2)` and `(−0.85,0.34,2)`. The two original beams intercepted **23 of 192** rays. The revised structural model intercepted **0 of 192**. The script asserts both original spans interfere and all revised samples are clear. This isolates the structure. Native camera settings, silhouettes at other angles and additional scene occupants still need review in the editor.

## Placement notes in Blender metres

* Approach the front at x 0 from y −4, reaching the 0.48 m deck past y −2. Both lateral flights run along y −0.56 between |x| 6 and 7.035. Use the east flight to reach the lower lane.
* The upper route uses x 5.14. Enter at y 0.52, pass the 1.68 m shelf at y 3.2, cross the landing to y 4.5, descend to grade by y 9, then turn east **after** clearing the rails. The two trestles nearest this route stand at x 4.13. The blind blocks the direct north shortcut. Its free central opening spans x ±0.290 and z 1.6995–2.1285 across y 3.955–4.345.
* The table spans x −8.67 to −7.53, y 0.34 to 1.66. This narrower replacement for the studio table keeps the existing shoe target at (−8.1, 1, 0.85). The wardrobe marker underneath is a reference point. Stand west at (−9.15, 0.38) or south at (−8.1, −0.3). Sol's centre at x −9.12 has 0.45 m lateral clearance. Verify actual body radii, reach and crowding before using either stop.

## Collision handoff

Every box has its existing `id`, a `kind`, a Boolean `blocker` and four ordered three-component fields. `min` and `max` are absolute corners in local Y-up metres. `centre` is their midpoint. `size` is full width, height and depth. For placement on the rehearsal terrain, add the level offset `[24,0,24]` once to the centre. Use `max[1]` to place the walking plane. Preserve the original order if reusing identifiers from [the walking experiment](walk.ps1).

| Kind | Count | Blocker | Shape |
|---|---:|:---:|---|
| `walk` | 27 | false | Deck, stair and landing volumes |
| `post` | 4 | true | Timber cores 0.31 × 5.46 × 0.31 m, beginning at height 0.46 m |
| `wall` | 4 | true | Lower and upper courses with a separate block on either side of the 0.580 × 0.429 m opening |
| `pier` | 1 | true | Two adjacent stones treated as one 0.44 × 2.48 × 1.49 m solid |
| `table` | 1 | true | Full 1.14 × 0.85 × 1.32 m working envelope |
| `bench` | 6 | true | Seat and drape envelopes, 4.8 × 0.508 × 0.465 m |
| `rail` | 2 | true | Straight 9 cm wide barriers down the return, approximating the sloping handrails |
| `perimeter` | 4 | true | 0.6 m thick closed ring. Inner faces 12.15 m from the origin, 1.1 m high |

The wall volumes fill mortar seams. The upper sector includes the sill overhang across its depth. This overestimates the stone below the sill by 85 mm on each face. In each of the visible and proxy scenes the script checks 25 horizontal rays through the aperture and adjacent solid faces, including points within 1 cm of every edge. The proxy data alone cannot stop a character. Confirm the physics resource and the generated vision grid separately.

## Evidence and limits

The script rechecks the XML, padded single-tile UVs, dimensions, all 32 stair and shelf board centres against collision heights, marker elevations except the table base, and both table approaches. Height samples spaced 1 mm apart along the front, lateral and upper tracks have consecutive changes below 0.18 m. The samples use a flat bank at zero wherever there is no box. The bank itself must be provided by the level.

The proxy intentionally fills the spaces under the table, stairs and platform. It closes plank seams and approximates the staggered blind as four blocks around its opening. The two return rail barriers span heights 0–1.88 m. Check the low end for excessive vision blocking and the high end for clipping. Other thin straps, diagonal braces and overhead beams are visual only. Screens, loose equipment, fabric, actors and active objects stay separate. Use the box list if the physics importer needs individual shapes. Combining all corners into a single convex hull would close the routes.

These checks measure heights at points. The offline checks leave character capsules, AI grid generation, gameplay visibility rules, pathfinding, native material assignment and collision binding unverified. In an authorized native pass, inspect the front and west orientation, bake the grid, walk both directions on each flight, try two actors passing and confirm the blind stops a direct crossing.
