"""Every chair in town (stop s_chairs): ten chairs out of the finished rooms, stood out in the snow, for the street in data/stop_sets.json ("chairs"). Not a room.
They sat there all night and got up an hour ago: round each bare, wet place there is a rim of snow, and prints lead away towards the sea (+x).
    python chairs.py look cam0,cam1,near_arm      pictures into <work>/out/chairs_<picture>.jpg
    python export_stop.py chairs                   the models; EVENTS stays empty so that no room is written: the entry is written by hand
    python chairs.py list                          the lines of that entry, from LAID below"""
from stopkit import *
from mathutils.bvhtree import BVHTree
from scipy import ndimage as nd
import farmhouse, church_hall, motel, clinic, depot, library, hospital
from farmhouse import fewer, cloth
NAME, EVENTS, FOR = 'chairs', [], ['s_chairs']
GLOWS = {}
OUT = (-1, -1, 1, 1)
# our name: (its builder, the name there, between which heights snow can lie, x of whoever sat there)
FROM = {'Ladder': (farmhouse.chairs, 'Farm_ChairLadder', (38, 52), 0), 'Tube': (farmhouse.chairs, 'Farm_ChairTube', (38, 52), 2), 'Bent': (farmhouse.chairs, 'Farm_ChairBent', (38, 52), 0), 'Hall': (church_hall.chair, 'Hall_Chair', (38, 52), 0), 'Motel': (motel.chair, 'Motel_Chair', (40, 66), 2),
        'Clinic': (clinic.chairs, 'Clinic_Chair', (38, 72), 2), 'Arm': (library.armchairs, 'Library_ArmA', (30, 110), 8), 'Wheel': (hospital.wheelchair, 'Ward_Wheelchair', (42, 72), -1), 'Small': (clinic.children, 'Clinic_Small0', (26, 58), 0), 'Bench': (depot.benches, 'Depot_Bench', (38, 52), 40)}

def outline(g, X, Y, floor):
    """The part of a grid where g > 0, cut along its smooth edge. Points (x, y, z, g), faces, and the pairs of points along the rim. floor(x, y, i, j, t): height between two grid points."""
    P, F, I, ways = [], [], {}, {}; nx, ny = g.shape
    def at(a, b):
        k = (a, b) if a == b or a < b else (b, a)
        if k not in I:
            t = 0 if a == b else g[k[0]] / (g[k[0]] - g[k[1]]); z = floor[k[0]] + (floor[k[1]] - floor[k[0]]) * t; I[k] = len(P); P.append((X[k[0]] + (X[k[1]] - X[k[0]]) * t, Y[k[0]] + (Y[k[1]] - Y[k[0]]) * t, z, max(0, g[k[0]]) if a == b else 0))
        return I[k]
    for i in range(nx - 1):
        for j in range(ny - 1):
            C = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; f = []
            if max(g[c] for c in C) <= 0: continue
            for c, d in zip(C, C[1:] + C[:1]):
                if g[c] > 0: f.append(at(c, c))
                if (g[c] > 0) != (g[d] > 0): f.append(at(c, d))
            F.append(f)
            for e in zip(f, f[1:] + f[:1]): ways[e] = 1
    return P, F, [e for e in ways if e[::-1] not in ways]
def soften(P, E, n=3):
    """Takes the corners out of a rim: every point of it goes half way to the middle of its two neighbours."""
    near = {}
    for a, b in E: near.setdefault(a, []).append(b); near.setdefault(b, []).append(a)
    for _ in range(n):
        new = {k: tuple(.5 * P[k][q] + .5 * sum(P[j][q] for j in v) / len(v) for q in range(3)) for k, v in near.items()}
        for k, v in new.items(): P[k] = (*v, P[k][3])
