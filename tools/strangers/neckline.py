"""What shows at the open neck of a coat besides a roll neck: a hospital gown's V, a shirt collar with a tie, a priest's collar.
The knitted top made by coat.py is cut open here; the skin under it belongs to the head."""
import bpy, bmesh, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as gf

TIE=(.80,.86,.08,.05)          # place on the texture, shared with the name patch
CLOTH=(.06,.70,.30,.08)

def cut(c,lines,high):
    """cuts the top (last piece in c.L); lines: (z at the middle, slope) for the front, high: where it ends all round"""
    p,f,U,W=c.L[-1]; p=np.array(p,float); yc=p[p[:,2]>high-.02][:,1].mean(); bm=bmesh.new(); vs=[bm.verts.new(q) for q in p]; uv=bm.loops.layers.uv.new('u'); k=0
    for t in f:
        try: fa=bm.faces.new([vs[i] for i in t])
        except ValueError: k+=len(t); continue
        for l in fa.loops: l[uv].uv=U[k]; k+=1
    def slice_(co,no,ok): fs=[x for x in bm.faces if ok(x.calc_center_median())]; g=set(fs); g|={e for x in fs for e in x.edges}|{v for x in fs for v in x.verts}; bmesh.ops.bisect_plane(bm,geom=list(g),plane_co=co,plane_no=no,dist=1e-6)
    slice_((0,0,high),(0,0,1),lambda m:True)
    for z0,sl in lines:
        for s in(1,-1): slice_((0,0,z0),(-s*sl,0,1),lambda m:m.y<yc and m.x*s>-.004)
    def over(m): return m.z>high or any(m.y<yc and m.z>z0+sl*abs(m.x) for z0,sl in lines)
    bmesh.ops.delete(bm,geom=[x for x in bm.faces if over(x.calc_center_median())],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bmesh.ops.triangulate(bm,faces=[x for x in bm.faces if len(x.verts)>4]); bm.verts.index_update()
    P=np.array([v.co for v in bm.verts]); F=[tuple(v.index for v in x.verts) for x in bm.faces]; Un=np.array([l[uv].uv[:] for x in bm.faces for l in x.loops]); rim=np.array([v.index for v in bm.verts if any(e.is_boundary for e in v.link_edges) and any(abs(v.co.z-h)<.0015 for h in [high]+[z0+sl*abs(v.co.x) for z0,sl in lines if v.co.y<yc])]); bm.free()
    c.L[-1]=(P,F,Un,W[cKDTree(p).query(P)[1]]); return P[rim],yc

def ring(R,yc,n=96):
    """the cut edge as an even closed line, from the back round"""
    a=np.arctan2(R[:,0],-(R[:,1]-yc)); o=np.argsort(a); a,R=a[o],R[o]; b=np.linspace(-np.pi,np.pi,n+1)[:-1]; aa=np.r_[a-2*np.pi,a,a+2*np.pi]; return b,np.stack([gf(np.interp(b,aa,np.r_[R[:,i],R[:,i],R[:,i]]),1.2,mode='wrap') for i in range(3)],1)

def around(c,b,C,prof,rect,t=None):
    u=np.c_[np.sin(b),-np.cos(b),0*b]; c.sheet(np.array([[C[i]+u[i]*r+[0,0,z] for r,z in prof(b[i])] for i in range(len(b))]),rect,t=t)

def dress(c,kind,S,neck):
    P=np.array(c.L[-1][0])
    if kind=='v':
        R,yc=cut(c,[(neck-.052*S,1.25)],neck+.024*S); b,C=ring(R,yc); C=np.r_[C,C[:1]]; u=np.c_[np.sin(np.r_[b,b[:1]]),-np.cos(np.r_[b,b[:1]]),0*C[:,0]]; c.tube(list(C+u*.0008),.0028,(CLOTH[0],CLOTH[1],.02,.02),6); return
    R,yc=cut(c,[],neck+.026*S); b,C=ring(R,yc); h=1. if kind=='tie' else .8; gap=.055 if kind=='tie' else .19
    if kind=='priest': cut(c,[(neck-.006*S,1.0)],neck+.0255*S); bb=np.r_[b,b[:1]+2*np.pi]; around(c,bb,np.r_[C,C[:1]],lambda x:[(.0065,-.016-.014*(abs(x)<.30 or abs(x)>2*np.pi-.30)),(.0062,-.010),(.0055,.004),(.0035,.0075),(.0005,.006)],TIE)
    i=np.abs(b)>gap; o=np.argsort(b[i]%(2*np.pi)); b_,C_=(b[i]%(2*np.pi))[o],C[i][o]; k=lambda x:np.clip((abs(x-np.pi)-1.9)/(np.pi-1.9-gap),0,1)
    more=0. if kind=='tie' else .0045; top_=.0075 if kind=='tie' else .010
    around(c,b_,C_,lambda x:[(r+more,z) for r,z in((.0035,-.022),(.0040,-.006),(.0045,top_-.002),(.0062,top_),(.0082,top_-.003),(.0095,-.010*h),(.0125+.003*k(x),-(.026+.016*k(x)**2)*h),(.0110+.003*k(x),-(.027+.016*k(x)**2)*h),(.0075,-.012*h))],CLOTH)
    if kind=='tie':
        s=cKDTree(P); f=C[np.argmin(np.abs(b))]; G=[]
        for z,w,o_ in((.0055,.0125,.0015),(.003,.0175,.0060),(-.008,.0170,.0098),(-.020,.0125,.0100),(-.027,.0105,.009),(-.031,.0110,.006),(-.050,.0150,.0065),(-.075,.0185,.0065),(-.100,.0205,.006)):
            fr=P[(np.abs(P[:,0])<.012)&(P[:,1]<yc)]; y=fr[np.argsort(np.abs(fr[:,2]-(f[2]+z)))[:4],1].min(); G.append([[x*w,y-o_*(1-.35*x*x),f[2]+z] for x in np.linspace(-1,1,7)])
        c.sheet(np.array(G),TIE,t=.0025)
