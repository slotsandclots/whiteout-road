@echo off
rem Whiteout Road: copy the data in, then rebuild the game code.
setlocal
set "UE=C:\Users\P\Epic Games\UE_5.9"
for /f "tokens=2,*" %%A in ('reg query "HKCU\SOFTWARE\Epic Games\Unreal Engine\Builds" /v 5.9 2^>nul ^| find "REG_SZ"') do set "UE=%%B"
if not exist "%UE%\Engine\Build\BatchFiles\Build.bat" (
  echo Could not find Unreal Engine 5.9 at "%UE%".
  echo Edit the UE line near the top of this file to point at your Unreal install.
  pause
  exit /b 1
)
call "%~dp0CopyData.bat" || exit /b 1
call "%UE%\Engine\Build\BatchFiles\Build.bat" WhiteoutRoadEditor Win64 Development "-project=%~dp0WhiteoutRoad\WhiteoutRoad.uproject" -waitmutex -NoHotReload
if errorlevel 1 (
  echo.
  echo BUILD FAILED. Scroll up for the first line that says "error".
  pause
  exit /b 1
)
echo Build finished.