def snowed(m, zs, sat, seed, T=2.6, step=1.4):
    """What a night left on a seat where somebody sat till an hour ago: a rim of snow round a bare wet place, which is open to the front where the legs were, and a little new snow in it.
    Found by looking down on the model between the heights zs. Nothing lies on what is narrower than 6 cm. sat: (x, half width) of the place, and the y of each."""
    bm = m.bm; bm.normal_update(); bm.faces.ensure_lookup_table(); tree = BVHTree.FromBMesh(bm); V = np.array([v.co[:] for v in bm.verts]); lo, hi = V.min(0), V.max(0); nx, ny = int((hi[0] - lo[0]) / step) + 5, int((hi[1] - lo[1]) / step) + 5; H = np.full((nx, ny), np.nan); r = np.random.default_rng(seed); ph = r.uniform(0, 6.3, 12)
    look = lambda x, y: tree.ray_cast(Vector((x, y, hi[2] + 20)), Vector((0, 0, -1)))
    X, Y = np.meshgrid(lo[0] + (np.arange(nx) - 2) * step, lo[1] + (np.arange(ny) - 2) * step, indexing='ij')
    for i in range(nx):
        for j in range(ny):
            q = look(X[i, j], Y[i, j])
            if q[0] is not None and zs[0] < q[0].z < zs[1] and abs(q[1].z) > .5: H[i, j] = q[0].z
    ok = ~np.isnan(H); near = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); H = H[tuple(near)]; wide = nd.binary_closing(np.pad(ok, 4), iterations=1)[4:-4, 4:-4]         # the gaps between two boards are bridged
    wide &= ~(nd.maximum_filter(H, 3) - H > 2.4); disk = np.hypot(*np.mgrid[-3:4, -3:4]) * step < 3.2; wide = nd.binary_opening(wide, disk); S = nd.gaussian_filter(H, 1.0)
    if not wide.any(): return
    d = (nd.distance_transform_edt(wide) - nd.distance_transform_edt(~wide)) * step - .9; n = sum(np.sin(X * a + Y * b + p) for a, b, p in ((.31, .17, ph[0]), (-.22, .36, ph[1]), (.55, -.41, ph[2]))) / 3; seat = np.zeros_like(wide); bare = np.full((nx, ny), 99.)
    for y0 in sat[1]:
        i, j = int((sat[0][0] - X[0, 0]) / step), int((y0 - Y[0, 0]) / step); level = np.abs(H - H[i, j]) < 7; seat |= level; row = np.where(wide[i] & level[i] & (np.abs(Y[i] - y0) < 26))[0]; half = min(18.5, (len(row) * step) / 2 - 3.4) if len(row) else 16; back = X[np.where(wide[:, j] & level[:, j])[0].min(), 0] + 4.2
        qx, qy = back + 5 - X, np.abs(Y - y0) - half + 5; bare = np.minimum(bare, np.where(level, np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(0, np.maximum(qx, qy)) - 5, 99.))         # how far outside the place; less than 0: in it
    bare = nd.gaussian_filter(np.minimum(bare, 9), 1.1) + 1.1 * n; crumbs = np.minimum(3.4 + bare, 7 * (nd.gaussian_filter(r.normal(size=(nx, ny)), 2.) * 7 - .55)); g = nd.gaussian_filter(np.minimum(d, 6), .7); rim = np.minimum(g, bare); G = nd.gaussian_filter(np.maximum(rim, np.minimum(g, crumbs)), .8); big, n_ = nd.label(G > 0); G = np.where(np.isin(big, [q for q in range(1, n_ + 1) if (big == q).sum() * step * step < 9]), -1., G); c = look(sat[0][0] + 1, sat[1][0] + 1); f = bm.faces[c[2]]; mat = m.mats[f.material_index]; tint = tuple(f.loops[0][m.col])[:3]
    # the wet place, in the colour of the seat but darker, and the water on it
    for name, field, up, t in ((mat, np.minimum(d + .5, .9 - bare), .16, tuple(.40 * q for q in tint)), ('Glass', np.minimum(d - .4, -bare - 1.2 + 1.5 * n), .30, (1, 1, 1))):
        P_, F, E = outline(nd.gaussian_filter(np.minimum(field, 6), .7), X, Y, H); soften(P_, E); s = SIZE.get(name, 100); m.add([(x, y, z + up) for x, y, z, _ in P_], F, name, t, uv=[[(P_[k][1] / s, P_[k][0] / s) for k in q] for q in F], smooth=True)
    P_, F, E = outline(G, X, Y, np.where(rim > -2, S, H)); Q = []; soften(P_, E)
    for x, y, z, q in P_: thick = T if bare[int(round((x - X[0, 0]) / step)), int(round((y - Y[0, 0]) / step))] > 0 else .3; k = min(1, q / (3.4 if thick == T else 2.)); Q.append((x, y, z + .22 + thick * (1 - (1 - k) ** 2) ** .62 * (1 + .14 * math.sin(.23 * x + ph[4]) * math.sin(.19 * y + ph[5]))))
    skirt = {}         # the rim goes down into the seat
    for a, b in E:
        dx, dy = P_[b][1] - P_[a][1], P_[a][0] - P_[b][0]; l = math.hypot(dx, dy) or 1
        for k in (a, b): v = skirt.setdefault(k, [0, 0]); v[0] += dx / l; v[1] += dy / l
    J = {}
    for k, (dx, dy) in skirt.items(): l = math.hypot(dx, dy) or 1; J[k] = len(Q); Q.append((P_[k][0] + .35 * dx / l, P_[k][1] + .35 * dy / l, P_[k][2] - 1.3))
    F = F + [[b, a, J[a], J[b]] for a, b in E]; m.add(Q, F, 'Snow', (.92, .95, 1), uv=[[(Q[k][0] / 200, Q[k][1] / 200) for k in q] for q in F], smooth=True); print(m.name, 'snow', len(F))
