# Runs the game's own WRStopSets.cpp over data/stop_sets.json without Unreal: does every line hold, what would each event show?
# bash tools/stopsets/check.sh [file with the model paths that are there, one a line]. Without one all models count as there.
# Writes the finished places to $STOPSETS_WORK/places.json (default /tmp/wr-stopsets), which look.py draws. Needs g++ with C++20.
set -e
H=$(cd "$(dirname "$0")" && pwd); R=$(cd "$H/../.." && pwd); S=$R/WhiteoutRoad/Source/WhiteoutRoad; W=${STOPSETS_WORK:-/tmp/wr-stopsets}; rm -rf "$W/src"; mkdir -p "$W/src"
cp "$H/check.cpp" "$H/stub/WRDirector.h" "$S/WRStopSets.cpp" "$S/WRJson.cpp" "$S/WRJson.h" "$W/src"
for f in Components/SceneComponent.h Engine/StaticMesh.h Misc/PackageName.h Misc/Paths.h WhiteoutRoad.h; do mkdir -p "$W/src/$(dirname $f)"; echo '#pragma once' > "$W/src/$f"; done
sed -n '/struct FStopMove/,/void TickStopSet/p' "$S/WRDirector.h" > "$W/src/members.inl"
cd "$W/src"; g++ -std=c++20 -O1 -Wall -Wshadow -Wno-sign-compare -I. -I"$R/tools/check/cpp-check/inc" -I"$R/tools/check/cpp-check" check.cpp -o ../check; cd ..
./check "$R/data" "$W/places.json" ${1:+"$(realpath "$1")"}
