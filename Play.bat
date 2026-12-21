@echo off
rem Whiteout Road: start the game in a window.
rem Looks up where Unreal Engine 5.9 is installed, then runs the project with it.
setlocal
set "UE=C:\Users\P\Epic Games\UE_5.9"
for /f "tokens=2,*" %%A in ('reg query "HKCU\SOFTWARE\Epic Games\Unreal Engine\Builds" /v 5.9 2^>nul ^| find "REG_SZ"') do set "UE=%%B"
if not exist "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" (
  echo Could not find Unreal Engine 5.9 at "%UE%".
  echo Edit the UE line near the top of this file to point at your Unreal install.
  pause
  exit /b 1
)
if not exist "%~dp0WhiteoutRoad\Binaries\Win64\UnrealEditor-WhiteoutRoad.dll" call "%~dp0Build.bat" || exit /b 1
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0WhiteoutRoad\WhiteoutRoad.uproject" -game -windowed -resx=1600 -resy=900 %*
