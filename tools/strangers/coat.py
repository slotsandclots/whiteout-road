"""One coat script for all strangers. ME['wear'] says how it is cut: collar, hood, closing, pockets, scarf, cloth and colours. Run after coat_sim.py"""
from wool import *
from lib import ME
O=ME['wear']; reset(); c=Coat(); hz=c.A[c.hem][:,2].mean(); BASE,PALE=O['base'],O.get('pale',tuple(min(1,x*2+.01) for x in O['base'])); TRIM=O.get('trim',BASE); LINE=O.get('lining',(.56,.52,.44)); UNDER=O.get('under',(.10,.10,.11)); OPEN=O.get('open'); FEM=c.N[2]<1.45; S_=.89 if FEM else 1.
if OPEN:
    zt=c.neckP[c.neckP[:,1].argmin(),2]-.004; c.shut=BVHTree.FromPolygons([tuple(q) for q in c.R],c.F); wd=lambda z:np.interp(z,[hz,(hz+zt)/2,zt+.03],[OPEN*1.35,OPEN,OPEN*.85]); c.open_front(wd)
else: zt=c.R[c.neck][:,2].min()-.004; wd=None
uv=unwrap(c.R,c.F,c.region(),**({'method':'MINIMUM_STRETCH'} if O.get('even_uv') else {})); print('front',zt,'hem',hz,'neck',c.N[2])
c.top((.02,.66,.40,.18),zt-.16,O.get('top_wide',.17),O.get('top_slack',.003) if not OPEN else .001)
if O.get('neckline'): import neckline; neckline.dress(c,O['neckline'],S_,c.N[2])
def rigid(Q,on,most,rect):
    """lays a ring on the coat by moving every slice of it as a whole: moved point by point, its inside comes through its outside"""
    p=Q[:,on]; e=(c.out(p.reshape(-1,3),.004)-p.reshape(-1,3)).reshape(p.shape).mean(1); e=np.stack([gf(e[:,i],3,mode='nearest') for i in range(3)],1); e*=np.minimum(1,most/np.linalg.norm(e,axis=1).clip(1e-6))[:,None]; c.sheet(Q+e[:,None],rect)
assert not(O.get('bag') and O.get('hood')=='fur'),'they share a place on the texture'
COL,HOOD,FLAP,SCARF=(.02,.02,.58,.16),(.02,.20,.58,.20),(.62,.02,.36,.08),(.02,.42,.58,.22)
col=O.get('collar','stand'); gap={'stand':.06,'fleece':.09,'fold':.30}.get(col,.06)+(.35 if OPEN else 0); a=np.linspace(gap,2*np.pi-gap,110)
def stand(x): k=abs(x-np.pi)/np.pi; h=(1-.20*np.clip((k-.60)/.38,0,1))*O.get('high',1)*(.92 if FEM else 1); return [(.008,-.016),(-.002,.004),(-.004,.026*h),(-.003,.050*h),(.000,.060*h),(.005,.0635*h),(.0105,.060*h),(.0125,.048*h),(.0135,.024*h),(.0165,.004*h),(.0210,-.010),(.0200,-.022),(.012,-.020)]
def fleece(x):
    k=abs(x-np.pi)/np.pi
    if O.get('soft_collar'):          # lies down on the shoulders, close to the neck, its points rounded off
        h=1-.22*np.clip((k-.60)/.3,0,1); e=np.sqrt(np.clip(1-np.clip((k-.86)/.115,0,1)**2,.05,1)); nr=O.get('neck_in',.020); bk=1-np.clip((k-.45)/.4,0,1); u=.012*bk; L=[(.004,-.018),(-.3*nr,-.004),(-.75*nr,.010+u*.4),(-nr,.024*h+u),(-.92*nr,.0345*h+u),(-.55*nr,.0400*h+u),(-.05*nr,.0385*h+u),(.35*nr+.004,.031*h+u*.8),(.022,.016*h+u*.4),(.0315,-.004*h),(.0385,-.025*h),(.0350,-.033*h),(.022,-.018*h),(.010,.004)]; return [(p,q if i<7 else L[6][1]+(q-L[6][1])*e) for i,(p,q) in enumerate(L)]
    ld=np.clip((k-.72)/.24,0,1); h=1-.18*ld; L=[(.010,-.016),(-.005,.006),(-.006,.026*h),(-.004,.046*h),(.003,.056*h),(.013,.055*h),(.022,.044*h),(.030,.026*h),(.037,.006*h),(.043,-.014*h),(.045,-.024*h),(.038,-.028*h),(.028,-.012*h),(.016,.014*h)]; return [(p+.012*ld*(i>4),q) for i,(p,q) in enumerate(L)]
