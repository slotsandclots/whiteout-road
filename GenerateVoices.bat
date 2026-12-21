@echo off
rem Whiteout Road: make the voice files that are not there yet. See tools\README.md.
rem   GenerateVoices.bat                  everything in data\voice_lines.csv
rem   GenerateVoices.bat --only walt      one speaker
rem   GenerateVoices.bat --list           only show the plan
where node >nul 2>nul || (echo Node.js is needed for this and was not found. & exit /b 1)
node "%~dp0tools\generate_voices.js" %*
