# Beyond 2e performance and image quality

For a fixed gas hearth, see the [matched live and baked ring measurements](rain-fire-tea.md#baked-gas-ring). Compare whole frames with identical renderer settings. Check the near overhead view because ray marching cost changes with pixel coverage. Keep the bake independent of runtime Niagara Fluids when obstacles are static.

The development reference is a Bigscreen Beyond 2e on an RTX 3090 with 24 GB of VRAM. Recheck the active headset mode and hardware. Optimize for steady motion and a crisp view during involuntary head movement. A beautiful paused image can hide a poor VR experience.

## Budget by actual refresh rate

The display interval is 1000 divided by refresh rate in Hz. Leave room for variation and the compositor. The GPU targets below are planning estimates. Check CPU time, actual delivered frames and missed deadlines as well.

| Refresh | Display interval | Initial GPU goal |
| --- | ---: | ---: |
| 75 Hz | 13.33 ms | 10 to 11 ms |
| 90 Hz | 11.11 ms | 8 to 9 ms |

## Measure from the first playable scene

Start with a simple supported seat and input. Take a baseline before adding expensive features, then repeat after each major layer. After a stall or crash, preserve logs and start with idle temperature, GPU memory use, memory temperature if available and active throttle indicators. Compare changes in counters within the same driver session. Stop on new throttling, escalating stalls or lost responsiveness. A historical throttle counter alone cannot identify a cause.

Use a short monitored test with the heaviest groups disabled, then add them one at a time only while stable. An editor callback cannot protect startup or interrupt a blocked thread. Move to a sustained headset test after establishing stability. Keep temporary diagnostics out of saved maps and releases.

## Repeatable comparison

Use **full runtime-recommended resolution per eye and 4× MSAA** as the forward comparison target. Verify actual values. Treat a safer startup mode or a reduced release preset as a separate result. A matching single-eye offscreen render can rank candidate changes. It cannot predict stereo frame rate.

1. Log the build, map, seat, headset runtime, weather, resolution, driver, renderer and quality settings. Record SteamVR scale, OpenXR recommended and submitted dimensions, Unreal primary dimensions per eye, output per eye, caps and upscaler. Several independent settings can multiply together. A value of 100% does not prove a one-to-one pixel mapping.
2. Fix camera pose, FOV, exposure, weather, animation phase and random seed for image comparisons. Warm shaders, texture streaming and temporal history. Record cold-start hitches separately. Test stillness, a slow turn across the window, a lean toward trim, a walk to the closest pane and a teleport. Include the heaviest event, such as a breaking wave under rain. Repeat the same route and duration.
3. Use `stat unit` for initial CPU and GPU triage, a GPU capture for pass costs and a timed trace or CSV for distributions. Confirm headset delivery in the compositor. Keep desktop, VR Preview and packaged stereo results separate. An editor profile can include editor windows.
4. Record median and 95th percentile GPU and frame times, missed frames and reprojection. Inspect slow intervals for streaming, shader work, shadows, translucent overdraw, reflections or CPU stalls. Change one variable at a time. Compare matched input sizes when comparing algorithms and matched frame budgets when choosing a final preset.
5. Include a whole-scene run at the start and end. Hide one group or replace its expensive shader with a cheap equivalent, preserving depth and coverage where possible. Hiding an occluder changes what renders behind it. Treat deltas as clues and avoid adding them together. Repeat noisy comparisons. Retain sample counts and raw traces. Avoid claiming a speedup within run-to-run variation.
6. Restore caps, diagnostic flags, visibility, clocks and camera. Verify generator defaults, saved config and live values. Recheck the cooked build.

## Optimize in order of visible cost

Use measured bottlenecks to choose the next test. Keep a rollback point and compare the image after each change.

1. **Remove hidden work.** Use [conservative visibility](distance.md#bake-visibility-conservatively) across seats and routes. Split large animated surfaces into bounded tiles. Pad bounds for displacement, overlap the visible range for both eyes and match shared edge samples. Test behind, to either side and far ahead. Fade expensive motion into a cheaper distant surface without cutting off the horizon. Test rapid turns.
2. **Reduce redundant geometry.** Weld only vertices with matching attributes, including material, UV data, wind weights and normals. Preserve hard edges, seams and tangents. Inspect post-import render vertex and triangle counts. Simplify or instance repeated parts. Check whether extra tiles increase draw or CPU cost.
3. **Measure pixel shading.** Hold geometry fixed. Profile expensive loops, noise, texture fetches, lights, reflections and layered transparency. Precompute stable fields into filtered lookups. Skip fine work below the visible footprint while preserving broad variation, average brightness, haze and wet response. Validate edge cases at grazing angles.
4. **Separate foliage motion from overdraw.** Hold silhouettes fixed while testing simpler leaf shading, then compare wind on and off. Trim empty masked areas and hidden layers first. Preserve foreground gaps, wet highlights and window spill. Fade motion or bake sheltered plants only after checking every reachable angle.
5. **Bake selectively.** Try fixed interiors, occlusion, distant spill, sky layers or several varied cycles of a costly repeated effect. Keep parallax, control response and contact events live where visible. Compare memory, bandwidth, repetition and transition artifacts. Record dependencies and how to regenerate.
6. **Tune the launch preset last.** If needed, compare reduced samples or input resolution separately. Recheck clarity, head motion and missed frames. Keep a path back to the full benchmark.

## What to look for through the lenses

- Hold still, then move a few millimetres. Look at foliage tips, small lettering, trim, stars and wet highlights. Assess crawling, stereo rivalry, blur, trails, scale and apparent depth.
- For suspected eye mismatch, compare parallel desktop views about 64 mm apart as a diagnostic. Align only the surface under test, exclude occlusion edges and repeat one eye to estimate temporal variation. Confirm findings in the actual headset.
- Test variable rate shading with off and fixed-center cases first. For gaze tracking, check runtime support, permissions, calibration, valid samples with the headset worn and movement of the shading region when looking sideways without turning. A plugin, console setting or generated shading-rate image alone proves none of these. Keep eye-tracked savings out of estimates until measured.
- Start at the real seat, recenter and test each supported destination, menu, grab, reset and exit. Listen from both sides. Spend time at rest through repeated cycles and then turn quickly. Check for drifting frame time, heat, memory growth, obvious loops and fatigue.

## Record a decision in the project handoff

| Evidence | Record |
| --- | --- |
| Build and method | Revision, engine, map, renderer, AA, test path, duration and sample count |
| Headset | Runtime, refresh, per-eye input and output, resolution caps, foveation evidence |
| Timing | Game, render and GPU times, median and p95 frame time, reprojection and misses |
| Perception | What improved, what regressed, which eye, stress view and remaining headset checks |
| Decision | Kept or reverted, reason, reproducible settings, trace location and rollback point |

See [renderer selection](rendering.md) and [Epic XR performance features](https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-performance-features-in-unreal-engine).
