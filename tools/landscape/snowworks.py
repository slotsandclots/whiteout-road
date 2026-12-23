"""What people, wheels and ploughs leave in the snow. Every trail is a strip that lies on the ground, 6 m along X, both ends sink away; it goes towards +X.
SM_Steps_Boots, SM_Steps_Bare (somebody walked without shoes), SM_Steps_Two (one follows the other), SM_Steps_Stop (they end in the middle), SM_Steps_Drag (somebody was dragged), SM_Steps_Dog, SM_Trampled (3.4 m, where many stood), SM_Trampled_Ring (a ring, 5 m), SM_Tracks_Car, SM_Tracks_Skid, SM_PlowWall_A, _B, _Gap (8 m, 1.7 m high, road on -Y), SM_Snow_Dug (a hole somebody dug), SM_Snow_Body (somebody or something lies under it), SM_Cornice (8 m, overhangs -Y, z = 0 is the edge it lies on)"""
from land import *


def boot(X, Y, x, y, a, bare=False, left=1, deep=.036):
    c, s = math.cos(a), math.sin(a); u = (X - x) * c + (Y - y) * s; v = (-(X - x) * s + (Y - y) * c) * left
    if bare: d = np.minimum.reduce([np.hypot((u + .085) / .034, v / .030) - 1, np.hypot((u - .040) / .042, (v - .004) / .043) - 1, np.hypot((u + .02) / .075, (v - .018) / .022) - 1] + [np.hypot((u - .112 + .010 * k * k * .55) / .015, (v + .034 - .0185 * k) / .0105) - 1 for k in range(5)]); return np.where(d < 0, -.030 * np.clip(-d * 4, 0, 1), .003 * np.exp(-d * 1.5))
    d = np.minimum(np.hypot((u + .10) / .050, v / .042) - 1, np.hypot((u - .055) / .098, (v - .004) / .056) - 1); arch = np.hypot((u + .035) / .060, v / .022) - 1; tread = .011 * np.clip(np.sin(u * 200), 0, 1) * (d < -.25); scuff = -.007 * np.exp(-((u - .19) / .06) ** 2 - (v / .036) ** 2)
    return np.where(np.minimum(d, arch) < 0, np.minimum(-deep * np.clip(-d * 3.5, 0, 1) + tread, -.30 * deep * np.clip(-arch * 4, 0, 1)), .005 * np.exp(-d * 2.2) + scuff)


def strip(n, marks, L=6.6, W=.40, seed=1, step=.012, tris=32000, h=.072, dark=.72, least=0):
    A = W + 1.45; p = Piece(n); X, Y = patch(-L / 2, L / 2, -A, A, step); q = np.minimum(L / 2 - np.abs(X) + .12 * noise(X, Y, 0, 1.1  , seed + 9) - .22, A - np.abs(Y) + .22 * noise(X, Y, 0, .8, seed) - .36); e = ss(-.02, 1.4, q); H = h * e * (1 + .22 * noise(X, Y, 0, 1.6, seed + 1)) + .004 * noise(X, Y, 0, 9, seed + 2) * e; D = np.zeros_like(H); U = np.zeros_like(H)
    for f in marks: d = f(X, Y); D = np.minimum(D, d); U = np.maximum(U, d)
    H = H + np.where(D < 0, D, U) * ss(.05, .95, q) + .42 * np.minimum(0, q) - .012 * (1 - ss(0, .3, q)); sheet(p, X, Y, H, col=np.stack([X * 0 + 1, 1 - dark * ndi.gaussian_filter(ss(least + .004, least + .020, ndi.maximum_filter(-D * ss(.05, .95, q), 3)), .5), X * 0], -1), tris=tris, dive=1, agg=2); return p


def walk(seed, bare=False, y0=0, x0=-2.7, x1=2.7, stride=.66, wide=.09, **k):
    R = np.random.default_rng(seed); M = []; x = x0; s = 1
    while x < x1: M.append(lambda X, Y, x=x, y=y0 + s * wide + R.normal(0, .02), a=s * .10 + R.normal(0, .05), s=s: boot(X, Y, x, y, a, bare, s, **k)); x += stride * R.uniform(.92, 1.08); s = -s
    return M


def drag(n):
    f = lambda X, Y: np.where(np.abs(Y - .05 * np.sin(X * 1.7)) < .24, -.038 * (.85 + .45 * noise(X, 0, 0, .9, 21)) * np.clip(1 - ((Y - .05 * np.sin(X * 1.7)) / .24) ** 4, 0, 1) + .008 * noise(X * .3, Y * 9, 0, 2, 5), .035 * np.exp(-(np.abs(Y - .05 * np.sin(X * 1.7)) - .24) / .05)); heel = lambda X, Y: np.minimum(*[-.056 * np.exp(-((Y - .05 * np.sin(X * 1.7) - s * .11 - .02 * np.sin(X * 4 + s)) / .028) ** 2) for s in (-1, 1)]); end = lambda g: lambda X, Y: g(X, Y) * ss(3.0, 1.7, np.abs(X) + .25 * noise(X * .5, Y * 5, 0, 1.2, 26)); return strip(n, [end(f), end(heel)] + walk(6, y0=.40, stride=.42, x0=-2.6), W=.60, seed=6)


