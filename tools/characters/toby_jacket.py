"""Toby's quilted puffer jacket with a hoodie under it. Built in the A-pose: down holds its own shape, so no cloth simulation. Saves part_jacket and part_jackettrim."""
from parts import *
reset(); NS=int(D['sizes'][0]); z=V[:,2]; top=np.arange(len(V))<NS; r_=np.random.default_rng(4)
S_,E1,H_=[B[bi(b)][:3,3] for b in('upperarm_l','lowerarm_l','hand_l')]; dr=(E1-S_)/np.linalg.norm(E1-S_); d2=(H_-E1)/np.linalg.norm(H_-E1); L1=np.linalg.norm(E1-S_)
tk=(top|((z>.80)&(z<1.12)&(np.abs(V[:,0])<.24)&(np.arange(len(V))<NS+int(D['sizes'][1]))))[T].all(1); pts=sample(V,T[tk],.007)
def offs(G):
    x,zz=np.abs(G[...,0]),G[...,2]; o=np.where(zz>1.32,.034-(zz-1.32)*.16,.034).clip(.010); o=np.where(x>.22,np.minimum(o,.024),o)
    return np.where((x>.13)&(x<.30)&(zz<1.40),o-.012*np.clip(np.minimum((x-.13)/.04,(.30-x)/.04),0,1),o)
def hang(d,G,h):
    d=d.copy(); tor=np.abs(G[:,:,0,0])<.20
    for k in range(d.shape[2]-2,-1,-1):
        if G[0,0,k,2]<1.30: d[:,:,k]=np.where(tor,np.minimum(d[:,:,k],d[:,:,k+1]+h*.12),d[:,:,k])
    return d
P,F=shell(pts,(-.62,-.34,.80),(.62,.28,1.68),.0075,offs,hang,1.3,True); o=obj('j',P,F); bm=bmesh.new(); bm.from_mesh(o.data)
def cut(co,no,sel):
    fs=[f for f in bm.faces if sel(f.calc_center_median())]; g=set(fs)|{e for f in fs for e in f.edges}|{v for f in fs for v in f.verts}; bmesh.ops.bisect_plane(bm,geom=list(g),plane_co=co,plane_no=no)
    n=Vector(no); c=Vector(co); bmesh.ops.delete(bm,geom=[f for f in bm.faces if sel(f.calc_center_median()) and (f.calc_center_median()-c).dot(n)>0],context='FACES')
cut((0,0,.900),(0,0,-1),lambda c:abs(c.x)<.30); cut((0,.01,1.512),(0,-.36,1),lambda c:abs(c.x)<.17 and c.z>1.42)
for s in(1,-1): e,w=E1*[s,1,1],H_*[s,1,1]; cut(tuple(e+(w-e)*.95),tuple((w-e)/np.linalg.norm(w-e)),lambda c:c.x*s>.32)
bm.faces.ensure_lookup_table(); seen=set(); best=[]
for q in bm.faces:
    if q in seen: continue
    st=[q]; seen.add(q); comp=[]
    while st:
        a=st.pop(); comp.append(a)
        for e in a.edges:
            for b in e.link_faces:
                if b not in seen: seen.add(b); st.append(b)
    if len(comp)>len(best): best=comp
bk=set(best); bmesh.ops.delete(bm,geom=[q for q in bm.faces if q not in bk],context='FACES'); bmesh.ops.dissolve_degenerate(bm,dist=.0015,edges=bm.edges[:]); bm.to_mesh(o.data); bm.free(); active(o)
bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=15000,use_preserve_boundary=True,use_mesh_symmetry=False,smooth_normals=False)
A=coords(o); F=[tuple(p.vertices) for p in o.data.polygons]; A,bd,be=lap(A,F,8,.5); n=normals(A,F); print('quads',len(F),A.min(0),A.max(0))
nb={}
for a,b in be: nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
loops=[];seen=set()
for s in nb:
    if s in seen: continue
    L=[s];seen.add(s)
    while True:
        q=[x for x in nb[L[-1]] if x not in seen]
        if not q: break
        L.append(q[0]);seen.add(q[0])
    loops.append(np.array(L))
