"""The clearing where a run can end: old wood, a creek, room for a cabin. All of it has the same zero, 34 cm under the cabin's floor and at the inside of its front wall.
Blender axes here; Unreal turns y round. The door looks to -x, the creek runs along y at x = -11.
SM_Clearing_Winter (60 x 60 m, 25 cm of snow, trodden paths), SM_Clearing_WinterCreek (its ice, with the hole where they fetch water), SM_Clearing_WinterStones
SM_Clearing_Spring (needles, moss, the last snow), SM_Clearing_SpringCreek (open water), SM_Clearing_SpringStones, SM_Clearing_SpringPlants (grass, ferns and flowers, all standing where they grow)
SM_Moss_Rock1..2, SM_Moss_Log, SM_Moss_Stump, SM_Fern, SM_Tuft, SM_Flowers, SM_Spring_Birch1..2 (first leaves), SM_Water_Hole is part of the ice
layout() says where the trees stand; `python3 forest.py` writes it to clearing.json"""
from land import *
from rocks import boulder
from trees import bare, grow, SP
HALF = 30.0; LEVEL = (-5.0, 15.0, -12.0, 12.0); WATER = -.78; HOLE = (-10.6, .7)
PATHS = [[(-2.6, 0), (-5, .15), (-7.6, .2), (-9.4, .6)], [(-3.6, .05), (-3.4, -3.5), (-1.2, -7.4), (1.3, -9.9)], [(-3.8, .1), (-3.2, 4.2), (.6, 6.9), (6.5, 8.3), (10.2, 9.4)]]        # to the creek, to the woodshed, to the outhouse


def middle(y): return -11 + 1.1 * np.sin(y * .16 + .4) + .5 * np.sin(y * .37 + 1.9) - .012 * np.abs(y) ** 1.6 * .5
def creek(x, y): return np.abs(x - middle(y)) - (1.25 + .32 * noise(y, 0, 0, .23, 301) + .16 * noise(x, y, 0, .8, 302))        # < 0 in the bed
def path(x, y):
    d = np.full(np.shape(x), 99.)
    for P in PATHS:
        P = np.array(P); t = np.linspace(0, 1, 40)[:, None]; k = len(P) - 1; C = sum(math.comb(k, i) * t ** i * (1 - t) ** (k - i) * P[i] for i in range(k + 1)) * .35 + .65 * np.stack([np.interp(t[:, 0] * k, np.arange(k + 1), P[:, c]) for c in (0, 1)], -1)
        for a, b in zip(C[:-1], C[1:]): v = b - a; s = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v + 1e-9), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - s * v[0], y - a[1] - s * v[1]))
    return d


def earth(x, y):
    """the bare ground, the same in every season"""
    out = np.maximum.reduce([LEVEL[0] - x, x - LEVEL[1], LEVEL[2] - y, y - LEVEL[3], np.zeros_like(x)]); wild = ss(0, 7, out); far = np.maximum(np.abs(x), np.abs(y))
    z = wild * (.35 * fbm(x, y, 0, .11, 303, 3) + .16 * fbm(x, y, 0, .55, 304, 3)) + 1.5 * ss(7, 20, out) * (.6 + .5 * noise(x, y, 0, .07, 305)) + .018 * noise(x, y, 0, 1.3, 306)
    c = creek(x, y); deep = ss(29.5, 25, np.abs(y)); bank = ss(1.9 + .5 * noise(x, y, 0, .5, 307), -.35, c); z = z * (1 - bank) + bank * (WATER - .42 + .10 * noise(x, y, 0, 1.6, 308)) * deep + bank * (1 - deep) * z
    e = ss(HALF - 4.5, HALF - .3, far); return z * (1 - e) - .55 * e ** 3 * (far > HALF - 2)


def grid(step=.16): return patch(-HALF, HALF, -HALF, HALF, step)


