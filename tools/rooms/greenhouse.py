"""A big glass greenhouse in the snow, at night, from inside. x 0 (gable with the double door) to 2000, y -400 to 400, low wall 70, eaves 230, ridge 470 along x; centimetres.
python greenhouse.py look cam0,near_bed   pictures into <work>/out/greenhouse_<picture>.jpg
Green-white over the rows, green over the seedlings (from the road the whole house glows green, as they say in the car), two old magenta lamps far back, black behind the glass. It is hot and wet and quiet. The woman who grows here has pushed cotton into every seam towards the sea (-y),
screwed the vents shut and taken the wind chimes down; she sleeps on a camp bed among the tomatoes, on the side she has to watch."""
from stopkit import *
from farmhouse import shade, cloth, lantern, fewer
from pharmacy import steps, blown
from school_gym import cot
import hardware
from greenhouse_signs import SPOT
NAME, EVENTS, OUT = 'greenhouse', ['s_greenhouse'], (-14, -414, 2014, 414)
GLOWS = {'GrowWhite': ((.62, 1.0, .56), 13.0), 'GrowMagenta': ((1.0, .10, .62), 9.0), 'GrowGreen': ((.36, 1.0, .40), 9.0), 'GrowFlame': ((1.0, .52, .16), 22.0), 'GrowFire': ((1.0, .22, .04), 5.0)}
SKY = (.004, .007, .016)
L, W, SILL, EAVE, RIDGE, T, BAY = 2000, 400, 70, 230, 470, 14, 100
IRON, PINE, DARK, WHITE, SOIL, ZINC, COTTON, HOSE = (.42, .50, .46), (.46, .38, .28), (.024, .024, .024), (.72, .72, .68), (.075, .050, .034), (.50, .53, .54), (.86, .86, .84), (.04, .16, .07)
DOOR = (-60, 60, 0, 210); GY = W + 7; top = lambda y: EAVE + (RIDGE - EAVE) * (1 - abs(y) / GY)
def GP(m, c, k): m.card(c, 'Grow', SPOT[k])
def back(m, x, y0, z0, w, h, k): GP(m, [(x, y0, z0), (x, y0 + w, z0), (x, y0 + w, z0 + h), (x, y0, z0 + h)], k)          # read looking to +x
def front(m, x, y0, z0, w, h, k): GP(m, [(x, y0 + w, z0), (x, y0, z0), (x, y0, z0 + h), (x, y0 + w, z0 + h)], k)         # read looking to -x
def side(m, s, x, z0, w, h, k, y): a, b = (x - w / 2, x + w / 2) if s < 0 else (x + w / 2, x - w / 2); GP(m, [(a, y, z0), (b, y, z0), (b, y, z0 + h), (a, y, z0 + h)], k)      # s -1: read looking to -y
def lying(m, x, y, z, w, h, k, yaw=0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); GP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)
def bar(m, a, b, w, t, tint=IRON, mat='Enamel'):
    """A flat bar from a to b: w across, t thick; four sides."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 0, 1))) if abs(d.z) < .9 else Vector((0, 1, 0)); u.normalize(); v = d.cross(u); P = [tuple(p + u * i * w / 2 + v * j * t / 2) for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add(P, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0], [4, 5, 6, 7]], mat, tint)

# ---------------------------------------------------------------- iron and glass
def shell():
    m = Model('Grow_Shell'); m.sheet(lambda u, v: (-14 + (L + 28) * u, -W + 2 * W * v, 0), 60, 26, 'Concrete', (.80, .74, .66), size=(L + 28, 2 * W), smooth=False, shift=(0, 0)); r = random.Random(3); shade(m, 0, lambda x, y, z: (.50 + .5 * min(1, abs(abs(y) - W) / 120)) * (.72 if abs(y) > 70 and x > 560 else 1))
    for a, b in (((-T, -W - T, -24), (0, -60, SILL)), ((-T, 60, -24), (0, W + T, SILL)), ((L, -W - T, -24), (L + T, W + T, SILL)), ((0, -W - T, -24), (L, -W, SILL)), ((0, W, -24), (L, W + T, SILL))): m.box(a, b, 'Brick', (.62, .66, .62), 0)
    for a, b in (((-T - 2, -W - T - 2, SILL), (2, -60, SILL + 4)), ((-T - 2, 60, SILL), (2, W + T + 2, SILL + 4)), ((L - 2, -W, SILL), (L + T + 2, W, SILL + 4)), ((2, -W - T - 2, SILL), (L - 2, -W + 2, SILL + 4)), ((2, W - 2, SILL), (L - 2, W + T + 2, SILL + 4))): m.box(a, b, 'Concrete', (.8, .8, .76), .6)
    f = Model('Grow_Iron'); X = [BAY * i for i in range(L // BAY + 1)]
    for i, x in enumerate(X):
        big = i % 4 == 0; w = 6 if big else 3
        for s in (-1, 1): bar(f, (x, s * GY, SILL + 3), (x, s * GY, EAVE + 2), w, w); bar(f, (x, s * GY, EAVE), (x, 0, RIDGE), w, w * 1.4); 
        if big and 0 < x < L: [bar(f, (x, s * GY, EAVE), (x, s * (GY - 86), EAVE + 3), 3, 5) for s in (-1, 1)]; f.tube([(x, -GY, EAVE + 1), (x, GY, EAVE + 1)], 1.6, 'Enamel', IRON, seg=6); f.tube([(x, 0, EAVE), (x, 0, RIDGE)], 1.4, 'Enamel', IRON, seg=6); [f.tube([(x, 0, EAVE + 2), (x, s * GY / 2, top(GY / 2))], 1.4, 'Enamel', IRON, seg=6) for s in (-1, 1)]
    for y, z, w in ((-GY, EAVE, 7), (GY, EAVE, 7), (0, RIDGE, 7), (-GY / 2, top(GY / 2), 4), (GY / 2, top(GY / 2), 4), (-GY, 152, 3), (GY, 152, 3)): [bar(f, (a, y, z), (b, y, z), w, w) for a, b in zip([-7] + X[4::4], X[4::4][:-1] + [L + 7])]
    for x in (-7, L + 7):       # the gables
        ys = [-GY + 2 * GY * i / 8 for i in range(9)]
        for i, y in enumerate(ys[1:-1]): lo = 214 if x < 0 and abs(y) < 60 else SILL + 3; bar(f, (x, y, lo), (x, y, top(y)), 3, 3)
        bar(f, (x, -GY, EAVE), (x, GY, EAVE), 4, 5); bar(f, (x, -GY, EAVE), (x, 0, RIDGE), 5, 6); bar(f, (x, GY, EAVE), (x, 0, RIDGE), 5, 6)
        if x > 0: bar(f, (x, -GY, 152), (x, GY, 152), 3, 3)
        else: [bar(f, (x, a, 152), (x, b, 152), 3, 3) for a, b in ((-GY, -62), (62, GY))]; bar(f, (x, -66, 213), (x, 66, 213), 6, 7); [bar(f, (x, y, 0), (x, y, 214), 6, 7) for y in (-63, 63)]
    # wires for the strings, over every row; the winch of a vent, chained
    for y in ROWS: s = -1 if y < 0 else 1; f.tube([(start(y) - 40, y, 226), (L - 10, y, 226)], .35, 'Steel', (.6, .6, .6), seg=4)
    f.tube(curve([(396, -GY + 10, 96), (402, -GY + 12, 160), (400, -GY + 12, 226)], 3), 1.2, 'Steel', (.5, .5, .48), seg=7); f.at((397, -GY + 14, 118), (90, 0, 0)); f.tube([(13 * math.cos(t), 13 * math.sin(t), 0) for t in np.linspace(0, 6.283, 19)[:-1]], 1.0, 'Enamel', (.44, .10, .06), seg=6, closed=True); [f.tube([(0, 0, 0), (13 * math.cos(t), 13 * math.sin(t), 0)], .7, 'Enamel', (.44, .10, .06), seg=5) for t in (.3, 2.4, 4.5)]; f.at()
    f.tube(curve([(150, 0, 252), (150, 0, 247), (152, 0, 244), (155, 0, 246)], 3), .5, 'Steel', (.6, .6, .6), seg=6); bar(f, (150, -GY + 80, 252), (150, GY - 80, 252), 3, 3)       # the hook of the wind chimes, with nothing on it

COVER = {(4, 1), (9, -1), (15, 1)}
def glass():
    g = Model('Grow_Glass'); fr = Model('Grow_Fog'); d = Model('Grow_Drops'); r = random.Random(11); inn = .6
    def pane(P, fog, drop=None, n=(0, 1, 0)):
        g.add(P, [[0, 1, 2, 3]], 'Glass'); Q = [tuple(np.add(p, np.multiply(n, inn))) for p in P]
        if fog: k = r.randrange(4); fr.card(Q, 'Frost', ((0, 0, 1, 1), (1, 0, 0, 1), (0, 0, .7, 1), (1, 0, .3, 1))[k])
        if drop: d.card([tuple(np.add(p, np.multiply(n, 2 * inn))) for p in P], 'Grow', SPOT[drop] if r.random() < .5 else (SPOT[drop][2], SPOT[drop][1], SPOT[drop][0], SPOT[drop][3]))
    for i in range(L // BAY):
        a, b = i * BAY, (i + 1) * BAY
        for s in (-1, 1):
            y = s * GY; n = (0, -s, 0); near = i < 11
            pane([(a, y, SILL + 4), (b, y, SILL + 4), (b, y, 152), (a, y, 152)], True, 'drops' if near else None, n); pane([(a, y, 152), (b, y, 152), (b, y, EAVE), (a, y, EAVE)], r.random() < .8, ('runs' if (i + s) % 3 else 'drops') if near else None, n)
            k = (0, -s * .5, -.86); h = y / 2; pane([(a, y, EAVE), (b, y, EAVE), (b, h, top(h)), (a, h, top(h))], r.random() < .75, None, k)
            if (i, s) not in COVER: pane([(a, h, top(h)), (b, h, top(h)), (b, 0, RIDGE), (a, 0, RIDGE)], r.random() < .4, None, k)
    ys = [-GY + 2 * GY * i / 8 for i in range(9)]
    for x, s in ((-7, 1), (L + 7, -1)):
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            n = (s, 0, 0); mid = abs(a + b) / 2 < 60 and s > 0; a_, b_ = (max(a, -500), b)
            if s > 0 and i == 2: b_ = b
            if s > 0 and i in (3, 4): pass
            else: pane([(x, a, SILL + 4), (x, b, SILL + 4), (x, b, 152), (x, a, 152)], True, 'drops' if s > 0 else None, n); pane([(x, a, 152), (x, b, 152), (x, b, EAVE), (x, a, EAVE)], True, 'runs' if s > 0 else None, n)
            if s > 0 and i in (3, 4): u0, u1 = (a, -63) if i == 3 else (63, b); pane([(x, u0, SILL + 4), (x, u1, SILL + 4), (x, u1, 214), (x, u0, 214)], True, 'drops', n); pane([(x, a, 214), (x, b, 214), (x, b, EAVE), (x, a, EAVE)], True, None, n)
            pane([(x, a, EAVE), (x, b, EAVE), (x, b, top(b)), (x, a, top(a))], i % 2 == 0, None, n)
    # panes that are gone: a quilt over the hole, tied to the bars
    q = Model('Grow_Patches')
    for j, (i, s) in enumerate(sorted(COVER)): h = s * GY / 2; cloth(q, lambda u, v: (i * BAY - 6 + 112 * u, h * (1.04 - 1.04 * v), top(h * (1.04 - 1.04 * v)) + 5 - (7 + 2 * math.sin(9 * u)) * math.sin(math.pi * u) * math.sin(math.pi * v) + .9 * math.sin(13 * u + 6 * v)), 12, 12, 'Canvas', ((.16, .22, .34), (.40, .30, .22), (.30, .13, .11))[j], (112, 230), .5)

def cotton():
    """Every seam of the wall towards the sea: tufts of cotton, pushed in with a thumb. Close together by the bed."""
    m = Model('Grow_Cotton'); r = random.Random(21); y = -GY + 2.0
    def tuft(x, z, along, l, near):
        """One pinch of cotton in the corner between bar and glass, pressed flat: ragged round the edge, a dent where the thumb was, loose fibres."""
        h = l * r.uniform(.15, .34); t = along + r.gauss(0, .30); o_ = r.uniform(.80, .98); c, q = math.cos(t), math.sin(t); n = 7 if near else 5; o = r.uniform(.6, 1.1); f1, f2 = r.uniform(0, 6.3), r.uniform(0, 6.3); lump = lambda a: 1 + .20 * math.sin(3 * a + f1) + .20 * math.sin(5 * a + f2); sq = lambda v: math.copysign(abs(v) ** .85, v); at = lambda a, b, d: (x + a * c - b * q, y + d, z + a * q + b * c); V = [at(r.gauss(0, .2), r.gauss(0, .1), o * .55)]
        e = 2 * n        # the inner ring has n corners, the rim twice as many: a soft lump, its outline round and uneven
        for k, d, N in ((.52, o * .8, n), (1, -.4, e)): V += [at(l / 2 * k * w * sq(math.cos(a)), h * k * w * sq(math.sin(a)) + .15 * h * math.cos(2 * a + l * 9), d * (r.uniform(.6, 1.2) if d > 0 else 1)) for a in np.arange(N) * 6.2832 / N for w in (lump(a) * r.uniform(.93, 1.07),)]
        m.add(V, [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [f for i in range(n) for f in ([1 + i, 1 + n + 2 * i, 2 + n + 2 * i], [1 + i, 2 + n + 2 * i, 1 + (i + 1) % n], [1 + (i + 1) % n, 2 + n + 2 * i, 1 + n + (2 * i + 2) % e])], 'Wool', tuple(v * o_ for v in COTTON), smooth=True)
        for _ in range(11 if near else 0): a = r.uniform(0, 6.283); e = r.uniform(.8, 2.4); u = (l * .42 * math.cos(a), h * .8 * math.sin(a)); v = (u[0] + e * math.cos(a + r.gauss(0, .5)), u[1] + e * math.sin(a + r.gauss(0, .5))); m.add([at(u[0] - .07, u[1] + .07, .25), at(u[0] + .07, u[1] - .07, .25), at(*v, r.uniform(.2, 1.0))], [[0, 1, 2]], 'Wool', COTTON)
    def seam(A, B, near):
        k, q = math.dist(A, B), r.uniform(0, 3)
        while q < k - 2:
            l = r.uniform(3, 6); f = (q + l / 2) / k; q += l + (r.choice((-1.6, -1.3, -.8, .2, 2.4)) if near else r.uniform(5, 26)); f < 1 and tuft(A[0] + (B[0] - A[0]) * f + r.gauss(0, .3), A[1] + (B[1] - A[1]) * f + r.gauss(0, .3), math.atan2(B[1] - A[1], B[0] - A[0]), l, near)
    for i in range(21):
        x = i * BAY; near = 5 < i < 10
        for e in (-1, 1): 0 <= x + e * 3 <= L and seam((x + e * 2.4, SILL + 6), (x + e * 2.4, EAVE - 5), near)
        if i < 20: near = 4 < i < 10; seam((x + 4, SILL + 5.4), (x + 96, SILL + 5.4), near); seam((x + 4, 154.2), (x + 96, 154.2), near); seam((x + 4, EAVE - 5), (x + 96, EAVE - 5), near)
    [m.ball((r.uniform(570, 820), -W + r.uniform(4, 16), .8), (r.uniform(1, 3), r.uniform(1, 2), .9), 'Wool', COTTON, seg=7, rings=5) for _ in range(12)]      # some fell

def doors():
    for name, s in (('Grow_DoorL', 1), ('Grow_DoorR', -1)):      # zero is the hinge; each leaf reaches to the middle
        m = Model(name); w = 59.4; t = (.16, .27, .22); Y = lambda q: s * q; B_ = lambda a, b, **k: m.box((a[0], min(Y(a[1]), Y(b[1])), a[2]), (b[0], max(Y(a[1]), Y(b[1])), b[2]), 'Pine', t, .5, **k)
        B_((-2.4, 0, 1), (2.4, 9, 209), along=2); B_((-2.4, w - 8, 1), (2.4, w, 209), along=2); [B_((-2.4, 9, z0), (2.4, w - 8, z1), along=1) for z0, z1 in ((1, 20), (76, 88), (198, 209))]; B_((-.9, 8.6, 19), (.9, w - 7.6, 77), along=2); B_((2.2, 9, 32), (3.4, w - 8, 38), along=1); B_((-1, w / 2 - 1, 88), (1, w / 2 + 1, 198), along=2)
        m.box((-.3, Y(9), 88), (.3, Y(w - 8), 198), 'Glass', bevel=0); [m.card([(.5, Y(a), 88), (.5, Y(b), 88), (.5, Y(b), 198), (.5, Y(a), 198)], 'Frost') for a, b in ((9, w / 2 - 1), (w / 2 + 1, w - 8))]; m.card([(.9, Y(9), 88), (.9, Y(w - 8), 88), (.9, Y(w - 8), 198), (.9, Y(9), 198)], 'Grow', SPOT['drops'])
        if s > 0: B_((-2, w - 1, 2), (2, w + .5, 208), along=2); B_((2.2, w - 2.4, 2), (3.2, w + 2.6, 208), along=2)       # a strip over the gap
        for z in (22, 108, 184): m.box((2.2, Y(-1), z), (2.9, Y(9), z + 4), 'Steel', (.34, .34, .32), .2); m.tube([(2.8, Y(-.6), z - 2), (2.8, Y(-.6), z + 6)], .9, 'Steel', (.34, .34, .32), seg=7)
        m.tube(curve([(2.4, Y(w - 4), 96), (6.4, Y(w - 4), 98), (6.4, Y(w - 4), 112), (2.4, Y(w - 4), 114)], 4), .9, 'Steel', (.4, .4, .38), seg=7); n0 = random.Random(5 + s); P = [(2.8, Y(w - 2.9), 3 + 206 * q / 30) for q in range(31)]; m.tube([(x + n0.gauss(0, .3), y, z) for x, y, z in P], [n0.uniform(.7, 1.6) for _ in P], 'Wool', COTTON, seg=5)       # a strip of felt and cotton where the leaves meet
        if s > 0: front(m, 2.6, 13, 120, 36, 18, 'rule')
        else: m.box((2.4, -50, 58), (4, -8, 62), 'Steel', (.4, .4, .38), .3)

# ---------------------------------------------------------------- what grows
ROWS = (-332, -222, -112, 112, 222, 332)
def start(y): return 890 if y < 0 else 640
def leaf(m, z, a, l, k, droop=1., r=random, n=4):
    """A compound leaf: a bent, folded picture. It leaves the stem at height z towards a."""
    ca, sa = math.cos(a), math.sin(a); w = l * .33; tw = r.uniform(-.35, .35); u0, v0, u1, v1 = SPOT['leaf%d' % k]; V, F, U = [], [], []
    for i in range(n + 1):
        t = i / n; q = l * (t - .13 * t * t * droop); h = z + l * (.42 * t - .92 * droop * t * t)
        for j in (-1, 0, 1): e = j * w; up = .16 * abs(e) - .10 * l * t * (j != 0) * .3 + tw * e * t; V.append((ca * q - sa * e, sa * q + ca * e, h + up))
    for i in range(n):
        for j in range(2): F.append([i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3]); U.append([(u0 + (u1 - u0) * (j + dj) / 2, v0 + (v1 - v0) * (i + di) / n) for di, dj in ((0, 0), (0, 1), (1, 1), (1, 0))])
    m.add(V, F, 'Grow', uv=U, smooth=True)
def fruit(m, x, y, z, q, c, near):
    m.ball((x, y, z), (q, q, q * .86), 'Plain', c, seg=7 if near else 4, rings=4 if near else 3)
    if near: [m.add([(x, y, z + q * .84), (x + q * .95 * math.cos(t - .25), y + q * .95 * math.sin(t - .25), z + q * .75), (x + q * 1.15 * math.cos(t), y + q * 1.15 * math.sin(t), z + q * .95)], [[0, 1, 2]], 'Plain', (.05, .14, .03)) for t in np.arange(5) * 1.2566 + x]
def plants():
    """Tied to a string, twisted round it, bare at the foot where the old leaves were taken off. Three to look at, three for the distance."""
    RED = ((.50, .020, .012), (.55, .05, .012), (.42, .012, .010)); GRN = ((.12, .24, .05), (.20, .30, .07), (.46, .20, .03))
    for name, seed, near, big in (('Grow_PlantA', 1, True, True), ('Grow_PlantB', 2, True, False), ('Grow_PlantC', 3, True, True), ('Grow_FarA', 4, False, True), ('Grow_FarB', 5, False, False), ('Grow_FarC', 6, False, True)):
        m = Model(name); r = random.Random(seed * 7); ph = r.uniform(0, 6.3); hgt = r.uniform(188, 204); S = lambda z: (2.1 * math.sin(z * .055 + ph) * min(1, z / 30), 2.1 * math.cos(z * .055 + ph) * min(1, z / 30)); n = 16 if near else 8
        m.tube([(*S(z), z) for z in np.linspace(6, hgt, n)], [1.15 - .75 * i / n for i in range(n)], 'Plain', (.10, .19, .05), seg=5 if near else 3); m.tube([(0, 0, 8), (0, 0, 226)], .16, 'Plain', (.55, .55, .50), seg=3)
        k = 21 if near else 12; z = 44; a = r.uniform(0, 6)
        for i in range(k): z = 42 + (hgt - 46) * i / (k - 1); a += 2.4 + r.uniform(-.4, .4); s = math.sin(math.pi * min(1, .25 + .75 * i / k)) ** .5; l = (r.uniform(38, 49) if near else r.uniform(46, 58)) * (.45 + .55 * s) * (1 if i < k - 4 else .8 - .13 * (i - k + 4)); leaf(m, z, a, l, r.choice((6, 7)) if i < 2 else r.randrange(6), r.uniform(.8, 1.25), r, 4 if near else 2)
        for j in range(5 if near else 3):       # the trusses; ripe below, green above
            z = 40 + (hgt - 80) * j / (5 if near else 3); a = r.uniform(0, 6.3); c, s = math.cos(a), math.sin(a); q0 = 3.7 if big else 2.1; T_ = [(3 + (8 + 2 * t) * t, z + 8 * t - 13 * t * t) for t in (0, .5, 1, 1.5)]; near and m.tube([(c * x, s * x, h) for x, h in T_], .4, 'Plain', (.12, .20, .06), seg=4); n = (4 if big else 5) if near else 3
            for i in range(n): x, h = 7 + 2.4 * i * (3.7 / 3.7 if big else .7), z - 1.5 - 4.2 * i * (1 if big else .75); e = (1 if i % 2 else -1) * q0 * .75; q = q0 * r.uniform(.8, 1.12); ripe = j + r.random() * 1.6 < (3 if near else 1.9); fruit(m, c * x - s * e, s * x + c * e, h, q, r.choice(RED if ripe else GRN), near)

def beds():
    m = Model('Grow_Beds'); r = random.Random(6)
    for y in ROWS:
        x0 = start(y) - 34; m.sheet(lambda u, v: (x0 + (L - 6 - x0) * u, y - 21 + 42 * v, 11 + 5 * math.sin(math.pi * v) + 1.1 * math.sin(u * 190 + 5 * v) + .9 * math.sin(u * 77 + 9 * v + y)), 60, 5, 'Concrete', SOIL, size=(L - x0, 42))
        for s in (-1, 1):
            q = x0 - 3
            while q < L - 8: e = min(L - 6, q + r.uniform(230, 300)); m.box((q, y + s * 21 - 1.6, 0), (e - .6, y + s * 21 + 1.6, 16 + r.uniform(-1, 1)), 'Pine', tuple(c * r.uniform(.6, .85) for c in PINE), .5, seg=1, along=0); q = e
        m.box((x0 - 4, y - 23, 0), (x0 - .8, y + 23, 16), 'Pine', tuple(.7 * c for c in PINE), .5, along=1); m.tube([(x0, y + 8, 18.4), (L - 10, y + 8, 18.4)], .8, 'Plain', DARK, seg=5)       # the pipe that drips
        x = x0 + 4; m.tube([(x - 2, y - 17, 14), (x - 2, y - 17, 34)], .5, 'Pine', PINE, seg=4); back(m, x - 2.8, y - 23, 28, 12, 7.5, 'tagT' if abs(y) != 222 else 'tagB')

def table():
    """A bench of slats, 210 long along x, 104 deep. Zero: middle on the floor."""
    m = Model('Grow_Table'); r = random.Random(9)
    for i in range(9): y = -51 + 11.6 * i; m.box((-105 + r.uniform(-1, 1), y, 74), (105 + r.uniform(-1, 1), y + 9.2, 76.4), 'Pine', tuple(c * r.uniform(.8, 1.1) for c in PINE), .5, seg=1, along=0)
    for s in (-1, 1): m.box((-105, s * 52 - 1.5, 70), (105, s * 52 + 1.5, 79.5), 'Pine', PINE, .6, seg=1, along=0)
    for x in (-92, 0, 92): m.box((x - 3, -50, 66), (x + 3, 50, 74), 'Pine', PINE, .5, seg=1, along=1); [m.box((x - 3.4, s * 46 - 3.4, 0), (x + 3.4, s * 46 + 3.4, 66), 'Pine', PINE, .6, seg=1, along=2) for s in (-1, 1)]
    for i in range(4): m.box((-96, -40 + 21 * i, 20), (96, -25 + 21 * i, 22.4), 'Pine', tuple(.8 * c for c in PINE), .4, seg=1, along=0)
    [m.box((x - 2.5, -46, 14), (x + 2.5, 46, 20), 'Pine', PINE, .4, seg=1, along=1) for x in (-92, 0, 92)]
def blade(m, p, a, l, k, up=.5, dr=.8, w=1., n=2, cup=0.):
    """One leaf from the point p towards a: rises by up, droops by dr, folded along its middle by cup."""
    c, q = math.cos(a), math.sin(a); u0, v0, u1, v1 = SPOT[k]; J = (-1, 0, 1) if cup else (-1, 1); V = []
    for i in range(n + 1): t = i / n; h = l * (up * t - dr * t * t); d = l * t * (1 - .22 * abs(up - 1.2 * dr) * t); V += [(p[0] + c * d - q * j * w * l / 2, p[1] + q * d + c * j * w * l / 2, p[2] + h + cup * l * abs(j) * math.sin(math.pi * (.15 + .7 * t))) for j in J]
    o = len(J); at = lambda i, j: (u0 + (u1 - u0) * j / (o - 1), v0 + (v1 - v0) * i / n); m.add(V, [[i * o + j, i * o + j + 1, i * o + o + j + 1, i * o + o + j] for i in range(n) for j in range(o - 1)], 'Grow', uv=[[at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)] for i in range(n) for j in range(o - 1)], smooth=True)
def trays():
    for n, (seed, h, full, age) in enumerate(((1, 4.6, .95, (0, 1, 1, 2)), (2, 7.5, .90, (1, 2, 2, 3)), (3, 2.8, .78, (0, 0, 0, 1)))):       # 54 x 28, 5 x 10 cells
        m = Model('Grow_Tray%d' % n); r = random.Random(seed); m.box((-27, -14, 0), (27, 14, .6), 'Plain', DARK, .1); [m.box(a, b, 'Plain', DARK, .3, seg=1) for a, b in (((-27.6, -14.6, 0), (27.6, -13.4, 5)), ((-27.6, 13.4, 0), (27.6, 14.6, 5)), ((-27.6, -14.6, 0), (-26.4, 14.6, 5)), ((26.4, -14.6, 0), (27.6, 14.6, 5)))]; m.sheet(lambda u, v: (-26.6 + 53.2 * u, -13.5 + 27 * v, 4.0 + .5 * abs(math.sin(u * 31.4)) * abs(math.sin(v * 15.7))), 20, 10, 'Concrete', SOIL, size=(54, 28))
        for i in range(10):
            for j in range(5):
                if r.random() > full: continue
                x, y = -24 + 5.33 * i + r.gauss(0, .5), -10.8 + 5.4 * j + r.gauss(0, .5); g = r.choice((.62, .82, 1, 1.22)); z = h * g; old = r.choice(age); down = r.random() < .10; a = r.uniform(0, 6.283); e = z * (.93 if down else abs(r.gauss(0, .12))); X, Y, Z = x + e * math.cos(a), y + e * math.sin(a), 4.3 + (.5 if down else z)      # two narrow seed leaves, then small lobed ones, each at its own height; one in ten has fallen over
                m.tube([(x, y, 4), (X, Y, Z)], .15, 'Plain', (.20, .30, .10) if g > .7 else (.28, .20, .14), seg=3); b = r.uniform(0, 6.283); q = .72 if old else 1
                for s in (0, 1): blade(m, (x + (X - x) * q, y + (Y - y) * q, 4 + (Z - 4) * q), b + s * math.pi + r.gauss(0, .16), r.uniform(1.9, 2.6) * (.8 + .3 * g), 'seed3' if old > 1 and r.random() < .4 else 'seed0', r.uniform(.15, .5) if old < 2 else -.1, .5, n=1)
                for s in range(old): blade(m, (x + (X - x) * (.82 + .09 * s), y + (Y - y) * (.82 + .09 * s), 4 + (Z - 4) * (.82 + .09 * s)), b + 1.4 + s * 2.3 + r.gauss(0, .3), (3.9 - .85 * s) * g * r.uniform(.8, 1.2) * (1.25 if n == 1 else 1), 'seed%d' % (1 if s == old - 1 or r.random() < .3 else 2), r.uniform(.35, .9), r.uniform(.5, 1.1), .92)
    def pot(m, q, h, t=(.36, .13, .07)): m.lathe([[q * .68, 0], [q * .92, h * .78], [q * 1.04, h * .78], [q * 1.06, h], [q * .96, h], [q * .92, h * .86], [.1, h * .86]], 'Plain', t, seg=14, cap=False)
    m = Model('Grow_Basil'); pot(m, 8, 13); r = random.Random(14)       # stems with pairs of round soft leaves, each pair across the one below
    for i in range(6):
        a = i * 1.05 + r.uniform(-.3, .3); d = r.uniform(2, 5) if i else 0; t = r.uniform(.10, .30); hh = r.uniform(11, 17); S = lambda z: (d * math.cos(a) + z * t * math.cos(a), d * math.sin(a) + z * t * math.sin(a), 11 + z); m.tube([S(0), S(hh)], .22, 'Plain', (.14, .24, .07), seg=3); b = r.uniform(0, 3)
        for k in range(4): [blade(m, S(hh * (.34 + .22 * k)), b + k * 1.57 + s * 3.14 + r.gauss(0, .2), (5.6 - .95 * k) * r.uniform(.8, 1.15), 'basil', r.uniform(.3, .6) + .12 * k, r.uniform(.6, .9), cup=.13) for s in (0, 1)]
    m = Model('Grow_Lettuce'); pot(m, 9, 9, (.05, .05, .05)); [blade(m, (.5 * math.cos(k * 2.4), .5 * math.sin(k * 2.4), 8.2 + .12 * k), k * 2.4 + r.gauss(0, .15), (14 - .45 * k) * r.uniform(.9, 1.1), 'lettuce', .45 + .085 * k, .62 + .02 * k, n=3, cup=.12) for k in range(17)]
    m = Model('Grow_Pots'); [(m.at((i % 2 * .4, 0, 3.0 * i)), pot(m, 7.4, 11, (.34, .125, .07))) for i in range(7)]; m.at((13, 8, 7.8), (0, 96, 30)); [(m.at((13 + 3 * i, 8 + 1.7 * i, 7.8), (0, 90, 30)), pot(m, 7.4, 11, (.30, .11, .06))) for i in range(3)]; m.at()

# ---------------------------------------------------------------- lamps, heater, hoses
def lamps():
    for name, glow in (('Grow_Lamp', 'GrowWhite'), ('Grow_LampOld', 'GrowMagenta')): m = Model(name); m.extrude([(-9, 0), (-6, 5), (6, 5), (9, 0), (7.6, 0), (5, 3.6), (-5, 3.6), (-7.6, 0)], 0, -62, 62, 'Enamel', (.60, .62, .62)); m.box((-60, -4.4, 1.6), (60, 4.4, 3.4), glow, bevel=0); [m.tube([(x, 0, 5), (x, 0, 34)], .3, 'Steel', (.5, .5, .5), seg=4) for x in (-46, 46)]; m.box((-14, -4, 5), (14, 4, 10), 'Enamel', (.4, .42, .42), .5, seg=1); m.tube(curve([(14, 0, 8), (24, 1, 12), (34, 2, 34)], 3), .4, 'Plain', DARK, seg=5)
    m = Model('Grow_LampOff'); m.extrude([(-9, 0), (-6, 5), (6, 5), (9, 0), (7.6, 0), (5, 3.6), (-5, 3.6), (-7.6, 0)], 0, -62, 62, 'Enamel', (.60, .62, .62)); m.box((-60, -4.4, 1.6), (60, 4.4, 3.4), 'Plain', (.26, .12, .20), .2, seg=1); [m.tube([(x, 0, 5), (x, 0, 34)], .3, 'Steel', (.5, .5, .5), seg=4) for x in (-46, 46)]
    m = Model('Grow_Tube'); m.box((-64, -7, 2.4), (64, 7, 5.4), 'Enamel', (.62, .66, .62), .8, seg=2); [m.tube([(-60, y, 0), (60, y, 0)], 1.6, 'GrowGreen', seg=8) for y in (-4, 4)]; [m.box((x - 1.6, -6, -2), (x + 1.6, 6, 3), 'Plain', WHITE, .4, seg=1) for x in (-61.5, 61.5)]; [m.tube([(x, 0, 5), (x, 0, 90)], .25, 'Steel', (.5, .5, .5), seg=4) for x in (-50, 50)]
    # the heater: an orange drum on wheels that blows into a duct; it looks to +x
    h = Model('Grow_Heater'); O_ = (.50, .17, .05); h.M = Matrix.Translation((0, 0, 48)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'); h.lathe([[17, -52], [19, -50], [19, 40], [17, 44], [15.6, 44], [15, 30]], 'Enamel', O_, seg=28, cap=False); h.lathe([[14.4, -44], [14.4, 36]], 'Steel', (.3, .28, .26), seg=22, cap=False); h.lathe([[.1, 24], [13.6, 24]], 'GrowFire', seg=22, cap=False); [h.tube([(q * math.cos(t), q * math.sin(t), 41) for t in np.linspace(0, 6.283, 21)[:-1]], .4, 'Steel', (.4, .38, .36), seg=4, closed=True) for q in (5, 10, 15)]; [h.tube([(-15.4 * math.cos(t), -15.4 * math.sin(t), 41), (15.4 * math.cos(t), 15.4 * math.sin(t), 41)], .4, 'Steel', (.4, .38, .36), seg=4) for t in (0, 1.05, 2.1)]; h.lathe([[.1, -50], [17, -50]], 'Plain', DARK, seg=22, cap=False); h.at()
    h.box((-44, -18, 12), (30, 18, 28), 'Enamel', (.22, .23, .23), 2, seg=2); h.lathe([[3, 0], [3, 2.4], [.1, 2.6]], 'Plain', DARK, seg=12) if h.at((-30, 0, 28)) else 0; h.at(); side(h, 1, -8, 43, 32, 10.6, 'heater', -19.3); [h.box((x - 1.4, s * 14 - 1, 26), (x + 1.4, s * 14 + 1, 36), 'Steel', (.3, .3, .3), .2) for x in (-30, 22) for s in (-1, 1)]
    for s in (-1, 1): h.M = Matrix.Translation((-32, s * 22, 13)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); h.lathe([[8, -2.6], [12, -2.6], [13, -1.4], [13, 1.4], [12, 2.6], [8, 2.6]], 'Plain', DARK, seg=20); h.lathe([[.1, -1.6], [8, -1.4], [8, 1.4], [.1, 1.6]], 'Enamel', (.5, .5, .48), seg=16); h.at(); h.tube(curve([(-50, s * 12, 44), (-64, s * 12, 60), (-74, s * 12, 74)], 3), 1.3, 'Steel', (.35, .35, .34), seg=7); h.tube([(26, s * 13, 14), (27, s * 13, 0)], 1.5, 'Steel', (.35, .35, .34), seg=7)
    h.tube([(-74, -12, 74), (-74, 12, 74)], 1.7, 'Plain', DARK, seg=8)
    d = Model('Grow_Duct')       # from the heater up, then along the row on wires; a soft tube with holes that breathes
    A = curve([(516, 254, 48), (548, 254, 50), (580, 258, 74), (596, 268, 122), (606, 276, 176), (636, 279, 216), (690, 278, 238), (760, 277, 246)], 7); d.tube(A, [15.6 + 1.0 * (i % 2) for i in range(len(A))], 'Steel', (.62, .62, .62), seg=14); B = [(760 + 30 * i, 277, 246 - 4.5 * abs(math.sin(i * math.pi / 4))) for i in range(40)]; d.tube(B, [16.4 + .8 * math.sin(i * 1.9) for i in range(len(B))], 'Plain', (.52, .54, .52), seg=12); [d.tube([(x, 277, 246), (x, 277, top(277))], .3, 'Steel', (.5, .5, .5), seg=4) for x in range(760, 1930, 120)]; [d.tube([(x + 1.0, 277 + 16.8 * math.cos(t), 246 + 16.8 * math.sin(t)) for t in np.linspace(0, 6.283, 13)[:-1]], .5, 'Steel', (.5, .5, .5), seg=4, closed=True) for x in range(760, 1930, 120)]

def things():
    c = Model('Grow_Can'); c.lathe([[13.4, 0], [14, .6], [13.6, 1.4], [13.6, 27], [14, 27.6], [13.6, 28.2], [12.8, 28], [12.8, 4], [.1, 3.6]], 'Steel', ZINC, seg=26, cap=False); c.lathe([[.1, 17], [12.8, 17]], 'Glass', seg=20, cap=False); c.tube(curve([(12, 0, 5), (22, 0, 13), (33, 0, 27), (42, 0, 36)], 4), [2.6, 2.5, 2.4, 2.3, 2.2, 2.1, 2.0, 1.9, 1.8, 1.7, 1.6, 1.5, 1.5], 'Steel', ZINC, seg=10); c.at((43, 0, 37), (0, 42, 0)); c.lathe([[1.5, 0], [6, 5], [6.2, 5.8], [.1, 6.6]], 'Chrome', (.60, .44, .20), seg=18, cap=False); c.at(); c.tube(curve([(-13.4, 0, 8), (-23, 0, 16), (-20, 0, 30), (-6, 0, 37), (8, 0, 34), (12, 0, 28)], 5), 1, 'Steel', ZINC, seg=8); c.tube([(8, 0, 22), (30, 0, 25)], .6, 'Steel', ZINC, seg=5)
    b = Model('Grow_Bucket'); b.lathe([[10.6, 0], [11, .4], [14.4, 27], [15, 27.6], [14.4, 28], [13.9, 27], [10.4, 1.2], [.1, 1.2]], 'Steel', ZINC, seg=26, cap=False); b.lathe([[.1, 19], [13, 19]], 'Glass', seg=20, cap=False); b.lathe([[.1, 18.8], [13, 18.8]], 'Plain', (.02, .03, .03), seg=20, cap=False); b.tube(curve([(0, -14.8, 26), (9, -15, 30), (15.6, 0, 33), (9, 15, 30), (0, 14.8, 26)], 4), .4, 'Steel', (.4, .4, .4), seg=5)
    k = Model('Grow_Crate'); r = random.Random(4)       # very red
    for s in (-1, 1):
        for i in range(3): k.box((-25, s * 17 - .7, 2 + 8.6 * i), (25, s * 17 + .7, 9.4 + 8.6 * i), 'Pine', tuple(q * r.uniform(1.1, 1.4) for q in PINE), .3, seg=1, along=0); k.box((s * 25 - .7, -16.4, 2 + 8.6 * i), (s * 25 + .7, 16.4, 9.4 + 8.6 * i), 'Pine', tuple(q * r.uniform(1.1, 1.4) for q in PINE), .3, seg=1, along=1)
        [k.box((e * 23 - 1.4, s * 15 - 1.4, 0), (e * 23 + 1.4, s * 15 + 1.4, 27), 'Pine', PINE, .3, seg=1, along=2) for e in (-1, 1)]
    k.box((-24, -16, 1), (24, 16, 2), 'Pine', PINE, 0); back(k, -26, -14, 11, 28, 7, 'crate'); k.box((-23, -15, 14), (23, 15, 16), 'Plain', (.10, .012, .008), 0)
    for i in range(6):
        for j in range(4): x, y = -19.4 + 7.8 * i + r.gauss(0, .5), -11.4 + 7.6 * j + r.gauss(0, .5); fruit(k, x, y, 20.4 + r.uniform(-.8, 1.4), r.uniform(3.6, 4.3), r.choice(((.55, .02, .012), (.60, .05, .012), (.45, .015, .01))), True)
    [fruit(k, r.uniform(-15, 15), r.uniform(-8, 8), 26.4, 4, (.56, .03, .012), True) for _ in range(6)]
    for i, (a, dn) in enumerate(((0, 0), (1, 1.6))):      # sacks of soil; somebody could sleep on them
        s = Model('Grow_Sack%d' % i)
        def sk(u, v): t = 6.2832 * u; p = math.pi * v; q = math.sin(p) ** .42; x, y = 39 * q * np.sign(math.cos(t)) * abs(math.cos(t)) ** .55, 25 * q * np.sign(math.sin(t)) * abs(math.sin(t)) ** .55; return (x, y, max(0, 8.4 - 8.2 * np.sign(math.cos(p)) * abs(math.cos(p)) ** .8 + (.9 * math.sin(.24 * x + a) * math.sin(.3 * y) - dn * math.exp(-(x / 16) ** 2 - (y / 14) ** 2)) * (p > 1.6)))
        s.sheet(sk, 34, 16, 'Plain', (.12, .17, .09), size=(130, 50)); u0, v0, u1, v1 = SPOT['soil']; N = 8; G_ = [(lambda x, y: (x, y, 17.1 + .9 * math.sin(.24 * x + a) * math.sin(.3 * y) - dn * math.exp(-(x / 16) ** 2 - (y / 14) ** 2) - 1.6 * (abs(x) / 30) ** 4 - 1.6 * (abs(y) / 19) ** 4))(-28 + 56 * i / N, -17 + 34 * j / N) for j in range(N + 1) for i in range(N + 1)]; s.add(G_, [[j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9] for j in range(N) for i in range(N)], 'Grow', uv=[[(u0 + (u1 - u0) * (i + p) / N, v0 + (v1 - v0) * (j + q) / N) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(N) for i in range(N)], smooth=True)
    f = Model('Grow_Fork'); f.tube([(0, 0, 26), (0, 0, 118)], 1.7, 'Pine', PINE, seg=8); f.tube(curve([(0, -6, 128), (0, -5, 119), (0, 0, 117), (0, 5, 119), (0, 6, 128)], 3), 1.2, 'Pine', PINE, seg=7); f.tube([(0, -7, 128), (0, 7, 128)], 1.5, 'Pine', PINE, seg=8); f.tube([(0, -10, 28), (0, 10, 28)], 1.2, 'Steel', (.4, .4, .38), seg=7); [f.tube([(0, y, 28), (1, y, 12), (0, y, -4)], [.9, .8, .3], 'Steel', (.4, .4, .38), seg=6) for y in (-9.6, -3.2, 3.2, 9.6)]      # stuck in a bed, where she stopped
    y = Model('Grow_Yellow'); GP(y, [(0, -5, 0), (0, 5, 0), (0, 5, 16), (0, -5, 16)], 'yellow'); y.tube([(0, 0, 16), (0, 0, 40)], .1, 'Steel', (.5, .5, .5), seg=3)
    h = Model('Grow_Hose'); q = random.Random(2); P = []
    for i in range(130): t = i * .24; q_ = 27 - 5 * math.sin(i * .05) + 1.5 * math.sin(i * .9); P.append((q_ * math.cos(t), q_ * math.sin(t), 1.5 + 2.6 * (i // 26) * .8 + .5 * math.sin(i)))
    P += [(P[-1][0] + 9 * j, P[-1][1] - 6 * j - .5 * j * j, 1.5) for j in range(1, 14)]; h.tube(P, 1.4, 'Plain', HOSE, seg=6); h.tube([P[-1], (P[-1][0] + 5, P[-1][1] - 7, 1.7)], [1.6, 1.1], 'Chrome', (.6, .44, .2), seg=8)

# ---------------------------------------------------------------- where she sleeps
def nest():
    b = Model('Grow_Cot'); cot(b, (.17, .20, .14)); r = random.Random(8)
    def q(u, v): x, y = -30 + 118 * u, -40 + 80 * v; e = max(0, abs(y) - 34); f = 3.4 * math.exp(-((u - .07) / .05) ** 2) + 2 * abs(math.sin(.06 * x + .10 * y + 1)) ** 3 + 1.2 * math.sin(.15 * x - .07 * y) + 5 * math.exp(-((x - 20) / 24) ** 2 - ((y + 4) / 18) ** 2); return (x, max(-37.4, min(37.4, y)) + (2 * math.sin(.2 * x) if e else 0), 46 + max(0, f) - 2.6 * e * (1 + .25 * math.sin(.11 * x)))
    cloth(b, q, 48, 34, 'Wool', (.34, .30, .20), (118, 86), .5); shade(b, 0, lambda x, y, z: 1)
    def pl(u, v): a = 6.2832 * u; t = math.pi * v; k = math.sin(t) ** .55; x, y = 17 * k * abs(math.cos(a)) ** .7 * np.sign(math.cos(a)), 26 * k * abs(math.sin(a)) ** .7 * np.sign(math.sin(a)); return (x - 74, y, 51 - 5.6 * math.cos(t) - 3 * math.exp(-((x / 9) ** 2 + (y / 11) ** 2)) * (t > 1.57))
    b.sheet(pl, 22, 10, 'Canvas', (.62, .58, .52), size=(80, 36))
    # a crate for a table: a lamp, a cup, a roll of cotton, an alarm clock
    c = Model('Grow_Box'); [c.box((-22, y, 0), (22, y + 1.6, 34), 'Pine', PINE, .3, seg=1, along=0) for y in (-17, 15.4)]; c.box((20.4, -17, 0), (22, 17, 34), 'Pine', PINE, .3, along=1); [c.box((-22, -17 + 11.6 * i, 34), (22, -6.4 + 11.6 * i, 35.6), 'Pine', tuple(q * r.uniform(.8, 1.15) for q in PINE), .3, seg=1, along=0) for i in range(3)]; c.box((-22, -17, .2), (22, 17, 1.6), 'Pine', PINE, .2)
    c.at((-9, 11, 35.6)); c.lathe([[3.4, 0], [3.7, .4], [3.9, 8], [3.6, 8], [3.4, 1], [.1, .9]], 'Enamel', (.60, .62, .60), seg=18, cap=False); c.lathe([[.1, 5], [3.4, 5]], 'Plain', (.10, .05, .02), seg=14, cap=False); c.at((9, -9, 35.6)); c.lathe([[5.6, 0], [5.8, .5], [5.6, 11], [.1, 11.4]], 'Wool', COTTON, seg=18, cap=False); c.lathe([[5.95, .5], [5.95, 7]], 'Plain', (.20, .28, .52), seg=18, cap=False); c.at((-10, -10, 41), (0, -90, 0)); c.lathe([[5, -3], [5.6, -2.4], [5.6, 2.4], [5, 3], [.1, 3]], 'Plain', (.46, .10, .07), seg=20); c.lathe([[4.7, 3.1], [.1, 3.1]], 'Plain', WHITE, seg=18, cap=False); c.at((-13.3, -10, 41)); [c.tube([(0, 0, 0), (0, a, b_)], .22, 'Plain', DARK, seg=4) for a, b_ in ((2.2, 1.6), (-.6, 3.8))]; c.at(); [c.tube([(-9, -13.6 + 7 * i, 37), (-9.4, -14.4 + 8.6 * i, 35.6)], .5, 'Steel', seg=5) for i in range(2)]
    # below it the chimes, taken down and bound so that they cannot touch: those of hardware.py, half as big again
    keep = dict(MODELS); hardware.chimes(); w = MODELS['Store_Chime2']; [MODELS.pop(k) for k in list(MODELS) if k not in keep]; w.name = 'Grow_Chimes'; MODELS['Grow_Chimes'] = w; [setattr(v, 'co', v.co * 1.42) for v in w.bm.verts]; P_ = {v for f in w.bm.faces if w.mats[f.material_index] in ('Wood', 'Pine') for v in f.verts if 4 < v.co.y < 16}; [setattr(v, 'co', v.co + Vector((0, 5, 0))) for v in P_]      # the striker clear of the tubes; these bare metal, or they look like candles beside the lantern; the cloth grey
    'Steel' in w.mats or w.mats.append('Steel'); tin = w.mats.index('Steel')
    for f in w.bm.faces:
        if w.mats[f.material_index] == 'Canvas':
            for l in f.loops: c_ = l[w.col]; l[w.col] = (.30, .32, .35, 1) if c_[2] > .33 else c_
        elif w.mats[f.material_index] == 'Enamel':
            f.material_index = tin
            for l in f.loops: l[w.col] = (.86, .90, .95, 1)
    # what is pinned to the posts by her bed
    p = Model('Grow_Notes'); y = -W + 1.4; p.box((624, y - 7, 158), (662, y - 6.4, 198), 'Pine', PINE, .1); side(p, -1, 643, 159, 36, 37.6, 'notes', y - 6.2); p.box((711, y - 7, 163), (723, y - 6, 193), 'Plain', (.7, .69, .62), .2); side(p, -1, 717, 163.6, 11.4, 28.8, 'therm', y - 5.8); side(p, -1, 748, 170, 32, 9.4, 'days', y - 6.0); p.box((731, y - 6.6, 169.4), (765, y - 6.2, 180), 'Pine', PINE, .1)

def snow():
    """It lies against the glass outside, higher towards the sea; on the roof only at the eaves, the rest has melted and gone."""
    m = Model('Grow_Snow'); n3 = lambda x, k: .5 + .25 * math.sin(x * .0057 + k) + .15 * math.sin(x * .0131 + 2.1 * k) + .10 * math.sin(x * .031 + k * 5)
    for s in (-1, 1): hh = lambda x: (112 if s < 0 else 84) + 74 * n3(x, 2 + s); m.sheet(lambda u, v: (lambda x: (x, s * (GY + 1.6 + (230 * v ** 1.5)), -14 + (hh(x) + 14) * (1 - v) ** 1.6 * (1 if v else 1) + 2 * math.sin(x * .05 + 9 * v)))(-120 + (L + 240) * u), 110, 12, 'Snow', size=(L + 240, 260))
    for a, b, k in ((-GY - 100, -100, 1), (100, GY + 100, 4)): m.sheet(lambda u, v: (-9.4 - 190 * v ** 1.4, a + (b - a) * u, -14 + (70 + 60 * n3(a + (b - a) * u, k)) * (1 - v) ** 1.6 * min(1, (abs(a + (b - a) * u) - 92) / 60 + .15)), 24, 10, 'Snow', size=(b - a, 200))
    m.sheet(lambda u, v: (L + 9.4 + 200 * v ** 1.4, -GY - 100 + (2 * GY + 200) * u, -14 + (90 + 90 * n3(u * 900, 7)) * (1 - v) ** 1.6), 24, 10, 'Snow', size=(1000, 200))
    for s in (-1, 1): m.sheet(lambda u, v: (lambda x, y: (x, y, top(y) + 1.6 + (13 * max(0, math.sin(math.pi * v)) ** .6 if 0 < v < 1 else 0)))(-14 + (L + 28) * u, s * (GY + 8) * (1 - v * (.10 + .34 * n3(-14 + (L + 28) * u, 9 + 3 * s)))), 100, 6, 'Snow', size=(L, 150))

def onfloor():
    r = random.Random(12); blown('Grow_Blown', -56, 56, 96, x0=2, seed=15, high=.75); d = Model('Grow_Dirt')
    for i, (x, y, w, k, q) in enumerate(((190, 20, 220, 'dirtA', 20), (430, -40, 200, 'dirtB', 80), (640, 0, 210, 'dirtA', 150), (860, 10, 200, 'dirtB', 10), (1100, 0, 220, 'dirtA', 60), (700, -250, 200, 'dirtB', 110), (330, 160, 180, 'dirtA', 200))): lying(d, x, y, .12 + .02 * i, w, w, k, q)
    for i, (x, y, k) in enumerate(((600, 40, 'litter'), (760, -30, 'litter'), (940, 30, 'litter'), (1180, -20, 'litter'), (560, -130, 'fallen'), (820, -90, 'fallen'), (450, 210, 'fallen'), (300, -190, 'fallen'), (1040, 34, 'fallen'))): lying(d, x, y, .34 + .012 * i, 84 if k == 'litter' else 60, 40, k, r.uniform(0, 360))
    steps(d, 'Grow', SPOT['step'], [(110, 0), (240, 20), (380, -30), (520, -120), (640, -200)], r, gap=72, z=.46, size=(11, 28))
    w = Model('Grow_Puddle')
    for x, y, a, b, sd in ((420, 60, 44, 26, 1), (700, 20, 30, 20, 2), (560, -30, 20, 13, 3), (930, -20, 38, 22, 5), (250, -190, 34, 18, 6)):
        k = [random.Random(sd).uniform(0, 6.3) + i for i in range(3)]; N = 40; O = lambda g, z: [(x + (a + g) * math.cos(t) * (1 + .18 * math.sin(3 * t + k[0]) + .1 * math.sin(5 * t + k[1])), y + (b + g) * math.sin(t) * (1 + .18 * math.sin(2 * t + k[2]) + .1 * math.sin(4 * t + k[1])), z) for t in np.linspace(0, 6.2832, N + 1)[:-1]]; w.add(O(-1.6, .56), [list(range(N))], 'Glass'); n0 = len(w.bm.faces); G_ = (5, 3.2, 1.4, 0, -2.5); w.add([p for g in G_ for p in O(g, .29)], [[i * N + j, i * N + (j + 1) % N, i * N + N + (j + 1) % N, i * N + N + j] for i in range(4) for j in range(N)] + [list(range(4 * N, 5 * N))], 'Concrete', shift=(14 / 240, W / 240), smooth=True)
        w.bm.faces.ensure_lookup_table(); K = (1, .72, .40, .20, .13)      # damp: from the floor's own colour to nearly black over five centimetres, the water on top of it like a mirror
        for f in w.bm.faces[n0:]:
            for l in f.loops: q = l.vert.co; e = K[min(range(5), key=lambda i: min(abs(q.x - p[0]) + abs(q.y - p[1]) for p in O(G_[i], 0)))]; l[w.col] = (*(c * e * (.50 + .5 * min(1, abs(abs(q.y) - W) / 120)) * (.72 if abs(q.y) > 70 and q.x > 560 else 1) for c in (.80, .74, .66)), 1)

def build():
    r = random.Random(30); shell(); glass(); cotton(); doors(); plants(); beds(); table(); trays(); lamps(); things(); nest(); snow(); onfloor(); lantern('Grow_Lantern', 'GrowFlame', (.12, .10, .05))
    for n in ('Shell', 'Iron', 'Glass', 'Fog', 'Drops', 'Patches', 'Cotton', 'Beds', 'Snow', 'Blown', 'Dirt', 'Puddle', 'Duct', 'Notes'): place('Grow_' + n)
    place('Grow_DoorL', (-7, -59.6, 0), 0, 'front_door'); place('Grow_DoorR', (-7, 59.6, 0), 0, 'front_door2')
    for y in ROWS:
        x = start(y); i = 0
        while x < L - 30: near = x < 1010; place('Grow_' + ('Plant' if near else 'Far') + 'ABC'[(i + abs(int(y)) // 100) % 3], (x + r.uniform(-4, 4), y + r.uniform(-3, 3), 7), round(r.uniform(0, 360))); x += (47 if near else 54) + r.uniform(-4, 6); i += 1
    for y in (-222, -112, 112, 222):
        for j, x in enumerate(range(start(y) + 40, L - 60, 190)): place('Grow_Lamp' + ('Old' if (y, j) in ((-222, 4), (112, 5)) else 'Off' if (j + abs(y) // 100) % 5 == 3 else ''), (x, y, 231), 0)
    for s in (-1, 1):
        for i in range(2): place('Grow_Table', (128 + 214 * i, s * 336, 0), 0 if s < 0 else 180); place('Grow_Tube', (128 + 214 * i, s * 336, 150), 0, 'green%d%s' % (i + 1, 'a' if s < 0 else 'b'))
        k = 0
        for i in range(7):
            for j in range(3):
                x, y = 52 + 60 * i, s * (304 + 32 * j); u = r.random(); k += 1
                if s > 0 and i in (3, 4) and j < 2: continue
                if u < .74: place('Grow_Tray%d' % (k * 7 % 3), (x, y, 76.5), 90 * 2 * r.randrange(2) + r.uniform(-3, 3))
                elif u < .9: [place('Grow_' + r.choice(('Basil', 'Lettuce')), (x + e * 15, y, 76.5), r.uniform(0, 360)) for e in (-1, 1)]
    for x, y in ((236, 300), (262, 322), (290, 296), (300, 330)): place('Grow_Basil', (x, y, 76.5), x * 7 % 360)
    place('Grow_Pots', (330, 304, 0 + 76.5), 40); place('Grow_Pots', (90, -330, 22.4), 10); place('Grow_Pots', (180, -340, 22.4), 100); place('Grow_Bucket', (210, 330, 22.4), 0)
    for x, y, z, a, k in ((512, 180, 0, 84, 0), (516, 176, 16.6, 95, 1), (590, 150, 0, 12, 1), (516, -296, 0, 92, 0)): place('Grow_Sack%d' % k, (x, y, z), a)
    place('Grow_Crate', (596, -96, 0), 24, 'tomatoes'); place('Grow_Crate', (396, 330, 76.5), 182); place('Grow_Can', (452, 116, 0), 215, 'watering_can'); place('Grow_Bucket', (470, -200, 0), 30); place('Grow_Heater', (470, 254, 0), 0, 'heater'); place('Grow_Fork', (862, -112, 14), 80, 'fork'); place('Grow_Hose', (300, -236, 0), 60)
    place('Grow_Cot', (722, -322, 0), 0, 'camp_bed'); place('Grow_Box', (690, -244, 0), 176, 'bedside'); place('Grow_Lantern', (700, -238, 35.6), 30, 'lantern'); place('Grow_Chimes', (786, -262, .15), -62, 'chimes')
    for i, (x, y) in enumerate(((680, 112), (730, 222), (930, -112), (990, 112), (960, -222), (1240, 112), (1190, -112))): place('Grow_Yellow', (x, y - 20 * (1 if y > 0 else -1), 168), i * 23 % 60 - 30 + (180 if i % 2 else 0))
    fewer({'Canvas': 'Wool', 'Knit': 'Wool', 'Wood': 'Pine'})

GROW, GREEN, WARM, COLD = (.60, 1, .52), (.42, 1, .46), (1, .60, .28), (.36, .52, 1)      # the light at x -190 is what falls out through the glass onto the snow
GAME_LIGHTS = [light((900, 150, 232), 85, 900, GROW, .7, True, to=(900, 60, 0), cone=72), light((1100, -150, 232), 85, 900, GROW, .7, True, to=(1040, -40, 0), cone=72), light((-190, 0, 250), 44, 1000, GREEN, .5), light((720, 60, 222), 20, 620, GROW, .3), light((230, -300, 142), 28, 620, GREEN, .4), light((230, 300, 142), 28, 620, GREEN, .4), light((400, 10, 206), 15, 460, (.84, 1, .78), .05),
               light((700, -234, 60), 13, 360, WARM, .3, True, flicker=.12), light((600, 20, 170), 9, 420, (1, .84, .66), .05)]
STAGE = {'on': True, 'origin': [0, 790000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .8], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [270, 50],
         'spots': [{'at': p} for p in ([350, -94], [130, -50], [150, 34], [200, 150], [334, 142], [240, -150], [96, 116], [116, -150])],
         'shots': [{'from': [44, -236, 160], 'look': [1000, 50, 150], 'fov': 68}, {'from': [596, -130, 142], 'look': [742, -384, 58], 'fov': 68}, {'from': [540, -40, 152], 'look': [130, 66, 146], 'fov': 62}, {'from': [1010, 4, 152], 'look': [100, 0, 134], 'fov': 46}],
         'trees': {'seed': 91, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 5600, 3600], 'keep': [[-914, -1314, 2914, 1314]], 'clear': []}, 'dry': [[-14, -410, -20, 2014, 410, 480]], 'sound': {'wind': .15}}
EXTRA = [((440, -150), 160, None)]
SHOTS = {'near_plant': ((590, 20, 140), (700, 112, 118), 60, .3), 'near_tray': ((200, -230, 130), (190, -330, 80), 60, .3), 'outside': ((-1100, -900, 260), (300, 0, 200), 60, .5), 'near_chimes': ((760, -190, 90), (790, -266, 6), 56, .7), 'near_heater': ((420, 110, 130), (520, 260, 70), 66, .4), 'near_glass': ((640, -300, 170), (640, -407, 150), 70, .7), 'near_door': ((260, 0, 150), (0, 0, 120), 60, .6), 'near_crate': ((520, -40, 110), (596, -100, 16), 56, .5), 'roof': ((300, 0, 130), (900, 0, 330), 80, .7), 'aisle': ((900, 0, 150), (1900, 0, 150), 60, .3)}
run(globals())
