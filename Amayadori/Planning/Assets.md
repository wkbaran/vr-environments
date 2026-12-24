# Amayadori source inventory

The [shared catalog](../../AssetLibrary/catalog.json) pins 16 sets and 32 source files to this project. The editor content retains 66 meshes and 27 textures across the three passes. Keep staged inputs under Saved and the raw sources in the private cache. Keep frames and audio from reference videos private.

## Window seat sources

- [Leather White](https://polyhaven.com/a/leather_white) by Rob Tuytel, CC0. The 4K sRGB diffuse and 2K linear DirectX normal repeat at 30 cm. Set the Binding dye parameter on each M_Read leather material. The shader derives roughness from the grain because the dedicated roughness file timed out.
- [Informal upright pine](https://www.innerscene.com/tools/library/3d-parts/bonsai-pine-informal-upright-419cac23) by Innerscene, CC0. The original GLB is about 54.2 cm tall. The generator applies an 88 percent scale, places the base at 64 cm, preserves all seven embedded PNGs and adds 42,648 needle triangles. Check their stability in stereo. Both sets are pinned by hash in the catalog. Verify the cache before staging.
- Tools/tea_service.py preserves the service excerpt from Xpedition Tools/cabin.py, originally from Tideglass. The reading generator uses the same profiles, poses, tray, cups, saucers and menisci. It joins the spout into a single hollow sweep. The celadon finish and green tea use local Amayadori materials. No runtime references to another world are required.
- Tools/reading.py builds the joined cabinet, table, lights, bindings and notebook. Tools/reading_sources.py imports 35 additional meshes plus the two leather maps and seven pine textures. The reading materials, placement and controls scripts are listed in the project README.

## What to acquire

**No purchases needed for the rain study.** The room, furnishings, lamp and window can be modeled to fit. Use the materials below to establish finish, light and scale. Build the first trees with a few branching forms, then judge how much tree detail the glass, rain and distance actually reveal.

| Available input | First use and checks |
| --- | --- |
| [Rough Linen](https://polyhaven.com/a/rough_linen) and [Poly Wool Herringbone](https://polyhaven.com/a/poly_wool_herringbone) | Use a fine cushion weave and a heavier throw. Start at 17.4 and 18.6 cm repeats. Verify the nonsquare source aspect before importing and check the grazing sheen at pillow height. |
| [Wood 067](https://ambientcg.com/a/Wood067) and [Black Walnut Veneer 03](https://polyhaven.com/a/black_walnut_veneer_03) | Run grain along the rails and posts. Use distinct cuts on the tabletop and window return. Keep a few soft highlights on dark timber. |
| [Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01) | Six stones by Kless Gyzen. The full group spans about 8 m. Inspect individual shapes, bury the bases and vary exposure along the damp bank. |
| [Mossy Rock](https://polyhaven.com/a/mossy_rock) | Rob Tuytel’s surface material. Start at a 3 m repeat on the retaining bank. Its Blender file demonstrates the material. Model the stone profiles separately. |
| [Tree Stump 01](https://polyhaven.com/a/tree_stump_01) and [02](https://polyhaven.com/a/tree_stump_02) | Rob Tuytel’s root and stump models, roughly 1.6 and 1.5 m wide. Trial one beside the tree line. Cut away any patch of baked ground that appears to float. |
| [Tree Bark 03](https://polyhaven.com/a/tree_bark_03) | Rob Tuytel’s 4K diffuse map, 1 m repeat. Use only beyond the first planting layer. The normal and roughness downloads are outstanding. |
| [Fern 02](https://polyhaven.com/a/fern_02) | A single small project extraction from Rico Cilliers and Rob Tuytel’s set. Use the supplied JSON vertices, face indices and UVs with the 2K color, mask and GL normal. The mesh retains an old placement offset. Recenter at the stem and check the roughly 12 cm spread before using it under the window or in a small pot. |
| [Shrub 04](https://polyhaven.com/a/shrub_04) | Four branches approximately 20 to 28 cm high. Use LOD0 for the first placement review. Test LOD1 and LOD2 against the same view before enabling them. |
| [Fern 02 full set](https://polyhaven.com/a/fern_02) | Four clumps, 55 to 99 cm across. Keep their original scale before applying the placement variations. The older 2K specimen remains separate. |

### Plant intake

The original 4K ZIPs are cached as `polyhaven-shrub-04-4k@1` and `polyhaven-fern-02-4k@1`. Preserve relative texture paths. Both materials use sRGB diffuse and the red channel of the linear alpha texture for two-sided cutouts. The shrub mask is separate from opacity. Reserve the GL normal and roughness maps for the wet surface pass. See the [planting plan](Vegetation.md) before acquiring other assets.

## Reproduce the intake

Run from the repository root with Python 3.10 or newer.

```powershell
python AssetLibrary/library.py list Amayadori
python AssetLibrary/library.py verify Amayadori
python Amayadori/Tools/prepare.py --stage
```

Use `--cache PATH` with the preparation script to select a different shared cache. With an empty cache, provide the exact files from the catalog in a flat folder via `--inbox PATH`. The tool verifies each file and reports any missing sources. The six 4K Blender ZIPs retain their original names. The fern extraction and renamed finish maps come from the existing project snapshot. On a machine with the full source checkout, use the [library seed steps](../../AssetLibrary/README.md) for Rain City and Xpedition and supply the four files from the Xpedition Art folder for the fern. Keep a verified backup of this cache. The catalog alone cannot recreate a revised provider download.

## Subsequent imports

1. Use a separate Blender file. Inspect the staged Blender scenes with automatic script execution disabled. Preserve the relative textures folder. Check metre scale, mesh bounds, normals, UVs, pivots, material slots, cutout alpha and external texture references.
2. Make optimized copies with conventional levels of detail. Export geometry in centimetres with the correct axis conversion. Retain the original mesh and import settings. Confirm a one-metre test object measures 100 Unreal units.
3. Treat color as sRGB. Use linear roughness, masks and height. Flip the normal green channel once for GL sources in Unreal. Leave DX normals alone. Check the stem cutouts in both eyes with wind off and on.
4. Import only accepted derivatives beneath `/Game/Amayadori`. Record their stable IDs and destinations. No world should depend on another game's content directory. Verify the [Poly Haven](https://polyhaven.com/license) and [ambientCG](https://docs.ambientcg.com/license/) source terms and each actual file again before publication.
