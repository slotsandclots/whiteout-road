"""Pictures of a vehicle: python3 look.py snowplow day|night view [view...] [--clay] [--n samples] [--w width]"""
import sys, importlib, json
from kit import *
import weather
VIEWS = {   # camera, target, lens
    'q':      ((13.6, 7.6, 1.9), (2.2, 0, 1.55), 48), 'side': ((2.0, 22, 1.7), (2.0, 0, 1.6), 62), 'front': ((17, -1.2, 1.7), (3, 0, 1.6), 62), 'back': ((-10.8, 6.2, 2.1), (.6, 0, 1.5), 46),
    'blade':  ((10.0, 3.4, 1.35), (6.7, .3, .85), 42), 'nose': ((9.0, 4.6, 2.3), (5.6, .4, 1.5), 50), 'door': ((4.9, 5.2, 2.0), (4.0, .9, 1.9), 42), 'inside': ((2.95, -.25, 2.72), (4.75, .28, 2.22), 20), 'seats': ((4.60, -.60, 2.72), (3.4, .35, 2.15), 20),
    'top':    ((9.5, 8.5, 9), (1.8, 0, 1.6), 46), 'wheel': ((1.2, 4.6, 1.0), (-1.0, 1.0, .8), 46), 'tail': ((-6.4, 1.6, 1.5), (-3, 0, 1.4), 35)}


def scene(mode, res, samples, V=None):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
    def area(loc, to, size, power, col):
        l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if mode == 'day': bg.inputs[0].default_value = (.55, .62, .72, 1); bg.inputs[1].default_value = .75; area((9, 12, 9), (2, 0, 1), 5, 2400, (1, .95, .88))
    else:
        bg.inputs[0].default_value = (.020, .032, .060, 1); bg.inputs[1].default_value = .8
        area((-9, 9, 7), (2, 0, 1.4), 1.2, 900, (.55, .70, 1)); area((14, 12, 3.2), (3, 0, 1.4), 1.0, 900, (1, .66, .34))
        def spot(loc, d, p, col, ang=60):
            l = bpy.data.lights.new('s', 'SPOT'); l.energy = p; l.color = col; l.spot_size = math.radians(ang); l.spot_blend = .6; l.shadow_soft_size = .06; o = bpy.data.objects.new('s', l); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
        for x, y, z in getattr(V, 'LAMPS', [(6.06, .84, 1.94)]):
            for s in (1, -1): spot((x + .10, s * y, z), (1, s * .03, -.09), 900, (1, .86, .62))
        l = bpy.data.lights.new('p', 'POINT'); l.energy = 9; l.color = (1, .72, .42); l.shadow_soft_size = .08; o = bpy.data.objects.new('p', l); bpy.context.collection.objects.link(o); o.location = getattr(V, 'CABIN', (4.0, 0, 2.94))
        for at, gc in getattr(V, 'GLOW', [((4.02, .72, 3.62), (1, .36, .03)), ((4.02, -.72, 3.62), (1, .36, .03))]): l = bpy.data.lights.new('p', 'POINT'); l.energy = 30; l.color = gc; l.shadow_soft_size = .08; o = bpy.data.objects.new('p', l); bpy.context.collection.objects.link(o); o.location = at
    # snow on the ground, ploughed behind the blade
    n = 170; VV, V = V, []
    for i in range(n):
        for j in range(n):
            x, y = -22 + 48 * i / (n - 1), -24 + 48 * j / (n - 1); q = min(1, max(0, (abs(y) - 1.7) / .8)) if x < getattr(VV, 'GROUND', 7.1) else 1
            if getattr(VV, 'FLAT', False): q = 0
            V.append((x, y, -.01 + q * (.10 + .10 * noise3((x, y, 0), .7, 3) + .05 * noise3((x, y, 0), 2.1, 4)) + .012 * noise3((x, y, 0), 3, 1)))
    add(V, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)], 'snow')


