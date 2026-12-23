# Unattended Tideglass editor entry point; no desktop interaction or OpenXR.
# Close any other Tideglass editor before invoking Build. Probe is read-only.
[CmdletBinding()]
param(
    [ValidateSet('Probe','Build','Verify')][string]$Mode = 'Probe',
    [ValidateSet(2,3)][int]$Revision = 3,
    [string]$EngineRoot = 'D:\Epic Games\Mothergunship\UE_5.8\Engine',
    [switch]$FullEditor,
    [ValidateRange(30,7200)][int]$TimeoutSeconds = 1800
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Split-Path -Parent $PSScriptRoot)).Path
$project = Join-Path $root 'Tideglass.uproject'
if ((Split-Path -Leaf $root) -ne 'Tideglass' -or !(Test-Path -LiteralPath $project)) {
    throw 'This runner is only for the Tideglass project.'
}
if ($Mode -eq 'Build' -and @(Get-Process -Name UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue).Count -gt 0) {
    throw 'Close the running Unreal editor before building to avoid concurrent asset writes.'
}
$bin = Join-Path $EngineRoot 'Binaries\Win64'
$exe = Join-Path $bin 'UnrealEditor-Cmd.exe'
$script = (Join-Path $PSScriptRoot 'headless.py').Replace('\','/')
if (!(Test-Path -LiteralPath $exe) -or !(Test-Path -LiteralPath $script)) {
    throw 'Missing UnrealEditor-Cmd.exe or the headless Python entry point.'
}
$runId = (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0,8)
$run = Join-Path $root "Saved\Headless\$runId"
New-Item -ItemType Directory -Path $run -ErrorAction Stop | Out-Null
$log = Join-Path $run 'editor.log'
$stdout = Join-Path $run 'stdout.txt'
$stderr = Join-Path $run 'stderr.txt'
$resultPath = Join-Path $run 'result.json'
$launch = if ($FullEditor) { "-ExecutePythonScript=`"$script`"" } else { "-run=pythonscript -script=`"$script`"" }
$arguments = "`"$project`" $launch -unattended -NullRHI -NoSplash -NoSound -nohmd -NoP4 -NoCrashDialog -stdout -FullStdOutLogOutput -abslog=`"$log`""
$oldMode = $env:TIDEGLASS_HEADLESS_MODE
$oldRun = $env:TIDEGLASS_HEADLESS_RUN
$oldId = $env:TIDEGLASS_HEADLESS_ID
$oldRevision = $env:TIDEGLASS_HEADLESS_REVISION
try {
    $env:TIDEGLASS_HEADLESS_MODE = $Mode
    $env:TIDEGLASS_HEADLESS_RUN = $run
    $env:TIDEGLASS_HEADLESS_ID = $runId
    $env:TIDEGLASS_HEADLESS_REVISION = "$Revision"
    Write-Host "Tideglass revision $Revision $Mode; logs: $run"
    $process = Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory $bin -WindowStyle Hidden -RedirectStandardOutput $stdout -RedirectStandardError $stderr -PassThru
    if (!$process.WaitForExit($TimeoutSeconds * 1000)) {
        # Do not stop any unrelated editor processes or claim a completed build.
        throw "Unreal is still running after $TimeoutSeconds seconds (PID $($process.Id)). Inspect $run before retrying."
    }
    if ($process.ExitCode -ne 0) {
        throw "Unreal exited with code $($process.ExitCode). See $run"
    }
    # Unreal has previously exited 0 before initializing Python or writing any log.
    # A unique result from this run, not the exit code, proves actual execution.
    if (!(Test-Path -LiteralPath $resultPath -PathType Leaf)) {
        throw "Unreal returned exit 0 without executing the requested Python task. See $run"
    }
    $result = Get-Content -LiteralPath $resultPath -Raw | ConvertFrom-Json
    if ($result.id -ne $runId -or $result.mode -ne $Mode -or $result.status -ne 'ok' -or $result.revision -ne $Revision) {
        throw "Headless task did not complete successfully. See $run"
    }
    Write-Host "Tideglass $Mode succeeded: $resultPath"
    $result
} finally {
    $env:TIDEGLASS_HEADLESS_MODE = $oldMode
    $env:TIDEGLASS_HEADLESS_RUN = $oldRun
    $env:TIDEGLASS_HEADLESS_ID = $oldId
    $env:TIDEGLASS_HEADLESS_REVISION = $oldRevision
}
