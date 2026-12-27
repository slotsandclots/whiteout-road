"""Bakes a vehicle to textures and joins it into the few meshes the game loads.
python3 bake.py <vehicle> <set>     bakes one texture set (sets do not depend on each other)
python3 bake.py <vehicle> export    joins, writes the FBX and texture files to out/<vehicle>/ and <vehicle>_baked.blend to look at
Textures per set: D colour under the paint, ORM = paint mask, roughness, metal, and N. The game tints where the mask is white, so one truck can have any paint.
"""
import sys, importlib, json
from kit import *
import weather
KEEP = ('glass', 'headglass', 'lens', 'lamplit', 'amber', 'lampred', 'reverse', 'lamp', 'snow', 'ice')         # these stay plain materials


def split(o, names, new):
    """faces with these materials go to a mesh of their own"""
    ids = {i for i, m in enumerate(o.data.materials) if m.name.split('.')[0] in names}
    if not ids: return None
    c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); c.name = new
    for x, out in ((o, True), (c, False)):
        bm = bmesh.new(); bm.from_mesh(x.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index in ids) == out], context='FACES'); bm.to_mesh(x.data); bm.free()
        act(x); bpy.ops.object.material_slot_remove_unused()
    return c


def act(*L):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]


def join(L, name):
    act(*L); bpy.ops.object.join(); L[0].name = name; L[0].data.name = name; return L[0]


def bake(V, name, st):
    weather.use(V); groups, size = V.SETS[st]; bpy.ops.wm.open_mainfile(filepath=WORK + name + '.blend')
    L = [bpy.data.objects[g] for g in groups]
    for o in L: split(o, KEEP, 'lit')
    for o in list(bpy.data.objects):
        if o not in L: bpy.data.objects.remove(o)
    o = join(L, st) if len(L) > 1 else L[0]; act(o); o.data.uv_layers.new(name='UVMap')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0008, area_weight=.6, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    act(o); mo = o.modifiers.new('w', 'WEIGHTED_NORMAL'); mo.weight = 80; bpy.ops.object.modifier_apply(modifier='w')
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'
    for out, n in (('color', 10), ('rm', 10), ('normal', 4)):
        img = bpy.data.images.new('T_%s_%s' % (st, out), size, size, float_buffer=False); img.colorspace_settings.name = 'sRGB' if out == 'color' else 'Non-Color'
        for m in o.data.materials: weather.nodes(m, out, paint=getattr(V, 'BAKEPAINT', getattr(V, 'PAINT', None))); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; m.node_tree.nodes.active = t
        sc.cycles.samples = n; bpy.ops.object.bake(type='NORMAL' if out == 'normal' else 'EMIT', margin=6, margin_type='EXTEND', use_clear=True)
        img.filepath_raw = WORK + 'T_%s_%s.png' % (st, {'color': 'D', 'rm': 'ORM', 'normal': 'N'}[out]); img.file_format = 'PNG'; img.save(); print(st, out, flush=True)
    from PIL import Image
    d = np.asarray(Image.open(WORK + 'T_%s_D.png' % st).convert('RGB').resize((512, 512), 0)) / 255.; k = np.asarray(Image.open(WORK + 'T_%s_ORM.png' % st).convert('RGB').resize((512, 512), 0))[..., 0] > 235
    lin = np.where(d <= .04045, d / 12.92, ((d + .055) / 1.055) ** 2.4) @ (.2126, .7152, .0722); json.dump(float(np.mean(lin[k])) if k.sum() > 50 else 1, open(WORK + 'luma_%s.json' % st, 'w'))        # how bright the baked paint is: the game divides by it
    o.data.materials.clear(); o.data.materials.append(bpy.data.materials.new('M_' + st)); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); bpy.ops.wm.save_as_mainfile(filepath=WORK + 'set_%s.blend' % st)


def boxuv(o, s):
    u = o.data.uv_layers.new(name='UVMap').data
    for p in o.data.polygons:
        a = max(range(3), key=lambda i: abs(p.normal[i])); i, j = [(1, 2), (0, 2), (0, 1)][a]
        for l in p.loop_indices: v = o.data.vertices[o.data.loops[l].vertex_index].co; u[l].uv = (v[i] / s, v[j] / s)


def loosen(V, final):
    """parts marked with car.part come off as meshes of their own, their origin where they turn. V.MOVING: number -> (mesh, pivot in metres, axis). V.WHOLE: mesh -> name of what is left of it; the mesh itself then stays whole as well"""
    M = getattr(V, 'MOVING', {}); whole = getattr(V, 'WHOLE', {}); got = {}; info = {}; extra = []
    for o in final:
        at = o.data.attributes.get('part')
        if not at or not M: continue
        val = np.zeros(len(o.data.polygons), int); at.data.foreach_get('value', val)
        if o.name in whole: c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); n = o.name; o.name = o.data.name = whole[n]; c.name = c.data.name = n; extra.append(c)
        for n in sorted(set(val) - {0}):
            c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); got.setdefault(n, []).append(c)
            for x, inside in ((c, True), (o, False)):
                bm = bmesh.new(); bm.from_mesh(x.data); k = bm.faces.layers.int['part']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f[k] == n) != inside], context='FACES'); bm.to_mesh(x.data); bm.free(); act(x); bpy.ops.object.material_slot_remove_unused()
    for n, L in got.items():
        nm, pv, ax = M[n]; o = join(L, nm); o.data.transform(Matrix.Translation(-Vector(pv))); extra.append(o); home = (0, round(pv[1] / 10) * 10 if isinstance(V.TRANS, dict) else 0, 0); info[nm] = {'pivot_cm': [round(100 * (v - h), 1) for v, h in zip(pv, home)], 'axis': list(ax)}
    return final + extra, info


