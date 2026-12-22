"""Reshapes the pack's face, trims what the clothes hide and grows hair on it, all in one face mesh with one more material slot. Used by every <person>_face.py"""
from parts import *
from face_sculpt import strands
def clump(a,rows,seed,size,hold):
    G=a.reshape(-1,rows,2,3); mid=G.mean(2); r=np.random.default_rng(seed); lead=r.choice(len(G),max(1,len(G)//size),False); near=lead[cKDTree(mid[lead,0]).query(mid[:,0])[1]]
    f=np.linspace(0,1,rows)[None,:,None]**1.3*r.uniform(.4,1,(len(G),1,1))*hold; return (G+((mid[near]-mid)*f)[:,:,None]).reshape(-1,3)
def grow(skin_shape,all_shape,sets,cut,tones,cap=None,extra=None):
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
        hs=cap(Pn)&used; hf=[f for f in F if all(hs[list(f)])]; ids=np.unique(np.concatenate([np.array(f) for f in hf])); ix={int(i):k for k,i in enumerate(ids)}; add(Pn[ids]+N[ids]*.0012,[tuple(ix[i] for i in f) for f in hf],np.c_[(np.arctan2(Pn[ids,0],Pn[ids,1]-.02)*3)%1*.22+.01,np.full(len(ids),.06)],ids)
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
    for g,(b,t) in enumerate(tones): x0,x1=g*S//4,(g+1)*S//4; f=np.linspace(1,0,S)[:,None,None]; c[:,x0:x1]=(np.array(b)*(1-f)+np.array(t)*f)*(r.uniform(.6,1.3,(1,x1-x0,1)))
    save(WHO.title()+'_Hair',c,np.zeros((S,S)),np.full((S,S),.85),1)
