"""Bare winter trees and what a storm leaves of them. The conifers are in tools/vehicles/snow_trees.py; these stand between them.
SM_Bare_Maple1/2, _Birch1/2/3, _Aspen, _Sapling, _Brush1/2, _Snag, _Snapped (top still hanging), SM_Tree_Fallen (across a road, 9 m, crown on +Y), SM_Log, SM_Stump_Cut, SM_Stump_Torn, SM_Branch1/2, SM_Hedge (field edge, 6 m)
The tall ones come a second time as ..._Far with a quarter of the triangles."""
from land import *


def grow(R, P0, d, L, r, seed_n, up=.0, wander=.12, bow=0.0, taper=.85, tip=.12):
    """a line that wanders; up > 0 turns it to the sky, < 0 lets it hang"""
    n = seed_n; P = [np.asarray(P0, float)]; d = np.asarray(d, float) / np.linalg.norm(d); step = L / n
    for i in range(n): d = d + R.normal(0, wander, 3) + (0, 0, up * (i + 1) / n) + np.array((bow, 0, 0)) * (i / n); d /= np.linalg.norm(d); P.append(P[-1] + d * step)
    return np.array(P), r * ((1 - np.linspace(0, 1, n + 1) * (1 - tip)) ** taper), d


def side(d, az, out): t = np.asarray(d, float) / np.linalg.norm(d); u = np.cross(t, (0, 0, 1) if abs(t[2]) < .92 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(t, u); o = math.radians(out); return t * math.cos(o) + (u * math.cos(az) + v * math.sin(az)) * math.sin(o)


SP = {  # height, trunk radius, bark, first limb at (share of h), limbs, limb length, limb angle, their lift, twigs per metre, twig length, hang
    'maple': dict(h=11, r=.21, bark='bark', low=.20, limbs=17, ll=.44, ang=52, lift=.16, sub=2.3, tl=.44, hang=.02, lean=.04),
    'oak': dict(h=9.5, r=.27, bark='bark', low=.17, limbs=15, ll=.50, ang=66, lift=.12, sub=2.3, tl=.42, hang=.0, lean=.03, wander=.21),
    'birch': dict(h=12, r=.115, bark='birch', low=.28, limbs=24, ll=.25, ang=42, lift=.03, sub=3.3, tl=.40, hang=-.16, lean=.05),
    'aspen': dict(h=13, r=.13, bark='birch', low=.48, limbs=18, ll=.20, ang=55, lift=.13, sub=2.7, tl=.42, hang=.05, lean=.02),
    'sapling': dict(h=3.6, r=.028, bark='bark', low=.18, limbs=14, ll=.34, ang=40, lift=.10, sub=3.5, tl=.34, hang=.0, lean=.06)}


def bare(p, kind, seed, far=False, h=None, cut=1.0, M=None, top=True, bow=0.0, snow=1.0):
    """cut < 1: the trunk ends there"""
    S = dict(SP[kind]); h = h or S['h']; k = h / S['h']; R = np.random.default_rng(seed); q = Piece('t'); w = S.get('wander', .13); bk = S['bark']; thin = 'bark'
    n = 14; P, r, _ = grow(R, (0, 0, -.25), (R.normal(0, S['lean']) + .02, R.normal(0, S['lean']), 1), h + .25, S['r'] * k ** .8, n, .05, .045 if bk == 'birch' else .06, bow * .5, .9, .06); r[0] *= 1.45; r[1] *= 1.08; m = max(2, round(n * cut)) + 1
    tube(q, P[:m], r[:m], bk, 7 if far else 12, 0, True, 1, 0, .75 * snow); L = np.linspace(0, h, n + 1); tips = []
    for i in range(S['limbs']):
        f = S['low'] + (1 - S['low']) * ((i + R.uniform(.1, .9)) / S['limbs']) ** .92; az = i * 2.39996 + R.uniform(-.5, .5); a = np.array([np.interp(f * h, L, P[:, c]) for c in range(3)]); rr = np.interp(f * h, L, r); ll = h * S['ll'] * (1.12 - f) ** .75 * R.uniform(.62, 1.12); lk = [R.random() for _ in range(4)]; rs = int(R.integers(1 << 30))
        if f > cut - .03: continue
        Q = np.random.default_rng(rs); lr = min(rr * .62, .015 * ll + .004); A, ar, _ = grow(Q, a, side((0, 0, 1), az, S['ang'] * (1.15 - .45 * f) * (.8 + .4 * lk[0])), ll, lr, 7, S['lift'], w, .03, .8, .18); tube(q, A, ar, bk if lr > .045 else thin, 4 if far else 6, .022 * snow, False, 1, 0, 0, 1); la = np.linspace(0, ll, 8)
        for j in range(max(3, round(ll * S['sub'] / k))):
            g = .20 + .80 * (j + Q.random()) / max(3, round(ll * S['sub'] / k)); s0 = np.array([np.interp(g * ll, la, A[:, c]) for c in range(3)]); dr = A[min(7, int(g * 7) + 1)] - A[min(6, int(g * 7))]; sl = ll * S['tl'] * (1.15 - .75 * g) * Q.uniform(.6, 1.2) + .12 * k; sr = max(.0042, min(np.interp(g * ll, la, ar) * .7, .010 * sl + .003)); b = side(dr, Q.uniform(0, 6.28), Q.uniform(28, 58)); b[2] += .12; B, br, _ = grow(Q, s0, b, sl, sr, 4, S['hang'], w * 1.2, .03, .7, .30); sub = np.random.default_rng(int(Q.integers(1 << 30)))
            if far and j % 2: continue
            tube(q, B, br * (1.5 if far else 1), thin, 3 if far else 4, .013 * snow, False)
            if far: continue
            for t in range(max(2, round(sl * 5.2 / k ** .5))):
                g2 = .15 + .85 * sub.random(); i2 = min(3, int(g2 * 4)); s1 = B[i2] + (B[i2 + 1] - B[i2]) * (g2 * 4 - i2); tl = sub.uniform(.18, .52) * k ** .5; e = side(B[i2 + 1] - B[i2], sub.uniform(0, 6.28), sub.uniform(25, 55)); C, cr, _ = grow(sub, s1, e, tl, .0036, 2, S['hang'] * 1.6, w * 1.4, .03, .6, .45); tube(q, C, cr, thin, 3, .007 * snow, False)
    if M is not None: q.move(M)
    p.join(q); return P, r


def foot(p, r, h=.20, R0=.95, seed=0, at=(0, 0), hollow=.35, bark='bark'):
    """drift round a trunk, longer behind it"""
    X, Y = patch(at[0] - R0, at[0] + R0 * 1.9, at[1] - R0, at[1] + R0, .085 if R0 < 1.3 else .13); x, y = X - at[0], Y - at[1]; d = np.hypot(np.where(x > 0, x * .55, x), y); H = h * np.exp(-(np.maximum(0, d - r) / (R0 * .42)) ** 1.6) * (1 + .35 * noise(X, Y, 0, 2.2, seed)) - .035; H -= hollow * h * np.exp(-((x + r * 1.5) / (r + .06)) ** 2 - (y / (r * 1.5 + .05)) ** 2); sheet(p, X, Y, H, -.02)


def splinters(p, c, d, r, n, L, seed):
    """torn wood where a trunk broke"""
    R = np.random.default_rng(seed); d = np.asarray(d, float) / np.linalg.norm(d); a = np.linspace(0, 6.283, n + 1)[:-1] + R.uniform(-.2, .2, n)
    for i in range(n): s = side(d, a[i], 90) * r * R.uniform(.25, .92); w = r * R.uniform(.16, .42); l = L * R.uniform(.25, 1) ** 1.3; o = c + s; q = [o - d * .10, o + d * l * .55 + R.normal(0, .02, 3), o + d * l + s * .22 + R.normal(0, .03, 3)]; tube(p, q, [w, w * .62, .003], 'wood', 4, .01, False, .95)


def one(kind, seed, **k):
    def f(n): p = Piece(n); P, r = bare(p, kind, seed, n.endswith('_Far'), **k); (n.endswith('_Far') or foot(p, r[0], .16 + r[0] * .6, .6 + 2.2 * r[0], seed)); return p
    return f


def brush(n, seed, stems, h):
    p = Piece(n); R = np.random.default_rng(seed)
    for i in range(stems):
        a = R.uniform(0, 6.28); P, r, d = grow(R, (R.normal(0, .20), R.normal(0, .20), -.08), (math.cos(a) * .45, math.sin(a) * .45, 1), h * R.uniform(.55, 1.05), .011, 5, -.05, .13, .04, .7, .25); tube(p, P, r, 'bark', 4, .010, False)
        for j in range(8):
            i1 = R.integers(1, 5); Q, q, _ = grow(R, P[i1], side(P[i1 + 1] - P[i1], R.uniform(0, 6.28), R.uniform(22, 48)), h * R.uniform(.16, .42), .0050, 3, .04, .16, .03, .7, .3); tube(p, Q, q, 'bark', 3, .010, False)
            for t in range(2): S, s, _ = grow(R, Q[1 + t], side(Q[2] - Q[1], R.uniform(0, 6.28), 40), h * R.uniform(.08, .2), .0032, 2, .03, .15, .02, .6, .5); tube(p, S, s, 'bark', 3, .008, False)
    foot(p, .12, .22, .95, seed); return p


def snag(n):
    p = Piece(n); P, r = bare(p, 'oak', 51, h=8.5, cut=.62, snow=1.2); e = P[round(14 * .62)]; splinters(p, e, (0.1, 0, 1), r[round(14 * .62)], 11, .8, 3); foot(p, .3, .30, 1.2, 5); return p


def snapped(n):
    """broken at 3 m, the crown hangs down beside it on +X"""
    p = Piece(n); P, r = bare(p, 'maple', 52, cut=.29); i = round(14 * .29); c, rr = P[i], r[i]; splinters(p, c, (.12, 0, 1), rr, 14, .75, 6)
    q = Piece('top'); bare(q, 'maple', 53, h=7.2); q.move(turn('y', 116) @ shift((0, 0, .15))); p.join(q, shift(c + (rr * .4, 0, .12))); splinters(p, c + (.12, 0, .16), (.9, 0, -.25), rr * .8, 9, .5, 7); foot(p, .3, .28, 1.2, 6); return _above(p)


def _above(p, low=-.35):
    for v in p.V: z = v[:, 2]; z[z < low] = low + (z[z < low] - low) * .02
    return p


def fallen(n):
    """torn out with its roots; lies along +Y, thick end and root plate at -Y"""
    p = Piece(n); q = Piece('t'); bare(q, 'maple', 54, h=11.5, snow=1.5); q.move(turn('y', 25) @ shift((0, 0, 0))); q.move(turn('x', -86) @ shift((0, 0, .25))); q.move((0, -3.2, .52)); p.join(_above(q, -.10)); R = np.random.default_rng(8)
    for i in range(26): a = R.uniform(0, 6.28); d = np.array((math.cos(a), -.35 - .3 * R.random(), math.sin(a))); P, r, _ = grow(R, (d[0] * .12, -3.25, .52 + d[2] * .12), d, R.uniform(.5, 1.25), R.uniform(.02, .075), 6, -.05, .22, 0, .8, .15); tube(p, P, r, 'bark', 6, .03, False, .8)
    b = Block((-1.25, -4.05, -.2), (1.45, -2.75, 1.75), .05); F = np.sqrt(((b.X) / 1.0) ** 2 + ((b.Z - .52) / .98) ** 2 + ((b.Y + 3.42) / .24) ** 2) * .24 - .24 + .10 * fbm(b.X, b.Y, b.Z, 2.2, 61, 4); b.piece('', F * .8, 'gravel', .12, .4, .5, 62, 5000, .16 * np.exp(-(((b.X[..., 0] - .3) / 1.1) ** 2 + ((b.Y[..., 0] + 3.4) / .5) ** 2)) - .07, into=p)
    X, Y = patch(-1.2, 1.7, -3.2, 6.2, .10); H = .24 * np.exp(-((X - .12) / np.where(X < .1, .32, .62)) ** 2) * (1 + .5 * noise(X, Y, 0, .8, 63)) * ss(6.2, 4.4, Y) * ss(-3.2, -2.6, Y) - .04; sheet(p, X, Y, H, -.02); return p


def log(n):
    p = Piece(n); R = np.random.default_rng(9); P, r, _ = grow(R, (-1.7, 0, .17), (1, .02, 0), 3.4, .19, 8, 0, .025, 0, .3, .8); P[:, 2] = .17; tube(p, P, r, 'bark', 14, .085)
    for x, a in ((-.7, 1.1), (.5, 2.2), (1.1, .5)): tube(p, [(x, 0, .2), (x + .1, math.cos(a) * .34, .2 + math.sin(a) * .34)], [.04, .03], 'bark', 6, .02)
    X, Y = patch(-2.2, 2.4, -.8, 1.0, .08); sheet(p, X, Y, .17 * np.exp(-((Y - .05) / .34) ** 2) * ss(2.3, 1.5, np.abs(X - .1)) * (1 + .5 * noise(X, Y, 0, 1.4, 64)) - .03, -.02); return p


def stump(n, torn):
    p = Piece(n); R = np.random.default_rng(12 + torn); h = .85 if torn else .48; a = np.linspace(0, 6.283, 25); z = np.array([-.15, 0, .08, .2, h * .7, h]); rad = .27 * (1 + .75 * np.exp(-np.maximum(0, z) / .11))[:, None] * (1 + .10 * np.sin(5 * a + 1)[None] * np.exp(-np.maximum(z, 0) / .3)[:, None] + .03 * noise(np.cos(a) * 2, np.sin(a) * 2, z[:, None], 1, 65)); V = np.stack([rad * np.cos(a), rad * np.sin(a), np.broadcast_to(z[:, None], rad.shape) + (0 if not torn else .16 * (z[:, None] == h) * noise(np.cos(a) * 3, np.sin(a) * 3, 0, 1, 66))], -1); N = np.stack([np.cos(a), np.sin(a), a * 0 + .1], -1); UV = np.stack(np.broadcast_arrays(a / 6.283 * 2, z[:, None] / SIZE['bark']), -1); C = np.stack(np.broadcast_arrays(.7 * ss(.4, .9, -np.cos(a))[None], .5 + .5 * ss(-.1, .3, z)[:, None], 0.), -1); p.add(V.reshape(-1, 3), quads(6, 25)[:, ::-1], 'bark', C.reshape(-1, 3), np.broadcast_to(N, V.shape).reshape(-1, 3), UV.reshape(-1, 2)); p.add(np.vstack([[0, 0, h], V[-1]]), [(0, i + 1, i + 2) for i in range(24)], 'wood')
    if torn: splinters(p, np.array((0, 0, h - .05)), (0, 0, 1), .25, 14, .55, 13)
    else: X, Y = patch(-.3, .3, -.3, .3, .035); d = .255 + .02 * noise(X, Y, 0, 4, 67) - np.hypot(X, Y); sheet(p, X, Y, h + np.where(d > 0, .15 * np.sqrt(np.clip(1 - (1 - np.minimum(1, d / .13)) ** 2, 0, 1)), -.05), h - .02)
    foot(p, .34, .24, 1.1, 14 + torn, hollow=.1); return p


def limb(n, seed, L):
    p = Piece(n); q = Piece('b'); bare(q, 'sapling', seed, h=L, snow=1.8); q.move(turn('x', -84) @ turn('z', 40)); q.move((0, -L * .4, .10)); return p.join(_above(q, -.05))


def hedge(n):
    p = Piece(n); R = np.random.default_rng(15)
    for i in range(6):
        q = Piece('s'); (bare(q, 'sapling', 80 + i, h=R.uniform(1.8, 3.6)) if i % 2 else q.join(brush('b', 90 + i, 10, 1.5))); p.join(q, shift((-2.6 + i * 1.02, R.uniform(-.25, .25), 0)))
    X, Y = patch(-3.4, 3.4, -1.2, 1.9, .11); sheet(p, X, Y, .33 * np.exp(-((Y - .1) / np.where(Y < .1, .55, .95)) ** 2) * ss(3.35, 2.6, np.abs(X)) * (1 + .4 * noise(X, Y, 0, .9, 68)) - .035, -.02); return p


BUILD = {'SM_Bare_Maple1': one('maple', 1), 'SM_Bare_Maple2': one('oak', 2), 'SM_Bare_Birch1': one('birch', 3), 'SM_Bare_Birch2': one('birch', 4, h=9.5, bow=.10), 'SM_Bare_Birch3': one('birch', 5, h=7, bow=.45), 'SM_Bare_Aspen': one('aspen', 6)}
BUILD.update({k + '_Far': v for k, v in list(BUILD.items())})
BUILD.update({'SM_Bare_Sapling': one('sapling', 7), 'SM_Brush1': lambda n: brush(n, 31, 13, 1.15), 'SM_Brush2': lambda n: brush(n, 32, 18, 1.9), 'SM_Snag': snag, 'SM_Snapped': snapped, 'SM_Tree_Fallen': fallen, 'SM_Log': log, 'SM_Stump_Cut': lambda n: stump(n, 0), 'SM_Stump_Torn': lambda n: stump(n, 1), 'SM_Branch1': lambda n: limb(n, 71, 2.4), 'SM_Branch2': lambda n: limb(n, 72, 3.4), 'SM_Hedge': hedge})
