param([switch]$Motion,[string]$Engine='D:\Epic Games\Mothergunship\UE_5.9\Engine',[ValidateRange(0,100)][int]$GardenRain,[switch]$Hours,[switch]$ShrubReview)
$garden=$PSBoundParameters.ContainsKey('GardenRain')
if($ShrubReview -and !$garden){throw 'Use -ShrubReview with -GardenRain.'}
if(([int]$garden+[int]$Motion.IsPresent+[int]$Hours.IsPresent) -gt 1){throw 'Use one capture mode per run.'}
$ErrorActionPreference='Stop'
$projectRoot=(Resolve-Path "$PSScriptRoot\..").Path
$dir="$projectRoot\Saved\Weather11"
New-Item -ItemType Directory -Force "$dir\Motion" | Out-Null
$editor="$Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$gate=[IO.File]::Open("$dir\Review.lock",'OpenOrCreate','ReadWrite','None')
$oldSetup=$env:UE_SKIP_UBT_SDK_SETUP
try {
    $env:UE_SKIP_UBT_SDK_SETUP='1'
    # Fixed legacy profile. Only the editor-only -AmayaReview switch reads this file.
    @('[Room]','Rain=1','Lanterns=14','Movement=0','Speed=1','Turn=1') | Set-Content "$dir\Test.ini" -Encoding ascii
    $passes=if($garden){
        @('[Room]',"Rain=$([int]($GardenRain -gt 0))","RainPermille=$($GardenRain*10)",'Lanterns=14') | Set-Content "$dir\Test.ini" -Encoding ascii
        New-Item -ItemType Directory -Force "$dir\Garden" | Out-Null
        "Garden$GardenRain"
    }elseif($Hours){
        New-Item -ItemType Directory -Force "$dir\Hours" | Out-Null
        @('[Room]','Rain=1','RainPermille=1000','Lanterns=20','LightsOut=0') | Set-Content "$dir\Test.ini" -Encoding ascii
        'Hours'
    }elseif($Motion){'Motion'}else{'WetCheck','DryCheck'}
    foreach($pass in $passes){
        $flags=@('-game','-AmayaReview','-AudioMixer','-windowed','-ForceRes','-ResX=1600','-ResY=900','-NoTurnkeySupport','-NoLiveCoding','-Unattended','-NoAutoSDK','-NoSplash','-NoCrashDialog','-NoAnalytics','-NoZenAutoLaunch','-CoreLimit=16','-DisablePlugins=Fab','-NoP4','-nohmd','-ModelContextProtocolPort=8894','-RenderOffscreen','-d3d12','-stdout','-FullStdOutLogOutput','-ddc=AmayadoriCache','-DDC-ForceMemoryCache','-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if($garden){$flags+=@('-LowGarden','-UseFixedTimeStep','-FPS=30','-ResX=1440','-ResY=810')}
        elseif($Hours){$flags+=@('-ForestHours','-UseFixedTimeStep','-FPS=30')}
        elseif($Motion){$flags+=@('-ForestMotion','-UseFixedTimeStep','-FPS=30','-ResX=1280','-ResY=720')}
        else{$flags+='-ExecCmds=t.MaxFPS 90'}
        if($ShrubReview){$flags+='-ShrubReview'}
        if($pass -eq 'DryCheck'){$flags+='-DryCheck'}
        & $editor "$projectRoot\Amayadori.uproject" @flags "-abslog=$dir\$pass.log" *> "$dir\$pass.txt"
        if($LASTEXITCODE -or !(Select-String -SimpleMatch 'AMAYA COMPLETE failures=0' "$dir\$pass.log" -Quiet)){throw "Check $dir\$pass.log"}
        Select-String 'AMAYA COMPLETE|AMAYA GPU|Amayadori ready' "$dir\$pass.log" | ForEach-Object Line
    }
} finally {$env:UE_SKIP_UBT_SDK_SETUP=$oldSetup;$gate.Dispose()}
