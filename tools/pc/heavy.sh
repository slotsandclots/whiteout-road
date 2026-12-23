#!/bin/bash
# Scripts of the PC work. Work folder: WR_WORK (default ~/whiteout-work, NO spaces in it). See docs/handover-pc.md.
# heavy.sh name command... : one heavy job at a time. Waits up to 30 min for other heavy programs, 60 s break, notes heat and memory every 20 s
T="$(cd "$(dirname "$0")" && pwd)"; S="${WR_WORK:-$HOME/whiteout-work}"; mkdir -p "$S"; N=$1; shift
BAD=$(powershell -NoProfile -ExecutionPolicy Bypass -File "$(cygpath -w "$T/bad.ps1")"); if [ -n "$BAD" ]; then echo "REFUSED, Windows reports: $BAD"; exit 8; fi
look() { BUSY=$(powershell -NoProfile -Command "Get-CimInstance Win32_Process | ? { \$_.Name -match '^(UnrealEditor(-Cmd)?|python|blender|cl|link|ShaderCompileWorker)\.exe$' -and (\$_.Name -match 'Unreal|blender|^cl|^link|Shader' -or \$_.CommandLine -like '*Whiteout Road*') } | % { \$_.Name+' '+\$_.ProcessId }"); }
look; for i in $(seq 1 120); do [ -z "$BUSY" ] && break; [ $i = 1 ] && echo "waiting for: $BUSY"; sleep 15; look; done
if [ -n "$BUSY" ]; then echo "REFUSED, still running: $BUSY"; exit 9; fi
if [ -f $S/last_heavy ]; then W=$((60 - $(date +%s) + $(cat $S/last_heavy))); [ $W -gt 0 ] && sleep $W; fi
G=$S/gauge_$N.txt; : > $G
( while :; do echo "$(nvidia-smi --query-gpu=temperature.gpu,memory.used,power.draw --format=csv,noheader,nounits), $(awk '/MemFree/{print int($2/1024)}' /proc/meminfo)" >> $G; sleep 20; done ) & M=$!
"$@"; R=$?
kill $M 2>/dev/null; date +%s > $S/last_heavy
awk -F', *' -v n=$N '{if($1>t)t=$1;if($2>m)m=$2;if($3>p)p=$3;if(f==""||$4<f)f=$4}END{printf "GAUGE %s: hottest %d C, card memory %d MB, %d W, least free RAM %d MB\n",n,t,m,p,f}' $G; exit $R
