"""Snow for a street in the middle of a town that nobody ploughed after the first week. Pieces are 10 m long along X and join end to end, also turned by 180 degrees.
The road is 12 m wide (y -6..6, z 0), pavements 3.5 m (to y = 9.5, z .15), house fronts stand at y = 9.5.
SM_City_Street, _Drift, _Ruts (two wheel tracks), _RutsEnd (they stop at x = 0: the car stands there), _RutsDoor (beside _WalkDoor, the dug way comes out to the tracks), SM_City_Cross and _CrossRuts (19 x 19 m with the four corners)
SM_City_Walk (pavement with its curb, for y > 0; turn it by 180 for the other side), _WalkDrift (up to a window sill), _WalkDoor (a dug way to a door in the middle)
SM_City_Ledge (3 m of snow for sills, canopies, signs), SM_City_Car, _Car_Van, _Car_Pickup (cars under the snow), SM_City_Signal (dead traffic light)
Across the end of the street: SM_PlowWall_A and _B of snowworks.py, turned by 90 degrees."""
from land import *
L = 10.0


def end(y):
    """how the snow lies at every joint, the same on both sides of the street"""
    a = np.abs(y); s = .25 + .035 * noise(a, 0, 0, .55, 501) + .012 * noise(a, 0, 0, 2.2, 502); return np.where(a < 5.9, s, s + .15 * ss(5.7, 6.35, a) + .06 * np.exp(-((a - 6.5) / .5) ** 2) + .30 * ss(8.1, 9.5, a) ** 1.7)
def tracks(y, wide=0):
    """what two wheels leave: 0 none, 1 pressed down to the road; and the rims they push up"""
    d = np.abs(np.abs(y) - .78) - .135 - wide; return ss(.075, -.045, d), .055 * np.exp(-(np.maximum(d, 0) / .10) ** 2) * (d > 0)
def around(x, y, s, seed): return noise(np.cos(2 * np.pi * x / L) * L / (2 * np.pi), np.sin(2 * np.pi * x / L) * L / (2 * np.pi), y, s, seed)
def wander(x): return .16 * np.sin(2 * np.pi * x / L) + .05 * np.sin(4 * np.pi * x / L + 1)        # the same at every joint


def street(n, kind):
    p = Piece(n); X, Y = patch(-L / 2, L / 2, -5.98, 5.98, .055 if 'Ruts' in kind else .09); j = ss(L / 2 - 1.6, L / 2 - .02, np.abs(X)); e = end(Y); free = 1 - j; seed = dict(plain=510, Drift=520, Ruts=530, RutsEnd=540, RutsDoor=545)[kind]
    H = e + free * (.075 * fbm(X * .6, Y, 0, .35, seed, 3) + .035 * (1 - np.abs(noise(X * 1.3 + .5 * Y, Y * .4, 0, .7, seed + 6))) ** 2 + .016 * noise(X * .5, Y * 1.6, 0, 2.2, seed + 4) + .05 * around(X, Y, .5, seed + 5)); red = np.ones_like(X); G = np.ones_like(X)
    if kind == 'Drift': u = X + .35 * Y; H += free * ss(6.0, 4.0, np.abs(Y)) * (.38 * np.exp(-((u + .7) / np.where(u < -.7, 1.7, .75)) ** 2) * (1 + .3 * noise(Y, 0, 0, .5, 524)) + .22 * np.exp(-((u - 2.4) / np.where(u < 2.4, 1.1, .5)) ** 2))
    if 'Ruts' in kind:
        t, rim = tracks(Y - 1.6 - wander(X), .030 * around(X, Y, 2.2, 537) + .022 * around(X, Y, 6.5, 538)); rim = rim * (1 + .8 * around(X, Y, 3.5, 539)); go = 1.0 if kind != 'RutsEnd' else ss(.12, -.12, X + .06 * noise(Y, 0, 0, 5, 9)); low = .035 + .018 * around(X, Y, 2.5, 535) + .012 * around(X, Y, 7.0, 533); mid = ss(.95, .6, np.abs(Y - 1.6 - wander(X))) * .05 * go
        H = (H + rim * go - mid) * (1 - t * go) + low * t * go; red = 1 - t * go * np.clip(.48 + .5 * around(X, Y, 1.1, 536), 0, .9); G = 1 - .16 * t * go
    if kind == 'RutsDoor':        # the dug way goes on from the pavement (SM_City_WalkDoor) to where the car stops
        w = np.abs(X) - 1.0 - .10 * noise(Y, 0, X * .1, 1.2, 575) - .25 * ss(3.6, 2.2, Y); cut = ss(.12, -.06, np.maximum(w, 2.35 - Y)); H = (H + .16 * np.exp(-((w - .38) / .26) ** 2) * ss(2.4, 3.2, Y)) * (1 - cut) + np.minimum(H, .03 + .016 * noise(X, Y, 0, 3, 577)) * cut; red = np.minimum(red, 1 - cut * np.clip(.60 + .6 * noise(X, Y, 0, 1.0, 579), 0, 1)); G = np.minimum(G, 1 - .14 * cut)
    sheet(p, X, Y, H, -99, 'asphalt', np.stack([red, G, X * 0], -1), 26000 if 'Ruts' in kind else 7000, agg=3); return p