def fold(x): k=abs(x-np.pi)/np.pi; f=1+.45*np.clip((k-.5)/.3,0,1); h=(1-.45*np.clip((k-.55)/.4,0,1))*(.35 if O.get('scarf') else 1); return [(.004,-.014),(-.004,.003),(-.004,.018*h),(-.002,.032*h),(.005,.038*h),(.013,.035*h),(.024,.018*h),(.036*f,-.004),(.050*f,-.024),(.066*f,-.046),(.063*f,-.049),(.040*f,-.018),(.018,.004)]
if col=='stand': c.close=O.get('close',.86); rigid(c.closed(c.sweep(a,stand)),slice(8,11),.012,COL)
elif col=='fleece': c.close=.90; c.sheet(c.closed(c.sweep(a,fleece)),COL,lift=.004)
elif col=='fold': c.close=.93; c.sheet(c.closed(c.sweep(a,fold)),COL,lift=.0045)
elif col=='crew':
    c.close=O.get('close',.97); b=np.linspace(0,2*np.pi,97)[:-1]; c.sheet(c.sweep(b,lambda x:[(.004,-.012),(-.003,-.004),(-.006,.004),(-.004,.009),(.001,.010),(.004,.004),(.007,-.006),(.008,-.014),(.004,-.013)]),COL,True)
if O.get('hood'):
    a=np.linspace(.62,2*np.pi-.62,120)
    def hood(x): k=np.clip(abs(x-np.pi)/(np.pi-.62),0,1); b=1-k**2*(3-2*k); H=.012+.036*b; O_=.034+.084*b; Dn=.014+.177*b; i=.0165; return [(i,-.012),(i,.004),(i+.001,H*.5),(i+.005,H*.9),(i+.014,H+.006*b),(O_*.62+.004,H*.82),(O_*.88,H*.25),(O_,-.02*b-.004),(O_*1.02,-Dn*.45),(O_*.93,-Dn*.75),(O_*.72,-Dn*.97),(O_*.48,-Dn),(i+.006,-Dn*.80),(i+.002,-Dn*.4),(i,-.012)]
    c.close=min(.86,O.get('close',.86)+.05); Q=c.closed(c.sweep(a,hood)); bb=1-np.clip(abs(a-np.pi)/(np.pi-.62),0,1); Q[:,5:12,2]+=(.006*np.sin(a*8+.7)*bb)[:,None]; rigid(Q,slice(7,12),.030,HOOD)
    if O['hood']=='fur':
        ed=Q[:,4]; ns=10; rd=np.c_[np.sin(a),-np.cos(a),0*a]; sw=np.clip(np.minimum(np.arange(120),119-np.arange(120))/7,.25,1); FT=np.array([[ed[i]+(rd[i]*math.cos(t)*.016+np.array([0,0,1.])*math.sin(t)*.014)*sw[i] for t in np.arange(ns+1)*2*np.pi/ns] for i in range(120)]); c.sheet(FT,(.02,.93,.30,.05)); fp=FT.reshape(-1,3); fN=normals(fp,grid(120,ns+1)); fN=fN if ((fp-ed.repeat(ns+1,0))*fN).sum()>0 else -fN
        from face_sculpt import strands
        p,f,u,r=strands(fp,fN,None,np.ones(len(fp),bool),5200,lambda q:.026,lambda q,m:(q[0]*3,.6,-.5),5,.0021,2,1.0,.007,.6); c.L.append((p,f,np.c_[.34+.26*u[:,0],.93+.06*u[:,1]][np.array([x for q in f for x in q])],c.near(p)))
# --- closing
cl=O.get('close_by','flap')
if OPEN:
    for s in(1,-1):
        zs=np.linspace(zt+.006,hz+.004,60); g=np.array([[c.hit(s*(wd(z)+k),z,.0045-.0065*max(0,(k-.036)/.010))[0] for k in(.004,.010,.018,.030,.040,.046)] for z in zs]); g[1:-1]=.5*g[1:-1]+.25*(g[2:]+g[:-2]); c.sheet(g,(FLAP[0],FLAP[1]+(0 if s>0 else .10),FLAP[2],FLAP[3]),t=.0045)
        for z in np.linspace(zt-.05,hz+.06,O.get('n_buttons',5)): button(c,s*(wd(z)+.020),z,.0075,(.97,.97),.0095)
