param([int]$Width=1280,[int]$Height=720)
$root=(Resolve-Path "$PSScriptRoot\..").Path
$n=Split-Path $root -Leaf
$env:UE_SKIP_UBT_SDK_SETUP="1"
$exe='D:\Epic Games\Mothergunship\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $exe "$root\$n.uproject" "/Game/$n/Maps/L_$n" -game "-$($n)Review" -RenderOffscreen -nohmd -NoSound  -Unattended -NoSplash -NoCrashDialog -NoLiveCoding -NoAutoSDK -NoP4 -NoAnalytics -NoZenAutoLaunch -NoTurnkeySupport -DisablePlugins=Fab -ModelContextProtocolPort=8893 -CoreLimit=6 -NoStartupMovies -NoLoadingScreen -NoAsyncLoadingThread "-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False" "-logcmds=LogInit Verbose,LogShaderCompilers Verbose" -d3d12 "-ddc=$($n)Cache" "-ResX=$Width" "-ResY=$Height" -windowed -ForceRes "-ExecCmds=t.MaxFPS 26,undercroft.TestPillows 1,csvprofile frames=745" -stdout -FullStdOutLogOutput "-abslog=$root\Saved\review.log" *> "$root\Saved\review.txt"
$status=$LASTEXITCODE
$reviewLog=Join-Path $root 'Saved/review.txt'
Get-Content -LiteralPath $reviewLog -Tail 8
if($status -ne 0){exit $status}
# The Unreal process can exit successfully even if an in-game regression test fails.
$checks=@('origin test PASS','glide exits, speeds, dead zone, long frame and barriers PASS',
          'glide speed and snap controls PASS','panel waits for pad release PASS',
          'settings round trip passed','rail alignment, glide, teleport, boundaries and cycle PASS','pillow test PASS')
foreach($test in $checks){
 if(-not (Select-String -LiteralPath $reviewLog -SimpleMatch "Undercroft $test" -Quiet)){
  throw "Failed or incomplete Undercroft review. Expected $test"
 }
}
if(Select-String -LiteralPath $reviewLog -Pattern 'Failed to compile Material|LogShaderCompilers: Error:' -Quiet){
 throw 'Review encountered a shader failure'
}
Write-Output "All $($checks.Count) Undercroft desktop checks passed."
