"""A ranger's log cabin deep in the forest: one room, the place where the forest ending happens. x 0 (the way in) to 640, y -300 to 300, open to the roof: walls 250, ridge 440 along x.
python ranger_cabin.py look <picture,...> [full] [bare]     python ranger_cabin.py cloth  (the blankets anew)     python export_stop.py ranger_cabin
Whoever lived here cut a stroke into the door frame for every day. On the side of the latch (y 45 to 61) the count goes on: the first strokes are grey, the last one is still white.
On the other side (y -61 to -45) there is an older count by another hand, all of it grey. It stops in the middle of a week. Nothing says whether they left or not.
The light: a headlamp strapped round a jug of water, hung from the beam; the fire; blue from the windows. A strip of tape under the food counts it down; the tins on the shelf are what the last number says. The stove is an oil drum on iron legs, its pipe goes out at x 480, y 180."""
import math, random, subprocess
import numpy as np
from stopkit import *
from farmhouse import shade, cloth, leaf, thumb, tin, fewer, split, kettle, boot, plate, coat, chairs, modern, cord, NICKEL
from cottage import boards, finer
from back_room import pillow, plank, grid, edge
from lodge import beam, cup, thin
from ranger_cabin_signs import SPOT
kit.PRINTS = tuple(dict.fromkeys((*kit.PRINTS, 'Ranger'))); kit.GLOW.clear()
NAME, EVENTS, OUT = 'ranger_cabin', [], (-14, -314, 654, 314)
L, W, H, RIDGE = 640, 300, 250, 440
GLOWS = {'RangerFire': ((1.0, .21, .015), 1.7), 'RangerEmber': ((1.0, .11, .012), 1.3), 'RangerJug': ((.60, .80, .72), .42), 'RangerJugDim': ((.34, .44, .41), .16), 'RangerBeam': ((.95, 1.0, .97), 9.0), 'RangerLed': ((.9, .10, .03), 3.0)}
DARK, IRON, CHINK, LOG = (.022, .021, .022), (.045, .042, .040), (.70, .70, .69), (.345, .385, .435)
DOOR, WINS = (-45, 45, 0, 204), ((-230, -120, 95, 195), (120, 230, 95, 195))
SX, SY, BX = 480, 180, (322, 560)       # the pipe; the two beams
top = lambda y: H + (RIDGE - H) * (1 - abs(y) / W)
near = lambda x, y, z, a, b, c, r: math.exp(-(((x - a) / r) ** 2 + ((y - b) / r) ** 2 + ((z - c) / r) ** 2))
soot = lambda x, y, z: 1 - .55 * near(x, y, z, SX, SY, 330, 95) - .25 * near(x, y, z, SX, W, 200, 100)
def vary(r, c, a=.82, b=1.16): k, w = r.uniform(a, b), r.uniform(-.05, .05); return (c[0] * k * (1 + w), c[1] * k, c[2] * k * (1 - w))

# ---------------------------------------------------------------- blankets: real cloth, kept in <work>/cloth
CLOTHS = {'Made': ((172, 112), (8, 7), 3, .97, .97), 'Thrown': ((186, 138), (14, 16), -9, .74, .80)}      # its size, middle, turn, and how much it is pushed together
def under(name):
    """The bed it falls on: zero is the middle of the bed on its boards, the room at +y."""
    m = Model('Under'); m.box((-96, -40, 0), (96, 38, 11), 'Plain', bevel=4, seg=3); m.box((-98, 37, -6), (98, 45, 7), 'Plain', bevel=3, seg=3); [m.box((x - 5, 36, -50), (x + 5, 46, 40), 'Plain', bevel=2) for x in (-103, 103)]
    if name == 'Made': m.ball((-20, -4, 9), (46, 14, 5), 'Plain')
    if name == 'Thrown': m.ball((30, -8, 9), (30, 16, 8), 'Plain'); m.ball((-20, 14, 9), (22, 12, 7), 'Plain')
    return m
def drape(name, fine=3.0, frames=90):
    size, mid, turn, cx, cy = CLOTHS[name]; m = under(name); nx, ny = int(size[0] / fine), int(size[1] / fine); C = bpy.context; sc = C.scene; sc.frame_start = 1; sc.frame_end = frames + 1
    me = bpy.data.meshes.new('u'); bm = m.bm.copy(); bmesh.ops.triangulate(bm, faces=bm.faces[:]); [setattr(v, 'co', v.co / 100) for v in bm.verts]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); MODELS.pop('Under'); u = bpy.data.objects.new('u', me); C.collection.objects.link(u)
    u.modifiers.new('c', 'COLLISION'); u.collision.thickness_outer = .006; u.collision.cloth_friction = 34; u.collision.use_culling = False; ph = np.random.default_rng(len(name) + 7).uniform(0, 6.3, 6); a = math.radians(turn); V = []; lam = 40.; amp = lam / math.pi * math.sqrt(max(0, 1 - cx))
    for j in range(ny + 1):
        for i in range(nx + 1):
            s, t = i / nx * size[0], (j / ny - .5) * size[1]; z = 21 + amp * (1 + math.sin(2 * math.pi * s / lam + 1.3 * math.sin(t * .045 + ph[0]) + ph[1])) + 1.4 * math.sin(2 * math.pi * t / 43 + 1.5 * math.sin(s * .04 + ph[2])) + .5 * math.sin(s * .13 + t * .16 + ph[3]); x, y = (s - size[0] / 2) * cx, t * cy
            V.append(((mid[0] + x * math.cos(a) - y * math.sin(a)) / 100, (mid[1] + x * math.sin(a) + y * math.cos(a)) / 100, z / 100))
    s = bpy.data.meshes.new('s'); s.from_pydata(V, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]); o = bpy.data.objects.new('s', s); C.collection.objects.link(o); q = o.modifiers.new('cloth', 'CLOTH'); k = q.settings
    k.quality = 9; k.mass = .5; k.air_damping = 2; k.tension_stiffness = k.compression_stiffness = 20; k.shear_stiffness = 8; k.bending_stiffness = 1.6; k.tension_damping = k.compression_damping = 10; k.shear_damping = 8; k.bending_damping = 1; c = q.collision_settings; c.use_collision = True; c.distance_min = .006; c.collision_quality = 4; c.use_self_collision = True; c.self_distance_min = .012; c.self_friction = 12; q.point_cache.frame_start = 1; q.point_cache.frame_end = frames + 1
    for t in range(1, frames + 2): sc.frame_set(t)
    e = o.evaluated_get(C.evaluated_depsgraph_get()).to_mesh(); out = np.array([v.co[:] for v in e.vertices]).reshape(ny + 1, nx + 1, 3) * 100; [bpy.data.objects.remove(b) for b in (o, u)]; return out
def blankets():
    os.makedirs(WORK + 'cloth', exist_ok=True)
    for n in CLOTHS:
        if not os.path.exists(WORK + 'cloth/Ranger_%s.npy' % n): subprocess.run([sys.executable, os.path.abspath(__file__), 'drape', n], check=True)
def blanket(name, tint, stripes, colour, k=1.3):
    """A camp blanket, with bands woven in near its ends. stripes: (from, to) in shares of its length."""
    G_ = finer(np.load(WORK + 'cloth/Ranger_%s.npy' % name), k, 2); G_[..., 1] = np.maximum(G_[..., 1], -42); nv, nu = G_.shape[0] - 1, G_.shape[1] - 1; m = Model('Ranger_Blanket' + name); size = CLOTHS[name][0]; n0 = len(m.bm.faces); grid(m, G_, 'Wool', tint, size); m.bm.faces.ensure_lookup_table()
    for i, f in enumerate(m.bm.faces[n0:]):
        u = (i % nu + .5) / nu
        if any(a < u < b for a, b in stripes):
            for l in f.loops: l[m.col] = (*colour, 1)
    m.tube(edge(G_), .55, 'Wool', tuple(.7 * c for c in tint), seg=5, closed=True); return m

# ---------------------------------------------------------------- the house
def logs(m, ax, at, s, lo, hi, z0, z1, holes, seed, gable=False):
    """Whole logs, 25 a course, no two of one thickness, a pale band of mortar between them. at: how far they come into the room; s: the side of the room."""
    r = random.Random(seed); C_ = 25; k = 0; z = z0
    while z < z1:
        zc = z + C_ / 2; R_ = r.uniform(12.3, 13.6); ph = [r.uniform(0, 6.3) for _ in range(5)]; T = vary(r, LOG, .74, 1.22); a, b = lo, hi; taper = r.uniform(-.7, .7)
        if gable and z > H - 12: w = W * (RIDGE + 12 - z) / (RIDGE - H); a, b = max(lo, -w), min(hi, w)
        segs = [(a, b)]
        for h in holes:
            if z + 7 < h[3] and z + C_ - 7 > h[2]: segs = [q for p in segs for q in ((p[0], min(p[1], h[0])), (max(p[0], h[1]), p[1])) if q[1] - q[0] > 2]
        def f(q, t, up=0.): w = .7 * math.sin(q * .013 + ph[0]) + .35 * math.sin(q * .041 + ph[1]); e = R_ + taper * (q - (lo + hi) / 2) / (hi - lo) + .35 * math.sin(3 * t + q * .02 + ph[2]) + up; d = 13.2 - e * math.cos(t) + .3 * w; zz = zc + e * math.sin(t) + .6 * w; return (at - s * d, q, zz) if ax == 'x' else (q, at - s * d, zz)
        for a, b in segs:
            m.sheet(lambda u, v: f(a + (b - a) * u, math.radians(-68 + 136 * v)), max(1, int((b - a) / 46)), 8, 'Pine', T, size=(b - a, 40), shift=(r.random(), r.random()))
            if b - a > 90 and gable is not None:
                for _ in range(r.choice((0, 1, 1, 2))):      # where it has dried it has split
                    l = r.uniform(40, min(170, b - a - 30)); q0 = r.uniform(a + 8, b - l - 8); t0 = math.radians(r.uniform(-34, 26)); n = 9; wd = r.uniform(.25, .55); p = r.uniform(0, 6); V = []
                    for i in range(n + 1): u = i / n; g = math.radians(100 * wd * (math.sin(math.pi * u) ** .6 + .05) / R_ * .5); c = t0 + .05 * math.sin(5 * u + p) + .012 * math.sin(23 * u + p); V += [f(q0 + l * u, c - g, .10), f(q0 + l * u, c + g, .10)]
                    m.add(V, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], 'Pine', tuple(.26 * c for c in T), along=1 if ax == 'x' else 0)
                for _ in range(int((b - a) / 150 + r.random())): q0 = r.uniform(a + 8, b - 8); t0 = math.radians(r.uniform(-45, 45)); g = r.uniform(1.4, 2.6); m.ball(f(q0, t0, -.35), (.8, g, g * .8) if ax == 'x' else (g, .8, g * .8), 'Pine', tuple(.55 * c for c in T), seg=9, rings=5)      # a knot
        z += C_; k += 1