def paw(X, Y, x, y): d = np.minimum.reduce([np.hypot((X - x) / .030, (Y - y) / .034) - 1] + [np.hypot((X - x - .042 + abs(k) * .009) / .015, (Y - y - k * .017) / .011) - 1 for k in (-1.6, -.55, .55, 1.6)]); return np.where(d < 0, -.024 * np.clip(-d * 4, 0, 1), .002 * np.exp(-d))
def dog(n): R = np.random.default_rng(7); return strip(n, [lambda X, Y, x=x + d, y=s * .07 + R.normal(0, .012): paw(X, Y, x, y) for i, x in enumerate(np.arange(-2.7, 2.7, .30)) for s, d in ((1 if i % 2 else -1, 0), (1 if i % 2 else -1, .07))], W=.22, seed=7, h=.062, step=.013)


def tyre(X, Y, y, deep=.036, w=.118): d = np.abs(Y - y) - w; return np.where(d < 0, -deep * np.clip(-d * 40, 0, 1) + .005 * np.sin(X * 63 + 9 * np.abs(Y - y) / w) * (d < -.02), .025 * np.exp(-d / .035))
def car(n): return strip(n, [lambda X, Y, s=s: tyre(X, Y, s * .78) for s in (-1, 1)], W=1.05, seed=8, step=.024, tris=15000, h=.075)
def skid(n): return strip(n, [lambda X, Y, s=s: np.where(X < 9, tyre(X, Y, s * .74 + .42 * ss(-2.4, 2.4, X) * (1 + .5 * s) + .16 * np.sin(X * 2.2) * ss(-2, 1, X), .075, .115 + .15 * ss(-1.5, 2.2, X)), 0) for s in (-1, 1)], W=1.45, seed=9, step=.030, tris=15000, h=.075)


def trampled(n, ring):
    R = np.random.default_rng(10 + ring); M = []; S = 2.75 if ring else 1.75; m = 74 if ring else 46
    for i in range(m): a = i / m * 6.283 if ring else R.uniform(0, 6.28); q = 2.15 + (.11 if i % 2 else -.11) + R.normal(0, .02) if ring else 1.35 * R.random() ** .6; M.append(lambda X, Y, x=q * math.cos(a), y=q * math.sin(a), t=a + 1.57 + R.normal(0, .08) if ring else R.uniform(0, 6.28), s=1 if i % 2 else -1: boot(X, Y, x, y, t, False, s, .040 if ring else .034))
    if not ring: M.append(lambda X, Y: -.022 * ss(1.65, 1.0, np.hypot(X, Y) + .2 * noise(X, Y, 0, 1.4, 25)) * (1 + 1.3 * fbm(X, Y, 0, 3.2, 24, 3)))
    return strip(n, M, S * 2, S - .45, 11 + ring, .022, 30000, .085, .66 if ring else .52, 0 if ring else .024)


def wall(n, H, seed, gap=False):
    """cut by a blade: steps in the snow, dirty at the foot. Ends alike"""
    L = 8; b = Block((-L / 2, -.7, -.25), (L / 2, 3.0, H * 1.35), .065); x, y, z = b.X, b.Y, b.Z; w = ss(L / 2 - 1.4, L / 2 - .1, np.abs(x)); q = x - np.sign(x) * L / 2; mix = lambda s, k, zz=0: noise(x, y, z * zz, s, seed + k) * (1 - w) + noise(q, y, z * zz, s, 500 + k) * w; hh = H * (1 - w) + 1.7 * w; top = hh * (1 + .16 * mix(.5, 1)) * (1 - .75 * ss(.9, 3.0, y)); v = z / .42 + .25 * mix(.6, 2); i = np.floor(v); front = .05 + .10 * z + .10 * i * .42 + .07 * ss(.7, 1, v - i) + .10 * mix(.7, 3, 1) + .035 * mix(4, 4, 1); F = smax(front - y, z - top, .12) - .10 * ss(.35, .8, mix(1.7, 5, 1)) * ss(.6, .0, z); from rocks import blocks; c, e = blocks(x + .06 * mix(2.5, 7, 1), z + .05 * mix(2.5, 8, 1), L, H * 1.3, seed, .55, .34); F = F - .11 * c * ss(1.5, .4, y) + .05 * (1 - ss(0, .10, e)) * ss(1.5, .4, y)
    if gap: F = smax(F, .62 + .10 * noise(y, z, 0, 1.2, seed) + .18 * z - np.abs(x + .15 * y), .12); 
    p = b.piece(n, F.astype(np.float32), 'snow', .0, tris=18000, ground=.30 * ss(-.7, .25, y[..., 0]) * (1 + .4 * mix(1.0, 6)[..., 0]) * (1 if not gap else ss(.3, .9, np.abs(x[..., 0]))) - .07, even=w); V, C = p.V[0], p.C[0]; C[:, 0] = 1; C[:, 1] *= (.66 + .34 * ss(.0, .75, V[:, 2] + .25 * noise(V[:, 0], V[:, 1], 0, 1.5, seed))) * (1 - .16 * ss(.35, .9, noise(V[:, 0] * .2, 0, V[:, 2] + .06 * noise(V[:, 0], 0, 0, .7, 81), 4.0, 82)) * ss(1.2, .3, V[:, 1])); return p


