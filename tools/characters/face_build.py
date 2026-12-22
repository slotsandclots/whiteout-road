"""Reshapes the face FBX on every LOD, trims what the shirt hides, adds hair strands as one more material slot. Saves work/face.blend"""
from parts import *
import face_sculpt as fs
reset(); lods=int(sys.argv[1]) if len(sys.argv)>1 else 1
bpy.ops.import_scene.fbx(filepath=SRC+'walt_face.fbx'); arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
sh=np.load(WORK+'body.npz'); nshirt=9181; SP=V[:nshirt]; ST=T[(T<nshirt).all(1)]; from mathutils.bvhtree import BVHTree
bv=BVHTree.FromPolygons([tuple(p) for p in SP],[tuple(int(i) for i in t) for t in ST])
def hidden(q):
    x=abs(q[0]); z=q[2]; return z<1.462 or (z<1.545 and q[1]>-.005) or (z<1.535 and x>.052) or (z<1.505 and x>.030) or (z<1.487 and x>.020)
for l in range(8):
    o=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.endswith('LOD%d'%l))
    if l>=lods: bpy.data.objects.remove(o); continue
    if o.data.shape_keys: active(o); o.shape_key_clear()
    M=np.array(o.matrix_world); Mi=np.linalg.inv(M); P=coords(o)@M[:3,:3].T+M[:3,3]; mats=[m.name for m in o.data.materials]
    head=np.zeros(len(P),bool)
    for p in o.data.polygons:
        if any(k in mats[p.material_index] for k in('head_shader','eyeshell','eyelash','eyeEdge','cartilage','Head')): head[list(p.vertices)]=True
    Q=np.where(head[:,None],fs.sculpt(P),P)
    o.data.vertices.foreach_set('co',((Q-M[:3,3])@Mi[:3,:3].T).ravel())
    bm=bmesh.new(); bm.from_mesh(o.data); dead=[v for v in bm.verts if head[v.index] and hidden(Q[v.index])]; bmesh.ops.delete(bm,geom=dead,context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
    if l>3: continue
    k=1/(1,1.8,4,8)[l]; wd=(.00062,.0009,.0016,.0026)[l]; Pn=coords(o)@M[:3,:3].T+M[:3,3]; F=[tuple(p.vertices) for p in o.data.polygons if 'head_shader' in mats[p.material_index]]; N=normals(Pn,F); used=np.zeros(len(Pn),bool); used[np.unique(np.concatenate([np.array(f) for f in F]))]=True
    X=np.abs(Pn[:,0]); y,z=Pn[:,1],Pn[:,2]; fr=used&(y<-.085)
    sides=fr&(X<.037)&(z<1.6445-.12*X)&(z>1.6265-.10*X); br=fr&(X>.013)&(X<.058)&(np.abs(z-(1.7135+.10*(X-.013)-3.6*np.clip(X-.036,0,1)**2*4))<.0042)
    hr=used&(N[:,1]*0+1>0)&(z<1.742)&(((y>.022)&(z>1.600-.10*np.clip(y-.02,0,1))&(X<.095))|((y<=.022)&(y>-.036)&(X>.066)&(X<.080)&(z>1.655+.55*np.clip(-y-.02,0,1))))
    hr&=~((X>.074)&(y<.034)); hr&=(y>.020)|((y<-.012)&(X<.074)); st=fr&(z<1.62)&(z>1.572)&(X<.07)&~((X<.03)&(np.abs(z-1.617)<.008))|used&(y<-.02)&(y>-.09)&(X>.045)&(z<1.645)&(z>1.585)
    sx=lambda p:np.sign(p[0]) if abs(p[0])>.001 else 1
    sets=[(sides,int(3600*k),lambda p:.0125+.013*min(abs(p[0])/.034,1)-.25*max(0,1.632-p[2]),lambda p,n:(sx(p)*(.06+34*abs(p[0])),-.35,-.95),11,wd*.72,.42,2.4),
          (br,int(800*k),lambda p:.0095,lambda p,n:(sx(p)*1.,0,.30-14*max(0,abs(p[0])-.03)),12,wd*.55,.10,.2),
          (hr,int(4200*k),lambda p:.013,lambda p,n:(0,.75,-.9),13,wd*.95,.22,.5),(st,int(1500*k),lambda p:.0022,lambda p,n:(0,-.2,-1),14,wd*.38,.5,0)]
    HP,HF,HU,HR,nn=[],[],[],[],len(o.data.vertices)
    for g,(ms,n,L,d,sd,w_,lf,gv) in enumerate(sets):
        a,b,u,r=fs.strands(Pn,N,None,ms,n,L,d,sd+l*20,w_,4 if l<2 and g<3 else 2,lf,gravity=gv); u=np.c_[u[:,0]*.23+.25*g+.01,u[:,1]]
        b=[tuple(x+nn for x in f) for f in b]; HP.append(a);HF+=b;HU.append(u);HR.append(r);nn+=len(a); 
        if l==0: print('hair set',g,int(ms.sum()),len(b)*2)
    HP=np.vstack(HP);HU=np.vstack(HU);HR=np.concatenate(HR); h=obj('hair',(HP-M[:3,3])@Mi[:3,:3].T,[tuple(x-len(o.data.vertices) for x in f) for f in HF]); lay=h.data.uv_layers.new(name=o.data.uv_layers[0].name)
    lay.data.foreach_set('uv',HU[np.concatenate([np.array(f)-len(o.data.vertices) for f in HF])].astype(np.float32).ravel()); hm=bpy.data.materials.get('M_Walt_Hair') or bpy.data.materials.new('M_Walt_Hair'); h.data.materials.append(hm); h.data.polygons.foreach_set('use_smooth',[1]*len(h.data.polygons))
    names=[g.name for g in o.vertex_groups]; gs={}; 
    for q,r in enumerate(HR):
        for g in o.data.vertices[int(r)].groups: gs.setdefault((names[g.group],round(g.weight,4)),[]).append(q)
    for nme in names: h.vertex_groups.new(name=nme)
    for (nme,w_),ids in gs.items(): h.vertex_groups[nme].add(ids,w_,'REPLACE')
    nm=o.name; h.matrix_world=o.matrix_world; active(o); h.select_set(True); bpy.ops.object.join(); print(nm,len(o.data.vertices),sum(len(p.vertices)-2 for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=WORK+'face%d.blend'%lods)
S=128; r=np.random.default_rng(3); c=np.zeros((S,S,3))
for g,(b,t) in enumerate((((.13,.120,.108),(.36,.345,.325)),((.085,.075,.065),(.22,.205,.19)),((.10,.094,.088),(.25,.245,.24)),((.16,.15,.14),(.30,.29,.28)))):
    x0,x1=g*S//4,(g+1)*S//4; f=np.linspace(1,0,S)[:,None,None]; c[:,x0:x1]=(np.array(b)*(1-f)+np.array(t)*f)*(r.uniform(.72,1.15,(1,x1-x0,1)))
save('Walt_Hair',c,np.zeros((S,S)),np.full((S,S),.8),1)
