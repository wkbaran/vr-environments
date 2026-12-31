# Rain City 2

A second visit to the rooftop above Neon Basin. From the red sofas you can follow the elevated road into the valley, watch the rain blow across the open sides or lean over the channel at the rail. [Neo Bangkok 2078](https://www.youtube.com/watch?v=fxTH-zfnW-Y) inspired the original view.

## Run

Use Git LFS for `RainCity2/**` and Unreal Engine 5.9 with the Windows C++ toolchain. Build the TerraceMotion plugin for the editor, then open `RainCity2.uproject`. The two Rain City projects have the same internal map name. Verify the descriptor before saving. The editor and game both start on `/Game/Retreat/Maps/L_RainCity_V2`.

- Use DX12, SM6, forward shading, 4× MSAA and instanced stereo. The Shipping preset uses `-vr -dx12 -NoSplash` with OpenXR. For desktop inspection use `-nohmd -dx12`.
- Open the panel with M or the wand menu. R toggles rain with the panel closed. Its 5% increments affect exposed surfaces, runoff and the mix. Channel volume stays independent.
- Double-click the right pad center from home to reach the rail. The bottom of that pad returns home. Keep the central 193.04 × 60.96 cm seat clear. Its crown is 49.53 cm above the seated tracking origin.
- Look left and right during a gust, down at the catchment, then across the gas ring at the teacups. Toggle the lamps and fire separately.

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

Use separate PowerShell processes for `Tools/Package.ps1 -Phase build` and `Tools/Package.ps1 -Phase stage`. The first builds Win64 Shipping and cooks the map. The second expects the same engine revision, a writable engine root supplied via `-StageRoot` and the completed cook. See the [packaging guide](../VRWorkflow/release.md). Keep the archive, compiler SDK and generated cache out of Git.

## December 30, 2026 release

UE 5.9.0 CL 61469031. The local offscreen suites passed 110 checks. The map audit and Map Check passed. Shipping cooked with three file-cache deprecation warnings and no errors. The package includes the movement actions, terrace weather, baked ring and shared HDR reflection. A bounded desktop launch checked process startup. A packaged headset session at runtime resolution is still needed to judge frame delivery, fine rain and binocular highlights.
