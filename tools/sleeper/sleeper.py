"""The Sleeper, for the dawn. Metres; it faces +X, the sea is at 0 when it stands, and it is about 900 m tall.
python3 sleeper.py [part ...]     builds the parts into sleeper.blend (two minutes for all of them, only the named ones otherwise)

It must pass for a mountain while it sleeps. Its head lies behind its own fingers, the way somebody sleeps behind their hands; waking, they part.
Body      back, shoulders, two arms raised to its face, six that go down into the sea
Head      a bowed hood, hollow in front. `glow` is the one light far inside it
Finger_*  nine fingers of the hands over its face, each its own mesh that turns at its root (PIVOT), so that they can part
Arm       the arm across the ice, on its own origin: the wrist at 0, fingers towards +X, ice at 0
Eye, LidTop, LidLow, Socket   the eye under the harbor ice, 80 m from corner to corner, looking up; the ice is at 0. The lids turn about X at their origin
"""
import os, sys, json
import numpy as np, numba as nb
from field import *
WORK = os.path.expanduser(os.environ.get('SLEEPER_WORK', '~/sleeper-work')) + '/'
A3 = lambda *p: np.array(p, float)

# ---- the body
def side(s):
    m = A3(1, s, 1); j = 1 if s > 0 else 0        # the two sides are not alike
    return [curve([A3(-90, 90, 668) * m, A3(-70, 300, 612 + 40 * j) * m, A3(20, 470 - 30 * j, 400) * m, A3(190, 520 - 40 * j, 150) * m, A3(380, 430 + 40 * j, -190) * m], [132, 96, 56, 50, 32]),
            curve([A3(10, 120, 540) * m, A3(110, 270, 470) * m, A3(262, 292 + 16 * j, 392 - 26 * j) * m, A3(236, 262, 500) * m, A3(158, 206, 636) * m, A3(132, 172, 716) * m, A3(118, 150, 790) * m], [84, 52, 36, 36, 28, 37, 22]),        # these two are raised: the hands before its face
            curve([A3(-60, 110, 420) * m, A3(-10, 300 + 40 * j, 400 - 60 * j) * m, A3(130, 400 - 50 * j, 210) * m, A3(230 + 60 * j, 350, -170) * m], [70, 34, 25, 16]),
            curve([A3(-40, 90, 270) * m, A3(110, 200, 300 - 90 * j) * m, A3(230, 250 - 60 * j, 110) * m, A3(290, 190, -170) * m], [60, 30, 22, 14])]
TRUNK = curve([A3(-190, 0, -220), A3(-150, 0, 60), A3(-110, 0, 290), A3(-100, 0, 500), A3(-125, 0, 660), A3(-90, 0, 740)], [270, 176, 132, 180, 176, 96])
ARMS = [l for s in (1, -1) for l in side(s)]


@nb.njit(parallel=True, cache=True, fastmath=True)
def body(lo, h, G, TP, TR, TL, P, R, L, n0):
    up = np.array([1., .2, .3]); nx, ny, nz = G.shape
    for i in nb.prange(nx):
        for j in range(ny):
            for k in range(nz):
                if G[i, j, k] != 0: continue        # far from the skin
                p = np.array([lo[0] + i * h, lo[1] + j * h, lo[2] + k * h]); q = p.copy(); q[1] /= 1.22        # broader than deep
                d = limb(q, TP, TR, TL, up, 17, .13, 0., 1.)
                if d < 560:
                    for a in range(len(n0) - 1): d = smin(d, limb(p, P[n0[a]:n0[a + 1]], R[n0[a]:n0[a + 1]], L[n0[a]:n0[a + 1]], up, 9, .12, 0., 3. + a), 60.)
                if abs(d) < 90:
                    back = min(1., max(0., (120 - p[0]) / 260)) * min(1., max(0., (p[2] - 40) / 340))        # the side that lies above the water has weathered like rock
                    d -= back * 62 * (crag(p[0] / 210 + 3, p[1] / 170, p[2] / 330, 5) - .45) + 5 * fbm(p[0] / 26, p[1] / 26, p[2] / 40, 3) + 16 * (1 - back) * (crag(p[0] / 90, p[1] / 60, p[2] / 260, 4) - .45)
                    ribs = np.exp(-((p[2] - 470) / 120) ** 2) * min(1., max(0., (p[0] + 40) / 60)) * min(1., max(0., (210 - abs(p[1])) / 60)); w = (p[2] - .35 * abs(p[1])) / 44 + .3 * noise(p[1] / 60, p[2] / 80, 0.); d += ribs * 15 * (abs(2 * (w - np.floor(w)) - 1)) ** 2
                    # a row of plates down the spine
                    e = p[1] + 14 * noise(p[2] / 90, 0., 4.); w = (p[2] + p[0] * .5) / 74; t = w - np.floor(w)
                    if p[0] < 40: d -= back * 58 * np.exp(-(e / 34) ** 2) * (1 - t) ** 1.4
                G[i, j, k] = d


