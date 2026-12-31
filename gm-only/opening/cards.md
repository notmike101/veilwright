# GM only · Opening artwork and survey

![Original wide artwork](cards/banner.png)

The three text-free selector images use the authored Blender figures and scenery in a new lighting setup. The wide image frames the company from the audience. The larger square shows the approach. The small square uses one central gesture for recognition at reduced size. Amber footlights, suspended dust and blue ambient light are illustration choices. Keep the [separate survey](cards/plan.png) off player displays.

| Selector file | Pixels | Camera XYZ in the DE frame | Aim XYZ | Horizontal / vertical field of view |
|---|---:|---|---|---|
| [thumbnail.png](cards/thumbnail.png) | 540 × 540 | 19.60, 5.50, 37.40 | 24.02, 2.62, 23.55 | 44.50° / 44.50° |
| [templateThumbnail.png](cards/templateThumbnail.png) | 240 × 240 | 24.03, 0.96, 30.36 | 24.00, 2.17, 23.55 | 30.96° / 30.96° |
| [banner.png](cards/banner.png) | 1560 × 620 | 23.95, 1.44, 34.92 | 24.00, 2.28, 23.40 | 57.96° / 24.83° |

These are comparison cameras for the current [placement transform](bindings.py). Use a level horizon, positive Y up and the final output aspect ratio. In Blender they use a 36 mm horizontal sensor and 44, 65 and 32.5 mm lenses respectively. If the editor only permits a cropped capture, match the vertical extent first and crop the sides to the target aspect. Keep the centre and both foreground silhouettes readable. Check occlusion in the actual level before accepting a capture.

## Reproduce the illustrations

Use the project's own saved assembly under `.local/opening/opening.blend`. Build it with the first command only if needed, preserving any previous work. The second command reads that file with scripts disabled. Both are for Blender 5.2 from the repository root.

```text
blender --background --factory-startup --disable-autoexec --offline-mode -t 8 --python-exit-code 1 --python gm-only/opening/assemble.py -- house save
blender --background --factory-startup --disable-autoexec --offline-mode -t 8 --python-exit-code 1 --python gm-only/opening/cards.py
```

[cards.py](cards.py) renders all four views into `.local/opening/cards/`. Append `-- draft banner` for a five-sample lighting check or `-- plan` for just the survey. Full card renders use 42 Cycles samples and the survey uses 18. To populate missing reference files, append `-- collect`. Collection rejects drafts and leaves differing existing references untouched. Review scratch renders individually since renderer changes can alter the bytes.

The checked set rendered in Blender 5.2.1. The PNGs match the earlier level image sizes and use opaque 8-bit RGB. All four passed dimension, signature, CRC and chunk checks, matched the cleaned scratch outputs byte for byte, and were inspected at final resolution. No seed image pixels, camera paths or Blender session strings are included. Only the three selector filenames belong in the level image set. Check the packaging allowlist, new scene-cache thumbnails and actual UI crops separately.

## Align a native world map

The [1200-square reference](cards/plan.png) is an orthographic study. The north point extends up, and edge marks alternate one and two metres. The assembly hides the canopy, overhead timbers, cloth and most foliage for the survey. The illustrated worktable is deeper than the current native table. The revised structural model has four short lifting arms. The surroundings, props and figures are art references and give no collision or pathfinding evidence.

1. Verify the current [deck bounds](deck.md) and placement centre before rendering. A Blender point in east, north, height metres maps to DE `(24 + east, height, 24 − north)`. The earlier card study predates the perimeter. Its visual deck at identity spanned X 15.330–31.035, Y 0–5.920 and Z 17.236–27.4025. The checked 28 placement pivots plus those deck extrema span X 13.25–33.23 and Z 17.21–30.48. Recompute after any move or expansion.
2. For a matching comparison use a vertical camera at DE (24, 34, 24), aimed at (24, 0, 24). Screen right is +X and screen up is −Z. A 24 m square covers X and Z from 12 through 36. At 50 pixels per metre the continuous pixel coordinates are `u = 50 × (X − 12)` and `v = 50 × (Z − 12)` from the top left. The central pivot lands at (600, 600). All 28 placement pivots and both deck corners cleared the 15.5-pixel decorative margin.
3. For the actual native map, follow the [editor pass](native.md) with the current level loaded and its final grids and sight blockers regenerated. Follow the [full-grid framing test](import.md#next-isolated-checks). The new visual extends from −8 to 56 on both horizontal axes. The 24 m survey remains a comparison crop. Never substitute that crop for the full native map. Verify the western worktable, both upper landings and both starts against avatar positions in the engine. Check that moving north decreases Z and moves the marker upward. Keep the editor-generated map, never the illustrated PNG, for native world-map data.

The card render did not launch the game or editor, generate a world map, update a scene cache or verify multiplayer visibility.
