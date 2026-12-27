"""Helpers to finish a garment: UVs, texture baking in numpy, saving pieces."""
from garment import *
from scipy.ndimage import distance_transform_edt, gaussian_filter as gf
from PIL import Image
WORK=ROOT+'work/'; TEX=OUT+'tex/'; os.makedirs(TEX,exist_ok=True)
def lap(P,F,n,lam=.5,fix=None):
    """smooths a mesh, boundary along itself"""
    from collections import Counter
    E=Counter()
    for f in F:
        f=list(dict.fromkeys(f)); 
        for a,b in zip(f,f[1:]+f[:1]): E[(min(a,b),max(a,b))]+=1
    e=np.array(list(E)); c=np.array(list(E.values())); bd=np.zeros(len(P),bool); bd[e[c==1].ravel()]=True
    use=(c==1)|~(bd[e[:,0]]|bd[e[:,1]]); a,b=e[:,0],e[:,1]; P=P.copy()
    # inner vertices listen to everyone, boundary only to boundary
    for _ in range(n):
        S=np.zeros_like(P); N=np.zeros(len(P))
        for i,j in((a,b),(b,a)):
            ok=(~bd[i])|(c==1); np.add.at(S,i[ok],P[j[ok]]); np.add.at(N,i[ok],1)
        Q=S/N[:,None].clip(1); P=P+lam*(Q-P) if fix is None else P+(lam*(1-fix))[:,None]*(Q-P)
    return P,bd,e[c==1]
def unwrap(P,F,region,margin=.004,method=None):
    """seams where region changes; returns per-face-corner UV"""
    o=obj('uv',P,F); bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    for e in bm.edges:
        lf=e.link_faces; e.seam=bool(len(lf)==2 and region[lf[0].index]!=region[lf[1].index])
    bm.to_mesh(o.data); bm.free(); o.data.uv_layers.new(name='DiffuseUV'); active(o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method=method or ('MINIMUM_STRETCH' if WHO=='player' else 'ANGLE_BASED'),margin=margin); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=margin); bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.empty(len(o.data.loops)*2); o.data.uv_layers[0].data.foreach_get('uv',uv); bpy.data.objects.remove(o); return uv.reshape(-1,2)
def tris(F,ang=None):
    """polys -> tris as (vertex ids, corner ids)"""
    t,c,k=[],[],0
    for f in F:
        for i in range(1,len(f)-1): t.append((f[0],f[i],f[i+1])); c.append((k,k+i,k+i+1))
        k+=len(f)
    return np.array(t),np.array(c)
def raster(uv,F,attrs,size):
    """interpolates per-vertex attributes into texture space; returns list, mask, and texel size in metres (needs attrs[0]=positions)"""
    t,c=tris(F); A=np.hstack([a.reshape(len(a),-1) for a in attrs]).astype(np.float32); img=np.zeros((size,size,A.shape[1]),np.float32); mask=np.zeros((size,size),bool)
    U=uv[c]*size; U[...,1]=size-U[...,1]
    for (p,q,r),v in zip(U,t):
        x0,y0=np.floor(np.minimum(np.minimum(p,q),r)).astype(int)-1; x1,y1=np.ceil(np.maximum(np.maximum(p,q),r)).astype(int)+1
        x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,size),min(y1,size)
        d=(q[1]-r[1])*(p[0]-r[0])+(r[0]-q[0])*(p[1]-r[1])
        if abs(d)<1e-9 or x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
        a=((q[1]-r[1])*(X-r[0])+(r[0]-q[0])*(Y-r[1]))/d; b=((r[1]-p[1])*(X-r[0])+(p[0]-r[0])*(Y-r[1]))/d; g=1-a-b
        m=(a>-.02)&(b>-.02)&(g>-.02)
        if m.any(): img[y0:y1,x0:x1][m]=a[m][:,None]*A[v[0]]+b[m][:,None]*A[v[1]]+g[m][:,None]*A[v[2]]; mask[y0:y1,x0:x1][m]=True
    i=distance_transform_edt(~mask,return_distances=False,return_indices=True); img=img[i[0],i[1]]
    out=[];k=0
    for a in attrs: n=a.reshape(len(a),-1).shape[1]; out.append(img[...,k:k+n] if n>1 else img[...,k]); k+=n
    P3=attrs[0][t]; ar=np.linalg.norm(np.cross(P3[:,1]-P3[:,0],P3[:,2]-P3[:,0]),axis=1).sum()
    d2=(U[:,1]-U[:,0]); e2=(U[:,2]-U[:,0]); au=np.abs(d2[:,0]*e2[:,1]-d2[:,1]*e2[:,0]).sum()
    return out,mask,math.sqrt(ar/au)
