#!/usr/bin/env python3
"""Writes moves.json: the wreck survivors' body movements as targets over time, for any humanoid skeleton.

Usage: python3 make_moves.py            (needs numpy)

Lengths are in body heights, angles in degrees, times in seconds. X forward, Y right, Z up, like Unreal.
Edit the key-pose tables below and run it again, then run check_moves.py.

BODY keys:  t, pelvis x y z, pelvis yaw lean roll, chest yaw lean roll, head yaw lean roll
            yaw + turns right, lean + tips forward (0 upright, 90 face down), roll + tips to the left.
FOOT keys:  F(t, x, y, z, turn, heel, out)  the ball of the foot; heel = how far the heel is up (0 flat, 170 instep on the ground);
            on=True: it carries weight there. Two keys in a row with the same place and on=True hold it still.
            out = how far the knee points outwards; kn=(x, y, z) points it in a direction of the world instead.
            K(t, x, y, turn)  the knee rests on the ground here, shin pointing back.
            rel=True: x and y are measured from the pelvis (a leg that is dragged or hangs).
HAND keys:  W(t, x, y, z, turn)  the wrist, on a surface (on=True) or passing through
            C(t, x, y, z)  in the chest's own frame, from the middle of the shoulders: a hanging or gesturing arm
            H(t, x, y, z)  in the head's own frame: a hand held to the head;  N(t, x, y, z)  from the knee of the same side
lift: extra height in the middle of the move that leads to this key; bow: the same, out in front of the chest.
"""
import json, os
import numpy as np

FPS = 30
P = dict(hip_half=0.052, thigh=0.245, shin=0.245, spine_low=0.12, spine_up=0.165, shoulder_half=0.108,
         upper_arm=0.165, forearm=0.145, neck=0.055, head_centre=0.065, ankle_back=0.085, ankle_up=0.040, hand=0.095)
LEG, ARM = P['thigh'] + P['shin'], P['upper_arm'] + P['forearm']
MAX_REACH = 0.993          # never straighter than this
SIDE = {'l': -1.0, 'r': 1.0}

# ---------------------------------------------------------------- key helpers
def F(t, x, y, z=0.0, turn=0, heel=0, out=8, on=False, rel=False, lift=0.0, kn=None):
    return dict(k='F', t=t, p=(x, y, z), turn=turn, heel=heel, out=out, on=on, rel=rel, lift=lift, kn=kn)
def K(t, x, y, turn=0, lift=0.0): return dict(k='K', t=t, p=(x, y, 0.035), turn=turn, on=True, rel=False, lift=lift)
def W(t, x, y, z=0.03, turn=0, on=True, rel=False, lift=0.0, el=None):
    return dict(k='W', t=t, p=(x, y, z), turn=turn, on=on, rel=rel, lift=lift, el=el)
def C(t, x, y, z, lift=0.0, el=None, bow=0.0): return dict(k='C', t=t, p=(x, y, z), on=False, lift=lift, el=el, bow=bow)
def H(t, x, y, z, lift=0.0, el=None, bow=0.0): return dict(k='H', t=t, p=(x, y, z), on=False, lift=lift, el=el, bow=bow)
def N(t, x, y, z, lift=0.0, el=None): return dict(k='N', t=t, p=(x, y, z), on=False, lift=lift, el=el)
OUT = (-0.25, 1.0, -0.3)   # elbow out to the side (low crawl)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poses.py')).read())   # CLIPS

# ---------------------------------------------------------------- maths
def Rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def rot(yaw, lean, roll): y, l, r = np.radians([yaw, lean, roll]); return Rz(y) @ Ry(l) @ Rx(r)
def unit(v): return v / max(1e-9, np.linalg.norm(v))
def ease(s): s = np.clip(s, 0, 1); return s * s * s * (10 - 15 * s + 6 * s * s)
def quat(m):
    w = np.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2; x = np.sqrt(max(0, 1 + m[0, 0] - m[1, 1] - m[2, 2])) / 2
    y = np.sqrt(max(0, 1 - m[0, 0] + m[1, 1] - m[2, 2])) / 2; z = np.sqrt(max(0, 1 - m[0, 0] - m[1, 1] + m[2, 2])) / 2
    q = np.array([np.copysign(x, m[2, 1] - m[1, 2]), np.copysign(y, m[0, 2] - m[2, 0]), np.copysign(z, m[1, 0] - m[0, 1]), w])
    return q / np.linalg.norm(q)
def mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def slerp(a, b, s):
    qa, qb = quat(a), quat(b); d = qa @ qb
    if d < 0: qb, d = -qb, -d
    if d > 0.9995: return mat(unit(qa + (qb - qa) * s))
    th = np.arccos(d); return mat((np.sin((1 - s) * th) * qa + np.sin(s * th) * qb) / np.sin(th))

