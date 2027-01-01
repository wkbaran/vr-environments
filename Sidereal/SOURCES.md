# Sidereal asset notes

The [observation bedroom](https://www.youtube.com/watch?v=bjQUCecur3w) and [cabin lighting](https://www.youtube.com/watch?v=ZEPQDxEXRBU) videos informed the design. No video images or recordings are embedded.

## Sky and field notes

Tools/field.py generates 119,500 fictional stars with a fixed random seed. Tools/atlas.py and routes.py project them onto four 8192 × 8192 fields with procedural gas and dust. The chart coordinates serve the story. The views and travel speeds are artistic interpretations.

The project includes the imported assets. To study the source images separately, create an Art folder and run field.py, atlas.py, then routes.py once for each argument 1, 2 and 3 with Python and NumPy. On Windows, run NavPlot.ps1 with -Site 0 through 3, then Logbook.ps1 for the ink spreads. These scripts write source images. They do not alter the Unreal level.

## Materials and construction

The following surface sets came from [Poly Haven under CC0](https://polyhaven.com/license). Each was resampled to 2K. Suffix C is sRGB color, N is the tangent normal with green flipped on import, R is linear roughness.

| Local family | Original |
| --- | --- |
| Alloy | [Metal Plate 02](https://polyhaven.com/a/metal_plate_02) |
| Flax | [Rough Linen](https://polyhaven.com/a/rough_linen) |
| Twill | [Poly Wool Herringbone](https://polyhaven.com/a/poly_wool_herringbone) |
| Walnut | [Black Walnut Veneer 03](https://polyhaven.com/a/black_walnut_veneer_03) |

The room, cushions, tea service, instrument graphics and procedural motion were created for this collection. The controls build on work in Undercroft. The local Retreat folder contains the movement inputs. Unreal Engine, OpenXR integration and engine resources are used under their respective terms.

## Ship audio

Tools/ship_audio.py synthesizes ten original PCM sources. The room mixes four independently adjustable layers of hull noise, propulsion, circulating air and intermittent mechanical sounds. All sound comes from the ship. No samples from the references, voices or music are used.

## Celadon service, R8

The spout reaches 15 mm less and pours from 6 mm lower than the previous profile. A broader root tapers into a rolled lip with a recessed bore. The lid and knob have a satin copper finish with fine circular brushing. A radial mask keeps the spout in speckled teal porcelain. The glaze and tea share a single 512 px per face HDR capture from this edition of the cabin. The moving sky and loose pillows are excluded. No new third-party assets were used.

The imported mesh is ready to use. To regenerate it, run Blender 5.3 in background mode with factory settings and pass Tools/export_tea.py to --python. Reimport Art/Exchange/SM_CeladonR4.fbx into SM_CeladonR4, preserving the five slots in order (Seal, Pot, Tea, Tray, Inlay). Back up the reflection and R4 materials before changing them. With the editor closed, run Tools/Author.ps1 with -Step tea_capture, then -Step tea_finish. Use the same cabin for both passes. Check the lid boundary and cup reflections after moving the tray.
Pass -Engine with the path to your Unreal 5.9 Engine directory for both commands.