loops=[l for l in loops if len(l)>12]; cz=[A[l].mean(0) for l in loops]; print('loops',[(len(l),c.round(2)) for l,c in zip(loops,cz)])
neck=loops[int(np.argmax([c[2] for c in cz]))]; hem=loops[int(np.argmin([c[2] for c in cz]))]; cuffs=[l for l,c in zip(loops,cz) if abs(c[0])>.3]
wj=sleeve_weights(A,A,F,V,NS)
def measure(P):
    """sleeve or body, distance to the nearest quilting seam, and how far round the seam a point is"""
    q=np.c_[np.abs(P[:,0]),P[:,1:]]; al=(q-S_)@dr; bl=(q-E1)@d2; k=np.clip((al-L1+.02)/.04,0,1); s=al*(1-k)+(L1+bl)*k; ax=np.where((al<L1)[:,None],S_+al[:,None]*dr,E1+bl[:,None]*d2); v=q-ax
    side=np.cross(dr,[0,1,0]); th=np.arctan2(v[:,1],v@side); arm=al-.025+.10*np.clip(1.44-q[:,2],0,1)*0; sl=(arm>0)&(q[:,0]>.195)
    pb,ps=.069,.064; tb=(q[:,2]-1.385)/pb; ts=arm/ps; f=np.where(sl,ts,tb); fr=f-np.floor(f); ds=np.minimum(fr,1-fr)*np.where(sl,ps,pb)
    da=np.where(q[:,0]>.16,np.abs(arm),1); return sl,ds,da,np.where(sl,th*.065,np.arctan2(P[:,0],-P[:,1])*.17),np.where(sl,np.floor(ts)+40*np.sign(P[:,0]),np.floor(tb)),arm
sl,ds,da,rd,row,arm=measure(A); dH=cKDTree(A[hem]).query(A)[0]; dC=np.minimum(*[cKDTree(A[c]).query(A)[0] for c in cuffs]); dN=cKDTree(A[neck]).query(A)[0]; dZ=np.where(A[:,1]<0,np.abs(A[:,0]),1)
rnd=lambda f,k,sd:np.sin(f*k+np.random.default_rng(sd).uniform(0,6))
lump=sum(rnd(A[:,0]+.7*A[:,2],k,k)*rnd(A[:,1]*1.3+.5*A[:,2],k*1.2,k+1)*rnd(A[:,2]*1.1-A[:,0],k*.9,k+2) for k in(28,47,75))/1.6
edge=np.minimum(np.minimum(ds,da),np.minimum(np.maximum(dH-.030,0),np.maximum(dC-.028,0))); edge=np.minimum(edge,np.maximum(dZ-.016,0)*1.4+.004); puff=(1-(1-np.clip(edge/.034,0,1))**2.4)
puck=np.sin(rd*2*np.pi/.021+2.5*np.sin(rd*31+row*2.1)+row*1.7)*np.exp(-edge/.012)
slim=1-.55*np.clip((A[:,2]-1.33)/.06,0,1)*np.clip((np.abs(A[:,0])-.12)/.06,0,1)*np.clip((.30-np.abs(A[:,0]))/.06,0,1); R=A+n*(.0175*slim*puff*(1+.38*lump)+.0016*puck*np.clip(edge/.006,0,1)-.004)[:,None]
R-=n*(.010*np.exp(-(np.maximum(dH-.015,0)/.018)**2)+.006*np.exp(-(np.maximum(dC-.012,0)/.018)**2))[:,None]
R=armpit(R,A,F,None,.0)
s1,s2=np.cumsum(D['sizes'])[1:3]; HQ=V[s1:s2]
for l in cuffs:          # the sleeve ends round the wrist, not beside it
    sd='_l' if A[l,0].mean()>0 else '_r'; E_,H_=[B[bi(b+sd)][:3,3] for b in('lowerarm','hand')]; d=(H_-E_)/np.linalg.norm(H_-E_); hq=HQ[(np.abs((HQ-H_)@d)<.02)&(np.linalg.norm(HQ-H_,axis=1)<.075)]; c=(hq.max(0)+hq.min(0))/2; g=(R[l].max(0)+R[l].min(0))/2; go=(c-g)-((c-g)@d)*d; z=(R-g)@d; k=np.clip((z+.17)/.15,0,1); k=k*k*(3-2*k)*(np.linalg.norm(R-g-z[:,None]*d,axis=1)<.13)*(np.sign(A[:,0])==np.sign(A[l,0].mean())); R=R+k[:,None]*go; print('cuff moved to the wrist, cm',round(np.linalg.norm(go)*100,1))
    v=R-(g+go)-((R-g-go)@d)[:,None]*d; kk=np.clip((z+.035)/.03,0,1)*(k>0); R=R-v*(kk*.16)[:,None]
