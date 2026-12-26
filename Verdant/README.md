# Verdant

An independent Unreal Engine 5.9 PC VR apartment in a tropical ravine. The daybed overlooks a pair of inhabited towers, planted galleries and a three-stage waterfall. Open Verdant.uproject and allow Unreal to compile VerdantRoom and the shaders. The editor and game both load /Game/Verdant/Maps/L_Verdant.

![The airship and waterfall beyond the apartment windows, seen from the daybed](../docs/images/Verdant.png)

## Windows Shipping release, December 25, 2026

The local release lives in the sibling **Verdant VR** directory. Open **Verdant VR.lnk** to launch **Windows/Verdant.exe** with `-vr -dx12` and **Windows** as the working directory. The shortcut uses **Verdant.ico** from the release folder. Keep the executable, Engine and Verdant directories together. Copy only the shortcut when placing it elsewhere.

The release targets DX12 Shader Model 6, forward shading, 4x MSAA and instanced stereo. The inherited SM5 targets caused seven foliage and architecture materials to fall back to the default shader during the initial cook. The final SM6 cook completed without shader failures. Three warnings concerned the deprecated local cache format. The map and all 158 packages reached by following its project dependencies were present in IoStore. The release includes the settings panel, movement inputs, Vive controller, OpenXR loader and both audio groups.

The packaged executable started in a hidden DX12 desktop test. The camera tour in VerdantRoom is guarded by WITH_EDITOR, so a Shipping launch cannot produce those screenshots or automatically exit at frame 319. Visual checks used the editor. Headset performance, stereo, audio and controller behavior still require a separate check of this executable.

## What made the final view feel inhabited

| From the daybed | At the glass | Check in motion |
| --- | --- | --- |
| Leave a gap between the planted balcony, mid-distance roofs and towers. | Follow short buttresses into the wall. Look for roots wrapped around them and hanging tips with visible taper. | Lean across the glass corner. The layers should separate without exposing an empty backdrop. |
| Break the waterfall into ribbons at the lip. Preserve a dark recess beside the white water. | Check buried rock seams, small fans growing from cracks and spray at the pool. | Watch a gust move whole branches first, with smaller motion continuing at the tips. |
| Let the eye find a few warm rooms and garden globes amid dark bays. | Check spill on nearby leaves and wet paving, especially above and below the emitting floor. | Shift sideways. Reflected highlights should slide while diffuse light stays near its source. |
| Read the ferry as three floors of occupied rooms. | Look for recessed glass, varied blinds, railings and shadow inside the drives. | Check the full crossing, vertical sway and disappearing approach. Avoid bright flickering trim. |

For matching views and methods see [lighting and wear](../VRWorkflow/art.md), [cliff planting](../VRWorkflow/nature.md), [weather](../VRWorkflow/weather.md) and [depth](../VRWorkflow/distance.md).

## The room and the view

