# Amayadori

[![The tea table and lanterns overlooking a rainy cedar forest at dusk](../docs/images/Amayadori.png)](../docs/images/Amayadori.png)

Inspired by [Cozy Bedroom Ambience for Night time Relaxation by Aura Flow Ambience](https://www.youtube.com/watch?v=PxA1NnGunMY). The daybed faces the forest, with a second seat built into the window and a tea service between them.

Open `Amayadori.uproject` with UE 5.9. Both map defaults point to `/Game/Amayadori/Maps/L_Amayadori`. See the [reference and design](Planning/Design.md), [layout in centimetres](Planning/layout.json), [sources](Planning/Assets.md) and [forest plan](Planning/Vegetation.md).

## Windows build

With SteamVR running, use **Amayadori VR.lnk** in the local `Amayadori VR` release folder. It starts `Windows/Amayadori.exe` with `-vr -dx12`. Launch the executable directly for desktop play. The editor and Shipping build keep separate local preferences. The package is separate from the source checkout.

Copper1231 is the current Win64 Shipping build. Its 30 files matched D:/workspace/Amayadori-Copper1231/archive.csv by SHA-256. All 243 project entries were retained. The three tea materials, two reflection cubes and two shader archives changed from Sweep1231. The cook reported zero errors and three cache deprecation warnings. The installed build ran for 20 seconds in an offscreen DX12 startup check with the headset and audio disabled. The previous build is in Amayadori VR/Windows-20261231-before-copper.

## Movable pillows

With the settings panel closed, reach to a pillow and hold that hand’s Vive trigger. Release it to drop the pillow. Either hand can hold one. A seat change, snap turn, teleport, menu or loss of tracking releases the affected grip. Press **P** on the keyboard to return all four pillows to their starting places without changing settings. A new session also restores the pillows. Reset defaults restores both pillows and room settings.

## Room settings

Press **M** or either controller's menu button during Play. Point and squeeze to select a row or drag a slider. On desktop, click and drag, or use Tab / up / down to focus a row and left / right or Enter to change it. Use M or the upper-right close button to resume. Exit requires a second selection within five seconds.

**Rain** pauses the storm. Drag **Rain intensity** continuously or use five percentage point steps on the keyboard. Zero stops new rain. A positive adjustment resumes it. Press **R** with the menu closed to restore the last wet level. Watch the gaps between cedar crowns from the window seat. Heavy drops keep falling from wet branches for a few seconds after the faster streaks stop.

**Master volume** scales the mix. **Roof rain** controls overhead impacts. **Exterior rain** controls nearby forest rain and the distant bed. **Eaves & runoff** controls the left and right drips and low splashes. Muting these layers leaves the weather visible. **Room lighting** ranges from 0% to 150%. **Lights out** or **N** temporarily switches off the lamps. Use Lights on or N to restore the previous level. Moving the lighting slider also restores the lamps.

**Time of day** under Lighting sets the forest from 00:00 to 23:55. Drag in five-minute steps or use the left and right arrows for 15-minute steps. The scene holds the selected time until you change it. The default is dusk at 18:45. From the window seat, use **N** to compare the warm reflections on nearby wet leaves and glass while the distant trees stay cool.

Each launch starts on the daybed. Rain, mix, lighting, time of day, lights-out state, movement, speed and snap turn save locally to each build's own `Saved/AmayadoriSettings.ini`. Older preferences load automatically. **Reset pillows** leaves settings alone. **Reset defaults** restores full rain, original mix and lamps, 18:45, the daybed, both movement modes, normal speed and 30 degree turns.

For glide, click and hold the left pad or stick and steer. Click right in the center to cycle seats, down for home, or to either side to turn. Hold a forward right click and release on a valid floor marker to teleport. The first glide from a seat steps into the adjacent aisle. Movement is suspended in the menu.

| Key | Desktop action |
| --- | --- |
| M | Open or close settings |
| P | Restore the four pillows |
| C / Home / F | Next seat / daybed / recenter |
| WASD / mouse or arrows | Glide / look |
| Q / E | Snap turn |
| 1 | Daybed center |
| 2 | Window couch |
| 3 | Pillow |
| 4 | Tea bench |
| R | Pause rain or resume the previous intensity. |
| N | Toggle lights out and restore the chosen level |
| 5 | Toggle roof sound between full and quarter volume |
| 6 | Toggle ground and distant forest between full and quarter volume |
| 7 | Toggle eaves and splashes between full and quarter volume |

## Current handoff

### Small-leaf shrubs, December 31

From the window couch, look right at the pale evergreen. Its five stems and 40 shoots moved 18 cm to the right as a group. Planning/layout.json sets evergreen_offset_y_cm relative to the baked mesh and original tip positions. Tools/throughfall.py applies it once during a rebuild. Tools/verify_map.py checks the stem position and, with Saved/Throughfall/paths.json present, checks all 40 attachments.

Small shrubs now sample the wind at the start of each passing shower. Its lateral component sets the direction and speed across each 2.4 m patch. Height, depth, uneven delays and missed drops break up the timing. Each shoot keeps the 64 ms initial dip, 26% rebound and 18% echo, settling within 480 ms. Tools/refresh_shrubs.py refreshes just the material on an existing map. The full rebuild also reads Tools/leaf_response.py.

Use `Tools/Review.ps1 -GardenRain 100 -ShrubReview` for a five-second offscreen take at 30 fps. Compare Saved/BranchReview/SprigsSoft and SprigsSweep. In the 1600 x 900 capture, downward motion peaked in the left, center and right crown around frames 29, 33 and 37, then 64, 67 and 69. For map checks use the full DX12 editor with -ExecutePythonScript and -RenderOffscreen. The Python commandlet lacks StaticMeshEditorSubsystem and the full editor failed to start with -nullrhi. The DX12 audit passed with 615 actors and all four foliage materials matching their source.

Sweep1231 preceded the tea update. Only L_Amayadori, M_Shrub and the two shader archives differed from Soft1231 among 243 cooked project entries. All 30 installed files matched D:/workspace/Amayadori-Sweep1231/archive.sha256. Soft1231 is preserved in Amayadori VR/Windows-20261231-before-sweep. Spring1231 is preserved in Amayadori VR/Windows-20261231-before-soft-rebound. Branch1231 is preserved in Amayadori VR/Windows-20261231-before-rebound and ForestHours in Amayadori VR/Windows-20261231-before-branches. The installed build ran for 20 seconds with rendering and the HMD disabled. The motion capture used the DX12 editor at a fixed simulated 30 fps. High GPU load during recording prevents any inference about real-time performance. Headset review remains open.

### Forest lighting, canopy rain and room controls

The saved map has 615 named actors, 63 mesh names, 55 materials and eight cameras. The 482 original plant placements remain. Forty additional Shrub 04 sprigs share five branching stems outside the right side of the window. See [storm timing, asset generation and checks](Planning/Storm.md). Rain City 2 and Tideglass2 informed the air field, Verdant the material response. All runtime assets remain local.

After rebuilding native code with the editor closed, run `Tools/Review.ps1` and then `Tools/Review.ps1 -Motion` for the isolated desktop tests. Use `Tools/Review.ps1 -Hours` for 16 lighting comparisons. See `Saved/Weather11` for the frames, logs and test INI. Use `Tools/Package.ps1 -Phase build` followed by `-Phase stage` on this machine with a fresh matching `-ReleaseName` for both phases.

#### Desktop verification, December 31

UE 5.9 CL 61469031, forward DX12, 4× MSAA, RTX 3090. Offscreen editor game runs used the actual L_Amayadori at 1600 × 900. The saved map SHA-256 is `8DC65E11536DFC2C303573F9710CFA86E1DBF5CB7AB155DE566552DBA18EDC0E`.

From the window, watch the light green tip above the central fern. A bead grows as the blade cups, then falls as the tip lifts. Above 70% rain, irregular strikes press the outside of the leaf more often and harder. The earlier and updated 100% captures are under `Saved/RainBeats/shed` and `Saved/RainBeats/Downpour/Garden`. The corresponding 30% captures are in `softRain` and `gentle`. At 1440 × 810 and 30 fps over five seconds, one central leaf patch travelled about 54 px vertically in the previous downpour and 124 px in this pass, summing the absolute frame changes. The stem base stayed fixed within the 2 px tracking resolution. At 30% the same patch followed the previous motion. Use `Tools/Review.ps1 -GardenRain 100` to repeat the view.

| Daybed startup | GPU samples | Median | 95th percentile |
| --- | ---: | ---: | ---: |
| 18:45, full rain, 70% room lighting | 240 | 6.491 ms | 7.974 ms |
| 06:10, dry, lights out | 240 | 6.037 ms | 7.493 ms |

The lighting differs, so these timings do not isolate rain cost. The wet and dry runs passed 56 assertions covering the daylight curve, lamp independence, restoring 06:10 after restart, leaf accumulation, continuous slider changes, pausing the leaf clock, bindings, old settings, 63.7% intensity round trip, solos, muted mix, lamp restoration, restart at zero, channel retention at 25/0/75, restore at 60% and defaults. The original editor INI was unchanged. Visual checks included the daybed, window and garden. The earlier 225-frame recording with a stop at frame 120 predates the leaf response. The offline layout test covered eight views and twelve walking segments.

Pending hardware checks include both controllers, focus loss during a drag, the window glass in each eye, headset audio and device reconnection, sustained comfort and full SteamVR resolution with 4× MSAA. The desktop checks exercised the component gains and playback states. They do not demonstrate what a listener hears in the headset.

#### Windows release, December 31

Win64 Shipping was built and staged with `Tools/Package.ps1` using release name ForestHours. The cook completed with zero errors and three file-cache deprecation warnings. UnrealPak listed 2,272 IoStore entries. Both SM5 and SM6 archives were retained. The manifest check covered the startup map, Throughfall rain, all eleven weighted LeafWater meshes, weather and tea materials, six local audio assets, menu, controller and input assets. All 30 installed files matched the staged archive by SHA-256.

Both the local and personal desktop shortcuts and the dashboard resolve to `D:/Projects/VR Environments/Amayadori VR/Windows/Amayadori.exe` with `-vr -dx12`. The previous downpour build is in `Amayadori VR/Windows-20261231-before-hours` (1,097,775,984 bytes). The pre-lighting backup is in `Saved/ForestHours/backup`. The leaf shedding build is in `Amayadori VR/Windows-20261231-before-downpour` (1,097,737,060 bytes). The previous impact build is in `Amayadori VR/Windows-20261231-before-shedding` (1,097,237,353 bytes). The previous canopy build is preserved in `Amayadori VR/Windows-20261231-before-hits` (1,095,865,799 bytes). The December 24 rollback is `Amayadori VR/Windows-20261224-before-forest` (1,089,253,253 bytes). The pre-downpour backup is in `Saved/RainBeats/Downpour/backup`. The leaf water source backup is in `Saved/RainBeats/Loading/backup`. The earlier foliage pass backup is in `Saved/RainBeats/backup` and the earlier backup is in `Saved/Weather11/backup`. Archive, logs, container lists and hashes are under `D:/workspace/Amayadori-ForestHours`.

The archive and installed inner Shipping executable each stayed active through a 20 s offscreen DX12 smoke test with isolated user data, sound and HMD disabled. The harness stopped its own test processes. This does not verify rendered frames, interactive settings, normal exit or stereo startup in Shipping. No synced desktop files were modified.

### Earlier layout and inspection notes

- The usable daybed is 76 by 24 inches, 19.5 inches above the floor. The low back and pillows are separate from the seating area. Home faces the opening from the cushion center. The eight camera actors have the prefix `Amayadori | View`. The room overview is at (-406, 162, 179) cm with pitch -16 and yaw -31 degrees.
- The revision 10 editor map had 574 actors, including 482 fern and shrub placements and eight cameras. It uses 62 meshes and 55 materials. The project retains the original layout assets for rebuilding. All runtime packages stay in Amayadori.
- The window faces an irregular stand of trunks with root flares, paired stems and thinner saplings. A rising bank carries 157 groups of understory plants out to 21 m and 17,930 folded fallen leaves. Revision 10 used 3,400 exterior streaks. The original 227 foreground plants remain in place.
- The folded quilt hangs over the backrest, leaving the seat clear. Blender checks both layers for overlap with each other and the upholstery. The flax, wool and timber materials use color, normal and roughness maps. Keep fabric colors in sRGB BC7. The automatic importer previously misclassified the flax color as a normal map.
- The windowsill extends 78 cm into the room. The 253 by 61 cm cushion has a 49.53 cm seat height. The 124 by 58 cm coffee table is 44.45 cm high. Its right edge matches the daybed cushion at Y 36.52 cm. Both aisles are 52.5 cm wide before allowing for the 24 cm player radius. Eight views and twelve walking segments pass the offline checks.
- Compare `Review/Views-5p76vcla` with `Review/Views-6jn1vpot` and see the local `Review/Amayadori-Window-Seat.html` gallery. Preserve the editor camera and restore background throttling after capturing.
- The [storm and lighting pass](Planning/Storm.md) adds glazed openings, runoff and impacts, six rain loops and shadowed window, tea and reading lights. The local Play recording is in `Review/Amayadori-Rain.mp4`. Compare `Review/Views-uthrhph3` and `Review/Views-6s8ir4cw` for the room and table.
- The AmayaRoom runtime plugin owns the camera, controls and floor boundaries. Legacy camera and rain Blueprints stay in the level for rollback with their input disabled during native Play. The saved room preview is in `Review/Views-vd2fj5_g`. Check the masked foliage, rain, weave and shadows in stereo and profile the bank and shrub LODs in motion before treating this as a VR build.

### Earlier desktop Play checks

Changing all ten settings and ending Play restored the selected window seat, 85% lanterns, dry glass, movement, speed, turn and individual mixer gains on the next Play. Both simulated Vive menu buttons toggled the panel. Reset, the desktop daybed exit, recenter and confirmed Exit were checked. The editor was returned to the room overview with defaults restored. Check real trigger pointing, tracked height, both eyes and frame delivery in VR Preview.

### Adjustable rain, revision 10

AmayaRoom handles the slider in `AmayaPanel.cpp` and applies the result in `AmayaControls.cpp`. Rebuild the native module and regenerate all three rain materials with `Tools/storm_materials.py` together. See [rain timing and verification](Planning/Storm.md). The gallery capture is `Review/Views-x42rbkyb/light.png`, taken at (-360, -77, 127) cm with pitch -9 and yaw 16.

The isolated native test stepped down from 100% in 5% increments, checked the three material parameters, saved and restored 40%, stopped and reloaded dry, and recovered the prior intensity. It retained the old 70% lantern preference. In desktop Play, the same paused window view showed progressively fewer drops at 100%, 25% and dry. Check both triggers, the independent audio mix and stereo rain on hardware.

### Tea service, December 31, 2026

The [tea service](../VRWorkflow/rain-fire-tea.md#celadon-and-sencha) pairs speckled teal celadon on both cups, the pot and hollow spout with a warm copper lid and knob. A mask separates the lid from the other metal in the room. If the tray moves, update the lid center, cup coordinates, capture origin, reflection projection and review camera together. The tea, glaze and copper share one 512 px per face HDR capture. Lamp highlights follow the dimmer. The capture stays static as the weather changes.

With L_Amayadori loaded and Play stopped, run `Tools/tea_reflection.py` in the lit editor with synchronous shader compilation. It captures T_TeaRoom, updates M_ReadTea, M_ReadPot and M_ReadMetal, refreshes T_Room for the glass and audits the map.

Review with `-game -AmayaReview -TeaReview -UseFixedTimeStep -FPS=30 -NoHMD` in the editor build. Check the eight frames in Saved/TeaPair for the seat, close, low, overhead, offset, lights-out and daytime views. The 1600 x 1000 desktop review covers both cups and the change in reflections. Confirm stereo highlights and speckle stability while leaning in the headset.

### Quilt and reduced mist, revision 8

Fog density is 0.235 with the same 246 cm start. The old Drape actor now uses SM_FoldedQuilt and M_WetFoldedQuilt. Throw is the separate tea bench cushion. Run `folded_quilt.py` to stage the doubled cloth before `patina.py`. Keep the twill UV scale at 1.71 by 1.67 for this mesh. A finer repeat caused rings at close range. Use Review/Views-t_q6wr1e for the baseline and Review/Views-ajactj17 for the saved result. The pre-edit backup is in Saved/BeforeQuilt.

SM_Ridge uses UV0 for tangent generation and UV1 for tree attributes. Keep both channels. Constant per-tree U in UV0 caused near-zero binormals on import. The generator checks all 32,760 triangles and loop tangents. On a fresh import, check both LogStaticMesh and FBXImport warnings and confirm the level references the two-channel mesh under Silhouettes/UV. Earlier messages remain in the editor log.

### Forest depth and indoor finishes, revision 7

The outer stand adds 2,565 cedars reaching about 83 m ahead and to each side. Each has a tapered trunk and three folded silhouettes in world space. The combined outer mesh includes extensions under the rotated stands, uses 32,760 triangles and casts no dynamic shadows. The three closer stands retain detailed shadowed crowns. Of 410 leaders in the source stand, 376 lean less than 1.5 degrees from vertical. Fog density is 0.47, down from 0.92. Keep the fog start at 246 cm.

Build the detailed stems with `wet_meshes.py --cedars` before running `cedar_crowns.py` and `ridge.py`. The three exported sections of each detailed stand must stay aligned. Run `storm_mesh.py` for the ten new broadleaf groups. It also stages the collection mesh in Saved/Tailor. The original rain events still land on the centre blades. Rebuild the backed ceiling and fillets with `reading.py --tailor`. Mesh imports reuse existing packages, so choose fresh versioned groups for future geometry changes.

In the idle editor, apply `patina.py` after `canopy.py`. The material generators call `patina_shader.py`. Polished table edges and paths, dust in sheltered areas, slight leather fading and worn textiles use existing scans. Movable pillows use fabric UVs. Preserve the tea ceramics. Refresh the room reflection after shader compilation. Run `verify_map.py` with LIVE=True before saving and after reloading. Expect 574 named actors, 62 mesh names and 55 material names.

Compare Review/Views-vm0peoeu with Review/Views-miqp7k_w for both back corners, material close-ups and parallel views. Final forest views are in Review/Views-zi707w7a. Saved/BeforePatina holds the local backup. Desktop PIE started on the daybed, and the simulated pillow test passed. In five alternating 360-frame desktop runs from home, the median of run medians was 6.00 ms GPU with outer trees and 5.82 ms without. The last visible run had 7.62 ms GPU and 9.97 ms total at the 95th percentile. Check stereo timing, branch edges, near plants and the ceiling seams in the headset.

### Daybed, Vive controllers and canopy, revision 6

The pawn ignores legacy Seat entries. The OpenXR startup pass samples position and yaw together, aligns again after six upright tracked frames and watches for a large tracking origin jump during the first three seconds. Ordinary physical leaning remains free. Recenter uses the current seat. Inspect the Amayadori seat alignment log entry if VR Preview opens in the wrong place. Rebuild AmayaRoom whenever changing the pawn. The visible wands use the engine OpenXR HTC Vive model on the grip components. The separate aim poses control the panel and arc.

In desktop PIE, `amaya.ReviewWands 2` checks three tracking offsets and shows simulated controllers. Set `amaya.ReviewWands 0` after inspection. Run `amaya.TestPillows 1` to exercise both springs. Both tests passed after reopening the map. The 360-frame stationary desktop PIE sample had median and 95th percentile frame times of 8.33 and 8.54 ms. GPU times were 4.61 and 6.00 ms. Verify actual startup, grip visibility, teleport aim and frame delivery in the headset.

The low backing board is part of the timber mesh. The pad and piping remain cloth. The front lip of the sill has a subtle roughness change. Cedar crowns use the same leader paths as the trunks, including both rotated side stands. Regenerate the leaders before the crowns. The background now closes overhead. Revision 6 had 573 actors, 61 mesh names and 54 material names. See Review/Views-2xql_si5 for the final views, Review/Views-2ejl1okj for the matching shadow-off checks and Saved/BeforeCanopy for local backups.

### Window seat and cedars, revision 5

The lower rail now covers the ends of the timber caps, with its top at 65.2 cm and their tops at 64 cm. The rear cushion tucks under the rail. Keep the existing side returns. The fixed seats and loose cushions use ambientCG Fabric026 and Fabric048 with separate color, DirectX normal and roughness textures. The fixed seams and tea bench have their own meshes. Never join a cushion to them. The reflection probe omits loose pillows.

The trunk unwrap follows each stem. UV1 carries a constant per-tree color seed and the changing height above its roots. The normal and roughness maps estimate relief from Poly Haven tree_bark_03 albedo. The higher sprays borrow photographed leaf detail from shrub_04. Regenerate the canopy with its matching branch mesh so the tips stay attached. The handheld props use the existing Vive trigger actions and separate grip poses. The pillow supports only collide with physics bodies. Rebuild AmayaRoom after C++ changes.

Revision 5 had 570 actors, 60 mesh names and 53 material names. Use Tools/verify_map.py with LIVE=True in the idle editor. In desktop PIE run `amaya.TestPillows 1` and check the log for four settled bodies and a passing reset. The test uses simulated hand poses. In VR check both grips, panel release, dropping onto either seat and the sill seam while leaning. New views are in Review/Views-fyed88f4, with parallel and repeated views in Review/Views-4xbbuhru. Local backups are under Saved/BeforeBench.

### Earlier VR detail pass, 24 December 2026

- SteamVR's xrclient_UnrealEditor log for 11:18:44 to 11:22:47 local recorded both projection views at 3560 by 3560. Unreal fell back to an 8-bit swapchain and skipped the visibility mask. The session reached Focused and exited normally. No per-frame timing sample was recorded.
- Keep the wall panels recessed 4 cm behind each jamb return. Previously the pale wall and dark post occupied the same plane at Y -230 and +165. Window distortion now tapers away at the perimeter. With rain hidden and all other materials held fixed, compare local Review/Views-v1d2iidr and Views-1b_me0n3, 1440 by 810, at X -35 and -35.15 cm, Y -196 or 131, Z 144, yaw -45 or 45. Align the planar wood strip before comparing. Mean absolute 8-bit channel differences changed from 13.6 to 0.86 on the left and 12.7 to 0.91 on the right. The measurements cover the returns only. Recheck in VR with a slow lean from the window seat.
- See the tea service section for the current capture order.
- UV1 on SM_Forest and SM_Sprays carries the tone per stem and relative height. Preserve both channels on import and update the east and west copies. The CPU litter bake uses existing Shrub 04 photo cutouts, Tree Bark 03 and Mossy Rock from the staged cache. It produces a wrapping 3.2 m tile with 3450 layered leaves, color, DirectX normals and packed occlusion, roughness and leaf mask. Retain the folded geometry above it.
- Previous matched views are in Review/Views-7korrywy. Saved/Detail/Play00000.png shows the actual saved lantern level. Saved/BeforeVRDetail keeps rollback sources, materials, probe and map. The original meshes remain available. For this targeted update run bake_litter.mjs, then pass `-- --detail` after each of the wet_meshes.py and reading.py Blender commands below. Run Tools/detail.py with Play stopped. Its importer skips existing assets, so reimport changed FBXs and maps explicitly. Refresh T_Room as described in Planning/Storm.md after shader compilation. Check Tools/verify_map.py before saving the map.

## Reproduce the study

Rebuild the editor module with the local engine's Build.bat targeting `UnrealEditor Win64 Development -Project="<absolute path to Amayadori.uproject>" -WaitMutex` with Unreal closed. After layout edits, regenerate RoomData.inl with `python Amayadori/Tools/room_plan.py` before compiling. Keep the local controller assets in Content/Retreat/Movement at their existing paths.

From the workspace root with Python 3.10 or newer and Blender 5.3, Node 22 and ffmpeg on PATH, run the following. The source cache is only needed for regeneration.

```powershell
python Amayadori/Tools/check_layout.py
python Amayadori/Tools/prepare.py --stage
node Amayadori/Tools/bake_litter.mjs
node Amayadori/Tools/bark_relief.mjs
& ./Amayadori/Tools/weaves.ps1
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Amayadori/Tools/room.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Amayadori/Tools/wet_meshes.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Amayadori/Tools/reading.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Amayadori/Tools/storm_mesh.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Amayadori/Tools/reading.py -- --tailor
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Amayadori/Tools/wet_meshes.py -- --cedars
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Amayadori/Tools/cedar_crowns.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Amayadori/Tools/ridge.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Amayadori/Tools/folded_quilt.py
```

The layout check samples the walking route, tests the window opening and checks the couch dimensions. It does not simulate a pawn. The Blender tools generate the disposable FBX and scene library under `Saved/Exchange` and the additional geometry and placement data under `Saved/WetForest` and `Saved/Reading`. Use Unreal for the final lighting review.

For a clean rebuild create an empty staging project under `Saved/Probe` with a copy of the descriptor named `StudyProbe.uproject` and matching Config, Plugins/AmayaRoom and Content/Retreat/Movement. Run UE 5.9 UnrealEditor-Cmd against that descriptor with `-run=pythonscript`, `-script="ABSOLUTE_PATH_TO_BUILD_MAP_PY"`, `-nullrhi -unattended -nop4 -NoSound -NoHMD`. Use [build_map.py](Tools/build_map.py) first and [verify_map.py](Tools/verify_map.py) in a fresh commandlet. The importer reuses existing meshes and textures, so start from empty staging content for a changed export. On a host where SDK discovery stalls, the staging process alone can use `UE_SKIP_UBT_SDK_SETUP=1` with an explicit writable local cache. Keep those settings out of the interactive project.

Open the staging map in the regular UE renderer with Play stopped. Run the following in the Unreal Python console, one command at a time. Wait for import and shader compilation to finish and inspect the log. The wet tools resolve their source directory from their own paths. The importer skips existing assets. For a changed FBX, reimport that asset explicitly or use fresh staging content.

```python
import runpy, unreal
from pathlib import Path
tools = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve().parents[1] / 'Tools'
_ = runpy.run_path(str(tools / 'wet_sources.py'))
runpy.run_path(str(tools / 'detail.py'),run_name='sources')['litter']()
runpy.run_path(str(tools / 'tailor.py'),run_name='sources')['textures']()
_ = runpy.run_path(str(tools / 'wet_materials.py'))
_ = runpy.run_path(str(tools / 'wet_place.py'))
_ = runpy.run_path(str(tools / 'reading_sources.py'))
_ = runpy.run_path(str(tools / 'reading_materials.py'))
_ = runpy.run_path(str(tools / 'reading_place.py'))
_ = runpy.run_path(str(tools / 'seat_views.py'))
_ = runpy.run_path(str(tools / 'storm_sources.py'))
_ = runpy.run_path(str(tools / 'storm_materials.py'))
_ = runpy.run_path(str(tools / 'storm_place.py'))
_ = runpy.run_path(str(tools / 'storm_controls.py'))
_ = runpy.run_path(str(tools / 'fit_room.py'))
_ = runpy.run_path(str(tools / 'storm_light.py'))
tailor = runpy.run_path(str(tools / 'tailor.py'),run_name='final')
tailor['room']()
tailor['grove']()
_ = runpy.run_path(str(tools / 'canopy.py'))
_ = runpy.run_path(str(tools / 'patina.py'))
# Wait for shader compilation and texture streaming before each capture.
_ = runpy.run_path(str(tools / 'tea_reflection.py'))
# Wait for M_ReadTea, M_ReadPot and M_ReadMetal to finish compiling.
glass = runpy.run_path(str(tools / 'window_glass.py'),run_name='final')
glass['bake']()
glass['install']()
```

Review and save the staging level. Run the same verification commandlet on the saved version. It recognizes the initial layout, forest, window seat and storm passes. Review staged changes before moving packages into the real map. Preserve any manual edits. For live edits, use the editor tools with Play stopped and capture through [capture_views.py](../VRWorkflow/capture_views.py).

## Packaging a Windows release

Use a clean staging folder with the project descriptor, Config, Content and the AmayaRoom plugin descriptor and Source. Keep the installed editor and local saves separate. For a regular UE 5.9 build, set `$engine` to the Engine directory, `$project` to the staged absolute .uproject path and `$archive` to a fresh release directory.

```powershell
& "$engine/Build/BatchFiles/RunUAT.bat" BuildCookRun "-project=$project" -nop4 -installed -unattended -platform=Win64 -clientconfig=Shipping -build -cook -map=/Game/Amayadori/Maps/L_Amayadori -stage -pak -iostore -package -archive "-archivedirectory=$archive"
```

When Unreal generates temporary targets under Intermediate/Source, the cook looks for `AmayadoriEditor.target`. If only `UnrealEditor.target` exists, build `AmayadoriEditor Win64 Development` against the same staged descriptor after the temporary targets exist. Resume with `-skipbuild -nocompileeditor -skipbuildeditor` in place of `-build` only if the Shipping binary is already current.

The December 24, 2026 Win64 Shipping cook completed with zero errors and zero warnings. The installed archive matched all 30 files. UnrealPak listed 2,269 entries in the project container, including the startup map, panel, inputs, six weather loops, controller, tea reflection and all three rain materials. The packaged executable ran for 100 seconds in a hidden DX12 desktop check with sound and headset disabled. The test process was stopped after the check. Normal menu exit and physical headset operation still need a packaged test.

The local release used a writable staging copy of the installed engine's packaging tools. UE 5.9 writes an empty StagedBuild_Amayadori.ini under Engine/Intermediate/Build/BuildCookRun before placing it beside the executable in Engine/Config. With a read-only engine directory, use a writable staging root for AutomationTool and its dependencies. Reuse the same cook, Zen data directory and project path with `-skipbuild -skipcook` when only staging failed. Keep the build marker and all five container files in the release.

Check the cook summary, shader log, input assets, M_AmayaPanel, rain materials, tea capture, six audio loops and L_Amayadori before installing. Keep the complete Windows directory together. Check the launcher's target, working directory and arguments after moving it. Preserve the previous release and packaged settings on updates.
