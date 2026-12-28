param([int]$Width=1280,[int]$Height=720)
$root=(Resolve-Path "$PSScriptRoot\..").Path
$n=Split-Path $root -Leaf
$env:UE_SKIP_UBT_SDK_SETUP="1"
$exe='D:\Epic Games\Mothergunship\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $exe "$root\$n.uproject" "/Game/$n/Maps/L_$n" -game "-$($n)Review" -RenderOffscreen -nohmd -NoSound -Unattended -NoSplash -NoCrashDialog -NoLiveCoding -NoAutoSDK -NoP4 -NoAnalytics -NoZenAutoLaunch -NoTurnkeySupport -DisablePlugins=Fab -ModelContextProtocolPort=8893 -CoreLimit=10 -NoStartupMovies -NoLoadingScreen -NoAsyncLoadingThread "-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False" "-logcmds=LogInit Verbose,LogShaderCompilers Verbose" -d3d12 "-ddc=$($n)Cache" "-ResX=$Width" "-ResY=$Height" -windowed -ForceRes "-ExecCmds=t.MaxFPS 30" -stdout -FullStdOutLogOutput "-abslog=$root\Saved\review.log" *> "$root\Saved\review.txt"
Get-Content "$root\Saved\review.txt" -Tail 8
exit $LASTEXITCODE
