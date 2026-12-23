# n.sh: like g.sh for nights. args event:choice:outcome[:camp]
cd /tmp/mo; W=${W:-360}
for i in "$@"; do set -- $(echo $i | tr : ' '); CAMP=${4:-campfire} python3 mo_shot.py n_$1 $2 ${3:-0} ${T:-n2} o/g_$1_$2_${3:-0}.png $W ${C:-3} real ${CAR:-minivan} 2>&1 | grep -iE "error|warn|no move|quiet|Traceback" & done; wait
