"""Drapes a closed coat or jacket over one person: a loose shell of the asked length, hung from the shoulders with cloth simulation. Saves work/coat_sim.npz"""
from garment import *
import time; t0=time.time(); reset()
# hem: height of the lower edge; room: air at the chest; arm: air round the sleeve; flare: how fast it widens downwards; stiff: how much the cloth resists folding
COATS={'player':dict(hem=.715,room=.036,arm=.027,flare=.075,stiff=1.3,quads=9500,cuff=.945),'dale':dict(hem=.835,room=.034,arm=.026,flare=.02,stiff=1.5,quads=9500,cuff=.94),'mara':dict(hem=.660,room=.036,arm=.027,flare=.05,stiff=1.4,quads=9500,cuff=.95),
 'irene':dict(hem=.500,room=.028,arm=.021,flare=.07,stiff=1.2,quads=10500,cuff=.93),'vivian':dict(hem=.380,room=.024,arm=.017,flare=.09,stiff=1.0,quads=10500,cuff=.93)}
C_=COATS[WHO]; NS,NP=int(D['sizes'][0]),int(D['sizes'][1]); id_=np.arange(len(V)); z=V[:,2]
S_,E1,H_,NK=[B[bi(b)][:3,3] for b in('upperarm_l','lowerarm_l','hand_l','neck_01')]; sz,sx=S_[2],S_[0]
use=(id_<NS)|((id_<NS+NP)&(z>C_['hem']-.02)); tk=use[T].all(1)&(z[T].max(1)<NK[2]+.075); pts=sample(V,T[tk],.007)
def offs(G):
    x,zz=np.abs(G[...,0]),G[...,2]; r=C_['room']; o=np.where(zz>sz-.076,r-(zz-sz+.076)*.12,r).clip(.017); o=np.where(x>sx+.03,np.minimum(o,C_['arm']),o)
    return np.where((x>sx-.04)&(x<sx+.13)&(zz<sz-.026),(o-.012*np.clip(np.minimum((x-sx+.04)/.04,(sx+.13-x)/.04),0,1)).clip(.0135),o)
def hang(d,G,h):
    """below the chest the coat keeps its width and then widens, instead of following waist and legs"""
    d=d.copy(); carry=None; x=np.abs(G[:,:,0,0])
    for k in range(d.shape[2]-1,-1,-1):
        zz=G[0,0,k,2]
        if zz>sz-.076: carry=d[:,:,k].copy(); continue
        carry=np.minimum(d[:,:,k]+np.maximum(0,x-sx-.05)*3,carry-h*C_['flare']*np.clip((sz-.20-zz)/.12,0,1)); d[:,:,k]=np.minimum(d[:,:,k],carry+np.maximum(0,x-(sx-.005+.45*max(0,sz-.17-zz)))*.9)
    return d
P,F=shell(pts,(-.60,-.46,C_['hem']-.06),(.60,.40,NK[2]+.13),.009,offs,hang,.8,True); o=obj('coat',P,F); bm=bmesh.new(); bm.from_mesh(o.data)
def cut(co,no,sel):
    fs=[f for f in bm.faces if sel(f.calc_center_median())]; g=set(fs)|{e for f in fs for e in f.edges}|{v for f in fs for v in f.verts}; bmesh.ops.bisect_plane(bm,geom=list(g),plane_co=co,plane_no=no)
    n=Vector(no); c=Vector(co); bmesh.ops.delete(bm,geom=[f for f in bm.faces if sel(f.calc_center_median()) and (f.calc_center_median()-c).dot(n)>0],context='FACES')