def pchip(x, y, q):
    """Monotone cubic through the keys: equal neighbours give a true hold, nothing overshoots."""
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = np.clip(np.searchsorted(x, q, side='right') - 1, 0, len(h) - 1); s = np.clip((q - x[i]) / h[i], 0, 1)
    return (y[i] * (1 + 2 * s) * (1 - s) ** 2 + m[i] * h[i] * s * (1 - s) ** 2 + y[i + 1] * s * s * (3 - 2 * s) + m[i + 1] * h[i] * s * s * (s - 1))

def smooth(a, sigma, wrap=None):
    """Gaussian over frames. wrap: drift per loop (loops), None: hold the ends."""
    r = int(4 * sigma) + 1; k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    if wrap is None: e = np.concatenate([np.repeat(a[:1], r, 0), a, np.repeat(a[-1:], r, 0)])
    else: e = np.concatenate([a[-r:] - wrap, a, a[:r] + wrap])
    return np.stack([np.convolve(e[:, j], k, 'valid') for j in range(a.shape[1])], 1)

# ---------------------------------------------------------------- the solver
def two_bone(a, b, l1, l2, pole):
    d = b - a; n = np.linalg.norm(d); u = d / max(n, 1e-9); n = min(n, (l1 + l2) * 0.9999); n = max(n, abs(l1 - l2) + 1e-4)
    p = pole - u * (pole @ u); p = unit(p); c = (l1 * l1 + n * n - l2 * l2) / (2 * l1 * n)
    return a + u * l1 * c + p * l1 * np.sqrt(max(0, 1 - c * c)), p

def torso(row, off):
    pel = row[:3] + off; Rp, Rc, Rh = rot(*row[3:6]), rot(*row[6:9]), rot(*row[9:12])
    sh = pel + Rp @ [0, 0, P['spine_low']] + Rc @ [0, 0, P['spine_up']]
    neck = sh + unit(Rc @ [0, 0, 1.] + Rh @ [0, 0, 1.]) * P['neck']
    return dict(pelvis=pel, Rp=Rp, Rc=Rc, Rh=Rh, shoulders=sh, neck=neck, head=neck + Rh @ [0.012, 0, P['head_centre']],
                waist=pel + Rp @ [0, 0, P['spine_low']],
                hip={s: pel + Rp @ [0, SIDE[s] * P['hip_half'], 0] for s in 'lr'}, sho={s: sh + Rc @ [0, SIDE[s] * P['shoulder_half'], 0] for s in 'lr'})

def foot_from(ball, R): return ball - R @ [P['ankle_back'], 0, -P['ankle_up']]

def leg_key(k, B, s):
    base = np.array([B['pelvis'][0], B['pelvis'][1], 0]) if k['rel'] else np.zeros(3)
    if k['k'] == 'F':
        ball = np.array(k['p']) + base; R = rot(k['turn'], k['heel'], 0); ank = foot_from(ball, R)
        o = np.radians(k['out']); pole = B['Rp'] @ [np.cos(o), SIDE[s] * np.sin(o), 0.0]
        if k.get('kn'): pole = np.array(k['kn'], float)
        return ank, R, unit(pole)
    kn = np.array(k['p']); a = np.radians(k['turn']); back = np.array([-np.cos(a), -np.sin(a), 0]); R = rot(k['turn'], 142, 0)
    ank = kn + unit(back + [0, 0, 0.06]) * P['shin']
    return ank, R, unit(kn - (B['hip'][s] + ank) / 2)

def arm_key(k, B, s, knee):
    y = SIDE[s]; el = k['el'] or (-0.6, 0.4, -0.6); pole = unit(B['Rc'] @ [el[0], y * el[1], el[2]])
    p = np.array(k['p'], float); R = None
    if k['k'] == 'W':
        q = p + (np.array([B['pelvis'][0], B['pelvis'][1], 0]) if k['rel'] else 0); R = rot(k['turn'], 0, 0)
    elif k['k'] == 'C': q = B['shoulders'] + B['Rc'] @ (p * [1, y, 1])
    elif k['k'] == 'H': q = B['head'] + B['Rh'] @ (p * [1, y, 1])
    else: q = knee[s] + p * [1, y, 1]
    return q, R, pole

def segment(keys, t):
    i = max(0, min(len(keys) - 2, np.searchsorted([k['t'] for k in keys], t, side='right') - 1)); a, b = keys[i], keys[i + 1]
    s = float(ease((t - a['t']) / (b['t'] - a['t'])))
    same = a['on'] and b['on'] and a['k'] == b['k'] and a['p'] == b['p']
    return a, b, s, same