def shell():
    m = Model('Ranger_Shell'); hs = [DOOR, *WINS]; r = random.Random(7); C = CHINK
    wall(m, 0, -14, -5.8, -W - 14, W + 14, lambda y: top(y) + 6, hs, 'Plaster', C); wall(m, 0, L + 5.8, L + 14, -W - 14, W + 14, lambda y: top(y) + 6, [], 'Plaster', C); [wall(m, 1, *sorted((s * (W + 5.8), s * (W + 14))), -14, L + 14, H + 8, [], 'Plaster', C) for s in (-1, 1)]
    logs(m, 'x', 0, 1, -W - 5, W + 5, 0, RIDGE - 4, hs, 1, True); logs(m, 'x', L, -1, -W - 5, W + 5, 0, RIDGE - 4, [], 2, True); logs(m, 'y', -W, 1, -5, L + 5, -12.5, H, [], 3); logs(m, 'y', W, -1, -5, L + 5, -12.5, H, [], 4)      # the side walls lie half a log lower, as they must when the ends are notched
    def age(x, y, z): e = .60 + .40 * min(1, max(0, z) / 45); return e * soot(x, y, z) * (1 - .25 * max(0, (z - 250) / 190)) * (1 - .16 * math.exp(-((z - 108) / 26) ** 2) * (x < 3 or y < -296))
    # roof: boards from the ridge down, a pole at the ridge, two on each side, and two beams across the room
    n1 = len(m.bm.faces); x = -8.
    while x < L + 8:
        w = r.uniform(17, 24)
        for s in (-1, 1): T = vary(r, (.33, .345, .36), .72, 1.18); d = r.uniform(0, .7); n = 5; V = [(x + e, s * (W + 16) * i / n, top((W + 16) * i / n) + d) for i in range(n + 1) for e in (.25, w - .25)]; m.add(V, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)], 'Pine', T, along=1)
        x += w
    for s in (-1, 1): m.extrude([(s * (W + 16), top(W + 16) + 1.4), (0, RIDGE + 1.4), (0, RIDGE + 15), (s * (W + 16), top(W + 16) + 15)], 0, -30, L + 30, 'Plain', DARK, cuts=2)
    T = (.40, .41, .42); beam(m, (-10, 0, RIDGE - 13), (L + 10, 0, RIDGE - 13), 12, T, 1); [beam(m, (-10, s * y, top(y) - 10), (L + 10, s * y, top(y) - 10), 8.6, vary(r, T), 3 + i + (s > 0)) for i, y in enumerate((106, 212)) for s in (-1, 1)]
    for i, x in enumerate(BX): beam(m, (x, -W - 4, H + 6), (x, W + 4, H + 6), 10.5, T, 20 + i); beam(m, (x, 0, H + 14), (x, 0, RIDGE - 22), 8, T, 22 + i, knots=False)
    shade(m, 0, age); n0 = len(m.bm.faces)
    # window frames, hewn, a deep sill
    F = (.40, .335, .265)
    for a, b, c, d in WINS:
        for p, q, e, h in ((a - 9, a + .5, c - 4, d + 9), (b - .5, b + 9, c - 4, d + 9)): m.box((-1, p, e), (3.6, q, h), 'Pine', vary(r, F), .7, along=2)
        m.box((-1, a - 12, d - .5), (4.4, b + 12, d + 10), 'Pine', vary(r, F), .8, along=1); m.box((-13, a - 11, c - 5), (12, b + 11, c - .4), 'Pine', vary(r, F), 1, along=1)
        for p in (a, b): m.box((-13.5, p - 1.4, c - 1), (0, p + 1.4, d + 1), 'Pine', F, .3, along=2)
        m.box((-13.5, a, d - 1.6), (0, b, d + 1), 'Pine', F, .3, along=1)
    # door: lining and lintel. The two boards at its sides are models of their own (Ranger_Tally, Ranger_TallyOld)
    for y in (-45, 45): m.box((-13.6, y - 1.6, 0), (.4, y + 1.6, 205), 'Pine', (.36, .30, .24), .4, along=2)
    m.box((-13.6, -45, 203.4), (.4, 45, 206), 'Pine', (.36, .30, .24), .4, along=1); m.box((-1, -65, 203.6), (5.4, 65, 219), 'Pine', (.37, .31, .25), 1.1, along=1); m.box((-15, -45, -4), (3, 45, 1.3), 'Pine', (.36, .32, .28), .8, along=1)
    shade(m, n0, lambda x, y, z: (.62 + .38 * min(1, max(0, z) / 40)))
    # where the mortar has fallen out somebody has pushed in a rag, a sock and a bread bag: pressed deep between the logs with a stick, one corner left hanging
    for x, y, z, l, c, ax, at, drop in ((0, -98, 150, 26, (.20, .26, .33), 'x', .80, 7.4), (0, 86, 100, 20, (.42, .36, .26), 'x', .24, 6.2), (250, -W, 137.5, 30, (.36, .10, .09), 'y', .30, 7.8)):
        q = random.Random(z); ph = [q.uniform(0, 6.3) for _ in range(6)]; P_ = lambda d, t, zz: (d, y - l / 2 + t, zz) if ax == 'x' else (x - l / 2 + t, y + d, zz)
        def wad(u, v): e = min(1, 5.5 * u + .10 * math.sin(9 * v + ph[0]), 5.5 * (1 - u) + .10 * math.sin(8 * v + ph[1])); e = max(0, e) ** .7; k = 2 * v - 1; return P_(-7.2 + e * (2.5 * (1 - .55 * k * k) + .55 * math.sin(.42 * l * u + 1.3 * k + ph[2]) + .28 * math.sin(.95 * l * u - 1.7 * k + ph[3])), l * u + .5 * math.sin(5 * k + ph[4]), z + k * (.5 + 2.3 * e) + .35 * math.sin(.5 * l * u + ph[5]))
        n0 = len(m.bm.faces); m.sheet(wad, 54, 10, 'Wool', c, size=(l, 7))
        skin_ = lambda h: -13.2 + math.sqrt(max(0, 13.5 ** 2 - (12.5 - h) ** 2)) + .45          # the round of the log under it
        def corner(u, v): h = 1.6 + (drop - 1.6) * v; w = 4.4 * (1 - .82 * v) + .4; return P_((-5.4 + (skin_(h) + 5.4) * min(1, 3.4 * v)) + .35 * math.sin(9 * u + 4 * v + ph[1]) * (1 - .4 * v) + .3, l * at + (2 * u - 1) * w + 1.3 * v * v + .3 * math.sin(7 * v + ph[2]), z - h + .5 * math.sin(3 * u + ph[3]) * v)
        m.sheet(corner, 14, 12, 'Wool', c, size=(9, 8)); m.tube([corner(0, i / 10) for i in range(11)] + [corner(i / 4, 1) for i in range(1, 5)] + [corner(1, 1 - i / 10) for i in range(1, 11)], .16, 'Wool', tuple(1.2 * k for k in c), seg=5)
    return m
def floor():
    """Wide boards. Once they were painted grey; where people walk the paint has gone."""
    m = Model('Ranger_Floor'); r = random.Random(12); m.box((-14, -W - 14, -9), (L + 14, W + 14, -5), 'Plain', DARK, 0); y = -W - 9
    way = lambda x, y: min(abs(y + 10) + max(0, x - 330) * .5, math.hypot((x - 400) * .8, y - 150), math.hypot((x - 400) * .7, y + 195), math.hypot((x - 500) * .8, y + 10), math.hypot((x - 330) * .7, y - 45) + 20)
    def wear(x, y, z): t = math.exp(-(way(x, y) / 74) ** 2); e = min(1, max(0, min(x + 14, L - x, y + W, W - y)) / 55); n = .5 + .5 * math.sin(x * .031 + 2 * math.sin(y * .05)) * math.sin(y * .043 + x * .008); t = min(1, max(0, 1.35 * t + .5 * n - .35)); k = (.50 + .50 * e) * (1 - .3 * near(x, y, 0, SX - 90, SY, 0, 60)); return tuple(k * ((.225, .255, .262)[i] * (1 - t) + (.44, .345, .255)[i] * t) for i in range(3))
    while y < W + 8:
        w = min(W + 9 - y, r.uniform(17, 23)); w = W + 9 - y if W + 9 - y - w < 9 else w; cu = [-9, r.uniform(150, 480), L + 9]
        for a, b in zip(cu, cu[1:]):
            n0 = len(m.bm.faces); t = r.uniform(.86, 1.12); g = r.uniform(.2, .7); dz = r.uniform(-.4, 0); plank(m, a + .15, b - .15, y + g / 2, y + w - g / 2, lambda x, q: dz, (t, t, t)); shade(m, n0, wear)
            for e in (a + 4, b - 4): [m.tube([(e, q, dz - .1), (e, q, dz + .14)], .42, 'Steel', (.17, .14, .12), seg=5) for q in (y + 4, y + w - 4)]
        y += w
    return m
def hatch():
    """The lid of the root cellar, 72 x 66. Zero is the middle of its hinged side, it reaches to -x."""
    m = Model('Ranger_Hatch'); r = random.Random(3); [m.box((-66, -36 + 18 * i + .2, 0), (0, -18 + 18 * i - .2, 1.9), 'Pine', vary(r, (.34, .29, .235)), .45, along=0) for i in range(4)]
    for x in (-54, -12): m.box((x - 4, -34, 1.8), (x + 4, 34, 3.2), 'Pine', vary(r, (.36, .30, .24)), .4, along=1)
    for y in (-24, 24): m.box((-22, y - 1.6, 3.1), (1, y + 1.6, 3.6), 'Plain', IRON, .15); m.tube([(1.4, y - 5, 2), (1.4, y + 5, 2)], .9, 'Plain', IRON, seg=7); m.box((2, y - 4, -.2), (9, y + 4, .5), 'Plain', IRON, .1)
    m.tube([(-54 + 4.6 * math.cos(t), 4.6 * math.sin(t), 3.8 + .3 * math.cos(t)) for t in np.linspace(0, 6.2832, 19)[:-1]], .55, 'Plain', IRON, seg=6, closed=True); m.tube([(-58.6, -1.6, 3), (-58.9, 0, 4.5), (-58.6, 1.6, 3)], .5, 'Plain', IRON, seg=5); return m
def windows():
    m, g, f, sn = Model('Ranger_Windows'), Model('Ranger_Glass'), Model('Ranger_Frost'), Model('Ranger_SillSnow'); T = (.30, .285, .235)
    for k, (a, b, c, d) in enumerate(WINS):
        x = -9; a, b, c, d = a + 1.4, b - 1.4, c, d - 1.4; ym, zm = (a + b) / 2, (c + d) / 2
        for p, q, e, h in ((a, a + 4.6, c, d), (b - 4.6, b, c, d), (a, b, c, c + 6), (a, b, d - 4.6, d)): m.box((x - 1.8, p, e), (x + 1.8, q, h), 'Pine', T, .5, along=1 if q - p > 20 else 2)
        m.box((x - 1.2, ym - 1.3, c + 5), (x + 1.2, ym + 1.3, d - 4), 'Pine', T, .35, along=2); m.box((x - 1.25, a + 4, zm - 1.3), (x + 1.25, b - 4, zm + 1.3), 'Pine', T, .35, along=1); g.box((x - .2, a + 4, c + 5), (x + .2, b - 4, d - 4), 'Glass', bevel=0)
        for p, q in ((a + 4.6, ym - 1.3), (ym + 1.3, b - 4.6)):
            for e, h in ((c + 6, zm - 1.3), (zm + 1.3, d - 4.6)): f.card([(x + .5, q, e), (x + .5, p, e), (x + .5, p, h), (x + .5, q, h)], 'Frost')
        sn.sheet(lambda u, v: (-12 - 12 * v, a - 2 + (b - a + 4) * u, c - 1 + (13 + 7 * math.sin(3 * u + k * 2) + 1.5 * math.sin(11 * u)) * (1 - .55 * v) * min(1, 7 * u, 7 * (1 - u)) ** .5), 26, 4, 'Snow', size=(110, 14))

