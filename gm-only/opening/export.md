# GM only · Opening workshop geometry

The [studio study](props.png) shows the four original high-detail props at **different magnifications**. Use the dimensions below for placement. All geometry comes from [props.py](props.py). It uses no external models or textures.

## Reproduce the offline candidates

From the project root with Blender 5.2 on PATH, run

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python gm-only/opening/export.py
```

[The exporter](export.py) rebuilds and replaces the four files in the ignored `.local/opening/geometry/` directory. Each file contains one static triangle mesh with the floor anchor at the origin. Following [the earlier dial writer](../dial.py), it uses Collada 1.4.1, metres and Y up. Blender coordinates map to (X, Z, −Y), so the front faces positive Z. Do not apply the axis conversion twice.

| File | Width × height × depth in metres | Indexed corners | Triangles |
|---|---|---:|---:|
| VW_Shoe.dae | 0.1296 × 0.2439 × 0.3150 | 9,584 | 8,276 |
| VW_Drum.dae | 1.5680 × 1.0150 × 1.1835 | 17,471 | 17,902 |
| VW_Model.dae | 1.8100 × 1.2500 × 0.9790 | 9,835 | 5,890 |
| VW_Stool.dae | 0.4360 × 0.4508 × 0.4360 | 10,478 | 6,756 |

Two background runs on Blender 5.2.1 produced matching SHA-256 hashes for all four files. The script rereads the XML and checks geometry identity, metre and axis declarations, internal references, bounds within 1 mm, floor contact, finite coordinates, unit normals, UV range, stream and index counts, and nonzero geometric and UV triangle areas. The asset header contains only unit and up-axis fields. These checks cover this writer's output, without claiming full schema or native importer validation.

## Painting and native handoff

The meshes use the modelling cages, omitting the studio bevel modifiers and the fine decorative strand overlay. The complete wound rope stays. UV0 projects each triangle along its dominant local normal axis into a padded swatch. The grid has five equal columns and four equal rows, with V increasing upwards.

| Row | Left | 2 | 3 | 4 | Right |
|---|---|---|---|---|---|
| Top | Felt | Varnish | Flint | spare | spare |
| 3 | Hemp | Flax | Wool | Hide | Wax |
| 2 | Blue | Oxide | Iron | Brass | Tin |
| Bottom | Walnut | Oak | Soot | Flat cut | Peacock |

### Build textures and test UVs

After exporting all four meshes, run [the atlas generator](atlas.py) using Blender's bundled NumPy.

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python gm-only/opening/atlas.py
```

The generator writes these files beside the DAEs in the ignored geometry directory.

| PNG | Interpretation |
|---|---|
| `VW_Workshop_Color.png` | sRGB base color, including wood grain, woven fibres, leather pores and tarnished metal |
| `VW_Workshop_RMH.png` | Linear data. Red controls roughness, green metallic response, blue stores optional relief height centred on 0.5 |
| `VW_Workshop_Normal.png` | Linear tangent-space normal, positive Y. Derived from the same relief field |
| `VW_Workshop_Preview.png` | 1600 × 1150 mixed-scale Cycles check using all three maps, with height left disconnected |

The three maps measure 2560 × 2048 pixels. Each 512-pixel swatch extends its outer texels into a 24-pixel border. The script reads each PNG back, checks its values and borders, then parses the four local DAEs directly. It checks that all three corners of every triangle share one tile, stay at least 5% inside its boundaries within floating-point tolerance and collectively address all 18 finishes. It then inverts the axis conversion, rebuilds the indexed meshes with normals and UV0 and renders those meshes with the saved images.

In the Blender 5.2.1 test, all 38,824 triangles passed and the inspected preview showed the expected material assignments. This checks our writer's indexed streams and Blender's shading. Repeated grains and changes of direction at projection seams are visible on some turned parts. Pieces sharing a finish reuse UV space, so a unique dirt or lighting bake needs a separate unwrap. The DAEs omit embedded textures, material bindings, tangents, collision, animation and interaction scripts. The working parts remain separate in the Blender source for future animation.

### Native follow-up

Verify texture dimensions, mip bleed, normal-map orientation, tangent generation, compression and channel packing against the selected native shader before shipping. The RMH packing is a local working convention. The width is not a power of two.

In a later authorized native pass, round-trip each DAE through the local LSLib converter as in the dial check. Compare mesh identity, triangle counts, normals, UV orientation, winding and scale before binding a material. Verify the result in the editor under actual lighting. Inspect thin cloth and leather from both sides, check the off-centre crank and pedal clearance, and profile the rope and turned details before placing copies. The offline checks do not establish native compatibility or performance.