elif cl=='flap':
    zz=np.linspace(zt,hz+.004,46); xs=np.linspace(-.030,.030,7); G=np.array([[c.hit(x+.004,z,.0055-.003*abs(x/.03)**3)[0] for x in xs] for z in zz]); G[1:-1]=.5*G[1:-1]+.25*(G[2:]+G[:-2]); c.sheet(G,FLAP,t=.004)
    for z in np.linspace(zt-.030,hz+.055,O.get('n_buttons',7)): q,n=c.hit(.018,z,.0095); c.disc(q,n,.0070,.0032,(.97,.97))
elif cl=='zip':
    zz=np.linspace(zt,hz+.004,60); G=np.array([[c.hit(x,z,o)[0] for x,o in((-.012,.0005),(-.008,.0030),(-.003,.0038),(.003,.0038),(.008,.0030),(.012,.0005))] for z in zz]); G[1:-1]=.5*G[1:-1]+.25*(G[2:]+G[:-2]); c.sheet(G,FLAP)
elif cl=='buttons':
    edge(c,-.060*S_,.046*S_,zt,hz+.004,FLAP)
    for z in np.linspace(zt-.05,hz+(.17 if hz<.65 else .07),O.get('n_buttons',5)): button(c,.016,z,.0150,(.97,.97),.0110)
elif cl=='toggles':
    edge(c,-.055*S_,.040*S_,zt,hz+.004,FLAP)
    for z in np.linspace(zt-.045,hz+.16,4):
        if O.get('scarf',{}).get('tails',1) and O.get('scarf') and z>zt-.29: continue          # under the ends of the scarf
        c.tube([c.hit(x,z+.002*math.sin(x*200),.0125)[0] for x in np.linspace(-.045,.045,12)],.0024,(.90,.86,.03,.02),6); c.tube([c.hit(x,z,.0175)[0] for x in np.linspace(-.006,.030,7)],[.002,.0045,.0052,.0055,.0052,.0045,.002],(.965,.965,.01,.01),8)
# --- pockets, placed by the length of the coat
pz=O.get('pocket_z',max(hz+.150,(.965 if not FEM else .855) if hz>.70*S_ else hz+.24)); pw,ph=.140*S_,.155*S_
def side(s):
    m=[]
    for z in np.linspace(pz-.07,pz+.09,10):
        x=.06
        while x<.22 and c.hit(s*(x+.004),z)[1][1]<-.50 and abs(c.hit(s*(x+.004),z)[0][1]-c.hit(s*x,z)[0][1])<.010: x+=.004
        m.append(x)
    return np.percentile(m,40)
lim=min(side(1),side(-1)); PW=float(np.clip(lim-.040,.100,.140)); PX=max(min(.136,lim-PW/2-.004),.034+PW/2+(wd(pz)+.012 if OPEN else 0)); pk=O.get('pockets','patch'); print('pocket',PX,PW,pz)
for s in(1,-1):
    n0=len(c.L); r=(.62+.18*(s<0),.24,.17,.20)
    if pk=='patch':
        c.patch(s*PX,pz,PW,ph,.0045,r,puff=O.get('puff',.009),shape=lambda u,v:(u*(1+.05*(1-v)/2),v-.045*(1-u*u)*(1-v)/2)); c.patch(s*PX,pz+ph*.46,PW+.008,.050,.0055+O.get('puff',.009)+.006,(r[0],.46,.17,.08),t=.0045); q,n=c.hit(s*PX,pz+ph*.38,.0105+O.get('puff',.009)+.004); c.disc(q,n,.0070,.0032,(.97,.97))
    elif pk=='open': c.patch(s*PX,pz,PW,ph,.0045,r,puff=O.get('puff',.008)); c.patch(s*PX,pz+ph*.44,PW+.004,.034,.0105,(r[0],.46,.17,.08),t=.0045)
    elif pk=='welt': welt(c,s,PX+.006,pz+.03,(.62+.18*(s<0),.56,.17,.06),w=.026,h=.150,lean=.18)
    if O.get('chest') and pk!='welt': welt(c,s,.104*S_,zt-.185*S_,(.62+.18*(s<0),.56,.17,.06),w=.022,h=.130,lean=.16)
    for q_ in c.L[n0:]: q_[3][:]=c.near(q_[0]-[0,0,.015])
