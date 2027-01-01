# Headless Shipping review. Use a fresh, isolated profile so dry starts and personal preferences stay untouched.
param([Parameter(Mandatory)][string]$Windows,[Parameter(Mandatory)][string]$Profile,[switch]$Silent)
$ErrorActionPreference='Stop'
$exe=(Resolve-Path -LiteralPath (Join-Path $Windows 'Solenne.exe')).Path
if(!(Test-Path (Join-Path $Windows 'Solenne/Binaries/Win64/Solenne-Win64-Shipping.exe'))){throw 'Missing Shipping target'}
if(Test-Path -LiteralPath $Profile){throw 'Choose a new review profile'}
$ini=New-Item -ItemType Directory -Path "$Profile/Saved/Config/Windows" -Force
$profilePath=(Resolve-Path -LiteralPath $Profile).Path
$save=Join-Path $profilePath 'Saved'
@('[/Script/Engine.GameUserSettings]','FrameRateLimit=6.000000','Version=5') | Set-Content "$ini/GameUserSettings.ini" -Encoding ascii
$audio=if($Silent){'-NoSound'}else{'-AudioMixerNull'}
$argsList=@('-dx12','-nohmd',$audio,'-RenderOffscreen','-SolenneReview','-unattended','-NoSplash','-NoCrashDialog','-windowed','-ResX=1536','-ResY=864',('-UserDir="'+$profilePath+'"'),'-CoreLimit=6')
$run=Start-Process -FilePath $exe -WorkingDirectory (Split-Path $exe) -WindowStyle Hidden -ArgumentList $argsList -PassThru -Wait
Write-Host "Shipping exit $($run.ExitCode)"
if(Test-Path "$save/SolenneResults.txt"){Get-Content "$save/SolenneResults.txt"}
if($run.ExitCode -ne 0 -or !(Test-Path "$save/SolenneResults.txt") -or !(Select-String -Path "$save/SolenneResults.txt" -SimpleMatch 'checks=PASS' -Quiet)){throw 'Review failed'}
$frames=Get-ChildItem -Path "$save/Review" -Filter 'View*.png'
if($frames.Count -ne 15){throw 'Missing review frames'}
New-Item -ItemType Directory -Path "$save/Tools" -Force | Out-Null
Copy-Item -LiteralPath "$PSScriptRoot/VerifyGauge.ps1" -Destination "$save/Tools"
& "$save/Tools/VerifyGauge.ps1"

Add-Type -AssemblyName System.Drawing
foreach($f in $frames){
 $im=[Drawing.Bitmap]::FromFile($f.FullName)
 try {
  if($im.Width -ne 1536 -or $im.Height -ne 864){throw "Wrong size: $($f.Name)"}
  $hits=0
  foreach($x in 35,132,245,1300,1420,1490){
   for($y=48;$y -lt 840;$y+=40){
    $v=$im.GetPixel($x,$y)
    if(($v.R+$v.G+$v.B) -gt 48){$hits++}
   }
  }
  if($hits -lt 10){throw "Scene not ready: $($f.Name)"}
 }finally{$im.Dispose()}
}
Write-Host 'All 15 review frames contain scene detail'
