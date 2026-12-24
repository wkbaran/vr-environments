# Amayadori · 雨宿り

A timber room sheltered from steady rain. From the daybed, wet leaves fill the lower window and tall trunks fade into blue-green shadow. A warm light through a break in the trees gives the eye somewhere to rest.

## Chosen reference

Use [Aura Flow Ambience · Cozy Bedroom Ambience for Night time Relaxation](https://youtu.be/PxA1NnGunMY) as the primary reference for the interior, light and forest. The [full-size still](https://i.ytimg.com/vi/PxA1NnGunMY/maxresdefault.jpg) shows a broad timber-framed opening with a transom, a small lantern at the left end of the sill and a round paper lamp on a low bookcase beneath shoji screens on the right. Keep the fabrics cool and the room dark enough for the two lights to matter.

The final comparison at 14:43, 14:48 and 14:51 shows a fixed viewpoint with changing streaks against the darker trunks. The [gallery view](../../docs/images/Amayadori.png) keeps the small lantern at left and books and paper lamp at right. It pulls back to include the daybed, tea service and usable window seat. The lighter haze keeps more of the forest visible.

Borrow one detail from the earlier woodland thumbnail 190459. Reveal a sliver of a lit structure through the trees. The room and planting are original. Retire the garden-bedroom plan's corner glazing, courtyard steps, pond and amber table lamp. Keep the forest close to the window.

The muted reference was checked before and after the rain pass at [00:30](https://youtu.be/PxA1NnGunMY?t=30), [02:00](https://youtu.be/PxA1NnGunMY?t=120) and [15:00](https://youtu.be/PxA1NnGunMY?t=900). In all three, rain catches light against dark trunks. Low foliage fills the sill and rises at the sides. The Unreal view still has more exposed stems, lighter gaps between the trunks and subtler streaks. Compare again from the pillow when adjusting those details. Keep sound and glass runoff separate from this exterior rain study.

## Fit the daybed to the real couch

The usable cushion matches the physical dimensions used in Xpedition. Build one continuous upholstered daybed with a low timber base, a slim back outside the cushion, open ends, removable pillows on the left and a loosely folded throw near the right end. Keep one broad area of dark linen quiet. Use compression, rounded piping and a hem below the front edge to make the thickness legible.

| Fixed measurement | Inches | Unreal cm |
| --- | ---: | ---: |
| Length along Y | 76 | 193.04 |
| Clear depth along X | 24 | 60.96 |
| Finished cushion top above the floor | 19.5 | 49.53 |

Measure the cushion alone, clear of loose items. Keep the base, back, pillows and throw separate. Preserve the entire seating surface, including both ends. The larger collision footprint includes the proposed frame. This is the only measured furniture. All other dimensions are adjustable.

Home aligns the center of the real couch with the daybed, facing the forest along +X. Use floor-level tracking at 100 Unreal units per metre. Preserve tracked eye height, yaw-relative head turns and physical lean. The seated and reclined camera heights in [layout.json](layout.json) are for desktop composition. Home must never force a headset to those heights. Check alignment at both ends and at the front edge with the headset worn. Clear the loose pillows from the viewer's head and provide a floor exit in front of each supported position.

## Room and sightlines

The initial room is 5.60 m wide by 4.60 m deep with 2.65 m clear height. Daybed center is 2.74 m from the glass. The 3.95 m main opening has a sill at 64 cm and a head at 228 cm. Add the narrow transom above. Recess the heavy curtains beyond the usable opening. Make a real drainage path at the outer sill.

- **Home and pillow.** Use the main window as the view. Preserve the lantern at the lower left, a wet glossy branch rising on the right and the gap toward the distant building. Move the eye to the left bolster for the reclined view without tilting the tracked horizon.
- **Tea seat.** Place a second backed seat to the right, angled toward the forest, with a low tea table offset to its left. Keep the front and right aisle clear. From this angle the window should reveal a different overlap of leaves and trunks.
- **Shoji wall.** Set books, one open folio, a shallow tea bowl, a plant and the round paper lamp on the right-hand bookcase. Light the screen softly through its paper. Keep the lattice joints fine enough to read when leaning in, and test them for shimmer while turning.
- **Behind the viewer.** Show a believable entry, slippers, a place to hang a coat and restrained timber joinery. Keep the route around the left end of the daybed open.

## Window seat revision

The deep sill and built-in seat take precedence over the original narrow sill. Keep a handled light on the left and the pine on the right. Leave the center clear for the view. The seat looks through a gap in the forest, with ferns and stones at the sides. The floor exit is at (-104.25, -85) cm. The right edge of the coffee table lines up with the daybed cushion at Y 36.52 cm. Keep a 52.5 cm aisle on both sides and route movement around the table.

The matched reference checks at 30 seconds, 2 minutes and 15 minutes informed the warm lantern base, thin ribs, central hoop and two piles of horizontal volumes beside the lamp. The new couch changes the lower silhouette from the pillow. The rain remains finer and the window wider than in the reference.

## Forest and rain

Follow the [planting and acquisition plan](Vegetation.md). Let a few glossy leaves, layered fern fronds and staggered cedar trunks carry the composition. The proposed eave light sits 21 m beyond the window, 7.6 m left of center and 2.7 m above room floor level. Test it through three seats with the glass and trees in place. Keep the building mostly hidden. Do not turn the opening into a bright path.

Try short streaks behind the frame, a sheltered strip below the eave and individual drops landing on leaves. Follow one drop until the leaf sheds it and rebounds. Keep most of the pane optically calm. Use the wet sill and leaf edges for localized highlights. With rain switched off, the streaks stop first and retained drops drain afterward. Plan separate original roof, forest and room ambience controls. Leave music off. Do not reuse the reference soundtrack.

## Build and review

1. When GPU time is available, verify the editor connections and start a separate UE 5.9 project. Reserve `Amayadori.uproject`, `/Game/Amayadori` and `/Game/Amayadori/Maps/L_Amayadori`. Create the map before setting editor and game defaults. Use the [layout](layout.json) for dimensions, camera presets, supported seats and exclusions.
2. Block the daybed, main window, right wall and a narrow strip of forest together. Check one metre of scale, both lamps separately and together, the shoji glow and a fixed-exposure comparison from the composition camera. Verify Home, the pillow and the tea seat before detailing the rest.
3. Trial DX12, SM6, forward shading, 4x MSAA, instanced stereo and OpenXR. Use conventional mesh LODs, stable indirect light and a few deliberate moving highlights. Inspect the lamp silhouette, daybed seams, wood grain, wet leaves and the reverse angle from 15–40 cm where reachable.
4. Adapt the existing locomotion and menu logic with independent input assets. Offer desktop controls, glide, teleport, snap turn, seat cycling, Home, rain, lamps and volume. Keep a valid floor anchor independent of headset lean. Reject the window, furniture and exterior. Check the two daybed exits, the tea-seat aisle, sliding around the bookcase, a tracked lean across a boundary and release while turning.
5. Compare a slow turn toward the wet canopy with rain off and on. Record per-eye input and output dimensions, refresh, screen percentage, median and slow-frame times, missed frames, shader warnings and separate desktop timings. At 75 Hz the interval is 13.33 ms. Aim initially for 10–11 ms of stereo GPU work. Verify both eyes, physical fit and the whole walking route in the headset.
