"""Sea ice, river ice and the coast. z = 0 is the top of the flat ice unless it says otherwise; the water is at -.25.
SM_Floe1..4 (loose plates 3 to 9 m), SM_IceSlab1..3 (one plate standing up), SM_IceRidge_A, _B (plates pushed up along 9 m), SM_IceRidge_Big (3.4 m high), SM_IceField (20 x 20 m, repeats), SM_IceEdge (10 m, water on +Y), SM_IceCrack (10 m along X), SM_IceHole (3 m, broken in), SM_ShoreRock1..3 (glazed), SM_IceFoot (10 m of frozen surf, land on +Y), SM_Icicles, SM_IceFall (4 m high),
SM_RiverBank (10 m, land on +Y at z = 1.3, water at -.25), SM_RiverBank_Landing (with a plank ramp 5 m wide down to z = .50, posts for a ferry cable at x = -2.9 and 2.9, rings at z = 1.35)"""
from land import *
from rocks import stone, foot, face, boulder


def plate(b, c, M, size, th, seed, sides=7):
    R = np.random.default_rng(seed); q = [(b.X - c[0]) * M[0, j] + (b.Y - c[1]) * M[1, j] + (b.Z - c[2]) * M[2, j] for j in range(3)]; w = .07 * size * fbm(q[0], q[1], q[2] * .5, 1.6 / size, seed, 3); F = np.full(b.X.shape, -9., np.float32); a = np.sort(np.linspace(0, 6.283, sides + 1)[:-1] + R.uniform(-.35, .35, sides))
    for t in a: F = np.maximum(F, q[0] * math.cos(t) + q[1] * math.sin(t) - size * R.uniform(.62, 1.0))
    return smax(F + w, np.abs(q[2]) - th / 2 + .012 * noise(q[0], q[1], 0, 2.2, seed + 3), .05)


def floe(n, s, seed, step, tris):
    b = Block((-s * 1.05, -s * 1.05, -.42), (s * 1.05, s * 1.05, .42), step); F = plate(b, (0, 0, -.14), np.eye(3), s, .36, seed, 9); d = np.clip(-F, 0, 1); F = F - .10 * np.exp(-((plate(b, (0, 0, 0), np.eye(3), s, 9, seed, 9) + .16) / .11) ** 2) * ss(-.3, .8, noise(b.X, b.Y, 0, .9, seed + 5)) * (b.Z > -.1); return b.piece(n, F, 'ice', .09, .30, .1, seed, tris)


def ridge_(n, L, H, W, seed, k, step, tris):
    R = np.random.default_rng(seed); b = Block((-L / 2 - 1.1, -W - .5, -.35), (L / 2 + 1.1, W + .5, H * 1.45), step); F = np.full(b.X.shape, 9., np.float32)
    for i in range(k):
        x = R.uniform(-L / 2, L / 2); f = 1 - .55 * abs(2 * x / L) ** 2; z = H * f * R.random() ** 1.5 * .75; y = R.normal(0, W * .26) * (1 - z / H * .6); s = R.uniform(.35, .95) * (H / 1.6) ** .4; M = (turn('z', R.uniform(-60, 60) + 180 * (R.random() < .5)) @ turn('y', R.uniform(10, 58)))[:3, :3]; c = (x, y, z); lo = np.maximum(0, ((np.array(c) - 1.5 * s - b.lo) / step).astype(int)); hi = np.minimum(F.shape, ((np.array(c) + 1.5 * s - b.lo) / step).astype(int) + 2); sl = tuple(slice(u, v) for u, v in zip(lo, hi)); t = object.__new__(Block); t.X, t.Y, t.Z = b.X[sl], b.Y[sl], b.Z[sl]; F[sl] = np.minimum(F[sl], plate(t, c, M, s, R.uniform(.12, .26), seed + i, 6))
    out = np.maximum(ss(W - .5, W + .2, np.abs(b.Y)), ss(L / 2 - .3, L / 2 + .5, np.abs(b.X)))
    F = np.minimum(F, b.Z - (H * .42 * np.exp(-(b.Y / (W * .33)) ** 2) * np.clip(1 - np.abs(2 * b.X / (L + .6)) ** 3, 0, 1) * (1 + .5 * noise(b.X, b.Y, 0, 1.2, seed)) - .08 - .5 * out)); g = .42 * H * np.exp(-((b.Y[..., 0] - .1) / (W * .48)) ** 2) * np.clip(1 - np.abs(2 * b.X[..., 0] / (L + .7)) ** 4, 0, 1) - .09; g = g - .3 * ss(W - .3, W + .3, np.abs(b.Y[..., 0])) - .3 * ss(L / 2 - .1, L / 2 + .6, np.abs(b.X[..., 0])); return b.piece(n, F, 'ice', .17, .40, .35, seed, tris, g)


