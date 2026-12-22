import bpy,math,os
from mathutils import Vector,Matrix
WHO=os.environ.get('CHARACTER','walt'); ROOT=os.path.expanduser(os.environ.get('CHARACTER_WORK','~/character-work'))+'/'+('' if WHO=='walt' else WHO+'/'); SRC=ROOT+'src/'; OUT=ROOT+'out/'     # one folder per person, Walt's is the root
for _d in('work','out','export'): os.makedirs(ROOT+_d,exist_ok=True)
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name,lod=0):
    """Imports one FBX and keeps one LOD. Returns (mesh, armature)."""
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=SRC+name+'.fbx')
    new=[o for o in bpy.data.objects if o not in before]
    arm=next(o for o in new if o.type=='ARMATURE'); keep=None
    ms=[o for o in new if o.type=='MESH']; one=len(ms)==1          # exported without lower levels: then it has no LOD in its name
    for o in new:
        if o.type=='MESH':
            if one or o.name.split('.')[0].endswith('LOD%d'%lod): keep=o
            else: bpy.data.objects.remove(o)
        elif o.type=='EMPTY': pass
    return keep,arm
def mat(name,col,rough=.8,sss=0,bump=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.012,.004,.002); b.inputs['Subsurface Scale'].default_value=1
    return m
def light(name,loc,target,size,power,col=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=power; l.color=col
    o=bpy.data.objects.new(name,l); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def studio():
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=40
    sc.cycles.use_denoising=True; sc.cycles.max_bounces=5
    sc.view_settings.view_transform='AgX'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(.09,.11,.15,1)
    light('key',(-1.8,-2.6,2.7),(0,0,1.3),1.2,130,(1,.93,.84)); light('rim',(1.8,1.8,2.4),(0,0,1.3),.8,130,(.75,.85,1)); light('fill',(2.4,-2.2,1.4),(0,0,1.1),2,30,(.8,.88,1))
    bpy.ops.mesh.primitive_plane_add(size=20,location=(0,0,-.0245));     # the pack's own soles reach 2 to 2.5 cm under the origin
    bpy.context.object.data.materials.append(mat('floor',(.12,.12,.13)))
def shot(path,target,dist,az,el=0,lens=70,res=(900,1100),samples=40):
    sc=bpy.context.scene; sc.cycles.samples=samples
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o)
    a=math.radians(az); e=math.radians(el); t=Vector(target)
    o.location=t+dist*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler(); sc.camera=o
    sc.render.resolution_x,sc.render.resolution_y=res; sc.render.image_settings.file_format='JPEG'; sc.render.filepath=path
    bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
WEAR={'walt':('shirt_open_collar','slacks','body','loafers','walt_face'),'toby':('m_tal_unw_turtleneck','m_tal_unw_jeans','m_tal_unw_body','m_tal_unw_oxfords','m_005_nrw_FaceMesh'),
 'dale':('shirt_open_collar','m_tal_ovw_jeansLong','body','loafers','m_004_nrw_FaceMesh'),'mara':('f_tal_nrw_turtleneck','f_tal_nrw_slacks','f_tal_nrw_body','f_tal_nrw_oxfords','f_001_nrw_FaceMesh'),
 'irene':('f_tal_ovw_turtleneck','f_tal_ovw_slacks','f_tal_ovw_body','f_tal_ovw_loafers','f_006_nrw_FaceMesh'),'vivian':('f_tal_unw_turtleneck','f_tal_unw_slacks','f_tal_unw_body','f_tal_unw_loafers','f_003_nrw_FaceMesh'),
 'player':('m_tal_nrw_turtleneck','m_tal_nrw_slacks','m_tal_nrw_body','m_tal_nrw_oxfords','m_003_nrw_FaceMesh')}[WHO]     # top, trousers, hands, shoes, face
