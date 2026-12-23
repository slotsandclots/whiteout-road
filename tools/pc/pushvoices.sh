#!/bin/bash
# pushvoices.sh folder "message": _voices/<folder> onto the voice-tool branch, compared by hash
T="$(cd "$(dirname "$0")" && pwd)"; S="${WR_WORK:-$HOME/whiteout-work}"; mkdir -p "$S"; cd "/f/Whiteout Road"; N=$1; [ -n "$N" ] && [ -d "_voices/$N" ] || exit 1
git fetch -q origin voice-tool; P=$(git rev-parse FETCH_HEAD); export GIT_INDEX_FILE=$S/vt.index; rm -f $GIT_INDEX_FILE; git read-tree $P
find "_voices/$N" -type f | while read -r f; do printf '100644 %s\t%s\n' "$(git hash-object -w --no-filters "$f")" "${f#_voices/}"; done > $S/vt.txt
git update-index --index-info < $S/vt.txt; T=$(git write-tree); unset GIT_INDEX_FILE; rm -f $S/vt.index
C=$(printf '%s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\n' "$2" | git commit-tree $T -p $P); git push origin $C:refs/heads/voice-tool 2>&1 | tail -1
git fetch -q origin voice-tool; if cmp <(git ls-tree -r FETCH_HEAD "$N/" | awk '{print $3" "$4}' | sort) <(awk '{print $2" "$3}' $S/vt.txt | sort); then echo "identical, $(wc -l < $S/vt.txt) files, $(git rev-parse --short FETCH_HEAD)"; fi; rm -f $S/vt.txt
