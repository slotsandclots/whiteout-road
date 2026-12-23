#!/bin/bash
# half the processor (8 of 16 threads), below normal priority
T="$(cd "$(dirname "$0")" && pwd)"; S="${WR_WORK:-$HOME/whiteout-work}"; mkdir -p "$S"; L=$S/build.log
powershell -NoProfile -Command '(Get-Process -Id $PID).PriorityClass="BelowNormal"; $null | & "C:\Users\P\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat" WhiteoutRoadEditor Win64 Development "-project=F:\Whiteout Road\WhiteoutRoad\WhiteoutRoad.uproject" -waitmutex -NoHotReload -MaxParallelActions=8' > $L 2>&1
grep -E "error|Result|FAILED|warning C|Unable|processes" $L | sort -u | cut -c1-260 | head -20; grep -q "Result: Succeeded" $L
