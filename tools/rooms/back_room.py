"""The room at the back: of a shop, a cabin, a small house. An old wooden room with a stove, where people have slept on the floor. The small
finds at a stop and the nights n_above, n_chimney, n_chair happen in it. x 0 (the front door) to 620, y -230 (the window) to 230, 262 high; a bedroom behind the wall at y 230.
python back_room.py look <picture,...> [full] [bare]     python back_room.py cloth  (the covers anew)     python export_stop.py back_room
Places are those of tools/scenes/make_back_room.py. The nights bring both door leaves, a chair and the raised window themselves (WRNights.inl), and
their cameras stand close to the walls: nothing here may stand in the way. Somebody has measured two children at the door post, and then somebody who
is 198 tall. The chair is turned to the corner. The covers are real cloth, made by Blender and kept in <work>/cloth."""
import json, math, random, subprocess
import numpy as np
from stopkit import *
from church_hall import hung
from farmhouse import shade, framed, casing, leaf, tin, lantern, split, kettle, boot, thumb, chairs, plate
from back_room_signs import SPOT, HEIGHT
kit.GLOW.clear()
NAME, EVENTS, INTO, OUT = 'back_room', [], True, (-17, -262, 634, 484)
CHANGES = {'dry': [[0, -230, -20, 620, 230, 262], [0, 230, -20, 310, 470, 262], [155, -290, -20, 232, -230, 262]]}       # the closet reaches out of the house
GLOWS = {'BackFire': ((1.0, .24, .035), 6.0), 'BackEmber': ((1.0, .13, .02), 1.8), 'BackFlame': ((1.0, .62, .26), 26.0)}
L, W, H = 620, 230, 262
DARK, IRON, NICKEL, TIN, BRASS = (.022, .021, .022), (.040, .038, .037), (.86, .84, .78), (.42, .41, .39), (1, .70, .32)
FRONT, PASS, WIN, CLOSET = (-160, -70), (105, 195), (272, 388, 99, 191), (160, 226)
OLD, TRIM, POST, CUP = (.41, .365, .32), (.26, .29, .25), (.66, .62, .50), (.30, .36, .35)
BEAMS = (80, 230, 380, 546)
near = lambda x, y, z, a, b, c, r: math.exp(-(((x - a) / r) ** 2 + ((y - b) / r) ** 2 + ((z - c) / r) ** 2))
soot = lambda x, y, z: 1 - .72 * min(1, near(x, y, z, 520, 160, 262, 95) + .7 * near(x, y, z, 612, 150, 190, 80) + .5 * near(x, y, z, 560, 224, 200, 80))

def vary(r, c, a=.84, b=1.14):
    """The same wood, another board: lighter or darker, a little warmer or greyer."""
    k, w = r.uniform(a, b), r.uniform(-.05, .05); return (c[0] * k * (1 + w), c[1] * k, c[2] * k * (1 - w))

# ---------------------------------------------------------------- the covers on the floor
def under(name):
    """What a cover falls on (about the middle of the bed, head to -x), the size of the cloth, its middle, its turn, how much it is pushed together, and the strip that is turned back."""
    m = Model('Under'); m.box((-88, -29, .2), (88, 29, 4.6), 'Plain', bevel=2, seg=2)
    if name == 'Quilt': m.ball((14, 7, 3), (40, 15, 5), 'Plain'); m.ball((58, -8, 3), (22, 14, 6), 'Plain'); return m, (158, 84), (20, 1), 4, (.80, .90), 30
    m.ball((30, -6, 3), (34, 13, 6), 'Plain'); m.ball((-8, 10, 3), (18, 10, 7), 'Plain'); return m, (158, 84), (16, -1), -6, (.76, .90), 0
FINE = 2.9
def drape(name, frames=80):
    """Lets it fall, pushed together, so that it lies in folds. Returns its points as a grid, in centimetres."""
    m, size, mid, turn, (cx, cy), back = under(name); nx, ny = int(size[0] / FINE), int(size[1] / FINE); C = bpy.context; sc = C.scene; sc.frame_start = 1; sc.frame_end = frames + 1
    me = bpy.data.meshes.new('u'); bm = m.bm.copy(); bmesh.ops.triangulate(bm, faces=bm.faces[:]); [setattr(v, 'co', v.co / 100) for v in bm.verts]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); MODELS.pop('Under'); u = bpy.data.objects.new('u', me); C.collection.objects.link(u)
    fl = bpy.data.meshes.new('f'); fl.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)]); f = bpy.data.objects.new('f', fl); C.collection.objects.link(f)
    for o in (u, f): C.view_layer.objects.active = o; o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .005; o.collision.cloth_friction = 30; o.collision.use_culling = False
    r = np.random.default_rng(len(name) + 3); ph = r.uniform(0, 6.3, 8); a = math.radians(turn); V = []; lam = 44.; amp = lam / math.pi * math.sqrt(1 - cx)
    for j in range(ny + 1):
        for i in range(nx + 1):
            s, t = (i / nx) * size[0], (j / ny - .5) * size[1]; z = 13 + amp * math.sin(2 * math.pi * s / lam + 1.2 * math.sin(t * .05 + ph[0]) + ph[1]) + 1.9 * math.sin(2 * math.pi * t / 41 + 1.4 * math.sin(s * .04 + ph[2])) + .5 * math.sin(s * .13 + t * .16 + ph[3])
            if s < back: s, z = 2 * back - s, z + 9
            x, y = (s - size[0] / 2) * cx, t * cy; V.append(((mid[0] + x * math.cos(a) - y * math.sin(a)) / 100, (mid[1] + x * math.sin(a) + y * math.cos(a)) / 100, z / 100 + .03))
    s = bpy.data.meshes.new('s'); s.from_pydata(V, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]); o = bpy.data.objects.new('s', s); C.collection.objects.link(o); q = o.modifiers.new('cloth', 'CLOTH'); k = q.settings
    k.quality = 9; k.mass = .5; k.air_damping = 2; k.tension_stiffness = k.compression_stiffness = 20; k.shear_stiffness = 8; k.bending_stiffness = 4 if back else 2; k.tension_damping = k.compression_damping = 10; k.shear_damping = 8; k.bending_damping = 1; c = q.collision_settings; c.use_collision = True; c.distance_min = .006; c.collision_quality = 4; c.use_self_collision = True; c.self_distance_min = .012; c.self_friction = 12; q.point_cache.frame_start = 1; q.point_cache.frame_end = frames + 1
    for t in range(1, frames + 2): sc.frame_set(t)
    e = o.evaluated_get(C.evaluated_depsgraph_get()).to_mesh(); out = np.array([v.co[:] for v in e.vertices]).reshape(ny + 1, nx + 1, 3) * 100; [bpy.data.objects.remove(b) for b in (o, u, f)]
    for _ in range(3 if back else 2): p = np.pad(out, ((1, 1), (1, 1), (0, 0)), 'edge'); out = .5 * out + .125 * (p[2:, 1:-1] + p[:-2, 1:-1] + p[1:-1, 2:] + p[1:-1, :-2])     # it is thick, and has no sharp folds
    return out
COVERS = ('Quilt', 'Blanket')
def covers():
    os.makedirs(WORK + 'cloth', exist_ok=True)
    for n in COVERS:
        if not os.path.exists(WORK + 'cloth/Back_%s.npy' % n): subprocess.run([sys.executable, os.path.abspath(__file__), 'drape', n], check=True)
def laid(n): g = np.load(WORK + 'cloth/Back_%s.npy' % n); z = g[..., 2]; g[..., 2] = np.maximum(.5, np.where(z > 7, 7 + .62 * (z - 7), z)); return g       # pressed a little: people lie down here
def grid(m, G_, mat, tint, size=None, rect=None):
    """The points of a grid as a surface; rect: a picture over all of it."""
    nv, nu = G_.shape[0] - 1, G_.shape[1] - 1; V = [tuple(p) for p in G_.reshape(-1, 3)]; F = [[j * (nu + 1) + i, (j + 1) * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1, j * (nu + 1) + i + 1] for j in range(nv) for i in range(nu)]
    if rect: u0, v0, u1, v1 = rect
    else: s = kit.SIZE.get(mat, 100); u0, v0, u1, v1 = 0, 0, size[0] / s, size[1] / s
    m.add(V, F, mat, tint, uv=[[(u0 + (u1 - u0) * (i + a) / nu, v0 + (v1 - v0) * (j + b) / nv) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))] for j in range(nv) for i in range(nu)], smooth=True)
def edge(G_): return [tuple(p) for p in (*G_[0, :-1], *G_[:-1, -1], *G_[-1, :0:-1], *G_[:0:-1, 0])]
def pillow(m, at, yaw, seed, w, d, h, mat, tint, size=None, rect=None):
    ph = np.random.default_rng(seed).uniform(0, 6.28, 6); m.at(at, (0, 0, yaw)); a, b = np.meshgrid(np.linspace(-1, 1, 23), np.linspace(-1, 1, 17)); e = np.sqrt(np.maximum(0, (1 - abs(a) ** 3.4) * (1 - abs(b) ** 3.4))); k = 1 - .12 * (1 - abs(a)) * abs(b) - .10 * (1 - abs(b)) * abs(a)
    for s in (1, -1): z = h * .45 + s * h * .5 * e - (h * .36 * np.exp(-((a - .15) / .42) ** 2 - ((b + .05) / .5) ** 2) * e if s > 0 else 0) + .7 * e * np.sin(7 * a + 3 * b + ph[0]) + .5 * (1 - e) * np.sin(9 * a + ph[1]) + .5 * e * np.sin(12 * b - 6 * a + ph[2]); grid(m, np.dstack([a * w / 2 * k, b * d / 2 * k, np.maximum(.2, z)]), mat, tint, size or (w, d), rect)
    m.at()
def tick(m, tint=(1, 1, 1)):
    """A thin mattress of striped cloth, gone flat."""
    a, b = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(-1, 1, 19)); e = np.minimum(1, 7 * np.minimum(1 - abs(a), .45 * (1 - abs(b)))) ** .5; z = .3 + e * (4.2 + .5 * np.sin(a * 19) * np.sin(b * 7) + .5 * np.sin(a * 7 + b * 3)); grid(m, np.dstack([a * 88 * (1 - .01 * np.sin(b * 6)), b * 30 * (1 + .02 * np.sin(a * 11)), z]), 'Back', (1, 1, 1), rect=SPOT['tick'])
