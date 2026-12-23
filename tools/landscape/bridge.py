"""Road and bridge pieces, 10 m long along X, laid end to end. The road surface is z = 0 and 7 m wide (y -3.5 to 3.5); the bridge is 9 m wide.
SM_Road_Tracks, _Packed, _Clear (surfaces with snow in different states); SM_Bridge_Deck, SM_Bridge_Rail (one side, stands at y = 0, road on -Y), SM_Bridge_RailBroken, SM_Bridge_Truss (both sides and the ties above), SM_Bridge_Pier (top at z = -1.35, 9 m high, ice round its foot), SM_Bridge_Abutment, SM_Bridge_Edge (the deck ends torn off on +X), SM_Bridge_Drop (a span that hangs down on +X), SM_Bridge_Rubble1, _2"""
from land import *


def road(p, L=10, state='tracks', w=7.0, seed=1, x0=None):
    x0 = -L / 2 if x0 is None else x0; X, Y = patch(x0, x0 + L, -w / 2, w / 2, .10); a = 2 * np.pi * (X - x0) / L; q = lambda s, k: fbm(np.cos(a) * L / 6.283, np.sin(a) * L / 6.283, Y, s, seed + k, 3)
    lane = np.minimum(*[np.abs(np.abs(Y - c) - .78) for c in (-1.75, 1.75)]); lane2 = lane + .07 * q(.5, 1) + .05 * q(2.2, 7); wheel = 1 - ss(.10, .46, lane2); edge = ss(w / 2 - .9, w / 2 - .1, np.abs(Y) + .15 * q(.6, 2))
    look = {'tracks': .92 - .66 * wheel * np.clip(.88 + .30 * q(.35, 3), .45, 1.1), 'packed': .96 - .24 * wheel, 'clear': .42 + .34 * q(.45, 4) - .24 * wheel}; j = ss(L / 2 - 2.2, L / 2 - .1, np.abs(X - x0 - L / 2)); d = look[state] * (1 - j) + look['tracks'] * j; d = np.clip(np.maximum(d, edge), 0, 1); ice = wheel * .75 * ss(0, .7, q(.5, 6)); H = .055 * d + .012 * q(1.6, 5) * d + .05 * edge; H[:, 0] = H[:, -1] = .02
    sheet(p, X, Y, H, -99, 'asphalt', np.stack([ss(.02, .92, d), 1 - .26 * ss(.12, .55, wheel) * ss(.2, .6, d) - .10 * ss(-.2, .9, q(.9, 8)) * wheel, ice * .8], -1))


def deck(p, x0, x1, seed=2):
    for y in (-3.3, -1.1, 1.1, 3.3):        # girders
        bar(p, (x0, y, -.36), (x1, y, -.36), .34, .03, 'green', edge=.003, rust=.3); bar(p, (x0, y, -.82), (x1, y, -.82), .020, .90, 'green', edge=.002, rust=.25); bar(p, (x0, y, -1.28), (x1, y, -1.28), .40, .035, 'green', edge=.003, rust=.55, snow=.0)
        for x in np.arange(math.ceil(x0 / 2.5) * 2.5, x1 - .1, 2.5): bar(p, (x, y - .16, -.82), (x, y + .16, -.82), .015, .88, 'green', edge=.002, rust=.4)
    for x in np.arange(math.ceil(x0 / 5) * 5, x1 - .1, 5): [bar(p, (x, a, za), (x, a + 2.2, zb), .08, .08, 'green', edge=.003, rust=.4) for a in (-3.3, -1.1, 1.1) for za, zb in ((-.5, -1.15), (-1.15, -.5))]
    bar(p, (x0, 0, -.185), (x1, 0, -.185), 9.0, .33, 'concrete', edge=.02)
    for s in (-1, 1):
        bar(p, (x0, s * 4.0, .07), (x1, s * 4.0, .07), 1.0, .20, 'concrete', edge=.03); a = np.linspace(x0, x1, max(4, int((x1 - x0) / .12))); y = np.linspace(-.5, .5, 9); X, Y = np.meshgrid(a, y, indexing='ij'); e = 1 - np.abs(Y) / .5; H = (.10 + .09 * ss(-.3, 1, noise(np.cos((X - x0) * .628) * 1.6, np.sin((X - x0) * .628) * 1.6, Y, .8, seed)) + .10 * (Y * s > .15)) * np.clip(e * 3.2, 0, 1) ** .5; V = Piece('s'); sheet(V, X, Y, H, -99); p.join(V, shift((0, s * 4.0, .168)))


