"""The dog, third step: skeleton, skin and movements, all by calculation. Run with Blender's Python: python dog_rig.py WORK_FOLDER
Reads dog_body.blend, writes dog.blend and dog.fbx (one skeletal mesh, one take for each movement, 30 pictures a second)."""
import os, sys, numpy as np, bpy, math
from mathutils import Matrix, Vector
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import dog_shape as D
J = D.J; V = D.V; FPS = 30
unit = lambda a: a / max(np.linalg.norm(a), 1e-9); ease = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
BONES = [('root', None, V(0, 0, 0), V(0, 0, 12)), ('pelvis', 'root', V(-38, 0, 48), V(-27, 0, 49.3)), ('spine', 'pelvis', V(-27, 0, 49.3), V(-15, 0, 50)), ('chest', 'spine', V(-15, 0, 50), V(0, 0, 50)), ('ribs', 'spine', V(-10, 0, 43), V(-10, 0, 53)), ('neck1', 'chest', V(0, 0, 50), V(6.5, 0, 57)), ('neck2', 'neck1', V(6.5, 0, 57), D.head(.5, 0, -.5)), ('head', 'neck2', D.head(.5, 0, -.5), D.head(20, 0, -.5)), ('jaw', 'head', D.head(5.5, 0, -2.6), D.head(18, 0, -4))]
T = J['tail']; BONES += [('tail%d' % (i + 1), 'tail%d' % i if i else 'pelvis', T[i], T[i + 1]) for i in range(4)]; CHAINS = dict(f=('scapula', 'upperarm', 'forearm', 'pastern', 'paw'), h=('thigh', 'shin', 'hock', 'hindpaw'))
for s, side in ((1, 'l'), (-1, 'r')):
    m = V(1, s, 1); BONES += [('ear_' + side, 'head', D.head(1.6, 3.4, 2.2) * m, D.head(1.6, 5.7, 6.0) * m), ('eartip_' + side, 'ear_' + side, D.head(1.6, 5.7, 6.0) * m, D.head(4.2, 7.9, 2.5) * m)]
    p = 'chest'
    for n, a, b in zip(CHAINS['f'], (J['scapula'], J['shoulder'] - (.5, .4, 0), J['elbow'], J['wrist'], J['fpast']), (J['shoulder'] - (.5, .4, 0), J['elbow'], J['wrist'], J['fpast'], J['fpaw'])): BONES.append((n + '_' + side, p, a * m, b * m)); p = n + '_' + side
    p = 'pelvis'
    for n, a, b in zip(CHAINS['h'], (J['hip'], J['knee'], J['hock'], J['hpast']), (J['knee'], J['hock'], J['hpast'], J['hpaw'])): BONES.append((n + '_' + side, p, a * m, b * m)); p = n + '_' + side
REST = {n: (h, t) for n, _, h, t in BONES}; PARENT = {n: p for n, p, _, _ in BONES}
def ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])          # plus: nose down
def rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def turn(a, b):
    """the smallest turn from direction a to b"""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c) if c > -.9999 else ry(180)
