# Run only when Tideglass2 is closed. Without -Apply this just captures the current map.
param([Parameter(Mandatory=$true)][ValidatePattern('^[a-zA-Z0-9]+$')][string]$Tag,
      [switch]$Apply,[switch]$RefreshShore,
      [string]$Engine='D:\Epic Games\Mothergunship\UE_5.9\Engine')
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$project=Join-Path $root 'Tideglass2.uproject'
$ue=Join-Path $Engine 'Binaries\Win64\UnrealEditor-Cmd.exe'
if(!(Test-Path $project) -or !(Test-Path $ue)){throw 'Check project and engine paths.'}
if(Test-Path "$root\Review\$Tag"){throw 'Choose an unused tag.'}
$common=@('-unattended','-NoSound','-NoHMD','-NoP4','-NoSplash','-NoCrashDialog','-ddc=Tideglass2Cache','-NoZenAutoLaunch','-ModelContextProtocolPort=8023','-dx12','-RenderOffscreen','-noscreenmessages','-NoTrace')
$env:TEMP=$env:TMP="$root\Saved"
if($Apply){
 $options=@()
 if($RefreshShore){$options+='-RefreshShore'}
 $log="$root\Saved\Apply$Tag.log"
 & $ue $project @common -run=pythonscript "-script=$root\Tools\apply_shore.py" -AllowCommandletRendering "-abslog=$log" @options
 if($LASTEXITCODE -ne 0 -or !(Select-String -Quiet 'SHORE COMPLETE' $log)){throw "Import failed, see $log"}
}
& $ue $project @common -game -windowed -ResX=1600 -ResY=900 -ForceRes -TerraceTest "-abslog=$root\Saved\movement.log"
if($LASTEXITCODE -ne 0 -or !(Select-String -Quiet 'PERCH TEST COMPLETE failures=0' "$root\Saved\movement.log")){throw 'Movement check failed'}
& $ue $project @common -windowed -ResX=1366 -ResY=768 -ForceRes "-ReviewTag=$Tag" "-ExecutePythonScript=$root\Tools\look.py" "-abslog=$root\Saved\$Tag.log"
if($LASTEXITCODE -ne 0){throw 'Capture did not complete'}
python "$root\Tools\verify_coast.py" $Tag
if($LASTEXITCODE -ne 0){throw 'Review verification failed'}
