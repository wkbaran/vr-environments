# Run with Undercroft closed. Use a local AutoSDK root containing HostWin64.
param([switch]$OpenEditor,[string]$SdkRoot=$env:UE_SDKS_ROOT,
      [string]$Engine='D:\Epic Games\Mothergunship\UE_5.9\Engine')
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$oldSdk=$env:UE_SDKS_ROOT
$oldUba=$env:UBA_ROOT
try {
 if(!$SdkRoot) {
  $legacyLink=Join-Path (Split-Path $root) 'Rain City - AmbientRetreat.lnk'
  if(Test-Path -LiteralPath $legacyLink) {
   $legacy=(New-Object -ComObject WScript.Shell).CreateShortcut($legacyLink).WorkingDirectory
   $SdkRoot=Join-Path $legacy 'Intermediate\BuildPrereqs\Auto'
  }
 }
 if($SdkRoot -and (Test-Path -LiteralPath (Join-Path $SdkRoot 'HostWin64'))) {
  $env:UE_SDKS_ROOT=$SdkRoot
  Write-Host "Using local SDKs from $SdkRoot"
 }
 $env:UBA_ROOT="$root\Saved\BuildCache"
 New-Item -ItemType Directory -Path $env:UBA_ROOT -Force | Out-Null
 if($OpenEditor) {
  # The editor and Live Coding inherit this environment even after the shell exits.
  Start-Process -FilePath "$Engine\Binaries\Win64\UnrealEditor.exe" -WorkingDirectory $root -ArgumentList ('"'+$root+'\Undercroft.uproject"')
  return
 }
 & "$Engine\Binaries\ThirdParty\DotNet\10.0\win-x64\dotnet.exe" "$Engine\Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.dll" UnrealEditor Win64 Development "-Project=$root\Undercroft.uproject" -NoHotReloadFromIDE -NoUBA -MaxParallelActions=4 "-Log=$root\Saved\BuildEditor.log"
 if($LASTEXITCODE -ne 0){throw 'Build failed. See Saved\BuildEditor.log.'}
} finally {
 $env:UE_SDKS_ROOT=$oldSdk
 $env:UBA_ROOT=$oldUba
}
