"""Makes the game files from sleeper.blend: lighter meshes, with colour, roughness and the fine shape baked to textures.
python3 pack.py light         thins the meshes and unwraps them (light.blend)
python3 pack.py bake <set>    Body, Hands, Arm, EyeBall or EyeSkin; sets do not depend on each other
python3 pack.py export        FBX, PNG and sleeper.json to out/the_sleeper/, and light_look.blend with the textures on, small enough to film with
"""
import sys, json, os, math, shutil
import bpy, numpy as np
from mathutils import Matrix
from sleeper import WORK, NAMES, PIVOT, LIDS, LIGHT, LAMP, POSE, part, lidturn
import skin
OUT = WORK + 'out/the_sleeper/'; D = bpy.data
SETS = {'Body': (['Body'], 4096), 'Hands': (['Head'] + list(PIVOT), 4096), 'Arm': (['Arm'], 4096), 'EyeBall': (['Eye'], 1024), 'EyeSkin': (['LidTop', 'LidLow', 'Socket'], 2048)}
TRIS = {'Body': 90000, 'Head': 24000, 'Arm': 150000, 'Eye': 6000, 'LidTop': 14000, 'LidLow': 14000, 'Socket': 36000}        # a finger has 9000
REACH = {'Body': 9, 'Hands': 4, 'Arm': 4, 'EyeBall': .4, 'EyeSkin': .7}        # how far the light mesh may lie from the fine one, metres


def act(*L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]


def light():
    bpy.ops.wm.open_mainfile(filepath=WORK + 'sleeper.blend')
    for o in list(D.objects):
        o.data.materials.clear(); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, TRIS.get(o.name, 9000) / len(o.data.polygons)); act(o); bpy.ops.object.modifier_apply(modifier='d'); o.data.shade_smooth(); o.data.uv_layers.new(name='UVMap')
    for st, (names, size) in SETS.items():        # the parts of a set share one sheet
        L = [D.objects[n] for n in names]; act(*L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0012, area_weight=.4, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); print(st, [(o.name, len(o.data.polygons)) for o in L], flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=WORK + 'light.blend')


def show(m, what):
    """the material gives off its colour, or roughness in green (red stays 0: nothing here is painted by the game)"""
    t = m.node_tree; b = t.nodes['Principled BSDF']; e = t.nodes.new('ShaderNodeEmission'); s = b.inputs['Base Color' if what == 'D' else 'Roughness']
    if what == 'D': src = s.links[0].from_socket if s.links else None
    else: c = t.nodes.new('ShaderNodeCombineColor'); c.inputs[0].default_value = 0; c.inputs[2].default_value = 0; c.inputs[1].default_value = s.default_value; (t.links.new(s.links[0].from_socket, c.inputs[1]) if s.links else None); src = c.outputs[0]
    t.links.new(src, e.inputs[0]); t.links.new(e.outputs[0], t.nodes['Material Output'].inputs[0])


def bake(st):
    names, size = SETS[st]; bpy.ops.wm.open_mainfile(filepath=WORK + 'sleeper.blend'); skin.dress()
    for o in list(D.objects):
        if o.name in names: o.name = 'fine_' + o.name
        else: D.objects.remove(o)
    with D.libraries.load(WORK + 'light.blend') as (a, b): b.objects = names
    bpy.ops.preferences.addon_enable(module='cycles'); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'; sc.render.bake.use_selected_to_active = True; sc.render.bake.cage_extrusion = REACH[st]; sc.render.bake.max_ray_distance = REACH[st] * 2.5
    lo = b.objects; keep = D.materials.new('bake'); keep.use_nodes = True
    for o in lo: bpy.context.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(keep)
    for what in ('N', 'D', 'ORM'):
        img = D.images.new(st + what, size, size); img.colorspace_settings.name = 'sRGB' if what == 'D' else 'Non-Color'; t = keep.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = img; t.nodes.active = n; sc.cycles.samples = 2
        if what != 'N': [show(m, what) for m in {o.data.materials[0] for o in D.objects if o.name.startswith('fine_')}]
        for i, o in enumerate(lo):
            for x in D.objects: x.hide_render = x not in (o, D.objects['fine_' + o.name])
            act(o, D.objects['fine_' + o.name]); bpy.ops.object.bake(type='NORMAL' if what == 'N' else 'EMIT', margin=8, margin_type='EXTEND', use_clear=i == 0)
        img.filepath_raw = WORK + 'T_Sleeper_%s_%s.png' % (st, what); img.file_format = 'PNG'; img.save(); print(st, what, flush=True)


