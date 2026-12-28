@echo off
setlocal
cd /d "%~dp0"
set "UE_SKIP_UBT_SDK_SETUP=1"
"D:\Epic Games\Mothergunship\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Solenne.uproject" /Game/Solenne/Maps/L_Solenne -game -nohmd -windowed -ResX=1600 -ResY=900 -dx12 -NoTurnkeySupport -NoLiveCoding -NoSplash -NoP4 -NoAutoSDK -NoZenAutoLaunch -ddc=SolenneCache -ModelContextProtocolPort=8894