def winter(n):
    p = Piece(n); X, Y = grid(); E = earth(X, Y); c = creek(X, Y); d = path(X, Y) + .10 * noise(X, Y, 0, 1.3, 311); near = ss(HALF, HALF - 3, np.maximum(np.abs(X), np.abs(Y)))
    lay = .29 + .10 * fbm(X * .5, Y, 0, .28, 312, 3) + .030 * noise(X * .35, Y, 0, 1.5, 313) + .06 * ss(1.6, .6, c) * ss(-.3, .6, c); lay = np.maximum(lay, .08)
    well = np.zeros_like(X)        # under a conifer little snow gets to the ground: a hollow round every trunk
    for k, x, y, a, s in layout(): i, j = (slice(max(0, int((v + HALF - 2.6) / .16)), int((v + HALF + 2.6) / .16) + 2) for v in (x, y)); r = np.hypot(X[i, j] - x, Y[i, j] - y); well[i, j] = np.maximum(well[i, j], ss(1.7 * s, .30, r + .22 * noise(X[i, j], Y[i, j], 0, 1.0, 320)))
    lay = lay * (1 - .82 * well)
    foot = .035 + .022 * noise(X, Y, 0, 3.1, 314) + .016 * noise(X, Y, 0, 6.5, 315); wall = ss(.34, .66, d); lay = foot * (1 - wall) + lay * wall + .05 * np.exp(-((d - .78) / .16) ** 2) * (1 + .7 * noise(X, Y, 0, 1.8, 316))
    yard = ss(2.3, 1.2, np.maximum(np.abs(X - 1.7) - 1.6, np.abs(Y + 10) - .6)) * .0; H = E + lay * near + yard; H = np.where(c < -.15, np.minimum(H, WATER - .30), H)
    G = 1 - .30 * ss(.62, .25, d) * (1 + .3 * noise(X, Y, 0, 2.6, 318)) - .18 * ss(.9, -.1, c); bare = ss(.80, 1.05, np.hypot(*np.gradient(E, .16)) + .30 * noise(X, Y, 0, 1.1, 317)) * ss(.55, .1, c)
    sheet(p, X, Y, H, -99, 'forest', np.stack([1 - np.maximum.reduce([.9 * bare, ss(.55, 1.0, well) * np.clip(.45 + .6 * noise(X, Y, 0, 1.6, 321), 0, .8), ss(.50, .25, d) * np.clip(.12 + .40 * noise(X, Y, 0, 2.6, 319), 0, .42)]), G, X * 0], -1), 95000, agg=4); return p


def ice(n):
    p = Piece(n); u, Y = patch(-2.6, 2.6, -29, 29, .11); X = u + middle(Y); c = creek(X, Y); h = np.hypot(X - HOLE[0], Y - HOLE[1]) - .56 - .16 * noise(X, Y, 0, 1.6, 321) - .10 * noise(X, Y, 0, 4.5, 324); snow = np.clip(.62 + .75 * fbm(X, Y * .6, 0, .42, 322, 3), 0, 1) * ss(.15, .8, h); snow = np.maximum(snow, ss(-.6, .1, c))
    H = WATER + .02 * noise(X, Y, 0, .8, 323) + .075 * snow + .10 * ss(-.45, .3, c) + .045 * np.exp(-((h - .12) / .10) ** 2); H = np.where(h < 0, WATER - .16, H); keep = np.where(c > .75, -9, H)
    sheet(p, X, Y, np.where(keep < -5, -5, keep), -4, 'ice', np.stack([snow, np.where(h < .02, .45, 1), X * 0], -1), 26000) if False else _cut(p, X, Y, H, c < .75, 'ice', np.stack([snow, np.where(h < .02, .45, 1), X * 0], -1), 26000)
    x, y = patch(-.95, .95, -.95, .95, .1); sheet(p, x + HOLE[0], y + HOLE[1], x * 0 + WATER - .09, -99, 'brook', (0, .35, 0)); R = np.random.default_rng(327)
    for i in range(6):        # what was chopped out lies round it
        a = R.uniform(0, 6.283); d = R.uniform(1.0, 1.5); s = R.uniform(.12, .26); m = int(R.integers(4, 7)); t = np.sort(R.uniform(0, 6.283, m)) if i % 2 else (np.arange(m) + R.uniform(-.3, .3, m)) * 6.283 / m; o = np.stack([np.cos(t) * s, np.sin(t) * s * R.uniform(.6, 1), 0 * t], -1); h = R.uniform(.035, .06); V = np.concatenate([o, o * .93 + (0, 0, h), [(0, 0, 0), (0, 0, h)]]); F = [f for k in range(m) for f in ((k, (k + 1) % m, m + (k + 1) % m), (k, m + (k + 1) % m, m + k), (2 * m + 1, m + k, m + (k + 1) % m))]; q = Piece('q'); q.add(V, F, 'ice', np.tile((.25, 1, 0), (len(V), 1))); q.move(turn('x', R.uniform(-22, 22))); q.move((HOLE[0] + d * math.cos(a), HOLE[1] + d * math.sin(a), WATER + .07)); p.join(q)
    return p


