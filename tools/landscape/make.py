"""Builds the pieces: python3 make.py [part of a name...]        python3 make.py export writes FBX, the pictures and land.json to out/landscape/"""
import sys, pickle, importlib, glob, json, shutil
from multiprocessing import Pool
from land import *
FILES = [f for f in ('rocks', 'trees', 'rails', 'poles', 'bridge', 'track', 'ice', 'snowworks', 'forest', 'city', 'train') if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), f + '.py'))]


def one(a): f, n = a; p = importlib.import_module(f).BUILD[n](n); p.name = n; os.makedirs(WORK + 'p', exist_ok=True); pickle.dump(p, open(WORK + 'p/' + n + '.pkl', 'wb')); V = np.concatenate(p.V); return '%-22s %6d tris  %s  %s' % (n, p.tris(), np.round(np.ptp(V, axis=0), 2), sorted(set(p.M)))


def pack(names):
    """one Unreal-sized FBX per piece, centimetres"""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01; out = []
    for n in names:
        p = pickle.load(open(WORK + 'p/' + n + '.pkl', 'rb')); o = _bare(p); o.data.transform(__import__('mathutils').Matrix.Scale(100, 4)); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=OUT + n + '.fbx', use_selection=True, object_types={'MESH'}, axis_forward='Y', axis_up='Z', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, use_triangles=True, colors_type='SRGB', bake_anim=False); bpy.data.objects.remove(o); V = np.concatenate(p.V) * 100; out.append((n, dict(tris=p.tris(), min=[round(float(v)) for v in V.min(0)], max=[round(float(v)) for v in V.max(0)], slots=sorted(set(p.M)))))
    return out


def _bare(p):
    import bpy, land
    land.material = lambda m: bpy.data.materials.get('Land_' + m) or bpy.data.materials.new('Land_' + m); return p.mesh()


if __name__ == '__main__':
    J = [(f, n) for f in FILES for n in importlib.import_module(f).BUILD]
    if sys.argv[1:2] == ['export']:
        shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); N = [n for _, n in J]
        with Pool(4) as Q: D = dict(x for r in Q.imap_unordered(pack, [N[i::12] for i in range(12)]) for x in r)
        S = sorted({m for d in D.values() for m in d['slots']} | {'snow', 'ice', 'rust'}); P = sorted({BASE.get(s, s) for s in S} | {SECOND[s] for s in S if s in SECOND}); [shutil.copy(WORK + 'T_Land_%s_%s.jpg' % (s, k), OUT) for s in P if s != 'lamp' for k in 'DNM']
        json.dump({'folder': '/Game/Landscape', 'surfaces': S, 'pictures': P, 'base': BASE, 'second': SECOND, 'pieces': {n: D[n] for n in N}}, open(OUT + 'land.json', 'w'), indent=1); print(len(D), 'pieces', sum(d['tris'] for d in D.values()), 'triangles'); raise SystemExit
    J = [(f, n) for f, n in J if len(sys.argv) < 2 or any(a in n for a in sys.argv[1:])]
    with Pool(4) as P: [print(s, flush=True) for s in P.imap_unordered(one, J, 1)]
