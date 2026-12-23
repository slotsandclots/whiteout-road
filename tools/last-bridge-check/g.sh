# g.sh: beginnings sheet
cd /tmp/mo; W=${W:-360}
for i in "$@"; do set -- $(echo $i | tr : ' '); python3 mo_shot.py g_$1 $2 ${3:-0} ${T:-n3} o/g_$1_$2_${3:-0}.png $W ${C:-3} real 2>&1 | grep -iE "error|warn|no move|quiet|Traceback" & done; wait
