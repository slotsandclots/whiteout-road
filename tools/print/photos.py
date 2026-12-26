"""Photographs for posters, newspapers, frames and postcards, taken of small models made here. Nobody in them is a real person.
python3 photos.py [names]   writes <work>/photo/<name>.jpg; the pages use them through screen() in photos_print.py, which prints them in dots."""
import sys, os, math, random, bpy, bmesh
from mathutils import Vector, Matrix, noise
from press import WORK
OUT = WORK + 'photo/'; os.makedirs(OUT, exist_ok=True)
def mat(c, rough=.8, n=None, bump=0, scale=60):
    m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough
    if bump: x = t.nodes.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = scale; q = t.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .02; t.links.new(x.outputs[0], q.inputs['Height']); t.links.new(q.outputs[0], b.inputs['Normal'])
    return m
def mesh(bm, m, smooth=True, sub=0):
    me = bpy.data.meshes.new('o'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); [setattr(f, 'use_smooth', smooth) for f in me.polygons]
    if sub: o.modifiers.new('s', 'SUBSURF').render_levels = sub
    return o
def ball(at, r, m, seg=48, wob=0, seed=0, shape=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    for v in bm.verts:
        q = v.co.copy(); k = 1 + wob * noise.noise(q * 3 + Vector((seed, 0, 0))); q = q * k; q = shape(q) if shape else q; v.co = Vector((q.x * r[0], q.y * r[1], q.z * r[2])) + Vector(at)
    return mesh(bm, m)
def tube(P, r, m, seg=20, wob=0):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; s = c.splines.new('NURBS'); s.points.add(len(P) - 1); [setattr(a, 'co', (*b, 1)) for a, b in zip(s.points, P)]; s.use_endpoint_u = True; s.order_u = 3; c.bevel_depth = 1; c.bevel_resolution = 6; c.use_fill_caps = True; [setattr(a, 'radius', k) for a, k in zip(s.points, r if isinstance(r, (list, tuple)) else [r] * len(P))]; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); return o
def start(sky=(.55, .62, .72), k=1.0, sun=(.6, -.7, .55), power=2.6):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*sky, 1); b.inputs[1].default_value = k
    l = bpy.data.lights.new('s', 'SUN'); l.energy = power; l.angle = .05; o = bpy.data.objects.new('s', l); S.collection.objects.link(o); o.rotation_euler = Vector(sun).to_track_quat('Z', 'Y').to_euler()
def snap(name, at, to, fov=35, res=(720, 880), samples=40, focus=None, tilt=0):
    S = bpy.context.scene; c = bpy.data.cameras.new('c'); c.angle = math.radians(fov); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); o.location = at; o.rotation_euler = ((Vector(to) - Vector(at)).to_track_quat('-Z', 'Y') @ Matrix.Rotation(math.radians(tilt), 3, 'Z').to_quaternion()).to_euler(); S.camera = o; c.clip_end = 9000
    if focus: c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = 2.2
    S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = res; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 93; S.render.filepath = OUT + name + '.jpg'; bpy.ops.render.render(write_still=True)
def land(f, x, y, n, m): 
    bm = bmesh.new(); V = [[bm.verts.new((x[0] + (x[1] - x[0]) * i / n, y[0] + (y[1] - y[0]) * j / n, f(x[0] + (x[1] - x[0]) * i / n, y[0] + (y[1] - y[0]) * j / n))) for i in range(n + 1)] for j in range(n + 1)]; [bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])) for j in range(n) for i in range(n)]; return mesh(bm, m)
