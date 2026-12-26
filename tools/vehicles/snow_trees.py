"""Five snow-covered conifers, each in three weights. The wind blows towards +X: the snow is plastered on the -X side, the branches trail to +X.
python3 snow_trees.py               builds them (needs needles.py to have run) and says how heavy they are
python3 snow_trees.py far           takes the pictures of them that the third weight is made of
python3 snow_trees.py day|night v.. pictures: row, big, slim, young, dead, near, far, cards, wood
python3 snow_trees.py export        FBX (one file per weight), textures and tree.json to out/snow_trees/

Vertex colour: red = how loose (0 trunk, 1 tips), green = a random number per branch, blue = how much light gets in there.
"""
import sys, json, shutil
from kit import *
UVS = {'A': (.75, 1), 'B': (.50, .75), 'C': (.25, .50), 'H': (0, .25)}        # rows of the sheet
TREES = {   # height, half width, trunk radius, whorls, branches in a whorl, lowest branch, how far they hang, how much snow, lean, bareness
    'SM_Pine_A':     dict(h=14.5, w=3.0, r=.20, n=33, k=6, low=.9, sag=.62, snow=.80, lean=.25, bare=.03, seed=1),
    'SM_Pine_B':     dict(h=11.5, w=2.75, r=.17, n=26, k=6, low=.5, sag=.45, snow=.55, lean=.35, bare=.08, seed=2),
    'SM_Pine_Slim':  dict(h=13.0, w=1.5, r=.14, n=34, k=5, low=.7, sag=.95, snow=.85, lean=.30, bare=.02, seed=3),
    'SM_Pine_Young': dict(h=4.2,  w=1.35, r=.06, n=15, k=5, low=.12, sag=.55, snow=.90, lean=.14, bare=.0, seed=4),
    'SM_Pine_Dead':  dict(h=12.0, w=2.1, r=.17, n=20, k=4, low=1.6, sag=.30, snow=.35, lean=.55, bare=.45, seed=5)}


class Skin:
    def __init__(s): s.v, s.f, s.uv, s.c, s.n = [], [], [], [], []

    def grid(s, P, U, C, N):
        """rows of points become a sheet"""
        k = len(s.v); a, b = len(P), len(P[0])
        for i in range(a):
            for j in range(b): s.v.append(P[i][j]); s.uv.append(U[i][j]); s.c.append(C[i][j]); s.n.append(N[i][j].normalized())
        for i in range(a - 1):
            for j in range(b - 1):
                f = (k + i * b + j, k + (i + 1) * b + j, k + (i + 1) * b + j + 1, k + i * b + j + 1)
                s.f.append(f if (s.v[f[2]] - s.v[f[0]]).cross(s.v[f[3]] - s.v[f[1]]).dot(s.n[f[0]] + s.n[f[2]]) > 0 else f[::-1])        # the front is where the normal points