# ---- the head and the fingers over it
HOOD = curve([A3(-20, 0, 650), A3(52, 0, 730), A3(82, 0, 815), A3(40, 0, 900), A3(-34, 0, 952)], [104, 112, 98, 62, 16])
HOLLOW = A3(176, 0, 792); LIGHT = A3(92, 5, 778); LAMP = A3(136, 5, 782)        # what glows, and the lamp in front of it that lights the fingers


@nb.njit(parallel=True, cache=True, fastmath=True)
def head(lo, h, G, P, R, L, C):
    up = np.array([1., 0., .1]); nx, ny, nz = G.shape
    for i in nb.prange(nx):
        for j in range(ny):
            for k in range(nz):
                if G[i, j, k] != 0: continue        # far from the skin
                p = np.array([lo[0] + i * h, lo[1] + j * h, lo[2] + k * h]); d = limb(p, P, R, L, up, 19, .11, 0., 21.)
                if abs(d) < 60 or p[0] > 60:
                    d -= 17 * (crag(p[0] / 70, p[1] / 50, p[2] / 170, 5) - .45); q = p - C; q[0] /= 1.5; q[2] /= 1.12; q[1] /= .56 + .1 * noise(p[2] / 30, 0., 0.); e = np.sqrt(np.dot(q, q)) - 78 + 5 * fbm(p[0] / 20, p[1] / 14, p[2] / 34, 3)
                    d = -smin(-d, e, 16.)
                G[i, j, k] = d


def fingers():
    """name, side, line, radii: rooted on the raised palms, across the face and past the middle, one hand's between the other's"""
    out = []
    for s, x, rows in ((1, 0, ((664, 26, -64), (698, 66, -70), (732, 112, -58), (764, 150, -44), (792, 176, -22))), (-1, 17, ((682, 46, -58), (716, 88, -66), (750, 128, -52), (780, 166, -34)))):
        for i, (z, rise, past) in enumerate(rows):
            y = 172 - 7 * i; r = 18.5 - .8 * i; f = i / 4; P = [A3(118, y + 6, z - 8), A3(150 + x, y - 12, z + rise * .10), A3(212 + x - 14 * f, y * .62 + 6, z + rise * .42 + 8), A3(214 + x - 34 * f, y * .22, z + rise * .78 + 6), A3(186 + x - 66 * f, past, z + rise)]
            out.append(('Finger_%d' % (len(out) + 1), s, [p * A3(1, s, 1) for p in P], [r * 1.25, r * 1.22, r, r * .8, 2.6]))
    return out


@nb.njit(parallel=True, cache=True, fastmath=True)
def finger(lo, h, G, P, R, L, seed):
    up = np.array([.1, .2, 1.]); nx, ny, nz = G.shape
    for i in nb.prange(nx):
        for j in range(ny):
            for k in range(nz):
                if G[i, j, k] != 0: continue        # far from the skin
                p = np.array([lo[0] + i * h, lo[1] + j * h, lo[2] + k * h]); d = limb(p, P, R, L, up, 7, .12, .62, seed)
                if abs(d) < 14: d -= 4.2 * (crag(p[0] / 26 + seed, p[1] / 26, p[2] / 40, 4) - .45) + .8 * fbm(p[0] / 4, p[1] / 4, p[2] / 5, 3)
                G[i, j, k] = d


# ---- the arm across the ice
def armlines():
    L = [curve([A3(-760, -60, -70), A3(-560, -30, 40), A3(-300, 24, 58), A3(-60, 6, 40), A3(70, 0, 34)], [64, 62, 50, 36, 44])]
    for y, l, r, b, c in ((-46, 250, 15, -120, .9), (-20, 372, 17, -70, 1.), (8, 410, 17, 14, 1.06), (32, 350, 16, 92, 1.), (54, 246, 14, 150, .86)):
        L.append(knuckles([A3(50, y * .7, 30), A3(60 + l * .34, y + b * .42, 58 * c), A3(60 + l * .68, y + b * .84, 26 * c), A3(60 + l, y + b * 1.06, -5)], [r * 1.3, r * 1.1, r * .85, 3], (1, 2)))
    L.append(knuckles([A3(-20, 46, 26), A3(60, 150, 50), A3(132, 206, 20), A3(196, 214, -5)], [24, 17, 12, 3], (1, 2)))
    return L


