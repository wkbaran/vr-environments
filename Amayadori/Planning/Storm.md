# Canopy rain and room lighting

## Revision 11

Use 1 for the daybed, 2 for close glass and 3 for the pillow view of the evergreen. Press R after a gust. The open paths clear first. Watch the last eave drops hit their receivers, then the remaining cedar drops and the slower glass trails. N toggles the room lights and their reflections. The selected hour and distant warm opening stay independent.

### Time of day

The slider holds a chosen hour. `TimeOfDayMinutes` is local to the world. First launches, older profiles and reset use 18:45. Drag in five-minute increments or use the left and right arrows for quarter-hour changes. The light path is an artistic approximation for an overcast cedar forest. There is no relationship to the PC clock or season.

Six movable lights and the fog actor use the AmayaDaylight tag. The pawn retains the original linear light colors, intensities and fog tint. Interpolating the sky palette also changes the angle of cloud-filtered light. Fourteen local materials share the exterior tint, including the distant ridge, upper canopy, low planting, ground, bark, rain and glazing drops. The four lantern lights remain independent. WindowPower controls warm spill and wet specular reflections through the window aperture, using the sill lantern, paper lamp and diffuse room as sources. The distant lit opening stays warm. The reflection on the glass itself still uses the local static room capture with lamp gain.

Run `Tools/forest_hours.py` after any standalone regeneration of the storm materials. The full throughfall pass calls it automatically. Rebuild AmayaRoom for code changes. Use `Tools/Review.ps1 -Hours` for 16 fixed-step editor game captures under Saved/Weather11/Hours. The editor-only -HourTour switch with -AmayaReview exercises the same controls in motion at a fixed 30 fps. Only this test sweeps the time automatically.

### Interception and wind

- `Tools/throughfall_mesh.py` casts upward from the bank into the unrotated main stand's cedar sprays and crowns. For each seeded location it records the lowest interception, leaving some holes for the masked foliage. UV0 carries the ribbon corner, UV1 the per-path seeds and UV2 the receiver and signed source height. Crossed strips share one event. The 2,872 open paths and 3,728 drip paths are active at different times.
- `Tools/forest_air.py` integrates the travelling gust over the fall, with less wind under the canopy. Open paths use 590–930 cm/s and 19 ms exposure. Intercepted drops accelerate from rest, vary in frequency and linger for 0.38–2.5 seconds plus flight time. The shelter mask starts beyond the lip at X 109.4 cm. This is a baked approximation. Moving needles and understory leaves do not trigger runtime collision checks.
- The 68 lip emitters retain their positions. Only drops in flight can finish after shutoff. One source decision drives the drop, its splash and ring. Ground landings drift with the wind. Ten broad leaves hold their contact points steady until the drop lands, then bend. The separate glass layer has transparent centers, filtered highlights and a longer drain of up to 33 seconds.
- A shared instance per exterior material keeps roots still and lets shoots bend in the same weather. The wet film starts each new curve at its current value. Near growth takes 1.85 s to wet and 12 s to dry, upper foliage 3 and 17 s, bark and litter 9 and 48 s. These are exponential time constants. The nearest bush uses the four local Poly Haven Shrub 04 forms and original tapered branches. The bonsai is unchanged.

### Ground planting in a downpour

The 311 ferns and 211 shrubs share eight weighted meshes. Saplings, underwood and the broad leaves below the eaves have three more. UV0 retains the surface mapping. UV1 records the individual leaf phase and distance from the attachment. UV2 stores canopy exposure and any eave emitter number. UV3 records transverse position and size. The authored broad blades use the existing rib in UV0. For the shrub, the 18- and 21-vertex leaf islands are rooted at their nearest woody attachment. Other shrub islands only see the slow wind. The Blender pass rejects mismatched or missing eave receivers.

`ApplyRain` integrates seconds of full rainfall at each slider transition. Four shared dynamic materials advance the clock between changes. `Tools/leaf_response.py` uses that exposure to stagger filling, cupping and release across the planting. The cycle stops advancing at zero rain, the remaining load fades, and dry startup has no drops. Changes in rain intensity alter fill rate without resetting phase. The amount per leaf is procedural. The ten eave receivers additionally use the fall time, jitter and lane selection from `storm_materials.py`. Other strikes are statistical, pressing a local patch to one side of the rib. Their strength scales with intensity squared. Displacement fades with distance.

143 of the larger catchment tips carry a small icosphere tagged with UV0.x above 20. UV0 and UV3 encode the undeformed sphere direction. The drop grows during the last part of filling, samples the leaf at release and accelerates down at 981 cm/s² as the tip recovers. It shrinks out above the bank. This is a shader approximation with no per-drop CPU updates or secondary collision checks. The leaf glint and tip weight share a clock. For a close check, watch the light green tip just above the central fern.

Above 70% rain, the outer blade picks up an additional set of staggered strikes, and more of the original impact reaches the tip. At full intensity this second set has 1.63 to 2.79 opportunities per second per blade. Vary the force and offset independently, cap overlapping hits, and keep the original timing for wetting, release and eave contact. Neither clock is retimed during a slider drag.

