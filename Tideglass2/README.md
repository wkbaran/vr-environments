# Tideglass2

Open Tideglass2.uproject in UE 5.9. The editor and game start on /Game/Tideglass2/Maps/L_Tideglass2. Use Play for desktop review. Start SteamVR with the Beyond tracking before opening Unreal for VR Preview. The project uses DX12, SM6, forward shading and 2x MSAA.

[Placement review](Review/VillasCapeB/MarkedView.png) Â· [Main couch](Review/VillasCapeReach/Seat.png) Â· [Cliff homes](Review/VillasCapeB/Homes.png) Â· [Rail](Review/VillasCapeRoof/Rail.png) Â· [Lower homes](Review/VillasCapeB/Row.png) Â· [Tower](Review/VillasCapeRoofFire/Crown.png) Â· [Original composition](Review/Baseline/Seat.png) Â· [Video reference](https://www.youtube.com/watch?v=QfgOFJ8PJ1s&t=452s)

## Public edition

This map uses the four original movable bolsters. The optional licensed linen set stays in the local edition. The controls, three rain sectors, fire, tea reflections and island water are shared across both editions. No additional pillow downloads are required.

## Player controls

Follow the [shared controls](../VRWorkflow/controls.md).

- Press M or either wand menu button. Use a mouse or either trigger to point and drag. Tab and arrows navigate and adjust. Enter and Space activate.
- Start at Home. F1 through F4 select Home, Left sofa, Rail and Right sofa. C cycles, Home returns to the couch and F recenters the current view. On the right pad, center cycles, bottom returns home and left or right snap turns. Hold the top and release on a valid landing. Click off-center on the left pad to glide. WASD and Q/E work on desktop. Default speed is 56 cm/s and default snap is 30 degrees.
- R pauses or restores the storm. Adjust intensity continuously or in five percentage point steps. Roof rain controls the canopy, Exterior rain the basin, Eaves & runoff both eaves and both drains. Keys 1/2 change all three gains together and preserve individual mutes unless all three are silent. Keys 3/4 change fire, 5/6 breeze and 7/8 surf. Hold a grip and click the same pad vertically for rain on the left or fire on the right. Horizontal clicks adjust breeze. Master reaches 100% and each source allows the original 200% boost.
- Fire controls flames, active highlights, light and sound. The coals cool after shutdown. N toggles Lights out independently. Room lighting adjusts ten fixtures up to 200% in 5 percentage point steps. Plant motion and Sea spray remain separate. Hiding spray leaves both surf sources audible.
- Grab and release pillows with either trigger. P or Reset pillows returns just the throws. Reset defaults restores the mix, room, movement, pillows and Home. Confirm Exit within five seconds.
- Saved/Tideglass2Mix.ini version 2 reads the original Rain into three channels and preserves Surf, PerchLight, Fire, Breeze and the four switches. Last positive intensity is separate from the rain switch and mixer. Changes save on release, idle, close and shutdown.

## Island surf and storm, December 30, 2026

From the rail, follow a smooth swell around both ends of the large island. Whitewater forms at the exposed rock and drifts around the ends. Look for darker gaps between patches, a quiet near face and curling waves on the mainland reef. Compare with the [Bandon Beach approach](https://www.youtube.com/watch?v=NmM-OvhuL68&t=41s).

- Tools/tides.py shares the phase and displacement profile with the surface shading. The rounded shoulders bend inward behind the stack. The foam shader reconstructs three successive arrivals and applies islandFoamGain of 2.5 before clamping coverage. This approximates wave diffraction and foam transport.
- Tools/island.py supplies the same exposure and delay to the rock wash. The near-side film and the two legacy SpindriftHQ sites 15 and 16 stay disabled. Recheck the contact list when rebuilding the spray mesh. The other 78 sites keep their timing.
- Tools/storm_field.py drives three sectors of wind-driven rain with staggered gusts and moving density bands. Roof, exterior and drainage fades last 0.32, 0.65 and 1.5 seconds. The cups and tea share a 512 px HDR reflection between the tea surfaces.

The saved materials and map are ready to use. For an optional rebuild, close Unreal and set UE_ENGINE_ROOT to the UE 5.9 Engine directory. The storm scripts default to the standard Epic Games installation. From Tideglass2, run Tools/BuildEditor.ps1 with the appropriate -Engine and -SdkRoot, then run these PowerShell commands as needed.

```powershell
.\Tools\StormCapture.ps1 apply_island
.\Tools\StormCapture.ps1 storm_probe
.\Tools\StormCapture.ps1 install_storm
.\Tools\StormReview.ps1 -Mode StormReview
```

Refresh the tray probe before rebuilding the storm materials after enclosure changes. StormReview also supports StormUpgrade, StormReload, PanelTest, WeatherTest, LoungeTest, TerraceTest and TerraceVRCheck. For packaging, set UE_SDKS_ROOT to the AutoSDK and run Tools/Package.ps1 build followed by Tools/Package.ps1 stage with the same fresh -ReleaseName. Use -StageRoot for a separate compatible staging installation.

The local Shipping tests used 70% per axis and 2x MSAA. They covered offscreen startup, controls and saved preferences. Check stereo presentation and frame delivery on the target headset.

## VR performance and profiling

Tideglass2 uses 70% of the OpenXR recommended width and height per eye in Config/DefaultEngine.ini. BP_RetreatPawn only queries the setting at startup. This keeps the project setting effective before the first stereo frame and leaves global SteamVR preferences alone. The prior recommendation was 3560 x 3560 per eye. At the same recommendation the target is approximately 2492 x 2492. SteamVR logged an aligned 2496 x 2496 in the second run. The tradeoff is less detail on distant edges and more potential for shimmer. Increase one setting at a time only after measuring stable VR frame times.

The December 26 VR Preview log recorded five GPU timeouts. The cause remains unconfirmed. The following timings are medians of six full scene GPU samples per row in a 1440 x 810 monoscopic editor capture. Background clock changes and scheduling affect these short runs. The headset scale has no effect on this test.

| View | Meshes | MSAA | GPU ms | Depth ms | Base ms |
| --- | --- | --- | ---: | ---: | ---: |
| Couch | Original | 4x | 6.92 | 1.54 | 3.54 |
| Couch | Shared | 4x | 5.44 | 0.89 | 2.65 |
| Couch | Shared | 2x | 6.12 | 0.75 | 2.68 |
| Couch | Tiled | 2x | 5.58 | 0.81 | 2.34 |
| Rail | Original | 4x | 7.31 | 1.18 | 4.05 |
| Rail | Shared | 2x | 4.06 | 0.67 | 2.16 |

The canopy dropped from 4,556,688 to 1,632,320 vertices and the water from 3,472,657 to 604,500. Both retain their triangle counts. Fixed-time comparison at 4x MSAA gave SSIM above 0.999 for the seat, reef and planting. Lighting uses surface derivatives. Leave MikkTSpace disabled on both shared assets.

The second VR run reached about ten frames. SteamVR logged nine compositor GPU wait failures, including one before the later audio timeouts. Unreal did not finish its 360-frame capture. The cause is still open.

The tiled shelf replaces the single shared ocean mesh with 64 static meshes. The engine can reject each one outside the view or behind geometry. The tiles use common grid edges and padded bounds for displacement. Wave geometry fades from 165 to 240 m. At 285 m the pixel shader returns only directional mist. Distances are fixed relative to the perch so the two eyes share one wave surface. The 1440 x 810 seat capture submitted about 482k ocean vertices across passes, down from 1.21M with the shared surface.

### Perch visibility bake

The original opaque villa walls, ridge, cliffs and tower provide depth for a CPU visibility pass. Four reference positions and 45 additional eye positions span the perch, with extra room for leaning and a motion margin on foliage. Each triangle is retained if its enlarged projected rectangle might be visible from any sample. The bake assumes the existing teleport limits and fixed architecture. Rebuild if the walkable area, sightlines, foliage displacement or cliff geometry change. This is sampled visibility, so check new positions in stereo.

The optimized meshes in /Game/Tideglass2/Visible keep the original materials, tags, UVs, transforms and moving foliage. The tower, three cliff meshes and three planting meshes total 2,437,143 triangles, down from 3,535,166. The near rooms and their glass still have real depth. To switch back in the stopped editor, run Tools/apply_cape_bake.py via runpy with init_globals=dict(picked=[]). Running it normally reinstalls the seven baked assets.

For full-resolution offscreen comparisons, pass size=(3560,3560), msaa=4 and eye_cm=-3.2 or 3.2 to profile_coast.py. Each run uses one 90 degree camera, offset horizontally by half an assumed 64 mm IPD. Compare Full rows with matching sample counts and check Tonemap dimensions in the GPU log. These measurements exclude the OpenXR compositor and do not predict stereo FPS.

Full target, December 26. Offscreen medians at 3560 x 3560 with 4x MSAA were 17.74 to 16.39 ms for the left eye position (eight samples each) and 17.52 to 17.18 ms on the right (ten each). Fixed-time comparisons at both side seats, the couch and the rail had SSIM above 0.99999. These are short independent samples with overlapping timing ranges. The single-view times exceed the 13.33 ms budget for 75 Hz.

### Repeat the tests

In a stopped editor with a clean map, run the following in the Unreal Python console. Use a unique alphanumeric tag each time. Keep Play stopped until Saved/Profiling/TG_Check01.txt reads complete.

~~~python
import unreal, runpy, pathlib
tools = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())) / "Tools"
runpy.run_path(str(tools / "profile_coast.py"), init_globals=dict(tag="Check01", view="seat"))
~~~

