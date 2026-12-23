"""The game's movements on our own people: FWRMoveProxy::PoseMove (WRPoseAnim.cpp) in numpy. Component space as in Unreal: x to the left, y forward, z up, centimetres."""
import json, math, os, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, ROOT + '/tools/anim')
from check_game_moves import at as curve
F = np.diag([1., -1., 1.])                                  # Unreal's component space to Blender's


def unit(v): v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v * 0
def rot(ax, deg):
    x, y, z = ax; a = math.radians(deg); c, s = math.cos(a), math.sin(a); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
def rx(d): return rot((1, 0, 0), d)
def ry(d): return rot((0, 1, 0), d)
def rz(d): return rot((0, 0, 1), d)
def blend(A, B, w):
    """between two turns, the short way"""
    if w <= 0: return A
    if w >= 1: return B
    R = A.T @ B; a = math.acos(max(-1, min(1, (np.trace(R) - 1) / 2)))
    if a < 1e-5: return A
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); n = np.linalg.norm(ax)
    return A if n < 1e-9 else A @ rot(ax / n, math.degrees(a) * w)
def pair(d0, h0, d1, h1):
    def frame(d, h): d = unit(d); s = unit(np.cross(d, h)); return np.stack([d, s, np.cross(s, d)], 1)
    return frame(d1, h1) @ frame(d0, h0).T


def solve(a, l1, l2, end, pole, rest):
    kn = a + unit(pole - a) * l1; ke = kn + unit(end - kn) * l2; to = end + (ke - end) * rest - a; p = pole + (kn - pole) * rest - a
    l = min(max(np.linalg.norm(to), 4), (l1 + l2) * .998); n = unit(to); side = unit(p - n * (p @ n))
    if not side.any(): side = np.array((0., 1, 0))
    x = (l1 * l1 - l2 * l2 + l * l) / (2 * l); h = math.sqrt(max(0, l1 * l1 - x * x)); return a + n * x + side * h, a + n * l, -np.cross(n, side)


class Moves:
    LONG = dict(ha='hand', el='elbow', pa='palm', ar='arm', ch='chest', ft='foot', kn='knee', le='leg', so='sole', to='toe')
    def __init__(s, path=ROOT + '/data/moves_moments.json', own=None):
        s.M = json.load(open(path)); s.M.update(own or {})
    def at(s, name, track, t, d=0.):
        """the value between the keys, by the same curve as in the game"""
        T = s.M[name]['tracks']; T = T.get(track) or T.get(s.LONG.get(track[:2], '') + track[2:])
        if not T: return d
        v = curve(T, t); return np.array(v, float) if track in ('hips', 'head') or track[:2] in ('ha', 'el', 'ft', 'kn') else float(v[0])


class Body:
    def __init__(s, npz):
        s.names = [str(b) for b in npz['bones']]; s.par = [int(p) for p in npz['parent']]; s.ref = npz['B'][:, :3, 3] @ F * 100; s.i = {n: k for k, n in enumerate(s.names)}
        s.order = sorted(range(len(s.names)), key=s.depth)
    def depth(s, k):
        d = 0
        while s.par[k] >= 0: k = s.par[k]; d += 1
        return d

    def pose(s, mv, name, t, clock=0., mirror=False):
        """turns (relative to the A-pose) of the bones that are set, and where the hips are"""
        A = lambda k, d=0.: mv.at(name, k, t, d); R = {}; ref = s.ref; I = s.i; sg = -1 if mirror else 1
        def pt(k, left): v = np.array(A(k + ('L' if left != mirror else 'R')), float); return v * np.array((-1, 1, 1)) if mirror else v
        num = lambda k, left, d=0.: A(k + ('L' if left != mirror else 'R'), d)
        K = ref[I['pelvis']][2] / 95.9; br = math.sin(clock * 3.4); sh = math.sin(clock * 31) * max(0, math.sin(clock * 1.3)) * .35
        hips = np.array(A('hips'), float) * K * np.array((sg, 1, 1)); body = rz(sg * A('turn')) @ rx(-A('lean')) @ ry(sg * A('tilt')); R['pelvis'] = body
        b = A('bend') + br * 1.6 + sh; tw = sg * A('twist'); chest = body
        for k in range(5): q = (k + 1) / 5; chest = body @ rx(-b * q) @ rz(tw * q); R['spine_0%d' % (k + 1)] = chest
        look = A('head', np.zeros(2)); look = np.atleast_1d(look); head = rz(sg * (look[1] if len(look) > 1 else 0)) @ rx(-(look[0] + br * .8 + sh * 2))
        for n, w in (('neck_01', .35), ('neck_02', .65), ('head', 1)): R[n] = blend(chest, head, w)
        G, P = s.solve(R, hips); top = P[I['spine_05']]
        for left in (True, False):
            e = '_l' if left else '_r'; u, l, h = (I[n + e] for n in ('upperarm', 'lowerarm', 'hand')); d0, e0 = ref[l] - ref[u], ref[h] - ref[l]; a = P[u]; held = min(1, max(0, num('ch', left)))
            fc = lambda v: v * K + (top + chest @ (v * K) - v * K) * held
            mid, tip, hinge = solve(a, np.linalg.norm(d0), np.linalg.norm(e0), fc(pt('ha', left)), fc(pt('el', left)), num('ar', left)); h0 = unit(np.cross(d0, e0)); low = pair(e0, h0, tip - mid, hinge)
            R['upperarm' + e] = pair(d0, h0, mid - a, hinge); R['lowerarm' + e] = low; palm = min(1, max(0, num('pa', left))); hand = low
            if palm > 0:
                f1 = tip - mid; f1[2] = 0; f1 = unit(unit(f1) + np.array((.25 if left else -.25, 1, 0))) + np.array((0, 0, -.12)); hand = blend(low, pair(e0, s.palm(e), f1, np.array((0, 0, -1.))), palm)
            R['hand' + e] = hand
            u, l, h = (I[n + e] for n in ('thigh', 'calf', 'foot')); d0, e0 = ref[l] - ref[u], ref[h] - ref[l]; a = P[u]; h0 = np.array((-1., 0, 0))
            mid, tip, hinge = solve(a, np.linalg.norm(d0), np.linalg.norm(e0), pt('ft', left) * K, pt('kn', left) * K, num('le', left)); R['thigh' + e] = pair(d0, h0, mid - a, hinge); R['calf' + e] = pair(e0, h0, tip - mid, hinge)
            sole = num('so', left); out = (6 if left else -6) - sg * num('to', left); R['foot' + e] = rz(-out) @ rx(-sole); R['ball' + e] = rz(-out) @ rx(-(sole if sole < 0 else 0 if sole < 60 else (sole - 60) * 2 if sole < 120 else sole))
        return R, hips

    def palm(s, e):
        """which way the palm looks in the A-pose: down and in"""
        return unit(np.array((-.75 if e == '_l' else .75, 0, -.65)))

    def solve(s, R, hips):
        G = [None] * len(s.names); P = np.zeros((len(s.names), 3))
        for k in s.order:
            p = s.par[k]; up = G[p] if p >= 0 else np.eye(3); G[k] = R.get(s.names[k], up); P[k] = P[p] + up @ (s.ref[k] - s.ref[p]) if p >= 0 else hips
        return G, P

    def mix(s, a, b, w):
        """two poses, bone by bone in the space of the parent, as the game mixes them"""
        if w <= .001: return a
        if w >= .999: return b
        ga, _ = s.solve(*a); gb, _ = s.solve(*b); G = [None] * len(ga); R = {}
        for k in s.order:
            p = s.par[k]
            if p < 0: G[k] = blend(ga[k], gb[k], w)
            else: G[k] = G[p] @ blend(ga[p].T @ ga[k], gb[p].T @ gb[k], w)
            R[s.names[k]] = G[k]
        return R, a[1] + (b[1] - a[1]) * w

    def matrices(s, R, hips):
        """one 3x4 for every bone: from a point of the person in the A-pose (Blender, metres) to where it is now, seen from the feet"""
        G, P = s.solve(R, hips); M = np.zeros((len(G), 3, 4))
        for k, g in enumerate(G): M[k, :, :3] = F @ g @ F; M[k, :, 3] = F @ (P[k] - g @ s.ref[k]) / 100
        return M