STAND = dict(x=0., z=0., y=0., pelvis=0., spine=0., chest=0., bend=0., neck1=16., neck2=6., head=-8., look=0., tilt=0., jaw=0., ears=0., tail=8., curl=0., wag=0., breath=0., scap=0.)
for k in ('fl', 'fr', 'hl', 'hr'): STAND.update({k + '_x': 0., k + '_z': 0., k + '_y': 0., k + '_a': 0., k + '_p': 0.})
def solve(p):
    """a pose in words of STAND -> for every bone its turn, place and size in the space of the skeleton (cm)"""
    O = {}; out = lambda n, R, h, s=(1, 1, 1): O.__setitem__(n, (R, h, s))
    def child(n, R): b = PARENT[n]; Rb, hb, _ = O[b]; h = hb + Rb @ (REST[n][0] - REST[b][0]); out(n, R, h)
    out('root', np.eye(3), V(0, 0, 0)); R = ry(p['pelvis']) @ rz(-p['bend']); out('pelvis', R, REST['pelvis'][0] + (p['x'], p['y'], p['z'])); R = R @ ry(p['spine']) @ rz(p['bend']); child('spine', R); Rs = R; R = R @ ry(p['chest']) @ rz(p['bend']); child('chest', R); child('ribs', Rs); b = 1 + p['breath']; O['ribs'] = (Rs, O['ribs'][1], (1, b, 1 + p['breath'] * .5))
    R = R @ rz(p['look'] * .3) @ ry(p['neck1']); child('neck1', R); R = R @ rz(p['look'] * .35) @ ry(p['neck2']); child('neck2', R); R = R @ rz(p['look'] * .35) @ rx(p['tilt']) @ ry(p['head']); child('head', R); child('jaw', R @ ry(p['jaw']))
    for s, side in ((1, 'l'), (-1, 'r')): E = R @ rz(s * p['ears'] * .8) @ ry(-p['ears']); child('ear_' + side, E); child('eartip_' + side, E @ ry(-p['ears'] * .3))
    R = O['pelvis'][0]
    for i in range(4): R = R @ rz(p['wag'] * (.5 + .25 * i)) @ ry(p['tail'] * (1. if i == 0 else .1) + p['curl']); child('tail%d' % (i + 1), R)
    for s, side in ((1, 'l'), (-1, 'r')):
        m = V(1, s, 1)
        for k, names, body in (('f', CHAINS['f'], 'chest'), ('h', CHAINS['h'], 'pelvis')):
            g = k + side; Rb = O[body][0]; past, paw = names[-2] + '_' + side, names[-1] + '_' + side; end = REST[paw][0] + (p[g + '_x'], s * p[g + '_y'], p[g + '_z']); up = ry(p[g + '_a']); ankle = end + up @ (REST[past][0] - REST[paw][0])
            if k == 'f': child(names[0] + '_' + side, Rb @ ry(p['scap'])); 
            a, b = names[-4] + '_' + side, names[-3] + '_' + side; child(a, Rb); h = O[a][1]; l1, l2 = [np.linalg.norm(REST[n][1] - REST[n][0]) for n in (a, b)]; d = ankle - h; L = np.linalg.norm(d); far = l1 + l2 - .05
            if L > far: ankle = h + d * far / L; d = ankle - h; L = far          # the leg is as long as it is; the paw then leaves the ground a little
            L = max(L, abs(l1 - l2) + .05); u = unit(d); c = (l1 * l1 + L * L - l2 * l2) / (2 * L * l1); hint = V(-1, 0, -1.) if k == 'f' else V(1, 0, .25); hint = unit(hint - u * (hint @ u)); mid = h + u * l1 * c + hint * l1 * math.sqrt(max(0, 1 - c * c))
            out(a, turn(REST[a][1] - REST[a][0], mid - h), h); out(b, turn(REST[b][1] - REST[b][0], ankle - mid), mid); out(past, up, ankle); out(paw, ry(p[g + '_p']), ankle + up @ (REST[paw][0] - REST[past][0]))
    return O
# --- the movements. Every one is a function of time in pictures
sn = lambda t, n, k=0.: math.sin(2 * math.pi * (t / n + k)); mixp = lambda a, b, w: {k: a[k] + (b[k] - a[k]) * w for k in a}; P = lambda **k: {**STAND, **k}; soft = lambda t, a, b: float(ease(t, a, b))
LIE = P(x=-1., z=-35.2, pelvis=-1., spine=2., chest=3., neck1=2., neck2=4., head=6., tail=44., curl=-1., scap=-16., **{k + v: q for k in ('fl', 'fr') for v, q in (('_x', 20.), ('_z', -.4), ('_y', .8), ('_a', -84.), ('_p', 0.))}, **{k + v: q for k in ('hl', 'hr') for v, q in (('_x', 25.), ('_z', -.2), ('_y', 6.5), ('_a', -80.), ('_p', 0.))})
LOW = P(x=-2.5, z=-3.5, pelvis=2., chest=5., neck1=33., neck2=14., head=-24., ears=38., tail=32., curl=6.)
FOOD = P(x=1.5, z=-2.5, pelvis=6., spine=4., chest=14., neck1=57., neck2=20., head=-38., ears=12., tail=12., fl_x=5., fr_x=-3., scap=-6.)
def idle(t): p = P(breath=.022 * sn(t, 45), z=-.25 + .2 * sn(t, 45), look=9 * sn(t, 180) + 4 * sn(t, 90, .2), head=-8 + 2 * sn(t, 90), wag=5 * sn(t, 90), ears=6 + 6 * sn(t, 180, .3)); return p
def growl(t): p = dict(LOW); p.update(breath=.03 * sn(t, 30), jaw=7 + 1.4 * sn(t, 5) + 1.5 * sn(t, 60), head=-24 + 1.2 * sn(t, 60) + .3 * sn(t, 4), look=2 * sn(t, 60)); return p
def bark(t):
    p = dict(LOW)
    for c in (8, 23): k = soft(t, c - 5, c) * (1 - soft(t, c + 2, c + 9)); p['jaw'] += 18 * k; p['head'] -= 13 * k; p['neck1'] -= 15 * k; p['x'] += 2.2 * k; p['z'] += 1.4 * k; p['breath'] -= .04 * k; p['ears'] -= 14 * k
    p['jaw'] += 5; return p
