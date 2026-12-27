"""A summer cottage on a lake, shut for the winter. x 0 (the way in) to 620 (the back door), y -260 to 260, open to the roof: walls 235, ridge 390 along x.
python cottage.py look <picture,...> [full] [bare]     python cottage.py cloth  (the sheets anew)     python export_stop.py cottage
There is a sheet over everything. The list by the door says six were put on. There are seven. The dust sheets are real cloth: Blender lets them fall over plain
shapes (SHEETS) and the result is kept in <work>/cloth, made again when it is missing."""
import math, random, subprocess
import numpy as np
from stopkit import *
from farmhouse import shade, framed, puddle, cloth, casing, leaf, thumb, tin, lantern, fewer, split, kettle, boot, BRASS, NICKEL
from cottage_signs import SPOT
kit.GLOW.clear()
NAME, EVENTS, OUT = 'cottage', ['p_cottage_*'], (-14, -274, 634, 274)
L, W, H, RIDGE = 620, 260, 235, 390
GLOWS = {'CottageFire': ((1.0, .22, .03), 3.0), 'CottageEmber': ((1.0, .10, .012), .9), 'CottageFlame': ((1.0, .62, .26), 26.0), 'CottageNight': ((.30, .47, .85), .55)}
DARK, IRON, WHITE, PINE, OLD, GREEN = (.022, .021, .022), (.040, .038, .037), (.80, .79, .73), (.60, .54, .45), (1.06, 1.12, 1.14), (.20, .27, .22)
DOOR, WIN, BACK = (-165, -75), (40, 180, 90, 195), (-150, -62)
AX, AY = 474, 66         # the bed alcove: a partition at x = AX from y = AY to the wall, its opening 98 to 236
top = lambda y: H + (RIDGE - H) * (1 - abs(y) / W)
FLOOR = (0, W / 160 % 1)     # so that wet boards lie exactly on dry ones

# ---------------------------------------------------------------- the sheets
def under(name):
    """What a sheet falls on, in its own centimetres. Each looks to +x. Gives the shape, the size of the sheet, its middle and turn, and how fine it is."""
    m = Model('Under'); P_ = 'Plain'
    if name == 'Sofa': m.box((-38, -92, 8), (40, 92, 44), P_, bevel=5, seg=3); m.box((-44, -90, 20), (-20, 90, 84), P_, bevel=8, seg=4); [m.box((-40, s * 78, 20), (40, s * 100, 63), P_, bevel=8, seg=4) for s in (-1, 1)]; m.ball((8, -30, 46), (26, 32, 9), P_); m.ball((8, 34, 46), (26, 32, 7), P_); return m, (250, 318), (2, 4), 5, 4.2
    if name == 'Chair': m.box((-32, -30, 10), (36, 30, 42), P_, bevel=5, seg=3); m.extrude([(-40, 20), (-16, 20), (-24, 100), (-40, 104)], 1, -34, 34, P_); m.ball((-33, 0, 98), (10, 34, 9), P_); m.box((-34, 27, 20), (36, 45, 61), P_, bevel=7, seg=4); m.box((-34, -45, 20), (36, -27, 61), P_, bevel=7, seg=4); return m, (232, 214), (0, 0), -12, 3.8
    if name == 'Table': m.box((-40, -62, 71), (40, 62, 75), P_, bevel=1); [m.box((x - 3, y - 3, 0), (x + 3, y + 3, 72), P_, bevel=.5) for x in (-34, 34) for y in (-56, 56)]; m.at((6, 30, 75)); m.lathe([[12, 0], [12, 10], [7, 16], [5, 25], [.2, 26]], P_, seg=16); m.at((-8, -26, 75), (0, 0, 24)); m.box((-19, -14, 0), (19, 14, 12), P_, bevel=1); m.at(); return m, (190, 236), (0, 2), 3, 3.9
    if name == 'Lamp': m.lathe([[17, 0], [17, 3], [2.4, 5], [2.0, 128], [25, 129], [15, 160], [3, 161], [1.5, 168]], P_, seg=20); return m, (214, 208), (0, 0), 31, 3.6
    if name == 'Trunk': m.box((-23, -46, 2), (23, 46, 46), P_, bevel=2); m.box((-17, -40, 46), (15, 6, 66), P_, bevel=2); m.ball((0, 26, 50), (15, 13, 12), P_); return m, (166, 206), (4, 0), 7, 3.8
    # a chair, and on it a rolled mattress, a bag and a pail. That is all it is
    m.box((-22, -22, 41), (22, 22, 46), P_, bevel=1); [m.box((x - 2, y - 2, 0), (x + 2, y + 2, 42), P_, bevel=.4) for x in (-19, 19) for y in (-19, 19)]; m.box((-25, -20, 46), (-20, 20, 92), P_, bevel=1); m.ball((-8, 0, 68), (13, 18, 24), P_); m.ball((-9, 0, 95), (11.5, 24, 13), P_); m.ball((-6, 0, 108), (7, 8, 9), P_); m.ball((-1, 2.4, 123), (10.4, 8.8, 12.6), P_)
    [m.tube([(-9, s * 21, 95), (-1, s * 25, 76), (16, s * 17, 60)], [7, 6.4, 5], P_, seg=10) for s in (-1, 1)]; [m.tube([(-6, s * 10, 53), (27, s * 12, 55), (31, s * 13, 44)], [9, 8.4, 7], P_, seg=10) for s in (-1, 1)]; return m, (212, 200), (3, 0), 8, 3.3
SHEETS = {'Sofa': 0, 'Chair': 0, 'Table': 0, 'Sitter': 0, 'Lamp': 0, 'Trunk': 0}
def drape(name, frames=95):
    """Lets the sheet fall. Returns its points as a grid, in centimetres."""
    m, size, mid, turn, fine = under(name); nx, ny = int(size[0] / fine), int(size[1] / fine); C = bpy.context; sc = C.scene; sc.frame_start = 1; sc.frame_end = frames + 1; sc.gravity = (0, 0, -9.81)
    me = bpy.data.meshes.new('u'); bm = m.bm.copy(); bmesh.ops.triangulate(bm, faces=bm.faces[:]); [setattr(v, 'co', v.co / 100) for v in bm.verts]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); MODELS.pop('Under'); u = bpy.data.objects.new('u', me); C.collection.objects.link(u)
    fl = bpy.data.meshes.new('f'); fl.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)]); f = bpy.data.objects.new('f', fl); C.collection.objects.link(f)
    for o in (u, f): C.view_layer.objects.active = o; o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .006; o.collision.cloth_friction = 14; o.collision.use_culling = False
    r = np.random.default_rng(len(name)); a = math.radians(turn); z0 = max(v.co.z for v in me.vertices) + .035; V = []
    for j in range(ny + 1):
        for i in range(nx + 1): x, y = (i / nx - .5) * size[0], (j / ny - .5) * size[1]; V.append(((mid[0] + x * math.cos(a) - y * math.sin(a)) / 100, (mid[1] + x * math.sin(a) + y * math.cos(a)) / 100, z0 + .012 * math.sin(x * .06 + 1) * math.sin(y * .05) + r.uniform(0, .002)))
    s = bpy.data.meshes.new('s'); s.from_pydata(V, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]); o = bpy.data.objects.new('s', s); C.collection.objects.link(o); q = o.modifiers.new('cloth', 'CLOTH'); k = q.settings
    k.quality = 9; k.mass = .22; k.air_damping = 1.6; k.tension_stiffness = k.compression_stiffness = 22; k.shear_stiffness = 9; k.bending_stiffness = .16; k.tension_damping = k.compression_damping = 8; k.shear_damping = 6; k.bending_damping = .5; c = q.collision_settings; c.use_collision = True; c.distance_min = .008; c.collision_quality = 4; c.use_self_collision = True; c.self_distance_min = .009; c.self_friction = 6; q.point_cache.frame_start = 1; q.point_cache.frame_end = frames + 1
    for t in range(1, frames + 2): sc.frame_set(t)
    e = o.evaluated_get(C.evaluated_depsgraph_get()).to_mesh(); out = np.array([v.co[:] for v in e.vertices]).reshape(ny + 1, nx + 1, 3) * 100; [bpy.data.objects.remove(b) for b in (o, u, f)]; return out
def sheets(only=None):
    """Makes what is missing in <work>/cloth, in a Blender of its own."""
    os.makedirs(WORK + 'cloth', exist_ok=True)
    for n in SHEETS:
        if not os.path.exists(WORK + 'cloth/%s.npy' % n): subprocess.run([sys.executable, os.path.abspath(__file__), 'drape', n], check=True)
def finer(G_, k, rounds=2):
    """The cloth as it fell has teeth along its folds, one a square. This takes them off and lays a grid k times as fine through what is left."""
    G_ = G_.copy()
    for _ in range(rounds):
        for ax in (0, 1): A = np.moveaxis(G_, ax, 0); B = A.copy(); B[1:-1] = (A[:-2] + 2 * A[1:-1] + A[2:]) / 4; G_ = np.moveaxis(B, 0, ax)
    for ax in (0, 1):
        A = np.moveaxis(G_, ax, 0); n = len(A); t = np.linspace(0, n - 1, int((n - 1) * k) + 1); i = np.minimum(t.astype(int), n - 2); f = (t - i)[:, None, None]; a, b, c, d = A[np.maximum(i - 1, 0)], A[i], A[i + 1], A[np.minimum(i + 2, n - 1)]
        G_ = np.moveaxis(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3), 0, ax)
    return G_
