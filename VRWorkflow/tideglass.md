# Tideglass2 worked example

This is an optional index for a full checkout. Use the [Tideglass2 project notes](../Tideglass2/README.md) for reproduction. Keep numbers, paths and scene-specific assumptions here. Use the [shared workflow](../AGENTS.md) for a new environment.

## Identify the right scene

Tideglass2 uses UE 5.9 and `/Game/Tideglass2/Maps/L_Tideglass2`. Some local package names still contain TideglassV3. Check the project root as well as the map. The original Tideglass V3 is a separate UE 5.8 project with its own renderer, inputs and generation safeguards. Its older packaging script targets another revision. Never use a donor's rebuild or package command by name alone.

Compare the [overall view at 7:32](https://www.youtube.com/watch?v=QfgOFJ8PJ1s&t=452s) and [homes at 8:12](https://www.youtube.com/watch?v=QfgOFJ8PJ1s&t=492s). The couch occupies the reference camera position. Preserve the original perch, cliff homes on the left and open sea on the right. The editor seat is local `(-183, 11, 135)` cm relative to `(20000, 0, -15000)` cm, yaw 18°, pitch −5°. Use [seat_view.py](../Tideglass2/Tools/seat_view.py). The marked review angle in [look.py](../Tideglass2/Tools/look.py) is a separate camera.

## Find the source of a change

Paths in this table are relative to [Tideglass2/Tools](../Tideglass2/Tools). Inspect top-level execution, project assumptions and dependencies before running any script.

| Question | Starting points | What mattered |
| --- | --- | --- |
| What stays fixed? | `perch_layout.json`, `perch.py`, `soffit.py`, `apply_patina.py` | Pull the roof edge back to reveal the skyline. Preserve the seat and landmark. Reapply wear after furniture, fabric or canopy changes. |
| Why does the architecture feel supported? | `villas.py`, `apply_villas.py`, `slope.py`, `upland.py` | Project lower floors beyond living rooms. Stagger attachments and distance. Trace the tower's stepped lower levels and final buttress into the headland. Keep the shore graded into a broken shelf. |
| Why do bright specks appear? | `Villas.usf`, `villa_finish.py` | Separate finish IDs from interpolated brightness. Filter distant paneling. Check spill below slabs separately from material errors. See [shimmer diagnosis](rendering.md#diagnose-shimmer-and-light-leaks). |
| What makes wet planting convincing? | `rain_garden.py`, `apply_botany.py`, `near_moss.py`, `coastal_rain.py`, `apply_coastal_rain.py` | Rain loading, recoil, wind delay, nearby projection detail and controlled window light. Individual rain streaks keep the view open. |
| How does the surf turn over? | `rollers.py`, `tides.py`, `breakers.py`, `SurfContact.usf` | Keep the crest moving forward. Sharpen the lit lip over the hollow during shoaling. Sample local wave phase 0.25 real seconds earlier for spray, before applying the rate multiplier. Drain after withdrawal. Rebuild anchors and review audio after changing terrain or timing. |
| How does the fire light its surroundings? | `Flame.usf` and the project's TerraceLounge.cpp | Depth clips the flame against opaque logs. Shared flicker rates link the material and local light. Verify embers, adjacent surfaces and the switch from both eyes. |

## What the measurements established

- `compact_coast.py` reduced water vertices from 3,472,657 to 604,500 and canopy vertices from 4,556,688 to 1,632,320 at unchanged triangle counts. Those materials derive their own surface basis. Preserve authored tangents on other assets unless separately validated.
- `tile_shelf.py` and `apply_tiles.py` split the water into 64 meshes with shared edges and padded bounds. A common perch-relative fade keeps both eyes on one surface. `pixel_cost.py` and `surf_lattice.py` are starting points for examining pixel work.
- `bake_cape.py` and `apply_cape_bake.py` retained potentially visible geometry across 49 sampled positions. Seven meshes went from 3,535,166 to 2,437,143 triangles while retaining animated materials. Rebuild when the [visibility assumptions](distance.md#bake-visibility-conservatively) change.
- `profile_coast.py` and `read_coast_profile.py` support matched **single-view** comparisons. The quality test used 3560 × 3560, 4× MSAA and separate horizontal offsets of ±3.2 cm. Compare matching sample counts and actual output sizes. The project launch preset used 70% per dimension and 2× MSAA. Recheck live settings and measure a new world's own full target.
- `profile_next_vr.py` and `read_vr_profile.py` stage one VR Preview and read diagnostics. Match the ticker and engine CSV by session. A timeout or missing sample is inconclusive. Neither these tools nor a desktop capture establishes packaged headset performance.

## Earlier references

For the weather clock, glass, layered sound and illumination on wet receivers, inspect [Verdant's tools](../Verdant/Tools), especially `monsoon.py`, `storm_clock.py`, `rain_film.py`, `storm_audio.py` and `window_spill.py`. Carry over the responses that suit the setting. Earlier references include Amayadori for the [tea service](interiors.md#tea-service), Xpedition for layered skies and stereo testing, and Rain City for familiar scale and usable interiors. Keep each world's assets and runtime independent.