def coat():
    """A long coat left on a chair of the clinic: it still sits there, buttoned, one sleeve in its lap, the other over the arm. Zero as the chair's."""
    m = Model('Chairs_Coat'); t = (.27, .20, .13); C = curve([(-28.6, 90), (-26.6, 82), (-23.6, 72), (-20.6, 60), (-17, 51.5), (-9, 47.6), (4, 47.2), (17, 47.8), (24.4, 46.6), (28.0, 41), (28.8, 30), (28.6, 14)], 8); D = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(C, C[1:])])]; L = D[-1]
    def on(y, d, up=0.):          # a point of the upper side: y across, d down the coat from its collar
        e = max(0, 1 - abs(y / wide(d)) ** 3.2) ** .5; x, z = (np.interp(d, D, [c[k] for c in C]) for k in (0, 1)); x2, z2 = (np.interp(min(L, d + 1), D, [c[k] for c in C]) - np.interp(max(0, d - 1), D, [c[k] for c in C]) for k in (0, 1)); q = math.hypot(x2, z2); nx, nz = -z2 / q, x2 / q
        body = 3.0 + 2.6 * math.exp(-((d - 24) / 14) ** 2) + 1.9 * math.exp(-((d - 60 - .12 * y) / 4.2) ** 2) + .9 * math.exp(-((d - 47 + .2 * y) / 3) ** 2) + .8 * math.sin(.33 * y + 1 + .02 * d) * min(1, max(0, d - 66) / 20) + .35 * math.sin(.21 * d + .3 * y) + (.75 / (1 + math.exp(-(y - 1.5) * 4)) if y < 20 else .75); h = .5 + body * e + up; return (x + nx * h, y + .8 * math.sin(.11 * d), z + nz * h)
    wide = lambda d: 7.5 + 13.5 * min(1, d / 11) ** .6 + 4.5 * min(1, max(0, d - 14) / 70)
    ys = np.array([-1, -.985, -.95, -.88, -.76, -.6, -.45, -.3, -.15, -.02, .045, .075, .11, .2, .34, .5, .64, .78, .89, .955, .986, 1]); n, k = len(ys) - 1, 56
    m.sheet(lambda u, v: on(ys[int(round(u * n))] * wide(L * v), L * v), n, k, 'Wool', t, size=(50, L)); m.sheet(lambda u, v: tuple(under(C, D, L * v, wide(L * v) * (1 - 2 * u), .8 * math.sin(.11 * L * v))), 6, k, 'Wool', tuple(.6 * q for q in t), size=(50, L))
    m.sheet(lambda u, v: (lambda a, b: tuple(a[q] + (b[q] - a[q]) * v for q in range(3)))(on(wide(L) * .998 * (2 * u - 1), L), under(C, D, L, wide(L) * .998 * (2 * u - 1), .8 * math.sin(.11 * L))), 20, 1, 'Wool', tuple(.7 * q for q in t), size=(50, 4))
    for d in (22, 36, 50, 66, 80): x, y, z = on(4.6, d, .1); m.ball((x, y, z), (1.0, 1.0, 1.0), 'Plain', (.05, .035, .025), seg=10, rings=6)
    for s in (-1, 1): cloth(m, lambda u, v: on(s * (.6 + 6.6 * u * (1 - v) + (6.5 + 3 * u) * (1 - v) * .4), 1 + 19 * v, .9 + 1.0 * math.sin(math.pi * u) * (1 - v)), 6, 10, 'Wool', tuple(1.12 * q for q in t), (9, 19), .3)         # lapels, a collar
    m.tube([(-27.4 + 5.6 * math.sin(a) + (0 if a > 0 else 0), 9.4 * math.cos(a), 88.6 - 2.6 * math.sin(a)) for a in np.linspace(-.5, 3.64, 14)], [1.0, 1.7, 2.0] + [2.1] * 8 + [2.0, 1.7, 1.0], 'Wool', tuple(1.1 * q for q in t), seg=9)
    for P_, y in ((curve([(-24, 17, 80), (-19, 22.5, 74), (-12, 23, 63), (-3, 19, 56), (6, 9, 54.4), (11, -2, 54), (13.5, -10, 53.6)], 5), 1), (curve([(-24, -17, 80), (-19, -23.5, 75), (-12, -29, 72.4), (-4, -34, 69.5), (0, -37, 60), (.6, -37.4, 44), (.2, -37, 27)], 5), 2)):
        n = len(P_); m.tube(P_, [(6.0 - 1.5 * i / n) * (1 + .055 * math.sin(i * 1.7 + y) + .05 * math.sin(i * .9)) * (.7 if i == 0 else 1) for i in range(n)], 'Wool', t, seg=14); m.tube([P_[-2], tuple(1.05 * np.array(P_[-1]) - .05 * np.array(P_[-2]))], 4.75, 'Wool', tuple(.85 * q for q in t), seg=14); e = np.array(P_[-1]) - np.array(P_[-2]); m.tube([tuple(np.array(P_[-1]) + .3 * e), tuple(np.array(P_[-1]) + .36 * e)], 3.9, 'Plain', (.02, .016, .012), seg=14)
