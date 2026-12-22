"""Toby, 15: a younger face shaped from the pack's one (same change on every part, so eyes and teeth stay in place), and his own messy hair. Saves work/face.blend"""
from parts import *
from face_sculpt import tools,strands
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def young(P):
    P=P.copy()
    # shorter lower face: everything under the nose moves up, and fades out down the neck
    f=sm((1.660-P[:,2])/.062)*sm((P[:,2]-1.500)/.060); P[:,2]+=.0105*f*sm((-.005-P[:,1])/.05)
    c=np.array([.0350,-.0960,1.6975]); s=np.where(P[:,0]>=0,1,-1.); q=np.c_[np.abs(P[:,0]),P[:,1:]]-c; w=np.exp(-(np.linalg.norm(q/[.021,.022,.017],axis=1))**4)[:,None]; P+=w*q*.10*np.c_[s,np.ones((len(P),2))]    # larger eyes, ball and lids together
    return P
def skin_only(P):
    D,X,push,scale,groove=tools(P)
    scale((0,-.128,1.657),(.017,.018,.013),(.84,.84,.88)); push((0,-.137,1.657),(.011,.012,.009),(0,.0022,.0022)); push((0,-.122,1.684),(.008,.012,.012),(0,.0032,0))      # small, short nose
    push((.030,-.114,1.717),(.022,.014,.008),(0,.0032,.0012)); push((0,-.118,1.713),(.012,.012,.010),(0,.0018,0)); push((0,-.105,1.745),(.040,.020,.020),(0,-.0022,0))         # flat brow, round forehead
    push((.046,-.086,1.647),(.015,.018,.014),(.0024,-.0030,0)); push((.040,-.095,1.625),(.012,.014,.012),(.0016,-.0022,0))                                                     # full cheeks
    push((.056,-.058,1.612),(.018,.026,.016),(-.0062,0,.0015)); push((.034,-.092,1.597),(.014,.018,.010),(-.0030,.0012,.001)); push((0,-.112,1.597),(.013,.012,.009),(0,.0018,.001))    # narrow jaw, small chin
    scale((0,-.118,1.6225),(.018,.012,.0085),(.95,1.10,1.22)); push((.038,-.104,1.680),(.014,.010,.006),(0,-.0014,0))
    n=sm((1.585-P[:,2])/.03)*sm((P[:,2]-1.44)/.05); D[:,0]-=.09*P[:,0]*n; D[:,1]-=.07*(P[:,1]+.005)*n; push((0,-.060,1.546),(.014,.02,.014),(0,.0030,0))                          # thin neck, no Adam's apple
    return P+D
def hair_dir(p,n):
    c=np.array([.012,.040,1.800]); d=p-c; d[2]=0; r=np.linalg.norm(d)+1e-6; d/=r; sw=np.array([-d[1],d[0],0])*.45                    # whorl at the crown
    fr=max(0,-p[1]-.01)/.09; d=d+sw+np.array([.55*fr,-.35*fr,0]); return (d[0],d[1],-.25-1.1*min(1,max(0,1.775-p[2])/.05))
