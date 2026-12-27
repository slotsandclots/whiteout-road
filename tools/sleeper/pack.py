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
TRIS = {'Body': 350000, 'Head': 110000, 'Arm': 260000, 'Eye': 12000, 'LidTop': 36000, 'LidLow': 36000, 'Socket': 90000}        # a finger has 40000
REACH = {'Body': 4, 'Hands': 2, 'Arm': 2, 'EyeBall': .4, 'EyeSkin': .7}        # how far the light mesh may lie from the fine one, metres


def act(*L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]


def calm(o):
    """smooths a mesh for the unwrapping, so that it falls into few large pieces; gives back its true points"""
    n = len(o.data.vertices); V = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', V); E = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get('vertices', E); a, b = E.reshape(-1, 2).T; W = V.reshape(-1, 3).astype(float); c = np.maximum(1, np.bincount(a, minlength=n) + np.bincount(b, minlength=n))
    for _ in range(60): W = np.stack([(np.bincount(a, W[b, k], n) + np.bincount(b, W[a, k], n)) / c for k in range(3)], 1)
    o.data.vertices.foreach_set('co', W.astype(np.float32).ravel()); o.data.update(); return V


CUT = {'Body': (2, 130), 'Arm': (0, 110), 'Head': (2, 110), 'Eye': (0, 1e6), 'LidTop': (0, 30), 'LidLow': (0, 30), 'Socket': (0, 90)}        # axis and length
TILE = {'Body': 34, 'Hands': 15, 'Arm': 9, 'EyeBall': 0, 'EyeSkin': 3}        # metres one picture of the fine skin covers


def light():
    wide = {}
    bpy.ops.wm.open_mainfile(filepath=WORK + 'sleeper.blend')
    for o in [D.objects[n] for n in NAMES]:
        o.data.materials.clear(); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, TRIS.get(o.name, 40000) / len(o.data.polygons)); act(o); bpy.ops.object.modifier_apply(modifier='d'); o.data.shade_smooth(); o.data.uv_layers.new(name='UVMap')
    for st, (names, size) in SETS.items():        # the parts of a set share one sheet
        L = [D.objects[n] for n in names]; true = [calm(o) for o in L]
        for o in L:        # long parts are cut across first, or most of the sheet stays empty
            axis, step = CUT.get(o.name, (1, 90)); me = o.data; k = len(me.polygons); C = np.empty(k * 3, np.float32); me.polygons.foreach_get('center', C); C = np.floor(C.reshape(-1, 3)[:, axis] / step)
            for c in np.unique(C):
                me.polygons.foreach_set('select', C == c); me.update(); act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.smart_project(angle_limit=math.radians(52), island_margin=0, area_weight=.4, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        [(o.data.vertices.foreach_set('co', v), o.data.update()) for o, v in zip(L, true)]
        act(*L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.minimize_stretch(fill_holes=False, blend=0, iterations=80); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.0012, shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT')
        area = sum(p.area for o in L for p in o.data.polygons); used = 0
        for o in L: u = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 3, 2); p, q = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; used += abs(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]).sum() / 2
        wide[st] = float(np.sqrt(area / used)); print(st, 'uses %.2f of its sheet, which is %.0f m wide' % (used, wide[st]), flush=True)
    json.dump(wide, open(WORK + 'wide.json', 'w'))
    bpy.ops.wm.save_as_mainfile(filepath=WORK + 'light.blend')


def show(m, what):
    """the material gives off its colour, or roughness in green and in red where there is bare skin, not snow: there the game lays the fine skin over it"""
    t = m.node_tree; b = t.nodes['Principled BSDF']; e = t.nodes.new('ShaderNodeEmission'); s = b.inputs['Base Color' if what == 'D' else 'Roughness']
    if what == 'D': src = s.links[0].from_socket if s.links else None
    else: c = t.nodes.new('ShaderNodeCombineColor'); skin_ = t.nodes.new('ShaderNodeAttribute'); skin_.attribute_name = 'snow'; no = t.nodes.new('ShaderNodeMath'); no.operation = 'SUBTRACT'; no.inputs[0].default_value = 1; t.links.new(skin_.outputs['Fac'], no.inputs[1]); t.links.new(no.outputs[0], c.inputs[0]); c.inputs[2].default_value = 0; c.inputs[1].default_value = s.default_value; (t.links.new(s.links[0].from_socket, c.inputs[1]) if s.links else None); src = c.outputs[0]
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


