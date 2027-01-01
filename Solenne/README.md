# Solenne

A reading suite on floor 68, approximately 236 m above the street. A low window divan and a daybed look out from a residential neighborhood toward a tapered gold tower in the business district. Lower rooftops sit beneath the window. This map contains no rail viaduct, train cars or rail audio emitter. The line is part of Undercroft.

[Reference 1](https://www.youtube.com/watch?v=dsjgLdpW9wA) · [Reference 2](https://www.youtube.com/watch?v=sB5yAxBZC3Q) · [Reference 3](https://www.youtube.com/watch?v=v2NjCGVxA8I) · [Reference 4](https://www.youtube.com/watch?v=NpDvP2kJf_0)

Muted excerpts of the four references were reviewed again on December 27. The first (0:07) informed the dark red throw. The second (1:59) informed the recessed headboard illumination. The third (10:56) suggested a tighter balance between instrument glow and the rain. The fourth (6:40 and 6:54) informed the layered textiles and informal arrangement by the glass. The lift traffic and suite lighting are original additions. No reference soundtrack was evaluated. The December 27 desktop design was approved for VR packaging.

![Suite and corner window](../docs/images/Solenne.png)

## Local and public editions

The gallery shows the enhanced local edition. Its fitted linen and two loose pillows use a purchased asset. Two Fab packs supply additional exterior details and room captures. The public checkout substitutes an original backrest in CC0 wool twill and CC0 loose pillows, uses procedural interiors and omits the optional facade kit and terrace props. Open the included map directly. No purchase, Blender rebuild or other world is required. See [source notes](SOURCES.md).

To work on the Blender kit, include `AssetLibrary/Meridian/**` alongside `Solenne/**` in the LFS filter. To regenerate the public variant in an export copy, omit all three restricted Content directories, the map, the LS_ sequences and materials M_Panel, M_Glaze, M_Skin and M_Steel, then run `Tools/Author.ps1 portable` from a built editor project with the editor closed. Keep the export separate from the enhanced map.

The sections below describe the enhanced source project and its development history. The launch scripts use the engine location on the original workstation. For another installation, open Solenne.uproject with Unreal Engine 5.9, compile SolenneRoom and use VR Preview with OpenXR.

![Floor 68](../docs/images/SolenneDaybed.png)

## Floor 68 update, December 31

Rain and wind strength reach 125%. The rain gauge covers the full range. R restores the last positive value. Adjust roof, exterior, runoff, aircraft and wind volumes independently. Airborne rain, pane drainage, visibility, surface moisture and cloud movement respond over different timescales. The exterior finish on unlit towers is neutral charcoal. Bright signage retains its color.

Each window has its own blind. The ceiling braces meet banded sockets, and the light rails clear the walls and fluted trim. Copper guards surround the pressed glass. The record cabinet has a rebuilt turntable and both plants are on lower shelves. Keep the deck's Vinyl override and the shutter's identity transform when rebuilding.

Regenerate the local fixture overrides from the repository root with Blender in background mode using `--factory-startup --python-exit-code 1 --python Solenne/Tools/fixtures_blender.py --`. Sync the resulting fixtures.json entries into Art/Exchange/kit.json assets. Use `Tools/Author.ps1 import_fixtures` for the standard subset and `Tools/Author.ps1 storm` for the weather materials. For a new map use the separate portable export instructions above.

For matched desktop reviews add `-SolenneDeluge` or `-SolenneAtelier` to `-SolenneReview -RenderOffscreen -nohmd -dx12` with an isolated profile. The enhanced Windows build passed 15 offscreen checks at 1536 x 864. Use `Tools/CheckShipping.ps1` with a Windows folder and a new profile to repeat those checks. Headset comfort and audio still require a physical check.

## Packaged VR release, December 27

The December 27 enhanced build uses the Windows Shipping target. Launch the installed Windows/Solenne.exe with `-vr -dx12` and an active OpenXR runtime. The installed 30 files matched the archive by size and SHA-256. The cook completed without errors, with three cache deprecation warnings. The public source map is a separate export.

The packaged desktop review produced 11 views at each of 960 x 540 and 1536 x 864. The settings test passed and the weather gauge measured 0, 35 and 72 lit samples out of 72. The test used an isolated user directory, a 22 fps limit, no headset and no audio. Stereo, tracking, controllers, sound and frame timing still require an in-headset pass.

For a repeatable desktop test, set FrameRateLimit=22.000000 and Version=5 in the [/Script/Engine.GameUserSettings] section of a new test directory's Saved/Config/Windows/GameUserSettings.ini. Start the installed executable with the flags below, substituting the absolute test directory. Check the exit code and all images in Saved/Review. Copy Tools/VerifyGauge.ps1 to Saved/Tools in that test directory and run it there.

```text
-dx12 -nohmd -NoSound -RenderOffScreen -SolenneReview -unattended -NoSplash -NoCrashDialog -windowed -ResX=1536 -ResY=864 -UserDir=<test-directory> -CoreLimit=6
```

## Open and review

Use Desktop.cmd or VR.cmd in this directory with the installed Unreal Engine 5.9. These run the local project with the editor executable in game mode. The project is Solenne.uproject and the package is /Game/Solenne/Maps/L_Solenne. Only open one world at a time for the first headset test. The renderer uses DX12, SM6, forward shading, instanced stereo and 4× MSAA. The SolenneRoom plugin supplies the controls and weather. Preferences are in Saved/SolenneSettings.ini. Review tests use a separate settings file.

- Home or 1 returns to the main seat. 2 selects the window, 3 the lower cushion view and 4 the nook. C cycles, F recenters, Q and E snap turn. Mouse or arrows look around on desktop.
- M or a Vive menu button opens settings. Use arrows and Enter on desktop. R toggles rain, P restores pillows. Teleport is the default in VR. Right pad up aims, release to land. Left and right snap turn, center cycles seats and down returns home.
- The main eye is at (−222, −58, 129) cm, pitch −5°, yaw 17°. +X faces the street. The floor is at Z=0. The room spans X −445 to 0 and Y −285 to 205 cm, with a 24 cm movement clearance and furniture exclusions. The daybed measures 76 × 24 inches at 19.5 inches high. The right-aligned tabletop is 2 inches lower.
- [Window view](../docs/images/SolenneWindow.png). Run the desktop review to regenerate the eleven local Review images.

## Verification and limits

On December 27, 2026 the muted offscreen game produced eleven captures at 1536 × 864 with a 30 fps cap. The local kit contributes 333 placements and 98 distinct mesh designs. Three instanced components add 77 placements from three Fab mesh designs on the west tower and Exchange roof. The saved map references both local packs. See SOURCES.md for restoration and use. Seat exits, the right edge of the tea table, the 76 × 24 × 19.5 inch daybed, two movable cushions, zero express cars, zero rail sound sources, and settings save and reload are checked independently of the screenshots. Undercroft retains its earlier run. These desktop checks do not establish VR frame time, stereo quality, audio balance or controller tracking. Those checks were performed before packaging.

Independent reviews of the floor 68 stills progressed from 7/10 to 7.5/10 to 8/10 for reference fidelity, and from 5/10 to 6/10 to 6.5/10 for photorealism. The third review concerned the District01 captures before the upholstery, artwork, book, reflection and tea changes. A fourth review of Fab01 scored 8/10 for fidelity and 7/10 for realism. The Loft01 and Weave01 revisions scored 8.5/10 for fidelity and 7/10 for realism. The next pass added exposed service floors and billboard mounts, lowered the cushions onto a padded return, softened the fabric pattern and reduced glare on the window. The earlier Arcade02 desktop stills scored 8.5/10 for reference fidelity and 7.5/10 for realism. Remaining weaknesses include cushion compression, repeating facade grids and smooth close-up materials. No rating is a headset test.

## Lustre revision

The fitted back cushions sit lower and closer to the pad, clear of the sitting area. Regenerate the private mesh with Tools/linen_source.py before running Tools/flax.py and the contact and bounce bakes. The satin console, darker lower shelf and stone floor use separate roughness and reflection treatments. Only the exterior face of each window carries water. Local screen offsets under drops depend on refraction quality. Check stereo comfort near the window on the headset.

Tools/loges.py uses the two existing tower transforms from Tools/survey.py and the Blender helpers from Tools/glacier.py. Run in background Blender, then run Tools/import_loges.py in the Solenne editor before dressing. The new actor contains 83 projecting bays in one mesh with 10,632 triangles. This brings the level to 397 actors. The room captures behind these bays remain approximations. The fitted mesh and the local linen are separate from the shared Meridian inventory.

The December 27 independent desktop review scored the prior suite 8.4/10, the first Lustre pass 8.6, the refined glass 8.7 and the additional bay geometry 8.8. Repeated windows on the adjoining block remain visible. The game reproduced all eleven captures at 1536 x 864. Gauge tests measured 0, 35 and 72 lit samples of 72 at dry, partial and full rain. The project audit and settings round trip passed. Headset performance, close stereo refraction and audio balance remain untested.

## Glacier revision

The December 27 suite has satin ceramic fronts, a recessed door and blue-gray fittings. The reading lamps and the tree niche retain warm light. Three repeated shelf objects have new meshes, including a clock, folios and a lacquered case. The daybed has compressed linen with a narrower contact shadow. The west return and Vesper use broken pane and wet ledge highlights. These are view-dependent approximations. The 396 actors in Glacier include four moving vehicles, four schedule actors, three sound sources and one additional fitted interior mesh.

The independent review of the second desktop pass scored 8.3/10 for realism and 9/10 for reference fidelity. After that review the backrest shadows were softened and two pinpoints below the console were dimmed. Desktop checks included 11 matched views, settings persistence, the three gauge states, loose pillow handling, project audit, flight paths and an offline audio launch. Audio balance, frame delivery and stereo comfort still need a headset check.

For this revision generate Tools/glacier.py and Tools/rotor.py with Blender in background mode before Unreal import. Tools/linen_source.py writes the local Lustre.blend and two loose models. Bake the contact atlas from MeridianSignal.blend after changing the dressing. Tools/velvet.py installs the local overrides. The baked cube probes exclude flying objects. Tools/listen.py is a separate stereo audition using mono fan audio, route distances, gain and approximate filtering. The clip omits rain and plays the aircraft 3 times louder than the modeled levels. The game uses actual audio components with listener-dependent spatialization and attenuation.

## Air traffic

Four aircraft fly independent closed routes. Saffron crosses below eye level after roughly five seconds. Claret is the six-fan passenger shuttle. Pearl crosses higher and Parcel is a low cargo courier. The periods are 49, 57, 41 and 38 seconds respectively. Unreal evaluates movable mesh actors with looping Level Sequences. The four routes were lowered by 27.58 m. Three turns were rerouted around buildings. The sequences have camera cuts disabled. Tools/flyby.py attaches filtered fan loops to Saffron, Parcel and Claret. They fall silent beyond 111, 104 and 115 m respectively. Pearl stays silent. The new native module follows Master and City & rail levels independently of rain. A fresh game launch loaded UnrealEditor-SolenneRoom-Flyby.dll and registered seven sounds. The editor open during the change retains its original module until relaunched. A normal native rebuild with the editor closed can regenerate the standard module manifest. The finish approximates light from the city and a blue passing reflection at MIZU. The room's static reflection probes cannot show moving traffic.

Run Tools/fleet.py in isolated Blender to make Art/Airway/Airway.blend and the four single-material FBXs. Tools/airframe.py imports them and builds M_Airframe. Tools/scene.py calls Tools/airway.py to install the schedules defined in Tools/lanes.py. For an existing level only call install with the editor actor subsystem in a clean, backed-up level, then save that level. Tools/verify_air.py checks all 5,574 transform keys, actor assignments and loop settings in the loaded editor. It also writes Saved/sky_obstacles.json for standalone Tools/lanes.py. Run Tools/check_air.py on Art/Outlook/Outlook.blend to check against both additional meshes. The checks use conservative vehicle radii, architecture bounds and Blender nearest-surface distances at 0.2-second intervals. The smallest sampled margin was 4.24 m to the original buildings, 18.99 m to Outlook geometry and 6.81 m between vehicles across independent phases.

The December 27 desktop run passed the matched views, rain gauge, project audit, settings and route checks. A 30 fps fixed-step game capture showed the gold cab moving across all 60 sampled consecutive frames. The reviewer recommended retaining this density and varying the reflections and lamp brightness, applied in the second capture. The courier turn after the preview ends was widened and verified separately. There is no new headset or packaged performance result.

## Outlook revision

The street stays 236 m below the suite. The residential flanks now sit around 120 to 165 m away, with the gold tower roughly 340 m away. Two additional meshes carry 559 buildings and their advertising, bringing the editor level to 384 actors. Round, faceted and stepped silhouettes overlap across the view. Nearby offices use projected rooms. More distant windows use patterns of occupied bays with different blinds, light levels and groups of floors.

The main colored light sources are animated LED ads. Tools/screens.py drives the graphics and approximates local spill on glazing and metal using the positions in Art/Outlook/sources.json. The reflection breaks at panel boundaries. This is a shader approximation with fixed light colors. The upper edges of selected buildings retain narrow light strips. Tools/velvet.py applies the sign selection, bloom and the optional private cushion set.

For a local rebuild, use an isolated Blender session for Tools/boulevard.py to create Art/Outlook/Outlook.blend, the FBXs and both manifests. Preserve the material slots and UVs. Run Tools/linen_source.py separately when using the purchased set, before baking the contact atlas. Before scene generation, run Tools/flax.py in Unreal with meshes=True, then texture set separately to Color, NormalDX and Roughness, then shaders set to the list Honey, Spice, Sea, Cedar, Ink and Braid. The saved map needs its private packages. To generate a version without them, omit the private steps and regenerate the contact atlas and level with the original cushion set. See SOURCES.md before sharing.

The December 27 review at 16:23 scored 8.3/10 for desktop realism and 9/10 for fidelity. The wet façades still need less even reflections across glass and ledges. The static cubemaps predate the last reduction in gold rib brightness and the final pink and cyan reflections. The audit, settings round trip, eleven matched desktop views and three rain gauge states passed. A separate game test verified pickup, drop and reset of both loose linen cushions. Headset testing is outstanding.

## Dusk revision

The district, street and bridge now sit seven 3.94 m floors higher than Drift. The two foreground towers and their roof fixtures moved up five floors to retain a view of the tops. The main eye, seated interaction boundaries, rain, fog and room remain in place. Floor 68 is the suite identifier. The two offsets live in Tools/layout.py. Regenerate exterior materials and mounted sign placements together when changing them.

Dusk adds the gathered window throw, three fitted backs, glasses, planted galleries and two lift banks. Four installed City Sample room captures are projected inside nearby windows. Selected suites dim, screens change brightness, and lift cabins travel and stop on separate cycles in the material. These are exterior visual effects. The contact atlas now stores visibility in red, warm diffuse transfer in green and cool window transfer in blue. This static approximation stays fixed as lanterns change. The headboard diffuser follows the light controls.

The first Dusk review scored 8/10 for realism and 8.5/10 for reference fidelity. The next pass moved the shaft away from PRISM, dimmed the headboard strip, varied cushion height and compression, added folded reading glasses and changed the elevation. The independent 15:44 review rated the result 9/10 for reference fidelity and 8/10 for realism. Repetition in glazing and office lighting remains visible. The main seated view now cuts off the crown of the gold tower, while the window view retains several rooflines. The live editor matched the placement recipe, with 382 actors and no unsaved packages. The desktop run passed 11 screenshots, settings persistence and the three gauge states. A separate fixed-time storm run passed the gauge checks before the final reflection update and hotel sign adjustment.

## Drift revision

The daybed backs settle onto the upholstered return behind the seat boundary. Vellum replaces the stacked paper meshes with a single paper block per journal and fine page layers in the shader. The glaze has fine iron flecks and a softer reflection. The cabinet lighting uses wider sources and a warm falloff at the base. The cylindrical Exchange uses drainage points along its curved gallery. Adjacent offices vary tenant tint, curtains, roller shade height and depth.

The CrossRain mesh carries 6,144 individual streaks. Tools/driving_rain.py adapts the Tideglass2 gust and front phases with local travel offsets for both windows. The pane samples the front 1.25 seconds later. Glass uses the SolenneRoom film transition with a 0.68 second wetting time constant and 1.93 second drying time constant. The rain gauge tracks the requested density immediately. The wind readout remains decorative. This is a procedural approximation without fluid simulation. Tools/finishes68.py supplies the material variations.

The first Drift desktop review scored 8.5/10 for reference fidelity and 8/10 for realism. A second pass broke up long trails and cushion folds, warmed the page edges and cabinet toe, and varied the facade near the actual outlets. The 15:10 review retained both scores. Facade repetition, the rigidity of the upholstery and the indirect lighting remain the largest visual limitations. All eleven final views, mesh audit, settings round trip and dry, partial and full gauge checks passed. An additional fixed time step review sampled the storm on the first pass. Headset motion, audio and GPU frame times remain unverified.

On December 27 at 14:46:53 Denver time, before Drift was installed, Solenne_2.log recorded a five-second DirectX 12 graphics queue timeout on frame 25543 with Slate and FRDGBuilder::SubmitBufferUploads active. Verdant on December 25 and Tideglass2 on December 26 recorded the same active operations at timeouts on the same NVIDIA driver 621.47. The logs identify the stall location only. No Windows system event or kernel dump was available to establish a cause. The post-reboot level matched the last known good SHA-256. The three recovery desktop runs completed without another logged GPU timeout. The temporary editor cap was restored to its original value.

## Signal revision

The independent review of the 14:03 standalone frames scored the available reference match at 8.5/10 and photorealism at 8/10. Repeated patterns on balcony ledges and droplet spacing remain visible. The gauge check recorded 0, 35 and 72 illuminated samples for dry, partial and full rain. The sample window is approximate.

The weather console has a wind rose, temperatures, rainfall gauge and six-hour pressure history. The gauge reads the room rain setting. Other weather data, the receiver frequency and audio meters are simulated. No live station feed, audio playback or door interaction is implied. The audio system has two nearfield speakers and a separate volume stage. See [audio shelf](Review/View135.png), [daybed instruments](Review/View310.png) and [tower windows](Review/View85.png).

The separate ForecastGlass asset must retain M_Cascade as slot zero. SolenneRoom already drives RainDensity on that slot. Station.ps1 in Tools generates the original display texture on Windows. The Unreal shader flips the vertical coordinate once to match the export convention. Run Tools/VerifyGauge.ps1 against the standard 1536 x 864 set to compare the rendered dry, partial and full meter lengths.

Balcony drains and sunshades now follow the Exchange floors. The stepped hotel has a second window skin and cleaning cradle. Grime and streaks are strongest at joints, seals and runoff points. The apartment pane leaves the middle clearer. See SOURCES.md for the local optional masks. This desktop review cannot establish headset clarity.

## Assets and lighting

See [source inventory](SOURCES.md) and [verified Poly Haven file hashes](Art/Finishes.json). The active suite uses GalleryShell and GalleryLiner with a staggered bookcase, bonsai, audio monitors, indirect light coves and a separate weather console. GalleryLiner fits inside both uprights behind the globe lamp and the vertical slats. Regenerate the contact atlas with bake_signal.py followed by bounce_dusk.py after changing the cabinet. Down and BedRail sit against the rear of the Divan. The original Suite includes its own headboard, which clips through these cushions. The fitted back leaves the full daybed depth clear.

The sky-facing façades use view-dependent, three-pane virtual rooms, roller shades and changing light levels across floors. Near towers also carry physical loggias, service equipment, an atrium and communications masts. The tower glazing does not expose playable interiors. The skyline includes an elliptical gold tower, cylindrical galleries, split crowns, a stepped hotel and freestanding neon wordmarks. Secondary signs are dimmer than the two primary billboards. Rain and room reflections are separate layers on the window.

T_Signal_A and Art/signal.json provide static contact shadows for shelves, room surfaces, cushions, journal, tray and table. To replace them after changing furniture, run Tools/bake_signal.py followed by Tools/bounce_dusk.py from Blender on MeridianSignal.blend and explicitly reimport the atlas as linear. Rebuild the affected materials. Movable pillows are excluded. Superseded atlases and mesh prototypes remain available for rollback.

Two 512-pixel HDR cubemaps in /Game/Solenne/Optics supply the window and table reflections. They approximate parallax within a room-sized box and do not require active capture cameras during play. They cannot update moving pillows, raindrops or lighting changes. Tools/probes.py creates one new asset per call in a clean editor with probe_name and probe_xyz in centimetres. Use unique names, verify both captures, and update the pair in Tools/surfaces.py before replacing them. TC_GlacierView used (-97, -42, 137) and TC_GlacierTray used (-137, -28, 62). For a clean rebuild preserve these two assets, or bootstrap with a neutral cubemap and capture after populating the level.

## Rebuild and resume

[Meridian library](../AssetLibrary/Meridian/README.md) uses Blender 5.3.1. The local Art/Exchange/kit.json is the import manifest. The authoritative scene recipe is Tools/scene.py with seed 462. Enhanced map SHA-256 at review was e1657069e4a3e3f248b4a0b3b9d43306df12d42f31e37e1bd592e0515a4fbffc.

Back up manual edits and close the project before authoring. Never open the same editor while a commandlet is saving assets. Run Tools/layout.py then Tools/BuildEditor.ps1 if native layout or code changed. Run Tools/Author.ps1 with import_kit, import_outlook, import_glacier, import_loges, surfaces, airframe, flyby and scene in order for a fresh import. Existing meshes are skipped. The scene step replaces the generated level. Run Tools/ReviewDesktop.ps1 -Width 1536 -Height 864 for matched views. This variant waits for shader compilation and records the queue in Saved/review.log. A first launch can take several minutes. From the repository root run python AssetLibrary/Meridian/audit.py. Earlier snapshots in Saved are local rollback evidence only.