def tree(name, lod=0):
    """The same random numbers in every weight, so a far tree keeps the outline of the near one."""
    T = TREES[name]; R = np.random.default_rng(T['seed']); S = Skin(); h = T['h']
    def axis(z): t = max(0, z) / h; return Vector((T['lean'] * t * t + .05 * math.sin(z * .9 + T['seed']) * min(1, t * 4), .06 * math.sin(z * .7 + 2 * T['seed']) * min(1, t * 4), z))
    def rad(z): t = max(0, z) / h; return T['r'] * ((1 - t) ** .85 + .02) * (1 + .55 * math.exp(-max(0, z) / .25))
    # trunk: the snowy strip of the bark sits on -X
    m = T.get('sides', (9, 6))[lod]; rows = np.concatenate([[-.5, 0, .15, .4] if 'roots' not in T else [-.6, -.25, -.08, .06, .2, .42], np.linspace(.9, h, (12, 6)[lod])]); P, U, C, N = [], [], [], []
    for z in rows:
        a = [math.pi + 2 * math.pi * (j / m - .14) for j in range(m + 1)]; c = axis(z); r = rad(z); toe = lambda q: 1 + T.get('roots', 0) * math.exp(-max(0, z + .1) / .28) * (max(0, math.cos(2.5 * q + T['seed'])) ** 3 * 1.5 + .3 * math.sin(3 * q + T['seed']))        # roots that run into the ground
        P.append([c + Vector((math.cos(q), math.sin(q), 0)) * r * toe(q) for q in a]); N.append([Vector((math.cos(q), math.sin(q), .1)) for q in a]); U.append([(.75 + .25 * j / m, z / 4) for j in range(m + 1)]); C.append([(0, .5, .55)] * (m + 1))
    S.grid(P, U, C, N)
    for i in range(T['n']):
        t = i / (T['n'] - 1); z0 = T['low'] + (h - T['low'] - .12) * t ** .93; off = R.uniform(0, 7)
        for j in range(T['k'] if t < .93 else 4):
            az = off + 2 * math.pi * (j + R.uniform(-.22, .22)) / T['k']; z = z0 + R.uniform(-.5, .5) * (h - T['low']) / T['n'] * (1 - .6 * t); q = [R.random() for _ in range(9)]; lee = math.cos(az); gone = q[0] < T['bare'] * (1.25 - .5 * lee)
            prof = (1 - t) ** .74 * min(1, .74 + 1.6 * t); L = (T['w'] * prof + .16) * (.60 + .52 * q[1]) * (1 + .13 * lee)
            if gone: L *= .30 + .5 * q[2]
            if lod == 1 and (i * 7 + j * 3) % 5 < 2: continue
            wide = L * (.46, .66)[lod] * (.85 + .4 * q[3]) + .16; load = T['snow'] * (1.18 - .38 * lee) + (q[4] - .5) * .5
            row = 'C' if gone or load < .30 else 'B' if load < .66 else 'A'; flip = q[5] < .5; ph = q[6]
            rise = .42 * t + .10 - .05 * load + (q[8] - .5) * .22; sag = T['sag'] * (.55 + .6 * min(1.2, load)) * (1 - .45 * t); d = Vector((math.cos(az), math.sin(az), 0)); sd = Vector((-d.y, d.x, 0)); p0 = axis(z)
            n, W = (5, 3)[lod], 3
            def along(u): return p0 + d * (L * u * (1 - .10 * sag * u)) + Vector((0, 0, L * (rise * u - sag * u * u + .10 * u ** 4))) + Vector((.05 * L * u * u, 0, 0))
            P, U, C, N = [], [], [], []; v0, v1 = UVS[row]
            for a in range(n + 1):
                u = a / n; c = along(u); P.append([]); U.append([]); C.append([]); N.append([])
                for b in range(W):
                    s = 2 * b / (W - 1) - 1; arch = -abs(s) * wide * (.27 + .17 * load) * math.sin(math.pi * min(1, .12 + u))
                    P[-1].append(c + sd * (s * wide * .5 * (1 - .12 * u)) + Vector((0, 0, arch + .02))); U[-1].append((.002 + .745 * (.02 + .90 * u), v0 + (v1 - v0) * (.5 + (-s if flip else s) * .47)))
                    C[-1].append((u ** 1.5 * min(1, L / 1.6), ph, .42 + .58 * min(1, u * 1.15))); N[-1].append(Vector((0, 0, 1)) + d * .55 * u + sd * s * .55)
            S.grid(P, U, C, N)
            if not (gone and q[7] < .5) and not (lod == 1 and q[7] < .35):        # twigs that hang under it
                hang = (.26 + .24 * q[8]) * min(1, L / 1.2 + .15); P, U, C, N = [], [], [], []; k = max(2, n - 1); tw = (q[7] - .5) * .5
                for a in range(k + 1):
                    u = .06 + .92 * a / k; c = along(u); P.append([c + Vector((0, 0, .035 * hang / .4)), c + sd * tw * hang - Vector((0, 0, hang * 1.35)) + Vector((.10 * hang, 0, 0))]); U.append([(.745 * u, .208), (.745 * u, .020)])
                    e = u ** 1.5 * min(1, L / 1.6); C.append([(e, ph, .60), (min(1, e + .12), ph, .40 + .3 * u)]); N.append([d * .3 + sd * .5 + Vector((0, 0, .9)), d * .6 + sd * .5 + Vector((0, 0, .35))])
                S.grid(P, U, C, N)
    # the tip
    for a in (0, math.pi / 2):
        c = axis(h - .75 * min(1, h / 9)); s = Vector((math.cos(a), math.sin(a), 0)); H = .95 * min(1, h / 9); v0, v1 = UVS['B']
        S.grid([[c + s * b * H * .22 + Vector((0, 0, H * e)) for b in (-1, 1)] for e in (0, 1)], [[(.26 + .30 * e, v0 + (.5 + b * .45) * .25) for b in (-1, 1)] for e in (0, 1)], [[(.35 * e, .5, 1)] * 2 for e in (0, 1)], [[Vector((0, 0, 1)) + s * b for b in (-1, 1)] for e in (0, 1)])
    return finish(S, name, lod)


