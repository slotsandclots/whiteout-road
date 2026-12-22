from parts import *
reset(); J=np.load(WORK+'jacket_sim.npz'); A,R,wj,arms=J['A'],J['R'],J['wj'],J['arms']; F=[tuple(dict.fromkeys(f)) for f in J['F'].tolist()]

def jacket_weights(P,A0_):
    """Which part a point belongs to is read off the flat start shape A0_ (sleeve or body); how far down the arm it sits, off the drape P."""
    aw=W[:,[i for i,b in enumerate(BN) if b.startswith(('upperarm','lowerarm','hand'))]].sum(1); sh_=np.arange(len(V))<9181; VV=J['Q']; a_,b_=sh_&(aw>.75),sh_&(aw<.25)
    wa=smooth_weights(P,24,.03,cKDTree(VV[a_]),W[a_]); wb=smooth_weights(P,24,.03,cKDTree(VV[b_]),W[b_])
    S_,E1,H_=[B[bi(b)][:3,3] for b in('upperarm_l','lowerarm_l','hand_l')]; q=np.c_[np.abs(A0_[:,0]),A0_[:,1:]]; dr=(E1-S_)/np.linalg.norm(E1-S_); al=(q-S_)@dr
    def seg(a,b): t=np.clip((q-a)@(b-a)/((b-a)@(b-a)),0,1); return np.linalg.norm(q-a-t[:,None]*(b-a),axis=1)
    dist=np.minimum(seg(S_,E1),seg(E1,H_+(H_-E1)*.2)); dt=cKDTree(V[b_&(V[:,2]<1.42)]).query(A0_)[0]
    m=np.clip((al+.005)/.07,0,1)*np.clip((dt-dist+.075)/.05,0,1); m=np.where(q[:,0]>.32,1,m); m=m*m*(3-2*m); w=wa*m[:,None]+wb*(1-m[:,None])
    from scipy.sparse import coo_matrix
    e=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); one=np.ones(len(e)); G_=((coo_matrix((one,(e[:,0],e[:,1])),(len(P),)*2)+coo_matrix((one,(e[:,1],e[:,0])),(len(P),)*2)).tocsr()>0).astype(float); dg=np.asarray(G_.sum(1)).clip(1)
    for _ in range(7): w=.5*w+.5*(G_@w)/dg
    return w/w.sum(1,keepdims=True)
wj=jacket_weights(R,A)     # measured on the draped jacket against the body in the same pose
R,bd,be=lap(R,F,3,.4); A0,_,_=lap(A,F,12,.5); R=np.where(bd[:,None],lap(R,F,10,.5)[0],R)
# --- edges: each boundary loop as an ordered list
nb={}
for a,b in be: nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
loops=[];seen=set()
for s in nb:
    if s in seen: continue
    L=[s];seen.add(s)
    while True:
        n=[x for x in nb[L[-1]] if x not in seen]
        if not n: break
        L.append(n[0]);seen.add(n[0])
    loops.append(L)
loops.sort(key=len,reverse=True); print('loops',[len(l) for l in loops])
main=np.array(loops[0]); cuffs=loops[1:3]
# corners of the open front: walk along main; neck part is the high one
zA=A0[main]; neck=(A[main,2]>1.44); front=(np.abs(A[main,0])<.09)&(A[main,1]<-.02)&~neck; hem=~neck&~front&(A[main,2]<.93)
# order the neck loop from his right front over the back to his left front
k=np.nonzero(~neck)[0][0]; mr=np.roll(main,-k); nr=neck[np.roll(np.arange(len(main)),-k)]; idx=np.nonzero(nr)[0]; NL=mr[idx[0]:idx[-1]+1]
if A[NL[0],0]>0: NL=NL[::-1]
print('neck',len(NL),A[NL[0]],A[NL[-1]])
surf=cKDTree(R); nR=normals(R,F)
if (nR*(R-R.mean(0))).sum(1).mean()<0: F=[f[::-1] for f in F]; nR=-nR
def resample(p,n):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return np.stack([np.interp(np.linspace(0,d[-1],n),d,p[:,i]) for i in range(3)],1),d[-1]
def out(p,off,k=6):
    d,i=surf.query(p,k); w=1/(d+1e-4); w/=w.sum(1,keepdims=True); q=(R[i]*w[...,None]).sum(1); n=(nR[i]*w[...,None]).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True); h=((p-q)*n).sum(1); return p+n*np.maximum(0,off-h)[:,None]
