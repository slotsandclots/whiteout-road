"""A stranger's head: mixed from the pack's heads (mix.py), aged and shaped a little, with brows, beard and hair. What is wanted stands in people.py. Saves work/face1.blend"""
from parts import *
from lib import ME,HEADS
from hair import grow,flow,rope
from face_sculpt import tools
from mix import mix,Frame,sm
FR=Frame(WEAR[4]); WOMAN=WEAR[4].startswith('f_'); G_=ME['face']; AGE=G_.get('age',0)
sx=lambda p:np.sign(p[0]) if abs(p[0])>.001 else 1
def shape(P):
    """years, weight and whatever else is asked for, on top of the mixed head"""
    Q=FR.to(P); D,X,push,scale,groove=tools(Q); a,f=AGE,G_.get('fat',0)
    if a:
        groove((.019,-.117,1.650),(.039,-.101,1.608),.0020*a,.0026,.0016*a); groove((.004,-.122,1.712),(.0055,-.122,1.698),.0012*a,.0013); push((.050,-.076,1.598),(.017,.022,.013),(.0040*a,-.002*a,-.0050*a)); push((.032,-.103,1.6815),(.013,.012,.0045),(0,-.0020*a,-.0006*a)); groove((.020,-.106,1.6785),(.045,-.091,1.6755),.0014*a,.0022)
        for u,v in(((.055,-.082,1.698),(.068,-.066,1.704)),((.055,-.082,1.693),(.069,-.065,1.690))): groove(u,v,.0010*a,.0012)
        push((.045,-.108,1.7110),(.016,.014,.006),(0,-.0010*a,-.0018*a)); zf=Q[:,2]; D[:,1]+=.0007*a*np.cos(zf*2*np.pi/.0098)*np.exp(-(X/.045)**4)*(Q[:,1]<-.08)*np.clip((zf-1.722)/.006,0,1)*np.clip((1.755-zf)/.006,0,1)
    if f: push((.052,-.082,1.640),(.020,.024,.020),(.0060*f,-.0026*f,0)); push((.054,-.070,1.602),(.020,.026,.018),(.0080*f,-.0025*f,-.0035*f)); push((0,-.074,1.566),(.034,.030,.014),(0,-.0075*f,-.0060*f)); push((.052,-.020,1.555),(.024,.045,.026),(.0075*f,0,0))
    if a>1: k=a-1; push((.034,-.108,1.6790),(.012,.012,.0050),(0,-.0052*k,-.0014*k)); push((.034,-.104,1.6700),(.016,.012,.0040),(0,.0036*k,0)); groove((.018,-.119,1.651),(.041,-.100,1.603),.0045*k,.0028,.0036*k); push((.044,-.088,1.590),(.013,.018,.010),(.0060*k,-.0045*k,-.0090*k)); push((.030,-.104,1.592),(.007,.014,.010),(0,.0040*k,0)); push((.046,-.098,1.648),(.016,.018,.012),(-.0030*k,.0040*k,0)); [groove((x_,-.075,1.575),(x_*1.35,-.060,1.520),.0040*k,.0030,.0040*k) for x_ in(.012,.026)]          # past sixty: bags, folds, jowls beside the chin, cords in the neck
    for k,*r in G_.get('shape',()): dict(push=push,scale=scale,groove=groove)[k](*r)
    e=np.exp(-((np.abs(X-.035)/.019)**4+(np.abs(Q[:,2]-1.6965)/.0085)**4))*(Q[:,1]<-.07); return FR.back(Q+D*(1-e)[:,None])
def men_line(Q,back=0):          # where a man's hair begins, by how far back on the head
    return np.interp(Q[:,1],[-.115,-.095,-.070,-.045,-.022,.000,.020,.040,.075],[1.762+back,1.764+back,1.756+back,1.724+back*.5,1.672,1.690,1.690,1.645,1.612])