if O.get('badge'): c.patch(.092*S_,zt-.115*S_,.075,.050,.0045,(.80,.86,.08,.05),t=.0015)
if O.get('scarf'):
    KN=(.02,.42,.58,.12); kg=O['scarf'].get('fat',1.); c.close=.95
    def turn(r0,z0,rad,tilt,ph):
        b=np.linspace(np.pi,3*np.pi,121); C=c.ring(b%(2*np.pi)); u=np.c_[np.sin(b),-np.cos(b),0*b]; p=C+u*r0+np.c_[0*b,0*b,z0+tilt*np.cos(b+ph)+.004*np.sin(3*b+ph)]; p=np.stack([gf(p[:,i],2,mode='wrap') for i in range(3)],1); ns=18; p[-1]=p[0]; u[-1]=u[0]; G=np.zeros((121,ns+1,3))
        for i in range(121):
            for j in range(ns+1): t=j/ns*2*np.pi; k=1+.10*math.sin((b[i]%(2*np.pi-1e-9))*7+ph+2*math.sin(t)); G[i,j]=p[i]+u[i]*rad*.62*math.cos(t)*k+np.array([0,0,1.])*rad*math.sin(t)*k
        c.sheet(G,KN)
    up=O['scarf'].get('up',.012); turn(.022,.010+up,.031*kg,-.016,0); turn(.036,-.018+up,.035*kg,-.012,.5)
    def tail(x0,x1,z0,z1,w,off):
        zz=np.linspace(z0,z1,40); us=np.linspace(-1,1,11); G=[]
        for i,z in enumerate(zz): k=i/39; cx=x0+(x1-x0)*k+.006*math.sin(k*5); ww=w*(.55+.45*min(1,k*3)); G.append([c.hit(cx+q*ww/2,z,off+.016*max(0,1-k*3.2)**.6+.006*math.cos(q*4.6)-.006*max(0,1-k*5))[0] for q in us])
        G=np.array(G)
        for _ in range(3): G[1:-1]=.5*G[1:-1]+.25*(G[2:]+G[:-2])
        c.sheet(G,(.02,.54,.58,.10),t=.009)
    if O['scarf'].get('tails',1): tail(-.030,-.055,zt+.030,zt-.34,.105,.013); tail(.032,.062,zt+.026,zt-.27,.100,.020)
c.knit_cuffs((.02,.86,.6,.045),.024,.030,O.get('cuff_room',.35))
if O.get('layer'):          # something longer worn under it, seen below the hem
    ly=O['layer']; P_=c.R[c.hem]; g_=np.arctan2(P_[:,0],-P_[:,1]+.0); o_=np.argsort(g_); P_=P_[o_]; b=np.linspace(-np.pi,np.pi,121)[:-1]; aa=np.r_[g_[o_]-2*np.pi,g_[o_],g_[o_]+2*np.pi]; Rg=np.stack([gf(np.interp(b,aa,np.r_[P_[:,i],P_[:,i],P_[:,i]]),1.2,mode='wrap') for i in range(3)],1); cn=Rg.mean(0); G=[]
    for i,t in enumerate(np.linspace(0,1,ly.get('rows',12))):
        q=Rg-cn; q=q*(1-.10+t*ly.get('flare',.03)); fo=ly.get('folds',.004)*t*np.sin(b*13+1.5*np.sin(b*3)+t*.6); q[:,:2]*=(1+fo[:,None]/.17); q[:,2]=Rg[:,2]*(1-min(1,t*2))+(hz+.05)*min(1,t*2)-cn[2]+(-ly['length']-.05)*t; G.append(q+cn)
    G=np.array(G).transpose(1,0,2); G[...,2]+=.035*(1-np.linspace(0,1,G.shape[1]))[None]; n0=len(c.L); c.sheet(np.concatenate([G,G[:1]]),(.62,.64,.17,.20),t=.004)
    A_,f_,u_,w_=c.L[-1]; tl=np.clip((c.R[c.hem].mean(0)[2]-A_[:,2]),0,1); hw=c.w[c.hem][cKDTree(c.R[c.hem]*[1,1,0]).query(A_*[1,1,0])[1]].copy()
    ks=B[bi('calf_l')][2,3]; cf=np.clip((ks+.03-A_[:,2])/.13,0,1)*.8
    for s in('_l','_r'): i,j=bi('thigh'+s),bi('calf'+s); m=(hw[:,i]+hw[:,j])*cf; m=np.maximum(m,hw[:,j]); hw[:,i],hw[:,j]=hw[:,i]+hw[:,j]-m,m
    w_[:]=hw
