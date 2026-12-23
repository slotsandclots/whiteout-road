"""Pictures of a stranger. make.py <person> look.py <views> [pose]; views as in toby.py, e.g. full,front,face,rear"""
import toby
from toby import *
toby.NAMES[:]=['jacket','jackettrim','pants','boots','top','skirt','hat','pack']; dz=-.115 if WEAR[4].startswith('f_') else 0
for k in('q','face','side','hood','chest'): t,*r=VIEWS[k]; VIEWS[k]=((t[0],t[1],t[2]+dz+.01),*r)
VIEWS['face']=((0,-.03,1.655+dz),.85,14,1,(760,800),85)
if __name__=='__main__':
    reset(); assemble_toby(pose(POSES[sys.argv[2] if len(sys.argv)>2 else 'arms'])); studio(); im=[]; n=int(os.environ.get('SAMPLES','12'))
    for v in sys.argv[1].split(','): t,d,a,e,rs,ln=VIEWS[v]; shot(OUT+'w_%s.jpg'%v,t,d,a,e,ln,rs,n); im.append(Image.open(OUT+'w_%s.jpg'%v))
    sheet(im,OUT+'look.jpg')