def rail(p, L=10, bent=False, seed=1):
    q = lambda x: np.array([.75 * math.exp(-((x - 1.2) / 1.3) ** 2), -.22 * math.exp(-((x - 1.2) / 1.5) ** 2)]) * bent
    for x in np.arange(-L / 2 + 1.25, L / 2, 2.5):
        d = q(x); bar(p, (x, .10, -.02), (x, .10 + d[0] * .7, 1.12 + d[1]), .12, .10, 'green', (0, 1, 0), edge=.008, rust=.25, seed=int(x * 3 + 30)); bar(p, (x, .10, 0), (x, .10, .03), .24, .22, 'green', (0, 1, 0), rust=.6); ridge(p, (x, .05 + d[0] * .7, 1.12 + d[1]), (x, .15 + d[0] * .7, 1.12 + d[1]), .06, .06, 3, .03)
    for z, h in ((1.0, .10), (.70, .07), (.40, .07)):
        x = np.linspace(-L / 2, L / 2, 25 if bent else 2); D = np.array([q(a) for a in x]); P = np.stack([x, .025 + D[:, 0] * z, z + D[:, 1] * z], -1)
        for i, (a, b) in enumerate(zip(P, P[1:])):
            if bent and z < .5 and 14 < i < 18: continue
            bar(p, a, b, .05, h, 'green', edge=.006, rust=.22, n=1); ridge(p, a + (0, 0, h / 2), b + (0, 0, h / 2), .026, .05, int(z * 9) + i, .10)


def truss(n):
    """height 5.6 m over the road"""
    p = Piece(n); L = 10
    def box(a, b, w=.32, h=.32, r=.25, s=0): bar(p, a, b, w, h, 'green', edge=.01, rust=r, snow=s)
    def lattice(a, b, w=.26, r=.3, up=(0, 1, 0)):
        a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a); s = np.cross(t, up); s /= np.linalg.norm(s); l = np.linalg.norm(b - a); m = int(l / .5)
        for k in (-1, 1): bar(p, a + s * k * w / 2, b + s * k * w / 2, .16, .035, 'green', s, edge=.004, rust=r, snow=.035 if abs(t[2]) < .8 and k * s[2] > 0 else 0)
        for i in range(m): c, d = a + t * l * i / m, a + t * l * (i + 1) / m; k = 1 if i % 2 else -1; bar(p, c + s * k * w / 2, d - s * k * w / 2, .05, .012, 'green', up, edge=.002, rust=r + .1)
    for y in (-4.75, 4.75):
        box((-L / 2, y, 5.6), (L / 2, y, 5.6), .36, .36, .25, .13); box((-L / 2, y, -.35), (L / 2, y, -.35), .34, .42, .4, .10)
        for x in (-L / 2 + .001, 0): lattice((x, y, -.2), (x, y, 5.45), .28)
        lattice((-4.85, y, -.15), (-.15, y, 5.4), .24, .3); lattice((.15, y, 5.4), (4.85, y, -.15), .24, .3)
        for x in (-5 + .02, 0): s = np.sign(y); bar(p, (x, y - s * .19, 5.45), (x, y - s * .19, 4.7), .9, .02, 'green', (0, 1, 0), edge=.002, rust=.4); bar(p, (x, y - s * .19, .1), (x, y - s * .19, -.5), .9, .02, 'green', (0, 1, 0), edge=.002, rust=.5)
    for x in (-5 + .001, 0): lattice((x, -4.6, 5.62), (x, 4.6, 5.62), .30, .3, (1, 0, 0)); [bar(p, (x, s * 4.6, 4.5), (x, s * 3.5, 5.45), .10, .10, 'green', edge=.004, rust=.35) for s in (-1, 1)]
    for a in (-5, 0): [bar(p, (a, s * -4.6, 5.68), (a + 5, s * 4.6, 5.68), .09, .06, 'green', edge=.003, rust=.3, snow=.05) for s in (-1, 1)]
    return p


