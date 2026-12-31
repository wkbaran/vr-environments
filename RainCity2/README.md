# Rain City 2

A second visit to the rooftop above Neon Basin. From the red sofas you can follow the elevated road into the valley, watch the rain blow across the open sides or lean over the channel at the rail. [Neo Bangkok 2078](https://www.youtube.com/watch?v=fxTH-zfnW-Y) inspired the original view.

## Run

Use Git LFS for `RainCity2/**` and Unreal Engine 5.9 with the Windows C++ toolchain. Build the TerraceMotion plugin for the editor, then open `RainCity2.uproject`. The two Rain City projects have the same internal map name. Verify the descriptor before saving. The editor and game both start on `/Game/Retreat/Maps/L_RainCity_V2`.

- Use DX12, SM6, forward shading, 4× MSAA and instanced stereo. The Shipping preset uses `-vr -dx12 -NoSplash` with OpenXR. For desktop inspection use `-nohmd -dx12`.
- Double-click the right pad center from home to reach the rail. The bottom of that pad returns home. Keep the central 193.04 × 60.96 cm seat clear. Its crown is 49.53 cm above the seated tracking origin.
- Look left and right during a gust, down at the catchment, then across the gas ring at the teacups. Toggle the lamps and fire separately.

## Player controls

- F1–F4 select Home, Left sofa, Rail and Right sofa. C cycles, Home returns, F recenters the selected view and P resets the pillows. Right pad up aims teleport, sides turn, center cycles and bottom returns home. Hold the left pad off center to glide.
- Press M or Menu on either wand. Click or point and hold the trigger to drag. On desktop use Tab or Up/Down to focus, Left/Right to adjust and Enter or Space to activate. Release held controls after closing.
- Drag Rain intensity from dry to 100% or use 5 percentage point keyboard steps. R pauses or resumes the last positive level. For silent rain, mute all three rain channels while leaving Rain on.
- Master volume ranges from 0-100%. The seven sound channels run from 0-200% in 5 percentage point steps. The center mark is the original mix. Roof rain controls the canopy, Exterior rain the basin and Eaves & runoff both sides of the shelter. City ambience and Cab motors are independent. Flying cabs also switches their motors. Palm motion leaves Breeze alone.
- With settings closed, 1/2 adjust all audible rain layers, 3/4 Fire volume and 5/6 Breeze by 10 percentage points. If all rain layers are muted, raising the group brings all three back. Hold the side grip and click the same pad vertically for rain on the left or fire on the right. Click horizontally on either for Breeze. Release both before moving.
- Fire switches flame, light, reflections and gas sound together. Set Fire volume to zero for a silent flame. Room lighting adjusts the lamps from 0-100%. N or Lights out remembers their brightness. Moving the slider relights them at the new level. The fire and skyline stay independent.
- Reset pillows leaves the mix and position alone. Reset defaults also restores the original settings and returns home. Confirm Exit within five seconds or select Close to resume.
- Each game saves its own preferences. On upgrade, the three rain channels inherit the old Rain volume and both city channels inherit City. A dry or muted save stays that way. The new values take precedence once saved. See the [shared control checks](../VRWorkflow/controls.md#saves-and-acceptance-checks).

## Authoring and checks

The saved map and imported packages run without Blender or the other worlds. The original sateen throws are used on all three couches. The private linen experiment is excluded. Legacy import paths are anonymized. For reimport, select the appropriate source locally. See [asset credits](../docs/ASSETS.md).

[Rain, fire and tea](../VRWorkflow/rain-fire-tea.md) documents the shader settings and review cameras. This release includes the focused effect builders, audio and prop generators, imported assets and the baked temperature DDS. The historical city build stages and the separate Niagara comparison project are outside this release. Regenerating a city from scratch is unnecessary.

Run PowerShell from this project. Adjust the UE installation paths in the scripts for your machine. Close the project before running an editor script. Use a new pass name on each run.

```powershell
./Tools/BuildEditor.ps1
./Tools/Capture.ps1 -Step audit
./Tools/Verify.ps1 -Pass LocalChecks
./Tools/Review.ps1 -Pass Seated
./Tools/Review.ps1 -TeaCheck -Pass Celadon
./Tools/Review.ps1 -EaveCheck -Pass Shelter
```

To refresh just the eave material, run `./Tools/Capture.ps1 -Step runoff_control` with the editor closed, then repeat the audit. The optional `-ReleaseName` parameter selects the output folder under Saved. Use the same name for both phases.

Use separate PowerShell processes for `Tools/Package.ps1 -Phase build` and `Tools/Package.ps1 -Phase stage`. The first builds Win64 Shipping and cooks the map. The second expects the same engine revision, a writable engine root supplied via `-StageRoot` and the completed cook. See the [packaging guide](../VRWorkflow/release.md). Keep the archive, compiler SDK and generated cache out of Git.

## December 30, 2026 release

UE 5.9.0 CL 61469031. The local offscreen suites passed 164 checks including settings migration, independent audio, interrupted gestures and simulated device changes. The map audit and Map Check passed. Shipping cooked with three file-cache deprecation warnings and no errors. The package includes the movement actions, terrace weather, baked ring and shared HDR reflection. A bounded desktop launch checked process startup. A packaged headset session at runtime resolution is still needed to judge frame delivery, fine rain and binocular highlights.