_ax=B[bi('upperarm_l')][:3,3]; _b=np.nonzero((np.abs(A[:,0])<.20)&(wj[:,[i for i,b in enumerate(BN) if b.startswith(('upperarm','lowerarm','hand'))]].sum(1)<.35))[0]; surfb=cKDTree(R[_b])
near=lambda p:(lambda d,i:(wj[_b[i]]*(1/(d+.004))[...,None]).sum(1)/(1/(d+.004)).sum(1,keepdims=True))(*surfb.query(p,8))
pieces=[]
# --- body, puffed at hem, cuffs and front so the edges read as folded canvas
ref=A.copy(); dE=cKDTree(R[main]).query(R)[0]; dC=np.minimum(*[cKDTree(R[c]).query(R)[0] for c in cuffs]); dF=cKDTree(R[main[front]]).query(R)[0]; dH=cKDTree(R[main[hem]]).query(R)[0]
band=lambda d,w:np.clip(1-np.abs(d-w*.45)/(w*.55),0,1)**.5
Rb=R+nR*(.0022*np.maximum.reduce([band(dC,.045),band(dH,.035),band(dF,.030)]))[:,None]
arm_t=np.abs(A0[:,0]); axis=B[bi('upperarm_l')][:3,3]; el=B[bi('lowerarm_l')][:3,3]; dr=(el-axis)/np.linalg.norm(el-axis); q=np.c_[np.abs(A0[:,0]),A0[:,1:]]; along=(q-axis)@dr          # metres down the sleeve
torso_side=q[:,0]<.21
fc=np.array([A0[list(f)].mean(0) for f in F]); fq=np.c_[np.abs(fc[:,0]),fc[:,1:]]; al=(fq-axis)@dr
sleeve=(al>.035)&(fq[:,0]>.205)
wh=B[bi('hand_l')][:3,3]; dn=np.cross(dr,[0,1,0]); ypl=np.interp(fq[:,0],[.2,.35,.48],[.02,.02,-.13])
side=fc[:,0]>0; fr=fc[:,1]<.01
region=np.where(sleeve,2+side*2+(fc[:,1]<ypl),fr*(6+side))
uvb=unwrap(Rb,F,region); inner=np.array([min(dE[list(f)].min(),dC[list(f)].min()) for f in F])<.07
TP,TF,TU,TW=thick(Rb,F,uvb,wj,.0055,inner); canvas=[(TP,TF,TU,TW)]
# --- collar of brown corduroy: stands up, then folds over
C0,L=resample(R[NL],80); C0=np.stack([gf(C0[:,i],3,mode='nearest') for i in range(3)],1); ax=np.array([0,.022,0]); 
rad=(C0-ax)*[1,1,0]; rad/=np.linalg.norm(rad,axis=1,keepdims=True); up=np.array([0,0,1.]); t=np.linspace(-1,1,80); lead=np.clip((1-np.abs(t))/.14,0,1)**.5
prof=[(-.004,-.016),(-.007,.004),(-.009,.018),(-.008,.030),(-.001,.0365),(.008,.034),(.0165,.022),(.024,.006),(.031,-.010),(.038,-.026),(.044,-.040)]
G=[]
for a,(o,h) in enumerate(prof):
    p=C0+rad*o+up*(h*(.55+.45*lead))[:,None]
    if a>=6: p=p+np.sign(t)[:,None]*np.array([-1,0,0])*(.018*np.clip((np.abs(t)-.80)/.2,0,1)*(a-5)/5)[:,None]; p=out(p,.0075+.001*(10-a))
    G.append(p)
G=np.stack(G,1); 
for _ in range(2): G[:,1:-1]=.5*G[:,1:-1]+.25*(G[:,2:]+G[:,:-2])
nv=len(prof); CPt=G.reshape(-1,3); CF=grid(80,nv); 
nn=normals(CPt,CF).reshape(80,nv,3); 
if (nn[:,-2]*rad).sum()+ nn[:,-2,2].sum()<0: CF=[f[::-1] for f in CF]
cu=[]; 
for f in CF:
    for x in f: a,b=divmod(x,nv); cu.append((.02+.96*a/79,.02+.2*b/(nv-1)))
