# Building believable landscapes and vegetation

Begin with a place and a climate. Choose a rock family, dominant wind, drainage direction, salt exposure and a few plant species. Use those decisions to connect mountains, cliffs, water and living things. Repeated unrelated detail quickly becomes obvious during a long seated visit.

## Rock that holds up from the seat

Check ridgelines and slopes for repeated peaks, smooth ramps, identical outcrops and equally spaced notches. Break up the broad profile before adding subdivisions. Epic's [Valley of the Ancient breakdown](https://dev.epicgames.com/documentation/en-us/unreal-engine/valley-of-the-ancient-sample-game-for-unreal-engine) shows how artists selected, modified and assembled real scans.

1. Block the main ridge and negative spaces. Study the skyline in silhouette with fog off. Identify one weathering process, such as surf cutting into the base of fractured volcanic rock.
2. Assemble scanned sections along a common fracture or bedding direction. Carry a seam across several pieces. Expose a fresh face beside a worn ledge, then place smaller fallen pieces where gravity or water could leave them. Avoid identical rotations, scattered loose piles and equally rounded edges.
3. Keep deep fissures and overhangs as geometry. Use scanned normal and roughness variation for shallow grain. Give water a route between shelves. Check grazing reflections, shadow and drainage after changing the shape.
4. For mountains, start with real elevation data where useful and licensed. Shape watersheds, saddles and ridges before adding scree. A heightfield works for a walkable slope. Use separate rock meshes or test Mesh Terrain for caves, undercuts and projecting shelves. Check renderer compatibility early.

## Moss has a boundary and thickness

Combine moisture, shade, sheltered creases and the likelihood of scouring. Leave frequently battered edges exposed. Vary the material from slick dark stone through lichen and thin mats to irregular cushions with fern roots. Dry tips and wet stone should reflect differently. Break the edge of the green patch so a viewer can see where it ends.

| Starting range | Detail worth testing |
| --- | --- |
| Within 3 m | Small raised cushions, tufts and broken edges casting local shadows |
| 3 to 15 m | Irregular relief and selective geometry around profile edges and deep gaps |
| 15 to 50 m | Scanned patches, normals, color variation and roughness tied to exposure |
| Farther | Broad growth patterns that survive filtering and haze |

Use projected size and nearest reachable view to adjust these ranges. If a nearby patch looks muddy despite a large source texture, inspect its actual material, UV coverage, physical repeat, resident mip and grazing angle. Try a close-range layer of rotated triplanar detail from a tileable scan with filtered gradients. Keep the original atlas on separate pieces where its UVs matter. Break repetition with broad world-space variation. Match relief, wet edges and indirect light across neighboring rocks before adding finer blades.

## Grow a forest in layers

- Use the Procedural Vegetation Editor or suitable species assets to create distinct saplings, mature crowns, wind-pruned forms and dead wood. Use Procedural Content Generation (PCG) to decide where they belong. Save the seed, exclusion shapes and manual edits. Generate fixed scenery in the editor.
- Place mature stands around light, slope, water and shelter. Leave irregular gaps. Follow with understory, roots, fallen branches, litter and ground cover. Anchor plants on the final mesh and check for floating stems from below. Preserve paths, view corridors and windows.
- Use real branching and curved leaves near a pane. Check both sides in diffuse light. At distance retain crown mass and gaps against the sky. Compare conventional instanced LODs with a separate Nanite Foliage test only if a deferred path is viable. Profile wind, masked overdraw and shadows independently.

## Cliff planting and trained vines

Use the rock's buried volume to join it to the slope. Align several elongated pieces along a seam, stagger their ends and leave recesses between groups. Check the outer contour against the sky. Regular rows of round moss scans can read as giant leaves. Hide the suspected mesh group to identify it before editing the foliage. Trace the final cliff and stone meshes for planting positions. Cluster fans at exposed cracks, vary their scale and keep breaks beside the waterfall lip.

Test every reduction level before scattering hundreds of copies. Check open or non-manifold edges, very short edges, UV area after half-precision conversion and the tangent and bitangent lengths. Replace bad templates before changing tangent generation across a whole import. Retest after the Unreal import.

Build the large tree from several twisted stems that join, fork and taper into a broad, broken crown. Run roots toward supports and along ledges. Reserve straight continuous spans for structure. Let vines follow a support, wrap it, detach and taper into loose ends. Compare their thickness with the supports and measure their drop in storeys. From below, check the tips against the next inhabited terrace.

Weight a branch and its leaves together where they join. Pin roots and contact points. Carry the same delayed gust through the crown and free vine tips, with less displacement on thick wood. Preserve wind data in the authored UV channels and include the maximum bend in bounds and clearance tests.

## Check the planting in motion

Bring one cluster through calm, a traveling gust, rain impact, rebound and drying. Vary response by exposure and flexibility. Give nearby foliage curved tips, veins, distinct undersides and anchored contact shade. Let wet leaf highlights follow the eye and window spill stop at the slab. Compare occupied and dark rooms at the same exposure. Check the bases of plants for [isolated bright flecks](rendering.md#diagnose-shimmer-and-light-leaks).

Test the cluster from the closest seat, both sides and below in flat light, then under [weather](weather.md). Regenerate planting hits and any [water contacts](water.md) after rock changes. For distant foliage, profile [pixel cost and motion](performance.md) separately before scaling up.
