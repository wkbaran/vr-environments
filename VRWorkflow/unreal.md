# Unreal PC VR production

## Start a distinct world

- Inspect the brief, supplied media, current tools and disk state first. Resolve the installed editor and Blender paths from the machine. Check the project descriptor, plugins, Config, actual map and renderer overrides. The inventory helper reads defaults only. Inspect launch arguments and the live log separately.
- For a new scene, start from an empty project or clean compatible VR template in a sibling directory. Keep a rollback point. Bring over only needed, licensed dependencies via Unreal migration, including input actions, mappings, sounds and materials. Inspect native modules for hard-coded paths, map names, actor labels, coordinates, furniture bounds and input assumptions. Build against the target engine. Never generate into the donor or blindly duplicate a prior map.
- Prove a working vertical slice early. Set a unique level, GameMode, single possessed pawn, XR origin and player start. Match Unreal centimetres, origin, axes and orientation with a one-metre test object. Check seated eye height, yaw and floor in desktop and headset. Ensure editor, game and packaging map choices are intentional.
- Establish source folders for authoring scripts, raw assets and the layout manifest, a generated Content namespace, editor entry points, Review captures and Saved diagnostics. Keep hand-authored actors outside generated ownership. Record source URLs, license, scale and attribution when obtaining external assets.

## Choose the smallest reliable edit

| Change | First approach | Verify |
| --- | --- | --- |
| Scalar or tint | Edit the instance, preserve user overrides | Check the actor actually uses it |
| Shader | Edit source, reload dependencies, compile and save the affected parent | Check shader messages, instance parameters and current lit view |
| Mesh | Stage an FBX or GLB, inspect dimensions, UVs and slots, reimport only affected assets | Check transforms, normals, LOD, collisions, material assignment and bounds |
| Layout | Change the shared manifest and regenerate dependent components | Recheck exposure, audio, exits, grab volumes and sightlines |
| Native or renderer change | Check engine compatibility, build requirements and restart needs | Verify actual runtime RHI, shader target, input, both eyes and frame timing |

Use the live editor for art changes. Check the project directory, exact world package, Play stopped and clean affected packages before editing. Avoid overwriting manual changes. Back up affected sources, packages, map and validation record together. If using editor Python, resolve paths from the project, check imported module origins and reload changed dependencies in order. Use the script picker or the editor console with `py import runpy; runpy.run_path('C:/absolute/path/to/verified_script.py')`. Never feed the console a script from an untrusted source. Do not run full-build entry points just to inspect definitions.

Apply deltas by stable identity, preserve actor transforms and assignments, save affected packages, survey the result and reload only when clean and needed. Validate counts, unique IDs, actual asset paths, expected bounds, material slots, audio and startup map. Only refresh a source fingerprint after all changed inputs have been applied and validated. Never launch simultaneous writers to one project.

## Reproducible captures

Use a perspective Lit viewport. From a project-specific editor Python script call the shared helper with absolute Unreal world centimetres and degrees. Substitute the current paths, map and camera coordinates.

```python
from pathlib import Path
import runpy
root = Path("C:/Worlds/Harbor")
capture = runpy.run_path(str(root.parent/"VRWorkflow/capture_views.py"))["capture"]
folder = capture(root, "/Game/Harbor/Maps/L_Harbor",
                 [("Seat", 0, 0, 120, 0, 15), ("Detail", 80, 30, 100, -20, 0)])
```

Keep editor rendering active and let the Slate tick callback finish. Do not block it with sleeps. The helper writes a unique Review/Views-* directory, waits for complete PNGs, restores the camera on normal completion and writes complete.txt. Check file freshness, actual composition and camera restoration. Stop on map changes. An unfocused editor can stall rendering. Compare daybed, both sides, standing, near surfaces, horizon, feature close-up and two frames of motion with matching exposure and FOV.

## Settings menu for each world