if O.get('bag'):          # a bag on the hip, its strap over the other shoulder
    bg=O['bag']; sd=1; sh=c.S[0]*.62; full=BVHTree.FromPolygons([tuple(q) for q in c.R],c.F)
    def ringpt(front):
        out=[]
        for t in np.linspace(0,1,34):
            x=-sh*(1-t)+(lim+.055)*t; z=(c.S[2]+.055)*(1-t)+(pz+.10)*t; h=c.hit(x*sd,min(z,c.S[2]-.012),.004,back=not front)[0]; h[2]=z if z<c.S[2]-.012 else h[2]
            out.append(h)
        return out
    fr,ba=ringpt(True),ringpt(False); top_=[(fr[0]*(1-k)+ba[0]*k)+[0,0,.075*math.sin(k*np.pi)] for k in np.linspace(0,1,9)[1:-1]]; path=np.array(fr[::-1]+top_+ba); path=c.out(path,.007); path=np.stack([gf(path[:,k],1.5,mode='nearest') for k in range(3)],1); T_=np.gradient(path,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); d,i=c.surf.query(path,6); nn=c.n[i].mean(1); nn/=np.linalg.norm(nn,axis=1,keepdims=True); sdv=np.cross(T_,nn); sdv/=np.linalg.norm(sdv,axis=1,keepdims=True); G=np.stack([path+sdv*k*.019 for k in np.linspace(-1,1,5)],1); G=np.stack([gf(G[...,k],(1.2,0),mode='nearest') for k in range(3)],-1); c.sheet(G,(.02,.955,.42,.03),t=.0035)
    q=(path[0]+path[-1])/2; q=np.array([q[0]+.02,0.,pz-.02]); w_,h_,t_=bg.get('size',(.30,.24,.085)); us=np.linspace(0,2*np.pi,41); G=[]; ex=lambda v,p:np.sign(v)*abs(v)**p
    for v in np.linspace(0,1,15): k=(1-abs(2*v-1)**9)**.5 if 0<v<1 else .02; G.append([[q[0]+t_*.5*ex(math.cos(a_),.45)*(k*.8+.2*(0<v<1)),q[1]+w_*.5*ex(math.sin(a_),.35)*k,q[2]+h_*(v-.5)] for a_ in us])
    hipw=c.near(np.array([[lim+.02,0,pz+.06]])); c.sheet(np.array(G).transpose(1,0,2),(.47,.955,.12,.03),w=hipw)
    G=np.array([[[q[0]+t_*.5+.006+.004*math.sin(v*3),q[1]+w_*.51*u,q[2]+h_*(.53-.62*v)] for v in np.linspace(0,1,9)] for u in np.linspace(-1,1,9)]); G[:,0,0]-=.03; c.sheet(G,(.47,.955,.12,.03),t=.004,w=hipw)
for f in O.get('more',()): f(c,dict(zt=zt,hz=hz,S=S_))
c.put(uv,O.get('thick',.0055),.075)
# --- cloth: wool, cloth (canvas, cotton), nylon (quilted or plain) or rubber
kind=O.get('cloth','cloth'); N=WHO.title(); SZ=2048; (p,h,k,nk,al),mask,tx=raster(uv,c.F,[c.A,c.dH,c.dC,c.dN,c.along],SZ); x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]; S=c.S; sl=(al>.035)&(x>S[0]+.015); arm=np.where(x>S[0]-.02,np.abs(al-.035),1); base,pale=np.array(BASE),np.array(PALE)
back=np.where((y>.02)&~sl,x,1); sid=np.where((x>.13)&~sl&(z<S[2]-.12),np.abs(y-.012),1); g=np.exp(-(arm/.0016)**2); 
if kind in('wool','rubber'): g=np.maximum(g,np.exp(-(back/.0014)**2))
g=np.maximum(g,np.exp(-(sid/.0014)**2)); ln=np.maximum.reduce([stitch(k,.040),stitch(k,.046),stitch(h,.030),stitch(arm,.006)]); yk=O.get('yoke'); yz=S[2]-.085*S_-.03*np.clip(x/.2,0,1)
if yk is not None: d_=np.where(sl,np.abs(al-.10),np.abs(z-yz)); g=np.maximum(g,np.exp(-(d_/.0014)**2)); ln=np.maximum(ln,stitch(d_,.006))
if O.get('waist'): d_=np.where(sl,1,np.abs(z-O['waist'])); ln=np.maximum.reduce([ln,stitch(d_,.006),stitch(d_,-.006)]); g=np.maximum(g,.7*np.exp(-(d_/.0015)**2))
if O.get('quilt'):          # padded: seams across, the cloth swells between them
    q_=O['quilt']; f=np.where(sl,al,z)/q_; e=np.abs(f-np.round(f))*q_; swell=np.sqrt(np.clip(e/(q_/2),0,1)); g=np.maximum(g,np.exp(-(e/.0015)**2)); wr=np.sin((np.where(sl,np.arctan2(y,z-S[2])*.06,x)*2*np.pi/.013)+3*noise(SZ,20,41))*np.exp(-e/.012); ln=np.where(e<.004,0,ln)
