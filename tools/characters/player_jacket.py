"""The player's faded grey-green winter parka: closed over a storm flap, stand collar with fleece inside, hood down on the back, two roomy pockets. Nothing on it says who wears it."""
from wool import *
reset(); c=Coat(); hz=c.A[c.hem][:,2].mean(); uv=unwrap(c.R,c.F,c.region()); zt=c.R[c.neck][:,2].min()-.004; print('front',zt,'hem',hz)
BASE,PALE=(.190,.190,.150),(.36,.355,.30); LINE=(.56,.52,.44)
c.top((.02,.66,.40,.18),1.30)
def rigid(Q,on,most,rect):
    """lays a ring on the coat by moving every slice of it as a whole: moved point by point, its inside comes through its outside"""
    p=Q[:,on]; e=(c.out(p.reshape(-1,3),.004)-p.reshape(-1,3)).reshape(p.shape).mean(1); e=np.stack([gf(e[:,i],3,mode='nearest') for i in range(3)],1); e*=np.minimum(1,most/np.linalg.norm(e,axis=1).clip(1e-6))[:,None]; c.sheet(Q+e[:,None],rect)
# stand collar, open at the throat by a finger's width
c.close=.86; a=np.linspace(.06,2*np.pi-.06,110)
def collar(x):
    k=abs(x-np.pi)/np.pi; h=1-.20*np.clip((k-.60)/.38,0,1); return [(.008,-.016),(-.002,.004),(-.004,.026*h),(-.003,.050*h),(.000,.060*h),(.005,.0635*h),(.0105,.060*h),(.0125,.048*h),(.0135,.024*h),(.0165,.004*h),(.0210,-.010),(.0200,-.022),(.012,-.020)]
rigid(c.closed(c.sweep(a,collar)),slice(8,11),.012,(.02,.02,.58,.16))
# hood, lying folded behind the collar
a=np.linspace(.62,2*np.pi-.62,120)
def hood(x):
    k=np.clip(abs(x-np.pi)/(np.pi-.62),0,1); b=1-k**2*(3-2*k); H=.012+.036*b; O=.034+.084*b; Dn=.014+.177*b; i=.0165
    return [(i,-.012),(i,.004),(i+.001,H*.5),(i+.005,H*.9),(i+.014,H+.006*b),(O*.62+.004,H*.82),(O*.88,H*.25),(O,-.02*b-.004),(O*1.02,-Dn*.45),(O*.93,-Dn*.75),(O*.72,-Dn*.97),(O*.48,-Dn),(i+.006,-Dn*.80),(i+.002,-Dn*.4),(i,-.012)]
Q=c.closed(c.sweep(a,hood))
for i in range(len(a)): b=1-np.clip(abs(a[i]-np.pi)/(np.pi-.62),0,1); Q[i,5:12]+=np.array([0,0,1.])*.006*math.sin(a[i]*8+.7)*b
rigid(Q,slice(7,12),.030,(.02,.20,.58,.20))
for s in(1,-1):          # drawcords
    q=[c.hit(s*(.046+.004*math.sin(t*3)),zt-.012-.105*t,.0085)[0] for t in np.linspace(0,1,14)]; c.tube(q,.0024,(.90,.86,.03,.02),6); c.tube([q[-1],q[-1]-[0,0,.018]],.0042,(.985,.90,.01,.02),8)
# storm flap over the zip, with snaps
zz=np.linspace(zt,hz+.004,46); xs=np.linspace(-.030,.030,7); G=np.array([[c.hit(x+.004,z,.0055-.003*abs(x/.03)**3)[0] for x in xs] for z in zz]); G[1:-1]=.5*G[1:-1]+.25*(G[2:]+G[:-2]); c.sheet(G,(.62,.02,.36,.08),t=.004)
for z in np.linspace(zt-.030,hz+.055,7): q,n=c.hit(.018,z,.0095); c.disc(q,n,.0070,.0032,(.97,.97))
def side(s):          # how far the front of the coat reaches before it turns to the side
    m=[]
    for z in np.linspace(.79,.965,12):
        x=.06
        while x<.22 and c.hit(s*(x+.004),z)[1][1]<-.50 and abs(c.hit(s*(x+.004),z)[0][1]-c.hit(s*x,z)[0][1])<.010: x+=.004
        m.append(x)
    return np.percentile(m,40)
