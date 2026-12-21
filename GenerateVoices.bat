@echo off
rem Whiteout Road: make the voice files that are not there yet. See tools\README.md.
rem   GenerateVoices.bat                  everything in data\voice_lines.csv, and the radio lines of the acted intros
rem   GenerateVoices.bat --only walt      one speaker
rem   GenerateVoices.bat --list           only show the plan and its size
rem   GenerateVoices.bat --prune          also delete files of lines the game no longer has
where node >nul 2>nul || (echo Node.js is needed for this and was not found. & exit /b 1)
node "%~dp0tools\generate_voices.js" %*
