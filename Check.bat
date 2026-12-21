@echo off
rem Whiteout Road: play 2000 automatic runs through the rules and compare 300 of them with the JavaScript reference.
setlocal
set "UE=C:\Users\P\Epic Games\UE_5.9"
for /f "tokens=2,*" %%A in ('reg query "HKCU\SOFTWARE\Epic Games\Unreal Engine\Builds" /v 5.9 2^>nul ^| find "REG_SZ"') do set "UE=%%B"
set "OUT=%~dp0WhiteoutRoad\Saved\Check"
if not exist "%OUT%" mkdir "%OUT%"
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%~dp0WhiteoutRoad\WhiteoutRoad.uproject" -run=WRCheck -runs=2000 -trace="%OUT%\trace_cpp.txt" -traceRuns=300 -unattended -nopause -nosplash -NullRHI | findstr /c:"WRCheck:"
where node >nul 2>nul || ( echo Node.js not found: skipping the comparison with the reference. & exit /b 0 )
node "%~dp0reference\trace.js" 300 "%OUT%\trace_js.txt"
fc /b "%OUT%\trace_js.txt" "%OUT%\trace_cpp.txt" >nul && ( echo MATCH: the Unreal rules and the reference give identical runs. ) || ( echo MISMATCH: the Unreal rules and the reference differ. Compare the two files in %OUT%. )