def finish(S, name, lod, material='M_Conifer'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in S.v], [], S.f); me.materials.append(mat(material)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(S.uv, np.float32)[idx].ravel())
    col = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); col.data.foreach_set('color_srgb', np.hstack([np.clip(np.array(S.c), 0, 1), np.ones((len(S.c), 1))])[idx].astype(np.float32).ravel()); me.color_attributes.active_color = col
    me.normals_split_custom_set_from_vertices([tuple(n) for n in S.n]); o = bpy.data.objects.new(name + ('' if not lod else '_LOD%d' % lod), me); bpy.context.collection.objects.link(o); return o


CELL = 6.0, 16.0        # metres of one picture in the far sheet: ten of them side by side in 2048 x 1024, each tree from two sides
FAR = 'T_ConiferFar_'


def card(name):
    """the third weight: two crossed pictures of the tree itself, 8 triangles"""
    S = Skin(); k = list(TREES).index(name); w, h = CELL
    for a, d in enumerate((Vector((1, 0, 0)), Vector((0, 1, 0)))):
        n = Vector((0, -1, 0)) if a == 0 else Vector((1, 0, 0)); u0 = (2 * k + a) / 10
        P = [[d * (s * w / 2) + Vector((0, 0, z * h - .5)) for s in (-1, 1)] for z in (0, .5, 1)]
        S.grid(P, [[(u0 + (.5 + s * .5) / 10, z) for s in (-1, 1)] for z in (0, .5, 1)], [[(.5 * z * z, .5, 1)] * 2 for z in (0, .5, 1)], [[n * .8 + Vector((0, 0, .6)) for _ in (0, 1)] for _ in range(3)])
    return finish(S, name, 2, 'M_ConiferFar')


