#!/bin/bash
# snap.sh name w h quit shots args... : pictures from a game with its own Saved folder; ends that game if it hangs
T="$(cd "$(dirname "$0")" && pwd)"; S="${WR_WORK:-$HOME/whiteout-work}"; mkdir -p "$S"; N=$1; W=$2; H=$3; Q=$4; SH=$5; shift 5
timeout -k 5 ${LIM:-100} "/c/Users/P/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe" "F:/Whiteout Road/WhiteoutRoad/WhiteoutRoad.uproject" -game -RenderOffscreen -ExecCmds="t.MaxFPS 30" -windowed -resx=$W -resy=$H -saveddirsuffix=$N -WRSeed=7 -WRShots=$SH -WRShotName=$N -WRQuitAt=$Q -WRSave=$(cygpath -m $S)/save_$N.json -abslog=$(cygpath -m $S)/f_$N.log "$@" >/dev/null 2>&1
echo "$N exit $? pictures $(ls "/f/Whiteout Road/WhiteoutRoad/Saved_$N/Screenshots" 2>/dev/null | grep -c png)"
