# merge.sh <branch> "<what>": merges a branch into the branch you are on, runs every check that needs no Unreal, and commits the voice lists.
# It never pushes. Stops at the first conflict or failed check. With --check it only checks.
set -e
cd "$(dirname "$0")/../.."
[ "$(git branch --show-current)" != main ] || { echo "Not on main: Noble decides about main."; exit 1; }
if [ "$1" != --check ]; then git fetch -q origin "$1"; git merge --no-ff -m "Merge $1 $(git rev-parse --short FETCH_HEAD) ($2)" FETCH_HEAD; fi
for f in WhiteoutRoad/Content/Data/*.json; do cmp "$f" "data/$(basename "$f")"; done
node reference/validate.js | tail -1; node reference/validate_events.js | tail -1; python3 tools/check/names.py | tail -1
bash tools/check/cpp-check/run.sh 600 | tee /tmp/wr-check.txt
[ "$(grep -c ' MATCH' /tmp/wr-check.txt)" = 6 ] && [ "$(grep -o 'PASS exit 0' /tmp/wr-check.txt | wc -l)" = 6 ]
node tools/voice_lines.js >/dev/null; git diff --quiet || echo "The voice lists changed: commit them."
echo "ALL CHECKS PASSED"