def sheeted(name):
    k = 1.8 if name == 'Sitter' else 1.4; G_ = finer(np.load(WORK + 'cloth/%s.npy' % name), k); nv, nu = G_.shape[0] - 1, G_.shape[1] - 1; G_[..., 2] = np.maximum(G_[..., 2], .35); fine = under(name)[4] / k; MODELS.pop('Under'); m = Model('Cottage_Sheet' + name); T = (.80, .78, .71)
    f = lambda u, v: tuple(G_[int(round(v * nv)), int(round(u * nu))]); m.sheet(f, nu, nv, 'Canvas', T, size=(nu * fine, nv * fine)); shade(m, 0, lambda x, y, z: (.80 + .20 * min(1, z / 22), .78 + .22 * min(1, z / 26), .72 + .28 * min(1, z / 34)))
    E = [f(i / nu, 0) for i in range(nu)] + [f(1, j / nv) for j in range(nv)] + [f(1 - i / nu, 1) for i in range(nu)] + [f(0, 1 - j / nv) for j in range(nv)]; m.tube(E, .42, 'Canvas', tuple(.86 * q for q in T), seg=5, closed=True)     # the hem
    # what looks out below it
    if name == 'Sofa': [m.tube([(x, y, 0), (x, y, 9)], [2, 3], 'Wood', seg=9) for x in (-34, 34) for y in (-84, 84)]
    if name == 'Chair': [m.tube([(x, y, 0), (x, y, 11)], [1.6, 2.6], 'Wood', seg=9) for x in (-28, 30) for y in (-36, 36)]
    if name == 'Table': [m.at((x, y, 0)) and m.lathe([[2, 0], [2.8, 2], [2, 5], [2.8, 22], [3.2, 44], [2.4, 48]], 'Wood', (1.2, 1.1, 1), seg=12) for x in (-34, 34) for y in (-56, 56)]; m.at()
    if name == 'Sitter': [m.tube([(x, y, 0), (x * .96, y * .96, 30)], [1.5, 1.8], 'Wood', (1.3, 1.1, 1), seg=8) for x in (-19, 19) for y in (-19, 19)]
    if name == 'Lamp': m.lathe([[17, 0], [17.4, 1], [16, 2.6], [3, 4], [1.6, 8], [1.6, 124]], 'Steel', (.70, .54, .30), seg=22)
    return m
def hung(name, w, h, deep, seed):
    """A sheet nailed over shelves: along the top it goes forward over the board, then it hangs, with the edges of what is behind it showing through. Zero: its top, in the middle, the wall at x 0, the room at +x."""
    m = Model(name); r = random.Random(seed); a, b, c = (r.uniform(0, 6.3) for _ in range(3)); T = (.80, .78, .71); n = 9; tack = lambda u: abs(math.sin(math.pi * u * 4)) ** .8
    def f(u, v):
        y = (u - .5) * w * (1 - .035 * math.sin(math.pi * min(1, v * 1.1))); s = v * (h + deep)
        if s < deep: return (s + .5, y, .7 - 1.3 * tack(u) * (1 - s / deep) - .8 * (s / deep) ** 3)
        z = s - deep; q = min(1, z / 45); fold = 1.5 * math.sin(u * 38 + a + 1.2 * math.sin(z * .03)) + 1.1 * math.sin(u * 61 + b) + 2.2 * math.sin(u * 14 + c); edge = sum(2.4 * math.exp(-((z - e) / 5) ** 2) for e in (21,)); return (deep + .6 + q * (2.6 + 1.5 * fold) + edge * .6 - 3.2 * q * max(0, z / h - .72), y, -z + (2.8 * math.sin(u * 9 + c) + 1.4 * math.sin(u * 23 + b) + 5.0 * u) * (z / h) ** 2)
    m.sheet(f, 84, 40, 'Canvas', T, size=(w, h + deep)); E = [f(i / 42, 1) for i in range(43)]; m.tube(E, .42, 'Canvas', tuple(.86 * q for q in T), seg=5); [m.tube([f(e, j / 24) for j in range(25)], .4, 'Canvas', tuple(.86 * q for q in T), seg=5) for e in (0, 1)]
    [m.ball((1.2, (k / 4 - .5) * w * .98, .9), (.9, .9, .5), 'Plain', DARK, seg=8, rings=5) for k in range(5)]; return m

# ---------------------------------------------------------------- the building
def siding(m, ax, at, s, lo, hi, z1, joints, holes, seed, gable=False, b=14.6):
    """Boards laid lengthwise, 240 to 360 long, that meet behind the posts (joints). at: their face, the room on the side s."""
    r = random.Random(seed); z = 0; J = [j for j in joints if lo + 20 < j < hi - 20]; k = 0
    while z < z1:
        h = min(b, z1 - z); a, c = lo, hi
        if gable: q = (RIDGE + 8 - z) / (RIDGE - H) * W; a, c = max(lo, -q), min(hi, q)
        cu = [a]; k += 1
        while c - cu[-1] > 372:
            o = [j for j in J if 236 < j - cu[-1] < 366 and c - j > 60] if len(cu) > 1 else [j for j in J if 116 < j - a < 366 and c - j > 60]; o = o[(k * 2) % len(o)::] if len(cu) == 1 and o else o
            if not o: break
            cu.append(r.choice(o[:3]) if len(cu) == 1 else r.choice(o[-2:]))
        cu.append(c)
        for u, v in zip(cu, cu[1:]):
            t = r.uniform(.80, 1.12); w = r.uniform(-.05, .05); T = (.36 * t * (1 + w), .305 * t, .235 * t * (1 - w)); d = r.uniform(0, .35); sh = (r.random(), r.random()); P_ = [(u, v)]
            for h0, h1, e, f in holes:
                if e - 2 < z + h / 2 < f + 2: P_ = [x for p, q in P_ for x in ((p, min(q, h0)), (max(p, h1), q)) if x[1] - x[0] > 1]
            for p, q in P_: n0, n1 = sorted((at - s * d, at - s * 2.4)); m.box((n0, p + .1, z + .12) if ax == 'x' else (p + .1, n0, z + .12), (n1, q - .1, z + h - .12) if ax == 'x' else (q - .1, n1, z + h - .12), 'Pine', T, .35, seg=1, along=1 if ax == 'x' else 0, shift=sh)
        z += b
def shell():
    m = Model('Cottage_Shell'); m.sheet(lambda u, v: (u * L, -W + v * 2 * W, 0), 40, 34, 'Planks', (.82, .84, .84), size=(L, 2 * W), smooth=False)
    def dust(x, y, z): e = min(x, L - x, y + W, W - y); return (.55 + .45 * min(1, max(0, e) / 50)) * (.84 + .22 * math.exp(-(min(abs(y + 118), math.hypot(x - 480, y - 0) * .8) / 60) ** 2)) * (1 + .05 * math.sin(x * .17) * math.sin(y * .23))
    shade(m, 0, dust); m.box((-14, DOOR[0], -4), (0, DOOR[1], .3), 'Wood', (1.6, 1.4, 1.2), .4, along=1)
    # walls of boards laid lengthwise on the outside of the posts; one sees the posts
    for a, b in ((-W - 14, -W - 5.6), (W + 5.6, W + 14)): wall(m, 1, a, b, -14, L + 14, H + 6, [], 'Plain', DARK)
    XJ, YJ = (62, 124, 186, 248, 310, 372, 434, 496, 558), (-222, -186, -40, 20, 62, 124, 200, 236); [siding(m, 'y', s * (W + 4), -s, -4, L + 4, H + 5, XJ, [], 5 + s) for s in (-1, 1)]
    siding(m, 'x', -4, 1, -W - 4, W + 4, RIDGE + 6, YJ, [(*DOOR, 0, 206), WIN], 11, True); siding(m, 'x', L + 4, -1, -W - 4, W + 4, RIDGE + 6, YJ, [(*BACK, 0, 206)], 12, True)
    gab = lambda y: top(y) + 8
    wall(m, 0, -14, -5.6, -W - 6, W + 6, gab, [(*DOOR, 0, 206), WIN], 'Plain', DARK); wall(m, 0, L + 5.6, L + 14, -W - 6, W + 6, gab, [(*BACK, 0, 206)], 'Plain', DARK)
    P_ = (.46, .43, .39); n0 = len(m.bm.faces)
    def post(x, y, ax, z1, z0=0): m.box((x - 2.5, y, z0) if ax == 'y' else (x, y - 2.5, z0), (x + 2.5, y + (9 if y < 0 else -9), z1) if ax == 'y' else (x + (9 if x < 10 else -9), y + 2.5, z1), 'Pine', P_, .5, along=2)
    for x in (3, 62, 124, 186, 248, 310, 372, 434, 496, 558, 617):
        for y in (-W - 4, W + 4): post(x, y, 'y', H - 6)
    for x, ex in ((-4, (DOOR, WIN[:2])), (L + 4, (BACK,))):
        for y in (-222, -186, -40, -2, 20, 62, 124, 200, 236) if x < 0 else (-222, -180, -34, 20, 62, 124, 186, 236):
            hit = next((q for q in ex if q[0] - 5 < y < q[1] + 5), None); post(x, y, 'x', top(y) - 6, 0 if not hit or hit != WIN[:2] else 200); hit == WIN[:2] and post(x, y, 'x', 86)
        for q in ex: [post(x, q[0] - 5 if k == 0 else q[1] + 5, 'x', top(q[k]) - 8) for k in (0, 1)]; m.box((x, q[0] - 6, 206 if q != WIN[:2] else 197), (x + (9 if x < 0 else -9), q[1] + 6, 215 if q != WIN[:2] else 206), 'Pine', P_, .5, along=1)
        lo = [(-W, DOOR[0] - 7), (DOOR[1] + 7, W)] if x < 0 else [(-W, BACK[0] - 7), (BACK[1] + 7, W)]
        for a, b in lo: m.box((x, a, 0), (x + (9.6 if x < 0 else -9.6), b, 9), 'Pine', P_, .6, along=1); m.box((x + (.5 if x < 0 else -.5), a, 118), (x + (8.4 if x < 0 else -8.4), b, 123), 'Pine', P_, .5, along=1) if (a, b) != (DOOR[1] + 7, W) else [m.box((x + .5, *c, 118), (x + 8.4, *d, 123), 'Pine', P_, .5, along=1) for c, d in (((a,), (WIN[0] - 7,)), ((WIN[1] + 7,), (b,)))]
    for s in (-1, 1): y = s * (W + 4); m.box((0, y, 0), (L, y - s * 9.6, 9), 'Pine', P_, .6, along=0); m.box((0, y, H - 7), (L, y - s * 10, H + 3), 'Pine', P_, .6, along=0); m.box((0, y - s * .5, 118), (L, y - s * 8.4, 123), 'Pine', P_, .5, along=0)
    # roof: boards on rafters, tie beams across
    k = (RIDGE - H) / W
    for s in (-1, 1):
        m.sheet(lambda u, v, s=s: (-14 + u * (L + 28), s * (W + 14) * (1 - v), RIDGE + 9 - k * (W + 14) * (1 - v)), 16, 8, 'Planks', (.92, .97, 1.0), size=(L + 28, 320), smooth=False)
        for x in (31, 93, 155, 217, 279, 341, 403, 465, 527, 589): m.extrude([(s * (W + 4), H + 2), (s * (W + 4), H - 9), (s * 1, RIDGE - 10), (s * 1, RIDGE + 6), (s * (W + 4), H + 6)], 0, x - 2.6, x + 2.6, 'Pine', P_)
    m.box((-4, -1.8, RIDGE - 14), (L + 4, 1.8, RIDGE + 7), 'Pine', P_, .5, along=0)
    for x in (155, 310, 465): [m.box((x + d - 2.4, -W - 2, H - 3), (x + d + 2.4, W + 2, H + 12), 'Pine', P_, .7, along=1) for d in (-5.6, 5.6)]
    shade(m, n0, lambda x, y, z: 1 - .45 * math.exp(-(((x - 566) / 90) ** 2 + ((y - 4) / 70) ** 2 + ((z - 380) / 80) ** 2)))
    casing(m, 'x', 5, 1, *DOOR, 0, 206, 19, 9, GREEN); casing(m, 'x', L - 5, -1, *BACK, 0, 206, 19, 9, GREEN); casing(m, 'x', 5, 1, *WIN, 19, 9, GREEN); m.box((-2, WIN[0] - 12, 86), (15, WIN[1] + 12, 90.3), 'Paint', GREEN, .9, along=1)
    return m