def firs(n, x, y, f, seed=1, h=(5, 11)):
    R = random.Random(seed); m = mat((.035, .06, .045)); s = mat((.75, .78, .82))
    for i in range(n):
        a, b = R.uniform(*x), R.uniform(*y); H = R.uniform(*h); z = f(a, b); bm = bmesh.new()
        for k in range(9): t = k / 9; bmesh.ops.create_cone(bm, segments=11, radius1=H * .2 * (1 - t) + .1, radius2=.02, depth=H * .26, matrix=Matrix.Translation((a + R.uniform(-.1, .1), b, z + H * (.12 + .86 * t))) @ Matrix.Rotation(R.random() * 6, 4, 'Z'))
        for v in bm.verts: v.co += Vector((noise.noise(v.co * 2.1), noise.noise(v.co * 2.3 + Vector((9, 0, 0))), noise.noise(v.co * 1.7))) * .35
        o = mesh(bm, m, False); o.data.materials.append(s); [setattr(p, 'material_index', 1 if p.normal.z > .3 and R.random() < .6 else 0) for p in o.data.polygons]
MH = WORK + 'mh/'; MHURL = 'https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/'
def fetch(path):
    f = MH + path.replace('/', '__')
    if not os.path.exists(f): import urllib.request; os.makedirs(MH, exist_ok=True); q = f + str(os.getpid()); open(q, 'wb').write(urllib.request.urlopen(MHURL + path).read()); os.replace(q, f)
    return f
def head(targets, tone, seed, hat=True):
    """A face from the open MakeHuman body (its shapes are CC0), mixed from several of its targets so that it is nobody's."""
    V, F, g = [], {}, ''
    for l in open(fetch('3dobjs/base.obj')):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g = l.split()[1]
        elif l.startswith('f '): F.setdefault(g, []).append([int(x.split('/')[0]) - 1 for x in l.split()[1:]])
    for t, k in targets.items():
        for l in open(fetch('targets/' + t + '.target')):
            if l[0] != '#' and l.strip(): i, x, y, z = l.split(); v = V[int(i)]; v[0] += float(x) * k; v[1] += float(y) * k; v[2] += float(z) * k
    V = [Vector((x, -z, y)) / 10 for x, y, z in V]; eye = [V[i] for f in F['helper-l-eye'] for i in f]; c = sum(eye, Vector()) / len(eye); front = min(v.y for v in eye); d = Vector((0, -.0800 - front, 1.640 - c.z)); V = [v + d for v in V]; eye = sum((V[i] for f in F['helper-l-eye'] for i in f), Vector()) / len(eye)
    def part(name, m, keep=lambda q: True):
        bm = bmesh.new(); idx = {}; at = lambda i: idx.setdefault(i, bm.verts.new(V[i])) if i not in idx else idx[i]
        for f in F[name]:
            if all(keep(V[i]) for i in f): bm.faces.new([at(i) for i in f])
        return mesh(bm, m, sub=2 if name == 'body' else 1)
    m = mat(tone, .52, bump=.10, scale=240); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.012, .004, .002); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'c'; t.links.new(a.outputs[0], b.inputs['Base Color'])
    o = part('body', m, lambda q: q.z > 1.42 and abs(q.x) < .11); o.modifiers.clear(); me = o.data; me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); ex = abs(eye.x)
    o.modifiers.new('s', 'SUBSURF').levels = 2; dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me2; me = me2; col = me.color_attributes['c']; mouth = [V[i] for f in F['helper-upper-teeth'] for i in f]; mz = sum(v.z for v in mouth) / len(mouth) - .004
    for i, v in enumerate(me.vertices):
        q = v.co; r = noise.noise(q * 60) * .5 + noise.noise(q * 190) * .3; c3 = [k * (1 + .10 * r) for k in tone]; x = abs(q.x)
        blush = math.exp(-((x - .038) / .017) ** 2 - ((q.z - 1.607) / .014) ** 2) * .25 + math.exp(-(x / .012) ** 2 - ((q.z - 1.604) / .012) ** 2) * .15; c3 = [c3[0] * (1 + .06 * blush), c3[1] * (1 - .28 * blush), c3[2] * (1 - .26 * blush)]
        bx = (x - ex) / .021; bz = q.z - (1.6595 + .004 * (1 - bx * bx) - .0015 * bx); br = max(0, 1 - abs(bz) / .0042) * max(0, 1 - bx ** 4) * (.75 + .6 * noise.noise(Vector((q.x * 900, q.z * 200, 1)))) if q.y < -.03 else 0; c3 = [k * (1 - .80 * min(1, max(0, br * 1.5))) for k in c3]
        lp = max(0, 1 - ((x / .025) ** 2 + ((q.z - mz) / .0085) ** 2)) if q.y < -.07 else 0; c3 = [c3[0] * (1 - .18 * min(1, lp * 2)), c3[1] * (1 - .34 * min(1, lp * 2)), c3[2] * (1 - .28 * min(1, lp * 2))]; col.data[i].color = (*c3, 1)
    if hat:      # the skull stays under the hat
        for v in me.vertices:
            if v.co.z > 1.692: t = min(1, (v.co.z - 1.692) / .02); v.co.x *= 1 - .12 * t; v.co.y = (v.co.y - .01) * (1 - .12 * t) + .01; v.co.z = 1.692 + (v.co.z - 1.692) * (1 - .22 * t)
    w, dk = mat((.62, .58, .54), .15), mat((.035, .022, .015), .08); [part('helper-%s-eye' % s, w) for s in 'lr']; r = max((V[i] - eye).length for f in F['helper-l-eye'] for i in f)
    for s in (-1, 1): ball((s * ex + .0012, eye.y - r * .80, eye.z - .0022), (.0052, .0032, .0052), dk)
    part('helper-upper-teeth', mat((.72, .68, .58), .25)); part('helper-lower-teeth', mat((.6, .56, .48), .25)); lash = mat((.02, .015, .012), .8); [part('helper-%s-eyelashes-%d' % (s, k), lash) for s in 'lr' for k in (1, 2)]; return o