def noise(size,scale,seed,aniso=(1,1)):
    r=np.random.default_rng(seed).standard_normal((size,size)).astype(np.float32); r=gf(r,(scale*aniso[1],scale*aniso[0]),mode='wrap'); return r/r.std()
def save(name,col,height,rough,texel,strength=1,metal=None):
    """col: linear 0..1 rgb, height in metres"""
    s=np.where(col<=.0031308,col*12.92,1.055*np.clip(col,0,1)**(1/2.4)-.055); Image.fromarray((np.clip(s,0,1)*255).astype(np.uint8)).save(TEX+'T_%s_D.png'%name)
    gy,gx=np.gradient(height/texel); n=np.stack([-gx*strength,gy*strength,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(TEX+'T_%s_N.png'%name)
    z=np.zeros_like(rough) if metal is None else metal
    Image.fromarray((np.clip(np.stack([np.ones_like(rough),rough,z],-1),0,1)*255).astype(np.uint8)).save(TEX+'T_%s_ORM.png'%name)
def store(name,P,F,uv,w,mat,sit=None):
    """piece in bind pose. F padded to quads; mat: material name"""
    np.savez_compressed(WORK+'part_%s.npz'%name,P=P,F=np.array([tuple(f)+((f[-1],) if len(f)==3 else ()) for f in F]),uv=uv,W=w,mat=mat,**({} if sit is None else dict(sit=sit.astype(np.float32))))
def grid(nu,nv,wrap=False,flip=False):
    F=[]
    for i in range(nu if wrap else nu-1):
        for j in range(nv-1):
            a,b=i*nv+j,((i+1)%nu)*nv+j; f=(a,b,b+1,a+1); F.append(f[::-1] if flip else f)
    return F
def grid_uv(nu,nv,F,u,v,wrap=False):
    out=[]
    for k,f in enumerate(F):
        i=k//(nv-1)
        for x in f:
            a,b=divmod(x,nv); a=nu if wrap and i==nu-1 and a==0 else a; out.append((u(a),v(b)))
    return np.array(out)
def thick(P,F,uv,w,t,inner=None):
    """outer surface, inner surface t below, and a rim. inner: per-face bool, which inner faces are kept"""
    n=normals(P,F); N=len(P); G=[tuple(f) for f in F]; m=len(G); UV=[];k=0; cor=[]
    for f in G: cor.append(uv[k:k+len(f)]); k+=len(f)
    keep=[i for i in range(m) if inner is None or inner[i]]
    F2=G+[tuple(x+N for x in reversed(G[i])) for i in keep]; UV=[*cor]+[cor[i][::-1] for i in keep]
    ed={}
    for i,f in enumerate(G):
        for a in range(len(f)): 
            e=(f[a],f[(a+1)%len(f)]); ed[e]=(i,a)
    for (a,b),(i,j) in ed.items():
        if (b,a) not in ed: ua,ub=cor[i][j],cor[i][(j+1)%len(G[i])]; F2.append((b,a,a+N,b+N)); UV.append(np.array([ub,ua,ua,ub]))
    return np.vstack([P,P-n*t]),F2,np.vstack(UV),np.vstack([w,w])
def normals(P,F):
    t,_=tris(F); f=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]); n=np.zeros_like(P)
    for i in range(3): np.add.at(n,t[:,i],f)
    return n/np.linalg.norm(n,axis=1,keepdims=True).clip(1e-12)
def concat(L):
    """[(P,F,uv,w)] -> one"""
    P,F,U,Wt,n=[],[],[],[],0
    for p,f,u,w in L: P.append(p);F+= [tuple(x+n for x in q) for q in f];U.append(u);Wt.append(w);n+=len(p)
    return np.vstack(P),F,np.vstack(U),np.vstack(Wt)
