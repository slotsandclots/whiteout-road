from parts import *
# every person has their own footwear: upper, laces (None: none), sole, welt, rubber up to a height, how thick the upper and the sole stand off the foot
STYLE={'player':((.105,.078,.052),(.16,.14,.105),(.030,.029,.027),(.045,.042,.038),.058,.0085,.0085),'walt':((.085,.042,.018),(.16,.10,.04),(.030,.026,.022),(.30,.21,.10),0,.006,.0065),
 'toby':((.050,.055,.066),(.55,.53,.48),(.50,.47,.41),(.16,.02,.018),0,.006,.0055),
 'dale':((.20,.115,.050),(.045,.040,.030),(.022,.022,.020),(.022,.022,.020),.070,.0085,.0085),
 'mara':((.42,.42,.41),(.60,.60,.58),(.58,.56,.52),(.03,.16,.16),0,.0045,.0050),
 'irene':((.19,.16,.135),None,(.050,.040,.034),(.050,.040,.034),.040,.0095,.0070),
 'vivian':((.012,.011,.012),None,(.012,.011,.011),(.012,.011,.011),0,.0062,.0045)}
tone,laces,solec,weltc,rubber,offu,offs=STYLE[WHO]
reset(); o,_=load(WEAR[3]); L=np.array([o.matrix_world@v.co for v in o.data.vertices]); o.data.calc_loop_triangles(); t=np.array([x.vertices for x in o.data.loop_triangles])
s=L[:,0]>0; tt=t[s[t].all(1)]; S=sample(L,tt,.004); S=S[S[:,2]>-.012]
h=.0045; lo,hi=np.array((.03,-.30,-.05)),np.array((.27,.13,.27)); ax=[np.arange(lo[i],hi[i],h) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); sh=G.shape[:3]
d=cKDTree(S).query(G.reshape(-1,3),workers=-1)[0].reshape(sh)-offu
# fill inside of the shoe
f=gf(d,.6); lab=label(f>0,connectivity=1); f=np.where(lab==lab[0,0,-1],f,np.minimum(f,-.004))
an=B[bi('foot_l')][:3,3]; ca=B[bi('calf_l')][:3,3]; 
zz=G[...,2]; k=np.clip((zz-an[2])/(ca[2]-an[2]),-.2,1); cx=an[0]+(ca[0]-an[0])*k; cy=an[1]+(ca[1]-an[1])*k+.012
rr=np.sqrt(((G[...,0]-cx)/.92)**2+((G[...,1]-cy)/1.12)**2); r0=np.interp(zz,[0,.07,.11,.16,.23],[.040,.047,.050,.056,.062]); shaft=np.maximum(rr-r0,np.maximum(zz-.215,.02-zz))
# instep bridge from shaft to toes
ty=np.clip((an[1]-.02-G[...,1])/.10,0,1); br=np.sqrt(((G[...,0]-(an[0]+.008*ty))/1.0)**2+(zz-(.115-(.055 if laces else .062)*ty))**2)-(.043-.004*ty if laces else .037-.017*ty); br=np.where((G[...,1]>an[1])|(G[...,1]<an[1]-(.13 if laces else .16)),.05,br)
if not laces:       # a plain closed boot: one even slope from the ankle down to the toes, no tongue
    t_=np.clip((an[1]+.015-G[...,1])/.150,0,1); top=.132-.090*t_**.8; hw=.0385-.004*t_; br=(np.sqrt(((G[...,0]-(an[0]+.008*t_))/hw)**2+((zz-.018)/(top-.018))**2)-1)*.032; br=np.where((G[...,1]>an[1]+.015)|(G[...,1]<an[1]-.135)|(zz<.0),.05,br)