def plain(loop=1.08, stride=138.):
    """standing and walking for whoever the game moves with the pack's clips, which are not here"""
    N = 24; leg = 91.; T = {k: [] for k in ('hips', 'lean', 'turn', 'tilt', 'bend', 'twist', 'head', 'haL', 'haR', 'elL', 'elR', 'ftL', 'ftR', 'knL', 'knR', 'soL', 'soR')}
    for i in range(N + 1):
        p = i / N; t = p * loop; a = 2 * math.pi * p
        T['hips'].append([t, 2.0 * math.sin(a), 0, 92.4 - 1.6 * math.cos(2 * a)]); T['lean'].append([t, 3]); T['turn'].append([t, 5 * math.cos(a)]); T['tilt'].append([t, 1.2 * math.sin(a)]); T['bend'].append([t, 5 + math.cos(2 * a)]); T['twist'].append([t, -9 * math.cos(a)]); T['head'].append([t, 6, 0])
        for s, sg, ph in (('L', 1, 0), ('R', -1, .5)):
            q = (p + ph) % 1; half = stride / 4 * 1.2
            if q < .6: u = q / .6; y = half - 2 * half * u; z = 0; sole = -14 * max(0, 1 - u * 5) + 42 * max(0, (u - .72) / .28) ** 1.5; z = 8.2 + 9 * max(0, (u - .72) / .28) ** 1.5
            else: u = (q - .6) / .4; e = u * u * (3 - 2 * u); y = -half + 2 * half * e; z = 8.2 + 9 * (1 - u) ** 2 + 7 * math.sin(math.pi * u); sole = 42 * (1 - u) ** 1.4 - 14 * u ** 2
            T['ft' + s].append([t, sg * 9, y, z]); T['kn' + s].append([t, sg * 11, y * .5 + 38, 52]); T['so' + s].append([t, sole])
            w = math.cos(2 * math.pi * (p + ph) + .25); T['ha' + s].append([t, sg * (25 - 2 * w), 6 - 17 * w, 88 + 4 * abs(w)]); T['el' + s].append([t, sg * 30, -14 - 11 * w, 112])
    walk = dict(length=loop, loop=True, stride=stride, tracks=T); z = lambda *v: [[0, *v]]
    stand = dict(length=1, loop=True, tracks=dict(hips=z(0, 0, 93), lean=z(1), turn=z(0), tilt=z(.6), bend=z(5), twist=z(0), head=z(4, 0), haL=z(23, 9, 85), haR=z(-23, 7, 85), elL=z(28, -8, 111), elR=z(-28, -9, 111), ftL=z(11, 2, 8.2), ftR=z(-11, -3, 8.2), knL=z(13, 30, 52), knR=z(-13, 26, 52), soL=z(0), soR=z(0)))
    return {'~walk': walk, '~stand': stand}