def carve(m, C):
    """Takes the shapes of model C out of m (one shape at a time may cross another): real notches, with the colour of C inside them."""
    def ob(q, n): bmesh.ops.recalc_face_normals(q.bm, faces=q.bm.faces[:]); me = bpy.data.meshes.new(n); q.bm.to_mesh(me); [me.materials.append(None) for _ in range(max(1, len(q.mats)))]; o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); return o
    a, b = ob(m, 'a'), ob(C, 'b'); q = a.modifiers.new('c', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.object = b; q.solver = 'EXACT'; q.use_self = True; bpy.context.view_layer.update()
    e = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.bm.free(); m.bm = bmesh.new(); m.bm.from_mesh(e); m.uv = m.bm.loops.layers.uv['UVMap']; m.col = m.bm.loops.layers.float_color['Tint']; [bpy.data.objects.remove(o) for o in (a, b)]
def stroke(C, x, p, q, w, deep, tint):
    """A cut with a knife from p to q (y, z) in the face at x: two slopes that meet in a line, wide where the blade went in, thin where it came out."""
    p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); n = np.array((-d[1], d[0])); at = lambda t, o, h: (x + h, *(p + (q - p) * t + n * o)); up = .5
    O = [at(-.02, 0, up)] + [at(t, w * k, up) for t, k in ((.10, .52), (.45, .62), (.85, .36))] + [at(1.04, 0, up)] + [at(t, -w * k, up) for t, k in ((.85, .36), (.45, .62), (.10, .52))]; B = [at(.10, 0, -deep), at(.45, .04 * w, -deep * 1.05), at(.86, 0, -deep * .6)]
    V = O + B; C.add(V, [[0, 1, 2, 3, 4, 5, 6, 7], [0, 8, 1], [1, 8, 9, 2], [2, 9, 10, 3], [3, 10, 4], [4, 10, 5], [5, 10, 9, 6], [6, 9, 8, 7], [7, 8, 0]], 'Pine', tint, along=2, scale=.4)
def tally():
    """The two boards beside the door. Weeks are five strokes here: four and one across."""
    FACE = 4.2; r = random.Random(29); lerp = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
    def board(name, y0, y1, T, days, z0, colour, slope, w0, pitch, tall):
        m = Model(name); m.box((-1, y0, 0), (FACE, y1, 204.4), 'Pine', T, .9, along=2); m.boxes = 0; up, across = Model('Up'), Model('Across'); mid = (y0 + y1) / 2; end = None
        for i in range(days):
            g, k = divmod(i, 5); z = z0 - pitch * g + r.uniform(-.5, .5) + slope * g * g; t = i / max(1, days - 1); c = colour(t, i); w = w0 * r.uniform(.85, 1.15); h = tall * r.uniform(.9, 1.08)
            if k < 4: y = mid + 4.7 - 2.75 * k + r.uniform(-.3, .3); stroke(up, FACE, (y + r.uniform(-.4, .4), z + h), (y + r.uniform(-.5, .5), z), w, .62 * w, c); end = (y, z)       # who reads them has +y on the left
            else: stroke(across, FACE, (mid + 6.6, z + h * .82 + r.uniform(-.5, .5)), (mid - 6.0, z + h * .16 + r.uniform(-.6, .6)), w * .95, .5 * w, c)
        carve(m, up); carve(m, across); MODELS.pop('Up'); MODELS.pop('Across')
        shade(m, 0, lambda x, y, z: (.55 + .45 * min(1, z / 40)) * (1 - .22 * math.exp(-((z - 104) / 22) ** 2))); return m
    board('Ranger_Tally', 45.4, 62, (.27, .235, .20), 23, 171, lambda t, i: lerp((.17, .15, .13), (1.75, 1.85, 1.90), max(0, (t - .2) / .8) ** 1.5), 0, 1.15, 11.4, 8.4)
    # the older one: smaller, closer, and as grey as the wood; towards the end it goes askew and shallow, and it stops
    m = board('Ranger_TallyOld', -62, -45.4, (.42, .375, .325), 37, 176, lambda t, i: tuple(.10 * k for k in (1.0, 1.0, 1.0)), -.10, .86, 8.8, 6.6); return m
def shavings():
    """Under the newest stroke: what the knife took out of it, not yet trodden on."""
    m = Model('Ranger_Shavings'); r = random.Random(6)
    for i in range(13):
        a = r.uniform(0, 6.3); R_ = r.uniform(.5, 1.0); l = r.uniform(2, 5); m.at((r.uniform(6, 22), 53 + r.gauss(0, 7), R_ + .15), (0, r.uniform(-8, 8), math.degrees(a))); n = 9; tw = r.uniform(3, 6.5)
        m.sheet(lambda u, v: ((u - .5) * l, R_ * (.7 + .3 * u) * math.cos(tw * u + (v - .5) * .5), R_ * (.7 + .3 * u) * math.sin(tw * u + (v - .5) * .5)), n, 1, 'Pine', (1.1, .86, .60)); m.sheet(lambda u, v: ((u - .5) * l, R_ * .9 * (.7 + .3 * u) * math.cos(tw * u - (v - .5) * .5), R_ * .9 * (.7 + .3 * u) * math.sin(tw * u - (v - .5) * .5)), n, 1, 'Pine', (1.0, .78, .55))
    m.at()
def blown():
    m = Model('Ranger_Blown')
    def f(u, v): y = -43 + 86 * u; g = min(1, 5 * u, 5 * (1 - u)) ** .5; s = 1 - v; return (2.4 + (9 + 5 * math.sin(5 * u + 1) + 2 * math.sin(13 * u)) * g * v, y, -1 + (4.4 + 1.6 * math.sin(4 * u + .6)) * g * s * s * (3 - 2 * s) + .7 * g * s ** .5)
    m.sheet(f, 40, 10, 'Snow', size=(86, 14))

