"""Pieces and paint shared by the long wool coats: lapels, overlapping front edge, scarf, wool cloth."""
from trim import *
def edge(c,x0,x1,zt,zb,rect,n=60,off=.0065):
    """the front that lies over the other one; its hidden side sinks into the coat"""
    zz=np.linspace(zt,zb,n); u=np.linspace(0,1,9); G=np.array([[c.hit(x0+(x1-x0)*k,z,-.004+(off+.004)*min(1,k*2.2))[0] for k in u] for z in zz]); G[1:-1]=.5*G[1:-1]+.25*(G[2:]+G[:-2]); c.sheet(G,rect,t=.0045)
def fold_line(v,top,mid): return mid+(top-mid)*(1-v)**1.05
def lapels(c,zt,zb,top,mid,width,rect,inner):
    """the V of the opening: what shows inside, and the two turned-back fronts"""
    vs=np.linspace(0,1,34); z=lambda v:zt+(zb-zt)*v
    NS=int(D['sizes'][0]); KP=np.load(WORK+'coat_sim.npz')['Q'][:NS]; kn=BVHTree.FromPolygons([tuple(q) for q in KP],[tuple(int(i) for i in t) for t in T[(T<NS).all(1)]]); sm_=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); vi=np.r_[np.linspace(-.33,-.03,12),vs]
    def inside(x,v):        # below the neck it fills the opening of the coat, above that it slopes back to the sweater, so the two become one
        if v>=0: return c.hit(x,z(v),.0030)[0]
        q=c.hit(x,z(0),.0030)[0]; h=kn.ray_cast(Vector((x,-.7,z(v))),Vector((0,1,0))); k=sm_(-v/.30); y=h[0][1]-.0005 if h[0] else q[1]+.06; return np.array([x,q[1]*(1-k)+y*k,z(v)])
    G=np.array([[inside(x,v) for x in np.linspace(-fold_line(max(0,v),top,.004)-.012,fold_line(max(0,v),top,.004)+.012,13)] for v in vi]); G[0]+=[0,.006,0]
    for _ in range(2): G[1:-1]=.5*G[1:-1]+.25*(G[2:]+G[:-2])
    c.sheet(G,inner,t=.0015)
    for s in(1,-1):
        us=np.linspace(0,1,12); H=[]
        for v in vs:
            xi=fold_line(v,top,.002); w=width*np.clip((1-v)/.80,0,1)**.62*(1 if v>.17 else .55+.45*(v/.17)); H.append([c.hit(s*(xi+w*u-.004),z(v)+.016*u*np.clip((v-.10)/.15,0,1)*(1-v),.0065+.0075*math.exp(-(u/.16)**2)+.002*u)[0] for u in us])
        H=np.array(H); H[1:-1]=.5*H[1:-1]+.25*(H[2:]+H[:-2]); c.sheet(H,(rect[0]+(rect[2]*.52 if s<0 else 0),rect[1],rect[2]*.48,rect[3]),t=.0045)
def welt(c,s,x,z,rect,w=.030,h=.150,lean=.20): c.patch(s*x,z,w,h,.0045,rect,t=.0040,shape=lambda u,v:(u-s*v*lean*h/w,v))
def button(c,x,z,r,uv,off=.0105): q,n=c.hit(x,z,off); c.disc(q,n,r,r*.32,uv)
def paint(c,uv,base,pale,seam_yoke=None,SZ=2048,dirt=.35,hem2=.045,nappy=1.,lines=(),fold=0,worn=1.):
    N=WHO.title(); (p,h,k,nk,al),mask,tx=raster(uv,c.F,[c.A,c.dH,c.dC,c.dN,c.along],SZ); x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]; S=c.S; sl=(al>.035)&(x>S[0]+.015); arm=np.where(x>S[0]-.02,np.abs(al-.035),1); base,pale=np.array(base),np.array(pale)
    back=np.where((y>.02)&~sl,x,1); side=np.where((x>.13)&~sl&(z<S[2]-.12),np.abs(y-.012),1); g=np.maximum.reduce([np.exp(-(arm/.0016)**2),np.exp(-(back/.0014)**2),np.exp(-(side/.0014)**2)]); ln=np.maximum.reduce([stitch(k,hem2),stitch(arm,.007),stitch(back,.006)])
    for q in lines: d_=np.where(sl,1,np.abs(z-q)); g=np.maximum(g,np.exp(-(d_/.0016)**2)); ln=np.maximum.reduce([ln,stitch(d_,.006),stitch(d_,.012)])
    nap=nappy*(noise(SZ,1.1,1,(2.2,.8))+noise(SZ,1.1,2,(.8,2.2))); mot=nappy*noise(SZ,5,3); big=noise(SZ,70,5); wear=np.clip(np.exp(-k/.012)*.7+np.exp(-h/.010)*.5+.25*np.clip(noise(SZ,24,6),0,2),0,1)
    H=.00012*nap+.00015*mot-.0011*g-.0005*ln+.0004*noise(SZ,30,12)+fold*(.0006*noise(SZ,14,14)*np.exp(-np.minimum(np.minimum(arm,h),k)/.03)-.00025*np.exp(-(np.abs(noise(SZ,12,15))/.10)**2)); col=base*(1+.07*nap+.06*mot+.07*big)[...,None]; col=col+(pale-base)*(.35*worn*wear+.12*np.clip(nap,0,2))[...,None]
    d=np.clip(np.exp(-h/.13)*.8+.3*np.clip(noise(SZ,50,7),0,2)*np.exp(-h/.35),0,1); col=col+(np.array([.10,.085,.07])-col)*(dirt*d)[...,None]; snow=np.clip(np.exp(-h/.05)*(noise(SZ,6,8)>.2),0,1); col=col+(np.array([.55,.55,.56])-col)*(.07*snow)[...,None]; col*=(1-.45*g-.15*ln)[...,None]
    save(N+'_Jacket',np.clip(col,0,1),H,np.clip(.90+.02*nap,0,1),tx); print('texel mm',tx*1000)
def cloth(SZ,base,pale):
    nap=noise(SZ,1.1,1,(2.2,.8))+noise(SZ,1.1,2,(.8,2.2)); return np.array(base)*(1+.07*nap+.06*noise(SZ,40,9))[...,None]+(np.array(pale)-np.array(base))*(.12*np.clip(nap,0,2))[...,None],.00012*nap+.00012*noise(SZ,5,3)
def hems(C_,H,xx,yy,rects,at=(.007,)):
    for rx,ry,rw,rh,wm,hm in rects:
        e=np.minimum(np.minimum(xx-rx,rx+rw-xx)*wm/rw,np.minimum(yy-ry,ry+rh-yy)*hm/rh); i=e>-.004; l=np.where(i,np.maximum.reduce([stitch(e,a,.0012) for a in at]),0); w=np.where(i,np.exp(-np.clip(e,0,1)/.003),0); C_*=(1-.28*l+.10*w)[...,None]; H-=.0005*l
