#!/bin/bash
T="$(cd "$(dirname "$0")" && pwd)"; S="${WR_WORK:-$HOME/whiteout-work}"; mkdir -p "$S"
cp "$T/import.py" $S/imp_player.py; "/c/Users/P/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "F:/Whiteout Road/WhiteoutRoad/WhiteoutRoad.uproject" -EnablePlugins=PythonScriptPlugin -run=pythonscript -script="$(cygpath -m $S/imp_player.py)" -AllowCommandletRendering -saveddirsuffix=_imp -unattended -nosplash -abslog="$(cygpath -w $S/imp_player.log)" >/dev/null 2>&1
grep -a "ALL \|ROOM.*fault\|import failed\|no material for\|Fatal\|LogPython: Error" $S/imp_player.log | sed 's/^\[[^]]*\]\[[^]]*\]//' | cut -c1-220 | tail -40
