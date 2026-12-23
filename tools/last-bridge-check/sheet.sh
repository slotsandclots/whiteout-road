#!/bin/bash
# sheet.sh outname width "event choice text# times [low|real] [car]" ...
o=$1; w=$2; shift 2; i=0; rm -f o/tmp_$o_*; for a in "$@"; do i=$((i+1)); set -- $a; timeout 200 python3 mo_shot.py $1 $2 $3 $4 o/tmp_${o}_$i.png $w 4 ${5:-real} ${6:-minivan} 2>&1 | grep -vE "^$" | sed "s/^/[$i] /" | tail -4 & [ $((i%4)) = 0 ] && wait; done; wait
python3 - $o $i <<'P'
import sys,os; from PIL import Image
o,n=sys.argv[1],int(sys.argv[2]); I=[Image.open(f) for f in (f'o/tmp_{o}_{k}.png' for k in range(1,n+1)) if os.path.exists(f)]
S=Image.new('RGB',(max(i.width for i in I),sum(i.height+8 for i in I)),'red'); y=0
for i in I: S.paste(i,(0,y)); y+=i.height+8
S.save(f'o/{o}.png'); print(S.size)
P