def slab(n, seed, s, tilt):
    b = Block((-s * 1.7, -s * 1.35, -.25), (s * 2.1, s * 1.35, s * 1.75), .048); F = plate(b, (0, 0, s * .5), (turn('z', 8) @ turn('y', tilt))[:3, :3], s, .24, seed, 7); return b.piece(n, F, 'ice', .09, .45, .4, seed, 7000, foot(b, F, .28, .9, seed))


def field(n):
    """the same on opposite sides"""
    p = Piece(n); X, Y = patch(-10, 10, -10, 10, .20); a, c = 2 * np.pi * X / 20, 2 * np.pi * Y / 20; r = 3.18
    def q(s, k): x, y = X + 40, Y + 40; w = lambda u: ss(6, 10, np.abs(u)); f = lambda u, v: noise(u, v, 0, s, k); e = f(X, Y); wx, wy = w(X) , w(Y); ex = f(np.sign(X) * -20 + X, Y); ey = f(X, np.sign(Y) * -20 + Y); ec = f(np.sign(X) * -20 + X, np.sign(Y) * -20 + Y); hx, hy = wx * .5, wy * .5; return (e * (1 - hx) + ex * hx) * (1 - hy) + (ey * (1 - hx) + ec * hx) * hy
    d = q(.16, 1) + .5 * q(.4, 2) + .2 * q(1.1, 3); snow = ss(-.35, .15, d); H = .10 * ss(-.2, 1.2, d) + .03 * q(.9, 4) * snow + .012 * q(2.2, 5) * snow; sheet(p, X, Y, H, -99, 'ice', np.stack([snow, X * 0 + 1, X * 0], -1))
    for ax, sg in ((0, -1), (0, 1), (1, -1), (1, 1)):        # a side all round, so that it never looks like a sheet over the water
        k = 0 if sg < 0 else -1; q = (k, slice(None)) if ax == 0 else (slice(None), k); a, c, h = X[q], Y[q], H[q]; V = np.stack([np.stack([a, c, h], -1), np.stack([a, c, h * 0 - .55], -1)]); nn = np.zeros(3); nn[ax] = sg; F = quads(2, len(a)); F = F if np.cross(V[1, 0] - V[0, 0], V[1, 1] - V[0, 0]) @ nn > 0 else F[:, ::-1]; p.add(V.reshape(-1, 3), F, 'ice', np.tile((0, .9, 0), (2 * len(a), 1)), np.tile(nn, (2 * len(a), 1)))
    return p


def edge(n):
    b = Block((-5, -3.2, -.42), (5, 1.6, .5), .075); x = b.X; w = ss(3.2, 4.9, np.abs(x)); lip = .75 * noise(x, 0, 0, .5, 21) * (1 - w) + .32 * fbm(x, b.Y, b.Z, 1.4, 22, 3) * (1 - w); F = smax(b.Y - .4 - lip, b.Z + .02 - .10 * np.exp(-((b.Y - .1 - lip) / .22) ** 2) * (1 - w) + .22 * ss(-1.9, -3.0, b.Y), .05); p = b.piece(n, F, 'ice', .10, .3, .1, 23, 12000, even=w); return p


def crack(n):
    p = Piece(n); X, v = np.meshgrid(np.linspace(-5, 5, 170), np.sort(np.concatenate([np.linspace(-1.3, 1.3, 27), np.linspace(-.32, .32, 34)])), indexing='ij'); w = ss(3.4, 5, np.abs(X)); mid = (.5 * noise(X, 0, 0, .55, 24) + .16 * noise(X, 0, 0, 1.9, 25)) * (1 - w); wide = .09 + .10 * (1 + noise(X, 3, 0, .6, 26)) * (1 - w); wide = np.maximum(wide * ss(5, 3.8, np.abs(X)), .004); Y = v + mid * ss(1.3, .5, np.abs(v)); d = np.abs(Y - mid) - wide; H = np.where(d < 0, .02 + .015 * noise(X, Y, 0, 3, 29), .11 + .085 * np.exp(-(np.maximum(d, 0) / .20) ** 1.2) * (1 + .7 * noise(X, Y, 0, 1.8, 27) * (1 - w)) + .02) - .24 * ss(.55, 1.28, np.abs(Y)) - .16 * ss(4.2, 5, np.abs(X)); C = np.stack([ss(.02, .28, d + .12 * noise(X, Y, 0, 2, 28)), np.where(d < .0, .16, 1), X * 0], -1); sheet(p, X, Y, H, -99, 'ice', C, 13000); return p


