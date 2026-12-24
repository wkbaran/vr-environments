# VR Environments

Apply this workflow to Unreal PC VR environments in this workspace. Follow the user's current brief and any project-specific instructions. Keep each world independent. Reuse the engineering from Tideglass and RainCity while developing original layouts, architecture, props, sound and atmosphere. Leave other projects untouched.

## Windows file locations

Never write directly to any directory under OneDrive, including a workspace opened there. Use the normal `%USERPROFILE%\Downloads` directory for downloads and launchers and `%USERPROFILE%\Documents` for projects and documents. Let OneDrive handle synchronization. Check the resolved destination before writing, including shortcuts, generated assets and build output. If a known folder redirects into OneDrive, use the corresponding local profile folder instead.

## Start here

Prefer the Blender and Unreal Engine MCPs whenever possible. They are much faster than Computer Use. Verify each connection with a read-only query. If either MCP fails to connect, ask the user for help before switching to Computer Use for that editor. Continue independent work while waiting.

For video-based worlds, revisit the original video after each major iteration and again before final review. Compare matched views and motion at several timestamps. Prioritize the visible differences that matter most from the main seat.

1. Identify the intended project and revision. Run `python VRWorkflow/inspect_project.py Tideglass` from this directory, substituting the actual project folder. For a new world use `python VRWorkflow/inspect_project.py .` to inventory examples. Resolve the actual editor world and any active Play session separately. Treat old notes, screenshots, shortcuts and success markers as leads. Check current files and timestamps.
2. Read [the Unreal workflow](VRWorkflow/unreal.md) for project creation, live updates, controls, verification and recovery. Read [the visual guide](VRWorkflow/art.md) for reference analysis, modeling, lighting, animation and realism. Read [the Tideglass index](VRWorkflow/tideglass.md) when adapting its tools or working on Tideglass.
3. For new projects choose a unique directory, project descriptor, map and content namespace. Establish scale, a seated sightline, lighting and working desktop and OpenXR controls before expensive detail. For edits, capture a baseline from the complaint angle, identify the responsible source, and protect what the user already likes.
4. Implement the change and verify it directly. Prefer targeted updates in the open editor with Play stopped. Preserve unsaved work. Do not ask the user to run a shortcut when the editor or other available tools can do the job. If a connection really needs user intervention, explain the smallest unblock promptly and continue independent work. Leave security and Windows lock settings alone.
5. In VR the viewer can lean much closer to surfaces than a desktop overview suggests. Review materials and geometry at actual seated eye height and at close range, including 15–40 cm from reachable objects. Check texture resolution and physical scale, seams, grain, normals, roughness, edge bevels, contact shadows and legible controls from both direct and grazing angles. Inspect motion for shimmer, texture streaming and changes in detail. Use desktop close-ups to catch defects early and confirm stereo depth and clarity in the headset before claiming VR validation.
6. Plan rendering quality and performance around every seating position and the complete reachable walking area. Include physical lean, turning, teleport landings and transitions. Keep the best quality on surfaces, reflections and shadows visible from those positions. Optimize inaccessible and unseen work first. Confirm changes from the seats and walking routes in motion.
7. Keep locomotion grounded. Limit controller glide and teleport landings to supported walkable floor. Block walls, furniture, pools, drops, gaps and any area that could cause hovering or flight. Give obstacles a small clearance margin. Keep a valid floor anchor independent of physical headset motion, so leaning or taking a real step beyond the margin never traps the player. Allow sliding along and backing away from boundaries without pushing the camera. Check seat exits, tight corners, diagonal sliding, recovery after leaning into an obstacle and teleport edges. A separate seated or scenic view needs physical support and a safe floor exit.
8. Capture matched views with the project's own camera script or [the portable capture queue](VRWorkflow/capture_views.py). Check the actual images and fix visible regressions. Keep the editor ready for Play or VR Preview. Report what changed, what was verified, preview paths and outstanding headset checks. Never equate desktop success with physical VR validation.

## Guides for future environments

For a new world, start with [visual references and preferences](VRWorkflow/references.md). Use the guides below as the work requires. For an existing world, preserve the working build and the parts the user already likes. Project-specific findings belong in its handoff.

Bill often favors a quiet, usable room with a much larger world outside. Compose from the seat or pillow. Keep a nearby object that establishes scale, a window with real depth and a view worth watching for a long time. Favor plausible fittings, restrained finishes, small signs of occupancy and motion with a visible cause and aftermath. Warm pools of light against cool rain are one recurring choice. A bright industrial berth or dark orbital room can work equally well. Follow the current brief.

