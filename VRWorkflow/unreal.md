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

## Runtime and recovery

- Prefer Play for desktop and VR Preview for the headset. Check input focus, mouse capture and mappings. For black VR check active OpenXR runtime, headset wake and tracking, XR logs, actual map, pawn possession, camera exposure and stereo rendering. A black mirror alone is inconclusive. Log tracking validity, height and up vector before recentering. Avoid hard-coded 180-degree compensation.
- Derive seats, forward vectors, safe exits, walk boundaries, teleport exclusions and lean limits from the same furniture layout. Test every transition and wrap, turn, Home, grab/release, reset, controller drift, UI and audio. Separate click edges from stick direction with radial dead zone and hysteresis. Log raw and processed axes before diagnosing missed clicks. Check for duplicate modifiers.
- Measure frame timing at target headset resolution. At 90 Hz the frame budget is 11.1 ms. Check GPU, game thread, render thread, shader cost, texture residency, transparency and both-eye stability. Use static batches, instances, baked lighting and LOD where appropriate. Match Nanite to actual renderer capabilities. A D3D11 SM5 baseline needs conventional meshes. Test DX12/SM6 features in isolation before changing a working profile.
- On a crash preserve logs and crash reports, inspect memory pressure and last successful stage, avoid concurrent heavy tools and resume from a verified checkpoint. A zero exit status alone proves little. Require fresh run-specific outputs. When unattended, try a read-only headless probe first. If UI interaction is unavailable, continue source work, offline tests and staging. Never weaken lock settings. Explicitly separate offline checks, saved editor state, desktop tests and headset results.

## Preserving VR Preview

Keep standalone movement tests out of an active editor session. A second Unreal process can take over the SteamVR app key even with -nohmd. If Preview has audio while the headset stays in the waiting room, check the registered process against the editor. End the extra test, preserve unsaved work and reopen the editor if needed.
