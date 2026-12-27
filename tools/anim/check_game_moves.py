#!/usr/bin/env python3
"""Checks movements in the game's own format (data/moves*.json) without Unreal, and can draw them.

Usage: python3 check_game_moves.py ../../data/moves_checkpoint.json [--draw out.png]     (--draw needs Pillow)

It poses a plain skeleton the way FWRMoveProxy::PoseMove does and reports: missing tracks, keys out of order, arms or legs
that cannot reach their target, limbs that pass through the ground, feet that slide while flat, loops that do not close,
and joints that move faster than a person can. The limb lengths are an average adult's, not the pack's exact ones.
"""
import json, math, sys

TRACKS = 'hips lean turn tilt bend twist head handL handR elbowL elbowR palmL palmR armL armR footL footR kneeL kneeR legL legR soleL soleR chestL chestR'.split()
WIDE = {'hips', 'handL', 'handR', 'elbowL', 'elbowR', 'footL', 'footR', 'kneeL', 'kneeR'}
THIGH, CALF, UPPER, LOWER = 43.0, 42.0, 28.0, 26.0
FPS = 30
SLACK = 4.0          # cm: how far the real skeleton's limbs may differ from these before a miss means anything

def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, k): return [x * k for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def size(a): return math.sqrt(dot(a, a))
def unit(a): n = size(a); return mul(a, 1 / n) if n > 1e-9 else [0, 1, 0]
def lerp(a, b, k): return [a[i] + (b[i] - a[i]) * k for i in range(3)]
def mm(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mv(m, v): return [dot(r, v) for r in m]
def rx(d): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return [[1, 0, 0], [0, c, -s], [0, s, c]]
def ry(d): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return [[c, 0, s], [0, 1, 0], [-s, 0, c]]
def rz(d): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]

def at(keys, t):
    """The same monotone cubic as FWRMove::At."""
    ts = [k[0] for k in keys]; vs = [(list(k[1:]) + [0, 0, 0])[:3] for k in keys]
    if t <= ts[0]: return vs[0]
    if t >= ts[-1]: return vs[-1]
    i = 0
    while ts[i + 1] < t: i += 1
    h = ts[i + 1] - ts[i]; u = (t - ts[i]) / h; out = []
    for c in range(3):
        slope = lambda k: (vs[k + 1][c] - vs[k][c]) / (ts[k + 1] - ts[k])
        def tan(k):
            if k <= 0 or k >= len(ts) - 1: return 0.0
            a, b = slope(k - 1), slope(k)
            if a * b <= 0: return 0.0
            h0, h1 = ts[k] - ts[k - 1], ts[k + 1] - ts[k]; w1, w2 = 2 * h1 + h0, h1 + 2 * h0
            return (w1 + w2) / (w1 / a + w2 / b)
        out.append((2 * u**3 - 3 * u * u + 1) * vs[i][c] + (u**3 - 2 * u * u + u) * tan(i) * h + (-2 * u**3 + 3 * u * u) * vs[i + 1][c] + (u**3 - u * u) * tan(i + 1) * h)
    return out

def limb(a, l1, l2, end, pole, rest):
    kn = add(a, mul(unit(sub(pole, a)), l1)); ke = add(kn, mul(unit(sub(end, kn)), l2))
    to = sub(lerp(end, ke, rest), a); p = sub(lerp(pole, kn, rest), a); want = size(to)
    l = min(max(want, 4), (l1 + l2) * 0.998); n = unit(to); side = unit(sub(p, mul(n, dot(p, n))))
    x = (l1 * l1 - l2 * l2 + l * l) / (2 * l); h = math.sqrt(max(0, l1 * l1 - x * x))
    return add(a, add(mul(n, x), mul(side, h))), add(a, mul(n, l)), want - l

def pose(tr, t):
    g = lambda k: at(tr[k], t)
    hips = g('hips'); body = mm(mm(rz(g('turn')[0]), rx(-g('lean')[0])), ry(g('tilt')[0])); bend, twist = g('bend')[0], g('twist')[0]
    j = {'hips': hips}; p = add(hips, mv(body, [0, 0, 4])); chest = body
    for i in range(5):
        a = (i + 1) / 5; chest = mm(mm(body, rx(-bend * a)), rz(twist * a)); p = add(p, mv(chest, [0, 0, 9])); j['spine%d' % i] = p
    j['neck'] = add(p, mv(chest, [0, 0, 6])); look = g('head'); head = mm(mm(rz(look[1]), rx(-look[0])), ry(look[2] if len(look) > 2 else 0)); j['head'] = add(j['neck'], mv(head, [0, 1, 14])); j['nose'] = add(j['head'], mv(head, [0, 12, 0])); j['over'] = {}
    for s, x in (('L', 1), ('R', -1)):
        a = add(p, mv(chest, [x * 18, 0, 1])); held = g('chest' + s)[0]; own = lambda v: lerp(v, add(p, mv(chest, v)), held); m, e, o = limb(a, UPPER, LOWER, own(g('hand' + s)), own(g('elbow' + s)), g('arm' + s)[0]); j['sh' + s], j['el' + s], j['ha' + s] = a, m, e; j['over']['hand' + s] = o
        a = add(hips, mv(body, [x * 9.5, 0, -3])); m, e, o = limb(a, THIGH, CALF, g('foot' + s), g('knee' + s), g('leg' + s)[0]); j['hp' + s], j['kn' + s], j['ft' + s] = a, m, e; j['over']['foot' + s] = o
    j['twisted'] = abs(math.degrees(math.atan2(chest[1][0], chest[0][0])) - look[1]); return j

def check(name, m):
    bad = []; tr = m['tracks']; n = int(m['length'] * FPS) + 1
    for k in TRACKS:
        if k not in tr: return ['track %s is missing' % k]
        ts = [r[0] for r in tr[k]]
        if any(b <= a for a, b in zip(ts, ts[1:])): bad.append('%s: keys out of order' % k)
        if ts[-1] > m['length'] + 1e-6: bad.append('%s: a key after the end' % k)
        if any(len(r) not in ((4,) if k in WIDE else (3, 4) if k == 'head' else (2,)) for r in tr[k]): bad.append('%s: wrong number of values' % k)
        if m.get('loop') and tr[k][0][1:] != tr[k][-1][1:]: bad.append('%s: the loop does not close' % k)
    if bad: return bad
    fr = [pose(tr, i / FPS) for i in range(n)]
    for i, f in enumerate(fr):
        for k, o in f['over'].items():
            if o > SLACK: bad.append('%.2f s: %s is %.1f cm out of reach' % (i / FPS, k, o))
        for k in ('knL', 'knR', 'elL', 'elR', 'haL', 'haR', 'head'):
            if f[k][2] < 1: bad.append('%.2f s: %s in the ground' % (i / FPS, k))
        if f['twisted'] > 80: bad.append('%.2f s: the head is turned %.0f degrees from the chest' % (i / FPS, f['twisted']))
        if i:
            for k in ('haL', 'haR', 'head', 'hips', 'knL', 'knR', 'elL', 'elR'):
                v = size(sub(f[k], fr[i - 1][k])) * FPS
                if v > 330: bad.append('%.2f s: %s moves %.0f cm/s' % (i / FPS, k, v))
            for s in 'LR':
                if at(tr['sole' + s], i / FPS)[0] < 1 and f['ft' + s][2] < 12 and size(sub(f['ft' + s], fr[i - 1]['ft' + s])[:2] + [0]) > 0.15 and at(tr['foot' + s], i / FPS)[2] < 9.5: bad.append('%.2f s: foot %s slides' % (i / FPS, s))
    return bad

def draw(clips, path):
    from PIL import Image, ImageDraw
    n, w, h = 10, 150, 210; im = Image.new('RGB', (n * w, h * 2 * len(clips)), 'white'); d = ImageDraw.Draw(im)
    for r, (name, m) in enumerate(clips.items()):
        for view in (0, 1):
            for c in range(n):
                t = m['length'] * c / (n - 1); f = pose(m['tracks'], t); ox, oy = c * w + w / 2, (2 * r + view + 1) * h - 12
                q = (lambda p: (ox + p[1], oy - p[2])) if view == 0 else (lambda p: (ox + p[0], oy - p[2])) # from their right; from behind... their left is right of frame
                for a, b, col in (('hips', 'neck', 'black'), ('neck', 'head', 'black'), ('head', 'nose', 'orange'), ('shL', 'elL', 'red'), ('elL', 'haL', 'red'), ('shR', 'elR', 'blue'), ('elR', 'haR', 'blue'), ('hpL', 'knL', 'red'), ('knL', 'ftL', 'red'), ('hpR', 'knR', 'blue'), ('knR', 'ftR', 'blue'), ('shL', 'shR', 'black')):
                    d.line([q(f[a]), q(f[b])], fill=col, width=4 if col != 'orange' else 3)
                x, y = q(f['head']); d.ellipse([x - 9, y - 11, x + 9, y + 9], outline='black', width=2); d.line([c * w, oy, c * w + w, oy], fill='gray'); d.text((c * w + 4, (2 * r + view) * h + 3), '%s %.1f' % (name, t), fill='black')
    im.save(path)

if __name__ == '__main__':
    data = json.load(open(sys.argv[1], encoding='utf-8-sig')); clips = {k: v for k, v in data.items() if isinstance(v, dict)}; wrong = 0
    for k, m in clips.items():
        bad = check(k, m); wrong += len(bad); print('%-14s %.1f s  %s' % (k, m['length'], 'PASS' if not bad else '%d problems' % len(bad)))
        for b in bad[:8]: print('   ' + b)
    if '--draw' in sys.argv: draw(clips, sys.argv[sys.argv.index('--draw') + 1])
    sys.exit(1 if wrong else 0)
