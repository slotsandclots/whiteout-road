"""Waistband, belt, buckle and loops for Walt, and the shirt tucked into them. Run after pants_build.py and jacket_build.py."""
from parts import *
reset(); Z=np.load(WORK+'part_pants.npz'); JZ=np.load(WORK+'part_jacket.npz'); PP=Z['P'].copy(); nk=len(PP)//2; SH=V[:9181].copy(); JP=JZ['P'][:len(JZ['P'])//2]
C=np.array([0,-.045]); NA=128; th=np.arange(NA)/NA*2*np.pi                 # 0 = front, going to his left
zc=1.030-.024*np.cos(th)                                                    # low under the belly, higher at the back
ang=lambda P:np.arctan2(P[:,0]-C[0],-(P[:,1]-C[1])); rad=lambda P:np.hypot(P[:,0]-C[0],P[:,1]-C[1]); dA=lambda a,b:np.abs((a-b+np.pi)%(2*np.pi)-np.pi)
def ring(P,q,win,dz,fallback=np.nan):
    a,r=ang(P),rad(P); out=np.full(NA,fallback)
    for i,t in enumerate(th):
        m=(dA(a,t)<win)&(np.abs(P[:,2]-zc[i])<dz)
        if m.sum()>2: out[i]=np.percentile(r[m],q)
    return out