def walk(n, kind):
    door = kind == 'Door'; p = Piece(n); X, Y = patch(-L / 2, L / 2, 5.7, 9.6, .05 if door else .075); j = ss(L / 2 - 1.5, L / 2 - .02, np.abs(X)); free = 1 - j; e = end(Y); seed = dict(plain=550, Drift=560, Door=570)[kind]; wall = ss(7.6, 9.5, Y)
    stone = .15 * (Y > 6.0); H = e + free * (.05 * fbm(X, Y, 0, .5, seed, 3) + .014 * noise(X, Y, 0, 2.4, seed + 4) + .16 * wall * (.4 + noise(X, 0, 0, .35, seed + 5)))
    if kind == 'Drift': H += free * (.62 * ss(6.6, 9.5, Y) ** 1.5 * (.75 + .5 * noise(X, 0, 0, .3, 565)) + .06 * np.sin(X * 1.3 + Y) * wall)
    dive = ss(5.98, 5.80, Y); red = np.ones_like(X); G = np.ones_like(X)
    if door:
        w = np.abs(X) - 1.0 - .10 * noise(Y, 0, X * .1, 1.2, 575) - .16 * ss(7, 5.7, Y); H += .20 * np.exp(-((w - .38) / .26) ** 2) * (1 + .4 * noise(X, Y, 0, 1.7, 576)) * free; cut = ss(.10, -.06, w); low = stone + .018 + .016 * noise(X, Y, 0, 3, 577) + .010 * noise(X, Y, 0, 9, 578); H = H * (1 - cut) + low * cut; red = 1 - cut * np.clip(.62 + .6 * noise(X, Y, 0, 1.0, 579), 0, 1); G = 1 - .14 * cut * ss(-.5, 0, w)
        dive = dive * (1 - cut)
    H = H * (1 - dive) - .12 * dive; sheet(p, X, Y, H, -99, 'concrete', np.stack([red, G, X * 0], -1), 17000 if door else 6000, agg=3)
    return p


def cross(n, ruts):
    p = Piece(n); h = 9.5; X, Y = patch(-h, h, -h, h, .075 if ruts else .11); ax, ay = np.abs(X), np.abs(Y); jx, jy = ss(h - 1.6, h - .02, ax), ss(h - 1.6, h - .02, ay); r = 2.6; q = np.hypot(np.maximum(6 + r - ax, 0), np.maximum(6 + r - ay, 0)); inside = (ax > 6) & (ay > 6); lift = ss(r + .25, r - .15, np.where(inside, q, 99))
    base = .25 + .05 * fbm(X, Y, 0, .3, 591, 3) + .014 * noise(X, Y, 0, 2, 592) + .20 * lift; wx, wy = jx / (jx + jy + 1e-6), jy / (jx + jy + 1e-6); j = np.maximum(jx, jy); flat = lambda a: np.where(a < 5.9, end(a), .25 + .035 * noise(a, 0, 0, .55, 501) + .012 * noise(a, 0, 0, 2.2, 502) + .15 * ss(5.7, 6.35, a) + .06 * np.exp(-((a - 6.5) / .5) ** 2) + .30 * ss(8.1, 9.5, a) ** 1.7 * 1)
    H = base * (1 - j) + (flat(Y) * wx + flat(X) * wy) * j; red = np.ones_like(X); G = red.copy()
    if ruts: t, rim = tracks(Y - 1.6 - .16 * np.sin(np.pi * X / h) * ss(h, h - 2, ax), .030 * noise(X, Y, 0, 2.2, 597) + .022 * noise(X, Y, 0, 6.5, 598)); rim = rim * (1 + .8 * noise(X, Y, 0, 3.5, 599)); low = .035 + .02 * noise(X, Y, 0, 2.2, 595); H = (H + rim) * (1 - t) + low * t; red = 1 - t * np.clip(.48 + .5 * noise(X, Y, 0, .9, 596), 0, .9); G = 1 - .16 * t
    sheet(p, X, Y, H, -99, 'asphalt', np.stack([red, G, X * 0], -1), 34000 if ruts else 14000, agg=3); return p


