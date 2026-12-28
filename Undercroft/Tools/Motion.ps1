param([int]$Width=1280,[int]$Height=720)
$root=(Resolve-Path "$PSScriptRoot\..").Path
$n=Split-Path $root -Leaf
$env:UE_SKIP_UBT_SDK_SETUP="1"
New-Item -ItemType Directory -Force "$root/Saved/Motion" | Out-Null
$start=Get-Date
$exe='D:\Epic Games\Mothergunship\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $exe "$root\$n.uproject" "/Game/$n/Maps/L_$n" -game "-$($n)Review" -UndercroftMotion -UseFixedTimeStep -FPS=26 -RenderOffscreen -nohmd -NoSound  -Unattended -NoSplash -NoCrashDialog -NoLiveCoding -NoAutoSDK -NoP4 -NoAnalytics -NoZenAutoLaunch -NoTurnkeySupport -DisablePlugins=Fab -ModelContextProtocolPort=8893 -CoreLimit=6 -NoStartupMovies -NoLoadingScreen -NoAsyncLoadingThread "-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False" "-logcmds=LogInit Verbose,LogShaderCompilers Verbose" -d3d12 "-ddc=$($n)Cache" "-ResX=$Width" "-ResY=$Height" -windowed -ForceRes "-ExecCmds=t.MaxFPS 26" -stdout -FullStdOutLogOutput "-abslog=$root\Saved\motion.log" *> "$root\Saved\motion.txt"
Get-Content "$root\Saved\motion.txt" -Tail 8
if ($LASTEXITCODE -ne 0) { throw "Motion run failed" }






$frames=Get-ChildItem "$root/Saved/Motion/Rail????.png" | Where-Object LastWriteTime -ge $start
if ($frames.Count -ne 312) {throw "Incomplete capture"}
ffmpeg -loglevel error -y -framerate 26 -i "$root/Saved/Motion/Rail%04d.png" -frames:v 312 -c:v libx264 -threads 5 -preset fast -crf 16 -pix_fmt yuv420p -movflags +faststart "$root/Review/Undercroft.mp4"
if ($LASTEXITCODE -ne 0) {throw "Video encode failed"}
