"""What stands along the road. X runs along it, the road is on -Y, y = 0 is the side of the rail that a car would touch.
SM_Rail_A/_B (3.81 m, B older), _Long (7.62 m), _End, _Bent, _Torn, _Hanging, _Buried; SM_RailPost; SM_CablePosts (old wooden posts with a cable, 4.8 m); SM_Jersey, SM_Jersey_Tipped; SM_Stake (snow stake), SM_Stake_Bent; SM_Reflector (round, on a post), SM_Delineator"""
from land import *
Zc = .55; W = 3.81
_z = np.array([-.156, -.138, -.105, -.070, -.030, 0, .030, .070, .105, .138, .156]); _y = np.array([.060, .030, .004, .006, .070, .083, .070, .006, .004, .030, .060])        # seen from the end: two waves


def beam(p, P, roll=0.0, rust=.15, seed=0, crumple=0.0, snow=.05):
    """the pressed steel band along a line of points (its middle, on the road side)"""
    P = np.asarray(P, float); roll = np.radians(np.broadcast_to(roll, len(P))); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array((0, 0, 1.)) - T * T[:, 2:3]; up /= np.linalg.norm(up, axis=1, keepdims=True); s = np.cross(up, T); u = up * np.cos(roll)[:, None] + s * np.sin(roll)[:, None]; s = np.cross(u, T); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    k = len(_z); squash = 1 - crumple * np.abs(noise(L * 2.2, seed, 0, 1, seed + 5)); arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_z), np.diff(_y)))])
    V = P[:, None] + u[:, None] * (_z[None, :, None] * squash[:, None, None]) + s[:, None] * (_y[None, :, None] + crumple * .06 * noise(L[:, None] * 3, _z[None] * 9, 0, 1, seed + 6)[..., None]); dz, dy = np.gradient(_z), np.gradient(_y); n = -s[:, None] * dz[None, :, None] + u[:, None] * dy[None, :, None]
    F = quads(len(P), k); ok = np.cross(V[1, 5] - V[0, 5], V[0, 6] - V[0, 5]) @ n[0, 5] > 0; F = F if ok else F[:, ::-1]; ru = np.clip(rust + .35 * noise(L[:, None] * .8, _z[None] * 4, 0, 1, seed + 7) + .5 * rust * (np.abs(_z)[None] > .13), 0, 1); st = .75 * ss(.1, .7, noise(L[:, None], _z[None] * 6, 0, 1.6, seed + 8)) * ss(-.2, .8, u[:, None, 2] * 1.0 * np.where(dy < 0, 1, .25)[None]) + .9 * (dy < -.02)[None] * ss(.4, .9, noise(L[:, None] * .7, 0, 0, 1, seed + 9) + .75); UV = np.stack(np.broadcast_arrays(L[:, None], arc[None]), -1).reshape(-1, 2)
    p.add(V.reshape(-1, 3), F, 'galv', np.stack([st, np.ones_like(ru), ru], -1).reshape(-1, 3), n.reshape(-1, 3), UV); p.add((V - n / np.linalg.norm(n, axis=-1, keepdims=True) * .004).reshape(-1, 3), F[:, ::-1], 'galv', np.stack([ru * 0, np.full_like(ru, .75), np.clip(ru * 1.3, 0, 1)], -1).reshape(-1, 3), -n.reshape(-1, 3), UV)
    if snow:
        for i in range(0, len(P) - 1, 2):
            j = min(i + 2, len(P) - 1); a, b = V[i, -1] - s[i] * .012, V[j, -1] - s[j] * .012
            if u[i, 2] > .6: ridge(p, a, b, .028, snow, seed + i // 2, .05)


def post(p, x, lean=(0, 0), h=.72, y=.09, rust=.2, block=True, seed=0, snow=.05):
    q = Piece('post'); up = (0, 1, 0)
    for dy in (.0, .15): bar(q, (0, .15 + dy, -.4), (0, .15 + dy, h), .10, .007, 'galv', up, edge=.001, rust=rust, seed=seed)
    bar(q, (0, .225, -.4), (0, .225, h), .006, .145, 'galv', up, edge=.001, rust=rust, seed=seed)
    if block: bar(q, (0, .075, Zc - .18), (0, .075, Zc + .18), .14, .145, 'wood', up, edge=.008, seed=seed + 1); ridge(q, (-.06, .075, Zc + .18), (.06, .075, Zc + .18), .066, snow, seed)
    ridge(q, (0, .15, h), (0, .30, h), .045, snow * 1.3, seed + 2); tube(q, [(0, .066, Zc), (0, .088 - .11, Zc)], .014, 'galv', 6, 0, True, 1, rust); q.move(turn('x', lean[0]) @ turn('y', lean[1])); p.join(q, shift((x, y - .012, 0)))


def drift(p, x0, x1, h, seed, y0=.12, wide=.55, ends=.5, lee=1.6):
    X, Y = patch(x0, x1, y0 - wide * 1.8, y0 + wide * 1.8 * lee, .09); d = np.where(Y < y0, (y0 - Y) / wide, (Y - y0) / (wide * lee)); H = h * np.exp(-d ** 1.7) * (1 + .40 * noise(X, Y, 0, .8, seed) + .12 * noise(X, Y, 0, 3, seed + 1)) - .05 * h - .02
    if ends: H = H * ss(0, ends, np.minimum(X - x0, x1 - X)) - .03 * (1 - ss(0, ends, np.minimum(X - x0, x1 - X)))
    sheet(p, X, Y, H, -.02)


def line(L, n=9): return np.stack([np.linspace(-L / 2, L / 2, n), np.zeros(n), np.full(n, Zc)], -1)


def straight(n, L=W, rust=.12, seed=1, sag=0.0):
    p = Piece(n); P = line(L, max(9, round(L * 3))); P[:, 2] += sag * noise(P[:, 0], 0, 0, .5, seed) * ss(0, .6, L / 2 - np.abs(P[:, 0])); beam(p, P, 0, rust, seed); x = -L / 2 + W / 4
    while x < L / 2: post(p, x, (3 * noise(x, 0, 0, 1, seed), 3 * noise(x, 5, 0, 1, seed)), rust=rust, seed=seed + int(x * 9 + 40)); x += W / 2
    drift(p, -L / 2, L / 2, .20, seed, ends=0) if False else drift(p, -L / 2 - .25, L / 2 + .25, .17, seed); return p


def end(n):
    """the last piece: it sinks into the ground on +X, turned a quarter"""
    p = Piece(n); t = np.linspace(0, 1, 22); P = np.stack([-W / 2 + t * 5.2, .55 * t ** 2, Zc - .75 * ss(.25, 1, t)], -1); beam(p, P, -88 * ss(.25, .95, t), .25, 3); post(p, -W / 4); post(p, W / 4, h=.45, block=False, y=.2); drift(p, -W / 2 - .2, 3.7, .22, 3, wide=.6); return p


def bent(n):
    """something hit it and went no further"""
    p = Piece(n); x = np.linspace(-W, W, 41); g = np.exp(-(x / .85) ** 2); P = np.stack([x, .62 * g + .05 * noise(x, 0, 0, 1.2, 4) * g, Zc - .14 * g + .05 * noise(x, 3, 0, 1.4, 5) * g], -1); beam(p, P, 26 * g, .22, 4, .0); [post(p, a, l, seed=i) for i, (a, l) in enumerate(((-W * .75, (0, 1)), (-W / 4, (-13, 9)), (W / 4, (-34, -14)), (W * .75, (-3, 0))))]; drift(p, -W - .25, W + .25, .16, 4, .2); return p


def torn(n):
    """here something went through: the band is ripped off on +X and curls away"""
    p = Piece(n); t = np.linspace(0, 1, 30); a = 1.9 * ss(.45, 1, t) ** 1.3; dx, dy = np.cos(a), np.sin(a); st = 4.3 / 29; P = np.stack([-W / 2 + np.cumsum(dx) * st, np.cumsum(dy) * st, Zc - .30 * ss(.4, 1, t) + .06 * noise(t * 9, 0, 0, 1, 6) * t], -1); beam(p, P, 38 * ss(.45, 1, t), .32, 6, .5); post(p, -W / 4, (-5, -8)); post(p, W / 4 + .4, (-58, -22), block=False); drift(p, -W / 2 - .2, 2.7, .17, 6, .25, .7); return p


def hanging(n):
    """the ground under it has gone: posts swing free"""
    p = Piece(n); x = np.linspace(-W, W, 41); P = np.stack([x, .10 * np.cos(x / W * 1.57) + .03 * noise(x, 1, 0, .8, 8), Zc - .42 * np.cos(x / W * 1.5708) ** 2], -1); beam(p, P, 14 * np.cos(x / W * 1.57), .30, 8)
    for a, l in ((-W * .75, (2, 5)), (-W / 4, (13, -4)), (W / 4, (17, 6)), (W * .75, (4, -5))): z = -.42 * math.cos(a / W * 1.5708) ** 2; q = Piece('q'); post(q, 0, l, seed=int(a * 7 + 50)); p.join(q, shift((a, .1 * math.cos(a / W * 1.57), z)))
    return p


def buried(n): p = Piece(n); beam(p, line(W), 0, .2, 9, 0, .08); post(p, -W / 4, seed=3, snow=.12); post(p, W / 4, seed=4, snow=.12); drift(p, -W / 2 - .3, W / 2 + .3, .62, 9, .22, .75, .6); return p


def cable(n):
    p = Piece(n); R = np.random.default_rng(10); tops = []
    for i, x in enumerate((-2.4, 0, 2.4)): l = R.normal(0, .06, 2); a, b = np.array((x, .12, -.3)), np.array((x + l[0], .12 + l[1], .82)); tube(p, [a, (a + b) / 2, b - (0, 0, .03), b], [.10, .095, .09, .07], 'wood', 10, .0, True, 1, 0, .8); q = b * 1; tube(p, [b - (0, 0, .01), b + (0, 0, .05), b + (0, 0, .085)], [.092, .08, .02], 'snow', 10, 0, True); tops.append(b)
    for z in (-.16, -.42):
        for a, b in zip(tops, tops[1:]): t = np.linspace(0, 1, 9); P = a + (b - a) * t[:, None]; P[:, 1] -= .10; P[:, 2] += z - .05 * np.sin(np.pi * t); tube(p, P, .011, 'galv', 5, .012, False, 1, .5)
    drift(p, -2.9, 2.9, .24, 11, .12, .5); return p


def jersey(n, tip=False):
    p = Piece(n); q = Piece('j'); L = 3.0; c = np.array([(-.30, 0), (-.30, .075), (-.17, .33), (-.085, .80), (-.07, .815), (.07, .815), (.085, .80), (.17, .33), (.30, .075), (.30, 0)]); x = np.linspace(-L / 2, L / 2, 13)
    for i in range(9):
        a, b = c[i], c[i + 1]; g = np.array((0, (b - a)[1], -(b - a)[0])) * -1; g = g / np.linalg.norm(g); m = max(2, int(np.linalg.norm(b - a) / .12) + 1); t = np.linspace(0, 1, m); V = np.stack(np.broadcast_arrays(x[:, None], (a[0] + (b - a)[0] * t)[None], (a[1] + (b - a)[1] * t)[None]), -1); V = V - (np.abs(x)[:, None, None] > L / 2 - .01) * 0; F = quads(13, m); F = F if np.cross(V[1, 0] - V[0, 0], V[0, 1] - V[0, 0]) @ -g > 0 else F[:, ::-1]; st = .8 * ss(.1, .6, noise(V[..., 0], V[..., 2], i, 2, 12)) * (abs(g[2]) > .3); p2 = np.stack([st, .7 + .3 * ss(0, .3, V[..., 2]), st * 0], -1); q.add(V.reshape(-1, 3), F, 'concrete', p2.reshape(-1, 3), np.tile(-g, (V.size // 3, 1)))
    bar(q, (-L / 2, 0, .012), (L / 2, 0, .012), .60, .02, 'concrete', edge=.001)
    for s in (-1, 1): V = np.column_stack([np.full(10, s * L / 2), c]); q.add(V, np.array([(0, i, i + 1) for i in range(1, 9)])[:, ::-s], 'concrete', np.tile((0, .85, 0), (10, 1)), np.tile((s, 0, 0), (10, 1)))
    for s in (-1, 1): tube(q, [(s * (L / 2 - .02), 0, .62), (s * (L / 2 + .06), 0, .62), (s * (L / 2 + .06), 0, .52), (s * (L / 2 - .02), 0, .52)], .010, 'galv', 5, 0, False, 1, .9)
    if not tip: ridge(q, (-L / 2, 0, .815), (L / 2, 0, .815), .078, .11, 13, .07); p.join(q); drift(p, -1.9, 1.9, .25, 12, 0, .5)
    else: q.move(turn('x', 97)); q.move((0, .35, .28)); q.move(turn('z', 14)); p.join(q); X, Y = patch(-1.9, 2.0, -1.2, 1.5, .09); sheet(p, X, Y, .23 * np.exp(-((Y - .05 - .25 * X) / .5) ** 2) * ss(1.9, 1.3, np.abs(X)) * (1 + .4 * noise(X, Y, 0, 1.4, 14)) - .03, -.02); ridge(p, (-1.35, -.31, .57), (1.35, .36, .57), .16, .12, 15, .08)
    return p


def stake(n, bend):
    p = Piece(n); t = np.linspace(0, 1, 12); P = np.stack([.05 * t + bend * ss(.35, .8, t) * .8, .02 * t, -.3 + 2.3 * t - bend * ss(.35, 1, t) * .9], -1); tube(p, P, .013, 'stake', 6, 0, True, 1, 0, .8)
    a, b = np.interp(.80, t, np.arange(12)), 11; q = [P[int(a)], P[-1]]; tube(p, np.array(q) + (.001, 0, 0), .0165, 'reflect', 8, 0, True); X, Y = patch(-.4, .8, -.4, .4, .06); sheet(p, X, Y, .10 * np.exp(-((X / np.where(X < 0, .16, .34)) ** 2 + (Y / .17) ** 2)) - .02, -.015); return p


def reflector(n, flat):
    p = Piece(n)
    if flat: bar(p, (0, 0, -.3), (.03, 0, 1.15), .10, .025, 'white', (1, 0, 0), snow=0, edge=.01, seed=2); bar(p, (.012, 0, .86), (.022, 0, 1.06), .085, .031, 'reflect', (1, 0, 0), edge=.002); ridge(p, (.03, -.04, 1.15), (.03, .04, 1.15), .02, .05, 5, .02)
    else: bar(p, (0, 0, -.3), (.04, .02, 1.25), .045, .035, 'galv', (1, 0, 0), edge=.003, rust=.35); tube(p, [(.016, .018, 1.10), (.004, .018, 1.10)], .055, 'reflect', 14, 0, True); tube(p, [(.024, .018, 1.10), (.017, .018, 1.10)], .062, 'galv', 14, 0, True); ridge(p, (.035, -.01, 1.25), (.035, .05, 1.25), .022, .05, 6, .02)
    X, Y = patch(-.45, .9, -.45, .45, .06); sheet(p, X, Y, .16 * np.exp(-((X / np.where(X < 0, .18, .38)) ** 2 + (Y / .19) ** 2)) - .02, -.015); return p


BUILD = {'SM_Rail_A': straight, 'SM_Rail_B': lambda n: straight(n, W, .55, 2, .05), 'SM_Rail_Long': lambda n: straight(n, W * 2, .22, 7), 'SM_Rail_End': end, 'SM_Rail_Bent': bent, 'SM_Rail_Torn': torn, 'SM_Rail_Hanging': hanging, 'SM_Rail_Buried': buried, 'SM_CablePosts': cable, 'SM_Jersey': jersey, 'SM_Jersey_Tipped': lambda n: jersey(n, True), 'SM_Stake': lambda n: stake(n, 0), 'SM_Stake_Bent': lambda n: stake(n, .7), 'SM_Reflector': lambda n: reflector(n, 0), 'SM_Delineator': lambda n: reflector(n, 1)}