def wag(t): p = idle(t * 2); p.update(tail=44., curl=9., wag=26 * sn(t, 15), bend=2.4 * sn(t, 15, .1), ears=22., neck1=24., head=-14., look=6 * sn(t, 90), jaw=5 + sn(t, 15)); return p
STRIDE, DUTY, STEP = 27., .66, 30
def walk(t):
    p = P(z=-1.3 + .5 * sn(t, STEP / 2), neck1=27 + 1.6 * sn(t, STEP / 2, .2), neck2=8., head=-16., bend=2.2 * sn(t, STEP), wag=7 * sn(t, STEP, .25), y=.5 * sn(t, STEP, .1), breath=.015 * sn(t, STEP), pelvis=.8 * sn(t, STEP / 2, .3), tail=18.)
    for g, ph in (('hl', 0.), ('fl', .22), ('hr', .5), ('fr', .72)):
        u = (t / STEP + ph) % 1; fr = g[0] == 'f'
        if u < DUTY: w = u / DUTY; p[g + '_x'] = STRIDE * (.5 - w); late = soft(w, .7, 1); p[g + '_a'] = -6 + 12 * w + 20 * late; p[g + '_z'] = .9 * late; p[g + '_p'] = 22 * late
        else: w = (u - DUTY) / (1 - DUTY); s = w * w * (3 - 2 * w); p[g + '_x'] = STRIDE * (s - .5); q = math.sin(math.pi * w); p[g + '_z'] = 5.5 * q + .9 * (1 - soft(w, 0, .4)); p[g + '_a'] = 26 + (-32) * soft(w, .1, 1) + (42 if fr else 14) * q; p[g + '_p'] = 22 * (1 - soft(w, .3, 1)) + 34 * q
        p[g + '_x'] += 1 if fr else -1
    return p
def eat(t): p = dict(FOOD); k = max(0, sn(t, 15)); p.update(jaw=2 + 7 * k, head=-38 + 3 * sn(t, 15, .4) + 2 * sn(t, 60), look=4 * sn(t, 60), breath=.02 * sn(t, 30), wag=6 * sn(t, 30)); return p
def lie(t): p = dict(LIE); p.update(breath=.028 * sn(t, 60), look=14 * sn(t, 180) + 3 * sn(t, 60), head=6 + 2.5 * sn(t, 90), ears=8 + 8 * sn(t, 180, .3)); return p
def sleep(t): p = dict(LIE); p.update(neck1=38., neck2=10., head=-37., chest=4., breath=.03 * sn(t, 90), ears=4., curl=-3.); return p
def down(t):
    """first the hind end, then the elbows"""
    a, b = soft(t, 0, 34), soft(t, 14, 48); p = mixp(STAND, LIE, b)
    for k in LIE:
        if k[0] == 'h' and k[1] in 'lr' and k[2:3] == '_': p[k] = STAND[k] + (LIE[k] - STAND[k]) * a
    p['pelvis'] = STAND['pelvis'] + (LIE['pelvis']) * b - 24 * (a - b); p['z'] = LIE['z'] * (.88 * a + .12 * b); p['neck1'] += 12 * math.sin(math.pi * min(t / 48, 1)); return p
