from garment import *
import time; t0=time.time(); reset()
leg=(V[:,2]<1.09)&(V[:,2]>.06)&(np.abs(V[:,0])<.26); own=np.isin(np.arange(len(V)),np.arange(len(V)))
wn=W[:,[i for i,b in enumerate(BN) if b.startswith(('thigh','calf','pelvis','spine_01'))]].sum(1)>.4
tk=(leg&wn)[T].all(1); pts=sample(V,T[tk])
def offs(G):
    x,zz=np.abs(G[...,0]),G[...,2]; o=np.where(zz>.98,.011,np.where(zz>.85,.013,.017)); o=np.where((x<.07)&(zz>.55),.010,o); return np.where(zz<.30,.016+.012*(1-zz/.30),o)
P,F=shell(pts,(-.34,-.34,-.02),(.34,.26,1.16),.007,offs,None,1.0,True)
o=obj('p',P,F); active(o)
bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=9500,use_preserve_boundary=False,use_mesh_symmetry=False,smooth_normals=False)
bm=bmesh.new(); bm.from_mesh(o.data)
for co,no in(((0,0,1.075),(0,0,1)),((0,0,.055),(0,0,-1))): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True,dist=.003)
bmesh.ops.connect_verts_concave(bm,faces=bm.faces[:]); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(o.data); bm.free()
A=coords(o); assert len(A)<15000,len(A); wj=smooth_weights(A,24,.02,cKDTree(V[wn]),W[wn]); E_=np.array([tuple(e.vertices) for e in o.data.edges]); el=np.linalg.norm(A[E_[:,0]]-A[E_[:,1]],axis=1); print('edges',el.min(),el.max()); print('box',A.min(0),A.max(0),'quads',len(A),round(time.time()-t0,1))
bt=np.load(ROOT+'work/part_boots.npz'); 
ck=(z:=V[:,2])[T].max(1)<1.13; ck&=(np.abs(V[T][:,:,0])<.27).all(1)
CP,CF=shell(np.vstack([sample(V,T[ck&(V[T][:,:,2].min(1)>.10)]),bt['P']]),(-.32,-.36,-.06),(.32,.26,1.18),.008,lambda G:np.full(G.shape[:3],.010),None,.7,True)
CP=CP-__import__('parts').normals(CP,[tuple(f) for f in CF])*.006
c=obj('col',CP,CF)
from mathutils.bvhtree import BVHTree
bv=BVHTree.FromPolygons([tuple(p) for p in CP],[tuple(int(i) for i in f) for f in CF]); npush=0
for it in range(3):
    for i in range(len(A)):
        q,n,_,d=bv.find_nearest(Vector(A[i])); sd=(Vector(A[i])-q).dot(n)
        if sd<.0045: A[i]=np.array(q+n*.0045); npush+=1
from parts import lap
A=lap(A,[tuple(p.vertices) for p in o.data.polygons],6,.5)[0]; print('pushed',npush); o.data.vertices.foreach_set('co',A.ravel()); o.data.update()
c.modifiers.new('c','COLLISION'); c.collision.thickness_outer=.002; c.collision.thickness_inner=.015; c.collision.cloth_friction=10
pin=np.clip((A[:,2]-1.02)/.03,0,1); vg=o.vertex_groups.new(name='pin'); [vg.add([int(i)],float(pin[i]),'REPLACE') for i in np.nonzero(pin>0)[0]]
sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,30
m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=6; s.mass=.45; s.tension_stiffness=15; s.compression_stiffness=15; s.shear_stiffness=5; s.tension_damping=8; s.compression_damping=8; s.shear_damping=8; s.bending_stiffness=1.8; s.bending_model='ANGULAR'; s.air_damping=3; s.shrink_min=-.03; s.vertex_group_mass='pin'; s.pin_stiffness=1
m.collision_settings.collision_quality=3; m.collision_settings.distance_min=.003; m.collision_settings.use_self_collision=False; m.collision_settings.impulse_clamp=.8; m.point_cache.frame_end=40
for fr in range(1,31):
    sc.frame_set(fr); mv=np.abs(evaluated(o)-A).max()
    if fr%5==0: print(fr,round(float(mv),3),round(time.time()-t0,1),flush=True)
    assert mv<.4,('exploded at',fr,mv, A[np.abs(evaluated(o)-A).max(1).argsort()[-5:]])
R=evaluated(o); print('sim',round(time.time()-t0,1),R.min(0),R.max(0),np.abs(R-A).max())
np.savez_compressed(ROOT+'work/pants_sim.npz',A=A,R=R,F=np.array([tuple(p.vertices)+((p.vertices[-1],) if len(p.vertices)==3 else ()) for p in o.data.polygons]),wj=wj)
