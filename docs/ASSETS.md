# Asset sources

## Solenne

See [Solenne sources](../Solenne/SOURCES.md) for the furniture, textiles, plants and city details. The public map uses the Meridian kit, CC0 furnishings and locally generated room shading. The enhanced local build also uses private linen and two Fab packs. Their source packages are excluded. The [gallery](images/Solenne.png) shows the enhanced version.

## Rain City and Tideglass

Rain City 2 reuses the original Rain City geometry and materials listed below. The terrace adds procedural weather audio, locally generated meshes, a baked Niagara temperature volume and a local HDR room capture. Its public map uses the original sateen throw meshes. The unused private linen experiment is excluded. See [the implementation notes](../VRWorkflow/rain-fire-tea.md).

Rain City's material inputs include the following [ambientCG](https://docs.ambientcg.com/license/) sets. Tideglass also uses material assets from the terrace project.

| Material | Authoring input |
| --- | --- |
| Upholstery | [Fabric 026](https://ambientcg.com/a/Fabric026), 8K |
| Quilted throw | [Fabric 048](https://ambientcg.com/a/Fabric048), 4K |
| Floor | [Terrazzo 003](https://ambientcg.com/a/Terrazzo003), 4K |
| Wood | [Wood 067](https://ambientcg.com/a/Wood067), 4K |

## Tideglass2

The coastal perch reuses the original terrace materials. The cliffs use [Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01) by Kless Gyzen and [Mossy Rock](https://polyhaven.com/a/mossy_rock) by Rob Tuytel, both from Poly Haven under [CC0](https://polyhaven.com/license). The [scan preparation script](../Tideglass2/Tools/stage_scans.py) verifies the source archives for rebuilding. The imported assets are included in the project.

## Xpedition

The four ship loops and six hull sounds were generated for Sidereal with [ship_audio.py](../Sidereal/Tools/ship_audio.py). Xpedition includes its own WAV files, [duration and checksum manifest](../Xpedition/Art/Sound/manifest.json) and Unreal packages. The pool and optional music are the original Xpedition tracks.

The cabin uses [Poly Haven](https://polyhaven.com/license) scans. The ship materials adjust tint, physical repeat and roughness for each surface.

| Scan | Creator |
| --- | --- |
| [Rough Linen](https://polyhaven.com/a/rough_linen) | Rico Cilliers and colormass |
| [Poly Wool Herringbone](https://polyhaven.com/a/poly_wool_herringbone) | Rico Cilliers and colormass |
| [Black Walnut Veneer 03](https://polyhaven.com/a/black_walnut_veneer_03) | Jenelle van Heerden |
| [Metal Plate 02](https://polyhaven.com/a/metal_plate_02) | Rob Tuytel |
| [Dirty Carpet](https://polyhaven.com/a/dirty_carpet) | Rohit Seervi |

The asset providers publish these sets under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). This statement applies only to the listed third-party assets.

## Amayadori

The [source inventory](../Amayadori/Planning/Assets.md) records the CC0 Poly Haven and ambientCG materials and plants and the Innerscene bonsai. The [catalog](../AssetLibrary/catalog.json) pins 16 sets and 32 source files. Keep the source cache outside Git. The [weather manifest](../Amayadori/Art/Weather/sources.json) identifies the six original Rain City loops reused here. The reference video is linked for inspiration only.

## Unreal Engine

The projects use Epic's VR template assets. See [Unreal Engine's license](https://www.unrealengine.com/eula/unreal) for the terms covering template examples. Install each required engine version separately.