def far():
    """takes the pictures for card(): colour with the light that gets in, and which way the surface looks"""
    from PIL import Image; from scipy import ndimage as ndi
    W, H = 2048, 1024; D = np.zeros((H, W, 4)); Q = np.zeros((H, W, 3)); Q[..., 2] = 1
    for k, name in enumerate(TREES):
        reset(); shade(); tree(name); T = mat('M_Conifer').node_tree; L = T.links.new; e = T.nodes.new('ShaderNodeEmission'); mx = next(n for n in T.nodes if n.type == 'MIX_SHADER' and n.inputs[1].links[0].from_node.type == 'BSDF_TRANSPARENT'); L(e.outputs[0], mx.inputs[2])
        d = next(n for n in T.nodes if n.type == 'BSDF_PRINCIPLED'); col = d.inputs['Base Color'].links[0].from_socket; nor = d.inputs['Normal'].links[0].from_socket
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.transparent_max_bounces = 40; sc.cycles.use_denoising = False; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'
        sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '32'
        for a in (0, 1):
            x0, x1 = round((2 * k + a) * W / 10), round((2 * k + a + 1) * W / 10); sc.render.resolution_x, sc.render.resolution_y = x1 - x0, H; sc.render.pixel_aspect_x = CELL[0] / (x1 - x0) / (CELL[1] / H)
            c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.sensor_fit = 'VERTICAL'; c.ortho_scale = CELL[1]; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = (0, -30, CELL[1] / 2 - .5) if a == 0 else (30, 0, CELL[1] / 2 - .5); o.rotation_euler = (math.pi / 2, 0, a * math.pi / 2); sc.camera = o; got = []
            for what in (col, nor):
                L(what, e.inputs[0]); sc.render.filepath = WORK + '_f.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(WORK + '_f.exr', check_existing=False); im.colorspace_settings.name = 'Non-Color'; p = np.empty((x1 - x0) * H * 4, np.float32); im.pixels.foreach_get(p); got.append(p.reshape(H, x1 - x0, 4))
            al = got[0][..., 3]; safe = np.maximum(al, 1e-3)[..., None]; i = ndi.distance_transform_edt(al < .3, return_distances=False, return_indices=True); D[:, x0:x1, :3] = (got[0][..., :3] / safe)[i[0], i[1]]; D[:, x0:x1, 3] = np.clip(al * 1.25, 0, 1)
            n = got[1][..., :3] / safe; r, u, f = ((1, 0, 0), (0, 0, 1), (0, -1, 0)) if a == 0 else ((0, 1, 0), (0, 0, 1), (1, 0, 0)); n = np.stack([n @ np.array(v, float) for v in (r, u, f)], -1); n[..., 2] = np.abs(n[..., 2]) + .35; n[..., 1] -= .45; n /= np.linalg.norm(n, axis=-1, keepdims=True); Q[:, x0:x1] = n[i[0], i[1]]
        print(name, 'seen from afar', flush=True)
    os.remove(WORK + '_f.exr'); lin = np.clip(D[..., :3], 0, 1); srgb = np.where(lin < .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055)
    Image.fromarray((np.dstack([srgb, D[..., 3]])[::-1] * 255 + .5).astype(np.uint8)).save(WORK + FAR + 'D.png'); Image.fromarray(((Q[::-1] * .5 + .5) * 255 + .5).astype(np.uint8)).save(WORK + FAR + 'N.png')


def shade(name='M_Conifer', pic='T_Conifer_'):
    """the game's material, for the pictures"""
    m = mat(name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new; t = {}
    for k in 'D', 'N': n = N('ShaderNodeTexImage'); n.image = bpy.data.images.load(WORK + pic + k + '.png'); n.image.colorspace_settings.name = 'sRGB' if k == 'D' else 'Non-Color'; t[k] = n
    a = N('ShaderNodeVertexColor'); a.layer_name = 'Col'; s = N('ShaderNodeSeparateColor'); g = N('ShaderNodeGamma'); g.inputs[1].default_value = 1 / 2.2; L(a.outputs[0], g.inputs[0]); L(g.outputs[0], s.inputs[0])
    x = N('ShaderNodeVectorMath'); x.operation = 'SCALE'; L(t['D'].outputs[0], x.inputs[0]); L(s.outputs[2], x.inputs['Scale']); nm = N('ShaderNodeNormalMap'); L(t['N'].outputs[0], nm.inputs[1])
    d = N('ShaderNodeBsdfPrincipled'); L(x.outputs[0], d.inputs['Base Color']); d.inputs['Roughness'].default_value = .85; L(nm.outputs[0], d.inputs['Normal']); tr = N('ShaderNodeBsdfTranslucent'); L(x.outputs[0], tr.inputs[0]); ms = N('ShaderNodeMixShader'); ms.inputs[0].default_value = .22; L(d.outputs[0], ms.inputs[1]); L(tr.outputs[0], ms.inputs[2])
    al = N('ShaderNodeMath'); al.operation = 'GREATER_THAN'; al.inputs[1].default_value = .4; L(t['D'].outputs[1], al.inputs[0]); tp = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); L(al.outputs[0], mx.inputs[0]); L(tp.outputs[0], mx.inputs[1]); L(ms.outputs[0], mx.inputs[2]); L(mx.outputs[0], N('ShaderNodeOutputMaterial').inputs[0])


