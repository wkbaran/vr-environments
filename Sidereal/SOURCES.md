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