@nb.njit(parallel=True, cache=True, fastmath=True)
def arm(lo, h, G, P, R, L, n0):
    up = np.array([.1, .2, 1.]); nx, ny, nz = G.shape
    for i in nb.prange(nx):
        for j in range(ny):
            for k in range(nz):
                if G[i, j, k] != 0: continue        # far from the skin
                p = np.array([lo[0] + i * h, lo[1] + j * h, lo[2] + k * h]); d = limb(p, P[:n0[1]], R[:n0[1]], L[:n0[1]], up, 11, .11, .7, 40.)
                for a in range(1, len(n0) - 1): d = smin(d, limb(p, P[n0[a]:n0[a + 1]], R[n0[a]:n0[a + 1]], L[n0[a]:n0[a + 1]], up, 6, .11, .7, 41. + a), 16.)
                if abs(d) < 16: d -= min(1., max(.25, (40 - p[0]) / 160)) * 11 * (crag(p[0] / 70, p[1] / 34, p[2] / 34, 5) - .45) + .8 * fbm(p[0] / 5, p[1] / 5, p[2] / 5, 3)
                G[i, j, k] = d


# ---- the eye under the ice
EC, ER = A3(0, 0, -50), 40.        # middle and size of the ball. The lids slide over it, turning about the X axis through its middle


def sheet(nx, ny, f):
    V = np.array([f(i / nx, j / ny) for i in range(nx + 1) for j in range(ny + 1)]); I = np.arange((nx + 1) * (ny + 1)).reshape(nx + 1, ny + 1); a, b, c, d = (x.ravel() for x in (I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:])); return V, np.vstack([np.c_[a, b, c], np.c_[a, c, d]])


def ball(u, v): a, b = (u - .5) * 3.0, (v - .5) * 3.0; r = ER + .12 * float(fbm(u * 26, v * 26, 0., 3)); return EC + r * A3(np.sin(a), np.cos(a) * np.sin(b), np.cos(a) * np.cos(b))


def lid(s):
    def f(u, v):
        a = (u - .5) * 3.1; b = s * (-.022 + (.012 * s + .02 * float(noise(a * 6, 3., 0.))) + 1.75 * v ** 1.15); q = a * 7; fold = np.sin(v * 58 + 3 * float(noise(q, v * 4, s))) * (.25 + .75 * np.exp(-((v - .30) / .25) ** 2))
        edge = np.exp(-(v / .05) ** 2); r = ER + 2.5 + 1.8 * edge + (1 - edge) * (.62 * fold + 1.5 * float(fbm(q * 1.3, v * 9, 2., 5))); return EC + r * A3(np.sin(a), np.cos(a) * np.sin(b), np.cos(a) * np.cos(b))
    V, F = sheet(260, 130, f); return V, F if s > 0 else F[:, ::-1]


@nb.njit(cache=True)
def _socket(x, y):
    a = np.arctan2(y, x); r = np.sqrt((x / 1.08) ** 2 + (y / .92) ** 2); t = r - 33; w = 3 * noise(x / 24, y / 24, 1.)
    z = -30 + 17 * np.exp(-((t - 14) / 11) ** 2) - .0021 * max(0., t - 10) ** 2 + 1.5 * np.sin((t + w) * .62) * np.exp(-t / 34) + (3 + .10 * min(110., t)) * (crag(x / 44, y / 30, 0., 6) - .45) + 1.6 * np.sin(a * 26 + 3 * noise(x / 9, y / 9, 5.)) * np.exp(-(t / 13) ** 2)
    return z


def socket(u, v):
    a = u * 2 * np.pi; r = 31 + 150 * v ** 1.7; x, y = 1.08 * r * np.cos(a), .92 * r * np.sin(a); return x, y, float(_socket(x, y))


def eye(): V, F = sheet(520, 190, socket); return sheet(160, 160, ball), lid(1), lid(-1), (V, F[:, ::-1])
LIDS = {'LidTop': 1, 'LidLow': -1}
def lidturn(n, k): return -LIDS[n] * (25 if n == 'LidTop' else 43) * k        # degrees about X, eye open by k


# ---- standing, sleeping, sinking: what a scene moves. Everything but the arm and the eye hangs on Root, which turns about the sea line
PIVOT = {n: [float(v) for v in L[0]] for n, s, L, r in fingers()}
def part(name, k):
    """how far a finger has turned when the hands are open by k (0 closed, 1 open): degrees about X, Y, Z in Blender"""
    n = [f[0] for f in fingers()].index(name); s = fingers()[n][1]; i = n if s > 0 else n - 5 + .5; low = max(0., 1 - i / 3.2)        # the low ones sink and swing out, the top ones stay where they are: it looks out between its fingers
    return (s * k * 15 * low, 0., s * k * (2 + 17 * low))
