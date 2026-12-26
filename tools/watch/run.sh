#!/bin/bash
# How hard is the night watch? Plays it with bots, without Unreal, in a few seconds. Numbers come from data/config.json.
# bash tools/watch/run.sh [nights] [key=value ...]
set -e
cd "$(dirname "$0")/../.."
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
SRC=WhiteoutRoad/Source/WhiteoutRoad
mkdir -p "$W/inc"; echo '#include "Stub.h"' > "$W/inc/CoreMinimal.h"
g++ -std=c++17 -O1 -Wall -Wshadow -Wno-unused-variable -include cwchar -I"$W/inc" -isystem tools/moment-preview -I"$SRC" tools/watch/bots.cpp -o "$W/bots" 2> "$W/log" || { grep -m20 error "$W/log"; exit 1; }
grep -A3 'WRWatchSim.*warning' "$W/log" || true
"$W/bots" $(node -e 'const p=require("./data/config.json").hold.watch.play;console.log(Object.entries(p).filter(([k,v])=>typeof v==="number").map(([k,v])=>k+"="+v).join(" "))') "$@"
