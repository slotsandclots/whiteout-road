cd /tmp/mo; sh mo_build.sh 2>&1 | grep error
PARTIES="walt;walt,mara,dale;,;walt,mara,dale,irene,toby" python3 nc.py ${CARS:-minivan,snowplow} campfire,night_car,cabin,town_street "$@" > /tmp/nc2.txt; tail -1 /tmp/nc2.txt; python3 u.py /tmp/nc2.txt | cut -c1-115