def baked(m, paint, name):
    """the same sum as the game's material: paint where the mask is white"""
    st = m.name[2:]; m.use_nodes = True; T = m.node_tree; N = T.nodes.new; L = T.links.new; B = T.nodes['Principled BSDF']; t = {}
    for k in 'D', 'ORM', 'N': n = N('ShaderNodeTexImage'); n.image = bpy.data.images.load(WORK + 'T_%s_%s.png' % (st, k)); n.image.colorspace_settings.name = 'sRGB' if k == 'D' else 'Non-Color'; t[k] = n.outputs[0]
    s = N('ShaderNodeSeparateColor'); L(t['ORM'], s.inputs[0]); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(s.outputs[0], x.inputs[0]); L(t['D'], x.inputs[6])
    # the baked colour keeps its light and dark spots: they are carried over to the new paint
    g = N('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.inputs[0].default_value = 1; g.inputs[6].default_value = (*paint, 1); r = N('ShaderNodeMath'); r.operation = 'DIVIDE'; bw = N('ShaderNodeRGBToBW'); L(t['D'], bw.inputs[0]); L(bw.outputs[0], r.inputs[0]); r.inputs[1].default_value = json.load(open(WORK + 'luma_%s.json' % st)); L(r.outputs[0], g.inputs[7]); L(g.outputs[2], x.inputs[7]); L(x.outputs[2], B.inputs['Base Color'])
    L(s.outputs[1], B.inputs['Roughness']); L(s.outputs[2], B.inputs['Metallic']); n = N('ShaderNodeNormalMap'); L(t['N'], n.inputs[1]); L(n.outputs[0], B.inputs['Normal'])


def together(name, V):
    """what was taken apart for the game goes back to its place: doors, wipers, wheels, and the bogies that belong to train.py"""
    import json; J = json.load(open(WORK + 'out/' + name + '/vehicle.json')); put = lambda o, m: (bpy.context.collection.objects.link(o) if o.name not in bpy.context.collection.objects else None, setattr(o, 'matrix_world', m))
    for k, v in J.get('moving', {}).items():
        if k in bpy.data.objects and max(abs(x) for x in bpy.data.objects[k].location) < 1e-6: put(bpy.data.objects[k], Matrix.Translation([x / 100 for x in v['pivot_cm']]))
    for k, places in J.get('wheels', {}).items():
        for i, (x, s, z) in enumerate(places): o = bpy.data.objects[k]; put(o if i == 0 else o.copy(), Matrix.Translation((x / 100, 0, z / 100)) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Z'))
    if name == 'old_train' and os.path.exists(WORK + 'train_baked.blend'):
        with bpy.data.libraries.load(WORK + 'train_baked.blend') as (a, b): b.objects = ['SM_Train_Bogie']
        b = b.objects[0]; y0 = round(sum(v.co.y for v in b.data.vertices) / len(b.data.vertices) / 10) * 10
        for g, y in (('engine', 0), ('boxcar', 10)):
            for x in V.BOGIES[g]: put(b.copy(), Matrix.Translation((x, y - y0, 0)))


def shoot(path, view, mode):
    a, t, f = VIEWS[view]; c = bpy.data.cameras.new('c'); c.lens = f; c.clip_start = .02; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = a; o.rotation_euler = (Vector(t) - Vector(a)).to_track_quat('-Z', 'Y').to_euler()
    sc = bpy.context.scene; sc.camera = o; sc.render.filepath = path; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)


if __name__ == '__main__':
    A = sys.argv[1:]; opt = lambda k, d: int(A[A.index(k) + 1]) if k in A else d; w = opt('--w', 1280); bk = '--baked' in A; name, mode = A[:2]; V = importlib.import_module(name); VIEWS.update(getattr(V, 'VIEWS', {})); weather.use(V); views = [a for a in A[2:] if a in VIEWS]
    bpy.ops.wm.open_mainfile(filepath=WORK + name + ('_baked' if bk else '') + '.blend')
    for o in list(bpy.data.objects):          # wheels: made once, put everywhere
        if o.name.startswith('wheel') and not o.get('placed'):
            W = V.WHEELS[o.name]; x0, y0 = W[0]
            for x, y in W:
                for s in (1, -1):
                    if (x, s) == (x0, 1): continue
                    c = o.copy(); bpy.context.collection.objects.link(c); c['placed'] = 1; c.matrix_world = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Z') @ Matrix.Translation((-x0, 0, 0))
    if bk: together(name, V)
    scene(mode, (w, w * 9 // 16), opt('--n', 48), V)
    paint = tuple(float(x) for x in A[A.index('--paint') + 1].split(',')) if '--paint' in A else getattr(V, 'PAINT', (.47, .125, .012))
    for m in bpy.data.materials:
        if bk and (m.name[2:] in V.SETS or m.name == 'M_TrBogie'): baked(m, paint, name); continue
        if bk and m.name.startswith('M_'): m.name = m.name[2:]
        if '--clay' in A: m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.35, .35, .36, 1) if m.name != 'snow' else (.7, .72, .75, 1); b.inputs['Alpha'].default_value = .15 if m.name == 'glass' else 1
        else: weather.nodes(m, 'look', paint=getattr(V, 'PAINT', None), lit={'day': .6, 'night': 14}[mode] * (.35 if m.name == 'lampred' else 1))
    for v in views: shoot('%s%s%s_%s_%s.jpg' % (WORK, name, '_baked' if bk else '', mode, v), v, mode)
