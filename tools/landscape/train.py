"""The railway of the train ending. The track runs along X with its middle at y = 0, the field is z = 0, the top of the rails z = .55, as in track.py. Blender axes; Unreal turns y round.
SM_Yard_Ground (100 x 60 m of snow with three beds and the trodden paths), SM_Yard_Rails (all its rails and points), SM_Buffer and SM_Buffer_Snow (the end of a track), SM_Switch_Stand
   main track y = 0; siding y = -5; the track to the engine shed y = 11, which ends at x = 20, the front of the shed; water tower at (0, 5.5), station at (-15, -13), side door of the shed at (24.7, 15.4)
SM_Pass_A, SM_Pass_B (20 m of ledge for SM_Track_Buried: rock on -y, a drop on +y), SM_Pass_Drift (a drift over the track that has to be dug away), SM_Pass_Tunnel (the mountain round a tunnel mouth at x = 0 that looks to -x)
SM_End_Ground (60 x 60 m of meadow under the last snow), SM_End_Plants, SM_Track_Spring (no snow); the line ends with SM_Buffer at x = 10
SM_Far_Hills, _Hills2, _HillsSpring, _HillsSpring2 (200 m of mountains to stand 200 to 300 m away)"""
from land import *
from rocks import blocks, both
from track import PROF
from forest import blades, flower, fern, pebble


# ---- the yard
def lead(x, x0, x1, y0, y1): t = np.clip((x - x0) / (x1 - x0), 0, 1); return y0 + (y1 - y0) * t * t * (3 - 2 * t)
LINES = [(-50, 50, lambda x: x * 0), (-44, 38, lambda x: lead(x, -44, -20, 0, -5)), (-49, 20, lambda x: lead(x, -49, -3, 0, 11))]
WALKS = [[(18.6, 11.4), (17.2, 7.6), (9, 5.2), (3.4, 4.6), (1.8, 4.4)], [(16.8, 7.2), (12, 2.4), (3, -2.5), (-6, -7), (-13, -8.6), (-15, -9.3)], [(18.6, 10.6), (19.0, 4.6), (18.4, 1.9)], [(18.4, 12.0), (18.6, 15.0), (20.4, 16.7), (23.6, 16.5), (24.7, 16.1)]]


def near(x, y, f): d = 1e-3; return np.abs(y - f(x)) / np.sqrt(1 + ((f(x + d) - f(x)) / d) ** 2)
def along(X, Y, L):
    d = np.full(X.shape, 99.)
    for P in L:
        P = np.array(P, float); t = np.linspace(0, len(P) - 1, 50); P = np.stack([ndi.gaussian_filter1d(np.interp(t, np.arange(len(P)), P[:, c]), 2.2, mode='nearest') for c in (0, 1)], -1)
        for a, b in zip(P[:-1], P[1:]): v = b - a; s = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1]) / (v @ v + 1e-9), 0, 1); d = np.minimum(d, np.hypot(X - a[0] - s * v[0], Y - a[1] - s * v[1]))
    return d


def box(X, Y, x0, x1, y0, y1): return np.maximum(np.maximum(x0 - X, X - x1), np.maximum(y0 - Y, Y - y1))