def clump(a,rows,seed,size=9):
    """pulls the tips of neighbouring strands together into locks"""
    G=a.reshape(-1,rows,2,3); mid=G.mean(2); r=np.random.default_rng(seed); lead=r.choice(len(G),len(G)//size,False); near=lead[cKDTree(mid[lead,0]).query(mid[:,0])[1]]
    f=np.linspace(0,1,rows)[None,:,None]**1.3*r.uniform(.45,.9,(len(G),1,1)); return (G+((mid[near]-mid)*f)[:,:,None]).reshape(-1,3)
if __name__=='__main__':
    reset(); bpy.ops.import_scene.fbx(filepath=SRC+'m_005_nrw_FaceMesh.fbx')
    for o in [x for x in bpy.data.objects if x.type=='MESH' and not x.name.endswith('LOD0')]: bpy.data.objects.remove(o)
    o=next(x for x in bpy.data.objects if x.type=='MESH'); active(o)
    if o.data.shape_keys: o.shape_key_clear()
    M=np.array(o.matrix_world); Mi=np.linalg.inv(M); P=coords(o)@M[:3,:3].T+M[:3,3]; mats=[m.name for m in o.data.materials]; head=np.zeros(len(P),bool)
    for p in o.data.polygons:
        if any(k in mats[p.material_index] for k in('head_shader','eyeshell','eyelash','eyeEdge','cartilage','Head')): head[list(p.vertices)]=True
    Q=young(P); Q=np.where(head[:,None],skin_only(Q),Q); o.data.vertices.foreach_set('co',((Q-M[:3,3])@Mi[:3,:3].T).ravel())
    bm=bmesh.new(); bm.from_mesh(o.data); x=np.abs(Q[:,0]); dead=[v for v in bm.verts if head[v.index] and (Q[v.index,2]<1.452 or (Q[v.index,2]<1.49 and x[v.index]>.075))]; bmesh.ops.delete(bm,geom=dead,context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
    Pn=coords(o)@M[:3,:3].T+M[:3,3]; F=[tuple(p.vertices) for p in o.data.polygons if 'head_shader' in mats[p.material_index]]; N=normals(Pn,F); used=np.zeros(len(Pn),bool); used[np.unique(np.concatenate([np.array(f) for f in F]))]=True
    X,y,z=np.abs(Pn[:,0]),Pn[:,1],Pn[:,2]
    line=np.interp(y,[-.115,-.095,-.070,-.045,-.022,.000,.020,.040,.075],[1.752,1.754,1.748,1.722,1.668,1.690,1.690,1.640,1.622]); ear=(X>.080)&(y>-.03)&(y<.03)&(z<1.712)      # hairline
    hs=used&(z>line)&~ear; top=hs&(z>1.735); low=hs&(z<=1.735); brow=used&(y<-.085)&(X>.014)&(X<.055)&(np.abs(z-(1.7165+.13*(X-.014)-12*np.clip(X-.036,0,1)**2))<.0034)
    sx=lambda p:np.sign(p[0]) if abs(p[0])>.001 else 1
    sets=[(top,2900,lambda p:.066-.012*max(0,p[1])/.08,hair_dir,21,.0029,.50,.60,.0022),(low,1700,lambda p:.036,lambda p,n:(0,.55 if p[1]>-.04 else .1,-1),22,.0021,.40,.5,.0022),(brow,420,lambda p:.0085,lambda p,n:(sx(p),0,.28-16*max(0,abs(p[0])-.032)),23,.0005,.45,.2,.0010),(top,800,lambda p:.050,hair_dir,24,.0013,.80,.45,.0040)]
    HP,HF,HU,HR,nn=[],[],[],[],len(o.data.vertices); n0=nn
    # a thin under-layer so no scalp shows between the locks
    hf=[f for f in F if all(hs[list(f)])]; ids=np.unique(np.concatenate([np.array(f) for f in hf])); ix={int(i):k for k,i in enumerate(ids)}; HP.append(Pn[ids]+N[ids]*.0022); HF+=[tuple(ix[i]+nn for i in f) for f in hf]; HU.append(np.c_[(np.arctan2(Pn[ids,0],Pn[ids,1]-.02)*3)%1*.22+.01,np.full(len(ids),.12)]); HR.append(ids); nn+=len(ids)
    for g,(ms,n,L,d,sd,w_,lf,gv,cu) in enumerate(sets):
        a,b,u,r=strands(Pn,N,None,ms,n,L,d,sd,w_,5 if g in(0,3) else 3,lf,cu,gv); u=np.c_[u[:,0]*.23+.25*(0 if g==3 else g)+.01,u[:,1]]
        if g!=2: a=clump(a,6 if g in(0,3) else 4,sd)
        HF+=[tuple(x+nn for x in f) for f in b]; HP.append(a); HU.append(u); HR.append(r); nn+=len(a); print('hair',g,int(ms.sum()),len(b)*2)
    HP=np.vstack(HP);HU=np.vstack(HU);HR=np.concatenate(HR); h=obj('hair',(HP-M[:3,3])@Mi[:3,:3].T,[tuple(x-n0 for x in f) for f in HF]); lay=h.data.uv_layers.new(name=o.data.uv_layers[0].name); lay.data.foreach_set('uv',HU[np.concatenate([np.array(f)-n0 for f in HF])].astype(np.float32).ravel())
    h.data.materials.append(bpy.data.materials.new('M_Toby_Hair')); h.data.polygons.foreach_set('use_smooth',[1]*len(h.data.polygons)); names=[g.name for g in o.vertex_groups]; gs={}
    for q,r in enumerate(HR):
        for g in o.data.vertices[int(r)].groups: gs.setdefault((names[g.group],round(g.weight,3)),[]).append(q)
    for nme in names: h.vertex_groups.new(name=nme)
    for (nme,w_),i in gs.items(): h.vertex_groups[nme].add(i,w_,'REPLACE')
    h.matrix_world=o.matrix_world; active(o); h.select_set(True); bpy.ops.object.join(); bpy.ops.wm.save_as_mainfile(filepath=WORK+'face1.blend')
    S=128; r=np.random.default_rng(3); c=np.zeros((S,S,3))
    for g,(b,t) in enumerate((((.030,.017,.009),(.115,.066,.034)),((.026,.015,.008),(.085,.050,.026)),((.045,.026,.014),(.10,.06,.034)),((.03,.017,.009),(.1,.06,.03)))):
        x0,x1=g*S//4,(g+1)*S//4; f=np.linspace(1,0,S)[:,None,None]; c[:,x0:x1]=(np.array(b)*(1-f)+np.array(t)*f)*(r.uniform(.55,1.35,(1,x1-x0,1)))
    save('Toby_Hair',c,np.zeros((S,S)),np.full((S,S),.62),1)
