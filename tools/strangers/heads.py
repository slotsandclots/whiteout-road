"""Reads the seven heads of the pack once, so that a new face can be mixed out of them (they share one mesh). Saves heads/<face>.npz in the work folder: a point per face corner, because the import splits points differently in each file"""
import os,sys,glob,bpy,numpy as np
from scipy.spatial import cKDTree
W=os.path.expanduser(os.environ.get('CHARACTER_WORK','~/character-work'))+'/'; os.makedirs(W+'heads',exist_ok=True); seen=set(); REF=None
for f in sorted(glob.glob(W+'src/*face.fbx')+glob.glob(W+'*/src/*FaceMesh.fbx')):
    n=os.path.basename(f)[:-4]
    if n in seen: continue
    seen.add(n); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); ms=[x for x in bpy.data.objects if x.type=='MESH']; o=next((x for x in ms if x.name.endswith('LOD0')),ms[0])
    if o.data.shape_keys: o.shape_key_clear()
    M=np.array(o.matrix_world); P=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3)@M[:3,:3].T+M[:3,3]; vi=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',vi)
    uv=np.empty(len(o.data.loops)*2); o.data.uv_layers[0].data.foreach_get('uv',uv)
    ma=np.empty(len(o.data.polygons),int); o.data.polygons.foreach_get('material_index',ma); mc=np.repeat(ma,3); cx=np.repeat(P[vi].reshape(-1,3,3).mean(1)[:,0],3); K=np.c_[uv.reshape(-1,2),mc*3.+np.where((cx>0)&(mc>0),1,0)]          # the triangles come in a different order in some files, so corners are matched by their place on the texture
    if REF is None: REF=K
    d,q=cKDTree(K).query(REF); lost=len(P)-len(np.unique(vi[q])); print(n,'worst match',d.max().round(6),'points left out',lost); print(n,len(P),len(vi),P.min(0).round(3),P.max(0).round(3)); np.savez_compressed(W+'heads/%s.npz'%n,L=P[vi[q]].astype(np.float32),vi=vi[q],n=len(P),skin=mc[q]==0,eyes=(mc[q]==3)|(mc[q]==4))
