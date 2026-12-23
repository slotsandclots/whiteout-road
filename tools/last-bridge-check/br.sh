# br.sh sheet event:choice:n ... env T W C MARK PARTY ACTOR CAR
cd /tmp/mo; o=$1; shift; W=${W:-480}; k=0; fs=""
for i in "$@"; do k=$((k+1)); IFS=: read e c n m p a <<< "$i"; MARK=${m:-$MARK} PARTY=${p:-walt,mara,dale} ACTOR=${a:-dale} python3 mo_shot.py $e $c ${n:-0} ${T:-n2} o/b_$o$k.png $W ${C:-4} real ${CAR:-minivan} 2>&1 | grep -iE "error|no move|quiet|Trace|length|warn|abort" | sed "s/^/$i: /" & [ $((k%4)) = 0 ] && wait; fs="$fs o/b_$o$k.png"; done; wait
python3 - o/$o.jpg $fs <<'P'
import sys; from PIL import Image
I=[Image.open(f) for f in sys.argv[2:]]; S=Image.new('RGB',(max(i.width for i in I),sum(i.height+8 for i in I)),'red'); y=0
for i in I: S.paste(i,(0,y)); y+=i.height+8
S.save(sys.argv[1],quality=88); print(S.size)
P
