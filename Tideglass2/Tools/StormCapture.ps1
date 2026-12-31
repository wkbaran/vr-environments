param([string]$Step='audit',[switch]$Preflight)
$root=(Resolve-Path "$PSScriptRoot\..").Path
$env:UE_SKIP_UBT_SDK_SETUP="1"
$root=$root.Replace("\","/")
$n=Split-Path $root -Leaf
$engine=$env:UE_ENGINE_ROOT
if(!$engine){ $engine=Join-Path $env:ProgramFiles 'Epic Games\UE_5.9\Engine' }
$exe=Join-Path $engine 'Binaries\Win64\UnrealEditor-Cmd.exe'
# A loaded .umap cannot safely be replaced by another process.
$ErrorActionPreference='Stop'
$gate=$null
try {
 try { $gate=[System.IO.File]::Open("$root/Saved/author.guard",'OpenOrCreate','ReadWrite','None') }
 catch { throw "Cannot acquire the authoring lock for $n. Another writer may be active." }
 foreach ($file in @("$root/Saved/Logs/$n.log","$root/Content/Tideglass2/Maps/L_Tideglass2.umap")) {
 if (Test-Path -LiteralPath $file) {
   try { $probe=[System.IO.File]::Open($file,'Open','Read','None'); $probe.Dispose() }
   catch { throw "Project is in use. Run the live editor pass instead. $file" }
 }
}
if($Preflight) { Write-Output "$n preflight passed"; return }
& $exe "$root\$n.uproject" "-ExecutePythonScript=$root/Tools/$Step.py" "-ExecCmds=t.MaxFPS 24" "-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False" -ModelContextProtocolPort=8023 -NoTrace -NoScreenMessages -NoLoadingScreen -NoTurnkeySupport -NoLiveCoding -Unattended -NoAudio -NoAutoSDK -NoSplash -NoCrashDialog -NoAnalytics -NoLogTimes -NoZenAutoLaunch -CoreLimit=14 -DisablePlugins=Fab -NoSplash -NoP4 -nosound -nohmd -RenderOffscreen -AllowCommandletRendering -d3d12 "-ddc=${n}Cache" -stdout -FullStdOutLogOutput "-abslog=$root\Saved\$Step.log" *> "$root\Saved\$Step.txt"
if ($LASTEXITCODE -ne 0) { throw "Unreal $Step failed, see Saved/$Step.log" }
Get-Content "$root\Saved\$Step.txt" -Tail 8
} finally { if($gate) { $gate.Dispose() } }
