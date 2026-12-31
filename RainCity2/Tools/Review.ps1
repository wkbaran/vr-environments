param([ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Pass='baseline',
      [ValidateSet('RainCityReview','TerraceTest','PanelTest','LoungeTest','WeatherTest','TerraceVRCheck')][string]$Mode='RainCityReview',
      [int]$Width=1600,[int]$Height=900,[switch]$RainMotion,[switch]$EaveCheck,[switch]$TrimCheck,[switch]$TeaCheck)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..").Path
$exe='C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
New-Item -ItemType Directory -Path "$root/Saved" -Force|Out-Null
$env:UE_SKIP_UBT_SDK_SETUP="1"
$gate=[System.IO.File]::Open("$root\Saved\author.guard",'OpenOrCreate','ReadWrite','None')
try {
 $dir="$root\Saved\Review\$Pass"
 New-Item -ItemType Directory -Path $dir -Force | Out-Null
 $render=if($Mode -eq 'RainCityReview'){@('-d3d12','-RenderOffscreen','-ExecCmds=t.MaxFPS 45')}else{@('-nullrhi','-UseFixedTimeStep','-FPS=75','-ExecCmds=t.MaxFPS 75')}
 if($RainMotion){$render+='-RainMotion'}
 if($TeaCheck){$render+='-TeaCheck'}
 if($TrimCheck){$render+='-TrimCheck'}
 if($EaveCheck){$render+='-EaveCheck'}
 $audio=if($Mode -eq 'RainCityReview'){'-NoSound'}else{'-AudioMixer'}
 & $exe "$root\RainCity2.uproject" /Game/Retreat/Maps/L_RainCity_V2 -game "-$Mode" "-ReviewName=$Pass" @render "-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False" -nohmd $audio -Unattended -NoSplash -NoCrashDialog -NoLiveCoding -NoAutoSDK -NoP4 -NoAnalytics -NoZenAutoLaunch -NoTurnkeySupport -DisablePlugins=Fab -ModelContextProtocolPort=8896 -CoreLimit=14 -ddc=RainCity2Cache "-ResX=$Width" "-ResY=$Height" -windowed -ForceRes -stdout -FullStdOutLogOutput "-abslog=$dir\$Mode.log" *> "$dir\$Mode.txt"
 if($LASTEXITCODE) {throw "Review failed. See $dir\$Mode.log"}
 if($Mode -eq 'RainCityReview' -and !(Test-Path "$dir\done.txt")) {throw 'Incomplete review'}
 Get-Content "$dir\$Mode.log" | Select-String 'R2SHOT|R2TIME|FAIL |PASS ' | Select-Object -Last 12
} finally { $gate.Dispose() }