def on_sleeve(A,F):
    """0 to 1: is a point on a sleeve, told by the way along the cloth to the cuffs and to the hem. A wide skirt reaches as far out as the elbow, so position alone cannot tell."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from collections import Counter
    c=Counter(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in F for i in range(len(f))); e=np.array(list(c)); b=np.unique(np.array([k for k,n in c.items() if n==1])); L=np.linalg.norm(A[e[:,0]]-A[e[:,1]],axis=1); G=coo_matrix((L,(e[:,0],e[:,1])),(len(A),)*2).tocsr()
    H_=B[bi('hand_l')][:3,3]; S_=B[bi('upperarm_l')][:3,3]; q=np.c_[np.abs(A[:,0]),A[:,1:]]; cuff=b[np.linalg.norm(q[b]-H_,axis=1)<.16]; hem=b[(q[b,2]<S_[2]-.3)&~np.isin(b,cuff)]
    dc,dh=[dijkstra(G,directed=False,indices=i,min_only=True) for i in(cuff,hem)]; d=dh-dc; pit=cKDTree(q).query(S_+[.030,0,-.120],8)[1]; m=np.clip((d-np.median(d[pit])+.17)/.15,0,1); print('sleeve share',round(float(m.mean()),2),'cuff',len(cuff),'hem',len(hem)); return m*m*(3-2*m)
def sleeve_weights(P,A0_,F,VV,nshirt,geo=None):
    """Which part a point belongs to is read off the flat start shape A0_ (sleeve or body); how far down the arm it sits, off the drape P."""
    aw=W[:,[i for i,b in enumerate(BN) if b.startswith(('upperarm','lowerarm','hand'))]].sum(1); sh_=np.arange(len(V))<nshirt; a_,b_=sh_&(aw>.75),sh_&(aw<.25)
    wa=smooth_weights(P,24,.03,cKDTree(VV[a_]),W[a_]); wb=smooth_weights(P,24,.03,cKDTree(VV[b_]),W[b_])
    S_,E1,H_=[B[bi(b)][:3,3] for b in('upperarm_l','lowerarm_l','hand_l')]; q=np.c_[np.abs(A0_[:,0]),A0_[:,1:]]; dr=(E1-S_)/np.linalg.norm(E1-S_); al=(q-S_)@dr
    def seg(a,b): t=np.clip((q-a)@(b-a)/((b-a)@(b-a)),0,1); return np.linalg.norm(q-a-t[:,None]*(b-a),axis=1)
    dist=np.minimum(seg(S_,E1),seg(E1,H_+(H_-E1)*.2)); dt=cKDTree(V[b_&(V[:,2]<S_[2]-.016)]).query(A0_)[0]
    m=np.clip((al+.005)/.07,0,1)*np.clip((dt-dist+.075)/.05,0,1); m=np.where(q[:,0]>E1[0]-.03,1,m); m=m*m*(3-2*m); m=m if geo is None else m*geo; w=wa*m[:,None]+wb*(1-m[:,None])
    from scipy.sparse import coo_matrix
    e=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); one=np.ones(len(e)); G_=((coo_matrix((one,(e[:,0],e[:,1])),(len(P),)*2)+coo_matrix((one,(e[:,1],e[:,0])),(len(P),)*2)).tocsr()>0).astype(float); dg=np.asarray(G_.sum(1)).clip(1)
    for _ in range(7): w=.5*w+.5*(G_@w)/dg
    # round the elbow the change from upper to lower arm runs evenly along the sleeve, all the way round, or the crook closes on itself
    L1=np.linalg.norm(E1-S_); d2=(H_-E1)/np.linalg.norm(H_-E1); mid=(dr+d2)/np.linalg.norm(dr+d2); s_=(q-E1)@mid; t=np.clip((s_+.085)/.17,0,1); t=t*t*(3-2*t); k=np.exp(-(s_/.12)**4)*np.clip(m*1.5-.5,0,1)
    for a_,on in(('_l',A0_[:,0]>0),('_r',A0_[:,0]<=0)):
        lo=[i for i,b in enumerate(BN) if b.endswith(a_) and b.startswith(('lowerarm','hand'))]; hi=[i for i,b in enumerate(BN) if b.endswith(a_) and b.startswith('upperarm')]; wl,wh=w[:,lo].sum(1),w[:,hi].sum(1); tot=wl+wh; n=w.copy()
        n[:,lo]*=(tot*t/np.maximum(wl,1e-6))[:,None]; n[:,hi]*=(tot*(1-t)/np.maximum(wh,1e-6))[:,None]; n[:,bi('lowerarm'+a_)]+=np.where(wl<1e-6,tot*t,0); n[:,bi('upperarm'+a_)]+=np.where(wh<1e-6,tot*(1-t),0); kk=(k*on)[:,None]; w=w*(1-kk)+n*kk
    return w/w.sum(1,keepdims=True)

def armpit(Pa,A,F,wa,pull=1.):
    """Draping with the arms down drags the cloth under the arm towards the waist, and a raised arm would turn that into a wing. Under the arm the finished piece goes back to its start shape, and the hollow is lifted to just under the arm, the way a real armhole sits."""
    from mathutils.bvhtree import BVHTree
    S_=B[bi('upperarm_l')][:3,3]; E_=B[bi('lowerarm_l')][:3,3]; q=np.c_[np.abs(A[:,0]),A[:,1:]]; c=S_+[.030,.0,-.120]; r=np.linalg.norm((q-c)/[.115,.16,.125],axis=1); u=np.clip(1.45-r,0,.9)/.9; u=u*u*(3-2*u); Pa=Pa+(u*.92*pull)[:,None]*(A-Pa)
    m=(np.abs(q[:,1]-S_[1])<.035)&(q[:,0]>S_[0]-.01)&(q[:,0]<S_[0]+.10)&(q[:,2]<S_[2]-.05)&(q[:,2]>S_[2]-.24); m&=np.abs(q[:,2]-S_[2])<.24
    if not m.any(): return slim(Pa,A,F)
    top=q[m]; pit=top[top[:,2].argmax()]; dr=(E_-S_)/np.linalg.norm(E_-S_); d_=-(dr+[0,0,-1.]); d_/=np.linalg.norm(d_); goal=S_+[.012,0,-.082]; up=max(0,min(.095,(goal-pit)@d_)); g=np.exp(-(((q-pit)@d_)/.085)**2-(np.linalg.norm((q-pit)-((q-pit)@d_)[:,None]*d_,axis=1)/.070)**2)
    P2=Pa+(up*g)[:,None]*d_*np.c_[np.sign(A[:,0]),np.ones((len(A),2))]; NS=int(D['sizes'][0]); bv=BVHTree.FromPolygons([tuple(v) for v in V[:NS]],[tuple(int(i) for i in t) for t in T if max(t)<NS]); n=0
    for i in np.nonzero(g*up>.0015)[0]:
        h,nn,_,d=bv.find_nearest(Vector(P2[i])); sd=(Vector(P2[i])-h).dot(nn)
        if sd<.007: P2[i]+=np.array(nn)*(.007-sd); n+=1
    print('armpit lifted cm',round(up*100,1),'kept off the body',n); return slim(P2,A,F)
def wrist_cuffs(Hq,Wm,rect,past=.022,up=.085,room=1.):
    """a ribbed inner cuff that closes round the wrist, so no sleeve looks empty"""
    L_=[]
    for sd in('_l','_r'):
        E_,H_=[(Wm[bi(b+sd)]@np.r_[B[bi(b+sd)][:3,3],1])[:3] for b in('lowerarm','hand')]; L=np.linalg.norm(H_-E_); d=(H_-E_)/L; u=np.cross(d,[0,1,0]); u/=np.linalg.norm(u); v=np.cross(d,u); z=(Hq-E_)@d; m=(np.abs(z-L)<.020)&(np.linalg.norm(Hq-H_,axis=1)<.075); q=Hq[m]; c=E_+d*L; x,y=(q-c)@u,(q-c)@v; cx,cy=(x.max()+x.min())/2,(y.max()+y.min())/2; rx,ry=(x.max()-x.min())/2,(y.max()-y.min())/2; ts=np.array([-up,-up*.7,-up*.42,-up*.14,.0,past*.6,past,past+.001,past-.006]); ad=np.array([.013*room,.012*room,.010*room,.0075,.0060,.0050,.0045,.0015,.0005]); ns=24; G=np.zeros((len(ts),ns+1,3))
        for i,(t_,k) in enumerate(zip(ts,ad)):
            for j in range(ns+1): th=j/ns*2*np.pi; G[i,j]=c+d*t_+u*(cx+(rx+k)*math.cos(th))+v*(cy+(ry+k)*math.sin(th))
        p=G.reshape(-1,3); f=grid(len(ts),ns+1); f=f if (normals(p,f)*(p-c-((p-c)@d)[:,None]*d)).sum()>0 else [g[::-1] for g in f]; U=np.array([(rect[0]+rect[2]*(g%(ns+1))/ns,rect[1]+rect[3]*(g//(ns+1))/(len(ts)-1)) for h in f for g in h]); w=np.zeros((len(p),len(BN)),np.float32); k=np.repeat(np.clip((ts+.012)/.05,0,.6),ns+1); w[:,bi('lowerarm'+sd)]=1-k; w[:,bi('hand'+sd)]=k; L_.append((p,f,U,w))
    return L_
def slim(Pa,A,F):
    """a sleeve cut to the arm: what hangs further from the arm than a hand's breadth would show as a wing when the arm goes up"""
    rm={'walt':.080,'dale':.086,'mara':.066}.get(WHO)
    if not rm: return Pa
    S_,E_=B[bi('upperarm_l')][:3,3],B[bi('lowerarm_l')][:3,3]; L1=np.linalg.norm(E_-S_); d=(E_-S_)/L1; sg=np.where(A[:,0]>=0,1,-1.); q=np.c_[Pa[:,0]*sg,Pa[:,1:]]; al=(q-S_)@d; ax=S_+al[:,None]*d; v=q-ax; r=np.linalg.norm(v,axis=1); m_=max(max(f) for f in F)+1; on=np.zeros(len(A)); on[:m_]=on_sleeve(A[:m_],F); on[m_:]=on[cKDTree(A[:m_]).query(A[m_:])[1]] if m_<len(A) else 0
    k=on*np.clip((al-.045)/.09,0,1)*np.clip((L1+.10-al)/.12,0,1); r2=np.where(r>rm,rm+(r-rm)*.18,r); f=1+(r2/np.maximum(r,1e-6)-1)*k; q=ax+v*f[:,None]; print('sleeve slimmed, most cm',round(((r-r*f).max())*100,1)); return np.c_[q[:,0]*sg,q[:,1:]]