def hole(n):
    b = Block((-2.4, -2.4, -.75), (2.4, 2.4, .7), .05); r = np.hypot(b.X, b.Y * 1.15) + .30 * fbm(b.X, b.Y, 0, .9, 31, 3); F = smax(1.15 - r, np.abs(b.Z + .16) - .16, .03); R = np.random.default_rng(32)
    for i in range(9): a = R.uniform(0, 6.28); q = R.uniform(.3, 1.25); F = np.minimum(F, plate(b, (math.cos(a) * q, math.sin(a) * q, -.16 + .16 * (q > .9)), (turn('z', R.uniform(0, 360)) @ turn('y', R.uniform(8, 34)))[:3, :3], R.uniform(.22, .5), .13, 33 + i, 6))
    rim = ss(1.7, 2.35, np.maximum(np.abs(b.X), np.abs(b.Y))); F = np.maximum(F, b.Z + .30 * rim); return b.piece(n, F, 'ice', .07, .35, .1, 34, 14000)


def shore(n, size, seed):
    size = np.array(size); b = Block((-size[0] * 1.7, -size[1] * 1.6, -.35), (size[0] * 1.9, size[1] * 1.6, size[2] * 1.7 + .4), .06); z = size[2] * .55; b.Z -= z; F = stone(b, np.random.default_rng(seed), size, seed); b.Z += z; coat = F - .16 * ss(.95, .1, (b.Z + .25 * noise(b.X, b.Y, 0, 1.4, seed) + .30 * noise(b.X * 2.6, b.Y * 2.6, b.Z * .3, 1.3, seed + 7)) / size[2]) * (1 + .6 * noise(b.X, b.Y, b.Z * .4, 2.0, seed + 1)); G = np.minimum(F, coat)
    return b.piece(n, G, 'rock', .13, .45, .4, seed, 9000, None, glaze=lambda V, N: ss(1.05, .75, (V[:, 2] + .25 * noise(V[:, 0], V[:, 1], 0, 1.4, seed) + .30 * noise(V[:, 0] * 2.6, V[:, 1] * 2.6, V[:, 2] * .3, 1.3, seed + 7)) / size[2]))


def icefoot(n):
    """surf that froze in layers against the beach"""
    b = Block((-5, -1.8, -.4), (5, 2.2, 1.7), .075); x = b.X; w = ss(3.4, 4.95, np.abs(x)); nz = lambda s, k: noise(x, b.Y, b.Z, s, k) * (1 - w); h = .95 + .35 * nz(.45, 41); y0 = -1.0 + .5 * nz(.4, 42); step = .16 * np.sin(b.Z * 9 + 2 * nz(.6, 43)); F = smax(-(b.Y - y0 - .45 * np.clip(b.Z, 0, 2) - step) , b.Z - h * ss(-1.2, .2, b.Y - y0 + .3) + .35 * ss(.2, 2.2, b.Y), .22) + .10 * nz(1.7, 44); return b.piece(n, F, 'ice', .14, .40, .1, 45, 15000, even=w)


def icicle(p, x, y, z, l, r, R, back=0): t = np.array((0, .08, .3, .6, .85, 1)); j = R.normal(0, .012, (6, 2)); tube(p, np.stack([x + j[:, 0] * t, y + j[:, 1] * t, z - l * t], -1), r * np.array((1.5, 1, .8, .52, .28, .04)) * R.uniform(.85, 1.15, 6), 'ice', 7, 0, False)


def icicles(n):
    p = Piece(n); R = np.random.default_rng(46); x = -1.0
    while x < 1.0: l = .10 + .62 * R.random() ** 2.2; icicle(p, x, R.normal(0, .015), 0, l, .012 + .030 * l, R); x += R.uniform(.03, .11)
    X, Y = np.meshgrid(np.linspace(-1.03, 1.03, 40), np.linspace(-.05, .05, 6), indexing='ij'); q = Piece('q'); sheet(q, X, Y, .05 * np.sqrt(np.clip(1 - (Y / .05) ** 2, 0, 1)) * (1 + .4 * noise(X, Y, 0, 3, 47)) - .01, -99); return p.join(q)


