# Launch the verified independent candidate, without changing the default map.
[CmdletBinding()]
param(
    [switch]$VR,
    [ValidateRange(0.8,1.5)][double]$PixelDensity = 1.0,
    [ValidateRange(1280,3840)][int]$Width = 2560,
    [ValidateRange(720,2160)][int]$Height = 1440,
    [switch]$FrameStats,
    [string]$EngineRoot = 'D:\Epic Games\Mothergunship\UE_5.8\Engine'
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath (Split-Path -Parent $PSScriptRoot)).Path
$map='/Game/Retreat/Maps/L_Tideglass_V3'
$marker=Join-Path $root 'Review\V3\ready.json'
if (!(Test-Path -LiteralPath $marker) -or !(Test-Path -LiteralPath "$root\Content\Retreat\Maps\L_Tideglass_V3.umap")) {
    throw 'The new perch has not yet been imported. Run Build Perch or the headless Build task first.'
}
$ready=Get-Content -LiteralPath $marker -Raw | ConvertFrom-Json
if ($ready.revision -ne 3 -or $ready.level -ne $map) {throw 'Invalid candidate readiness marker.'}
$python=Join-Path $EngineRoot 'Binaries\ThirdParty\Python3\Win64\python.exe'
$hash=& $python -c 'import sys;sys.path.insert(0,sys.argv[1]);from perch_fingerprint import fingerprint;print(fingerprint(sys.argv[2]))' $PSScriptRoot $root
if ($LASTEXITCODE -ne 0 -or $hash -ne $ready.source_fingerprint) {throw 'Candidate assets have changed. Rebuild before launching.'}
$exe=Join-Path $EngineRoot 'Binaries\Win64\UnrealEditor.exe'
$project=Join-Path $root 'Tideglass.uproject'
$args="`"$project`" $map -game"
if ($VR) {
    $density=$PixelDensity.ToString([cultureinfo]::InvariantCulture)
    # Applied at startup so OpenXR can choose its initial stereo target size.
    $args+=" -vr `"-ini:Engine:[SystemSettings]:vr.PixelDensity=$density`""
} else {$args+=" -nohmd -windowed -ResX=$Width -ResY=$Height"}
if ($FrameStats) {$args+=' -ExecCmds="stat unit,stat fps"'}
Start-Process -FilePath $exe -ArgumentList $args -WorkingDirectory $root
