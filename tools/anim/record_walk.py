"""Turns the walk of a recorded person into one stride of ours: the strides of the recording averaged into one that closes, on our own bones, as a movement in the format of moves.json.

The recordings: CMU Graphics Lab Motion Capture Database, "free for all uses"; it may be part of a product but may not be sold by itself, not converted either.
"The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
Taken as bare skeletons from https://huggingface.co/datasets/codepawl/cmu-mocap-glb, skeleton/<id>/<id>_skeleton.glb.

python3 record_walk.py person.npz folder-with-the-glb    writes walks.json beside this file. person.npz: anybody packed by tools/film/pack.py, for the length of the bones."""
import json, math, os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../film')
SIDE = {'L': ('l', 1), 'R': ('r', -1)}
# what it is for, the recording, and how much of its own swing the arms keep
WALKS = {'called_walk': ('105_14-depressedwalk', .6), 'walk': ('08_04-slow-walk', 1.)}


def turns(q):
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w), 2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w), 2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1).reshape(q.shape[:-1] + (3, 3))


def joints(path, fps=60):
    """where every joint is in every frame, in centimetres, the third number up"""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); data = b[28 + n:]; N = j['nodes']; up = [-1] * len(N)
    def read(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; assert a['componentType'] == 5126
        return np.frombuffer(data, '<f4', a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k).astype(float)
    for i, x in enumerate(N):
        for c in x.get('children', []): up[c] = i
    A = j['animations'][0]; t = np.arange(int(max(read(s['input'])[-1, 0] for s in A['samplers']) * fps) + 1) / fps
    move = np.array([[x.get('translation', (0, 0, 0)) for x in N]] * len(t), float); turn = np.array([[x.get('rotation', (0, 0, 0, 1)) for x in N]] * len(t), float)
    for c in A['channels']:
        s = A['samplers'][c['sampler']]; i, kind = c['target']['node'], c['target']['path']; x, v = read(s['input'])[:, 0], read(s['output'])
        if kind not in ('rotation', 'translation'): continue
        if kind == 'rotation':
            for k in range(1, len(v)): v[k] *= 1 if v[k] @ v[k - 1] >= 0 else -1
        o = np.stack([np.interp(t, x, v[:, k]) for k in range(v.shape[1])], 1)
        if kind == 'rotation': turn[:, i] = o / np.linalg.norm(o, axis=1, keepdims=True)
        else: move[:, i] = o
    M = turns(turn); G = np.zeros(M.shape); P = np.zeros(move.shape)
    def deep(i): return 0 if up[i] < 0 else 1 + deep(up[i])
    for i in sorted(range(len(N)), key=deep):
        p = up[i]
        if p < 0: G[:, i], P[:, i] = M[:, i], move[:, i]
        else: G[:, i] = G[:, p] @ M[:, i]; P[:, i] = P[:, p] + np.einsum('fij,fj->fi', G[:, p], move[:, i])
    return {x.get('name'): P[:, i][:, [0, 2, 1]] * 100 for i, x in enumerate(N)}


def smooth(x, n):
    k = np.hanning(n + 2)[1:-1]; k /= k.sum(); X = np.pad(x, [(n // 2, n // 2), (0, 0)], 'reflect', reflect_type='odd'); return np.stack([np.convolve(c, k, 'valid') for c in X.T], 1)


def stride(P, keys=24):
    """one average stride, seen from the walker: x to the left, y ahead, z up. It begins as the left foot is set down"""
    path = smooth(P['root'][:, :2], 61); v = np.gradient(path, axis=0) * 60; speed = np.linalg.norm(v, axis=1); way = np.unwrap(np.arctan2(v[:, 1], v[:, 0]))
    ahead = np.stack([np.cos(way), np.sin(way)], 1); left = np.stack([-ahead[:, 1], ahead[:, 0]], 1); left *= np.sign(np.median(((P['lfemur'] - P['rfemur'])[:, :2] * left).sum(1)))
    def seen(p): return np.stack([(p[:, :2] * left).sum(1), (p[:, :2] * ahead).sum(1), p[:, 2]], 1)
    here = np.concatenate([path, np.zeros((len(path), 1))], 1); y = smooth(seen(P['lfoot'] - P['rfoot']), 7)[:, 1]
    down = [i for i in range(8, len(y) - 8) if y[i] == y[i - 7:i + 8].max() and y[i] > 12]
    every = [(a, b) for a, b in zip(down, down[1:]) if (speed[a:b] > .72 * np.percentile(speed, 75)).all() and abs(way[b] - way[a]) < .35]
    long = np.median([b - a for a, b in every]); every = [c for c in every if abs(c[1] - c[0] - long) < .12 * long]
    def mean(q):
        o = np.mean([np.stack([np.interp(np.linspace(a, b, 97)[:-1], np.arange(len(q)), c) for c in q.T], 1) for a, b in every], 0); f = np.fft.rfft(o, axis=0); f[7:] = 0; return np.fft.irfft(f, 96, axis=0)
    def both(l, r):
        """nobody walks evenly, but one uneven stride over and over looks like a limp: half way to the same on both sides"""
        l, r = mean(l), mean(r); f = np.array((-1, 1, 1)); m = lambda a, b: a * .5 + np.roll(b, 48, 0) * f * .5; k = 96 // keys; return (l * .4 + m(l, r) * .6)[::k], (r * .4 + m(r, l) * .6)[::k]
    o = dict(length=float(long / 60), stride=float(np.mean([speed[a:b].mean() * (b - a) / 60 for a, b in every])), strides=len(every))
    for n in ('femur', 'tibia', 'foot', 'toes'): o['L' + n], o['R' + n] = both(seen(P['l' + n] - here), seen(P['r' + n] - here))
    for n, a, b in (('upper', 'humerus', 'radius'), ('lower', 'radius', 'wrist'), ('shin', 'tibia', 'foot'), ('sole', 'foot', 'toes')): o['L' + n], o['R' + n] = both(seen(P['l' + b] - P['l' + a]), seen(P['r' + b] - P['r' + a]))
    half = lambda q: both(q, q)[0]
    o['root'] = half(seen(P['root'] - here)); o['chest'] = half(seen(P['lowerneck'] - P['lowerback'])); a, b = both(seen(P['lhumerus'] - P['rhumerus']), seen(P['rhumerus'] - P['lhumerus'])); o['shoulders'] = (a - b) / 2; a, b = both(seen(P['lfemur'] - P['rfemur']), seen(P['rfemur'] - P['lfemur'])); o['hips'] = (a - b) / 2
    return o


def movement(w, body, name, swing):
    """the same on our bones: the angles are theirs, the lengths ours"""
    import pose
    deg = lambda a, b: np.degrees(np.arctan2(a, b)); n = len(w['root']); ref, I = body.ref, body.i; T = {}; middle = lambda a: a - a.mean(0)
    thigh, shin = (np.linalg.norm(ref[I[b]] - ref[I[a]]) for a, b in (('thigh_l', 'calf_l'), ('calf_l', 'foot_l')))
    theirs = np.linalg.norm(w['Lfemur'] - w['Ltibia'], axis=1).mean() + np.linalg.norm(w['Lshin'], axis=1).mean(); K = (thigh + shin) / theirs
    high = (w['Lfemur'] + w['Rfemur'])[:, 2] / 2 * K; z = high + ref[I['pelvis']][2] - ref[I['thigh_l']][2]
    side = middle(w['root'])[:, 0] * K; ahead = middle(w['root'])[:, 1] * K * .5
    turn = middle(deg(-w['hips'][:, 1], w['hips'][:, 0])) * -1; tilt = middle(deg(-w['hips'][:, 2], w['hips'][:, 0])); chestyaw = middle(deg(-w['shoulders'][:, 1], w['shoulders'][:, 0])) * -1; pitch = middle(deg(w['chest'][:, 1], w['chest'][:, 2]))
    called = name == 'called_walk'
    rows = lambda *c: np.stack(np.broadcast_arrays(*[np.asarray(x, float) for x in c]), 1)
    T['hips'] = rows(side, ahead, z); T['turn'] = rows(turn); T['tilt'] = rows(tilt); T['lean'] = rows(np.full(n, 2.)); T['bend'] = rows((-1 if called else 4) + pitch); T['twist'] = rows((chestyaw - turn)); T['head'] = rows(np.full(n, -6. if called else 5.) , middle(chestyaw) * .15)
    mv = pose.Moves(own={'~': dict(length=1, tracks={k: [[0, *[0] * 3]] for k in ()})})
    for s, (e, sg) in SIDE.items():
        up, lo = w[s + 'upper'], w[s + 'lower']; T['foot' + s] = rows(w[s + 'foot'][:, 0] * K + sg * (3 if called else 1.5), w[s + 'foot'][:, 1] * K, np.maximum(w[s + 'foot'][:, 2] * K - w[s + 'foot'][:, 2].min() * K + 8.6, 8.6))
        kn = w[s + 'tibia'] * K; T['knee' + s] = rows(sg * 12, kn[:, 1] + 30, kn[:, 2])
        so = -deg(w[s + 'sole'][:, 2], np.hypot(w[s + 'sole'][:, 1], w[s + 'sole'][:, 0])); T['sole' + s] = rows(so - np.median(np.sort(so)[:n // 2]))
        # the arm hangs from our shoulder
        for k in range(n):
            pass
        L1, L2 = (np.linalg.norm(ref[I[b + '_' + e]] - ref[I[a + '_' + e]]) for a, b in (('upperarm', 'lowerarm'), ('lowerarm', 'hand')))
        d1 = up.mean(0) + (up - up.mean(0)) * swing; d2 = lo.mean(0) + (lo - lo.mean(0)) * swing; d1 /= np.linalg.norm(d1, axis=1, keepdims=True); d2 /= np.linalg.norm(d2, axis=1, keepdims=True)
        out = math.radians(9 if called else 7) * sg; d1[:, 0] += math.sin(out); d2[:, 0] += math.sin(out) * (.8 if called else .5)      # winter clothes hold the arms away from the body
        sh = []
        for k in range(n):
            R = {}; b = pose.rz(T['turn'][k, 0]) @ pose.rx(-T['lean'][k, 0]) @ pose.ry(T['tilt'][k, 0]); R['pelvis'] = b
            for q in range(5): a = (q + 1) / 5; R['spine_0%d' % (q + 1)] = b @ pose.rx(-T['bend'][k, 0] * a) @ pose.rz(T['twist'][k, 0] * a)
            G, P = body.solve(R, T['hips'][k]); sh.append(P[I['upperarm_' + e]])
        sh = np.array(sh); d1 /= np.linalg.norm(d1, axis=1, keepdims=True); d2 /= np.linalg.norm(d2, axis=1, keepdims=True); el = sh + d1 * L1; T['hand' + s] = el + d2 * L2; T['elbow' + s] = el
    big = ref[I['pelvis']][2] / 95.9; tracks = {}
    for k, v in T.items():
        v = v / big if k[:4] in ('hips', 'foot', 'knee', 'hand', 'elbo') else v; v = np.concatenate([v, v[:1]]); tracks[k] = [[round(w['length'] * i / n, 4), *[round(float(x), 2) for x in r]] for i, r in enumerate(v)]
    return dict(length=round(w['length'], 4), loop=True, stride=round(w['stride'] * K, 1), tracks=tracks)


if __name__ == '__main__':
    import pose
    body = pose.Body(np.load(sys.argv[1])); out = {'note': 'Written by record_walk.py from recordings of real people. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.'}
    for name, (clip, swing) in WALKS.items():
        w = stride(joints('%s/%s.glb' % (sys.argv[2], clip))); out[name] = movement(w, body, name, swing); print(name, clip, w['strides'], 'strides;', out[name]['length'], 's', out[name]['stride'], 'cm')
        for k, v in out[name]['tracks'].items(): print('  ', k, v[::6])
    json.dump(out, open(HERE + '/walks.json', 'w'), separators=(',', ':'))
