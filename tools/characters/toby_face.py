"""Toby, 15: a younger face shaped from the pack's one (same change on every part, so eyes and teeth stay in place), and his own messy hair. Saves work/face.blend"""
from parts import *
from face_sculpt import tools,strands
from hair import flow
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def young(P):
    P=P.copy()
    # shorter lower face: everything under the nose moves up, and fades out down the neck
    f=sm((1.664-P[:,2])/.070)*sm((P[:,2]-1.490)/.070); P[:,2]+=.0175*f*sm((-.005-P[:,1])/.05)
    c=np.array([.0350,-.0960,1.6975]); s=np.where(P[:,0]>=0,1,-1.); q=np.c_[np.abs(P[:,0]),P[:,1:]]-c; w=np.exp(-(np.linalg.norm(q/[.027,.026,.022],axis=1))**2.6)[:,None]; P+=w*q*.075*np.c_[s,np.ones((len(P),2))]    # larger eyes, ball and lids together
    return P
def skin_only(P):
    D,X,push,scale,groove=tools(P)
    scale((0,-.128,1.657),(.018,.020,.015),(.72,.74,.80)); push((0,-.137,1.657),(.012,.013,.010),(0,.0038,.0036)); push((0,-.122,1.684),(.009,.013,.013),(0,.0028,0))      # small, short nose
    push((.030,-.114,1.720),(.024,.016,.012),(0,.0024,.0020)); push((0,-.118,1.713),(.014,.014,.012),(0,.0016,0)); push((0,-.105,1.745),(.040,.020,.020),(0,-.0022,0))         # flat brow, round forehead
    push((.046,-.086,1.652),(.021,.024,.020),(.0058,-.0066,0)); push((.046,-.086,1.630),(.022,.024,.022),(.0050,-.0058,0)); push((.056,-.066,1.622),(.020,.028,.022),(.0040,-.0020,0))                                                     # full cheeks
    push((.056,-.058,1.612),(.022,.030,.020),(-.0042,0,.0020)); push((0,-.112,1.597),(.020,.018,.013),(0,.0034,.0010))    # narrow jaw, small chin
    scale((0,-.118,1.6350),(.026,.016,.013),(.86,1,1.10)); push((0,-.121,1.634),(.018,.012,.008),(0,-.0012,0))                      # a smaller, softer mouth
    push((.030,-.100,1.676),(.015,.014,.008),(0,-.0020,0)); push((.050,-.085,1.668),(.016,.016,.012),(.0012,-.0018,0))                                                                 # no hollows under the eyes
    push((.028,-.106,1.645),(.012,.012,.016),(0,-.0020,0)); push((.032,-.098,1.622),(.012,.012,.012),(0,-.0022,0))                                                                    # no fold from nose to mouth
    n=sm((1.585-P[:,2])/.03)*sm((P[:,2]-1.44)/.05); D[:,0]-=.14*P[:,0]*n; D[:,1]-=.14*(P[:,1]+.005)*n; push((0,-.060,1.546),(.014,.02,.014),(0,.0030,0))                          # thin neck, no Adam's apple
    return P+D
def soft(P,Q,F,used):
    """evens out how neighbouring points move, so the change of shape leaves no folds"""
    from scipy.sparse import csr_matrix,diags
    e=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); A=csr_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(P),)*2); A.data[:]=1; A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A; D=Q-P; lid=np.exp(-(np.linalg.norm((np.c_[np.abs(P[:,0]),P[:,1:]]-[.035,-.096,1.6975])/[.024,.03,.013],axis=1))**4)[:,None]
    for _ in range(10): D=np.where(used[:,None],D*(.4+.6*lid)+.6*(1-lid)*(A@D),D)
    return P+D
