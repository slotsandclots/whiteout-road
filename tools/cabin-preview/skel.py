# exports each outfit's skeleton as parent, position, rotation in the space of the body, UE-handed (Y flipped)
import bpy,sys
from mathutils import Matrix
M=Matrix.Diagonal((1,-1,1,1))
R='/mnt/project-files/characters/'
for n in ['walt','mara','dale','irene','toby','vivian']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f'{R}{n}/import/SK_{n.capitalize()}_Outfit.fbx')
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    print(n,arm.name,arm.scale[:],arm.rotation_euler[:],[ (o.name,len(o.data.vertices),o.scale[0]) for o in bpy.data.objects if o.type=='MESH'],len(arm.data.bones))
    bs=list(arm.data.bones); ix={b.name:i for i,b in enumerate(bs)}
    f=open(f'/tmp/cab/{n}.skel','w'); print(len(bs),file=f)
    for b in bs:
        m=M@b.matrix_local@M; q=m.to_quaternion(); t=m.translation
        print(b.name,ix[b.parent.name] if b.parent else -1,*t,q.x,q.y,q.z,q.w,file=f)
    for k in ('pelvis','head','hand_l','lowerarm_twist_01_l','lowerarm_twist_02_l','calf_l','thigh_l','spine_05'):
        if k in ix: print('  ',k,[round(v,1) for v in (M@arm.data.bones[k].matrix_local).translation])
