"""Every chair in town (stop s_chairs): ten chairs out of the finished rooms, stood out in the snow, for the street in data/stop_sets.json ("chairs"). Not a room.
They sat there all night and got up an hour ago: the snow lies thick where nobody leaned and thin where somebody sat, and prints lead away towards the sea (+x).
    python chairs.py look rows,faces,near_arm      pictures into <work>/out/chairs_<picture>.jpg
    python export_stop.py chairs                   the models; EVENTS stays empty so that no room is written: the entry is written by hand
    python chairs.py list                          the lines of that entry, from LAID below"""
from stopkit import *
from mathutils.bvhtree import BVHTree
import farmhouse, church_hall, motel, clinic, depot, library, hospital
from farmhouse import fewer
NAME, EVENTS, FOR = 'chairs', [], ['s_chairs']
GLOWS = {}
OUT = (-1, -1, 1, 1)
# our name: (the room, its builder, the name there, where people sit (x0, x1, half width, lowest and highest), where the hollow is (x, how deep 0 to 1))
FROM = {'Ladder': (farmhouse.chairs, 'Farm_ChairLadder', (38, 52), (0, .8)), 'Tube': (farmhouse.chairs, 'Farm_ChairTube', (38, 52), (2, .85)), 'Bent': (farmhouse.chairs, 'Farm_ChairBent', (38, 52), (0, .8)), 'Hall': (church_hall.chair, 'Hall_Chair', (38, 52), (0, .8)), 'Motel': (motel.chair, 'Motel_Chair', (40, 66), (2, .85)),
        'Clinic': (clinic.chairs, 'Clinic_Chair', (38, 72), (2, .85)), 'Arm': (library.armchairs, 'Library_ArmA', (30, 110), (8, .8)), 'Wheel': (hospital.wheelchair, 'Ward_Wheelchair', (42, 72), (-1, .9)), 'Small': (clinic.children, 'Clinic_Small0', (26, 58), (0, .7)), 'Bench': (depot.benches, 'Depot_Bench', (38, 70), None)}

