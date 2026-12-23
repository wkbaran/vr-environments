# Cook only the completed Tideglass map and its referenced assets.
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$project=Join-Path $root 'Tideglass.uproject'
$editor='D:\Epic Games\Mothergunship\UE_5.8\Engine'
$uat=Join-Path $editor 'Build\BatchFiles\RunUAT.bat'
$map='/Game/Retreat/Maps/L_Tideglass'
if (!(Test-Path -LiteralPath "$root\Review\ready.json") -or !(Test-Path -LiteralPath "$root\Content\Tideglass\SM_Sound.uasset")) {throw 'Build Tideglass in Unreal first.'}
$ready=Get-Content -LiteralPath "$root\Review\ready.json" -Raw | ConvertFrom-Json
if ($ready.level -ne $map -or $ready.revision -ne 2 -or !(Test-Path -LiteralPath "$root\Content\Retreat\Maps\L_Tideglass.umap")) {
    throw 'Run Build Coast and wait for the updated Tideglass level before packaging.'
}
$dest=Join-Path $root 'Release'
$old=$env:UE_SDKS_ROOT
try {
    $shortcut=Join-Path (Split-Path -Parent $root) 'Rain City - AmbientRetreat.lnk'
    if(Test-Path -LiteralPath $shortcut) {
        $legacy=(New-Object -ComObject WScript.Shell).CreateShortcut($shortcut).WorkingDirectory
        $sdk=Join-Path $legacy 'Intermediate\BuildPrereqs\Auto'
        if(Test-Path -LiteralPath $sdk){$env:UE_SDKS_ROOT=$sdk}
    }
    & $uat BuildCookRun "-project=$project" -noP4 -platform=Win64 -clientconfig=Shipping -build -cook "-map=$map" -stage -pak -archive "-archivedirectory=$dest" -nodebuginfo -utf8output -unattended -noeditorbuild -nocompileeditor -nocompile -nocompileuat '-unrealexe=UnrealEditor-Cmd.exe'
    if($LASTEXITCODE -ne 0){throw "Unreal packaging failed with code $LASTEXITCODE"}
    $bin=Join-Path $dest 'Windows\Tideglass.exe'
    if(!(Test-Path -LiteralPath $bin)){throw 'Missing Tideglass launcher'}
    $shortcut=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path (Split-Path -Parent $root) 'Tideglass - Packaged VR.lnk'))
    $shortcut.TargetPath=$bin
    $shortcut.WorkingDirectory=Split-Path -Parent $bin
    $shortcut.Arguments='-vr'
    $shortcut.Save()
} finally { $env:UE_SDKS_ROOT=$old }

