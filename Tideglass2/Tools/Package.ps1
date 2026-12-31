param([ValidateSet('build','cook','stage','native')][string]$Phase='build',[string]$Engine=$env:UE_ENGINE_ROOT,[string]$StageRoot='',[ValidatePattern('^[A-Za-z0-9_-]+$')][string]$ReleaseName='StormRelease')
$ErrorActionPreference='Stop'
if(!$Engine){ $Engine=Join-Path $env:ProgramFiles 'Epic Games\UE_5.9\Engine' }
if(!$StageRoot){ $StageRoot=Split-Path $Engine }
$proj=(Resolve-Path (Join-Path $PSScriptRoot "..")).Path
if(!(Test-Path -LiteralPath "$proj\Tideglass2.uproject")){throw 'Run from Tideglass2'}

$out="$proj\Saved\$ReleaseName"
New-Item -ItemType Directory -Path $out -Force|Out-Null
$env:TMP=$out
$env:TEMP=$out
if(!$env:UE_SDKS_ROOT){ $env:UE_SDKS_ROOT="$proj\Saved\CompilerSDK" }
$env:UBA_ROOT="$proj\Saved\BuildCache"
$env:uebp_LOCAL_ROOT=Split-Path $engine
$env:uebp_LogFolder="$out\Logs"
$env:uebp_FinalLogFolder=$env:uebp_LogFolder
$env:uebp_EngineSavedFolder="$out\UAT"
if($Phase -eq 'stage'){
 $env:uebp_LogFolder="$out\StageLogs"
 $env:uebp_FinalLogFolder=$env:uebp_LogFolder
 $env:uebp_LOCAL_ROOT=$StageRoot
}
foreach($d in @($env:uebp_LogFolder,$env:uebp_EngineSavedFolder,$env:UBA_ROOT)){New-Item -ItemType Directory -Path $d -Force|Out-Null}
$options=@('-nocompileuat','BuildCookRun',"-project=$proj\Tideglass2.uproject",'-unrealexe=UnrealEditor-Cmd.exe','-nop4','-installed','-unattended','-utf8output','-nocompileeditor','-skipbuildeditor','-targetplatform=Win64','-clientconfig=Shipping','-NoZenAutoLaunch','-NoAnalytics','-map=/Game/Tideglass2/Maps/L_Tideglass2',"-ubtargs=-NoUBA -NoXGE -MaxParallelActions=4",'-additionalcookeroptions=-NoSound -NoHMD -ModelContextProtocolPort=8894 -CoreLimit=16 -SkipZenStore -ddc=Tideglass2Cache -DDC-ForceMemoryCache -NoAnalytics -NoTelemetry -NoCrashDialog -NoCrashReportClient -NoRemoteShaderCompile -NoShaderWorkerDebugInfo')
if($Phase -eq 'stage'){
 $options+=@('-pak','-iostore','-skipcook','-skipbuild','-stage','-package','-archive',"-archivedirectory=$out\Archive")
 & "$engine\Binaries\ThirdParty\DotNet\10.0\win-x64\dotnet.exe" "$env:uebp_LOCAL_ROOT\Engine\Binaries\DotNet\AutomationTool\AutomationTool.dll" @options *> "$out\Stage.log"
}else{
 if($Phase -eq 'native'){$options+=@('-build','-skipcook','-skipstage')}elseif($Phase -eq 'build'){$options+=@('-build','-cook','-skipstage')}else{$options+=@('-skipbuild','-cook','-skipstage')}
 & "$engine\Build\BatchFiles\RunUAT.bat" @options *> "$out\Cook.log"
}
$code=$LASTEXITCODE
Get-Content $(if($Phase -eq 'stage'){"$out\Stage.log"}else{"$out\Cook.log"}) -Tail 14
exit $code