smin=lambda a,b,k:-k*np.log(np.exp(-a/k)+np.exp(-b/k))
up=gf(smin(smin(f,shaft,.007),br,.008),.8)
fp=np.minimum(gf(np.where(zz>0,0,0)+f,.1).min(2),9); foot2=f[:,:,(ax[2]>-.02)&(ax[2]<.03)].min(2)[...,None]*np.ones(sh); heel=G[...,1]>-.005
sole=np.maximum(foot2-offs,np.maximum(zz-.010,-(zz+.024))); sole=np.maximum(sole,np.where((G[...,1]>-.045)&(G[...,1]<-.005),-(zz+.012),-1)); sole=gf(sole,.5)
Pcs=[]
for q,mt in((up,0),(sole,1)):
    P,F,_,_=marching_cubes(q,0,spacing=(h,)*3); P=P+lo; vol=np.einsum('ij,ij->i',P[F[:,0]],np.cross(P[F[:,1]],P[F[:,2]])).sum(); F=F if vol>0 else F[:,::-1]
    a=obj('b',P,F); active(a); m=a.modifiers.new('d','DECIMATE'); m.ratio=.30 if mt==0 else .22; bpy.ops.object.modifier_apply(modifier='d'); P=coords(a); F=[tuple(p.vertices) for p in a.data.polygons]
    if mt==0: F=[x for x in F if P[list(x),2].max()>-.004]
    Pcs.append((P,F))
# opening at the top: drop the lid
P,F=Pcs[0]; F=[x for x in F if P[list(x),2].mean()<(.2125 if WHO in('walt','player') else .150)]; u=np.unique(np.concatenate([list(x) for x in F])); mp=-np.ones(len(P),int); mp[u]=np.arange(len(u)); Pcs[0]=(P[u],[tuple(mp[list(x)]) for x in F])
# laces: short bars across the instep and a bow is left out under the trousers
bars=[]
for k in range((7 if WHO in('walt','player') else 5) if laces else 0):
    yy=an[1]-.128+.017*k if k<5 else None
    c0=np.array([an[0],an[1]-.118+.0155*k,.0]) if k<5 else np.array([an[0],0,.135+.025*(k-5)])
    pts=[]
    tr=cKDTree(Pcs[0][0]); N=normals(*Pcs[0])
    for a in np.linspace(-1,1,9):
        if k<5: cand=Pcs[0][0][(np.abs(Pcs[0][0][:,1]-c0[1])<.008)&(np.abs(Pcs[0][0][:,0]-(an[0]+.006+a*.017))<.006)]; p=cand[cand[:,2].argmax()] if len(cand) else None
        else: cand=Pcs[0][0][(np.abs(Pcs[0][0][:,2]-c0[2])<.008)&(np.abs(Pcs[0][0][:,0]-(an[0]+a*.017))<.006)]; p=cand[cand[:,1].argmin()] if len(cand) else None
        if p is not None: pts.append([an[0]+(.006 if k<5 else 0)+a*.017,c0[1] if k<5 else p[1],p[2] if k<5 else c0[2]])
    if len(pts)<4 or (WHO in('mara','irene','vivian') and c0[2]>.105): continue
    p=np.array(pts); p=np.stack([gf(p[:,i],1,mode='nearest') for i in range(3)],1); nn=N[tr.query(p)[1]]; p=p+nn*.0015; ring=[]
    for i,(q,n_) in enumerate(zip(p,nn)):
        b_=np.cross([1,0,0],n_); b_/=np.linalg.norm(b_)
        for j in range(6): ring.append(q+.0024*(n_*math.cos(j*math.pi/3)+b_*math.sin(j*math.pi/3)))
    m=len(p); Fb=[(i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j) for i in range(m-1) for j in range(6)]
    ring=np.array(ring); 
    if (normals(ring,Fb)*(ring-p.repeat(6,0))).sum()<0: Fb=[x[::-1] for x in Fb]
    bars.append((ring,Fb))
