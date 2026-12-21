@echo off
rem Whiteout Road: list the MetaHumans and Megascans assets on this machine and match them to data\art.json.
rem   FindArt.bat          only reports
rem   FindArt.bat write    fills in the empty slots it found a match for, then copies the data to the game
setlocal
set "UE=C:\Users\P\Epic Games\UE_5.9"
for /f "tokens=2,*" %%A in ('reg query "HKCU\SOFTWARE\Epic Games\Unreal Engine\Builds" /v 5.9 2^>nul ^| find "REG_SZ"') do set "UE=%%B"
set "W="
if /i "%1"=="write" set "W=-write"
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%~dp0WhiteoutRoad\WhiteoutRoad.uproject" -run=WRFindArt %W% -unattended -nopause -nosplash -NullRHI | findstr /c:"WRFindArt:"
if defined W call "%~dp0CopyData.bat"