Use view="rail" for the second camera. The temporary capture omits one group at a time. Costs include changes in visibility. All and AllEnd contain the whole scene. Run `python Tools/read_coast_profile.py Check01` from the project directory before the editor log rotates, or pass the archived log as a second argument. The report also saves the individual samples in Saved/Profiling.

To arm one VR capture in a fresh editor session, run the same imports and tools assignment above, then `runpy.run_path(str(tools / "profile_next_vr.py"))` instead of the scene sweep. This arms only the next VR Preview in this session. Cancel before starting with `import builtins; builtins._tg_disarm()`. The ticker waits for the Tideglass2 play world with a live HMD, then temporarily hides five groups in that world. It adds water, coast with spray, homes, gardens and canopy as each stage stabilizes. Each stage requires at least 60 ticks with a recent median under 28 ms and no interval of 80 ms or longer in the last 24. This is a diagnostic threshold, well above the 13.3 ms frame budget at 75 Hz. An unstable stage or severe stall requests End Play. This cannot interrupt a blocked game thread or guard frames submitted before the first callback.

The script writes each returned tick to Saved/Profiling/VRStartup_*.csv and requests 360 frames from Unreal's CSV profiler. `python Tools/read_vr_profile.py` reports the latest of each file independently. Match timestamps, as a failed preview may leave only an empty engine file. Tick intervals include waits. Use the engine CSV for GPU pass metrics. The saved scene, desktop Play and packaged game keep all layers.

