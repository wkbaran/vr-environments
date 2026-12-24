# Water, surf and submerged views

Follow one crest from open water to the last wet streak on stone. A viewer should be able to tell what caused each change, even when several systems render it. In Tideglass, drainage continuing after the wave withdrew was especially convincing. Preserve that delay.

## Give each stage an input and an aftermath

| Stage | Implementation to try | What to check |
| --- | --- | --- |
| Approach | Cross long swells of different periods. Derive surface displacement, normals and impact timing from consistent phases. | A crest travels toward the right ledge. The horizon stays continuous with no visible tile boundary. |
| Shoaling and break | Vary steepness and speed with depth. Use local geometry or a baked fluid simulation for a rolling lip. | Successive waves break at different points. Small waves miss the higher shelves. |
| Impact | Trigger a broad sheet, heavy falling droplets and finer drifting mist in proportion to exposed face and wave energy. | Spray originates on contact. Wind affects mist more than the heavy water. |
| Overtopping | Accumulate a thin wet film on the actual reached surfaces. Follow cracks to distinct outlets. | Water clings, splits and falls past an edge. A gap in the stone interrupts a sheet. |
| Retreat | Drain quickly at steep slopes, leave pools in hollows and let roughness recover more slowly. | Runoff continues after the sea drops. No permanent waterfall on a dry ledge. |
| Foam | Add it where water aerates, carry it with the flow, stretch it around obstructions and decay it over time. | Residual foam from a previous wave moves into the next. Avoid a stationary white outline or repeated veins. |

Keep any synchronized impact sounds on the same timeline as the actual contact. Compare the first quiet moment, biggest impact, retreat and loop boundary from both seats.

## Choose what needs to run live

- Offshore, use broad displacement at a mesh spacing that resolves the swells. Fade toward filtered normals in the distance. Preserve a coherent horizon, wind direction and reflected sky.
- For repeated shoreline impacts, try a few different offline FLIP liquid bakes, each registered to the actual collision surface. Preserve depth near the viewer through mesh sequences, depth layers or sparse particles. A single camera-facing sheet can separate from its anchor in stereo. Measure texture memory and playback bandwidth.
- A pool can use bounded ripples and local disturbances. A stream can use shallow-water simulation or a baked velocity field around submerged obstacles. Reserve full 3D flow for obvious overturning, separation and falling water. Compare with the simpler solution from the real seat.
- Give water bright and dark shapes to reflect. Adjust viewing angle, depth tint and roughness before increasing reflection quality. See [renderer choices](rendering.md). Xpedition's selective hardware reflection setup belongs to its deferred path. Changing a clear coat elsewhere can make it eligible for the same trace cutoff.

## Tideglass dependency check

Use [the existing source map](tideglass.md) before rebuilding. The original coast includes custom Unlit materials with simulated sky, cliff shading and wetness. Changing lighting alone may leave those surfaces unaffected. Test a lit scan beside the baseline at the same exposure.

The nearest rock has two impact arcs at sites 0 and 1. If its shape changes, update collision and raycast bands, outlets, island transforms, displacement, foam masks, vegetation anchors and the spray mesh together. Preserve source data and rerun the generator checks. Watch weak and strong crests over a complete cycle and look for detached streams between the sampled frames.

## Looking underwater

For an observation window, separate dry interior glass from the water beyond. Let absorption reduce red light with distance and scattering reduce contrast. Keep one clearly lit foreground object, a softer middle reef and a distant fade. Tie moving caustics to the overhead surface. Use sparse particles, slow kelp, rising bubbles and localized shafts to show depth. Avoid full-screen distortion of the room. Enable underwater camera post-processing only for a viewpoint actually in water. Test both eyes at the window edge and at any air-water crossing.

Further reading includes [Niagara Fluids](https://dev.epicgames.com/documentation/en-us/unreal-engine/fluid-simulation-in-unreal-engine---overview) and [Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine).
