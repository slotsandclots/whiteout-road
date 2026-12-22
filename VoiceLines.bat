@echo off
rem Whiteout Road: list every line the game can say into data\voice_lines.csv and data\voice_variants.csv. Needs Node.js, not Unreal.
rem VoiceLines.bat check plays the C++ game instead and makes sure every line it says is in the list, said by the right person.
setlocal
where node >nul 2>nul || (echo Node.js is needed for this and was not found. & exit /b 1)
if /i not "%~1"=="check" ( node "%~dp0tools\voice_lines.js" %* & exit /b )
call "%~dp0CopyData.bat" || exit /b 1
set "OUT=%~dp0WhiteoutRoad\Saved\Check\voices"
if not exist "%OUT%" mkdir "%OUT%"
set "UE=C:\Users\P\Epic Games\UE_5.9"
for /f "tokens=2,*" %%A in ('reg query "HKCU\SOFTWARE\Epic Games\Unreal Engine\Builds" /v 5.9 2^>nul ^| find "REG_SZ"') do set "UE=%%B"
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%~dp0WhiteoutRoad\WhiteoutRoad.uproject" -run=WRVoice -runs=3000 -out="%OUT%" -unattended -nopause -nosplash -NullRHI | findstr /c:"WRVoice:"
node "%~dp0tools\voice_lines.js" --check "%OUT%"
set "RESULT=%ERRORLEVEL%"
rmdir /s /q "%OUT%"
exit /b %RESULT%