def window():
    """Two sashes that slide, and outside them the shutter: boards with cracks, a bar across. What little night there is comes in between them."""
    m, g = Model('Cottage_Window'), Model('Cottage_Glass'); a, b, c, d = WIN; T = (.56, .56, .50)
    for k, (y0, y1) in enumerate(((a, 112), (108, b))):
        x = -6 + 3.4 * k
        for p, q, e, f in ((y0, y0 + 4.5, c, d), (y1 - 4.5, y1, c, d), (y0, y1, c, c + 5.5), (y0, y1, d - 4.5, d)): m.box((x - 1.5, p, e), (x + 1.5, q, f), 'Paint', T, .5, along=1 if q - p > 20 else 2)
        m.box((x - 1.1, y0, 141), (x + 1.1, y1, 143.4), 'Paint', T, .4, along=1); g.box((x - .15, y0 + 3, c + 4), (x + .15, y1 - 3, d - 3), 'Glass', bevel=0)
        f = Model('Cottage_Frost%d' % k)
        for e0, e1 in ((c + 5.5, 141), (143.4, d - 4.5)): f.card([(x + .4, y1 - 4.5, e0), (x + .4, y0 + 4.5, e0), (x + .4, y0 + 4.5, e1), (x + .4, y1 - 4.5, e1)], 'Frost')
    s = Model('Cottage_Shutter'); r = random.Random(5); y = a - 6
    while y < b + 5: w = r.uniform(12, 15); z = r.uniform(-1, 1); s.box((-18.4, y, c - 6 + z), (-16.2, min(b + 7, y + w), d + 6 + z), 'Pine', tuple(.42 * q * r.uniform(.8, 1.1) for q in (1, .96, .9)), .4, along=2); y += w + r.choice((.5, .7, 1.0, 1.7))
    for z in (106, 176): s.box((-21, a - 6, z), (-18.4, b + 6, z + 9), 'Pine', (.36, .34, .31), .4, along=1)
    s.add([(-40, a - 30, c - 30), (-40, b + 30, c - 30), (-40, b + 30, d + 30), (-40, a - 30, d + 30)], [[0, 1, 2, 3]], 'CottageNight')
    s.box((-46, a - 34, c - 34), (-41, b + 34, d + 34), 'Plain', DARK, 0); [s.box((-41, p, q), (-14, e, f), 'Plain', DARK, 0) for p, q, e, f in ((a - 34, c - 34, a - 7, d + 34), (b + 8, c - 34, b + 34, d + 34), (a - 34, d + 8, b + 34, d + 34), (a - 34, c - 34, b + 34, c - 8))]      # a dark box round it, so that only the cracks are light
def boards(name, w, h, tint, room=1, n=6):
    """A door of upright boards with a Z of battens on the inside. Zero is the hinge, it reaches to +y."""
    m = Model(name); q = w / n; r = random.Random(n)
    for i in range(n): m.box((-1.5, q * i + .15, 0), (1.5, q * (i + 1) - .15, h + r.uniform(-.3, .3)), 'Paint', tuple(k * r.uniform(.9, 1.08) for k in tint), .45, along=2)
    s = room
    for z in (22, 102, h - 34): m.box((s * 1.4, 3, z), (s * 4, w - 3, z + 13), 'Paint', tint, .6, along=1)
    for z0, z1 in ((35, 102), (115, h - 34)): m.add([(s * 3.7, 6, z0), (s * 3.7, 20, z0), (s * 3.7, w - 6, z1), (s * 3.7, w - 20, z1), (s * 1.4, 6, z0), (s * 1.4, 20, z0), (s * 1.4, w - 6, z1), (s * 1.4, w - 20, z1)], [[0, 1, 2, 3], [0, 4, 7, 3], [1, 5, 6, 2]], 'Paint', tint, along=1)
    for z in (28.5, h - 27.5): m.box((s * 4, -1, z - 1.8), (s * 4.7, 32, z + 1.8), 'Plain', IRON, .2); m.tube([(s * 4.4, -1.6, z - 4), (s * 4.4, -1.6, z + 4)], .9, 'Plain', IRON, seg=7)
    shade(m, 0, lambda x, y, z: (.6 + .4 * min(1, z / 24)) * (1 - .4 * math.exp(-(((y - w + 8) / 12) ** 2 + ((z - 100) / 24) ** 2))))
    m.at((s * 2.3, 0, 0)); thumb(m, w - 9, 98, s); m.at(); return m