The cedar bake marked 48,112 of 52,650 underwood blades and 415 of 1,984 sapling blades as covered. These receive very little of the added motion. All 157 broad catchment leaves cleared the cedar test. The separate roof mask still reduces their response near the window. Repeated ferns and shrub sprigs use the roof and distance masks without a per-instance cedar ray test.

### Mixer and upgrades

The six loops stay inactive until the pawn loads settings. Original component gains, placement and filters are retained. Dry startup has no active loops. Wet playback ramps toward intensity raised to 0.72 in 450 ms. On stop the roof falls away in 320 ms, the ground in 1.1 s, eaves in 1.5 s and the diffuse forest bed over 3.3 s. Three channel sliders and master act separately. An inaudible floor on a live stop preserves loop position.

`Rain` records enabled state. `RainPermille` and `LastRainPermille` store tenths of a percent. Read legacy RainSteps and LastRainSteps at 50 units per step, keeping the flag-only fallback and writing the nearest compatible step. Keep Forest as the saved key for Exterior rain and Lanterns for Room lighting. LightsOut is separate. Initial dry shader state skips all tails.

### Regeneration

1. Preserve the map and affected packages. With the previous forest and corresponding Saved/Tailor exports available, run Blender 5.3 with `--background --factory-startup --disable-autoexec --python-exit-code 1 --python Amayadori/Tools/throughfall_mesh.py`. Changed geometry needs a fresh mesh group or explicit reimport. The importer skips existing packages.
2. Run `Tools/rain_weights.py` in the same background Blender configuration with the original Saved/Exchange fern and shrub exports and Saved/Tailor exports present. It writes eleven weighted models and weights.json to Saved/LeafWater/Meshes. Rebuild AmayaRoom. In the idle rendered UE 5.9 editor on L_Amayadori run `Tools/throughfall.py` as a script. This updates all rain layers and adds the nine exterior material responses while retaining existing textures, masks and normals. Reapply this pass after regenerating original materials. For a foliage-only revision of the completed forest use `Tools/plant_hits.py` instead.
3. Once streaming and compilation settle run `Tools/tea_reflection.py`. This builds the shared 512 px HDR cube, refreshes tea and celadon with local parallax and lantern gain, then refreshes the window capture. Reopen and run `Tools/verify_map.py` to verify the saved scene.
4. Use the isolated desktop checks from the README. The motion run captures 225 frames from the window. Rain stops after 120 frames. Verify physical controller input, headset routing and full-resolution stereo performance in VR.
5. For matched garden shots run `Tools/Review.ps1 -GardenRain 100`, then repeat with 30 and 0. Each run writes 150 frames at 30 fps to Saved/Weather11/Garden. Copy them before the next run. Compare the central broad leaf, fern tips and rooted stems.

## Original glazing and review history

## Glazing

The main pane and transom have parallel beveled faces. Only the entrance face applies a view-dependent, bounded scene-color shift using a glass index of 1.52. The interior reflection uses a single HDR cubemap captured from just inside the window. The shader projects each reflected ray onto the room bounds and increases reflectivity at shallow angles. Lantern brightness scales the reflected light. Objects near the glass have approximate parallax. Moving people and menus are absent from the bake.

After changing the room, let assets and shaders settle with Play stopped. Run `runpy.run_path(str(tools / 'window_glass.py'), run_name='rebake')['bake']()` in the rendered editor to refresh T_Room. Compare Review/Views-nr8ih1dq with Review/Views-vd2fj5_g for the bare opening and finished pane. Verify the distortion pass near the frame and check the reflection in both eyes.

## Verification

After the README build sequence, save only the intended map and packages. In an idle live editor use `runpy.run_path(str(tools/'verify_map.py'),init_globals={'LIVE':True})` to inspect the current map without reloading. The control builder reuses the existing Blueprint. For a changed graph, rebuild from a clean staging project. Recheck actor assignments after any layout regeneration.

The 44-second desktop recording opens at the pillow, changes seats around 4 seconds, shuts off the rain around 8 seconds and resumes around 42 seconds. The master mix reaches the noise floor around 25 seconds. Preview gain is +9 dB. About 15 distinct screenshots per second were captured and encoded at 30 fps. This capture rate includes synchronous screenshot overhead.

Use Tools/storm_take.py in an active PIE session for another take. It records game frames and timestamps under Saved/Storm and the UE master under Saved/BouncedWavFiles. Leave Play running for the full 44 seconds. An unfocused editor may mute the capture. For diagnostics only, record and restore the prior au.DisableAppVolume and editor background throttle settings. The verified session finished with 0 and background throttling enabled.

Matched the muted original at 00:30, 02:00 and 15:00. The window here is wider, the understory more open and rain finer. The second lighting pass moved the cool light away from the header and brought back fill on the daybed. Check the glass trails at 30 cm and watch the lantern edges, sill and leaf highlights during head motion. Headset comfort, spatial balance, stereo timings and walking remain unverified.