# UV: side projection for the upper, planar for the sole, a spot for laces
out=[]; keepb=np.isin(np.arange(len(V)),np.nonzero(V[:,2]<.35)[0])&(V[:,0]>0); ww=lambda P:smooth_weights(P,16,.02,cKDTree(V[keepb]),W[keepb])
P,F=Pcs[0]; reg=np.array([P[list(x),0].mean()>an[0]+.004 for x in F]).astype(int); uv=unwrap(P,F,reg,.01)*.74+[.01,.25]; ups=(P,F,uv); out.append((P,F,uv,ww(P)))
P,F=Pcs[1]; uv=np.array([((P[i,1]+.30)/.45*.95+.02,.02+.19*(P[i,2]+.026)/.04) for x in F for i in x]); out.append((P,F,uv,ww(P)))
for P,F in bars: out.append((P,F,np.tile([.9,.9],(4*len(F),1)),ww(P)))
one=concat(out); fl=[i for i,b in enumerate(BN)]; sw=[bi(b[:-2]+('_r' if b.endswith('_l') else '_l')) if b.endswith(('_l','_r')) else bi(b) for b in BN]
Fm=[tuple(x) for x in one[1]]; uvm=[];k=0
for f in Fm: uvm.append(one[2][k:k+len(f)][::-1]);k+=len(f)
mir=(one[0]*[-1,1,1],[f[::-1] for f in Fm],np.vstack(uvm),one[3][:,sw])
X=concat([one,mir]); store('boots',X[0],X[1],X[2],X[3],'M_%s_Boots'%WHO.title()); print('boots',len(X[0]),sum(len(f)-2 for f in X[1]),X[0].min(0),X[0].max(0),'bars',len(bars))
SZ=1024; (p,),mask,tx=raster(ups[2],ups[1],[ups[0]],SZ); 
z=p[...,2]; y=p[...,1]; toe=np.abs(y+.165-.10*np.clip((z-.02),0,1)*3); heelc=np.abs(y-.040+.0*z); coll=np.abs(z-.198); mid=np.where(np.abs(p[...,0]-an[0]-.004)<.030,1,0)
ln=np.maximum.reduce([np.exp(-((q-o_)/.0011)**2) for q in(toe,heelc,coll) for o_ in(.0018,.006)]); g=np.maximum.reduce([np.exp(-(q/.0012)**2) for q in(toe,heelc)])
cr=np.exp(-(np.abs(noise(SZ,5,3,(2,1)))/.12)**2)*np.exp(-((y+.115)/.035)**2); gr=noise(SZ,1.6,1)
col=np.array(tone)*(1+.12*noise(SZ,40,2)+.06*gr)[...,None]; sc=np.clip(np.exp(-(y+.215)/.03)*.6+.35*np.clip(noise(SZ,16,5),0,1)*(z<.07),0,1); col=col+(np.array([.21,.135,.08])-col)*((.10 if WHO=='vivian' else .6)*sc)[...,None]
salt=np.clip(1-np.abs(z-.022-.006*noise(SZ,30,9))/.012,0,1); col=col+(np.array([.33,.31,.28])-col)*((.12 if WHO=='vivian' else .38)*salt)[...,None]
snow=np.clip((.016+.007*noise(SZ,9,31)-z)/.006,0,1)*(WHO=='player'); col*=(1-.6*g-.3*ln-.10*cr)[...,None]; col[coll*0+z>.200]=[.03,.018,.01]
rb=np.clip((rubber+.012*np.clip((-.10-y)/.06,0,1)-z)/.0015,0,1) if rubber else np.zeros_like(z); col=col*(1-rb)[...,None]+(np.array(solec)*1.25*(1+.10*noise(SZ,20,8)[...,None]))*rb[...,None]; col=col+(np.array([.62,.64,.66])-col)*(.5*gf(snow,2))[...,None]; hgt=-.0007*ln-.0010*g-.0003*cr+.00009*gr; ro=np.clip((.46 if WHO=='vivian' else .55)+.2*salt+.12*sc+.04*gr,0,1)
yy,xx=np.mgrid[0:SZ,0:SZ]/SZ; yy=1-yy; m=yy<.235; col[m]=(np.array(solec)*(1+.2*noise(SZ,8,11))[...,None])[m]; hgt[m]=0; ro[m]=.85; w=m&(np.abs(yy-.185)<.006); col[w]=weltc
m=(xx>.8)&(yy>.8); col[m]=laces or tone; hgt[m]=0; ro[m]=.9
save(WHO.title()+'_Boots',col,hgt,ro,tx)