# ---------------------------------------------------------------- the stove and what belongs to it
def stove():
    """A small box stove on a slab of field stones. Zero is its middle on the floor; its door is towards -x."""
    m = Model('Cottage_Stove'); P_ = 'Plain'; r = random.Random(3); G = (.24, .23, .21)
    for i in range(6):
        for j in range(5): m.at((-56 + 19 * i + r.uniform(-1, 1), -40 + 20 * j + r.uniform(-1, 1), 0), (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-9, 9))); a, b = r.uniform(8.4, 10), r.uniform(8.8, 10.4); m.box((-a, -b, -3), (a, b, 2.4 + r.uniform(-.5, .8)), 'Concrete', (lambda g: (g, .97 * g, .90 * g))(r.uniform(.55, 1.0)), 2.2, seg=2)
    m.at(); m.box((-66, -50, -1), (50, 50, 1.4), 'Concrete', (.35, .34, .32), .5)
    for x in (-24, 24):
        for y in (-13, 13): m.tube(curve([(x, y, 24), (x * 1.15, y * 1.3, 17), (x * 1.08, y * 1.2, 9), (x * 1.2, y * 1.4, 3)], 3), curve([3.4, 2.6, 1.9, 3.0], 3), P_, IRON, seg=8)
    m.box((-33, -17, 23), (31, 17, 58), P_, IRON, 2.4, seg=3); m.box((-37, -20, 57), (33, 20, 60.5), P_, (.05, .047, .045), 1.4, seg=3); m.box((-36, -19.5, 21), (33, 19.5, 24.5), P_, (.05, .047, .045), 1.2, seg=3)
    for s in (-1, 1): m.box((-24, s * 17, 30), (22, s * 18.1, 51), P_, (.045, .043, .041), .8); m.tube([(-20, s * 18, 33), (-8, s * 18.4, 48), (0, s * 18.6, 40), (8, s * 18.4, 48), (18, s * 18, 33)], .7, P_, (.06, .056, .052), seg=6)      # hills, cast into its sides
    for x in (-14, 12): m.at((x, 0, 60.4)); m.lathe([[11, 0], [11, .5], [10, .7], [9.7, .4], [9.2, .7], [.1, .8]], P_, (.055, .052, .05), seg=26, cap=False); m.at()
    m.box((-33.6, -11, 27), (-32.8, 11, 53), P_, (.012, .010, .010), 0); m.box((-35.4, -14, 25), (-32.8, -10.4, 56), P_, IRON, .6); m.box((-35.4, 10.4, 25), (-32.8, 14, 56), P_, IRON, .6); m.box((-35.4, -14, 52), (-32.8, 14, 56), P_, IRON, .6); m.box((-35.4, -14, 25), (-32.8, 14, 29), P_, IRON, .6)
    for i in range(6): m.box((-36, -10 + 3.7 * i, 29), (-34.4, -8.4 + 3.7 * i, 52), P_, IRON, .4)
    for i in range(40): y = r.uniform(-9.6, 9.6); q = r.uniform(.7, 1.5); m.at((-34.1 + r.uniform(-.4, .3), y, 30 + 7 * math.exp(-(y / 6) ** 2) * r.random()), (r.uniform(-50, 50), r.uniform(-20, 20), r.uniform(-30, 30))); m.box((-.7, -q, -.6 * q), (.7, q, .6 * q), r.choice(('CottageEmber', 'CottageEmber', 'CottageFire', P_, P_, P_)), (.03, .022, .02), bevel=.25, seg=1)
    m.at()      # it has burned down: no flame, no smoke over the roof
    m.box((-48, -16, 21), (-33, 16, 23.4), P_, (.05, .047, .045), .8); m.tube(curve([(-36, 13, 44), (-41, 13, 45), (-42, 13, 41)], 3), .7, 'Chrome', NICKEL, seg=6)
    m.tube([(22, 0, 60), (22, 0, 406)], 6.6, P_, (.060, .055, .052), seg=16); [m.tube([(22, 0, z), (22, 0, z + 2)], 7.2, P_, (.13, .075, .045), seg=16) for z in (62, 124, 186, 248, 310)]; m.at((22, 0, 372)); m.lathe([[7, 0], [17, 2], [17, 3], [7, 6]], 'Steel', (.5, .42, .34), seg=20); m.at()
    m.at((-12, 1, 61.2), (0, 0, 150)); kettle(m, (.10, .16, .28), 'Enamel'); m.at(); shade(m, 0, lambda x, y, z: (1.0, .94, .88)); return m
def woodpile():
    m = Model('Cottage_Wood'); r = random.Random(8)
    for j in range(4):
        for i in range(5 - j): split(m, (r.uniform(-3, 3), -26 + 12.6 * i + 6 * j, 6.4 + 9.4 * j), (90 + r.uniform(-14, 14) + 90 * r.randrange(4), r.uniform(-1, 1), r.uniform(-4, 4)), r.uniform(38, 46), r.uniform(7.6, 9.4), i + 9 * j)
    for i in range(20): m.at((r.uniform(-34, 26), r.uniform(-40, 40), .3), (0, 0, r.uniform(0, 180))); m.box((-r.uniform(1, 3), -.4, 0), (r.uniform(1, 3), .4, .5), 'Pine', (.8, .62, .45), 0)
    m.at()