BALD=G_.get('hair',{}).get('bald',0)          # a bare crown: how far down it reaches, in metres below the top
def bald_line(Q): return np.interp(Q[:,1],[-.09,-.045,.0,.05,.10],[1.700,1.728,1.752,1.758,1.750])+.050-BALD
ears_m=lambda Q:(np.abs(Q[:,0])>.079)&(Q[:,1]>-.026)&(Q[:,1]<.032)&(Q[:,2]<1.713)
ears_round=lambda Q:(np.abs(Q[:,0])>.074)&(((Q[:,1]-.006)/.029)**2+((Q[:,2]-1.682)/.034)**2<1)
def scalp(P):
    if WOMAN: import women; return women.scalp(P),women.depth(P)
    Q=FR.to(P); l=men_line(Q,G_.get('receding',0)); s,d=(Q[:,2]>l)&~(ears_round(Q) if BALD else ears_m(Q)),np.clip((Q[:,2]-l)/.045,0,1)
    if BALD: t=bald_line(Q); s&=(Q[:,2]<t)&(np.random.default_rng(3).random(len(Q))<np.clip((t-Q[:,2])/.018+.06,0,1)**.8)&(Q[:,2]>1.620); d=np.minimum(d,np.clip((t-Q[:,2])/.030,0,1))
    return s,d
def fall(P,N,mask,n,goal,length,steps,width,seed,off,free,curl=0.,end=.25):
    """long locks: they follow the head down to where it turns inwards, then hang by their own weight; off: how far they stay off the skin; free: height below which they hang"""
    r=np.random.default_rng(seed); t=cKDTree(P); ids=np.nonzero(mask)[0]; ar=t.query(P[ids],6)[0][:,1:].mean(1)**2; i=r.choice(ids,n,p=ar/ar.sum()); p=P[i]+r.normal(0,.002,(n,3)); L=length*r.uniform(.78,1.08,n); up=r.uniform(*off,n); wd=width*r.uniform(.6,1.3,n); tw=r.normal(0,.10,(n,3)); ph=r.uniform(0,6.3,n); out=[]; v=None
    for k in range(steps+1):
        d,j=t.query(p,6); w=1/(d+.002); w/=w.sum(1,keepdims=True); nn=(N[j]*w[...,None]).sum(1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; c=(P[j]*w[...,None]).sum(1); h=((p-c)*nn).sum(1); f=k/steps
        lo=np.clip((free-p[:,2])/.05,0,1)[:,None]; need=up*(.3+.7*min(1,k/3))+.006*lo[:,0]; p=p+nn*np.maximum(0,need-h)[:,None]-nn*(np.maximum(0,h-need)*(1-lo[:,0]))[:,None]
        g=goal(p,nn)+tw; g-=nn*(g*nn).sum(1)[:,None]*(1-lo); g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9; g=g*(1-lo)+np.array([0,.02,-1.])*lo+tw*.25*lo; g[:,0]+=curl*np.sin(k*.9+ph)*lo[:,0]; g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9; v=g if v is None else v*.45+g*.55; v=v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-9)
        ra=np.c_[p[:,0],p[:,1]+.005,np.zeros(n)]; ra/=np.linalg.norm(ra,axis=1,keepdims=True)+1e-9; b=np.cross(v,nn*(1-lo)+(ra+tw)*lo); b/=np.linalg.norm(b,axis=1,keepdims=True)+1e-9; ww=wd*(1-(1-end)*f**3); out.append(np.stack([p-b*ww[:,None]/2,p+b*ww[:,None]/2],1)); p=p+v*(L/steps)[:,None]
    A=np.stack(out,1).reshape(-1,3); m=steps+1; F=[(a*m*2+k*2,a*m*2+k*2+1,a*m*2+k*2+3,a*m*2+k*2+2) for a in range(n) for k in range(steps)]
    u0=r.uniform(.02,.86,n); U=np.stack([np.repeat((u0[:,None]+np.array([0,.06])[None])[:,None],m,1),np.repeat(np.linspace(.06,.94,m)[None,:,None],n,0).repeat(2,2)],-1).reshape(-1,2); return A,F,U,np.repeat(i,m*2)
