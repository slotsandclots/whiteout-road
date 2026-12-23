"""Dale's blaze orange hunting coat: padded canvas, black shoulder patches, fleece collar, storm flap, big game pockets."""
from trim import *
reset(); c=Coat(); uv=unwrap(c.R,c.F,c.region()); hz=c.A[c.hem][:,2].mean()
# fleece collar, folded over
c.close=.90; a=np.linspace(.09,2*np.pi-.09,110)
def col(x):
    k=abs(x-np.pi)/np.pi; ld=np.clip((k-.72)/.24,0,1); h=1-.18*ld; L=[(.010,-.016),(-.005,.006),(-.006,.026*h),(-.004,.046*h),(.003,.056*h),(.013,.055*h),(.022,.044*h),(.030,.026*h),(.037,.006*h),(.043,-.014*h),(.045,-.024*h),(.038,-.028*h),(.028,-.012*h),(.016,.014*h)]
    return [(p+.012*ld*(i>4),q) for i,(p,q) in enumerate(L)]
c.top((.02,.66,.40,.22),1.28); Q=c.closed(c.sweep(a,col)); c.sheet(Q,(.02,.02,.96,.20),lift=.004)
# storm flap over the zip, with snaps
zt=c.R[c.neck][:,2].min()-.004; zz=np.linspace(zt,hz+.004,46); xs=np.linspace(-.030,.030,7); G=np.array([[c.hit(x+.004,z,.0055-.003*abs(x/.03)**3)[0] for x in xs] for z in zz]); G[1:-1]=.5*G[1:-1]+.25*(G[2:]+G[:-2]); c.sheet(G,(.02,.90,.60,.08),t=.004)
for z in np.linspace(zt-.035,hz+.05,6): q,n=c.hit(.016,z,.0095); c.disc(q,n,.0075,.0035,(.95,.95))
# pockets: two big ones with flaps, one on the chest
for s in(1,-1):
    c.patch(s*.138,.985,.150,.165,.0055,(.02+.25*(s<0),.25,.23,.26),puff=.016); c.patch(s*.138,1.060,.160,.060,.0230,(.02+.25*(s<0),.53,.23,.10),t=.004)
    q,n=c.hit(s*.138,1.042,.0265); c.disc(q,n,.0075,.0035,(.95,.95))