# ---------------------------------------------------------------- the bed in its corner
def alcove():
    """A wall of boards with an opening, a bunk behind it, and half a curtain. Somebody has slept here, on the bare ticking."""
    m = Model('Cottage_Alcove'); T = (.70, .54, .37); o0, o1, oz = 98, 236, 196; n = 15; q = (W + 4 - AY) / n
    for i in range(n):
        y0, y1 = AY + q * i, AY + q * (i + 1)
        for z0, z1 in (((0, 236),) if y1 <= o0 + 3 or y0 >= o1 - 3 else ((oz, 236), (0, 34))): m.box((AX, y0 + .2, z0), (AX + 2.4, y1 - .2, z1), 'Pine', tuple(k * (.9 + .16 * ((i * 7) % 5) / 5) for k in T), .3, along=2)
    m.box((AX + 1, AY + 2.2, 0), (L + 4, AY + 3.4, 236), 'Plain', DARK, 0); siding(m, 'y', AY, -1, AX + 4, L + 4, 236, (), [], 21); m.box((AX - 2, AY - 2, 0), (AX + 5, AY + 5, 240), 'Pine', T, .7, along=2); m.box((AX - 1, AY, 232), (L + 4, W + 4, 237), 'Planks', (1.2, 1.05, .9), 0); m.box((AX - 3, AY - 2, 229), (AX + 3, W + 4, 239), 'Pine', T, .7, along=1)
    for a, b, c, d in ((o0 - 7, o0 + 1, 34, oz + 7), (o1 - 1, o1 + 7, 34, oz + 7), (o0 - 8, o1 + 8, oz, oz + 8), (o0 - 8, o1 + 8, 30, 37)): m.box((AX - 2.4, a, c), (AX + 4, b, d), 'Pine', T, .6, along=1 if b - a > 20 else 2)
    # drawers under the bunk
    for y0, y1 in ((101, 165), (169, 233)): m.box((AX - 1.6, y0, 7), (AX, y1, 28), 'Pine', T, .7, along=1); m.at((AX - 1.6, (y0 + y1) / 2, 18), (0, -90, 0)); m.lathe([[1, 0], [.9, 1.3], [2, 2.4], [1.8, 3.5], [.1, 4]], 'Wood', seg=12); m.at()
    x0, x1, y0, y1 = AX + 3, L - 6, 74, 250; m.box((x0, y0, 30), (x1, y1, 36), 'Pine', T, 0); r = np.random.default_rng(4)
    # the mattress has a hollow
    dip = lambda x, y: 4.2 * math.exp(-(((x - 548) / 24) ** 2 + ((y - 175) / 48) ** 2)) + 1.4 * math.exp(-(((x - 545) / 15) ** 2 + ((y - 222) / 14) ** 2)); u0, v0, u1, v1 = SPOT['tick']; N = 24
    def bed(i, j): u, v = i / N, j / N; e = min(1, 9 * min(u, 1 - u, v, 1 - v)) ** .5; return (x0 + 1 + (x1 - x0 - 2) * u, y0 + 1 + (y1 - y0 - 2) * v, 37 + 13 * e - dip(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v) + .5 * math.sin(i * 1.7) * math.sin(j * 1.9))
    m.add([bed(i, j) for j in range(N + 1) for i in range(N + 1)], [[j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i] for j in range(N) for i in range(N)], 'Cottage', uv=[[(u0 + (u1 - u0) * (i + a) / N, v0 + (v1 - v0) * (j + b) / N) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(N) for i in range(N)], smooth=True); m.box((x0, y0, 36), (x1, y1, 40), 'Canvas', (.5, .5, .5), 1)
    def pil(u, v): a = 6.2832 * u; t = math.pi * v; r_ = math.sin(t) ** .55; x = 26 * r_ * abs(math.cos(a)) ** .7 * np.sign(math.cos(a)); y = 17 * r_ * abs(math.sin(a)) ** .7 * np.sign(math.sin(a)); return (548 + x, 226 + y, 53 - 5.5 * math.cos(t) - (3.6 * math.exp(-((x / 11) ** 2 + (y / 9) ** 2)) if t > 1.57 else 0) + .5 * math.sin(3 * a))
    m.sheet(pil, 26, 14, 'Canvas', (.62, .60, .54), size=(80, 40))
    # the quilt, thrown back
    u0, v0, u1, v1 = SPOT['quilt']; N, M_ = 34, 26
    def qu(i, j): u, v = i / N, j / M_; x = x0 + 4 + 118 * u; y = 78 + 88 * v - 12 * u * v; f = 2.0 * math.sin(9 * v + 5 * u + 1) + 1.6 * math.sin(15 * u - 6 * v) + 7 * math.exp(-((v - .9) / .09) ** 2) + .8 * math.sin(31 * u + 11 * v); return (min(x, L - 7), y + 3 * math.sin(7 * u), 53.5 + max(-1.5, f * .8) - .5 * dip(x, y) - (16 * max(0, .07 - u) / .07 if u < .07 else 0))
    m.add([qu(i, j) for j in range(M_ + 1) for i in range(N + 1)], [[j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i] for j in range(M_) for i in range(N)], 'Cottage', uv=[[(u0 + (u1 - u0) * (i + a) / N, v0 + (v1 - v0) * (j + b) / M_ * .75) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(M_) for i in range(N)], smooth=True)
    k = Model('Cottage_Curtain'); k.tube([(AX - 5, o0 - 10, 190), (AX - 5, o1 + 10, 190)], 1.1, 'Wood', (1.6, 1.4, 1.2), seg=8); [k.box((AX - 6, y - 1, 187), (AX, y + 1, 193), 'Wood', (1.6, 1.4, 1.2), .3) for y in (o0 - 8, o1 + 8)]
    def cu(u, v): return (AX - 5 + (2.6 * math.sin(u * 40 + .9 * math.sin(4 * v)) + 1.0 * math.sin(u * 83 + 1)) * (.55 + .5 * v), 168 + (70 + 5 * v) * u + 1.5 * math.sin(6 * v + 9 * u), 191 - (158 + 2 * math.sin(9 * u)) * v)
    cloth(k, cu, 92, 14, 'Canvas', (.26, .10, .085), (110, 158), .3); [k.tube([(AX - 5 + 1.7 * math.cos(t), 170 + 9.6 * i, 190 + 1.9 * math.sin(t)) for t in np.linspace(0, 6.2832, 13)[:-1]], .25, 'Steel', BRASS, seg=5, closed=True) for i in range(8)]
    # above it, where the summer is kept: a lamp shade, a case, a ball, oars
    m.at((520, 100, 237), (0, 0, 8)); m.box((-24, -18, 0), (24, 18, 20), 'Carton', (.8, .7, .6), 1.4); m.tube([(-24.5, -5, 11), (-27, -4, 11), (-27, 4, 11), (-24.5, 5, 11)], .8, 'Wood', seg=6); [m.box((-24.6, s * 12 - 1.4, -.1), (24.6, s * 12 + 1.4, 20.6), 'Wood', (.9, .8, .7), .3) for s in (-1, 1)]; m.at((508, 160, 237)); m.lathe([[17, 0], [9, 19], [8.6, 19], [16.6, 0]], 'Canvas', (.55, .42, .25), seg=24, cap=False); m.ball((44, 26, 12), 12, 'Plain', (.45, .10, .07), seg=18, rings=12); m.at(); return m

# ---------------------------------------------------------------- the counter, and the walls
def key(m, r, x, y, z, big=1.):
    m.at((x, y, z), (r.uniform(-70, 70), r.uniform(-70, 70), r.uniform(0, 360))); t = r.choice(((.95, .68, .30), (.75, .75, .72), (.55, .50, .44), (.40, .26, .16))); b = big
    m.tube([(1.1 * b * math.cos(a), 1.0 * b * math.sin(a), 0) for a in np.linspace(0, 6.2832, 9)[:-1]], .22 * b, 'Steel', t, seg=4, closed=True); m.tube([(1.1 * b, 0, 0), (4.6 * b, 0, 0)], .24 * b, 'Steel', t, seg=5); m.box((3.4 * b, 0, -.12), (4.5 * b, .95 * b, .12), 'Steel', t, 0)
def counter():
    """Against the wall at -y, x 440 to 606: a cupboard, a basin, a pump that was drained. The jar of keys is there, and the book in which guests write."""
    m = Model('Cottage_Counter'); C = GREEN; y0 = -W + 4; m.box((442, y0, 7), (604, -207, 84), 'Paint', C, .5, along=0); m.box((438, y0 - 3, 84), (608, -201, 88), 'Pine', (.66, .52, .37), .9, along=0); m.box((446, y0, 0), (600, -212, 8), 'Plain', DARK, .3)
    for i in range(3):
        a = 445 + 53 * i; b = a + 50
        for p, q, e, f in ((a, a + 7, 10, 64), (b - 7, b, 10, 64), (a, b, 10, 18), (a, b, 56, 64)): m.box((p, -207, e), (q, -204.6, f), 'Paint', C, .4, along=0 if q - p > 20 else 2)
        m.box((a, -207, 67), (b, -204.4, 81), 'Paint', C, .7, along=0)
        for x, z in (((a + b) / 2, 74), (b - 3.5, 38)): m.at((x, -204.4, z), (-90, 0, 0)); m.lathe([[.9, 0], [.8, 1.2], [1.8, 2.3], [1.6, 3.3], [.1, 3.7]], 'Wood', (1.5, 1.2, 1), seg=12); m.at()
    m.at((556, -230, 88)); m.lathe([[11, 0], [12, .6], [19.4, 9.6], [21.4, 10.6], [21.2, 11.2], [18.8, 10.2], [11.6, 1.6], [.1, 1.3]], 'Enamel', (.92, .92, .88), seg=32, cap=False); m.at((588, -238, 88)); R_ = (.22, .06, .045); m.lathe([[6, 0], [6, 1.6], [3.6, 2.4], [3.6, 20], [4.6, 22], [4.6, 25], [3.4, 26]], 'Enamel', R_, seg=18); m.tube(curve([(-2, 0, 17), (-10, 0, 18), (-16, 0, 15), (-17, 0, 10)], 4), 1.9, 'Enamel', R_, seg=9); m.tube(curve([(0, 0, 25), (6, 6, 34), (9, 16, 34), (10, 28, 24)], 4), 1.1, 'Enamel', R_, seg=8); m.at()
    # shelves over it
    for z in (134, 166): m.box((446, y0 - 2, z), (600, y0 + 17, z + 2.4), 'Pine', (.66, .52, .37), .5, along=0); [m.extrude([(y0 - 1, z), (y0 + 14, z), (y0 - 1, z - 13)], 0, x - 1.2, x + 1.2, 'Pine', (.66, .52, .37)) for x in (456, 590)]
    r = random.Random(2)
    for i, (x, k) in enumerate(((456, 0), (468, 1), (480, 0), (493, 2), (520, 1))): m.at((x, y0 + 8 + r.uniform(-2, 2), 136.4), (0, 0, r.uniform(-30, 30))); tin(m, 4.4, 10.4, 'soup%d' % k, SPOT, 'Cottage', seg=16)
    m.at((468, y0 + 8.4, 148.6), (0, 0, 12)); tin(m, 4.4, 10.4, 'soup0', SPOT, 'Cottage', seg=16)
    for i in range(5): m.at((542 + 11 * i, y0 + 9, 136.4), (0, 0, 40 * i)); m.lathe([[4.0, 0], [4.2, .3], [3.2, 7.4], [2.9, 7.8], [2.6, 8.2], [.1, 8.2]], 'Enamel', ((.75, .74, .68), (.13, .20, .30), (.40, .10, .07))[i % 3], seg=16, cap=False)
    for i in range(4): m.at((462, y0 + 9, 168.4 + 1.3 * i)); m.lathe([[6, 0], [10.6, 1.8], [10.7, 2.2], [6, .7], [.1, .6]], 'Enamel', (.75, .74, .68), seg=22, cap=False)
    m.at((492, y0 + 9, 168.4)); m.lathe([[7, 0], [7.4, 9], [6.8, 11], [2, 13], [1.6, 15], [.1, 15.4]], 'Enamel', (.13, .20, .30), seg=22, cap=False); m.at((520, y0 + 9, 168.4), (0, 0, -20)); m.box((-9, -6, 0), (9, 6, 15), 'Carton', (.9, .8, .7), .5); m.at((548, y0 + 9, 168.4)); m.lathe([[4, 0], [4, 16], [1.6, 21], [1.5, 26], [1.9, 26.4], [.1, 27]], 'Glass', seg=14, cap=False); m.at((572, y0 + 8, 168.4)); m.lathe([[5.4, 0], [5.4, 12], [5.8, 12.4], [5.8, 14], [.1, 14.4]], 'Steel', (.5, .42, .36), seg=18, cap=False); m.at()
    j = Model('Cottage_Jar'); r = random.Random(12); q = 7.4; j.lathe([[q - .6, 0], [q, .7], [q, 17], [q - 1.4, 19.6], [q - 1.4, 21.4], [q - 1.7, 21.4], [q - 1.7, 19.4], [q - .4, 16.8], [q - .4, .9], [.1, .8]], 'Glass', seg=26, cap=False)
    for i in range(46): a, b = r.uniform(0, 6.28), 4.0 * r.random() ** .5; key(j, r, b * math.cos(a), b * math.sin(a), 2.6 + .24 * i + r.uniform(0, .8), r.uniform(.72, 1.0))
    j.at(); u0, v0, u1, v1 = SPOT['jar']; n = 8; A = [math.pi / 2 - .75 + 1.5 * i / n for i in range(n + 1)]; j.add([((q + .07) * math.cos(a), (q + .07) * math.sin(a), z) for a in A for z in (5, 11.5)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], 'Cottage', uv=[[(u1 + (u0 - u1) * i / n, v0), (u1 + (u0 - u1) * (i + 1) / n, v0), (u1 + (u0 - u1) * (i + 1) / n, v1), (u1 + (u0 - u1) * i / n, v1)] for i in range(n)], smooth=True)
    j.at((12, 9, 0), (0, 86, 60)); j.lathe([[q - 1, -.6], [q - .8, .8], [.1, .9]], 'Steel', BRASS, seg=20, cap=False); j.at()       # the lid lies beside it
    for i, (x, y, a) in enumerate(((-13, 5, 20), (-17, -3, -35), (14, -7, 100), (-9, 12, 160))): j.at((x, y, .12), (0, 0, a)); j.card([(2.6, -4.6, 0), (2.6, 4.6, 0), (-2.6, 4.6, 0), (-2.6, -4.6, 0)][::-1], 'Cottage', SPOT['tag%d' % i]); j.at(); key(j, r, x + 5 * math.cos(math.radians(a + 90)), y + 5 * math.sin(math.radians(a + 90)), .5, 1.1)
    j.at()
    g = Model('Cottage_Guests'); g.box((-15, -21, 0), (15, 21, .8), 'Plain', (.05, .08, .06), .25); u0, v0, u1, v1 = SPOT['guest']; um = (u0 + u1) / 2; k = 8      # read looking to -y: right is +x... it lies open to whoever stands before the counter
    for s in (-1, 1): h = lambda t: (s * (.2 + 19.6 * t), 1.0 + 1.5 * min(1, 6 * t) ** .5 - .5 * t); g.add([(h(i / k)[0], y, h(i / k)[1]) for i in range(k + 1) for y in (13.5, -13.5)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(k)], 'Cottage', uv=[[(um + s * (u1 - um) * i / k, v0), (um + s * (u1 - um) * (i + 1) / k, v0), (um + s * (u1 - um) * (i + 1) / k, v1), (um + s * (u1 - um) * i / k, v1)] for i in range(k)], smooth=True); g.box((s * .5, -13.6, .7), (s * 19.6, 13.6, 1.4), 'Plain', (.7, .65, .5), .1)
    g.tube([(6, -4, 2.6), (15, 9, 2.3)], .35, 'Plain', (.05, .06, .16), seg=6); return m
def pike():
    """A stuffed pike on its board, 96 long. Looks to -y when hung on a wall at +y... zero is the middle of the board's back, it looks to +x and swims to the reader's left."""
    m = Model('Cottage_Pike'); pr = [(54 * math.cos(t) * (1 + .03 * math.cos(6 * t)), 13.5 * math.sin(t) * (1 + .05 * math.cos(4 * t))) for t in np.linspace(0, 6.2832, 49)[:-1]]; m.extrude(pr, 0, 0, 1.8, 'Wood', (1.2, 1.1, 1))
    S_ = [(47, 1.0, 1.1, 0), (43, 1.8, 1.8, .2), (38, 2.6, 2.6, .3), (32, 3.6, 4.0, .3), (26, 4.2, 5.2, 0), (14, 4.6, 6.3, -.2), (0, 4.7, 6.7, -.3), (-14, 4.4, 6.4, -.2), (-26, 3.4, 5.0, .2), (-34, 2.2, 3.2, .6), (-39, 1.4, 2.5, .8), (-41, .9, 2.6, .8)]; n = 20; nn = len(S_) - 1
    def body(u, v): t = v * nn; i = min(nn - 1, int(t)); f = t - i; y, a, b, z = [S_[i][k] + (S_[i + 1][k] - S_[i][k]) * f for k in range(4)]; w = 6.2832 * u; return (6.4 + a * math.cos(w), y, z + b * math.sin(w) + (1.2 if y < -20 else 0) * 0)
    m.sheet(body, n, 44, 'Plain', (1, 1, 1), size=(30, 90)); m.bm.faces.ensure_lookup_table(); r = random.Random(4)
    for f in m.bm.faces:
        if m.mats[f.material_index] != 'Plain': continue
        for l in f.loops: x, y, z = l.vert.co; h = min(1, max(0, (z + 5.4) / 9)); c = [(.50, .46, .30)[k] * (1 - h) + (.075, .095, .045)[k] * h for k in range(3)]; sp = math.sin(y * 1.45 + 2 * math.sin(z * .9)) * math.sin(z * 1.7 + y * .32); c = [q * (1.9 if sp > .55 and .12 < h < .95 and y < 30 else 1) for q in c]; l[m.col] = (*c, 1)
    def fin(P_, t=(.20, .12, .05)): c = np.mean(P_, 0); m.add([tuple(p) for p in P_] + [tuple(np.add(p, (.5, 0, 0))) for p in P_], [list(range(len(P_))), list(range(len(P_), 2 * len(P_)))[::-1]], 'Plain', t)
    fin([(6.4, -40, 2.6), (6.4, -50, 9.5), (6.4, -48, 5), (6.4, -46.5, .8), (6.4, -48, -3.4), (6.4, -50, -8), (6.4, -40, -1.6)]); fin([(6.4, -20, 5.2), (6.4, -25, 11), (6.4, -33, 10.4), (6.4, -34, 3.6)]); fin([(6.4, -21, -4.8), (6.4, -27, -10), (6.4, -33, -8.6), (6.4, -33, -2.4)]); fin([(10.4, 20, -3), (12.6, 13, -7.6), (11.6, 11, -5), (10.6, 15, -2.4)]); fin([(9, -2, -6), (10.6, -9, -10.4), (9.4, -10, -7.4)])
    m.tube([(9.2, 45.6, .6), (10.1, 40, -.2), (10.4, 34, -.6)], .32, 'Plain', DARK, seg=5); [m.tube([(9.4 + .03 * i, 45 - 1.25 * i, .3), (9.6 + .03 * i, 45 - 1.25 * i, 1.6 - .1 * (i % 3))], [.2, .03], 'Plain', (.9, .88, .78), seg=4) for i in range(8)]
    m.ball((9.6, 35.4, 2.9), (.9, 1.3, 1.3), 'Plain', (.85, .55, .10), seg=12, rings=8); m.ball((10.2, 35.5, 2.9), (.5, .7, .7), 'Plain', (.01, .01, .01), seg=10, rings=7); m.tube(curve([(10.4, 28.6, 4), (11.0, 26.6, 0), (10.4, 28.2, -4)], 5), .3, 'Plain', (.05, .06, .03), seg=5)
    [m.tube([(1.6, y, 0), (6, y, 0)], .8, 'Steel', (.5, .5, .5), seg=6) for y in (-16, 18)]; framed(m, (1.6, 0, -10.6), 0, 26, 5.2, 'plate', 0, None, mat='Cottage', spot=SPOT); return m
def paddle(name, tint, blade, l=148):
    """Zero is the tip of the blade on the floor, it leans on nothing yet: upright, flat to x."""
    m = Model(name); m.tube([(0, 0, 48), (0, 0, 80), (0, 0, l - 9)], [1.5, 1.45, 1.4], 'Pine', tint, seg=9); m.tube([(0, -5, l - 3), (0, -3, l - 1), (0, 3, l - 1), (0, 5, l - 3)], [1.3, 1.6, 1.6, 1.3], 'Pine', tint, seg=8); m.tube([(0, 0, l - 12), (0, 0, l - 2)], [1.4, 2.2], 'Pine', tint, seg=8)
    P_ = [(.2, 0), (3.6, .8), (6.6, 5), (8, 14), (7.8, 26), (6.4, 36), (3.4, 45), (1.4, 51)]; n = len(P_) * 2; O = [(w, z) for w, z in P_] + [(-w, z) for w, z in P_[::-1]]
    for s in (-1, 1): m.add([(s * .35, w, z) for w, z in O] + [(s * (1.1 - .012 * z * .5), w * .35, z) for w, z in O], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i for i in range(n)]], 'Paint' if blade else 'Pine', blade or tint, smooth=True)
    m.add([(s * .35, w, z) for s in (-1, 1) for w, z in O], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'Pine', tint); return m
