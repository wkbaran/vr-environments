# Close the editor before running. Each mode has its own log, independent of player preferences.
param([ValidateSet('Check','Views','Probe','Materials','Pot','Fabric','Ceiling','Audio','Mixer')][string]$Mode='Check',
      [string]$Engine='D:\Epic Games\Mothergunship\UE_5.9\Engine')
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..").Path
$review="$root\Saved\Review"
New-Item -ItemType Directory -Force -Path $review | Out-Null
$exe="$Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$guard=[IO.File]::Open("$review\review.guard",'OpenOrCreate','ReadWrite','None')
$oldTemp=$env:TEMP
$oldTmp=$env:TMP
$oldSkip=$env:UE_SKIP_UBT_SDK_SETUP
try {
 foreach($file in @("$root\Saved\Logs\Xpedition.log","$root\Content\Xpedition\L_Xpedition.umap")){
  if(Test-Path $file){$probe=[IO.File]::Open($file,'Open','Read','None');$probe.Dispose()}
 }
 $env:TEMP=$env:TMP=$review
 $env:UE_SKIP_UBT_SDK_SETUP='1'
 $options=@("$root\Xpedition.uproject",'/Game/Xpedition/L_Xpedition','-NoHMD','-NoXR','-NoSteam','-unattended',
   '-NoSound','-NoSplash','-NoLiveCoding','-NoZenAutoLaunch','-ddc=XpeditionCache','-DDC-ForceMemoryCache','-CoreLimit=16',
   '-NoAnalytics','-NoTelemetry','-NoCrashDialog','-NoCrashReportClient','-NoRemoteShaderCompile','-NoShaderWorkerDebugInfo',
   '-NoAutoSDK','-NoTurnkeySupport','-NoP4','-DisablePlugins=Fab','-stdout','-FullStdOutLogOutput','-ModelContextProtocolPort=8896',
   '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
 function Invoke-CabinRun([string]$Name,[string[]]$Extra,[string]$Success) {
  $log="$review\$Name.log"
  $start=Get-Date
  & $exe @options @Extra "-abslog=$log" *> "$review\$Name.txt"
  if($LASTEXITCODE -or !(Test-Path $log) -or (Get-Item $log).LastWriteTime -lt $start -or !(Select-String -Quiet -Path $log -Pattern $Success)){
    throw "Could not verify $Name. See $log"
  }
  Write-Output "$Name verified. $log"
 }
 if($Mode -eq 'Check'){
  @('[Mix]','Water=0','Engines=17','Air=8','Music=20','Visuals=5') | Set-Content "$review\CabinMix.ini"
  foreach($test in 'CabinCheck','CabinReload','PanelTest','TerraceVRCheck'){
   Invoke-CabinRun $test @('-game',"-$test",'-NullRHI') 'COMPLETE failures=0'
  }
 }elseif($Mode -eq 'Mixer'){
  # Render 96 seconds of game time offline with the old unity preset.
  $testDir="$review\ShipMixer"
  New-Item -ItemType Directory -Force "$testDir\Saved\Review" | Out-Null
  @('[Mix]','Version=2','Water=100','Engines=100','Air=100','Music=100','Master=100','Visuals=7') | Set-Content "$testDir\Saved\XpeditionMix.ini"
  $options=@($options | Where-Object {$_ -ne '-NoSound'})
  Invoke-CabinRun ShipMixer @('-game','-XpeditionSmoke','-NullRHI','-DeterministicAudio','-UseFixedTimeStep','-FPS=3',
   "-UserDir=$testDir",'-LogCmds=LogAudio VeryVerbose,LogAudioMixer Verbose') '12 sources. Master 75, water 100, drive 65, airflow 60, music 100, brown 80, hull 45'
  $voices=Select-String -Path "$review\ShipMixer.log" -Pattern 'Initializing mixer source voice: A_(\w+)' | ForEach-Object {$_.Matches[0].Groups[1].Value}
  foreach($key in 'Brown','Thrum','Supply','Return','Water'){
   if($key -notin $voices){throw "No offline voice for $key"}
  }
  if(@($voices -match '^Flex[1-6]$').Count -ne 1 -or 'Music' -in $voices){throw "Unexpected events $voices"}
  Write-Output "Offline mix verified. $voices"
 }elseif($Mode -eq 'Views'){
  $start=Get-Date
  Invoke-CabinRun CabinReview @('-game','-CabinReview','-RenderOffscreen','-dx12','-windowed','-ResX=1600','-ResY=900','-ForceRes','-ExecCmds=t.MaxFPS 30,csvprofile frames=1080') 'Cabin shot DuskPanel'
  foreach($name in 'Home','Drift','Controls','Far','Window','Pilot','Near','Gallery','Tea','TeaTop','TeaLow','Lamp','Dark','Restored','Quiet','Pool','Still','PilotOff','Ceiling','UnlitCeiling','Cushions','Glaze','Recesses','Downlights','DuskPanel'){
   $image=Get-Item "$review\$name.png"
   if($image.Length -lt 50000 -or $image.LastWriteTime -lt $start){throw "Missing or blank view $name"}
  }
 }else{
  $script=if($Mode -eq 'Audio'){'cabin_audio'}elseif($Mode -eq 'Ceiling'){'cabin_ceiling'}elseif($Mode -eq 'Fabric'){'cabin_fabric'}elseif($Mode -eq 'Probe'){'cabin_probe'}elseif($Mode -eq 'Pot'){'cabin_pot'}else{'cabin_tea'}
  $success=if($Mode -eq 'Audio'){'CABIN ship audio complete'}elseif($Mode -eq 'Ceiling'){'CABIN ceiling complete'}elseif($Mode -eq 'Fabric'){'CABIN upholstery complete'}elseif($Mode -eq 'Probe'){'CABIN refreshed .+M_Tea.M_Tea'}elseif($Mode -eq 'Pot'){'CABIN daylight'}else{'CABIN material .+M_Tea.M_Tea'}
  $file=(Resolve-Path "$root/Tools/$script.py").Path.Replace('\','/')
  $cmd=if($Mode -in 'Pot','Fabric'){'-ExecCmds=t.MaxFPS 24,Interchange.FeatureFlags.Import.FBX 0'}else{'-ExecCmds=t.MaxFPS 24'}
  Invoke-CabinRun $script @("-ExecutePythonScript=$file",'-RenderOffscreen','-AllowCommandletRendering','-d3d12',$cmd) $success
 }
}finally{
 $guard.Dispose()
 $env:TEMP=$oldTemp
 $env:TMP=$oldTmp
 $env:UE_SKIP_UBT_SDK_SETUP=$oldSkip
}
