# Interiors that feel inhabited

Start with one action. Reading beside a storm, lying down to watch traffic or setting a cup beside a berth establishes furniture height, reach, light and circulation. The exterior should remain compelling when the room lights are dim. The room should still feel usable when the viewer turns away from the view.

## Prototype a connected section

Build a seat or bed edge, a small surface within reach, one wall bay, a corner, a ceiling junction, the window and one functioning light source. Include enough exterior depth to judge the composition. Check seated and reclined sightlines, glare, head clearance, a reachable control and a safe route out. Review this section before repeating modules around the room.

- Ground the bed in a real base. Show where weight compresses pillows, where the duvet bridges a fold and how fabric drops over an edge. Vary seam tension and leave some quiet fabric. Check intersections after moving a pillow.
- Trace each fitting back to a mount. Use return brackets on pulls, a recess behind a grille, a plausible route for conduit and a thin seal around glazing. Inspect corners from the floor and the far end of the wall. Keep ceiling relief shallow unless a mechanism needs the space.
- Let ordinary props imply use. A book under a lamp, a tea tray, slippers or a small playful object can establish more scale than a wall of blinking panels. Keep clear space to set something down. In a sparse room, concentrate the detail into one shelf or corner.
- Give windows enough thickness to read as openings. Show the inside of a deep porthole from the pillow. Make mullions believable from behind and keep their joints clean. Follow [distance](distance.md) for the view through them.

## Finish by material and distance

| Surface | At arm's length | At room scale |
| --- | --- | --- |
| Satin panel and metal pull | Small real bevels, recessed joints, directional brushing and restrained wear at contact | Broad quiet highlight, distinct handle, no sparkling trim |
| Wood and stone | Grain follows joinery, stone has thickness, seams break at plausible cuts | Consistent scale and variation without obvious tiling |
| Linen, wool and leather | Compression, stitch spacing, weave or pores and a soft grazing response | Large gravity-driven folds and a calm silhouette |
| Glass and ceramics | Rim thickness, clean wet edge, localized reflection and a supported base | Clear separation from the background without bright halos |

Try standard lit materials first. Test more elaborate layering such as Substrate on a copy if a glaze, varnish, wet film or fabric sheen is a visible limitation. Verify compatibility, shader compilation, stereo appearance and cost in the selected renderer before changing the project. Preserve smooth surfaces where reflections matter and filter high-frequency normals at distance.

## Tea service

Use the [Amayadori service](../Amayadori/Tools/tea_service.py) as a recurring object and a check on physical scale across worlds. Keep the hollow spout, lid, paired cups, saucers, tray and celadon glaze. Give the tray a stable surface and leave the player's real seat clear. A notebook and pen can make the table feel in use. Reuse the source geometry in each project and keep its materials local.

A translucent green tint with a complete bright ring once made the tea look like a second cup. Give the liquid a level surface, a slight rise where it meets the porcelain and a highlight that travels when the eye moves. In Amayadori, [the material](../Amayadori/Tools/reading_materials.py) tints by optical path length and reflects a [static capture at the tray](../Amayadori/Tools/tea_reflection.py). Check the inner wall, the reflected rim and the surface separately. Recalculate the offsets if you rearrange the cups. Rebuild the tea capture before the window capture after lighting changes. A static capture omits moving hands.

Check both cups from the seat, at a shallow angle, directly above and while leaning 15 to 40 cm away. Keep enough contrast to see the liquid surface without losing the porcelain through the tea. Check both eyes in the headset.

## Light for a long stay

Place light where a real diffuser, reading lamp or opening can explain it. Preserve the dark underside of a shelf, contact at chair feet and subtle bounce onto nearby walls. Bake stable contributions where possible. Avoid paying for a shadowed dynamic light for every visible bulb. Keep controls readable with displays on and off. Check a lit object reflected in the window from the main seat.

Compare a normal seated frame containing furniture and view, a 15 to 40 cm close-up, a low oblique corner and the reverse view. Test a slow head turn across louvers, screens and the skyline. Preserve the qualities already working before extending a change. See [visual preferences](references.md), [art and modeling](art.md) and [rendering](rendering.md).