wv=noise(SZ,.7,1,(2.4,.6))+noise(SZ,.7,2,(.6,2.4)); nap=noise(SZ,1.1,1,(2.2,.8))+noise(SZ,1.1,2,(.8,2.2)); near=np.exp(-np.minimum(np.minimum(h,k),arm)/.022); pk_=noise(SZ,13,8)*near; cr=np.exp(-(np.abs(noise(SZ,11,3))/.10)**2); fad=np.clip(.45*np.clip(pk_,0,2)+.22*noise(SZ,60,5),0,1)
if kind=='wool': H=.00012*nap+.00015*noise(SZ,5,3)+.0004*noise(SZ,30,12); col_=base*(1+.07*nap+.06*noise(SZ,5,3)+.07*noise(SZ,70,5))[...,None]+(pale-base)*(.12*np.clip(nap,0,2)+.20*fad)[...,None]; ro=np.full_like(x,.92)
elif kind=='rubber': H=.0005*noise(SZ,34,12)+.0004*pk_-.00022*cr+.00001*wv; col_=base*(1+.05*noise(SZ,80,9))[...,None]+(pale-base)*(.35*fad+.10*cr)[...,None]; ro=.36+.10*np.clip(noise(SZ,30,6),0,2)+.20*fad
elif kind=='nylon': H=.0004*noise(SZ,34,12)+.0007*pk_+.00001*wv; col_=base*(1+.04*noise(SZ,80,9)+.01*wv)[...,None]+(pale-base)*(.25*fad)[...,None]; ro=.58+.05*wv*.3+.10*fad
else: H=.00006*wv+.0008*pk_+.0005*noise(SZ,38,12)-.0002*cr; col_=base*(1+.05*wv*.6+.06*noise(SZ,90,9))[...,None]+(pale-base)*(.4*fad)[...,None]; ro=np.full_like(x,.87)
if O.get('quilt'): H=H+.0042*swell+.0005*wr; col_=col_*(.86+.14*swell)[...,None]
if yk is not None: m=np.where(sl,al<.10,z>yz); col_=np.where(m[...,None],np.array(yk)*(1+.05*wv*.6+.06*noise(SZ,90,9))[...,None],col_)
for b0,b1,cc in O.get('bands',()):          # colour or reflecting tape round body and arms: from, to (metres above the hem), colour
    m=((z>hz+b0)&(z<hz+b1)&~sl); col_=np.where(m[...,None],np.array(cc)*(1+.03*wv)[...,None],col_); H=H+.0004*m
for b0,b1,cc in O.get('arm_bands',()): m=sl&(al>b0)&(al<b1); col_=np.where(m[...,None],np.array(cc)*(1+.03*wv)[...,None],col_); H=H+.0004*m
if O.get('cross'):          # the patrol's cross: large on the back, small on the chest
    X_=p[...,0]; cr_=lambda cx,cz,r:((np.abs(X_-cx)<r)&(np.abs(z-cz)<r*.33))|((np.abs(X_-cx)<r*.33)&(np.abs(z-cz)<r)); m=((cr_(0,S[2]-.185,.085)&(y>.02))|(cr_(.092*S_,zt-.150*S_,.026)&(y<-.02)))&~sl; col_=np.where(m[...,None],np.array(O['cross'])*(1+.03*wv)[...,None],col_); H=H+.0002*m