def under(C, D, d, y, o): x, z = (float(np.interp(d, D, [c[k] for c in C])) for k in (0, 1)); return (x, y + o, z)

def take():
    done = set()
    for n, (make, old, zs, hollow) in FROM.items():
        if make not in done: make(); done.add(make)
        m = MODELS[old]; new = 'Chairs_' + n
        if n == 'Bench':       # half of it: the side that looks at the sea
            bmesh.ops.delete(m.bm, geom=[f for f in m.bm.faces if f.calc_center_median().y < -5.2], context='FACES'); R90 = Matrix.Rotation(math.radians(-90), 4, 'Z'); m.bm.transform(R90)
        MODELS.pop(old); m.name = new; MODELS[new] = m
        for a, c in (('Vinyl', (.34, .030, .026)), ('Wood', (.42, .24, .15))):       # the surfaces that bring their own colour hand it on to a plain one
            if a in m.mats:
                i = m.mats.index(a)
                for f in m.bm.faces:
                    if f.material_index == i:
                        for l in f.loops: k = l[m.col]; l[m.col] = (*(k[q] * c[q] for q in range(3)), 1)
    for k in [k for k in MODELS if not k.startswith('Chairs_')]: del MODELS[k]
    fewer({'Vinyl': 'Plain', 'Wood': 'Pine', 'Canvas': 'Wool', 'Chrome': 'Steel', 'Enamel': 'Plain'})
    for i, (n, (_, _, zs, x)) in enumerate(FROM.items()): snowed(MODELS['Chairs_' + n], zs, ((x,), (-84, 0, 84) if n == 'Bench' else (0,)), i, step=1.7 if n in ('Bench', 'Arm') else 1.4)
    coat(); MODELS['Chairs_Coat'].bm.transform(Matrix.Translation((0, 0, 1.4)))         # it lies on the snow of the seat
