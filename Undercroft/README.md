# Undercroft · Bay 17

A repair shop and apartment beside an elevated line. A former passenger-door inspector lives here, with an unfinished controller on the bench and a parts cart they can roll to the galley. Opposite the daybed, the express passes on a 79-second cycle. Below the tracks the noodle counter stays open late.

[Video reference](https://www.youtube.com/watch?v=t5-ioZq_FU0) · [Source notes](SOURCES.md) · [Download one world](../README.md#download-one-environment)

![The enhanced local edition from the daybed](../docs/images/Undercroft.png)

## Open the public edition

Use Git LFS to fetch `Undercroft/**`. Open [Undercroft.uproject](Undercroft.uproject) with Unreal Engine 5.9 on Windows and build UndercroftRoom when prompted. The startup map is `/Game/Undercroft/Maps/L_Undercroft`. It uses DirectX 12, SM6, forward shading, 4x MSAA, instanced stereo and OpenXR. Use Play for desktop, or start SteamVR with the headset connected and select VR Preview.

The screenshot above shows the enhanced local edition. This standalone project substitutes original workshop equipment, an earlier backrest, loose cushions, procedural rooms and a locally generated wear mask. It omits optional vending machines, food props and street furniture. Reflections and the patio light sequence were built for the public room. No paid assets, other worlds or Blender rebuild are needed to play.

## Workshop and galley

Look for the labeled paint, glue and oil containers on the shelves and the hooded lamp above the painted 17. The galley has a copper sink, matching cabinet pulls, a two-zone cooktop and a late dinner. The bottle labels and stove dials in this edition are original. The enhanced local tour also shows purchased electronics inserts, extra workbench and snack props, and imported clothing and bags. Those models are excluded from this checkout.

## Controls

- **1** or **Home** returns to the main seat. **2** selects the window bench, **3** the lower reclined position, **4** the reading nook and **5** the patio railing. You can move along the patio from there. **C** cycles viewpoints and **F** recenters. **Q** and **E** snap turn. Desktop uses the mouse, arrow keys and WASD.
- **M** or a Vive menu button opens settings. Use arrows and Enter on desktop. **R** toggles rain and **P** resets pillows. Rain and wind intensity each reach 125%. Room brightness and lights out are independent. The mixer has a master volume and separate levels for roof rain, exterior rain, runoff, wind, city ambience, the train, passing motors and workshop hum. Preferences live in Saved/UndercroftSettings.ini. Test runs write a separate review file.
- In VR press the top of the right pad to aim and release on a valid floor point. Center cycles viewpoints, down returns home and left or right turns. Grip near a loose pillow to pick it up. Press and hold the left trackpad off center to glide relative to your view. Release to stop. From a seat the first press steps to the clear floor beside it. Slow, Normal and Brisk reach 32, 56 and 86 cm/s at the edge of the pad. Glide and teleport work inside and on the patio. Test actual button mapping and both controllers through SteamVR.

## Rebuilding

Keep a separate export copy. The saved map is ready to open. To regenerate it, start with that copy closed and set aside its Content/Undercroft/Maps and Optics folders. Run `Tools/Author.ps1 portable`, then `Tools/Author.ps1 workshop`, `Tools/Author.ps1 portable_probes`, `Tools/Author.ps1 repairs` and `Tools/Author.ps1 audit` in separate invocations. Keep the checked-in meshes and textures for this process. Adjust the editor path for your machine. The authoring scripts are specific to this public variant. The Blender helpers for original district geometry are in AssetLibrary/Meridian. The local texture preparation and reference records are described in SOURCES.md.

For geometry changes, use Blender in background mode with the shared Meridian helpers. Run `galley.py` for the kitchen, supper, shelves and stock, `walnut_floor.py` for the floor, `zone_dials.py` for the original switches and `tag_lamp.py` for the light. Reimport the changed FBX files into their existing Unreal packages before running the workshop step. The label artwork comes from `Tools/BottlePrint.ps1` and uses the same cell order as `galley.py`.

For Win64 Shipping, build and cook the named map with the OpenXR plugin and the directories in DefaultGame.ini. Keep the runtime movement inputs and menu material. Package with pak and IoStore and start the resulting Undercroft.exe with `-vr -dx12`. See the [release checks](../VRWorkflow/release.md).

## Check the packaged build

Create an empty review folder with a Saved/Review subfolder. For a desktop rendering test, append the following flags to the packaged executable, replacing the placeholder with that folder's absolute path.

    -dx12 -nohmd -RenderOffscreen -UndercroftReview -NoSound -unattended -windowed -ResX=1440 -ResY=810 -UserDir="<review-folder>"

The game writes five PNGs under Saved/Review and exits. Inspect the opening and returning views from the daybed, plus the tracks, neon column and lower railing. Verify the whole district is visible in the first capture. The VR shortcut uses only -vr -dx12. Stereo, audio, motion controls and frame delivery need a headset test.
