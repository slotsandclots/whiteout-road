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
    G = zoom(W, ((m - 1) * c + 1) / m, order=1, grid_mode=False).astype(np.float32); G[np.abs(G) < step * c * 2.6] = 0; f(lo, step, G, *args); V, F, N, _ = measure.marching_cubes(G, 0.); return V * step + lo, F


def biggest(V, F):
    """drops loose crumbs"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, l = connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), shape=(len(V),) * 2)); keep = l == np.bincount(l).argmax()
    new = np.cumsum(keep) - 1; return V[keep], new[F[keep[F[:, 0]]]]


# ---- fine detail, laid on a finished shape
def split(V, F):
    """every triangle into four"""
    E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); key = E[:, 0].astype(np.int64) * len(V) + E[:, 1]; u, first, inv = np.unique(key, return_index=True, return_inverse=True); M = V[E[first]].mean(1); m = inv.reshape(3, -1) + len(V); a, b, c = F.T
    return np.vstack([V, M]), np.vstack([np.c_[a, m[0], m[2]], np.c_[m[0], b, m[1]], np.c_[m[2], m[1], c], np.c_[m[0], m[1], m[2]]])


def normals(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(b - a, c - a); N = np.stack([sum(np.bincount(F[:, i], n[:, k], len(V)) for i in range(3)) for k in range(3)], 1); return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


@fast
def shells(x, y, z):
    """distance to the nearest shell and how big it is"""
    i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); best, size = 9., 0.
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                I, J, K = i + a, j + b, k + c; dx, dy, dz = I + .5 + .45 * _h(I, J, K) - x, J + .5 + .45 * _h(I + 91, J, K) - y, K + .5 + .45 * _h(I, J + 57, K) - z; d = np.sqrt(dx * dx + dy * dy + dz * dz)
                if d < best: best = d; size = .5 + .5 * _h(I, J, K + 33)
    return best, size


@fast
def step(a, b, x): t = min(1., max(0., (x - a) / (b - a))); return t * t * (3 - 2 * t)


@nb.njit(parallel=True, cache=True, fastmath=True)
def weather(V, N, s, seed, cut, W, A):
    """s: size of the marks in metres, 1 for the body. cut: how steep a slope still holds snow. A: snow, growth, crack for every point"""
    for i in nb.prange(len(V)):
        x, y, z = V[i, 0] / s + seed * 31, V[i, 1] / s, V[i, 2] / s; wx, wy, wz = 6 * noise(x / 23, y / 23, z / 23), 6 * noise(x / 23 + 9, y / 23, z / 23), 6 * noise(x / 23, y / 23 + 5, z / 23)
        snow = step(cut, cut + .20, N[i, 2] + .55 * fbm(x / 13, y / 13, z / 13, 4)); hide = 1 - snow
        cr = max(0., 1 - abs(noise((x + wx) / 19, (y + wy) / 19, (z + wz) / 34)) * 7) ** 2; c2 = max(0., 1 - abs(noise((x - wx) / 7.5 + 4, (y + wy) / 7.5, (z + wz) / 11)) * 5) ** 2; crack = max(cr, .55 * c2)
        rough = crag((x + wx) / 15, (y + wy) / 15, (z + wz) / 24, 6) - .45; g = step(.02, .22, fbm(x / 62 + 7, y / 62, z / 62, 3)); b, r = shells(x / 5.2, y / 5.2, z / 5.2); q = b / (.34 + .22 * r); dome = max(0., 1 - q * q) if q > .38 else .50 + .9 * q; dome *= g * (r > .25)        # little volcanoes, as barnacles are
        wrinkle = abs(noise((x + 2 * wx) / 30, (y + 2 * wy) / 30, (z + wz) / 5.)) - .25
        d = s * (hide * (3.4 * rough - 2.6 * crack + 1.9 * dome + 1.5 * wrinkle) + snow * (2.2 + .7 * fbm(x / 9, y / 9, z / 9, 3)))
        for k in range(3): W[i, k] = V[i, k] + d * N[i, k]
        A[i, 0], A[i, 1], A[i, 2] = snow, dome * hide, crack * hide


def detailed(V, F, s, seed, cut=.42):
    V, F = split(np.asarray(V, float), np.asarray(F)); W, A = np.empty_like(V), np.empty((len(V), 3)); weather(V, normals(V, F), s, float(seed), cut, W, A); return W, F, A


def icicles(V, F, n, long, seed, clump, keep=None):
    """five-sided spikes hanging under the overhangs, in clusters"""
    rng = np.random.default_rng(seed); N = normals(V, F); ok = np.where(N[:, 2] < -.62)[0]; ok = ok[[noise(*(V[i] / clump + seed)) > .12 for i in ok]] if len(ok) < 60000 else (lambda c: c[[noise(*(V[i] / clump + seed)) > .12 for i in c]])(rng.choice(ok, 60000, False))
    if keep is not None: ok = ok[keep(V[ok])]
    P, T = [], []
    for i in rng.choice(ok, min(n, len(ok)), False):
        l = long * (.25 + rng.random() ** 2.2 * .75) * (.6 + .8 * max(0, noise(*(V[i] / clump + seed)))); r = l * rng.uniform(.045, .075); k = len(P); a = rng.random() * 6.28; b = V[i] + (0, 0, r * 1.5)
        for h, w in ((0, 1.), (.35, .55)): P += [b + (w * r * np.cos(a + j * 1.2566), w * r * np.sin(a + j * 1.2566), -h * l) for j in range(5)]
        P.append(b + (0, 0, -l)); T += [t for j in range(5) for t in ((k + j, k + 5 + j, k + (j + 1) % 5), (k + (j + 1) % 5, k + 5 + j, k + 5 + (j + 1) % 5), (k + 5 + j, k + 10, k + 5 + (j + 1) % 5))]
    return np.array(P), np.array(T)