## Keep the sightline

The couch occupies the reference camera position. Preserve the V3 perch, the warm homes on the left and the open sea on the right. The primary review camera sits at local (-183, 11, 135) cm with yaw 18Â° and pitch -5Â°. The map origin for this assembly is (20000, 0, -15000) cm. Tools/seat_view.py frames this in the editor. Runtime seating and clearance come from the TerraceMotion plugin and the perch layout.

## Canopy and tower view

Compare the same upward glance from the couch [before](Review/VillasCapeRoof/Before.png) and [after](Review/VillasCapeRoof/CouchUp.png). The [reclining view](Review/VillasCapeReach/Recline.png) shows more of the upper floors. The center of the canopy draws back 56 cm, tapering to the original corners over the hanging plants. The seat and tower stay fixed.

Tools/soffit.py builds the curved timber and six [recessed lights](Review/VillasCapeRoof/Ceiling.png) with metal trim and inset opal lenses. Tools/apply_roof.py reads Art/recesses.json to place 2800 K spotlights. They cast no dynamic shadows. Check the [room](Review/VillasCapeRoof/Room.png) for light spill and the [trim](Review/VillasCapeRoof/Lamp.png) for seams.

## Upper ridgeline and sky

[Matched comparison](Review/CapeFinal/Tideglass2-Cape-Comparison.png) | [From the rail](Review/CapeFinal/Align.png) | [Support floors](Review/CapeFinal/Tower.png) | [Couch](Review/CapeFinal/Seat.png)