# ---------------------------------------------------------------- stove, wood
def stove():
    """An oil drum on its side, on cast legs, with a cast door: the stove of every hunting camp. Zero is on the floor under the pipe; its door looks to -x and stands open a hand."""
    m = Model('Ranger_Stove'); P_ = 'Plain'; X0, X1, Z, R_ = -80, 13, 53, 28; RU = (.105, .072, .056); n = 34
    prof = [[R_, X0], [R_ + .5, X0 + .6], [R_ + .5, X0 + 2], [R_, X0 + 3]] + [p for c in (-49, -20) for p in ([R_, c - 2], [R_ + 1.1, c - .8], [R_ + 1.1, c + .8], [R_, c + 2])] + [[R_, X1 - 3], [R_ + .5, X1 - 2], [R_ + .5, X1 - .6], [R_, X1]]
    m.at((0, 0, Z), (0, 90, 0)); m.lathe(prof, P_, RU, seg=n, cap=False); m.lathe([[R_ - .3, X1 - 1.6], [.1, X1 - 1.6]], P_, RU, seg=n, cap=False); m.at()
    # its front: a round plate with a square hole
    A = [2 * math.pi * i / 32 + math.pi / 4 for i in range(32)]; hy, hz, oz = 13, 11.5, -2
    def sq(a): c, s = math.cos(a), math.sin(a); k = 1 / max(abs(c), abs(s)); return (hy * k * c, hz * k * s + oz)
    V = [(X0 + 1.2, (R_ - .2) * math.cos(a), Z + (R_ - .2) * math.sin(a)) for a in A] + [(X0 + 1.2, sq(a)[0], Z + sq(a)[1]) for a in A] + [(X0 + 3.4, sq(a)[0], Z + sq(a)[1]) for a in A]; m.add(V, [[i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i] for i in range(32)] + [[32 + i, 32 + (i + 1) % 32, 64 + (i + 1) % 32, 64 + i] for i in range(32)], P_, RU)
    a, b, c, d = -hy, hy, Z + oz - hz, Z + oz + hz
    for p, q in (((X0 - 1.4, a - 4, c - 4), (X0 + 1.4, a, d + 4)), ((X0 - 1.4, b, c - 4), (X0 + 1.4, b + 4, d + 4)), ((X0 - 1.4, a, d), (X0 + 1.4, b, d + 4)), ((X0 - 1.4, a, c - 4), (X0 + 1.4, b, c))): m.box(p, q, P_, IRON, .7)
    for p, q in (((-26, -19, 30), (-24, 19, 76)), ((X0 + 3, a - 5, 32), (-24, a - 3, 74)), ((X0 + 3, b + 3, 32), (-24, b + 5, 74)), ((X0 + 3, -19, d + 3), (-24, 19, d + 5)), ((X0 + 3, -17, 33), (-24, 17, 37))): m.box(p, q, P_, (.014, .010, .009), 0)
    r = random.Random(4); m.box((X0 + 4, -15, 36.6), (-26, 15, 40), 'RangerEmber', bevel=0)
    for i in range(46): m.ball((r.uniform(X0 + 5, -34), r.uniform(-13, 13), 40 + r.uniform(0, 2)), (r.uniform(1.5, 3.4), r.uniform(1.4, 3), r.uniform(1, 2.2)), 'RangerFire' if i % 3 == 0 else 'RangerEmber' if i % 3 == 1 else P_, (.03, .025, .022), seg=7, rings=5)
    for y, z, t in ((-6, 45.4, 6), (6, 45, -8), (0, 52, 3)): m.at((-52, y, z), (0, 0, t)); m.tube([(-22, 0, 0), (0, .4, .4), (22, 0, 0)], [4, 4.5, 4], P_, (.022, .018, .016), seg=8); m.at()
    for i in range(26): x, y, h = r.uniform(-60, -30), -11 + 22 * i / 25 + r.uniform(-.6, .6), r.uniform(5, 14); q = r.uniform(-3, 3); m.tube(curve([(x, y, 44), (x + q * .3, y - q * .5, 44 + h * .35), (x - q * .4, y + q * .6, 44 + h * .7), (x + q * .5, y + q, 44 + h)], 3), curve([1.3, 1.5, .7, .05], 3), 'RangerFire' if i % 3 else 'RangerEmber', seg=6)
    # the door on its hinges, a slide in it for the air
    m.at((X0 - 2, b + 3, Z + oz), (0, 0, 28)); m.box((-1.6, -30, -14.5), (.9, 0, 14.5), P_, IRON, .9); m.box((-2.5, -25, -9), (-1.5, -5, 10), P_, (.055, .051, .048), .5); m.box((-3.2, -22, -8), (-2.3, -8, -2.5), P_, IRON, .3); [m.box((-3.4, -20.6 + 4 * i, -7.2), (-3.1, -18.6 + 4 * i, -3.4), P_, DARK, 0) for i in range(3)]; [m.tube([(-.4, .6, z - 3), (-.4, .6, z + 3)], 1.3, P_, IRON, seg=8) for z in (-9, 9)]
    m.tube([(-1.5, -27, 2), (-7, -27, 2)], .6, P_, IRON, seg=6); m.tube([(-7.6 + .5 * math.sin(6 * t), -27 + .1 * t, 2 - 9 * t + 4) for t in np.linspace(0, 1, 12)], .9, 'Steel', (.62, .60, .56), seg=7); m.at()
    # cradles and legs
    for x in (-64, -6):
        m.tube([(x, (R_ + 1) * math.sin(t), Z - (R_ + 1) * math.cos(t)) for t in np.linspace(-1.15, 1.15, 15)], 1.7, P_, IRON, seg=7)
        for s in (-1, 1): m.tube(curve([(x, s * 17, 32), (x + 1, s * 23, 22), (x, s * 21, 10), (x, s * 26, 1.6)], 4), curve([2.8, 2.6, 1.9, 3.0], 4), P_, IRON, seg=8)
    # a plate to cook on
    m.box((-70, -21, 81.6), (-18, 21, 83), P_, (.060, .054, .050), .5); [m.box((x - 1, -20, 76), (x + 1, 20, 81.8), P_, IRON, .3) for x in (-66, -22)]
    # the pipe: lengths of stove pipe, a damper, a ring where it goes through the roof
    top_ = top(SY); m.tube([(0, 0, Z + R_ - 2), (0, 0, top_ + 24)], 7.4, P_, (.070, .066, .064), seg=22); m.lathe([[11, Z + R_ - 1.4], [10.4, Z + R_ + 1], [8.2, Z + R_ + 2], [8, Z + R_ + 5]], P_, IRON, seg=22, cap=False)
    for z in (134, 194, 254, 306): m.tube([(0, 0, z), (0, 0, z + 2.4)], 7.9, P_, (.12, .085, .062), seg=22)
    [m.tube([(7.0, .4 * math.sin(z), z), (7.6, 0, z + 60)], .28, P_, (.12, .10, .09), seg=5) for z in (76, 136, 196, 256)]; m.tube([(0, -11, 116), (0, 10, 116)], .5, 'Steel', (.4, .38, .35), seg=6); m.tube([(0, -10.6 - 1.7 * math.sin(t), 113.6 + 2.4 * math.cos(t)) for t in np.linspace(0, 6.28, 15)], .5, 'Steel', (.55, .52, .48), seg=6)
    sl = math.degrees(math.atan2(RIDGE - H, W)); m.at((0, 0, top_ - .5), (-sl, 0, 0)); m.box((-24, -27, -.5), (24, 27, .4), 'Steel', (.44, .40, .36), .1); [m.ball((x, y, -.6), .7, 'Steel', (.3, .27, .25), seg=6, rings=4) for x in (-22, 0, 22) for y in (-25, 25)]; m.at((0, 0, top_ - 8)); m.lathe([[8.2, -2], [15, 1], [15.4, 2], [8, 9]], 'Steel', (.40, .35, .31), seg=22, cap=False); m.at()
    m.at((-32, -4, 83), (0, 0, 216)); kettle(m, (.10, .16, .24), 'Enamel'); m.at()
    # a pan with snow in it, half gone
    m.at((-57, 5, 83)); m.lathe([[11, 0], [12, .6], [12.4, 12], [12.9, 12.4], [12.0, 12.2], [11.6, 1], [.1, 1]], 'Steel', (.50, .49, .47), seg=26, cap=False); m.lathe([[11.7, 6.4], [.1, 6.5]], 'Plain', (.05, .06, .07), seg=20, cap=False); m.sheet(lambda u, v: (8.6 * v * math.cos(6.2832 * u) * (1 + .12 * math.sin(3 * u * 6.2832)), 8.2 * v * math.sin(6.2832 * u), 6 + 7.5 * (1 - v ** 2.2) + .5 * math.sin(11 * u + 5 * v)), 20, 6, 'Snow', size=(50, 10)); [m.tube(curve([(s * 12.2, -3, 10), (s * 15.6, -2.4, 10.4), (s * 15.6, 2.4, 10.4), (s * 12.2, 3, 10)], 3), .45, 'Steel', (.5, .48, .45), seg=6) for s in (-1, 1)]; m.at()
    def heat(x, y, z): k = 1 + .9 * max(0, 1 - abs(x + 50) / 34) * max(0, 1 - abs(z - 58) / 26) * (abs(y) > 20); return (k * 1.05, k * .95, k * .92)
    shade(m, 0, heat); s = Model('Ranger_Hearth'); q = random.Random(3); s.box((-116, -58, -1), (34, 54, 1.2), 'Concrete', (.20, .19, .18), .4)
    for i in range(6):
        for j in range(4): a, b = q.uniform(10.6, 12), q.uniform(12, 13.6); s.at((-104 + 25 * i + q.uniform(-1, 1), -44 + 28 * j + q.uniform(-1, 1), 0), (q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-8, 8))); s.box((-a, -b, -3), (a, b, 3 + q.uniform(-.6, .8)), 'Concrete', (lambda g: (g, .97 * g, .91 * g))(q.uniform(.42, .82)), 2.4, seg=2)
    s.at()
    for i in range(20): a, d = q.uniform(-1.2, 1.2), abs(q.gauss(0, 14)); s.ball((-88 - d * math.cos(a), q.uniform(-16, 16), 3.6), (q.uniform(.6, 2.6), q.uniform(.6, 2.2), .5), 'Plain', (.22, .21, .20) if i % 3 else (.03, .03, .03), seg=6, rings=4)
    return m
def woodpile():
    """Against the wall, between two stakes, its cut ends to the room. It was as high as the stakes. Zero: middle of its foot, the wall at y 0."""
    m = Model('Ranger_Wood'); r = random.Random(8); n = 0; [m.box((-50, y - 3, 0), (50, y + 3, 5), 'Pine', (.34, .29, .24), .8, along=0) for y in (-28, -8)]
    for s in (-1, 1): m.tube([(s * 51, -20, 0), (s * 52, -18, 55), (s * 52.6, -16, 101)], [3.4, 3.1, 2.7], 'Pine', (.36, .30, .25), seg=9)
    for j in range(7):
        for i in range(8 - (j % 2)):
            x = -42 + 12 * i + 6 * (j % 2)
            if j > 3 and x > 34 - 17 * (j - 3): continue        # taken from this side
            n += 1; split(m, (x + r.uniform(-.8, .8), -19 + r.uniform(-2.4, 2.4), 10.4 + 10.3 * j + r.uniform(-.6, .6)), (90 + 90 * r.randrange(4) + r.uniform(-16, 16), r.uniform(-1, 1), 90 + r.uniform(-4, 4)), r.uniform(33, 38), r.uniform(7.4, 9.0), i + 9 * j)
    for i in range(26): m.at((r.uniform(-52, 60), r.uniform(-62, -34), .3), (0, 0, r.uniform(0, 180))); m.box((-r.uniform(1, 3.4), -.5, 0), (r.uniform(1, 3.4), .5, .5), 'Pine', (.62, .47, .33), 0)
    m.at()

# ---------------------------------------------------------------- bunks
LOW, HIGH, HALF = 40, 126, 99      # what the mattresses lie on; half the length
def bunk():
    """Two beds of peeled poles. Zero is its middle on the floor, the room at +y, the wall 44 behind."""
    m = Model('Ranger_Bunk'); T = (.46, .38, .29); r = random.Random(2); q = 0
    for x in (-HALF, HALF):
        for y in (-39, 40): beam(m, (x, y, 0), (x + r.uniform(-1, 1), y, 176 if y > 0 else 170), 4.6, vary(r, T, .9, 1.1), q, seg=10); q += 1
        for z in (LOW - 4, HIGH - 4, 158): beam(m, (x, -41, z), (x, 42, z), 3.4, vary(r, T, .85, 1.1), q, seg=8, knots=False); q += 1
    for z in (LOW - 3, HIGH - 3):
        for y in (-39, 40): beam(m, (-HALF - 5, y, z), (HALF + 5, y, z), 3.9, vary(r, T, .85, 1.1), q, seg=9); q += 1
        for i in range(11): m.box((-HALF + 8 + 18.4 * i, -40, z + 1.4), (-HALF + 20 + 18.4 * i, 40, z + 3.6), 'Pine', vary(r, (.40, .33, .26)), .4, along=1)
    beam(m, (-HALF, 41, 151), (34, 41, 151), 3.0, vary(r, T), q, seg=8); [beam(m, (34, 41, a), (34, 41, b), 3.2, T, 5, seg=8, knots=False) for a, b in ((HIGH - 3, 154),)]
    # the ladder is part of it: a pole and four rungs
    beam(m, (56, 46, 0), (56, 43, 160), 3.6, T, 9, seg=9); [beam(m, (51, 45.6 - .015 * z, z), (103, 43 - .015 * z, z), 2.5, tuple(1.12 * c for c in T), 11, seg=8, knots=False) for z in (30, 62, 94)]
    shade(m, 0, lambda x, y, z: (.66 + .34 * min(1, z / 36)) * (1 + .22 * math.exp(-((x - 80) / 22) ** 2) * (y > 38 and 20 < z < 100)))
def mattress(name, l=95, w=37, tick=False, tint=(.30, .32, .30)):
    m = Model(name); a, b = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(-1, 1, 19)); e = np.minimum(1, 6 * np.minimum((1 - abs(a)) * 2.5, 1 - abs(b))) ** .5; z = .4 + e * (9.6 + .5 * np.sin(a * 17) * np.sin(b * 6) - 1.8 * np.exp(-((a - .1) / .5) ** 2 - (b / .6) ** 2)); G_ = np.dstack([a * l * (1 - .008 * np.sin(b * 7)), b * w * (1 + .012 * np.sin(a * 13)), z])
    grid(m, G_, 'Ranger' if tick else 'Canvas', (1, 1, 1) if tick else tint, (2 * l, 2 * w), SPOT['tick'] if tick else None); shade(m, 0, lambda x, y, q: .5 + .5 * min(1, q / 8)) if not tick else None