def tracks():
    """Five people walked here, not in step, to +x; 480 long. Boot prints pressed flat, a low soft rim, the snow pushed back behind the heel; it lies on the road."""
    m = Model('Chairs_Tracks'); r = random.Random(4); been = []; O = [(14.6, 0), (13.4, 3.4), (9.6, 5.3), (4.5, 5.2), (-1.5, 3.7), (-6.5, 3.5), (-11, 3.9), (-13.8, 2.7), (-14.6, 0), (-13.8, -2.7), (-11, -3.9), (-6.5, -3.4), (-1.5, -3.2), (4.5, -4.7), (9.6, -5.0), (13.4, -3.2)]; n = len(O)
    for y0, k in ((-74, 1.), (-38, .9), (-3, 1.04), (33, .82), (70, .97)):
        gap = r.uniform(29, 36); x = -240 + r.uniform(0, 30); i = 0; ph = r.uniform(0, 6)
        while x < 238:
            y = y0 + (8.5 if i % 2 else -8.5) + 7 * math.sin(.013 * x + ph) + r.uniform(-2, 2); a = r.uniform(-.1, .1) + (.12 if i % 2 else -.12); c, s = math.cos(a), math.sin(a); o = [r.uniform(.5, 1.25) for _ in range(n)]; V, F, T_ = [], [], []; side = -1 if i % 2 else 1
            if any(abs(x - q[0]) < 33 and abs(y - q[1]) < 14 for q in been): x += 9; continue
            been.append((x, y))
            for out, z in ((3.4, -.4), (1.3, .8), (0, .2)):
                for j, (p, w) in enumerate(O): l = math.hypot(p * .5, w) or 1; q = out * (1 + (.5 if p < -10 and out > 2 else 0)); p, w = (p + q * p * .5 / l) * k, (w * side + q * w * side / l) * k; V.append((x + p * c - w * s, y + p * s + w * c, z * (o[j] if out > 0 else 1)))
            for q in range(2): F += [[q * n + j, q * n + (j + 1) % n, (q + 1) * n + (j + 1) % n, (q + 1) * n + j] for j in range(n)]
            F.append([2 * n + j for j in range(n)]); size = [[(V[e][0] / 200, V[e][1] / 200) for e in f] for f in F]
            for h, f in enumerate(m.add(V, F, 'Snow', (.80, .85, .92), uv=size, smooth=True)):
                if h >= 2 * n:
                    for l in f.loops: l[m.col] = (.52, .57, .66, 1)
            x += gap * r.uniform(.9, 1.1); i += 1
# where they stand on the main street: five rows across the road, x is the middle of the seat, all looking to +x. (model, x, y, turn)
LAID = [('Arm', 716, -204, -5), ('Hall', 706, -296, 3), ('Hall', 712, -368, -2), ('Ladder', 704, -446, 6), ('Tube', 710, -520, -4), ('Motel', 700, -606, 2),
        ('Hall', 838, -190, 2), ('Bent', 846, -262, -7), ('Hall', 834, -334, 1), ('Ladder', 842, -404, -4), ('Hall', 830, -474, 3), ('Tube', 842, -548, 5), ('Hall', 836, -618, -3),
        ('Clinic', 962, -186, 3), ('Clinic', 966, -250, -1), ('Clinic', 960, -314, 2), ('Small', 978, -376, -4), ('Ladder', 968, -436, 3), ('Tube', 960, -508, -3), ('Hall', 966, -576, 4),
        ('Wheel', 1100, -196, -2), ('Hall', 1090, -276, 4), ('Hall', 1096, -346, -3), ('Tube', 1088, -420, 2), ('Small', 1106, -486, 9), ('Small', 1102, -534, -6), ('Bent', 1092, -600, 0),
        ('Arm', 1222, -212, -2), ('Hall', 1218, -300, 3), ('Hall', 1224, -350, -2), ('Motel', 1216, -414, 4), ('Ladder', 1220, -482, -3), ('Hall', 1226, -552, 5), ('Hall', 1218, -622, -1),
        ('Bench', 1330, -262, 1), ('Bench', 1338, -566, -2)]      # the benches of the church last, where they hide nothing