def weight(a, b, s, same, kind=None):
    f = lambda k: 1.0 if k['on'] and (kind is None or k['k'] == kind) else 0.0
    return 1.0 if same and f(a) else (1 - s) * f(a) + s * f(b)

def solve_frame(row, tr, t, off):
    B = torso(row, off); out = dict(B=B, ank={}, Rf={}, knee={}, kpole={}, wri={}, Rw={}, elb={}, epole={}, on={}, cons=[])
    for s in 'lr':
        a, b, e, same = segment(tr['foot_' + s], t); A, Ra, pa = leg_key(a, B, s); Q, Rb, pb = leg_key(b, B, s)
        ank = A + (Q - A) * e; ank[2] += b['lift'] * np.sin(np.pi * e) ** 2; pole = unit(pa * (1 - e) + pb * e)
        if a['k'] == 'F' and b['k'] == 'F' and same:   # the ball stays, the heel moves
            R = rot(a['turn'] + (b['turn'] - a['turn']) * e, a['heel'] + (b['heel'] - a['heel']) * e, 0); ank = foot_from(np.array(a['p']), R)
        else: R = slerp(Ra, Rb, e)
        wk = weight(a, b, e, same, 'K'); wf = weight(a, b, e, same, 'F'); hip = B['hip'][s]; d = np.linalg.norm(ank - hip)
        if wk > 0:
            kn = (np.array(a['p']) if a['k'] == 'K' else np.array(b['p'])); out['cons'].append((hip, kn, P['thigh'], wk, True))
        if wf > 0: out['cons'].append((hip, ank, LEG * MAX_REACH, wf, False))
        lim = LEG * MAX_REACH
        if d > lim * 0.95 and wf < 1 and wk < 1:         # a leg in the air eases into full stretch instead of hitting it
            soft = lim - lim * 0.05 * np.exp(-(d - lim * 0.95) / (lim * 0.05)); held = max(wf, wk); ank = hip + (ank - hip) * ((soft * (1 - held) + min(d, lim) * held) / d)
        out['ank'][s], out['Rf'][s] = ank, R; out['knee'][s], out['kpole'][s] = two_bone(hip, ank, P['thigh'], P['shin'], pole)
        out['on']['foot_' + s] = bool(same and a['k'] == 'F'); out['on']['knee_' + s] = bool(same and a['k'] == 'K')
    for s in 'lr':
        a, b, e, same = segment(tr['hand_' + s], t); A, Ra, pa = arm_key(a, B, s, out['knee']); Q, Rb, pb = arm_key(b, B, s, out['knee'])
        w = A + (Q - A) * e; w[2] += b['lift'] * np.sin(np.pi * e) ** 2; w = w + B['Rc'][:, 0] * b.get('bow', 0) * np.sin(np.pi * e) ** 2; pole = unit(pa * (1 - e) + pb * e); sh = B['sho'][s]
        wc = weight(a, b, e, same); d = np.linalg.norm(w - sh)
        if wc > 0: out['cons'].append((sh, w, ARM * MAX_REACH, wc, False))
        lim = ARM * MAX_REACH
        if d > lim * 0.94 and wc < 1:                   # ease into the limit instead of hitting it
            soft = lim - lim * 0.06 * np.exp(-(d - lim * 0.94) / (lim * 0.06)); w = sh + (w - sh) * ((soft * (1 - wc) + min(d, lim) * wc) / d)
        el, ep = two_bone(sh, w, P['upper_arm'], P['forearm'], pole)
        fa = unit(w - el); side = unit(B['Rc'] @ [0.35, SIDE[s], 0]); zz = unit(side - fa * (side @ fa)); auto = np.stack([fa, np.cross(zz, fa), zz], 1)
        R = slerp(Ra if Ra is not None else auto, Rb if Rb is not None else auto, e)
        out['wri'][s], out['Rw'][s], out['elb'][s], out['epole'][s] = w, R, el, ep; out['on']['hand_' + s] = bool(same)
    return out

def settle(row, tr, t, off):
    """Moves the pelvis as little as possible so that planted knees, feet and hands stay where they are."""
    r0 = [(np.linalg.norm(p - q)) for p, q, *_ in solve_frame(row, tr, t, off)['cons']]
    for _ in range(12):
        c = solve_frame(row, tr, t, off)['cons']; J, r = [], []
        for (p, q, L, w, eq), d0 in zip(c, r0):
            d = np.linalg.norm(p - q); goal = (1 - w) * d0 + w * L if eq else (1 - w) * max(d0, L) + w * L
            if eq or d > goal: J.append((p - q) / d); r.append(goal - d)
        if not J or max(map(abs, r)) < 1e-5: break
        J, r = np.array(J), np.array(r); step = J.T @ np.linalg.solve(J @ J.T + 1e-4 * np.eye(len(r)), r); off = off + step * min(1, .04 / max(1e-9, np.linalg.norm(step)))
    return off

