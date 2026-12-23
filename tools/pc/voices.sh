#!/bin/bash
# voices.sh name: records _voices/name.json into _voices/name (start it through heavy.sh), with a guard: too hot, too little memory or a report from Windows ends the recording
T="$(cd "$(dirname "$0")" && pwd)"; S="${WR_WORK:-$HOME/whiteout-work}"; mkdir -p "$S"; cd "/f/Whiteout Road/_voices"
mkdir -p $1; ./env/Scripts/python.exe record.py --folder "F:\\Whiteout Road\\_voices" --lines $1.json --refs "F:\\Whiteout Road\\_voices\\refs" --out "F:\\Whiteout Road\\_voices\\$1" --takes 8 --all-takes >> $1/log.txt 2>&1 & P=$!
while kill -0 $P 2>/dev/null; do sleep 15; C=$(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader,nounits); F=$(awk '/MemFree/{print int($2/1024)}' /proc/meminfo); BAD=$(powershell -NoProfile -ExecutionPolicy Bypass -File "$(cygpath -w "$T/bad.ps1")")
 if [ "${C:-0}" -gt 80 ] || [ "$F" -lt 2000 ] || [ -n "$BAD" ]; then echo "STOPPED BY THE GUARD: $C C, $F MB free, $BAD"; kill $P; wait $P; exit 7; fi; done
wait $P; R=$?; echo "record.py exit $R"; grep -v pad_token $1/log.txt | tail -8 | cut -c1-200; exit $R