cut((0,0,C_['hem']),(0,0,-1),lambda c:c.z<C_['hem']+.06 and abs(c.x)<.50); cut((0,NK[1]-.005,NK[2]-.012+(.016 if sx<.17 else 0)),(0,-.36,1),lambda c:abs(c.x)<sx*.86 and c.z>NK[2]-.11)
near_line=lambda p,a,b:np.linalg.norm(p-a-np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1)*(b-a))
for s in(1,-1): e,w=E1*[s,1,1],H_*[s,1,1]; cut(tuple(e+(w-e)*C_['cuff']),tuple((w-e)/np.linalg.norm(w-e)),lambda c,e=e,w=w:c.x*s>E1[0]-.02 and near_line(np.array(c),e,w+(w-e)*.5)<.085)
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
bk=set(best); bmesh.ops.delete(bm,geom=[q for q in bm.faces if q not in bk],context='FACES'); bmesh.ops.dissolve_degenerate(bm,dist=.0015,edges=bm.edges[:]); bmesh.ops.triangulate(bm,faces=bm.faces[:])
for _ in range(6):
    bad=[e for e in bm.edges if len(e.link_faces)>2]; pinch=[v for v in bm.verts if sum(len(e.link_faces)==1 for e in v.link_edges)>2]; print('repair',len(bad),len(pinch))
    if not bad and not pinch: break
    bmesh.ops.delete(bm,geom=list({f for e in bad for f in e.link_faces}|{f for v in pinch for f in v.link_faces}),context='FACES')
bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if len(e.link_faces)==1],sides=14); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); active(o)
bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=C_['quads'],use_preserve_boundary=True,use_mesh_symmetry=False,smooth_normals=False)
for _ in range(3):
    if len(o.data.vertices)<C_['quads']*1.15: break
    bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=int(C_['quads']*.55),use_preserve_boundary=True,use_mesh_symmetry=False,smooth_normals=False); print('again',len(o.data.vertices))
A=coords(o); print('quads',len(A),A.min(0).round(3),A.max(0).round(3),round(time.time()-t0,1),flush=True)
if os.environ.get('DRY'): np.savez_compressed(ROOT+'work/coat_dry.npz',A=A,F=np.array([tuple(p.vertices)+((p.vertices[-1],) if len(p.vertices)==3 else ()) for p in o.data.polygons])); raise SystemExit
arms=pose({'upperarm_l':((0,1,0),28),'upperarm_r':((0,1,0),-28),'lowerarm_l':((0,1,0),-4),'lowerarm_r':((0,1,0),4)})
ck=((z[T].min(1)>C_['hem']-.12)&(np.abs(V[T][:,:,0]).max(1)<.60)&(z[T].max(1)<NK[2]+.20)); CP,CF=shell(sample(V,T[ck]),(-.62,-.36,C_['hem']-.16),(.62,.28,NK[2]+.25),.009,lambda G:np.full(G.shape[:3],.010),None,.6,True)
c=obj('col',CP,CF); c.shape_key_add(name='Basis'); k=c.shape_key_add(name='down'); k.data.foreach_set('co',skin(CP,smooth_weights(CP,16,.02),arms).ravel())
pin=np.clip((A[:,2]-sz-.018)/.045,0,1)*np.clip((sx-.02-np.abs(A[:,0]))/.05,0,1); vg=o.vertex_groups.new(name='pin'); [vg.add([int(i)],float(pin[i]),'REPLACE') for i in np.nonzero(pin>0)[0]]
sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,48; k.value=0; k.keyframe_insert('value',frame=3); k.value=1; k.keyframe_insert('value',frame=22)
c.modifiers.new('c','COLLISION'); c.collision.thickness_outer=.003; c.collision.thickness_inner=.02; c.collision.cloth_friction=12
m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=5; s.mass=.45; s.tension_stiffness=25; s.compression_stiffness=25; s.shear_stiffness=8; s.bending_stiffness=C_['stiff']; s.bending_model='ANGULAR'; s.air_damping=2; s.tension_damping=8; s.compression_damping=8; s.shrink_min=-.02; s.vertex_group_mass='pin'; s.pin_stiffness=6
m.collision_settings.collision_quality=3; m.collision_settings.distance_min=.004; m.collision_settings.use_self_collision=True; m.collision_settings.self_distance_min=.004; m.point_cache.frame_end=48
for fr in range(1,49): sc.frame_set(fr)
R=evaluated(o); print('sim',round(time.time()-t0,1),'max move',np.abs(R-A).max().round(3)); assert np.abs(R-A).max()<.5
np.savez_compressed(ROOT+'work/coat_sim.npz',A=A,R=R,F=np.array([tuple(p.vertices)+((p.vertices[-1],) if len(p.vertices)==3 else ()) for p in o.data.polygons]),arms=arms,Q=skin(V,smooth_weights(V,12,.02),arms))