def bag():
    """A mummy bag for the deep cold: down in tubes across it, the hood empty, the zip open to the hip and the corner thrown back. Its head is at -x."""
    m = Model('Ranger_Bag'); C, IN = (.46, .115, .030), (.095, .11, .125); hw = lambda x: 18 + 15.5 * min(1, max(0, (88 - x) / 96)) ** .8 * (1 - .32 * max(0, (-60 - x) / 32) ** 2) - 6 * max(0, (x - 78) / 12) ** 2; sway = lambda x: 5 * math.sin((x + 90) * .017) - 2
    tubes = lambda x, y: 1.9 * abs(math.sin(math.pi * (x + 1.6 * math.sin(y * .09 + 1)) / 12.4)) ** .5 + .9 * math.sin(x * .07 + 1.1) * math.cos(y * .09) + .5 * math.sin(y * .34 + .9 * math.sin(x * .11)) + .35 * math.sin(x * .41 + y * .3)
    low = lambda u, v: (lambda x, y: (x, sway(x) + y * hw(x), 1.0 + 3.2 * abs(y) ** 3 + 1.2 * math.sin(6 * y + x * .1) ** 2 + 5.5 * max(0, (-66 - x) / 26) ** 2))(-92 + 100 * u, 2 * v - 1); m.sheet(low, 30, 14, 'Canvas', IN, size=(100, 66))       # its bottom, one sees the lining
    cut = lambda v: -44 + 46 * v ** 1.5
    def up(u, v): y = 2 * v - 1; x = cut(v) + (90 - cut(v)) * u; e = max(0, 1 - abs(y) ** 3.4) ** .5 * max(0, 1 - max(0, (x - 74) / 16) ** 2.4) ** .5; return (x, sway(x) + y * hw(x) * 1.03, .6 + e * (9.4 + tubes(x, y * 30) - 3 * math.exp(-((x - 10) / 34) ** 2 - (y / .5) ** 2)))
    n0 = len(m.bm.faces); m.sheet(up, 76, 24, 'Canvas', C, size=(130, 66)); shade(m, n0, lambda x, y, z: .60 + .042 * z)
    def flap(u, v): p = up(0, v); s = u * (8 + 26 * v); return (p[0] + s, p[1] - 1.5 * u * v, up(min(.6, s / 100), v)[2] + .9 + 3.4 * math.sin(math.pi * min(1, u * 1.1)) ** .7 + .7 * math.sin(10 * v + 4 * u))
    m.sheet(flap, 10, 24, 'Canvas', IN, size=(30, 66)); m.tube([flap(1, i / 24) for i in range(25)], .7, 'Canvas', C, seg=6); m.tube([flap(0, i / 24) for i in range(25)], 1.3, 'Canvas', C, seg=7)
    # the hood lies open and flat: only its hem, in the colour of the outside
    m.tube([low(.48 - .48 * i / 12, 0) for i in range(12)] + [low(0, i / 14) for i in range(15)] + [low(.94 * i / 22, 1) for i in range(1, 23)], .9, 'Canvas', C, seg=7)
    m.tube([(x, sway(x) + hw(x) * 1.04, 3.6) for x in range(2, 78, 8)], .45, 'Plain', DARK, seg=5)
def rolled(name, tint, l=44, r_=13):
    """A bag in its sack, straps round it."""
    m = Model(name); m.at((0, 0, r_ - .6), (0, 90, 0)); prof = [[2, -l / 2 - 1.4], [6, -l / 2 - .6], [r_ * .82, -l / 2 + .4], [r_, -l / 2 + 4], [r_ * 1.02, 0], [r_ * .98, l / 2 - 5], [r_ * .72, l / 2 - 1], [3.4, l / 2 + 1], [3.0, l / 2 + 4], [.2, l / 2 + 3]]; m.lathe([[p[0], p[1]] for p in curve(prof, 2)], 'Canvas', tint, seg=26, cap=False); m.at()
    n0 = len(m.bm.verts); m.bm.verts.ensure_lookup_table()
    for v in m.bm.verts: a = math.atan2(v.co.z - r_, v.co.y); k = 1 + .035 * math.sin(5 * a + v.co.x * .2) + .03 * math.sin(9 * a - v.co.x * .35); v.co.y *= k; v.co.z = max(.1, r_ - .6 + (v.co.z - r_ + .6) * k)
    for x in (-l * .24, l * .22): m.tube([(x, 1.07 * r_ * math.cos(t), max(.5, r_ - .6 + 1.07 * r_ * math.sin(t))) for t in np.linspace(0, 6.2832, 25)[:-1]], .6, 'Plain', DARK, seg=5, closed=True); m.box((x - 1.6, r_ * .74, r_ * 1.66), (x + 1.6, r_ * .92, r_ * 1.84), 'Plain', (.05, .05, .05), .2)

# ---------------------------------------------------------------- bench, table, seats
def bench():
    """180 x 65, its top at 88. Zero is its middle on the floor, the wall 33 behind (+y is the room). Nothing on it but what is screwed down."""
    m = Model('Ranger_Bench'); r = random.Random(5); T = (.42, .345, .265)
    for i, (a, b) in enumerate(((-32.5, -11.2), (-11, 10.4), (10.6, 32.5))): n0 = len(m.bm.faces); m.box((-90 + r.uniform(0, 1), a, 82), (90 - r.uniform(0, 1), b, 88), 'Pine', vary(r, T, .86, 1.12), .9, along=0)
    for x in (-78, 78):
        for y in (-25, 25): beam(m, (x, y, 0), (x, y, 82), 5.4, (.36, .30, .245), int(x + y) % 7, seg=11)
        beam(m, (x, -30, 76), (x, 30, 76), 4.4, (.36, .30, .245), 3, seg=9, knots=False); beam(m, (x, -30, 20), (x, 30, 20), 3.8, (.36, .30, .245), 4, seg=9, knots=False)
    [m.box((-88, a, 23.4), (88, b, 26), 'Pine', vary(r, (.34, .285, .23)), .5, along=0) for a, b in ((-28, -10), (-9.6, 8.4), (8.8, 27))]; m.box((-84, 27, 71), (84, 30.4, 82.4), 'Pine', T, .6, along=0)
    # its wooden vice at the left end, black with hands
    m.box((-74, 33, 62), (-50, 38.6, 87.6), 'Pine', (.30, .235, .175), 1.1, along=2); m.at((-62, 38, 74), (-90, 0, 0)); m.lathe([[2.6, 0], [2.6, 5], [2.0, 6]], 'Steel', (.42, .39, .36), seg=12); m.at(); m.tube([(-74, 42, 69), (-50, 42, 79)], .9, 'Pine', (.36, .28, .2), seg=7)
    # dents, a burn, the ring of a can; saw cuts at the edge
    for i in range(5): x = 34 + 6.2 * i + r.uniform(-1, 1); m.box((x, 24, 88.04), (x + .45, 32.6, 88.10), 'Pine', (.10, .08, .065), 0)
    shade(m, 0, lambda x, y, z: (1 if z < 87 else 1.10 - .30 * math.exp(-(((x - 46) / 17) ** 2 + ((y + 4) / 12) ** 2)) - .2 * math.exp(-((y + 30) / 7) ** 2)) * (.7 + .3 * min(1, z / 30)))
    # under it: the battery the panel feeds, a wooden crate, a coil of rope
    m.at((-26, -4, 26)); m.box((-15, -8.6, 0), (15, 8.6, 19), 'Plain', (.045, .045, .048), .7); m.box((-15.3, -8.9, 15.6), (15.3, 8.9, 21), 'Plain', (.055, .055, .058), .8); [m.tube([(s * 10.6, 4, 21), (s * 10.6, 4, 23)], 1.1, 'Steel', (.55, .54, .5), seg=8) for s in (-1, 1)]; m.box((-13, 4.9, 20.8), (-8, 8, 22), 'Plain', (.35, .03, .02), .3); m.tube(curve([(-9, 9.2, 13), (-9, 11, 17), (9, 11, 17), (9, 9.2, 13)], 3), .5, 'Plain', (.03, .03, .03), seg=6); m.at()
    m.at((38, 2, 26), (0, 0, 7)); [m.box((-24, s * 16 - 1, 1 + 9.4 * k), (24, s * 16 + 1, 9.4 + 9.4 * k), 'Pine', vary(r, (.50, .40, .29)), .35, along=0) for s in (-1, 1) for k in range(3)]; [m.box((s * 24 - 1, -16, 1 + 9.4 * k), (s * 24 + 1, 16, 9.4 + 9.4 * k), 'Pine', vary(r, (.50, .40, .29)), .35, along=1) for s in (-1, 1) for k in range(3)]; m.box((-23, -15, 0), (23, 15, 1.4), 'Pine', (.4, .32, .24), 0)
    for i in range(7): a = r.uniform(0, 180); m.at((38 + r.uniform(-13, 13), 2 + r.uniform(-7, 7), 40 + 2.6 * i), (r.uniform(-20, 20), r.uniform(-14, 14), a)); m.tube([(-15, 0, 0), (0, .8, .4), (15, 0, 0)], [1.9, 2.3, 1.7], 'Pine', vary(r, (.40, .32, .25)), seg=7)      # kindling
    m.at()
    for i in range(9): R_ = 11.6 + .5 * math.sin(i * 2.2); m.tube([(-64 + R_ * math.cos(t) + .8 * math.sin(i), 4 + .82 * R_ * math.sin(t), 27.6 + 1.5 * i * .8 + .5 * math.sin(2 * t + i)) for t in np.linspace(0, 6.2832, 21)[:-1]], .95, 'Wool', (.40, .31, .19), seg=6, closed=True)
def solar():
    """The lead of a panel on the roof: in through a hole in the mortar, along the logs, into a grey box, and down to the battery."""
    m = Model('Ranger_Solar'); y0 = -W + .6; K = (.028, .028, .030); P_ = 'Plain'
    m.at((282, y0, 142)); m.box((-9, 0, -9), (9, 4.6, 9), P_, (.16, .21, .22), .7); m.card([(-8.2, 4.75, -8.2), (8.2, 4.75, -8.2), (8.2, 4.75, 8.2), (-8.2, 4.75, 8.2)], 'Ranger', SPOT['solar']); m.box((5.0, 4.6, .4), (6.2, 5.3, 1.6), 'RangerLed', bevel=0); [m.box((-7.4 + 3 * i, 1, -10.4), (-5.6 + 3 * i, 3.6, -8.8), P_, (.04, .10, .06), .2) for i in range(6)]; m.at()
    a = [(-9, -262, 226), (1.4, -262, 226), (2, -263, 214), (1.6, -264, 206), (1.6, -290, 203), (6, y0 + 2, 202), (60, y0 + 1.4, 200.6), (130, y0 + 1.5, 199), (200, y0 + 1.2, 200.4), (262, y0 + 1.6, 199), (274, y0 + 2, 186), (272, y0 + 2.2, 150), (274, y0 + 2.4, 128), (276, y0 + 2.6, 132)]
    m.tube(curve(a, 5), .42, P_, K, seg=6); m.tube([(x, y, z - .9) for x, y, z in curve(a, 5)], .42, P_, (.22, .022, .018), seg=6)
    for x in (30, 95, 165, 232): m.tube([(x, y0 - .6, 202.4), (x, y0 + 2.6, 201.6), (x, y0 + 2.6, 198), (x, y0 - .6, 197.4)], .2, 'Steel', (.5, .48, .44), seg=5)
    for k, c in ((0, K), (1, (.22, .022, .018))): m.tube(curve([(279.6 + 3 * k, y0 + 2.4, 132), (281 + 3 * k, y0 + 3.4, 120), (290 + 2 * k, y0 + 3, 96), (298 + 2 * k, y0 + 2, 74), (330, y0 + 9 + k, 50), (352 + k, -272, 47.4), (353.4 + 21.2 * k, -266, 48.4)], 5), .42, P_, c, seg=6)
    m.tube(curve([(288.4, y0 + 2.4, 132), (289, y0 + 4, 124), (296, y0 + 5, 117), (304, y0 + 8, 100), (306, y0 + 12, 89), (316, y0 + 18, 88.4), (331, y0 + 15, 88.4), (338, y0 + 19, 88.4)], 5), .22, P_, (.62, .62, .60), seg=5); m.box((337.6, y0 + 18, 88.05), (340.6, y0 + 20, 88.9), P_, (.62, .62, .60), .2)      # a charger lead with nothing on its end