def snowed(m, zs, hollow, seed, T=3.6, step=1.5):
    """Snow on whatever looks up between the heights zs: found by looking down on the model, thin towards every edge."""
    bm = m.bm; bm.normal_update(); bm.verts.ensure_lookup_table(); tree = BVHTree.FromBMesh(bm); V = np.array([v.co[:] for v in bm.verts]); lo, hi = V.min(0), V.max(0); nx, ny = int((hi[0] - lo[0]) / step) + 3, int((hi[1] - lo[1]) / step) + 3; H = np.full((nx, ny), np.nan); r = np.random.default_rng(seed); ph = r.uniform(0, 6.3, 6)
    for i in range(nx):
        for j in range(ny):
            q = tree.ray_cast(Vector((lo[0] + (i - 1) * step, lo[1] + (j - 1) * step, hi[2] + 20)), Vector((0, 0, -1)))
            if q[0] is not None and zs[0] < q[0].z < zs[1] and abs(q[1].z) > .5: H[i, j] = q[0].z
    ok = ~np.isnan(H); G = np.where(ok, H, -999.)
    for a, b in ((1, 0), (0, 1)): d = np.abs(G - np.roll(G, 1, (0, 1)[b])) > 2.6; e = d & ok & np.roll(ok, 1, (0, 1)[b]); low = G < np.roll(G, 1, (0, 1)[b]); ok = ok & ~(e & low) & ~np.roll(e & ~low, -1, (0, 1)[b])      # nothing hangs over a step
    D = np.zeros((nx, ny)); M = ok.copy()       # how far from the edge, in steps
    for k in range(9): D += M; M = M & np.roll(M, 1, 0) & np.roll(M, -1, 0) & np.roll(M, 1, 1) & np.roll(M, -1, 1)
    deep = D.copy()
    for _ in range(4): deep = np.maximum(deep, np.max([np.roll(deep, s, a) for s in (1, -1) for a in (0, 1)], 0)) * ok
    ok &= deep >= 2; print(m.name, 'snow', int(ok.sum()))          # a pipe holds none
    S = np.where(ok, H, np.nan)
    for _ in range(3): p = np.pad(S, 1, constant_values=np.nan); S = np.where(ok, np.nanmean(np.stack([p[1:-1, 1:-1], p[2:, 1:-1], p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2]]), 0), np.nan)
    X, Y = np.meshgrid(lo[0] + (np.arange(nx) - 1) * step, lo[1] + (np.arange(ny) - 1) * step, indexing='ij'); t = T * np.minimum(1, np.maximum(0, D - 1) / 4.) ** .55 * (1 + .16 * np.sin(X * .17 + ph[0]) * np.sin(Y * .15 + ph[1])) + .22 * np.sin(X * .5 + ph[2]) * np.sin(Y * .45 + ph[3])
    if not ok.any(): return
    if hollow: hx, k = hollow; w = .3 * (hi[1] - lo[1]); seat = np.abs(S - np.nanmedian(S)) < 9; t *= 1 - k * seat * np.exp(-(np.abs(X - hx) / 14) ** 4 - (np.abs(Y) / w) ** 4)
    x, y = X.copy(), Y.copy(); edge = ok & (D < 1.5)
    for _ in range(4):       # the rim without steps
        for A in (x, y): q = np.where(ok, A, 0); n = sum(np.roll(ok, s, a) for s in (1, -1) for a in (0, 1)); A[:] = np.where(edge & (n > 0), .4 * A + .6 * sum(np.roll(q, s, a) for s in (1, -1) for a in (0, 1)) / np.maximum(1, n), A)
    Z = np.fmax(S, H) + np.where(edge, -.25, np.maximum(.28, t)); I = np.full((nx, ny), -1); P = []; F = []
    for i, j in np.argwhere(ok): I[i, j] = len(P); P.append((x[i, j], y[i, j], Z[i, j]))
    for i in range(nx - 1):
        for j in range(ny - 1):
            q = [I[i, j], I[i + 1, j], I[i + 1, j + 1], I[i, j + 1]]
            if min(q) >= 0: F.append(q)
    U = [[(P[k][0] / 200, P[k][1] / 200) for k in f] for f in F]; m.add(P, F, 'Snow', (.92, .95, 1), uv=U, smooth=True)

def take():
    done = set()
    for n, (make, old, zs, hollow) in FROM.items():
        if make not in done: make(); done.add(make)
        m = MODELS[old]; new = 'Chairs_' + n
        if n == 'Clinic': clinic.coat_left(); c = MODELS.pop('Clinic_Coat'); c.name = 'Chairs_Coat'; MODELS[c.name] = c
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
    for i, (n, (_, _, zs, hollow)) in enumerate(FROM.items()): snowed(MODELS['Chairs_' + n], zs, hollow, i)
    snowed(MODELS['Chairs_Coat'], (40, 100), None, 31, 1.4)
def tracks():
    """Two people walked here, side by side, not in step, to +x; 480 long. Trodden snow with a raised rim; it lies on the road."""
    m = Model('Chairs_Tracks'); r = random.Random(4)
    for y0, ph, k in ((-24, 0, 1.), (22, 31, .86)):
        for i in range(int(480 / 33)):
            x, y, a = -240 + ph * .5 + 33 * i + r.uniform(-3, 3), y0 + (9 if i % 2 else -9) + r.uniform(-2, 2), r.uniform(-.13, .13) + (.1 if i % 2 else -.1); c, s = math.cos(a), math.sin(a); o = [r.uniform(.8, 1.3) for _ in range(12)]
            f = lambda u, v: (lambda t, q, z: (lambda p, w: (x + p * c - w * s, y + p * s + w * c, z))(q * 14.5 * k * math.cos(t), q * (5.2 + 1.0 * math.cos(t)) * k * math.sin(t)))(6.2832 * u, *((1.75, -.4), (1.42, 1.2 * o[int(u * 12) % 12]), (1.15, 1.7 * o[int(u * 12) % 12]), (1.0, .7), (.86, .25), (.01, .3))[int(round(5 * v))]); n0 = len(m.bm.faces); m.sheet(f, 12, 5, 'Snow', (.90, .94, 1), size=(40, 14)); m.bm.faces.ensure_lookup_table()
            for q in m.bm.faces[n0:]:
                if (q.calc_center_median() - Vector((x, y, 0))).length < 11 * k:
                    for l in q.loops: l[m.col] = (.55, .60, .70, 1)
