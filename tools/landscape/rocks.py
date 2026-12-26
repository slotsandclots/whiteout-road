"""Rocks and rock faces: loose stones, boulders, a slab, a road cut, a cliff."""
from land import *


def stone(b, R, size, seed, planes=15, flat=.75, layers=.0, tilt=12):
    """a block broken along straight faces, then worn"""
    x, y, z = b.X, b.Y, b.Z; w = max(size); q = .10 * w
    x, y, z = x + q * fbm(b.X, b.Y, b.Z, 1.1 / w, seed, 2), y + q * fbm(b.X, b.Y, b.Z, 1.1 / w, seed + 5, 2), z + .5 * q * fbm(b.X, b.Y, b.Z, 1.3 / w, seed + 9, 2); F = np.full(b.X.shape, -9., np.float32); D = []
    for i in range(planes):
        u = 2 * (i + .5) / planes - 1; a = i * 2.39996 + R.uniform(-.5, .5); u = np.clip(u + R.uniform(-.12, .12), -1, 1); D.append((math.sqrt(1 - u * u) * math.cos(a), math.sqrt(1 - u * u) * math.sin(a), u * flat + .001))
    for d in D: d = np.array(d); d /= np.linalg.norm(d); reach = np.linalg.norm(d * size) * R.uniform(.68, .96); F = smax(F, x * d[0] + y * d[1] + z * d[2] - reach, .035 * w)
    if layers:
        t = math.radians(tilt); h = z * math.cos(t) + x * math.sin(t); k = 1 / layers; v = h * k + .5 * noise(x, y, 0, .8 / w, seed + 11); i = np.floor(v); fr = v - i; F += .026 * w * (noise(i * 3.7, 0, 0, 1, seed + 12)) + .022 * w * ss(.72, .98, fr) * (1 - ss(.98, 1, fr) * .3)
    F += .030 * w * fbm(b.X, b.Y, b.Z, 2.4 / w, seed + 15, 4, .5); r = np.abs(noise(b.X, b.Y, b.Z, 2.1 / w, seed + 21)); F += .022 * w * (1 - ss(0, .06, r)); return F


def foot(b, F, h, reach, seed, lee=1.0):
    """snow drifted round something that stands on the ground, longer behind it"""
    k = int(np.clip(round(-b.lo[2] / b.step), 0, F.shape[2] - 1)); inside = F[:, :, k:k + 3].min(2) < 0; d = ndi.distance_transform_edt(~inside) * b.step; x, y = b.X[..., 0], b.Y[..., 0]; far = reach * (1 + lee * np.clip(x / (abs(b.lo[0]) + .01), -.4, 1)); g = h * np.exp(-(d / (far * .5)) ** 1.4) * (1 + .4 * noise(x, y, 0, .9, seed)) - .045 * h - .03
    e = np.minimum.reduce([x - b.X.min(), b.X.max() - x, y - b.Y.min(), b.Y.max() - y]); return g * ss(0, .25 * reach + .1, e) - .12 * (1 - ss(0, .3 * reach + .1, e))


def boulder(name, size, seed, step, tris, sink=.36, snow=.14, skirt=True, pad=(.8, 1.7), **k):
    size = np.array(size, float); R = np.random.default_rng(seed); m = size * 1.12; q = max(size) if skirt else .15; z = size[2] * (1 - sink) if skirt else size[2]
    b = Block((-m[0] - q * pad[0] * .7, -m[1] - q * .6, -.2 if skirt else -m[2]), (m[0] + q * pad[1] * .8, m[1] + q * .6, z + m[2] * .95 + snow * 2.2), step); b.Z -= z if skirt else 0; F = stone(b, R, size, seed, **k); b.Z += z if skirt else 0
    return b.piece(name, F, 'rock', snow, .46, .45, seed, tris, foot(b, F, .26 * size[2] + .07, .8 * max(size), seed) if skirt else None)


def cluster(name, seed, n=7, tris=7000):
    R = np.random.default_rng(seed); b = Block((-2.2, -1.9, -.2), (2.9, 1.9, 1.35), .035); F = np.full(b.X.shape, 9., np.float32); X, Y, Z = b.X, b.Y, b.Z
    for i in range(n): s = .62 * R.uniform(.35, 1) if i else .8; c = (0, 0) if not i else (R.uniform(-1.4, 1.5), R.uniform(-1.2, 1.2)); b.X, b.Y, b.Z = X - c[0], Y - c[1], Z - s * .28; F = np.minimum(F, stone(b, R, np.array([s, s * R.uniform(.7, 1), s * R.uniform(.5, .8)]), seed + 31 * i, 13))
    b.X, b.Y, b.Z = X, Y, Z; return b.piece(name, F, 'rock', .11, .45, .4, seed, tris, foot(b, F, .17, .8, seed))


def seam(x, L, reach=1.7):
    """0 in the middle, 1 at both ends, and how far it is from the nearer end: there every piece follows the same pattern, so any two fit together"""
    return ss(L / 2 - reach, L / 2 - .15, np.abs(x)), x - np.sign(x) * L / 2


def both(fn, x, L, seed, common=700):
    w, q = seam(x, L); return fn(x, seed) * (1 - w) + fn(q, common) * w


