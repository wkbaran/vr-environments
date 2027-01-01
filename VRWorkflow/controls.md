# Player controls

Use this as the control standard for new worlds and the checklist for revisions. [Current implementations](#current-implementations) records the differences in existing source. Keep each world independently runnable. Add only controls with a real effect in that world.

## Settings layout

Keep the first page usable from the home seat with either hand. Use the same labels and order on desktop and in VR. If space is tight, put the detailed mix on a Sound page. Keep the main controls visible and the text readable.

| Group | Standard controls in order |
| --- | --- |
| View & movement | View, Recenter view, Snap turn, Glide speed |
| Room & weather | Rain, Rain intensity, Fire, Room lighting, Lights out, then local effects |
| Sound | Master volume, Roof rain, Exterior rain, Eaves & runoff, Fire volume, then named ambience channels |
| Actions | Reset pillows, Reset defaults, Exit, Close |

Reserve **View** for places the player can occupy. Use **Location** for a change of scenery and **Travel** for motion of the world, as in Sidereal. Use local descriptions for destinations, sound sources and optional effects. Keep independent choices independent. For example, a player can watch a full storm, hear only the roof, turn the lamps off and leave a silent fire burning.

## Rain and sound

| Control | What the player changes | What stays put |
| --- | --- | --- |
| Rain | Pause and resume the weather. Resume at the last positive intensity, or 100% on first use. | All mixer settings |
| Rain intensity | 0–100% of the authored storm. Use smooth dragging and 5 percentage point keyboard steps. Zero is dry. A positive adjustment resumes rain. | Master and individual volume sliders |
| Master volume | All audible sources in this world, including moving vehicles and intermittent sounds | The mix balance, weather, lights and animation |
| Roof rain | Overhead impacts on the canopy, roof or shelter | Outdoor rainfall and drainage |
| Exterior rain | Drops on exposed ground, foliage, streets or the surrounding valley | Roof impacts, runoff, dry city ambience and traffic |
| Eaves & runoff | Gutters, drips, drains and downpipes, retaining left/right spatial placement | Roof, exterior rain and unrelated water such as surf |
| Fire volume | Burner hiss, burning wood or crackle, down to silence | Flame, illumination and reflections |

Use one slider per audible rain layer present. If the room has a distinct window recording, add **Window rain**. Route wind, surf, streams, ventilation, city ambience and passing traffic separately when present. Route the distant rain bed to Exterior rain and passing motors to traffic. Preserve directional emitters within their group.

Compute each sound from its original gain × master × its own channel × its source response. For rain the response follows storm intensity, shelter and drainage. For fire it follows the switch. At zero rain, stop new drops, let active drips finish and fade each source once. A dry startup skips this tail. Moving a volume slider while dry must not restart a loop. Crossfade without restarting the storm clock. See [weather timing](weather.md#adjustable-rainfall) and [rain placement](rain-fire-tea.md#wind-and-runoff).

Use 0–100% for master and new audio channels, with 100% equal to the approved mix. Preserve intentionally quieter defaults and existing boost ranges. Mark any gain above 100% explicitly and check combined peaks. Avoid applying master twice. Keep the Windows default device unchanged. Test headset routing and fallback after a disconnect.

## Fire and lighting

- **Fire** switches flames, active glow, firelight, reflected highlights and fire audio together. Keep the burner, stones, guard and other physical parts in place. Switching back on restores the saved fire volume, even when muted. Test the reflection in the guard, glass, teapot and tea. See [baked gas ring](rain-fire-tea.md#baked-gas-ring).
- **Room lighting** adjusts only the controlled fixtures. Scale original light strengths, luminous surfaces, spill and matching reflections together. Use 0% for off and 100% for the approved lighting. Use 5 percentage point steps and allow up to 150% where tested. Preserve existing ranges when updating older worlds. Never multiply the previously adjusted intensity.
- **Lights out** temporarily dims the room and remembers the chosen level. **Lights on** restores it. Moving the room slider exits lights-out mode. Keep the panel readable in darkness. Leave the fire, city, sky and exposure alone unless a world explicitly links them. Document coupled behavior such as Sidereal's nighttime travel and sky changes.
- Keep distinct effects local. Examples include palm motion and cabs, spray and surf, displays and pool ripples, and sky brightness and travel. A vehicle switch should also silence its motor. Muting the motor should leave the vehicle moving.

## Input and comfort

| Action | Original Vive wands | Desktop |
| --- | --- | --- |
| Toggle settings | Menu on either wand | M |
| Select or drag | Point with either hand and hold its trigger | Click or drag. Tab or ↑/↓ moves focus, ←/→ adjusts, Enter or Space activates. |
| Choose a view | Right pad center cycles, bottom returns home | C cycles, Home returns, 1–5 select available views in new worlds |
| Recenter view | Recenter view in the panel | F |
| Teleport | Click and hold the top of the right pad, release over a valid target | Use view selection or grounded movement |
| Glide | Click and hold the left pad off center to steer | WASD |
| Snap turn | Right pad left or right | Q / E |
| Handle loose pillows | With settings closed, hold the trigger to pick up and release to drop | P resets pillows |
| Toggle rain or lights out | Corresponding panel control | R for rain, N for lights out, with settings closed |

Keep grounded teleport available from normal seats. Prefer a dedicated left-pad glide gesture alongside it, with no extra mode selector needed. Honor existing Teleport, Glide and Both preferences. **Glide speed** replaces **PC speed** and applies to desktop and VR glide. Start with Slow, Normal and Brisk at 32, 56 and 86 cm/s, and snap turns of 15°, 30° and 45°. Default to Normal and 30°. A touch or tracking loss must never start movement. If the gliding hand loses tracking during a pad click, wait for release and a fresh tracked click before resuming. Ignore right-pad clicks while the aiming hand is untracked. Keep designated fixed viewpoints fixed and give them a clear way home.

Recenter realigns the selected view. Home selects the primary seat. A fresh session starts at home. Stabilize the panel once opened. Cancel teleport and movement, release props and capture the initiating hand and slider until release or tracking loss. On dashboard entry or focus loss, cancel pending gestures. Require fresh input before resuming. Keep legacy keyboard and grip shortcuts usable without triggering locomotion or choosing a view.

## Saves and acceptance checks

Store preferences per world in its own runtime Saved directory. Save after a short idle interval, on release, on close and on shutdown. Clamp malformed values. Keep the enabled flag, last nonzero level and mixer gains separate. Preserve the user's existing settings on upgrade. When splitting a combined Rain volume, initialize each new rain channel from the old gain once. Keep each emitter's base gain and any legacy boost. A previously muted storm should stay muted. Isolate review settings from the player's file.

Run the following checks on desktop, in VR Preview and in the installed build. Record the result separately for each in the [handoff](handoff.md#verification-and-delivery).

1. Set rain to 60%, roof to 25%, exterior to 0% and runoff to 75%. Solo each layer. With all rain channels muted the storm stays visible. A passing vehicle keeps its own level. Mute master and check the next intermittent sound too.
2. Pause, relaunch dry, then resume. Expect 60% intensity and the same three gains. Repeat by dragging to zero. Verify no phantom splashes, rain burst on load or loss of dry ambience.
3. Set fire volume to 35% and room lighting to 40%. Try all four combinations of Fire and Lights out. Restore the lamps to 40% and fire audio to 35%. Mute only the fire sound. Return to 100% lighting twice and compare against the original view.
4. Try each hand, both slider ends and a mid-drag tracking loss. Open the dashboard while aiming, carrying a pillow or gliding. Check for accidental movement, landing, pickup or a stuck slider on return. Test every view, fixed-position exit, recenter, pillow reset, snap step and speed.
5. Verify saved values after restart. Reset pillows without changing preferences. Reset defaults restores the authored settings and home position. Require a second deliberate action to exit. Let confirmation expire after five seconds, as in Sidereal. Close or dismiss confirmation and verify play resumes.

## Current implementations

This source review covers the local panel, input, movement and audio code on December 30, 2026, with Amayadori and Verdant updated December 31. It describes existing controls, including legacy behavior. Packaged builds may differ. Check the active build before reporting a feature as tested.

| World | Rain and audio controls | Fire and lighting |
| --- | --- | --- |
| Rain City | Rain switch and one combined Rain volume. Fire, Breeze and City volumes. Palm motion and Flying cabs switches. | Firepit changes the visuals and light. Fire audio has its own slider. No room dimmer. |
| Tideglass / Tideglass2 | Rain switch and one combined Rain volume. Fire, Breeze and Surf volumes. Plant motion and Sea spray switches. | Firepit and Fire audio are separate. Tideglass2 adds Light strength, 0–200% in 10 percentage point steps. |
| [Xpedition](../Xpedition/HANDOFF.md#views-and-controls) | Master volume 0-100%. Brown noise, Drive thrum, Airflow / whoosh, Hull creaks, Water and Music 0-200%. Ripples and Music gate their own sounds. No rain. | Room lighting 0-100% and independent Lights out. Displays control instrument screens and spill. No fire. |
| [Amayadori](../Amayadori/README.md#room-settings) | Rain switch, continuous intensity, Master volume, Roof rain, Exterior rain and Eaves & runoff. | Room lighting 0–150%, independent Lights out and a saved Time of day slider (default 18:45). |
| [Verdant](../Verdant/README.md#controls) | Rain switch and continuous intensity. Master volume, Roof rain, Exterior rain, Eaves & runoff and independent Waterfalls. | Room lighting 0–150%, Lights out and three Daylight choices. |
| Solenne / Undercroft | Master, Roof rain, City & rail, Eaves & runoff. Continuous rain drag. City & rail also adjusts exterior rain. | Room lighting up to 150%. |
| [Sidereal](../Sidereal/README.md#controls) | Master volume, Brown noise, Drive thrum, Airflow / whoosh and Hull creaks, each 0–100%. Separate Location and Travel. No rain. | Room lighting and Sky brightness each default to 80%. Lights out dims the sky and slows travel. Adjusting Room lighting ends the fade to night. |
| Rain City 2 | Continuous Rain intensity. Master volume 0-100%. Roof rain, Exterior rain, Eaves & runoff, Fire volume, Breeze, City ambience and Cab motors each allow 0-200%. | Fire switches flame, reflections, light and sound. Room lighting 0-100% and Lights out are independent of fire. |

The separate fire comparison project uses number keys for experiments. Keep those bindings out of the player layout.

### Existing keyboard shortcuts

These keys work with settings closed. Check the world before assigning another number key to a view.

| World | Number keys for sound |
| --- | --- |
| Rain City | 1/2 lower or raise Rain, 3/4 Fire, 5/6 Breeze. City is in the panel. |
| Rain City 2 | 1/2 adjust the three rain channels together, 3/4 Fire volume, 5/6 Breeze. Adjust City ambience and Cab motors separately in the panel. |
| Both Tideglass projects | Same first three pairs, plus 7/8 for Surf. |
| Xpedition | 1/2 Water, 3/4 Drive thrum, 5/6 Airflow, 7/8 Music. M also exposes Brown noise and Hull creaks. F1-F6 select views. F recenters, N toggles the lights and P resets pillows. |
| Amayadori, Verdant and Solenne | 5 for roof, 6 for the exterior or city group, 7 for runoff. Each switches between 25% and 100%. |
| Undercroft | 8 for roof, 6 for City & rail, 7 for runoff. Same 25% and 100% choices. Key 5 selects the railing. |
| Sidereal | 6–9 switch Brown noise, Drive thrum, Airflow / whoosh and Hull creaks between mute and their defaults. |

### Differences to preserve or address

- **Rain City 2** routes the canopy to Roof rain, basin to Exterior rain, and both eave and both drain emitters to Eaves & runoff. Existing Rain and City gains initialize their new channels. F1-F4 select Home, Left sofa, Rail and Right sofa. Hold the side grip and click the same pad vertically for rain on the left wand or fire on the right. Click horizontally on either to adjust breeze. Release both before moving. Rain shortcuts leave muted channels alone unless all three are silent. See the [player guide](../RainCity2/README.md#player-controls).
- **Solenne and Undercroft** use the same mixer index for exterior rain and city transport. Separate those gains while retaining the existing behavior that turning rain off leaves transport audible. Undercroft includes the downpipe in runoff.
- **Original Rain City and both Tideglass projects** use an on/off rain switch and a sound slider. They lack a storm intensity slider. Check audible fire when extinguishing because their audio routing does not gate the fire channel with Firepit.
- **Movement** defaults to Both in Amayadori and Verdant and Teleport in Solenne. Undercroft, Sidereal, Tideglass2, Rain City 2 and Xpedition have dedicated glide and teleport gestures. Undercroft's Railing and Sidereal's Port are fixed views. Preserve these differences in existing saves.
- **Reset and exit** in Verdant, Xpedition, Rain City 2, Tideglass2 and Sidereal restore the view and pillows with defaults and expire exit confirmation after five seconds. In Verdant, Xpedition, Rain City 2, Tideglass2 and Sidereal, Reset pillows or P leaves the view and preferences unchanged.
