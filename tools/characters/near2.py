"""close looks: near2.py pose:tx,ty,tz,dist,az,el ..."""
import sys; from toby import *
import toby,walt
toby.NAMES[:]=['jacket','jackettrim','pants','boots','hat','top','scarf','hair','pack']; im=[]
for s in sys.argv[1:]:
    k,v=s.split(':'); a=list(map(float,v.split(','))); reset(); M=pose(POSES[k]); assemble_toby(M) if WHO!='walt' else walt.assemble(M,['jacket','jackettrim','hat','boots','pants','belt']); studio(); shot(OUT+'n.jpg',a[:3],a[3],a[4],a[5],70,(620,700),12); im.append(Image.open(OUT+'n.jpg').copy())
sheet(im,OUT+'near.jpg')