collar=thick(CPt,CF,np.array(cu),near(CPt),.006)
# --- patch pockets and flap, laid on the drape
_ab=wj[:,[i for i,b in enumerate(BN) if b.startswith(('upperarm','lowerarm','hand'))]].sum(1); _TF=[tuple(f) for f in F if _ab[list(f)].max()<.4]     # pockets lie on the body of the jacket, never on a sleeve
def patch(cx,cz,w,h,off,shape=lambda u,v:(u,v),n=15):
    P=[]; 
    from mathutils.bvhtree import BVHTree
    bv=BVHTree.FromPolygons([tuple(p) for p in Rb],_TF); 
    for i in range(n):
        for j in range(n):
            u,v=shape(i/(n-1)*2-1,j/(n-1)*2-1); x=cx+u*w/2; zz=cz+v*h/2; s=np.sign(cx); d=Vector((-s*(.35+.9*max(0,abs(cx)-.10)/.1*.35),1,0)).normalized()
            tgt=Vector((x,-.17,zz)); hit=bv.ray_cast(tgt-d*.4,d); p=np.array(hit[0] if hit[0] else tgt); nr_=np.array(hit[1] if hit[0] else (0,-1,0)); 
            if nr_@np.array(d)>0: nr_=-nr_
            P.append(p+nr_*off)
    P=np.array(P).reshape(n,n,3); 
    for _ in range(3): P[1:-1,1:-1]=(P[1:-1,1:-1]+.25*(P[2:,1:-1]+P[:-2,1:-1]+P[1:-1,2:]+P[1:-1,:-2]))/2
    P=P.reshape(-1,3); F_=grid(n,n); 
    if normals(P,F_)[:,1].mean()>0: F_=[f[::-1] for f in F_]
    return P,F_,n
def piece(cx,cz,w,h,off,rect,shape=lambda u,v:(u,v),t=.0045):
    P,F_,n=patch(cx,cz,w,h,off,shape); U=[]
    for f in F_:
        for x in f: a,b=divmod(x,n); U.append((rect[0]+rect[2]*a/(n-1),rect[1]+rect[3]*b/(n-1)))
    return thick(P,F_,np.array(U),near(P),t)