class V: FLAT = True; LAMPS = []; GLOW = []; CABIN = (0, 0, -50)
VIEWS = {'row': ((1.5, 34, 1.7), (1.5, 0, 6.3), 42), 'big': ((-7, 13, 1.7), (0, 0, 6.6), 26), 'slim': ((-7, 13, 1.7), (0, 0, 6.0), 26), 'young': ((-3, 6, 1.6), (0, 0, 2.0), 32), 'dead': ((-7, 13, 1.7), (0, 0, 5.6), 26), 'near': ((-2.2, 4.4, 1.7), (0, 0, 2.9), 32), 'far': ((1.5, 34, 1.7), (1.5, 0, 6.3), 42), 'cards': ((1.5, 34, 1.7), (1.5, 0, 6.3), 42), 'wood': ((-3, 26, 1.7), (2, 0, 3.6), 30)}
SHOW = {'big': 'SM_Pine_A', 'near': 'SM_Pine_A', 'slim': 'SM_Pine_Slim', 'young': 'SM_Pine_Young', 'dead': 'SM_Pine_Dead'}


def sun(mode):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.color, l.angle = (2.2, (1, .94, .86), .2) if mode == 'day' else (.12, (.55, .70, 1), .1); o = bpy.data.objects.new('sun', l); bpy.context.collection.objects.link(o); o.rotation_euler = (Vector((.75, -.55, -.62))).to_track_quat('-Z', 'Y').to_euler()


def pictures(mode, views, samples=40, w=1280):
    import look, weather
    for v in views:
        reset(); shade(); shade('M_ConiferFar', FAR); L = []
        if v in SHOW: L = [tree(SHOW[v])]
        elif v == 'wood':
            R = np.random.default_rng(3); made = {(n, l): tree(n, l) for n in TREES for l in (0, 1)}
            for o in made.values(): o.location.z = -60
            for i in range(46):
                x, y = R.uniform(-20, 24), R.uniform(-21, 12); n = R.choice(list(TREES), p=(.3, .25, .15, .22, .08)); c = made[(n, int(y < -4))].copy(); bpy.context.collection.objects.link(c); c.location = (x, y, 0); s = R.uniform(.8, 1.1); c.scale = (s, s * R.choice((1, -1)), s); c.rotation_euler.z = R.uniform(-.26, .26)
        else:
            for i, n in enumerate(TREES): o = tree(n) if v == 'row' else card(n) if i % 2 == (v == 'cards') else tree(n, 1); o.location.x = (-9.5, -3.2, 2.1, 6.0, 10.6)[i]
        look.VIEWS.update(VIEWS); look.scene(mode, (w, w * 9 // 16), samples, V); sun(mode); weather.nodes(MATS['snow'], 'look'); bpy.context.scene.cycles.transparent_max_bounces = 24
        if mode == 'night': bpy.context.scene.view_settings.exposure = 1
        look.shoot(WORK + 'trees_%s_%s.jpg' % (mode, v), v, mode)


if __name__ == '__main__':
    A = sys.argv[1:]
    if A and A[0] in ('day', 'night'): pictures(A[0], A[1:])
    elif A and A[0] == 'far': far()
    else:
        reset(); out = WORK + 'out/snow_trees/'; os.makedirs(out, exist_ok=True); L = [f for n in TREES for f in (tree(n), tree(n, 1), card(n))]
        for o in L:
            print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'tris')
            if A != ['export']: continue
            o.data.transform(Matrix.Scale(100, 4)); bpy.context.scene.unit_settings.scale_length = .01; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=out + o.name + '.fbx', use_selection=True, object_types={'MESH'}, axis_forward='Y', axis_up='Z', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, use_triangles=True, colors_type='SRGB')
        if A == ['export']:
            for k in ('Conifer', 'ConiferFar'): [shutil.copy(WORK + 'T_%s_%s.png' % (k, c), out) for c in 'DN']
            json.dump({'folder': '/Game/Vehicles/SnowTrees', 'trees': list(TREES), 'pictures': ['Conifer', 'ConiferFar'], 'sizes': [1, .55, .16]}, open(out + 'tree.json', 'w'), indent=1)
