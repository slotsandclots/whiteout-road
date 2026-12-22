"""Toby's school backpack: stuffed bag, front pocket, zips and two straps that lie on the jacket. Its own part, so a scene can leave it off."""
from parts import *
reset(); J=np.load(WORK+'puffer.npz'); R,wj=J['R'],J['wj']; F=[tuple(dict.fromkeys(f)) for f in J['F'].tolist()]; nR=normals(R,F); body=np.nonzero((np.abs(J['A'][:,0])<.2)|(J['A'][:,2]>1.45))[0]; tr=cKDTree(R[body]); n_=np.sin
def near(p): d,i=tr.query(p,14); w=1/(d+.01); w=(wj[body[i]]*w[...,None]).sum(1); return w/w.sum(1,keepdims=True)
back=np.median(np.sort(R[(np.abs(R[:,0])<.10)&(R[:,2]>1.05)&(R[:,2]<1.35)][:,1])[-60:]); W0,H0,D0=.150,.225,.075; C=np.array([0,back+D0-.006,1.195]); print('back',back)
rig=np.zeros((1,len(BN)),np.float32); rig[0,bi('spine_04')]=.6; rig[0,bi('spine_03')]=.4
def box(c,h,e1,e2,nu,nv,sag=0,seed=1):
    """rounded box; e: how square"""
    u=np.linspace(0,2*np.pi,nu,False); v=np.linspace(-np.pi/2,np.pi/2,nv); p=lambda x,e:np.sign(x)*np.abs(x)**e; U_,V_=np.meshgrid(u,v,indexing='ij')
    X=p(np.cos(V_),e1)*p(np.sin(U_),e2); Y=p(np.cos(V_),e1)*p(-np.cos(U_),e2); Z=p(np.sin(V_),e1); P=np.stack([X*h[0]*(1-.10*np.clip(Z,0,1)**2),Y*h[1]*(1+sag*(-Z)),Z*h[2]],-1).reshape(-1,3)
    k=np.random.default_rng(seed).uniform(0,6,6); q=P*[1,1,1]; l=.0035*(n_(q[:,0]*38+q[:,2]*21+k[0])*n_(q[:,2]*31+k[1])+.6*n_(q[:,2]*63+q[:,0]*47+k[2])*n_(q[:,1]*70+k[3])); f=grid(nu,nv,True); N=normals(P,f)
    if (N*P).sum()<0: f=[x[::-1] for x in f]; N=-N
    return P+N*l[:,None]+c,f
def boxuv(P,F,c,h,rect):
    """front and sides unrolled: x round the bag, y up"""
    U=[]
    for f in F:
        q=P[list(f)]-c; a=np.arctan2(q[:,0]/h[0],q[:,1]/h[1])/np.pi; a=np.where(a-a.mean()>.9,a-2,np.where(a-a.mean()<-.9,a+2,a)); U.append(np.c_[rect[0]+rect[2]*(a*.5+.5),rect[1]+rect[3]*np.clip(q[:,2]/h[2]*.5+.5,0,1)])
    return np.vstack(U)
L=[]
h=(W0,D0,H0); P,f=box(C,h,.42,.55,64,40,.18); L.append((P,f,boxuv(P,f,C,h,(.02,.40,.96,.56)),np.repeat(rig,len(P),0)))
c=C+[0,D0*1.02,-.085]; h=(.112,.034,.098); P,f=box(c,h,.42,.55,44,24,.10,5); L.append((P,f,boxuv(P,f,c,h,(.02,.14,.46,.24)),np.repeat(rig,len(P),0)))
JZ=dict(np.load(WORK+'part_jacket.npz')); JP=JZ['P']; nj=len(R); JP0=JP[:nj]
def ride(p,N,wd):
    """lifts a strap onto the quilting and presses the down in under it"""
    kt=cKDTree(R); up=np.array([max([0]+[float((R[i]-q)@m) for i in kt.query_ball_point(q,.040)]) for q,m in zip(p,N)]); up=gf(np.maximum(up*.62,gf(up,4,mode='nearest')*.62),2,mode='nearest'); p=p+N*(up+.002)[:,None]
    d,i=cKDTree(p).query(JP0); hh=((JP0-p[i])*N[i]).sum(1); lat=np.sqrt(np.maximum(d**2-hh**2,0)); f=np.clip((wd*.5+.020-lat)/.018,0,1); f=f*f*(3-2*f); mv=np.where((d<.07),np.maximum(hh+.0035,0)*f,0)[:,None]*N[i]; JP[:nj]-=mv; JP[nj:2*nj]-=mv; return p
