param([int]$Width=1440,[int]$Height=960,[string]$Engine=$env:UE_ROOT)
$root=(Resolve-Path "$PSScriptRoot\..").Path
[IO.Directory]::CreateDirectory("$root/Saved/Review") | Out-Null
$n=Split-Path $root -Leaf
$env:UE_SKIP_UBT_SDK_SETUP="1"
if(!$Engine){ throw 'Specify -Engine with the path to the UE 5.9 Engine directory.' }
$exe=Join-Path $Engine 'Binaries/Win64/UnrealEditor-Cmd.exe'
if(!(Test-Path -LiteralPath $exe)){ throw "Missing $exe" }
& $exe "$root\$n.uproject" "/Game/$n/Maps/L_$n" -game "-$($n)Review" -RenderOffscreen -nohmd -NoSound  -Unattended -NoSplash -NoCrashDialog -NoLiveCoding -NoAutoSDK -NoP4 -NoAnalytics -NoZenAutoLaunch -NoTurnkeySupport -DisablePlugins=Fab -ModelContextProtocolPort=8893 -CoreLimit=16 -NoStartupMovies -NoLoadingScreen -NoAsyncLoadingThread "-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False" "-logcmds=LogInit Verbose,LogShaderCompilers Verbose" -d3d12 "-ddc=$($n)Cache" "-ResX=$Width" "-ResY=$Height" -windowed -ForceRes "-ExecCmds=t.MaxFPS 26,sidereal.TestPillows 1,csvprofile frames=270" -stdout -FullStdOutLogOutput "-abslog=$root\Saved\review.log" *> "$root\Saved\review.txt"
$status=$LASTEXITCODE
$reviewLog=Join-Path $root 'Saved/review.txt'
Get-Content -LiteralPath $reviewLog -Tail 8
if($status -ne 0){exit $status}
# The Unreal process can exit successfully even if an in-game regression test fails.
$checks=@('controls test PASS','origin test PASS','mix persistence and seat exits PASS','pillow test PASS','site 0 test PASS','site 1 test PASS','site 2 test PASS','site 3 test PASS','log 0 test PASS','log 1 test PASS','log 2 test PASS','log 3 test PASS')
foreach($test in $checks){
 if(-not (Select-String -LiteralPath $reviewLog -SimpleMatch "Sidereal $test" -Quiet)){
  throw "Failed or incomplete Sidereal review. Expected $test"
 }
}
if(Select-String -LiteralPath $reviewLog -Pattern 'Failed to compile Material|LogShaderCompilers: Error:' -Quiet){
 throw 'Review encountered a shader failure'
}
Write-Output "All $($checks.Count) Sidereal desktop checks passed."
