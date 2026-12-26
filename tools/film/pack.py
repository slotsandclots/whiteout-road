"""Gets one person ready for film.py: every piece they wear, the face and the hands, with bone weights, in one .blend and one .npz.
CHARACTER=mara CHARACTER_WORK=... python3 pack.py out-folder [bare]

The files hold Epic's MetaHuman faces and bodies: they stay out of git and are never published."""
import sys, os
OUT_DIR = os.path.abspath(sys.argv[1]); BARE = len(sys.argv) > 2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'characters'))
from walt import *
import re


def four(w):
    """the four strongest bones of every point"""
    i = np.argsort(-w, 1)[:, :4]; v = np.take_along_axis(w, i, 1); return i.astype(np.int16), (v / v.sum(1, keepdims=True).clip(1e-6)).astype(np.float32)


reset(); save = {}
s = np.cumsum(D['sizes'])
sleeves = WHO == 'walt'
if sleeves:
    S_ = np.load(WORK + 'shirt.npz'); V2 = V.copy(); V2[:9181] = S_['P']; o = obj('shirt', V2, shirt_faces()); o.data.materials.append(plaid())
tt = T[((T >= s[1]) & (T < s[2])).all(1)]; o = obj('hands', V, tt); o.data.materials.append(skinmat())
face, L = add_face(None)
with bpy.data.libraries.load(WORK + 'face1.blend') as (a, b): b.objects = [x for x in a.objects if x == 'root' or 'LOD0' in x]
arm = next(x for x in b.objects if x.type == 'ARMATURE'); names = [g.name for g in face.vertex_groups]; me = face.data
# how much of each point goes with the jaw and with the upper lids
jaw = set(); lid = {'L': [], 'R': []}
def under(bone): return {bone.name} | {n for c in bone.children for n in under(c)}
for r in ('FACIAL_C_Jaw', 'FACIAL_C_MouthLower', 'FACIAL_C_LowerLipRotation', 'FACIAL_C_Chin', 'FACIAL_C_TongueLower1', 'FACIAL_C_TeethLower'):
    if r in arm.data.bones: jaw |= under(arm.data.bones[r])
wj = np.zeros(len(me.vertices), np.float32); wl = np.zeros((2, len(me.vertices)), np.float32); wb = np.zeros((2, len(me.vertices)), np.float32)
kind = [(n in jaw, (0 if '_L_' in n else 1) if 'EyelidUpper' in n and 'Furrow' not in n else -1, (0 if '_L_' in n else 1) if 'EyelidLower' in n else -1) for n in names]
for v in me.vertices:
    for g in v.groups:
        j, u, l = kind[g.group]
        if j: wj[v.index] += g.weight
        if u >= 0: wl[u, v.index] += g.weight
        if l >= 0: wb[l, v.index] += g.weight
eyes = [L[np.unique([v for p in me.polygons if p.material_index == i for v in p.vertices])] for i, m in enumerate(me.materials) if m.name.startswith('eyeP')]
save.update(jaw=wj, lid=wl, lidlow=wb, eye=np.array([(q.max(0) + q.min(0)) / 2 for q in eyes]), eye_v=np.unique([v for p in me.polygons if me.materials[p.material_index].name.startswith('eyeP') for v in p.vertices]))
face.name = 'face'
for p in ('jacket', 'jackettrim', 'pants', 'boots', 'hat', 'belt', 'pack'):
    if not os.path.exists(WORK + 'part_%s.npz' % p) or (p == 'boots' and BARE): continue
    part(p); save['wi_' + p], save['ww_' + p] = four(np.load(WORK + 'part_%s.npz' % p)['W'])
if 'shirt' in bpy.data.objects: save['wi_shirt'], save['ww_shirt'] = four(smooth_weights(V, 12, .02))
save['wi_hands'], save['ww_hands'] = four(smooth_weights(V, 12, .02)); save['wi_face'], save['ww_face'] = four(smooth_weights(L, 12, .02))
for o in list(bpy.data.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o); continue
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.modifiers.clear(); o.name = WHO + '_' + o.name
bpy.ops.file.pack_all()
np.savez(OUT_DIR + '/%s.npz' % WHO, bones=np.array(BN), B=B, parent=np.array(PAR), **save)
bpy.data.libraries.write(OUT_DIR + '/%s.blend' % WHO, {o for o in bpy.data.objects}, compress=False)
print(WHO, [o.name for o in bpy.data.objects], 'jaw', wj.max(), 'lid', wl.max(1), 'eyes', save['eye'].round(3).tolist())
