# VR Environments

Build a place Bill can comfortably spend an evening in. Start at the viewer's eyes. Protect the approved view, make the surroundings convincing at arm's length and in motion, and keep the headset responsive.

## Start or resume

- Read the current brief and the world's latest handoff. For a new environment run `python VRWorkflow/inspect_project.py .` from the repository root. For an existing one replace `.` with its project folder. Confirm the actual descriptor, source revision, open map, Play state and launch target. Old images, defaults and build markers are clues. Check the live state.
- Prefer Unreal and Blender MCPs. Verify each required connection read-only. If a connection fails, ask for help before switching to Computer Use for that editor. Continue independent work meanwhile. Use available tools directly, preserve unsaved changes, stop Play before edits and keep one writer per project. Leave Windows security and lock settings alone. Never write directly to OneDrive-managed folders.
- Check both personal and public Desktop folders for duplicates. Keep the source shortcut and icon beside the build. Follow the [desktop delivery guidance](VRWorkflow/release.md#test-the-installed-build).
- Keep each world independently runnable in its own Unreal project. Reuse techniques and licensed inputs. Keep maps, packages, controls, runtime dependencies and settings local. Check the [asset library](AssetLibrary/README.md) before sourcing assets.
- Use Tideglass2 first for recent production lessons, Verdant for natural systems and lighting, and earlier worlds for proven details. See the [worked example](VRWorkflow/tideglass.md) when borrowing. Verify compatibility against the active project. Keep world-specific settings in its [handoff](VRWorkflow/handoff.md).

## From concept to release

For a new world follow the sequence below. For a revision, capture the reported view first, enter at the relevant step and recheck affected dependencies. Keep accepted work intact. Measure from the first playable build and repeat visual review after each major pass.

| Step | Work | Ready to move on when |
| --- | --- | --- |
| 1 | [Read the reference](VRWorkflow/references.md) and agree on the concept | The seated view, atmosphere, motion, exclusions and creative latitude are clear. |
| 2 | [Start the project](VRWorkflow/unreal.md) and [choose a renderer](VRWorkflow/rendering.md) | A true-scale scene starts on the intended seat, with working desktop and OpenXR input and a recorded baseline. |
| 3 | [Block out the whole view](VRWorkflow/distance.md) | Near objects, foreground, middle distance and skyline read from every seat and route. Check scale, gaps and supports before detailing. |
| 4 | [Model and import](VRWorkflow/art.md) with [traceable assets](VRWorkflow/assets.md) | A representative section works in Unreal and can be rebuilt without losing edits. |
| 5 | Light the static scene and [establish natural detail](VRWorkflow/nature.md) | Materials, planting, contact, wear, shadows and reflections hold up close and at normal viewing distance. |
| 6 | Research and prototype the defining motion, e.g. [water](VRWorkflow/water.md) | One complete event reads from the seat through onset, contact, aftermath and recovery. |
| 7 | Connect [weather, light and sound](VRWorkflow/weather.md) | The same event affects nearby surfaces, vegetation and audio with appropriate timing, shelter and decay. |
| 8 | Finish [the occupied space](VRWorkflow/interiors.md) and [player controls](VRWorkflow/controls.md) | The real seat stays clear. Reach, supported movement, props, recentering and saved controls work. |
| 9 | [Profile and optimize](VRWorkflow/performance.md) | Matched measurements identify the cost and the visual tradeoffs. Preserve clarity where the viewer can look or move. |
| 10 | [Review matched views](VRWorkflow/unreal.md#reproducible-captures) against the source and annotations | Inspect actual frames and motion, isolate defects and check each fix for regressions. |
| 10a (optional) | [Ask a subagent for an independent final review](VRWorkflow/references.md#optional-independent-review) | Separate source fidelity and realism grades guide the main agent's next pass. Repeat while useful improvements remain. |
| 11 | [Check in the headset](VRWorkflow/performance.md#what-to-look-for-through-the-lenses) | Both eyes, movement, comfort, sound, long-session stability and frame delivery have evidence or an explicit pending check. |
| 12 | [Package and verify](VRWorkflow/release.md) and [leave a handoff](VRWorkflow/handoff.md) | The launcher resolves to the intended build, results are documented and publication follows the user's scope. |

## Quality and evidence

Follow the [player control standard](VRWorkflow/controls.md) for new worlds and revisions. Separate rain intensity from roof, exterior and runoff volumes. Keep fire state, fire volume, room lighting and lights out independent. Use consistent view, recenter, teleport, glide, pillow and exit controls. Record differences in the world handoff and test saved settings before and after upgrading.

For recurring props, start with the [tested rain, fire and tea settings](VRWorkflow/rain-fire-tea.md). Fit the rain shelter from the furthest eye position, compare live and baked fire at the same screen size, and share one local reflection between speckled porcelain and tea. Exercise lamp, burner, rain and volume controls independently after material changes. Check motion and both side views in the headset.

Before packaging, check free space on the source and staging volumes. Record the verified build path and all shortcut and dashboard targets. Identify superseded releases separately from source, recovery snapshots and Git LFS stores. Get permission before removing anything.

Always upload screenshots for Bill to the **VR Environments** project in ChatGPT before sharing them. Verify each upload and include the uploaded images or links in the reply. Local Windows paths alone are not visible in chat.

For the one or two effects that define the experience, check relevant changes in recent Unreal and Blender releases and study a working example when useful. Test the smallest representative section on the installed versions before adopting a technique or upgrading.

Use full runtime-recommended resolution and 4× MSAA for comparable forward-renderer tests on the current PC VR target. Record actual dimensions, refresh and frame times. Keep any lower-cost launch preset separate. After instability, resume with a short monitored test before sustained VR.

Report what changed, where to review it, what was actually tested and what remains unverified. Distinguish editor captures, offscreen measurements, VR Preview and packaged headset runs. Leave the editor ready for the next review. Promote only transferable findings into these guides.