def table():
    m = Model('Ranger_Table'); r = random.Random(6); T = (.45, .37, .285)
    for i in range(4): m.box((-56 + r.uniform(0, 1.2), -36 + 18 * i + .15, 71), (56 - r.uniform(0, 1.2), -18 + 18 * i - .15, 75), 'Pine', vary(r, T), .8, along=0)
    for x in (-40, 40):
        for s in (-1, 1): m.extrude([(s * 30 - 3.4, 0), (s * 30 + 3.4, 0), (-s * 24 + 3.4, 69), (-s * 24 - 3.4, 69)], 0, x - (3.2 if s < 0 else 0), x + (0 if s < 0 else 3.2), 'Pine', vary(r, (.36, .295, .235)), along=2)
        m.box((x - 3.4, -33, 68), (x + 3.4, 33, 71.4), 'Pine', (.36, .295, .235), .6, along=1)
    beam(m, (-46, 0, 33), (46, 0, 33), 3, T, 2, seg=9, knots=False); shade(m, 0, lambda x, y, z: (1 - .30 * near(x, y, 75, 18, 10, 75, 17) if z > 72 else .66 + .34 * min(1, z / 40)))
def seats():
    m = Model('Ranger_Stump'); r = random.Random(2); n = 26; R_ = [19 + 1.6 * math.sin(3 * a + 1) + .9 * math.sin(5 * a) for a in np.linspace(0, 6.2832, n + 1)[:-1]]; f = lambda u, v: (lambda i, k: (R_[i] * k * math.cos(6.2832 * u), R_[i] * k * math.sin(6.2832 * u), 43 * v))(int(round(u * n)) % n, 1 + .14 * (1 - v) ** 3 + .02 * math.sin(40 * u + 5 * v)); m.sheet(f, n, 6, 'Shingle', (.50, .42, .36), size=(43, 120)); m.add([f(i / n, 1) for i in range(n)], [list(range(n))], 'Pine', (.62, .48, .34))
    for k in (.3, .52, .74, .9): m.tube([(R_[i] * k * math.cos(6.2832 * i / n), R_[i] * k * math.sin(6.2832 * i / n), 42.98) for i in range(n)], .16, 'Pine', (.34, .25, .17), seg=4, closed=True)
    m.add([(0, -.4, 43.06), (17, -.1, 43.06), (17, .3, 43.06), (0, .3, 43.06)], [[0, 1, 2, 3]], 'Pine', DARK)
    # a folded blanket on it
    for k in range(3): m.at((0, 1, 43.2 + 1.6 * k), (0, 0, 14 + 3 * k)); m.box((-15 + .6 * k, -13, 0), (15 - .4 * k, 13 - .6 * k, 1.9), 'Wool', (.27, .055, .05), .85, seg=3)
    m.at()
    # a bucket that joint compound came in, with its lid on
    m = Model('Ranger_Bucket'); W_ = (.66, .65, .60); m.lathe([[13.4, 0], [13.8, .5], [14.6, 30], [15.4, 30.4], [15.4, 32], [14.8, 32.4], [15, 35.4]], 'Plain', W_, seg=30); m.lathe([[15.6, 34.6], [16, 35], [16, 37.4], [15.2, 38], [14, 37.4], [.1, 37.2]], 'Plain', (.62, .61, .56), seg=30, cap=False); u0, v0, u1, v1 = SPOT['bucket']; A = [math.pi / 2 - 1.05 + 2.1 * i / 12 for i in range(13)]; rr = lambda z: 13.95 + .8 * z / 30
    m.add([(rr(z) * math.cos(a), rr(z) * math.sin(a), z) for a in A for z in (5, 26)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(12)], 'Ranger', uv=[[(u1 + (u0 - u1) * i / 12, v0), (u1 + (u0 - u1) * (i + 1) / 12, v0), (u1 + (u0 - u1) * (i + 1) / 12, v1), (u1 + (u0 - u1) * i / 12, v1)] for i in range(12)], smooth=True); m.tube(curve([(-15, 0, 31), (-15.6, 6, 22), (-9, 13.6, 14), (0, 15.6, 12), (9, 13.6, 14), (15.6, 6, 22), (15, 0, 31)], 4), .28, 'Steel', (.55, .54, .52), seg=5)
    # a camp chair of steel pipe and nylon, a drink holder in one arm
    m = Model('Ranger_CampChair'); K, C = (.075, .078, .080), (.055, .115, .085); [m.tube(p, 1.0, 'Plain', K, seg=8) for s in (-1, 1) for p in ([(24, s * 27, 1), (-20, s * 25, 40)], [(-24, s * 27, 1), (22, s * 25, 40)], [(22, s * 25, 38), (22, s * 27, 62)], [(-20, s * 25, 38), (-32, s * 25, 88)])]; [m.tube([(x, -27, 1.4), (x * .92, 25, 40)], 1.0, 'Plain', K, seg=8) for x in (24, -24)]; [m.tube([(x + 1.6, 27, 1.4), (x * .92 + 1.6, -25, 40)], 1.0, 'Plain', K, seg=8) for x in (24, -24)]; [m.ball((x, s * 27, 1.4), (2.2, 2.2, 1.6), 'Plain', DARK, seg=8, rings=5) for x in (-24, 24) for s in (-1, 1)]
    def seat(u, v): y = 2 * v - 1; t = u; x = 23 - 43 * min(1, t / .5) if t < .5 else -20 - 12 * (t - .5) / .5; z = 40 - 7.5 * math.sin(math.pi * min(1, t / .5)) if t < .5 else 40 + 48 * (t - .5) / .5; sag = (1 - y * y); return (x - 5 * sag * max(0, t - .5) * 2, 25 * y, z - 5.5 * sag * (t < .5) * math.sin(math.pi * min(1, t / .5)) ** .7 - 5 * sag * max(0, t - .5) ** 2 * 2 + .5 * math.sin(17 * y + 6 * t) * (1 - y * y))
    cloth(m, seat, 24, 18, 'Canvas', C, (100, 50), .5)
    for s in (-1, 1): cloth(m, lambda u, v, s=s: (24 - 50 * u, s * 27 + (v - .5) * 7, 62.4 - 1.6 * math.sin(math.pi * u) - (.8 * (2 * v - 1) ** 2)), 9, 4, 'Canvas', C, (50, 7), .4)
def jug():
    """The lamp: a gallon of water, a headlamp strapped round it with its light to the inside. Zero is the ring it hangs on."""
    m = Model('Ranger_Jug'); P_ = 'Plain'; g = 'RangerJug'; n = 28
    prof = [(0, -46), (.92, -46), (1, -45), (1, -31), (.98, -30), (1, -29), (.96, -25), (.62, -20.5), (.30, -18), (.26, -15.5)]
    def f(u, v): t = v * (len(prof) - 1); i = min(len(prof) - 2, int(t)); q = t - i; k = prof[i][0] + (prof[i + 1][0] - prof[i][0]) * q; z = prof[i][1] + (prof[i + 1][1] - prof[i][1]) * q; a = 6.2832 * u; c, s = math.cos(a), math.sin(a); e = 1 if k < .5 else (abs(c) ** 4 + abs(s) ** 4) ** -.25; return (7.6 * k * c * e, 7.6 * k * s * e, z)
    m.sheet(lambda u, v: f(u, .62 * v), n, 14, g); m.sheet(lambda u, v: f(u, .62 + .38 * v), n, 10, 'RangerJugDim'); m.lathe([[2.3, -16.4], [2.3, -14], [.1, -13.8]], P_, (.10, .24, .46), seg=16, cap=False); m.tube(curve([(1.6, 0, -18), (4.6, 0, -17), (7.4, 0, -21), (7.4, 0, -27)], 4), 1.1, 'RangerJugDim', seg=8)
    for z in (-41, -36.6): m.tube([(7.75 * c * e, 7.75 * s * e, z) for c, s in [(math.cos(a), math.sin(a)) for a in np.linspace(0, 6.2832, 29)[:-1]] for e in [(abs(c) ** 4 + abs(s) ** 4) ** -.25]], .22, P_, (.02, .02, .02), seg=4, closed=True)
    e = [(7.72 * c * e, 7.72 * s * e) for c, s in [(math.cos(a), math.sin(a)) for a in np.linspace(0, 6.2832, 29)] for e in [(abs(c) ** 4 + abs(s) ** 4) ** -.25]]; V = [(x, y, z) for x, y in e for z in (-41, -36.6)]; m.add(V, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(28)], 'Wool', (.055, .058, .062)); V = [(x * 1.006, y * 1.006, z) for x, y in e for z in (-39.4, -38.2)]; m.add(V, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(28)], 'Wool', (.55, .17, .02))       # the band
    m.box((-11.4, -3.4, -41.6), (-7.6, 3.4, -36), P_, (.05, .052, .055), 1.1, seg=3); m.box((-12.0, -2.2, -40.6), (-11.2, 2.2, -37), P_, (.42, .12, .02), .5); m.box((-7.9, -2.4, -40.6), (-7.62, 2.4, -37), 'RangerBeam', bevel=0); m.box((8.0, -2.8, -41.4), (10.6, 2.8, -36.2), P_, (.05, .052, .055), .9)
    # a cord over the beam and through its handle, and a steel hook
    m.tube(curve([(4.6, 0, -17.4), (3, 0, -15), (1, .4, -8), (0, 0, 0)], 4), .3, P_, (.40, .36, .10), seg=5); m.tube(curve([(4.6, 0, -17.4), (4.6, .6, -13), (1.6, -.4, -7), (0, 0, 0)], 4), .3, P_, (.40, .36, .10), seg=5); m.tube([(0, 0, 0), (0, 0, 28)], .3, P_, (.40, .36, .10), seg=5); m.tube([(11.2 * math.sin(t), 0, 39 - 11.2 * math.cos(t)) for t in np.linspace(0, 6.2832, 21)[:-1]], .32, P_, (.40, .36, .10), seg=5, closed=True)