def face(sex, age, race='caucasian', smile=.0, **more): t = {'macrodetails/%s-%s-%s' % (race, sex, age): 1.0, 'macrodetails/universal-%s-%s-averagemuscle-averageweight' % (sex, age): 1.0}; t.update({'expression/units/%s/mouth-corner-puller' % race: smile, 'expression/units/%s/mouth-parling' % race: smile * .12}); t.update({k.replace('__', '/').replace('_', '-'): v for k, v in more.items()}); return t
def person(coat, hat, scarf, who, skin=(.46, .27, .19), hair=None, lens=False, x=0, y=0, turn=0, wide=1.0, bob=True, seed=1, long=False):
    """Head and chest of somebody dressed for the cold."""
    before = set(bpy.data.objects); cm, hm, sm = mat(coat, .6, bump=.18, scale=30), mat(hat, .95, bump=1, scale=130), mat(scarf, .95, bump=.9, scale=90); head(who, skin, seed)
    if lens: g = mat((.012, .012, .015), .08); [ball((s * .032, -.098, 1.640), (.0275, .008, .0215), g) for s in (-1, 1)]; tube([(-.01, -.106, 1.645), (.01, -.106, 1.645)], .003, g); [tube([(s * .057, -.092, 1.646), (s * .080, -.03, 1.648), (s * .083, .02, 1.64)], .003, g) for s in (-1, 1)]
    def cap(q): k = q.copy(); k.z = max(k.z, -.12); return k
    ball((0, .022, 1.672), (.084, .109, .088), hm, wob=.12, seed=seed, shape=cap); tube([(.084 * math.cos(a), .020 + .111 * math.sin(a), 1.681 - .008 * math.sin(a)) for a in [i * math.pi / 8 for i in range(18)]], .015, hm); bob and ball((0, .03, 1.780), (.028, .028, .026), hm, wob=.5, seed=2)
    if hair:
        h = mat(hair, .5); R = random.Random(seed)
        for i in range(900): s = R.choice((-1, 1)); a = R.uniform(.064, .080); b = R.uniform(-.015, .075); L = R.uniform(.10, .26) if long else R.uniform(.02, .05); w = R.uniform(-.012, .016); tube([(s * a, b, 1.675), (s * (a + .008 + w * .4), b - .004, 1.675 - L * .5), (s * (a + w), b + R.uniform(-.02, .02), 1.675 - L)], [.0024, .0022, .0004], h, 5)
    for k, (z, r, q) in enumerate(((1.505, .030, 1.0), (1.468, .034, 1.14))): tube([(.080 * q * math.cos(a), .026 + .080 * q * math.sin(a), z + .012 * math.sin(a * 2 + k) - .010 * (math.sin(a) < 0)) for a in [i * math.pi / 8 for i in range(18)]], [r * (1 + .12 * math.sin(i * 2.1 + seed)) for i in range(18)], sm)
    def torso(q): k = q.copy(); k.x *= 1.08 if q.z > .1 else 1; return k
    ball((0, .03, 1.17), (.205 * wide, .135 * wide, .30), cm, wob=.06, seed=seed, shape=torso); [ball((s * .165 * wide, .03, 1.33), (.095, .092, .10), cm, wob=.05, seed=seed) for s in (-1, 1)]; [tube([(s * .19 * wide, .03, 1.36), (s * .255 * wide, .03, 1.16), (s * .25 * wide, -.05, .92)], [.082, .076, .064], cm) for s in (-1, 1)]; tube([(0, -.118 * wide, 1.42), (0, -.140 * wide, 1.2), (0, -.12 * wide, .95)], .006, mat((.05, .05, .05), .3))
    tube([(.02, -.075, 1.46), (.045, -.125, 1.38), (.05, -.140, 1.24)], [.028, .032, .034], sm); M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    bpy.context.view_layer.update(); [setattr(o, 'matrix_world', M @ o.matrix_world) for o in set(bpy.data.objects) - before]
