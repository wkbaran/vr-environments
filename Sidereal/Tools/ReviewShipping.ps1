param(
 [Parameter(Mandatory)][string]$Windows,
 [Parameter(Mandatory)][string]$ReviewRoot,
 [switch]$Quiet,
 [switch]$Resume
)
# Offscreen startup test. Never read or write the player's settings.
$ErrorActionPreference='Stop'
$Windows=(Resolve-Path -LiteralPath $Windows).Path
$ReviewRoot=[IO.Path]::GetFullPath($ReviewRoot)
$saved=Join-Path $ReviewRoot 'Saved'
$images=Join-Path $saved 'Review'
$ini=Join-Path $saved 'SiderealReviewSettings.ini'
if($Resume){
 if(!(Test-Path -LiteralPath $ini) -or !(Select-String -LiteralPath $ini -SimpleMatch 'Destination=2' -Quiet)){throw 'Expected Lacuna from first review'}
 if(Test-Path -LiteralPath "$saved\FirstRun"){throw 'Use a new review directory for another pair of runs'}
 Rename-Item -LiteralPath $images -NewName 'FirstRun'
 Rename-Item -LiteralPath "$saved\ReviewControls.txt" -NewName 'FirstControls.txt'
 Rename-Item -LiteralPath "$saved\ReviewStart.txt" -NewName 'FirstStart.txt'
 $expected='Site=2 Travel=0 Night=0 Sky=800 Cabin=800 Master=15 Speed=1 Turn=1'
}else{
 if(Test-Path -LiteralPath $saved){throw 'Use a fresh review directory'}
 New-Item -ItemType Directory -Path $images | Out-Null
 # Pre-R7 keys and units. Opening in night mode must not discard either dimmer.
 @('[Room]','Destination=1','Transit=1','Night=1','Sky=640','Cabin=475','Master=12','Brown=10','Thrum=11','Airflow=9','Flex=7','Speed=2','Turn=0') | Set-Content -LiteralPath $ini -Encoding ascii
 $expected='Site=1 Travel=1 Night=1 Sky=640 Cabin=475 Master=12 Speed=2 Turn=0'
}
[IO.Directory]::CreateDirectory($images) | Out-Null
$options=@('-SiderealReview','-RenderOffscreen','-nohmd','-NoSound','-Unattended','-NoSplash','-NoCrashDialog','-NoAnalytics','-NoStartupMovies','-dx12','-windowed','-ForceRes','-ResX=1440','-ResY=960',("-UserDir="""+$ReviewRoot+""""))
if(!$Resume){$options+='-SiderealTestResume'}
if($Quiet){$options+='-SiderealQuiet'}
$process=Start-Process -WindowStyle Hidden -FilePath "$Windows\Sidereal.exe" -WorkingDirectory $Windows -ArgumentList $options -Wait -PassThru
if($process.ExitCode){throw "Sidereal returned $($process.ExitCode)"}
$start=(Get-Content -LiteralPath "$saved\ReviewStart.txt" -Raw).Trim()
if($start -ne $expected){throw "Restored $start, expected $expected"}
if((Get-Content -LiteralPath "$saved\ReviewControls.txt" -Raw).Trim() -ne 'PASS'){throw 'Controls regression'}
$count=@(Get-ChildItem -LiteralPath $images -Filter 'View*.png' -File).Count
if($count -ne 52){throw "Unexpected image count $count"}
if(!$Resume -and !(Select-String -LiteralPath $ini -SimpleMatch 'Destination=2' -Quiet)){throw 'Lacuna not saved'}
Write-Output "PASS  Quiet=$Quiet  Resume=$Resume  $start  controls PASS  $count frames"
