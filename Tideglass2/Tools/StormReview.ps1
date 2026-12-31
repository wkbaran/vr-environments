param([ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Pass='Storm',
      [ValidateSet('StormReview','StormUpgrade','StormReload','TerraceTest','PanelTest','LoungeTest','WeatherTest','TerraceVRCheck')][string]$Mode='StormReview',
      [int]$Width=1600,[int]$Height=900)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..").Path
$engine=$env:UE_ENGINE_ROOT
if(!$engine){ $engine=Join-Path $env:ProgramFiles 'Epic Games\UE_5.9\Engine' }
$exe=Join-Path $engine 'Binaries\Win64\UnrealEditor-Cmd.exe'
$env:UE_SKIP_UBT_SDK_SETUP="1"
$gate=[System.IO.File]::Open("$root\Saved\author.guard",'OpenOrCreate','ReadWrite','None')
try {
 $dir="$root\Saved\Review\$Pass"
 New-Item -ItemType Directory -Path $dir -Force | Out-Null
 New-Item -ItemType Directory -Force -Path "$root\Saved\StormPlay" | Out-Null
 if($Mode -eq 'StormUpgrade'){
  Set-Content -LiteralPath "$root\Saved\UpgradeTest.ini" -Encoding ascii -Value @('[Mix]','Rain=0','Fire=10','Breeze=10','Surf=16','Visuals=14','PerchLight=18')
 }
 $render=if($Mode -eq 'StormReview'){@('-d3d12','-RenderOffscreen','-ExecCmds=t.MaxFPS 30')}else{@('-nullrhi','-UseFixedTimeStep','-FPS=75','-ExecCmds=t.MaxFPS 75')}
 $audio=if($Mode -eq 'StormReview'){'-NoSound'}else{'-AudioMixer'}
 & $exe "$root\Tideglass2.uproject" /Game/Tideglass2/Maps/L_Tideglass2 -game -NoScreenMessages "-$Mode" "-ReviewName=$Pass" @render "-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False" -nohmd $audio -Unattended -NoSplash -NoCrashDialog -NoLiveCoding -NoAutoSDK -NoP4 -NoAnalytics -NoZenAutoLaunch -NoTurnkeySupport -DisablePlugins=Fab -ModelContextProtocolPort=8896 -CoreLimit=14 -ddc=Tideglass2Cache "-ResX=$Width" "-ResY=$Height" -windowed -ForceRes -stdout -FullStdOutLogOutput "-abslog=$dir\$Mode.log" *> "$dir\$Mode.txt"
 if($LASTEXITCODE) {throw "Review failed. See $dir\$Mode.log"}
 if($Mode -eq 'StormReview' -and !(Test-Path "$root\Saved\StormPlay\Settings.png")) {throw 'Incomplete review'}
 if($Mode -ne 'StormReview' -and !(Select-String -Quiet 'COMPLETE failures=0' "$dir\$Mode.log")){throw "No success record from $Mode"}
 Get-Content "$dir\$Mode.log" | Select-String 'R2SHOT|R2TIME|FAIL |PASS ' | Select-Object -Last 12
} finally { $gate.Dispose() }