def outside(seed, f=lambda x, y: .4 * noise.noise((x * .15, y * .15, 3))): land(f, (-60, 60), (-4, 110), 90, mat((.80, .83, .88), .7, bump=.3, scale=8)); firs(70, (-32, 32), (14, 60), f, seed)
def portrait(name, seed, turn=0, at=(.35, -3.4, 1.60), to=(0, 0, 1.46), fov=17.5, tilt=0, room=None, **k):
    """room: the colour of a wall right behind; then it is a snapshot with a flash, otherwise it is taken outside."""
    if room: start(k=.12, sun=(.12, -1, .22), power=3.4); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, .75, 1.5)) @ Matrix.Diagonal((6, .1, 5, 1))); mesh(bm, mat(room, .8), False)
    else: start(sun=(random.Random(seed).uniform(-.8, .8), -.8, .7)); outside(seed)
    person(turn=turn, seed=seed, **k); snap(name, at, to, fov, (420, 516), 36, math.dist(at, (0, -.08, 1.62)), tilt)
def coast(x, y): return max(0, 26 * (1 - (y + 30) / 90)) * (1 + .3 * noise.noise((x * .02, y * .03, 1))) + (noise.noise((x * .06, y * .06, 5)) * 1.6 if y < 45 else 0) - (.0 if y < 50 else .02)
def house(x, y, z, w, d, h, wall, yaw=0):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=M @ Matrix.Translation((0, 0, h / 2 - 1)) @ Matrix.Diagonal((w, d, h + 2, 1))); mesh(bm, mat(wall), False); bm = bmesh.new(); V = [bm.verts.new(M @ Vector(q)) for q in ((-w * .56, -d * .58, h), (w * .56, -d * .58, h), (w * .56, d * .58, h), (-w * .56, d * .58, h), (-w * .56, 0, h + d * .42), (w * .56, 0, h + d * .42))]; [bm.faces.new([V[i] for i in f]) for f in ((0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5))]; mesh(bm, mat((.82, .85, .9)), False)
    bm = bmesh.new(); [bmesh.ops.create_cube(bm, size=1, matrix=M @ Matrix.Translation((a * w, -d / 2 - .02, h * b)) @ Matrix.Diagonal((w * .12, .1, h * .2, 1))) for a in (-.3, 0, .3) for b in ((.3, .72) if h > 5 else (.5,))]; mesh(bm, mat((.03, .035, .045), .2), False)