def sleeve_folds(A,R,F,amp=1.,room=1.):
    """Folds a heavy sleeve gets from being worn: across the crook of the elbow, stacked above the cuff, fanning out from the armpit to chest and back; and a shoulder that rests on the body instead of standing round."""
    S_,E_,H_=[B[bi(b)][:3,3] for b in('upperarm_l','lowerarm_l','hand_l')]; s=np.where(A[:,0]>=0,1,-1.); q=np.c_[np.abs(A[:,0]),A[:,1:]]; L1,L2=np.linalg.norm(E_-S_),np.linalg.norm(H_-E_); d1,d2=(E_-S_)/L1,(H_-E_)/L2
    al=(q-S_)@d1; k=np.clip((al-L1+.03)/.06,0,1); v=(q-S_-al[:,None]*d1)*(1-k)[:,None]+(q-E_-((q-E_)@d2)[:,None]*d2)*k[:,None]; al=al*(1-k)+(L1+(q-E_)@d2)*k; side=np.cross(d1,[0,1,0]); th=np.arctan2(v[:,1],v@side); sl=on_sleeve(A,F)*np.clip((al-.02)/.05,0,1)
    if (normals(R,F)*(R-R.mean(0))).sum()<0: n=-normals(R,F)
    else: n=normals(R,F)
    ridge=lambda p:np.maximum(0,np.sin(p))**1.4; w=.8*np.sin(2.1*th+13*al+s)+.6*np.sin(3.3*th-21*al+2*s); crook=np.clip(.35-.95*np.sin(th),0,1.2); o=np.zeros(len(A))
    o+=sl*.0095*ridge((al-L1)*2*np.pi/.044+1.5*np.sin(th*.5+s)+w)*np.exp(-((al-L1)/.062)**2)*(.25+crook)                       # elbow
    o+=sl*.0080*ridge((al-L1)*2*np.pi/.050+.9*np.sin(th+s)+w)*np.exp(-((al-(L1+L2*.78))/.055)**2)                                 # above the cuff
    o+=sl*.0060*ridge(2*th+27*al*s+w)*np.exp(-((al-L1*.52)/.085)**2)                                                             # twisting down the upper arm
    p0=S_+[-.005,0,-.095]; dx,dz=q[:,0]-p0[0],q[:,2]-p0[2]; a=np.arctan2(dz,-dx); d=np.hypot(dx,dz); face=np.clip((np.abs(q[:,1]-p0[1])-.02)/.03,0,1)
    o+=.0100*ridge(a*7.5+.7*np.sin(d*40+s)+1.1*s+np.where(q[:,1]<0,0,1.7))*np.exp(-((d-.075)/.060)**2)*face                       # fanning out from the armpit
    o+=.0045*ridge(q[:,0]*38+q[:,2]*24+w*.5)*np.exp(-((q[:,2]-(S_[2]-.19))/.11)**2)*(1-sl)*np.clip((q[:,0]-.05)/.05,0,1)          # slanting over the ribs
    top=np.exp(-(np.linalg.norm((q-S_-[.012,0,.045])/[.055,.075,.050],axis=1))**2); o-=.013*room*top                             # the shoulder settles
    o+=.0045*np.exp(-((al-.050)/.012)**2)*np.clip((q[:,2]-S_[2]+.05)/.05,0,1)*(q[:,0]>S_[0]-.01)-.0045*np.exp(-((al-.030)/.010)**2)*np.clip((q[:,2]-S_[2]+.09)/.05,0,1)*(q[:,0]>S_[0]-.02)   # the sleeve head stands a little over its seam
    return R+n*(o*amp)[:,None]
