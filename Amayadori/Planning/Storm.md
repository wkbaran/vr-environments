# Window rain and lighting

In desktop Play press 3 for the pillow and 2 for the window. Open M and move Rain intensity from 100% to 40%. At the same angle check for fewer full-sized drops on the pane, between the trees and along the roof. Close M, press R and watch the same area of glass for 34 seconds. Press R again to resume at 40%. Keys 5, 6 and 7 independently alternate the roof, forest and runoff groups between 25% and normal level. New sessions restore the last settings. Use M and Reset defaults to start wet with all three groups at normal level.

## Rain intensity

The first row uses a shorter track than the sound controls. The panel stores drag ownership by row, so a trigger held over another row keeps its original target. Test dragging across both endpoints, releasing either trigger, losing tracking and using the keyboard arrows. Check that changing intensity leaves roof, forest, runoff and lantern preferences alone.

RainSteps stores 0 through 20. LastRainSteps remembers the last wet setting across a dry restart. Old Rain=0 and Rain=1 values load as dry and full rain. Save the legacy flag too. Test a partial save, a dry relaunch with no tail, R to restore, and a reset to 100%.

RainDensity selects stable streaks, bead cells, trail lanes and roof emitters. Keep the last wet density when setting StopAt so the correct number of drops finish draining. The drop, splash and ring share an emitter index. Preserve the existing 100% animation and timing. Scale sound by density raised to 0.72 with a 450 ms ramp while wet. During shutdown each loop keeps its own tail.

## Glazing

The main pane and transom have parallel beveled faces. Only the entrance face applies a view-dependent, bounded scene-color shift using a glass index of 1.52. The interior reflection uses a single HDR cubemap captured from just inside the window. The shader projects each reflected ray onto the room bounds and increases reflectivity at shallow angles. Lantern brightness scales the reflected light. Objects near the glass have approximate parallax. Moving people and menus are absent from the bake.

After changing the room, let assets and shaders settle with Play stopped. Run `runpy.run_path(str(tools / 'window_glass.py'), run_name='rebake')['bake']()` in the rendered editor to refresh T_Room. Compare Review/Views-nr8ih1dq with Review/Views-vd2fj5_g for the bare opening and finished pane. Verify the distortion pass near the frame and check the reflection in both eyes.

## What runs in Play

- AmayaRoom replaces BP_Rain input. The pawn sets StopAt in game seconds on three materials and uses audio component ramps. A negative value returns to rainfall. The loops keep their place at an inaudible gain while the rain is off.
- The 3,400 streaks outside the overhang tail off in under a second. The eave has 68 independently phased emitters along a 5.6 m lip at X 109.4 cm. Matching time and position drive each falling drop, impact spray and ground ring. Nine drops land on broad leaves at fixed heights. Sources stop individually over 1 to 16 seconds. There is no collision simulation or leaf deflection.
- Main glazing and transom sit at X 3.1 cm. The glass shader uses local centimetres, bead growth, moving paths that clear smaller beads, highlights and tapering streaks. After shutoff the paths finish and retained beads fade over at most 33 seconds. This is a procedural approximation of merging and draining. The rain layer stays outside a separate 12 mm pane. Restarting returns immediately to an already wet pane.
- Six existing 48 kHz Rain City WAVs are copied unchanged into Art/Weather. See [sources.json](../Art/Weather/sources.json) for original folders and hashes. All six SHA-256 hashes match the project-generated WAVs published with Rain City. No audio comes from the reference video. UE imports them as looping SoundWaves in /Game/Amayadori/Audio. The canopy and ground tracks fade in 1.55 and 1.25 seconds, the stereo distance bed in 3.3 seconds, and the left eave, right eave and low splash in 13, 16 and 14 seconds. The distant sound is diffuse. The five localized sounds have individual attenuation and low-pass settings. Runoff audio follows the envelope, with no sample-accurate tie to individual rendered drops.
- Window spill, tea bounce and the paper lantern cast local shadows. The overhead directional light uses four cascades. The small sill lantern remains unshadowed to avoid projecting an oversized hard outline on the wall. Keep the masked leaves and contact shading under review for stereo shimmer.

## Verification

After the README build sequence, save only the intended map and packages. In an idle live editor use `runpy.run_path(str(tools/'verify_map.py'),init_globals={'LIVE':True})` to inspect the current map without reloading. The control builder reuses the existing Blueprint. For a changed graph, rebuild from a clean staging project. Recheck actor assignments after any layout regeneration.

The 44-second desktop recording opens at the pillow, changes seats around 4 seconds, shuts off the rain around 8 seconds and resumes around 42 seconds. The master mix reaches the noise floor around 25 seconds. Preview gain is +9 dB. About 15 distinct screenshots per second were captured and encoded at 30 fps. This capture rate includes synchronous screenshot overhead.

Use Tools/storm_take.py in an active PIE session for another take. It records game frames and timestamps under Saved/Storm and the UE master under Saved/BouncedWavFiles. Leave Play running for the full 44 seconds. An unfocused editor may mute the capture. For diagnostics only, record and restore the prior au.DisableAppVolume and editor background throttle settings. The verified session finished with 0 and background throttling enabled.

Matched the muted original at 00:30, 02:00 and 15:00. The window here is wider, the understory more open and rain finer. The second lighting pass moved the cool light away from the header and brought back fill on the daybed. Check the glass trails at 30 cm and watch the lantern edges, sill and leaf highlights during head motion. Headset comfort, spatial balance, stereo timings and walking remain unverified.
