@echo off
rem Whiteout Road: for every opening, play 2000 automatic runs through the rules and compare 300 of them with the JavaScript reference.
rem Check.bat iceroad checks only that opening.
setlocal
set "UE=C:\Users\P\Epic Games\UE_5.9"
for /f "tokens=2,*" %%A in ('reg query "HKCU\SOFTWARE\Epic Games\Unreal Engine\Builds" /v 5.9 2^>nul ^| find "REG_SZ"') do set "UE=%%B"
set "OUT=%~dp0WhiteoutRoad\Saved\Check"
if not exist "%OUT%" mkdir "%OUT%"
call "%~dp0CopyData.bat" || exit /b 1
set "BAD="
set "LIST=%~1"
if not defined LIST set "LIST=wreck avalanche checkpoint hospital iceroad funeral"
for %%O in (%LIST%) do if exist "%~dp0data\opening_%%O.json" call :one %%O
if defined BAD ( echo NOT OK:%BAD% & exit /b 1 )
exit /b 0

:one
echo.
echo ---- %1
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%~dp0WhiteoutRoad\WhiteoutRoad.uproject" -run=WRCheck -opening=%1 -runs=2000 -trace="%OUT%\trace_cpp_%1.txt" -traceRuns=300 -unattended -nopause -nosplash -NullRHI > "%OUT%\log_%1.txt"
findstr /c:"WRCheck:" "%OUT%\log_%1.txt"
findstr /c:"WRCheck: PASS" "%OUT%\log_%1.txt" >nul || set "BAD=%BAD% %1[rules]"
del "%OUT%\log_%1.txt"
where node >nul 2>nul || ( echo Node.js not found: skipping the comparison with the reference. & goto :eof )
node "%~dp0reference\trace.js" 300 "%OUT%\trace_js_%1.txt" %1
fc /b "%OUT%\trace_js_%1.txt" "%OUT%\trace_cpp_%1.txt" >nul
if errorlevel 1 goto differ
echo MATCH: the Unreal rules and the reference give identical runs.
del "%OUT%\trace_js_%1.txt" "%OUT%\trace_cpp_%1.txt"
goto :eof
:differ
echo MISMATCH: the Unreal rules and the reference differ. Compare the two %1 files in %OUT%.
set "BAD=%BAD% %1[mismatch]"
goto :eof