def blocks(x, z, L, H, seed, wide, high):
    """the face is broken into blocks: a depth for each and the gap between them"""
    from scipy.spatial import cKDTree
    def points(sd, x0, x1): R = np.random.default_rng(sd); nx, nz = max(1, round((x1 - x0) / wide)), int(H * 1.4 / high) + 3; g = np.array([((i + .5 + .5 * (k % 2) * .8 + R.uniform(-.34, .34)) * (x1 - x0) / nx + x0, (k - 1 + R.uniform(-.28, .28)) * high) for i in range(nx) for k in range(nz)]); return g, R.uniform(-1, 1, len(g))
    m = 1.2; P, D = points(seed, -L / 2 + m, L / 2 - m); Q, E = points(701, -m, m); P = np.vstack([P, Q + (-L / 2, 0), Q + (L / 2, 0)]); D = np.concatenate([D, E, E]); k = np.array([1 / wide, 1 / high]); d, i = cKDTree(P * k).query(np.stack([x, z], -1).reshape(-1, 2) * k, k=2, workers=1); a, b = P[i[:, 0]] * k, P[i[:, 1]] * k
    R = np.random.default_rng(900); near = i[:, 0]; inner = near < len(D) - 2 * len(E); k2 = np.where(inner, near + 500, (near - (len(D) - 2 * len(E))) % max(1, len(E))); tilt = R.uniform(-1, 1, (4000, 2))[k2] * (.42, .30); lean = (tilt[:, 0] * (x.ravel() - P[near, 0]) / wide + tilt[:, 1] * (z.ravel() - P[near, 1]) / high)
    return (D[near] + 1.5 * lean).reshape(x.shape).astype(np.float32), ((d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(a - b, axis=1) + 1e-6)).reshape(x.shape).astype(np.float32)


def face(name, L, H, D, seed, step, tris, snow=.22, big=1.5, mat='rock', glaze=None, toe=True, deep=.34, end=None, hold=.74):
    """a wall of rock along X that looks towards -Y, y = 0 is its foot. Any two with the same `end` height stand end to end"""
    b = Block((-L / 2, -1.6 if toe else -1.0, -.3 if toe else -1.2), (L / 2, D, H * 1.15 + .9), step); x, y, z = b.X, b.Y, b.Z; end = end or H; W = seam(x[:, 0, 0], L)[0][:, None, None]; Hx = H * (1 - W) + end * W
    wx = x + both(lambda q, s: .16 * fbm(q, y, z, .7, s, 3), x, L, seed + 60); wz = z + both(lambda q, s: .14 * fbm(q, y, z, .6, s + 9, 3) + .10 * q * (s != 700), x, L, seed + 63); D1, e1 = blocks(wx, wz, L, H, seed, big * .95, big * 1.35); D2, e2 = blocks(wx, wz, L, H, seed + 90, big * .42, big * .50)
    lean = D * .42 * np.clip(z / Hx, 0, 1.2) ** 1.15; top = Hx * (1 + both(lambda q, s: .09 * noise(q, y, 0, .35, s + 5), x, L, seed)) + .10 * (y - D * .5)
    F = lean - y + deep * big * D1 * .55 + .085 * big * D2 + .07 * big * (1 - ss(0, .055, e1)) + .03 * big * (1 - ss(0, .06, e2)) + both(lambda q, s: .075 * fbm(q, y, z, 1.3, s + 6, 4, .55) + .22 * noise(q, y, z, .22, s + 3), x, L, seed); F = smax(F, z - top, .35); g = None
    if toe: q = y[..., 0]; xx = x[..., 0]; g = .62 * ss(-1.6, .5, q) ** 1.5 * (1 + both(lambda a, s: .5 * noise(a, q, 0, .5, s + 8), xx, L, seed)) - .06
    return b.piece(name, F.astype(np.float32), mat, snow, hold, .10, seed, tris, g, glaze=glaze, even=W)


BUILD = {
    'SM_Rock_S1': lambda n: boulder(n, (.34, .27, .20), 11, .016, 2500, snow=.05), 'SM_Rock_S2': lambda n: boulder(n, (.45, .33, .30), 12, .020, 2500, snow=.06),
    'SM_Rock_M1': lambda n: boulder(n, (.95, .75, .62), 13, .040, 6000), 'SM_Rock_M2': lambda n: boulder(n, (1.15, .7, .8), 14, .045, 6000, layers=.22), 'SM_Rock_M3': lambda n: boulder(n, (.8, .85, .95), 15, .042, 6000, planes=12),
    'SM_Rock_L1': lambda n: boulder(n, (2.1, 1.6, 1.5), 16, .085, 11000, snow=.24), 'SM_Rock_L2': lambda n: boulder(n, (2.6, 1.7, 1.15), 17, .095, 11000, snow=.26, layers=.38), 'SM_Rock_L3': lambda n: boulder(n, (1.7, 1.8, 2.3), 18, .090, 11000, snow=.22, planes=12),
    'SM_Rock_Slab': lambda n: boulder(n, (1.7, 1.2, .34), 19, .055, 6000, sink=.35, layers=.14, tilt=8), 'SM_Rock_Cluster1': lambda n: cluster(n, 21), 'SM_Rock_Cluster2': lambda n: cluster(n, 22, 10),
    'SM_RoadCut_A': lambda n: face(n, 8, 4.4, 3.2, 31, .075, 20000, end=3.6), 'SM_RoadCut_B': lambda n: face(n, 8, 3.0, 3.0, 32, .075, 18000, end=3.6), 'SM_RoadCut_C': lambda n: face(n, 8, 5.4, 3.6, 35, .080, 22000, end=3.6, big=1.9),
    'SM_Cliff_A': lambda n: face(n, 16, 12, 6.0, 33, .150, 30000, .34, 3.0, end=10), 'SM_Cliff_B': lambda n: face(n, 16, 9, 5.5, 34, .150, 28000, .34, 2.6, end=10)}
