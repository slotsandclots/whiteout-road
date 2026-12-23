#!/bin/sh
# Mixes a scene outside Unreal with the game's own mixer (WRAudio.cpp against the small stand-ins in inc/ and ue.h).
#   sh tools/sound/checks/run.sh crash quiet ...        needs g++; writes out/<scene>.wav next to this file
# Scene lines are described at the top of main.cpp. @radio is Content/Audio/Radio. @voices is the folder with the voice tests
# (project files voice-samples/qwen, or VOICES=<folder>); a line whose file is missing is left out of the mix.
cd "$(dirname "$0")" || exit 1; R=../../..; S=$R/WhiteoutRoad/Source/WhiteoutRoad; V=${VOICES:-/mnt/project-files/voice-samples/qwen}; mkdir -p out
g++ -std=c++20 -O2 -w -Iinc -I. -I$S main.cpp $S/WRAudio.cpp $S/WRJson.cpp -o out/mix || exit 1
for s in "$@"; do rm -f out/$s.wav; sed "s#@radio#$R/WhiteoutRoad/Content/Audio/Radio#; s#@voices#$V#" scenes/$s.txt | WRC=$R/WhiteoutRoad/Content ./out/mix out/$s.wav 2>&1 | grep -v 'Sound ready\|^Voice'; ls -l out/$s.wav; done
