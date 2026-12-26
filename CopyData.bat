@echo off
rem Whiteout Road: data\*.json is the source of truth. This copies it to where the game reads it.
if not exist "%~dp0WhiteoutRoad\Content\Data" mkdir "%~dp0WhiteoutRoad\Content\Data"
copy /y "%~dp0data\*.json" "%~dp0WhiteoutRoad\Content\Data\" >nul
if errorlevel 1 ( echo Could not copy the data files. & exit /b 1 )
if not exist "%~dp0WhiteoutRoad\Content\Data\sky" mkdir "%~dp0WhiteoutRoad\Content\Data\sky"
copy /y "%~dp0data\sky\*.hdr" "%~dp0WhiteoutRoad\Content\Data\sky\" >nul
if errorlevel 1 echo Could not copy the sky pictures. The game runs without them.
echo Data copied to WhiteoutRoad\Content\Data.
