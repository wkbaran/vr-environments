# Choosing a renderer for PC VR

For a new room on the Beyond 2e, first try UE 5.9, Windows DX12 with Shader Model 6, desktop forward shading, instanced stereo, 4x MSAA and OpenXR. Start with conventional meshes, physically based materials, precomputed indirect light where the room stays fixed, and a few deliberate moving lights. This is a proposed baseline. Verify it in the installed engine before building around it.

## Three separate decisions

- The graphics API connects Unreal to the driver. DX12 can run forward or deferred rendering. Selecting it alone adds no surface detail.
- Forward shading evaluates the material and much of its lighting together as the surface is drawn. Deferred shading first stores surface data such as normals and roughness, then evaluates lighting against that data. Both can display scanned geometry, lit materials, fog and animated effects.
- Anti-aliasing affects what survives motion. MSAA samples geometry coverage within the current frame. It leaves shader shimmer to the material. TAA and TSR reuse earlier frames, which can stabilize fine detail but can also soften a turning view or trail behind droplets. TSR can reconstruct a larger output from a smaller input.

## Establish one view before choosing a path

Build a wall bay with the intended lighting, wet or reflective glass, a small engraved control, upholstery, a moving silhouette and the most demanding patch of exterior. Capture the same slow turn, lean and lateral walk for each candidate. See [performance](performance.md).

| Need | First test | Reason to change course |
| --- | --- | --- |
| Clear frame edges, fine hardware, limited lights | Forward with MSAA. Benchmark at 4×. Compare 2× separately. Filter fine normals and distant highlights. | Geometry is stable but vegetation or lights still sparkle after material filtering. Compare a temporal path. |
| Dense fractured rock or a large forest | Simplified scans with conventional levels of detail (LODs), instancing and shadow cutoffs | A matched deferred DX12 Nanite test retains materially better silhouettes or improves measured frame time. |
| Warm fixed cabin lighting | Bake the indirect contribution. Preserve contact at trim, shelves and seat bases. | Changing light actually needs to illuminate surfaces around corners. Test a local approximation before dynamic GI. |
| Small polished surfaces | Local box or sphere reflection captures. Opt in to higher quality reflections only on surfaces that benefit. | A prominent flat reflector needs moving objects. Try a limited planar reflection and profile the extra view. |
| Water showing the room off screen | Compare captures and a restricted planar pass | Evaluate deferred hardware Lumen reflections without diffuse Lumen GI if the cheaper approaches break under head movement. |

## Configuration and verification

1. Check the project descriptor, enabled plugins, Windows default RHI, targeted shader formats and launcher flags. Verify D3D12 and the actual shader platform in the startup log. A targeted shader format alone does not select the runtime API.
2. For the proposed baseline check `r.ForwardShading=True`, `vr.InstancedStereo=True`, `r.AntiAliasingMethod=3` and `r.MSAACount=4`. Confirm the active values after restart, shader compilation and packaging. Check lightmap UVs and static lighting support before baking.
3. Desktop forward lacks Nanite, Lumen, Virtual Shadow Maps and screen-space reflections. Switching to desktop deferred loses MSAA. Test Nanite independently of Lumen. Epic marks both experimental in XR. Check the active renderer for missing material features, screen-space dependencies and stereo artifacts.
4. Keep existing builds intact. Test engine, rendering path and AA changes separately. Check the [5.9 release notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes?application_version=5.9), [forward renderer guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/forward-shading-renderer-in-unreal-engine) and [XR feature caveats](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-and-lumen-for-xr-in-unreal-engine) when changing versions.

## Diagnose shimmer and light leaks

Reproduce the exact angle at the comparison settings. Freeze time and exposure, repeat a frame for temporal noise, then move slightly. Inspect the image at normal size and in a crop. Toggle one mesh group, light, material output, reflection, shadow or occlusion term at a time. Recheck both eyes after restoring normal settings.

| Symptom | Isolation and repair |
| --- | --- |
| Gold specks near plants, even outside a lit room | Hide the foliage, inspect the surfaces behind it and visualize the finish ID. A categorical ID packed in a UV can vary slightly for tangent generation. At thin MSAA edges, extrapolation followed by per-pixel rounding can select an emissive finish. Split corners at ID boundaries, give all vertices of each triangle one ID and round only that channel at the vertex stage, e.g. through a Customized UV. Preserve continuous light and texture coordinates. |
| Visible light through a floor | Inspect slab thickness, joints, overlapping trim, normals, underside emission and the spill mask separately. Limit spill to receivers within the room's opening and vertical range. Check the room above and below with lights off and on before reducing global brightness. |
| Distant paneling, blinds or thin trim sparkle | Compare projected spacing with the pixel footprint at grazing angles. Fade unresolved detail toward the area-weighted average of the adjacent finishes. Retain the broad pattern and mean brightness. Check saturation and contrast as the viewer moves. |
| A corner differs between eyes | Use the [parallel-view check](performance.md#what-to-look-for-through-the-lenses). Isolate occlusion, highlights, cast shadows and eye-dependent sampling. Confirm changes in the headset. |

Count stray bright pixels in the same crops when useful. Check a control region for lost highlights and a moving sequence for flicker. A lower count caused by dimming the entire scene is a regression.
