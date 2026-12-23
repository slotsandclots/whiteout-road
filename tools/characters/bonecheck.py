import bpy,sys,os,numpy as np
from mathutils import Euler
WHO=os.environ.get('CHARACTER','walt'); ROOT=os.path.expanduser(os.environ.get('CHARACTER_WORK','~/character-work'))+'/'+('' if WHO=='walt' else WHO+'/')
sys.path.insert(0,bpy.utils.system_resource('SCRIPTS')+'/addons_core')
from io_scene_fbx import parse_fbx
def rd(p):
    r,_=parse_fbx.parse(p); O=next(e for e in r.elems if e.id==b'Objects'); d={}
    for e in O.elems:
        if e.id==b'Model':
            n=e.props[1].split(b'\0')[0].decode(); q={}
            for x in next(y for y in e.elems if y.id==b'Properties70').elems:
                if x.props[0] in(b'Lcl Translation',b'Lcl Rotation',b'Lcl Scaling',b'PreRotation'): q[x.props[0].decode()]=np.round(np.array(x.props[4:7],float),2).tolist()
            d[n]=(e.props[2].decode(),q)
    g=next(e for e in r.elems if e.id==b'GlobalSettings'); u=[(x.props[0].decode(),x.props[4]) for x in g.elems[1].elems if x.props[0].decode() in('UpAxis','FrontAxis','UnitScaleFactor','CoordAxis','FrontAxisSign','CoordAxisSign')]; return d,u
PAIRS={'walt':(('shirt_open_collar','SK_Walt_Outfit'),('walt_face','SK_Walt_Face')),'toby':(('m_tal_unw_turtleneck','SK_Toby_Outfit'),('m_tal_unw_turtleneck','SK_Toby_Pack'),('m_005_nrw_FaceMesh','SK_Toby_Face'))}.get(WHO)
if not PAIRS:
    from lib import WEAR
    PAIRS=((WEAR[0],'SK_%s_Outfit'%WHO.title()),(WEAR[4],'SK_%s_Face'%WHO.title()))[:1 if WHO=='player' else 2]
for a,b in PAIRS:
    x,ux=rd(ROOT+'src/%s.fbx'%a); y,uy=rd(ROOT+'export/%s.fbx'%b); off=turn=0
    for n in x:
        if x[n][0]=='LimbNode' and n in y:
            t=[np.array(q[n][1].get('Lcl Translation',[0,0,0])) for q in(x,y)]; r=[np.array(Euler(np.radians(q[n][1].get('Lcl Rotation',[0,0,0]))).to_matrix()) for q in(x,y)]; off=max(off,np.abs(t[0]-t[1]).max()); turn=max(turn,np.abs(r[0]-r[1]).max())
    print(b,'units equal' if ux==uy else (ux,uy),'bones missing',len([n for n in x if x[n][0]=='LimbNode' and n not in y]),'largest shift cm',round(float(off),3),'turn',round(float(turn),4))