lim=min(side(1),side(-1)); PW=float(np.clip(lim-.040,.112,.135)); PX=max(min(.136,lim-PW/2-.004),.034+PW/2); print('front reaches',lim,'pocket',PX,PW)
for s in(1,-1):
    n0=len(c.L); r=(.62+.18*(s<0),.24,.17,.20); c.patch(s*PX,.868,PW,.155,.0040,r,puff=.006,shape=lambda u,v:(u*(1+.05*(1-v)/2),v-.045*(1-u*u)*(1-v)/2)); c.patch(s*PX,.940,PW+.008,.052,.0108,(r[0],.46,.17,.08),t=.0045)
    q,n=c.hit(s*PX,.925,.0150); c.disc(q,n,.0070,.0032,(.97,.97))
    for q_ in c.L[n0:]: q_[3][:]=c.near(q_[0]-[0,0,.015])
    welt(c,s,.104,1.215,(.62+.18*(s<0),.56,.17,.06),w=.022,h=.140,lean=.16)
c.knit_cuffs((.02,.86,.6,.045),.024,.030,.35)
c.put(uv,.0055,.075); paint(c,uv,BASE,PALE,dirt=.50,nappy=.30,worn=2.2,lines=(1.335,1.045),fold=1)
# --- paint of the small pieces
SZ=1024; yy,xx=np.mgrid[0:SZ,0:SZ]/SZ; yy=1-yy; wv=noise(SZ,.7,1,(2.4,.6))+noise(SZ,.7,2,(.6,2.4)); C_=np.array(BASE)*(1+.04*wv+.07*noise(SZ,40,9))[...,None]; H=.00006*wv+.0002*noise(SZ,14,14)*(yy<.42); ro=np.full((SZ,SZ),.88); me=np.zeros((SZ,SZ))
hems(C_,H,xx,yy,((.62,.02,.36,.08,.72,.060),(.62,.24,.17,.20,.135,.155),(.80,.24,.17,.20,.135,.155),(.62,.46,.17,.08,.143,.052),(.80,.46,.17,.08,.143,.052),(.62,.56,.17,.06,.14,.022),(.80,.56,.17,.06,.14,.022)),(.005,.011))
for rx,ry,rw,rh,wm,hm in ((.62,.02,.36,.08,.72,.060),(.62,.24,.17,.20,.135,.155),(.80,.24,.17,.20,.135,.155),(.62,.46,.17,.08,.143,.052),(.80,.46,.17,.08,.143,.052)):      # rubbed edges
    e=np.minimum(np.minimum(xx-rx,rx+rw-xx)*wm/rw,np.minimum(yy-ry,ry+rh-yy)*hm/rh); k=np.where(e>-.003,np.exp(-np.clip(e,0,1)/.0035),0)*np.clip(.6+.5*noise(SZ,12,41),0,1); C_+=(np.array(PALE)-C_)*(.6*k)[...,None]
fl=noise(SZ,2.2,4)+.6*noise(SZ,1,5); m=(xx<.61)&(yy>.02+.16*1.7/11)&(yy<.02+.16*4.4/11); C_[m]=(np.array(LINE)*(1+.16*fl)[...,None])[m]; H[m]=(.0005*fl)[m]; ro[m]=.97
wa=np.sin(xx*2*np.pi*150); m=(yy>.65)&(yy<.85)&(xx<.44); C_[m]=(np.array([.060,.058,.056])*(1+.18*wa)[...,None])[m]; H[m]=(.0003*wa)[m]
m=(xx>.885)&(yy>.85)&(xx<.94); C_[m]=[.05,.055,.06]; m=(xx>.95)&(yy>.93); C_[m]=[.12,.12,.12]; me[m]=.85; ro[m]=.4; m=(xx>.98)&(yy>.88)&(yy<.93); C_[m]=[.03,.03,.03]; ro[m]=.5
ribs(C_,H,xx,yy,(.02,.86,.6,.045),(.060,.058,.048)); save('Player_JacketTrim',np.clip(C_,0,1),H,ro,.0007,1,me)
