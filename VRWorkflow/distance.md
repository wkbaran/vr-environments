# Distance, windows and parallax

Plan around every place the viewer can reach. A ridge hidden from the pillow may fill the window from the chair. A reflection may reveal an object behind the viewer. Measure the nearest possible eye position and the object's projected size before deciding how much detail survives.

## Map the visible world

1. Mark seated, reclined, standing and teleport positions, the continuous walking routes and room-scale lean beyond the locomotion boundary. Include both eyes and low, oblique views along frames.
2. Trace the view through each opening from the extremes. Build the union of the visible areas with a margin. Check mirrors, reflections, cast shadows, glass and anything that moves into view before cutting hidden geometry.
3. Move sideways. Genuine near geometry should uncover parts of the middle distance. If a roofline, tree or ridge slides with the sky, bring it forward as a separate mesh. Preserve physically correct binocular views even when the opening is narrow.
4. Keep the transition between representations out of obvious sightlines where possible. Test both directions at walking speed. Check for popping, different changes in each eye, texture lag and shadows suddenly disappearing.

Start with four groups in the blockout. Keep the immediate frame clear of the eyes, give the foreground weight, use changing scale and overlap in the middle distance, and leave a readable skyline. Test the silhouette without fog, then restore atmospheric depth.

## Starting bands for a room with a limited walking area

| Nearest approach | Protect | Candidate representation |
| --- | --- | --- |
| 0 to 2 m | Stereo depth, contact, bevels, real thickness and texture scale | Full geometry and physically based materials |
| 2 to 20 m | Individual leaves, roots, wave crests, mullions and visible interiors | Detailed meshes with measured LODs and local animation |
| 20 to 150 m | Crown gaps, major facade depth, ledges, silhouettes and drifting spray | Instances, simpler shaders and selective animation |
| 150 m to 3 km | Terrain overlap, urban mass, skyline openings and atmospheric layers | Merged proxy meshes, hierarchical LODs or view-dependent impostors |
| Beyond | Skyline shape, believable light, cloud depth and motion | Low-cost silhouette meshes and a calibrated HDR panorama where translation is imperceptible |

These are trial ranges. A nearby tree against a bright sky may need more detail than an equally distant shadowed wall. Inspect large mountains and towers separately. A small room rarely needs open-world streaming infrastructure.

## Three exterior recipes

**Mountain valley.** Give the nearest trees distinct trunks and space between crowns. Group mid-distance forest into irregular stands. Keep separate ridge silhouettes with different haze and contrast. A far panorama works once moving between windows no longer reveals a shift.

**Futuristic city.** Detail the closest terrace and visible backs of fittings. Use modular buildings beyond it, with panes grouped by apartment and stretches of unlit facade. Stagger traffic in altitude, cadence and occlusion. Dim the far signs into haze. For green towers, connect planted terraces to drainage, structural support and plausible soil depth.

**Orbit.** Anchor the frame, nearby spacecraft and planet to their intended distances. Keep the distant sky stable under translation. Treat stars as filtered small light sources. Check for seams, twinkling during head turns and excessive bloom. Preserve sky darkness. Slow motion should belong to identifiable bodies or weather.

## Give a city scale without repeating a tower

Keep a gap beside the foreground terrace so the eye can follow the drop to the next district. At the main seat, compare a near balcony, a smaller building in the middle distance and a distant crown through the same gap. Lean sideways to check their relative movement. If the view looks flat, inspect the gap and the distribution of haze before adding more skyline.

Vary the footprint as a tower rises. Offset inhabited lobes, taper the upper floors and recess the garden decks. On smaller buildings vary roof height, planting density and which rooms are occupied. Break up long parallel verticals with short buttresses where a platform actually projects. Keep exposed lift rails distinct from vines and check their full travel.

For a passing vehicle, use floor heights, dark and occupied bays, a bridge and a few readable navigation lights to establish size. Judge the silhouette at the crossing distance. Save railings, duct vanes and panel seams for closer views and fade fine patterns with projected size. Anchor wear in vehicle space. Check the swept volume including vertical motion and wind displacement. Restore normal animation after matched captures.

## Bake visibility conservatively

For an inaccessible, mostly static district, first try producing a smaller mesh from the original geometry. This preserves depth and can keep live material effects. A visibility bake removes unseen surfaces. Lighting bakes and sky captures solve separate problems.

- Sample the reachable volume described above, including turns and transitions. Only dependable opaque surfaces can prove occlusion. Exclude glass, fog, transient foliage and animated silhouettes as blockers. Expand projected bounds for eye separation, gaps between samples, movement and displacement.
- Keep a face if any view could see it or if it contributes to lighting, reflections or shadows. A handful of invisible sample points cannot prove an entire triangle is hidden. Keep uncertain geometry. Preserve UVs, material IDs, normals and live animation inputs.
- Save a reversible derivative, source fingerprint, blockers, camera coverage and counts. Invalidate it when the openings, seats, routes, geometry or motion bounds change. Compare against the uncut scene from extra positions between samples, including the reverse view. Reject holes, missing shadows and visible switches.

## Bake and compare the sky

Hide the room, freeze time and lock exposure and sky lighting across all six cube faces. Preserve the live source, time of day, capture origin and reproducible recipe. Separate nearby cloud banks from the distant sky if motion matters. Inspect edges and poles, especially around bright stars. Check skylight capture distance if a sky shell darkens the interior. Re-bake after changing sun or atmosphere.

Compare before and after from identical seats and side positions, both still and moving. Include two fixed-camera frames several seconds apart to confirm drift. Record the frame-time difference using [the performance protocol](performance.md).