def ferry(x, y, s=1, yaw=0):
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(s, 4); hull, up, dk = mat((.10, .13, .18), .4), mat((.78, .78, .74), .5), mat((.04, .05, .06), .2); bm = bmesh.new(); n = 16; rows = []
    for i in range(n + 1): t = i / n * 2 - 1; b = 5.2 * (1 - abs(t) ** 3.2) + .35; rows.append([bm.verts.new(M @ Vector((t * 27, q * b, z))) for q, z in ((-.82, -1), (-1, 3.4 + t * t * 1.2), (1, 3.4 + t * t * 1.2), (.82, -1))])
    [bm.faces.new((a[k], b[k], b[k + 1], a[k + 1])) for a, b in zip(rows, rows[1:]) for k in range(3)]; bm.faces.new(rows[0]); bm.faces.new(rows[-1]); mesh(bm, hull, False)
    def bx(c, d, m): bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=M @ Matrix.Translation(c) @ Matrix.Diagonal((*d, 1))); mesh(bm, m, False)
    bx((0, 0, 5), (42, 8.6, 3), up); bx((0, 0, 5.4), (39, 8.8, 1), dk); bx((-1, 0, 8), (30, 7.2, 2.8), up); bx((-1, 0, 8.4), (28, 7.4, 1), dk); bx((9, 0, 11), (8, 8.6, 2.4), up); bx((9, 0, 11.4), (8.2, 8.8, 1), dk); bx((-7, 0, 11.6), (3.4, 3.4, 5), mat((.55, .09, .07), .5)); [tube([M @ Vector((a, 0, 9)), M @ Vector((a, 0, 18))], .16, dk) for a in (4, 16)]
def crowd(n, x, y, z=lambda x, y: 0, seed=2, face=0, s=1):
    R = random.Random(seed); ms = [mat(c) for c in ((.05, .05, .07), (.16, .07, .05), (.07, .10, .13), (.12, .11, .09), (.2, .18, .15))]
    for i in range(n): a, b = R.uniform(*x), R.uniform(*y); h = R.uniform(1.55, 1.85) * s; q = z(a, b); m = R.choice(ms); tube([(a, b, q), (a, b, q + h * .45), (a, b, q + h * .78), (a, b, q + h * .84)], [.13 * s, .21 * s, .22 * s, .1 * s], m, 8); ball((a, b, q + h * .93), (.1 * s, .1 * s, .13 * s), m, 12)
