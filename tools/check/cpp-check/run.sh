# Builds the rules with stand-in Unreal types and compares them with reference/engine.js in all six openings.
# Linux, g++ with C++20, Node. Usage: bash tools/check/cpp-check/run.sh [runs per opening, default 600]. Works in a temporary folder.
set -e
H=$(cd "$(dirname "$0")" && pwd); export R=$(cd "$H/../../.." && pwd); S=$R/WhiteoutRoad/Source/WhiteoutRoad
export W=${CHECK_WORK:-/tmp/wr-cpp-check}; mkdir -p "$W/Content"; rm -rf "$W/Content/Data" "$W/rules"; cp -r "$R/data" "$W/Content/Data"
g++ -std=c++20 -O2 -Wall -Wshadow -Wno-sign-compare -I"$H/inc" -I"$S" -I"$H" "$H/unity.cpp" -o "$W/rules" 2>&1 | grep -E "error|warning" | head -40 || true
test -x "$W/rules" || { echo "BUILD FAILED"; exit 1; }
cd "$W"
one(){ o=$1; ./rules c -runs=$2 -trace=$W/c_$o.txt -traceRuns=300 -opening=$o 2>$W/l_$o.txt || true; node "$R/reference/trace.js" 300 $W/j_$o.txt $o >/dev/null; if cmp c_$o.txt j_$o.txt; then echo "$o MATCH $(wc -l <c_$o.txt)"; else echo "$o DIFFERS"; fi; grep -E "events seen|problems|PASS|FAIL|exit|runtime error|ERROR" l_$o.txt | tr '\n' ' '; echo; }
export -f one; for o in wreck avalanche checkpoint hospital iceroad funeral; do echo $o; done | xargs -P4 -I{} bash -c "one {} ${1:-600}"
