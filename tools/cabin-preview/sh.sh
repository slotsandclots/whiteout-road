# sh.sh script t0 t1 every cols out : a sheet, four processes side by side
cd /tmp/cab; rm -rf q; for i in 0 1 2 3; do mkdir -p q/$i; a=$(python3 -c "print($2+($3-$2)*$i/4)"); b=$(python3 -c "print($2+($3-$2)*($i+1)/4)"); EVERY=$4 ./prev $1 q/$i 24 $a $b 1 ${7:-50} > q/$i.log & done; wait
python3 - <<P
import glob,os
n=0
os.makedirs('q/all')
for i in range(4):
    a=$2+($3-$2)*i/4
    for f in sorted(glob.glob(f'q/{i}/*.ppm')): os.rename(f,'q/all/%05d.ppm'%round((a-$2)*24+int(f[-9:-4])))
P
python3 sheet.py q/all $6 1 $5 24 $2
