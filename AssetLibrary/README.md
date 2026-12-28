# Shared source assets

[Meridian](Meridian/README.md) contains the reusable Solenne mesh library. Its Blender file and manifest can be checked independently of the texture catalog below.

The [catalog](catalog.json) identifies the source files used across the environments. It pins each set to a version, records its license and import settings, and maps it to the worlds that use it. Each Unreal project still owns its imported packages. You can [open a world](../README.md#download-one-environment) without building the cache.

| Set | Used by | Source size | Key |
| --- | --- | --- | --- |
| Upholstery | Rain City, Tideglass, Verdant | 8192 × 8192 | `ambientcg-fabric026-8k@1` |
| Quilted throw | Rain City, Tideglass | 4096 × 4096 | `ambientcg-fabric048-4k@1` |
| Terrazzo floor | Rain City, Tideglass | 4096 × 4096 | `ambientcg-terrazzo003-4k@1` |
| Wood finish | Rain City, Tideglass, Verdant | 4096 × 4096 | `ambientcg-wood067-4k@1` |
| Rough linen | Xpedition, Verdant | 4096 × 4105 | `polyhaven-rough-linen-4k@1` |
| Wool herringbone | Xpedition, Verdant | 4096 × 4181 | `polyhaven-poly-wool-herringbone-4k@1` |
| Black walnut | Xpedition, Verdant | 4096 × 4096 | `polyhaven-black-walnut-veneer-03-4k@1` |
| Metal plate | Xpedition | 4096 × 4096 | `polyhaven-metal-plate-02-4k@1` |
| Carpet | Xpedition | 4096 × 4096 | `polyhaven-dirty-carpet-4k@1` |

Each set has color, normal and roughness maps. Import color as sRGB and the other two as linear data. Keep DirectX normals unchanged and flip green once for OpenGL normals in Unreal. Xpedition resizes the two nonsquare fabrics to 4096 × 4096 at build time. Preserve the original pixels in the cache. See [asset credits](../docs/ASSETS.md) for the source pages.

## Amayadori sources

The [Amayadori inventory](../Amayadori/Planning/Assets.md) adds a mossy rock set, a rock surface, two stumps, a bark color study a small fern extraction and the full Shrub 04 and Fern 02 archives. These eight entries supplement the nine original sets above. The window seat adds `polyhaven-leather-white@1` and `innerscene-bonsai-pine@1` for a total of 19 sets. Four existing materials are also pinned for the room. Use `python Amayadori/Tools/prepare.py --stage` for the archive-aware preparation step. Source files live outside Git.

## Verdant sources

[Verdant](../Verdant/README.md) reuses nine sets. In addition to the five materials above, it uses Rock Moss Set 01, the mossy rock surface, Shrub 04 and Fern 02 from the Amayadori inventory. Run `python AssetLibrary/library.py verify Verdant` first. For the additional wood, upholstery, stone and leaf maps, `python Verdant/Tools/stage_finishes.py` reads the cache and writes twelve derived textures and a recipe to Verdant/Saved/Finishes. See the project handoff for the Unreal import and lighting checks.

## Use a material in a new project

Run commands at the repository or VR workspace root with Python 3.10 or newer. The tool uses only the standard library. Start by checking the available sets and restoring a single one to an ignored staging directory.

```powershell
python AssetLibrary/library.py list
python AssetLibrary/library.py verify polyhaven-rough-linen-4k@1
python AssetLibrary/library.py restore polyhaven-rough-linen-4k@1 --to AssetLibrary/Staging
```

The linen files appear under `AssetLibrary/Staging/Art/Scans`. Inspect them before importing. Pass the folder containing a new project's `.uproject` to `--to` to place files directly in its source layout. Use a world name to restore all of its cataloged materials. For example, `python AssetLibrary/library.py restore Tideglass --to AssetLibrary/Staging/Tideglass` writes twelve PNGs under `AssetSources`. This step restores authoring inputs only. It never runs Unreal, changes a map or reimports a package.

The default cache is `AssetLibrary/Cache/<versioned-ID>/<filename>`. To share it across checkouts, set `VR_ASSET_CACHE` to an absolute folder or network share. Alternatively, put `--cache PATH` before the action. Keep private assets in separate, access-controlled storage. The cache, private area and staging folder are ignored by Git. A Git ignore rule does not disable cloud synchronization.

## Rebuild the cache

For the nine original sets, use a checkout with the relevant LFS files downloaded. A single-world checkout needs only the matching seed command. Rain City and Tideglass use identical source maps, so either one supplies all four shared sets.

```powershell
python AssetLibrary/library.py seed RainCity --project RainCity
python AssetLibrary/library.py seed Xpedition --project Xpedition
python AssetLibrary/library.py verify
```

Use `verify Xpedition` or `verify RainCity` for a partial cache. To read the local object store directly, use `python AssetLibrary/library.py seed Xpedition --lfs .git/lfs/objects` in a standard clone. The catalog pins the repository bytes. A provider download may have different metadata or compression, even if the image looks identical.

With an existing HTTPS mirror that follows the cache layout, use `python AssetLibrary/library.py fetch Xpedition --mirror https://assets.example.org/vr`, substituting the trusted mirror root. The example is illustrative. No hosted mirror is required or provisioned. Only `fetch` uses the network.

The tool skips matching files and stops on any conflict. It checks byte counts and SHA-256 before publishing each file. An interrupted transfer can leave earlier valid files in place. Resolve the conflict separately and repeat the command. Keep local changes backed up. A pointer file in a project usually means Git LFS still needs to pull its contents.

## Register new material or geometry

1. Review the source license and keep a copy of the evidence. Use an independent private store for anything that cannot be redistributed. Arrange a public fallback when required.
2. Run `python AssetLibrary/library.py describe path/to/file1 path/to/file2` on the original files. Review the resulting names, sizes and checksums. Supply a role for each file, such as `NormalDX`, `Roughness` or `Mesh`.
3. Copy the structure of a catalog entry. Give it a stable ID ending in `@1`. Record the source URL and version or retrieval date, creator, license, evidence URL, distribution, origin, physical scale, project-relative source folder and import recipe. Add the key to the consuming world's list and record its map. For changed bytes, create a new version and move only the intended consumers to it.
4. Place the files in the declared folder beneath a staging root. Run `seed ID --project STAGING_ROOT`, then verify and restore to a clean directory. Review scale, orientation, texture channels and the result in Unreal.
5. For a new externally stored dependency, document a working source or mirror and fallback before relying on it. Test from another checkout with an empty cache. Commit only reviewed metadata, tools and permitted project assets. Keep the existing LFS copies until a separate migration has been tested and approved.

Run `python -m unittest discover -s AssetLibrary` for the local integrity tests.