def beds():
    m = Model('Back_BedA'); tick(m); G_ = laid('Quilt'); grid(m, G_, 'Back', (1, 1, 1), rect=SPOT['quilt']); m.tube(edge(G_), .55, 'Canvas', (.20, .09, .08), seg=5, closed=True); pillow(m, (-72, 1, 4.2), 86, 3, 48, 32, 11, 'Canvas', (.62, .58, .48), (50, 34))
    m = Model('Back_BedC'); m.box((-86, -29, .2), (86, 29, 3.4), 'Canvas', (.16, .17, .12), bevel=1.4, seg=2); G_ = laid('Blanket'); grid(m, G_, 'Wool', (.17, .18, .11), (178, 90)); m.tube(edge(G_), .5, 'Wool', (.13, .14, .08), seg=5, closed=True); n = G_.shape[1]
    for a, b in ((.90, .925), (.945, .957)): i, j = int(a * n), max(int(a * n) + 1, int(b * n)); g = G_[:, i:j + 1].copy(); g[..., 2] += .22; grid(m, g, 'Wool', (.42, .10, .07), (5, 90))      # its stripes
    # for a pillow, a coat rolled up and tied
    def roll(u, v): a = 6.2832 * u; y = -23 + 46 * v; q = 7.4 * (1 + .10 * math.sin(3 * a + 9 * v) + .07 * math.sin(26 * v + 2 * a)) * (1 - .26 * math.exp(-((v - .32) / .035) ** 2) - .26 * math.exp(-((v - .70) / .035) ** 2)) * min(1, 9 * v + .72, 9 * (1 - v) + .72); return (-73 + 1.25 * q * math.cos(a), y, max(3.2, 8.8 + .8 * q * math.sin(a)))
    m.sheet(roll, 30, 34, 'Wool', (.085, .075, .065), size=(50, 46)); [m.sheet(lambda u, v, y=y: (-73 + (9.4 - 8.6 * v) * math.cos(6.2832 * (u + .8 * v)), y - (1 if y < 0 else -1) * .9 * math.sin(9 * v), max(3.2, 8.8 + (6 - 5.6 * v) * math.sin(6.2832 * (u + .8 * v)))), 26, 7, 'Wool', (.06, .052, .046), size=(50, 9)) for y in (-23, 23)]
    for v in (.32, .70): m.tube([(-73 + 7.6 * math.cos(t), -23 + 46 * v, max(3.4, 8.8 + 4.9 * math.sin(t))) for t in np.linspace(0, 6.2832, 19)[:-1]], .4, 'Wool', (.42, .36, .24), seg=5, closed=True)
    # a sleeping bag: down in tubes across it, the zip half open, the corner thrown back on its plaid lining
    m = Model('Back_BedB'); B = (.050, .085, .145); r = np.random.default_rng(8); ph = r.uniform(0, 6.3, 9); m.box((-88, -30, .2), (88, 30, 1.6), 'Wool', (.055, .058, .062), bevel=.6)
    def bag(x, y, up=1):
        e = max(0, 1 - abs(y / 31) ** 4) ** .5 * max(0, 1 - max(0, (x - 58) / 30) ** 3) ** .5; q = abs(math.sin(math.pi * (x + 3 * math.sin(y * .07 + ph[0])) / 13.5)); k = 3.2 * q ** .45 + 1.0 * math.sin(x * .055 + ph[1]) * math.cos(y * .08) + .8 * math.sin(y * .33 + .8 * math.sin(x * .12 + ph[2])) + .55 * math.sin(x * .45 + y * .28 + ph[3]) - 3.4 * math.exp(-(((x + 18) / 26) ** 2 + (y / 15) ** 2)); return 1.7 + e * (5.0 + k)
    a, b = np.meshgrid(np.linspace(-1, 1, 117), np.linspace(-1, 1, 31)); X = 6 + 82 * a; Y = 31 * b * (1 - .10 * np.maximum(0, (X - 30) / 58)) + .7 * np.sin(X * .24 + ph[4]) * np.abs(b); cut = lambda y: -76 + 30 * max(0, (y + 31) / 62) ** 1.4          # the opening runs slantwise
    G_ = np.array([[(max(x, cut(y)), y, bag(max(x, cut(y)), y)) for x, y in zip(p, q)] for p, q in zip(X, Y)]); grid(m, G_, 'Canvas', B, (170, 62)); shade(m, len(m.bm.faces) - 116 * 30, lambda x, y, z: .72 + .06 * z)
    G2 = np.array([[(-86 + 58 * u, -30 + 60 * v, 1.9 + 1.2 * math.sin(9 * v + 5 * u) ** 2) for u in np.linspace(0, 1, 15)] for v in np.linspace(0, 1, 13)]); grid(m, G2, 'Back', (1, 1, 1), rect=SPOT['plaid'])
    G3 = np.array([[(lambda s, t: (cut(-31 + 62 * t) + 27 * s * (.25 + .75 * t) + .8 * math.sin(9 * t), -31 + 62 * t + 3.4 * s * t, bag(cut(-31 + 62 * t) + 27 * s * (.25 + .75 * t), -31 + 58 * t) + 1.3 + 2.6 * math.sin(math.pi * min(1, s * 1.05)) ** .6 + .8 * math.sin(11 * t + 4 * s)))(s, t) for s in np.linspace(0, 1, 13)] for t in np.linspace(.02, .99, 27)]); grid(m, G3, 'Back', (1, 1, 1), rect=SPOT['plaid']); m.tube(edge(G3), .55, 'Canvas', B, seg=5, closed=True)
    m.tube([(x, 30.2 + .4 * math.sin(x * .2), 4.4 + .5 * math.sin(x * .3)) for x in range(-44, 74, 6)], .45, 'Wool', (.035, .04, .05), seg=5); m.box((-46, 29.6, 3.4), (-43, 31.4, 4.4), 'Steel', BRASS, .2); pillow(m, (-70, -4, 3), 80, 6, 44, 30, 10, 'Back', (1, 1, 1), rect=[SPOT['flour'][k] for k in (0, 3, 2, 1)]); m.at()

# ---------------------------------------------------------------- the house
def plank(m, x0, x1, y0, y1, f, tint, mat='Pine', thick=2.4):
    """A floor board along x; f(x, y): how high it lies."""
    n = max(2, int((x1 - x0) / 22)); X = np.linspace(x0, x1, n + 1); V = [(x, y, f(x, y) - d) for x in X for y, d in ((y0, thick), (y0, .25), (y0 + .35, 0), (y1 - .35, 0), (y1, .25), (y1, thick))]
    m.add(V, [[6 * i + k, 6 * i + 6 + k, 6 * i + 7 + k, 6 * i + 1 + k] for i in range(n) for k in range(5)] + [[0, 1, 2, 3, 4, 5], [6 * n + k for k in range(6)][::-1]], mat, tint, along=0)
def upright(m, ax, at, s, lo, hi, top, holes, seed, tint=OLD, mat='Pine', wide=(15, 23)):
    """A wall of upright boards, no two alike. s: the side of the room. holes (u0, u1, z0, z1)."""
    r = random.Random(seed); u = lo
    while u < hi - .1:
        w = min(hi - u, r.uniform(*wide)); w = hi - u if hi - u - w < 8 else w; cu = sorted({u, u + w, *[q for h in holes for q in h[:2] if u < q < u + w]}); t = vary(r, tint, .74, 1.16); d = r.uniform(0, .5); sh = (r.random(), r.random())
        for a, b in zip(cu, cu[1:]):
            zs = [(0, top)]
            for h in holes:
                if h[0] < (a + b) / 2 < h[1]: zs = [q for z0, z1 in zs for q in ((z0, min(z1, h[2])), (max(z0, h[3]), z1)) if q[1] - q[0] > .5]
            for z0, z1 in zs: p, q = at - s * d, at - s * 2.6; g0, g1 = .13 if a == u else 0, .13 if b == u + w else 0; m.box((min(p, q), a + g0, z0) if ax == 'x' else (a + g0, min(p, q), z0), (max(p, q), b - g1, z1) if ax == 'x' else (b - g1, max(p, q), z1), mat, t, bevel=.28, seg=1, along=2, shift=sh)
        u += w
def nail(m, p, n=(-1, 0, 0), r=.45): q = Vector(n); m.tube([Vector(p) - q * .3, Vector(p) + q * .25], r, 'Steel', (.20, .15, .12), seg=6)

def floor():
    """Boards. In the middle they have sunk; two are loose and one is a new one. Below them it is dark."""
    m = Model('Back_Floor'); r = random.Random(12); m.box((-10, -W - 8, -9), (L + 6, W + 8, -6), 'Plain', DARK, 0); y = -W - 2; i = 0
    def sag(x, y): return -1.7 * math.exp(-(((x - 236) / 74) ** 2 + ((y + 106) / 38) ** 2)) - .5 * math.exp(-(((x - 470) / 60) ** 2 + ((y - 20) / 40) ** 2))
    def wear(x, y): d = min(abs(y + 112 - .32 * max(0, x)) / 62, math.hypot(x - 150, (y - 170) * .7) / 66, math.hypot(x - 440, y - 130) / 60); e = min(x + 6, L - x, y + W, W - y); return (.70 + .62 * math.exp(-d * d)) * (.5 + .5 * min(1, max(0, e) / 40))
    while y < W + 1:
        w = min(W + 2 - y, r.uniform(12.2, 14.8)); w = W + 2 - y if W + 2 - y - w < 7 else w; x = 0; cuts = [0, *([r.uniform(90, 540)] if r.random() < .6 else [r.uniform(90, 260), r.uniform(350, 540)]), L]; loose = -118 < y + w / 2 < -92
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            n0 = len(m.bm.faces); t = r.uniform(.84, 1.12); dz = r.uniform(-.35, 0); tilt = r.uniform(-.4, .4) / w; g = r.uniform(.12, .5) if not (150 < (a + b) / 2 < 420 and -150 < y < -60) else r.uniform(.6, 1.5); up = (lambda x, a=a, b=b: 1.5 * max(0, (x - a) / (b - a)) ** 3) if loose and k == 0 else (lambda x: 0)
            col = (.44 * t, .33 * t, .235 * t) if not (loose and k == 1) else (.74, .56, .38); plank(m, a + .2, b - .2, y + g / 2, y + w - g / 2, lambda x, q, y=y, w=w: min(.05, dz + sag(x, q) + tilt * (q - y - w / 2)) + up(x), col); shade(m, n0, lambda x, q, z: wear(x, q))
            for e in (a + 3.5, b - 3.5):
                for q in (y + 3, y + w - 3): z = min(.05, dz + sag(e, q) + tilt * (q - y - w / 2)) + up(e); m.tube([(e, q, z - .2), (e, q, z + (.12 if not loose else .9))], .38, 'Steel', (.16, .13, .11), seg=5)
        y += w
    m.box((-14, FRONT[0], -5), (0, FRONT[1], .5), 'Wood', (1.2, 1.05, .9), .5, along=1); m.box((PASS[0], W + 1, -4), (PASS[1], W + 15, .3), 'Wood', (1.2, 1.05, .9), .4, along=0)
    m.sheet(lambda u, v: (-8 + 316 * u, W + 14 + 226 * v, -.1), 14, 12, 'Planks', (.62, .56, .50), size=(316, 226), smooth=False)
    return m