def sets(P,N,used):
    Q=FR.to(P); X,y,z=np.abs(Q[:,0]),Q[:,1],Q[:,2]; out=[]; bl=G_.get('beard'); bl=None if bl and bl.get('only')=='shade' else bl; rise,thin=G_.get('brow',(1.7145,.0040) if not WOMAN else (1.7165,.0030)); k=1/FR.s
    brow=used&(y<-.085)&(X>.013)&(X<.056)&(np.abs(z-(rise+.10*(X-.013)-12*np.clip(X-.036,0,1)**2))<thin); out.append((brow,G_.get('brows',800),lambda p:.0078*k,lambda p,n:(sx(p),0,.22-13*max(0,abs(p[0])-.034)),32,.00036,.08,.15,0,0))
    if bl:
        ln=bl.get('long',1.); lip=(X<.0300)&(z>1.6030)&(z<1.6235)&(y<-.09); top=np.interp(X,[0,.02,.034,.050,.066,.080],[1.6060,1.6060,1.622,1.640,1.668,1.690]); must=used&(y<-.085)&(X<.034)&(z<1.6400-.10*X)&(z>1.6235); beard=used&(y<-.010)&~lip&(z>1.545)&(z<top)&~((X>.074)&(y>-.024))&(z>1.560-.25*np.clip(-y-.05,0,1)); soft=np.random.default_rng(9).random(len(P))<np.clip((top+.002-z)/.014,.10,1)
        if bl.get('only')!='lip': out+=[(beard&soft,int(12500*bl.get('thick',1)),lambda p:ln*(.010+.014*np.clip((1.612-p[2])/.03,0,1)),lambda p,n:(sx(p)*.15,-.25,-1),31,.00055,.45,1.2,.0018,.35),(beard&(X>.036)&(z>1.585)&soft,int(9500*bl.get('thick',1)),lambda p:.0085*min(ln,1.2),lambda p,n:(sx(p)*.10,.10,-1),35,.00055,.35,.8,.0012,.2)]
        if bl.get('only')=='lip':          # over the lip and down past its corners, thin at the ends, parted under the nose
            fade=np.random.default_rng(7).random(len(P)); zt_=1.6405-.13*X; zb=np.interp(X,[0,.018,.026,.034,.040],[1.6245,1.6235,1.6180,1.6105,1.6060]); wing=used&(y<-.080)&(X<.040)&(z<zt_)&(z>zb)&(fade<np.interp(X,[0,.0025,.006,.028,.040],[.25,.45,1,1,.30])*np.clip((zt_-z)/.009+.10,0,1)); lg=lambda p:min(ln,1.4)*float(np.interp(abs(p[0]),[0,.012,.028,.036,.042],[.0085,.0105,.0125,.0105,.0060])); vary=lambda p:lg(p)*(.80+.40*abs(math.sin(p[0]*2100+p[2]*900)))
            out+=[(wing,int(5000*bl.get('thick',1)),vary,lambda p,n:(sx(p)*(.18+17*abs(p[0])),-.12,-1),34,.00036,.24,1.8,.0014,.42),(wing&(z>1.622),int(1300*bl.get('thick',1)),lambda p:vary(p)*.75,lambda p,n:(sx(p)*(.35+20*abs(p[0])),-.35,-1),37,.00030,.50,1.4,.0016,.25)]
        else:out.append((must,int(4200*bl.get('thick',1)),lambda p:.0120*min(ln,1.25),lambda p,n:(sx(p)*(.25+26*abs(p[0])),-.2,-1),34,.00050,.40,2.0,.0012,.3))
    return out
def under(P):
    Q=FR.to(P); X,y,z=np.abs(Q[:,0]),Q[:,1],Q[:,2]; m=np.zeros(len(P),bool); s,d=scalp(P)
    if G_.get('hair'): m|=s&(d>.24)
    if G_.get('beard',{}).get('under',G_.get('beard') is not None and G_['beard'].get('only') not in('lip','shade')): mouth=(X<.032)&(z>1.600)&(y<-.08); m|=(y<-.018)&(z>1.556)&(z<np.interp(X,[0,.034,.050,.066,.080],[1.594,1.604,1.620,1.647,1.670]))&~mouth&~((X>.072)&(y>-.028))
    return m
H_=G_.get('hair',{}); HIGH=H_.get('high',.006); HAT=H_.get('under_hat')          # under_hat: height (in men's measures) from which a hat presses the hair flat
def th(P):
    s,d=scalp(P); h=.0006+HIGH*d**.8
    if HAT: h=np.where(FR.to(P)[:,2]>HAT,np.minimum(h,.0016),h)
    return np.where(s,h,.0005)
