cd /tmp/mo; rm -f o/a.png; sh mo_build.sh 2>&1 | grep -E "error|undefined"
bash n.sh "$@"; python3 sh.py o/a.png $(for i in "$@"; do set -- $(echo $i | tr : ' '); echo $1_$2_${3:-0}; done)