def shell():
    m = Model('Back_Shell'); n0 = 0; P_ = 'Plain'; BK = (.05, .04, .032)
    wall(m, 0, -14, -2.6, -W - 14, W + 14, H + 6, [(*FRONT, 0, 206)], P_, BK); wall(m, 0, L + 2.6, L + 14, -W - 14, W + 14, H + 6, [], P_, BK); wall(m, 1, -W - 14, -W - 2.6, -2.6, L + 2.6, H + 6, [WIN, (*CLOSET, 0, 198)], P_, BK); wall(m, 1, W + 2.6, W + 11.4, -2.6, L + 2.6, H + 6, [(*PASS, 0, 206)], P_, BK)
    n0 = len(m.bm.faces); upright(m, 'x', 0, 1, -W, W, H, [(*FRONT, 0, 206)], 1); upright(m, 'x', L, -1, -W, W, H, [], 2); upright(m, 'y', -W, 1, 0, L, H, [WIN, (*CLOSET, 0, 198)], 3); upright(m, 'y', W, -1, 0, L, H, [(*PASS, 0, 206)], 4)
    def age(x, y, z):       # damp below, smoke above, greasy where hands and backs have been, pale where something hung
        k = (.50 + .50 * min(1, max(0, z) / 46)) * (1 - .22 * max(0, (z - 150) / 112)) * soot(x, y, z) * (1 + .07 * math.sin(x * .031 + y * .027 + z * .02))
        k *= 1 - .22 * math.exp(-((z - 112) / 26) ** 2) * (1 if (y > 228 and 195 < x < 330) or (x < 2 and -72 < y < -20) else .3); wet = .5 * math.exp(-(((x - 330) / 90) ** 2 + ((z - 82) / 26) ** 2)) * (y < -226) + .45 * math.exp(-(((y + 210) / 24) ** 2)) * (x < 2) * min(1, z / 200); return (k * (1 - wet), k * (1 - wet), k * (1 - .9 * wet))
    shade(m, n0, age)
    # ceiling: boards on beams; brown rings where the snow has come through
    n0 = len(m.bm.faces); m.sheet(lambda u, v: (L * u, -W + 2 * W * v, H), 31, 23, 'Planks', (.66, .54, .42), size=(L, 2 * W), smooth=False)
    ring = lambda x, y: .35 * math.exp(-((math.hypot(x - 300, y + 40) - 46) / 9) ** 2) + .3 * math.exp(-(math.hypot(x - 300, y + 40) / 40) ** 2) + .3 * math.exp(-((math.hypot(x - 420, y - 90) - 34) / 8) ** 2)
    shade(m, n0, lambda x, y, z: soot(x, y, z) * (1 - ring(x, y)) * (.72 + .28 * min(1, min(x, L - x, y + W, W - y) / 60))); n0 = len(m.bm.faces)
    for i, x in enumerate(BEAMS): m.box((x - 7, -W, H - 12 + .3 * (i % 2)), (x + 7, W, H + .4), 'Wood', (.62, .56, .50), 1.5, along=1)
    shade(m, n0, soot); n0 = len(m.bm.faces); SK = (.34, .27, .21)
    for a, b in ((-W, FRONT[0] - 9), (FRONT[1] + 9, W)): m.box((0, a, 0), (2, b, 13), 'Pine', SK, .7, along=1)
    m.box((L, -W, 0), (L - 2, W, 13), 'Pine', SK, .7, along=1)
    for a, b in ((0, CLOSET[0] - 8), (CLOSET[1] + 8, L)): m.box((a, -W, 0), (b, -W + 2, 13), 'Pine', SK, .7, along=0)
    for a, b in ((0, PASS[0] - 9), (PASS[1] + 9, L)): m.box((a, W, 0), (b, W - 2, 13), 'Pine', SK, .7, along=0)
    casing(m, 'x', 0, 1, *FRONT, 0, 206, 14, 9, TRIM); casing(m, 'y', W, -1, *PASS, 0, 206, 14, 9, POST); casing(m, 'y', -W, 1, *CLOSET, 0, 198, 3, 8, TRIM); casing(m, 'y', -W, 1, *WIN, 13, 8, TRIM); m.box((WIN[0] - 12, -W - 6, 95.4), (WIN[1] + 12, -W + 7, 99), 'Paint', TRIM, 1, along=0)
    shade(m, n0, lambda x, y, z: (.55 + .45 * min(1, max(0, z) / 30)) * (1 - .34 * math.exp(-((z - 104) / 22) ** 2) * (180 < x < 206 and y > 220 or x < 4)))
    # the bedroom: narrow boards, painted once
    n0 = len(m.bm.faces); G = (.62, .74, .66); wall(m, 1, W + 11.4, W + 14, -8, 308, H, [(*PASS, 0, 206)], 'Planks', G, along=2); wall(m, 1, 470, 476, -20, 320, H, [], 'Planks', G, along=2); wall(m, 0, -13.6, -8, W + 14, 476, H, [], 'Planks', G, along=2); wall(m, 0, 308, 320, W + 14, 470, H, [], 'Planks', G, along=2); m.sheet(lambda u, v: (-8 + 316 * u, W + 12 + 260 * v, H), 8, 6, 'Planks', (.5, .45, .4), size=(316, 260), smooth=False)
    shade(m, n0, lambda x, y, z: (.45 + .55 * min(1, z / 60)) * (1 - .3 * z / H)); casing(m, 'y', W + 14, 1, *PASS, 0, 206, 0, 8, POST); return m

def outside():
    """Clapboards, the eave, the snow on the roof and against the wall, a step. One sees it in the doorway, and from the yard in n_above."""
    m = Model('Back_Outside'); C = (.30, .31, .31)
    def lap(ax, at, s, lo, hi, holes, z1=272):
        z = -14
        while z < z1:
            cu = sorted({lo, hi, *[q for h in holes for q in h[:2]]})
            for a, b in zip(cu, cu[1:]):
                if any(h[0] < (a + b) / 2 < h[1] and h[2] - 4 < z + 6 < h[3] + 4 for h in holes): continue
                p = lambda u, d, e: (at + s * d, u, e) if ax == 'x' else (u, at + s * d, e); m.add([p(a, 2.4, z), p(b, 2.4, z), p(b, .5, z + 13), p(a, .5, z + 13), p(a, 0, z), p(b, 0, z)], [[0, 1, 2, 3], [4, 5, 1, 0]], 'Paint', C, along=1 if ax == 'x' else 0)
            z += 12.6
    lap('x', -14, -1, -W - 14, 484, [(FRONT[0] - 10, FRONT[1] + 10, -20, 216)]); lap('y', -W - 14, -1, -14, L + 14, [(WIN[0] - 9, WIN[1] + 9, 90, 200), (CLOSET[0] - 4, CLOSET[1] + 4, -20, 206)])
    for y in (-W - 16, 484): m.box((-18, y - 5, -14), (-12, y + 5, 272), 'Paint', TRIM, .8, along=2)
    for a, b, c, d in ((FRONT[0] - 11, FRONT[0] + .4, -4, 216), (FRONT[1] - .4, FRONT[1] + 11, -4, 216), (FRONT[0] - 12, FRONT[1] + 12, 205.6, 218)): m.box((-18, a, c), (-13, b, d), 'Paint', TRIM, .8, along=1 if b - a > 30 else 2)
    for x0, x1, z0, z1 in ((WIN[0] - 10, WIN[0] + .4, 92, 201), (WIN[1] - .4, WIN[1] + 10, 92, 201), (WIN[0] - 11, WIN[1] + 11, 190.6, 202), (WIN[0] - 13, WIN[1] + 13, 90, 99.4)): m.box((x0, -W - 19, z0), (x1, -W - 13, z1), 'Paint', TRIM, .8, along=0 if x1 - x0 > 30 else 2)
    m.box((CLOSET[0] - 5, -W - 40, -14), (CLOSET[1] + 5, -W - 37, 206), 'Planks', (.5, .5, .5), 0); [m.box((x - 1.5, -W - 40, -14), (x + 1.5, -W - 13, 206), 'Planks', (.5, .5, .5), 0) for x in (CLOSET[0] - 4, CLOSET[1] + 4)]; m.box((CLOSET[0] - 8, -W - 44, 206), (CLOSET[1] + 8, -W - 14, 209), 'Planks', (.4, .4, .4), .4)
    m.box((-44, -W - 44, 262.6), (L + 44, 514, 271), 'Planks', (.45, .43, .40), .5, along=1); m.box((-47, -W - 46, 258), (-43, 516, 274), 'Paint', TRIM, .7, along=1); m.box((-46, -W - 48, 258), (L + 46, -W - 44, 274), 'Paint', TRIM, .7, along=0)
    def roof(u, v): e = min(1, 16 * u, 16 * (1 - u), 16 * v, 16 * (1 - v)) ** .5; return (-52 + (L + 104) * u, -W - 53 + 575 * v, 272 + 34 * e + 3 * math.sin(9 * u + 5 * v) * e + 1.5 * math.sin(23 * v) * e - 3 * (e < .05))
    m.sheet(roof, 40, 34, 'Snow', size=(724, 575)); r = random.Random(4)
    for i in range(40): y = -W - 40 + 14 * i + r.uniform(-4, 4); h = r.uniform(5, 30) * (.5 if FRONT[0] < y < FRONT[1] else 1); m.tube([(-49, y, 272), (-49, y, 266), (-49 + r.uniform(-.4, .4), y, 266 - h * .5), (-49, y, 266 - h)], [1.6, 1.3, .7, .06], 'Glass', seg=6)
    m.box((-118, -178, -13), (-15, -52, -1.2), 'Planks', (.55, .52, .48), .8, along=1); m.sheet(lambda u, v: (-119 + 121 * u, -178 + 126 * v, -.3 + 1.6 * (1 - math.exp(-((v - .5) / .26) ** 2)) * (.7 + .3 * math.sin(9 * u)) + .5 * math.sin(14 * u + 9 * v) + .7 + u ** 3 * (1.3 + 5 * abs(2 * v - 1.04) ** 1.6) + 11 * min(1, 1.6 * u) ** 2 * (math.exp(-(v / .2) ** 2) + math.exp(-((1 - v) / .2) ** 2)) * min(1, max(0, (.96 - u) * 12)) - 7 * (math.exp(-(v / .05) ** 2) + math.exp(-((1 - v) / .05) ** 2))), 30, 34, 'Snow', size=(121, 126))      # it lies against the frame on both sides, and over the sill
    def drift(u, v, a, b, h):      # one long bank blown against the wall, ribbed by the wind; lower where the door is kept free
        y = a + (b - a) * u; d = abs(y - a); return (-14 - 230 * v ** 1.2, y, -10 + (h + 5 * math.sin(y * .012 + 1) + 1.6 * math.sin(y * .047)) * (1 - .66 * math.exp(-(d / 95) ** 1.6)) * (1 - v) ** 1.9 + (1.1 * math.sin(y * .05 + 13 * v + .8 * math.sin(y * .021)) * min(1, 4 * v) + .5 * math.sin(y * .19 + 23 * v)) * (1 - v) - 9 * v ** 4)
    m.sheet(lambda u, v: drift(u, v, -62, 500, 72), 76, 18, 'Snow', size=(562, 230)); m.sheet(lambda u, v: drift(u, v, -169, -420, 78), 36, 18, 'Snow', size=(251, 230)); m.sheet(lambda u, v: (-60 + 740 * u, -W - 15 - 130 * v, -10 + (70 + 12 * math.sin(6 * u)) * (.45 + .55 * min(1, 5 * u)) * (1 - v) ** 1.6 - 8 * v ** 3), 30, 10, 'Snow', size=(700, 130))
def flatroof():
    """The other roof, for n_above and n_chimney: whoever climbs up stands on it. Zero is where the set has it."""
    m = Model('Back_FlatRoof'); BR = (.70, .27, .19); m.box((-150, 1580, 0), (750, 2220, 280), 'Shingle', BR, 0)
    def sn(u, v): x, y = -150 + 900 * u, 1586 + 628 * v; e = min(x + 150, 750 - x, y - 1586, 2214 - y); return (x, y, 288.6 + 14 * math.exp(-max(0, e) / 26) * (.6 + .4 * math.sin(x * .013 + y * .017)) + .8 * math.sin(x * .05) * math.sin(y * .043) + 9 * math.exp(-((x - 560) ** 2 + (y - 2060) ** 2) / 900.))
    m.sheet(sn, 60, 44, 'Snow', size=(900, 628))
    for a, b in (((-162, 1566), (762, 1586)), ((-162, 2214), (762, 2234)), ((-170, 1570), (-150, 2230)), ((750, 1570), (770, 2230))):
        m.box((*a, 262), (*b, 311), 'Shingle', BR, .8); al = 0 if b[0] - a[0] > 30 else 1; m.box((a[0] - 4, a[1] - 4, 311), (b[0] + 4, b[1] + 4, 315), 'Plain', (.34, .33, .31), 1, along=al); n = 60; lo, hi = a[al] - 3, b[al] + 3; mid, w = (a[1 - al] + b[1 - al]) / 2, 13.
        f = lambda u, v, lo=lo, hi=hi, mid=mid, w=w, al=al: (lambda s, t, z: (s, t, z) if al == 0 else (t, s, z))(lo + (hi - lo) * u, mid - w * math.cos(math.pi * v), 315 + (7.5 + 1.6 * math.sin(40 * u) + 1.1 * math.sin(97 * u)) * math.sin(math.pi * v) ** .6); m.sheet(f, n, 7, 'Snow', size=(hi - lo, 30))
    m.at((560, 2060, 285)); m.lathe([[17, 0], [16, 6], [12.4, 9], [12, 10], [12, 90], [12.8, 90.4], [12.8, 93], [10.6, 93], [10.4, 70], [.1, 70]], 'Steel', (.42, .38, .34), seg=22, cap=False); m.lathe([[12.6, 44], [13, 45], [12.6, 47]], 'Steel', (.34, .28, .24), seg=22, cap=False); m.lathe([[12.6, 92], [14.6, 95], [13, 99], [7, 102], [.1, 103]], 'Snow', seg=20, cap=False); m.at()

