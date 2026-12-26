"""The pack's heads are torn along the middle of the crown, which hair always hides. For somebody bald a smooth strip of skin is laid over it here, in the same mesh. Its picture comes from the sound skin beside it. Run after face.py. For somebody whose coat is open at the neck, the same tear is closed down the nape"""
from parts import *
from lib import ME
from mix import Frame
if ME.get('wear',{}).get('neckline'):          # both torn edges of the nape are laid on one line
    bpy.ops.wm.open_mainfile(filepath=WORK+'face1.blend'); o=next(x for x in bpy.data.objects if x.type=='MESH' and 'LOD0' in x.name); M=np.array(o.matrix_world); Mi=np.linalg.inv(M); fr=Frame(WEAR[4]); W=coords(o)@M[:3,:3].T+M[:3,3]; P=fr.to(W); si=next(i for i,m in enumerate(o.data.materials) if 'head_shader' in m.name)
    bm=bmesh.new(); bm.from_mesh(o.data); e=[v.index for v in bm.verts if any(len(k.link_faces)==1 and k.link_faces[0].material_index==si for k in v.link_edges)]; bm.free(); e=np.array([i for i in e if abs(P[i,0])<.012 and P[i,1]>.02 and 1.48<P[i,2]<1.70],int); print('nape',len(e))
    if len(e)>8:
        y=np.polyval(np.polyfit(P[e,2]-1.6,P[e,1],5),P[e,2]-1.6); print('moved at most',np.abs(P[e,0]).max(),np.abs(P[e,1]-y).max()); P[e,0]=0; P[e,1]=y; W[e]=fr.back(P[e]); o.data.vertices.foreach_set('co',((W-M[:3,3])@Mi[:3,:3].T).ravel()); o.data.update(); bpy.ops.wm.save_as_mainfile(filepath=WORK+'face1.blend')
if not ME['face'].get('hair',{}).get('bald'): raise SystemExit
bpy.ops.wm.open_mainfile(filepath=WORK+'face1.blend'); o=next(x for x in bpy.data.objects if x.type=='MESH' and 'LOD0' in x.name); M=np.array(o.matrix_world); Mi=np.linalg.inv(M); FR=Frame(WEAR[4]); P=FR.to(coords(o)@M[:3,:3].T+M[:3,3]); me=o.data; si=next(i for i,m in enumerate(me.materials) if 'head_shader' in m.name)
uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); pm=np.repeat([p.material_index for p in me.polygons],[p.loop_total for p in me.polygons]); at=np.zeros((len(P),2)); at[vi[pm==si]]=uv[pm==si]; sk=np.unique(vi[pm==si])
C=np.array([0,-.004,1.700]); H=sk[(P[sk][:,2]>1.70)&(np.abs(P[sk][:,0])>.016)]; q=P[H]-C; rr=np.linalg.norm(q,axis=1); tr=cKDTree(q/rr[:,None]); W_=.026; nu,nv=25,90; us=np.linspace(-1,1,nu); vs=np.linspace(math.radians(-38),math.radians(82),nv)          # vs: from over the forehead to the back of the head
D_=np.array([[(u*W_/.10,math.sin(v)*math.sqrt(1-(u*W_/.10)**2),math.cos(v)*math.sqrt(1-(u*W_/.10)**2)) for v in vs] for u in us]).reshape(-1,3); edge=np.repeat(1-np.abs(us)**4,nv)*np.tile(np.clip(np.minimum(np.arange(nv),nv-1-np.arange(nv))/6,0,1),nu); 
from scipy.interpolate import RBFInterpolator
fl=lambda p:np.c_[p[:,0]/np.linalg.norm(p,axis=1),np.arctan2(p[:,1],p[:,2])]; keep=(np.abs(P[H][:,0])<.045); hq,hr=fl(q[keep]),rr[keep]; _,un=np.unique(np.round(hq,4),axis=0,return_index=True); X=C+D_*(RBFInterpolator(hq[un],hr[un],smoothing=1e-6,kernel='thin_plate_spline',neighbors=150)(fl(D_))+.0004*edge-.0008*(1-edge))[:,None]          # passes through the sound skin on both sides
F=grid(nu,nv); F=F if (normals(X,F)*D_).sum(1).mean()>0 else [f[::-1] for f in F]
side=X+[.046,0,-.010]; d,i=cKDTree(P[H]).query(side,5); w=1/(d+.001); w/=w.sum(1,keepdims=True); U=(at[H][i]*w[...,None]).sum(1); print('spread of the picture',np.ptp(U,0))
an=np.arctan2(P[:,1]-C[1],P[:,2]-C[2]); torn=np.zeros(len(P),bool); torn[sk]=True; torn&=(np.abs(P[:,0])<.019)&(P[:,2]>1.70)&(an>math.radians(-33))&(an<math.radians(77))
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==si and all(torn[v.index] for v in f.verts)],context='FACES_ONLY'); bm.to_mesh(me); bm.free(); me.update()          # points stay, so nobody's numbering changes
L=(FR.back(X)-M[:3,3])@Mi[:3,:3].T; h=obj('crown',L,F); lay=h.data.uv_layers.new(name=me.uv_layers[0].name); lay.data.foreach_set('uv',U[np.array(F).ravel()].astype(np.float32).ravel()); h.data.materials.append(me.materials[si]); h.data.polygons.foreach_set('use_smooth',[1]*len(F)); near_=sk[cKDTree(P[sk]).query(X)[1]]; names=[g.name for g in o.vertex_groups]
for k in names: h.vertex_groups.new(name=k)
for a,r in enumerate(near_):
    for g in me.vertices[int(r)].groups: h.vertex_groups[names[g.group]].add([a],g.weight,'REPLACE')
h.matrix_world=o.matrix_world; active(o); h.select_set(True); bpy.ops.object.join(); bpy.ops.wm.save_as_mainfile(filepath=WORK+'face1.blend')
