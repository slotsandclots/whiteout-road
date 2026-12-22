"""Mara's olive parka, thrown open over teal scrubs and a grey thermal shirt: fur-edged hood on the back, cargo pockets, badge and stethoscope."""
from wool import *
reset(); c=Coat(); hz=c.A[c.hem][:,2].mean(); zt=c.neckP[c.neckP[:,1].argmin(),2]-.004; c.shut=BVHTree.FromPolygons([tuple(q) for q in c.R],c.F); print('front',zt,'hem',hz)
wd=lambda z:np.interp(z,[hz,.80,1.05,1.25,zt+.03],[.088,.078,.066,.060,.056]); c.open_front(wd); uv=unwrap(c.R,c.F,c.region())
BASE,PALE=(.066,.070,.034),(.15,.15,.085); GREY=(.34,.34,.33); TEAL=(.012,.125,.130)
# --- underneath: thermal shirt at the neck, scrub top with a V
c.top((.62,.62,.18,.16),1.24,.16,.001)
NS=int(D['sizes'][0]); tv=T[(T<NS).all(1)&(np.abs(V[T][:,:,0]).max(1)<.20)&(V[T][:,:,2].min(1)>.80)]; pts=np.vstack([sample(V,tv,.006),sample(V,T[((T>=NS)&(T<NS+int(D['sizes'][1]))).all(1)&(V[T][:,:,2].min(1)>.74)],.006)])
zz=np.linspace(1.385,.745,62); xs=np.linspace(-.128,.128,45); t3=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(int(i) for i in t) for t in T[(T<NS+int(D['sizes'][1])).all(1)]]); G=np.zeros((62,45,3))
for i,z in enumerate(zz):
    for j,x in enumerate(xs):
        h=t3.ray_cast(Vector((x,-.6,z)),Vector((0,1,0))); G[i,j]=(x,min(h[0][1],.02) if h[0] else .02,z)