def extra(P,N):
    if not H_: return []
    if 'comb' in H_:          # the head is torn along the middle, so the directions there are wrong; short combed hair would stand up in a ridge
        q_=FR.to(P); a_=(np.abs(q_[:,0])<.016)&(q_[:,2]>1.70); b_=np.nonzero((np.abs(q_[:,0])>.018)&(np.abs(q_[:,0])<.05)&(q_[:,2]>1.68)&(np.linalg.norm(np.nan_to_num(N),axis=1)>.5))[0]; j_=cKDTree(P[b_]*[.15,1,1]).query(P[a_]*[.15,1,1],24)[1]; N=np.nan_to_num(N).copy(); n_=N[b_][j_].mean(1); N[a_]=n_/np.linalg.norm(n_,axis=1,keepdims=True)
    s,d=scalp(P); kind=H_['kind']; T_=N*np.where(s,th(P),0)[:,None]; H=P+T_; out=[]; Q=FR.to(P); r=np.random.default_rng(4); k=1/FR.s
    if kind in('short','crop'):          # combed forward and sideways, uneven at the front
        K=np.array([.012,.046,1.800]); L=(.45 if kind=='crop' else 1.)
        def goal(p,n):
            q=FR.to(p); e=q-K; e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-6; fr=np.clip((-q[:,1]-.01)/.07,0,1); e=e*[1,1,.8]; e[:,1]-=.55*fr*(1-H_.get('swept',0)*2); e[:,0]+=.75*fr*H_.get('side',1); e[:,2]-=.5*np.clip((1.735-q[:,2])/.03,0,1); return e
        if 'comb' in H_:          # a parting: away from it and backwards, down behind the crown and over the ears
            PX=H_['comb']
            def goal(p,n):
                q=FR.to(p); top=np.clip((q[:,2]-1.725)/.03,0,1); bk=np.clip((q[:,1]-.02)/.06,0,1); sd=np.clip((q[:,0]-PX)/.012,-1,1); return np.c_[sd*(.85*top+.05)*(1-.6*bk),.62-.35*bk+.25*(1-top),-.15-.55*(1-top)-.9*bk]
        stop=lambda p:(lambda q:ears_m(q)|((q[:,2]<men_line(q,G_.get('receding',0))-.004+np.random.default_rng(len(q)).normal(0,.004,len(q)))&(q[:,1]<-.03 if kind=='crop' else q[:,1]<9)))(FR.to(p))
        hi=s&(Q[:,2]>1.735); lo=s&~(Q[:,2]>1.735); fine=H_.get('fine',1.); sp=H_.get('spread',1.); many=int(7000/fine**1.5*H_.get('count',1))
        if BALD:          # what is left lies backwards round the sides, longest over the ears
            def back(p,n): q=FR.to(p); return np.c_[0*q[:,0],np.full(len(q),.9),-.30-.5*np.clip(q[:,1]/.08,0,1)]
            H=P+T_*.8; return [(a,b,np.c_[u[:,0]*.23+.01,u[:,1]],q_) for a,b,u,q_ in (flow(H,N,s,int(many*.85),back,4,.0078,.0013*fine,21,(.0004,.0040),lambda p:(lambda q:ears_round(q)|(q[:,2]<np.maximum(men_line(q)-.006,1.618+.004*np.sin(q[:,0]*700))))(FR.to(p)),.13*sp,True,(.4,1.2)),flow(H,N,s&(d<.5),int(many*.45),back,3,.0066,.0011*fine,22,(.0002,.0022),lambda p:ears_round(FR.to(p)),.18*sp,True,(.4,1.2)))]
        out+=[flow(H,N,hi,many,goal,5,.0115*L,.0017*fine,21,(.0006,.0045*L),stop,.24*sp,True,(.55,1.2)),flow(H,N,lo,many,goal,3,.0052*L,.0012*fine,22,(.0003,.0018),stop,.22*sp,True,(.5,1.2)),flow(H,N,hi&(Q[:,1]<.02),int(many*.31),goal,5,.0125*L,.0014*fine,25,(.0015,.0065*L) if 'comb' not in H_ else (.0008,.0036),stop,.36*sp,True,(.5,1.3))]
    else:
        import women; part=H_.get('part',.012); tie=np.array(H_.get('tie',(0,.070,1.600)))
        if kind in('long','bob'):
            def goal(p,n): x=p[:,0]-part; e=np.c_[np.where(x>=0,1.,-1.)*np.clip(1.1-np.abs(x)*9,.05,1),np.full(len(p),.28),-.35-np.clip((1.64-p[:,2])/.05,0,1)]; return e/np.linalg.norm(e,axis=1,keepdims=True)
            cn=lambda k:int(k*H_.get('count',1)); ln=H_.get('length',.30); cu=H_.get('curl',0); lo=1.655 if HAT else 9; ho=H+0
            if not HAT: out+=[flow(H,N,s,cn(5200),goal,5,.0150,.0024,5,(.0003,.0020),lambda p:p[:,2]<1.60,.12,True,(.6,1.2)),women.baby(P,N,goal,cn(1500))]
            out+=[fall(ho,N,s,cn(3400),goal,ln,11,.0052,5,(.0006,.0034),1.605,cu),fall(ho,N,s&(d<.45)&(P[:,1]>-.055),cn(2400),goal,ln*.96,10,.0040,8,(.0004,.0050),1.60,cu*1.3),fall(ho,N,s&(P[:,1]>-.03),cn(1200),goal,ln*.9,10,.0046,9,(.0012,.0060),1.60,cu)]
        else:          # tied back: a tail, a bun or a braid
            goal=women.smooth_goal(tie,part,H_.get('strong',.6)); fine=H_.get('fine',1.); sp=H_.get('spread',1.); out+=[flow(H,N,s,int(7000/fine),goal,7,.016,.0020*fine,5,(.0003,.0022),lambda p:np.linalg.norm(p-tie,axis=1)<.016,.10*sp,True,(.6,1.2)),flow(H,N,s&(d<.3),2400,goal,4,.018*(.6 if sp<1 else 1),.0012*fine,6,(.0001,.0014),None,.22*sp,True,(.5,1.2)),flow(H,N,s&(d>.35),500,goal,5,.0144,.0008,11,(.0020,.0050) if sp==1 else (.0010,.0026),None,.22*sp,True)]
            root=int(cKDTree(P).query(tie)[1])
            if kind=='braid':
                pa=np.array(H_['path']); q=np.linspace(0,1,120); path=np.stack([np.interp(q,np.linspace(0,1,len(pa)),pa[:,j]) for j in range(3)],1); path=np.stack([gf(path[:,j],7,mode='nearest') for j in range(3)],1)
                for v,f,u in rope(path,.0085,.0050,.0088,H_.get('turns',7),lambda c:np.array([c[0]*3,.9 if c[1]>-.02 else -.9,.2]),.75,9,200): out.append((v,f,u,np.full(len(v),root)))
            else:
                t=np.linspace(0,1,H_.get('n',420)); rr=r.normal(0,1,(len(t),2)); ph=r.uniform(0,6.3,len(t)); n=len(t); L=H_.get('length',.20); m=13; q=np.linspace(0,1,m); G=np.zeros((n,m,2,3))
                for a in range(n):
                    spread=.010+.020*np.sin(q*np.pi*.8); c=tie+np.c_[rr[a,0]*spread*.55+.004*np.sin(q*9+ph[a]),.012+.035*np.sin(np.minimum(q*2.4,1)*np.pi/2)+rr[a,1]*spread*.42,.012*np.sin(q*np.pi*1.2)-L*q**1.25*(1+.12*rr[a,0])]; w=.0036*(1-.7*q**3); b=np.array([math.cos(ph[a]),.6*math.sin(ph[a]),0]); G[a,:,0]=c-b*w[:,None]; G[a,:,1]=c+b*w[:,None]
                F=[(a*m*2+j*2,a*m*2+j*2+1,a*m*2+j*2+3,a*m*2+j*2+2) for a in range(n) for j in range(m-1)]; u0=r.uniform(.02,.9,n); out.append((G.reshape(-1,3),F,np.stack([np.repeat((u0[:,None]+np.array([0,.06]))[:,None],m,1),np.repeat(np.linspace(.06,.94,m)[None,:,None],n,0).repeat(2,2)],-1).reshape(-1,2),np.full(n*m*2,root)))
            out.append(women.baby(P,N,goal))
    return [(a,b,np.c_[u[:,0]*.23+.01,u[:,1]],q) for a,b,u,q in out]
def cut(P): Q=P; return (Q[:,2]<1.350)|((Q[:,2]<1.385)&(np.abs(Q[:,0])>.075)) if WOMAN else (Q[:,2]<1.452)|((Q[:,2]<1.49)&(np.abs(Q[:,0])>.085))
TN=G_['tones']
if G_.get('beard',{}).get('ice'): TN=(TN[0],((.05,.045,.04),(.78,.82,.86)),((.05,.045,.04),(.55,.58,.62)),((.08,.075,.07),(.88,.91,.95)))          # frozen towards the tips
if __name__=='__main__': grow(shape,lambda P:mix(P,WEAR[4],G_.get('mix',{})),sets,cut=cut,tones=TN,cap=under if (H_ or G_.get('beard')) else None,extra=extra,thick_=th,grey=G_.get('grey',0))
