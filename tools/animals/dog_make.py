"""The dog, second step: a light mesh, painted fur, tufts of hair. Run with Blender's Python: python dog_make.py WORK_FOLDER
Makes high.npz (once), body_colour.png, body_rough.png, body_normal.png, tuft.png, eye.png and dog_body.blend. All our own work, no downloaded parts."""
import os, sys, numpy as np, bpy
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import dog_shape as D
W = os.path.abspath(sys.argv[1]); os.makedirs(W, exist_ok=True); F = lambda n: os.path.join(W, n); R = np.random.default_rng(5); TEX = 2048
if not os.path.exists(F('high.npz')): v, f = D.build(); np.savez(F('high.npz'), v=v, f=f)
z = np.load(F('high.npz')); HV, HF = z['v'], z['f']
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9); ease = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def noise(P, size, seed=0):
    """soft noise in space, -1 to 1"""
    r = np.random.default_rng(seed); G = r.uniform(-1, 1, (32, 32, 32)); from scipy.ndimage import map_coordinates; return map_coordinates(G, (P / size + r.uniform(0, 32, 3)).T % 32, order=1, mode='grid-wrap')
# --- where on the dog a point is
def places(P):
    x, y, zz = P.T; y = np.abs(y); h, _, u = D.local(P); T = np.array(D.J['tail']); t = np.min([D.cone(P, T[i], T[i + 1], 0, 0) for i in range(4)], 0); tail = ease(-x, 45.5, 48) * (t < 3.4)
    head = ease(h, -.5, 5) * ease(zz, 54, 60); neck = ease(x + (zz - 50) * .3, 4, 9) * (zz > 45) * (1 - head); leg = (1 - ease(zz, 28, 36)) * (1 - tail); ear = ((D.EAR.query(np.c_[x, y, zz], distance_upper_bound=.8)[0] < .5) & (u > 3.2)) * 1.; return dict(x=x, y=y, z=zz, h=h, u=u, tail=tail, head=head, neck=neck, leg=leg, ear=ear)
def flow(P, N, q=None):
    """the way the hair lies"""
    q = q or places(P); body = np.c_[-np.ones(len(P)), np.sign(P[:, 1]) * .12 * ease(q['z'], 46, 54), -.25 - .55 * (1 - ease(q['z'], 34, 50))]; d = body
    mix = lambda d, v, w: d * (1 - w[:, None]) + np.asarray(v) * w[:, None]; d = mix(d, (-.72, 0, -.7), q['neck']); d = mix(d, (-.18, 0, -1), q['leg']); d = mix(d, -D.FH - .12 * D.FU, q['head'] * (1 - q['ear'])); d = mix(d, (.25, 0, .75), q['ear']); d = mix(d, (-.3, 0, -1), q['tail']); return unit(d - (d * N).sum(1)[:, None] * N)
def length(q):
    """length of the coat in cm: short on the face, legs and ribs, long on the neck, chest, thighs and tail"""
    L = 1.5 + 2.3 * q['neck'] + .9 * ease(q['z'], 50, 54) * (q['x'] < 6); L += 1.0 * ease(q['x'], 5, 10) * (q['z'] < 50) * (q['z'] > 32); L += 1.7 * ease(-q['x'], 40, 45) * (q['z'] > 26) * (q['z'] < 50); L = L * (1 - .55 * q['leg'] * (1 - ease(-q['x'], 38, 42) * (q['z'] > 22))); L += .9 * ((q['x'] < -1.6) & (q['x'] > -6) & (q['z'] < 30) & (q['z'] > 14)); L = L * (1 - q['head']) + q['head'] * (.55 + 1.5 * ease(-q['h'], -6.5, -2) + .8 * ease(4 - q['h'], -3, 1) * (q['u'] < -1)); L = L * (1 - q['ear']) + 1.0 * q['ear']; L = L * (1 - q['tail']) + 4.4 * q['tail']; return L * (1 - .6 * (q['z'] < 3.5))
