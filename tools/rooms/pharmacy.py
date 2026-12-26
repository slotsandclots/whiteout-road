"""Hollin & Daughter, the pharmacy (stop s_pharmacy). x 0 (street) to 1000 (back wall), y -340 to 340, 300 high.
The front has been looted; the steel door of the dispensary, at the back on the left, has held. A torch was left burning in front of it.
python pharmacy.py look cam0,cam1     The shelves, packs, bottles and the cooler here are also used by gas_shop.py."""
from contextlib import contextmanager
from stopkit import *
from pharmacy_signs import SPOT, TALL, WIDE, LABEL
NAME, EVENTS = 'pharmacy', ['s_pharmacy']
L, W, H, T = 1000, 340, 300, 14
OUT = (-T, -W - T, L + 150, W + T)
DOOR, WIN, STEEL = (-240, -140), (-60, 260, 60, 235), (-260, -160)
GLOWS = {'PharmNeon': ((.06, 1.0, .28), 13.0), 'PharmTorch': ((1.0, .80, .52), 40.0), 'PharmEmergency': ((1.0, .66, .34), 16.0), 'PharmLed': ((1.0, .08, .04), 5.0)}
DARK, WHITE, CREAM, GREY, GREEN = (.022, .022, .024), (.78, .77, .72), (.62, .59, .48), (.30, .31, .31), (.035, .15, .085)
lin = lambda a, b, t: a + (b - a) * t

# ---------------------------------------------------------------- tools, also for the gas shop
@contextmanager
def put(m, at=(0, 0, 0), rot=(0, 0, 0)):
    """What is built inside stands at `at`, turned by rot, measured from where the model already is."""
    old = m.M; m.M = old @ Matrix.Translation(at) @ R(rot).to_4x4()
    try: yield m
    finally: m.M = old

def pack(m, mat, rect, w, h, d):
    """A printed box. Zero is the middle of its bottom; its face looks to +x. The sides have the plain colour of its rim."""
    a, b = d / 2, w / 2; u, v = rect[:2]; e = (u + .0012, v + .0012, u + .0022, v + .0022)
    for q, c in (((a, b, 0), (a, -b, 0), (a, -b, h), (a, b, h)), rect), (((-a, -b, 0), (-a, b, 0), (-a, b, h), (-a, -b, h)), rect), (((-a, b, 0), (a, b, 0), (a, b, h), (-a, b, h)), e), (((a, -b, 0), (-a, -b, 0), (-a, -b, h), (a, -b, h)), e), (((a, b, h), (a, -b, h), (-a, -b, h), (-a, b, h)), e), (((-a, b, 0), (-a, -b, 0), (a, -b, 0), (a, b, 0)), e): m.card(q, mat, c)

def bottle(m, r, h, tint, cap, mat, rect, neck=.42, body='Plain', seg=12, wide=2.0):
    """A bottle with a cap; its label looks to +x. neck: how thin it gets, wide: how far round the label goes (radians)."""
    m.lathe([[r * .9, 0], [r, r * .15], [r, h * .68], [r * .86, h * .76], [r * neck, h * .86], [r * neck, h * .90]], body, tint, seg, cap=False); m.lathe([[r * neck * 1.25, h * .88], [r * neck * 1.25, h], [.1, h]], 'Plain', cap, seg, cap=False)
    u0, v0, u1, v1 = rect; n = 6; q = r + .06; P = [(q * math.cos(t), -q * math.sin(t), z) for t in np.linspace(-wide / 2, wide / 2, n + 1) for z in (h * .16, h * .62)]
    m.add(P, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], mat, uv=[[(lin(u0, u1, a / n), b) for a, b in ((i, v0), (i + 1, v0), (i + 1, v1), (i, v1))] for i in range(n)], smooth=True)

class Good:
    """Something to sell: how wide, deep and high it is, and how it is made (zero at the bottom, looking to +x)."""
    def __init__(self, w, d, h, make): self.w, self.d, self.h, self.make = w, d, h, make
def boxed(mat, rect, w, h, d): return Good(w, d, h, lambda m: pack(m, mat, rect, w, h, d))
def bottled(mat, rect, r, h, tint, cap, **k): return Good(2 * r, 2 * r, h, lambda m: bottle(m, r, h, tint, cap, mat, rect, **k))

def flat(m, g, at, yaw, roll=0):
    """A good that has fallen on its back (or, with roll 90, on its side)."""
    with put(m, (at[0], at[1], at[2] + g.d / 2 + .08), (0, -90, yaw)), put(m, (0, 0, -g.h / 2)): g.make(m)

def fill(m, r, x0, x1, depth, z, goods, full=1.0, s=-1, room=30, mess=1.0, run=(2, 4), back=0, rows=3):
    """Rows of goods on a shelf that looks to s*y and is depth deep, x0 to x1. full: how much of it is still there. back: they have slid that far from the edge. rows: how many stand behind one another when nothing is missing."""
    x = x0 + 1.5; goods = [g for g in goods if g.h < room - 2]
    while goods:
        g = r.choice(goods); n = r.randint(*run)
        for _ in range(n):
            if x + g.w > x1 - 1: break
            deep = max(1, int((depth - 4) / (g.d + .4))); keep = deep if r.random() < full ** .7 else 0; keep = min(keep, max(0, round(deep * min(1, full + r.uniform(-.4, .3)))))
            for k in range(deep - keep, deep) if mess else range(min(deep, rows)):       # people take from the front
                y = s * (depth - 2.2 - g.d / 2 - back - k * (g.d + .4)) + r.uniform(-.5, .5) * mess
                if mess and r.random() < .05 * mess and g.w > g.d * 1.3 and g.h < 1.4 * g.w: continue
                with put(m, (x + g.w / 2 + r.uniform(-.25, .25) * mess, y, z + .06), (0, 0, 90 * s + r.gauss(0, 5) * mess)): g.make(m)
            x += g.w + r.uniform(.2, .7) * (1 + mess)
        x += r.uniform(.3, 1.2) + (r.uniform(4, 22) if full < .7 and r.random() < .5 else 0)
        if x > x1 - 5: break

def bay(m, L, s=-1, depth=38, zs=(16, 50, 82, 112), top=137, mat='Pharm', prices=None, tint=CREAM, edge=GREEN, drop=None, r=None):
    """One side of a shop shelf: feet, perforated back, shelves on brackets with a price rail. It looks to s*y from its back at y = 0. drop: a shelf that has come off at one end."""
    r = r or random.Random(3); a = L / 2; n = max(1, round(L / 120)); yb = lambda p, q: (min(s * p, s * q), max(s * p, s * q)); Y = lambda p: s * p
    B = lambda x0, x1, p, q, z0, z1, ma, t, b=.3, **k: m.box((x0, yb(p, q)[0], z0), (x1, yb(p, q)[1], z1), ma, t, b, **k)
    B(-a, a, .2, 1.6, 10, top - 1, 'Enamel', tint, 0, shift=(.1, .2))
    for i in range(n * 2 + 1): x = lin(-a + 1.7, a - 1.7, i / (2 * n)); B(x - 1.5, x + 1.5, .3, 3.2, 1, top, 'Enamel', tuple(c * .8 for c in tint), .25) if i % 2 == 0 else None
    for z in np.arange(24, top - 6, 7.5): B(-a + 3, a - 3, 1.5, 1.75, z, z + .7, 'Plain', DARK, 0)       # rows of slots
    B(-a, a, .3, 3.4, top - 1, top + 1.2, 'Enamel', tuple(c * .8 for c in tint), .4)
    B(-a + .5, a - .5, 2, depth + 2, 3, 13, 'Plain', DARK, .3); B(-a, a, 1.6, depth + 5, 13, zs[0], 'Enamel', tint, .5)
    for i in range(n * 2 + 1):       # levelling feet
        if i % 2 == 0: x = lin(-a + 4, a - 4, i / (2 * n)); m.tube([(x, Y(depth - 2), 0), (x, Y(depth - 2), 4)], 1.6, 'Steel', (.5, .5, .5), 8)
    for j, z in enumerate(zs):
        d = depth + 5 if j == 0 else depth - 3 * (j == len(zs) - 1); t = 0
        if drop == j: t = 9
        with put(m, (-a, 0, z), (0, t, 0)), put(m, (a, 0, -z)):
            if j:
                B(-a + .4, a - .4, 1.8, d, z - 1.6, z, 'Enamel', tint, .35)
                for i in range(n * 2 + 1):
                    if i % 2 == 0:
                        x = lin(-a + 1.2, a - 1.2, i / (2 * n)); P = [(x, Y(2), z - 9), (x, Y(d - 3), z - 3), (x, Y(d - 3), z - 1), (x, Y(2), z - 1)]; Q = [(x + .5, p[1], p[2]) for p in P]; m.add(P + Q, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4]], 'Enamel', tuple(c * .8 for c in tint))
            B(-a + .4, a - .4, d - .3, d + .8, z - 3.6, z + .7, 'Plain', edge, .3)
            if prices:
                x = -a + 2
                while x < a - 26:
                    w = r.uniform(18, 25); u0, v0, u1, v1 = prices; k = r.uniform(0, .5)
                    if r.random() < .8: m.card(side(s, x, x + w, Y(d + .9), z - 3.2, z + .3), mat, (lin(u0, u1, k), v0, lin(u0, u1, k + .5), v1))
                    x += w + r.uniform(0, 9)

def side(s, x0, x1, y, z0, z1):
    """Corners for a picture on a face that looks to s*y."""
    a, b = (x0, x1) if s > 0 else (x1, x0); return [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)]
def facing(s, y0, y1, x, z0, z1):
    """The same for a face that looks to s*x."""
    a, b = (y1, y0) if s > 0 else (y0, y1); return [(x, a, z0), (x, b, z0), (x, b, z1), (x, a, z1)]

