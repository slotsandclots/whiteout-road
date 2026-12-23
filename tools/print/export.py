"""Everything Unreal needs, into <work>/export/print: models as FBX, light textures and print.json. python3 export.py
Colour is a JPG and the torn edge a small mask of its own: in the game that takes half the memory of one picture with alpha. All sizes are powers of two, so that Unreal can use smaller copies far away."""
import bpy, bmesh, cv2, json, math, os, shutil, sys, numpy as np, concurrent.futures as cf
from mathutils import Matrix
from press import WORK
from pieces import PIECES
import models as M
OUT = WORK + 'export/print/'; TEX = WORK + 'tex/'
PANEL = ('sheet', 'steel', 'wood')
def two(v): return 2 ** max(5, math.ceil(math.log2(v) - .55))      # the next power of two, or the one before if it is close
def sizes(p):
    w, h = p['size']; L = 2048 if p['px'] >= 1536 and p['kind'] != 'sign' else 1024 if p['px'] >= 1024 else p['px'] if p['px'] in (512, 1024) else 1024; k = L / max(w, h); return (L, two(h * k)) if w >= h else (two(w * k), L)
def textures(p):
    f = TEX + 'T_%s_' % p['id']; o = OUT + 'T_Print_%s_' % p['id']; W, H = sizes(p); D = cv2.imread(f + 'D.png', cv2.IMREAD_UNCHANGED); a = D[..., 3]; D = D[..., :3]; panel = p.get('stock', 'bond') in PANEL; used = {}
    fit = lambda im, k: cv2.resize(im, (max(32, W // k), max(32, H // k)), interpolation=cv2.INTER_AREA if im.shape[1] > W // k else cv2.INTER_CUBIC)
    def save(k, im, q=None): n = o + k + ('.png' if q is None else '.jpg'); cv2.imwrite(n, im, [] if q is None else [cv2.IMWRITE_JPEG_QUALITY, q]); used[k] = [im.shape[1], im.shape[0]]
    if a.min() < 250:      # the colour goes on beyond the edge, otherwise a dark rim shows
        _, near = cv2.distanceTransformWithLabels((a < 200).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(a >= 200); at = np.zeros((near.max() + 1, 2), int); at[near[ys, xs]] = np.stack([ys, xs], 1); D = np.where((a < 200)[..., None], D[at[near, 0], at[near, 1]], D) if p.get('stock', 'bond') != 'decal' else D; save('M', fit(a, 2 if p.get('stock', 'bond') != 'decal' else 1))
    save('D', fit(D, 1), 90)
    if p.get('stock', 'bond') != 'decal': save('N', fit(cv2.imread(f + 'N.png'), 4 if max(sizes(p)) > 1024 else 2), 92)
    if panel: save('ORM', fit(cv2.imread(f + 'ORM.png'), 4), 90)
    return p['id'], used
def model(p):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene.unit_settings; S.system = 'METRIC'; S.scale_length = .01; o = M.build(p); me = o.data; me.transform(Matrix.Scale(100, 4)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); n = len(bm.faces); V = [(v.co.x, -v.co.y, v.co.z) for v in bm.verts]; bm.free()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + 'SM_Print_%s.fbx' % p['id'], use_selection=True, object_types={'MESH'}, axis_forward='Y', axis_up='Z', bake_space_transform=True, mesh_smooth_type='FACE', use_tspace=False, bake_anim=False)
    return {'min': [round(min(v[i] for v in V), 1) for i in range(3)], 'max': [round(max(v[i] for v in V), 1) for i in range(3)], 'slots': [m.name for m in me.materials], 'triangles': n, 'kind': p['kind']}
if __name__ == '__main__':
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    with cf.ProcessPoolExecutor(3) as ex: made = dict(ex.map(textures, PIECES))
    from age import STOCK
    surf, models = {}, {}
    for p in PIECES:
        models['Print_' + p['id']] = model(p); t = made[p['id']]; c = STOCK.get(p.get('stock', 'bond')); surf[p['id']] = {'textures': sorted(t), 'rough': .55 if p.get('gloss') else .88, 'back': [round((v / 255 * .88) ** 2.2, 4) for v in c] if c else None}
    for n, k in M.PLAIN.items(): surf[n] = {'plain': k['plain'], 'rough': k.get('rough', .6), 'metal': k.get('metal', 0)}
    json.dump({'folder': '/Game/Own/Print', 'models': models, 'surfaces': surf}, open(OUT + 'print.json', 'w'), indent=1); px = {'D': .667, 'M': .667, 'N': 1.333, 'ORM': .667}
    print(len(models), 'models,', sum(m['triangles'] for m in models.values()), 'triangles, most', max((m['triangles'], n) for n, m in models.items()), '|', round(sum(os.path.getsize(OUT + f) for f in os.listdir(OUT)) / 1e6, 1), 'MB of files,', round(sum(w * h * px[k] for t in made.values() for k, (w, h) in t.items()) / 1e6, 1), 'MB of textures in the game')
