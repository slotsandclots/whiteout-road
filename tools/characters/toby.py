"""Puts Toby together and photographs him. toby.py <views> [pose]"""
from walt import *
from PIL import Image
NAMES=['jacket','jackettrim','pants','boots','pack']
VIEWS.update({'chest':((0,0,1.42),1.5,20,6,(800,800),70),'hood':((0,0,1.42),1.6,150,14,(800,800),70),'rear':((0,0,.92),3.6,205,4,(560,900),60),'mid':((0,0,1.2),2.4,-35,2,(620,800),70)})
POSES={'arms':{'upperarm_l':((0,1,0),28),'upperarm_r':((0,1,0),-28),'lowerarm_l':((0,1,0),-4),'lowerarm_r':((0,1,0),4)}}
def assemble_toby(M):
    s=np.cumsum(D['sizes']); q=V if M is None else skin(V,smooth_weights(V,12,.02),M); have=[p for p in NAMES if os.path.exists(WORK+'part_%s.npz'%p)]
    def raw(a,b,m,n): tt=T[((T>=a)&(T<b)).all(1)]; o=obj(n,q,tt); o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[1]*len(tt))
    raw(s[1],s[2],skinmat(),'hands')
    if 'pants' not in have: raw(s[0],s[1],mat('p',(.03,.04,.07)),'jeans')
    if 'boots' not in have: raw(s[2],s[3],mat('s',(.03,.03,.03)),'shoes')
    add_face(M); [part(p,M) for p in have]
def sheet(im,path):
    H=800; im=[i.resize((i.width*H//i.height,H)) for i in im]; O=Image.new('RGB',(sum(i.width for i in im),H)); x=0
    for i in im: O.paste(i,(x,0)); x+=i.width
    O.save(path)
P0={'upperarm_l':((0,1,0),30),'upperarm_r':((0,1,0),-30)}
POSES.update({'climb':{'upperarm_l':((0,1,0),-45),'upperarm_r':((0,1,0),20),'lowerarm_l':((1,0,0),-30),'lowerarm_r':((1,0,0),-80),'thigh_l':((1,0,0),-85),'calf_l':((1,0,0),85),'thigh_r':((1,0,0),8),'spine_02':((1,0,0),8)},'nod':{**P0,'neck_01':((1,0,0),10),'head':((1,0,0),16)},'walk':{**P0,'thigh_l':((1,0,0),-28),'calf_l':((1,0,0),12),'thigh_r':((1,0,0),18),'calf_r':((1,0,0),30)},
 'sit':{**P0,'thigh_l':((1,0,0),-82),'thigh_r':((1,0,0),-82),'calf_l':((1,0,0),80),'calf_r':((1,0,0),80),'lowerarm_l':((1,0,0),-58),'lowerarm_r':((1,0,0),-58)},
 'crouch':{'upperarm_l':((1,0,0),-40),'upperarm_r':((1,0,0),-40),'spine_02':((1,0,0),18),'thigh_l':((1,0,0),-100),'thigh_r':((1,0,0),-70),'calf_l':((1,0,0),115),'calf_r':((1,0,0),105),'lowerarm_l':((1,0,0),-45),'lowerarm_r':((1,0,0),-45),'foot_r':((1,0,0),-30)},
 'reach':{'upperarm_l':((0,1,0),-25),'upperarm_r':((0,1,0),-30),'lowerarm_l':((1,0,0),-50),'spine_03':((0,0,1),20)}})
if __name__=='__main__' and sys.argv[1]=='poses':
    im=[]
    for k in sys.argv[2].split(','): reset(); assemble_toby(pose(POSES[k])); studio(); shot(OUT+'p_%s.jpg'%k,(0,-.05,.95),4,40,4,58,(560,800),10); im.append(Image.open(OUT+'p_%s.jpg'%k))
    sheet(im,OUT+'poses.jpg')
elif __name__=='__main__':
    reset(); assemble_toby(pose(POSES[sys.argv[2] if len(sys.argv)>2 else 'arms'])); studio(); im=[]
    for v in sys.argv[1].split(','): t,d,a,e,rs,ln=VIEWS[v]; shot(OUT+'w_%s.jpg'%v,t,d,a,e,ln,rs,12); im.append(Image.open(OUT+'w_%s.jpg'%v))
    sheet(im,OUT+'toby.jpg')