def cooler(name, goods, full, glow=None, ajar=0, seed=1, head=None, mat='Pharm', tint=(.20, .22, .23), w=72):
    """A glass-door cooler, 200 high, 68 deep. Zero is the middle of its back on the floor; it looks to -y. glow: the surface of its tubes, None when it is dead."""
    m = Model(name); r = random.Random(seed); a = w / 2; inn = (.50, .52, .52)
    for q in (((-a, -64, 14), (-a + 4, 0, 200)), ((a - 4, -64, 14), (a, 0, 200)), ((-a, -4, 14), (a, 0, 200)), ((-a, -64, 178), (a, 0, 200)), ((-a, -64, 8), (a, 0, 26))): m.box(*q, 'Enamel', tint, .9)
    m.box((-a + 4, -62, 26), (a - 4, -4, 26.6), 'Enamel', inn, 0); m.box((-a + 4, -4.6, 26), (a - 4, -4, 178), 'Enamel', inn, 0); [m.box((min(x, x + s * .5), -62, 26), (max(x, x + s * .5), -4, 178), 'Enamel', inn, 0) for x, s in ((-a + 4, 1), (a - 4, -1))]
    m.box((-a + 3, -60, 0), (a - 3, -3, 9), 'Plain', DARK, .3); [m.box((-a + 6, -65, z), (a - 6, -63.6, z + 1.1), 'Plain', DARK, .2) for z in (10.5, 13.5, 16.5, 19.5)]
    zs = (28, 57, 86, 115, 144)
    for z in zs:
        if z > 28:
            m.tube([(-a + 5, -58, z), (a - 5, -58, z)], .5, 'Chrome', seg=5); m.tube([(-a + 5, -8, z), (a - 5, -8, z)], .5, 'Chrome', seg=5)
            for i in range(int((w - 10) / 4)): x = -a + 6 + i * 4; m.box((x - .15, -58, z - .15), (x + .15, -8, z + .15), 'Steel', (.8, .8, .8), 0)
        fill(m, r, -a + 6, a - 6, 52, z + .5, goods, full, -1, 29, .35 if full < .95 else 0, (1, 3), 0)
    for s in (-1, 1): x = s * (a - 6); m.box((x - .9, -61, 32), (x + .9, -59, 174), glow or 'Plain', (.55, .57, .55), .4)
    if head: m.card(side(-1, -a + 2, a - 2, -64.4, 180, 198), mat, head)
    with put(m, (-a, -65, 0), (0, 0, -ajar)):       # the door hangs on the left, its handle is on the right
        for q in (((0, -4, 27), (6, 0, 178)), ((w - 6, -4, 27), (w, 0, 178)), ((0, -4, 27), (w, 0, 33)), ((0, -4, 172), (w, 0, 178))): m.box(*q, 'Enamel', (.05, .055, .06), .6)
        m.box((6, -2.3, 33), (w - 6, -1.7, 172), 'Glass', bevel=0); m.tube([(w - 3, -4, 84), (w - 3, -8, 86), (w - 3, -8, 122), (w - 3, -4, 124)], 1.1, 'Chrome', seg=8)
        for z in (29, 175): m.tube([(1.2, -4.6, z - 1.5), (1.2, -4.6, z + 1.5)], 1.2, 'Steel', (.5, .5, .5), 8)
    return m

def troffer(name, glow=None, hang=False, w=122, d=61):
    """A ceiling lamp, two tubes behind ribbed plastic. Zero is the middle of its lower face; dead unless glow is given. hang: its cover has come down on one side."""
    m = Model(name); a, b = w / 2, d / 2
    for q in (((-a, -b, -.6), (a, -b + 3, .8)), ((-a, b - 3, -.6), (a, b, .8)), ((-a, -b, -.6), (-a + 3, b, .8)), ((a - 3, -b, -.6), (a, b, .8))): m.box(*q, 'Enamel', (.62, .62, .57), .3)
    m.box((-a + 2, -b + 2, 8), (a - 2, b - 2, 9), 'Enamel', (.40, .40, .37), 0); [m.box((min(x, x + .6), -b + 2, .4), (max(x, x + .6), b - 2, 9), 'Enamel', (.4, .4, .37), 0) for x in (-a + 2, a - 2.6)]; [m.box((-a + 2, y, .4), (a - 2, y + .6, 9), 'Enamel', (.4, .4, .37), 0) for y in (-b + 2, b - 2.6)]
    for y in (-13, 13): m.tube([(-a + 6, y, 5), (a - 6, y, 5)], 1.4, glow or 'Plain', (.42, .43, .40), 8); [m.box((x - 1.5, y - 2, 3), (x + 1.5, y + 2, 8), 'Plain', WHITE, .3) for x in (-a + 5, a - 5)]
    with put(m, (0, -b + 3, 0), (-64 if hang else 0, 0, 0)):
        if glow is None: m.box((-a + 3, 0, -.4), (a - 3, d - 6, 0), 'Plain', (.34, .33, .27), .1); [m.box((-a + 4, 2 + 4.1 * i, -.7), (a - 4, 3.6 + 4.1 * i, -.35), 'Plain', (.40, .39, .32), 0) for i in range(13)]
        else: [m.box((-a + 3, 1 + 6.6 * i, -.5), (a - 3, 1.7 + 6.6 * i, 5), 'Steel', (.75, .75, .72), 0) for i in range(9)]
    return m

def ceiling(name, L, W, H, holes=(), gone=(), wet=(), seed=5, dirt=1.0):
    """Mineral tiles, 61, on a steel grid from x 0 and y -W. holes: tiles left out for lamps, as (i, j)."""
    m = Model(name); r = random.Random(seed); nx, ny = math.ceil(L / 61), math.ceil(2 * W / 61); D = 2 * W / ny; X = L / nx
    for i in range(nx):
        for j in range(ny):
            if (i, j) in holes or (i, j) in gone: continue
            t = r.uniform(.70, .92) * dirt; k = (t, t * .97, t * .88) if (i, j) not in wet else (t * .8, t * .62, t * .40); sag = 2.2 if (i, j) in wet else r.uniform(0, .4); q = 4 if (i, j) in wet else 1
            m.sheet(lambda u, v: ((i + u) * X, -W + (j + v) * D, H + .5 - sag * math.sin(math.pi * u) * math.sin(math.pi * v)), q, q, 'Acoustic', k, size=(61, 61))
    for i in range(nx + 1): m.box((i * X - 1.2, -W, H - .4), (i * X + 1.2, W, H + .2), 'Enamel', (.58, .57, .50), 0)
    for j in range(ny + 1): m.box((0, -W + j * D - 1.2, H - .6), (L, -W + j * D + 1.2, H + .2), 'Enamel', (.58, .57, .50), 0)
    for i, j in gone: m.box((i * X, -W + j * D, H + 34), ((i + 1) * X, -W + (j + 1) * D, H + 36), 'Plain', DARK, 0); [m.box(q0, q1, 'Plain', DARK, 0) for q0, q1 in (((i * X - .5, -W + j * D, H + .3), (i * X, -W + (j + 1) * D, H + 35)), (((i + 1) * X, -W + j * D, H + .3), ((i + 1) * X + .5, -W + (j + 1) * D, H + 35)), ((i * X, -W + j * D - .5, H + .3), ((i + 1) * X, -W + j * D, H + 35)), ((i * X, -W + (j + 1) * D, H + .3), ((i + 1) * X, -W + (j + 1) * D + .5, H + 35)))]; m.tube([((i - .0) * X + 6, -W + (j + .3) * D, H + 24), ((i + 1) * X - 6, -W + (j + .4) * D, H + 22)], 3, 'Steel', (.4, .4, .4), 8)
    return m

def shards(m, r, at, n, spread, z=.2, big=4.0):
    """Broken glass on the floor."""
    for _ in range(n):
        x, y, s, t = at[0] + r.gauss(0, spread[0]), at[1] + r.gauss(0, spread[1]), r.uniform(.5, big) * r.uniform(.4, 1), r.uniform(0, 6.3); k = lambda a, q: (x + q * s * math.cos(t + a), y + q * s * math.sin(t + a)); m.add([(*k(0, 1), z + .1 * r.random()), (*k(2.0, .8), z), (*k(3.6, 1.1), z + .5 * r.random())], [[0, 1, 2]], 'Glass')

def tiles(m, L, W, tint, worn, seed=3):
    """The shop floor, tile by tile, so that no stain comes back at regular steps: each takes one of the sixteen in the picture and turns it. worn(x, y): how likely it is a stained one."""
    r = random.Random(seed); clean, bad = ((2, 1), (3, 1), (3, 2), (0, 2)), ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (1, 2), (2, 3), (3, 3), (1, 3)); q = 30
    for i in range(math.ceil(L / q)):
        for j in range(math.ceil(2 * W / q)):
            x0, y0 = i * q, -W + j * q; x1, y1 = min(L, x0 + q), min(W, y0 + q); c, w = r.choice(bad if r.random() < worn(x0 + 15, y0 + 15) else clean); n = r.randrange(4); k = r.uniform(.95, 1.03); a, b = (x1 - x0) / q, (y1 - y0) / q; U = []
            for u, v in ((0, 0), (a, 0), (a, b), (0, b)):
                for _ in range(n): u, v = 1 - v, u
                U.append(((c + u) / 4, 1 - (w + v) / 4))
            m.add([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [[0, 1, 2, 3]], 'Shoptile', tuple(k * t for t in tint), uv=[U])

def steps(m, mat, rect, line, r, gap=62, z=.35, size=(15, 30)):
    """Wet boot prints along a line, left and right. rect may be several pictures, taken at random."""
    P = np.array(curve(line, 12)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = 0
    for q in np.arange(10, s[-1], gap / 2):
        x, y = np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1]); x2, y2 = np.interp(min(s[-1], q + 4), s, P[:, 0]), np.interp(min(s[-1], q + 4), s, P[:, 1]); a = math.atan2(y2 - y, x2 - x) + r.gauss(0, .1); e = 1 if k % 2 else -1; k += 1
        with put(m, (x - e * 9 * math.sin(a), y + e * 9 * math.cos(a), z + .02 * (k % 7)), (0, 0, math.degrees(a))): w, h = size[0] / 2, size[1] / 2; m.card([(-h, -w * -e * -1, 0), (-h, w * -e * -1, 0), (h, w * -e * -1, 0), (h, -w * -e * -1, 0)], mat, r.choice(rect) if isinstance(rect[0], tuple) else rect)

def blown(name, y0, y1, reach, x0=-14, seed=4, high=1.0, way=.35):
    """Snow that came in at a door between y0 and y1, with a trodden way through."""
    m = Model(name); r = np.random.default_rng(seed); ph = r.uniform(0, 6.3, 8); c, w = (y0 + y1) / 2, (y1 - y0) / 2
    def f(u, v):
        a = (v - .5) * 2; far = reach * (1 + .16 * math.sin(3 * a + ph[0]) + .12 * math.sin(8 * a + ph[1])); x = x0 + far * u; y = c + a * (w + .5 * w * min(1, 3 * u) * (1 - .5 * u)) * (1 if x > 1 else .98); q = math.exp(-((y - c - way * 10 - 6 * math.sin(x * .04)) / 20) ** 2)
        h = (1 - u) ** 1.3 * (2.4 + 6 * abs(a) ** 1.8 + 1.5 * math.sin(x * .07 + ph[2]) * math.sin(y * .08 + ph[3])) * (1 - .8 * q) + (.9 * math.sin(x * .13 + ph[4]) * math.sin(y * .15 + ph[5]) + .6 * math.sin(x * .4 + y * .3)) * u ** .5
        return (x, y, (min(h + .5 - 2.6 * u ** 3 - 10 * max(0, abs(a) - .8) * (x > 6), 12)) * high if x > 2 else .6 + max(0, h) * high)
    m.sheet(f, 40, 30, 'Snow', size=(reach, 2 * w), two=True)
    for _ in range(40): x, y = r.uniform(reach * .4, reach * 1.6), c + r.normal(0, w); q = r.uniform(.4, 1.4); m.ball((x, y, .1), (q * 1.7, q * 1.3, q * .35), 'Snow', seg=7, rings=4)
    return m