def tablethings():
    m = Model('Ranger_Plates'); [(m.at((0 + .5 * i, .3 * i, 1.5 * i), (0, 0, 20 * i)), plate(m, 11.6, (.10, .17, .26) if i != 2 else (.58, .57, .52), (.55, .55, .52))) for i in range(4)]; m.at()
    [cup(Model('Ranger_Mug%s' % n), c, k) for n, c, k in (('A', (.10, .17, .26), True), ('B', (.60, .58, .53), False), ('C', (.34, .07, .05), True))]
    m = Model('Ranger_Pot'); m.lathe([[9.6, 0], [10.4, .6], [11, 10.6], [11.6, 11], [10.6, 10.8], [10, 1], [.1, 1]], 'Steel', (.34, .33, .32), seg=28, cap=False); m.lathe([[10.2, 4.6], [.1, 4.8]], 'Plain', (.20, .12, .055), seg=20, cap=False); m.strip([(10.6, 0, 9.4, 1.3, .3), (16, 0, 10.2, 1.1, .4), (26, 0, 11, 1.5, .5), (29, 0, 11, 1.2, .4)], 'Plain', DARK, seg=8); m.tube([(-4, 2, 4.5), (4, -9, 11.4), (8, -14.4, 14.6)], [.5, .45, .6], 'Pine', (.55, .42, .29), seg=7)
def foodshelf():
    """Two boards on the back wall, over the wood. Zero is the middle of the lower one at the wall, the room at +y. On the edges strips of tape: what there was, and what there is."""
    m = Model('Ranger_FoodShelf'); r = random.Random(9); T = (.40, .33, .26)
    for z in (0, 36): m.box((-72, .2, z - 2.8), (72, 25, z), 'Pine', vary(r, T), .6, along=0); [m.extrude([(.2, z - 2.8), (20, z - 2.8), (18, z - 5.4), (3, z - 19), (.2, z - 19)], 0, x - 1.4, x + 1.4, 'Pine', vary(r, T)) for x in (-56, 56)]
    for k, x, z, w in ((0, -44, 36, 44), (1, 8, 36, 40), (2, 51, 36, 34), (3, -50, 0, 34), (4, 36, 0, 40)): u0, v0, u1, v1 = SPOT['tape%d' % k]; s = (w / 44); q = r.uniform(-.25, .25); h = 2.5; e = u0 + (u1 - u0) * min(1, s * .98); m.card([(x - w / 2, 25.12, z - 2.7 + q), (x + w / 2, 25.12, z - 2.7 - q), (x + w / 2, 25.12, z - 2.7 - q + h), (x - w / 2, 25.12, z - 2.7 + q + h)], 'Ranger', (u0, v0, e, v1))
    def put(x, y, z, a, f): m.at((x, y, z), (0, 0, a)); f(); m.at()
    can = lambda k: lambda: tin(m, 3.8, 10.4, 'can%d' % k, SPOT, 'Ranger')
    for k, P_ in ((0, ((-62, 9), (-53, 11), (-44, 8.6), (-52.6, 11, 12.2))), (1, ((-6, 10), (3, 8), (12, 12))), (2, ((42, 9), (51, 12))),): [put(p[0], p[1], 36 + (p[2] if len(p) > 2 else 0), r.uniform(-26, 26), can(k)) for p in P_]
    put(-60, 12, 0, 8, can(3)); put(30, 12, 0, -10, lambda: (tin(m, 6.4, 23, 'oats', SPOT, 'Ranger', 1.7, 26, (.55, .52, .44)))); put(49, 11, 0, 14, lambda: tin(m, 7.6, 16, 'coffee', SPOT, 'Ranger', 1.6, 26, (.05, .08, .07)))
    # a jar of rice, two fingers high; salt; the opener on its nail
    put(-28, 11, 0, 0, lambda: (m.lathe([[5, 0], [5.4, .5], [5.4, 15], [4.2, 17], [4.2, 18]], 'Glass', seg=24, cap=False), m.lathe([[4.5, 17.6], [4.6, 18], [4.6, 19.6], [.1, 19.8]], 'Steel', (.50, .46, .38), seg=22, cap=False), m.lathe([[5.1, .5], [5.1, 3.6], [.1, 4.4]], 'Plain', (.60, .57, .48), seg=20, cap=False)))
    put(-13, 9, 0, 0, lambda: (m.lathe([[3.6, 0], [3.6, 12], [.1, 12.2]], 'Plain', (.10, .15, .30), seg=18, cap=False), m.box((-1.2, -2, 12.1), (1.2, 1, 12.5), 'Steel', (.6, .6, .58), .1))); shade(m, 0, lambda x, y, z: 1 if y > 24.9 else .62 + .38 * min(1, y / 16))
def radio():
    """A dead base radio on a shelf by the door. Its lead has come out of the wall with the mortar. Zero: the middle of the shelf at the wall, the room at +y."""
    m = Model('Ranger_Radio'); r = random.Random(4); P_ = 'Plain'; K = (.030, .030, .032); m.box((-34, .2, -2.8), (34, 27, 0), 'Pine', (.40, .33, .26), .6, along=0); [m.extrude([(.2, -2.8), (21, -2.8), (3, -20), (.2, -20)], 0, x - 1.4, x + 1.4, 'Pine', (.36, .30, .24)) for x in (-24, 24)]
    m.at((-6, 14, 0), (0, 0, -7)); [m.box((x - 1.4, y - 1.4, 0), (x + 1.4, y + 1.4, 1), P_, DARK, .2) for x in (-13, 13) for y in (-8, 7)]; m.box((-16.5, -10.4, 1), (16.5, 9, 12.4), P_, (.075, .078, .078), .7); m.card([(-16, 9.15, 1.4), (16, 9.15, 1.4), (16, 9.15, 12.0), (-16, 9.15, 12.0)], 'Ranger', SPOT['radio'])
    for i in range(3):
        x = -16 + 32 * (.468 + .1875 * i); m.at((-6, 14, 0), (0, 0, -7)); old = m.M.copy(); m.M = old @ Matrix.Translation((x, 9.1, 5.0)) @ R((-90, 0, 0)).to_4x4(); m.lathe([[1.5, 0], [1.4, 1.5], [1.1, 1.8], [.1, 1.8]], P_, (.16, .16, .155), seg=14, cap=False); m.M = old
    m.at()      # the microphone lies off its hook, on a curled lead
    m.at((22, 17, 1.7), (0, 0, 38)); m.box((-3, -4.6, -1.5), (3, 4.6, 1.5), P_, K, 1.1, seg=3); m.box((-3.4, -1.6, -.8), (-2.8, 1.6, .8), P_, (.12, .12, .12), .2); [m.box((-1.9, -3 + 1.1 * i, 1.45), (1.9, -2.5 + 1.1 * i, 1.6), P_, (.09, .09, .09), 0) for i in range(4)]; m.at()
    m.tube([(8 + 9.6 * t + 1.1 * math.cos(75 * t), 23.6 + .6 * math.sin(4 * t) + .2 * t, 1.5 + 1.1 * math.sin(75 * t)) for t in np.linspace(0, 1, 110)], .24, P_, K, seg=4)
    m.tube(curve([(-10, 3, 6), (-13, 1.8, 9), (-20, 1.4, 22), (-23, 1.6, 44), (-20, 5, 60), (-15, 9, 55), (-14, 10, 46)], 5), .4, P_, K, seg=6); m.tube([(-14, 10, 46), (-13.9, 10.1, 43.6)], .22, 'Steel', (.75, .45, .25), seg=5)       # the end of it is torn off, bare copper
def snowshoe():
    """An old one, of ash and gut, 96 long. Zero is where it hangs, the wall at y 0."""
    m = Model('Ranger_Snowshoe'); O = curve([(0, 0), (9, -3), (13.6, -14), (13.4, -34), (9.6, -56), (3.4, -76), (1.2, -96)], 5); T = (.50, .38, .24); [m.tube([(s * x, 2.0, z) for x, z in O], 1.0, 'Pine', T, seg=7) for s in (-1, 1)]; wide = lambda z: np.interp(-z, [-q[1] for q in O], [q[0] for q in O]); [m.box((-wide(z) + .4, 1.2, z - 1.3), (wide(z) - .4, 2.8, z + 1.3), 'Pine', T, .4, along=0) for z in (-19, -58)]
    G = (.42, .34, .21)
    for z0, z1, d in ((-2, -18, 2.6), (-20.5, -56.5, 3.2), (-59.5, -80, 2.8)):
        for s in (-1, 1):
            c = z1 - 20
            while c < z0 + 20:
                P_ = [(x, c + s * x * 1.2) for x in np.linspace(-14, 14, 57)]; P_ = [(x, z) for x, z in P_ if z1 <= z <= z0 and abs(x) <= wide(z) - .3]; c += d
                if len(P_) > 1: m.tube([(P_[0][0], 2 + s * .12, P_[0][1]), (P_[-1][0], 2 + s * .12, P_[-1][1])], .17, 'Pine', G, seg=4)
    m.tube([(-7, 3.2, -30), (-3, 5.6, -34), (3, 5.6, -34), (7, 3.2, -30)], .9, 'Wool', (.10, .075, .05), seg=6); m.tube([(-6, 3, -26), (-7, 4, -20), (-2, 5, -23), (1, 4, -31)], .6, 'Wool', (.10, .075, .05), seg=6)
def pegs():
    m = Model('Ranger_Pegs'); m.box((-92, .2, -5), (92, 3, 5), 'Pine', (.37, .31, .245), .8, along=0); r = random.Random(3)
    for i in range(6): x = -76 + 30.4 * i; m.tube(curve([(x, 2.6, 0), (x + r.uniform(-1, 1), 8, 1), (x + r.uniform(-1.6, 1.6), 12.6, 5)], 3), [1.7, 1.6, 1.5, 1.4, 1.3, 1.2, 1.0], 'Pine', (.50, .40, .30), seg=8)
