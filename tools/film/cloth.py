"""The skirt of a coat as cloth, so that legs push it aside instead of cutting through it.

The coats are bound to the bones like skin. That is right for the shoulders and wrong below the belt: there every point goes with one thigh, the hem swings up like a board and the other leg comes through. Here everything below the belt hangs on a net of its own: the top row is held by the hips, the rest falls, has weight, and is kept outside the trousers. The coat, its pockets and its buttons follow the net.
Blender's axes, metres, the front is -y. Rest places are those of the A-pose."""
import numpy as np

COLS, ROWS, SUB, ROUNDS = 48, 11, 6, 8


def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def unit(v): return v / np.linalg.norm(v, axis=-1, keepdims=True).clip(1e-9)
def ring(a, w=(.25, .5, .25)): return w[0] * np.roll(a, 1, -1) + w[1] * a + w[2] * np.roll(a, -1, -1)


class Limb:
    """the shape of a trouser leg round its bone: how far out the cloth is, by the way along and by the direction"""
    N, D = 14, 24
    def __init__(s, bone, a, b, P):
        s.bone, s.a, s.L = bone, a, np.linalg.norm(b - a); s.z = (b - a) / s.L; s.x = unit(np.cross((0, 1., 0), s.z)); s.y = np.cross(s.z, s.x)
        t, k, r = s.where(P); ok = (t > -.25) & (t < 1.1); i = np.clip(((t[ok] + .25) / 1.35 * s.N).astype(int), 0, s.N - 1); T = np.zeros((s.N, s.D))
        np.maximum.at(T, (i, k[ok].astype(int) % s.D), r[ok])
        for q in range(s.N):                       # a direction where no cloth was found takes its neighbours'
            for _ in range(s.D):
                e = T[q] == 0
                if not e.any() or e.all(): break
                T[q, e] = np.maximum(np.roll(T[q], 1), np.roll(T[q], -1))[e]
        for q in range(s.N - 2, -1, -1): T[q] = np.where(T[q] == 0, T[q + 1], T[q])
        s.T = T
    def where(s, P):
        d = P - s.a; x, y = d @ s.x, d @ s.y; return d @ s.z / s.L, (np.arctan2(y, x) / (2 * np.pi) * s.D) % s.D, np.hypot(x, y)
    def deep(s, P):
        """how deep a point is inside, and which way is out (rest space)"""
        t, k, r = s.where(P); i = np.clip((t + .25) / 1.35 * s.N - .5, 0, s.N - 1.001); i0 = i.astype(int); fi = i - i0; k0 = k.astype(int) % s.D; fk = k - np.floor(k); k1 = (k0 + 1) % s.D
        R = (s.T[i0, k0] * (1 - fk) + s.T[i0, k1] * fk) * (1 - fi) + (s.T[i0 + 1, k0] * (1 - fk) + s.T[i0 + 1, k1] * fk) * fi; d = P - s.a; out = unit(d - (d @ s.z)[:, None] * s.z)
        return np.where((t > -.22) & (t < 1.08), R - r, -1), out


