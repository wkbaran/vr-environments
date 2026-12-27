# Sourcing, preparing and sharing assets

This is a personal project with a limited budget. Start with a free prototype. Prefer assets reusable across multiple worlds, especially scanned natural formations and well-made botanical species. Build custom architecture, fittings and everyday props when that gives a better fit. A personal camera rig or a photogrammetry shoot is unnecessary.

## Check for reusable inputs

Consult the [library instructions](../AssetLibrary/README.md) and [catalog](../AssetLibrary/catalog.json) first. From the repository root run `python AssetLibrary/library.py verify`. Pin each shared source by ID, version and SHA-256. Restore into staging, compare local changes and confirm the destination before import. Keep recoverable originals in the shared cache or a verified mirror. Prove restoration from a clean checkout before retiring an existing LFS source.

## Candidate sources

| Need | Candidate | Check before adopting |
| --- | --- | --- |
| Eroded shoreline | [Coast Rocks 02](https://polyhaven.com/a/coast_rocks_02) | Scale, soil boundary, exposed underside and silhouette at water level |
| Small mossy stones and forest debris | [Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01), [Tree Stump 01](https://polyhaven.com/a/tree_stump_01) | Repeated shapes, distinctive marks, contact with the ground |
| Photogrammetry surface materials | [Rock 057](https://ambientcg.com/view?id=Rock057), [Rock 053](https://ambientcg.com/view?id=Rock053) | Match physical repeat size and geology. A texture alone cannot fix the profile of a cliff. |
| Larger coastal sections | [Nordic Coastal Cliff](https://www.fab.com/listings/7ef2f6e7-5a49-4897-89cd-cb561d708870), [Nordic Beach Boulder](https://www.fab.com/listings/3f7f7603-438d-498d-9418-157efc60219b) | Current license, personal price, downloadable mesh, scale and LODs |
| Species with age variation | [European Black Alder](https://www.fab.com/listings/9de7ce19-5813-42d2-a5f0-5e6447006f72), [Norway Maple](https://www.fab.com/listings/1f65d477-f44e-4ccb-95c1-788c99e33b56) | Species fit, engine support, forward-compatible materials, wind and shadow cost |

Treat these as candidates. Check the actual files, creation method and usage terms. The availability of an 8K map says little about useful detail in the headset. If a free test exposes a specific gap, show the matching view, proposed purchase, total cost, licensing trade-offs and reuse potential. Get explicit approval before purchasing.

## Source to headset

1. Retain the original separately. Begin the manifest below with the retrieval date. Keep receipts and account information private.
2. Inspect the mesh at physical size. Correct orientation, units, pivots, holes, scan artifacts, hard baked shadows, stretched UVs and excess ground. Use simple collision only where needed.
3. For forward rendering, keep silhouette and deep crevices in geometry. Bake high-resolution normals and occlusion to an optimized mesh. Build lower levels of detail and check the transition at actual viewing angles. Evaluate Nanite separately on a compatible rendering path if it solves a measured problem.
4. Verify base color in sRGB, linear masks and roughness, and the expected normal direction. Check protected UV channels, texture streaming and bright edge shimmer. Record import settings, transformations, generator seed and output asset paths.
5. Evaluate one representative assembly under final lighting before duplicating it. Record draw calls, texture residency and the nearest allowed eye position. See [nature](nature.md) and [distance](distance.md).

## Public repository policy

[Poly Haven](https://polyhaven.com/license) and [ambientCG](https://docs.ambientcg.com/license/) publish their assets as CC0. Prefer these when a public checkout should work immediately. Keep provenance even for CC0. Verify third-party inclusions individually.

Review the [Fab license](https://www.fab.com/eula?lang=en) and the specific listing. A free price does not grant public source redistribution. Keep restricted originals and reusable source derivatives, including imports, out of public Git and Git LFS unless the license allows them. Check packaged distribution separately. A private project collaborator and a public repository visitor have different access.

Maintain a project asset manifest. For each dependency list its ID, creator, URL, version, license evidence, source checksum, local destination, import recipe, redistribution status, affected maps and fallback. Provide a licensed local import step or a shareable substitute for restricted content. Follow the [release checks](release.md) before publishing.