# --- colours: a sable mongrel, black saddle, tan legs, dirty white on chest and paws, grey round the mouth
C = {k: np.array(v) / 255. for k, v in dict(black=(44, 40, 38), brown=(94, 77, 60), tan=(140, 113, 84), cream=(182, 167, 143), white=(196, 188, 174), skin=(43, 39, 39), pink=(120, 70, 66)).items()}
def coat(P, q=None):
    q = q or places(P); x, y, zz, h, u = [q[k] for k in ('x', 'y', 'z', 'h', 'u')]; n = noise(P, 5, 1) * .6 + noise(P, 1.7, 2) * .4; mix = lambda c, k, w: c * (1 - np.clip(w, 0, 1)[:, None]) + C[k] * np.clip(w, 0, 1)[:, None]
    c = np.tile(C['tan'], (len(P), 1)); c = mix(c, 'brown', ease(zz + 4 * n, 36, 44)); c = mix(c, 'black', .92 * ease(zz + 4.5 * n + 1.2 * q['neck'] * (x - 4) * -.5, 45.5, 50.5) * (1 - q['head']) * (1 - .5 * q['neck'])); c = mix(c, 'cream', .75 * ease(-(zz + 2 * n), -36, -31) * (x > -30) * (x < -4) * ease(-y, -5, -2.5))
    c = mix(c, 'white', ease(-(y + .8 * n + .07 * np.abs(zz - 44)), -3.6, -2.4) * ease(x + n, 8, 10.5) * (1 - ease(zz, 54, 62)) * (1 - q['head'])); c = mix(c, 'white', ease(-(zz + 1.4 * n), -5.5, -3.2) * .85); c = mix(c, 'black', q['tail'] * .75 * ease(x * -1 + n, 47, 52)); c = mix(c, 'white', q['tail'] * ease(-(zz + n), -24.5, -23) * .8)
    toe = np.exp(-((np.abs(np.abs(y - 6.2) - .56) - .56) / .10) ** 2) * (zz < 3.2) * (zz > .6) * (((x > 2.2) & (x < 8)) | ((x > -42.2) & (x < -36))); c = c * (1 - .3 * toe)[:, None]          # dark between the toes
    H = q['head'] * (1 - q['ear']); m = mix(np.tile(C['tan'], (len(P), 1)), 'brown', ease(u + 1.2 * n, 1.2, 3.6)); m = mix(m, 'black', .75 * ease(h + 1.4 * n, 10.5, 15) * ease(u, -3.0, -.6)); m = mix(m, 'black', .55 * np.exp(-((y) / 1.3) ** 2) * ease(u, 1, 3)); m = mix(m, 'cream', .8 * ease(-(u + .5 * n), 1.6, 3.2) * (h > 3)); m = mix(m, 'white', .8 * ease(h + n, 14.5, 17.5) * ease(-u, 1.6, 2.6)); eye = np.linalg.norm(np.c_[h, y, u] - D.EYE, axis=1); m = mix(m, 'cream', .55 * np.exp(-(((np.c_[h, y, u] - (D.EYE + (-.2, -.1, 1.75))) / (1.2, .9, .6)) ** 2).sum(1))); c = c * (1 - H[:, None]) + m * H[:, None]; c = mix(c, 'black', q['ear'] * .62); return c * (1 + .10 * noise(P, .9, 3) + .06 * n)[:, None]