Tools/upland.py exports a separate Blender mesh for the three high spurs. Tools/apply_upland.py installs it and compresses the old inland needle above the saddle with Tools/CrestOffset.usf. The supports, sea contours and rock contact meshes are unchanged. Rebuild the spurs before refreshing the shore imports. Tools/Basalt.usf adds the bedding, sheltered joints and moss at altitude.

Keep the integer corner coordinates in Tools/HighSky.usf. Check a sky-only capture at pitch 19, yaw 18 and horizontal FOV 23 after changing the cloud noise. Compare at 28.4 and 63 seconds with contrast raised to reveal any grid discontinuities. Tools/Villas.usf shades the occupied drums separately from the service floors, with atmospheric contrast for the complex in Tools/TowerAir.usf.

## Cliff residences

Art/Villas.blend has four two-storey homes, two annexes and the headland tower. Tools/villas.py generates the editable Blender scene, four batched FBXs and Art/villa_layout.json. The layout also positions the room light reaching nearby plants and wet rock. Back up hand edits to the Blender scene before regenerating it. The Unreal shaders in Tools/Villas.usf use the first UV channel for finish and brightness. The glazing is a separate mesh with real rooms behind it. Tools/retain_perch.py separates the vase and ferns from the former mixed batches.

The original actor names remain for continuity. Habitat now uses SM_Residences, Glazing uses SM_LanternGlass and Cliff galleries uses SM_Skyport. The Eaves actor holds the new ledge planting. Winter gardens and Western ferns now hold only their perch objects. Tools/apply_villas.py updates those assignments and meshes in a clean, stopped editor session.

### Moving gardens and warm windows

[Surf and garden motion](Review/RollAndWind/Tideglass2-RollAndWind.mp4) | [Living room](Review/RollAndWind/Home000.png) | [Couch](Review/RollAndWind/Seat000.png)

Tools/villas.py with --gardens exports the villa and planted ledge batches. Keep Finish in UV0, Bend in UV1 and Leaf in UV2. Bend carries amplitude in centimetres and phase in turns. A phase above 2 identifies the slower tree branch response. Trunks and leaves inherit their shared attachment weights. Preserve full UV precision and build MikkTSpace tangents from Finish. Run Tools/apply_botany.py after Tools/apply_villas.py to restore the wind inputs to M_Villas.

Tools/coastal_garden.py projects the front and return windows of the upper rooms and the individual lower bays onto the plants, damp cladding and rocks. It uses the villa layout and per-eye view direction. The wet highlight is an approximation. It does not test every intervening branch for occlusion. Tools/rain_garden.py uses the breeze envelope and delayed responses for wood, fronds and trailing vines. Rain taps, leaf loading and recoil share the perch weather controls.

## Perch finishes and lighting

