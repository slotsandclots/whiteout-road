import bpy,sys,numpy as np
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
for a,b in(('shirt_open_collar','SK_Walt_Outfit'),('walt_face','SK_Walt_Face')):
    x,ux=rd(ROOT+'src/%s.fbx'%a); y,uy=rd(ROOT+'export/%s.fbx'%b); print(ux,'\n',uy)
    for n in('root','pelvis','spine_01','upperarm_l','lowerarm_r','FACIAL_C_Jaw'): 
        if n in x: print(n,x[n],'|',y.get(n))
    print('missing',len([n for n in x if x[n][0]=='LimbNode' and n not in y]))
