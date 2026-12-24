# Beyond 2e performance and image quality

The development reference is a Bigscreen Beyond 2e on an RTX 3090 with 24 GB of VRAM. Recheck the active headset mode and hardware. Optimize for steady motion and a crisp view during involuntary head movement. A beautiful paused image can hide a poor VR experience.

## Budget by actual refresh rate

The display interval is 1000 divided by refresh rate in Hz. Leave room for variation and the compositor. The GPU targets below are planning estimates. Check CPU time, actual delivered frames and missed deadlines as well.

| Refresh | Display interval | Initial GPU goal |
| --- | ---: | ---: |
| 75 Hz | 13.33 ms | 10 to 11 ms |
| 90 Hz | 11.11 ms | 8 to 9 ms |

## Repeatable comparison

1. Log the build, map, seat, headset runtime, weather, resolution, driver, renderer and quality settings. Record SteamVR scale, OpenXR recommended and submitted dimensions, Unreal primary dimensions per eye, output per eye, caps and upscaler. Several independent settings can multiply together. A value of 100% does not prove a one-to-one pixel mapping.
2. Warm shaders, texture streaming and temporal history. Record cold-start hitches separately. Test stillness, a slow turn across the window, a lean toward trim, a walk to the closest pane and a teleport. Include the heaviest event, such as a breaking wave under rain. Repeat the same route and duration.
3. Use `stat unit` for initial CPU and GPU triage, a GPU capture for pass costs and a timed trace or CSV for distributions. Confirm headset delivery in the compositor. Keep desktop, VR Preview and packaged stereo results separate. An editor profile can include editor windows.
4. Record median and 95th percentile GPU and frame times, missed frames and reprojection. Inspect slow intervals for streaming, shader work, shadows, translucent overdraw, reflections or CPU stalls. Change one variable at a time. Compare matched input sizes when comparing algorithms and matched frame budgets when choosing a final preset.
5. Protect the view. Reduce unseen geometry, small secondary shadows, far wind animation and redundant translucent layers before sacrificing near detail, focal reflections or primary resolution. Restore temporary diagnostic settings. Recheck the cooked build.

## What to look for through the lenses

- Hold still, then move a few millimetres. Look at foliage tips, small lettering, trim, stars and wet highlights. Assess crawling, stereo rivalry, blur, trails, scale and apparent depth.
- For suspected eye mismatch, compare parallel desktop views about 64 mm apart as a diagnostic. Align only the surface under test, exclude occlusion edges and repeat one eye to estimate temporal variation. Confirm findings in the actual headset.
- Test variable rate shading with off and fixed-center cases first. For gaze tracking, check runtime support, permissions, calibration, valid samples with the headset worn and movement of the shading region when looking sideways without turning. A plugin, console setting or generated shading-rate image alone proves none of these. The earlier Xpedition test recorded zero confident gaze samples. Keep eye-tracked savings out of estimates until measured.
- After instability, follow [recovery guidance](unreal.md). Establish idle temperatures and throttle counters. Use short monitored runs. Stop on new thermal throttling or a stall. Never infer the cause from an old cumulative counter.

## Record a decision in the project handoff

| Evidence | Record |
| --- | --- |
| Build and method | Revision, engine, map, renderer, AA, test path, duration and sample count |
| Headset | Runtime, refresh, per-eye input and output, resolution caps, foveation evidence |
| Timing | Game, render and GPU times, median and p95 frame time, reprojection and misses |
| Perception | What improved, what regressed, which eye, stress view and remaining headset checks |
| Decision | Kept or reverted, reason, reproducible settings, trace location and rollback point |

Historical example only. Xpedition's earlier desktop editor plus Play comparison went from 11.95 ms with live clouds to 9.37 ms with baked drift. The 2.58 ms difference is a reason to test a bake. It cannot predict stereo gains or the current build.

See [renderer selection](rendering.md) and [Epic XR performance features](https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-performance-features-in-unreal-engine).