POSE = {'asleep': dict(down=-440, lean=15, open=0., arm=-45), 'rising': dict(down=-230, lean=8, open=.25, arm=-20), 'awake': dict(down=0, lean=0, open=1., arm=0)}


def pack(L): P = np.vstack([l[0] for l in L]); R = np.concatenate([l[1] for l in L]); S = np.concatenate([lengths(l[0]) for l in L]); return P, R, S, np.r_[0, np.cumsum([len(l[0]) for l in L])]


def rough(n):
    if n == 'Body': return biggest(*mesh(body, (-560, -690, -240), (560, 690, 900), 3., (*TRUNK, lengths(TRUNK[0]), *pack(ARMS))))
    if n == 'Head': return biggest(*mesh(head, (-170, -170, 530), (260, 170, 1005), 2., (*HOOD, lengths(HOOD[0]), HOLLOW)))
    if n == 'Arm': return biggest(*mesh(arm, (-800, -190, -60), (520, 260, 130), 2., pack(armlines())))
    if n in EYE: return eye()[EYE.index(n)]
    i = int(n[-1]) - 1; _, s, L, r = fingers()[i]; P, R = knuckles(L, r, (1, 2, 3)); return biggest(*mesh(finger, P.min(0) - 45, P.max(0) + 45, 1.3, (P, R, lengths(P), 7. + i)))


# size of the marks, number of icicles, their length and how far the clusters lie apart
FINE = {'Body': (1.5, 900, 46., 90.), 'Head': (.8, 160, 24., 40.), 'Arm': (.75, 700, 20., 45.), 'LidTop': (.17, 0, 0, 0), 'LidLow': (.17, 0, 0, 0), 'Socket': (.20, 0, 0, 0)}; FINGER = (.62, 130, 21., 26.)


def shape(n):
    V, F = rough(n)
    if n == 'Eye': return dict(V=V, F=F)
    s, count, long, clump = FINE.get(n, FINGER); seed = NAMES.index(n) + 1; V, F, A = detailed(V, F, s, seed, {'Head': .85}.get(n, .42) if n not in EYE else 9.); out = dict(V=V.astype(np.float32), F=F.astype(np.int32), A=A.astype(np.float32))
    if count: out['IV'], out['IF'] = icicles(V, F, count, long, seed, clump, (lambda P: P[:, 2] > 60) if n == 'Body' else (lambda P: P[:, 2] > 18) if n == 'Arm' else None)
    return out


EYE = ('Eye', 'LidTop', 'LidLow', 'Socket'); NAMES = ['Body', 'Head'] + list(PIVOT) + ['Arm', *EYE]


def build(names):
    """makes the named parts again, keeps the others as they were"""
    import bpy
    os.makedirs(WORK, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
    for n in NAMES:
        f = WORK + n + '.npz'
        if n in names or not os.path.exists(f): np.savez(f, **shape(n))
        q = np.load(f); V, F = q['V'], q['F']; a, b, c = (V[F[:, i]] - V.mean(0) + (0, 0, 1e4 * (n in EYE)) for i in range(3)); out = np.einsum('ij,ij->', a, np.cross(b, c)) > 0        # the skin must face outwards, or Unreal does not draw it
        if not out: raise SystemExit(n + ' is inside out')
        at = PIVOT.get(n, tuple(EC) if n in ('Eye', *LIDS) else (0, 0, 0)); me = bpy.data.meshes.new(n); V = V - np.array(at); k = len(F)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(k * 3); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(k) * 3)
        me.update(calc_edges=True); me.validate(); me.shade_smooth()
        if 'A' in q: A = q['A']; [me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', A[:, j].copy()) for j, k in enumerate(('snow', 'grown', 'crack'))]
        if 'IV' in q: m2 = bpy.data.meshes.new(n + '_ice'); m2.from_pydata((q['IV'] - np.array(at)).tolist(), [], q['IF'].tolist()); m2.shade_smooth(); w = bpy.data.objects.new(n + '_ice', m2); bpy.context.collection.objects.link(w)
        o = bpy.data.objects.new(n, me); o.location = at; bpy.context.collection.objects.link(o)
        if 'IV' in q: w.parent = o        # the icicles hang on their part
        print(n, len(V), k, V.min(0).round(), V.max(0).round(), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=WORK + 'sleeper.blend', compress=False)


if __name__ == '__main__': build(sys.argv[1:] or NAMES)
