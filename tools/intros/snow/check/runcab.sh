# usage: runcab.sh out t...
HERE=$(cd "$(dirname "$0")" && pwd); cd ${PV:-/tmp/pv}; out=$1; shift; echo '{"drive":[0,14.4],"pickup":[14.4,42.6],"flags":[42.6,61.0],"crack":[61.0,73.8],"ring":[73.8,93.4]}' > /tmp/shots.json
mkdir -p /tmp/r1; rm -f /tmp/r1/c*.png; DUMP=/tmp/r1/d python3 shot.py iceroad $(echo $* | tr ' ' ,) /tmp/r1/x.png 700 2 >/dev/null 2>&1; i=0
for t in $*; do ${BPY:-/tmp/bv/bin/python} $HERE/cab.py /tmp/r1/d$i.txt $t /tmp/r1/c$i.png >/tmp/r1/log 2>&1 || tail -3 /tmp/r1/log; i=$((i+1)); done
python3 -c "
from PIL import Image
n=$i
o=Image.new('RGB',(1520,318*((n+1)//2)))
for i in range(n): o.paste(Image.open('/tmp/r1/c%d.png'%i).convert('RGB'),(i%2*760,i//2*318))
o.save('$out')"