def note(V, name, meshes, moving=None):
    """what import_vehicle.py needs to know: where it goes, its meshes, its texture sets and how bright the baked paint of each is"""
    json.dump({'folder': '/Game/Vehicles/' + getattr(V, 'FOLDER', name.capitalize()), 'meshes': meshes, 'paint': getattr(V, 'PAINT', (.47, .125, .012)), 'gamesnow': hasattr(V, 'GAMESNOW'), 'moving': moving or {}, 'wheels': {next(k for k, v in V.PARTS.items() if st in v): [[round(100 * x), s, round(100 * r)] for x, _ in V.WHEELS[V.SETS[st][0][0]] for s in (1, -1)] for st, r in getattr(V, 'SOLO', {}).items()},
               'sets': {st: json.load(open(WORK + 'luma_%s.json' % st)) for st in V.SETS}}, open(WORK + 'out/' + name + '/vehicle.json', 'w'), indent=1)


def export(V, name):
    import shutil
    OUT = WORK + 'out/' + name + '/'; os.makedirs(OUT, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=WORK + name + '.blend'); lit = []
    for o in list(bpy.data.objects):
        if o.name in V.WHEELS: c = split(o, KEEP, 'x'); (bpy.data.objects.remove(c) if c else None); bpy.data.objects.remove(o); continue
        if o.name in ('trans',) + tuple(V.SNOW): continue
        c = split(o, KEEP, 'lit'); lit += [c] if c else []; bpy.data.objects.remove(o)
    made = {}
    for st, (groups, size) in V.SETS.items():
        with bpy.data.libraries.load(WORK + 'set_%s.blend' % st) as (a, b): b.objects = a.objects
        for o in b.objects: bpy.context.collection.objects.link(o); made[st] = o
    parts = {k: [] for k in V.PARTS}
    for st, o in made.items():
        dst = next(k for k, v in V.PARTS.items() if st in v)
        if st in getattr(V, 'SOLO', ()):            # one wheel, its origin at the hub in x and z, in the middle of the car in y: the game sets it at every place in `wheels`
            x0, y0 = V.WHEELS[V.SETS[st][0][0]][0]; o.data.transform(Matrix.Translation((-x0, 0, -V.SOLO[st]))); parts[dst].append(o)
        elif st in V.WHEELSETS:            # cut apart again by place, then copied to every wheel
            for g in V.SETS[st][0]:
                x0, y0 = V.WHEELS[g][0]; c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c)
                bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x - x0) > .7], context='FACES'); bm.to_mesh(c.data); bm.free()
                for x, y in V.WHEELS[g]:
                    for s in (0, math.pi):
                        d = c.copy(); d.data = c.data.copy(); bpy.context.collection.objects.link(d); d.data.transform(Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(s, 4, 'Z') @ Matrix.Translation((-x0, 0, 0))); parts[dst].append(d)
                bpy.data.objects.remove(c)
            bpy.data.objects.remove(o)
        else: parts[dst].append(o)
    tr = [o for o in [bpy.data.objects.get('trans')] if o] + lit
    for l in tr: boxuv(l, 1)
    if isinstance(V.TRANS, dict):        # several cars side by side: each keeps the glass and lamps of its own track
        for l in tr:
            for k in sorted({round(p.center.y / 10) for p in l.data.polygons}):
                c = l.copy(); c.data = l.data.copy(); bpy.context.collection.objects.link(c); bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if round(f.calc_center_median().y / 10) != k], context='FACES'); bm.to_mesh(c.data); bm.free(); parts.setdefault(V.TRANS[k], []).append(c)
            bpy.data.objects.remove(l)
    else: parts.setdefault(V.TRANS, []).extend(tr)        # a small prop keeps its lamp in the same mesh: TRANS names that mesh
    for g, k in V.SNOW.items(): boxuv(bpy.data.objects[g], getattr(V, 'GAMESNOW', .8)); parts.setdefault(k, []).append(bpy.data.objects[g])
    final = [join(L, k) for k, L in parts.items() if L]
    final, moving = loosen(V, final)
    for m in bpy.data.materials: m.name = m.name if m.name.startswith('M_') or m.name == 'lamp' else 'M_' + m.name        # `lamp` is a slot the game looks for by name
    for st in V.SETS:
        for k in 'D', 'N', 'ORM':
            p = WORK + 'T_%s_%s.png' % (st, k)
            if k == 'D' or V.SETS[st][1] < 4096: shutil.copy(p, OUT); continue
            from PIL import Image        # only the colour needs the full 4096: the other two at half save three quarters of their room
            Image.open(p).convert('RGB').resize((2048, 2048), 4).save(OUT + os.path.basename(p))
    note(V, name, [o.name for o in final], moving); bpy.ops.wm.save_as_mainfile(filepath=WORK + name + '_baked.blend')
    for o in final:
        o.data.transform(Matrix.Translation(getattr(V, 'MOVE', {}).get(o.name, (0, 0, 0))))
        o.data.transform(Matrix.Scale(100 * getattr(V, 'SCALE', 1), 4)); act(o); bpy.context.scene.unit_settings.scale_length = .01
        bm = bmesh.new(); n = len(o.data.polygons)
        bpy.ops.export_scene.fbx(filepath=OUT + o.name + '.fbx', use_selection=True, object_types={'MESH'}, axis_forward='Y', axis_up='Z', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, use_triangles=True)
        print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'tris', [m.name for m in o.data.materials], round(os.path.getsize(OUT + o.name + '.fbx') / 1e6, 1), 'MB', flush=True)


if __name__ == '__main__':
    name, what = sys.argv[1:3]; V = importlib.import_module(name)
    export(V, name) if what == 'export' else bake(V, name, what)
