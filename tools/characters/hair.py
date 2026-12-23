"""Reshapes the pack's face, trims what the clothes hide and grows hair on it, all in one face mesh with one more material slot. Used by every <person>_face.py"""
from parts import *
from face_sculpt import strands
def flow(P,N,mask,n,goal,steps=9,step=.013,width=.0034,seed=1,off=(.0008,.0030),stop=None,spread=.10,flat=False,uneven=(.7,1.15)):
    """locks that lie on the head and follow it; goal(p,normal)->direction at many points at once, stop(p)->true where a lock ends"""
    r=np.random.default_rng(seed); t=cKDTree(P); ids=np.nonzero(mask)[0]; ar=t.query(P[ids],6)[0][:,1:].mean(1)**2; i=r.choice(ids,n,p=ar/ar.sum()); N=np.nan_to_num(N); p=P[i]+r.normal(0,1,(n,3))*np.clip(t.query(P[i],6)[0][:,1:].mean(1)*.6,.0012,.006)[:,None]; up=r.uniform(*off,n); wd=width*r.uniform(.6,1.25,n); tw=r.normal(0,spread,(n,3)); L=[];alive=np.ones(n,bool); ln=r.uniform(*uneven,n)
    for k in range(steps+1):
        d,j=t.query(p,6); w=1/(d+.002); w/=w.sum(1,keepdims=True); nn=(N[j]*w[...,None]).sum(1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; c=(P[j]*w[...,None]).sum(1); p=p-nn*((p-c)*nn).sum(1)[:,None]; f=k/steps; g=goal(p,nn)+tw; g-=nn*(g*nn).sum(1)[:,None]; g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
        b=np.cross(g,nn); q=p+nn*(up*(.35+.65*min(1,k/2)))[:,None]; ww=wd*(1-.72*f**2)*(.55 if k==0 else 1); L.append(np.stack([q-b*ww[:,None]/2,q+nn*(ww*.16)[:,None],q+b*ww[:,None]/2],1)); 
        if stop is not None: alive&=~stop(p)
        p=p+g*(step*ln*alive)[:,None]
    G=np.stack(L,1); m=steps+1; F=[]
    if flat:        # thin hairs: one strip each, pointed at the end, so twice as many cost the same
        G=G[:,:,[0,2]]; f=np.linspace(0,1,m)[None,:,None,None]; c=G.mean(2,keepdims=True); G=c+(G-c)*(1-.75*f**3); V_=G.reshape(-1,3); a=(np.arange(n)[:,None]*m+np.arange(steps)[None]).ravel()*2; F=np.c_[a,a+1,a+3,a+2].tolist()
        u0=r.uniform(.02,.92,n); U=np.stack([np.repeat((u0[:,None]+np.array([0,.03])[None])[:,None],m,1),np.repeat((np.linspace(.06,.94,m)[None,:,None]),n,0).repeat(2,2)],-1).reshape(-1,2); return V_,[tuple(x) for x in F],U,np.repeat(i,m*2)
    V_=G.reshape(-1,3)
    for a in range(n):
        o=a*m*3
        for k in range(steps):
            for c in(0,1): x=o+k*3+c; F.append((x,x+1,x+4,x+3))
    u0=r.uniform(.02,.86,n); U=np.stack([np.repeat((u0[:,None]+np.array([0,.06,.12])[None])[:,None],m,1),np.repeat((np.linspace(.06,.94,m)[None,:,None]),n,0).repeat(3,2)],-1).reshape(-1,2); return V_,F,U,np.repeat(i,m*3)
def rope(path,wa,wb,rad,turns,up,sq=.80,nr=9,ns=170):
    """a three-strand braid along a path; up: which way is outwards"""
    path=np.array(path,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; t=np.linspace(0,s[-1],ns); C=np.stack([np.interp(t,s,path[:,k]) for k in range(3)],1); C=np.stack([gf(C[:,k],3,mode='nearest') for k in range(3)],1); T_=np.gradient(C,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); O=np.array([up(c) for c in C]); O-=T_*(O*T_).sum(1)[:,None]; O/=np.linalg.norm(O,axis=1,keepdims=True); S=np.cross(T_,O); out=[]; f=np.linspace(0,1,ns); tp=np.clip(np.minimum(f/.05,(1-f)/.05),.25,1)
    for k in range(3):
        a=2*np.pi*turns*f+k*2*np.pi/3; q=C+S*(np.sin(a)*wa*tp)[:,None]+O*(np.sin(2*a)*wb*tp)[:,None]; tt=np.gradient(q,axis=0); tt/=np.linalg.norm(tt,axis=1,keepdims=True); n1=O-tt*(O*tt).sum(1)[:,None]; n1/=np.linalg.norm(n1,axis=1,keepdims=True); n2=np.cross(tt,n1); th=np.linspace(0,2*np.pi,nr+1)
        G=q[:,None]+(n1[:,None]*np.cos(th)[None,:,None]*sq+n2[:,None]*np.sin(th)[None,:,None])*(rad*tp)[:,None,None]; V_=G.reshape(-1,3); F=[(i*(nr+1)+j,i*(nr+1)+j+1,(i+1)*(nr+1)+j+1,(i+1)*(nr+1)+j) for i in range(ns-1) for j in range(nr)]
        if (normals(V_,F)*(V_-q.repeat(nr+1,0))).sum()<0: F=[x[::-1] for x in F]
        U=np.stack([np.repeat((.03+.9*np.abs(np.linspace(-1,1,nr+1)))[None],ns,0),np.repeat((.35+.3*(np.sin(a)*.5+.5))[:,None],nr+1,1)],-1).reshape(-1,2); out.append((V_,F,U))
    return out
def clump(a,rows,seed,size,hold):
    G=a.reshape(-1,rows,2,3); mid=G.mean(2); r=np.random.default_rng(seed); lead=r.choice(len(G),max(1,len(G)//size),False); near=lead[cKDTree(mid[lead,0]).query(mid[:,0])[1]]
    f=np.linspace(0,1,rows)[None,:,None]**1.3*r.uniform(.4,1,(len(G),1,1))*hold; return (G+((mid[near]-mid)*f)[:,:,None]).reshape(-1,3)
def grow(skin_shape,all_shape,sets,cut,tones,cap=None,extra=None,thick_=None,grey=0):
    """sets(P,N,used) -> (mask,count,length,direction,seed,width,lift,gravity,curl,clumping); cap(P): where a thin dark layer covers the scalp; extra(P,N): ready-made hair pieces as (P,F,texture strip 0-3, root vertex)"""
    reset(); bpy.ops.import_scene.fbx(filepath=SRC+WEAR[4]+'.fbx')
    for o in [x for x in bpy.data.objects if x.type=='MESH' and not x.name.endswith('LOD0')]: bpy.data.objects.remove(o)
    o=next(x for x in bpy.data.objects if x.type=='MESH'); active(o)
    if o.data.shape_keys: o.shape_key_clear()
    M=np.array(o.matrix_world); Mi=np.linalg.inv(M); P=coords(o)@M[:3,:3].T+M[:3,3]; mats=[m.name for m in o.data.materials]; head=np.zeros(len(P),bool)
    for p in o.data.polygons:
        if any(k in mats[p.material_index] for k in('head_shader','eyeshell','eyelash','eyeEdge','cartilage','Head')): head[list(p.vertices)]=True
    Q=all_shape(P) if all_shape else P; Q=np.where(head[:,None],skin_shape(Q),Q); o.data.vertices.foreach_set('co',((Q-M[:3,3])@Mi[:3,:3].T).ravel()); gone=cut(Q)&head
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if gone[v.index]],context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
    Pn=coords(o)@M[:3,:3].T+M[:3,3]; F=[tuple(p.vertices) for p in o.data.polygons if 'head_shader' in mats[p.material_index]]; N=normals(Pn,F); used=np.zeros(len(Pn),bool); used[np.unique(np.concatenate([np.array(f) for f in F]))]=True
    HP,HF,HU,HR,nn=[],[],[],[],len(o.data.vertices); n0=nn
    def add(a,b,u,r):
        nonlocal nn; HF.extend(tuple(x+nn for x in f) for f in b); HP.append(a); HU.append(u); HR.append(r); nn+=len(a)
    if cap is not None:
        hs=cap(Pn)&used; hf=[f for f in F if all(hs[list(f)])]; ids=np.unique(np.concatenate([np.array(f) for f in hf])); ix={int(i):k for k,i in enumerate(ids)}; TH=thick_(Pn)[ids] if thick_ else .0012; add(Pn[ids]+N[ids]*np.broadcast_to(TH,len(ids))[:,None],[tuple(ix[i] for i in f) for f in hf],np.c_[(np.arctan2(Pn[ids,0],Pn[ids,1]-.02)*3)%1*.22+.01,np.full(len(ids),.06)],ids)
    for g,(ms,n,L,d,sd,w_,lf,gv,cu,hold) in enumerate(sets(Pn,N,used)):
        a,b,u,r=strands(Pn,N,None,ms,n,L,d,sd,w_,3,lf,cu,gv); a=clump(a,4,sd,9,hold) if hold else a; add(a,b,np.c_[u[:,0]*.23+.25*min(g,3)+.01,u[:,1]],r); print('hair',g,int(ms.sum()),len(b)*2)
    if extra is not None:
        for a,b,u,r in extra(Pn,N): add(a,b,u,r); print('piece',len(b)*2)
    HP=np.vstack(HP);HU=np.vstack(HU);HR=np.concatenate(HR); h=obj('hair',(HP-M[:3,3])@Mi[:3,:3].T,[tuple(x-n0 for x in f) for f in HF]); lay=h.data.uv_layers.new(name=o.data.uv_layers[0].name); lay.data.foreach_set('uv',HU[np.concatenate([np.array(f)-n0 for f in HF])].astype(np.float32).ravel())
    h.data.materials.append(bpy.data.materials.new('M_%s_Hair'%WHO.title())); h.data.polygons.foreach_set('use_smooth',[1]*len(h.data.polygons)); names=[g.name for g in o.vertex_groups]; gs={}
    for q,r in enumerate(HR):
        for g in o.data.vertices[int(r)].groups: gs.setdefault((names[g.group],round(g.weight,3)),[]).append(q)
    for nme in names: h.vertex_groups.new(name=nme)
    for (nme,w_),i in gs.items(): h.vertex_groups[nme].add(i,w_,'REPLACE')
    h.matrix_world=o.matrix_world; active(o); h.select_set(True); bpy.ops.object.join(); bpy.ops.wm.save_as_mainfile(filepath=WORK+'face1.blend')
    S=128; r=np.random.default_rng(3); c=np.zeros((S,S,3))
    for g,(b,t) in enumerate(tones): x0,x1=g*S//4,(g+1)*S//4; f=np.linspace(1,0,S)[:,None,None]; c[:,x0:x1]=(np.array(b)*(1-f)+np.array(t)*f)*(r.uniform(.45,1.45,(1,x1-x0,1)))
    if grey: m=r.random(S)<grey; c[:,m]=np.array([.26,.24,.22])*np.linspace(1.15,.8,S)[:,None,None]
    save(WHO.title()+'_Hair',c,np.zeros((S,S)),np.full((S,S),.85),1)