# ---------------------------------------------------------------- windows and doors
def wad(m, pts, r, key='news0', seed=1, seg=7):
    """Newspaper, twisted and pushed into a crack."""
    q = np.random.default_rng(seed); Q = curve(pts, 5); n = len(Q); u0, v0, u1, v1 = SPOT[key]; ph = q.uniform(0, 6.3, 5); V = []; up = None
    for i, p in enumerate(Q):
        p = Vector(p); t = (Vector(Q[min(n - 1, i + 1)]) - Vector(Q[max(0, i - 1)])).normalized(); up = t.orthogonal().normalized() if up is None else (up - t * up.dot(t)).normalized(); s = t.cross(up)
        for j in range(seg): a = 2 * math.pi * j / seg; k = r * (1 + .34 * math.sin(2 * a + 1.3 * i + ph[0]) + .22 * math.sin(3 * a - 1.9 * i + ph[1]) + q.uniform(-.18, .18)) * (.55 if i in (0, n - 1) else 1); V.append(tuple(p + up * k * math.cos(a) + s * k * math.sin(a)))
    m.add(V, [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [list(range(seg)), list(range((n - 1) * seg, n * seg))], 'Back', uv=[[(u0 + (u1 - u0) * (.1 + .8 * b / seg), v0 + (v1 - v0) * (.05 + .55 * a / n)) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))] for i in range(n - 1) for j in range(seg)] + [[(u0 + .1, v0 + .1)] * seg] * 2, smooth=False)
def window():
    """Two sashes. A pane is gone, a cloth of newspaper stands in for it; every crack has been stuffed."""
    m, g, f = Model('Back_Window'), Model('Back_Glass'), Model('Back_Frost'); a, b, c, d = WIN; T = (.50, .50, .44); zm = 145
    for y, z0, z1 in ((-W - 5.4, c + .5, zm + 2), (-W - 8.8, zm - 2, d - .5)):
        for x0, x1, p, q in ((a + 1.8, a + 7, z0, z1), (b - 7, b - 1.8, z0, z1), (a + 2, b - 2, z0, z0 + (6 if z0 < 110 else 4)), (a + 2, b - 2, z1 - 4, z1), (328.4, 331.6, z0, z1)): m.box((x0, y - 1.6, p), (x1, y + 1.6, q), 'Paint', T, .5, along=0 if x1 - x0 > 20 else 2)
        for k, (x0, x1) in enumerate(((a + 7, 328.4), (331.6, b - 7))):
            p, q = z0 + (6 if z0 < 110 else 4), z1 - 4
            if y > -W - 6 and k == 0: u0, v0, u1, v1 = SPOT['news1']; n = 8; G_ = np.array([[(x0 - 1 + (x1 - x0 + 2) * i / n, y + 1.9 + .7 * math.sin(i * 1.4 + j) * math.sin(j * .9), p - 1 + (q - p + 2) * j / n) for i in range(n + 1)] for j in range(n + 1)]); grid(m, G_, 'Back', (1, 1, 1), rect=(u0, v0 + .06, u1, v1)); continue
            g.box((x0 - 1, y - .2, p - 1), (x1 + 1, y + .2, q + 1), 'Glass', bevel=0); yy = y + .5; f.card([(x0, yy, p), (x1, yy, p), (x1, yy, q), (x0, yy, q)], 'Frost')
    for i, (x, z, w, h, t) in enumerate(((a + 7, 124, 10, 2, 8), (327, 131, 9, 2, -12), (300, 138.5, 2, 8, 6), (318, 107, 2, 7, -9))): m.at((x, -W - 2.6, z), (0, t, 0)); m.box((-w / 2, 0, -h / 2), (w / 2, .15, h / 2), 'Plain', (.42, .40, .34), 0); m.at()      # tape
    m.sheet(lambda u, v: (a + 3 + (b - a - 6) * u, -W - 9 - 7 * v, c - .6 + (5 + 4 * math.sin(4 * u + 1)) * min(1, 8 * u, 8 * (1 - u)) * (.4 + .6 * v)), 18, 4, 'Snow', size=(110, 8)); y = -W - 2.6; q = random.Random(3)
    for i, (p0, p1) in enumerate((((a + 2.4, y, 101), (a + 2.6, y, 122)), ((a + 2.4, y, 126), (a + 2.6, y, 143)), ((a + 3, y - 3, 150), (a + 2.6, y - 3, 171)), ((a + 2.6, y - 3, 174), (a + 2.4, y - 3, 188)), ((b - 2.4, y, 102), (b - 2.6, y, 116)), ((b - 2.6, y, 121), (b - 2.4, y, 141)), ((b - 2.6, y - 3, 149), (b - 2.6, y - 3, 166)), ((a + 5, y + .4, 100.4), (a + 34, y + .4, 100.6)), ((a + 38, y + .4, 100.4), (a + 62, y + .4, 100.8)), ((a + 65, y + .4, 100.6), (a + 88, y + .4, 100.4)), ((b - 25, y + .3, 100.6), (b - 6, y + .3, 100.6)), ((a + 8, y - 1.6, 148.4), (a + 40, y - 1.6, 148.2)), ((a + 46, y - 1.6, 148.4), (a + 84, y - 1.6, 148.2)), ((a + 12, y - 4, 189.4), (a + 52, y - 4, 189.2)), ((b - 50, y - 4, 189.4), (b - 10, y - 4, 189.2)))):
        P0, P1 = Vector(p0), Vector(p1); wad(m, [P0.lerp(P1, t) + Vector([q.uniform(-.5, .5) for _ in range(3)]) for t in (0, .33, .67, 1)], q.uniform(1.1, 1.9), 'news%d' % (i % 2), i)
    # a flour sack for a curtain, pulled aside
    k = Model('Back_Curtain'); k.tube([(WIN[0] - 18, -W + 5, 207), (WIN[1] + 28, -W + 5, 206.4)], .55, 'Steel', (.3, .26, .22), seg=6); [(k.box((x - 1.4, -W, 204), (x + 1.4, -W + 1, 210), 'Steel', (.3, .26, .22), .2), k.tube([(x, -W, 207), (x, -W + 5, 206.6)], .5, 'Steel', (.3, .26, .22), seg=6)) for x in (WIN[0] - 14, WIN[1] + 24)]
    def cu(u, v): t = 1 - .26 * math.sin(math.pi * min(1, v * 1.35)) ** 2; return (WIN[1] + 13 + (u - .5) * 26 * t + .7 * math.sin(5 * v), -W + 5 + (2.0 * math.sin(u * 34 + .8 * math.sin(4 * v)) + .8 * math.sin(u * 71 + 2)) * (.7 + .5 * v), 207 - (112 + 3 * math.sin(7 * u)) * v)
    k.sheet(cu, 60, 16, 'Canvas', (.50, .45, .34), size=(70, 112)); shade(k, 0, lambda x, y, z: .7 + .3 * min(1, max(0, z - 95) / 40)); return m
def slab(name, w, h, tint, n=5):
    """A door of upright boards on battens, room side +x. Zero is the hinge, it reaches to +y."""
    m = Model(name); q = w / n; r = random.Random(n)
    for i in range(n): m.box((-1.4, q * i + .15, 0), (1.4, q * (i + 1) - .15, h + r.uniform(-.3, .3)), 'Paint', vary(r, tint, .86, 1.08), .4, along=2)
    for z in (22, h - 34): m.box((-4, 3, z), (-1.4, w - 3, z + 12), 'Paint', tint, .6, along=1)
    for z in (28, h - 28): m.box((1.4, -1, z - 1.8), (2, 26, z + 1.8), 'Plain', IRON, .2); m.tube([(1.8, -1.4, z - 4), (1.8, -1.4, z + 4)], .8, 'Plain', IRON, seg=7); [nail(m, (2, y, z), (1, 0, 0), .5) for y in (5, 13, 22)]
    shade(m, 0, lambda x, y, z: (.55 + .45 * min(1, z / 26)) * (1 - .45 * math.exp(-(((y - w + 6) / 12) ** 2 + ((z - 98) / 26) ** 2)))); m.at((-.7, 0, 0)); thumb(m, w - 7, 96, 1); m.at(); return m
def closet():
    """In the wall beside the front door. Its door never shuts any more; there are coats, too many for a house with one bed."""
    m = Model('Back_Closet'); a, b = CLOSET; y = -W - 36; T = (.34, .27, .20); m.box((a - 3, y - 1, 0), (b + 3, y, 200), 'Pine', T, 0, along=2); [m.box((x - 1, y, 0), (x + 1, -W - 2, 200), 'Pine', T, 0, along=2) for x in (a - 2, b + 2)]; m.box((a - 3, y, -2), (b + 3, -W, -.1), 'Pine', T, 0); m.box((a - 3, y, 198), (b + 3, -W - 2, 201), 'Pine', T, 0)
    m.box((a - 1, y, 172), (b + 1, y + 26, 174), 'Pine', T, .4, along=0); m.box((a - 1, y, 160), (b + 1, y + 2, 168), 'Pine', T, .4, along=0); [m.tube([(x, y + 2, 165), (x, y + 6, 165.6), (x, y + 7, 168)], .6, 'Steel', (.4, .38, .35), seg=6) for x in (174, 189, 204, 218)]
    m.at((178, y + 13, 174), (0, 0, 8)); m.box((-14, -10, 0), (14, 10, 12), 'Pine', (.36, .26, .17), .5); m.at((208, y + 12, 174)); m.lathe([[14, 0], [15, .8], [9, 1.4], [8.6, 9], [6, 11], [.1, 11.4]], 'Wool', (.10, .085, .07), seg=22, cap=False); m.at()
    slab('Back_ClosetDoor', 64, 195, TRIM)
def patch():
    """Where a window was: boards over it, no two the same way, and somebody counting days on one of them."""
    m = Model('Back_Patch'); r = random.Random(17); y0, y1 = 40, 134
    casing(m, 'x', 0, 1, y0 + 6, y1 - 6, 98, 186, 1, 8, TRIM); m.box((0, y0 - 4, 93), (5, y1 + 4, 97.4), 'Paint', TRIM, .9, along=1)
    for i, z in enumerate((94, 110, 125.6, 142, 157.4, 173)):
        h = (14.6, 14, 15.2, 13.6, 14.4, 15)[i]; t = (1.2, -2.4, .8, -.8, 3.0, -1.4)[i]; w = (46, 50, 47, 49, 45, 51)[i]; c = ((.60, .46, .31), (.44, .35, .27), (.66, .51, .34), (.36, .30, .25), (.55, .43, .30), (.47, .38, .29))[i]
        m.at((3.1 + .5 * (i % 2), 87 + r.uniform(-3, 3), z + h / 2), (t, 0, 0)); m.box((0, -w, -h / 2), (2.1, w, h / 2), 'Pine', c, .45, along=1); [nail(m, (2.1, s * (w - 5) + r.uniform(-1, 1), q), (1, 0, 0), .5) for s in (-1, 1) for q in (-h / 4, h / 4 + r.uniform(-1, 1))]
        if i == 3: m.card([(2.25, 30, -5.6), (2.25, -2, -5.6), (2.25, -2, 5.6), (2.25, 30, 5.6)], 'Back', SPOT['tally'])
    m.at((3.4, 50, 150), (74, 0, 0)); m.box((2.2, -34, -4), (4.0, 34, 4), 'Pine', (.50, .40, .30), .5, along=1); m.at(); wad(m, [(1.6, 133, 118), (2.6, 134, 126), (1.8, 133.4, 135)], 2.2, 'news0', 40); wad(m, [(2, 40, 160), (2.8, 39, 168)], 1.8, 'news1', 41); return m

