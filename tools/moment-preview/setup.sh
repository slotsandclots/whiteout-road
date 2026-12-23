#!/bin/sh
# Makes a working copy of the preview outside the repository and builds it: sh tools/moment-preview/setup.sh [folder]
# The files name the repository and the work folder by the paths they were written with; here they get the real ones.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd); W=${1:-/tmp/moment-preview}
mkdir -p "$W/o" "$W/pv"
cp -r "$HERE"/*.* "$HERE/inc" "$W/"; cp "$HERE"/measure/* "$W/"
cd "$W"
sed -i "s#/home/claude/whiteout-road#$REPO#g; s#/tmp/\(mp\|pv\|dump\.json\|table\.json\|say\.txt\|stub\)#$W/\1#g; s#$W/mp#$W#g" *.h *.inc *.cpp *.sh *.py *.js
sh mo_build.sh
echo "built in $W"