def icefall(n):
    """a frozen spring: columns of every width that run together, tips that hang free, a mound at the foot. Its sides thin out into the rock behind (y > 0)"""
    b = Block((-2.6, -1.35, -.6), (2.6, .75, 4.7), .055); x, y, z = b.X, b.Y, b.Z; R = np.random.default_rng(56); wx = x + .16 * noise(x * .6, y * .3, z, .8, 51) + .05 * noise(x, y, z, 2.6, 52); F = np.full(x.shape, 9., np.float32); side = 1 - ss(1.2, 2.45, np.abs(x + .3 * noise(z, 0, 0, .6, 54)))
    for i in range(34):
        c = R.uniform(-2.2, 2.2); f = 1 - (abs(c) / 2.5) ** 2; r = (.07 + .30 * R.random() ** 2.2) * (.5 + .6 * f); top = 4.1 - .5 * R.random() - .5 * (1 - f); low = -1 if R.random() < .62 else R.uniform(.9, 3.0); y0 = .30 - .62 * f * R.uniform(.3, 1); t = np.clip((z - low) / 1.1, 0, 1) if low > 0 else 1.0
        g = r * (1 + .22 * noise(z, i * 3.1, 0, 1.6, 57)) * t ** .6 + .30 * r * ss(1.3, 0, z); d = np.hypot(wx - c - .05 * noise(z, i, 0, .7, 58), (y - y0 + .10 * (z / 4)) * .85) - g; F = smin(F, np.maximum(d, np.maximum(z - top, low - z)), .10)
    wall = np.maximum(-y + .22 - .34 * side - .10 * noise(x, z * .3, 0, 1.4, 59), z - 4.2 - .25 * noise(x, 0, 0, 1.1, 60)) + .6 * (1 - side); mound = (np.sqrt((x / 2.0) ** 2 + ((y - .15) / 1.15) ** 2 + ((z + .45) / 1.15) ** 2) - 1) * .9 + .14 * fbm(x, y, z, 1.2, 61, 3); F = smin(smin(F, np.maximum(wall, y - .5), .12), mound, .22); F = np.maximum(F, y - .6) + .02 * noise(x, y, z * .4, 5, 62); return b.piece(n, F.astype(np.float32), 'ice', .11, .55, .1, 55, 18000)