cut=lambda u,v:(u*(1-.10*max(0,-v-.6)/.4),v-(.0 if v<.5 else .0))
slant=lambda s:lambda u,v:(u*(1-.10*max(0,-v-.55)/.45),v if v<0 else v*(1-.22*(1+u*s)/2))
trim=[]
for k,s in enumerate((1,-1)): trim.append(piece(s*.176,1.012,.122,.148,.0065,(.02+.25*k,.30,.22,.27),slant(s)))
trim.append(piece(.128,1.265,.105,.115,.0065,(.52,.30,.2,.22),cut)); trim.append(piece(.128,1.322,.112,.040,.0115,(.52,.56,.2,.08),lambda u,v:(u,v-(.25*(1-abs(u)) if v<0 else 0))))
# --- brass zip down both edges, and snaps
zipP=[]
fl=[l for l in (main[front&(A[main,0]>0)],main[front&(A[main,0]<0)])]
for s,l in zip((1,-1),fl):
    l=l[np.argsort(-R[l,2])]; l=l[R[l,2]<R[l,2].max()-.055]; p,Lz=resample(R[l],70); p=np.stack([gf(p[:,i],2,mode='nearest') for i in range(3)],1); nn=nR[surf.query(p)[1]]; inn=np.array([-s,0,0])
    g=np.stack([p-nn*.002-inn*.004,p-nn*.0025+inn*.005,p-nn*.0025+inn*.0105],1).reshape(-1,3); f=grid(70,3)
    if (normals(g,f)*nn.repeat(3,0)).sum()<0: f=[x[::-1] for x in f]
    U=np.array([(.80+.03*(x%3)/2*2+(.08 if s<0 else 0),.30+.66*(x//3)/69) for q in f for x in q]); zipP.append(thick(g,f,U,near(g),.002))
def disc(c,n,r,h,uvc):
    n=n/np.linalg.norm(n); a=np.cross(n,[0,0,1.]); a/=np.linalg.norm(a); b=np.cross(n,a); P=[c+n*h]; ks=14
    for rr,hh in((.75,h*.9),(1,h*.4),(1,-.001)):
        for k in range(ks): th=2*np.pi*k/ks; P.append(c+n*hh+(a*math.cos(th)+b*math.sin(th))*r*rr)
    F_=[(0,1+(k+1)%ks,1+k) for k in range(ks)]
    for q in range(2):
        for k in range(ks): F_.append((1+q*ks+k,1+q*ks+(k+1)%ks,1+(q+1)*ks+(k+1)%ks,1+(q+1)*ks+k))
    P=np.array(P); 
    if normals(P,F_)[0]@n<0: F_=[f[::-1] for f in F_]
    return P,F_,np.tile(uvc,(sum(map(len,F_)),1)),near(P)
fl_=trim[3][0][:225].reshape(15,15,3); c=fl_[7,3]; zipP.append(disc(c,nR[surf.query(c)[1]],.0065,.004,(.97,.97)))
Tr=concat([collar]+trim+zipP); body=concat(canvas)
back=lambda X:(X[0],lambda w:skin(X[0],w,arms,True))
for nm,X,m in(('jacket',body,'M_Walt_Jacket'),('jackettrim',Tr,'M_Walt_JacketTrim')):
    Pa=skin(X[0],X[3],arms,True); store(nm,Pa,X[1],X[2],X[3],m); print(nm,len(X[0]),sum(len(f)-2 for f in X[1]))
# --- textures -------------------------------------------------------------
SZ=2048
seamd=np.minimum(np.abs(al-.035)+(fq[:,0]<.205)*1,1)
att=[Rb,A0,np.c_[dC,dH,dF],along]
(p,a0,dd,alg),mask,tx=raster(uvb,F,att,SZ)
def stitch(d,at,texel): # a sunk line of stitches
    return np.exp(-((d-at)/.0011)**2)
ax0=np.abs(a0[...,0]); yoke=np.where((a0[...,1]>.0)&(ax0<.235),np.abs(a0[...,2]-1.36),1); armh=np.where(ax0>.19,np.abs(alg-.035),1)
lines=np.zeros((SZ,SZ))
for d,w in((dd[...,0],.045),(dd[...,1],.034),(dd[...,2],.030)): lines=np.maximum(lines,np.maximum(stitch(d,w,tx),stitch(d,w-.006,tx)))
for d in(yoke,armh): lines=np.maximum(lines,np.maximum(stitch(d,.004,tx),stitch(d,.010,tx)))
gro=np.zeros((SZ,SZ))
for d in(yoke,armh): gro=np.maximum(gro,np.exp(-(d/.0012)**2))
thread=noise(SZ,.7,1,(3,.6))+noise(SZ,.7,2,(.6,3)); cr=np.abs(noise(SZ,9,3)); crease=np.exp(-(cr/.10)**2)
pk=noise(SZ,14,8)*np.exp(-np.minimum(np.minimum(dd[...,0],dd[...,1]),np.minimum(yoke,armh))/.02)
h=.00006*thread-.0009*lines-.0016*gro+.0007*pk
wear=np.clip(np.maximum(np.exp(-dd[...,0]/.007),np.maximum(np.exp(-dd[...,1]/.007),np.exp(-dd[...,2]/.006)))*.8+.25*np.clip(pk,0,2)+.10*noise(SZ,30,6),0,1)
dirt=np.clip(np.exp(-dd[...,0]/.06)*.5+np.exp(-dd[...,1]/.07)*.4+.22*noise(SZ,70,7),0,1)
base=np.array([.170,.092,.038]); worn=np.array([.32,.21,.115]); dk=np.array([.055,.036,.022])
col=base*(1+.045*thread+.07*noise(SZ,120,9))[...,None]; col=col+(worn-base)*wear[...,None]*.6; col=col*(1-dirt[...,None]*.55)+dk*dirt[...,None]*.55; col=col*(1-.75*gro)[...,None]
st=lines*(np.sin((a0.sum(-1)+a0[...,2])*2*np.pi/.0045)>-.3); col=col*(1-.35*lines)[...,None]+np.array([.42,.27,.12])*.55*(st*.8)[...,None]
save('Walt_Jacket',col,h,np.clip(.88-.10*wear+.04*thread*.3,0,1),tx); print('texel mm',tx*1000,'cover',mask.mean())
# trim sheet: corduroy strip at the bottom, canvas patches, zip, brass
SZ=1024; y,x=np.mgrid[0:SZ,0:SZ]/SZ; y=1-y; col=np.zeros((SZ,SZ,3)); h=np.zeros((SZ,SZ)); ro=np.full((SZ,SZ),.92); me=np.zeros((SZ,SZ)); th=noise(SZ,.7,1,(3,.6))+noise(SZ,.7,2,(.6,3))
m=y<.26; w=np.sqrt(np.clip(.5+.5*np.sin(x*L/.0034*2*np.pi/.96),0,1)); col[m]=(np.array([.040,.021,.011])*(.35+.85*w+.12*noise(SZ,14,3)+.08*noise(SZ,1,4))[...,None])[m]; h[m]=(.0009*w)[m]
m=(y>=.26)&(x<.78); cc=base*(1.02+.045*th+.09*noise(SZ,40,9))[...,None]
for(rx,ry,rw,rh,wm,hm) in((.02,.30,.22,.27,.135,.165),(.27,.30,.22,.27,.135,.165),(.52,.30,.2,.22,.105,.115),(.52,.56,.2,.08,.112,.040)):
    e=np.minimum(np.minimum(x-rx,rx+rw-x)*wm/rw,np.minimum(y-ry,ry+rh-y)*hm/rh); ins=e>-.004; l=np.where(ins,np.maximum(stitch(e,.005,0),stitch(e,.011,0)),0); wr=np.where(ins,np.exp(-np.clip(e,0,1)/.003),0)
    cc=cc+(worn-base)*wr[...,None]*.7; cc=cc*(1-.35*l)[...,None]+np.array([.42,.27,.12])*.4*(l*(np.sin((x+y)*900)>-.3))[...,None]; h-=np.where(m,.0008*l,0)
col[m]=cc[m]; h[m]+=(.00006*th)[m]
e=lambda a,b:np.minimum(y-a,b-y)*.036/.08
m=(x<.77)&(y>=.69)&(y<.79); g_=e(.70,.78); lth=np.array([.050,.022,.009])*(1+.13*noise(SZ,22,31)+.07*noise(SZ,2,32))[...,None]; wr=np.exp(-np.clip(g_,0,1)/.0022); sl=np.exp(-((g_-.0045)/.0007)**2); lth=lth+(np.array([.17,.095,.045])-lth)*(.45*wr+.12*np.clip(noise(SZ,9,33),0,1))[...,None]; lth=lth*(1-.4*sl)[...,None]+np.array([.30,.20,.10])*(.5*sl*(np.sin(x*.62/.74/.0042*2*np.pi)>-.3))[...,None]; col[m]=lth[m]; h[m]=(.00004*noise(SZ,2,32)-.0006*sl)[m]; ro[m]=(.52-.08*wr)[m]
m=(x<.77)&(y>=.79)&(y<.97); g_=np.where(y<.89,np.minimum(y-.80,.88-y)*.044/.08,np.minimum(x-.02,.12-x)*.012/.10); sl=np.exp(-((g_-.003)/.0008)**2); dn=np.array([.024,.029,.038])*(1+.16*noise(SZ,.7,21,(.7,3))+.10*noise(SZ,40,25))[...,None]; dn=dn+(np.array([.085,.095,.11])-dn)*(.5*np.exp(-np.clip(g_,0,1)/.0016))[...,None]; dn=dn*(1-.3*sl)[...,None]+np.array([.20,.13,.06])*(.5*sl*(np.sin((x+y)*.62/.74/.0042*2*np.pi)>-.3))[...,None]; col[m]=dn[m]; h[m]=(.00008*noise(SZ,.7,21,(.7,3))-.0007*sl)[m]; ro[m]=.9
m=(x>=.78)&(y>.26); tooth=(np.sin(y*.62/.66/.0028*2*np.pi)>0); xx=((x-.80)%.08); isT=xx>.030; col[m]=np.where((isT&tooth)[...,None],np.array([.62,.42,.16]),np.where(isT[...,None],np.array([.10,.07,.035]),np.array([.13,.075,.035])))[m]; me[m]=(isT&tooth)[m]*1.; ro[m]=np.where(isT&tooth,.35,.9)[m]; h[m]+=(.0008*(isT&tooth))[m]
m=(x>.94)&(y>.94); col[m]=[.55,.36,.14]; me[m]=1; ro[m]=.38
save('Walt_JacketTrim',col,h,ro,.0006,1,me)