def dug(n):
    p = Piece(n); X, Y = patch(-1.9, 2.9, -1.8, 1.8, .045); r = np.hypot(X, Y * 1.25) + .16 * noise(X, Y, 0, 1.7, 14); H = .13 * np.exp(-((r - .98) / .26) ** 2) * (1 + .5 * noise(X, Y, 0, 1.3, 15)) + .21 * np.exp(-((np.hypot((X - 1.55) / .62, (Y - .12) / .92)) ** 4)) * np.clip(.95 + .75 * fbm(X, Y, 0, 2.3, 22, 2, .4), .3, 1.6) + .05 * noise(X, Y, 0, 4, 16) * np.exp(-((r - 1.0) / .4) ** 2) - .03 - .22 * ss(.0, .5, np.maximum(np.abs(X - .5) - 1.75, np.abs(Y) - 1.2)); bot = r < .74; sheet(p, X, Y, np.where(bot, .015, H), col=np.stack([np.where(bot, .25 + .4 * noise(X, Y, 0, 3, 17), 1), np.where(bot, .7, 1 - .22 * ss(.1, .7, noise(X, Y, 0, 3.1, 23)) * (np.hypot(X - 1.5, Y) < .8)), X * 0], -1), mat='soil'); return p


def body(n):
    p = Piece(n); X, Y = patch(-1.7, 1.9, -1.0, 1.2, .05); s = lambda x, y, a, b, h: h * np.exp(-((X - x) / a) ** 2 - ((Y - y) / b) ** 2); H = np.maximum.reduce([s(-.80, .02, .17, .15, .27), s(-.38, 0, .36, .27, .31), s(.10, .03, .32, .24, .26), s(.55, .12, .34, .13, .20), s(.52, -.12, .34, .13, .19), s(.95, .22, .22, .11, .17), s(.92, -.10, .22, .11, .18), s(-.15, .40, .34, .10, .15)]); H = ndi.gaussian_filter(H, 1.6) * 1.1 + .05 * np.exp(-(X / 1.3) ** 4 - (Y / .75) ** 4) * (1 + noise(X, Y, 0, 1.6, 18)) + .006 * noise(X, Y, 0, 5, 19) - .02; sheet(p, X, Y, H); return p


def cornice(n):
    b = Block((-4, -1.6, -.75), (4, 2.6, 1.3), .065); x = b.X; w = ss(2.6, 3.9, np.abs(x)); r = .85 * (1 + .45 * noise(x, 0, 0, .5, 20) * (1 - w)); y = b.Y + r * ss(-.1, .9, b.Z + .25) * 1.0; top = .75 * ss(2.6, -.6, b.Y) + .08 * noise(b.X, b.Y, 0, .7, 21) * (1 - w); F = smax(smax(-y - .05, b.Z - top, .22), -(b.Z + .02 + .30 * ss(.1, -.9, b.Y) * -1 + 0.0), .10); return b.piece(n, F.astype(np.float32), 'snow', 0, tris=12000)


BUILD = {'SM_Steps_Boots': lambda n: strip(n, walk(1), seed=1), 'SM_Steps_Bare': lambda n: strip(n, walk(2, True, stride=.56, wide=.08), W=.28, seed=2, step=.013, tris=26000, h=.065), 'SM_Steps_Two': lambda n: strip(n, walk(3, y0=.02) + walk(4, y0=.09, x0=-2.4, stride=.58), seed=3), 'SM_Steps_Stop': lambda n: strip(n, walk(5, x1=.4) + [lambda X, Y: boot(X, Y, .52, .10, .04, False, 1), lambda X, Y: boot(X, Y, .52, -.10, -.04, False, -1)], seed=4), 'SM_Steps_Drag': drag, 'SM_Steps_Dog': dog, 'SM_Trampled': lambda n: trampled(n, 0), 'SM_Trampled_Ring': lambda n: trampled(n, 1), 'SM_Tracks_Car': car, 'SM_Tracks_Skid': skid, 'SM_PlowWall_A': lambda n: wall(n, 1.8, 31), 'SM_PlowWall_B': lambda n: wall(n, 1.5, 32), 'SM_PlowWall_Gap': lambda n: wall(n, 1.9, 33, True), 'SM_Snow_Dug': dug, 'SM_Snow_Body': body, 'SM_Cornice': cornice}