# ---------------------------------------------------------------- the stove and its wood
def stove():
    """64 x 56, its door to -x and nearly shut, the pipe 13 behind its middle, straight up. Zero is its middle on the floor."""
    m = Model('Back_Stove'); P_ = 'Plain'; I2 = (.055, .052, .049); r = random.Random(6)
    m.box((-66, -50, -.5), (42, 48, .9), 'Steel', (.24, .21, .18), .5); [m.box((-65 + 1.6, y - .4, .9), (41, y + .4, 1.3), 'Steel', (.18, .16, .14), .1) for y in (-46, 44)]
    for x in (-26, 26):
        for y in (-22, 22): m.tube(curve([(x, y, 21), (x * 1.16, y * 1.16, 15), (x * 1.04, y * 1.06, 7), (x * 1.18, y * 1.2, 1.6)], 3), curve([3.6, 2.8, 1.8, 3.0], 3), P_, IRON, seg=8)
    for a, b in (((-32, -28, 20), (32, -25, 85)), ((-32, 25, 20), (32, 28, 85)), ((29, -27, 20), (32, 27, 85)), ((-31, -27, 19), (31, 27, 24)), ((-32, -28, 20), (-28.6, -17, 85)), ((-32, 17, 20), (-28.6, 28, 85)), ((-32, -18, 20), (-28.6, 18, 34)), ((-32, -18, 66), (-28.6, 18, 85))): m.box(a, b, P_, IRON, .9)
    m.box((-36, -32, 84.6), (36, 32, 89.4), P_, I2, 1.6, seg=3); m.box((-35, -31, 17.6), (35, 31, 21), P_, I2, 1.2, seg=3); m.box((-46, -17, 28), (-31.6, 17, 30.4), P_, I2, .9)
    for s in (-1, 1):       # cast panels, ribbed
        m.box((-26, s * 28, 30), (26, s * 29, 78), P_, I2, .5); [m.tube([(-22 + 7.4 * i, s * 29, 34), (-22 + 7.4 * i, s * 29, 74)], .9, P_, I2, seg=6) for i in range(7)]; m.tube([(-32, s * 31, 80), (32, s * 31, 80)], .9, 'Chrome', NICKEL, seg=8); [m.tube([(x, s * 27, 80), (x, s * 31, 80)], .7, 'Chrome', NICKEL, seg=6) for x in (-28, 28)]
    m.at((-9, 0, 89.3)); m.lathe([[13, 0], [13, .6], [12.4, .9], [12, .5], [11.6, .9], [.1, 1]], P_, I2, seg=28, cap=False); m.at((13, 0, 89.3)); m.lathe([[12, 0], [12, 1.4], [9.6, 2.4], [9.2, 5]], P_, I2, seg=22, cap=False); m.at()
    # fire
    m.box((28, -26, 24), (29, 26, 84), P_, (.02, .012, .01), 0); m.box((-28, -24, 24), (28, 24, 33), 'BackEmber', bevel=0)
    for i in range(34): m.ball((r.uniform(-28, 10), r.uniform(-17, 17), 33 + r.uniform(0, 2)), (r.uniform(1.6, 3.6), r.uniform(1.6, 3.4), r.uniform(1, 2.4)), 'BackFire' if i % 3 else P_, (1, 1, 1) if i % 3 else (.03, .025, .022), seg=7, rings=5)
    for y, z, t in ((-9, 38, 8), (7, 38.6, -10), (-1, 45, 4)): m.at((-6, y, z), (0, 0, t)); m.tube([(-20, 0, 0), (0, .5, .4), (22, 0, 0)], [4.4, 4.9, 4.4], P_, (.020, .017, .016), seg=8); m.tube([(-20.6, 0, 0), (-19.4, 0, 0)], 3.0, 'BackFire', seg=8); m.at()
    for i in range(16): x, y, h = r.uniform(-20, 12), r.uniform(-13, 13), r.uniform(5, 15); q = r.uniform(-2.6, 2.6); m.tube(curve([(x, y, 40), (x + q * .3, y - q * .5, 40 + h * .35), (x - q * .4, y + q * .6, 40 + h * .7), (x + q * .5, y + q, 40 + h)], 3), curve([1.0, 1.7, .9, .05], 3), 'BackFire', seg=6)      # small flames, it has burnt down
    # the door, a hand's width open: people sleep right in front of it
    m.at((-32.4, 18.5, 0), (0, 0, 166)); m.box((-3, -.5, 32), (.4, 33.5, 68), P_, IRON, .9); m.box((-4, 5, 38), (-2.8, 28, 62), P_, I2, .7); [m.tube([(-3.8, 8 + 4.3 * i, 41), (-3.8, 8 + 4.3 * i, 59)], .8, P_, I2, seg=6) for i in range(5)]; [m.tube([(0, -1, z - 3), (0, -1, z + 3)], 1.3, P_, I2, seg=8) for z in (38, 62)]; m.tube(curve([(-3, 30, 50), (-8, 30, 50), (-9, 30, 46), (-9, 30, 42)], 3), .7, 'Chrome', NICKEL, seg=7); m.at()
    # the pipe: two lengths, a damper, rust at the joints
    m.tube([(13, 0, 93), (13, 0, H + 1)], 8.5, P_, (.062, .057, .053), seg=20); [m.tube([(13, 0, z), (13, 0, z + 2.2)], 9.0, P_, (.13, .078, .048), seg=20) for z in (117, 176, 236)]; m.at((13, 0, H - 5.4)); m.lathe([[9, 0], [14, .6], [14.6, 1.6], [13, 4], [13, 5]], 'Steel', (.40, .33, .27), seg=24, cap=False); m.at(); m.tube([(13, -11.6, 134), (13, 11.6, 134)], .5, 'Steel', (.4, .38, .35), seg=6); m.tube(curve([(13, -11.4, 134), (13, -13, 131), (13, -13, 126), (13, -11.6, 124)], 3), .55, 'Steel', (.5, .47, .42), seg=6)
    n0 = len(m.bm.faces); m.at((-9, 1, 90.3), (0, 0, 205)); kettle(m, (.085, .080, .076), 'Enamel'); m.at(); m.box((8, -31.8, 89.2), (30, -22, 89.9), 'Wool', (.30, .24, .16), .2)
    for i in range(26): a, d = r.uniform(2.2, 4.1), abs(r.gauss(0, 13)); m.ball((-38 + d * math.cos(a), r.uniform(-20, 20), 1.1), (r.uniform(.5, 2.2), r.uniform(.5, 1.8), .4), 'Plain', (.20, .19, .18) if i % 3 else (.03, .03, .03), seg=6, rings=4)      # ash
    # behind it a sheet of tin on the wall, brown with heat
    n0 = len(m.bm.faces); t = Model('Back_Tin'); t.box((L - 2.2, 98, 14), (L - .2, 204, 128), 'Steel', (.44, .36, .29), .2); [nail(t, (L - 2.2, y, z), (-1, 0, 0), .6) for y in (102, 134, 168, 200) for z in (18, 70, 124)]; shade(t, 0, lambda x, y, z: 1 - .6 * math.exp(-(((y - 150) / 34) ** 2 + ((z - 74) / 40) ** 2))); return m
def woodbox():
    m = Model('Back_WoodBox'); T = (.46, .37, .28); r = random.Random(5)
    for s in (-1, 1): [m.box((-35, s * 23, .3 + 10.8 * k), (35, s * 20.8, 10.6 + 10.8 * k), 'Pine', vary(r, T, .8, 1.15), .5, along=0) for k in range(3)]; [m.box((s * 35, -21, .3 + 10.8 * k), (s * 32.8, 21, 10.6 + 10.8 * k), 'Pine', vary(r, T, .8, 1.15), .5, along=1) for k in range(3)]
    m.box((-34, -22, 0), (34, 22, 2.4), 'Pine', T, .2); [m.box((x - 2, y - 2, 1), (x + 2, y + 2, 31), 'Pine', T, .4, along=2) for x in (-30.6, 30.6) for y in (-18.6, 18.6)]; m.card([(-16, 23.12, 12.2), (16, 23.12, 12.2), (16, 23.12, 20.8), (-16, 23.12, 20.8)], 'Back', SPOT['crate']); u = SPOT['crate']; m.card([(-35.12, -16, 12.2), (-35.12, 16, 12.2), (-35.12, 16, 20.8), (-35.12, -16, 20.8)], 'Back', u)
    for j in range(5):
        for i in range(4 if j < 4 else 2): split(m, (r.uniform(-2, 2), -14.6 + 9.6 * i + (j % 2) * 2 + (6 if j == 4 else 0), 8 + 9.4 * j), (r.uniform(-20, 20) + 90 * r.randrange(4), r.uniform(-3, 3), r.uniform(-7, 7)), r.uniform(48, 60), r.uniform(7, 9), i + 7 * j)
    m.at((-40, 30, 0)); 
    for i in range(22): m.at((r.uniform(-52, 38), r.uniform(-40, 42), .3), (0, 0, r.uniform(0, 180))); m.box((-r.uniform(1, 3.4), -.5, 0), (r.uniform(1, 3.4), .5, .5), 'Pine', (.7, .54, .38), 0)
    m.at(); return m