c.patch(.115,1.300,.105,.120,.0050,(.54,.25,.20,.24),puff=.006); c.patch(.115,1.352,.112,.040,.0125,(.54,.51,.20,.08),t=.004); q,n=c.hit(.115,1.342,.016); c.disc(q,n,.0065,.003,(.95,.95))
c.patch(0,1.235,.095,.115,.004,(.78,.25,.19,.24),t=.0015,back=True)           # licence tag on the back
c.knit_cuffs((0.02, 0.985, 0.6, 0.012))
c.put(uv,.006)
# --- cloth
SZ=2048; (p,h,k,nk,al,os_),mask,tx=raster(uv,c.F,[c.A,c.dH,c.dC,c.dN,c.along,on_sleeve(c.A,c.F)*1.],SZ); x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]; S=c.S; sl=(al>.035)&(x>S[0]+.015)&(os_>.5); arm=np.where(x>S[0]-.02,np.abs(al-.035),1)
yoke=(z>S[2]-.085-.03*np.clip(x/.2,0,1)); yoke=np.where(sl,al<.10,yoke); ys=np.where(sl,np.abs(al-.10),np.abs(z-(S[2]-.085-.03*np.clip(x/.2,0,1)))); elb=sl&(np.abs(al-np.linalg.norm(c.E-c.S))<.10)&(y>.02)&(x>S[0]+.045)
quilt=np.where(sl|yoke,1,np.minimum(np.abs(((z-1.0)/.115)%1-.5)*.115,1)); quilt=np.where(sl|yoke,1,quilt)
ln=np.maximum.reduce([stitch(h,.030),stitch(h,.036),stitch(k,.034),stitch(k,.040),stitch(arm,.004),stitch(arm,.010),stitch(ys,.004)]); gr=np.maximum.reduce([np.exp(-(arm/.0013)**2),np.exp(-(ys/.0013)**2),.0*quilt])
wv=noise(SZ,.7,1,(2.4,.6))+noise(SZ,.7,2,(.6,2.4)); pk=noise(SZ,13,8)*np.exp(-np.minimum(np.minimum(h,k),np.minimum(arm,ys))/.022); cr=np.exp(-(np.abs(noise(SZ,11,3))/.10)**2)
H=.00006*wv-.0008*ln-.0014*gr+.0008*pk+.0005*noise(SZ,38,12)-.0002*cr
org=np.array([.86,.165,.010]); blk=np.array([.020,.019,.018]); fad=np.clip(.5*np.clip(pk,0,2)+.25*noise(SZ,60,5),0,1)
dark=yoke|elb; col_=np.where(dark[...,None],blk,org)*(1+.05*wv*.6+.06*noise(SZ,90,9))[...,None]; col_=col_+(np.where(dark[...,None],[.05,.048,.045],[.90,.30,.075])-col_)*(.4*fad)[...,None]
dirt=np.clip(np.exp(-k/.07)*.6+np.exp(-h/.10)*.5+.30*np.clip(noise(SZ,50,7),0,2)*(z<1.15)+.15*cr,0,1); col_=col_+(np.array([.085,.050,.028])-col_)*(.45*dirt)[...,None]; col_*=(1-.5*gr-.28*ln)[...,None]
save('Dale_Jacket',col_,H,np.clip(.86+.02*wv-.05*fad,0,1),tx); print('texel mm',tx*1000)
SZ=1024; yy,xx=np.mgrid[0:SZ,0:SZ]/SZ; yy=1-yy; C_=np.zeros((SZ,SZ,3)); H=np.zeros((SZ,SZ)); ro=np.full((SZ,SZ),.9); me=np.zeros((SZ,SZ)); wv=noise(SZ,.7,1,(2.4,.6))+noise(SZ,.7,2,(.6,2.4))
fl=noise(SZ,2.2,4)+.6*noise(SZ,1,5); m=yy<.24; C_[m]=(np.array([.030,.028,.026])*(1+.32*fl)[...,None])[m]; H[m]=(.0006*fl)[m]; ro[m]=.97
m=yy>=.24; o=org*(1+.035*wv+.05*noise(SZ,60,9))[...,None]; C_[m]=o[m]; H[m]=(.00006*wv)[m]
for rx,ry,rw,rh,wm,hm in((.02,.25,.23,.26,.15,.165),(.27,.25,.23,.26,.15,.165),(.02,.53,.23,.10,.16,.06),(.27,.53,.23,.10,.16,.06),(.54,.25,.20,.24,.105,.12),(.54,.51,.20,.08,.112,.04),(.02,.90,.60,.08,.62,.06)):
    e=np.minimum(np.minimum(xx-rx,rx+rw-xx)*wm/rw,np.minimum(yy-ry,ry+rh-yy)*hm/rh); i=e>-.004; l=np.where(i,np.maximum(stitch(e,.005),stitch(e,.011)),0); w=np.where(i,np.exp(-np.clip(e,0,1)/.003),0); d=np.where(i,np.clip(.35*np.clip(noise(SZ,30,7),0,2)+.4*np.exp(-np.clip(yy-ry,0,1)/.05),0,1),0); C_=C_+(np.array([.085,.05,.028])-C_)*(.35*d+.12*w)[...,None]; C_*=(1-.3*l)[...,None]; H-=.0008*l
m=(xx>.77)&(yy>.24)&(yy<.50); C_[m]=[.62,.60,.54]; q=m&(np.abs((yy*46)%1-.5)<.16)&(xx>.80)&(xx<.95)&(yy<.41); C_[q]=[.05,.05,.05]; q=m&(yy>.44)&(yy<.475)&(xx>.80)&(xx<.95); C_[q]=[.10,.16,.09]; ro[m]=.35; H[m]=0
m=(yy>.65)&(yy<.885)&(xx<.44); u_,v_=(xx-.02)/.40*.34,(yy-.66)/.22*.27; b1=(np.sin(u_*2*np.pi/.030)>.1)*1.; b2=(np.sin(v_*2*np.pi/.030)>.1)*1.; q=np.array([.018,.050,.032])*(1-.42*(b1+b2))[...,None]*(1+.06*wv)[...,None]+np.array([.20,.17,.10])*((np.abs(np.sin(u_*np.pi/.030+.4))<.035)|(np.abs(np.sin(v_*np.pi/.030+.4))<.035))[...,None]*.5; C_[m]=q[m]; H[m]=(.00005*wv)[m]
m=(xx>.9)&(yy>.9); C_[m]=[.10,.095,.09]; me[m]=.8; ro[m]=.42; H[m]=0; ribs(C_,H,xx,yy,(0.02, 0.985, 0.6, 0.012),(0.02, 0.02, 0.022)); save('Dale_JacketTrim',np.clip(C_,0,1),H,ro,.0007,1,me)