# ---------------------------------------------------------------- what is sold here
def goods():
    G = {k: boxed('Pharm', SPOT[k], 9.2, 13, 4.6) for k in TALL}; G.update({k: boxed('Pharm', SPOT[k], 15.5, 8.5, 5) for k in WIDE}); G['hair'] = boxed('Pharm', SPOT['hair'], 10, 17, 7); G['tissue'] = boxed('Pharm', SPOT['tissue'], 23, 11, 12); G['vita'] = boxed('Pharm', SPOT['vita'], 8, 11.5, 6)
    B = lambda k, *a, **q: bottled('Pharm', SPOT[k], *a, **q)
    G.update(lab1=B('lab1', 3.2, 10, (.80, .80, .76), (.5, .03, .02), neck=.7), lab2=B('lab2', 4, 13, (.12, .05, .015), (.75, .72, .60), neck=.7), lab3=B('lab3', 3.1, 16, (.12, .045, .01), WHITE), lab4=B('lab4', 4.2, 21, (.03, .12, .30), (.02, .05, .16), neck=.5), lab5=B('lab5', 3.8, 17, (.72, .74, .70), (.02, .22, .23), neck=.5), lab6=B('lab6', 3.6, 20, (.10, .045, .03), (.45, .33, .12), neck=.45))
    return G
COUGH, REST, AID, WASH = ('cough', 'cold', 'night', 'child', 'lozenge', 'lab3', 'pain', 'allergy'), ('vita', 'lab2', 'joint', 'sleep', 'lab1', 'stomach', 'lab5'), ('plaster', 'gauze', 'tape', 'sooth', 'eye', 'lab1'), ('paste', 'soap', 'lab4', 'lab6', 'hair', 'tissue')

# ---------------------------------------------------------------- the house
LAMPS = [(3, 2), (3, 8), (8, 2), (8, 5), (8, 8), (13, 3), (13, 8)]      # tiles taken by lamps, each two long
def shell():
    m = Model('Pharm_Shell'); wa, lo = (.50, .52, .44), (.24, .33, .27)
    tiles(m, L, W, (.80, .79, .74), lambda x, y: .55 * math.exp(-(min(abs(y + 235), math.hypot(x - 60, y + 190)) / 60) ** 2) + .10); m.box((-T, DOOR[0], -4), (1, DOOR[1], -.1), 'Plain', (.8, .8, .8), 0)
    band = [(0, 100, 'Paint', lo), (100, 999, 'Paint', wa)]; wall(m, 0, -T, 0, -W - T, W + T, H + 40, [(*DOOR, 0, 212), WIN], 'Paint', bands=band); wall(m, 0, L, L + T, -W - T, W + T, H + 40, [(*STEEL, 0, 210)], 'Paint', bands=band)
    for y0, y1 in ((-W - T, -W), (W, W + T)): wall(m, 1, y0, y1, 0, L, H + 40, [], 'Paint', bands=band)
    for a, b, x, s in ((-W, DOOR[0] - 5, 0, 1), (DOOR[1] + 5, W, 0, 1), (-W, STEEL[0] - 8, L, -1), (STEEL[1] + 8, W, L, -1)): p = sorted((x, x + 1.4 * s)); m.box((p[0], a, 0), (p[1], b, 11), 'Plain', DARK, .4); p = sorted((x, x + 1.1 * s)); m.box((p[0], a, 98.5), (p[1], b, 101.5), 'Wood', (.7, .7, .7), .3, along=1)
    for y, s in ((-W, 1), (W, -1)): p = sorted((y, y + 1.4 * s)); m.box((0, p[0], 0), (L, p[1], 11), 'Plain', DARK, .4); p = sorted((y, y + 1.1 * s)); m.box((0, p[0], 98.5), (L, p[1], 101.5), 'Wood', (.7, .7, .7), .3, along=0)
    m.box((0, -W, H + 39), (L, W, H + 40), 'Plain', DARK, 0); m.box((L + T, -W, -2), (L + 150, W, H), 'Plain', DARK, 0)      # nothing behind the steel door
    # the street door's frame, the window's frame and its board
    al = (.42, .43, .43); a, b = DOOR
    for q in (((-10, a, 0), (-2, a + 4, 212)), ((-10, b - 4, 0), (-2, b, 212)), ((-10, a, 208), (-2, b, 212))): m.box(*q, 'Steel', al, .5)
    for y0, y1, z0, z1 in ((a - 6, a + 1, 0, 219), (b - 1, b + 6, 0, 219), (a - 6, b + 6, 211, 219)): m.box((-1, y0, z0), (1.8, y1, z1), 'Enamel', (.30, .34, .30), .4)
    a, b, c, d = WIN
    for y0, y1, z0, z1 in ((a, a + 4, c, d), (b - 4, b, c, d), (a, b, c, c + 4), (a, b, d - 4, d), (45, 49, c, d), (151, 155, c, d)): m.box((-10, y0, z0), (-4, y1, z1), 'Steel', al, .5)
    for y0, y1, z0, z1 in ((a - 6, a + 1, c, d + 7), (b - 1, b + 6, c, d + 7), (a - 6, b + 6, d, d + 7)): m.box((-1, y0, z0), (1.8, y1, z1), 'Enamel', (.30, .34, .30), .4)
    m.box((-4, a - 4, c - 4), (44, b + 4, c), 'Wood', (.8, .8, .8), .8, along=1); m.box((2, a, 0), (40, b, c - 4), 'Bead', (.26, .33, .28), 0, shift=(0, 0)); m.box((1, a - 1, 0), (41.5, b + 1, 9), 'Plain', DARK, .4)
    # the soffit over the counter
    m.box((786, -100, 236), (L, W, H + 2), 'Paint', (.42, .44, .38), 0, shift=(.3, 0)); m.box((783, -103, 234), (L, W, 238), 'Wood', (.6, .6, .6), .6, along=1)
    m.box((781, -30, 246), (786, 270, 282), 'Plain', (.02, .10, .06), .6); m.card(facing(-1, -28, 268, 780.6, 248, 280), 'Pharm', SPOT['rx'])
    # words over the shelves
    for k, x0, x1, y, s in (('cat1', 440, 640, -W + 2.2, 1), ('cat3', 690, 890, -W + 2.2, 1), ('cat2', 520, 720, W - 2.2, -1)): p = sorted((y, y - 2 * s)); m.box((x0 - 2, p[0], 208), (x1 + 2, p[1], 238), 'Plain', (.02, .10, .06), .4); m.card(side(s, x0, x1, y + .3 * s, 210, 236), 'Pharm', SPOT[k])
    return m