# ---------------------------------------------------------------- table, shelves, cupboard
def table():
    m = Model('Back_Table'); r = random.Random(2); T = (.58, .46, .34)
    for i in range(5): m.box((-42 + 16.8 * i + .15, -60, 72), (-25.2 + 16.8 * i - .15, 60, 76.3 + .15 * (i % 2)), 'Pine', tuple(q * (.9, 1.08, .97, 1.1, .88)[i] for q in T), .4, along=1)
    n0 = len(m.bm.faces); [m.extrude([(x - 3.4, 0), (x + 3.4, 0), (x + 3.6, 72), (x - 3.6, 72)], 1, y - 3.4, y + 3.4, 'Pine', (.36, .30, .24)) for x in (-34, 34) for y in (-52, 52)]; [m.box((x - 1.2, -50, 59), (x + 1.2, 50, 72), 'Pine', (.36, .30, .24), .4, along=1) for x in (-35, 35)]; [m.box((-33, y - 1.2, 59), (33, y + 1.2, 72), 'Pine', (.36, .30, .24), .4, along=0) for y in (-53, 53)]
    m.box((-37.6, -22, 60.6), (-35.8, 22, 70.6), 'Pine', (.42, .34, .27), .5, along=1); m.at((-37.6, 0, 65.6), (0, -90, 0)); m.lathe([[.9, 0], [.8, 1.4], [1.8, 2.4], [1.7, 3.4], [.1, 3.8]], 'Wood', seg=12); m.at()
    m.box((28, 49, 0), (39, 56, 1.4), 'Pine', (.42, .30, .19), .2)       # folded card under the short leg
    shade(m, 0, lambda x, y, z: 1 - .35 * math.exp(-(((x - 12) / 14) ** 2 + ((y + 30) / 12) ** 2)) * (z > 75) - .2 * math.exp(-(((x + 4) / 7) ** 2 + ((y - 44) / 7) ** 2)) * (z > 75) - .30 * (max(abs(x) / 42, abs(y) / 60) ** 6 if z > 70 else 0))
    t = Model('Back_OnTable'); Z = 76.6; t.at((30, 22, Z)); t.lathe([[7.6, 0], [8, .3], [11, 1.9], [11.3, 2.2], [10.8, 2.1], [7.8, .7], [.1, .6]], 'Enamel', (.80, .78, .72), seg=26, cap=False); t.at((30, 22, Z + 1.2), (0, -4, 60)); t.strip([(-9, 0, .9, .7, .15), (-3, 0, 1.2, .35, .16), (3, 0, 1, .35, .16), (5, 0, .7, 1.3, .12), (7, 0, .6, 1.9, .12), (9, 0, .9, 1.2, .1)], 'Chrome', seg=6)
    t.at((-14, -46, Z), (0, 0, 40)); t.lathe([[2.6, 0], [3, .4], [4.1, 3], [4.4, 7.6], [4.2, 7.8], [4, 7.4], [3.7, 3], [.1, 1.2]], 'Enamel', (.16, .22, .30), seg=20, cap=False); t.tube(curve([(4.1, 0, 6.4), (6.4, 0, 6.6), (6.4, 0, 3.4), (4, 0, 2.6)], 4), .45, 'Enamel', (.16, .22, .30), seg=6)
    t.at((-30, 40, Z)); t.lathe([[5, 0], [5.4, .2], [5.4, 1.3], [5, 1.3], [4.8, .5], [.1, .5]], 'Steel', TIN, seg=20, cap=False); t.lathe([[2.4, .5], [2.2, 1.2], [1.5, 1.6], [1.4, 5.4], [1.0, 5.6], [.1, 5.1]], 'Plain', (.66, .62, .50), seg=12, cap=False); t.tube([(0, 0, 5), (.2, 0, 6.3)], .12, 'Plain', DARK, seg=4)
    for i, (x, y, a) in enumerate(((-24, 8, 3), (-24, -1, -2), (-24, -10, 1), (-24, -19, 6), (-34, 7, -4), (-34, -2, 2), (-34, -11.4, -9), (-13, -8, 28))): t.at((x, y, Z + .1), (0, 0, a)); k = SPOT['card%d' % (i + 1)]; t.card([(-4.4, -3.1, 0), (-4.4, 3.1, 0), (4.4, 3.1, 0), (4.4, -3.1, 0)], 'Back', k)       # a game nobody finished, laid for one
    for i in range(12): t.at((-13 + .1 * (i % 3), 12 + .15 * (i % 4), Z + .08 + .09 * i), (0, 0, 4 + 2 * (i % 3))); t.card([(-4.4, -3.1, 0), (-4.4, 3.1, 0), (4.4, 3.1, 0), (4.4, -3.1, 0)], 'Back', SPOT['card0'])
    t.at(); return m
def jar(m, r, h, fill, seg=16):
    m.lathe([[r - .5, 0], [r, .6], [r, h - 4], [r * .74, h - 1.8], [r * .74, h]], 'Glass', seg=seg, cap=False); m.lathe([[r * .78, h - 1.4], [r * .8, h - .6], [r * .8, h + .8], [r * .7, h + 1.1], [.1, h + 1.1]], 'Steel', TIN, seg=seg, cap=False)
    if fill: q, c = fill; m.lathe([[r - .7, .7], [r - .6, 1], [r - .6, 1 + (h - 5.5) * q], [r * .5, 1.3 + (h - 5.5) * q], [.1, 1.2 + (h - 5.5) * q]], 'Snow', c, seg=seg, cap=False)
def shelves():
    """Two boards on iron brackets; jars and tins where the set has them, two gaps in the dust."""
    m = Model('Back_Shelves'); T = (.50, .40, .30); r = random.Random(9)
    for z in (148, 184): m.box((594, -75, z), (L - .2, 35, z + 4), 'Pine', T, .7, along=1); [m.tube([(L - 1, y, z - 17), (L - 5, y, z - 9), (597, y, z - .4)], .8, P_, IRON, seg=6) or m.box((L - 1, y - 1.5, z - 19), (L - .1, y + 1.5, z), P_, IRON, .2) or m.box((596, y - 1.5, z - .7), (L, y + 1.5, z), P_, IRON, .2) for y in (-62, 22) for P_ in ('Plain',)]
    for i in range(7):
        y, z = -64 + 15 * i, (152, 188)[i % 2]; m.at((606 + r.uniform(-2, 2), y + r.uniform(-1.5, 1.5), z), (0, 0, 90 + r.uniform(-24, 24)))
        if i in (0, 3, 4, 6): tin(m, 5, 11.6, 'soup%d' % (i % 3), SPOT, 'Back', seg=18)
        else: jar(m, 5, 15, ((.8, (.46, .30, .12)), (.35, (.55, .50, .40)), (.62, (.24, .10, .06)))[i % 3])
    m.at((604, -24, 152)); jar(m, 4.4, 13, None); m.at((607, 20, 152), (0, 90, 0)); m.at((607, 24, 188)); m.lathe([[4, 0], [4.4, .4], [5.2, 7], [5, 7.2], [4, 1], [.1, 1]], 'Enamel', (.6, .58, .5), seg=16, cap=False); m.at((605, -8, 188), (0, 0, 70)); m.box((-7, -4.4, 0), (7, 4.4, 9), 'Pine', (.42, .30, .19), .4); m.at(); return m
def cupboard():
    """The pantry: a cupboard 84 wide, tin in its doors with holes punched for air. Zero is the middle of its back, it looks to +y. The right door has come open."""
    m = Model('Back_Cupboard'); C = CUP; w, dp, h = 42, 29, 188; r = random.Random(11)
    [m.box((s * w, 0, 0), (s * (w - 2.6), dp, h), 'Paint', C, .6, along=2) for s in (-1, 1)]; m.box((-w + 2, 0, 8), (w - 2, 1.4, h - 2), 'Planks', (.45, .40, .34), 0, along=0); m.box((-w - 2.4, 0, h - 2), (w + 2.4, dp + 3.4, h + 2.4), 'Paint', C, .9, along=0); m.box((-w + 2, dp - 3, 0), (w - 2, dp - .4, 9), 'Paint', C, .5, along=0); m.box((-2, dp - 2.4, 9), (2, dp - .2, h - 2), 'Paint', C, .4, along=2); m.box((-w + 2, dp - 2.4, h - 9), (w - 2, dp - .2, h - 1), 'Paint', C, .4, along=0)
    SH = (9, 47, 82, 116, 148)
    for z in SH: m.box((-w + 2.4, 1.2, z - 2), (w - 2.4, dp - 3, z), 'Pine', (.46, .38, .30), .3, along=0)
    kinds = [((-28, 14, 's'), (-8, 15, 'c'), (14, 14, 's'), (30, 14, 'c')), ((-30, 12, 'j'), (-18, 16, 'j'), (8, 13, 't'), (21, 15, 'j'), (32, 13, 't')), ((-26, 14, 'p'), (4, 12, 'j'), (16, 15, 't'), (16, 15, 'T'), (30, 13, 'j')), ((-30, 13, 't'), (9, 15, 'j'), (23, 12, 'b')), ((-24, 14, 'x'), (14, 13, 'j'), (30, 14, 'j'))]
    for z, row in zip(SH, kinds):
        for i, (x, y, k) in enumerate(row):
            m.at((x, y, z), (0, 0, r.uniform(-16, 16)))
            if k == 'j': jar(m, r.uniform(4.2, 5.2), r.uniform(13, 18), (r.uniform(.25, .85), r.choice(((.46, .30, .12), (.24, .09, .05), (.50, .45, .34), (.16, .18, .07)))), 14)
            if k in 'tT': m.at((x + (k == 'T') * .7, y, z + (13.4 if k == 'T' else 0)), (0, 0, r.uniform(-20, 20))); tin(m, 4.8, 11.6, 'soup%d' % r.randrange(3), SPOT, 'Back', seg=16)
            if k == 's':        # a sack, folded over at the top
                q = 'seed' if i else 'flour'; a = np.linspace(0, 6.2832, 25); u0, v0, u1, v1 = SPOT[q]; hh = 25
                G_ = np.array([[(10.4 * (1 + .10 * math.sin(math.pi * t)) * np.sign(math.cos(b)) * abs(math.cos(b)) ** .6, 7.2 * (1 + .16 * math.sin(math.pi * t) - .72 * max(0, t - .72) / .28) * np.sign(math.sin(b)) * abs(math.sin(b)) ** .7 + .5 * math.sin(3 * b + 7 * t), hh * t + .8 * math.sin(2 * b) * t) for b in a] for t in np.linspace(0, 1, 9)]); grid(m, G_, 'Canvas', (.60, .55, .42), (50, 25)); F_ = [[(-9 + 18 * i / 6, 7.55 * (1 + .16 * math.sin(math.pi * t) - .72 * max(0, t - .72) / .28) + .5 * math.sin(math.pi * i / 6) + .3, hh * t) for i in range(7)] for t in np.linspace(.1, .74, 6)]; grid(m, np.array(F_), 'Back', (1, 1, 1), rect=(u0, v0, u1, v1)); m.tube([(-9, 1.6, hh), (0, 2, hh + .8), (9, 1.4, hh)], [1.4, 1.7, 1.3], 'Canvas', (.55, .5, .38), seg=7)
            if k == 'c': m.lathe([[7, 0], [8, .7], [8.6, 10], [7.4, 19], [8, 20.4], [7.6, 20.4], [6.6, 19], [.1, 18]], 'Plain', (.40, .34, .25), seg=22, cap=False); m.lathe([[8.55, 11], [8.6, 13]], 'Plain', (.06, .09, .20), seg=22, cap=False); m.lathe([[8.4, 20.4], [8.4, 21.4], [2, 22.4], [1.6, 24], [.1, 24.2]], 'Wood', seg=18, cap=False)
            if k == 'p': [(m.at((x, y, z + 1.3 * j), (0, 0, 30 * j)), plate(m, 10.6, (.66, .64, .56), seg=20)) for j in range(6)]
            if k == 'b': m.box((-8, -6, 0), (8, 6, 17), 'Pine', (.44, .32, .21), .5)
            if k == 'x': m.box((-15, -10, 0), (15, 10, 8), 'Pine', (.36, .26, .17), .6); m.at((x + 2, y, z + 8), (0, 0, 12)); m.box((-13, -8, 0), (13, 8, 7), 'Pine', (.42, .30, .19), .6)
    m.at((-16, 14, h + 2.4), (0, 0, 9)); m.box((-17, -11, 0), (17, 11, 14), 'Pine', (.38, .28, .18), .6); m.at((22, 14, h + 2.4)); m.lathe([[11, 0], [12.4, 3], [13.6, 16], [13.2, 16], [11.8, 3], [.1, 1]], 'Steel', (.45, .43, .40), seg=22, cap=False); m.at(); shade(m, 0, lambda x, y, z: .6 + .4 * min(1, z / 30))
    for side in (1, -1): cupdoor('Back_CupboardDoor' + ('' if side > 0 else '2'), side)
    return m