def ledge(n):
    """a long cushion that hangs a little over the edge; y = 0 is the wall behind it, y = -.32 the edge"""
    p = Piece(n); m, k = 60, 13; x = np.linspace(-1.5, 1.5, m); t = np.linspace(0, 1, k); e = np.minimum(1, np.minimum(x + 1.5, 1.5 - x) / .12) ** .5; h = .17 * (1 + .30 * noise(x, 0, 0, .9, 601) + .12 * noise(x, 0, 0, 3, 602)) * np.maximum(e, .02); d = .35 + .035 * noise(x, 5, 0, 1.4, 603)
    a = t * np.pi * .62; V = np.stack([np.repeat(x[:, None], k, 1), -d[:, None] * np.sin(np.minimum(a, np.pi / 2))[None] - 0 * x[:, None], h[:, None] * np.cos(a)[None] * 1.0 - .0], -1); V[..., 2] = np.where(a > np.pi / 2, V[..., 2] * .55, V[..., 2] * .8 + .2 * h[:, None]); V[:, -1, 1] += .10; V = np.concatenate([V, np.stack([x, x * 0 - .05, x * 0 - .002], -1)[:, None]], 1); F = quads(m, k + 1); F = F if np.cross(V[31, 2] - V[30, 2], V[30, 3] - V[30, 2])[2] > 0 else F[:, ::-1]; G = np.ones((m, k + 1)); G[:, -3:] = .8; p.add(V.reshape(-1, 3), F, 'snow', np.stack([G * 0 + 1, G, G * 0], -1).reshape(-1, 3)); return p


SHAPES = {'sedan': [(-2.28, .35), (-2.32, .78), (-2.10, .98), (-1.50, 1.02), (-.95, 1.42), (.45, 1.45), (1.10, 1.00), (2.10, .86), (2.30, .62), (2.28, .35)],
          'van': [(-2.42, .35), (-2.46, 1.80), (-2.32, 2.02), (1.00, 2.04), (1.72, 1.18), (2.32, 1.00), (2.44, .70), (2.42, .35)],
          'pickup': [(-2.72, .42), (-2.74, .98), (-.80, 1.00), (-.66, 1.70), (.62, 1.74), (1.20, 1.14), (2.58, 1.02), (2.74, .72), (2.70, .42)]}