class Skirt:
    def __init__(s, bones, B, coat, pants):
        """coat: {name: (points, bone numbers, weights, which of them belong to the coat)}, the first one is the coat itself; pants: points of the trousers"""
        s.i = {str(n): k for k, n in enumerate(bones)}; at = lambda n: B[s.i[n]][:3, 3]; P, wi, ww = next(iter(coat.values()))[:3]; s.first = next(iter(coat)); s.low = 0.; arm = np.array([str(n).startswith(('upperarm', 'lowerarm', 'hand')) for n in bones])
        s.top = at('pelvis')[2] + .035; body = (ww * arm[wi]).sum(1) < .3; q = P[body & (P[:, 2] < s.top + .03)]; s.hem = np.percentile(q[:, 2], .5); s.mid = np.array((0, (q[:, 1].min() + q[:, 1].max()) / 2)); s.stand = at('pelvis')[2]
        # the net lies on the outside of the coat
        k, r = s.round(q); row = np.clip(np.rint((s.top - q[:, 2]) / (s.top - s.hem) * (ROWS - 1)).astype(int), 0, ROWS - 1); T = np.zeros((ROWS, COLS)); np.maximum.at(T, (row, np.rint(k).astype(int) % COLS), r); have = T[2:-2] > 0; front = np.arange(COLS) - COLS * .75
        gap = (have.mean(0) < .5) & (np.abs(front) < 8); s.gap = gap; g = np.nonzero(gap)[0]; s.edge = (g[0] - 1, g[-1] + 1) if len(g) else None          # an open coat: the last columns on both sides
        for _ in range(COLS): T = np.where(T == 0, np.maximum(np.roll(T, 1, 1), np.roll(T, -1, 1)), T)
        for _ in range(2): T = ring(T)
        a = np.arange(COLS) / COLS * 2 * np.pi; z = np.linspace(s.top, s.hem, ROWS); s.X0 = np.stack([T * np.cos(a) + s.mid[0], T * np.sin(a) + s.mid[1], np.repeat(z[:, None], COLS, 1)], -1); s.T = T
        s.limbs = []
        for e, g in (('_l', 1), ('_r', -1)):
            m = pants[:, 0] * g > -.004; s.limbs += [Limb(s.i['thigh' + e], at('thigh' + e), at('calf' + e), pants[m]), Limb(s.i['calf' + e], at('calf' + e), at('foot' + e), pants[m])]
        h = pants[pants[:, 2] > s.stand - .12]; s.limbs.append(Limb(s.i['pelvis'], np.array((0, s.mid[1], s.stand - .10)), np.array((0, s.mid[1], s.stand + .12)), h))
        X = s.X0.reshape(-1, 3); s.room = [np.clip(-l.deep(X)[0], .002, .020) for l in s.limbs]
        s.parts = {n: s.bind(*c[:3], arm, c[3]) for n, c in coat.items()}
        # what holds the net together: (first, second, how stiff)
        n = np.arange(ROWS * COLS).reshape(ROWS, COLS); E = []; off = gap
        def add(a, b, stiff, bad): m = np.broadcast_to(~bad, a.shape); E.append((a[m], b[m], stiff))
        for p in (0, 1): add(n[p:-1:2], n[p + 1::2][:len(n[p:-1:2])], 1., off)
        for p in (0, 1): add(n[:, p::2], np.roll(n, -1, 1)[:, p::2], .9, (off | np.roll(off, -1))[p::2])
        for p in (0, 1):
            for d in (1, -1): add(n[p:-1:2], np.roll(n, -d, 1)[p + 1::2][:len(n[p:-1:2])], .35, off | np.roll(off, -d))
        for p in (0, 1, 2, 3): add(n[:, np.arange(COLS) % 4 == p], np.roll(n, -2, 1)[:, np.arange(COLS) % 4 == p], .22, (off | np.roll(off, -1) | np.roll(off, -2))[np.arange(COLS) % 4 == p])
        for p in (0, 1): a = [r for r in range(ROWS - 2) if r % 4 in (p, p + 2) and (r // 2) % 2 == 0] + [r for r in range(ROWS - 2) if (r // 2) % 2 == 1 and r % 2 == p]; [add(n[r:r + 1], n[r + 2:r + 3], .30, off) for r in a]
        s.E = [(a, b, np.linalg.norm(X[a] - X[b], axis=1), k) for a, b, k in E]; s.X = None

    def round(s, P): d = P[:, :2] - s.mid; return (np.arctan2(d[:, 1], d[:, 0]) / (2 * np.pi) * COLS) % COLS, np.hypot(d[:, 0], d[:, 1])

    def bind(s, P, wi, ww, arm, own):
        """own: points that belong to the coat; a shirt under it stays with the legs"""
        wi = wi.copy(); old = wi.copy(); th = np.array([n.startswith('thigh') or n.startswith('calf') for n in s.i]); wi[th[wi] & ((ww * arm[wi]).sum(1) < .5)[:, None]] = s.i['pelvis']; wi = np.where(own[:, None], wi, old)          # the thighs let go of the coat
        m = np.nonzero(((ww * arm[wi]).sum(1) < .3) & (P[:, 2] < s.top) & own)[0]; q = P[m]; k, _ = s.round(q)
        if s.edge: a, b = s.edge; k = np.where((k > a) & (k < b), np.where(k < (a + b) / 2, a, b), k)
        r = np.clip((s.top - q[:, 2]) / (s.top - s.hem) * (ROWS - 1), 0, ROWS - 1 + 1.5)
        r0 = np.minimum(r.astype(int), ROWS - 2); k0 = k.astype(int) % COLS; c = dict(wi=wi, ww=ww, m=m, r=r0, k=k0, fr=(r - r0)[:, None], fk=(k - np.floor(k))[:, None], P=P, w=smooth((s.top - q[:, 2]) / .09)[:, None])
        X, A = s.place(s.fill(s.X0), c); c['off'] = np.einsum('nji,nj->ni', A, q - X); return c

    def fill(s, X):
        """the columns that an open coat does not have go straight on from its edges"""
        if not s.edge: return X
        X = X.copy(); a, b = s.edge; h = (a + b) // 2
        for k in range(a + 1, h + 1): X[:, k] = 2 * X[:, k - 1] - X[:, k - 2]
        for k in range(b - 1, h, -1): X[:, k] = 2 * X[:, k + 1] - X[:, (k + 2) % COLS]
        return X

    def place(s, X, c):
        r, k, fr, fk = c['r'], c['k'], c['fr'], c['fk']; k1 = (k + 1) % COLS; a, b, d, e = X[r, k], X[r, k1], X[r + 1, k], X[r + 1, k1]
        if 'N' not in c or c['N'][0] is not X:          # smooth directions at the knots, so that no fold breaks at an edge
            U = np.roll(X, -1, 1) - np.roll(X, 1, 1); V = np.gradient(X, axis=0); N = unit(np.cross(U, V)); c['N'] = (X, U, N)
        _, U, N = c['N']; mix = lambda Q: (Q[r, k] * (1 - fk) + Q[r, k1] * fk) * (1 - fr) + (Q[r + 1, k] * (1 - fk) + Q[r + 1, k1] * fk) * fr
        n = unit(mix(N)); u = mix(U); u = unit(u - (u * n).sum(1, keepdims=True) * n); return (a * (1 - fk) + b * fk) * (1 - fr) + (d * (1 - fk) + e * fk) * fr, np.stack([u, np.cross(n, u), n], -1)

    def held(s, M):
        """where the net would be if it were stiff: carried by the hips"""
        m = M[s.i['pelvis']]; return s.X0 @ m[:, :3].T + m[:, 3]

    def out(s, X, M, room, pelvis, soft=1.):
        """moves points out of the legs. room: how far they keep off"""
        o = unit((X - pelvis[:, 3] - pelvis[:, :3] @ np.array((s.mid[0], s.mid[1], 0))) * 1.); up = unit(pelvis[:, 2]); c = pelvis[:, :3] @ np.array((*s.mid, s.stand)) + pelvis[:, 3]; o = X - c; o = unit(o - (o @ up)[:, None] * up); hit = np.zeros(len(X), bool)
        for l, g in zip(s.limbs, room):
            m = M[l.bone]; q = (X - m[:, 3]) @ np.linalg.inv(m[:, :3]).T; d, n = l.deep(q); d = d + g; i = np.nonzero(d > 0)[0]
            if len(i) == 0: continue
            n = n[i] @ m[:, :3].T; w = unit(n + .8 * o[i]); X[i] += w * (np.minimum(d[i], .12) / (w * n).sum(1).clip(.35))[:, None] * soft; hit[i] = True
        return hit

    def step(s, M, dt, ground=None):
        """one picture further. M: the 3x4 of every bone"""
        G = s.held(M).reshape(-1, 3); pel = M[s.i['pelvis']]; new = s.X is None or dt <= 0 or dt > .3 or np.abs(G - s.G).max() > .6
        if new: s.X, s.V, s.G, s.M = G.copy(), np.zeros_like(G), G, M; n, dt = 60, 1.5
        else: n = max(1, round(SUB * dt * 24))
        h = dt / n; row = np.repeat(np.arange(ROWS), COLS); pull = np.interp(row, (0, 1, 3, ROWS - 1), (1e4, 900, 120, 34.)); inv = np.where(row == 0, 0, 1.); G0, M0 = s.G, s.M; X, V = s.X, s.V
        for j in range(n):
            f = (j + 1) / n; g = G0 + (G - G0) * f; m = M0 + (M - M0) * f; k = 1 - np.exp(-pull * h * h / (1 + h * 6)); V = V * np.exp(-3.2 * h); Y = X + V * h; Y[:, 2] -= 2.5 * h * h; Y += (g - Y) * k[:, None]; Y[row == 0] = g[row == 0]
            for _ in range(ROUNDS):
                for a, b, L, stiff in s.E:
                    d = Y[b] - Y[a]; l = np.sqrt((d * d).sum(1)).clip(1e-6); w = inv[a] + inv[b]; c = d * ((l - L) / l / np.maximum(w, 1) * stiff)[:, None]; Y[a] += c * inv[a][:, None]; Y[b] -= c * inv[b][:, None]
                hit = s.out(Y, m, s.room, m[s.i['pelvis']])
            if ground is not None: Y[:, 2] = np.maximum(Y[:, 2], ground + .015)
            V = (Y - X) / h; v = np.linalg.norm(V, axis=1, keepdims=True); V *= np.minimum(1, 5 / v.clip(1e-6)); V[hit] *= .9; X = Y
        s.X, s.V, s.G, s.M = X, V if not new else V * 0, G, M; s.clear(M)

    def clear(s, M):
        """where the lining still touches a leg the whole coat moves out, not single points"""
        c = s.parts[s.first]; X, A = s.place(s.fill(s.X.reshape(ROWS, COLS, 3)), c); Y = X + np.einsum('nij,nj->ni', A, c['off']); c.pop('N'); r, k = c['r'], c['k']; d = np.zeros(len(Y)); D = np.zeros((ROWS, COLS))
        for l in s.limbs: m = M[l.bone]; d = np.maximum(d, l.deep((Y - m[:, 3]) @ np.linalg.inv(m[:, :3]).T)[0] + .004)
        for a, b in ((0, 0), (0, 1), (1, 0), (1, 1)): np.maximum.at(D, (r + a, (k + b) % COLS), np.clip(d, 0, .05))
        D = np.maximum(D, ring(D)); D[1:-1] = np.maximum(D[1:-1], (D[:-2] + D[2:]) / 2); s.D = ring(D)

    def wear(s, name, M, plain):
        """the points of a piece of the coat. plain: where the bones alone would put them"""
        c = s.parts[name]; T = np.einsum('vk,vkij->vij', c['ww'], M[c['wi']]); Q = np.einsum('vij,vj->vi', T[:, :, :3], c['P']) + T[:, :, 3]; N = s.fill(s.X.reshape(ROWS, COLS, 3)); X, A = s.place(N, c); i = c['m']; r, k = c['r'], c['k']
        Y = X + np.einsum('nij,nj->ni', A, c['off'])
        n = A[:, :, 2]; o = X - M[s.i['pelvis']][:, :3] @ np.array((*s.mid, s.stand)) - M[s.i['pelvis']][:, 3]; o[:, 2] = 0; n = n * np.sign((n * o).sum(1, keepdims=True)); fr, fk, k1 = c['fr'][:, 0], c['fk'][:, 0], (k + 1) % COLS; D = s.D
        Y += n * (((D[r, k] * (1 - fk) + D[r, k1] * fk) * (1 - fr) + (D[r + 1, k] * (1 - fk) + D[r + 1, k1] * fk) * fr))[:, None]; c.pop('N', None); Q[i] += (Y - Q[i]) * c['w']
        pel = M[s.i['pelvis']]; high = smooth(((pel[2, :3] @ np.array((*s.mid, s.stand)) + pel[2, 3] - s.low) / s.stand - .55) / .2); return plain + (Q - plain) * high          # sitting or lying the coat keeps its old shape