def canoe():
    """Bottom up on the tie beams, where it was put in the fall. Zero is its middle at the gunwale; it lies along x, 420 long."""
    m = Model('Cottage_Canoe'); C = (.30, .10, .07); a, b, d = 206, 41, 34
    def hull(u, v, k=1.): x = (2 * u - 1) * a * (1 - .0 * v); t = abs(2 * u - 1); w = b * k * (1 - t ** 2.6) ** .8 + .3; q = math.pi * v; rise = 11 * t ** 5; return (x * (1 + .012 * math.sin(q)), w * math.cos(q) * (1 + .06 * math.sin(q)), (d * k * (1 - .0 * t)) * math.sin(q) ** .62 * (1 - .10 * t ** 4) - rise * (1 - math.sin(q)))
    m.sheet(lambda u, v: hull(u, v), 44, 16, 'Paint', C, size=(420, 130)); m.sheet(lambda u, v: tuple(np.multiply(hull(u, v, .965), (.985, 1, 1))), 40, 12, 'Pine', (.62, .46, .30), size=(420, 130))
    for s in (0, 1): m.tube([hull(i / 40, s) for i in range(41)], 1.3, 'Wood', (1.5, 1.2, 1), seg=7)
    m.tube([(x, 0, d + (.6 if abs(x) < 160 else -.5 - (abs(x) - 160) * .04)) for x in range(-196, 197, 14)], .9, 'Wood', (1.3, 1, .9), seg=6)
    for x in (-78, 0, 84): w = b * (1 - (abs(x) / a) ** 2.6) ** .8 - 1; m.box((x - 3, -w, -.6), (x + 3, w, 1.4), 'Wood', (1.5, 1.2, 1), .5, along=1)
    shade(m, 0, lambda x, y, z: 1.0 + .5 * max(0, math.sin(x * .5) * math.sin(y * .9 + z)) ** 6); return m