Y=G[...,1]; hang=Y.copy()
for i in range(1,62): hang[i]=np.minimum(Y[i],hang[i-1]+.0012)              # falls straight from the chest
hang=gf(hang,(1.6,1.6),mode='nearest')-.011; xx,zz2=np.meshgrid(xs,zz); lo=np.clip((1.28-zz2)/.35,0,1); hang-=.0045*lo*np.sin(xx*95+3*np.sin(zz2*9))**2+.003*np.clip(np.sin(zz2*60+xx*30),0,1)*np.exp(-((zz2-1.02)/.08)**2); G[...,1]=hang
def sheet_cut(G,keep,rect,t):
    nu,nv=G.shape[:2]; p=c.tuck(G.reshape(-1,3),.010); f=[q for q in grid(nu,nv) if all(keep(G.reshape(-1,3)[i]) for i in q)]; f=f if normals(p,f)[:,1].mean()<0 else [q[::-1] for q in f]
    U=np.array([(rect[0]+rect[2]*(i%nv)/(nv-1),rect[1]+rect[3]*(1-(i//nv)/(nu-1))) for q in f for i in q]); w=smooth_weights(p,30,.05,cKDTree(V[:NS+int(D['sizes'][1])]),W[:NS+int(D['sizes'][1])]); u=np.unique(np.array([i for q in f for i in q])); ix={int(i):k for k,i in enumerate(u)}; c.L.append(thick(p[u],[tuple(ix[i] for i in q) for q in f],U,w[u],t)); return p
VB=1.255; vee=lambda z:np.clip((z-VB)/(1.385-VB),0,1)*.066
for r_ in range(62):       # the grid itself follows the V, so its edge is clean
    e=vee(zz[r_])
    if e>0:
        s_=np.sign(xs); G[r_,:,0]=s_*(e+(np.abs(xs))*(.128-e)/.128); G[r_,:,1]=np.interp(G[r_,:,0],xs,hang[r_])
P_=sheet_cut(G,lambda p:not(abs(p[0])<vee(p[2])-.0005 and p[2]>VB) and abs(p[0])<.135,(.02,.24,.44,.36),.003)
Pg=P_.reshape(62,45,3); fr=cKDTree(Pg.reshape(-1,3)); nn=normals(Pg.reshape(-1,3),grid(62,45)); nn=nn if nn[:,1].mean()<0 else -nn
def on(x,z,off): # a point lying on the scrubs
    d=np.hypot(Pg[...,0]-x,Pg[...,2]-z).ravel(); i=np.argsort(d)[:4]; w=1/(d[i]+1e-4); w/=w.sum(); q=(Pg.reshape(-1,3)[i]*w[:,None]).sum(0); return np.array([x,q[1]-off,z])
band=lambda s:np.array([[on(s*(vee(z)+k*.017),z,.0035) for k in(0,.5,1)] for z in np.linspace(1.372,VB-.003,26)])
for s in(1,-1): c.sheet(band(s),(.50,.24,.10,.36),t=.0025)
c.sheet(np.array([[on(x,z,.0035) for z in np.linspace(1.115,1.205,8)] for x in np.linspace(.022,.098,8)]),(.02,.62,.14,.14),t=.0025)          # chest pocket
c.sheet(np.array([[on(x,z,.0095) for z in np.linspace(1.095,1.170,6)] for x in np.linspace(-.062,-.014,5)]),(.82,.62,.15,.20),t=.0012)      # badge
# stethoscope round the neck
a=np.linspace(np.pi*.42,np.pi*1.58,40); ring=c.ring(a)*[.93,.93,1]+[0,.002,.020]; arm_=lambda s,ze:[on(s*np.interp(z,[1.05,1.25,1.36],[.036,.043,.060]),z,.0085) for z in np.linspace(1.355,ze,26)]; left=arm_(1,1.10); right=arm_(-1,1.185)
path=np.array(right[::-1]+[*ring[::-1]]+left); path=np.stack([gf(path[:,k],1.6,mode='nearest') for k in range(3)],1); c.tube(path,.0042,(.90,.86,.03,.02),8)
q=on(.036,1.085,.0100); c.disc(q,np.array([.05,-1,.05]),.0205,.009,(.97,.97),20); 
for s,x in((1,-.006),(-1,.006)): c.tube([on(-.043+x*0,1.19,.0085),on(-.043+s*.010,1.165,.0095),on(-.043+s*.013,1.135,.0100),on(-.043+s*.008,1.112,.0110)],.0026,(.96,.96,.01,.01),6)
# --- parka: front edges, zip, hood
for s in(1,-1):
    zs=np.linspace(zt+.006,hz+.004,64); g=np.array([[c.hit(s*(wd(z)+k),z,.0045-.0065*max(0,(k-.036)/.010))[0] for k in(.004,.010,.018,.030,.040,.046)] for z in zs]); g[1:-1]=.5*g[1:-1]+.25*(g[2:]+g[:-2]); c.sheet(g,(.62,.02 if s>0 else .115,.36,.08),t=.0045)
    c.tube(np.array([c.hit(s*(wd(z)+.0040),z,.0030)[0] for z in zs]),.0030,(.985,.90,.01,.02),6)
    for z in np.linspace(zt-.05,hz+.06,6): button(c,s*(wd(z)+.020),z,.0072,(.97,.97),.0095)
    n0=len(c.L); c.patch(s*.138,.812,.120,.140,.0050,(.62+.18*(s<0),.24,.17,.20),puff=.014); c.patch(s*.138,.877,.128,.050,.0200,(.62+.18*(s<0),.46,.17,.08),t=.0045); button(c,s*.138,.861,.0072,(.97,.97),.0240)
    for q_ in c.L[n0:]: q_[3][:]=c.near(q_[0]-[0,0,.07])          # flap and button go with the pocket when the leg bends
c.close=.99; a=np.linspace(.52,2*np.pi-.52,120)
def hood(x):
    k=np.clip((abs(x-np.pi))/(np.pi-.52),0,1); b=1-k**2*(3-2*k); H=.030+.022*b; O=.040+.070*b; Dn=.030+.165*b
    return [(.004,-.014),(-.004,.004),(-.004,H*.5),(.002,H*.9),(.014,H+.006*b),(O*.55,H*.80),(O*.85,H*.25),(O,-.02*b-.004),(O*1.02,-Dn*.45),(O*.92,-Dn*.75),(O*.70,-Dn*.97),(O*.45,-Dn),(.014,-Dn*.80),(.010,-Dn*.4),(.010,-.010)]
Q=c.closed(c.sweep(a,hood)); 
for i in range(len(a)):
    b=1-np.clip(abs(a[i]-np.pi)/(np.pi-.52),0,1); Q[i,5:12]+=np.array([0,0,1.])*.006*math.sin(a[i]*9)*b
c.sheet(Q,(.02,.02,.58,.20),lift=.004)
# fur along the edge of the hood
ed=c.sweep(a,lambda x:[(lambda b,H,O:(O*.62,H*.92+.006))(1-(lambda k:k**2*(3-2*k))(np.clip(abs(x-np.pi)/(np.pi-.52),0,1)),.030+.022*(1-(lambda k:k**2*(3-2*k))(np.clip(abs(x-np.pi)/(np.pi-.52),0,1))),.040+.070*(1-(lambda k:k**2*(3-2*k))(np.clip(abs(x-np.pi)/(np.pi-.52),0,1))))])[:,0]
ns=10; rad=np.c_[np.sin(a),-np.cos(a),0*a]; sw=np.clip(np.minimum(np.arange(120),119-np.arange(120))/7,.25,1); FT=np.array([[ed[i]+(rad[i]*math.cos(t)*.017+np.array([0,0,1.])*math.sin(t)*.014)*sw[i] for t in np.arange(ns+1)*2*np.pi/ns] for i in range(120)]); c.sheet(FT,(.02,.86,.60,.12)); fp=FT.reshape(-1,3); fN=normals(fp,grid(120,ns+1)); fN=fN if ((fp-ed.repeat(ns+1,0))*fN).sum()>0 else -fN
from face_sculpt import strands
p,f,u,r=strands(fp,fN,None,np.ones(len(fp),bool),5200,lambda q:.026,lambda q,m:(q[0]*3,.6,-.5),5,.0021,2,1.0,.007,.6); c.L.append((p,f,np.c_[.68+.16*u[:,0],.84+.14*u[:,1]][np.array([x for q in f for x in q])],c.near(p)))
c.knit_cuffs((0.02, 0.8, 0.6, 0.045),.024,.030,.35)
c.put(uv,.0050,.075); paint(c,uv,BASE,PALE,dirt=.45,nappy=.35,lines=(1.045,),fold=1)
# --- paint
SZ=1024; yy,xx=np.mgrid[0:SZ,0:SZ]/SZ; yy=1-yy; wv=noise(SZ,.7,1,(2.4,.6))+noise(SZ,.7,2,(.6,2.4)); C_=np.array(BASE)*(1+.04*wv+.07*noise(SZ,40,9))[...,None]; H=.00006*wv; ro=np.full((SZ,SZ),.88); me=np.zeros((SZ,SZ))
hems(C_,H,xx,yy,((.62,.02,.36,.08,.72,.049),(.62,.115,.36,.08,.72,.049),(.62,.24,.17,.20,.12,.14),(.80,.24,.17,.20,.12,.14),(.62,.46,.17,.08,.128,.05),(.80,.46,.17,.08,.128,.05)),(.005,.011))
m=((xx<.61)&(yy>.23)&(yy<.80)); C_[m]=(np.array(TEAL)*(1+.05*wv+.08*noise(SZ,30,4))[...,None])[m]; H[m]=(.00005*wv+.0003*noise(SZ,14,8))[m]
hems(C_,H,xx,yy,((.02,.24,.44,.36,.33,.64),(.02,.62,.14,.14,.076,.09),(.50,.24,.10,.36,.12,.017)),(.004,))
m=(xx>.61)&(xx<.81)&(yy>.61)&(yy<.80); wa=np.sin(xx*2*np.pi*170)*np.sin(yy*2*np.pi*170); C_[m]=(np.array(GREY)*(1+.16*wa)[...,None])[m]; H[m]=(.0003*wa)[m]
m=(xx>.81)&(yy>.61)&(yy<.83); C_[m]=[.70,.70,.68]; ro[m]=.25; H[m]=0; u_,v_=(xx-.82)/.15,(yy-.62)/.20; q=m&(v_>.80); C_[q]=[.02,.16,.26]; q=m&(np.hypot((u_-.5)*.75,v_-.55)<.17); C_[q]=[.13,.065,.04]; q=m&(np.hypot((u_-.5)*.75,(v_-.36)*1.4)<.17)&(v_<.42)&(v_>.30); C_[q]=[.012,.125,.13]; q=m&(np.abs(v_-.20)<.025)&(np.abs(u_-.5)<.33); C_[q]=[.03,.03,.03]; q=m&(np.abs(v_-.11)<.014)&(np.abs(u_-.5)<.25); C_[q]=[.10,.10,.10]
m=(yy>.83)&(xx<.88); fu=noise(SZ,1.6,5,(.6,3)); C_[m]=(np.array([.17,.125,.080])*(1+.30*fu)[...,None])[m]; m=(yy>.83)&(xx>.66)&(xx<.86); C_[m]=((np.array([.16,.115,.072])+(np.array([.66,.56,.42])-np.array([.16,.115,.072]))*np.clip((yy-.84)/.14,0,1)[...,None])*(1+.25*fu)[...,None])[m]; ro[(yy>.83)]=.95
m=(xx>.885)&(yy>.85); C_[m]=[.012,.012,.014]; ro[m]=.45; H[m]=0; m=(xx>.95)&(yy>.93); C_[m]=[.30,.29,.27]; me[m]=.9; ro[m]=.33; m=(xx>.98)&(yy>.88)&(yy<.93); C_[m]=[.12,.10,.06]; me[m]=.8; ro[m]=.4
ribs(C_,H,xx,yy,(0.02, 0.8, 0.6, 0.045),(0.04, 0.042, 0.022)); save('Mara_JacketTrim',np.clip(C_,0,1),H,ro,.0007,1,me)