def car(n, kind):
    """a car that stood here since the first snow. The front is at +X; the side at +Y lies in the lee and shows some of its doors and glass"""
    p = Piece(n); S = np.array(SHAPES[kind]); x0, x1 = S[0, 0], S[-1, 0]; X, Y = patch(x0 - 1.5, x1 + 1.9, -2.3, 2.1, .05); order = np.argsort(S[:, 0], kind='stable'); T = S[order]; seed = 611 + 20 * list(SHAPES).index(kind); line = np.interp(X, T[:, 0], T[:, 1]); belt = .98; w = np.abs(Y); slope = belt + (.86 - w) / .16 * .75
    shape = np.where((X > x0) & (X < x1) & (w < .87), np.where(line > belt, np.minimum(line, np.maximum(slope, belt)), line), 0); bin_ = (kind == 'pickup') * ss(-2.60, -2.45, X) * ss(-.80, -.95, X) * ss(.76, .66, w); shape = shape - .22 * bin_; body = ndi.gaussian_filter(shape, 1.5)
    lie = .21 + .06 * fbm(X, Y, 0, .8, seed, 3) + .05 * ss(.9, 2.0, X) - .05 * ss(1.15, 1.4, line) + .02 * noise(X, Y, 0, 3.5, seed + 4); out = np.maximum(np.maximum(x0 - X, X - x1), w - .87); lee = Y > 0; dr = np.where(lee, .30, .62) + .10 * noise(X, 0, Y, .5, seed + 5); drift = dr * np.exp(-(np.maximum(out, 0) / np.where(X > x1, 1.0, np.where(lee, .5, .75))) ** 1.5); on = ss(.10, .45, body); H = np.maximum((body + lie) * on, drift); H = ndi.gaussian_filter(H, .9); H = H - .16 * ss(.8, 1.4, out) - .04
    g = np.hypot(*np.gradient(H, .05)); wall = (g > 2.0) & lee & (np.abs(w - .87) < .16) & (X > x0 + .40) & (X < x1 - .45) & (H < body + lie * .8) & (H > dr + .06); from forest import _cut; _cut(p, X, Y, np.where(H < 0, H * 6, H).clip(-.22), ~wall & (H > -.12), 'snow', np.stack([X * 0 + 1, 1 - .10 * ss(1.3, 2.4, g) * (body > .1), X * 0], -1), 13000)
    from collections import Counter; V, F = p.V[-1], p.F[-1]; E = [tuple(e) for f in F for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))]; C = Counter(tuple(sorted(e)) for e in E)        # the snow is thick where it breaks off over the doors
    for a, b in E:
        if C[tuple(sorted((a, b)))] == 1 and min(V[a, 2], V[b, 2]) > .72 and max(abs(V[a, 1]), abs(V[b, 1])) < 1.0 and x0 - .1 < V[a, 0] < x1 + .1: lo = lambda q: (q[0], q[1] - .03, max(q[2] - .26, .6)); p.add([V[a], V[b], lo(V[b]), lo(V[a])], [(0, 2, 1), (0, 3, 2)], 'snow', np.tile((1, .88, 0), (4, 1)))
    m = 60; t = np.linspace(x0, x1, m); top = np.interp(t, T[:, 0], T[:, 1]); q = [(0, .30), (.86, .32), (.87, .62), (.86, .94), (.80, 1.02), (.70, 9)]        # the body behind it
    for s in (-1, 1):
        V = np.array([[(x, s * a, min(z, h - .02)) for a, z in q] + [(x, 0, h - .02)] for x, h in zip(t, top)]); F = quads(m, len(q) + 1); F = F if s > 0 else F[:, ::-1]; F = F[:, ::-1] if np.cross(V[30, 2] - V[29, 2], V[30, 3] - V[29, 2])[1] * s < 0 and s > 0 else F; N = np.zeros_like(V); N[..., 1] = s; N[..., 2] = .2; dust = np.clip(.42 + .6 * noise(V[..., 0], V[..., 2] * 2, s, 1.6, seed + 6), 0, .85); p.add(V.reshape(-1, 3), F, 'green', np.stack([dust, dust * 0 + .8, dust * 0], -1).reshape(-1, 3), N.reshape(-1, 3))
    for x, d in ((x0, -1), (x1, 1)): z = np.interp(x, T[:, 0], T[:, 1]); V = np.array([(x, -.86, .30), (x, .86, .30), (x, .84, .60), (x, -.84, .60)]); p.add(V, np.array([(0, 1, 2), (0, 2, 3)])[:, ::d], 'green', np.tile((.5, .7, 0), (4, 1)))
    y = .845; glass = dict(sedan=[(-1.05, -.30), (-.22, .62)], van=[(.15, 1.05)], pickup=[(-.52, .60)])[kind]
    for a, b in glass: h0, h1 = 1.03, np.interp([a + .12, b - .22], T[:, 0], T[:, 1]).min() - .13; V = np.array([(a, y + .01, h0), (b, y + .01, h0), (b - .16, y - .085, h1), (a + .06, y - .085, h1)]); p.add(V, [(0, 2, 1), (0, 3, 2)], 'rubber', np.tile((.16, .9, 0), (4, 1)), np.tile((0, 1, .25), (4, 1)))
    for a in ([-1.0, .02, .95] if kind != 'van' else [.05, 1.10]): bar(p, (a, .872, .40), (a, .872, .98), .012, .008, 'rubber', (0, 1, 0))
    for a in ([-.35, .55] if kind != 'van' else [.30]): bar(p, (a - .07, .885, .86), (a + .07, .885, .86), .03, .03, 'galv')
    for c in (x0 + .72, x1 - .78): r = np.linspace(0, np.pi, 11); V = np.concatenate([[(c, .878, .34)], np.stack([c + .36 * np.cos(r), r * 0 + .878, .34 + .36 * np.sin(r)], -1)]); p.add(V, [(0, i + 1, i) for i in range(1, 11)], 'rubber', np.tile((.1, .6, 0), (12, 1)), np.tile((0, 1, 0), (12, 1)))
    for s in (-1, 1): z = 1.06; bar(p, (.78, s * .90, z), (.78, s * 1.08, z), .10, .13, 'rubber', edge=.03, snow=.06)
    return p