def up(t): return down(56 - t * 56 / 44)
def lower(t): return mixp(idle(0), growl(0), soft(t, 0, 20))
MOVES = dict(idle=(idle, 180), growl=(growl, 60), bark=(bark, 34), wag=(wag, 90), walk=(walk, STEP), eat=(eat, 60), lie_down=(down, 56), lie=(lie, 180), sleep=(sleep, 90), get_up=(up, 44), idle_to_growl=(lower, 22))
if __name__ == '__main__':
    W = os.path.abspath(sys.argv[1]); F = lambda n: os.path.join(W, n); bpy.ops.wm.open_mainfile(filepath=F('dog_body.blend')); S = bpy.context.scene; S.render.fps = FPS; S.unit_settings.scale_length = 1
    arm = bpy.data.armatures.new('dog'); A = bpy.data.objects.new('dog', arm); S.collection.objects.link(A); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t in BONES: b = arm.edit_bones.new(n); b.head, b.tail = h / 100, t / 100; b.parent = arm.edit_bones.get(p) if p else None; b.use_deform = n != 'root'
    bpy.ops.object.mode_set(mode='OBJECT'); body, hair, el, er = [bpy.data.objects[n] for n in ('dog_body', 'dog_hair', 'dog_eye_l', 'dog_eye_r')]
    names = [b[0] for b in BONES]; ix = {n: i for i, n in enumerate(names)}; X = np.array([v.co for v in body.data.vertices]) * 100; h, y, u = D.local(np.c_[X[:, 0], np.abs(X[:, 1]), X[:, 2]]); face = (h > 3) & (X[:, 2] > 56); ears = D.EAR.query(np.c_[X[:, 0], np.abs(X[:, 1]), X[:, 2]])[0] < .5
    # every point belongs to the bones whose flesh is nearest; the edges are softened further down
    flesh = dict(scapula=1.2, upperarm=2.3, forearm=1.5, pastern=1.2, paw=1.5, thigh=5.0, shin=1.8, hock=1.2, hindpaw=1.5, ear=0., eartip=0.); far = np.full((len(X), len(names)), 99.)
    for n in names:
        base = n.split('_')[0]; p, q = REST[n]
        if n[:4] == 'tail': far[:, ix[n]] = D.cone(X, p, q, 1.2, 1.) + 9 * (X[:, 0] > -44)
        elif base in flesh: far[:, ix[n]] = D.cone(X, p, q, flesh[base], flesh[base]) + 99 * (ears != (base in ('ear', 'eartip')))
        elif n in ('pelvis', 'spine', 'chest'): p, q = p * (1, 1, 0) + (0, 0, 44.5), q * (1, 1, 0) + (0, 0, 44.5); far[:, ix[n]] = D.cone(X, p + (0 if n != 'pelvis' else -4, 0, 0), q + (0 if n != 'chest' else 10, 0, 0), 5.6, 5.6)
    w = np.exp(-((far - far.min(1)[:, None]) / 1.0) ** 2); w[far > 60] = 0; w /= np.maximum(w.sum(1), 1e-9)[:, None]
    # a leg never carries the belly, the throat goes with the neck, the skull is stiff, the jaw is all under the lips
    x, z = X[:, 0], X[:, 2]; trunk = np.zeros_like(w)
    for n, c, wd in (('pelvis', -36, 9), ('spine', -21, 9), ('chest', -6, 9)): trunk[:, ix[n]] = np.exp(-((x - c) / wd) ** 2) + 1e-6
    trunk /= trunk.sum(1)[:, None]
    for side in 'lr':
        for n, ok in (('thigh', ease(-x, 25.5, 31)), ('shin', ease(-x, 25.5, 29) * ease(-z, -39, -34)), ('hock', z < 24), ('hindpaw', z < 9), ('scapula', ease(x, -10, -5)), ('upperarm', ease(x, -9, -5) * ease(-z, -44, -39)), ('forearm', ease(-z, -34, -30)), ('pastern', z < 17), ('paw', z < 8)): w[:, ix[n + '_' + side]] *= ok * (X[:, 1] * (1 if side == 'l' else -1) > -.3)
    lost = np.clip(1 - w.sum(1), 0, 1); w += trunk * lost[:, None]; ax = (x - 1) * .70 + (z - 46) * .71; nk = ease(ax, -1, 15) * (z > 42) * (x > -4); n2 = ease(ax, 8, 20); w *= 1 - nk[:, None]; w[:, ix['neck1']] += nk * (1 - n2); w[:, ix['neck2']] += nk * n2
    E = np.array([e.vertices for e in body.data.edges]); deg = np.bincount(E.ravel(), minlength=len(X))[:, None]
    for _ in range(20): q = np.zeros_like(w); np.add.at(q, E[:, 0], w[E[:, 1]]); np.add.at(q, E[:, 1], w[E[:, 0]]); w = np.where((ears | (z < 9))[:, None], w, .4 * w + .6 * q / np.maximum(deg, 1))
    sk = ease(h, .5, 4.5) * (z > 56) * ~ears; w *= 1 - sk[:, None]; w[:, ix['head']] += sk; jw = ease(h, 5.5, 11.2) * (u < D.mouth_u(h) - .02) * face * ~ears; w[:, ix['head']] *= 1 - jw; w[:, ix['jaw']] = np.where(face, jw, 0)
    none = w.sum(1) < .01; print('points without a bone', int(none.sum())); r = ease(-X[:, 0], 3, 8) * (1 - ease(-X[:, 0], 20, 27)) * ease(-X[:, 2], -51, -45) * (np.abs(X[:, 1]) > 1); tk = w[:, ix['chest']] + w[:, ix['spine']]; w[:, ix['ribs']] = r * tk; w[:, ix['chest']] *= 1 - r; w[:, ix['spine']] *= 1 - r
    w[np.argsort(np.argsort(-w, 1), 1) > 3] = 0; w[w < .01] = 0; w /= w.sum(1)[:, None]
    def give(o, w):
        o.vertex_groups.clear()
        for i, n in enumerate(names):
            g = o.vertex_groups.new(name=n)
            for val in np.unique(np.round(w[:, i], 3)):
                if val > 0: g.add(np.flatnonzero(np.round(w[:, i], 3) == val).tolist(), float(val), 'REPLACE')
        if not any(m.type == 'ARMATURE' for m in o.modifiers): o.modifiers.new('Armature', 'ARMATURE').object = A; o.parent = A
    give(body, w); Y = np.array([v.co for v in hair.data.vertices]).reshape(-1, 6, 3)[:, :2].mean(1) * 100; give(hair, np.repeat(w[cKDTree(X).query(Y)[1]], 6, 0))
    for o in (el, er): q = np.zeros((len(o.data.vertices), len(names))); q[:, ix['head']] = 1; give(o, q)
    mouth = [o for o in S.objects if o.name.startswith('mouth_')]
    for o in mouth: q = np.zeros((len(o.data.vertices), len(names))); q[:, ix[o.name.split('_')[1]]] = 1; give(o, q)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [body, hair, el, er] + mouth]; bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); body.name = 'SK_Dog'; print('triangles', sum(len(p.vertices) - 2 for p in body.data.polygons))
    # --- movements
    RB = {b.name: np.array(b.matrix_local) for b in arm.bones}; A.animation_data_create()
    for b in A.pose.bones: b.rotation_mode = 'QUATERNION'
    for name, (fn, n) in MOVES.items():
        act = bpy.data.actions.new('Dog_' + name); A.animation_data.action = act; last = {}; worst = 0
        for t in range(n + 1):
            O = solve(fn(t)); M = {}
            for b, (R, hd, sc) in O.items(): m = np.eye(4); m[:3, :3] = R @ RB[b][:3, :3]; m[:3, 3] = hd / 100; M[b] = m
            for b in names:
                q = PARENT[b]; base = M[q] @ np.linalg.inv(RB[q]) @ RB[b] if q else RB[b]; loc = Matrix(np.linalg.inv(base) @ M[b]); pb = A.pose.bones[b]; l, rot, _ = loc.decompose()
                if b in last and rot.dot(last[b]) < 0: rot.negate()
                last[b] = rot.copy(); pb.location, pb.rotation_quaternion = l, rot; pb.keyframe_insert('rotation_quaternion', frame=t); (b in ('pelvis',) or l.length > 1e-5) and pb.keyframe_insert('location', frame=t)
                if b == 'ribs': c = RB[b][:3, :3]; pb.scale = [1 + (O[b][2][int(np.argmax(np.abs(c[:, i])))] - 1) for i in range(3)]; pb.keyframe_insert('scale', frame=t)
            if name == 'walk' or 'lie' in name: worst = min(worst, min(O[x][1][2] for x in O if x != 'root'))
        act.use_fake_user = True; tr = A.animation_data.nla_tracks.new(); tr.name = act.name; st = tr.strips.new(act.name, 0, act); tr.mute = True; print(name, n, 'lowest joint %.1f' % worst)
    A.animation_data.action = None; bpy.ops.wm.save_as_mainfile(filepath=F('dog.blend'))
    for tr in A.animation_data.nla_tracks: tr.mute = False
    bpy.ops.object.select_all(action='DESELECT'); A.select_set(True); body.select_set(True); bpy.context.view_layer.objects.active = A
    bpy.ops.export_scene.fbx(filepath=F('dog.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False, bake_anim_simplify_factor=.2, mesh_smooth_type='FACE', use_tspace=False, colors_type='SRGB', path_mode='STRIP'); print('fbx MB', round(os.path.getsize(F('dog.fbx')) / 1e6, 1)); print('walk: %.0f cm a second' % (STRIDE / DUTY / STEP * FPS))