def onwalls():
    m = Model('Cottage_Walls'); fr = lambda at, yaw, w, h, k, t=0, f='Pine', e=2, **q: framed(m, at, yaw, w, h, k, t, f, e, mat='Cottage', spot=SPOT, **q); pin = lambda x, y, z: m.ball((x, y, z), .55, 'Steel', BRASS, seg=6, rings=5)
    fr((5.4, -56, 150), 0, 25, 35, 'list', 1.5, None); pin(6, -56, 166); fr((5.2, -14, 160), 0, 44, 30, 'lake', -1, 'Pine', 1.8, tint=(.5, .38, .28)); fr((8.4, -120, 224), 0, 66, 21, 'house', 0, 'Paint', 1.4, tint=GREEN)
    for x, z, k, t in ((248, 168, 'photo0', 1), (310, 170, 'photo2', -2), (186, 172, 'photo1', 1.5)): fr((x, W - 5.2, z), -90, 25, 18.5, k, t, ('Wood', 'Pine', 'Wood')[int(x) % 3], 1.8)
    fr((L - 5.2, 20, 150), 180, 26, 34, 'calendar', -1.5, None); pin(L - 6, 20, 165.5)
    k = 24; u0, v0, u1, v1 = SPOT['gauge']; q = 9; m.at((5.6, 20, 142)); V = [(1.4, -q * math.cos(2 * math.pi * i / k), q * math.sin(2 * math.pi * i / k)) for i in range(k)]; m.add(V, [list(range(k))], 'Cottage', uv=[[((u0 + u1) / 2 + (u1 - u0) / 2 * .97 * math.cos(2 * math.pi * i / k), (v0 + v1) / 2 + (v1 - v0) / 2 * .97 * math.sin(2 * math.pi * i / k)) for i in range(k)]]); m.at((5.6, 20, 142), (0, 90, 0)); m.lathe([[10, -1], [10, 1.6], [9, 2.2], [8.8, 1.5]], 'Steel', BRASS, seg=26, cap=False); m.at()
    # a shelf of games over the sofa; a peg with a life jacket, a slicker, a straw hat
    y0 = W + 4; m.box((140, y0 - 27, 126), (330, y0, 128.6), 'Pine', (.66, .52, .37), .6, along=0); [m.extrude([(y0, 126), (y0 - 22, 126), (y0, 106)], 0, x - 1.3, x + 1.3, 'Pine', (.66, .52, .37)) for x in (186, 248, 310)]
    def game(x, y, z, a, w, d, h, side, top_, c):
        m.at((x, y, z), (0, 0, a)); m.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), 'Carton', c, .35); m.card([(w / 2 - .3, -d / 2 - .1, .4), (-w / 2 + .3, -d / 2 - .1, .4), (-w / 2 + .3, -d / 2 - .1, h - .4), (w / 2 - .3, -d / 2 - .1, h - .4)], 'Cottage', SPOT[side]); top_ and m.card([(w / 2 - .3, -d / 2 + .3, h + .1), (-w / 2 + .3, -d / 2 + .3, h + .1), (-w / 2 + .3, d / 2 - .3, h + .1), (w / 2 - .3, d / 2 - .3, h + .1)], 'Cottage', SPOT[top_]); m.at()
    z = 128.6
    for i, (s, w, h, c, a) in enumerate((('side0', 40, 5, (.3, .7, .6), 2), ('side1', 38, 4.6, (1, .4, .2), -4), ('side3', 34, 5.4, (.6, .2, .2), 3), ('side2', 39, 4.6, (.4, .35, .7), -2))): game(208 + i, y0 - 14, z, a, w, 24, h, s, {3: 'game2'}.get(i), c); z += h + .1
    game(262, y0 - 14, 128.6, -3, 33, 22, 6, 'side5', None, (1, .9, .5)); game(263, y0 - 14, 134.7, 6, 22, 16, 4, 'side4', None, (.5, .8, 1)); r = random.Random(4); x = 288
    for i in range(9): w = r.uniform(2.2, 4.4); h = r.uniform(15, 20); m.at((x, y0 - 10, 128.6), (0, 0, 0)); m.box((0, -7, 0), (w, 7, h), 'Plain', r.choice(((.20, .06, .05), (.06, .11, .10), (.17, .13, .07), (.08, .09, .16), (.25, .20, .12))), .3); x += w + .15
    m.at(); m.box((20, -W - 4, 168), (150, -W + 6.4, 177), 'Pine', (.66, .52, .37), .6, along=0)
    for x in (34, 62, 92, 126): m.tube([(x, -W + 6, 173), (x, -W + 12, 174), (x, -W + 14, 177)], .9, 'Wood', (1.5, 1.2, 1), seg=7)
    o = (.62, .19, .035); yy = -W + 14       # life jacket
    for s in (-1, 1): m.sheet(lambda u, v, s=s: (34 + s * (7.6 + 6.4 * math.sin(6.2832 * u) ** 1 * (.9 + .1 * v)), yy + 4 + 4.6 * math.cos(6.2832 * u) * (.7 + .3 * abs(math.sin(v * 9.42))) , 172 - 52 * v), 16, 20, 'Canvas', o, size=(40, 52)); m.tube([(34 + s * 7, yy + 4, 171), (34 + s * 5, yy + 1, 176), (34, yy - 1, 177)], [5, 4, 3], 'Canvas', o, seg=9)
    [m.tube([(20, yy + 8.6, z), (34, yy + 9.6, z - .6), (48, yy + 8.6, z)], .8, 'Canvas', (.7, .66, .52), seg=6) for z in (134, 156)]
    def slick(u, v): a = 6.2832 * u; w = 4 + 15 * min(1, 4 * v) ** .6 + 5 * v; d = 3.4 + 4 * min(1, 4 * v) + 2 * v; f = 1.3 * math.sin(5 * a + 3 * v) * (.3 + v) + .7 * math.sin(9 * a - 4 * v); return (80 + (w + f) * math.sin(a), max(-W + 5, yy + 1 + (d + f) * math.cos(a)), 176 - 88 * v - 5 * abs(math.sin(a)) ** 3 * min(1, 5 * v))
    m.sheet(slick, 40, 18, 'Plain', (.60, .40, .05), size=(100, 88)); m.sheet(lambda u, v: (lambda p: (p[0] * 1.0 + (p[0] - 80) * .05, p[1] + 1, p[2] + 1))(slick(u, .02 + .10 * v)), 26, 3, 'Plain', (.42, .27, .035), size=(40, 9)); m.tube([(80, yy + 11.4 + 1.8 * v, 168 - 78 * v) for v in np.linspace(0, 1, 9)], .5, 'Plain', (.36, .23, .03), seg=5)
    m.at((126, yy, 171), (72, 0, 0)); m.lathe([[19, 0], [18, 1], [10, 1.6], [9.4, 7], [7, 10], [.1, 10.6]], 'Canvas', (.70, .54, .28), seg=26, cap=False); m.at(); return m
def rods():
    m = Model('Cottage_Rods'); [(m.tube([(0, y, 0), (110, y + 2, 1.5), (218, y + 5, 0)], [.9, .6, .25], 'Wood', (1.7, 1.4, 1), seg=6), m.tube([(0, y, 0), (26, y + .4, .3)], 1.4, 'Canvas', (.55, .42, .26), seg=8), m.ball((31, y + 1, -3), (3, 1.6, 3), 'Chrome', NICKEL, seg=12, rings=8)) for y in (0, 7, 16)]
