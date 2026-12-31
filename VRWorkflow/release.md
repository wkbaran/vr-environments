# Package, verify and deliver a VR world

Keep the last working release until its replacement passes review. Use a separate, versioned local staging directory outside the source tree and synced folders. Resolve current paths from the actual workspace. A previous shortcut, successful cook or file timestamp alone cannot identify a release.

## Prepare the build

Check free space before compiling. Keep one confirmed launch directory per world and record which earlier release still serves as rollback. After acceptance, list obsolete staging copies and caches with measured sizes for approval. Preserve source, AutoSDKs, recovery files and Git/LFS data. Check both desktop folders and the dashboard manifest before retiring a build.

If UBA initialization stops at the first space in the project path, check nested UBT arguments. Rain City 2 uses the UBA_ROOT environment variable without repeating the path in an unquoted -UBARootDir argument. For a local install without debug symbols, retain the PDB with the archived binary and hash every installed file against the archive.

1. Record the source revision or local snapshot, pending edits, project, engine, native modules, target platform and selected launch preset. Reconcile the editor map, `GameDefaultMap`, explicit cook list, game mode and any command-line overrides. Check the current saved level and dependencies.
2. Verify the runtime renderer, OpenXR plugin, input and settings paths. Check inherited shader formats. For a deliberate Windows SM6-only target, remove unwanted inherited DX11 and DX12 SM5 entries and confirm the resulting shader archive. Keep alternate targets when needed and test them separately.
3. Rebuild changed native code for the intended target. An editor session can still have the old binary loaded. Package Win64 Shipping with the project's verified BuildCookRun recipe. Keep build, cook, staging and archive logs. Record the exact command with private values removed.

## Inspect the archive

- Read the whole cook log after shader compilation finishes. Check failed materials, default material substitutions, missing packages, tangent warnings and plugin errors even on a successful exit.
- Inspect both pak and IoStore inventories, for example with `UnrealPak.exe "<container>.utoc" -List` on UE 5.9. Check the startup map and walk its dependencies. Explicitly check assets loaded by name such as input actions, controllers, menu materials, sounds and effect data. Test local runtime paths without access to donor projects.
- Verify executable, libraries, Engine/Config staging marker, internationalization data and content containers as a set. Compare installed files with the archive by relative path, size and hash. Check for stale files mixed into the destination.

## Projects with restricted sources

Build the licensed local edition from a saved snapshot first. For Git, generate a second map in an independent copy with the restricted imports absent. Rebuild materials that refer to pack textures, including room captures and grunge masks. Replace missing furnishings and rebuild map-bound sequences together. Removing the asset folders alone leaves broken references. Open the export from a fresh checkout and compare a seated view. Label screenshots by edition.

## Test the installed build

1. Launch the installed bootstrap executable from the intended working directory with the project's VR and RHI arguments, e.g. `-vr -dx12` for a DX12 VR build. Avoid competing SteamVR clients. Check the actual map, seat, sound, controls and preset. Preserve global runtime settings.
2. Report separately whether the process started, rendered a frame and delivered a stable stereo session. A headless smoke test, timed wait or editor-only camera tour cannot prove Shipping rendered. Check the target's build guards. Repeat the [headset review](performance.md#what-to-look-for-through-the-lenses) and settings persistence in the package when available. Document any pending physical checks.
3. For the requested desktop launcher, use a distinct name, stable icon, absolute installed target, working directory and verified arguments. Resolve the actual Desktop and inspect the saved shortcut. If it is OneDrive-managed, keep the launcher beside the release. Where the local shared Desktop is writable and appropriate, a copy there also appears on the Windows desktop. Never write to the synced folder. Preserve the prior launcher until the replacement is verified.

For a synced desktop, supply a local installer that verifies the build, checks both desktop folders for duplicates and leaves existing links intact. Test the installer against temporary folders.

## Troubleshoot only the failing stage

| Symptom | Check |
| --- | --- |
| Installed engine looks for a missing project editor target | Verify project type, module build and installed engine. Where appropriate specify `-unrealexe=UnrealEditor-Cmd.exe` for the cook. |
| AutomationTool or build accelerator cannot write | Check writable TEMP, TMP, `UEBP_LogFolder`, AutomationTool saved files, `UBA_ROOT` and cache paths. Avoid exclamation marks in paths passed through batch delayed expansion. |
| Zen is unavailable | For an intentional file-based cook, test `-SkipZenStore` in additional cooker options and `-NoZenAutoLaunch` on BuildCookRun with a writable local cache. Verify the actual cook output. |
| Access denied writing `StagedBuild_<Project>.ini` | Check Engine/Intermediate/Build/BuildCookRun. Use writable matching staging tools. Preserve the completed cook and any Zen data. Reuse `-skipbuild` or `-skipcook` only after checking revision, platform, configuration and outputs match. |
| Package exits on startup | Check dependencies and the selected ICU preset. A writable engine copy must retain the preset directory. An English source tree may use `Internationalization/English/icudt78l` and stage `Internationalization/icudt78l`. Verify the actual engine version and pak. |

### Check for false passes in automated captures

A fast frame-count test can finish with a working menu over a black world. Save a known camera view, check scene pixels outside the menu and exercise a visible control at several values. For a repeat, isolate the user settings and cap the desktop test frame rate to allow time for startup. Keep that limit out of the VR preset. Prefer a scene-ready condition with a timeout for new tests. Record startup flags and distinguish a capped review from a headset performance measurement.

## Document and publish within scope

Complete the [handoff](handoff.md). For a new world, update the root README with a current seated screenshot showing both room and view, source link, folder and [single-world setup](../README.md#download-one-environment). Keep packaged builds in release storage. Treat local delivery, commit and publication as separate actions. Publish only when authorized.

- Review the exact staged files, licenses, secrets, personal paths and LFS objects. Version code, configuration, generators, documentation and manifests in Git. Use LFS for redistributable maps, Unreal packages, Blender sources and necessary binaries. Exclude private assets, receipts, caches, Saved, Intermediate, generated binaries and builds. Check binary churn and storage usage. See [asset policy](assets.md#public-repository-policy).
- Verify checkout, reviewed revision, remote URL, target branch and author and committer addresses on outgoing commits. For GitHub GH007, use the account's verified no-reply address and review affected unpublished commits with the user. Preserve privacy settings and published history.
- If providing a publishing helper, print the destination and revision, validate dependencies and support a read-only `--check`. A downloaded copy's `%~dp0` points to its own folder. Test outside the workspace.
- Upload required LFS objects, push the reviewed commit without force and verify the remote branch hash. Test a fresh sparse checkout with the world's LFS filter and documented [asset restoration](assets.md). Report preflight, publication and clean restoration separately.