def tile(n=1024):
    """the fine skin, a picture that repeats: creases, pores and grit. D multiplies the colour (grey is 1), N is added to the normal"""
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(4); f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1
    def cloud(lo, hi, p, seed): r = np.random.default_rng(seed); x = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * k ** -p * (k > lo) * (k < hi)).real; return x / x.std()
    H = np.zeros((n, n))
    for lo, a, s in ((3, 1., 1), (8, .55, 2), (20, .30, 3), (48, .15, 4)): H -= a * np.clip(1 - np.abs(cloud(lo, lo * 5, 1.2, s)) * 2.6, 0, 1) ** 2        # creases where a cloud crosses zero
    pores = (rng.random((n, n)) > .9985).astype(float); H -= 1.3 * np.clip(gaussian_filter(pores, 2.2, mode='wrap') * 16, 0, 1); H += .22 * cloud(4, 500, 1.1, 9); H = gaussian_filter(H, .7, mode='wrap')
    gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2; N = np.stack([-gx * 2.4, gy * 2.4, np.ones_like(H)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); Image.fromarray(((N * .5 + .5) * 255).round().astype(np.uint8)).save(OUT + 'T_Sleeper_Skin_N.png')
    G = np.clip(.5 + .16 * (H - H.mean()) / H.std(), .08, .95); Image.fromarray((np.stack([G] * 3, -1) * 255).astype(np.uint8)).save(OUT + 'T_Sleeper_Skin_D.png')


def export():
    from PIL import Image
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); bpy.ops.wm.open_mainfile(filepath=WORK + 'light.blend'); info = {'folder': '/Game/Own/TheSleeper', 'sets': list(SETS), 'meshes': {}}; ice = skin.icicle(); wide = json.load(open(WORK + 'wide.json')); info['repeat'] = {st: round(wide[st] / TILE[st], 1) if TILE[st] else 0 for st in SETS}; tile(); fine = {k: D.images.load(OUT + 'T_Sleeper_Skin_%s.png' % k) for k in 'DN'}; [setattr(i.colorspace_settings, 'name', 'Non-Color') for i in fine.values()]
    for st, (names, size) in SETS.items():
        m, t, b = skin.tree('MI_Sleeper_' + st); pic = {}
        for k in ('D', 'N', 'ORM'):
            f = 'T_Sleeper_%s_%s.png' % (st, k); im = Image.open(WORK + f).convert('RGB'); (im.resize((size // 2,) * 2, Image.BOX) if k == 'ORM' else im).save(OUT + f); q = t.nodes.new('ShaderNodeTexImage'); q.image = D.images.load(OUT + f); q.image.colorspace_settings.name = 'sRGB' if k == 'D' else 'Non-Color'
            pic[k] = q.outputs[0]
        o = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(pic['ORM'], o.inputs[0]); t.links.new(o.outputs[1], b.inputs['Roughness']); col, nor = pic['D'], pic['N']
        if info['repeat'][st]:        # the same sum as in import_sleeper.py
            at = skin.node(t, 'Mapping', i0=t.nodes.new('ShaderNodeTexCoord').outputs['UV'], i3=(info['repeat'][st],) * 3).outputs[0]; F = {}
            for k in 'DN': q = t.nodes.new('ShaderNodeTexImage'); q.image = fine[k]; t.links.new(at, q.inputs[0]); F[k] = q.outputs[0]
            vec = lambda op, a, b: skin.node(t, 'VectorMath', operation=op, i0=a, i1=b).outputs[0]; much = skin.node(t, 'CombineXYZ', i0=o.outputs[0], i1=o.outputs[0], i2=0.).outputs[0]
            nor = vec('ADD', nor, vec('MULTIPLY', vec('SUBTRACT', F['N'], (.5, .5, .5)), much)); grey = skin.blend(t, o.outputs[0], (.5, .5, .5), F['D']); col = vec('MULTIPLY', vec('MULTIPLY', col, grey), (2., 2., 2.))
        n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(nor, n.inputs[1]); t.links.new(n.outputs[0], b.inputs['Normal']); t.links.new(col, b.inputs['Base Color'])
        if st == 'EyeBall': t.links.new(col, b.inputs['Emission Color'])
        if st == 'EyeBall': b.inputs['Emission Strength'].default_value = .3
        for n in names:
            o = D.objects[n]; o.data.materials.clear(); o.data.materials.append(m); i = D.objects.get(n + '_ice')
            for k in list(o.data.attributes.keys()): (o.data.attributes.remove(o.data.attributes[k]) if k in ('snow', 'grown', 'crack') else None)
            if i: i.data.materials.append(ice); w = i.matrix_world.copy(); i.parent = None; i.matrix_world = w; i.data.uv_layers.new(name='UVMap'); act(o, i); bpy.ops.object.join()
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