def onfloor():
    """Wet steps from the door to one of the sheets, a rug, the place where a chair used to be, what blew in."""
    m = Model('Cottage_Steps'); wet = (.30, .29, .29)
    sole = [(13.6 * math.cos(t) + 1, (4.4 + .8 * math.cos(t - .4)) * math.sin(t) * (1 - .22 * math.exp(-((math.cos(t) + .25) / .3) ** 2))) for t in np.linspace(0, 6.2832, 25)[:-1]]
    C = curve([(30, -122, 0), (120, -112, 0), (212, -72, 0), (290, 10, 0), (322, 78, 0)], 24); D = [0]; [D.append(D[-1] + math.dist(C[i], C[i + 1])) for i in range(len(C) - 1)]; T_ = D[-1]; P_ = []; k = 0; d = 6
    while d < T_ - 16: i = min(len(C) - 2, int(np.searchsorted(D, d))); a = math.atan2(C[i + 1][1] - C[i][1], C[i + 1][0] - C[i][0]); s = 1 if k % 2 else -1; P_.append((C[i][0] - s * 8.5 * math.sin(a), C[i][1] + s * 8.5 * math.cos(a), math.degrees(a) + 6 * s)); d += 40; k += 1
    P_ += [(334, 92, 196), (328, 113, 206)]        # and here they turned round, side by side, heels to the chair
    r = random.Random(6)
    for n, (x, y, a) in enumerate(P_):
        a = math.radians(a); c, s = math.cos(a), math.sin(a); W_ = lambda p, z: (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, z); m.add([W_(p, .16) for p in sole], [list(range(24))], 'Planks', wet, shift=FLOOR); m.add([W_((p[0] * .94, p[1] * .92), .3) for p in sole], [list(range(24))], 'Glass')
        q = r.uniform(3, 7) * (1.4 if n > len(P_) - 3 else 1); puddle(m, x - 6 * c + r.uniform(-3, 3), y - 6 * s + r.uniform(-3, 3), q, q * .7, n, .13, FLOOR)
        for _ in range(3): b = r.uniform(.4, 1.2); m.ball((x + r.uniform(-15, 15), y + r.uniform(-9, 9), .1), (b * 1.5, b * 1.2, b * .4), 'Snow', seg=6, rings=4)
    m = Model('Cottage_Rug'); u0, v0, u1, v1 = SPOT['rug']; n = 20; f = lambda i, j: (-70 + 140 * i / n, -48 + 96 * j / n, .5 + .35 * math.sin(i * .9) * math.sin(j * .7) + (3.4 * math.exp(-((i - 17 - j * .1) / .9) ** 2)) + (2.5 if i == n and j > 15 else 0)); m.add([f(i, j) for j in range(n + 1) for i in range(n + 1)], [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(n) for i in range(n)], 'Cottage', uv=[[(u0 + (u1 - u0) * (i + a) / n, v0 + (v1 - v0) * (j + b) / n) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(n) for i in range(n)], smooth=True)
    for s in (-1, 1): [m.tube([(s * 70, -46 + 4 * j, .7), (s * (74 + (j % 3)), -46 + 4 * j + (j % 2), .3)], .3, 'Wool', (.4, .36, .28), seg=4) for j in range(24)]
    m = Model('Cottage_Blown'); r = np.random.default_rng(9); ph = r.uniform(0, 6.3, 6); y0, y1 = DOOR
    def bl(u, v): y = y0 - 6 * u + (y1 - y0 + 12 * u) * v; e = min(1, 7 * v, 7 * (1 - v)) ** .6; reach = 50 + 16 * math.sin(5 * v + ph[0]) + 9 * math.sin(13 * v + ph[1]); return (-4 + reach * u, y, (5 * (1 - u) ** 2 * (1 + .4 * math.sin(6 * v + ph[2])) + .7 * math.sin(9 * u + 14 * v) * (1 - u)) * e + .4 - 1.3 * u ** 4)
    m.sheet(bl, 14, 26, 'Snow', size=(54, 90))
    for _ in range(44): x, y = 24 + abs(r.normal(0, 60)), r.normal(-120, 32); q = r.uniform(.4, 1.5); m.ball((x, max(y, -240), .1 if x > 90 else 1), (q * 1.6, q * 1.3, q * .4), 'Snow', seg=6, rings=4)
    m.sheet(lambda u, v: (1 + 7 * v, WIN[0] + 10 + 90 * u, 90.4 + 2.2 * (1 - v) * abs(math.sin(5 * u + 1))), 12, 3, 'Snow', size=(90, 8))
    m = Model('Cottage_Boots'); [(m.at((0, k * 7.4, 0), (0, 0, k * 7)), boot(m, .98, (.10, .11, .10), 33, False, 'Plain')) for k in (-1, 1)]; m.at()
    m = Model('Cottage_Folded')      # a fifth sheet, folded, for whoever comes next
    for i in range(4): m.box((-17 + .4 * i, -13 + .3 * (i % 2), 2.1 * i), (17 - .3 * i, 13 - .4 * i, 2.1 * i + 2.3), 'Canvas', (.80, .78, .71), 1.0, seg=3)
def pails():
    m = Model('Cottage_Pail'); m.lathe([[11, 0], [11.4, .5], [14.6, 27], [15, 27.4], [14.2, 27], [11, 2], [.1, 1.6]], 'Steel', (.55, .54, .52), seg=26, cap=False); m.lathe([[12.6, 14], [.1, 14.4]], 'Plain', (.20, .19, .18), seg=20, cap=False); m.tube(curve([(-14.6, 0, 26), (-17, 0, 12), (-3, 2, 5), (12, 2, 9), (14.6, 0, 26)], 5), .35, 'Steel', (.4, .4, .4), seg=5); m.tube([(3, 2, 14), (10, 6, 34), (13, 8, 44)], [3, .7, .8], 'Plain', IRON, seg=7)      # ashes, and they are grey: this fire is new

# ---------------------------------------------------------------- where everything stands
def build():
    sheets(); shell(); window(); boards('Cottage_Door', 86, 203, (.17, .24, .20)); leaf('Cottage_BackDoor', 84, 203, (.17, .24, .20), [(0, .5, 0, .42), (.5, 1, 0, .42)], glass=.42, room=-1); stove(); woodpile(); alcove(); counter(); pike(); canoe(); onwalls(); rods(); onfloor(); pails(); lantern('Cottage_Lantern', 'CottageFlame', (.34, .055, .035))
    for n in SHEETS: sheeted(n)
    paddle('Cottage_PaddleA', (.70, .50, .30), None); paddle('Cottage_PaddleB', (.62, .46, .30), (.42, .09, .06), 156)
    for n in ('Shell', 'Window', 'Glass', 'Frost0', 'Frost1', 'Shutter', 'Alcove', 'Curtain', 'Counter', 'Walls', 'Steps', 'Blown'): place('Cottage_' + n)
    place('Cottage_Door', (-6, DOOR[0] + 2, 1.5), 0, 'front_door'); place('Cottage_BackDoor', (L + 6, BACK[0] + 2, 1), 0, 'back_door'); place('Cottage_Stove', (560, 4, 0), 0, 'stove'); place('Cottage_Wood', (408, -236, 0), 90); place('Cottage_Pail', (516, 44, 0), 30)
    place('Cottage_SheetSofa', (232, 200, 0), -90, 'sheet1'); place('Cottage_SheetChair', (70, 206, 0), -52, 'sheet2'); place('Cottage_SheetTable', (296, -196, 0), 92, 'sheet3'); place('Cottage_SheetSitter', (374, 112, 0), 206, 'sheet7'); place('Cottage_SheetLamp', (392, 212, 0), 40, 'sheet4'); place('Cottage_SheetTrunk', (40, 96, 0), 3, 'sheet5'); hung('Cottage_SheetShelf', 180, 44, 28, 4); place('Cottage_SheetShelf', (236, 263.5, 150.6), -90, 'sheet6')
    place('Cottage_Pike', (AX - 2.6, 166, 215), 180, 'pike'); place('Cottage_Canoe', (322, 62, 249), 1.5); place('Cottage_Rods', (300, -150, 249), 3)
    place('Cottage_Jar', (486, -230, 88), 12, 'key_jar'); place('Cottage_Guests', (520, -216, 88), 0, 'guest_book'); place('Cottage_Lantern', (155, -52, 191), 0, 'lantern'); place('Cottage_Rug', (150, 70, 0), 6); place('Cottage_Boots', (36, -212, 0), 12); place('Cottage_Folded', (452, -222, 88), 8, 'folded')
    q = Model('Cottage_Paddles')      # both lean in the corner by the door; one blade is dark with water
    for (mm, x, y, a, b) in ((MODELS.pop('Cottage_PaddleA'), 150, -243, 5, 14), (MODELS.pop('Cottage_PaddleB'), 176, -241, 4.4, -8)):
        T_ = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a), 4, 'X') @ Matrix.Rotation(math.radians(90 + b), 4, 'Z')
        me = bpy.data.meshes.new('p'); bm = mm.bm.copy(); bm.transform(T_); off = {i: q.slot(k) for i, k in enumerate(mm.mats)}; vs = {}
        for f in bm.faces:
            g = q.bm.faces.new([vs.setdefault(v, None) or vs.__setitem__(v, q.bm.verts.new(v.co)) or vs[v] for v in f.verts]); g.material_index = off[f.material_index]; g.smooth = f.smooth
            for l, o in zip(g.loops, f.loops): l[q.uv].uv = o[bm.loops.layers.uv.active].uv; l[q.col] = o[bm.loops.layers.float_color.active]
        bm.free()
    place('Cottage_Paddles'); fewer({'Wool': 'Canvas', 'Carton': 'Pine'})

WARM, FIRE, COLD = (1, .70, .40), (1, .42, .14), (.40, .56, 1)
GAME_LIGHTS = [light((155, -52, 200), 15, 560, WARM, .4, True, flicker=.10), light((496, 2, 36), 5, 300, FIRE, .4, True, flicker=.18), light((-170, 100, 235), 260, 900, COLD, .8, True, to=[150, 120, 20], cone=30),
               light((300, -40, 178), 6, 360, (.86, .90, 1), .1), light((158, -92, 206), 6.5, 360, (1, .84, .68), .1), light((740, -106, 230), 90, 620, COLD, .5, to=[470, -100, 10], cone=30), light((520, -90, 200), 4.4, 380, (.50, .66, 1), .1), light((506, -146, 132), 3, 170, (1, .76, .50), .1), light((346, 182, 58), .6, 120, (.80, .84, 1), .1), light((350, 40, 185), 3.4, 280, (.62, .75, 1), .1), light((64, 110, 160), 3.4, 320, COLD, .3)]
STAGE = {'on': True, 'origin': [0, 690000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0},
         'player': [214, -140], 'spots': [{'at': [104, -40]}, {'at': [64, -82]}, {'at': [60, 8]}, {'at': [100, -148]}, {'at': [30, -130]}, {'at': [158, -36]}, {'at': [24, -40]}, {'at': [160, -92]}],
         'shots': [{'from': [20, 94, 152], 'look': [500, -34, 130], 'fov': 68}, {'from': [172, 0, 138], 'look': [395, 60, 100], 'fov': 60}, {'from': [402, -10, 150], 'look': [80, -86, 150], 'fov': 62}, {'from': [448, 26, 154], 'look': [120, -14, 138], 'fov': 66}],
         'trees': {'seed': 23, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1174, 1534, 1174]], 'clear': []}, 'dry': [[-14, -274, -20, 634, 274, 420]], 'sound': {'wind': .35}}
EXTRA = [((400, -96), 180, None)]
SHOTS = {'near_shelf': ((262, 60, 150), (232, 250, 132), 66, .9), 'near_lamp': ((250, 60, 150), (392, 212, 90), 66, .7), 'near_sitter': ((290, 10, 128), (374, 112, 84), 60, .3), 'near_stove': ((440, 40, 110), (560, 0, 60), 60, .3), 'near_counter': ((500, -130, 135), (510, -240, 110), 66, .8), 'near_jar': ((474, -178, 122), (482, -226, 94), 56, .8), 'near_sofa': ((240, 60, 145), (225, 230, 100), 68, .7), 'near_window': ((170, 60, 145), (0, 105, 135), 64, .7), 'near_door': ((200, -90, 145), (0, -110, 125), 66, .6), 'near_bed': ((390, 40, 145), (500, 150, 90), 66, .9), 'near_pike': ((385, 180, 175), (474, 166, 212), 60, 1.0), 'near_steps': ((250, -60, 150), (320, 70, 0), 62, .6), 'roof': ((60, -200, 120), (420, 80, 290), 76, 1.0), 'near_wall': ((130, -120, 140), (100, -262, 130), 70, .8), 'near_table': ((330, -90, 140), (300, -200, 70), 62, .5)}
if __name__ == '__main__' and sys.argv[1:2] == ['drape']: bpy.ops.wm.read_factory_settings(use_empty=True); np.save(WORK + 'cloth/%s.npy' % sys.argv[2], drape(sys.argv[2])); print('sheet', sys.argv[2]); sys.exit()
if __name__ == '__main__' and sys.argv[1:2] == ['cloth']: [os.path.exists(WORK + 'cloth/%s.npy' % n) and os.remove(WORK + 'cloth/%s.npy' % n) for n in SHEETS]; sheets()
run(globals())