np.savez_compressed(WORK+'puffer.npz',A=A,R=R,F=np.array([f if len(f)==4 else f+(f[-1],) for f in F]),wj=wj,n=n,neck=neck)
nR=normals(R,F); surf=cKDTree(R); BB=np.nonzero(~sl)[0]; sb=cKDTree(R[BB])
def near(p): d,i=sb.query(p,10); w=1/(d+.006); w=(wj[BB[i]]*w[...,None]).sum(1); return w/w.sum(1,keepdims=True)
def out(p,off,k=6):
    d,i=surf.query(p,k); w=1/(d+1e-4); w/=w.sum(1,keepdims=True); q=(R[i]*w[...,None]).sum(1); m=(nR[i]*w[...,None]).sum(1); m/=np.linalg.norm(m,axis=1,keepdims=True); return p+m*np.maximum(0,off-((p-q)*m).sum(1))[:,None]
fc=np.array([A[list(f)].mean(0) for f in F]); fs=sl[np.array([f[0] for f in F])]; ypl=np.interp(np.abs(fc[:,0]),[.2,.35,.48],[.02,.02,-.13]); reg=np.where(fs,2+2*(fc[:,0]>0)+(fc[:,1]<ypl),6+(fc[:,1]<.01)*1)
uv=unwrap(R,F,reg); inner=np.array([min(dH[list(f)].min(),dC[list(f)].min(),dN[list(f)].min()) for f in F])<.05; X=thick(R,F,uv,wj,.005,inner); store('jacket',X[0],X[1],X[2],X[3],'M_Toby_Jacket'); print('jacket',len(X[0]),sum(len(f)-2 for f in X[1]))
# --- collar, hoodie neckband, hood and strings, all swept round the neck; a=0 is the front
C=A[neck]; ang=np.arctan2(C[:,0],-(C[:,1]-.012)); od=np.argsort(ang); C=C[od]; ang=ang[od]
def ring(a): 
    aa=np.r_[ang-2*np.pi,ang,ang+2*np.pi]; CC=np.vstack([C]*3); CC=np.stack([gf(CC[:,i],4) for i in range(3)],1); q=np.stack([np.interp(a,aa,CC[:,i]) for i in range(3)],1); c0=np.array([0,.010]); q[:,:2]=c0+(q[:,:2]-c0)*.90; return q          # the collar sits closer to the neck than the cut edge
def sweep(a,prof,name=None):
    """prof(a)->(k,2) list of (outwards, up)"""
    c=ring(a); rad=np.c_[np.sin(a),-np.cos(a),0*a]; Q=np.array([[c[i]+rad[i]*p[0]+[0,0,p[1]] for p in prof(a[i])] for i in range(len(a))]); return Q
