#!/bin/bash
# prevdir.sh "msg" folder [file...]: a whole folder (kept as a folder) and loose files onto the previews branch, work tree untouched
cd "/f/Whiteout Road"; M=$1; D=$2; shift 2; git fetch -q origin previews; P=$(git rev-parse FETCH_HEAD); N=$(basename "$D")
SUB=$(for f in "$D"/*; do printf "100644 blob %s\t%s\n" $(git hash-object -w "$f") "$(basename "$f")"; done | git mktree)
T=$( (git ls-tree $P | grep -v "	$N\$"; printf "040000 tree %s\t%s\n" $SUB "$N"; for f in "$@"; do printf "100644 blob %s\t%s\n" $(git hash-object -w "$f") "$(basename "$f")"; done) | awk -F'\t' '{a[$2]=$0} END{for(k in a)print a[k]}' | git mktree)
C=$(git commit-tree $T -p $P -m "$M"); git push origin $C:refs/heads/previews 2>&1 | tail -1; git ls-remote origin previews
