# Unreal PC VR production

## Start a distinct world

- Inspect the brief, supplied media, current tools and disk state first. Resolve the installed editor and Blender paths from the machine. Check the project descriptor, plugins, Config, actual map and renderer overrides. Confirm the required Windows and .NET Framework SDKs before adding native modules. The inventory helper reads defaults only. Inspect launch arguments and the live log separately.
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

Use the live editor for art changes. Check the project directory, exact world package, Play stopped and clean affected packages before editing. Avoid overwriting manual changes. Back up affected sources, packages, map and validation record together. If using editor Python, resolve paths from the project, check imported module origins and reload changed dependencies in order. Use the editor script picker with a verified absolute path. Do not run full-build entry points just to inspect definitions.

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

Keep editor rendering active and let the Slate tick callback finish. Do not block it with sleeps. The helper writes a unique Review/Views-* directory, waits for complete PNGs, restores the camera on normal completion and writes complete.txt. Check file freshness, actual composition and camera restoration. Stop on map changes. An unfocused editor can stall rendering. Compare the main seat, both sides, standing view, nearest surface, horizon, feature close-up and a sequence covering the event.

The helper moves the camera. Control time, weather, FOV and exposure separately and restore overrides on completion or failure. Start with the marked angle. Compare the same crop and the full frame, isolate one suspect layer, fix its source and replay the same sequence. Check adjacent angles, read the final images and leave the approved seat view ready for review. Keep stable presets and before/after evidence in the [handoff](handoff.md).

## Movement and seating

- Derive seats, forward vectors, safe exits, teleport exclusions and floor bounds from the furniture layout. Default to grounded teleport. Reject walls, furniture, gaps, water, drops and unsupported edges with a clearance margin. A scenic destination needs a real support and a way back.
- Keep a valid floor anchor independent of tracked head movement. Leaning past the boundary must allow recovery without pushing the camera. Support deliberate left-pad glide alongside teleport on walkable floors. Allow motion along and away from walls while blocking travel through them. Preserve existing movement preferences and fixed observation points. Test tight corners, diagonal approaches, exits, turning and recentering from every seat.
- Filter the tracked origin and direction together. Use one trace for preview and landing, then revalidate on release. Reset filtering on a new press, tracking recovery or discontinuity. Check for ghost trails, blocked landings and release while turning. Separate button edges from axis direction with a dead zone and hysteresis. Log raw and processed axes before changing mappings.

## Settings menu for each world

Use the [player control standard](controls.md) for panel layout, bindings, ranges, mixer routing and save migration. Check [existing differences](controls.md#current-implementations) before adopting another world's plugin. Keep the implementation, inputs, panel material and save file local to the new world. Test the following in Play, VR Preview and the installed build with the editor closed.

- Use either Vive menu button or M to open and close. The panel should appear near the current line of sight, remain stable while pointing and pause movement. Release held props and cancel teleport before opening. Require a fresh press before resuming gameplay.
- Support either trigger, desktop clicks and drags, Tab or up and down for focus, and left and right for adjustment. Keep the hand and row that began the drag until release or tracking loss. Derive the pointer mapping from the same track endpoints used for drawing.
- Use View, Recenter view, Snap turn and Glide speed consistently. Keep weather and fire switches separate from sound sliders. Use a dedicated sound page if all controls cannot fit legibly. Keep Reset pillows separate from Reset defaults and require confirmation for Exit.
- Drive the light-strength slider from stored base intensities and the matching emissive, spill and reflection controls. Repeated adjustments must return to the original brightness at unity. Keep fire and other switches independent. Change environmental intensity at the source. Mixer gains adjust sound only. See [rainfall](weather.md#adjustable-rainfall).
- Save after a short pause, on release, on close and on shutdown. Clamp saved values and migrate old switches explicitly. Preserve preferences between sessions while starting on the designated seat. Test a fresh launch, a partial value, zero, a relaunch, reset and a canceled exit. Check editor and packaged saves separately.

## Runtime and recovery

- Prefer Play for desktop and VR Preview for the headset. Check input focus, mouse capture and mappings. For black VR check active OpenXR runtime, headset wake and tracking, XR logs, actual map, pawn possession, camera exposure and stereo rendering. A black mirror alone is inconclusive. Log tracking validity, height and up vector before recentering. Avoid hard-coded 180-degree compensation.
- Check the [performance protocol](performance.md) before stress tests or resuming after a stall.
- On a crash preserve logs and crash reports, inspect memory pressure and last successful stage, avoid concurrent heavy tools and resume from a verified checkpoint. A zero exit status alone proves little. Require fresh run-specific outputs. When unattended, try a read-only headless probe first. If UI interaction is unavailable, continue source work, offline tests and staging. Never weaken lock settings. Explicitly separate offline checks, saved editor state, desktop tests and headset results.
- If Live Coding fails, read the first actionable build error. A quick-restart warning about re-instancing can precede an unrelated failure. For a SwarmInterface NetFxSDK error, verify the required .NET Framework SDK installation and discovery separately from the bundled .NET runtime. Check which native binary is actually loaded after rebuilding.

## Preserving VR Preview

Keep standalone movement tests out of an active editor session. A second Unreal process can take over the SteamVR app key even with -nohmd. If Preview has audio while the headset stays in the waiting room, check the registered process against the editor. End the extra test, preserve unsaved work and reopen the editor if needed.

## Shipping checks

Use the [release checklist](release.md) for cook, staging, startup, desktop launchers and publication.