def pier(n):
    p = Piece(n); bar(p, (0, -4.6, -1.75), (0, 4.6, -1.75), 1.5, .8, 'concrete', edge=.06, snow=.10); z = np.linspace(-10.4, -2.15, 12)
    for y in (-2.9, 2.9): tube(p, np.stack([z * 0, z * 0 + y, z], -1), .62, 'concrete', 22, 0, False, .95)
    b = Block((-2.2, -5.2, -10.8), (2.6, 5.2, -8.2), .10); F = np.minimum(*[np.hypot(b.X * .85, b.Y - y) - 1.0 - .28 * fbm(b.X, b.Y, b.Z, 1.0, 3, 3) for y in (-2.9, 2.9)]); F = smax(F, b.Z + 9.3 - .35 * noise(b.X, b.Y, 0, 1.2, 4), .25); return b.piece('', F, 'ice', .16, .45, .3, 5, 9000, into=p)


def broken(b, seed, R=None): return .16 * fbm(b.X, b.Y, b.Z, 1.4, seed, 4, .55) + .10 * noise(np.floor(b.Y * 1.1 + noise(b.Y, b.Z, 0, 1.5, seed + 1)) * 3.3, np.floor(b.Z * 4), 0, 1, seed + 2)


def edge(n):
    """x = 0 is where it broke; the sound part lies on -X"""
    p = Piece(n); deck(p, -5, -1.0); road(p, 4, 'packed', x0=-5); b = Block((-1.0, -4.6, -.42), (1.3, 4.6, .55), .055); reach = -.1 + .55 * noise(b.Y, 0, 0, .45, 7) + broken(b, 8); F = smax(b.X - reach, np.maximum(np.maximum(np.abs(b.Y) - 4.5, -.35 - b.Z), b.Z - (.0 + .17 * (np.abs(b.Y) > 3.5))), .03); b.piece('', F, 'concrete', .11, .4, .1, 9, 14000, into=p)
    R = np.random.default_rng(4)
    for i in range(46): y = R.uniform(-4.3, 4.3); z = R.choice((-.08, -.28)); x = float(-.35 + .55 * noise(y, 0, 0, .45, 7)); l = R.uniform(.35, 1.15); t = np.linspace(0, 1, 6); dr = R.uniform(-.7, .25); tube(p, np.stack([x + t * l, y + .12 * R.normal() * t ** 2, z + dr * l * t ** 2], -1), .010, 'rust', 5, .012, True)
    for y in (-3.3, -1.1, 1.1, 3.3): l = R.uniform(.1, 1.1); a = R.uniform(-.25, .05); bar(p, (-1.0, y, -.82), (l, y + a * .4, -.82 + a), .02, .88, 'green', rust=.5); bar(p, (-1.0, y, -1.28), (l * .8, y + a * .4, -1.28 + a), .40, .035, 'green', rust=.7); bar(p, (-1, y, -.38), (l * .6, y, -.38 + a * .4), .34, .03, 'green', rust=.5)
    q = Piece('q'); rail(q, 5); p.join(q, shift((-3.2, 3.95, .17))); q = Piece('q'); rail(q, 5); q.move(turn('z', 180)); p.join(q, shift((-3.2, -3.95, .17))); return p