def line():
    """A cord from beam to beam beside the pipe, with what must be dry by the morning: three socks, a mitten, a red scarf."""
    m = Model('Ranger_Line'); a, b = BX[0] + 8, BX[1] - 8; Y = 122; z = lambda x: 238 - 9 * math.sin(math.pi * (x - a) / (b - a)); m.tube([(x, Y, z(x)) for x in np.linspace(a, b, 21)], .28, 'Wool', (.50, .46, .36), seg=5); [m.tube([(q, Y, 238), (q + s * 6, Y, 246)], .28, 'Wool', (.5, .46, .36), seg=5) for q, s in ((a, -1), (b, 1))]
    def sock(x, c, l, toe, seed):
        ph = random.Random(seed).uniform(0, 6); C = curve([(0, 1), (.4, -l * .35), (0, -l * .72), (1.4, -l * .92), (5, -l), (toe, -l - 1.5)], 4); n = len(C) - 1
        def f(u, v): i = min(n - 1, int(v * n)); q = v * n - i; p = [C[i][k] + (C[i + 1][k] - C[i][k]) * q for k in (0, 1)]; w = 4.6 * (1 + .1 * math.sin(7 * v + ph)) * (1 if v < .9 else max(.12, 1 - ((v - .9) / .1) ** 2) ** .5); t = 1.0 + .35 * math.sin(9 * v + ph); a = 6.2832 * u; h = max(0, (v - .55) / .45); return (x + p[0] + w * math.cos(a) * (1 - .75 * h), Y + t * math.sin(a) + .8 * math.sin(4 * v + ph), z(x) + p[1] + w * math.cos(a) * .9 * h)
        n0 = len(m.bm.faces); m.sheet(f, 14, 22, 'Wool', c, size=(24, l + toe)); shade(m, n0, lambda a_, b_, c_: (1.7, .42, .36) if z(x) - 7 < c_ < z(x) - 4 else .45 if c_ < z(x) - l + 3 else 1); m.box((x - 3 - .5, Y - .9, z(x) - 3), (x - 3 + .5, Y + 1.1, z(x) + 3.4), 'Pine', (.6, .47, .33), .15)
    sock(392, (.34, .33, .30), 30, 15, 1); sock(410, (.34, .33, .30), 31, 14, 2); sock(436, (.10, .15, .24), 28, 13, 3)
    cloth(m, lambda u, v: (500 + 17 * (u - .5) * (1 - .12 * math.sin(math.pi * v)) + 1.4 * math.sin(5 * v), Y + (1.4 if v < .5 else 1.4) * math.cos(math.pi * min(1, max(0, (v - .44) / .12))) * 1.1 + .8 * math.sin(14 * u + 3 * v), z(500) + .7 - 60 * abs(v - .5) ** 1.0 * (1.25 if v < .5 else .95) * 1.0), 10, 24, 'Wool', (.30, .045, .035), (17, 66), .3)

def evenly(m, c):
    """Keeps how light every board is, and gives them all one colour."""
    for f in m.bm.faces:
        for l in f.loops:
            q = l[m.col]; k = (q[0] + q[1] + q[2]) / 1.05
            if k > .25: l[m.col] = (*(k * i for i in c), 1)
def rename(old, new): m = MODELS.pop(old); m.name = new; MODELS[new] = m
def build():
    blankets(); shell(); floor(); hatch(); windows(); tally(); shavings(); blown(); stove(); woodpile(); bunk(); bag(); bench(); solar(); table(); seats(); jug(); tablethings(); foodshelf(); radio(); snowshoe(); pegs(); line()
    boards('Ranger_Door', 87, 201, (.41, .35, .285), n=5); evenly(MODELS['Ranger_Door'], (.42, .40, .37)); mattress('Ranger_Mattress'); mattress('Ranger_Tick', tick=True); rolled('Ranger_Roll', (.085, .13, .17)); m = Model('Ranger_Pillow'); pillow(m, (0, 0, 0), 0, 3, 46, 32, 11, 'Canvas', (.50, .47, .40)); m = Model('Ranger_PillowB'); pillow(m, (0, 0, 0), 0, 8, 42, 30, 9, 'Wool', (.17, .20, .24))
    blanket('Made', (.21, .052, .042), ((.06, .09), (.105, .115), (.87, .90), (.915, .925)), (.42, .39, .31)); blanket('Thrown', (.30, .225, .075), ((.05, .10), (.88, .93)), (.035, .040, .050))
    coat('Ranger_CoatA', 'Canvas', (.17, .185, .105), 88, 61, lining=(.26, .10, .03)); coat('Ranger_CoatB', 'Wool', (.26, .040, .032), 78, 64, False, lining=(.07, .06, .055), sleeve=54); [thin('Ranger_Coat' + k, .42) for k in 'AB']
    m = Model('Ranger_Boots'); m.at((0, -8, 0), (0, 0, 4)); boot(m, 1.0, (.10, .07, .045)); m.at((3, 9, 0), (0, 0, -9)); boot(m, 1.0, (.10, .07, .045)); m.at(); modern(); rename('Farm_Backpack', 'Ranger_Backpack'); chairs(); rename('Farm_ChairSlat', 'Ranger_ChairSlat'); shade(MODELS['Ranger_ChairSlat'], 0, lambda x, y, z: (1.6, .62, .30))
    for n in ('Shell', 'Floor', 'Windows', 'Glass', 'Frost', 'SillSnow', 'Blown', 'Shavings', 'Solar', 'Line'): place('Ranger_' + n, id='shavings' if n == 'Shavings' else None)
    place('Ranger_Tally', id='tally'); place('Ranger_TallyOld', id='tally_old'); place('Ranger_Door', (-6, -43.6, 1.6), 0, 'front_door'); place('Ranger_Hatch', (556, 78, .1), 0, 'hatch')
    place('Ranger_Stove', (SX, SY, 0), 0, 'stove'); place('Ranger_Hearth', (SX, SY, 0)); place('Ranger_Wood', (L - 1, 205, 0), -90, 'wood')
    for i, y in enumerate((-190, 18 - 6)):
        a = 90; x = L - 46; q = lambda dx, dy, z, x=x, y=y: (x - dy, y + dx, z); place('Ranger_Bunk', (x, y, 0), a, 'bunk%d' % (i + 1)); lo, hi = LOW + .7, HIGH + .7
        if i == 0: place('Ranger_Mattress', q(0, 0, lo), a); place('Ranger_BlanketThrown', q(0, 0, lo), a, 'blanket1'); place('Ranger_Pillow', q(-74, -4, lo + 9), a + 82); place('Ranger_Mattress', q(0, 0, hi), a); place('Ranger_BlanketMade', q(0, 0, hi), a, 'blanket2'); place('Ranger_PillowB', q(-72, -2, hi + 9), a + 96)
        else: place('Ranger_Mattress', q(0, 0, lo), a); place('Ranger_Bag', q(2, 1, lo + 9.2), a, 'sleeping_bag'); place('Ranger_Tick', q(0, 0, hi), a); place('Ranger_Roll', q(-66, -6, hi + 9.6), a + 84, 'bag_rolled')
    place('Ranger_Bench', (390, -W + 34, 0), 0, 'workbench'); place('Ranger_FoodShelf', (L - .4, 206, 124), 90, 'food'); place('Ranger_Radio', (78, W - .4, 112), 180, 'radio'); place('Ranger_Pegs', (150, -W + .2, 176), 0)
    for i, (x, y, a) in enumerate(((74, 9.6, 3), (104.6, 9.6, -4))): place('Ranger_Snowshoe', (x, -W + y, 177), a)
    place('Ranger_CoatA', (165.4, -W + 11, 179), 180, 'coat1'); place('Ranger_CoatB', (226, -W + 11, 179), 180, 'coat2')
    TX, TY = 322, 52; place('Ranger_Table', (TX, TY, 0), 4, 'table'); place('Ranger_Jug', (BX[0], TY - 6, 216), 24, 'lamp'); Z = 75.1
    for n, x, y, a in (('Plates', 30, -14, 0), ('MugA', -24, 16, 40), ('MugB', 12, 22, 200), ('MugC', -34, -12, 300), ('Pot', 6, -4, 130)): place('Ranger_' + n, (TX + x, TY + y, Z), a)
    place('Ranger_ChairSlat', (346, -2, 0), 104); place('Ranger_Stump', (250, 78, 0), 20); place('Ranger_Bucket', (340, 112, 0), 160, 'bucket'); place('Ranger_CampChair', (420, 88, 0), 78, 'camp_chair'); place('Ranger_Boots', (412, 246, .3), 196); place('Ranger_Backpack', (520, -286, .2), 90, 'backpack')
    fewer({'Shingle': 'Pine', 'Enamel': 'Plain', 'Vinyl': 'Canvas', 'Paint': 'Pine', 'Wood': 'Pine', 'Chrome': 'Steel', 'Knit': 'Wool'})

LAMP, FIRE, COLD = (.86, 1, .93), (1, .36, .10), (.40, .56, 1)
GAME_LIGHTS = [light((322, 46, 154), 24, 800, LAMP, .35, True), light((392, 178, 58), 11, 480, FIRE, .5, True, to=[250, 150, 14], cone=72, flicker=.22), light((-190, -300, 250), 330, 900, COLD, .8, True, to=[230, -130, 30], cone=26),
               light((262, -30, 196), 6.5, 420, (.95, 1, .94), .1), light((128, 4, 186), 7.5, 300, (1, .97, .88), .1), light((400, -176, 192), 8, 380, (.86, .96, 1), .1), light((560, 200, 206), 4, 240, (1, .72, .44), .1), light((320, 0, 330), 7, 460, (.62, .76, 1), .2), light((120, -140, 196), 5, 300, (.84, .92, 1), .1)]
STAGE = {'on': True, 'origin': [0, 780000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0},
         'player': [176, -34], 'spots': [{'at': [66, -114]}, {'at': [60, -176]}, {'at': [104, -226]}, {'at': [178, -214]}, {'at': [40, 128]}, {'at': [40, -230]}, {'at': [150, -130]}, {'at': [128, 178]}],
         'shots': [{'from': [30, 254, 152], 'look': [470, -44, 160], 'fov': 68}, {'from': [176, 24, 150], 'look': [0, 1, 166], 'fov': 60}, {'from': [404, -42, 150], 'look': [80, -82, 152], 'fov': 68}, {'from': [528, -112, 156], 'look': [120, 40, 164], 'fov': 66}],
         'trees': {'seed': 41, 'count': 90, 'gap': 260, 'size': [.5, 1.0], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1214, 1554, 1214]], 'clear': []}, 'dry': [[-14, -314, -20, 654, 314, 460]], 'sound': {'wind': .35}}
SHOTS = {'near_tally': ((106, 64, 150), (3, 47, 145), 56, .7), 'near_old': ((112, -40, 142), (3, -50, 138), 62, .7), 'near_rag': ((66, -84, 148), (0, -98, 147), 46, .9), 'near_stove': ((330, 120, 118), (450, 184, 66), 62, .4), 'near_bunks': ((396, -84, 148), (610, -100, 92), 78, .7), 'near_bag': ((486, 10, 116), (600, 14, 48), 62, .6), 'near_food': ((520, 130, 160), (640, 206, 140), 62, .7), 'near_bench': ((372, -130, 146), (376, -300, 110), 74, .6), 'near_radio': ((130, 210, 146), (70, 300, 122), 64, .9),
         'near_table': ((236, -34, 142), (330, 60, 84), 62, .4), 'near_jug': ((262, 6, 170), (322, 46, 180), 50, .2), 'near_coats': ((180, -150, 150), (140, -300, 142), 70, .8), 'near_blanket': ((500, -200, 104), (600, -190, 48), 66, .6), 'roof': ((60, -230, 140), (440, 90, 330), 78, .9), 'top': ((320, 0, 420), (321, 0, 0), 100, .9)}
if __name__ == '__main__' and sys.argv[1:2] == ['drape']: bpy.ops.wm.read_factory_settings(use_empty=True); np.save(WORK + 'cloth/Ranger_%s.npy' % sys.argv[2], drape(sys.argv[2])); print('blanket', sys.argv[2]); sys.exit()
if __name__ == '__main__' and sys.argv[1:2] == ['cloth']: [os.path.exists(WORK + 'cloth/Ranger_%s.npy' % n) and os.remove(WORK + 'cloth/Ranger_%s.npy' % n) for n in CLOTHS]; blankets()
run(globals())