def _cut(p, X, Y, H, keep, mat, col, tris):
    """a height field, only where `keep` says so"""
    import fast_simplification as fs; from scipy.spatial import cKDTree
    V = np.stack([X, Y, H], -1).reshape(-1, 3); F = quads(*X.shape); F = F[keep.ravel()[F].all(1)]; i, F = np.unique(F, return_inverse=True); V, F, col = V[i], F.reshape(-1, 3), col.reshape(-1, 3)[i]; F = F if np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]])[2] > 0 else F[:, ::-1]
    if len(F) > tris: W, F = fs.simplify(V.astype(np.float32), F.astype(np.int32), 1 - tris / len(F), agg=4); col = col[cKDTree(V).query(W)[1]]; V = W
    p.add(V, F, mat, col)


def stones(n, green):
    """what lies in and beside the creek"""
    p = Piece(n); R = np.random.default_rng(331); made = [boulder('s', s, 340 + i, .05 if max(s) < .7 else .08, t, skirt=False, snow=.03 if green else .13) for i, (s, t) in enumerate((((.38, .30, .22), 900), ((.55, .42, .30), 1100), ((.85, .62, .48), 1800), ((.30, .26, .20), 700)))]
    for i in range(46):
        y = R.uniform(-25, 25); s = R.choice((-1, 1)); x = float(middle(y)) + s * R.uniform(.7, 1.9)
        if np.hypot(x - HOLE[0], y - HOLE[1]) < 1.6 or path(np.array([x]), np.array([y]))[0] < .8: continue
        k = int(R.choice(4, p=(.35, .25, .12, .28))); z = float(max(earth(np.array([x]), np.array([y]))[0], WATER - .25)); q = Piece('q'); q.V, q.N, q.C, q.F, q.U, q.M, q.n = [v.copy() for v in made[k].V], list(made[k].N), list(made[k].C), list(made[k].F), list(made[k].U), list(made[k].M), made[k].n
        q.move(turn('z', R.uniform(-40, 40) if not green else R.uniform(0, 360))); q.move((x, y, z + .10)); p.join(q)
    for i in range(260 if green else 0):        # pebbles where the water meets the bank
        y = R.uniform(-24, 24); s = R.choice((-1, 1)); x = float(middle(y)) + s * R.uniform(.9, 1.75); r = R.uniform(.03, .10); z = max(float(earth(np.array([x]), np.array([y]))[0]), WATER - .06); pebble(p, R, (x, y, z + r * .25), r)
    return mossy(p) if green else p