Room lighting controls four lamps and six downlights. See [player controls](#player-controls) for the range, saved settings and independent fire switch.

Run Tools/apply_patina.py last after changing the canopy, furniture or cloth. The shared albedo and roughness masks follow UVs on fabrics and metres on fixed surfaces. PerchDimmer meshes reserve custom primitive data slot 12 for the offset from unity. Keep the PerchDownlight tag on the six spots.

## Perch planting and daybed

See [leaves](Review/VillasRainB/Leaves.png), [trailing stems](Review/VillasRainB/Vine.png), [throw](Review/VillasRainB/Throw.png) and [cushion contact](Review/VillasRainB/Hem.png). Tools/perch.py with --botany uses the existing seat geometry as a collision surface. Tools/blanket.py samples the cushion before adding folds, binding and fringe. Keep the generated seat dimensions fixed.

Tools/trailing.py and Tools/planters.py build SM_Tendrils. Retain all three UV channels for leaf shape and bead markers, occlusion, and stem bend and phase. Tools/rain_garden.py applies travelling gusts, leaf recoil, tip drips and a wet film. Droplets use selected tips and timed arcs. They do not simulate collisions with individual rain particles. The rain switch drives wetting and drying. The rain volume slider controls sound. TerraceMotion reserves primitive data slots 8 through 11 on SaltFoliage actors for dryness, initial dryness, transition time and still air.

## Coast

The garden study sits above and left of the first home, about 31.5 m from the couch in plan. Use MarkedView in Tools/look.py to compare against the four-colour placement notes. This review angle is independent of the starting view. The [reference at 8 minutes 12 seconds](https://www.youtube.com/watch?v=QfgOFJ8PJ1s&t=492s) shows the staggered homes and the bank behind the breakers. The second lookout is directly above the upper terrace. Cove and Last light step down toward the ocean. Their lower bedroom floors extend beyond the glass rooms.

The tower now stands at (201, 58.5, 56) m in deck coordinates, 17 m farther along the coast, 6.5 m inland and 27 m above its VillasRainB location. Four full-height transfer floors step down to a [flared buttress](Review/VillasCapeRoofFire/Neck.png) embedded in the butte. The profile widens gradually below the neck and rejoins the unchanged tidal shelf. The starting camera remains fixed. The [tower base](Review/VillasCapeRoofFire/Base.png) steps inward below the inhabited floors, with recessed gallery windows between projecting bands. Tools/squall.py uses broader mist variation and an optical depth multiplier of 0.89.

Compare [before](Review/VillasCapeBefore/Bluff.png) and [after](Review/VillasCapeB/Bluff.png) from the editor viewpoint used for the tower sketch. The Bluff camera in Tools/look.py is independent of the original MarkedView and the main Seat. Use a VillasCape tag to include it. To rebuild only the tower FBX and editable Blender scene, append -- --cape to the villas.py command. Run Tools/check_cape.py in background Blender after exporting the slope to verify shaft contact and compare the silhouette with the drawing.

Tools/slope.py generates SM_Banks, SM_Talus and SM_Thrift from the Blender terrain tools. It runs through the --slope command below, after the villa layout has been generated. The grassy bank rolls out below the residences to a broken rock shelf. The distant cliff uses the same headland material. Keep the sky and sun exposure values in the second UV channel. Without that channel the cliff can turn white. Rebuild the water contours after regenerating the banks.

[Hollow breakers in motion](Review/Hollow/Tideglass2-Hollow.mp4) | [Earlier and current lip at 76.32 s](Review/Hollow/Tideglass2-Curl.png)

The leading face uses the same travel clock as the rock impacts. Tools/rollers.py raises the lip progressively over a recessed trough. In Tools/tides.py the hollow shades the trough ahead of the lip and fades as it lands. Fine streaks run up the inner face while the cap spills forward. Check both from the rail and at water level. A shadow confined under the overhang disappears when seen from above.

[Rolling shore study](Review/FestShore/Tideglass2-FestShore.mp4) | [Couch](Review/FestShore/Seat000.png) | [Timber and glaze](Review/FestShore/Tea000.png) | [Fabric](Review/FestShore/Bed000.png)

Tools/rollers.py builds six cross-sections for the shelf, inspired by the [Unreal Fest Bali vertex displacement presentation](https://www.youtube.com/watch?v=hc9uqdIpYCs&t=1320s). Edit the pairs of horizontal advance and lift in metres, then use Tools/apply_tides.py. Travelling phase selects a point on the spline. Distance to the contour at the crest blends between sections. Tighter intervals make the lip fold quickly without changing the wave period. Keep both shader stages on the same profile and phase.

[Previous surf study](Review/SurgeFinal/Tideglass2-Surf.mp4) | [Impact](Review/SurgeFinal/Break000.png) | [Runoff](Review/SurgeFinal/Break001.png) | [From the rail](Review/SurgeFinal/Surf000.png) | [Couch](Review/SurgeFinal/Seat000.png)

The earlier 15-second review uses three offscreen Unreal captures at 24 fps. The first follows the crest near water level. The second shows the seaward face of the new stack through a full wave. The last looks down the coast from the rail.

The current surf runs at 67% of the initial speed, a period of about 7.24 seconds. The crest is displaced horizontally over a hollow and foam travels down the lip. The wave clock drives impacts, with spray and falling water evaluated in real seconds. Tools/crash_audio.py generates the matching A_Breakers loop at 48 kHz with the original noise bands. Only the Breakers actor uses this loop. The ambient Reef loop is unchanged.

Tools/tidal_mesh.py samples the rock contours at -11.38 and -10.28 m. SM_TidalShelf stores both distances per vertex with closer spacing across the reef. Run compact_coast.py after regenerating this source. It reads the original canopy from ../Tideglass/Tools/SourcesV3 and produces SM_CanopyShared and SM_ShelfShared. The shelf uses planar UV0 for tangents and UV1 for the two shoreline distances. Keep both SoundHQ shader inputs on UV1 for this mesh. The shared meshes preserve all triangles and the wind, rain, wave and impact phases. Tools/tides.py steepens and pitches the lip over the shallows, then releases the foam into the backwash. This is a real-time approximation for fixed terrain. Keep MI_CoastalSwell at the authored 36.7 m spacing and speed 1 for contact and audio timing.

Tools/breakers.py traces the exposed sides of SM_Banks and SM_Talus. It combines the 17 original sites with 63 new ones in one spray mesh. UV0 encodes the site, effect and local sheet coordinates. UV1 stores the contact in metres and UV2 stores the outgoing direction scaled by ledge height. Tools/SurfContact.usf uses those channels to time the impact and delay drainage down each face. Keep full-precision UVs and the SaltSpray actor tag. When the rocks move, rebuild both meshes and review the original sites by hand.

The legacy TideglassV3 packages are local copies inside this project. Tools/Original holds the original material expressions. Tools/squall.py and Tools/weathering.py adapt them for rock, plant and glass shading, suite light spill, cloud motion, mist, foam, spray and runoff. The surf uses the authored swell timing and rock contact data. Moving a rock or changing the swell requires checking those contacts again. Inspect Review/VillasCapeB/Wave1.png through Wave3.png and the two Runoff views for impact and drainage.

Tools/littoral.py builds three noncolliding meshes for rock faces, planting and architectural trim. Blender samples the actual terrain and leaves the perch alone. The CC0 inputs are Poly Haven Rock Moss Set 01 by Kless Gyzen and Mossy Rock by Rob Tuytel. Tools/stage_scans.py validates the two versioned cache archives. The shared cache is only needed to regenerate source assets.

## Outer coast

[Shoreline](Review/VillasCapeReach/Shoreline.png) | [Distant homes](Review/VillasCapeReach/Village.png) | [Slope](Review/VillasCapeReach/Ridge.png) | [Surf](Review/VillasCapeReach/Surf.png)

The portrait is a detail view from the railing. Seat and Recline retain the couch viewpoints. Cove and Last light are 78% and 70% of their earlier dimensions, anchored at the original sites. Their finish IDs and luminance are carried on small UV islands. Keep the FBX triangulation and tangent export separate from the editable Blender scene.

Tools/slope.py loads Tools/reach.py to attach scanned outcrops and build the reefs. The loft and scans share cliff shading and a wash line in Tools/weathering.py. Tools/tides.py leaves gaps in the foam over the deeper channels. After rebuilding the tidal shelf and spray mesh, run Tools/check_reach.py to check the two houses against the bank, stack heights, water distance channels and spray outlets.

## Fire bowl

Compare the [flame](Review/VillasCapeRoofFire/Hearth.png), [coal bed](Review/VillasCapeRoofFire/Coal.png) and [light on the deck](Review/VillasCapeRoofFire/Spill.png). Tools/kindling.py builds the split billets and clinker. Keep channel zero for end grain, char and individual coal heat. Tools/apply_fire.py updates the materials and the existing GasFlame point light. The visible fire and the light share the menu switch. The storm installation adds timed cooling to the ember bed and charred logs. Reapply it after running apply_fire.py.

Flame.usf clips its volume to the first opaque surface using scene depth. Its three flicker frequencies match TerraceLounge.cpp. The source has a 3.28 m reach and casts no dynamic shadows. Check both eyes near the logs and test the fire switch before packaging.

## Building TerraceMotion

If SwarmInterface cannot locate NetFxSDK, run .\Tools\BuildEditor.ps1 with Tideglass2 closed. The script checks UE_SDKS_ROOT and falls back to the local AutoSDK cache via the Rain City shortcut. Use -SdkRoot to specify a different AutoSDK directory containing HostWin64. This dependency applies to compiling code on this machine. The project keeps all runtime assets local.

To launch Unreal with the same environment for Live Coding, run .\Tools\BuildEditor.ps1 -OpenEditor from this folder. This option opens the project without rebuilding it. Windows settings remain unchanged.

## Repeat the review

Close this project before running the commands from the Tideglass2 directory. Use a fresh alphanumeric tag for each capture. ReviewCoast.ps1 runs the movement test, renders the views, compares the saved expressions and checks locations and rotations against the 55 baseline actors.

~~~powershell
.\Tools\ReviewCoast.ps1 -Tag VillasRainCheck01
~~~

Add -Apply after a shader edit. To rebuild geometry, stage the scans and use Blender 5.3 in background mode before refreshing the Unreal imports. Supply -Engine if the local Unreal Engine folder differs.

~~~powershell
python Tools/stage_scans.py
blender --background --factory-startup --python-exit-code 1 --python Tools/littoral.py
blender --background --factory-startup --python-exit-code 1 --python Tools/upland.py
blender --background --factory-startup --python-exit-code 1 --python Tools/retain_perch.py
blender --background --factory-startup --python-exit-code 1 --python Tools/villas.py
blender --background --factory-startup --python-exit-code 1 --python Tools/littoral.py -- --slope
blender --background --factory-startup --python-exit-code 1 --python Tools/check_cape.py
blender --background --factory-startup --python-exit-code 1 --python Tools/tidal_mesh.py
blender --background --factory-startup --python-exit-code 1 --python Tools/compact_coast.py
blender --background --factory-startup --python-exit-code 1 --python Tools/tile_shelf.py
blender --background --factory-startup --python-exit-code 1 --python Tools/breakers.py
blender --background --factory-startup --python-exit-code 1 --python Tools/check_reach.py
blender --background --factory-startup --python-exit-code 1 --python Tools/perch.py -- --botany
Copy-Item Saved/BotanyBuild/SM_PerchFern.fbx Art/SM_Tendrils.fbx
Copy-Item Saved/BotanyBuild/SM_PerchThrow.fbx Art/SM_Wool.fbx
blender --background --factory-startup --python-exit-code 1 --python Tools/perch.py -- --roof
foreach ($mat in @('Stone','Timber','Metal','Glow')) {
    Copy-Item -LiteralPath "Saved/RoofBuild/SM_Perch$mat.fbx" -Destination "Art/SM_Cove$mat.fbx"
}
Copy-Item Saved/RoofBuild/recesses.json Art/recesses.json
blender --background --factory-startup --python-exit-code 1 --python Tools/perch.py -- --hearth
foreach ($mat in @('Charcoal','Ember')) {
    Copy-Item -LiteralPath "Saved/FireBuild/SM_Perch$mat.fbx" -Destination "Art/SM_Fire$mat.fbx"
}
.\Tools\build_cape_mask.cmd
blender --background --factory-startup --python-exit-code 1 --python Tools/bake_cape.py
.\Tools\ReviewCoast.ps1 -Tag VillasCapeRoofFireCheck02 -Apply -RefreshShore
~~~

Tools/seed.py was a one-time migration. The existing level, imported content and local plugin are sufficient to play.

## Desktop review

VillasCapeRoofFire contains offscreen Unreal captures from the editor world. The tower and fire updates preserve all 67 actor transforms. VillasCapeRoof contains the earlier canopy captures. All 61 existing actors retained their positions and rotations. The six new lights bring the scene to 67 actors. The figures below predate these lighting changes.

### Earlier VillasCapeB measurements

VillasCapeB preserved all 55 original actor locations and rotations, retained the six exterior actors and passed the TerraceMotion checks. Ten distinct WaveEdge images span 7.84 seconds of world time. From the couch, the railing crosses part of the lower bedroom windows. Rail.png and Bank.png show the relationship between the projecting rooms and the surf.

In one 1920x1080 offscreen desktop run, the last 500 of 700 frames measured 4.40 ms median and 6.18 ms p95. GPU time was 4.11 ms median and 5.65 ms p95. Startup shader and pipeline hitches are excluded. Confirm stereo clarity, frame delivery, foam motion and controller movement with the headset before release.