COATS_ = [(962, -186, 3)]
WALKED = [(1500, -400, 0), (1640, -250, 2), (1520, -548, 1), (2110, -238, -1), (2085, -386, 0), (2335, -505, -28), (2575, -605, -1), (3060, -575, 2), (3525, -490, 7), (3500, -330, 3)]      # past the cars that stand in the road (town_street, vehicles)
def build():
    if sys.argv[1:2] == ['look']: m = Model('Chairs_Ground'); m.sheet(lambda u, v: (-1500 + 7000 * u, -1500 + 2600 * v, 0), 1, 1, 'Snow', (.80, .85, .92), size=(7000, 2600)); place('Chairs_Ground')
    take(); tracks(); [place('Chairs_' + n, (x, y, 0), a) for n, x, y, a in LAID]; [place('Chairs_Coat', (x, y, 0), a) for x, y, a in COATS_]; [place('Chairs_Tracks', (x, y, .06 * (i % 3)), a) for i, (x, y, a) in enumerate(WALKED)]

# the first light stands in for the headlights of their car; the others are in the entry
GAME_LIGHTS = [light([-170, -170, 72], 900, 3200, (1, .90, .74), .5, True, to=[1000, -330, 40], cone=26), light([1500, -700, 1500], 1100, 6000, (.45, .62, 1), .1, to=[980, -390, 0], cone=34),
               light([1300, -760, 800], 900, 3400, (.62, .74, 1), .1, to=[1950, -390, 0], cone=52), light([430, -230, 195], 14, 700, (1, .86, .68), .05)]
STAGE = {'player': [92, -104], 'spots': [{'at': p} for p in ([222, 62], [344, -78], [70, 112], [452, 58], [148, 196])],
         'shots': [{'from': [235, -425, 370], 'look': [1130, -400, 90], 'fov': 62}, {'from': [1730, -425, 235], 'look': [700, -260, 84], 'fov': 50}, {'from': [640, -250, 150], 'look': [190, 70, 148], 'fov': 58}, {'from': [560, -470, 128], 'look': [130, 60, 165], 'fov': 54}]}
SHOTS = {'near_arm': ((830, -130, 110), (716, -204, 44), 60, .6), 'near_clinic': ((1050, -150, 120), (962, -250, 50), 62, .6), 'near_wheel': ((1185, -120, 115), (1100, -196, 48), 60, .6), 'near_bench': ((1450, -330, 125), (1370, -262, 40), 72, .6), 'near_tube': ((790, -560, 100), (712, -480, 44), 66, .6), 'near_tracks': ((1420, -340, 170), (1640, -330, 0), 60, .6), 'near_small': ((1190, -540, 90), (1104, -510, 30), 60, .6)}
def lines():
    F = '/Game/Own/Chairs/SM_Chairs_'; g = lambda n, x, y, a: '{"shape": "model", "mesh": "%s%s", "at": [%d, %d, 0], "rot": [0, %d, 0]}' % (F, n, x, y, a); return [g(*q) for q in LAID] + [g('Coat', *q) for q in COATS_] + [g('Tracks', *q).replace(', 0], "rot"', ', %.2f], "rot"' % (.06 * (i % 3))) for i, q in enumerate(WALKED)]
if __name__ == '__main__' and sys.argv[1:2] == ['list']: print(',\n'.join(lines()))
run(globals())