Use [Amayadori's panel](../Amayadori/Plugins/AmayaRoom/Source/AmayaRoom/Private/AmayaPanel.cpp) and [pawn](../Amayadori/Plugins/AmayaRoom/Source/AmayaRoom/Private/AmayaControls.cpp) as references. Keep the implementation, inputs, panel material and save file local to the new world. Explicitly cook content loaded by path. Verify the packaged menu, pointer, controls and sound with the editor closed.

- Use either Vive menu button or M to open and close. The panel should appear near the current line of sight, remain stable while pointing and pause movement. Release held props and cancel teleport before opening. Require a fresh press before resuming gameplay.
- Support either trigger, desktop clicks and drags, Tab or up and down for focus, and left and right for adjustment. Keep the hand and row that began the drag until release or tracking loss. Derive the pointer mapping from the same track endpoints used for drawing.
- Keep seat, recenter, movement mode, speed, snap turn, environment intensity, independent mixer channels, light level, reset and confirmed exit easy to find. Put sound and light controls in the same place across worlds. Give effects a useful range and a quiet endpoint.
- Save after a short pause, on release, on close and on shutdown. Clamp saved values and migrate old switches explicitly. Preserve preferences between sessions while starting on the designated seat. Test a fresh launch, a partial value, zero, a relaunch, reset and a canceled exit. Check editor and packaged saves separately.

## Runtime and recovery

- Prefer Play for desktop and VR Preview for the headset. Check input focus, mouse capture and mappings. For black VR check active OpenXR runtime, headset wake and tracking, XR logs, actual map, pawn possession, camera exposure and stereo rendering. A black mirror alone is inconclusive. Log tracking validity, height and up vector before recentering. Avoid hard-coded 180-degree compensation.
- Derive seats, forward vectors, safe exits, walk boundaries, teleport exclusions and lean limits from the same furniture layout. Test every transition and wrap, turn, Home, grab/release, reset, controller drift, UI and audio. Separate click edges from stick direction with radial dead zone and hysteresis. Log raw and processed axes before diagnosing missed clicks. Check for duplicate modifiers.
- Measure frame timing at target headset resolution. At 90 Hz the frame budget is 11.1 ms. Check GPU, game thread, render thread, shader cost, texture residency, transparency and both-eye stability. Use static batches, instances, baked lighting and LOD where appropriate. Match Nanite to actual renderer capabilities. A D3D11 SM5 baseline needs conventional meshes. Test DX12/SM6 features in isolation before changing a working profile.
- On a crash preserve logs and crash reports, inspect memory pressure and last successful stage, avoid concurrent heavy tools and resume from a verified checkpoint. A zero exit status alone proves little. Require fresh run-specific outputs. When unattended, try a read-only headless probe first. If UI interaction is unavailable, continue source work, offline tests and staging. Never weaken lock settings. Explicitly separate offline checks, saved editor state, desktop tests and headset results.

## Shipping checks

A successful compile, cook and archive each cover a different part of the release. Verify the Shipping executable against the current source, inspect the cook summary after shader compilation, then read the packaged file list. UE 5.9 can list a container with `UnrealPak.exe "<path>.utoc" -List`. Check the startup map, the settings material, controller meshes, actions and any assets loaded by name. Confirm the launcher points to this build with the right working directory and VR arguments.

If UE 5.9 staging fails while creating `StagedBuild_<Project>.ini`, check write access to Engine/Intermediate/Build/BuildCookRun. Use a writable staging copy of the packaging tools. Preserve the completed cook and its Zen data. Check the final Engine/Config marker, executable and containers as a set. An open editor may still have the previous native module in memory after the new binary is built.

### Verdant release checks

- Inspect the shader formats inherited from BaseEngine.ini. Adding SM6 can leave both DX11 and DX12 SM5 enabled. In Verdant, the SM5 compiler rejected dynamic loops in the garden and window spill materials. The cook still reported success. Search the entire cook log for failed materials and fallback warnings. For an SM6-only project, remove both inherited SM5 entries and confirm the shader archive and the launch arguments agree.
- For a file-based local cook, use `-SkipZenStore` in the cooker options and `-NoZenAutoLaunch` on BuildCookRun with an available local cache. Put AutomationTool logs, its saved folder and UBA cache under writable paths. Local file caches in 5.9 produce deprecation warnings.
- When staging from a writable engine copy, preserve the internationalization preset directory. For Verdant this was `Engine/Content/Internationalization/English/icudt78l` in the source tree. Check for `Engine/Content/Internationalization/icudt78l` inside the final pak. A missing preset can pass packaging and then stop the game at startup.
- Inspect both the pak and IoStore lists. Walk project dependencies from the startup map and check input actions, menu materials, controllers and other assets loaded by name separately. Unreferenced source assets may legitimately be absent. Verify the installed runtime files against the archive.
- Check preprocessor guards on camera tours and automatic exit options. VerdantReview runs only in an editor-capable executable. A timed wait for that tour in Shipping cannot verify a rendered frame. Record editor captures, packaged startup and headset checks separately.

## Preserving VR Preview

Keep standalone movement tests out of an active editor session. A second Unreal process can take over the SteamVR app key even with -nohmd. If Preview has audio while the headset stays in the waiting room, check the registered process against the editor. End the extra test, preserve unsaved work and reopen the editor if needed.