def ribbon(path,wd,across,rect,t,w=None,n=60):
    path=np.array(path,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; p=np.stack([np.interp(np.linspace(0,d[-1],n),d,path[:,i]) for i in range(3)],1); p=np.stack([gf(p[:,i],2.2,mode='nearest') for i in range(3)],1)
    if w is None: p=ride(p,smoothn(p),float(np.max(wd)))
    T_=np.gradient(p,axis=0); N=across(p); S=np.cross(T_,N); S/=np.linalg.norm(S,axis=1,keepdims=True); wd=np.broadcast_to(wd,n)
    G=np.stack([p+S*(wd*x)[:,None]-N*(.0025*abs(x*2)**2) for x in(-.5,-.3,0,.3,.5)],1); g=G.reshape(-1,3); f=grid(n,5)
    if (normals(g,f)*N.repeat(5,0)).sum()<0: f=[x[::-1] for x in f]
    U=np.array([(rect[0]+rect[2]*(x//5)/(n-1),rect[1]+rect[3]*(x%5)/4) for q in f for x in q]); return thick(g,f,U,near(g) if w is None else np.repeat(w,len(g),0),t)
from mathutils.bvhtree import BVHTree
bv=BVHTree.FromPolygons([tuple(p) for p in R],F)
def on(p,off):
    q,n,_,_=bv.find_nearest(Vector(p)); n=np.array(n); return np.array(q)+n*off
def smoothn(p): d,i=tr.query(p,60); N=nR[body[i]].mean(1); return N/np.linalg.norm(N,axis=1,keepdims=True)
for s in(1,-1):
    pts=[C+[s*.075,-D0*.72,H0*.86]]; fr=lambda x,zz:np.array((bv.ray_cast(Vector((x,-.6,zz)),Vector((0,1,0)))[0]))
    for y in np.linspace(.075,-.035,6): h_=bv.ray_cast(Vector((s*.148,y,1.9)),Vector((0,0,-1)))[0]; pts+=[np.array(h_)+[0,0,.004]] if h_ else []
    for x,zz in((.143,1.42),(.138,1.36),(.136,1.30),(.140,1.24),(.147,1.19)): pts.append(fr(s*x,zz)+[0,-.004,0])
    low=[on((s*.21,y,zz),.004) for y,zz in((-.06,1.130),(-.01,1.090),(.05,1.060))]; end=C+[s*W0*.93,-D0*.45,-H0*.80]
    allp=pts+low+[end]; a=ribbon(allp[:len(pts)],.056,smoothn,(.52,.14,.46,.10),.010); b=ribbon([pts[-2],*pts[-1:],*low,end],.024,smoothn,(.52,.27,.46,.05),.003,n=40); L+= [a,b]
    q=pts[-1]; e=smoothn(q[None])[0]; g,f=box(np.array(q)+e*.004,(.017,.006,.012),.4,.4,16,8,0,9); L.append((g,f,np.tile([.97,.97],(sum(map(len,f)),1)),near(g)))
hd=[C+[x,-D0*.55,H0*.93+.034*math.sin(math.pi*(x+.045)/.09)] for x in np.linspace(-.045,.045,9)]; L.append(ribbon(hd,.018,lambda p:np.c_[p[:,0]*8,0*p[:,0],np.ones(len(p))]/np.linalg.norm(np.c_[p[:,0]*8,0*p[:,0],np.ones(len(p))],axis=1,keepdims=True),(.52,.27,.46,.05),.004,rig,20))
np.savez_compressed(WORK+'part_jacket.npz',**{**JZ,'P':JP}); X=concat(L); store('pack',X[0],X[1],X[2],X[3],'M_Toby_Pack'); print('pack',len(X[0]),sum(len(f)-2 for f in X[1]),X[0].min(0),X[0].max(0))
SZ=1024; y,x=np.mgrid[0:SZ,0:SZ]/SZ; y=1-y; wv=noise(SZ,.7,1,(2,.6))+noise(SZ,.7,2,(.6,2)); base=np.array([.026,.036,.030]); C_=base*(1+.12*wv+.12*noise(SZ,50,3))[...,None]; H=.00012*wv; ro=np.full((SZ,SZ),.85); me=np.zeros((SZ,SZ)); st=lambda d:np.exp(-(d/.0016)**2)
def zipline(d,m,al):
    global C_,H,ro,me
    tp=m&(np.abs(d)<.013); th=m&(np.abs(d)<.0045)&(np.sin(al*2*np.pi/.0050)>0); C_[tp]=[.012,.013,.013]; C_[th]=[.33,.31,.28]; me[th]=.9; ro[th]=.4; H=np.where(th,.0006,np.where(tp,0,H))
m=(y>.40)&(y<.96); yy=(y-.40)/.56; aa=np.abs((x-.02)/.96*2-1); arc=np.where(yy>.5,np.hypot(np.maximum(aa-.30,0)*.55,np.maximum(yy-.55,0)),1); zipline(np.where(aa<.46,yy-.80,1)*.5,m,x); ln=np.where(m,np.maximum(st(aa-.42),st(yy-.12)),0); C_*=(1-.5*ln)[...,None]; H-=.0008*ln
m=(y>.14)&(y<.38)&(x<.48); yy=(y-.14)/.24; zipline((yy-.80)*.24,m&(np.abs((x-.25)/.23)<.55),x); m=(x>.5)&(y>.13)&(y<.25); v=np.abs((y-.14)/.10-.5); ln=np.where(m,np.exp(-((v-.38)/.03)**2),0); C_=C_*(1-.3*ln)[...,None]+np.array([.10,.11,.10])*(.4*ln*(np.sin(x*700)>-.2))[...,None]; H-=.0006*ln
m=(x>.5)&(y>.26)&(y<.33); C_[m]=(np.array([.018,.019,.019])*(1+.25*np.sin(x*900))[...,None])[m]; m=(x>.955)&(y>.955); C_[m]=[.012,.012,.012]; H[m]=0; ro[m]=.45
sn=np.clip(noise(SZ,28,8)-.8,0,1.5)*(y>.4); C_=C_+(np.array([.09,.075,.058])-C_)*(.35*sn)[...,None]; save('Toby_Pack',np.clip(C_,0,1),H,ro,.0009,1,me)
