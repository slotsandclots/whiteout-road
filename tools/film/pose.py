"""The game's movements on our own people: FWRMoveProxy::PoseMove and PoseFeet (WRPoseAnim.cpp) in numpy. Component space as in Unreal: x to the left, y forward, z up, centimetres."""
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
        look = A('head', np.zeros(2)); look = np.atleast_1d(look); head = rz(sg * (look[1] if len(look) > 1 else 0)) @ rx(-(look[0] + br * .8 + sh * 2)) @ ry(sg * (look[2] if len(look) > 2 else 0))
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

    def feet(s, R, hips, c):
        """FWRMoveProxy::PoseFeet: the legs onto the places where the feet stand, and the turn on its way through the body. c: what the scene says about them in this frame"""
        W = min(1, max(0, c.get('fw', 0)))
        droop, cold = c.get('dc', (0, 0)); free = (1 - min(1, max(0, c.get('mw', 0)))) * (1 - min(1, max(0, c.get('hw', 0))))
        if W <= .01 and droop <= .01 and cold <= .01: return R, hips
        G, _ = s.solve(R, hips); R = {n: G[k] for k, n in enumerate(s.names)}; ref, I = s.ref, s.i; K = ref[I['pelvis']][2] / 95.9; kids = {}
        def turn(n, M):
            """a bone and everything on it"""
            if I[n] not in kids:
                o = kids[I[n]] = {I[n]}
                for j in s.order: o.update({j} if s.par[j] in o else ())
            for j in kids[I[n]]: R[s.names[j]] = M @ R[s.names[j]]
        # FWRMoveProxy::PoseWorn: what weighs on them, but hands that are at something stay there
        if droop > .01: turn('spine_01', rx(-6 * droop * free)); turn('spine_03', rx(-7 * droop * free)); turn('neck_01', rx(-5 * droop)); turn('head', rx(1.5 * droop * free))
        if cold > .01:
            for e, up in (('_l', -7 * cold * free), ('_r', 7 * cold * free)): turn('clavicle' + e, ry(up)); turn('upperarm' + e, ry(-up)); turn('lowerarm' + e, rx(16 * cold * free))
            turn('neck_01', rx(-5 * cold))
        if W <= .01: return R, hips
        th, tc, tp = (v * W for v in c['tn']); on, into = (v * W for v in c['ln'])
        turn('pelvis', rz(tp)); turn('spine_01', rz(tc * .3 - tp)); turn('spine_01', rx(-on)); turn('spine_01', ry(-into)); turn('spine_03', rz(tc * .7)); turn('neck_01', rz((th - tc) * .4)); turn('head', rz((th - tc) * .6)); turn('neck_01', ry(into * .6))
        G, P = s.solve(R, hips); twist = {n: (p, G[I[p]].T @ G[I[n]]) for e in ('_l', '_r') for p in ('thigh' + e, 'calf' + e) for n in s.names if n.startswith(p[:-2] + '_') and n.endswith(e)}; shift = np.array(c['sw'], float) * K * W; down = 0; legs = []
        for f, e in enumerate(('_l', '_r')):
            u, l, h, t = (I[n + e] for n in ('thigh', 'calf', 'foot', 'ball')); d0, e0 = ref[l] - ref[u], ref[h] - ref[l]; yaw, heel = c['fy'][f], c['fh'][f]; ball = ref[t] - ref[h]; side = unit(np.array((ball[1], -ball[0], 0)))
            pivot = ball if heel > 0 else unit(np.array((-ball[0], -ball[1], 0))) * 5 * K - np.array((0, 0, ref[h][2])); place = np.array((c['ft'][f][0], c['ft'][f][1], ref[h][2] + c['ft'][f][2]))
            end = P[h] + (place + rz(yaw) @ (pivot - rot(side, -heel) @ pivot) - P[h]) * W; a = P[u] + shift; far = (np.linalg.norm(d0) + np.linalg.norm(e0)) * .992
            down = max(down, a[2] - end[2] - math.sqrt(max(100, far * far - ((end - a)[:2] ** 2).sum()))); legs.append((u, l, h, t, e, d0, e0, end, yaw, heel, side))
        hips = hips + shift - np.array((0, 0, min(down, 14 * K))); h0 = np.array((-1., 0, 0))
        for f, (u, l, h, t, e, d0, e0, end, yaw, heel, side) in enumerate(legs):
            a = P[u] + shift - np.array((0, 0, min(down, 14 * K))); pole = (a + end) / 2 + rz(.6 * yaw) @ np.array((3. if f == 0 else -3., 60, 0)) * K
            mid, tip, hinge = solve(a, np.linalg.norm(d0), np.linalg.norm(e0), end, pole, 0); R['thigh' + e] = pair(d0, h0, mid - a, hinge); R['calf' + e] = pair(e0, h0, tip - mid, hinge)
            R['foot' + e] = blend(R['foot' + e], rz(yaw) @ rot(side, -heel), W); R['ball' + e] = blend(R['ball' + e], rz(yaw) @ rot(side, -(heel * .6 * min(1, max(0, c['ft'][f][2] / 4)) if heel > 0 else heel)), W)
        for n, (p, own) in twist.items(): R[n] = R[p] @ own      # what hangs on a leg goes with it
        return R, hips

    COAT = (29., 25., 10.)          # half as wide and half as deep as the skirt of a winter coat, with 4.5 cm for the hand; how far a hand is moved at most, cm
    def arms(s, R, hips, W=1.):
        """FWRMoveProxy::ClearArms: hands hang beside the coat, not in it. The whole arm goes out from the shoulder"""
        ease = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a)))); I = s.i; tall = s.ref[I['pelvis']][2]; K = tall / 95.9; a, b, most = (v * K for v in s.COAT); G, P = s.solve(R, hips); W *= ease(.75, .9, P[I['pelvis']][2] / tall)
        if W <= .01: return R, hips
        R = {n: G[k] for k, n in enumerate(s.names)}; pel = P[I['pelvis']]
        for e in ('_l', '_r'):
            arm = {I['upperarm' + e]}
            for j in s.order: arm.update({j} if s.par[j] in arm else ())
            old = {j: R[s.names[j]] for j in arm}; was = P[I['hand' + e]]; top = P[I['upperarm' + e]]; T = np.eye(3); deep = 1.
            for n in range(3):
                h = top + T @ (was - top); along = T @ old[I['hand' + e]] @ unit(s.ref[I['hand' + e]] - s.ref[I['lowerarm' + e]]); worst, way = 0, None
                for far in (-6, 4, 13):
                    q = R['pelvis'].T @ (h + along * far * K - pel); low = min(1, max(0, (18 - q[2] / K) / 14)); r = math.hypot(q[0] / a, q[1] / b)
                    if n == 0: deep = min(deep, 1 + (r - 1) * low)
                    if r < 1e-3 or r >= 1.03: continue
                    d = (1.03 - r) * math.hypot(q[0], q[1]) / r * low
                    if d > worst: worst, way = d, R['pelvis'] @ unit(np.array((q[0] / a ** 2, q[1] / b ** 2, 0)))
                if worst < .05: break
                T = rot(unit(np.cross(h - top, way)), math.degrees(worst / max(10, np.linalg.norm(h - top)))) @ T
            moved = np.linalg.norm(T @ (was - top) - (was - top))
            if moved < .05: continue
            T = blend(np.eye(3), T, W * ease(.35, .65, deep) * min(1, most / moved))
            for j in arm: R[s.names[j]] = T @ old[j]
        return R, hips

    def matrices(s, R, hips):
        """one 3x4 for every bone: from a point of the person in the A-pose (Blender, metres) to where it is now, seen from the feet"""
        G, P = s.solve(R, hips); M = np.zeros((len(G), 3, 4))
        for k, g in enumerate(G): M[k, :, :3] = F @ g @ F; M[k, :, 3] = F @ (P[k] - g @ s.ref[k]) / 100
        return M