| Task | Read | Apply first |
| --- | --- | --- |
| Choose an engine and renderer | [Rendering](VRWorkflow/rendering.md) | For new PC VR projects, try UE 5.9, DX12, forward shading, instanced stereo and 4x MSAA. Compare alternatives on a representative scene before migrating a working project. |
| Check clarity and frame delivery | [Performance](VRWorkflow/performance.md) | Protect fine detail on the Beyond 2e during small head movements. Record stereo timings and verify actual gaze tracking before counting savings. |
| Obtain and prepare source materials | [Assets](VRWorkflow/assets.md) | Prototype with free scans and reusable assets. Check public redistribution rights and get approval before spending. |
| Shape rock, moss and vegetation | [Nature](VRWorkflow/nature.md) | Establish geological structure, species and growth conditions before increasing density. |
| Build surf, pools or underwater views | [Water](VRWorkflow/water.md) | Connect the crest, impact, runoff, wetness and retreat. Test the complete sequence. |
| Put rain on glass or mist in a valley | [Weather](VRWorkflow/weather.md) | Work from one convincing pane outward. Preserve interior comfort and exterior depth. |
| Build a skyline, mountain range or star field | [Distance](VRWorkflow/distance.md) | Check parallax from every reachable position before replacing geometry with a distant image. |
| Furnish, finish and light a room | [Interiors](VRWorkflow/interiors.md) | Review a connected seat, wall, light and window together at actual eye height. |

## VR rendering and stability

- Start with the newest relevant features in the installed engine and Blender. Check what the last two releases added and test the visual benefit from the headset views before upgrading. When GPU time is tight, protect the scene's focal points first. For a window lounge, try reducing secondary light shadows before sacrificing cloud detail or water reflections.
- Record the actual per-eye input and output dimensions, headset refresh rate and frame times. Check SteamVR resolution, the XR target, primary screen percentage and resolution caps together. Avoid stacking supersampling. A frozen desktop mirror or blank headset warrants checking OpenXR session state, tracking, frame submission and GPU stalls before changing artwork. Verify confident gaze samples with the headset worn before claiming eye-tracked foveation.
- Compare the same camera and motion after temporal history settles. Report median and slow-frame timings separately for desktop and stereo. Editor GPU profiles can include both the editor and Play. For a 75 Hz headset, compare GPU time with the 13.3 ms frame budget. A desktop test at the headset's upscale ratio helps diagnose aliasing but cannot predict headset frame rate. Restore temporary caps, resolution overrides and diagnostic switches after testing. Verify the saved config, live settings and generator scripts agree. Check shader compiler logs after compilation finishes, even if the material API initially reports no errors.
- After a crash or stall, start with a passive baseline and short monitored tests. Prioritize GPU temperature and active thermal throttling over fan percentages. Check memory temperature when exposed, and compare cumulative throttle counters before and after each test in the same driver session. Stop on new throttling or loss of responsiveness. Do not infer the cause of a crash from a historical counter alone.

## Common visual fixes

- For shimmer, check overlapping faces, subpixel trim, texture mip bias, sharp normal maps and shadow edges. Integrate fine stripes over the pixel footprint and preserve nearby texture detail. Compare TAA and TSR at equal input resolution, then check ghosting, clarity and frame time during headset turns.
- For distant scenery, consider a high-quality HDR bake with different drift rates for near and far layers and a fixed upper sky. Hide the cabin, freeze time and exposure across all faces, and check seams and horizon speckle. Compare fixed-camera images several seconds apart to confirm motion. Rebake after changing the sun or sky lighting. Keep the live source and a reproducible bake script. If a baked sky darkens the cabin, check the skylight capture distance against the sky mesh radius.
- UE 5.9 Single Layer Water shares the scene reflection method. For selective reflections, test standalone hardware reflections with raster lighting and an audited material roughness cutoff. Keep reflected objects visible to rays. Recheck eligibility after adding glossy materials. Verify the water pass in the GPU profile and compare reflections with screen traces disabled. Scene setup still costs GPU time.

## What makes a space feel real

- Use Rain City as a reference for how ordinary, usable objects establish scale. In Xpedition the tea table already worked. The illusion broke at bulky wall fittings, deep ceiling relief and a roof corner projecting past a diagonal wall. Inspect junctions from the controls, along the floor and from low, oblique angles.
- For a new finish, show one connected wall bay, ceiling section and window support first. Compare from the same seat before extending the treatment. Preserve the parts that already work. Use the user's screenshot to identify the exact object. The blue cabinet pulls were the two long outer bars, distinct from the short center handles.
- Favor broad, quiet surfaces with detail that rewards leaning in. On Xpedition use warm satin ivory with darker champagne pulls, trim and grilles, thin recessed seals and selective blue light. Give each detail a purpose. Use fine louvers, small round fasteners, shallow service panels, legible markings and clean edge transitions. Remove unexplained shapes and check that fittings have mounts.
- Judge water and sky in motion from where people sit. Give ripples something bright and dark to reflect and make sure the movement reads across the room. Keep cloud drift perceptible. Try small emissive points with restrained bloom for star lights before adding volumetric effects. For gallery shots, include the furniture and view together so the viewer can judge scale.

## Recurring details and controls

