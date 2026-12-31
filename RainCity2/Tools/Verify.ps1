# Inspect the latest authored scene, then exercise player input on the actual Win64 build.
param([string]$Pass='r2')
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..").Path
$report=Get-Content "$root\Tools\baseline.json" -Raw | ConvertFrom-Json
foreach ($asset in $report.fixed) {
 $file=Join-Path $root ($asset.Replace('/Game/','Content/')+'.uasset')
 if(![Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes($file)).Contains('bUsedWithInstancedStaticMeshes')){
  throw "Missing saved material usage in $asset"
 }
}
$checks=@('PanelTest','LoungeTest','TerraceTest','WeatherTest','TerraceVRCheck')
foreach ($mode in $checks){
 & "$PSScriptRoot\Review.ps1" -Pass $Pass -Mode $mode -Width 960 -Height 540
 $log="$root\Saved\Review\$Pass\$mode.log"
 if(!(Select-String -Path $log -SimpleMatch 'COMPLETE failures=0')) {throw "Missing test completion $mode"}
 if(Select-String -Path $log -Pattern 'MapCheck: Warning:|Failed to compile Material|Default Material will be used|LogLinker: Warning:|LogStreaming: Error:') {throw "Review $log"}
}