def finish(Q,rect,wrap=False,t=.004,lift=None,shell_=True):
    nu,nv=Q.shape[:2]; p=Q.reshape(-1,3); p=p if lift is None else out(p,lift); f=grid(nu,nv,wrap); q=normals(p,f); c0=np.array([0,.012,0])
    if ((q*[1,1,0])*((p-c0)*[1,1,0])).sum()<0: f=[x[::-1] for x in f]
    U=np.array([(rect[0]+rect[2]*(x//nv)/(nu-1),rect[1]+rect[3]*(x%nv)/(nv-1)) for g in f for x in g]); return thick(p,f,U,near(p),t) if shell_ else (p,f,U,near(p))
piecesT=[]; gap=.055; a=np.linspace(gap,2*np.pi-gap,120); t=np.linspace(-1,1,120); fl=np.clip((np.abs(t)-.72)/.28,0,1)     # the collar falls open at the front
def col(x):
    k=abs(x-np.pi)/np.pi; f=np.clip((k-.70)/.27,0,1); lean=-.002+.013*f; h=.072-.010*f; pk=1+.12*np.sin(x*41)+.08*np.sin(x*67+1); L=[]
    for i in range(11): v=i/10; b=abs(math.sin(math.pi*v*2)); L.append((lean*v**1.5+.002+.015*max(0,1-v/.30)**2+.0125*b**.6*pk,-.006+h*v))
    L+= [(lean-.004,h+.001),(lean-.012,h-.006)]
    for v in(.75,.5,.25,0): L.append((lean*v-.013-.004*math.sin(math.pi*v),h*v-.004))
    return L
def closed(Q):
    """rounds off and shuts both ends of a sweep"""
    Q=Q.copy(); st=[(0,.02,.0045),(1,.55,.0040),(2,.80,.0025),(3,.94,.0008)]; m=len(Q)-1; d0=Q[0].mean(0)-Q[6].mean(0); d1=Q[m].mean(0)-Q[m-6].mean(0); d0/=np.linalg.norm(d0); d1/=np.linalg.norm(d1); c0,c1=Q[3].mean(0),Q[m-3].mean(0); p0,p1=Q[3].copy(),Q[m-3].copy()
    for i,k,e in st: Q[i]=c0+(p0-c0)*k+d0*(e+.006); Q[m-i]=c1+(p1-c1)*k+d1*(e+.006)
    return Q
piecesT.append(finish(closed(sweep(a,col)),(.02,.02,.96,.20),shell_=False))
a2=np.linspace(0,2*np.pi,97)[:-1]; nbp=lambda x:[(-.030,-.030),(-.0215,-.014),(-.019,.004),(-.0215,.024+.010*(1-math.cos(x))/2),(-.0255,.029+.010*(1-math.cos(x))/2),(-.0295,.024+.010*(1-math.cos(x))/2),(-.031,.004)]
piecesT.append(finish(sweep(a2,nbp),(.02,.26,.96,.09),True,shell_=False))
a3=np.linspace(np.pi*.36,np.pi*1.64,110)
def hood(x):
    k=max(0,1-(abs(x-np.pi)/(np.pi*.64))**2.2)**.6; b=.30+.70*k; w=lambda i:1+.10*math.sin(x*9+i*1.3)*k+.06*math.sin(x*17+i*2.1); top_=.074
    base=[(-.022,.045),(-.015,.066),(-.004,.0875),(.010,.0935),(.021,.086),(.026,.076),(.034,.080),(.048,.084),(.064,.074),(.077,.052),(.083,.024),(.082,-.006),(.074,-.034),(.060,-.056),(.042,-.068),(.026,-.066)]
    L=[]
    for i,(p,h) in enumerate(base): hh=top_+(h-top_)*(b if h<top_ else .6+.4*b); L.append((-.012+(p+.012)*b*w(i),hh+.004*k*math.sin(x*13+i)))
    return L
Q=sweep(a3,hood); 
for i in range(4): Q[1:-1]=.6*Q[1:-1]+.2*(Q[2:]+Q[:-2])
Q=np.stack([Q[:,:,i] for i in range(3)],-1); piecesT.append(finish(Q,(.02,.38,.96,.26),lift=.003,t=.004))
def tube(p,rr,rect,ns=8):
    p=np.array(p); tt=np.gradient(p,axis=0); tt/=np.linalg.norm(tt,axis=1,keepdims=True); u=np.cross(tt,[0,1,.3]); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(tt,u); rr=np.broadcast_to(rr,len(p)); G=np.array([[p[i]+rr[i]*(u[i]*math.cos(q)+v[i]*math.sin(q)) for q in np.arange(ns)*2*np.pi/ns] for i in range(len(p))]).reshape(-1,3)
    f=[(i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j) for i in range(len(p)-1) for j in range(ns)]
    if (normals(G,f)*(G-p.repeat(ns,0))).sum()<0: f=[x[::-1] for x in f]
    U=np.array([(rect[0]+rect[2]*((x%ns)/ns),rect[1]+rect[3]*(x//ns)/(len(p)-1)) for g in f for x in g]); return G,f,U,near(G)
for s,ln in((1,.150),(-1,.128)):      # hood strings hang out over the zip
    st=ring(np.array([s*.24]))[0]+[0,.018,.016]; m=np.linspace(0,1,26); p=np.c_[st[0]+s*(.012*m+.004*np.sin(m*7)),st[1]-.05*np.clip(m/.2,0,1),st[2]+.006*np.sin(np.clip(m/.2,0,1)*np.pi)-ln*m**1.2]; p=out(p,.0045); p=np.stack([gf(p[:,i],1.2,mode='nearest') for i in range(3)],1); rr=np.where(m>.93,.0036,.0026); piecesT.append(tube(p,rr,(.90,.70,.05,.25)))
# --- zip with a placket down the front
zz=np.linspace(A[neck][:,2].min()+.004,.903,90); from mathutils.bvhtree import BVHTree
bv=BVHTree.FromPolygons([tuple(p) for p in R],F); hit=lambda x,q:np.array(bv.ray_cast(Vector((x,-.6,q)),Vector((0,1,0)))[0]); cen=np.array([hit(0,q) for q in zz]); cen[:,1]=gf(cen[:,1],3,mode='nearest')-.0015
G=np.stack([cen+[x,y,0] for x,y in((-.0125,.004),(-.0095,-.0005),(-.004,-.002),(.004,-.002),(.0095,-.0005),(.0125,.004))],1); piecesT.append(finish(G,(.70,.68,.10,.30),shell_=False)); u=zz[2]; pull=np.array([[x,cen[2,1]-.0045-.001*(j==1),u-.004-.026*j/2] for x in(-.004,0,.004) for j in range(3)]); f=grid(3,3); f=f if normals(pull,f)[:,1].mean()<0 else [x[::-1] for x in f]; piecesT.append(thick(pull,f,np.tile([.97,.97],(sum(map(len,f)),1)),near(pull),.0015))
piecesT+=wrist_cuffs(HQ,np.stack([np.eye(4)]*len(BN)),(.02,.27,.96,.07),.026,.060,.8); X=concat(piecesT); store('jackettrim',X[0],X[1],X[2],X[3],'M_Toby_JacketTrim'); print('trim',len(X[0]),sum(len(f)-2 for f in X[1]))
# --- textures
SZ=2048; (p,h_,c_,nk),mask,tx=raster(uv,F,[A,dH,dC,dN],SZ); sh=p.shape[:2]; sl,ds,da,rd,row,arm=[x.reshape(sh) for x in measure(p.reshape(-1,3).astype(float))]
e=np.minimum(np.minimum(ds,da),np.minimum(np.abs(h_-.030),np.abs(c_-.028))); band=(h_<.030)|(c_<.028); g=np.exp(-(e/.0011)**2); st=np.exp(-((e-.0022)/.0007)**2)
w1=np.sin(rd*2*np.pi/.0105+3*np.sin(rd*57+row*2.3)+row*1.7+1.2*noise(SZ,14,2)); w2=np.sin(rd*2*np.pi/.0052+4*np.sin(rd*39+row*1.3)+1.5*noise(SZ,9,3)); fold=(np.clip(w1,-.3,1)*np.exp(-e/.013)+.45*w2*np.exp(-e/.006))*~band; crk=np.exp(-(np.abs(noise(SZ,10,4))/.13)**2)
rib=np.sin(rd*2*np.pi/.0046)*band; pz=np.where((p[...,1]<0)&~sl,np.abs(np.abs(p[...,0])-.128-.25*(p[...,2]-1.03)),1)*1.; pk=(p[...,2]>.965)&(p[...,2]<1.105); zipw=np.where(pk,np.exp(-(pz/.0032)**4),0)
H=.00125*fold-.0014*g-.0003*st-.00035*crk*np.exp(-e/.03)+.00045*rib-.0012*zipw+.00002*noise(SZ,.7,6)
up=(p[...,2]>1.385); up=np.where(sl,arm<.064,up); mus=np.array([.37,.160,.017]); nav=np.array([.016,.022,.036]); C_=np.where(up[...,None],nav,mus); C_=np.where(band[...,None],nav,C_)*(1+.05*noise(SZ,70,7)+.03*fold)[...,None]; C_*=(1-.45*g-.12*st)[...,None]
grime=np.clip(np.exp(-c_/.05)*.55+np.exp(-h_/.05)*.35+.16*np.clip(noise(SZ,45,8),0,2),0,1); C_=C_+(np.array([.05,.035,.022])-C_)*(.42*grime)[...,None]; C_=C_*(1-.9*zipw)[...,None]
save('Toby_Jacket',C_,H,np.clip(np.where(up|band,.68,.62)+.10*grime+.03*noise(SZ,5,9),0,1),tx); print('texel mm',tx*1000)
SZ=1024; y,x=np.mgrid[0:SZ,0:SZ]/SZ; y=1-y; C_=np.zeros((SZ,SZ,3)); H=np.zeros((SZ,SZ)); ro=np.full((SZ,SZ),.93); me=np.zeros((SZ,SZ))
m=y<.24; v=(y-.02)/.20*16; sd=np.minimum.reduce([np.abs(v-q) for q in(0,5,10)])*.0075; C_[m]=(nav*(1+.05*noise(SZ,30,1))[...,None]*(1-.4*np.exp(-(sd/.0012)**2))[...,None])[m]; H[m]=(.00035*np.sin(x*62*2*np.pi+3*np.sin(x*40))*np.exp(-sd/.010)-.001*np.exp(-(sd/.0012)**2))[m]; ro[m]=.72
gr=np.array([.125,.125,.13]); kn=noise(SZ,.8,11,(.6,2.2)); m=(y>=.24)&(y<.36); rb=np.sin(x*150*2*np.pi); C_[m]=(gr*(1+.18*rb+.08*kn)[...,None])[m]; H[m]=(.0006*rb)[m]
m=(y>=.36)&(y<.66); hm=np.exp(-(((y-.38)/.26*15-4.6)/.10)**2); C_[m]=(gr*(1+.13*kn+.10*noise(SZ,30,12)-.35*hm)[...,None])[m]; H[m]=(.00012*kn+.0002*noise(SZ,6,13)-.0008*hm)[m]
m=(x>=.68)&(x<.82)&(y>=.66); q=(x-.70)/.10; teeth=(np.abs(q-.5)<.16); th=np.sin(y*.55/.30/.0030*2*np.pi)>0; C_[m]=np.where(teeth[...,None],np.where((th&teeth)[...,None],np.array([.30,.29,.27]),np.array([.02,.02,.02])),nav*.8)[m]; me[m]=(teeth&th)[m]*.9; ro[m]=np.where(teeth&th,.4,.85)[m]; H[m]=(.0007*(teeth&th))[m]
m=(x>=.88)&(y>=.68); C_[m]=[.42,.41,.38]; H[m]=(.0003*np.sin((y*160+x*60)*2*np.pi))[m]; m=(x>.955)&(y>.955); C_[m]=[.3,.29,.27]; me[m]=.9; ro[m]=.4; H[m]=0
save('Toby_JacketTrim',C_,H,ro,.0006,1,me)
