"""Toby, 15: a younger face shaped from the pack's one (same change on every part, so eyes and teeth stay in place), and his own messy hair. Saves work/face.blend"""
from parts import *
from face_sculpt import tools,strands
from hair import flow
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def young(P):
    P=P.copy()
    # shorter lower face: everything under the nose moves up, and fades out down the neck
    f=sm((1.660-P[:,2])/.062)*sm((P[:,2]-1.500)/.060); P[:,2]+=.0195*f*sm((-.005-P[:,1])/.05)
    c=np.array([.0350,-.0960,1.6975]); s=np.where(P[:,0]>=0,1,-1.); q=np.c_[np.abs(P[:,0]),P[:,1:]]-c; w=np.exp(-(np.linalg.norm(q/[.021,.022,.017],axis=1))**4)[:,None]; P+=w*q*.185*np.c_[s,np.ones((len(P),2))]    # larger eyes, ball and lids together
    return P
def skin_only(P):
    D,X,push,scale,groove=tools(P)
    scale((0,-.128,1.657),(.017,.018,.013),(.66,.68,.76)); push((0,-.137,1.657),(.011,.012,.009),(0,.0042,.0038)); push((0,-.122,1.684),(.008,.012,.012),(0,.0032,0))      # small, short nose
    push((.030,-.114,1.717),(.022,.014,.008),(0,.0032,.0012)); push((0,-.118,1.713),(.012,.012,.010),(0,.0018,0)); push((0,-.105,1.745),(.040,.020,.020),(0,-.0022,0))         # flat brow, round forehead
    push((.046,-.086,1.647),(.017,.020,.016),(.0052,-.0056,-.0016)); push((.040,-.095,1.625),(.014,.016,.014),(.0050,-.0052,0))                                                     # full cheeks
    push((.056,-.058,1.612),(.018,.028,.018),(-.0090,0,.0030)); push((.034,-.092,1.597),(.015,.018,.012),(-.0010,.0010,.002)); push((0,-.112,1.597),(.016,.014,.011),(0,.0050,.002))    # narrow jaw, small chin
    scale((0,-.118,1.6225),(.018,.012,.0085),(.80,.96,.86)); push((0,-.121,1.618),(.022,.012,.012),(0,.0018,0)); push((.038,-.104,1.680),(.014,.010,.006),(0,-.0014,0))
    push((.030,-.100,1.676),(.013,.012,.006),(0,-.0024,0)); push((.050,-.085,1.668),(.014,.014,.010),(.0015,-.0022,0))                                                                 # no hollows under the eyes
    push((.024,-.108,1.640),(.007,.010,.016),(0,-.0024,0)); push((.030,-.098,1.612),(.010,.012,.012),(.0006,-.0022,0))                                                                    # no fold from nose to mouth
    push((.066,-.040,1.625),(.018,.030,.024),(-.0030,0,.0015)); push((.044,-.080,1.609),(.015,.020,.014),(.0022,-.0030,0)); push((.058,-.062,1.630),(.016,.024,.018),(.0052,-.0030,0)); push((.050,-.075,1.618),(.012,.018,.014),(.0022,-.0024,0)); push((0,-.112,1.597),(.026,.016,.012),(0,-.0022,.0010)); push((.025,-.108,1.630),(.009,.010,.007),(-.0010,-.0010,-.0014)); push((0,-.112,1.632),(.012,.010,.008),(0,-.0010,0))      # soft round jaw, short chin, open eyes
    n=sm((1.585-P[:,2])/.03)*sm((P[:,2]-1.44)/.05); D[:,0]-=.17*P[:,0]*n; D[:,1]-=.17*(P[:,1]+.005)*n; push((0,-.060,1.546),(.014,.02,.014),(0,.0030,0))                          # thin neck, no Adam's apple
    return P+D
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
    Q=young(P); Q=np.where(head[:,None],skin_only(Q),Q); o.data.vertices.foreach_set('co',((Q-M[:3,3])@Mi[:3,:3].T).ravel())
    bm=bmesh.new(); bm.from_mesh(o.data); x=np.abs(Q[:,0]); dead=[v for v in bm.verts if head[v.index] and (Q[v.index,2]<1.452 or (Q[v.index,2]<1.49 and x[v.index]>.075))]; bmesh.ops.delete(bm,geom=dead,context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
    Pn=coords(o)@M[:3,:3].T+M[:3,3]; F=[tuple(p.vertices) for p in o.data.polygons if 'head_shader' in mats[p.material_index]]; N=normals(Pn,F); used=np.zeros(len(Pn),bool); used[np.unique(np.concatenate([np.array(f) for f in F]))]=True
    X,y,z=np.abs(Pn[:,0]),Pn[:,1],Pn[:,2]
    line=np.interp(y,[-.115,-.095,-.070,-.045,-.022,.000,.020,.040,.075],[1.758,1.760,1.752,1.722,1.672,1.690,1.690,1.645,1.630]); ear=(X>.080)&(y>-.03)&(y<.03)&(z<1.712)      # hairline
    hs=used&(z>line)&~ear; top=hs&(z>1.735); low=hs&(z<=1.735); brow=used&(y<-.085)&(X>.014)&(X<.055)&(np.abs(z-(1.7165+.13*(X-.014)-12*np.clip(X-.036,0,1)**2))<.0023)
    sx=lambda p:np.sign(p[0]) if abs(p[0])>.001 else 1
    crown=hs&(np.hypot(Pn[:,0]-.012,y-.040)<.042)&(z>1.76)
    sets=[(brow,300,lambda p:.0060,lambda p,n:(sx(p),0,.42-14*max(0,abs(p[0])-.034)),23,.0005,.16,.2,.0004)]
    K=np.array([.012,.046,1.800]); lift=lambda q:np.where(line_ok,.0015+.0085*np.clip((q[:,2]-1.725)/.030,0,1),0)[:,None]; line_ok=hs; PH=Pn+N*lift(Pn)
    def goal(p,n):
        d=p-K; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6; fr=np.clip((-p[:,1]-.01)/.07,0,1); d=d*[1,1,.8]; d[:,1]-=.55*fr; d[:,0]+=.75*fr; d[:,2]-=.5*np.clip((1.735-p[:,2])/.03,0,1); return d
    end=lambda p:(p[:,2]<1.7395+.009*np.sin(p[:,0]*55+1))&(p[:,1]<-.070)
    laid=[flow(PH,N,top,3700,goal,5,.0125,.0032,21,(.0015,.0085),end,.26),flow(PH,N,top&(y<.02),1000,goal,5,.0130,.0026,25,(.0040,.0120),end,.38),flow(PH,N,low&~((X>.070)&(y>-.034)&(y<.034)&(z<1.722)),2900,goal,3,.0052,.0022,22,(.0004,.0024),None,.22)]
    HP,HF,HU,HR,nn=[],[],[],[],len(o.data.vertices); n0=nn
    # a thin under-layer so no scalp shows between the locks
    hf=[f for f in F if all(hs[list(f)])]; ids=np.unique(np.concatenate([np.array(f) for f in hf])); ix={int(i):k for k,i in enumerate(ids)}; HP.append(Pn[ids]+N[ids]*np.maximum(.0006,lift(Pn)[ids])); HF+=[tuple(ix[i]+nn for i in f) for f in hf]; HU.append(np.c_[(np.arctan2(Pn[ids,0],Pn[ids,1]-.02)*3)%1*.22+.01,np.full(len(ids),.04)]); HR.append(ids); nn+=len(ids)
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