def bare(P, q):
    """skin without hair: nose, lips, lids, pads, the inside of the mouth. returns (how much, colour, roughness)"""
    h, y, u = q['h'], q['y'], q['u']; H = q['head'] > .5; nose = H * ease(h, 20.1, 20.6) * ease(u, -1.9, -1.5); gap = np.abs(u - D.mouth_u(h)); lip = H * (h > 10.6) * (1 - ease(gap, .10, .24)); eye = np.linalg.norm(np.c_[h, y, u] - D.EYE, axis=1); lid = H * (1 - ease(eye, 1.42, 1.62)); lid = np.maximum(lid, H * .8 * (np.linalg.norm(np.c_[h, y, u] - (D.EYE + (.95, -.75, -.42)), axis=1) < .42)); pad = 1 - ease(q['z'], .35, .75); Q = np.c_[q['x'], q['y'], q['z']]; claw = 1 - ease(np.min([D.cone(Q, a, b, .27, .10) for a, b in D.CLAWS], 0), .06, .14); w = np.max([nose, lip, lid, pad, claw], 0); return w, nose
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    def mesh(n, v, f): me = bpy.data.meshes.new(n); me.from_pydata((v / 100).tolist(), [], f.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update(); o = bpy.data.objects.new(n, me); S.collection.objects.link(o); return o
    hi = mesh('high', HV, HF); bpy.context.view_layer.objects.active = hi
    lo = mesh('dog_body', HV, HF); q = places(HV); g = lo.vertex_groups.new(name='keep'); g.add(np.flatnonzero(((q['head'] > .5) & (q['h'] > 2)) | (HV[:, 2] < 5)).tolist(), 1., 'REPLACE'); bpy.context.view_layer.objects.active = lo; lo.select_set(True)
    for ratio, group in ((.34, 'keep'), (.20, '')): m = lo.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.vertex_group = group; m.invert_vertex_group = True; bpy.ops.object.modifier_apply(modifier='d')          # first the body, then all of it: the face keeps more
    lo.vertex_groups.clear(); print('body triangles', len(lo.data.polygons), 'points', len(lo.data.vertices))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    # the place of every pixel, and the fine shape
    S.render.engine = 'CYCLES'; S.cycles.samples = 1; mt = bpy.data.materials.new('bake'); mt.use_nodes = True; nt = mt.node_tree; ge = nt.nodes.new('ShaderNodeNewGeometry'); em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(ge.outputs['Position'], em.inputs[0]); nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs[0]); ti = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = ti; lo.data.materials.append(mt)
    def bake(kind, isfloat, **k): im = bpy.data.images.new(kind, TEX, TEX, float_buffer=isfloat, is_data=True); ti.image = im; bpy.ops.object.bake(type=kind, margin=8, **k); a = np.empty(TEX * TEX * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(TEX, TEX, 4)[::-1]
    pos = bake('EMIT', True); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo; hi.data.materials.append(bpy.data.materials.new('h')); nor = bake('NORMAL', False, use_selected_to_active=True, cage_extrusion=.004, max_ray_distance=.01); full = pos[..., 3] > .5; P = pos[full][:, :3] * 100
    tree = cKDTree(HV); hn = np.empty(len(HV) * 3, np.float32); hi.data.vertices.foreach_get('normal', hn); hn = hn.reshape(-1, 3); N = hn[tree.query(P)[1]]; q = places(P); fl = flow(P, N, q); si = np.cross(N, fl)
    # hairs in the paint: noise that is long along the hair and fine across it
    a, b, c3 = (P * si).sum(1), (P * fl).sum(1), (P * N).sum(1); L = length(q); st = np.zeros(len(P))
    for k, (fine, long, amt) in enumerate(((.05, .9, .5), (.11, 1.6, .3), (.28, 2.4, .2))): st += amt * noise(np.c_[a / fine, b / (long * np.clip(L, .5, 3)), c3 / 3], 1., 10 + k)
    col = coat(P + 0.35 * st[:, None] * fl, q) * (1 + (.34 + .2 * q['head']) * st)[:, None]; w, nose = bare(P, q); inside = (q['head'] > .5) & (q['h'] > 10.8) & (np.abs(q['u'] - D.mouth_u(q['h']) + .15) < .8) & (D.field(P + N * .5) < .2) & (w < .9)
    skin = C['skin'] * (1 + .25 * noise(P, .12, 21) + .2 * noise(P, .3, 22))[:, None]; col = col * (1 - w[:, None]) + skin * w[:, None]; col = np.where(inside[:, None], C['pink'] * .6, col); inner = q['ear'] * (ease(N @ np.array([.95, .2, -.1]), .2, .6)); col = col * (1 - .5 * inner[:, None]) + np.array([.34, .24, .20]) * .5 * inner[:, None]
    rough = np.clip(.72 - .10 * st, .5, .95) * (1 - w) + w * (.42 - .16 * nose + .1 * noise(P, .1, 23)); out = np.zeros((TEX, TEX, 3)); out[...] = C['brown']; out[full] = np.clip(col, 0, 1); Image.fromarray((out * 255).astype(np.uint8)).save(F('body_colour.png')); r = np.full((TEX, TEX), .7); r[full] = rough; Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024)).save(F('body_rough.png')); Image.fromarray((np.clip(nor[..., :3], 0, 1) * 255).astype(np.uint8)).save(F('body_normal.png'))
    # --- a tuft: hairs that start together and part towards the tips; four kinds side by side
    T = 1024; im = Image.new('L', (T, T), 0); dr = ImageDraw.Draw(im); sh = Image.new('L', (T, T), 128); ds = ImageDraw.Draw(sh)
    for k in range(4):
        for i in range(95 if k < 3 else 60):
            x0 = R.uniform(.12, .88); tip = R.uniform(.55, .99); bend = R.normal(0, .10); lean = (x0 - .5) * R.uniform(-.5, .15); t = np.linspace(0, 1, 14); xs = np.clip(x0 + lean * t + bend * t ** 2, .02, .98); low = R.uniform(0, .42) ** 1.3; pts = [((k + a) * T / 4, T * (1 - low - (tip - low) * b)) for a, b in zip(xs, t)]; tone = int(R.uniform(95, 180))
            for j in range(13): wd = max(1, int(round(5.5 * min(1, (1 - t[j]) ** .7, .35 + 5 * t[j])))); dr.line(pts[j:j + 2], fill=255, width=wd); ds.line(pts[j:j + 2], fill=int(tone * (.92 + .22 * t[j])), width=wd)
    Image.merge('RGBA', [sh.filter(ImageFilter.GaussianBlur(.6))] * 3 + [im.filter(ImageFilter.GaussianBlur(.7))]).resize((512, 512), Image.LANCZOS).save(F('tuft.png'))
    # --- where the tufts sit
    tri = HV[HF]; cr = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); area = np.linalg.norm(cr, axis=1) / 2; cen = tri.mean(1); fn = unit(cr); qc = places(cen); Lc = length(qc); bw, _ = bare(cen, qc); out_ok = D.field(cen + unit(hn[HF].mean(1)) * .45) > .3; mouth = (qc['head'] > .5) & (qc['h'] > 10) & (np.abs(qc['u'] - D.mouth_u(qc['h'])) < .8); eyed = np.linalg.norm(np.c_[qc['h'], qc['y'], qc['u']] - D.EYE, axis=1) < 2.0; face = (qc['head'] > .5) & (qc['h'] > 12.5)
    want = area / np.maximum(.16 * Lc ** 1.35, .10) * (1 + 3 * qc['tail']) * (bw < .1) * out_ok * ~mouth * ~eyed * ~face * (qc['z'] > 2); n = 19000; pick = R.choice(len(HF), n, p=want / want.sum(), replace=False); bc = R.dirichlet((1, 1, 1), n); P = (tri[pick] * bc[..., None]).sum(1); N = unit((hn[HF[pick]] * bc[..., None]).sum(1)); q = places(P); L = length(q) * R.uniform(.75, 1.25, n); fl = flow(P, N, q); a = R.normal(0, .16, n); fl = unit(fl * np.cos(a)[:, None] + np.cross(N, fl) * np.sin(a)[:, None]); si = np.cross(N, fl); wide = np.clip(.38 * L + .38, .5, 1.6); lift = R.uniform(.07, .21, n)
    rows = []; NN = []
    for t in (0, .5, 1): c0 = P - N * .08 + fl * (L * t)[:, None] + N * (L * lift * (t - .45 * t * t))[:, None]; wd = wide * (1 - .25 * t) / 2; rows += [c0 - si * wd[:, None], c0 + si * wd[:, None]]
    V = np.stack(rows, 1).reshape(-1, 3); base = np.arange(n)[:, None] * 6; Q = np.concatenate([base + (0, 2, 3, 1), base + (2, 4, 5, 3)], 1).reshape(-1, 4); ha = bpy.data.meshes.new('dog_hair'); ha.from_pydata((V / 100).tolist(), [], Q.tolist()); uv = ha.uv_layers.new(name='UVMap'); kind = R.integers(0, 4, n); k4 = np.repeat(np.repeat(kind, 2), 4); corner = Q.reshape(-1) % 6; U = np.c_[(k4 + corner % 2) / 4, (corner // 2) / 2 * .995]; uv.data.foreach_set('uv', U.ravel())
    cc = coat(P, q) * R.uniform(.93, 1.08, n)[:, None]; lin = np.clip(cc, 0, 1) ** 2.2; at = ha.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); full4 = np.c_[lin, np.ones(n)][np.repeat(np.arange(n), 8)]; at.data.foreach_set('color', full4.ravel()); ha.polygons.foreach_set('use_smooth', [True] * len(ha.polygons)); ha.update(); vn = unit(np.repeat(N, 6, 0) + .25 * np.repeat(fl, 6, 0)); ha.normals_split_custom_set_from_vertices(vn.tolist()); ho = bpy.data.objects.new('dog_hair', ha); S.collection.objects.link(ho); print('tufts', n, 'triangles', n * 4)
    # --- eyes: brown, a wide pupil, a dark ring
    e = 256; yy, xx = np.mgrid[0:e, 0:e] / (e - 1) * 2 - 1; r = np.hypot(xx, yy); an = np.arctan2(yy, xx); iris = np.array([62, 34, 15]) * (1 + .22 * np.sin(an * 37 + 3 * np.sin(an * 11)) * (r > .2))[..., None] * (.65 + .6 * r)[..., None]; im = np.where((r < .36)[..., None], [6, 5, 5], iris); im = np.where((r > .62)[..., None], [22, 14, 10], im); im = np.where((r > .74)[..., None], [120, 104, 92], im); Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)).save(F('eye.png'))
    def shader(n, image=None, rough=.6, alpha=False):
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .3
        if image: t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(F(image)); nt.links.new(t.outputs[0], b.inputs['Base Color'])
        return m, nt, b
    lo.data.materials.clear(); m, nt, b = shader('M_Dog', 'body_colour.png'); lo.data.materials.append(m)
    for fn_, out_ in (('body_rough.png', 'r'), ('body_normal.png', 'n')):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(F(fn_)); t.image.colorspace_settings.name = 'Non-Color'
        if out_ == 'r': nt.links.new(t.outputs[0], b.inputs['Roughness'])
        else: nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    m, nt, b = shader('M_DogHair', None, .62); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(F('tuft.png')); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; ga = nt.nodes.new('ShaderNodeVectorMath'); ga.operation = 'SCALE'; ga.inputs['Scale'].default_value = 4.2; nt.links.new(t.outputs[0], ga.inputs[0]); nt.links.new(ga.outputs[0], mx.inputs[0]); nt.links.new(vc.outputs[0], mx.inputs[1]); nt.links.new(mx.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); ha.materials.append(m)
    m, nt, b = shader('M_DogEye', 'eye.png', .04); b.inputs['Specular IOR Level'].default_value = .6
    for s, side in ((1, 'l'), (-1, 'r')):
        c0 = D.head(*(D.EYE * (1, s, 1))); ax = unit(D.EYE_OUT * (1, s, 1)); ax = D.FH * ax[0] + np.array([0, 1, 0]) * ax[1] + D.FU * ax[2]; bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=D.EYE_R / 100, location=c0 / 100); o = bpy.context.object; o.name = 'dog_eye_' + side; from mathutils import Vector; o.rotation_euler = Vector(ax).to_track_quat('Z', 'Y').to_euler(); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.shade_smooth(); me = o.data; vv = np.array([v.co for v in me.vertices]) * 100 - c0; e1 = unit(np.cross(ax, (0, 0, 1))); e2 = np.cross(e1, ax); k = np.c_[vv @ e1, vv @ e2] / D.EYE_R * .5 + .5; back = vv @ ax < 0; k[back] = .02; idx = np.array([l.vertex_index for l in me.loops]); me.uv_layers[0].data.foreach_set('uv', k[idx].ravel()); me.materials.append(m)
    # --- mouth: tongue and teeth, coloured by their points
    m, nt, b = shader('M_DogMouth', None, .28); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; nt.links.new(vc.outputs[0], b.inputs['Base Color'])
    def lump(name, part, v, f, colour): o = mesh(name, np.array([D.head(*p) for p in v]), np.array(f)); a = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color', np.tile((*[c ** 2.2 for c in colour], 1.), (len(o.data.loops), 1)).ravel()); o.data.uv_layers.new(name='UVMap'); o.data.materials.append(m); return o
    hs = np.linspace(9, 18, 10); tv, tf = [], []
    for i, hh in enumerate(hs):
        wd = np.interp(hh, [9, 15, 17.3, 18], [1.35, 1.05, .8, .25]); mid = D.mouth_u(hh) - .62
        for k in range(8): a = k / 8 * 2 * np.pi; tv.append((hh, wd * np.cos(a), mid + .30 * np.sin(a) - .10 * (abs(np.cos(a)) < .1) * (np.sin(a) > 0)))
        if i: tf += [(8 * i - 8 + k, 8 * i - 8 + (k + 1) % 8, 8 * i + (k + 1) % 8, 8 * i + k) for k in range(8)]
    lump('mouth_jaw_tongue', 0, tv, tf, (.62, .33, .33))
    for part, sg in (('head', -1), ('jaw', 1)):
        tv, tf = [], []
        rows_ = [(19.0 if part == 'head' else 18.55, .82 if part == 'head' else .62, 1.25, .26)] + [(19.75 if part == 'head' else 19.1, yy, .38, .13) for yy in (.15, .42)] + [(hh, np.interp(hh, [11.5, 18], [1.75, 1.0]) - (.2 if part == 'jaw' else 0), .45 + .3 * (hh < 13.5), .30) for hh in np.arange(11.8, 17.8, .95)]
        for hh, yy, ln, rr in rows_:
            for sd in (1, -1):
                k0 = len(tv); u0 = D.mouth_u(hh) - sg * .55; tv += [(hh + rr * 1.3 * np.cos(a), sd * yy + rr * .8 * np.sin(a), u0) for a in np.arange(6) / 6 * 2 * np.pi] + [(hh - .15 * ln, sd * yy, u0 + sg * (ln + .25))]; tf += [(k0 + a, k0 + (a + 1) % 6, k0 + 6) for a in range(6)]
        lump('mouth_%s_teeth' % part, 0, tv, tf, (.80, .75, .62))
    bpy.data.objects.remove(hi); bpy.ops.wm.save_as_mainfile(filepath=F('dog_body.blend'))