def street():
    """The houses over the road, dark, only there so that the window does not look into nothing."""
    m = Model('Pharm_Street'); r = random.Random(3); y = -1150
    while y < 1150:
        w, h = r.uniform(260, 420), r.uniform(420, 680); t = r.choice(((.16, .10, .08), (.14, .14, .13), (.12, .13, .15), (.18, .15, .11))); m.box((-1250, y, -10), (-1000, y + w, h), 'Plain', t, 0); m.box((-1006, y - 2, h), (-994, y + w + 2, h + 16), 'Plain', tuple(.5 * c for c in t), 1); m.sheet(lambda u, v: (-990 - 200 * v, y - 4 + u * (w + 8), h + 16 + 11 * math.sin(math.pi * min(1, .3 + v)) + 2 * math.sin(9 * u)), 12, 3, 'Snow', size=(w, 200))
        for z in np.arange(260, h - 120, 170):
            for i in range(int(w // 120)): q = y + 40 + i * (w - 60) / max(1, w // 120); m.box((-1001, q, z), (-998, q + 56, z + 100), 'Plain', (.015, .02, .03), 0); m.box((-1002, q - 4, z - 6), (-994, q + 60, z), 'Plain', (.3, .3, .3), .5)
        m.box((-1002, y + 24, 30), (-997, y + w - 24, 190), 'Plain', (.012, .016, .024), 0); m.box((-1004, y + 14, 196), (-990, y + w - 14, 232), 'Enamel', tuple(1.6 * c for c in t), 1); y += w + 2
    m.sheet(lambda u, v: (-990 + 90 * v, lin(-1150, 1150, u), -8 + 46 * (1 - v) ** 1.6 * (.7 + .3 * math.sin(u * 40)) + 3 * math.sin(u * 160)), 90, 6, 'Snow', size=(2300, 90))
    return m

def door():
    """The street door, zero is the hinge, it reaches to +y; the glass is out of it, a few splinters are left in the frame."""
    m = Model('Pharm_Door'); al = (.42, .43, .43); r = random.Random(8)
    for y0, y1, z0, z1 in ((0, 8, 1, 207), (84, 92, 1, 207), (0, 92, 1, 26), (0, 92, 197, 207), (0, 92, 96, 103)): m.box((-2.2, y0, z0), (2.2, y1, z1), 'Steel', al, .5)
    for x in (-5.5, 5.5): m.tube([(x * .4, 10, 99.5), (x, 11, 99.5), (x, 81, 99.5), (x * .4, 82, 99.5)], 1.4, 'Chrome', seg=8)
    for a, b, c, d in ((8, 84, 26, 96), (8, 84, 103, 197)):
        for (p, q), n in ((((a, c), (b, c)), 9), (((b, c), (b, d)), 8), (((b, d), (a, d)), 9), (((a, d), (a, c)), 8)):
            c0 = ((a + b) / 2, (c + d) / 2)
            for i in range(n):
                t0, t1 = i / n, (i + 1) / n; A = [lin(p[k], q[k], t0) for k in (0, 1)]; B = [lin(p[k], q[k], t1) for k in (0, 1)]; f = r.uniform(.04, .34) * (r.random() < .85); C = [lin((A[k] + B[k]) / 2, c0[k], f) for k in (0, 1)]; m.add([(0, *A), (0, *B), (0, *C)], [[0, 1, 2]], 'Glass'); m.tube([(0, *A), (0, *C), (0, *B)], .12, 'Plain', (.42, .55, .50), 4)
    m.box((-.4, 30, 26.5), (.4, 62, 27.4), 'Plain', DARK, 0); return m

def window():
    """Three panes: the middle one is broken where the grille was pulled out."""
    g, f = Model('Pharm_Glass'), Model('Pharm_Frost'); r = random.Random(4); a, b, c, d = WIN; e = (.50, .64, .60)
    for y0, y1 in ((a + 4, 45), (155, b - 4)): g.box((-7.3, y0, c + 4), (-6.7, y1, d - 4), 'Glass', bevel=0); f.card(facing(-1, y0, y1, -7.6, c + 4, d - 4), 'Frost')
    y0, y1, z0, z1 = 49, 151, c + 4, d - 4; n = 22; hole = []; rim = []
    for i in range(n): t = 2 * math.pi * i / n; k = r.uniform(.60, .97) if i % 2 else r.uniform(.80, .98); hole.append((lin(100, y0 if math.cos(t) < 0 else y1, abs(math.cos(t)) ** .55 * k), lin(148, z0 if math.sin(t) < 0 else z1, abs(math.sin(t)) ** .55 * k)))
    for y, z in hole: k = min((51 / max(1e-3, abs(y - 100))), ((z1 - 148) if z > 148 else (148 - z0)) / max(1e-3, abs(z - 148))); rim.append((100 + (y - 100) * k, 148 + (z - 148) * k))
    for i in range(n): j = (i + 1) % n; g.add([(-7, *hole[i]), (-7, *hole[j]), (-7, *rim[j]), (-7, *rim[i])], [[0, 1, 2, 3]], 'Glass'); g.tube([(-7, *hole[i]), (-7, *hole[j])], .13, 'Plain', e, 4); g.tube([(-7, *rim[i]), (-7, *hole[i])], .07, 'Plain', e, 4) if i % 3 else None
    P = [(-6.6, 28, 200), (-6.6, 10, 172), (-6.6, 2, 150), (-6.6, -20, 118), (-6.6, -34, 70)]; g.tube(P, .09, 'Plain', e, 4); g.tube([P[1], (-6.6, 40, 150)], .07, 'Plain', e, 4); g.tube([P[2], (-6.6, -52, 160)], .07, 'Plain', e, 4)
    s = Model('Pharm_SillSnow'); s.sheet(lambda u, v: (-13 + 50 * v, lin(52, 150, u) + 10 * v * math.sin(7 * u), c + .1 + (5.5 * (1 - v) ** 1.4 * (.6 + .4 * math.sin(u * 13)) + .5 * math.sin(u * 40 + v * 11)) * min(1, 9 * u, 9 * (1 - u)) * (1 - v ** 6) - 1.0 * v ** 5), 30, 12, 'Snow', size=(98, 50))

def grille():
    """The folding security grille outside the window: flat bars crossed and riveted, upright rails between them. Something hooked it in the middle and pulled; it is torn along y 100 and stands open like two leaves."""
    m = Model('Pharm_Grille'); r = random.Random(6); y0, y1, z0, z1 = WIN[0] - 6, WIN[1] + 6, WIN[2] - 4, WIN[3] + 3; c = (.26, .26, .25); Y = 100
    def at(y, z, k=0.0, e=0):
        """Where a point of the flat grille is now. e: which side of the tear it belongs to."""
        g = max(0, math.sin(math.pi * min(1, max(0, (z - z0 - 4) / (z1 - z0 - 14))))) ** .8; t = max(0, 1 - abs(y - Y) / 88) * g; s = e or (1 if y > Y else -1); w = 1.3 * math.sin(z * .09 + y * .05) * t
        return (-19 - k - 62 * t ** 1.5 + w, y + s * 40 * t ** 2.2 + 1.5 * t * math.sin(z * .13), z - 7 * t * t)
    def bar(p, q, k, w=1.0, mat='Steel', ti=c):
        """One flat bar from p to q (y, z), cut in two where it crosses the tear."""
        n = max(2, int(math.dist(p, q) / 6)); L_ = [(lin(p[0], q[0], i / n), lin(p[1], q[1], i / n)) for i in range(n + 1)]; parts = []
        for s in (-1, 1):
            S_ = [a for a in L_ if (a[0] - Y) * s > 0 or not (z0 + 24 < a[1] < z1 - 24)]
            if len(S_) == n + 1: parts = [(S_, 0)]; break
            S_ = [a for a in L_ if (a[0] - Y) * s >= 0]
            if len(S_) > 1: parts.append((S_, s))
        for S_, s in parts:
            P = [at(*a, k, s) for a in S_]
            if s and r.random() < .55: i = 0 if abs(S_[0][0] - Y) < abs(S_[-1][0] - Y) else -1; P[i] = (P[i][0] - r.uniform(2, 9), P[i][1] + r.uniform(-4, 4), P[i][2] + r.uniform(-7, 5))
            V, F = [], []
            for i, p_ in enumerate(P):
                a, b = Vector(P[max(0, i - 1)]), Vector(P[min(len(P) - 1, i + 1)]); t = (b - a).normalized(); o = Vector((1, 0, 0)); u = t.cross(o).normalized() * w; o = u.cross(t).normalized() * .28; V += [tuple(Vector(p_) + x) for x in (u + o, -u + o, -u - o, u - o)]
            F = [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(len(P) - 1) for j in range(4)] + [[0, 1, 2, 3], [4 * len(P) - 4 + j for j in range(4)]]; m.add(V, F, mat, ti, along=2)
    h = z1 - z0; d = 13.5; rise = h / 5
    for i in range(-12, 40):       # crossed bars, each climbs one field of rails in a fifth of the height
        for s in (-1, 1):
            a = y0 + i * d; p, q = (a, z0), (a + s * 5 * d, z1)
            if s < 0: p, q = (a + 5 * d, z0), (a, z1)
            lo, hi = sorted((p[0], q[0]))
            if hi <= y0 + 1 or lo >= y1 - 1: continue
            t0 = max(0, (y0 - p[0]) / (q[0] - p[0]), (y1 - p[0]) / (q[0] - p[0]) if q[0] < p[0] else 0) if (p[0] < y0 or p[0] > y1) else 0; t1 = min(1, (y1 - p[0]) / (q[0] - p[0]) if q[0] > p[0] else (y0 - p[0]) / (q[0] - p[0])) if (q[0] < y0 or q[0] > y1) else 1
            if t1 - t0 > .04: bar((lin(p[0], q[0], t0), lin(z0, z1, t0)), (lin(p[0], q[0], t1), lin(z0, z1, t1)), .7 * s, .95)
    n = round((y1 - y0) / (2 * d))
    for i in range(n + 1): y = lin(y0, y1, i / n); y += 3 if abs(y - Y) < 2 else 0; bar((y, z0), (y, z1), 2.0, 1.2, 'Steel', (.20, .20, .20))
    for z in (z0 - 1.5, z1 + 1.5): m.box((-24, y0 - 4, z - 2), (-15, y1 + 4, z + 2), 'Steel', (.24, .24, .24), .5)
    for y in (y0 - 3, y1 + 3): m.box((-24, y - 2, z0), (-14, y + 2, z1), 'Steel', (.24, .24, .24), .5)
    m.tube(curve([(-80, 112, 120), (-98, 118, 88), (-104, 122, 40), (-150, 140, -4), (-240, 120, -5)], 6), 1.1, 'Steel', (.18, .17, .16), 6)      # the tow line is still on it
    return m

def neon():
    """The sign on its arm outside: Rx and PHARMACY in green tubes, the same on both sides. It is seen through the window."""
    m = Model('Pharm_Neon'); w, h = 46, 34; m.box((-w, -6, -h), (w, 6, h), 'Enamel', (.035, .06, .05), 1.6)
    for e in (-1, 1):
        [m.box(p, q, 'Steel', (.3, .3, .3), .4) for p, q in (((-w - 1, e * 5, -h - 1), (w + 1, e * 8, -h + 1.4)), ((-w - 1, e * 5, h - 1.4), (w + 1, e * 8, h + 1)), ((-w - 1, e * 5, -h), (-w + 1.4, e * 8, h)), ((w - 1.4, e * 5, -h), (w + 1, e * 8, h)))]
        T_ = lambda L_, r, c='PharmNeon': m.tube([(e * u, e * 8.6, v) for u, v in L_], r, c, seg=7)       # u to the right of whoever reads it
        def glass(L_, r):
            T_(L_, r)
            for u, v in (L_[0], L_[-1]): m.tube([(e * u, e * 6, v), (e * u, e * 9.2, v)], r * 1.35, 'Plain', DARK, seg=7)      # the blacked ends go into the box
        bow = [(-24 + 13 * math.cos(t), 17 + 9.5 * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi / 2, 9)]
        glass([(-35, -13), (-35, 26.5), *bow, (-33, 7.5)], 1.35); glass([(-23, 7), (4, -22)], 1.35); glass([(6, 4), (-14, -22)], 1.35)       # R with its leg through the x
        F = {'P': [[(0, 0), (0, 1), (.8, 1), (1, .85), (1, .6), (.8, .45), (0, .45)]], 'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]], 'A': [[(0, 0), (.5, 1), (1, 0)], [(.2, .36), (.8, .36)]], 'R': [[(0, 0), (0, 1), (.8, 1), (1, .85), (1, .6), (.8, .45), (0, .45)], [(.5, .45), (1, 0)]], 'M': [[(0, 0), (0, 1), (.5, .3), (1, 1), (1, 0)]], 'C': [[(1, .82), (.75, 1), (.25, 1), (0, .78), (0, .22), (.25, 0), (.75, 0), (1, .18)]], 'Y': [[(0, 1), (.5, .5), (1, 1)], [(.5, .5), (.5, 0)]]}
        for i, c in enumerate('PHARMACY'): col, row = i % 4, i // 4; [T_([(11.5 + 8.1 * col + 5.4 * x, (9 if row == 0 else -9) + 12.5 * y) for x, y in L_], .62) for L_ in F[c]]
    m.tube([(-20, 0, h), (-20, 0, h + 12)], 1.4, 'Steel', (.3, .3, .3)); m.tube([(26, 0, h), (26, 0, h + 12)], 1.4, 'Steel', (.3, .3, .3)); m.tube([(-30, 0, h + 12), (62, 0, h + 12)], 2, 'Steel', (.3, .3, .3)); m.tube([(60, 0, h + 34), (4, 0, h + 13)], 1, 'Steel', (.3, .3, .3)); m.box((60, -7, h + 2), (63, 7, h + 38), 'Steel', (.3, .3, .3), .6)
    m.sheet(lambda u, v: (lin(-w - 1, w + 1, u), lin(-8, 8, v), h + 1 + 6 * (min(1, 7 * u, 7 * (1 - u)) * math.sin(math.pi * v)) ** .6), 16, 6, 'Snow', size=(92, 16)); return m

def steel():
    """The dispensary: a steel door in a steel frame, shut. Hinges on the left; a crowbar has been at the lock on the right and has only bent the lip."""
    m = Model('Pharm_Steel'); a, b = STEEL; t = (.27, .30, .32); r = random.Random(5)
    for y0, y1, z0, z1 in ((a - 7, a + 1.5, 0, 217), (b - 1.5, b + 7, 0, 217), (a - 7, b + 7, 208.5, 217)): m.box((L - 3, y0, z0), (L + 9, y1, z1), 'Enamel', (.22, .24, .25), .7)
    dents = ((b - 30, 71, 4.2, 1.5), (b - 24, 90, 2.4, 1.1), (b - 37, 104, 3.2, 1.0), (b - 48, 58, 5, 1.2), (b - 20, 122, 2.2, .8))       # blows with the round end of something
    def leaf(u, v):       # a sheet that stands a little off where it was levered
        y, z = lin(a + 2, b - 2, u), lin(.8, 208, v); e = math.exp(-((z - 104) / 15) ** 2) * max(0, (u - .80) / .20) ** 2; k = math.exp(-((z - 73) / 9) ** 2) * max(0, (u - .86) / .14) ** 2; d = min(1.8, sum(h * math.exp(-(math.hypot(y - p, z - q) / w) ** 2.4) for p, q, w, h in dents)); return (L + 1.2 - 3.4 * e - 2.0 * k + d, y - 1.6 * e, z)
    m.sheet(leaf, 74, 130, 'Enamel', t, size=(330, 712)); m.box((L + 3.5, a + 1, .5), (L + 8, b - 1, 209), 'Steel', (.2, .2, .2), .2)
    m.box((L - 2, a - 1, -3), (L + 12, b + 1, .7), 'Steel', (.4, .4, .4), .3)
    for z in (24, 104, 184): m.tube([(L - .6, a + 1.6, z - 6), (L - .6, a + 1.6, z + 6)], 1.5, 'Steel', (.55, .55, .55), 10); m.box((L - .5, a + 2, z - 5.5), (L + 1.4, a + 8, z + 5.5), 'Steel', (.5, .5, .5), .2)
    m.box((L - .2, a + 7, 4), (L + 1.3, b - 8, 34), 'Steel', (.52, .52, .50), .2); [m.ball((L - .3, y, z), (.4, .8, .8), 'Chrome', seg=8, rings=4) for y in (a + 10, b - 11) for z in (7, 31)]
    y = b - 11; m.box((L - 1.4, y - 4, 84), (L + 1.4, y + 4, 118), 'Steel', (.60, .60, .58), .7)      # plate, lever, lock, code buttons
    m.tube(curve([(L - 1, y, 96), (L - 6.5, y, 96), (L - 7, y - 3, 96), (L - 6.8, y - 13, 95.4)], 4), 1.1, 'Chrome', seg=8)
    with put(m, (L - 1.2, y, 111), (0, -90, 0)): m.lathe([[2.4, 0], [2.4, .8], [2.0, 1.4], [.1, 1.4]], 'Chrome', seg=16, cap=False)
    m.box((L - 2.9, y - .3, 109.6), (L - 2.4, y + .3, 112.4), 'Plain', DARK, 0); m.box((L - 2.8, y - 5, 124), (L + 1.2, y + 5, 142), 'Plain', (.05, .055, .06), .8)
    [m.box((L - 3.5, y - 3.4 + 2.5 * (i % 3), 126 + 3.2 * (i // 3)), (L - 2.7, y - 1.6 + 2.5 * (i % 3), 128.2 + 3.2 * (i // 3)), 'Plain', (.32, .32, .30), .2) for i in range(12)]; m.box((L - 3.1, y - 3, 139.6), (L - 2.7, y - 1.6, 140.6), 'PharmLed', bevel=0)
    # where the bar slipped, mostly at the edge where it would go in: single gouges, one direction for each try; a dark groove with a thin bright lip
    skin = lambda y_, z_: leaf(min(1, max(0, (y_ - a - 2) / 96)), (z_ - .8) / 207.2)[0]
    def gouge(y_, z_, l, g, w):
        c, s_ = math.cos(math.radians(g)), math.sin(math.radians(g)); q = lambda t, o, k: (skin(y_ - l * t * c, z_ + l * t * s_) - k, y_ - l * t * c - o * s_, z_ + l * t * s_ - o * c)
        for o, h, k, ma, ti in ((0, w, .03, 'Plain', (.07, .075, .08)), (w * .8, w * .3, .035, 'Steel', (.62, .62, .62))): m.add([q(0, o - h * .6, k), q(0, o + h * .6, k), q(.7, o + h, k), q(1, o, k), q(.7, o - h, k)], [[0, 1, 2, 3, 4]], ma, ti)
    for y_, z_, l, g, w in ((b - 2.4, 106, 3.6, 11, .30), (b - 2.6, 101.5, 1.7, 11, .22), (b - 2.4, 76.4, 4.4, -7, .30), (b - 3.0, 72.6, 2.0, -7, .20), (b - 2.5, 119, 1.5, 16, .22), (b - 15.8, 99, 2.4, 11, .18)): gouge(y_, z_, l, g, w)
    for z, l in ((103, 9), (74, 6), (118, 4)): m.ball((L - 2.9, b + .2, z), (.55, 1.5, l * .5), 'Steel', (.75, .75, .75), 10, 8)
    m.card(facing(-1, a + 26, a + 70, L - .2, 142, 171), 'Pharm', SPOT['staff']); m.box((L + .1, a + 25.4, 141.4), (L + 1.4, a + 70.6, 171.6), 'Plain', (.5, .5, .46), .1)
    return m

def counter():
    """The raised counter with its drop-off window, and all that stood on it when Joan went out for ten minutes."""
    m = Model('Pharm_Counter'); la = (.50, .50, .42); x0, x1, y0, y1 = 800, 852, -100, W
    m.box((x0 + 5, y0 + 4, 10), (x1, y1, 108), 'Bead', (.26, .36, .29), 0, shift=(0, 0)); m.box((x0 + 9, y0 + 8, 0), (x1 - 3, y1, 10), 'Plain', DARK, .3); m.box((x0 - 3, y0, 108), (x1 + 4, y1, 112), 'Formica', la, 1.2, along=1); m.box((x0 - 3.6, y0 - .4, 109), (x0 - 2.8, y1, 111), 'Chrome', bevel=.2)
    m.box((x0 - 24, 118, 86), (x0 + 6, 262, 89), 'Formica', la, 1); [m.box((x0 - 20, y, 74), (x0 + 6, y + 2.4, 86), 'Wood', (.6, .6, .6), .4) for y in (128, 188, 250)]       # a low shelf for handbags
    al = (.42, .43, .43); z0, z1 = 112, 234
    for y in (y0 + 3, 20, 120, 230, y1 - 3): m.box((x0 + 13, y - 2, z0), (x0 + 17, y + 2, z1 + 1), 'Steel', al, .5)
    for a, b in ((20, 120), (230, y1 - 3)): m.box((x0 + 14.7, a, z0 + 1), (x0 + 15.3, b, z1 - 28), 'Glass', bevel=0); m.box((x0 + 13.4, a, z1 - 30), (x0 + 16.6, b, z1 - 26), 'Steel', al, .4)
    m.box((x0 + 13.4, y0 + 3, z1 - 30), (x0 + 16.6, 20, z1 - 26), 'Steel', al, .4); m.box((x0 + 13.4, 120, z1 - 30), (x0 + 16.6, 230, z1 - 26), 'Steel', al, .4)
    for k, y in (('dropoff', -92), ('pickup', 126)): m.box((x0 + 9, y, z1 - 25), (x0 + 12, y + 96, z1 - 1), 'Plain', (.4, .4, .37), .4); m.card(facing(-1, y + 1, y + 95, x0 + 8.7, z1 - 24, z1 - 2), 'Pharm', SPOT[k])
    # a gate at the end, pushed open
    with put(m, (x1 + 2, y0 + 6, 0), (0, 0, 24)): m.box((0, -1.6, 14), (84, 1.6, 104), 'Bead', (.26, .36, .29), .3, shift=(0, 0)); m.box((-1, -2.4, 103), (86, 2.4, 107), 'Wood', (.7, .7, .7), .8, along=0); m.ball((78, -3.4, 92), 2, 'Chrome')
    # the computer, dead, its back to the shop
    with put(m, (832, 62, 112), (0, 0, 14)):
        m.box((-9, -13, 0), (9, 13, 1.6), 'Plain', DARK, .6); m.box((-2, -4, 1), (1.5, 4, 17), 'Plain', DARK, .8); m.box((-4, -28, 12), (0, 28, 46), 'Plain', (.035, .036, .04), 1.2); m.box((-6, -14, 18), (-3.5, 14, 38), 'Plain', DARK, 1); [m.box((-6.3, -10 + 3.2 * i, 26), (-5.9, -8.6 + 3.2 * i, 35), 'Plain', (.006, .006, .006), 0) for i in range(7)]; m.box((0, -26, 14), (.4, 26, 44), 'Plain', (.008, .010, .012), .1)
        m.tube(curve([(-5, 6, 20), (-9, 8, 12), (-10, 14, .8), (-2, 32, .6), (12, 38, .6)], 5), .5, 'Plain', DARK, 6)
        m.box((8, -22, .1), (22, 22, 2.2), 'Plain', DARK, .5); m.card([(22, -21, 2.4), (22, 21, 2.4), (8, 21, 2.4), (8, -21, 2.4)][::-1], 'Pharm', SPOT['keys'])
    r = random.Random(2)
    with put(m, (812, -40, 112), (0, 0, -8)): m.box((-13, -20, 0), (13, 20, 1.2), 'Wood', (.8, .8, .8), .4); m.box((-10, -15, 1.2), (10, 15, 2.4), 'Plain', (.75, .73, .64), .1); m.card([(-10, -7.5, 2.5), (-10, 7.5, 2.5), (10, 7.5, 2.5), (10, -7.5, 2.5)], 'Pharm', SPOT['pad']); m.tube([(4, 9, 2.9), (-7, 12, 2.9)], .4, 'Plain', (.02, .04, .25), 6)
    with put(m, (806, 150, 112), (0, 0, 6)): m.box((-5, -9, 0), (5, 9, 9), 'Plain', (.05, .05, .055), 1); m.box((-5.4, -7, 2), (-4.6, 7, 7.6), 'Plain', DARK, .2)       # card reader
    with put(m, (808, 100, 112)): m.lathe([[3.4, 0], [3.8, 9.5], [4.0, 9.7], [3.6, 9.4], [3.2, 1], [.1, 1]], 'Plain', (.70, .68, .60), 16, cap=False); m.lathe([[3.55, 7], [.1, 7]], 'Plain', (.03, .015, .008), 16, cap=False)      # her coffee, frozen
    m.card(facing(-1, 46, 86, x0 + 14.3, 128, 156), 'Pharm', SPOT['back10']); m.card(facing(-1, 262, 304, x0 + 14.3, 140, 168), 'Pharm', SPOT['privacy'])
    m.box((x0 + 14, -66, z1 - 58), (x0 + 24, -20, z1 - 31), 'Plain', DARK, 1); m.card(facing(-1, -64, -22, x0 + 13.6, z1 - 56, z1 - 33), 'Pharm', SPOT['serving']); m.tube([(x0 + 18, -43, z1 - 31), (x0 + 18, -43, z1)], .8, 'Steel', (.4, .4, .4))
    return m

def bag(i):
    """A folded white paper bag with a name on it. Zero is the middle of its bottom, it looks to -x."""
    m = Model('Pharm_Bag%d' % i); r = random.Random(i); w, h, t = 9, 21 + r.uniform(-2, 2), 3.6; n = 6
    def f(s): return lambda u, v: (s * t * (math.sin(math.pi * u) ** .45) * (1 - v ** 3) + .3 * math.sin(9 * u + 7 * v + i) + 1.1 * v * v, (w - .6 * math.sin(math.pi * v)) * (2 * u - 1), h * v)
    U = SPOT['bag%d' % i]
    for s in (-1, 1):
        g = f(s); V = [g(a / n, b / n) for b in range(n + 1) for a in range(n + 1)]; F = [[b * 7 + a, b * 7 + a + 1, b * 7 + a + 8, b * 7 + a + 7] for b in range(n) for a in range(n)]
        m.add(V, F, 'Pharm', uv=[[(lin(U[0], U[2], (k % 7) / n), lin(U[1], U[3], (k // 7) / n)) for k in q] for q in F], smooth=True) if s < 0 else m.add(V, F, 'Plain', (.62, .61, .56), smooth=True)
    return m

def backshelf():
    """Behind the counter: pigeon holes for what is ready, drawers pulled out and emptied, a sink, the little fridge under the counter."""
    m = Model('Pharm_Back'); r = random.Random(9); x, y0, y1 = L - 34, -60, W - 4; wh = (.42, .43, .38)
    m.box((x - 14, y0, 86), (L - 1, y1, 90), 'Formica', (.5, .5, .42), .8, along=1); m.box((x - 6, y0 + 2, 9), (L - 1, y1, 86), 'Enamel', wh, .5); m.box((x - 2, y0 + 4, 0), (L - 1, y1, 9), 'Plain', DARK, .2)
    for i in range(7):
        a = y0 + 6 + i * 56
        for j in range(3):
            z = 14 + 24 * j; o = r.choice((0, 0, 0, 9, 15)) if (i, j) != (1, 2) else 18
            m.box((x - 7.4 - o, a, z), (x - 6 - o, a + 52, z + 21), 'Enamel', (.46, .47, .41), .6); m.tube([(x - 7 - o, a + 18, z + 15), (x - 9.4 - o, a + 18, z + 15), (x - 9.4 - o, a + 34, z + 15), (x - 7 - o, a + 34, z + 15)], .5, 'Chrome', seg=6)
            if o: [m.box((x - 6 - o, q, z + 1), (x - 6, q + .8, z + 17), 'Enamel', (.40, .41, .36), 0) for q in (a + 1, a + 50)]; m.box((x - 6 - o, a + 1, z + 1), (x - 6, a + 51, z + 1.6), 'Enamel', (.3, .3, .27), 0)
    for i in range(8): m.box((L - 30, y0 + i * 56 - .9, 104), (L - 1, y0 + i * 56 + .9, 204), 'Enamel', wh, .3)
    for z in (104, 128, 153, 178, 204): m.box((L - 30, y0, z - .8), (L - 1, y1 - 4, z + .8), 'Enamel', wh, .3); m.box((L - 30.6, y0, z - 2.4), (L - 29.4, y1 - 4, z + 1), 'Plain', GREEN, .2)
    m.box((L - 1.6, y0, 90), (L - .6, y1, 205), 'Enamel', (.34, .35, .31), 0); G = goods(); few = [G[k] for k in ('lab1', 'lab2', 'pain', 'eye', 'lab3')]
    for j, z in enumerate((178.9, 153.9)):
        for i in range(7): fill_x(m, r, y0 + i * 56 + 2, y0 + 54 + i * 56, 26, z, few, r.choice((0, 0, .1, .35)))
    f = Model('Pharm_Fridge'); f.box((-26, -26, 2), (26, 26, 72), 'Enamel', (.60, .61, .58), 2); f.box((26.3, -25.5, 5), (30, 25.5, 71), 'Enamel', (.64, .65, .62), 1.4); f.tube([(30, 18, 54), (32.6, 18, 54), (32.6, 18, 34), (30, 18, 34)], .7, 'Chrome', seg=6); f.card(facing(1, -14, 10, 30.3, 44, 62), 'Pharm', SPOT['gauze']); f.box((30, -20, 64), (30.5, -18, 65), 'PharmNeon', bevel=0)
def fill_x(m, r, y0, y1, depth, z, goods, full):
    """fill() for a shelf at the back wall that looks to -x."""
    with put(m, (L - 3, 0, 0), (0, 0, -90)): fill(m, r, -y1, -y0, depth, z, goods, full, s=-1, room=24)

def shelves():
    G = goods(); P = SPOT['prices']; pick = lambda *k: [G[q] for t in k for q in t]
    # the two in the middle: the first was pulled over and lies against the second
    for name, seed, zs, sides in (('Pharm_ShelfA', 1, (16, 50, 82, 113), (COUGH, REST)), ('Pharm_ShelfB', 2, (16, 57, 97), (AID, WASH))):
        m = Model(name); r = random.Random(seed); A = name.endswith('A')
        with put(m, (0, 44, 0), (-34.6 if A else 0, 0, 0)), put(m, (0, -44, 0)):
            for s, k in ((-1, sides[0]), (1, sides[1])):
                bay(m, 240, s, 38, zs, 137, 'Pharm', P, r=r, drop=2 if (A and s < 0) else None)
                for j, z in enumerate(zs):
                    if A and s > 0: continue        # everything on this side has fallen out
                    if A and j == 2: continue
                    room = (zs + (137,))[j + 1] - z; fill(m, r, -118, 118, (41 if j == 0 else 36), z, pick(k), (.55, .30, .12, .2)[j] if A else (.75, .5, .22)[j] * (1 if s > 0 else .5), s, room, 1.0)
            for e in (-1, 1): m.box((min(e * 120, e * 122.5), -40, 2), (max(e * 120, e * 122.5), 40, 137), 'Enamel', (.50, .48, .39), .5); m.card(facing(e, -22, 22, e * 122.8, 104, 129), 'Pharm', SPOT['aisle1' if A else 'aisle2'])
            if A: [m.box((x - 20, -43, .5), (x + 20, 43, 3), 'Steel', (.25, .22, .19), .3) for x in (-90, 0, 90)]
    for name, n, k, full, s, seed, drop in (('Pharm_WallA', 240, (COUGH, AID), (.5, .22, .06, .25), 1, 5, 3), ('Pharm_WallB', 240, (AID, WASH), (.35, .1, .3, .12), 1, 6, None), ('Pharm_WallC', 280, (REST, WASH), (.6, .35, .45, .3), -1, 7, None)):
        m = Model(name); r = random.Random(seed); zs = (16, 52, 88, 122, 156); bay(m, n, s, 34, zs, 192, 'Pharm', P, r=r, drop=drop)
        for j, z in enumerate(zs):
            if j != drop: fill(m, r, -n / 2 + 2, n / 2 - 2, 37 if j == 0 else 32, z, pick(*k), (*full, .4)[j], s, 34, 1.0)
        for e in (-1, 1): m.box((min(e * n / 2, e * (n / 2 + 2)), min(0, s * 39), 2), (max(e * n / 2, e * (n / 2 + 2)), max(0, s * 39), 192), 'Enamel', (.50, .48, .39), .4)

def cards():
    """The rack of greeting cards, six steps high. Zero is the middle of its back, it looks to -y."""
    m = Model('Pharm_Cards'); r = random.Random(3); a = 62; wo = (.75, .72, .68)
    for e in (-1, 1): m.add([(e * a, 0, 0), (e * a, -40, 0), (e * a, -40, 26), (e * a, -14, 170), (e * a, 0, 170)] + [(e * (a - 2), y, z) for y, z in ((0, 0), (-40, 0), (-40, 26), (-14, 170), (0, 170))], [[0, 1, 2, 3, 4], [5, 6, 7, 8, 9]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)], 'Wood', wo)
    m.box((-a, -36, 3), (a, -2, 24), 'Wood', (.6, .6, .6), .4, along=0); m.box((-a, -2, 0), (a, 0, 186), 'Enamel', (.40, .38, .30), .3); m.box((-a, -5, 170), (a, 0, 188), 'Plain', (.02, .10, .06), .5); m.card(side(-1, -50, 50, -5.3, 172, 186), 'Pharm', SPOT['store'])
    for j in range(6):
        z = 27 + 23.5 * j; y = -38 + 4.4 * j; m.box((-a + 2, y, z), (a - 2, y + 7, z + 1), 'Wood', wo, .2, along=0); m.box((-a + 2, y - .5, z), (a - 2, y + .2, z + 5), 'Glass', bevel=0); m.box((-a + 2, y + 6, z), (a - 2, y + 6.8, z + 23), 'Wood', wo, .1, along=0)
        for i in range(9):
            for k in range(r.choice((0, 1, 2, 2, 3)) if r.random() < .85 else 0): x = -a + 9 + i * 13 + r.uniform(-.6, .6); t = r.gauss(0, 2); q = SPOT['card%d' % ((i * 3 + j * 5) % 8)]; y_ = y + 1 + 1.3 * k; m.card([(x + 5.6, y_, z + 1.1 + t * .1), (x - 5.6, y_, z + 1.1), (x - 5.6 - t * .3, y_ + 3.2, z + 16.8), (x + 5.6 - t * .3, y_ + 3.2, z + 16.8 + t * .1)], 'Pharm', q)
    return m

def pressure():
    """The chair that takes your blood pressure. Zero is the middle of its back on the floor, it looks to -y."""
    m = Model('Pharm_Pressure'); c, b = (.42, .45, .47), (.03, .09, .20)
    m.box((-52, -70, 0), (30, -6, 7), 'Plain', (.05, .055, .06), 1); m.box((-46, -58, 7), (22, -8, 38), 'Enamel', c, 2.5, 3)
    m.sheet(lambda u, v: (lin(-46, 20, u), lin(-62, -14, v), 44 + 3.2 * (min(1, 8 * u, 8 * (1 - u)) * min(1, 6 * v, 6 * (1 - v))) ** .5 - 1.8 * math.exp(-((u - .5) / .25) ** 2 - ((v - .45) / .3) ** 2)), 16, 14, 'Plain', (.035, .075, .12), size=(66, 48)); m.box((-46, -62, 38), (20, -12, 44.4), 'Plain', b, 1.4)
    with put(m, (0, -12, 44), (-7, 0, 0)): m.box((-42, -2, 8), (16, 5, 56), 'Enamel', c, 2.2, 3); m.sheet(lambda u, v: (lin(-39, 13, u), -2.4 - 3 * (min(1, 7 * u, 7 * (1 - u)) * min(1, 6 * v, 6 * (1 - v))) ** .5, lin(11, 53, v)), 12, 10, 'Plain', (.035, .075, .12), size=(52, 42))
    m.box((24, -66, 0), (56, -4, 72), 'Enamel', c, 2.5, 3); m.box((22, -62, 72), (58, -4, 76), 'Plain', (.05, .055, .06), 1.2)
    with put(m, (39, -44, 86), (90, 0, 0)): m.lathe([[8.2, -13], [11, -13], [11.6, -11], [11.6, 11], [11, 13], [8.2, 13], [8.2, -13]], 'Plain', (.50, .52, .53), 24, cap=False); m.lathe([[8.1, -12], [7.6, 0], [8.1, 12]], 'Wool', (.05, .06, .08), 20, cap=False)
    m.box((27, -20, 76), (56, -4, 128), 'Enamel', c, 2, 3); m.card(side(-1, 28.5, 54.5, -20.4, 98, 124), 'Pharm', SPOT['bp']); m.tube(curve([(50, -34, 82), (54, -24, 80), (52, -19, 86)], 4), .8, 'Plain', DARK, 6); m.tube(curve([(40, -3, 20), (60, -2, 3), (76, -2, 1), (82, -1, 24)], 6), .5, 'Plain', DARK, 6)
    return m

def small():
    G = goods(); r = random.Random(21); allg = list(G)
    m = Model('Pharm_Spill')        # what fell: below the first shelf, along the lane, by the window
    def drop(x, y, k=None): g = G[k or r.choice(allg)]; flat(m, g, (x, y, .1), r.uniform(0, 360))
    P = []
    def free(x, y, d=11): 
        if any(math.dist((x, y), q) < d for q in P): return False
        P.append((x, y)); return True
    for n, x, y, sx, sy, box in ((54, 600, -118, 90, 32, (450, 780, -215, -92)), (16, 470, -260, 60, 22, (420, 640, -296, -225)), (12, 860, -150, 60, 40, (760, 960, -240, -110)), (12, 420, 110, 40, 40, (380, 436, 60, 160)), (14, 640, 215, 90, 34, (500, 770, 160, 285)), (18, 610, 30, 70, 14, (500, 730, 12, 50)), (5, 200, 150, 60, 60, (90, 300, 60, 230))):
        for _ in range(n):
            for _ in range(12):
                a, b = r.gauss(x, sx), r.gauss(y, sy)
                if box[0] < a < box[1] and box[2] < b < box[3] and free(a, b): drop(a, b, r.choice(COUGH + AID) if y < 0 else None); break
    for a, b, k in ((588, -128, 'lab1'), (640, -150, 'lab2'), (520, -170, 'lab3'), (300, -262, 'lab1')):       # a jar burst: tablets
        for _ in range(26): t = r.uniform(0, 6.3); q = abs(r.gauss(0, 16)); m.at((a + q * math.cos(t), b + q * math.sin(t), 0)); m.lathe([[.52, .05], [.55, .3], [.02, .5]], 'Plain', (.80, .78, .70) if k != 'lab3' else (.55, .10, .06), 6, cap=False)
        m.at()
    for _ in range(26):         # leaflets and cards, trodden on
        a, b = r.uniform(150, 760), r.choice((r.uniform(-290, -100), r.uniform(-250, 40)))
        if a > 430 and b > -95: continue
        k = r.choice(('leaflet', 'leaflet', 'card1', 'card4', 'card7')); t = r.uniform(0, 6.3); w, h = 5.5, 7.5; C, S_ = math.cos(t), math.sin(t); m.card([(a + p * C - q * S_, b + p * S_ + q * C, .45 + r.uniform(0, .9)) for p, q in ((-w, h), (w, h), (w, -h), (-w, -h))], 'Pharm', SPOT[k])
    # crushed cartons
    for i, (a, b, t) in enumerate(((690, -262, 20), (470, 262, -30))):
        with put(m, (a, b, .2), (0, 0, t)): c = (.95, .95, .95); [m.box(p, q, 'Carton', c, .2) for p, q in (((-20, -15, 0), (20, 15, .6)), ((-20, -15, .4), (-19.4, 15, 22)), ((19.4, -15, .4), (20, 15, 19)), ((-20, -15, .4), (20, -14.4, 21)), ((-20, 14.4, .4), (20, 15, 20)))]; [m.add([(-20, e * 15, 21), (20, e * 15, 20), (22, e * 27, 14 - 3 * i), (-18, e * 26, 16)], [[0, 1, 2, 3]], 'Carton', c) for e in (-1, 1)]
    m = Model('Pharm_Dirt'); q = (SPOT['steps'], SPOT['steps2'], SPOT['steps3'], SPOT['steps'], SPOT['steps2'], SPOT['steps3'], SPOT['steps2']); r = random.Random(2)
    steps(m, 'Pharm', q, [(20, -196), (160, -215), (330, -262), (560, -250), (760, -236), (905, -224)], r); steps(m, 'Pharm', q, [(60, -170), (220, -120), (400, -190), (520, -215)], r, 70)
    for x, y, s in ((80, -190, 74), (180, -205, 60), (920, -215, 70), (300, -190, 60), (560, -230, 66), (700, 235, 60), (330, 40, 64)): t = r.gauss(-.15, .2); C, S_ = math.cos(t), math.sin(t); m.card([(x + a * s * C - b * .5 * s * S_, y + a * s * S_ + b * .5 * s * C, .22 + .03 * (s % 5)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], 'Pharm', SPOT['grime'])
    m = Model('Pharm_Shards'); shards(m, r, (48, -190), 60, (46, 32)); shards(m, r, (22, 104), 26, (9, 26), 60.2); shards(m, r, (70, 100), 34, (20, 40))
    m = Model('Pharm_Torch'); b = (.35, .27, .02)       # left burning on the floor
    with put(m, (0, 0, 2.7), (0, 90, 0)): m.lathe([[.1, -11], [1.9, -11], [2.0, -10], [2.0, 5], [2.7, 8], [2.9, 9.5], [2.9, 11], [2.5, 11.1], [2.4, 10.4]], 'Plain', b, 18, cap=False); m.lathe([[2.42, 10.5], [.1, 10.5]], 'PharmTorch', seg=16, cap=False); [m.lathe([[2.06, z], [2.12, z + .3], [2.06, z + .6]], 'Plain', DARK, 14, cap=False) for z in (-8, -6.5, -5, -3.5)]
    m = Model('Pharm_Mitten')         # a small red one
    m.sheet(lambda u, v: ((-7 + 15 * v), (3.3 + .9 * math.sin(math.pi * v)) * math.cos(2 * math.pi * u) * (1 if v < .85 else (1 - ((v - .85) / .15) ** 2 * .9)), 1.7 + 1.5 * math.sin(2 * math.pi * u) * (1 if v < .85 else (1 - ((v - .85) / .15) ** 2 * .9))), 18, 14, 'Wool', (.24, .02, .018), size=(22, 15)); m.tube([(0, 2.6, 1.6), (2.6, 5.2, 1.5), (5, 5.8, 1.4)], [1.3, 1.25, .5], 'Wool', (.24, .02, .018), 10); m.tube([(-7, 3.4 * math.cos(t), 1.7 + 1.6 * math.sin(t)) for t in np.linspace(0, 6.283, 13)[:-1]], .6, 'Wool', (.6, .57, .5), 6, closed=True)
    m = Model('Pharm_Basket'); c = (.03, .16, .10)
    for z, a, b in ((0, 19, 13), (7, 20, 14), (14, 21, 15), (21, 22, 16)): m.tube([(-a, -b, z + .6), (a, -b, z + .6), (a, b, z + .6), (-a, b, z + .6)], .6 if z < 21 else 1.1, 'Plain', c, 6, closed=True)
    for i in range(12): e = lin(-1, 1, i / 11); m.box((e * 19 - .4, -13.4, 0), (e * 19 + .4, 13.4, .7), 'Plain', c, 0); [m.tube([(e * 19, s * 13, .6), (e * 22, s * 16, 21)], .4, 'Plain', c, 4) for s in (-1, 1)]
    for i in range(8): e = lin(-1, 1, i / 7); [m.tube([(s * 19, e * 13, .6), (s * 22, e * 16, 21)], .4, 'Plain', c, 4) for s in (-1, 1)]
    m.tube([(-20, -16, 21), (-14, -20, 24), (14, -20, 24), (20, -16, 21)], .5, 'Chrome', seg=6)
    m = Model('Pharm_Emergency'); m.box((-17, -9, 0), (17, 0, 14), 'Plain', (.62, .60, .50), 1.4); m.box((11, -9.5, 3), (13, -8.8, 5), 'PharmLed', bevel=0)      # battery lamp: looks to -y, down
    for x, t in ((-10, -30), (10, 8)):
        with put(m, (x, -6, 17), (62, 0, t)): m.lathe([[2.5, -4], [5.6, 2], [6, 3], [6, 3.6]], 'Plain', (.12, .12, .11), 18, cap=False); m.lathe([[5.7, 3.2], [3, 3.9], [.1, 4.2]], 'PharmEmergency', seg=16, cap=False)
    m = Model('Pharm_Glasses')      # a turning stand of reading glasses, zero on the floor
    m.lathe([[20, 0], [20, 2], [16, 3.5], [3, 5], [2, 8], [2, 60]], 'Steel', (.4, .4, .4), 24); m.lathe([[14, 60], [14, 61]], 'Plain', (.05, .1, .08), 6); m.lathe([[13, 60], [13, 168], [15, 170], [15, 180], [2, 181]], 'Enamel', (.40, .42, .36), 4, cap=True); rr = random.Random(5)
    for s in range(4):
        with put(m, (0, 0, 0), (0, 0, 45 + 90 * s)):
            for j in range(8):
                if rr.random() < .35: continue
                z = 72 + 12 * j; c = rr.choice((DARK, (.10, .04, .015), (.25, .02, .02), (.03, .05, .15))); m.box((9, -7, z - 1.6), (11.5, 7, z - 1), 'Plain', (.5, .5, .5), 0)
                for e in (-1, 1): m.tube([(12.2, e * 3.3 + 2.5 * math.cos(t), z + 1.8 * math.sin(t)) for t in np.linspace(0, 6.283, 11)[:-1]], .24, 'Plain', c, 5, closed=True); m.tube([(12.2, e * 5.8, z + .6), (9.2, e * 6, z + .6)], .2, 'Plain', c, 4)
                m.tube([(12.3, -.9, z + .4), (12.4, .9, z + .4)], .22, 'Plain', c, 4)
    m = Model('Pharm_Clock'); m.lathe([[15, 0], [16, .5], [16, 3], [15, 3.6]], 'Plain', DARK, 28)
    u0, v0, u1, v1 = SPOT['clock']; V = [(14.8 * math.cos(t), 14.8 * math.sin(t), 3.7) for t in np.linspace(0, 6.283, 29)[:-1]]; m.add(V, [list(range(28))], 'Pharm', uv=[[(lin(u0, u1, .5 + y / 31), lin(v0, v1, .5 + x / 31)) for x, y, _ in V]]); [m.box(p, q, 'Plain', DARK, 0) for p, q in (((-1, -.35, 3.9), (8, .35, 4.0)), ((-.25, -1, 4.1), (.25, 11.5, 4.2)))]

def window_stock():
    """What was on show in the window: a small winter scene for children's medicine, half swept away."""
    m = Model('Pharm_Show'); G = goods(); r = random.Random(14)
    for x, y, k, t in ((20, -40, 'vita', 0), (20, -30, 'vita', 4), (20, -20, 'vita', -3), (20, 172, 'child', 0), (20, 183, 'child', 6), (20, 194, 'child', 0), (20, 205, 'child', -5)):
        with put(m, (x, y, 60.1), (0, 0, 180 + t)): G[k].make(m)
    for y, k, t in ((-35, 'vita', 0), (-25, 'vita', -5), (178, 'child', 3), (199, 'child', 0)):
        with put(m, (20, y, 60.2 + G[k].h), (0, 0, 180 + t)): G[k].make(m)
    [flat(m, G[k], (x, y, 60.1), t) for x, y, k, t in ((26, 128, 'child', 40), (34, 60, 'vita', 100), (22, 20, 'child', 200), (30, 224, 'child', 160))]
    m.sheet(lambda u, v: (4 + 36 * v, lin(-54, 254, u), 60.15 + .35 * math.sin(u * 50) * math.sin(v * 9) + .3), 40, 6, 'Wool', (.75, .78, .80), size=(300, 36))      # cotton wool for snow
    m.box((20, 232, 60), (21, 256, 98), 'Carton', bevel=.1); m.card(facing(1, 233, 255, 21.2, 62, 97), 'Pharm', SPOT['poster'])
    # dead string of lights along the top
    P = [(3.5, lin(-58, 258, i / 48), 233 - 9 * abs(math.sin(math.pi * i / 12))) for i in range(49)]; m.tube(P, .3, 'Plain', (.02, .06, .03), 5); [m.tube([(p[0], p[1], p[2]), (p[0] + .6, p[1], p[2] - 3)], [.6, .2], 'Plain', c, 5) for p, c in zip(P[2::4], ((.4, .03, .02), (.5, .3, .02), (.02, .1, .3), (.02, .25, .06)) * 4)]
    return m

def build():
    shell(); street(); door(); window(); grille(); neon(); steel(); counter(); backshelf(); shelves(); cards(); pressure(); small(); window_stock(); blown('Pharm_Blown', *DOOR, 170)
    X = L / 17; D = 2 * W / 12; holes = {(i + k, j) for i, j in LAMPS for k in (0, 1)}; ceiling('Pharm_Ceiling', L, W, H, holes, {(6, 4), (11, 6)}, {(5, 4), (6, 3), (11, 7), (12, 6)}, dirt=.85); troffer('Pharm_Lamp', w=2 * X, d=D); troffer('Pharm_LampHang', hang=True, w=2 * X, d=D)
    [place('Pharm_LampHang' if (i, j) == (8, 5) else 'Pharm_Lamp', ((i + 1) * X, -W + (j + .5) * D, H)) for i, j in LAMPS if (i, j) != (13, 8)]
    G = goods(); drink = [G['lab4'], G['lab5'], G['lab3']]; cooler('Pharm_Cooler', drink, .35, None, 13, 3, SPOT['cat2'])
    for i in range(8): bag(i)
    for n in ('Shell', 'Street', 'Glass', 'Frost', 'SillSnow', 'Grille', 'Counter', 'Back', 'Spill', 'Dirt', 'Shards', 'Show', 'Blown', 'Ceiling'): place('Pharm_' + n)
    place('Pharm_Steel', id='steel_door'); place('Pharm_Door', (-8, DOOR[0] + 4, 0), 104, id='front_door'); place('Pharm_Neon', (-76, 250, 172), id='green_sign')
    place('Pharm_ShelfA', (620, -40, 0)); place('Pharm_ShelfB', (620, 100, 0)); place('Pharm_WallA', (550, -W + 1.5, 0)); place('Pharm_WallB', (794, -W + 1.5, 0)); place('Pharm_WallC', (620, W - 1.5, 0))
    place('Pharm_Pressure', (150, W - 4, 0)); place('Pharm_Cooler', (276, W - 4, 0)); place('Pharm_Cards', (404, W - 2, 0)); place('Pharm_Glasses', (34, 300, 0), 20); place('Pharm_Fridge', (884, 20, 0))
    place('Pharm_Torch', (838, -196, 0), -12, id='torch'); place('Pharm_Mitten', (232, -238, .3), 35); place('Pharm_Basket', (438, -240, .3), 28); place('Pharm_Basket', (60, -92, 0), 90); place('Pharm_Basket', (60.6, -92.8, 4.4), 91); place('Pharm_Basket', (59.6, -91.6, 8.8), 88); place('Pharm_Emergency', (440, W, 238), id='emergency_lamp')
    q = MODELS['Pharm_Clock']; q.bm.transform(R((0, -90, 0)).to_4x4()); place('Pharm_Clock', (L, -130, 214))
    n = 0; r = random.Random(4)
    for z in (104.9, 128.9):        # nobody came for them
        for i in range(7):
            for k in range(2 if (i + (z > 110)) % 3 else 1): place('Pharm_Bag%d' % ((n * 3) % 8), (L - 22 + r.uniform(-1, 3), -60 + i * 56 + 16 + k * 23 + r.uniform(-2, 2), z), r.uniform(-9, 9)); n += 1
    for i, x, y, t in ((0, 818, 176, 8), (2, 822, 199, -14), (5, 834, 188, 24)): place('Pharm_Bag%d' % i, (x, y, 112.1), t)
    p = Model('Pharm_Poster'); p.box((0, -26, 0), (.5, 26, 72), 'Plain', (.6, .6, .55), 0); p.card(facing(-1, -25.5, 25.5, -.2, .5, 71.5), 'Pharm', SPOT['poster'])
    s = Model('Pharm_Hours'); s.card(facing(1, -14, 14, 0, 0, 37), 'Pharm', SPOT['hours']); place('Pharm_Hours', (.4, -100, 124)); place('Pharm_Poster', (L - .7, -127, 112))

WARM, COLD, GREENL = (1, .66, .36), (.42, .60, 1), (.16, 1, .42)
GAME_LIGHTS = [light([438, 318, 246], 62, 900, WARM, .5, True, to=[310, 20, 60], cone=52),                              # the battery lamp over the cards: the faces
               light([-62, 158, 172], 34, 900, GREENL, .8, True, flicker=.35, phase=2, stutter=7),                        # the green sign, through grille and window
               light([850, -199, 4], 22, 460, (1, .80, .52), .6, True, to=[1000, -212, 96], cone=42),                    # the torch in front of the steel door
               light([915, -212, 128], 4.5, 320, (1, .78, .50), .1), light([395, -130, 188], 10, 480, (1, .74, .50), .1), light([130, 190, 180], 6, 400, (.80, .88, .80), .1), # what bounces off the door; the group
               light([-150, -190, 230], 26, 900, COLD, .6, False, to=[240, -170, 0], cone=40), light([690, 40, 235], 7, 620, (.52, .68, 1), .1), light([905, 120, 205], 6, 420, (.60, .74, 1), .1)]
STAGE = {'on': True, 'origin': [0, 640000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [320, 60],
         'spots': [{'at': p} for p in ([245, 8], [350, 205], [455, 15], [205, 118], [430, 224], [150, -40], [115, 190], [235, -160])],
         'shots': [{'from': [18, -314, 150], 'look': [560, 46, 136], 'fov': 68}, {'from': [742, -128, 146], 'look': [1000, -196, 130], 'fov': 54}, {'from': [440, -228, 150], 'look': [310, 62, 142], 'fov': 66}, {'from': [60, 255, 150], 'look': [530, 84, 142], 'fov': 64}],
         'trees': {'seed': 21, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-1300, -1200, 1900, 1240]], 'clear': []}, 'dry': [[-T, -W - T, -20, L + 150, W + T, 340]], 'sound': {'wind': .35}}
EXTRA = [((600, -185), 180, None)]
SHOTS = {'near_grille': ((230, 60, 140), (-20, 110, 146), 62, .8), 'near_counter': ((716, 60, 146), (840, 90, 124), 62, 1.0), 'near_lock': ((932, -195, 116), (1000, -176, 100), 52, .4), 'near_spill': ((520, -250, 120), (630, -80, 40), 64, .8), 'near_bags': ((880, 60, 140), (985, 80, 122), 58, 1.2), 'near_cards': ((330, 200, 140), (404, 320, 96), 66, .8), 'near_chair': ((190, 190, 130), (150, 320, 66), 62, 1.0),
         'top': ((60, 0, 285), (700, 0, 40), 88, 2.0), 'in': ((60, -200, 150), (900, -40, 110), 80, 1.4), 'back': ((930, -120, 150), (100, -60, 120), 80, 1.4), 'hole': ((-120, -180, 150), (300, 0, 130), 60, 1), 'near_mitten': ((290, -290, 70), (232, -238, 2), 50, 1.0), 'near_shelfb': ((520, 230, 130), (620, 110, 70), 66, 1.0)}
run(globals())