def lines(P,F,used,n=6,k=.55):
    """a boy's skin has no folds: smooths the shape itself round mouth, cheeks and brow, but not lids, lips and ears"""
    from scipy.sparse import csr_matrix,diags
    e=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); A=csr_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(P),)*2); A.data[:]=1; A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    X,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; g=lambda c,r:np.exp(-(((X-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2))
    w=np.clip(g((.036,-.095,1.645),(.016,.03,.028))+g((.058,-.07,1.635),(.022,.04,.035))+g((0,-.115,1.735),(.05,.03,.020)),0,1)*(1-np.clip(1.4*g((0,-.115,1.637),(.027,.03,.011)),0,1))*used*(z>1.58)*(y<-.03); w=(w*k)[:,None]; Q=P.copy()
    for _ in range(n): Q=Q+w*(A@Q-Q); 
    return Q
def whole(P,F,mats,idx):
    head=np.zeros(len(P),bool); used=np.zeros(len(P),bool); FS=[]
    for f,i in zip(F,idx):
        if any(k in mats[i] for k in('head_shader','eyeshell','eyelash','eyeEdge','cartilage','Head')): head[list(f)]=True
        if 'head_shader' in mats[i]: used[list(f)]=True; FS.append(f)
    Q=young(P); Q=np.where(head[:,None],skin_only(Q),Q); return lines(soft(P,Q,FS,used),FS,used)
def hair_dir(p,n):
    d=np.array([.35*math.sin(p[0]*60+p[1]*40),-1.0,.10]); return d+.35*np.array([p[0]*6,0,0])          # combed forward, a little tousled
def clump(a,rows,seed,size=8):
    """pulls the tips of neighbouring strands together into locks"""
    G=a.reshape(-1,rows,2,3); mid=G.mean(2); r=np.random.default_rng(seed); lead=r.choice(len(G),len(G)//size,False); near=lead[cKDTree(mid[lead,0]).query(mid[:,0])[1]]
    f=np.linspace(0,1,rows)[None,:,None]**1.3*r.uniform(.3,.7,(len(G),1,1)); return (G+((mid[near]-mid)*f)[:,:,None]).reshape(-1,3)
if __name__=='__main__':
    reset(); bpy.ops.import_scene.fbx(filepath=SRC+'m_005_nrw_FaceMesh.fbx')
    for o in [x for x in bpy.data.objects if x.type=='MESH' and not x.name.endswith('LOD0')]: bpy.data.objects.remove(o)
    o=next(x for x in bpy.data.objects if x.type=='MESH'); active(o)
    if o.data.shape_keys: o.shape_key_clear()
    M=np.array(o.matrix_world); Mi=np.linalg.inv(M); P=coords(o)@M[:3,:3].T+M[:3,3]; mats=[m.name for m in o.data.materials]; head=np.zeros(len(P),bool)
    for p in o.data.polygons:
        if any(k in mats[p.material_index] for k in('head_shader','eyeshell','eyelash','eyeEdge','cartilage','Head')): head[list(p.vertices)]=True
    Q=whole(P,[tuple(p.vertices) for p in o.data.polygons],mats,[p.material_index for p in o.data.polygons]); o.data.vertices.foreach_set('co',((Q-M[:3,3])@Mi[:3,:3].T).ravel())
    bm=bmesh.new(); bm.from_mesh(o.data); x=np.abs(Q[:,0]); dead=[v for v in bm.verts if head[v.index] and (Q[v.index,2]<1.452 or (Q[v.index,2]<1.49 and x[v.index]>.075))]; bmesh.ops.delete(bm,geom=dead,context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
    Pn=coords(o)@M[:3,:3].T+M[:3,3]; F=[tuple(p.vertices) for p in o.data.polygons if 'head_shader' in mats[p.material_index]]; N=normals(Pn,F); used=np.zeros(len(Pn),bool); used[np.unique(np.concatenate([np.array(f) for f in F]))]=True
    X,y,z=np.abs(Pn[:,0]),Pn[:,1],Pn[:,2]
    line=np.interp(y,[-.115,-.095,-.070,-.045,-.022,.000,.020,.040,.075],[1.758,1.760,1.752,1.722,1.672,1.690,1.690,1.645,1.630]); ear=(X>.080)&(y>-.03)&(y<.03)&(z<1.712)      # hairline
    hs=used&(z>line)&~ear; top=hs&(z>1.735); low=hs&(z<=1.735); brow=used&(y<-.085)&(X>.014)&(X<.055)&(np.abs(z-(1.7165+.13*(X-.014)-12*np.clip(X-.036,0,1)**2))<.0023)
    sx=lambda p:np.sign(p[0]) if abs(p[0])>.001 else 1
    crown=hs&(np.hypot(Pn[:,0]-.012,y-.040)<.042)&(z>1.76)
    sets=[]        # the brows are painted hair by hair in toby_skin.py
    K=np.array([.012,.046,1.800]); lift=lambda q:np.where(line_ok,.0008+.0062*np.clip((q[:,2]-1.728)/.034,0,1),0)[:,None]; line_ok=hs; PH=Pn+N*lift(Pn)
    def goal(p,n):
        d=p-K; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6; fr=np.clip((-p[:,1]-.01)/.07,0,1); d=d*[1,1,.8]; d[:,1]-=.55*fr; d[:,0]+=.75*fr; d[:,2]-=.5*np.clip((1.735-p[:,2])/.03,0,1); return d
    in_ear=lambda p:(np.abs(p[:,0])>.071)&(p[:,1]>-.030)&(p[:,1]<.036)&(p[:,2]<1.713); jit=lambda p,s:np.random.default_rng(len(p)).normal(0,s,len(p))
    end=lambda p:((p[:,2]<1.7425+.010*np.sin(p[:,0]*55+1)+jit(p,.0065))&(p[:,1]<-.070))|in_ear(p); side=lambda p:in_ear(p)|(p[:,2]<np.interp(p[:,1],[-.07,-.045,-.022,0,.02,.04,.075],[1.735,1.708,1.680,1.690,1.690,1.640,1.625])+jit(p,.004))
    laid=[flow(PH,N,top,7200,goal,5,.0125,.0018,21,(.0008,.0060),end,.24,True,(.55,1.2)),flow(PH,N,top&(y<.02),2600,goal,5,.0135,.0014,25,(.0020,.0085),end,.36,True,(.5,1.3)),flow(PH,N,low&~in_ear(Pn),7000,goal,3,.0052,.0012,22,(.0003,.0020),side,.22,True,(.5,1.2))]
    HP,HF,HU,HR,nn=[],[],[],[],len(o.data.vertices); n0=nn
    # a thin under-layer so no scalp shows between the locks
    inner=hs&(z>line+.010)&~in_ear(Pn); hf=[f for f in F if all(inner[list(f)])]; ids=np.unique(np.concatenate([np.array(f) for f in hf])); ix={int(i):k for k,i in enumerate(ids)}; HP.append(Pn[ids]+N[ids]*np.maximum(.0006,lift(Pn)[ids])); HF+=[tuple(ix[i]+nn for i in f) for f in hf]; HU.append(np.c_[(np.arctan2(Pn[ids,0],Pn[ids,1]-.02)*3)%1*.22+.01,np.full(len(ids),.04)]); HR.append(ids); nn+=len(ids)
    for ms,n,L,d,sd,w_,lf,gv,cu in sets:
        a,b,u,r=strands(Pn,N,None,ms,n,L,d,sd,w_,3,lf,cu,gv); HF+=[tuple(x+nn for x in f) for f in b]; HP.append(a); HU.append(np.c_[u[:,0]*.23+.51,u[:,1]]); HR.append(r); nn+=len(a)
    for a,b,u,r in laid: HF+=[tuple(x+nn for x in f) for f in b]; HP.append(a); HU.append(np.c_[u[:,0]*.23+.01,u[:,1]]); HR.append(r); nn+=len(a); print('hair',len(b)*2)
    HP=np.vstack(HP);HU=np.vstack(HU);HR=np.concatenate(HR); h=obj('hair',(HP-M[:3,3])@Mi[:3,:3].T,[tuple(x-n0 for x in f) for f in HF]); lay=h.data.uv_layers.new(name=o.data.uv_layers[0].name); lay.data.foreach_set('uv',HU[np.concatenate([np.array(f)-n0 for f in HF])].astype(np.float32).ravel())
    h.data.materials.append(bpy.data.materials.new('M_Toby_Hair')); h.data.polygons.foreach_set('use_smooth',[1]*len(h.data.polygons)); names=[g.name for g in o.vertex_groups]; gs={}
    for q,r in enumerate(HR):
        for g in o.data.vertices[int(r)].groups: gs.setdefault((names[g.group],round(g.weight,3)),[]).append(q)
    for nme in names: h.vertex_groups.new(name=nme)
    for (nme,w_),i in gs.items(): h.vertex_groups[nme].add(i,w_,'REPLACE')
    h.matrix_world=o.matrix_world; active(o); h.select_set(True); bpy.ops.object.join(); bpy.ops.wm.save_as_mainfile(filepath=WORK+'face1.blend')
    S=128; r=np.random.default_rng(3); c=np.zeros((S,S,3))
    for g,(b,t) in enumerate((((.030,.017,.009),(.115,.066,.034)),((.026,.015,.008),(.085,.050,.026)),((.045,.026,.014),(.10,.06,.034)),((.03,.017,.009),(.1,.06,.03)))):
        x0,x1=g*S//4,(g+1)*S//4; f=np.linspace(1,0,S)[:,None,None]; c[:,x0:x1]=(np.array(b)*(1-f)+np.array(t)*f)*(r.uniform(.45,1.45,(1,x1-x0,1)))
    save('Toby_Hair',c,np.zeros((S,S)),np.full((S,S),.85),1)
