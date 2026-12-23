#!/bin/bash
# recp.sh name from quit fps : like rec.sh, in a Saved folder of its own, so that several can run at once
T="$(cd "$(dirname "$0")" && pwd)"; S="${WR_WORK:-$HOME/whiteout-work}"; mkdir -p "$S"; N=$1; D="F:/Whiteout Road/WhiteoutRoad/Saved_$N"; mkdir -p "$D/Screenshots/WindowsEditor"
rm -f "$D/Screenshots/WindowsEditor/"MovieFrame*.png
"/c/Users/P/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe" "F:/Whiteout Road/WhiteoutRoad/WhiteoutRoad.uproject" -game -RenderOffscreen -windowed -resx=${5:-1280} -resy=${6:-720} -saveddirsuffix=$N -WRSeed=7 -WRSeqFrom=$2 -WRQuitAt=$3 -benchmark -fps=$4 -WRFilm -WRPopCheck -WRSave="$(cygpath -m $S/save_$N.json)" -WRSoundTrack="$(cygpath -m $S/track_$N.wav)" -abslog="$(cygpath -w $S/mov_$N.log)" >/dev/null 2>&1
grep -a "PopCheck FAIL\|PopCheck.*faults\|PopCheck close\|Fatal\|Ensure cond\|Warning.*Wreck" $S/mov_$N.log | sed 's/.*Display: //' | tail -12; ls "$D/Screenshots/WindowsEditor" | wc -l