The reference is Screenshot 2026-12-23 190339.webp and [VantaBliss's rainy solarpunk city](https://www.youtube.com/watch?v=wBDbar0uGXY). Compare the opening, 54 minutes and 2 hours 24 minutes. Keep the stepped crown of the central tower left of the glass corner, separate the nearest planted terrace from the next ridge in silhouette and let the shelf light fall away before it reaches the window. The blades of the glazing frame should move across those landmarks when the viewer leans. No footage or soundtrack is embedded.

The room is 4.45 m deep and 4.90 m wide with a 3.02 m structural ceiling and a 2.99 m timber soffit. The daybed faces the long pane, with a short glazed return on the right and a wall of walnut shelving beyond it. Its cushion is 193.04 × 60.96 cm at 49.53 cm, exactly 76 × 24 inches at 19.5 inches. The tea table is 44.45 cm high. Three loose pillows start on the daybed, window bench and rear bench, one apiece. The light pillow at the right end of the daybed leaves both camera positions clear.

| View | Eye above floor | What to judge |
| --- | --- | --- |
| 1 · Daybed | 129 cm | Tower on the left, waterfall and lit shelving on the right |
| 2 · Window seat | 127 cm | Steep drop, lower gardens and glass at close range |
| 3 · Pillow | 90 cm | Low reference composition, tea silhouettes and tower crowns |
| 4 · Reading nook | 126 cm | Path past the daybed and shelf clearance |

The near terrace centres are tens of metres away. The principal spire stands about 318 m out, with its crown 126 m above the apartment and its base 355 m below it. The outer districts extend to 4.15 km, backed by a broken ridge at a nominal 4.97 km. The layered city, gardens and valley are geometry in this pass. Mist, rain, falls and a distant shuttle use animated materials. The 38 mm panes have a separate rain surface, box-projected room reflections and screen-space refraction. Three cascades follow a parabolic path between projecting ledges. The liquid breaks into individual moving strands and mist gathers at each impact. The nearest garden structures have flared supporting ribs, recessed window bands, roof orchards and overhanging foliage. Lighting behind the glass is still a material approximation. The desktop review uses the same meshes and weather as normal play.

The centre of the seat remains clear. A fringed throw folds over the backrest and another lies on the window bench. The journal, book covers, leaf motif, pen, lamp and pulls use real geometry. Soft contact shading follows the fixed table, tray, cups, book and furniture coordinates in Tools/build.py. Revisit those coordinates if props move. Loose pillows have no baked-in shadows.

## Controls

Either Vive menu button or **M** opens the room settings. Use the trigger, mouse or keyboard. Drag rain from dry to full strength. The keyboard moves by five percentage points. **R** pauses or resumes rain. Master, roof, valley, runoff and room lighting have independent levels. Preferences live in Saved/VerdantSettings.ini. A fresh session starts on the daybed. **1–4** select seats, **C** cycles, **F** recentres, **Home** returns to the daybed, and **P** restores the pillows. Grab a pillow with a trigger while the menu is closed. Use WASD on desktop.

VR defaults to teleport. Glide and combined movement are available from the menu. Floor anchors and 24 cm clearance are independent of head motion. Tools/layout.py defines furniture bounds, seat exits and support collision. Run it to regenerate RoomData.inl and Supports.inl after layout changes, then rebuild the plugin.

## Asset inventory and next passes

The nine source sets pinned in [the catalog](../AssetLibrary/catalog.json) cover black walnut veneer, rough linen, wool herringbone, mossy rock, Rock Moss Set 01, Fern 02, Shrub 04, Fabric026 and Wood067. The local Unreal packages, the celadon tea geometry, six existing rain loops, pane and exterior rain materials, input actions and landing indicators were adapted from the earlier worlds. The shared input path /Game/Retreat/Movement belongs to this project. No other world must be installed. Keep the published source credits and [asset notes](../docs/ASSETS.md) with the project.

1. Confirm couch alignment, comfort, the ledge below the window and both pane edges in stereo. Keep the table clear of the supported seat exits. Compare the low and upright compositions after any changes to the room.
2. Compare the first terrace in motion from both panes. Check the masked leaves against the haze, the water behind the nearer branches and the visibility of the lower weirs. Improve the breakup of exposed cliff edges and the variation in the far skyline. Keep the open space between the gardens and the principal spire.
3. Test [Coastal Cliff 01](https://polyhaven.com/a/coastal_cliff_01) for a simplified, retinted rock face and [Lichen Rock](https://polyhaven.com/a/lichen_rock) for wet ledges. Compare [Calathea Orbifolia](https://polyhaven.com/a/calathea_orbifolia_01), [Pachira Aquatica](https://polyhaven.com/a/pachira_aquatica_01) and [Anthurium Botany](https://polyhaven.com/a/anthurium_botany_01) for distinct leaf sizes near the shelf. These are [CC0 candidates](https://polyhaven.com/license), outside the current build. Record new files, dimensions, creator and hashes in the shared cache before import. No paid asset is required for this study.
4. Review the reachable surfaces in a single connected bay in stereo. Check edge highlights, grain direction, cushion seams, worn book cloth, shelf contact shadows, droplet drainage and stereo reflection alignment from 15–40 cm. Balance the spatial rain layers on the headset. Check the splash and low roar from the window and the nook, including the transition to dry.
5. Measure GPU and frame delivery on the RTX 3090 at the actual Beyond 2e resolution and refresh rate. Begin with DX12 SM6, forward, instanced stereo and 4x MSAA. Check the full walking area and both eyes during turns. Only consider baking the outer skyline if profiles warrant it. Compare parallax around the window bench first. Keep nearby cliffs, aircraft, gardens and water live. Verify eye tracking separately before estimating any savings.

## Reproduce and verify

The checked-in map and packages are sufficient to play. The following steps are for development.

- From the repository root run `python VRWorkflow/inspect_project.py Verdant` and `python Verdant/Tools/check_layout.py`. The floor test visits a 1 cm grid, checks connected exits, prohibited areas, seat support and the furniture dimensions.
- Build the VerdantEditor Win64 Development target with UE 5.9, a working Windows SDK and the C++ toolchain. Use `UnrealEditor-Cmd.exe <absolute-uproject> -run=pythonscript -script=<absolute-path-to-Tools/verify.py> -nullrhi -NoShaderCompile -NoHMD -unattended` with both paths quoted. This checks the saved map, cameras, audio, pillows and all local package dependencies.
- To repeat the desktop captures use `UnrealEditor-Cmd.exe <absolute-uproject> -game -VerdantReview -RenderOffscreen -ResX=1440 -ResY=900 -windowed -ForceRes -NoSound -NoHMD -unattended -DDC=VerdantCache -NoZenAutoLaunch`. The development-only review saves eleven PNGs under Review, checks a separate VerdantReviewSettings.ini and exits. Inspect the shader log and the pictures after compilation. Use `-VerdantSeatPreview` in the editor for the low composition.
- To regenerate, work in a disposable copy with the editor closed. Preserve the map and any manually adjusted packages first. Run `python Verdant/Tools/stage_finishes.py` from the repository root with the pinned asset cache and FFmpeg with OpenEXR support available. An optional first argument selects another cache directory. Check Saved/Finishes/recipe.json for twelve maps. Run Blender 5.3 with `--background --factory-startup --python Tools/atrium.py` from the project folder. Art/Verdant.blend contains the generated scene. Saved/Exchange holds the interchange files, scene manifest and the original RGBA branch atlas T_CloudForest.tga. Tools/canopy.py generates the atlas and folded leaf clusters. Tools/terraces.py and Tools/falls.py are called from the valley generator. Tools/details.py builds the throws, notebook, pen, vine, door and trim. When changing the atlas, back up and move its T_CloudForest package outside Content before running the importer. Move only the generated mesh packages being replaced to a backup outside Content. Keep the imported Fern and Shrub meshes, weather and panel materials, textures, sounds and input packages. Also run Blender in background mode with Tools/cascade_audio.py to regenerate the two water loops in Saved/Exchange/Falls. Run the commandlet above with Tools/import_art.py, then Tools/build.py in place of Tools/verify.py. The importer skips existing packages. The builder regenerates the map and surface materials. Re-run verification and the captures.

The desktop review covers all four seats, the shelf, the tea service, the back of the room, the menu and dry, partial and full weather. Headset frame times, tracked input, stereo comfort, acoustic balance and a packaged build remain unverified.

## Inhabited terraces

Tools/terraces.py records the 13 garden platforms as they are built. After the valley is complete, Tools/galleries.py adds the outward-facing rooms, timber screens, pendants, planters, rooted vines, and the projecting balconies on the main tower. Regenerate Trunk, Crown, Loggia, Lantern and Lift together if their geometry changes. Tools/build.py uses the existing rock scan at two scales to vary the mineral staining and damp growth on exposed ribs. The nearest terraces have actual furniture and screen silhouettes in front of a shaded window surface. Rooms behind the glass are suggested by materials.

From the daybed look just left of the main tower's spine. A single enclosed lift serves four stops between 67.4 metres below and 82.2 metres above apartment floor height. It pauses for seven seconds and moves for fifteen, travelling both ways in 132 seconds. Its motion uses a shared material time for all vertices. Keep bounds scale at 46 to avoid culling at the top. Selected apartments dim and brighten independently over three to five minutes. No extra light actors, audio channels or per-frame actor scripts are needed.

Tools/close_review.py includes a nearby garden (Gallery). Add -VerdantLiftReview for two extra views of the lift (Car and CarLater). These three cameras are for inspection only. For the view from inside, compare Spire and SpireLater, as well as the normal daybed and window captures.

Unreal 5.9 loaded 264 actors and verified 175 local packages. The floor test found 73,710 connected positions on its 1 cm grid, including all four exits. Before the passing showers update, eleven desktop game views covered the seats, menu and dry, partial and full rain. In a short run capped at 60 fps after a previous GPU timeout, the stationary daybed view in full rain on the RTX 3090 measured 16.67 ms median and 16.67 ms p95 for frame time, 3.94 ms median and 5.22 ms p95 on the GPU. The cap affects frame time. This 1440 x 900 offscreen test without sound or a headset uses frames 121 to 420. It does not establish stereo performance or sustained thermal stability.

## Deep basin

The main residence uses a single narrow upper spine with an offset greenhouse gallery about 74 metres below the crown. The far shoulder broadens below it. Tools/precinct.py controls the five main residences, Tools/spires.py the outlying towers, Tools/basin.py the lower districts, crossings, remote neighbourhoods and ridge silhouettes. All are geometry. Inspect the paired Spire views and the steep Drop view before changing the skyline. Tools/understory.py lays out the fan plants and broad umbrella trees. The folds in Tools/details.py keep the daybed clear.

Tools/build.py varies the occupied windows across each facade. Check the gap between the towers from both the daybed and the low pillow before widening the wings. Tools/escarpment.py places fractured stone, plants and trailing roots around the cascade. Tools/upholstery.py shapes the upholstered edges. Twenty-two local lights respond to the room lighting control.

The basin density is 0.00775, one quarter of 0.031. The drifting mist opacity coefficient is 0.065, one quarter of 0.26. These are authoring values. The relationship between visible contrast and optical density varies with distance. Local spray has its own mesh and material, fed by the nine impact sites in Tools/falls.py. The two additional mono loops are original, reproducible filtered noise with cyclic modulation. Their package names under /Game/Verdant/Audio/Falls intentionally reuse the short mixer names. The 31-second roar follows Valley rain and the 23-second splash follows Eaves & runoff. Both respect master volume. These represent storm flow, so at zero rain the audio drains away even though the water geometry continues. Check their direction and level in the headset.

The close review now includes the sill looking down, both sides of the glazing, a standing view and the backrest throw. Check complete.txt after the twenty PNGs. The automatic review uses the saved project camera coordinates. Only the primary four seating anchors are available as seating options.

## Tea, fabric and close inspection

M_Tea adapts Amayadori's translucent liquid with depth-dependent absorption and view-dependent reflection. Its static T_TeaRoom cube captures Verdant at the tray. It will not track changes to lighting, hands or rain. After changing the room or tray, use an isolated copy after the map build and shader warmup. Run `UnrealEditor-Cmd.exe <absolute-uproject> -ExecutePythonScript=<absolute-path-to-Tools/tea_probe.py> -RenderOffscreen -NoHMD -NoSound -unattended` with quoted paths and the Verdant startup map. If creating the cube from scratch, run Tools/build.py again after capture to bind it. Recheck the liquid through the rim at a grazing angle.

The 4096-square flax and twill scans had mip generation disabled, causing visible moire at the front edge of the seat. If restoring them from the earlier world, run Tools/fabric_mips.py as a Python commandlet before Tools/verify.py. The recipe rebuilds simple-average mips on the six local colour, normal and roughness packages. Check the weave in motion after changing the scale. Keep the regular grid on the cushion tops. Flat faces showed a dark horizontal line at the Welt camera angle in a 1440 x 810 capture. The crown stays at the physical seat height and falls by 1.9 mm at the start of the rounded shoulder.

For live review with Play stopped, run Tools/close_review.py through the editor Python console with runpy.run_path. It uses the repository's VRWorkflow/capture_views.py. Compare the two tower captures for motion, inspect the welt and compare the two close tea views spaced 6.4 cm apart. These are desktop cameras. For an inactive viewport use a clean project copy under the repository with the command for tea_probe.py above, replacing it with close_review.py and adding -VerdantCloseReview. Check for complete.txt alongside twenty captures under Review/Views-*. The command exits on completion or timeout. Add -VerdantGlassReview only to the isolated offscreen command to append PaneOn and PaneOff. This hides the solid glass after the first capture and leaves the separate moving rain surface visible. Close without saving the test state.

## Lighting, glazing and surface finish

Tools/fixtures.py builds two celadon lamps with pleated shades, a suspended diffuser above the tea table, the recessed entry lighting and two outdoor planting troughs. Tools/atrium.py reserves shelf space for the lamps and pots. Keep the middle and low view clear of the movable pillow. Tools/upholstery.py adds individual stitches on the front welt. The floor wear follows the walking path. Pulls and table edges have smoother highlights, with small deposits around board joints, shelf backs and glass borders. Fabric026 and Wood067 add weave, wood grain, surface relief and roughness to the existing finishes. The contact shading under fixed objects must follow any layout edits.

Tools/build.py places the three lamp sources, fifteen lights along the library strips and four lights on the entry slats. The top of the door has a dark rubber seal. The room slider dims all 22 sources and the three shader groups. The overcast exterior and three cool sources at the glass openings remain on. Only the pendant, library lamp, main window and overcast light cast dynamic shadows. There is no general interior fill. For a comparison, repeat -VerdantReview in an isolated copy with Lanterns=0 in Saved/VerdantReviewSettings.ini. Keep separate copies of View160.png and restore the review settings.

Keep the M_WindowGlass name for the dimmer link. This shader models a 38 mm slab at index 1.52 with a bounded screen-space offset that fades near the seals. A 512-square HDR cube per face supplies the room reflection, projected onto the interior walls and shelf face. The reflection responds to the viewer and dimmer. It cannot follow moving pillows, hands or changes to the room. Keep T_VerdantRoom when regenerating the map. If it is missing, capture it in the previous room first. After rebuilding and warming the shaders, repeat the tea probe command with Tools/room_probe.py. Recheck both panes, especially at the corner, and the lamp against the dark shelves.

The exterior adds 31 plants in two window troughs and 80 along the terrace edges. Fern 02 and Shrub 04 use their original masked colour textures and 2K normal maps with one green-channel flip at import. Ferns use a separate 1K roughness texture. Shrub roughness follows the colour map. The distant canopy keeps the cheaper folded atlas. Check both the leaf silhouettes and the sill in motion.

## Waterfalls and terrace trees

For the reference compare the wide, shallow crowns at 18 and 54 minutes and the framing roots around the right terrace at 2 hours 24 minutes. Keep the gap around the central tower. In Tools/terraces.py a lower orchard layer makes room for the spreading trees in Tools/rainforest.py. The latter generates linked branch rings and root bundles wrapped around the flared terrace supports. Rebuild the Crown, Banyan and Trunk meshes together. A shared breeze moves the leaf tips. Check how the outer branches break up against the sky.

Tools/falls.py shapes the scalloped basins, water lips, branching jets, edge runoff and impact spray. Water UVs store the strand index and the time of flight in seconds. The Pool surface uses a separate flow direction and foam mask at each landing. Water, Chasm, Crown, Pool and Spray share the same layout. Garden overflow and the falls run continuously, including in dry weather. Keep the weather and sound mix independent of this artwork.

For twelve additional views run the isolated -VerdantCloseReview command with -VerdantGardenReview. Compare Ravine with RavineLater and Weir with WeirLater, then check Plunge and Roots. Inspect the unlit header at Door, the cleared blanket at WindowThrow and the pillow homes at DayPillow and NookPillow. In a freshly compiled desktop development session, `verdant.TestPillows 1` exercises each available pillow and restores its home. The test temporarily takes over both grabs. Check the log for the three throws and the final verdict.

For the pool rims and the left skyline, use -VerdantSpillReview with -VerdantCloseReview. Compare Left, West and TreeLine to check the gap behind the nearest terrace. The cut in Tools/valley.py lowers two cliffs together with the plants rooted on them. In Tools/falls.py each pool and its outgoing jets use the same uneven rim profile. Check Lip for exposed stone between channels, then compare Plunge and PlungeLater for moving strands. The water uses animated ribbons and impact mist. Reimport Chasm, Shade, Crown, Pool and Water together after regenerating this layout.

## Western tower and waterfall stone

The small western residence sits 149 m from the apartment at an azimuth of -49.2 degrees. Tools/west_court.py builds five connected wings on a 3.74 m floor grid, three rooftop groves and five supported sky gardens. Its facade uses the existing lit apartment windows. Check OpenLeft and West with -VerdantSpillReview, then compare MainLeft and the low daybed view. Leave daylight between the crown and the taller buildings.

[Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01) by Kless Gyzen is [CC0](https://polyhaven.com/license). Tools/stage_finishes.py checks the shared archive, stages the six source meshes in Saved/StoneSource and derives 2K color, 2K normal and 1K roughness maps. Run it before Blender. Tools/riverstones.py retains each stone's UVs, reduces the six meshes to three detail levels and fits them into the banks and channel divides in Tools/falls.py. The levels are chosen at generation time. The nearby rock faces get the highest detail. The chasm remains behind the exposed stone. The water path does not depend on the randomly selected model. Check Lip, Plunge and Weir for exposed supports and blocked channels. Reimport CascadeRock and Chasm together after editing the placements. All packages required to play are local to Verdant.

## Tower silhouettes and aviation lights

The five principal residences in Tools/precinct.py share a 3.74 m floor grid. A height-dependent width and lateral offset connect narrower mechanical crowns to wider lower districts. The glazing, returns, fins and roof gardens follow the same coordinates. The principal tower has a double garden cantilever on the right and four stepped winter gardens beside the exposed lift on the left. The lift guides remain plumb. The additional trees use isolated random state so changing a roof does not rearrange the valley.

CrownLight combines the mast lenses, shielded pier lights, window bays and canopy reveals in one opaque mesh. UV0 selects each surface. The pier wash is an emissive approximation of grazing light, with distance measured from each fitting. Its reach stays the same on short and long piers. The red lenses vary slowly without flashing. The scene uses the original bloom, fog and room exposure. Rebuild Rib, Slab, Trunk, Amber, Crown, Atrium and CrownLight together and include M_CrownLight in the saved map.

For twelve matched views, use `-VerdantCrownReview` with `-VerdantCloseReview` and Tools/close_review.py. Check Spire from the daybed, Upper at the glass, Crown for mast detail and Flank for the underside of the gardens. The later views help check the highlights through moving rain. Confirm that the small red lenses remain stable on head turns in stereo.

## Roof gardens and passing showers

Seventeen middle-distance sites in Tools/courts.py have five different plans, with asymmetric wings, planted bridges, recessed galleries, gardens on selected floors, terrace lighting and roof screens. The 104 lower buildings in Tools/basin.py use cheaper polygonal profiles, different penthouses and clustered lights. The five main towers keep their original cores. The generated scene contains 3,031,691 triangles across 50 meshes, down from 3,069,099 before this pass.

Tools/cloud_deck.py integrates optical depth and directional shading through 24 noise slices into a 1024-square texture. Two independently moving projections use the camera position and ray for parallax at nominal heights of 315 m and 810 m. Three curved banks share the existing Mist mesh at nominal horizontal distances of 223, 411 and 657 m. Check the clouds against mast tips and overhangs while leaning. The overhead layers are approximations. They are designed for viewing from inside the apartment.

Tools/storm_clock.py defines a 113-second weather cycle. Wind moves across the valley, bends exterior foliage, pushes the spray and tilts the rain. The pane responds later and retains beads and drainage on shutoff. Rain density still follows the user control. Dry weather retains wind and cloud movement. LS_Daylight loops in play and varies the overcast source and three lights at the glass. Exposure and the 22 dimmable lights are unchanged. The cycle drives a broad daylight variation. Individual clouds do not cast geometric shadows.

The six original local rain recordings remain in Audio. The extended mixes in Audio/Showers use the original short names so the existing room controls, spatial sources and runoff tails still work. The two waterfall emitters keep their independent loops. These layers share timing at startup. Long sessions or pauses may introduce audio drift. The preview MP4 uses a stereo mix of the weather stems and does not reproduce headset spatialization.

For regeneration in a staging copy, export the original six SoundWaves with Tools/export_showers.py. Run Tools/storm_audio.py using Python 3.10 to 3.12 and Tools/cloud_deck.py using Blender Python. Regenerate the Blender scene as described above. Reimport Core, Rib, Slab, Leaf, Shade, Lime, Trunk, Amber, Ivory, Crown, Atrium, CrownLight and Mist. Tools/import_storm.py exposes reload(keys) for explicit mesh reimports. Tools/import_art.py runs the cloud and sound imports. Tools/build.py finishes with storm_materials.py and storm_daylight.py. Apply both after rebuilding surfaces. Use -VerdantSquallReview with -VerdantCloseReview to inspect roof and weather views. Check the actual light curves during simulation.

A 540-frame editor simulation alternated the sky and mist actors on and off in the same view at a 30 fps cap. After trimming 15 frames at both ends of each interval, median GPU time was 4.56 ms visible and 5.02 ms hidden. The corresponding 95th percentiles were 7.08 and 7.19 ms. Variation exceeded the difference. This short comparison cannot resolve the added cost or predict stereo performance. A separate simulation verified changing daylight and constant pendant brightness. A headset check and a fresh standalone run remain outstanding.

## Timing procedure

For a short, stationary daybed check, replace the capture mode in the desktop command above with `-ExitAfterCsvProfiling "-ExecCmds=t.MaxFPS 60,r.VSync 0,csvprofile frames=420"`. Read the newest CSV under Saved/Profiling/CSV. Discard the first 120 frames and use FrameTime and GPUTime for the next 300. Compare like-for-like captures after shader startup. Repeat in stereo before making rendering tradeoffs.

## Rain on the gardens and skyline

The rain slider controls eighteen exterior material responses. VerdantControls.cpp creates one shared dynamic instance per material with a positive DrainTime. FilmFrom, FilmTo and FilmAt describe an exponential transition in world time. The control samples the previous curve before starting a new one. Starting dry skips residual dampness. The nearby fronds, canopy, stone, bark, terraces and troughs have separate time constants. Roughly 37% of the original film remains after 12 seconds on window foliage, 17 on crowns, 27 on rooftops, 34 on troughs, 48 on rock and 65 on bark.

Tools/rain_film.py runs last in Tools/build.py. Preserve SM_TipRain when rebuilding. Fine water beads use pre-deformation coordinates. The exterior side of shared stone and seal materials is selected by the two planter footprints. Distant unlit materials use a directional sky response. The leaf impulses and droplet landings approximate rain statistically. They do not simulate a collision for each streak.

To resample after moving the two beds, run Tools/leaf_tips.py in the open L_Verdant editor with Play stopped, then Tools/tip_mesh.py in Blender with an absolute script path. This writes Saved/Exchange/SM_TipRain.fbx. Run the reload function in Tools/import_storm.py with ['TipRain'] and apply Tools/rain_film.py. UV0 is the surface unwrap for MikkTSpace. UV1 stores the vertex index and fall distance for M_TipRain. Keep both channels and leave automatic lightmap UV generation off. The original placement yielded 42 beads in 336 triangles. Check the glass from (-41,-191,97) at pitch -27 and yaw -8, then inspect the leaf surfaces from (16,-203,73) at -23 and -13. Toggle R in desktop Play, wait 15 seconds and toggle again. Check the frond, roof and bark instances for different retained values and a continuous restart. Rebuild the VerdantRoom plugin with any native source change.

## Climbing vines

Tools/atrium.py loads Tools/lianas.py alongside the building generators. The climbers use the actual gallery ribs and pier cross sections. Short shoots curl away from the surface. A separate random stream keeps plant edits from moving the buildings. The current pass has 859 runners, 354 shoots and 28,016 leaf blades in one SM_Liana batch. Beyond 145 m from the apartment the generator uses narrow two-sided strips and simpler blades. This distance is measured at export.

UV0 uses U below 1 for stems and four more islands for leaf color. On blades V weights the wind response from a fixed base to a flexible tip. M_Liana uses the shared rain and cloud controls with a 3 s wetting and 17 s drying time constant.

Rebuild from Tools/atrium.py in Blender, then use Tools/build.py in the staged project. For a targeted update reimport Trunk, Crown, Banyan and Liana together and ensure the Liana actor is in the level. To update just the shader in the existing level, call edit('Liana') from Tools/rain_film.py in Unreal with simulation stopped. Check the right gallery from (1500,3540,200) at pitch -16 and yaw 54, then check the left gallery from (4580,-2300,2060) at pitch 6 and yaw -28. Confirm the stems wrap the braces and that the lit windows stay open between groups of leaves.

## Exposed lift and terrace supports

Keep the two straight lift guides. The apartment fins end at selected floor bands. Short flared braces support the gardens locally. The four west terraces sit on stepped glazed rooms set away from the car. Tools/courts.py applies shorter garden braces and occasional mullions to the smaller blocks. The round foreground decks retain their original climbing plants.

After running Tools/atrium.py run Tools/check_lift.py in a fresh background Blender process with --factory-startup and --python-exit-code 1. It tests the swept volume of the cab and its four guide shoes against the exported scene, allowing the shoes to engage the rails. The check uses the two end stops in Tools/build.py and the panel order in Tools/galleries.py. Update those together if the lift changes. For this revision reimport Rib, Slab, Atrium, CrownLight, Liana, Loggia and Crown together. The Blender scene has 3,072,671 triangles.

Check the tower group at (9700,150,-1100), pitch -9.8 and yaw 4.26. Check the exposed lift at (20800,50,800), pitch -12 and yaw 6. Return to the apartment after review.

## Fig trees, surface wear and passenger ferry

The first mature fig is centred at (60,-10.55,-9.40) metres. Tools/fig.py models the entwined trunks and roots under its garden. Tools/grove.py varies this branching across 578 additional trees and 3,099 trailing plants. Narrow, distant stems use fixed strips and the nearest use tapered 3D sections. Keep the isolated random streams when changing the canopy. The narrow side window allows views along positive Y behind the apartment. Trim only complete blocks behind both apertures, including all their extensions and foliage. Two distant blocks were removed at roughly (-155,-1080) and (-168,-1395) metres.

Tools/atrium.py generates T_Patina.tga with Tools/patina.py. Tools/import_art.py imports the linear mask. Red controls mineral deposits, green vertical streaks and blue roughness variation. Tools/surface_wear.py uses two world-space samples on distant unlit materials to approximate variations in gloss and diffuse colour. Apply after the rain film to retain weather controls. Warm windows are protected from the dirt mask.

Tools/airship.py generates SM_Shuttle with three passenger decks, four ducted drives, tail fins and a raised bridge. UV0 encodes materials. Tools/shuttle_surface.py moves the entire mesh along Y, centred at X 189 m and Z 23 m, every 149 seconds. For a still, set ReviewPhase to 0.5 on a temporary material instance only. The saved value must be -1. Keep the actor location, world position offset, bounds, inspection cameras and clearance test in sync. The ferry is near the centre of the view approximately 37.5 seconds after starting Play.

Run Tools/check_lift.py and Tools/check_flight.py in fresh background Blender sessions against Art/Verdant.blend after export. For a targeted import update Core, Rib, Trunk, Amber, Ivory, Shuttle, Crown and Banyan. Import T_Patina with Tools/import_storm.py asset() into Textures. Finish with Tools/surface_wear.py and Tools/shuttle_surface.py. The generated scene contains 3,108,291 triangles. This number excludes separately imported objects and does not measure headset performance. Use the original four seat cameras, inspect roots from (4170,-800,-1170) at pitch -5 yaw -9 and inspect the passing ferry at (15200,-2210,2910) at -8 and 31.

## Mature vines and wind-driven rain

Tools/heavy_vines.py adds 157 mature runners to the gallery ribs, planter ledges and tower piers. Their initial diameter is between one quarter and one third of the local support diameter. A storey is 3.74 metres. Thickness determines the vertical drop over four to eight storeys. The lighter side shoots and young hanging plants keep their shorter profiles. After running Tools/atrium.py, run python Tools/check_vines.py against Saved/Exchange/vine_dimensions.json and repeat both Blender clearance checks above. Reimport SM_Banyan, SM_Crown and SM_Drizzle for this pass. The generated scene now includes the rain geometry and totals 3,265,015 triangles.

Tools/valley_rain.py builds SM_Drizzle as part of the main export. Keep its origin at (0,0,-126) cm with no collision. UV0 separates the 6,600 tapered streaks from two curved rain curtains at 118 m and 405 m. Tools/monsoon.py uses T_Patina for the changing density within each curtain. Different drift, vertical shear and gaps let the skyline emerge again. Tools/storm_materials.py edit('ValleyRain') and edit('PaneRain') update these materials using their existing runtime parameters. Keep the last rain density during drainage. DryStart clears a dry launch and StopAt starts the shorter airborne fade and longer glass runoff.

Run Tools/verify.py in Unreal after saving. For a comparison, inspect the pane at (-32,-166,130) cm, pitch 4 and yaw 9. Watch the central towers from (-208,4,133) at pitch 3 and yaw 7 over a full 113-second weather cycle. Inspect the western gallery at (4580,-2300,2060) at pitch 6 and yaw -28.

## Wind on the hanging gardens

The current pass multiplies the earlier stem diameters by 2 at and below -94 m, 3 at and above +108 m and a linear ramp in between. Heights are measured from the apartment datum. Preserve the 157 mature drops and existing foliage size. This also applies to short drapes, free curls and fine climbers. Tools/vine_bend.py packs maximum travel in centimetres and a phase in turns into UV1 of SM_Banyan, SM_Crown and SM_Liana. Keep UV0 for shading and tangents. Disable autogenerated lightmap UVs on these three meshes. The lighter side branches, knots and leaves inherit their parent's motion. Unmarked tree geometry has zero added bend.

After Tools/atrium.py, run Tools/check_vines.py and both Blender clearance tests. Reimport those three meshes with Tools/import_storm.py reload(). Tools/vine_wind.py attaches a weighted offset after the existing crown motion and leaf flutter, using the same 113-second front as the rain. Tools/rain_film.py installs this step during a rebuild. For a targeted wind adjustment run Tools/vine_wind.py alone. Check Tools/verify.py and the map after saving. The generated triangle count is unchanged. The lift and airship tests include room for wind displacement.

Compare the eastern gallery from (1400,3020,530) cm, pitch -5 yaw 58, and the hanging tips from (1490,3900,250), pitch -12 yaw 95. Check the stationary contact points and delayed tip motion in real time, including with the rain turned down.

## Tree motion and rain-weathered architecture

The old fig and generated grove trees share the vine gusts. Tools/vine_bend.py TreeWind evaluates displacement for each branch node using relative height and distance from the trunk. The lower 14.5 percent is fixed. Outer sprays inherit the weight of their twig and keep separate leaf flutter. The second UV channel stores displacement in cm and phase in turns. Phase 0 to 1 is a vine, 2 to 3 a tree. Preserve UV1 on SM_Banyan and SM_Crown. Tools/vine_wind.py uses a slower sway for the trees. The rig changes no positions, triangles or UV0 at rest.

Run Tools/atrium.py in isolated Blender and both clearance checks, then Tools/import_storm.py reload(['Banyan','Crown']). Run Tools/vine_wind.py edit() for Banyan and Crown. In Tools/surface_wear.py apply() updates Core, Atrium, Slab, Loggia and Rib. The two existing T_Patina samples provide broad staining and vertical streaks, pale deposits and olive growth on exposed concrete. The Atrium frame uses the existing window mask and leaves the emission of occupied rooms alone. No additional texture assets are needed.

Run Tools/verify.py after saving. Compare the perch (-32,-166,130 cm, pitch 4 yaw 9), the gallery (4580,-2300,2060, pitch 6 yaw -28) and the pier (20800,50,800, pitch -12 yaw 6) across changing cloud cover. Track the outer fig crown against the sky from (4610,-820,185, pitch 0 yaw -10) for at least two gusts.

## Garden lighting

The 150 opal lamps mark galleries, planted terraces, courtyard roofs and garden paths. Tools/garden_orbs.py tests support around each base and checks clearance and sightlines against the structural meshes. Foliage can partially hide the lights. Saved/Exchange/garden_lamps.json records the accepted locations and dimensions in metres. The fixtures share SM_CrownLight with the existing tower lighting. UV0 bands starting at 10, 12, 14 and 16 select the opal glass, bronze post, shaded stone footing and cap. The pool of light is drawn on the footing itself. There are no extra point lights.

For a selective update, run Tools/atrium.py in isolated Blender, check the lift, airship and vines, then use Tools/import_storm.py reload(['CrownLight']) and Tools/garden_glow.py install() in the editor. Check NoCollision and disabled shadow casting on Verdant | CrownLight after reimport. Save and run Tools/verify.py and Map Check. Tools/build.py includes the same material and collision settings for full rebuilds. Review the lower gardens at (-68,-47,165 cm, pitch -14 yaw 9) and the waterfall gallery at (1400,3020,530 cm, pitch -5 yaw 58).

### Spill on leaves and wet paving

Tools/garden_spill.py bakes fixture centres into T_GardenGrid, a 512 by 512 RGBA8 data texture (1 MiB without mips). A 4 m cell address and count let the shader reject empty space in one lookup. Each occupied cell indexes up to four nearby globes. Rebuild the grid after moving any lamp. The bake checks for overlapping addresses and capacity. Keep the signed cell projection and position encoding in sync with the shader.

The exterior materials use displaced positions for wind, their existing Monsoon exposure for wetness, and a per-eye reflection direction. The 3.6 m light falloff and vertical mask approximate local illumination without tracing shadows. The paving stretches the wet highlights along the viewing direction. Tools/garden_glow.py increases the diffuser emission for local bloom while keeping the exposure volume unchanged.

For a selective update run Tools/garden_glow.py install() and Tools/garden_spill.py as __main__ after the terrace export. For shader edits alone, call its install() with the existing grid. Tools/build.py runs the pass after weathering. Verify the saved materials with Tools/verify.py. Compare vegetation at (2530,-1410,-570 cm, pitch -14 yaw -52) and the wet terrace at (29700,-1300,-1110 cm, pitch -25 yaw 36) with the seated composition.

### Light from occupied windows

Tools/bake_windows.py reads Suite arcs, CrownLight window panels and the apartment coordinates of Atrium facades in the exported Blender scene. It skips rear and occluded panes, removes duplicate bays, and indexes 1,383 potential emitters in T_WindowGrid (1 MiB RGBA8, no mips). Each populated 18 m page contains 3 m cells. The source positions are quantized to 6.25 cm in world space. Changes to the buildings or the apartment masks require a fresh bake.

Tools/window_spill.py projects the per-eye reflection onto rectangular apertures with softened borders and applies the existing Monsoon exposure. The gallery panes use a representative colour and brightness. Tower rooms evaluate the same group clock and light fades as M_Atrium. This approximates local light, with a short vertical cutoff and no traced shadows. Glass emission, globe bloom and the interior remain unchanged.

For selective updates load Art/Verdant.blend in background Blender and run Tools/bake_windows.py, then run Tools/window_spill.py as __main__ in the Verdant editor with Play stopped. A shader-only change can use install(). Tools/atrium.py runs the bake on export and Tools/build.py installs the materials after garden_spill.py. Verify with Tools/verify.py and Map Check. Compare the garden at (2530,-1410,-570 cm, pitch -14 yaw -52), the waterfall gallery at (2190,3410,922 cm, pitch -10 yaw 53), the daybed and the perch. Check headset timing separately.

### Sky ferry and waterfall bank

The three-deck ferry uses one Shuttle mesh and one material. Tools/airship.py encodes the finish and cabin layout in UV0. Tools/shuttle_surface.py reads T_Patina in hull space and simulates window depth, blinds and reflected sky. Navigation lights are emissive. The 149 s crossing retains the 3.15 m vertical heave. For a matched view set ReviewPhase to 0.5 on a temporary material instance and restore M_Shuttle afterwards. The saved default must stay at -1.

Tools/rainforest.py builds the right bank as overlapping stone seams with small wind-weighted leaf fans rooted on ray hits. Tools/riverstones.py keeps the four closed Rock Moss scans and preserves the six-way random draw. Scans 02 and 04 produced non-manifold geometry after reduction. Check the bank at (3100,2640,60 cm, pitch -10 yaw 39) and the ferry at (15200,-2210,2910 cm, pitch -8 yaw 31), then compare the daybed and window views.

Regenerate with Tools/atrium.py in isolated background Blender. Run Tools/check_lift.py and Tools/check_flight.py in background Blender and Tools/check_vines.py in Python. With Play stopped in Verdant use reload(['Shuttle','CascadeRock','Banyan','Crown']) from Tools/import_storm.py and apply() from Tools/shuttle_surface.py. Keep these four components on NoCollision. Save the level, run Tools/verify.py and Map Check, and inspect the import log for tangents and binormals. Test stereo and frame timing separately in the headset.