def export():
    from PIL import Image
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); bpy.ops.wm.open_mainfile(filepath=WORK + 'light.blend'); info = {'folder': '/Game/Own/TheSleeper', 'sets': list(SETS), 'meshes': {}}
    for st, (names, size) in SETS.items():
        m, t, b = skin.tree('MI_Sleeper_' + st)
        for k in ('D', 'N', 'ORM'):
            f = 'T_Sleeper_%s_%s.png' % (st, k); im = Image.open(WORK + f).convert('RGB'); im.save(OUT + f); q = t.nodes.new('ShaderNodeTexImage'); q.image = D.images.load(OUT + f); q.image.colorspace_settings.name = 'sRGB' if k == 'D' else 'Non-Color'
            if k == 'D': t.links.new(q.outputs[0], b.inputs['Base Color']); (t.links.new(q.outputs[0], b.inputs['Emission Color']) if st == 'EyeBall' else None)
            elif k == 'N': n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(q.outputs[0], n.inputs[1]); t.links.new(n.outputs[0], b.inputs['Normal'])
            else: c = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(q.outputs[0], c.inputs[0]); t.links.new(c.outputs[1], b.inputs['Roughness'])
        if st == 'EyeBall': b.inputs['Emission Strength'].default_value = .3
        for n in names: o = D.objects[n]; o.data.materials.clear(); o.data.materials.append(m)
    bpy.context.preferences.filepaths.use_relative_paths = True; bpy.ops.wm.save_as_mainfile(filepath=WORK + 'out/light_look.blend', compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
    ue = lambda p: [round(p[0] * 100, 1), round(-p[1] * 100, 1), round(p[2] * 100, 1)]        # Blender's y is mirrored in Unreal
    for st, (names, _) in SETS.items():
        for n in names:
            o = D.objects[n]; at = tuple(o.location); o.location = (0, 0, 0); o.data.transform(Matrix.Scale(100, 4)); act(o); bpy.context.scene.unit_settings.scale_length = .01; f = 'SM_Sleeper_%s.fbx' % n
            bpy.ops.export_scene.fbx(filepath=OUT + f, use_selection=True, object_types={'MESH'}, axis_forward='Y', axis_up='Z', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, use_triangles=True); info['meshes'][n] = {'set': st, 'at': ue(at), 'tris': len(o.data.polygons)}
            # a turn about X or Z changes its sign with the mirrored y, one about Y does not; Unreal's own Roll and Pitch run the other way again: read as quaternion below
            if n in PIVOT: info['meshes'][n]['open'] = quat(part(n, 1.))
            if n in LIDS: info['meshes'][n]['open'] = quat((lidturn(n, 1.), 0, 0))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=600); o = bpy.context.object; o.data.shade_smooth(); act(o); bpy.ops.export_scene.fbx(filepath=OUT + 'SM_Sleeper_Glow.fbx', use_selection=True, object_types={'MESH'}, axis_forward='Y', axis_up='Z', bake_space_transform=True, mesh_smooth_type='OFF', use_triangles=True)
    info['glow'] = {'at': ue(LIGHT), 'lamp': ue(LAMP), 'color': [.62, .86, 1.], 'reach': 40000}; info['poses'] = {k: {'down': v['down'] * 100, 'arm': v['arm'] * 100, 'lean': quat((0, v['lean'], 0)), 'open': v['open']} for k, v in POSE.items()}; json.dump(info, open(OUT + 'sleeper.json', 'w'), indent=1)
    print(sum(m['tris'] for m in info['meshes'].values()), 'triangles', round(sum(os.path.getsize(OUT + f) for f in os.listdir(OUT)) / 1e6, 1), 'MB', flush=True)


def quat(deg):
    """a turn in Blender as x, y, z, w for Unreal, where y points the other way"""
    from mathutils import Euler
    q = Euler([math.radians(a) for a in deg]).to_quaternion(); return [round(v, 5) for v in (-q.x, q.y, -q.z, q.w)]


if __name__ == '__main__': bake(sys.argv[2]) if sys.argv[1] == 'bake' else globals()[sys.argv[1]]()