def trouser_folds(A,R,F,amp=1.):
    """wrinkles where trousers get them: fanning out from the crotch, across the back of the knee, stacked on the shoe. Outwards only, so nothing sinks into the leg"""
    z=A[:,2]; s=np.where(A[:,0]>=0,1,-1.); cx=np.interp(z,[.05,.5,.93],[.141,.123,.10]); x=np.abs(A[:,0])-cx; y=A[:,1]-np.interp(z,[.05,.5,.93,1.08],[.02,-.02,-.02,-.03]); th=np.arctan2(x,-y); k=B[bi('calf_l')][2,3]; hip=B[bi('thigh_l')][2,3]
    ridge=lambda p:np.maximum(0,np.sin(p))**1.5; n=normals(R,F); o=np.zeros(len(A)); w=.7*np.sin(3.1*th+9*z+s)+.5*np.sin(1.7*th-14*z+2*s)
    dx=np.abs(A[:,0]); dz=z-(hip-.075); a=np.arctan2(dz,dx+.02); d=np.hypot(dx,dz); o+=.0075*ridge(a*11+w*1.1+s)*np.exp(-((d-.055)/.075)**2)*(np.abs(A[:,1])>.03)
    o+=.0080*ridge((z-k)*2*np.pi/.040+1.5*np.abs(np.sin(th/2))+w)*np.exp(-((z-k+.005)/.060)**2)*np.clip(.25-np.cos(th),0,1)       # behind the knee
    o+=.0045*ridge((z-k)*2*np.pi/.055+1.3*th*s+w)*np.exp(-((z-k-.045)/.05)**2)*np.clip(np.cos(th),0,1)                              # above the kneecap
    o+=(.0060 if WHO=='player' else .0100)*ridge((z-.05)*2*np.pi/(.085 if WHO=='player' else .043)+(2.2 if WHO=='player' else .9)*np.sin(th*1.0+s)+w*1.2)*np.clip((.235-z)/.12,0,1)*np.clip((z-.068)/.02,0,1)               # stacked over the shoe
    o+=.0040*ridge(3*th+17*z*s+w)*np.exp(-((z-(k+hip)/2)/.13)**2); return R+n*(o*amp)[:,None]
