# Water, surf and submerged views

Follow one crest from open water to the last wet streak on stone. A viewer should be able to tell what caused each change, even when several systems render it.

## Give each stage an input and an aftermath

| Stage | Implementation to try | What to check |
| --- | --- | --- |
| Approach | Cross long swells of different periods. Derive surface displacement, normals and impact timing from consistent phases. | A crest travels toward the right ledge. The horizon stays continuous with no visible tile boundary. |
| Shoaling and break | Vary steepness and speed with depth. Use local geometry or a baked fluid simulation for a rolling lip. | Successive waves break at different points. Small waves miss the higher shelves. |
| Impact | Trigger a broad sheet, heavy falling droplets and finer drifting mist in proportion to exposed face and wave energy. | Spray starts at the reached surface just after contact. Wind affects mist more than the heavy water. |
| Overtopping | Accumulate a thin wet film on the actual reached surfaces. Follow cracks to distinct outlets. | Water clings, splits and falls past an edge. A gap in the stone interrupts a sheet. |
| Retreat | Drain quickly at steep slopes, leave pools in hollows and let roughness recover more slowly. | Runoff continues after the sea drops. No permanent waterfall on a dry ledge. |
| Foam | Add it where water aerates, carry it with the flow, stretch it around obstructions and decay it over time. | Residual foam from a previous wave moves into the next. Avoid a stationary white outline or repeated veins. |

Keep any synchronized impact sounds on the same timeline as the actual contact. Compare the first quiet moment, biggest impact, retreat and loop boundary from both seats.

## Make the crest travel and overturn

Prototype one visible stretch from the actual seat. Watch a fixed rock as the crest passes. A changing height alone can look like water rising and falling in place.

1. Drive displacement, normals, foam, local rock contact and audio from one advancing phase. Use the shelf depth and local exposure to vary how far the crest has developed. After a speed change, retime dependent events and verify them over several cycles.
2. Shape successive cross-sections through gathering, standing up, pitching forward, curling under, landing and spreading. Move the lip horizontally over its base. Use separate geometry where the surface folds over itself. Match position and shading at the joins and vary the break point along the crest.
3. Keep the lip lit and the hollow beneath it darker. A little reverse texture motion inside the curl can suggest recirculation. Keep the body traveling shoreward. Narrow the light-to-dark transition as the crest steepens, then dissolve it at collapse. Reuse existing stage weights and a smooth threshold with a projected pixel-width floor. Limit foam in the hollow. Check for crawling or a drawn line before adding samples or another pass.
4. Trigger the splash from local arrival, with a small adjustable delay. Trace outlets down the actual rock. Verify first contact, spray peak, backwash and delayed drainage frame by frame at a strong and a weak site. See the [coastal example](tideglass.md) for timing and review tools.

## Choose what needs to run live

- Offshore, use broad displacement at a mesh spacing that resolves the swells. Fade toward filtered normals in the distance. Preserve a coherent horizon, wind direction and reflected sky.
- For repeated shoreline impacts, try a few different offline FLIP liquid bakes, each registered to the actual collision surface. Preserve depth near the viewer through mesh sequences, depth layers or sparse particles. A single camera-facing sheet can separate from its anchor in stereo. Measure texture memory and playback bandwidth.
- A pool can use bounded ripples and local disturbances. A stream can use shallow-water simulation or a baked velocity field around submerged obstacles. Reserve full 3D flow for obvious overturning, separation and falling water. Compare with the simpler solution from the real seat.
- Give water bright and dark shapes to reflect. Adjust viewing angle, depth tint and roughness before increasing reflection quality. See [renderer choices](rendering.md). For selective hardware reflections on a compatible path, audit all surfaces sharing the roughness cutoff. Verify ray visibility, compare with screen traces disabled and measure the scene setup and water pass.

## Rebuild dependencies after a shoreline change

Regenerate collision, exposed faces, contact bands, drainage outlets, masks, spray meshes and planting anchors from the new rock geometry. Preserve precision in channels carrying site IDs, positions and flow directions. Confirm that custom unlit water and stone receive any intended lighting changes. Watch for detached streams, popping foam or spray behind an obstruction.

## Looking underwater

For an observation window, separate dry interior glass from the water beyond. Let absorption reduce red light with distance and scattering reduce contrast. Keep one clearly lit foreground object, a softer middle reef and a distant fade. Tie moving caustics to the overhead surface. Use sparse particles, slow kelp, rising bubbles and localized shafts to show depth. Avoid full-screen distortion of the room. Enable underwater camera post-processing only for a viewpoint actually in water. Test both eyes at the window edge and at any air-water crossing.

Further reading includes [Niagara Fluids](https://dev.epicgames.com/documentation/en-us/unreal-engine/fluid-simulation-in-unreal-engine---overview) and [Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine).
