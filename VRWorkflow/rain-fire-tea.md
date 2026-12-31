# Rain, fire and tea at arm's length

Use these Rain City 2 settings as a measured starting point for a sheltered seat in UE 5.9. Copy the technique into the destination project. Refit the distances, light directions and enclosure to the new room. The settings below are authoring values except where a player control is named.

Rain City 2 uses the [standard controls](controls.md). Mix Roof rain, Exterior rain and Eaves & runoff independently of Rain intensity. Set Fire volume independently of Fire, Room lighting and Lights out.

## Wind and runoff

[Terrace rain](../RainCity2/Tools/terrace_rain.py) uses centimetres and seconds. Check the view from the couch, both side seats and the furthest permitted standing and leaning positions.

| Control | Starting value | What to check |
| --- | --- | --- |
| Close rain | Three independently seeded sectors of 2,100 crossed ribbons, front, left and right | Turn your head across the seams. Keep the shelter mask in world space and anchor the integrated paths at eye height. |
| Fall speed and exposure | 590–930 cm/s, 19 ms of simulated exposure | About 11–18 cm of travel before variation. Bright, thick 34 ms strokes looked like sleet in the headset. Soften highlights and give slanted strokes enough coverage. |
| Wind | Evaluate the front at time minus 0.00105 × Y minus 0.00018 × X. Layer a 1.43 rad/s pulse and faster eddies over the slow front. The lateral gust term peaks at 334 cm/s. | Integrate velocity along each fall. A gust should reach successive parts of the view, with a visible lull between bursts. Match the direction of sheets, fronds and audio. |
| Shelter | From the main eye at X −205, Z 135, the lip at X 365, Z 399 subtends about 25°. The rail is at X 184. | For a new seat use atan2(edge height − eye height, horizontal distance). Extend and raise the eave together. Keep drips beyond the furthest eye, over a receiver. |
| Impact | Roughly 1 s from the lip to the channel in this scene | Follow a drop all the way into its expanding ring. Limit lateral drift to the trough, avoid the grate and keep the covered deck dry. |
| Player control | Rain starts at 100%. Drag continuously or use 5 percentage point keyboard steps. Toggle to resume the last positive value. | Drive all five local rain materials, runoff, wet surfaces and the rain mix together. Keep channel volume independent. Test 0%, 50%, 100%, off, restore and a restart. |

With the editor closed, use `Tools/Review.ps1 -EaveCheck -RainMotion -Pass StormReview` from RainCity2 for a 16 s desktop sequence. Inspect the couch, sides, roof and channel in motion. Repeat through the lenses to judge streak width and peripheral coverage.

On a live stop, let airborne eave drops land. In Rain City 2 the material uses DrainAge in seconds, with -1 during rain. Fade roof sound over 0.32 s, exterior over 0.65 s and drainage over 1.5 s. Skip the tail on a dry start. Check the muted and dry states independently.

## Baked gas ring

Use a baked temperature volume for a fixed gas burner. Keep a live Niagara Fluids comparison where obstacles or wind must change the solve. For a log fire, fit the flame roots to the fuel and coals instead of wrapping them around a ring.

| Setting | Rain City 2 choice |
| --- | --- |
| Temperature bake | 48 × 48 × 96 cells per frame. 144 frames in a 12 × 12 atlas of volumes, 576 × 576 × 96 G8. Linear grayscale, bilinear filtering, no sRGB, no mips, never stream. About 30.4 MiB before overhead. |
| Playback | Interpolate adjacent frames at 37.5 fps, wrapping the last to the first at 3.84 s. Offset six sectors in phase. Use material time so animation speed is independent of headset refresh. |
| Burner | 16.5 cm diameter, 32 port modulation peaks. Use the local glass layout to bias 64 angular gap samples. Keep blue bases visible between pieces and let broader warm tongues merge inward. Fade out by 14.8 cm. |
| Ray march | Intersect a 27 × 27 × 15 cm box first. Start with 104 steps, span 0.85 and gain 0.75 for this close ring. Recheck banding before reducing steps. Cost rises with visible pixel area and both eyes. |
| On and off | Switch the flame, light, sound, guard and glass highlights and reflected burner on the service together. Night lighting is independent. Keep the user's volume for the next ignition. |

The [shader](../RainCity2/Tools/HearthRing96.ush) needs the burner origin and the gap table from [the installer](../RainCity2/Tools/hearth_ring.py). [Volume import](../RainCity2/Tools/ring_volume.py) checks the DDS payload. The saved material uses the imported volume directly. No live fluid grid or runtime capture is needed.

The local fire lab compared 5,184 whole-frame GPU samples at 1920 × 1080, 4× MSAA, distance fields enabled. Median times in ms were as follows.

| View | Original | Baked ring | Live ring |
| --- | ---: | ---: | ---: |
| Sofa | 4.97 | 4.92 | 5.50 |
| Diagonal | 3.88 | 3.84 | 4.06 |
| Front | 4.12 | 4.16 | 4.42 |

Run-to-run variation exceeded the small differences between the original and baked versions. The 96 bake preserved broad tongues. Profile again in stereo at the intended resolution and look down through the guard over several loops.

## Celadon and sencha

1. Fit one open liquid surface inside each tapered cup. On SM_CeladonR4 the two centers in tray centimetres are (−9.5, 6.3) and (−6.3, −7.6). The level is 7 cm, rising to 7.158 cm at the wall below the 8.35 cm lip. A tall liquid shell or an unbroken bright rim reads as a liner.
2. In [the tea shader](../RainCity2/Tools/sencha.py), intersect the refracted view with the inside wall or foot, whichever comes first. Start with refraction ratio 0.7502, absorption 1 − exp(−0.315 × depth in cm) and normal-incidence reflectance 0.021. Keep the deep center distinct from the thin, brighter edge.
3. [Bake one HDR cube](../RainCity2/Tools/sencha_capture.py) at the midpoint of the two surfaces, 512 pixels per face. Exclude the service, movable props, near rain and switchable emitters. Project into the actual enclosure, including sloped ceilings. Let distant exterior directions approach infinity. Use mip 0.95 for tea and 3.07 for glaze. The viewpoint changes the reflection, but traffic and drops in a static capture cannot animate.
4. Use [Solenne-style speckled celadon](../RainCity2/Tools/celadon.py) with a subtle teal tint on the paired cups, pot body and spout. Give the lid a separate warm copper finish. If the source mesh groups the lid with the porcelain, isolate the lid faces before applying the glaze. For the porcelain, start with roughness 0.37 clamped to 0.29–0.50, 4.13 noise cells/cm and fine throwing rings. Fade small features with pixel footprint. Inspect the dark side as well as the lit rim for crawling flecks.
5. Bind both materials to LampGain and Burner. Refit the light positions and projected rafters for every new room. After geometry or lighting changes, rebuild the cube, both materials and then any dependent window reflections. In Rain City 2 run `Tools/Capture.ps1 -Step sencha_capture` followed by `Tools/Capture.ps1 -Step sencha` with the editor closed.

Use `Tools/Review.ps1 -TeaCheck -Pass TeaReview` for a fresh set of seated, low, overhead and offset views. Dim the lamps and turn the fire off separately. Lean across each cup in VR to confirm the highlight travels, the tea stays level and the wall remains visible.
