"""Distance fields for the Sleeper: limbs made of round cones that melt into each other, grooved and wrinkled, turned into meshes."""
import numpy as np, numba as nb
from skimage import measure

fast = nb.njit(cache=True, fastmath=True)


@fast
def _h(i, j, k):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 * 3) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1.


@fast
def noise(x, y, z):
    """smooth noise, -1 to 1"""
    i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); u, v, w = x - i, y - j, z - k
    u, v, w = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10), w * w * w * (w * (w * 6 - 15) + 10); s = 0.
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): s += _h(i + a, j + b, k + c) * (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w)
    return s


@fast
def fbm(x, y, z, n):
    s, a = 0., .5
    for _ in range(n): s += a * noise(x, y, z); x, y, z, a = x * 2.03 + 7.1, y * 2.03 + 3.7, z * 2.03 + 1.3, a * .5
    return s


@fast
def crag(x, y, z, n):
    """sharp ridges, 0 to 1"""
    s, a, w = 0., .55, 1.
    for _ in range(n): r = 1 - abs(noise(x, y, z)); r *= r; s += a * r * w; w = min(1., r * 1.6); x, y, z, a = x * 2.07 + 5.2, y * 2.07 + 1.9, z * 2.07 + 8.4, a * .5
    return s


@fast
def smin(a, b, k):
    h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25


@fast
def cone(p, a, b, ra, rb):
    d = b - a; t = min(1., max(0., np.dot(p - a, d) / np.dot(d, d))); q = p - a - t * d
    return np.sqrt(np.dot(q, q)) - (ra + (rb - ra) * t), t


@fast
def limb(p, P, R, L, up, flutes, depth, rings, seed):
    """P points, R radii, L length up to each point. Grooves run along it, folds go round it."""
    d, best, s, bi, bt = 1e9, 1e9, 0., 0, 0.
    for i in range(len(P) - 1):
        e, t = cone(p, P[i], P[i + 1], R[i], R[i + 1])
        if e < best: best, s, bi, bt = e, L[i] + t * (L[i + 1] - L[i]), i, t
    d = best; r = R[bi] + (R[bi + 1] - R[bi]) * bt
    if d > r * .6: return d
    ax = P[bi + 1] - P[bi]; ax = ax / np.sqrt(np.dot(ax, ax)); u = up - np.dot(up, ax) * ax; u = u / (np.sqrt(np.dot(u, u)) + 1e-9); v = np.cross(ax, u); q = p - P[bi]
    a = np.arctan2(np.dot(q, u), np.dot(q, v)) + .35 * noise(s / (r * 2.5 + 1), seed, 0.)
    f = abs(np.sin(a * flutes * .5 + 1.2 * noise(s / (r * 1.6 + 1), a, seed)))              # cords under the skin, with a sharp groove between them
    d -= depth * r * (f ** .6 - .6)
    if rings > 0: w = s / (rings * r + .01) + .5 * noise(a * 1.3, s / (3 * r + 1), seed + 5.); d -= .045 * r * (1 - abs(2 * (w - np.floor(w)) - 1)) ** 2 * (1 + noise(a, s / r, seed + 9.))
    return d


def lengths(P): return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def curve(P, R, n=7):
    """a smooth line through the points, radii with it"""
    P = np.asarray(P, float); R = np.asarray(R, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out, rad = [], []
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); s = t * t * (3 - 2 * t); rad.append(R[i] * (1 - s) + R[i + 1] * s)
    return np.array(out + [P[-1]]), np.array(rad + [R[-1]])


def knuckles(P, R, at, n=7, swell=1.22):
    """a bent finger: thick at its joints, thin between them"""
    C, r = curve(P, R, n)
    for i in at:
        j = i * n; r[j] *= swell
        for e in (-1, 1):
            if 0 <= j + e < len(r): r[j + e] *= 1 + (swell - 1) * .45
    return C, r


def mesh(f, lo, hi, step, args=()):
    """f(X, Y, Z, out, *args) fills a grid slab"""
    from scipy.ndimage import zoom
    lo, hi = np.array(lo, float), np.array(hi, float); c = 5; m = np.ceil((hi - lo) / step / c).astype(int) + 1; W = np.zeros(m, np.float32); f(lo, step * c, W, *args)        # a coarse look first
    G = zoom(W, ((m - 1) * c + 1) / m, order=1, grid_mode=False).astype(np.float32); G[np.abs(G) < step * c * 2.6] = 0; f(lo, step, G, *args); V, F, N, _ = measure.marching_cubes(G, 0.); return V * step + lo, F[:, ::-1]


def biggest(V, F):
    """drops loose crumbs"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, l = connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), shape=(len(V),) * 2)); keep = l == np.bincount(l).argmax()
    new = np.cumsum(keep) - 1; return V[keep], new[F[keep[F[:, 0]]]]