# where they stand on the main street: five rows across the road, x is the middle of the seat, all looking to +x. (model, x, y, turn)
LAID = [('Arm', 716, -204, -5), ('Hall', 706, -296, 3), ('Hall', 712, -368, -2), ('Ladder', 704, -446, 6), ('Tube', 710, -520, -4), ('Motel', 700, -606, 2),
        ('Hall', 838, -190, 2), ('Bent', 846, -262, -7), ('Bench', 834, -400, 1), ('Tube', 842, -548, 5), ('Hall', 836, -618, -3),
        ('Clinic', 962, -186, 3), ('Clinic', 966, -250, -1), ('Clinic', 960, -314, 2), ('Small', 978, -376, -4), ('Ladder', 968, -436, 3), ('Bench', 962, -590, 2),
        ('Wheel', 1100, -196, -2), ('Hall', 1090, -276, 4), ('Hall', 1096, -346, -3), ('Tube', 1088, -420, 2), ('Small', 1106, -486, 9), ('Small', 1102, -534, -6), ('Bent', 1092, -600, 0),
        ('Arm', 1222, -212, -2), ('Hall', 1218, -300, 3), ('Hall', 1224, -350, -2), ('Motel', 1216, -414, 4), ('Ladder', 1220, -482, -3), ('Hall', 1226, -552, 5), ('Hall', 1218, -622, -1),
        ('Hall', 1346, -214, 1), ('Ladder', 1352, -300, -6), ('Tube', 1344, -470, 4), ('Hall', 1350, -560, -2)]      # a gap in the last row: one of them took his along
COATS_ = [(962, -186, 3), (960, -314, 2)][:1]
WALKED = [(1330, -385, 2), (1640, -250, -3), (1660, -470, 4), (2130, -300, 1), (2140, -540, -2), (2620, -380, 3)]
def build():
    take(); tracks(); [place('Chairs_' + n, (x, y, 0), a) for n, x, y, a in LAID]; [place('Chairs_Coat', (x, y, 0), a) for x, y, a in COATS_]; [place('Chairs_Tracks', (x, y, 0), a) for x, y, a in WALKED]

GAME_LIGHTS = [light([-170, -170, 72], 900, 3200, (1, .90, .74), .5, True, to=[1000, -330, 40], cone=26), light([1500, -700, 1500], 1100, 6000, (.45, .62, 1), .1, to=[980, -390, 0], cone=34)]
STAGE = {'player': [92, -104], 'spots': [{'at': p} for p in ([222, 62], [344, -78], [70, 112], [452, 58], [148, 196])], 'shots': []}
SHOTS = {'rows': ((60, -430, 182), (900, -205, 64), 66, .4), 'faces': ((1478, -330, 118), (800, -330, 64), 52, .4), 'near_arm': ((830, -130, 110), (716, -204, 44), 60, .6), 'near_clinic': ((1050, -150, 120), (962, -250, 50), 62, .6), 'near_wheel': ((1185, -120, 115), (1100, -196, 48), 60, .6), 'near_bench': ((930, -330, 120), (834, -400, 48), 72, .6), 'near_tube': ((790, -560, 100), (712, -480, 44), 66, .6), 'near_tracks': ((1200, -440, 150), (1420, -370, 0), 60, .6), 'near_small': ((1190, -540, 90), (1104, -510, 30), 60, .6)}
def lines():
    F = '/Game/Own/Chairs/SM_Chairs_'; g = lambda n, x, y, a: '{"shape": "model", "mesh": "%s%s", "at": [%d, %d, 0], "rot": [0, %d, 0]}' % (F, n, x, y, a); return [g(*q) for q in LAID] + [g('Coat', *q) for q in COATS_] + [g('Tracks', *q) for q in WALKED]
if __name__ == '__main__' and sys.argv[1:2] == ['list']: print(',\n'.join(lines()))
run(globals())
