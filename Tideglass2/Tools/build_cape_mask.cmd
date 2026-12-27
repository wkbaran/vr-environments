@echo off
setlocal
call "%ProgramFiles%\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
if not exist "%~dp0..\Saved\CapeBake" mkdir "%~dp0..\Saved\CapeBake"
pushd "%~dp0..\Saved\CapeBake" || exit /b 1
cl /nologo /EHsc /O2 /std:c++17 /D_CRT_SECURE_NO_WARNINGS "%~dp0cape_visibility.cpp" /Fe:cape_visibility.exe
set "result=%errorlevel%"
popd
exit /b %result%