H=H-.0008*ln*(kind!='wool')-.0004*ln*(kind=='wool')-.0014*g; dirt=np.clip(np.exp(-k/.07)*.6+np.exp(-h/.12)*.7+.30*np.clip((.75*noise(SZ,50,7)+.35*noise(SZ,9,17)),0,2)*(z<hz+.3)+.12*cr,0,1); col_=col_+(np.array([.085,.058,.038])-col_)*(O.get('dirt',.40)*dirt)[...,None]; frost=np.clip(np.exp(-h/.05)*np.clip(.5+.45*noise(SZ,6,8)+.25*noise(SZ,1.5,9),0,1),0,1); col_=col_+(np.array([.55,.55,.56])-col_)*(.10*frost)[...,None]; col_*=(1-.5*g-.25*ln)[...,None]
save(N+'_Jacket',np.clip(col_,0,1),H,np.clip(ro,0,1),tx)
# --- paint of the small pieces
SZ=1024; yy,xx=np.mgrid[0:SZ,0:SZ]/SZ; yy=1-yy; wv=noise(SZ,.7,1,(2.4,.6))+noise(SZ,.7,2,(.6,2.4)); C_=np.array(TRIM)*(1+.04*wv+.07*noise(SZ,40,9))[...,None]; H=(.00001 if kind in('rubber','nylon') else .00006)*wv+(.00006 if kind=='rubber' else .0002)*noise(SZ,14,14)*(yy<.42); ro=np.full((SZ,SZ),{'rubber':.42,'nylon':.60}.get(kind,.88)); me=np.zeros((SZ,SZ))
for a0,b0,c0,d0 in((.60,.23,.99,.63),): m=(xx>a0)&(yy>b0)&(xx<c0)&(yy<d0); C_[m]=(np.array(O.get('pocket_col',BASE))*(1+.04*wv+.07*noise(SZ,40,9))[...,None])[m]
if kind=='wool': C_*= (1+.08*(noise(SZ,1.1,1,(2.2,.8))+noise(SZ,1.1,2,(.8,2.2))))[...,None]
R_=((*FLAP,abs(zt-hz),.060),(.62,.24,.17,.20,PW,ph),(.80,.24,.17,.20,PW,ph),(.62,.46,.17,.08,PW,.05),(.80,.46,.17,.08,PW,.05),(.62,.56,.17,.06,.14,.022),(.80,.56,.17,.06,.14,.022))+(((FLAP[0],FLAP[1]+.10,FLAP[2],FLAP[3],abs(zt-hz),.060),) if OPEN else ())
if cl!='zip' or OPEN: hems(C_,H,xx,yy,R_,(.005,.011))
else: m=(xx>.61)&(yy<.11); q=(yy-.02)/.08; te=np.abs(q-.5)<.13; th=np.sin(xx*abs(zt-hz)/.36/.0040*2*np.pi+np.pi*(q>.5))>0; C_[m]=np.where((te&th)[...,None],np.array([.16,.155,.15]),np.where(te[...,None],np.array([.03,.03,.03]),np.array(TRIM)*.7))[m]; me[m]=(te&th)[m]*.9; ro[m]=np.where(te&th,.4,.85)[m]; H[m]=(.0007*(te&th))[m]; hems(C_,H,xx,yy,R_[1:],(.005,.011))
for rx,ry,rw,rh,wm,hm in R_[:5]: e=np.minimum(np.minimum(xx-rx,rx+rw-xx)*wm/rw,np.minimum(yy-ry,ry+rh-yy)*hm/rh); k=np.where(e>-.003,np.exp(-np.clip(e,0,1)/.0035),0)*np.clip(.6+.5*noise(SZ,12,41),0,1); C_+=(np.array(PALE)-C_)*(.45*k)[...,None]
fl=noise(SZ,2.2,4)+.6*noise(SZ,1,5)
if col=='fleece': fs=O.get('soft_collar'); cu=(1.6*np.abs(noise(SZ,2.3,44))**.7+.5*noise(SZ,.9,45)-1.2) if fs else fl; m=(xx<.61)&(yy<.19); C_[m]=(np.array(LINE)*(1+(.10 if fs else .15)*cu)[...,None])[m]; H[m]=((.00045 if fs else .0007)*cu)[m]; ro[m]=.97; me[m]=0
elif col=='stand': m=(xx<.61)&(yy>.02+.16*1.7/11)&(yy<.02+.16*4.4/11); C_[m]=(np.array(LINE)*(1+.16*fl)[...,None])[m]; H[m]=(.0005*fl)[m]; ro[m]=.97
wa=np.sin(xx*2*np.pi*150)*(1 if O.get('under_ribs',1) else np.sin(yy*2*np.pi*150)); m=(yy>.65)&(yy<.85)&(xx<.44); C_[m]=(np.array(UNDER)*(1+.18*wa)[...,None])[m]; H[m]=(.0003*wa)[m]; ro[m]=.92
if O.get('neckline'): C_[m]=(np.array(UNDER)*(1+.05*wv)[...,None])[m]; H[m]=(.00005*wv)[m]; k_=(xx>.795)&(yy>.855)&(xx<.885)&(yy<.915); C_[k_]=(np.array(O.get('tie',UNDER))*(1+.06*np.sin((xx+yy)*2*np.pi*170))[...,None])[k_]; H[k_]=0; ro[k_]=.55
if O.get('plaid'): u_,v_=(xx-.02)/.40*.34,(yy-.66)/.18*.24; b1=(np.sin(u_*2*np.pi/.030)>.1)*1.; b2=(np.sin(v_*2*np.pi/.030)>.1)*1.; C_[m]=(np.array(UNDER)*(1-.42*(b1+b2))[...,None]*(1+.06*wv)[...,None])[m]
if O.get('scarf'):
    sc=O['scarf']; 
    for rx,ry,rw,rh,nu_,nv_,rib in((.02,.42,.58,.12,16,95,8),(.02,.54,.58,.10,15,52,7)):
        m=(xx<.61)&(yy>=ry-(.01 if ry<.5 else 0))&(yy<ry+rh); a_=(xx-rx)/rw; b_=(yy-ry)/rh; u=b_*nu_; v=a_*nv_; leg=np.abs(u%1-.5); q=(v+leg*1.1)%1; st=np.sin(np.pi*q)**.7*np.clip(np.sin(np.pi*np.clip((u%1*2)%1,0,1)),0,1)**.45; rb=.5+.5*np.sin(b_*2*np.pi*rib); hh=st*(.55+.45*rb); cc=np.where(((a_*sc.get('stripes',6.2))%1<.22)[...,None],np.array(sc.get('stripe',sc['col'])),np.array(sc['col'])); C_[m]=(cc*(.45+.62*hh)[...,None]*(1+.08*noise(SZ,1.0,31))[...,None])[m]; H[m]=(.0022*hh)[m]; ro[m]=.95; me[m]=0
