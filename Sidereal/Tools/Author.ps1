param([Parameter(Mandatory)][ValidateSet('tea_capture','tea_finish')][string]$Step,[Parameter(Mandatory)][string]$Engine,[switch]$Preflight)
$root=(Resolve-Path "$PSScriptRoot\..").Path
$env:UE_SKIP_UBT_SDK_SETUP="1"
$root=$root.Replace("\","/")
$n=Split-Path $root -Leaf
$exe=Join-Path $Engine 'Binaries/Win64/UnrealEditor-Cmd.exe'
[IO.Directory]::CreateDirectory("$root/Saved") | Out-Null
# A loaded .umap cannot safely be replaced by another process.
$ErrorActionPreference='Stop'
$gate=$null
try {
 try { $gate=[System.IO.File]::Open("$root/Saved/author.guard",'OpenOrCreate','ReadWrite','None') }
 catch { throw "Cannot acquire the authoring lock for $n. Another writer may be active." }
 foreach ($file in @("$root/Saved/Logs/$n.log","$root/Content/$n/Maps/L_$n.umap")) {
 if (Test-Path -LiteralPath $file) {
   try { $probe=[System.IO.File]::Open($file,'Open','Read','None'); $probe.Dispose() }
   catch { throw "Project is in use. Run the live editor pass instead. $file" }
 }
}
if($Preflight) { Write-Output "$n preflight passed"; return }
[string[]]$render=if($Step -eq 'tea_finish'){ @('-nullrhi') }else{ @('-RenderOffscreen','-AllowCommandletRendering','-d3d12') }
if($Step -eq 'tea_capture'){ $render+=@('-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False') }
& $exe "$root\$n.uproject" -run=pythonscript "-script=$root/Tools/$Step.py" -NoTurnkeySupport -NoLiveCoding -Unattended -NoAudio -NoAutoSDK -NoSplash -NoCrashDialog -NoAnalytics -NoLogTimes -NoZenAutoLaunch -CoreLimit=14 -DisablePlugins=Fab -NoSplash -NoP4 -nosound -nohmd @render "-ddc=${n}Cache" -stdout -FullStdOutLogOutput "-abslog=$root\Saved\$Step.log" *> "$root\Saved\$Step.txt"
if ($LASTEXITCODE -ne 0) { throw "Unreal $Step failed, see Saved/$Step.log" }
Get-Content "$root\Saved\$Step.txt" -Tail 8
} finally { if($gate) { $gate.Dispose() } }
