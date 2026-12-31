# Weather at the window and beyond

A storm can feel enormous while the room stays dry, still and comfortable. Pick a wind direction, rain intensity and recent weather history. Share them across glass, trees, runoff, clouds, the water surface and any existing ambience. Give each system its own delay.

## Make one pane work first

1. Build a frame with a real reveal, seals, an exterior sill and a drain. Place water on the exposed surface. Use pane-local coordinates with physical scale so drops stay attached when the head moves. Check the local downward direction on sloping or curved panes.
2. Begin with tiny beads of varied sizes. Feed a larger bead until it depins, merges with another and follows a slightly uneven path. Leave a narrowing wet trail that changes how later drops travel. Accumulate water along the bottom edge. Allow sheltered areas under an eave to stay clearer.
3. Combine foreground drop normals with restrained distortion, a reflected lamp and a distant exterior highlight. Check what the actual renderer can sample. If refraction breaks at the pane edge or differs between eyes, simplify it and keep the specular cue. Excessive distortion makes the entire view swim.
4. Use a persistent mask, an authored looping sequence or a local simulation according to viewing distance. Offset onset and progression across panes. Retain sharp details at arm's length. Reduce subpixel highlights before they crawl. Check translucent overdraw on the widest window.
5. Watch the same drop against a leaf, a dark frame and a bright sign. Lean, turn and look along the pane. The room, bead and skyline should stay at three separate depths. Check that rain cannot leak through the roof, cross the eyes or vanish simultaneously across every pane.

## Weather beyond the glass

| Layer | Direction |
| --- | --- |
| Near | Short local rain streaks, splash at a sill, drips from the roof and rings in puddles. Mask the sheltered volume. |
| Garden | Vary runoff by leaf size, give branches an uneven response, darken porous stone and preserve wet highlights. |
| Valley | Set mist between ridges and low along streams. Keep the first treeline legible. Use localized fog before paying for full-volume shafts. |
| City | Preserve a few illuminated edges and moving vehicles through haze. Keep reflected signage dim enough to see through it. |
| Horizon | Compare live clouds with layered HDR bakes. Match exposure, sun direction and drift to nearer wind cues. See [distance](distance.md). |

## Connect a drop to its impact

Use individual, short, wind-sheared streaks distributed irregularly across depth. Skip broad rain curtains by default. Keep one stable seed across a streak's vertices. Align it with velocity and fade it before respawn. Test roof shelter and side openings in the actual wind direction, including the edge of the playable space.

Trace runoff from the real catchment. Grow a hanging bead, release it along a falling path, then start a small splash or spreading ring at the hit point on a suitable surface. Align the ring to the receiver. Leave a short trail and fade the remnant. Recompute hits when awnings, foliage or paving move. Check for dry rings, drips in midair and waterfalls from narrow lips.

## Adjustable rainfall

For an open terrace, use [Rain City 2’s wind, runoff and exposure settings](rain-fire-tea.md#wind-and-runoff). Follow a gust through both side views and a drip from roof to catchment while leaning at the rail. The seated view alone missed both failures.

For a rain slider, use the approved storm as 100%. At lower intensities keep individual drops legible. Select fewer streaks, glass beads and runoff sources using stable per-drop or per-lane values. Keep the clock running when the setting changes. Use one decision for a roof drop, its impact spray and its ring, so a splash always has a source.

Give roof impacts, exterior rain and eaves or runoff their own [sound controls](controls.md#rain-and-sound) when present. Keep dry ambience, wind, passing engines, surf and fire on separate channels. To test the routing, mute just the exterior rain and listen for roof impacts, drains and passing vehicles.

Drive the rain mix with the same intensity setting, leaving the player's master and channel gains intact. At zero, hold the last wet density while stopping new rainfall. Let existing streaks finish first, then eaves and glass. A saved dry launch starts after drainage. Test a low setting, full rain, a partial storm stopped halfway and a return to the remembered level.

## Give a storm depth

Use one clock and several response times. Compare two fixed views a few seconds apart, then watch from the seat through a whole gust.

- Give gusts a travel direction and vary the response of heavy branches, free tips, streaks and spray. Use local position and shelter to stagger the motion. See [planting](nature.md).
- Move cloud layers at different rates and let cloud cover gently modulate exterior light. Use a fixed exposure for comparison. Check for lighting pulses, visible tiling and sky bands. Isolate the cloud field, fog and final color pass in turn. Blend neighboring density samples and soften layer boundaries before adding noise. Keep the skyline readable.
- Give exposed leaves a broken sheen. Let bark, rock and concrete darken in patches. Carry wet reflections across roofs and terrace paving. Sheltered areas should respond less. Stop new drops first, then watch runoff and wet highlights subside. Repeat at a partial slider setting.
- At a waterfall, vary the pool lip and the amount of water crossing each section together. Separate ribbons around protruding stones, reconnect them in places and put spray where the flow strikes. Inspect from the side for gaps between the pool, falling sheet and impact.

## Timing and comfort

- Layer distant weather, nearby foliage, roof impacts and runoff by position. Crossfade loops of different lengths. Preserve a quiet interior and use shelter to change the mix. Turn away, move between seats and listen for abrupt changes, clipping and directional errors.
- For optional lightning, favor restrained illumination of cloud interiors. Keep flashes infrequent and independently switchable. Avoid forced exposure swings in the dark room. If thunder is present, use a plausible delay for the apparent distance.
- Review a quiet interval, a strong gust, a transition and a full loop. Look for recurring streaks, identical panes, abrupt fog edges and motion synchronized across unrelated layers. Check the same views at the target headset rate with rain on and off.

See also [water](water.md), [interior lighting](interiors.md) and [performance checks](performance.md).

## Rain on thick glass

Apply water to the exposed face only. On a two-sided pane, two overlapping droplet masks can turn the center of a drop opaque. Leave a transparent core, concentrate the highlight on one rim and limit distortion to the wet profile. Fade detail smaller than a pixel. Check a bright sign and open sky up close, then return to the seated view. Compare dry, partial and full rain from the same camera. Check both eyes and frame time before increasing refraction.
