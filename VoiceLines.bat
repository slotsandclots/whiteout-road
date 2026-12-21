@echo off
rem Whiteout Road: list every line the game can say into data\voice_lines.csv and data\voice_variants.csv.
setlocal
set "UE=C:\Users\P\Epic Games\UE_5.9"
for /f "tokens=2,*" %%A in ('reg query "HKCU\SOFTWARE\Epic Games\Unreal Engine\Builds" /v 5.9 2^>nul ^| find "REG_SZ"') do set "UE=%%B"
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%~dp0WhiteoutRoad\WhiteoutRoad.uproject" -run=WRVoice -runs=3000 -unattended -nopause -nosplash -NullRHI | findstr /c:"WRVoice:"