rp=ring(PP[:nk],80,.09,.02); front=dA(th,0)<.75; rs=ring(SH[np.abs(SH[:,0])<.24],85,.09,.014); r=np.where(front&~np.isnan(rs),np.fmax(rp,rs+.001),rp); r=np.interp(th,th[~np.isnan(r)],r[~np.isnan(r)],period=2*np.pi)
rj=ring(JP[np.abs(JP[:,0])<.27],15,.10,.03); r=np.fmin(r,np.where(dA(th,0)>.55,rj-.013,9)); r=gf(r,4,mode='wrap'); print('waist',round(float(np.sum(r)*2*np.pi/NA),3),'m, front r',r[0],'side',r[NA//4],'back',r[NA//2])
dirs=np.c_[np.sin(th),-np.cos(th),0*th]; at=lambda off,dz,lean=0:np.c_[C[0]+dirs[:,0]*(r+off),C[1]+dirs[:,1]*(r+off),zc+dz]
hip=np.isin(np.arange(len(V)),np.arange(9181,9181+13143))&(V[:,2]>.93); tw=cKDTree(V[hip]); near=lambda P:smooth_weights(P,40,.045,tw,W[hip])
def band(offs,v0,v1,wraps=2):
    """closed strip from (offset,height) rows"""
    nv=len(offs); P=np.stack([at(o,z) for o,z in offs],1).reshape(-1,3); F=grid(NA,nv,True); 
    if (normals(P,F)*np.repeat(dirs,nv,0)).sum()<0: F=[f[::-1] for f in F]; 
    U=[]
    for k,f in enumerate(F):
        i=k//(nv-1)
        for x in f:
            a,b=divmod(x,nv); a=NA if (i==NA-1 and a==0) else a; h=(i*wraps//NA); U.append((.01+.74*((a*wraps/NA)-h),v0+(v1-v0)*b/(nv-1)))
    return P,F,np.array(U),near(P)
wbh=.022; pieces=[band([(-.004,-wbh-.001),(.0035,-wbh),(.0045,-wbh+.004),(.0045,wbh-.004),(.0035,wbh),(-.006,wbh-.001)],.80,.88)]
bh=.0175; pieces.append(band([(.0035,-bh),(.0070,-bh+.0006),(.0083,-bh+.003),(.0086,0),(.0083,bh-.003),(.0070,bh-.0006),(.0035,bh)],.70,.78))
def surf(t,off,z):
    t=t%(2*np.pi); R_=np.interp(t,th,r,period=2*np.pi)+off; return np.array([C[0]+math.sin(t)*R_,C[1]-math.cos(t)*R_,np.interp(t,th,zc,period=2*np.pi)+z])
def slab(t0,t1,z0,z1,off,h,uv,n=5,m=7,tip=False):
    """a small bent plate lying on the belt; uv=(u,v,du,dv)"""
    P=[]
    for i in range(n):
        for j in range(m):
            a=i/(n-1); b=j/(m-1); z=z0+(z1-z0)*b
            if tip: z*=1-.75*max(0,a-.7)/.3
            P.append(surf(t0+(t1-t0)*a,off+h,z))
    P=np.array(P); F=grid(n,m); d=P[len(P)//2]-[C[0],C[1],P[len(P)//2][2]]
    if (normals(P,F)@d).sum()<0: F=[f[::-1] for f in F]
    U=np.array([(uv[0]+uv[2]*(x//m)/(n-1),uv[1]+uv[3]*(x%m)/(m-1)) for f in F for x in f]); return thick(P,F,U,near(P),h)
arc=lambda m,t:m/np.interp(t%(2*np.pi),th,r,period=2*np.pi)
for t in(.42,1.15,-1.15,-.42): w=arc(.006,t); pieces.append(slab(t-w,t+w,-wbh-.004,wbh+.003,.0085,.0022,(.02,.90,.10,.06),3,7))
# belt end that comes through the buckle, then the keeper
pieces.append(slab(arc(.018,0),arc(.125,0),-bh*.93,bh*.93,.0086,.0032,(.05,.70,.16,.08),12,7,True)); pieces.append(slab(arc(.040,0),arc(.050,0),-bh-.002,bh+.002,.0118,.0022,(.30,.71,.02,.06),3,7))
def tube(pts,rad_,closed=True,k=8):
    p=np.array(pts); n=len(p); P=[]
    for i in range(n):
        t=p[(i+1)%n]-p[i-1] if closed else p[min(i+1,n-1)]-p[max(i-1,0)]; t/=np.linalg.norm(t); a=np.array([0,-1.,0]); a-=t*(a@t); a/=np.linalg.norm(a); b=np.cross(t,a)
        for j in range(k): P.append(p[i]+rad_*(a*math.cos(2*math.pi*j/k)*.75+b*math.sin(2*math.pi*j/k)))
    P=np.array(P); F=[(i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j) for i in range(n if closed else n-1) for j in range(k)]
    if (normals(P,F)*(P-np.repeat(p,k,0))).sum()<0: F=[f[::-1] for f in F]
    return P,F,np.tile([.97,.97],(4*len(F),1)),near(P)
fr=[]; W2,H2=.021,.0245
for q in range(28):
    a=2*math.pi*q/28; e=.42; x=W2*np.sign(math.cos(a))*abs(math.cos(a))**e; z=H2*np.sign(math.sin(a))*abs(math.sin(a))**e; fr.append(surf(arc(x,0),.0150,z))
pieces.append(tube(fr,.0027)); pieces.append(tube([surf(arc(-.021+.042*k/7,0),.0165+.0012*math.sin(math.pi*k/7),0) for k in range(8)],.0019,False))
X=list(concat(pieces)); from mathutils.bvhtree import BVHTree
JF=[tuple(dict.fromkeys(f)) for f in JZ['F'].tolist()]; JF=[f for f in JF if max(f)<len(JP)]; arms=pose({'upperarm_l':((0,1,0),28),'upperarm_r':((0,1,0),-28),'lowerarm_l':((0,1,0),-4),'lowerarm_r':((0,1,0),4)}); under=np.nonzero(dA(ang(X[0]),0)>.62)[0]
for M_ in(None,arms):                                  # everything the coat covers stays well under it
    q=JP if M_ is None else skin(JP,JZ['W'][:len(JP)],M_); bv=BVHTree.FromPolygons([tuple(p) for p in q],JF)
    for _ in range(3):
        for i in under:
            h,n,_x,d=bv.find_nearest(Vector(X[0][i])); sd=(Vector(X[0][i])-h).dot(n)
            if d<.07 and sd>-.018: X[0][i]-=np.array(n)*(sd+.018)
store('belt',X[0],X[1],X[2],X[3],'M_Walt_JacketTrim'); print('belt',len(X[0]),sum(len(f)-2 for f in X[1]))
# --- trousers: what the waistband covers goes, the rest runs up under it
def edge(P): a=ang(P)%(2*np.pi); return np.interp(a,th,r,period=2*np.pi),np.interp(a,th,zc,period=2*np.pi)
F=[tuple(dict.fromkeys(f)) for f in Z['F'].tolist()]; uv=Z['uv']; R_,zz=edge(PP); R0=rad(PP); k=np.clip((PP[:,2]-(zz-wbh-.055))/.05,0,1); k=k*k*(3-2*k); inn=np.arange(len(PP))>=nk; tgt=R_+.0015-.0035*inn; nr=R0+(tgt-R0)*k; PP[:,:2]=C+(PP[:,:2]-C)*(nr/R0)[:,None]
keepF=[];keepU=[];q=0
for f in F:
    f4=len(f)
    if PP[list(f),2].min()<zz[list(f)].min()-.006 : keepF.append(f);keepU.append(uv[q:q+f4])
    q+=f4
u=np.unique(np.concatenate([list(f) for f in keepF])); mp=-np.ones(len(PP),int); mp[u]=np.arange(len(u)); store('pants',PP[u],[tuple(mp[list(f)]) for f in keepF],np.vstack(keepU),Z['W'][u],str(Z['mat'])); print('pants left',len(keepF))
# --- shirt: blouses a little over the belt, then goes in behind it
R_,zz=edge(SH); R0=rad(SH); body=(np.abs(SH[:,0])<.26)&(SH[:,2]<1.2); h=SH[:,2]-zz; a=ang(SH); wob=.0022*np.sin(a*17+1)+.0016*np.sin(a*29)
bl=(.0085+wob)*np.exp(-((h-.040)/.022)**2)*(h>-.0); inn=np.clip((.026-h)/.016,0,1); inn=inn*inn*(3-2*inn)
nr=R0+bl; nr=nr+(np.minimum(nr,R_-.0025)-nr)*inn; nr=np.where((h<.034)&(h>.012),np.maximum(nr,np.where(h>.026,R_+.002,0)),nr); SH[body,:2]=(C+(SH[:,:2]-C)*(nr/R0)[:,None])[body]
np.savez_compressed(WORK+'shirt.npz',P=SH,drop=body&(h<-.002))