def build(name, c):
    T, loop, drift = c['length'], c.get('loop', False), c.get('drift', 0.0); n = int(round(T * FPS)) + (0 if loop else 1); ts = np.arange(n) / FPS
    body = np.array(c['body'], float); tr = {k: list(c[k]) for k in ('foot_l', 'foot_r', 'hand_l', 'hand_r')}
    if loop:
        sh = np.zeros(13); sh[0], sh[1] = T, drift; body = np.concatenate([body - sh, body, body + sh])
        def moved(k, m):
            q = dict(k); q['t'] += m * T
            if q['k'] in 'FKW' and not q.get('rel'): q['p'] = (round(q['p'][0] + m * drift, 6),) + tuple(q['p'][1:])
            return q
        tr = {k: [moved(q, m) for m in (-1, 0, 1) for q in v] for k, v in tr.items()}
    lag = np.array([0] * 6 + [c.get('lag', 0.05)] * 3 + [c.get('lag', 0.05) * 2] * 3)     # hips lead, then chest, then head
    rows = np.stack([pchip(body[:, 0], body[:, j + 1], ts - lag[j] if loop else np.clip(ts - lag[j], 0, T)) for j in range(12)], 1)
    wrap = np.array([drift] + [0] * 11) if loop else None; rows = smooth(rows, 1.6, wrap)
    for a, hz, col in c.get('breath', [(1.2, 0.4, 7)]):
        rows[:, col] += a * np.sin(2 * np.pi * hz * ts)
    off = np.zeros((n, 3))
    for _ in range(3):
        off = np.array([settle(rows[i], tr, ts[i], off[i]) for i in range(n)]); off = smooth(off, 2.0, np.zeros(3) if loop else None)
    off = np.array([settle(rows[i], tr, ts[i], off[i]) for i in range(n)])
    fr = [solve_frame(rows[i], tr, ts[i], off[i]) for i in range(n)]
    pel = np.array([f['B']['pelvis'] for f in fr]); root = smooth(pel * [1, 1, 0], 8, np.array([drift, 0, 0]) if loop else None)
    if loop and drift: root = np.stack([root[0, 0] + drift * ts / T, np.full(n, root[:, 1].mean()), np.zeros(n)], 1)
    return dict(name=name, ts=ts, frames=fr, root=root, off=off, loop=loop, drift=drift, scene=c.get('scene'))

def export(c):
    def qs(ms):
        o = []; last = None
        for m in ms:
            q = quat(m)
            if last is not None and q @ last < 0: q = -q
            last = q; o.append(np.round(q, 4).tolist())
        return o
    v = lambda a: np.round(np.array(a), 4).tolist(); fr = c['frames']; t = {'root': v(c['root']), 'pelvis': v([f['B']['pelvis'] for f in fr])}
    for k, r in (('pelvis_rot', 'Rp'), ('chest_rot', 'Rc'), ('head_rot', 'Rh')): t[k] = qs([f['B'][r] for f in fr])
    for s in 'lr':
        t['hand_' + s] = v([f['wri'][s] for f in fr]); t['hand_rot_' + s] = qs([f['Rw'][s] for f in fr])
        t['elbow_pole_' + s] = v([f['elb'][s] + f['epole'][s] * 0.25 for f in fr])
        t['foot_' + s] = v([f['ank'][s] for f in fr]); t['foot_rot_' + s] = qs([f['Rf'][s] for f in fr])
        t['knee_pole_' + s] = v([f['knee'][s] + f['kpole'][s] * 0.25 for f in fr])
    on = {k: ''.join('1' if f['on'][k] else '0' for f in fr) for k in ('hand_l', 'hand_r', 'knee_l', 'knee_r', 'foot_l', 'foot_r')}
    o = dict(frames=len(fr), seconds=round(len(fr) / FPS if c['loop'] else (len(fr) - 1) / FPS, 3), loop=c['loop'])
    if c['drift']: o['loop_travel'] = c['drift']
    if c['scene']: o['scene'] = c['scene']
    return dict(o, tracks=t, contacts=on)

def all_clips(): return {n: build(n, c) for n, c in CLIPS.items()}

if __name__ == '__main__':
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'moves.json')
    data = dict(fps=FPS, units='body heights', axes='X forward, Y right, Z up; quaternions are x y z w', proportions=P, clips={n: export(c) for n, c in all_clips().items()})
    with open(path, 'w', newline='\n') as f: json.dump(data, f, separators=(',', ':'))
    print(path, os.path.getsize(path) // 1024, 'KB', {n: c['seconds'] for n, c in data['clips'].items()})
