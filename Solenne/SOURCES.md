# Floor 68 sourcing notes

December 27, 2026. This is a working inventory for the two Meridian rooms.

## Integrated in Solenne

The [download record](Art/Finishes.json) links source URLs, authors, file hashes and Unreal texture destinations. All seven sets use [Poly Haven's CC0 license](https://polyhaven.com/license). Imported geometry retains its original UVs. The glTF scene files were imported into fresh Blender files, pivoted and scaled for the room. Tints, gloss and shading in Unreal are local art direction.

| Source | Creator | Use |
| --- | --- | --- |
| [White Marble](https://polyhaven.com/a/white_marble) | Dario Barresi | Tabletop, study and other stone surfaces |
| [Wool Boucle](https://polyhaven.com/a/wool_boucle) | colormass and Rico Cilliers | Upholstery with reduced pattern contrast |
| [Ceramic Vase 02](https://polyhaven.com/a/ceramic_vase_02) | James Ray Cock | Porcelain shelf and window accents |
| [Brass Vase 02](https://polyhaven.com/a/brass_vase_02) | Rico Cilliers | Paired metal vessels on the back shelves |
| [Throw Pillows 01](https://polyhaven.com/a/throw_pillows_01) | Serhii Khromov | Two loose cushions with collision |
| [Potted Plant 01](https://polyhaven.com/a/potted_plant_01) | Rico Cilliers | Branching foliage with a separate mask |
| [Potted Plant 04](https://polyhaven.com/a/potted_plant_04) | James Ray Cock | Succulents for shallow shelves |

Run the following from the repository root to populate an empty source cache and verify it. Do this before regenerating the furnishing and plant files. Keep the current output files if only opening either environment.

```powershell
python Solenne/Tools/fetch_finishes.py brass_vase_02 ceramic_vase_02 throw_pillows_01 wool_boucle white_marble potted_plant_01 potted_plant_04
python Solenne/Tools/provenance.py
```

## Fab assets installed locally

The Unreal Fab plugin downloaded both free packs on December 27, 2026. The asset registry reported 2,390 static meshes for City Sample Buildings and 18 for Cyberpunk Urban Essentials. Solenne uses only three of those mesh designs. The original packages remain in Content/CitySampleBuildings and Content/CyberpunkUrbanEssentials. They are separate from the Blender catalog and its CC0 source textures. Keep the Fab source content out of public source distributions. The desktop test used UE 5.9, DX12, forward shading, 4x MSAA and Nanite disabled. Headset performance is unmeasured.

| Source | Package selected by Fab | Use |
| --- | --- | --- |
| [City Sample Buildings](https://www.fab.com/listings/008fe959-5511-428e-93bd-f99b1179f6d5) by Epic Games | UE 5.4 | 70 instances of SM_BLDG_CHD_L4_A_Wall_01_N1 on the western tower. The original copper and painted metal slots frame Solenne's parallax glass. |
| [Cyberpunk Urban Essentials](https://www.fab.com/listings/558fbde1-fbe5-4483-8407-bff0194264c6) by Frenzy Poly | UE 5.9 | Four SM_StreetLightB lanterns and three SM_Bench instances on the public Exchange roof below the suite. |

Tools/local_fab.py places the instances in three groups. On a clean import, allow UE to set InstancedStaticMeshes usage and save the M_Panel and MI_StreetLightB-Light packages before running the standalone review. The audit rejects the fallback-material warning. The recipe can rebuild the local-only version if either pack is absent. Reinstall both dependencies before opening the saved enhanced map in a new project.

## Floor 68 gallery and signs

The [Innerscene informal upright pine](https://www.innerscene.com/tools/library/3d-parts/bonsai-pine-informal-upright-419cac23) is the CC0 source for CloudPine. The local source is AssetLibrary/Cache/innerscene-bonsai-pine@1/bonsai-pine-informal-upright.glb with SHA-256 597e551dbd742dd564b2aae070f1b86d6d602ad92d29313e3d4e4bf63038fbba. The pine.py import retains seven base color textures and the original UVs. The additional small branch sprays are procedural.

The original district wordmarks use outlines of locally installed Noto Sans Bold and Noto Sans JP VF. The Blender generator converts lettering to geometry. The assets do not require these fonts at runtime. No reference video frames are embedded.

## Signal materials and design references

The City Sample Buildings pack already installed locally supplies T_GrimeCrevice_Breakup_Mask and T_GrimeDrip_MediumBreakup_Mask under /Game/CitySampleBuildings/Textures/Grunge. The generated Panel, Steel, Skin and Glaze materials use these two 512 px masks. Keep the pack available to open the enhanced map. To make a version without the pack, rebuild the materials and scene without it. The material generator substitutes a constant for absent masks. Keep licensed dependencies out of public exports.

The controls and housings are original geometry. The [Genelec 8020D](https://www.genelec.com/en/8020d) and [WiiM Ultra front panel](https://www.wiimhome.com/langPdf/en/wiim_ultra.pdf#page=12) informed the speaker and line stage. No vendor meshes, logos or display images were imported. Tools/Station.ps1 draws the instrument labels, charts and tuning scale. The engraved labels in fittings.py use Noto Sans Bold converted to geometry.

## Dusk window interiors

The Panel shader now samples four HDR interiors from the locally installed City Sample Buildings pack under /Game/CitySampleBuildings/Material/Window/Texture/RoomInteriors/Cubes. Keep CaptureCube_Tex_Office2x2x1a, CaptureCube_Tex_LivingRoom2x2x1a, CaptureCube_Tex_Bedroom2x2x1a and CaptureCube_Tex_Lobby2x2x1a available for Tools/dusk.py. The shader uses one room per suite with view-dependent projection, shades, and occasional changes to the lighting. The four textures stay in the local Fab installation. The original Dusk Blender assets contain none of those files.

## Other candidates

- [Neekof3d 15 PBR Cushions](https://superhivemarket.com/products/photorealistic-modern-pillow-collection-15-pbr-cushions), listed at $6. Marvelous Designer folds, 4K maps and native Blender plus FBX. Compare actual scale and retopology cost before replacing the fitted backs. No purchase.
- [wParallax Rooms 1](https://wparallax.gumroad.com/l/cNzdX). The $39 personal listing limits Unreal 5.4 and Blender integration to the $179 Enterprise edition. No purchase or compatibility test.

- [Fake Interior Office Parallax Shader & Modern Skyscraper](https://www.fab.com/listings/45e07a7e-4dc8-4e46-b8d1-0c1644f746c0). The room and furniture textures would be useful for illuminated offices. The listed Blender shader would require a port and a stereo test. No license acquired.
- [Interior Cubemap System](https://www.fab.com/listings/428d45ff-e4e8-456a-84f4-ab7009b9dc7c). Another option for testing greater diversity behind the windows. Confirm forward-renderer and stereo support before considering a purchase.


- [Archviz Modern Loft](https://www.fab.com/listings/be01725a-a46b-4829-a2a1-ee461e3b78e7). Optional furniture study for Solenne. Check seat dimensions and textile close-ups before considering any purchase. Pricing and compatibility have not been verified.


## Public upholstery

The public map uses M_Pillow for the seat and backrest. Its two twill maps match the [Poly Wool Herringbone](https://polyhaven.com/a/poly_wool_herringbone) CC0 files by Rico Cilliers and colormass in the shared catalog, entry polyhaven-poly-wool-herringbone-4k@1. The scene recipe maps the original upholstery slot to this twill. The loose pillows use the Kilim fabric. The purchased pack, private import scripts, earlier flax textures and enhanced seat shader are excluded.

## Private linen and Outlook

The enhanced local project uses a purchased Linen_Pillows folder. Keep Linen.fbx, the Fabric040 maps, the Blender library and all adapted meshes and Unreal packages local. The specific storefront and redistribution terms have not been verified. Do not publish those assets or add them to the public catalog. Only the enhanced local map references /Game/PrivateLinen. The two movable pillows and the three fitted backs retain the supplied fabric UVs. Unreal limits the textures to 2048 pixels and uses the DirectX normal map.

Outlook geometry and advertising graphics are procedural additions generated locally from the Meridian helpers and existing glyph sources. No video frames were used as advertising textures.

## Aircraft

Tools/fleet.py adapts this repository's RainCity/Tools/make_skyline_cab.py and builds a six-fan shuttle and courier with the same geometry helpers. Tools/lanes.py and Tools/airway.py follow the approach in RainCity/Tools/cab_routes.py and RainCity/Tools/nocturne_11.py with new paths, timings and local packages. The reflected lighting is based on the Rain City skyline_cab.py treatment. No external model, download, additional purchase or cross-project runtime reference was used.

## Lustre

The projections on Vesper and the adjacent tower are original Blender geometry. The finish changes reuse the existing stone maps and city masks. The fitted Lustre mesh is a private derivative of the purchased linen with the same restrictions as the earlier backrest. There are no new third-party dependencies.

## Glacier

The additional architectural faces, small clock, folios and case are original geometry built with the local Meridian helpers. The compressed linen is a private adaptation subject to the restrictions above. The ducted fan loop is original procedural sound design from Tools/rotor.py. It uses filtered noise and modulated rotor harmonics. The preview uses the same clip with separate stereo mixing in Tools/listen.py.
