"""Writes the FBX files for Unreal: outfit, hat and face. Centimetres, bones untouched."""
from parts import *
if WHO=='walt': from walt import shirt_faces
import json
OUTD=ROOT+'export/'; os.makedirs(OUTD,exist_ok=True)
def finish(objs,arm,path):
    sc=bpy.context.scene; sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=.01
    for o in bpy.data.objects:
        if o not in objs+[arm]: bpy.data.objects.remove(o)
    arm.animation_data_clear(); arm.parent=None
    for o in objs:
        mw=o.matrix_world.copy(); o.parent=None; o.data.transform(mw); o.matrix_world=Matrix.Identity(4); o.data.transform(Matrix.Scale(100,4))      # metres to centimetres; the bones are in centimetres already
    active(arm); am=arm.matrix_world.copy(); arm.matrix_world=Matrix.Identity(4); arm.data.transform(am); arm.name='root'
    for o in objs:
        o.modifiers.clear(); m=o.modifiers.new('a','ARMATURE'); m.object=arm; o.parent=arm
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]); bm.to_mesh(o.data); bm.free()
        if not o.data.vertices: raise SystemExit('empty '+o.name)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs+[arm]]; bpy.context.view_layer.objects.active=arm
    bpy.ops.export_scene.fbx(filepath=OUTD+path,use_selection=True,object_types={'ARMATURE','MESH'},global_scale=1,apply_unit_scale=True,axis_forward='-Y' if False else 'Y',axis_up='Z',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=False,mesh_smooth_type='OFF',use_tspace=True,armature_nodetype='NULL',primary_bone_axis='Y',secondary_bone_axis='X')
    print(path,round(os.path.getsize(OUTD+path)/1e6,1),'MB',{m.name:sum(p.material_index==i for p in o.data.polygons) for o in objs for i,m in enumerate(o.data.materials)})
def bring(name):
    Z=np.load(WORK+'part_%s.npz'%name); F=[tuple(dict.fromkeys(f)) for f in Z['F'].tolist()]; o=obj(name,Z['P'],F); u=o.data.uv_layers.new(name='DiffuseUV'); u.data.foreach_set('uv',Z['uv'].astype(np.float32).ravel())
    o.data.materials.append(bpy.data.materials.get(str(Z['mat'])) or bpy.data.materials.new(str(Z['mat']))); o.data.polygons.foreach_set('use_smooth',[1]*len(F)); w=Z['W'].copy(); th=np.sort(w,1)[:,-6][:,None]; w[(w<th)|(w<.01)]=0; w/=w.sum(1,keepdims=True)
    for b in range(w.shape[1]):
        i=np.nonzero(w[:,b])[0]
        if len(i): g=o.vertex_groups.new(name=str(BN[b])); [g.add([int(k)],float(w[k,b]),'REPLACE') for k in i]
    return o
which=sys.argv[1:]; NM=WHO.title()
def outfit(parts,path):
    reset(); s,arm=load(WEAR[0]); P=[bring(n) for n in parts]; active(P[0]); [o.select_set(True) for o in P]; bpy.ops.object.join() if len(P)>1 else None; P[0].name=path; finish([P[0]],arm,path+'.fbx')
if WHO!='walt' and 'outfit' in which: outfit([n for n in('jacket','jackettrim','pants','boots','top','scarf') if os.path.exists(WORK+'part_%s.npz'%n)],'SK_%s_Outfit'%NM)
if WHO=='toby' and 'pack' in which: outfit(['pack'],'SK_Toby_Pack')
if WHO=='walt' and 'outfit' in which:
    reset(); s,arm=load('shirt_open_collar'); keep={tuple(sorted(t)) for t in shirt_faces().tolist()}
    SN=np.load(WORK+'shirt.npz')['P']; MI=np.linalg.inv(np.array(s.matrix_world)); s.data.vertices.foreach_set('co',(np.c_[SN,np.ones(len(SN))]@MI.T)[:,:3].ravel())
    bm=bmesh.new(); bm.from_mesh(s.data); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.delete(bm,geom=[f for f in bm.faces if tuple(sorted(v.index for v in f.verts)) not in keep],context='FACES'); bm.to_mesh(s.data); bm.free(); mw=s.matrix_world.copy(); s.parent=None; s.modifiers.clear(); s.data.transform(mw); s.matrix_world=Matrix.Identity(4); s.data.uv_layers[0].name='DiffuseUV'
    P=[bring(n) for n in('jacket','jackettrim','pants','boots','belt')]; active(P[0]); [o.select_set(True) for o in P+[s]]; bpy.ops.object.join(); P[0].name='SK_Walt_Outfit'; finish([P[0]],arm,'SK_Walt_Outfit.fbx')
if 'hat' in which:      # worn on the head bone, so a plain mesh in the place it has on the unposed body
    reset(); h=bring('hat'); h.vertex_groups.clear(); h.name='SM_%s_Hat'%NM; h.data.transform(Matrix.Scale(100,4)); bpy.context.scene.unit_settings.scale_length=.01; active(h)
    bpy.ops.export_scene.fbx(filepath=OUTD+'SM_%s_Hat.fbx'%NM,use_selection=True,object_types={'MESH'},axis_forward='Y',axis_up='Z',bake_space_transform=True,mesh_smooth_type='OFF',use_tspace=False); print('hat MB',os.path.getsize(OUTD+'SM_%s_Hat.fbx'%NM)/1e6)
if 'face' in which:
    bpy.ops.wm.open_mainfile(filepath=WORK+'face1.blend'); o=next(x for x in bpy.data.objects if x.type=='MESH' and 'LOD0' in x.name); arm=next(x for x in bpy.data.objects if x.type=='ARMATURE'); o.name='SK_%s_Face'%NM; finish([o],arm,o.name+'.fbx')
