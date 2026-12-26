"""The conifers of the forest ending, grown by tools/vehicles/snow_trees.py with other measures.
python3 pines.py deep|spring         builds the twigs, the trees and their far pictures, and exports a folder for import_vehicle.py
  deep     SM_Deep_Old1, _Old2, _Lean, _Mid, _Thin: tall trees of an old wood, bare trunks below, snow above
  spring   SM_Spring_Old1, _Old2, _Mid, _Thin, _Young: the same wood without snow, green
Needs T_Conifer_D/N of needles.py in ~/vehicle-work for `deep`. The clearing (forest.py) says where they stand."""
import os, sys, shutil, json
SET = sys.argv[1] if len(sys.argv) > 1 and __name__ == '__main__' else os.environ.get('PINES', 'deep'); HOME = os.path.expanduser('~/vehicle-work/'); os.environ['VEHICLE_WORK'] = HOME + SET
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vehicles'))
import snow_trees as T, numpy as np
OLD1, OLD2 = dict(h=23.5, w=4.5, r=.33, n=54, k=7, low=5.5, sag=.60, lean=.35, bare=.10), dict(h=20.5, w=4.0, r=.28, n=44, k=7, low=7.0, sag=.50, lean=.55, bare=.16)
MID, THIN = dict(h=16.5, w=3.5, r=.21, n=44, k=7, low=2.2, sag=.62, lean=.30, bare=.06), dict(h=18.0, w=2.3, r=.17, n=44, k=6, low=5.0, sag=.80, lean=.60, bare=.14)
TREES = {'deep': {'SM_Deep_Old1': dict(OLD1, snow=.72, seed=11), 'SM_Deep_Old2': dict(OLD2, snow=.60, seed=12), 'SM_Deep_Lean': dict(OLD2, h=18.5, low=8.0, lean=2.2, snow=.45, bare=.35, seed=13), 'SM_Deep_Mid': dict(MID, snow=.80, seed=14), 'SM_Deep_Thin': dict(THIN, snow=.66, seed=15)},
         'spring': {'SM_Spring_Old1': dict(OLD1, snow=.45, sag=.42, seed=11), 'SM_Spring_Old2': dict(OLD2, snow=.45, sag=.34, seed=12), 'SM_Spring_Mid': dict(MID, snow=.5, sag=.40, seed=14), 'SM_Spring_Thin': dict(THIN, snow=.45, sag=.55, seed=15), 'SM_Spring_Young': dict(h=4.4, w=1.45, r=.06, n=16, k=5, low=.12, sag=.30, snow=.5, lean=.10, bare=.0, seed=4)}}
T.TREES, T.CELL = {k: dict(v, sides=(16, 6), roots=.30 if v['h'] > 9 else .2) for k, v in TREES[SET].items()}, (9.0, 25.0)


def green():
    """the sheet of needles.py without snow, the new shoots at the ends lighter"""
    import needles as Q; from PIL import Image; from scipy import ndimage as ndi
    D, N = np.zeros((2048, 2048, 4), np.float32), np.zeros((2048, 2048, 3), np.float32); N[..., 2] = 1
    for y, o, side in ((1536, Q.branch(3), False), (1024, Q.branch(5), False), (512, Q.branch(8, .85, .38), False), (0, Q.hanging(4), True)):
        A = o['col'][..., 3]; a = np.clip(A, 0, 1); c = o['col'][..., :3] / np.maximum(A, 1e-3)[..., None]; n = o['nor'][..., :3] / np.maximum(A, 1e-3)[..., None]; n = np.stack([n[..., 0], n[..., 2], -n[..., 1]], -1) if side else n; n[n[..., 2] < 0] *= -1
        rim = np.clip(1.25 - ndi.gaussian_filter(a, 11) * 1.5, 0, 1)[..., None]; c = c * np.array((1.25, 1.35, .95)) * (1 - .55 * rim) + np.array((.105, .165, .032)) * .55 * rim * (c.mean(-1, keepdims=True) / (c.mean() + 1e-6)).clip(.5, 1.6); n = n * .8 + np.array((0, 0, .55)); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        i = ndi.distance_transform_edt(a < .35, return_distances=False, return_indices=True); D[y:y + 512, :1536, :3] = c[i[0], i[1]]; D[y:y + 512, :1536, 3] = a; N[y:y + 512, :1536] = np.where((a < .02)[..., None], np.array((0, 0, 1.)), n)
    c, a, n = Q.bark(512, 2048, 2); s = np.clip((c.mean(-1) - .16) / .2, 0, 1)[..., None]; D[:, 1536:, :3] = c * (1 - s) + np.array((.070, .082, .026)) * s * (1 + .35 * Q.fractal(s.shape[:2], 5, 77) + .25 * Q.fractal(s.shape[:2], 1.6, 78)).clip(.3, 2)[..., None]; D[:, 1536:, 3] = 1; N[:, 1536:] = n        # moss where the snow was
    lin = np.clip(D[..., :3], 0, 1); srgb = np.where(lin < .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055); put = lambda x, k: Image.fromarray((x[::-1] * 255 + .5).astype(np.uint8)).save(T.WORK + 'T_Conifer_%s.png' % k)
    put(np.dstack([srgb, np.clip(D[..., 3], 0, 1)]), 'D'); put(N * .5 + .5, 'N')


if __name__ == '__main__':
    import bpy
    if SET == 'spring': green()
    else: [shutil.copy(HOME + 'T_Conifer_%s.png' % k, T.WORK) for k in 'DN']
    T.far(); T.reset(); out = T.WORK + 'out/pines_%s/' % SET; os.makedirs(out, exist_ok=True)
    for o in [f for n in T.TREES for f in (T.tree(n), T.tree(n, 1), T.card(n))]:
        print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'tris'); o.data.transform(T.Matrix.Scale(100, 4)); bpy.context.scene.unit_settings.scale_length = .01; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=out + o.name + '.fbx', use_selection=True, object_types={'MESH'}, axis_forward='Y', axis_up='Z', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, use_triangles=True, colors_type='SRGB')
    [shutil.copy(T.WORK + 'T_%s_%s.png' % (k, c), out) for k in ('Conifer', 'ConiferFar') for c in 'DN']; json.dump({'folder': '/Game/Landscape/Pines' + SET.title(), 'trees': list(T.TREES), 'pictures': ['Conifer', 'ConiferFar'], 'sizes': [1, .50, .15]}, open(out + 'tree.json', 'w'), indent=1)