_ICO = None
def pebble(p, R, at, r, mat='rock', flat=.62):
    global _ICO
    if _ICO is None: from scipy.spatial import ConvexHull; g = (1 + 5 ** .5) / 2; V = np.array([(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(b * g, 0, a) for a in (-1, 1) for b in (-1, 1)]) / np.hypot(1, g); F = ConvexHull(V).simplices; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = np.where(((n * V[F[:, 0]]).sum(1) > 0)[:, None], F, F[:, ::-1]); _ICO = V, F
    V, F = _ICO; V = V * R.uniform(.72, 1.15, (12, 1)) * np.array((1, R.uniform(.65, 1), flat)) * r; p.add(V @ turn('z', R.uniform(0, 360))[:3, :3].T + at, F, mat, np.tile((0, R.uniform(.7, 1), 0), (12, 1)))


def mossy(p, most=.9):
    """what was snow becomes moss, thin and broken"""
    A = {'rock': 'mossrock', 'bark': 'mossbark', 'birch': 'mossbark'}; p.M = [A.get(m, m) for m in p.M]
    for V, C, N in zip(p.V, p.C, p.N): m = np.clip(C[:, 0] * most * ss(-.35, .35, noise(V[:, 0], V[:, 1], V[:, 2], 1.6, 351) + .4 * N[:, 2] - .1), 0, 1); C[:, 2] = np.maximum(C[:, 2], m); C[:, 0] = 0
    return p


def spring(n):
    p = Piece(n); X, Y = grid(); E = earth(X, Y); c = creek(X, Y); d = path(X, Y) + .12 * noise(X, Y, 0, 1.3, 311); shade = np.clip(ss(5, 14, np.maximum.reduce([LEVEL[0] - X, X - LEVEL[1] + 3, LEVEL[2] - Y + 3, Y - LEVEL[3] + 3])), 0, 1)
    f = fbm(X, Y, 0, .22, 361, 4); snow = ss(.42, .70, f + .42 * shade - .22) * ss(.5, 1.6, d) * ss(.2, 1.4, c) * ss(1.2, 2.4, np.maximum(np.abs(X - 3.2) - 4.2, np.abs(Y) - 3.4)); thick = snow ** .38 * (.07 + .13 * np.clip(f + .3 * shade, 0, 1)) * (1 + .25 * noise(X, Y, 0, 1.6, 365)); damp = ss(.18, .42, f + .42 * shade - .22) * (1 - snow); g = fbm(X, Y, 0, .5, 362, 4)
    green = np.clip(ss(-.45, .55, g + .55 * ss(5, 1, c) + .25 - .35 * shade), 0, 1) * ss(.25, .8, d) * (1 - .9 * snow); bed = ss(.25, -.2, c); tread = ss(.6, .2, d); H = E + thick + .035 * green * (1 + noise(X, Y, 0, 3, 363)) - .035 * tread + .012 * noise(X, Y, 0, 5, 364)
    wet = np.maximum(ss(.9, .1, c), .6 * tread); sheet(p, X, Y, H, -99, 'forest', np.stack([np.clip(snow * 1.35 - .30 * ss(.2, .9, noise(X, Y, 0, 1.9, 366)) - .25 * (1 - snow), 0, 1), 1 - np.maximum(.45 * wet, .28 * damp) - .13 * snow * ss(-.3, .8, noise(X, Y, 0, .8, 367)), green * (1 - bed)], -1), 95000, agg=4); return p


def water(n):
    p = Piece(n); u, Y = patch(-2.4, 2.4, -29, 29, .14); X = u + middle(Y); c = creek(X, Y); H = WATER + .12 + .012 * noise(X, Y * .4, 0, 1.8, 371) + .02 * np.sin(Y * .5); _cut(p, X, Y, H, c < 1.2, 'brook', np.stack([X * 0, 1 - 0 * X, X * 0], -1), 9000); return p


# ---- what grows
def blades(p, R, at, n, h, spread, mat='grass', w=.004, lean=.5):
    """thin leaves of grass, seen from both sides"""
    k = 4; t = np.linspace(0, 1, k); a = R.uniform(0, 6.283, n); r = spread * R.random(n) ** .6; L = h * R.uniform(.45, 1.1, n); b = a + R.normal(0, .7, n); le = lean * R.uniform(.3, 1.2, n); base = np.stack([np.cos(a) * r, np.sin(a) * r, 0 * r - .02], -1) + at; d = np.stack([np.cos(b), np.sin(b), 0 * b], -1); s = np.stack([-np.sin(b), np.cos(b), 0 * b], -1)
    P = base[:, None] + d[:, None] * (le * L)[:, None, None] * (t ** 2)[None, :, None] + np.array((0, 0, 1.)) * (L[:, None] * (t - .35 * le[:, None] * t ** 3))[..., None]; W = w * (1 - .92 * t ** 1.5) * R.uniform(.7, 1.4, n)[:, None]; V = np.stack([P - s[:, None] * W[..., None], P + s[:, None] * W[..., None]], 2).reshape(-1, 3)
    F = (np.arange(n)[:, None, None] * 2 * k + quads(k, 2)[None]).reshape(-1, 3); g = np.repeat(np.clip(.38 + .62 * t, 0, 1)[None], n, 0); C = np.stack([g * 0, g, g * 0], -1).repeat(2, 1).reshape(-1, 3); UV = np.stack([np.repeat((t * L[:, None] / .5)[..., None], 2, -1), np.broadcast_to(np.array((0, .02)), (n, k, 2)) + R.random(n)[:, None, None]], -1).reshape(-1, 2)
    N = np.repeat((d * .45 + (0, 0, .9))[:, None], 2 * k, 1).reshape(-1, 3); p.add(V, F, mat, C, N, UV); p.add(V, F[:, ::-1], mat, C, N, UV)


def fern(p, R, at, size=.55, fronds=9):
    for i in range(fronds):
        a = 6.283 * (i + R.uniform(-.3, .3)) / fronds; L = size * R.uniform(.7, 1.15); d = np.array((math.cos(a), math.sin(a), 0)); s = np.array((-d[1], d[0], 0)); m = 13; t = np.linspace(0, 1, m); C = np.asarray(at) + d * (L * .85 * t ** 1.25)[:, None] + np.array((0, 0, 1.)) * (L * (1.15 * t - .85 * t ** 2.4))[:, None]; w = L * .24 * np.sin(np.pi * np.clip(t * .92 + .08, 0, 1)) ** .8
        V, F = [], []
        for j in range(1, m):        # leaflets, a pair at each step
            for q in (-1, 1): b = C[j] - (C[j] - C[j - 1]) * .42; e = C[j] + s * q * w[j] + (C[j] - C[j - 1]) * .9 - (0, 0, .12 * w[j]); k = len(V); V += [b, C[j], e]; F.append((k, k + 1, k + 2) if q > 0 else (k + 1, k, k + 2))
        V = np.array(V); F = np.array(F); g = np.tile((0, .85, 0), (len(V), 1)); g[2::3, 1] = 1; N = np.tile(np.array((0, 0, 1.)) + d * .3, (len(V), 1)); UV = V[:, :2] / .3 + V[:, 2:3]; p.add(V, F, 'leaf', g, N, UV); p.add(V, F[:, ::-1], 'leaf', g * .8, N, UV); tube(p, C, np.linspace(.004, .001, m), 'grass', 3, 0, False)


def flower(p, R, at, h=.14):
    """wood anemone: three leaves, one white flower"""
    top = np.asarray(at) + (R.normal(0, .015), R.normal(0, .015), h * R.uniform(.7, 1.2)); mid = np.asarray(at) * .4 + top * .6; tube(p, [np.asarray(at) - (0, 0, .02), mid, top], .0012, 'grass', 3, 0, False)
    def star(c, k, r, mat, up, off):
        a = np.arange(k) * 6.283 / k + off; V = [];
        for q in a: u = np.array((math.cos(q), math.sin(q), up)); s = np.array((-u[1], u[0], 0)); V += [c, c + u * r * .55 + s * r * .24, c + u * r, c + u * r * .55 - s * r * .24]
        F = np.array([(4 * i + x, 4 * i + y, 4 * i + z) for i in range(k) for x, y, z in ((0, 2, 1), (0, 3, 2))])[:, ::-1]; V = np.array(V); N = np.tile((0, 0, 1.), (len(V), 1)); g = np.tile((0, 1, 0), (len(V), 1)); UV = V[:, :2] / .3; p.add(V, F, mat, g, N, UV); p.add(V, F[:, ::-1], mat, g * .85, N, UV)
    star(mid, 3, .045, 'leaf', .15, R.uniform(0, 6)); star(top, 6, .020, 'petal', .35, R.uniform(0, 6))


def plants(n):
    p = Piece(n); R = np.random.default_rng(381); at = lambda x, y: np.array((x, y, float(earth(np.array([x]), np.array([y]))[0]) + .02)); C = R.uniform(-21, 21, (5200, 2)); c, d = creek(C[:, 0], C[:, 1]), path(C[:, 0], C[:, 1]); g = fbm(C[:, 0], C[:, 1], 0, .5, 362, 4); f = fbm(C[:, 0], C[:, 1], 0, .22, 361, 4); hut = np.maximum(np.abs(C[:, 0] - 3.2) - 3.9, np.abs(C[:, 1]) - 3.4)
    ok = (d > .55) & (c > .35) & (hut > .1) & (f < .30) & (g > -.15); C, c, g = C[ok], c[ok], g[ok]; close = np.hypot(C[:, 0] + 4, C[:, 1]); i = np.argsort(close + R.uniform(0, 14, len(C)))[:1050]; C, c, g = C[i], c[i], g[i]
    for (x, y), q, w in zip(C, c, g):
        u = R.random(); wet = q < 1.6
        if u < (.80 if not wet else .72): blades(p, R, at(x, y), int(R.integers(7, 15)), R.uniform(.09, .20) * (1.5 if wet else 1), R.uniform(.04, .11))
        elif u < .87 and max(abs(x), abs(y)) > 6 and w > 0: fern(p, R, at(x, y), R.uniform(.28, .50), 6)
        else: [flower(p, R, at(x + R.normal(0, .14), y + R.normal(0, .14))) for _ in range(int(R.integers(3, 8)))]
    return p


def single(n, what):
    p = Piece(n); R = np.random.default_rng(len(n) * 7)
    if what == 'tuft': blades(p, R, (0, 0, 0), 70, .26, .14)
    if what == 'fern': fern(p, R, (0, 0, 0), .62, 11)
    if what == 'flowers': [flower(p, R, (*(R.normal(0, .16, 2)), 0)) for _ in range(26)]; blades(p, R, (0, 0, 0), 24, .12, .3)
    return p


def birch(n, seed, h):
    """first leaves"""
    p = Piece(n); bare(p, 'birch', seed, h=h, snow=0.0); [C.__setitem__((slice(None), 0), 0) for C in p.C]; R = np.random.default_rng(seed); V = np.concatenate(p.V); r = np.hypot(V[:, 0], V[:, 1]); T = V[(V[:, 2] > h * .3) & (r > .35)]; T = T[R.choice(len(T), 3400)]; m = len(T); a = R.uniform(0, 6.283, m); L = R.uniform(.030, .060, m); d = np.stack([np.cos(a), np.sin(a), R.uniform(-1.1, .1, m)], -1); d /= np.linalg.norm(d, axis=1, keepdims=True); s = np.cross(d, R.normal(size=(m, 3))); s /= np.linalg.norm(s, axis=1, keepdims=True)
    Q = np.stack([T, T + d * (L * .5)[:, None] + s * (L * .34)[:, None], T + d * L[:, None], T + d * (L * .5)[:, None] - s * (L * .34)[:, None]], 1).reshape(-1, 3); F = (np.arange(m)[:, None, None] * 4 + np.array(((0, 1, 2), (0, 2, 3)))).reshape(-1, 3); N = np.repeat(np.cross(d, s) * .4 + (0, 0, .7), 4, 0); G = np.repeat(np.stack([0 * a, R.uniform(.7, 1, m), 0 * a], -1), 4, 0); UV = Q[:, :2] / .3; p.add(Q, F, 'leaf', G, N, UV); p.add(Q, F[:, ::-1], 'leaf', G * .85, N, UV); return p


def mosslog(n):
    p = Piece(n); R = np.random.default_rng(391); P, r, _ = grow(R, (-2.4, 0, .16), (1, .05, .0), 4.8, .23, 12, 0, .03, 0, .5, .72); r = r * (1 + .10 * R.normal(size=len(r))); P[:, 2] = .13; tube(p, P, r, 'bark', 16, .03, True, .9)
    for i in range(7): k = int(R.integers(2, 11)); a = R.uniform(.3, 2.8); Q, u, _ = grow(R, P[k], (R.normal(0, .4), math.cos(a), math.sin(a)), R.uniform(.30, .9), .035, 5, 0, .15); tube(p, Q, u, 'bark', 6, .004, True)
    return mossy(p, 1.0)


def stump(n): from trees import BUILD as T; p = T['SM_Stump_Cut'](n); k = [i for i, C in enumerate(p.C) if not (C[:, 0] > .9).all()]; q = Piece(n); M = np.array(p.M, object); a = 0; [(q.add(p.V[i], p.F[i] - sum(len(v) for v in p.V[:i]), 'x' if 0 else str(M[sum(len(f) for f in p.F[:i])]), p.C[i], p.N[i], p.U[i].reshape(-1, 2) if 0 else None)) for i in k]; return mossy(q)


def layout():
    """(name, x, y, yaw, size) of the trees, Blender axes; the winter name and the spring name of each"""
    R = np.random.default_rng(401); out = []; W = ('Old1', 'Old2', 'Mid', 'Thin', 'Lean'); taken = []
    for i in range(9000):
        x, y = R.uniform(-29, 29, 2); edge = max(LEVEL[0] - 1.5 - x, x - LEVEL[1] + 1.0, LEVEL[2] + .5 - y, y - LEVEL[3] + .5)
        if edge < 1.2 or creek(np.array([x]), np.array([y]))[0] < 2.3 or (-19.5 < x < -10 and -8 < y < 3.5) or path(np.array([x]), np.array([y]))[0] < 1.6: continue
        near = 2.2 if edge > 6 else 2.8
        if any((x - a) ** 2 + (y - b) ** 2 < near ** 2 for a, b in taken): continue
        taken.append((x, y)); k = R.choice(5, p=(.33, .24, .20, .17, .06)); out.append((W[k], round(x, 2), round(y, 2), int(R.uniform(-15, 15)), round(R.uniform(.86, 1.12), 2)))
        if len(out) == 150: break
    return out


def outside():
    """(number, x, y, yaw, size): the wood round the ground, 30 to 70 m from the middle"""
    R = np.random.default_rng(411); out = []
    while len(out) < 420:
        a, r = R.uniform(0, 6.283), 30 + 40 * R.random() ** 1.1; x, y = r * 1.05 * np.cos(a), r * 1.05 * np.sin(a)
        if max(abs(x), abs(y)) > 30.5 and all((x - q[1]) ** 2 + (y - q[2]) ** 2 > 5 for q in out): out.append((int(R.integers(0, 99)), round(x, 2), round(y, 2), int(R.uniform(0, 360)), round(R.uniform(.8, 1.15), 2)))
    return out


def beyond(x, y): far = np.hypot(x, y); return -.42 + .5 * fbm(x, y, 0, .09, 77, 3) + 7.0 * ss(33, 74, far) * (.75 + .35 * noise(x, y, 0, .035, 78)) - .0 * far
def around(n, green):
    """the wood's ground behind the clearing, 30 to 80 m out, rising so that no sky shows between the trunks"""
    p = Piece(n); X, Y = patch(-80, 80, -80, 80, .7); q = np.maximum(np.abs(X), np.abs(Y)); H = beyond(X, Y); H = np.where(q < 28.6, -3.0, H); f = fbm(X, Y, 0, .22, 361, 3); snow = ss(.25, .55, f + .25) if green else 1 - .75 * ss(.35, .7, noise(X, Y, 0, .33, 79)); keep = (q > 27.8) & (np.hypot(X, Y) < 80); _cut(p, X, Y, H, keep, 'forest', np.stack([snow, 1 - .15 * ss(-.2, .6, noise(X, Y, 0, .5, 80)), ss(-.3, .5, noise(X, Y, 0, .3, 81)) * green], -1), 24000); return p


BUILD = {'SM_Clearing_WinterAround': lambda n: around(n, 0), 'SM_Clearing_SpringAround': lambda n: around(n, 1), 'SM_Clearing_Winter': winter, 'SM_Clearing_WinterCreek': ice, 'SM_Clearing_WinterStones': lambda n: stones(n, False), 'SM_Clearing_Spring': spring, 'SM_Clearing_SpringCreek': water, 'SM_Clearing_SpringStones': lambda n: stones(n, True), 'SM_Clearing_SpringPlants': plants,
         'SM_Moss_Rock1': lambda n: mossy(boulder(n, (1.3, .95, .7), 22, .07, 5000, skirt=False, snow=.05)), 'SM_Moss_Rock2': lambda n: mossy(boulder(n, (.8, .7, .5), 25, .05, 3500, skirt=False, snow=.04)), 'SM_Moss_Log': mosslog, 'SM_Moss_Stump': stump,
         'SM_Fern': lambda n: single(n, 'fern'), 'SM_Tuft': lambda n: single(n, 'tuft'), 'SM_Flowers': lambda n: single(n, 'flowers'), 'SM_Spring_Birch1': lambda n: birch(n, 41, 11), 'SM_Spring_Birch2': lambda n: birch(n, 43, 8)}


if __name__ == '__main__':
    import json
    S = {'Lean': 'Old2'}; json.dump({'note': 'centimetres, Unreal axes; z = height of the ground there', 'trees': [{'winter': 'SM_Deep_' + k, 'spring': 'SM_Spring_' + S.get(k, k), 'at': [round(x * 100), round(-y * 100), round(float(earth(np.array([x]), np.array([y]))[0]) * 100) - 12], 'yaw': -a, 'size': s} for k, x, y, a, s in layout()], 'outside': [[k % 4, round(x * 100), round(-y * 100), round(float(beyond(np.array([x]), np.array([y]))[0]) * 100), -a, s] for k, x, y, a, s in outside()]}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clearing.json'), 'w'), separators=(',', ':'))