def drop(n):
    p = Piece(n); q = Piece('q'); deck(q, -5, 5); road(q, 10, 'clear'); X, Y = patch(1.2, 5.25, -3.6, 3.6, .11); sheet(q, X, Y, (.62 * ss(1.4, 4.7, X + .6 * noise(Y, 0, 0, .5, 71)) + .10 * fbm(X, Y, 0, 1.3, 72, 3)) * ss(5.25, 4.8, X) * ss(3.6, 2.8, np.abs(Y)) - .04); G = np.random.default_rng(73)
    for i in range(40): e = G.choice((-1, 1)); t = np.linspace(0, 1, 6); l = G.uniform(.2, .9); tube(q, np.stack([e * (4.95 + t * l), G.uniform(-4.3, 4.3) + .2 * G.normal() * t ** 2, -.18 + G.uniform(-.5, .4) * l * t ** 2], -1), .010, 'rust', 5, .012, True)
    r = Piece('r'); rail(r, 10, True); q.join(r, shift((0, 3.95, .17))); r = Piece('r'); rail(r, 10); r.move(turn('z', 180)); q.join(r, shift((0, -3.95, .17))); q.move(turn('y', 27, (-5, 0, 0)) @ turn('x', 5)); return p.join(q)


def abutment(n):
    p = Piece(n); bar(p, (0, -5.2, -2.9), (0, 5.2, -2.9), 1.1, 3.1, 'concrete', edge=.05, snow=.0); bar(p, (.35, -5.2, -.67), (.35, 5.2, -.67), .4, 1.36, 'concrete', edge=.04)
    for s in (-1, 1): bar(p, (.2, s * 5.2, -2.1), (4.4, s * 6.4, -2.6), .45, 4.4 - .2, 'concrete', edge=.05, snow=.16, seed=2)
    return p


def rubble(n, seed, k):
    b = Block((-2.3, -2.0, -.2), (2.7, 2.0, 1.7), .045); R = np.random.default_rng(seed); F = np.full(b.X.shape, 9., np.float32); p = Piece(n)
    for i in range(k):
        M = (turn('z', R.uniform(0, 360)) @ turn('x', R.uniform(-38, 38)) @ turn('y', R.uniform(-30, 30)))[:3, :3]; s = np.array((R.uniform(.3, 1.1), R.uniform(.25, .8), .16)); c = np.array((R.uniform(-1.1, 1.1), R.uniform(-.8, .8), .2 + .75 * R.random() * (i > 1))); q = [(b.X - c[0]) * M[0, j] + (b.Y - c[1]) * M[1, j] + (b.Z - c[2]) * M[2, j] for j in range(3)]; w = .13 * fbm(b.X, b.Y, b.Z, 1.9, seed + i, 3); F = np.minimum(F, smax(smax(np.abs(q[0]) - s[0] + w, np.abs(q[1]) - s[1] + w, .03), np.abs(q[2]) - s[2] + w * .12, .02))
        for _ in range(3): a = c + M @ (s * (R.choice((-1, 1)) * .9, R.uniform(-.8, .8), 0)); d = M @ np.array((np.sign(M.T @ (a - c))[0], R.normal(0, .2), 0)); t = np.linspace(0, 1, 5)[:, None]; tube(p, a + d * t * R.uniform(.3, .8) + np.array((0, 0, R.uniform(-.2, .3))) * t ** 2, .010, 'rust', 5, .012, True)
    from rocks import foot; return b.piece(n, F, 'concrete', .12, .45, .35, seed, 10000, foot(b, F, .24, 1.0, seed), into=p)


BUILD = {'SM_Road_Tracks': lambda n: _r(n, 'tracks'), 'SM_Road_Packed': lambda n: _r(n, 'packed'), 'SM_Road_Clear': lambda n: _r(n, 'clear'), 'SM_Bridge_Deck': lambda n: _d(n), 'SM_Bridge_Rail': lambda n: _q(n, False), 'SM_Bridge_RailBroken': lambda n: _q(n, True), 'SM_Bridge_Truss': truss, 'SM_Bridge_Pier': pier, 'SM_Bridge_Abutment': abutment, 'SM_Bridge_Edge': edge, 'SM_Bridge_Drop': drop, 'SM_Bridge_Rubble1': lambda n: rubble(n, 5, 6), 'SM_Bridge_Rubble2': lambda n: rubble(n, 6, 9)}
def _r(n, s): p = Piece(n); road(p, state=s); return p
def _d(n): p = Piece(n); deck(p, -5, 5); road(p, state='tracks'); return p
def _q(n, b): p = Piece(n); rail(p, 10, b); return p