def signal(n):
    """a mast with an arm over the road (towards -Y) and three lights that are out"""
    p = Piece(n); tube(p, [(0, 0, -.3), (0, 0, 3), (0, 0, 6.35)], [.115, .10, .085], 'galv', 12, 0, True, .8, .15, .8); tube(p, [(0, 0, .0), (0, 0, .14)], .19, 'galv', 12, .02, True, .7, .5); y = np.linspace(0, -6.4, 9); tube(p, np.stack([y * 0, y, 6.0 + .32 * np.sin(-y / 6.4 * 1.5)], -1), np.linspace(.075, .045, 9), 'galv', 10, .07, True, .85, .1)
    def head(y, z, face):
        q = Piece('h'); bar(q, (0, 0, -.5), (0, 0, .5), .33, .20, 'rubber', (1, 0, 0), edge=.03)
        for k in (-1, 0, 1):
            tube(q, [(-.10, 0, k * .32), (-.112, 0, k * .32)], .105, 'rubber', 14, 0, True, .55); a = np.linspace(-.35 * np.pi, 1.35 * np.pi, 13); V = np.array([[(-.10 - d, .125 * math.cos(t), k * .32 + .125 * math.sin(t)) for d in (0, .17 * (.45 + .55 * max(0, math.sin(t))))] for t in a]).reshape(-1, 3); F = quads(13, 2); q.add(V, F, 'rubber', np.tile((0, .8, 0), (26, 1))); q.add(V, F[:, ::-1], 'rubber', np.tile((0, .6, 0), (26, 1))); ridge(q, (-.10, 0, k * .32 + .125), (-.27, 0, k * .32 + .125), .085, .06, k + 5)
        ridge(q, (0, -.15, .5), (0, .15, .5), .10, .12, 3); q.move(turn('z', face)); p.join(q, shift((0, y, z)))
    head(-6.0, 5.75, 0); head(-3.4, 5.72, 0); head(-.32, 3.3, 0); [bar(p, (0, y, 6.24), (0, y, 6.4), .05, .05, 'galv', (1, 0, 0)) for y in (-6.0,)]; X, Y = patch(-.9, 1.6, -.9, .9, .09); d = np.maximum(0, np.hypot(np.where(X > 0, X * .5, X), Y) - .12); sheet(p, X, Y, .36 * np.exp(-(d / .42) ** 1.6) * (1 + .3 * noise(X, Y, 0, 1.6, 9)) - .035); return p


BUILD = {'SM_City_Street': lambda n: street(n, 'plain'), 'SM_City_Street_Drift': lambda n: street(n, 'Drift'), 'SM_City_Street_Ruts': lambda n: street(n, 'Ruts'), 'SM_City_Street_RutsEnd': lambda n: street(n, 'RutsEnd'), 'SM_City_Street_RutsDoor': lambda n: street(n, 'RutsDoor'), 'SM_City_Cross': lambda n: cross(n, 0), 'SM_City_CrossRuts': lambda n: cross(n, 1),
         'SM_City_Walk': lambda n: walk(n, 'plain'), 'SM_City_WalkDrift': lambda n: walk(n, 'Drift'), 'SM_City_WalkDoor': lambda n: walk(n, 'Door'), 'SM_City_Ledge': ledge, 'SM_City_Car': lambda n: car(n, 'sedan'), 'SM_City_Car_Van': lambda n: car(n, 'van'), 'SM_City_Car_Pickup': lambda n: car(n, 'pickup'), 'SM_City_Signal': signal}