- Include the same tea service in each environment unless the brief calls for something else. Start from [Amayadori's tea set](Amayadori/Tools/tea_service.py), with its celadon teapot, two cups of green tea, wooden saucers and tray. Keep the scale and silhouette consistent. Adapt the setting around it and keep the pieces within reach. Use local packages and refresh the reflections for the new room. See [interiors](VRWorkflow/interiors.md).
- Give every world the same settings menu conventions. Open with either Vive menu button or M. Support pointing and dragging with either trigger, mouse and keyboard. Include seating, recenter, movement, snap turn, master and local sound levels, lighting, reset and confirmed exit. Adapt the environmental controls to the scene. Save preferences locally and start each new session at the intended seat. See [Unreal controls](VRWorkflow/unreal.md).
- Use a continuous range for weather where practical. In Amayadori the slider changes drop density and sound together while the mixer stays independent. At zero let the glass and roof drain. Verify a saved dry start, a partial setting and full intensity. See [weather](VRWorkflow/weather.md).

## Stereo and interaction checks

- If a corner or door shimmers differently in each eye, compare two parallel views 6.4 cm apart at eye height. Repeat one view to check temporal noise. Align the wall plane before comparing crops and exclude edges at other depths. Isolate ambient occlusion, specular highlights and cast shadows one at a time.
- In Xpedition on UE 5.9, conventional sun shadows stayed in place. With `r.AmbientOcclusionLevels=1`, using `r.AmbientOcclusion.Method=1`, `r.GTAO.UseNormals=1` and `r.GTAO.FalloffEnd=52` reduced the mismatch at the corner, door and circular trim. The user confirmed an improvement in VR. Treat these as project-specific settings. Check the cooked configuration and frame time before adopting them elsewhere.
- When reimporting Xpedition instruments, run `bind_enamel()` from `Tools/surfaces.py` and `refine_instrument_precision()` from `Tools/instrument_review.py`. The latter sets Nanite position precision to 6 on Legend, Graphite and Bone. Inspect small legends at arm's length with the displays both on and off. Track aliasing in lit display graphics separately.
- For teleport jitter, filter the tracked origin and direction together, then use the same trace for the preview and the actual landing. Reset on a new press, tracking recovery or discontinuity. For ghost trails, check the render pass. Xpedition draws the guide after temporal reconstruction with a short depth fade for occlusion. Test near and far targets, blocked landings, tracking loss and release while turning.
- A desktop shortcut can run a different revision and retain different effect toggles from VR Preview. Resolve its target, working directory and arguments. Verify the packaged executable, content containers and settings together. Preserve the previous build and any unsaved editor work.

## Monorepo and reusable assets

Keep one repository with an independent Unreal project per environment. A developer should be able to download one world and open it without the others. Share workflow, tools and source references. Keep runtime dependencies inside the consuming project and avoid cross-project package paths. When introducing a world, add its folder to the README and test a sparse checkout with its own Git LFS filter.

- Commit source code, configuration, generators, import recipes, documentation and versioned manifests to Git. Use Git LFS for maps, Unreal packages, original Blender files and project-specific binary inputs that may be redistributed. Review large binary changes before committing. Each new version can consume its full size again.
- Check the [asset library](AssetLibrary/README.md) before downloading a scan. Pin reusable inputs by ID and version in [the catalog](AssetLibrary/catalog.json). Record source, creator, license evidence, physical scale, map roles, SHA-256, target path and import recipe. Keep recoverable third-party originals in the shared cache or a verified external mirror. Confirm restoration from a clean checkout before retiring any existing LFS source.
- Keep restricted originals, reusable derivatives and receipts in private storage outside public Git and LFS. Document a permitted import path and a redistributable fallback. Check the license before sharing raw, imported or packaged content.
- Keep packaged builds in separate release storage. Exclude local caches, temporary downloads, generated binaries, Saved, Intermediate and DerivedDataCache. Review the actual file list and LFS objects before publication. Check storage and download usage as the collection grows.
- Verify a cache with `python AssetLibrary/library.py verify`. Restore into staging first, check the intended destination and preserve any local differences. See the [single-world setup](README.md#download-one-environment) for the public repository layout.

## Publishing from Windows

- A launcher downloaded from chat may run from Downloads. In a batch file, `%~dp0` means the directory containing that copy of the launcher. An error ending in `Downloads\work\publish-reviewed.py` identifies the old export launcher. It failed before staging or pushing. Use the publisher for the current reviewed commit. For the Xpedition update, `Publish-Xpedition.cmd` starts with “Reviewed Xpedition update” and uses Git and Git LFS directly. Both `Publish-VR-Environments` launchers belong to the earlier export.
- Give each release a distinct launcher name and print the destination and reviewed revision at startup. Resolve the workspace independently of the download location. Verify the checkout and any required helper files before proceeding. Provide a read-only `--check` mode and test a standalone copy from outside the workspace. When handing it off, give the exact filename and how to recognize it.
- Check the reviewed commit, remote URL, current remote branch and LFS objects before uploading. Push LFS objects first, then the reviewed commit without forcing. Confirm the resulting remote revision. A successful preflight alone does not confirm publication.

## Keep future sessions fast

Keep generators, source assets, dependencies, import settings, controls, camera presets and current verification commands in the project. Record proven fixes beside the code and keep one current handoff per project. Store transient logs and experiments under Saved. Preserve the working method outside Saved before relying on it. Update this shared guide only for lessons that transfer across projects.
