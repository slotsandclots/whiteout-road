from garment import *
import time; t0=time.time(); reset()
z=V[:,2]; keep=(np.abs(V[:,0])<.5)&(z>.78)&(z<1.60)
hands=np.isin(W.argmax(1),[bi('hand_l'),bi('hand_r')])|(W[:,[i for i,b in enumerate(BN) if b in('head','neck_02')]].sum(1)>.5)
tk=(keep&~hands)[T].all(1); pts=sample(V,T[tk])
def offs(G):
    x,y,zz=np.abs(G[...,0]),G[...,1],G[...,2]
    o=np.full(x.shape,.036); o=np.where(zz>1.36,.036-(zz-1.36)*.16,o).clip(.010)   # close on the shoulders
    fore=(x>.33); o=np.where(x>.22,np.minimum(o,.026),o); o=np.where((x>.15)&(x<.32)&(zz<1.41),o-.013*np.clip(np.minimum((x-.15)/.04,(.32-x)/.04),0,1),o); o=np.where(fore,.026-(x-.33)*.06,o); return o
def hang(d,G,h):
    d=d.copy(); tor=(np.abs(G[:,:,0,0])<.23)
    for k in range(d.shape[2]-2,-1,-1):
        if G[0,0,k,2]<1.36: d[:,:,k]=np.where(tor,np.minimum(d[:,:,k],d[:,:,k+1]+h*.16),d[:,:,k])
    return d
P,F=shell(pts,(-.62,-.40,.74),(.62,.32,1.66),.008,offs,hang,1.2)
o=obj('jacket',P,F); bm=bmesh.new(); bm.from_mesh(o.data)
def cut(co,no,sel=None,clear=True):
    """removes what lies on the side the normal points to, among sel faces"""
    fs=[f for f in bm.faces if sel is None or sel(f.calc_center_median())]
    g=set(fs)|{e for f in fs for e in f.edges}|{v for f in fs for v in f.verts}
    bmesh.ops.bisect_plane(bm,geom=list(g),plane_co=co,plane_no=no)
    if clear:
        n=Vector(no); c=Vector(co)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if (sel is None or sel(f.calc_center_median())) and (f.calc_center_median()-c).dot(n)>0],context='FACES')
cut((0,0,.90),(0,0,-1),lambda c:abs(c.x)<.32)
cut((0,.03,1.572),(0,-.42,1),lambda c:abs(c.x)<.15 and c.z>1.42)
for s in(1,-1):
    e,w=B[bi('lowerarm_l')][:3,3],B[bi('hand_l')][:3,3]; e=e*[s,1,1]; w=w*[s,1,1]; dr=(w-e)/np.linalg.norm(w-e)
    cut(tuple(e+(w-e)*.93),tuple(dr),lambda c:c.x*s>.34)
# front opening, wider at the hem
f=lambda c:c.y<-.02 and abs(c.x)<.12
wt,wb=.030,.062
for s in(1,-1):
    n=Vector((s*(1.5-.9),0,(wb-wt))).normalized(); cut((s*wb,0,.90),tuple(n),lambda c:c.y<-.02 and abs(c.x)<.14,False)
bmesh.ops.delete(bm,geom=[q for q in bm.faces if q.calc_center_median().y<-.02 and abs(q.calc_center_median().x)<wb+(wt-wb)*(q.calc_center_median().z-.9)/.6],context='FACES')
# largest piece only
bm.faces.ensure_lookup_table(); seen=set(); best=[]
for q in bm.faces:
    if q in seen: continue
    st=[q]; seen.add(q); comp=[]
    while st:
        a=st.pop(); comp.append(a)
        for e in a.edges:
            for b in e.link_faces:
                if b not in seen: seen.add(b); st.append(b)
    if len(comp)>len(best): best=comp
bk=set(best); bmesh.ops.delete(bm,geom=[q for q in bm.faces if q not in bk],context='FACES')
bmesh.ops.dissolve_degenerate(bm,dist=.0015,edges=bm.edges[:]); bm.to_mesh(o.data); bm.free(); active(o)
bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=9000,use_preserve_boundary=True,use_mesh_symmetry=False,smooth_normals=False)
print('quads',len(o.data.vertices),len(o.data.polygons),round(time.time()-t0,1))
A=coords(o)
wj=smooth_weights(A); arms=pose({'upperarm_l':((0,1,0),28),'upperarm_r':((0,1,0),-28),'lowerarm_l':((0,1,0),-4),'lowerarm_r':((0,1,0),4)})
# collider: a light closed skin over the dressed body
ck=(z[T]>.70).all(1)&(np.abs(V[T][:,:,0])<.62).all(1)
CP,CF=shell(sample(V,T[ck]),(-.66,-.36,.66),(.66,.28,1.86),.009,lambda G:np.full(G.shape[:3],.008),None,.6)
c=obj('col',CP,CF); c.shape_key_add(name='Basis'); k=c.shape_key_add(name='down'); Q=skin(CP,smooth_weights(CP,16,.02),arms); k.data.foreach_set('co',Q.ravel())
# the yoke rests on the shoulders and is held there, everything below hangs free
pin=np.clip((A[:,2]-1.455)/.05,0,1)*np.clip((.17-np.abs(A[:,0]))/.05,0,1)*np.where(A[:,1]<-.05,.0,1.)
vg=o.vertex_groups.new(name='pin'); [vg.add([int(i)],float(pin[i]),'REPLACE') for i in np.nonzero(pin>0)[0]]
sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,55
k.value=0; k.keyframe_insert('value',frame=3); k.value=1; k.keyframe_insert('value',frame=22)
m=c.modifiers.new('c','COLLISION'); c.collision.thickness_outer=.003; c.collision.thickness_inner=.02; c.collision.cloth_friction=12
m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=6; s.mass=.45; s.tension_stiffness=25; s.compression_stiffness=25; s.shear_stiffness=8; s.bending_stiffness=1.6; s.bending_model='ANGULAR'; s.air_damping=2; s.tension_damping=8;s.compression_damping=8; s.shrink_min=-.03; s.vertex_group_mass='pin'; s.pin_stiffness=6
m.collision_settings.collision_quality=3; m.collision_settings.distance_min=.004; m.collision_settings.use_self_collision=True; m.collision_settings.self_distance_min=.004
m.point_cache.frame_end=55
for fr in range(1,56): sc.frame_set(fr)
R=evaluated(o); print('sim',round(time.time()-t0,1),R.min(0),R.max(0), 'max move',np.abs(R-A).max())
polys=[tuple(p.vertices) for p in o.data.polygons]
np.savez_compressed(ROOT+'work/jacket_sim.npz',A=A,R=R,F=np.array([p if len(p)==4 else p+(p[-1],) for p in polys]),wj=wj,arms=arms,Q=skin(V,smooth_weights(V,12,.02),arms))