def bank(n, landing):
    p = Piece(n); X, Y = patch(-5, 5, -2.6, 3.0, .10); w = ss(3.4, 5, np.abs(X)); k = (1 - ss(1.9, 3.2, np.abs(X))) if landing else X * 0; s = Y + .45 * noise(X, 0, 0, .5, 61) * (1 - w) * (1 - k); natural = -.45 + 1.75 * ss(-1.5, 1.2, s) ** .8 + .10 * fbm(X, Y, 0, .9, 62, 3) * (1 - w); ramp = np.clip(.50 + (Y + 2.2) * .80 / 4.4, .1, 1.3) - .13; H = natural * (1 - k) + np.minimum(natural - .25, ramp - .34) * k; bare = np.maximum(ss(.72, .98, np.gradient(H, axis=1) / .10 + .35 * noise(X, Y, 0, 1.3, 63) * (1 - w)) * (1 - k), 0); wet = ss(.25, -.05, H); sheet(p, X, Y, H, -99, 'soil', np.stack([np.clip(1 - bare - .3 * wet, 0, 1), X * 0 + 1, wet * .9], -1))
    b = Block((-5, -2.58, -.62), (5, .3, .25), .06); wb = ss(3.4, 4.95, np.abs(b.X)); front = -2.12 + (.34 * noise(b.X, 0, 0, .55, 71) + .20 * fbm(b.X, b.Y, b.Z, 1.7, 72, 3)) * (1 - wb); b.piece('', np.maximum(smax(front - b.Y, b.Z + .10 - .05 * noise(b.X, b.Y, 0, .9, 73) * (1 - wb), .05), -(b.Z + .55)).astype(np.float32), 'ice', .05, .4, .1, 74, 7000, even=wb, into=p)      # ice along the shore, broken off at the water
    p.add(np.concatenate([np.stack([X[:, -1], Y[:, -1], H[:, -1]], -1), np.stack([X[:, -1], Y[:, -1], H[:, -1] * 0 - .6], -1)]), quads(2, len(X))[:, ::-1], 'soil', np.tile((1, .9, 0), (2 * len(X), 1)), np.tile((0, 1, 0), (2 * len(X), 1)))      # closed at the back
    R = np.random.default_rng(64)
    for i in range(9):
        x, y = R.uniform(-4.2, 4.2), R.uniform(-1.8, -.5)
        if landing and abs(x) < 3.1: continue
        q = boulder('s', ((.42, .34, .27), (.60, .42, .34))[i % 2], 70 + i % 3, .045, 1600, skirt=False, snow=.10); q.move(turn('z', R.uniform(-15, 15))); p.join(q, shift((x, y, float(np.interp(y, Y[0], H[int((x + 5) / .1)])) + .05)))
    if landing:
        for i in range(17): y = -2.2 + 4.4 * i / 16; z = .50 + (y + 2.2) * .80 / 4.4; bar(p, (-2.5 + R.normal(0, .04), y, z), (2.5 + R.normal(0, .04), y + R.normal(0, .02), z), .24, .07, 'wood', up=(0, -.179, .984), edge=.01, seed=i, rough=.008, n=4)
        for x in (-2.2, 0, 2.2): bar(p, (x, -2.35, .35), (x, 2.3, 1.20), .20, .20, 'wood', edge=.015, seed=int(x + 9))
        for x in (-2.9, 2.9):
            for y, h in ((-2.1, 1.2), (-.3, 1.75)): tube(p, [(x, y, -.9), (x + .02, y, .9), (x + .02, y, h)], [.13, .125, .12], 'wood', 12, .08, True, .75, 0, .7)
            tube(p, [(x, -.3 + .19 * math.cos(a), 1.35 + .02 * math.sin(a * 3)) if False else (x + .02 + .15 * math.cos(a), -.3 + .15 * math.sin(a), 1.35) for a in np.linspace(0, 6.283, 13)], .02, 'rust', 6, .012, False); tube(p, [(x + .02, -.43, 1.35), (x + .02, -.53, 1.33), (x + .02, -.53, 1.25), (x + .02, -.43, 1.27)], .014, 'rust', 5)
        X, Y = patch(-2.5, 2.5, -2.1, 2.2, .05); lane = np.abs(np.abs(X) - .8) + .22 * noise(X, Y, 0, .9, 65) + .07 * noise(X, Y, 0, 4, 66); T = .54 + (Y + 2.2) * .80 / 4.4; sheet(p, X, Y, T + (.095 * np.sqrt(np.clip((lane - .20) / .16, 0, 1)) * (1 + .25 * noise(X, Y, 0, 1.7, 67)) - .03 * ss(.22, .14, lane)) * np.sqrt(np.clip((np.minimum(2.47 - np.abs(X), np.minimum(Y + 2.1, 2.2 - Y)) + .05 * noise(X, Y, 0, 2.6, 68)) / .13, 0, 1)) * ss(0, .035, np.minimum(2.5 - np.abs(X), np.minimum(Y + 2.1, 2.2 - Y))) - .018, -99)
    return p


BUILD = {'SM_Floe1': lambda n: floe(n, 1.6, 1, .050, 5000), 'SM_Floe2': lambda n: floe(n, 2.4, 2, .065, 7000), 'SM_Floe3': lambda n: floe(n, 3.4, 3, .085, 8000), 'SM_Floe4': lambda n: floe(n, 4.8, 4, .11, 10000), 'SM_IceRidge_A': lambda n: ridge_(n, 9, 1.5, 1.9, 11, 46, .060, 20000), 'SM_IceRidge_B': lambda n: ridge_(n, 9, 1.0, 1.6, 12, 38, .055, 18000), 'SM_IceRidge_Big': lambda n: ridge_(n, 11, 3.0, 3.2, 13, 70, .085, 26000), 'SM_IceSlab1': lambda n: slab(n, 14, .9, 62), 'SM_IceSlab2': lambda n: slab(n, 15, 1.3, 48), 'SM_IceSlab3': lambda n: slab(n, 16, 1.1, 74), 'SM_IceField': field, 'SM_IceEdge': edge, 'SM_IceCrack': crack, 'SM_IceHole': hole,
         'SM_ShoreRock1': lambda n: shore(n, (1.2, .9, .8), 17), 'SM_ShoreRock2': lambda n: shore(n, (1.7, 1.3, 1.2), 18), 'SM_ShoreRock3': lambda n: shore(n, (.8, 1.0, .55), 19), 'SM_IceFoot': icefoot, 'SM_Icicles': icicles, 'SM_IceFall': icefall, 'SM_RiverBank': lambda n: bank(n, 0), 'SM_RiverBank_Landing': lambda n: bank(n, 1),
         'SM_SeaCliff': lambda n: face(n, 16, 11, 5.5, 36, .15, 30000, .30, 2.8, end=10, toe=False, glaze=lambda V, N: ss(2.6, .6, V[:, 2] + .8 * noise(V[:, 0], 0, 0, .8, 37)))}