if O.get('layer'): m=(xx>.61)&(yy>.63)&(xx<.80)&(yy<.85); C_[m]=(np.array(O['layer']['col'])*(1+.05*wv+.06*noise(SZ,40,19))[...,None])[m]; H[m]=(.00006*wv)[m]; ro[m]=.9; m&=np.abs(xx-0)>9; C_[(xx>.61)&(xx<.80)&(yy>.63)&(yy<.655)]*=.7
if O.get('bag'): m=(yy>.945)&(xx<.60); C_[m]=(np.array(O['bag']['col'])*(1+.08*wv+.12*noise(SZ,9,19))[...,None])[m]; H[m]=(.0001*wv)[m]; ro[m]=.8
if O.get('hood')=='fur': m=(yy>.92)&(xx<.62); fc=np.array(O.get('fur',(.30,.23,.16))); C_[m]=((fc*(.5+1.3*np.clip((yy-.93)/.06,0,1)[...,None]*(xx>.33)[...,None]+.0))*(1+.25*fl)[...,None])[m]; ro[m]=.95
if O.get('badge'): m=(xx>.795)&(yy>.855)&(xx<.885)&(yy<.915); u_,v_=(xx-.80)/.08,(yy-.86)/.05; C_[m]=np.array(O['badge'])[None]; ed=np.minimum(np.minimum(u_,1-u_),np.minimum(v_,1-v_)); C_[m&(ed<.10)]*=.35; H[m]=.0002
m=(xx>.89)&(yy>.85)&(xx<.94); C_[m]=O.get('cord',[.05,.055,.06]); bt=O.get('button',([.12,.12,.12],.85,.4)); m=(xx>.95)&(yy>.93); C_[m]=bt[0]; me[m]=bt[1]; ro[m]=bt[2]; m=(xx>.98)&(yy>.88)&(yy<.93); C_[m]=[.03,.03,.03]; ro[m]=.5
ribs(C_,H,xx,yy,(.02,.86,.6,.045),O.get('cuffs',tuple(q*.35+.01 for q in BASE))); 
for f in O.get('more_paint',()): f(C_,H,ro,me,xx,yy,noise)
save(N+'_JacketTrim',np.clip(C_,0,1),H,ro,.0007,1,me)
