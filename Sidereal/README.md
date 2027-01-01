# Sidereal | The night survey

![The view from the daybed](../docs/images/Sidereal.png)

The ship is on passive watch. Sit by the port, compare the surveyor’s book with the workstation, or dim the cabin and listen to the hull. The ticket on the desk traces the route from Undercroft Bay 17 to Solenne 68.

## Start here

1. Follow the [checkout instructions](../README.md) with Git LFS. Use the Sidereal folder for a single-world checkout.
2. Open Sidereal.uproject with Unreal Engine 5.9 on Windows. Allow the C++ toolchain to rebuild SiderealRoom. The default level is `/Game/Sidereal/Maps/L_Sidereal`. Wait for shaders to finish.
3. Use Play for desktop or start an OpenXR runtime and select VR Preview. Click inside the viewport and press **M** for Settings. Try **B** to cycle destinations with Settings closed.

The baseline uses DirectX 12, SM6, forward rendering, instanced stereo, runtime resolution and 4× MSAA. For a packaged build use `-vr -dx12`. Add `-SiderealQuiet` for fixed peripheral shading and reduced effects on the RTX 3090. Check frame timing and peripheral clarity on your own headset.

## What to look for

Look down at the walnut tray for the shorter, tapered spout, satin copper lid and the port reflected in the tea and speckled celadon. The four fields have distinct filaments, dark lanes, instrument charts and matching journal spreads. The moving light and dust follow the Travel setting while the projected stars hold their positions. Three movable cushions lean against the headboard. A fourth is in the reading nook.

This public edition uses an original synthetic star catalog, new finding charts and the original modeled cushions. It runs without the local edition’s purchased textiles or astronomical data. The gallery image is from the public project. See [asset notes and references](SOURCES.md).

## Controls

| Action | Controller or keyboard |
| --- | --- |
| Menu | Controller menu button or M. Aim and select with the trigger. On desktop use the mouse or Tab, arrows and Enter. |
| Choose view | Right pad center cycles. Press down to return home. Keys 1–5 select daybed, nook, reclined, desk and port. C cycles, Home returns and F recenters the active view. |
| Teleport | Hold the upper right pad to aim, release at an approved floor target. Port is a fixed observation position. Select a seat to leave it. |
| Turn / glide | Right pad left or right snaps by 15°, 30° or 45°. Hold the left pad off center to glide at up to 32, 56 or 86 cm/s. The first movement exits the seat onto clear floor. Q/E snap, arrows or mouse look, WASD glides. |
| Bedding | Grip a loose pillow. Release to drop. Reset pillows or P returns all four without changing your view or settings. |
| Lighting | N or Lights out fades the interior in about 6.25 s. The sky fades to 58% of the selected value and travel slows to 22%. Room lighting and Sky brightness both default to 80%. Moving Room lighting turns the lights back on. Moving Sky brightness leaves Lights out active. |
| Location | Choose Cygnus, Emberfall, Lacuna or Vesper in Settings. B cycles with the menu closed. |
| Travel | Still, Drift, Cruise and Fast scale the two nearby layers by 0, 0.28, 1 and 2.4. Changing the rate preserves their position. |
| Audio | Master volume plus Brown noise, Drive thrum, Airflow / whoosh and Hull creaks. Keys 6–9 toggle the individual groups. Settings save in SiderealSettings.ini under the runtime Saved folder. Review runs use a separate file. |

Reset defaults also returns you to the daybed in Cygnus with Cruise travel, the original mix, Normal glide and 30-degree turns. Select Exit twice within five seconds to quit. If tracking drops during a glide, release the left pad before clicking again. Older settings retain their keys and units.

The clear rectangle is 193.04 × 60.96 cm at Z 49.53 cm. Long axis Y ±96.52 cm, X −104.48 through −43.52 cm. Duvet and tray sit beyond the front edge. Desktop seated eye is (−74, 0, 129) cm at −3° pitch, reclined is (−74, 0, 90) at +10°. The capture uses 102° horizontal FOV at 3:2. Use tracked projection and head rotation in VR. Recenter after taking your seat. The reclined preset adjusts origin height.


## Desktop review

After building the editor module, close the editor. From the project directory run `./Tools/ReviewDesktop.ps1 -Engine 'D:\UE_5.9\Engine'` in PowerShell, changing the path to your Engine folder. This is a silent offscreen run. It writes frames to Saved/Review and checks seating, saved settings, pillow handling, all four destinations and their notebook pages. It does not measure headset performance.

For a Shipping package, run Tools/ReviewShipping.ps1 with -Windows pointing at the packaged Windows directory and -ReviewRoot pointing at a new test folder. Repeat with the same paths and -Quiet -Resume to verify that the previous run's settings survived. These checks use isolated settings.