def yard(n):
    p = Piece(n); X, Y = patch(-50, 50, -30, 30, .15); D = np.stack([np.where((X > a - 2) & (X < b + 1.5), near(X, Y, f), 99) for a, b, f in LINES]); d = D.min(0); edge = np.maximum(np.abs(X) / 50, np.abs(Y) / 30)
    bed = .34 * ss(2.9, 1.5, d + .12 * noise(X, Y, 0, .9, 701)); lay = .27 + .09 * fbm(X * .5, Y, 0, .2, 702, 3) + .02 * noise(X * .5, Y * 1.4, 0, 1.6, 703); on = ss(1.9, .9, d); rail = np.abs(D - .7535).min(0); H = (bed + lay) * (1 - on) + (.50 + .035 * noise(X, Y, 0, .7, 704)) * on; H = np.minimum(H, np.where(d < 1.6, .515 + 9 * np.maximum(0, d - 1.1), 9)); H -= .055 * np.exp(-(rail / .10) ** 2)
    shed, hut, tower = box(X, Y, 20.0, 46.2, 6.4, 15.6), box(X, Y, -21.5, -8.5, -18.7, -9.55), box(X, Y, -1.7, 1.7, 3.8, 7.2)
    for b, h in ((shed, .75), (hut, .55)): gate = np.minimum(ss(1.5, 3.2, np.hypot(X - 20, Y - 11)), ss(.6, 1.9, np.hypot(X - 24.7, Y - 15.8))) if b is shed else ss(1.0, 2.4, np.hypot(X + 15, Y + 9.4)); H += h * np.exp(-(np.maximum(b, 0) / 1.1) ** 1.4) * gate * (.8 + .5 * noise(X, Y, 0, .3, 705)); H = np.where(b < -.35, np.minimum(H, .1), H)
    w = along(X, Y, WALKS) + .10 * noise(X, Y, 0, 1.2, 706); wide = .55; firm = np.where(d < 1.7, .47, .06 + bed) + .018 * noise(X, Y, 0, 3.0, 707) + .012 * noise(X, Y, 0, 6.5, 708); cut = ss(wide + .20, wide, w); H = H * (1 - cut) + np.minimum(H, firm) * cut + .06 * np.exp(-((w - wide - .32) / .18) ** 2) * (d > 1.7)
    engine = ss(1.0, -.6, box(X, Y, 6, 21.5, -1.5, 1.5) + .7 * noise(X, Y, 0, .6, 709)); H = H * (1 - engine) + (bed + .02 + .025 * noise(X, Y, 0, 5, 710)) * engine        # where the engine stood warm
    rim = ss(.93, 1.0, edge); H = H - .55 * rim ** 3 * (d > 2.6); red = 1 - np.maximum(engine * np.clip(.80 + .5 * noise(X, Y, 0, 1.4, 711), 0, 1), cut * np.clip(.22 + .5 * noise(X, Y, 0, 1.1, 713), 0, .6)); G = 1 - .30 * cut * (1 + .4 * noise(X, Y, 0, 2.2, 712)) - .35 * engine
    sheet(p, X, Y, H, -99, 'gravel', np.stack([red, G, X * 0], -1), 120000, agg=3); return p