def harbor(name, old=False, people=0, boat=True, at=(-62, -84, 66), to=(6, 70, -4), fov=48, res=(840, 560), mountain=False, sky=(.62, .66, .72)):
    start(sky=sky, k=.9, power=1.4, sun=(-.6, -.3, .35)); land(coast, (-150, 150), (-90, 60), 120, mat((.78, .81, .86), .8, bump=.3, scale=.6)); ice = land(lambda x, y: .12 * noise.noise((x * .08, y * .08, 2)), (-900, 900), (52, 1900), 60, mat((.62, .68, .75), .35, bump=.6, scale=.09)); R = random.Random(8)
    for i in range(46): x, y = R.uniform(-75, 85), R.uniform(-28, 44); house(x, y, coast(x, y) - .5, R.uniform(7, 11), R.uniform(6, 8), R.uniform(3.4, 6.5), R.choice(((.5, .47, .42), (.32, .13, .10), (.62, .6, .55), (.2, .25, .28), (.42, .33, .22))), R.uniform(-.25, .25))
    firs(60, (-120, 120), (-50, -12), coast, 5, (6, 12)); wood = mat((.12, .09, .07))
    for x0 in (-8, 22): bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((x0, 78, 2)) @ Matrix.Diagonal((5, 62, .5, 1))); [bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((x0 + sx, 50 + 7 * k, .6)) @ Matrix.Diagonal((.45, .45, 3.4, 1))) for k in range(9) for sx in (-2.2, 2.2)]; mesh(bm, wood, False)
    boat and ferry(7, 92, .9, math.pi / 2)
    if people: crowd(people, (-60, 90), (125, 330), seed=4, s=1.25)
    if mountain:
        def top(x, y): d = math.hypot((x - 420) / 520, (y - 2300) / 380); return max(0, 1 - d) ** 1.3 * 620 * (1 + .25 * noise.noise((x * .004, y * .004, 2))) - 5
        land(top, (-300, 1200), (1850, 2800), 90, mat((.50, .55, .63)))
    snap(name, at, to, fov, res)
def pass_road(name):
    f = lambda x, y: (3.2 * min(1, max(0, (abs(x + 6 * math.sin(y * .02)) - 5) / 9)) + (0 if abs(x) < 14 else (abs(x) - 14) * .35)) + .3 * noise.noise((x * .2, y * .2, 1)) + y * .03
    start(k=.8, power=1.2); land(f, (-70, 70), (-10, 190), 130, mat((.80, .83, .88), .8, bump=.3, scale=5)); firs(150, (-60, 60), (30, 170), lambda x, y: f(x, y) if abs(x) > 14 else -40, 3); R = random.Random(5)
    for i in range(16):
        y = 8 + i * 7.5; x = -6 * math.sin(y * .02) - 1.9 + R.uniform(-.4, .4); z = y * .03; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(R.uniform(-.12, .12), 4, 'Z'); c = R.choice(((.10, .12, .16), (.30, .07, .06), (.45, .45, .44), (.09, .16, .12))); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=M @ Matrix.Translation((0, 0, .75)) @ Matrix.Diagonal((1.8, 4.4, .85, 1))); bmesh.ops.create_cube(bm, size=1, matrix=M @ Matrix.Translation((0, .1, 1.4)) @ Matrix.Diagonal((1.55, 2.3, .6, 1))); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.16, segments=3, affect='EDGES'); mesh(bm, mat(c, .3)); ball((x, y + .1, z + 1.72), (.85, 1.3, .2), mat((.82, .85, .9)), wob=.2, seed=i); ball((x, y - 1.7, z + 1.2), (.8, .7, .12), mat((.82, .85, .9)), wob=.2, seed=i); bm = bmesh.new(); [bmesh.ops.create_cube(bm, size=1, matrix=M @ Matrix.Translation((s * .65, -2.22, .85)) @ Matrix.Diagonal((.3, .08, .16, 1))) for s in (-1, 1)]; mesh(bm, mat((.35, .03, .02), .2), False)
    snap(name, (2.4, -7, 3.6), (-2.5, 40, 1.6), 44, (840, 560))