def cupdoor(name, s):
    C = CUP; d = Model(name); dw, z0, z1 = 39.6, 10, 178       # zero is the hinge, it reaches to +y, its outside is s * x
    for a, b, c, e in ((0, 6, z0, z1), (dw - 6, dw, z0, z1), (0, dw, z0, z0 + 8), (0, dw, 92, 99), (0, dw, z1 - 8, z1)): d.box((-1, a, c), (1, b, e), 'Paint', C, .4, along=1 if b - a > 10 else 2)
    for c, e in ((z0 + 7, 93), (98, z1 - 7)):
        d.box((-.3, 5, c), (.3, dw - 5, e), 'Steel', (.36, .35, .32), 0); cy, cz = dw / 2, (c + e) / 2
        for q, n in ((4, 8), (8, 14), (11.6, 20)): [d.box((s * .28, cy + q * math.cos(t) - .4, cz + q * 1.9 * math.sin(t) - .4), (s * .42, cy + q * math.cos(t) + .4, cz + q * 1.9 * math.sin(t) + .4), 'Plain', DARK, 0) for t in np.linspace(0, 6.2832, n + 1)[:-1]]
    [d.tube([(s, -.4, z - 4), (s, -.4, z + 4)], .7, 'Steel', BRASS, seg=7) for z in (24, 164)]; d.at((s, dw - 3, 96), (0, 90 * s, 0)); d.lathe([[.9, 0], [.8, 1.2], [1.8, 2.4], [1.6, 3.4], [.1, 3.8]], 'Plain', (.55, .52, .44), seg=12); d.at(); shade(d, 0, lambda x, y, z: (.6 + .4 * min(1, z / 30)) * (1 - .35 * math.exp(-(((y - dw) / 9) ** 2 + ((z - 96) / 20) ** 2)))); return d

# ---------------------------------------------------------------- on the walls, on the floor
def onwalls():
    m = Model('Back_Walls'); X = L - .1; P_ = 'Plain'
    framed(m, (X, 78, 164), 180, 26, 19.5, 'photo', 3, spot=SPOT, mat='Back'); framed(m, (X, -142, 160), 180, 24, 34, 'calendar', -1.5, None, spot=SPOT, mat='Back'); nail(m, (X - .4, -142, 176)); framed(m, (X, -86, 142), 180, 11, 15, 'note', 4, None, spot=SPOT, mat='Back'); nail(m, (X - .4, -86, 148.6))
    framed(m, (250, W - .1, 158), -90, 34, 25.5, 'sampler', -2, spot=SPOT, mat='Back', tint=(1.2, 1.1, 1))
    # the post with the heights: on the side of the door where the light falls
    m.card([(204.2, W - 3.25, HEIGHT[0]), (194.4, W - 3.25, HEIGHT[0]), (194.4, W - 3.25, HEIGHT[1]), (204.2, W - 3.25, HEIGHT[1])], 'Back', SPOT['height'])
    # a rail with pegs on the wall at +y: a hat, rope, a sieve; two are empty
    T = (.40, .32, .25); y = W; m.box((318, y - 2.4, 166), (486, y, 176), 'Pine', T, .7, along=0)
    for x in range(330, 480, 24): m.tube([(x, y - 2, 170), (x, y - 7, 171), (x, y - 10, 173.4)], [1.1, .9, 1.1], 'Wood', (1.2, 1.05, .95), seg=8)
    r = random.Random(4)
    for i in range(5): R_ = 14 - .5 * i; m.tube([(354 + R_ * .74 * math.sin(t) + .4 * math.sin(3 * t + i), y - 4 - .9 * i + .5 * math.sin(2 * t + i), 173 - R_ * 1.3 + R_ * 1.3 * math.cos(t)) for t in np.linspace(0, 6.2832, 25)[:-1]], .75, 'Wool', (.46, .37, .23), seg=6, closed=True)
    m.at((402, y - 6, 166), (-68, 0, 6)); m.lathe([[17, 0], [17.6, .8], [10.4, 1.5], [10, 9], [8, 11.6], [.1, 11]], 'Wool', (.12, .095, .07), seg=26, cap=False); m.lathe([[10.5, 1.6], [10.4, 4]], P_, DARK, seg=26, cap=False); m.at()
    m.at((450, y - 5, 157), (90, 0, 0)); m.lathe([[14, -4], [14.4, -4], [14.4, 4], [14, 4], [14, -4]], 'Pine', (.6, .48, .34), seg=28, cap=False); [m.tube([(-13.4 + 0 * i, a, -3), (13.4, a, -3)] if k else [(a, -13.4, -3), (a, 13.4, -3)], .08, 'Steel', (.5, .48, .45), seg=3) for k in (0, 1) for a in np.linspace(-9, 9, 7)]; m.at()
    # two snowshoes, crossed, on one nail
    for s in (-1, 1):
        m.M = Matrix.Translation((524, y - 2.4 - 1.8 * (s > 0), 168)) @ Matrix.Rotation(math.radians(s * 15), 4, 'Y')
        O = [(12 * math.sin(t) * (1 if math.cos(t) > 0 else 1 - .75 * (-math.cos(t)) ** 2), 0, (26 if math.cos(t) > 0 else 40) * math.cos(t)) for t in np.linspace(0, 6.2832, 37)[:-1]]; m.tube(O, .95, 'Wood', (1.5, 1.2, .95), seg=6, closed=True); m.tube([(0, 0, -40), (0, 0, -58)], [1.2, .8], 'Wood', (1.5, 1.2, .95), seg=6)
        for z in (10, -12): m.tube([(-11.4 if z > 0 else -10.4, 0, z), (11.4 if z > 0 else 10.4, 0, z)], .9, 'Wood', (1.4, 1.1, .9), seg=6)
        for i in range(-7, 8):
            for q in (-1, 1): p = [(q * u + 3.1 * i, u * 1.5) for u in np.linspace(-26, 26, 53)]; p = [(a, b) for a, b in p if abs(a) < 11.6 * (1 if b > 0 else max(.1, 1 - .75 * (b / 40) ** 2)) * max(0, 1 - (b / (26 if b > 0 else 40)) ** 2) ** .5]; len(p) > 1 and m.tube([(p[0][0], .2 * q, p[0][1]), (p[-1][0], .2 * q, p[-1][1])], .16, P_, (.42, .33, .20), seg=3)
    m.at(); nail(m, (524, y - 4, 176), (0, -1, 0), .7)
    # the light that is dead: a china switch by the front door, wire on knobs to the ceiling, a bulb in a tin shade
    m.box((0, -53.6, 118), (1, -46.4, 126), 'Wood', (1.1, 1, .9), .3); m.at((1, -50, 122), (0, 90, 0)); m.lathe([[2.9, 0], [2.9, .8], [2, 2], [.1, 2.2]], P_, (.70, .68, .60), seg=18); m.at(); m.box((2.8, -50.4, 121), (4.6, -49.6, 123.8), P_, (.10, .08, .06), .2)
    c = [(1, -50, 126), (1.2, -50.6, 170), (1, -50, 214), (1.4, -50.4, H - 2), (9, -52, H - 1.4), (72, -60, H - 1.2), (72, -60, H - 13), (88, -61, H - 13), (89, -61, H - 1.4), (222, -94, H - 1.2), (222, -94, H - 13), (238, -96, H - 13), (239, -96, H - 1.4), (372, -122, H - 1.2), (372, -122, H - 13), (388, -123, H - 13), (389, -123, H - 1.4), (452, -132, H - 1.2)]; [m.tube([(x, y - .9 * k, z) for x, y, z in c], .28, P_, (.045, .040, .035), seg=5) for k in (0, 1)]
    for x, y_, z, a in ((0, -50.4, 150, 90), (0, -50.4, 196, 90), (40, -56, H, 180), (150, -77, H, 180), (300, -108, H, 180), (420, -128, H, 180)): m.at((x, y_, z), (0, a, 0)); m.lathe([[1.1, 0], [1.1, 1.2], [.8, 1.6], [1.1, 2], [1, 2.8], [.1, 3]], P_, (.70, .68, .60), seg=10); m.at()
    d = Model('Back_LampDead'); d.lathe([[3.4, 53], [3.6, 54]], P_, (.70, .68, .60), seg=16); d.tube([(0, 0, 53), (0, 0, 12)], .3, P_, (.045, .040, .035), seg=5); d.lathe([[1.6, 8], [1.8, 12.4], [.4, 13.6]], 'Steel', BRASS, seg=12); d.lathe([[17, 2], [17.4, 2.2], [12, 7], [5, 10], [2.2, 11.4]], 'Enamel', (.10, .16, .13), seg=28, cap=False); d.lathe([[16.8, 2.2], [11.8, 6.6], [4.8, 9.6], [2, 10.8]], 'Enamel', (.6, .58, .5), seg=28, cap=False); d.lathe([[.05, -1], [1.8, -.4], [3, 2], [2.8, 4.4], [1.4, 7], [1.3, 8]], 'Glass', seg=14, cap=False)
    # at knee height on both sides of the front door: a nail, and what is left of a string
    for y_ in (FRONT[0] - 5, FRONT[1] + 5): nail(m, (3.1, y_, 34), (1, 0, 0), .5); m.tube([(3.7 + .5 * math.cos(t), y_, 34 + .5 * math.sin(t) + .0 * t) for t in np.linspace(0, 6.28, 9)[:-1]], .2, 'Wool', (.62, .54, .38), seg=4, closed=True)
    m.tube(curve([(3.7, FRONT[1] + 5, 33.6), (5, FRONT[1] + 6, 24), (4, FRONT[1] + 5, 10), (7, FRONT[1] + 6, 1), (16, FRONT[1] + 14, .5), (24, FRONT[1] + 4, .5), (17, FRONT[1] - 4, .6), (10, FRONT[1] + 2, .6)], 5), .2, 'Wool', (.62, .54, .38), seg=4); m.tube(curve([(3.7, FRONT[0] - 5, 33.6), (4.6, FRONT[0] - 5.6, 29), (4, FRONT[0] - 4.6, 25)], 4), .2, 'Wool', (.62, .54, .38), seg=4)
    # a blanket on a rod for the draught, pushed aside
    k = Model('Back_Draught'); k.tube([(8, -196, 220), (8, -52, 219.4)], .9, 'Wood', (1.3, 1.1, .9), seg=8); [k.box((0, q - 1.4, 216), (10, q + 1.4, 218.8), 'Pine', T, .3) for q in (-192, -56)]
    def bl(u, v): t = 1 - .3 * math.sin(math.pi * min(1, v * 1.25)) ** 2; return (8 + (2.8 * math.sin(u * 30 + .9 * math.sin(3 * v)) + 1.1 * math.sin(u * 63 + 1)) * (.8 + .3 * v), -180 + (u - .5) * 27 * t + 1.2 * math.sin(4 * v), 220 - (207 + 4 * math.sin(8 * u)) * v)
    k.sheet(bl, 66, 22, 'Wool', (.20, .085, .07), size=(120, 207)); G_ = np.array([[bl(u, v) for u in np.linspace(0, 1, 67)] for v in (.90, .925, .95)]); G_[..., 0] += .35; grid(k, G_, 'Wool', (.05, .045, .045), (120, 9)); shade(k, 0, lambda x, y, z: .6 + .4 * min(1, z / 60)); return m