def sweep(p, P, rust=0):
    """one rail along a line of points"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.stack([-T[:, 1], T[:, 0]], -1); m = len(P); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    for i in range(len(PROF)):
        a, b = PROF[i], PROF[(i + 1) % len(PROF)]; g = np.array(((b - a)[1], -(b - a)[0])); V = np.stack([np.concatenate([P + S * q[0], np.full((m, 1), .378 + q[1])], 1) for q in (a, b)], 1).reshape(-1, 3); N = np.stack([np.concatenate([S * g[0], np.full((m, 1), g[1])], 1)] * 2, 1).reshape(-1, 3); F = quads(m, 2); F = F if np.cross(V[2] - V[0], V[3] - V[0]) @ N[0] > 0 else F[:, ::-1]
        p.add(V, F, 'galv' if i == 7 else 'rail', np.tile((0, 1, .12 if i in (6, 7, 8) else 0), (2 * m, 1)), N, np.stack([np.repeat(s, 2), np.tile((0, .05), m)], -1))


def rails(n):
    p = Piece(n); R = np.random.default_rng(3)
    for a, b, f in LINES:
        x = np.linspace(a, b, 2 if f(np.array([1.])) == 0 and a == -50 else int((b - a) / 1.4)); C = np.stack([x, f(x)], -1); T = np.gradient(C, axis=0) if len(C) > 2 else np.array([(1., 0), (1, 0)]); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.stack([-T[:, 1], T[:, 0]], -1)
        for s in (-1, 1): Q = C + S * s * .7535; Q = Q[np.abs(Q[:, 1]) > .80] if a != -50 and s * f(np.array([b]))[0] < 0 else Q; sweep(p, Q)        # the inner rail of a branch begins behind the main track's rail
    for i, x in enumerate(np.arange(4.5, 23.4, .6)): bar(p, (x, -1.28 + R.normal(0, .03), .29), (x, 1.28, .29), .23, .17, 'wood', edge=.012, seed=i)
    return p


def buffer(n, snow):
    """a beam on two bent rails, x = 0 is the face that the train meets (it comes from -X)"""
    p = Piece(n)
    for s in (-1, 1): y = s * .7535; tube(p, [(-.1 + .9, y, .2), (.62, y, .9), (.22, y, 1.45)], .055, 'rail', 8, .02, True, .9, .3); tube(p, [(1.9, y, .25), (1.2, y, .75), (.42, y, 1.25)], .05, 'rail', 8, .02, True, .9, .3); bar(p, (.35, y, .62), (1.6, y, .62), .07, .07, 'rust')
    bar(p, (.15, -1.35, 1.22), (.15, 1.35, 1.22), .30, .34, 'wood', edge=.02, snow=.0, rough=.01, n=4); [tube(p, [(.02, s * .88, 1.22), (-.10, s * .88, 1.22), (-.105, s * .88, 1.22)], [.10, .15, .02], 'rust', 14, 0) for s in (-1, 1)]; bar(p, (.33, -1.25, 1.22), (.33, 1.25, 1.22), .05, .20, 'rust')
    if snow: ridge(p, (.15, -1.33, 1.39), (.15, 1.33, 1.39), .15, .13, 6)
    X, Y = patch(-.3, 4.6, -3.4, 3.4, .10); d = np.hypot(np.maximum(X - 1.6, 0), np.maximum(np.abs(Y) - .9, 0)); H = (.36 + (.22 if snow else 0)) * ss(1.9, .5, d + .12 * noise(X, Y, 0, 1.4, 761)) + .04 * noise(X, Y, 0, 6 if not snow else 1.5, 762) - .06 - .95 * ss(.12, -.22, X); H = H if snow else .40 * ss(2.3, .4, d + .25 * noise(X, Y, 0, 1.1, 763)) + .04 * noise(X, Y, 0, 6, 762) - .05 - .14 * ss(1.7, 2.4, d) - .5 * ss(.10, -.2, X); H = np.where(d > (1.95 if snow else 2.6), -.22, H); sheet(p, X, Y, H, -99, 'snow' if snow else 'gravel', np.stack([X * 0 + snow, X * 0 + 1, X * 0], -1)); R = np.random.default_rng(766)
    if not snow: loose(p, [(1.6 + math.cos(a) * r, math.sin(a) * (r + .9)) for a, r in zip(R.uniform(-1.6, 1.6, 170), 1.5 + np.abs(R.normal(0, .45, 170)))], lambda x, y: .40 * float(ss(2.3, .4, math.hypot(max(x - 1.6, 0), max(abs(y) - .9, 0)))) - .04)
    return p


def stand(n):
    """the lever that throws the points, with its round plate"""
    p = Piece(n); bar(p, (-.35, 0, .33), (.35, 0, .33), .24, .14, 'wood', seed=2); tube(p, [(0, 0, .38), (0, 0, 1.84)], .028, 'rust', 8, 0, True); bar(p, (-.14, 0, .44), (.14, 0, .44), .22, .10, 'rust', snow=.03); tube(p, [(0, 0, .52), (.42, .10, .62), (.62, .14, .98)], [.02, .018, .022], 'rust', 7, .01, True); tube(p, [(0, -.012, 1.40), (0, .012, 1.40)], .20, 'rust', 18, 0, True); tube(p, [(-.016, 0, 1.72), (.016, 0, 1.72)], .13, 'white', 16, 0, True, .9); ridge(p, (0, -.17, 1.585), (0, .17, 1.585), .03, .05, 4); X, Y = patch(-.9, .9, -.7, .7, .08); sheet(p, X, Y, .30 * np.exp(-(np.hypot(X * .8, Y) / .55) ** 2) + .02 * noise(X, Y, 0, 2, 5) - .05); return p


# ---- the pass
def ledge(n, seed):
    p = Piece(n); L = 20; X, Y = patch(-L / 2, L / 2, -7, 24, .17); q = lambda f: both(f, X, L, seed); rough = q(lambda a, s: .55 * fbm(a, Y, 0, .30, s, 4)); lip = 4.4 + q(lambda a, s: .55 * noise(a, 0, 0, .22, s + 11)); down = np.maximum(0, Y - lip); steep = .30 * down + .62 * np.maximum(0, down - 1.2) + .25 * np.maximum(0, down - 6); wall = ss(-3.2, -5.4, Y)
    H = .21 + .05 * ss(3.0, 3.8, np.abs(Y)) + .05 * q(lambda a, s: noise(a, Y, 0, .8, s + 17)) + .55 * wall + .95 * ss(-3.9, -5.7, Y) * (1 + .5 * q(lambda a, s: noise(a, 0, 0, .35, s + 16))) + rough * ss(.3, 3, down) * 1.6 - steep + .025 * q(lambda a, s: noise(a, Y, 0, 1.2, s + 12)) + .20 * np.exp(-((Y - lip + .5) / .55) ** 2); crag = q(lambda a, s: noise(a * .9, Y * .5, 0, .30, s + 14)); H = H + ss(.15, .55, crag) * ss(2.5, 6, down) * (1.1 + .5 * q(lambda a, s: fbm(a, Y, 0, .8, s + 15, 3))); inner = ss(2.85, 2.35, np.abs(Y) + .22 * q(lambda a, s: noise(a, np.sign(Y) * 3, 0, .7, s + 18))); H = H * (1 - inner) - .05 * inner
    g = np.hypot(*np.gradient(H, .17)); red = 1 - ss(.95, 1.6, g + .3 * q(lambda a, s: noise(a, Y, 0, 1.4, s + 13))); sheet(p, X, Y, H, -99, 'rock', np.stack([red, 1 - .12 * ss(.5, 1.5, g), X * 0], -1), 17000, agg=4); return p


def drift(n):
    """blown off the rock wall (-y) across both rails; deepest at the wall"""
    p = Piece(n); X, Y = patch(-9, 9, -5.2, 5.6, .11); u = X + .25 * Y + .5 * noise(Y, 0, 0, .3, 731); top = ndi.gaussian_filter(np.exp(-(np.abs(u + .8) / np.where(u < -.8, 4.0, 3.0)) ** 1.9), 7, mode='nearest'); across = 1.55 + .28 * (-Y) + .25 * noise(X, Y, 0, .35, 732); across = np.where(Y > 2.5, across * ss(5.6, 2.2, Y), across); H = top * across + (.05 * noise(X * .5, Y, 0, 1.1, 733) + .055 * (1 - np.abs(noise(X * 1.5 + .8 * Y, Y * .35, 0, .8, 734))) ** 2 + .02 * noise(X * 2, Y * .6, 0, 1.6, 735)) * top; H = H + .34 * ss(2.75, 1.45, np.abs(Y)) + .115 + .55 * ss(-3.2, -5.4, Y) + top ** .5 * .06 * noise(X, Y, 0, 2.6, 736) - .17 * ss(.42, .0, top) + (.10 + .06 * noise(X, Y, 0, 4.5, 737)) * np.exp(-((np.abs(Y) - .75) / .24) ** 2) * ss(.015, .12, top) - .5 * ss(.93, 1.0, np.maximum(np.abs(X) / 9, np.abs(Y - .2) / 5.4)); sheet(p, X, Y, H, -99, 'snow', np.stack([X * 0 + 1, X * 0 + 1, X * 0], -1), 9000, agg=3); return p


def tunnel(n):
    b = Block((-3.4, -19, -1.4), (16, 19, 21.5), .20); x, y, z = b.X, b.Y, b.Z; wy, wz = y + .5 * fbm(x, y, z, .35, 741, 3), z + .4 * fbm(x, y, z, .35, 745, 3); D, e = blocks(wy, wz, 38, 22, 742, 3.4, 4.0); D2, e2 = blocks(wy, wz, 38, 22, 743, 1.5, 1.7); calm = ss(5.2, 8.0, np.maximum(np.abs(y), z - 4.5)); front = .75 + .34 * np.maximum(0, z - 3) - 2.2 * ss(6, 11, np.abs(y)) * (.7 + .4 * noise(y, 0, 0, .2, 746))
    F = front - x + (.75 * D + .22 * D2) * (.18 + .82 * calm) + .30 * (1 - ss(0, .06, e)) + .12 * (1 - ss(0, .07, e2)) + .22 * fbm(x, y, z, .7, 747, 4) * (.3 + .7 * calm); top = 15.5 + 2.6 * noise(y, x * .5, 0, .10, 748) + .12 * x - .0 * y - .22 * np.maximum(0, y - 5) * 1.6; F = smax(F, z - top, 1.2)
    F = smax(F, -np.maximum(np.maximum(np.abs(y) - 4.5, z - 8.5), -9 - x), .05); F = np.maximum(F, x - 15.8); g = .12 + .9 * ss(2.0, -.2, x[..., 0] - front[..., 5]) * 0 + .35 * ss(3.2, 6.5, np.abs(y[..., 0])) - .30 * np.maximum(0, y[..., 0] - 5.0) - .6 * ss(-2.4, -3.4, x[..., 0]); g = np.where(np.abs(y[..., 0]) < 3.3, -.30, g); g = np.where((np.abs(y[..., 0]) < 4.5) & (x[..., 0] > .3), -.6, g)
    return b.piece(n, F.astype(np.float32), 'rock', .34, .80, .10, 749, 46000, g)


# ---- the end of the line
def meadow(x, y):
    far = np.maximum(np.abs(x), np.abs(y)); bed = ss(2.6, 4.2, np.abs(y) + 9 * (x > 12.5)); roll = .30 * fbm(x, y, 0, .10, 751, 3) + .05 * fbm(x, y, 0, .5, 752, 3); z = -.04 + bed * (.04 + roll + 1.3 * ss(9, 27, np.abs(y)) * (.7 + .4 * noise(x, 0, 0, .06, 753))) - 1.1 * ss(13, 29, x) * ss(20, 8, np.abs(y)); e = ss(26, 29.8, far); return z * (1 - .0 * e) - 1.0 * e ** 3 * (far > 28.5)
def lying(x, y): f = fbm(x, y, 0, .16, 754, 4); return ss(.18, .42, f + .16 * ss(6, 24, np.abs(y)) - .10 * ss(0, 25, x) - .25 * ss(4.2, 2.5, np.abs(y)))


def end(n):
    p = Piece(n); X, Y = patch(-30, 30, -30, 30, .16); s = lying(X, Y); f = fbm(X, Y, 0, .16, 754, 4); g = fbm(X, Y, 0, .5, 755, 4); H = meadow(X, Y) + s ** .6 * (.03 + .09 * np.clip(f + .2, 0, 1)) * ss(2.6, 4.0, np.abs(Y) + 9 * (X > 12)) + .02 * g; H = np.where((np.abs(Y) < 3.1) & (X < 11.2), np.minimum(H, -.03), H)
    green = np.clip(.80 + .45 * g, .15, 1) * (1 - .85 * s); sheet(p, X, Y, H, -99, 'forest', np.stack([np.minimum(1, s * 1.2), 1 - .10 * ss(0, .5, g), green], -1), 80000, agg=4); return p


def plants(n):
    p = Piece(n); R = np.random.default_rng(761); C = np.stack([R.uniform(-22, 24, 9000), R.normal(0, 8, 9000)], -1); C = C[np.abs(C[:, 1]) < 22]; s = lying(C[:, 0], C[:, 1]); a = np.abs(C[:, 1]); bed = (a < 1.7) & (C[:, 0] < 10.5); ok = (s < .25) & (~bed | ((R.random(len(C)) < .30) & (np.abs(a - .75) > .14))); C, bed = C[ok], bed[ok]; i = np.argsort(np.hypot(C[:, 0] + 2, C[:, 1]) + R.uniform(0, 12, len(C)))[:1700]
    for (x, y), b in zip(C[i], bed[i]):
        z = .33 if b else float(meadow(np.array([x]), np.array([y]))[0]) + .01; z = z if b or abs(y) > 3 or x > 11 else .34 * float(ss(2.75, 1.45, abs(y))); u = R.random()
        if u < .80: blades(p, R, np.array((x, y, z)), int(R.integers(7, 14)), R.uniform(.12, .30) * (.6 if b else 1), R.uniform(.05, .13), w=.0045)
        else: [flower(p, R, np.array((x + dx, y + dy, z)), .16) for dx, dy in R.normal(0, .16, (int(R.integers(3, 9)), 2))]
    return p


def loose(p, L, z):
    """single stones that rolled off the bed"""
    R = np.random.default_rng(765); [pebble(p, R, (x, y, max(z(x, y), -.01) + r * .3), r, 'gravel', .7) for x, y in L for r in (R.uniform(.018, .040),) if min(abs(abs(y) - .7535), 9) > .10 and not (abs(y) < 1.3 and abs((x + 5) % .6 - .3) < .15)]


def green_track(n):
    import track; p = Piece(n); L = 10; R = np.random.default_rng(3); track.rails(p, L, 0)
    for i, x in enumerate(np.arange(-L / 2 + .3, L / 2, .6)): a = R.normal(0, .012); bar(p, (x + a, -1.28 + R.normal(0, .03), .29), (x - a, 1.28 + R.normal(0, .03), .29), .23, .17, 'wood', edge=.012, seed=i)
    X, Y = patch(-L / 2, L / 2, -3.4, 3.4, .085); a = 2 * np.pi * X / L; q = lambda s, k: noise(np.cos(a) * 1.59, np.sin(a) * 1.59, Y, s, k); H = .36 * ss(3.05, 1.35, np.abs(Y) + .22 * q(1.1, 1)) - .04 + .045 * q(6, 3) - .12 * ss(2.6, 3.3, np.abs(Y)); sheet(p, X, Y, H, -99, 'gravel', np.stack([X * 0, .92 + .08 * q(1, 4), X * 0], -1)); loose(p, [(R.uniform(-L / 2, L / 2), s * (2.35 + abs(R.normal(0, .42)))) for s in (-1, 1) for _ in range(150)] + [(R.uniform(-L / 2, L / 2), R.uniform(-2.3, 2.3)) for _ in range(420)], lambda x, y: .36 * float(ss(3.05, 1.35, abs(y))) - .035); return p


def worn(H, times=46, k=.055):
    """rain runs down, gathers and cuts gullies: each point passes its water to its lowest neighbour"""
    a, b = H.shape; idx = np.arange(a * b).reshape(a, b); D = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
    for _ in range(times):
        P = np.pad(H, 1, constant_values=1e9); S = np.stack([(H - P[1 + i:a + 1 + i, 1 + j:b + 1 + j]) / math.hypot(i, j) for i, j in D]); best = S.argmax(0); fall = np.maximum(S.max(0), 0); d = np.array(D)[best]; to = (np.clip(np.arange(a)[:, None] + d[..., 0], 0, a - 1) * b + np.clip(np.arange(b)[None] + d[..., 1], 0, b - 1)).ravel(); W = [1.0] * (a * b); T = to.tolist(); go = (fall > 0).ravel()
        for i in np.argsort(-H.ravel()).tolist():
            if go[i]: W[T[i]] += W[i]
        W = np.array(W).reshape(a, b); H = H - np.minimum(k * np.sqrt(W) * fall, .45 * fall + .02); H = H * .94 + ndi.uniform_filter(H, 3, mode='nearest') * .06
    return H, W


def hills(n, spring, k=0):
    """ridges and gullies cut by water; dark woods below, snow above and in the gullies"""
    p = Piece(n); X, Y = patch(-100, 100, 0, 90, 1.0); wx, wy = X + 9 * noise(X, Y, 0, .03, 780 + k), Y + 9 * noise(X, Y, 0, .03, 781 + k); fold = lambda s, k: 1 - np.abs(noise(wx, wy * .6, 0, s, k)) * 1.25; top = 44 + 13 * noise(X, 0, 0, .014, 771 + k) + 7 * noise(X, 3, 0, .04, 772 + k); up = ss(0, 78, Y) ** 1.1
    H = up * (top * ss(100, 62, np.abs(X)) ** .8 * (.58 + .30 * fold(.028, 773 + k) + .18 * fold(.062, 774 + k)) + 7 * fold(.13, 775 + k) * up + 2.6 * fbm(X, Y, 0, .22, 776 + k, 4)); H, W = worn(H, 7, .035); H = H - 2 * (Y < 1.5); gx, gy = np.gradient(H, 1.0); g = np.hypot(gx, gy); low = ndi.gaussian_filter(H, 2.2) - H; line = (33 if spring else 20) + 4 * fbm(X, Y, 0, .07, 777 + k, 3) + 5 * gx - 7 * np.clip(low, -1, 1.4); speck = noise(X, Y, 0, .8, 779 + k); wood = ss(4, -2, H - (26 if spring else 24) - 5 * fbm(X, Y, 0, .09, 782 + k, 3) + 6 * np.clip(low, 0, 1)) * ss(-.75, -.30, fbm(X, Y, 0, .16, 778 + k, 4))
    red = np.clip(ss(-3, 3, H - line + 4 * speck) * (1 - .85 * ss(1.15, 1.7, g)), 0, 1); red = red if spring else np.maximum(red, .9 * (1 - ss(1.2, 1.7, g))) * (1 - wood * (.60 + .35 * speck)); G = np.clip(1 - .66 * wood * (.85 + .4 * speck) - .22 * ss(.2, 1.2, low) * (1 - wood), .2, 1); sheet(p, X, Y, H, -99, 'mossrock' if spring else 'rock', np.stack([red, G, np.clip(.95 * wood + .55 * ss(1.1, .6, g), 0, 1) if spring else X * 0], -1), 26000, agg=3); p.U[-1] = p.U[-1] / 7; return p


BUILD = {'SM_Yard_Ground': yard, 'SM_Yard_Rails': rails, 'SM_Buffer': lambda n: buffer(n, 0), 'SM_Buffer_Snow': lambda n: buffer(n, 1), 'SM_Switch_Stand': stand, 'SM_Pass_A': lambda n: ledge(n, 721), 'SM_Pass_B': lambda n: ledge(n, 726), 'SM_Pass_Drift': drift, 'SM_Pass_Tunnel': tunnel,
         'SM_End_Ground': end, 'SM_End_Plants': plants, 'SM_Track_Spring': green_track, 'SM_Far_Hills': lambda n: hills(n, False), 'SM_Far_HillsSpring': lambda n: hills(n, True), 'SM_Far_Hills2': lambda n: hills(n, False, 400), 'SM_Far_HillsSpring2': lambda n: hills(n, True, 400)}