def plain():
    """standing and walking for whoever the game moves with the pack's clips, which are not here: a walk of our own, from a recorded person (tools/anim/record_walk.py)"""
    walk = json.load(open(ROOT + '/tools/anim/walks.json'))['walk']; z = lambda *v: [[0, *v]]; T = {k: [] for k in ('hips', 'tilt', 'bend', 'twist', 'head', 'turn', 'haL', 'haR')}; n = 24
    for i in range(n + 1):      # never quite still: the weight goes over and back, the breath, a small look round
        t = i / n * 9; a = 2 * math.pi * i / n; s = math.sin(a); T['hips'].append([t, 1.6 * s, .3 * math.sin(a * 2 + 1), 93.2 - .3 * abs(s)]); T['tilt'].append([t, -1.1 * s]); T['bend'].append([t, 5 + .5 * math.sin(a * 2)]); T['twist'].append([t, 1.6 * math.sin(a + .7)])
        T['head'].append([t, 4 + 1.2 * math.sin(a * 2 + 2), 4 * math.sin(a + 1.2) + 2 * math.sin(3 * a)]); T['turn'].append([t, 1.0 * math.sin(a + .4)]); T['haL'].append([t, 23 + 1.2 * s, 9 + math.sin(a + 1), 85]); T['haR'].append([t, -23 + 1.2 * s, 7 + math.sin(a + 2), 85])
    stand = dict(length=9, loop=True, tracks=dict(T, lean=z(1), elL=z(28, -8, 111), elR=z(-28, -9, 111), ftL=z(11.5, 1.5, 8.6), ftR=z(-11.5, -2.5, 8.6), knL=z(13, 30, 52), knR=z(-13, 26, 52), soL=z(0), soR=z(0), toL=z(0), toR=z(0)))
    return {'~walk': walk, '~stand': stand}
