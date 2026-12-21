#!/usr/bin/env python3
"""Checks moves.json on its own, as a game would read it: reach, joints, planted contacts, ground, speed and loops."""
import json, os, sys
import numpy as np
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'moves.json'))); P, FPS = D['proportions'], D['fps']; bad = []
def mats(q):
    x, y, z, w = np.array(q).T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], 1)
def joint(a, b, l1, l2, pole):
    d = b - a; n = np.linalg.norm(d, axis=1, keepdims=True); u = d / n; p = pole - a; p = p - u * (p * u).sum(1, keepdims=True); p /= np.linalg.norm(p, axis=1, keepdims=True)
    c = np.clip((l1 * l1 + n * n - l2 * l2) / (2 * l1 * n), -1, 1); return a + u * l1 * c + p * l1 * np.sqrt(1 - c * c), n[:, 0], p
def need(ok, msg):
    if not ok: bad.append(msg); print('   FAIL', msg)
def runs(s):
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]: j += 1
        if s[i] == '1': yield i, j
        i = j
for name, c in D['clips'].items():
    T = {k: np.array(v) for k, v in c['tracks'].items()}; R = {k: mats(v) for k, v in c['tracks'].items() if '_rot' in k}; n = c['frames']; ap = lambda M, v: M @ np.array(v)
    sh = T['pelvis'] + ap(R['pelvis_rot'], [0, 0, P['spine_low']]) + ap(R['chest_rot'], [0, 0, P['spine_up']]); pts = {'pelvis': T['pelvis'], 'shoulders': sh}
    stat = dict(reach=0, slide=0, low=9, kneebend=180, jump=0, speed=0); fwd = 9
    for s, y in (('l', -1), ('r', 1)):
        hip = T['pelvis'] + ap(R['pelvis_rot'], [0, y * P['hip_half'], 0]); so = sh + ap(R['chest_rot'], [0, y * P['shoulder_half'], 0])
        kn, d, kp = joint(hip, T['foot_' + s], P['thigh'], P['shin'], T['knee_pole_' + s]); el, e, ep = joint(so, T['hand_' + s], P['upper_arm'], P['forearm'], T['elbow_pole_' + s])
        stat['reach'] = max(stat['reach'], d.max() / (P['thigh'] + P['shin']), e.max() / (P['upper_arm'] + P['forearm']))
        ax = np.cross(kn - hip, T['foot_' + s] - kn); ax /= np.linalg.norm(ax, axis=1, keepdims=True); fwd = min(fwd, (ax * ap(R['pelvis_rot'], [0, 1, 0])).sum(1).min())   # the shin folds back, or sideways with the hip turned out
        back = (ep * ap(R['chest_rot'], [-.6, y * .6, -.6])).sum(1).min(); need(back > -.35, f'{name}: {s} elbow bends the wrong way ({back:.2f})')
        ball = T['foot_' + s] + ap(R['foot_rot_' + s], [P['ankle_back'], 0, -P['ankle_up']]); toe = T['foot_' + s] + ap(R['foot_rot_' + s], [P['ankle_back'] + .035, 0, -P['ankle_up'] + .012])
        pts.update({'knee_' + s: kn, 'ankle_' + s: T['foot_' + s], 'ball_' + s: ball, 'elbow_' + s: el, 'wrist_' + s: T['hand_' + s]})
        for lab, p in (('foot_', ball), ('knee_', kn), ('hand_', T['hand_' + s])):
            for i, j in runs(c['contacts'][lab + s]):
                sl = np.ptp(p[i:j], axis=0).max(); stat['slide'] = max(stat['slide'], sl); need(sl < .004, f'{name}: {lab}{s} slides {sl:.4f} in frames {i}-{j}')
    for k, p in pts.items():
        m = p[:, 2].min(); stat['low'] = min(stat['low'], m); need(m > (-.003 if 'ball' in k else .012), f'{name}: {k} at height {m:.3f}, frame {p[:, 2].argmin()}')
        q = p
        if c['loop']: q = np.concatenate([p, p[:3] + [c.get('loop_travel', 0), 0, 0]])
        v = np.diff(q, axis=0) * FPS; a = np.linalg.norm(np.diff(v, axis=0), axis=1); stat['jump'] = max(stat['jump'], a.max()); stat['speed'] = max(stat['speed'], np.linalg.norm(v, axis=1).max())
        need(a.max() < .75, f'{name}: {k} speed jumps by {a.max():.2f} at frame {a.argmax()}')
    for k, M in R.items():
        q = np.concatenate([M, M[:1]]) if c['loop'] else M; ang = np.degrees(np.arccos(np.clip((np.einsum('nij,nij->n', q[1:], q[:-1]) - 1) / 2, -1, 1))); need(ang.max() < 26, f'{name}: {k} turns {ang.max():.0f} degrees in frame {ang.argmax()}')
    if name == 'climb_out_hatch':        # nothing passes through the edge
        for s in 'lr':
            for a, b in (('knee_', 'ankle_'), ('ankle_', 'ball_')):
                for t in np.linspace(0, 1, 9):
                    q = pts[a + s] * (1 - t) + pts[b + s] * t; hit = (abs(q[:, 0] - .29) < .03) & (q[:, 2] < .50); need(not hit.any(), f'{t:.1f} '+f'{name}: {a}{s} goes through the edge in frame {hit.argmax()}')
    need(stat['reach'] <= .9945, f"{name}: a limb reaches {stat['reach']:.3f}"); need(fwd > -.2, f'{name}: a knee bends back ({fwd:.2f})')
    # weight moves over the foot that stays before the other one lifts (standing only)
    for s, o in (('l', 'r'), ('r', 'l')):
        for i, j in runs(c['contacts']['foot_' + s]):
            if j < n - 1 and c['contacts']['foot_' + o][j] == '1' and T['pelvis'][j, 2] > .42 and T['foot_' + s][j, 2] < .2 and name != 'climb_out_hatch':
                side = abs(T['pelvis'][j, 1] - T['foot_' + o][j, 1]); far = abs(T['pelvis'][j, 1] - T['foot_' + s][j, 1]); need(side < far + .02, f'{name}: foot {s} lifts at frame {j} with the weight still on it ({side:.3f} against {far:.3f})')
    print(f"{name}: {c['seconds']} s, {n} frames | reach {stat['reach']:.3f} | slide {stat['slide']:.4f} | lowest {stat['low']:.3f} | top speed {stat['speed']:.2f} | speed jump {stat['jump']:.2f} | knee direction {fwd:.2f}")
print('PASS' if not bad else f'{len(bad)} problems'); sys.exit(1 if bad else 0)
