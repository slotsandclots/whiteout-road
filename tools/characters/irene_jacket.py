"""Irene's plum wool coat: round collar, one row of big buttons, patch pockets, and the chunky scarf she knitted herself."""
from wool import *
reset(); c=Coat(); uv=unwrap(c.R,c.F,c.region()); hz=c.A[c.hem][:,2].mean(); zt=c.R[c.neck][c.R[c.neck][:,1].argmin(),2]-.006; print('front',zt,'hem',hz)
BASE,PALE=(.105,.022,.060),(.21,.085,.13)
c.top((.62,.66,.30,.12),1.28,.15,.002); edge(c,-.060,.046,zt,hz+.004,(.02,.80,.58,.17))
c.close=.95; a=np.linspace(.62,2*np.pi-.62,100)
def col(x):
    k=abs(x-np.pi)/np.pi; f=1+.25*np.clip((k-.5)/.3,0,1); h=.62-.40*np.clip((k-.55)/.4,0,1)
    return [(.004,-.014),(-.004,.003),(-.004,.014*h),(-.002,.024*h),(.005,.029*h),(.013,.026*h),(.024,.014*h),(.036*f,-.004),(.050*f,-.024),(.064*f,-.044),(.061*f,-.047),(.040*f,-.018),(.018,.004)]
c.sheet(c.closed(c.sweep(a,col)),(.02,.02,.96,.20),lift=.0045)
for z in np.linspace(.985,hz+.17,4): button(c,.016,z,.0165,(.95,.95),.0110)
for s in(1,-1):
    c.patch(s*.128,.93,.135,.150,.0045,(.62+.18*(s<0),.24,.17,.22),puff=.008,t=.0045); c.patch(s*.128,1.000,.142,.040,.0105,(.62+.18*(s<0),.50,.17,.07),t=.0045)
# scarf: two loose turns and two hanging ends
KN=(.02,.24,.58,.26)
def turn(r0,z0,rad,tilt,ph,rect):
    a=np.linspace(np.pi,3*np.pi,121); C=c.ring(a%(2*np.pi)); u=np.c_[np.sin(a),-np.cos(a),0*a]; p=C+u*r0+np.c_[0*a,0*a,z0+tilt*np.cos(a+ph)+.004*np.sin(3*a+ph)]; p=np.stack([gf(p[:,i],2,mode='wrap') for i in range(3)],1); ns=18; p[-1]=p[0]; u[-1]=u[0]; G=np.zeros((121,ns+1,3))
    for i in range(121):
        for j in range(ns+1): t=j/ns*2*np.pi; k=1+.10*math.sin((a[i]%(2*np.pi-1e-9))*7+ph+2*math.sin(t)); G[i,j]=p[i]+u[i]*rad*.62*math.cos(t)*k+np.array([0,0,1.])*rad*math.sin(t)*k
    c.sheet(np.concatenate([G,G[1:2]]) if 0 else G,rect)
turn(.022,.010,.031,-.016,0,KN); turn(.036,-.018,.035,-.012,.5,KN)
def tail(x0,x1,z0,z1,w,off):
    zz=np.linspace(z0,z1,40); us=np.linspace(-1,1,11); G=[]
    for i,z in enumerate(zz):
        k=i/39; cx=x0+(x1-x0)*k+.006*math.sin(k*5); ww=w*(.55+.45*min(1,k*3)); G.append([c.hit(cx+u*ww/2,z,off+.016*max(0,1-k*3.2)**.6+.006*math.cos(u*4.6)-.006*max(0,1-k*5))[0] for u in us])
    G=np.array(G); 
    for _ in range(3): G[1:-1]=.5*G[1:-1]+.25*(G[2:]+G[:-2])
    c.sheet(G,(.02,.52,.58,.26),t=.009)
    for u in np.linspace(-.92,.92,13):
        q,n=c.hit(x1+.006*math.sin(5)+u*w/2,z1+.004,off+.003); P_=[c.hit(q[0]+.004*math.sin(u*9+j),z1+.004-.013*j,off+.003-.0004*j)[0] for j in range(5)]; c.tube(P_,[.0030,.0036,.0034,.0032,.0024],(.03,.60,.03,.05),6)
tail(-.030,-.058,zt+.030,1.02,.115,.013); tail(.035,.070,zt+.026,1.11,.110,.020)
c.knit_cuffs((0.62, 0.8, 0.24, 0.05))
c.put(uv,.0050); paint(c,uv,BASE,PALE,dirt=.25)
SZ=1024; yy,xx=np.mgrid[0:SZ,0:SZ]/SZ; yy=1-yy; C_,H=cloth(SZ,BASE,PALE); ro=np.full((SZ,SZ),.9); me=np.zeros((SZ,SZ))
hems(C_,H,xx,yy,((.02,.80,.58,.17,.85,.106),(.62,.24,.17,.22,.135,.15),(.80,.24,.17,.22,.135,.15),(.62,.50,.17,.07,.142,.04),(.80,.50,.17,.07,.142,.04),(.02,.02,.96,.20,.75,.17)))
def knit(m,rx,ry,rw,rh,nu,nv,ribs,long_x):
    """rows of V-shaped stitches; the scarf runs along x of its patch or along y"""
    a=(xx-rx)/rw; b=(yy-ry)/rh; u=b*nu; v=a*nv; f=u%1; leg=np.abs(f-.5); q=(v+leg*1.1)%1; st=np.sin(np.pi*q)**.7*np.clip(np.sin(np.pi*np.clip((f*2)%1,0,1)),0,1)**.45; rb=.5+.5*np.sin(b*2*np.pi*ribs); h=(st*(.55+.45*rb)); cc=np.array([.60,.545,.43]); band=((a*6.2)%1<.22); cc=np.where(band[...,None],[.25,.075,.085],cc); C_[m]=(cc*(.45+.62*h)[...,None]*(1+.08*noise(SZ,1.0,31))[...,None])[m]; H[m]=(.0022*h)[m]; ro[m]=.95
m=(xx<.61)&(yy>.23)&(yy<.51); knit(m,.02,.24,.58,.26,16,95,8,True); m=(xx<.61)&(yy>=.51)&(yy<.79); knit(m,.02,.52,.58,.26,15,52,7,True)
m=(yy>.65)&(xx>.61)&(xx<.94)&(yy<.79); C_[m]=(np.array([.30,.27,.22])*(1+.08*noise(SZ,1.2,4))[...,None])[m]
m=(xx>.9)&(yy>.9); C_[m]=[.045,.020,.026]; ro[m]=.32; H[m]=0; ribs(C_,H,xx,yy,(0.62, 0.8, 0.24, 0.05),(0.2, 0.17, 0.14)); save('Irene_JacketTrim',np.clip(C_,0,1),H,ro,.0007,1,me)