def sea(name, seed, wind=14, high=1.1, eye=7, pitch=-3, tint=(.012, .040, .050), sky=(.50, .58, .66), glow=.35, res=(900, 720), fov=46):
    """Open water under cloud, nothing else."""
    start(k=1, power=0); w = bpy.context.scene.world.node_tree; bg = w.nodes['Background']; c = w.nodes.new('ShaderNodeTexCoord'); m = w.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (1.6, 1.6, 9); m.inputs['Location'].default_value = (seed, seed * .3, 0); n = w.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.7; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .55
    r = w.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .70; r.color_ramp.elements[0].color = (*[a * .42 for a in sky], 1); r.color_ramp.elements[1].color = (*[min(1, a * 1.35 + glow * .2) for a in sky], 1); w.links.new(c.outputs['Generated'], m.inputs[0]); w.links.new(m.outputs[0], n.inputs['Vector']); w.links.new(n.outputs[0], r.inputs[0]); w.links.new(r.outputs[0], bg.inputs[0])
    me = bpy.data.meshes.new('sea'); o = bpy.data.objects.new('sea', me); bpy.context.scene.collection.objects.link(o); q = o.modifiers.new('o', 'OCEAN'); q.geometry_mode = 'GENERATE'; q.resolution = q.viewport_resolution = 16; q.spatial_size = 90; q.size = 1; q.repeat_x = 6; q.repeat_y = 14; q.wind_velocity = wind; q.wave_scale = high; q.wave_scale_min = .02; q.choppiness = 1.15; q.random_seed = seed; q.time = seed * 1.7; q.wave_alignment = .35
    x = mat(tint, .11, bump=.25, scale=2.4); x.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.33; me.materials.append(x); o.location = (-270, -40, 0); d = math.radians(pitch); snap(name, (0, 0, eye), (0, 100 * math.cos(d), eye + 100 * math.sin(d)), fov, res, samples=48)
PHOTOS = {
    'sea_1': lambda n: sea(n, 3), 'sea_2': lambda n: sea(n, 8, wind=22, high=2.4, eye=7, pitch=-4, sky=(.42, .45, .50)), 'sea_3': lambda n: sea(n, 12, wind=8, high=.5, eye=2.6, pitch=1, sky=(.60, .58, .56), res=(720, 900)),
    'ruth': lambda n: portrait(n, 3, room=(.34, .30, .22), turn=-14, coat=(.10, .20, .14), hat=(.52, .46, .36), scarf=(.42, .10, .09), hair=(.26, .24, .22), who=face('female', 'old', smile=.45, head__head_round=.5, head__head_age_incr=.8)),
    'boy': lambda n: portrait(n, 7, room=(.16, .20, .24), at=(.1, -3.4, 1.75), turn=22, coat=(.42, .08, .07), hat=(.06, .08, .16), scarf=(.10, .12, .18), who={**face('male', 'child', smile=.6), 'macrodetails/caucasian-male-young': .35}, hair=(.16, .09, .04), wide=.82),
    'man': lambda n: portrait(n, 11, turn=7, coat=(.13, .11, .09), hat=(.10, .10, .11), scarf=(.20, .21, .22), wide=1.16, bob=False, skin=(.13, .065, .04), who=face('male', 'young', 'african', smile=.3, head__head_square=.4)),
    'girl': lambda n: portrait(n, 15, turn=-18, coat=(.48, .33, .10), hat=(.55, .52, .50), scarf=(.14, .22, .34), hair=(.02, .015, .012), long=True, tilt=4, who=face('female', 'young', 'asian', smile=.7, head__head_oval=.4)),
    'old': lambda n: portrait(n, 19, turn=12, coat=(.08, .09, .15), hat=(.30, .08, .12), scarf=(.45, .43, .40), hair=(.62, .60, .58), who=face('male', 'old', smile=.3, head__head_rectangular=.5, head__head_age_incr=.8), bob=False),
    'hunter': lambda n: portrait(n, 23, turn=-26, coat=(.62, .20, .03), hat=(.65, .22, .03), scarf=(.12, .12, .10), bob=False, wide=1.06, hair=(.14, .08, .04), who=face('male', 'young', smile=.9, head__head_diamond=.4)),
    'harbor': lambda n: harbor(n), 'harbor_ice': lambda n: harbor(n, people=230, boat=False, at=(-30, 20, 30), to=(20, 190, 0), fov=50), 'harbor_mountain': lambda n: harbor(n, mountain=True, at=(-50, -84, 60), to=(40, 140, 14), fov=50),
    'pass': pass_road}
if __name__ == '__main__':
    for n in sys.argv[1:] or PHOTOS: PHOTOS[n](n)