def onfloor():
    m = Model('Back_Broom'); m.tube([(26, -214, 34), (8, -222, 158)], 1.2, 'Wood', (1.5, 1.25, 1), seg=8); r = random.Random(3); m.tube([(27, -213.6, 26), (25.4, -214.2, 38)], [3.4, 1.8], 'Canvas', (.44, .32, .16), seg=9); [m.tube([(27 + r.uniform(-2.6, 2.6), -213.4 + r.uniform(-2, 2), 27), (30 + r.uniform(-3, 5), -212.6 + 10 * r.uniform(-1, 1), r.uniform(.2, 3))], .3, 'Canvas', (.50, .37, .19), seg=3) for _ in range(46)]; m.tube([(29 + 3.8 * math.cos(t), -213 + 6 * math.sin(t), 18) for t in np.linspace(0, 6.2832, 13)[:-1]], .3, 'Wool', (.35, .08, .06), seg=4, closed=True)
    m = Model('Back_SmallBoots'); [(m.at((0, k * 5.4, 0), (0, 0, k * 6)), boot(m, .60, (.28, .05, .04), 21, False, 'Plain')) for k in (-1, 1)]; m.at()
    m = Model('Back_Blown'); r = np.random.default_rng(9); ph = r.uniform(0, 6.3, 6); y0, y1 = FRONT
    def bl(u, v): y = y0 + 2 + (y1 - y0 - 4) * v; e = min(1, 7 * v, 7 * (1 - v)) ** .6; reach = 62 + 18 * math.sin(5 * v + ph[0]) + 11 * math.sin(13 * v + ph[1]); return (.5 + reach * u, y + (y + 115) * .22 * u, (3.6 * (1 - u) ** 2 * (.35 + 1.3 * abs(2 * v - 1.1) ** 1.6) + .5 * math.sin(9 * u + 14 * v) * (1 - u)) * e + .5 - 1.5 * u ** 4)
    m.sheet(bl, 16, 26, 'Snow', size=(62, 90))
    for _ in range(60): x, y = 20 + abs(r.normal(0, 80)), r.normal(-116, 34); q = r.uniform(.4, 1.5); m.ball((x, max(y, -222), .1), (q * 1.6, q * 1.3, q * .4), 'Snow', seg=6, rings=4)
def bedroom():
    """One bed. Whoever slept in it got up, and pulled the cover straight on one side."""
    m = Model('Back_Bed'); T = (.95, .85, .75); x0, x1, y0, y1 = 190, 290, 310, 470
    for x in (x0 + 3, x1 - 3): m.tube([(x, y1 - 4, 0), (x, y1 - 4, 96)], 2.6, 'Wood', T, seg=10); m.ball((x, y1 - 4, 99), 3.6, 'Wood', T, seg=12, rings=8); m.tube([(x, y0 + 3, 0), (x, y0 + 3, 62)], 2.6, 'Wood', T, seg=10); m.ball((x, y0 + 3, 65), 3.4, 'Wood', T, seg=12, rings=8); m.box((x - 1.4, y0 + 3, 28), (x + 1.4, y1 - 4, 42), 'Wood', T, .6, along=1)
    for y, z in ((y1 - 4, 88), (y1 - 4, 56), (y0 + 3, 56), (y0 + 3, 34)): m.box((x0 + 3, y - 1.2, z - 4), (x1 - 3, y + 1.2, z + 4), 'Wood', T, .8, along=0)
    [m.tube([(x0 + 14 + 14.4 * i, y1 - 4, 54), (x0 + 14 + 14.4 * i, y1 - 4, 88)], .9, 'Wood', T, seg=7) for i in range(6)]; m.box((x0 + 5, y0 + 6, 36), (x1 - 5, y1 - 7, 54), 'Canvas', (.55, .53, .46), 4, seg=3)
    r = np.random.default_rng(2); ph = r.uniform(0, 6.3, 6)
    def cov(u, v):
        s = -66 + 132 * u; y = y0 + 5 + 116 * v - 14 * v * u; x = 240 + max(-49, min(49, s)); dn = max(0, abs(s) - 49); f = 1.8 * math.sin(6 * v + 7 * u + ph[0]) + 1.2 * math.sin(17 * u - 8 * v + ph[1]) + .8 * math.sin(23 * v + 5 * u) + 7 * math.exp(-((v - .93) / .06) ** 2) + 5 * math.exp(-(((s - 6) / 15) ** 2 + ((v - .45) / .32) ** 2)); return (x + (1.6 * math.sin(v * 17 + ph[2]) + 1.6) * np.sign(s) * min(1, dn / 6), y, max(55.2, 57 + f * .8) - dn * 1.25 - 2 * (dn > 0))
    G_ = np.array([[cov(u, v) for u in np.linspace(0, 1, 45)] for v in np.linspace(0, 1, 37)]); grid(m, G_, 'Wool', (.15, .17, .23), (132, 116)); m.tube(edge(G_), .5, 'Wool', (.11, .13, .18), seg=5, closed=True); pillow(m, (240, 442, 53), 4, 5, 62, 34, 13, 'Canvas', (.60, .57, .49))
    m = Model('Back_Stand'); m.box((-19, -16, 56), (19, 16, 58.6), 'Pine', (.5, .4, .3), .6); [m.box((x - 1.6, y - 1.6, 0), (x + 1.6, y + 1.6, 56), 'Pine', (.42, .34, .26), .4, along=2) for x in (-15, 15) for y in (-12, 12)]; m.box((-16, -13, 42), (16, 13, 56), 'Pine', (.44, .36, .28), .4); m.at((0, -13, 49), (90, 0, 0)); m.lathe([[.9, 0], [1.8, 2], [.1, 3.4]], 'Wood', seg=10); m.at((3, 0, 58.6)); m.lathe([[6, 0], [6, .6], [2, 3], [2, 6], [5, 9], [5, 12], [2.4, 14]], 'Steel', (.6, .42, .2), seg=18); m.lathe([[2.4, 14], [4.2, 18], [2.6, 24], [2.4, 32]], 'Glass', seg=16, cap=False); m.at()

# ---------------------------------------------------------------- where everything stands
def rename(old, new): m = MODELS.pop(old); m.name = new; MODELS[new] = m
def build():
    covers(); floor(); shell(); outside(); flatroof(); window(); closet(); patch(); stove(); woodbox(); table(); shelves(); cupboard(); onwalls(); onfloor(); bedroom(); beds(); lantern('Back_Lantern', 'BackFlame', (.11, .12, .11)); chairs(); rename('Farm_ChairLadder', 'Back_Chair'); hung(); [rename('Hall_Hung' + n, 'Back_Coat' + n) for n in 'ACDE']
    for n in ('Floor', 'Shell', 'Outside', 'FlatRoof', 'Window', 'Glass', 'Frost', 'Curtain', 'Closet', 'Patch', 'Tin', 'Shelves', 'Walls', 'Draught', 'Broom', 'Blown', 'Bed'): place('Back_' + n)
    place('Back_ClosetDoor', (CLOSET[1] - 1, -W + 1.4, 1.5), 55, 'closet_door'); [place('Back_Coat' + n, (x, -W - 34 + d, 168 + z), 180 + a) for n, x, d, z, a in (('E', 174, 0, 0, 4), ('A', 189, 5, -1, -6), ('D', 204, 0, 0, 3), ('C', 216, 5, 0, -4))]
    place('Back_Stove', (505, 150, 0), 0, 'stove'); place('Back_WoodBox', (560, 60, 0), 0, 'wood_box'); place('Back_Table', (560, -140, 0), 0, 'table'); place('Back_OnTable', (560, -140, 0)); place('Back_Lantern', (572, -170, 76.6), 25, 'lantern'); place('Back_LampDead', (452, -132, H - 54.6), 0, 'lamp_dead')
    place('Back_Cupboard', (466, -W + .4, 0), 0, 'cupboard'); place('Back_CupboardDoor2', (466 - 41.6, -W + 30.8, 0), -90, 'cupboard_left'); place('Back_CupboardDoor', (466 + 41.6, -W + 30.8, 0), 64, 'cupboard_right')
    place('Back_BedA', (372, 58, .1), 12, 'bed1'); place('Back_BedB', (392, 196, .1), -8, 'bed2'); place('Back_BedC', (330, 128, .1), 4, 'bed3')
    place('Back_Chair', (578, 200, 0), 48, 'odd_chair'); place('Back_SmallBoots', (22, -44, .1), 172); place('Back_Stand', (162, 450, 0), 0)

SCENE_ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'scenes.json'), encoding='utf-8-sig'))['scenes']['back_room']
STAGE = {k: SCENE_[k] for k in ('on', 'origin', 'moon', 'exposure', 'fill', 'car', 'player', 'spots', 'shots', 'trees', 'dry', 'sound')}      # only for the pictures: the place itself stays as data/scenes.json has it
WARM, FIRE, COLD = (1, .72, .42), (1, .46, .17), (.45, .60, 1)
GAME_LIGHTS = [light((444, 126, 50), 14, 900, FIRE, .5, True, flicker=.3), light((560, -166, 112), 12, 760, WARM, .35, True, flicker=.1), light((330, -300, 220), 9, 900, COLD, .2),
               light((330, 30, 200), 5, 430, (1, .76, .52), .1), light((170, -30, 186), 5.5, 400, (1, .76, .54), .1), light((-70, -118, 170), 8, 520, COLD, .3), light((160, 400, 190), 4, 300, (.6, .68, 1), .1), light((560, 20, 205), 3, 300, WARM, .1), light((215, 180, 196), 4, 320, (1, .72, .46), .1), light((430, -110, 206), 3, 300, WARM, .1), light((182, -226, 150), 1.2, 110, (1, .78, .56), .1),
               light((100, 1500, 640), 60, 2200, (.55, .68, 1), .3, True)]
SHOTS = {'near_beds': ((230, 20, 150), (370, 130, 0), 62, .5), 'near_quilt': ((330, -30, 110), (380, 60, 5), 60, .4), 'near_bag': ((330, 130, 120), (400, 200, 5), 60, .6), 'near_stove': ((390, 90, 118), (500, 150, 62), 56, .2), 'near_table': ((470, -60, 130), (560, -140, 80), 62, .3), 'near_shelf': ((500, -20, 150), (612, -20, 160), 60, .5), 'near_cup': ((440, -140, 130), (485, -225, 60), 74, 1.6), 'near_window': ((330, -110, 145), (330, -230, 143), 64, .8),
         'near_closet': ((170, -90, 145), (195, -232, 110), 66, 1.0), 'near_post': ((205, 120, 150), (188, 230, 158), 70, .9), 'near_patch': ((130, 80, 145), (0, 85, 140), 64, .8), 'near_door': ((200, -90, 145), (0, -115, 110), 66, .7), 'near_corner': ((440, 60, 150), (580, 205, 80), 60, .9), 'near_floor': ((180, -190, 110), (260, -100, 0), 62, .6), 'near_rail': ((400, 60, 150), (420, 230, 160), 74, .6), 'bedroom': ((150, 236, 150), (220, 420, 70), 72, 1.6), 'ceil': ((200, 0, 120), (500, 60, 250), 70, .8),
         'yard': ((-560, -330, 132), (-90, -90, 140), 50, 1.4), 'chair_night': ((300, -190, 146), (158, 200, 88), 62, .5), 'above_night': ((70, -186, 92), (430, 96, 128), 58, .5), 'roof': ((690, 2060, 500), (296, 1812, 306), 54, 1.6), 'hunter': ((-196, -200, 124), (480, 66, 64), 36, .8)}
if __name__ == '__main__' and sys.argv[1:2] == ['drape']: bpy.ops.wm.read_factory_settings(use_empty=True); np.save(WORK + 'cloth/Back_%s.npy' % sys.argv[2], drape(sys.argv[2])); print('cover', sys.argv[2]); sys.exit()
if __name__ == '__main__' and sys.argv[1:2] == ['cloth']: [os.path.exists(WORK + 'cloth/Back_%s.npy' % n) and os.remove(WORK + 'cloth/Back_%s.npy' % n) for n in COVERS]; covers()
run(globals())
