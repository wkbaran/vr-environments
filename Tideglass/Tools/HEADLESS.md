# Unattended Tideglass build

This workflow is scoped to the Tideglass project. It does not require changes to Windows locking, credentials, display, or RainCity.

Run from the Tideglass directory using PowerShell. Close any existing Tideglass editor before building, to avoid concurrent saves to the same map and assets.

```powershell
.\Tools\Headless.ps1 -Mode Probe -TimeoutSeconds 120
.\Tools\Headless.ps1 -Mode Build
.\Tools\Headless.ps1 -Mode Verify
```

`Probe` checks that the editor really starts Python without changing the level. `Build` defaults to creating or updating the separate `L_Tideglass_V3` candidate, imports the HQ coast and original perch sources, saves and reloads the candidate, and checks its mesh/material and audio actor assignments. Revision 2 remains available via `-Revision 2`; only that explicitly selected mode edits the original Tideglass map. `Verify` repeats the level check without rebuilding. Use `-FullEditor` to try the alternate documented `-ExecutePythonScript` launch mode if an initialized commandlet cannot access an editor subsystem. Both modes use the null rendering interface and do not start OpenXR.

Each invocation writes a separate directory under `Saved/Headless`, including its stdout, stderr, Unreal log (if initialized), and a per-run Python `result.json`. A fresh successful result with the matching run ID is required; exit code 0 alone is insufficient. The runner times out rather than falsely reporting completion; if it reports an active PID, inspect that run before retrying.

The headless survey is stored with that run, separate from `Review/scene.json`. It does **not** generate screenshots or prove runtime image quality or VR performance. The explicit **Tideglass - Build Perch** shortcut can create the V3 map and capture six 2560x1440 review views; see [V3.md](V3.md). Previous captures do not validate the new candidate. Do not package or change the default map until V3 is built, visually inspected, and tested on the headset.

## Current status (December 21, 2026)

* Both the documented Python commandlet and full editor launch modes returned exit code 0 in the current automation environment, without producing Unreal logs, stdout, stderr, or a Python success marker. The no-project commandlet probe also exited silently. UnrealPak initialized normally from the same shell. This is an editor startup problem, not a proven Windows-lock limitation; Windows event log access was unavailable for further diagnosis.
* The runner's false-success detection was tested and correctly failed when the editor did not execute the script. PowerShell/Python syntax and standalone verification passed. The live Unreal import, reload, rendering and VR test remain unverified.
* The existing map and saved assets are intact. The V3 independent perch, HQ coast geometry and procedural materials are staged. Both the editor module and shipping executable compile, and source geometry, shader snippets and navigation checks pass.
* Interactive Build Perch succeeded on December 21, 2026 at 14:10 local time: the saved/reloaded candidate map validates 50 actors, all 23 new geometry batches, and 10 audio sources. Five actual Unreal captures were written at 2560x1440. The unattended shell still exits without running Python even on the unlocked desktop; Windows locking alone did not cause the failure.
