#!/bin/bash
# run.sh name folder limit : plays tours/name.txt at 1920x1080 and puts the pictures and log.txt into out/folder
T="$(cd "$(dirname "$0")" && pwd)"; S="${WR_WORK:-$HOME/whiteout-work}"; mkdir -p "$S"; N=$1; O=$S/out/$2; rm -rf "$O"; mkdir -p "$O"; rm -f $S/save_$N.json; cp "$T/tours/$N.txt" "$T/tours/$N.map" $S/
LIM=${3:-300} bash "$T/snap.sh" $N 1920 1080 0 999 $EXTRA $([ -n "$4" ] && echo "$4") -WRScript=$(cygpath -m $S)/$N.txt
powershell -NoProfile -ExecutionPolicy Bypass -File "$(cygpath -w "$T/send.ps1")" $(cygpath -m $O) $(cygpath -m $S/$N.map)
cp "/f/Whiteout Road/WhiteoutRoad/Saved_$N"/Profiling/CSV/*.csv $O/ 2>/dev/null; grep -aE "Art:|Intro:|Script|Storm|Shader|Warning|Error" $S/f_$N.log | sed 's/^\[[^]]*\]\[[^]]*\]//' > $O/log.txt; wc -l < $O/log.txt; rm -rf "/f/Whiteout Road/WhiteoutRoad/Saved_$N"
