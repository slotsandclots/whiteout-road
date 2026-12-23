"""Paints the texture sheet of the snow-covered conifers: real twigs with real needles, photographed from above and from the side, with snow laid on them by height.
python3 needles.py     writes T_Conifer_D (colour, alpha = where there is something) and T_Conifer_N to the work folder

The sheet, 2048 x 2048, u to the right and v up:
  0.00-0.75, 0.75-1.00   branch A from above, heavy snow     (the stem starts at u 0 and grows to the right, 2.4 m by 0.8 m)
  0.00-0.75, 0.50-0.75   branch B from above, light snow
  0.00-0.75, 0.25-0.50   branch C from above, broken and half bare
  0.00-0.75, 0.00-0.25   twigs that hang from a branch, from the side
  0.75-1.00, 0.00-1.00   bark, one turn round the trunk, 1 m wide and 4 m high; snow blown into it at u 0.75-0.82
"""
from kit import *
from scipy import ndimage as ndi
W, H = 1536, 512; LX, LY = 2.4, .8


def twig(P, d, L, R, needles, droop, w0=.0016, wob=.03):
    """a stem with needles all round it; P start, d direction, returns the points along it"""
    n = max(3, int(L / .02)); pts = [Vector(P)]; d = Vector(d).normalized()
    for i in range(n): d = (d + Vector((R.normal() * wob, R.normal() * wob, -droop / n))).normalized(); pts.append(pts[-1] + d * L / n)
    STEMS.append((pts, w0 * (1 + 2.2 * L)))
    for a, b in zip(pts, pts[1:]):
        t = (b - a).normalized(); s = t.cross(Vector((0, 0, 1))).normalized(); q = s.cross(t)
        for k in range(needles):
            o = a.lerp(b, R.random()); an = R.uniform(0, 2 * math.pi) if R.random() < .45 else R.choice([0, math.pi]) + R.normal() * .5
            e = (t * R.uniform(.45, .9) + s * math.cos(an) + q * math.sin(an) * .7).normalized(); l = R.uniform(.013, .023); w = e.cross(Vector((0, 0, 1))).normalized() * .0013
            NEED.append((o, e * l, w, R.random()))
    return pts


def shoot(name, res, ortho, cam, rot):
    """flat colour, normals and height of what is there, straight on"""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '32'
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = ortho; c.clip_end = 100; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = cam; o.rotation_euler = rot; sc.camera = o
    out = {}
    for what in ('col', 'nor', 'pos'):
        for m in bpy.data.materials:
            m.use_nodes = True; T = m.node_tree; T.nodes.clear(); e = T.nodes.new('ShaderNodeEmission'); T.links.new(e.outputs[0], T.nodes.new('ShaderNodeOutputMaterial').inputs[0]); g = T.nodes.new('ShaderNodeNewGeometry')
            if what == 'col': a = T.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'c'; T.links.new(a.outputs['Color'], e.inputs[0])
            else: T.links.new(g.outputs['Normal' if what == 'nor' else 'Position'], e.inputs[0])
        sc.render.filepath = WORK + '_n.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(WORK + '_n.exr', check_existing=False); im.colorspace_settings.name = 'Non-Color'
        p = np.empty(res[0] * res[1] * 4, np.float32); im.pixels.foreach_get(p); out[what] = p.reshape(res[1], res[0], 4); bpy.data.images.remove(im)
    os.remove(WORK + '_n.exr'); return out


def build(R):
    V, F, C = [], [], []
    dark, pale, old = np.array((.020, .042, .024)), np.array((.050, .082, .044)), np.array((.075, .048, .022))
    for o, e, w, r in NEED:
        k = len(V); V += [o - w, o + w, o + e]; F.append((k, k + 1, k + 2)); c = dark + (pale - dark) * r if r < .96 else old; C += [c * .7, c * .7, c * 1.15]
    for pts, w in STEMS:
        k = len(V); n = len(pts)
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); s = t.cross(Vector((0, 0, 1))).normalized(); q = s.cross(t); r = w * (1 - .75 * i / n)
            for a in range(5): V.append(p + (s * math.cos(a * 1.2566) + q * math.sin(a * 1.2566)) * r); C.append(np.array((.070, .048, .032)) * (.8 + .4 * R.random()))
        F += [(k + i * 5 + a, k + i * 5 + (a + 1) % 5, k + i * 5 + 5 + (a + 1) % 5, k + i * 5 + 5 + a) for i in range(n - 1) for a in range(5)]
    me = bpy.data.meshes.new('t'); me.from_pydata([tuple(v) for v in V], [], F); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.hstack([np.array(C), np.ones((len(C), 1))]).ravel()); me.materials.append(bpy.data.materials.new('m'))
    o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o); print(len(F), 'faces', flush=True)


def fractal(shape, size, seed):
    R = np.random.default_rng(seed); out = 0
    for s, a in ((size, 1), (size / 2.3, .5), (size / 5, .28), (size / 11, .14)): g = ndi.gaussian_filter(R.normal(size=shape), s, mode='wrap'); out = out + a * g / g.std()
    return out / out.std()


def snowed(o, amount, seed, side=False):
    """snow where enough needles carry it: thick over the middle of a twig, broken by noise, with a soft shaded edge"""
    A = o['col'][..., 3]; a = np.clip(A, 0, 1); col = o['col'][..., :3] / np.maximum(A, 1e-3)[..., None]; N = o['nor'][..., :3] / np.maximum(A, 1e-3)[..., None]
    if side: N = np.stack([N[..., 0], N[..., 2], -N[..., 1]], -1)          # looking along +Y
    N[N[..., 2] < 0] *= -1
    carry = ndi.gaussian_filter(a, 7) * .75 + ndi.gaussian_filter(a, 20) * .25
    if side: up = np.zeros_like(a); acc = np.zeros(a.shape[1])
    if side:        # it lies on what is on top of each twig: look down from the sky
        top = a - ndi.shift(ndi.gaussian_filter(a, (6, 3)), (-9, 0), mode='nearest'); carry = ndi.gaussian_filter(np.clip(top, 0, 1), (3, 5)) * 1.7
    h = carry + .12 * fractal(a.shape, 22, seed) + .05 * fractal(a.shape, 7, seed + 1) - (1 - amount); s = np.clip(h / .055, 0, 1); s = s * s * (3 - 2 * s)
    th = ndi.gaussian_filter(np.sqrt(np.clip(h, 0, 1)), 2.0) * 26 + .25 * fractal(a.shape, 2.2, seed + 3); gy, gx = np.gradient(th); sn = np.stack([-gx, -gy, np.full_like(gx, 1.6)], -1); sn /= np.linalg.norm(sn, axis=-1, keepdims=True)
    under = 1 - .55 * np.clip(ndi.gaussian_filter(s, 5) - s * .6, 0, 1); dust = np.clip(fractal(a.shape, 3, seed + 5) * .25 + .18, 0, .55)[..., None] * amount        # frost on the needles too
    snow = np.array((.72, .77, .84)) * (1 - .10 * np.clip(-fractal(a.shape, 12, seed + 7), 0, 1.5))[..., None]
    c = (col * (1 - dust) + np.array((.42, .47, .53)) * dust) * under[..., None]; c = c * (1 - s[..., None]) + snow * s[..., None]
    N = N * .8 + np.array((0, 0, .55)); N = N * (1 - s[..., None]) + sn * s[..., None]; N /= np.linalg.norm(N, axis=-1, keepdims=True)
    return c, np.maximum(a, s * (h > 0)), N


def branch(seed, full=1.0, gap=0):
    R = np.random.default_rng(seed); NEED.clear(); STEMS.clear(); bpy.ops.wm.read_factory_settings(use_empty=True)
    main = twig((0, 0, 0), (1, 0, 0), 2.28, R, 20, .15, .0045, .006); n = len(main)
    for i in range(4, n - 2, 2):
        t = i / n
        for s in (1, -1):
            if R.random() < gap: continue
            L = .36 * math.sin(math.pi * min(1, .18 + t * .95)) ** .7 * R.uniform(.72, 1.05) * full * min(1, (1 - t) * 3.2 + .22); a = math.radians(R.uniform(42, 58)); p = twig(main[i], (math.cos(a), s * math.sin(a), R.normal() * .08), L, R, 24, .25); m = len(p)
            for j in range(3, m - 2, 3):
                for q in (1, -1):
                    if R.random() < .18 + gap * .5: continue
                    b = a * s + q * math.radians(R.uniform(35, 55)); twig(p[j], (math.cos(b), math.sin(b), R.normal() * .12), L * .42 * (1 - j / m) + .02, R, 24, .2)
    build(R)
    return shoot('b', (W, H), LX, (LX / 2, 0, 20), (0, 0, 0))


def hanging(seed):
    R = np.random.default_rng(seed); NEED.clear(); STEMS.clear(); bpy.ops.wm.read_factory_settings(use_empty=True)
    main = twig((0, 0, .02), (1, 0, 0), 2.3, R, 20, .05, .0045, .004)
    for i in range(3, len(main) - 1, 2):
        t = i / len(main); L = R.uniform(.22, .62) * (1.1 - .75 * t); p = twig(main[i], (R.uniform(.1, .5), R.normal() * .3, -.75), L, R, 24, .9)
        for j in range(3, len(p) - 2, 3):
            for q in (1, -1): twig(p[j], (q * .6 + .15, R.normal() * .3, -.75), L * .30 * (1 - j / len(p)) + .025, R, 14, .5)
    build(R)
    return shoot('h', (W, H), LX, (LX / 2, -20, -LY / 2 + .08), (math.pi / 2, 0, 0))


def bark(w, h, seed):
    """scales of grey-brown bark, snow driven into the windward side"""
    R = np.random.default_rng(seed); k = 300; P = np.stack([R.random(k) * w, R.random(k) * h], 1); from_ = np.concatenate([P + (dx, dy) for dx in (-w, 0, w) for dy in (-h, 0, h)]); from scipy.spatial import cKDTree
    y, x = np.mgrid[0:h, 0:w]; wx, wy = fractal((h, w), 18, seed) * 7, fractal((h, w), 18, seed + 1) * 7
    d, i = cKDTree(from_ * (1, .55)).query(np.stack([x + wx, (y + wy) * .55], -1).reshape(-1, 2), 2); e = (d[:, 1] - d[:, 0]).reshape(h, w); tone = R.random(k * 9)[i[:, 0]].reshape(h, w)
    ht = np.clip(e / 9, 0, 1) ** .6 * 5 + tone * 2 + fractal((h, w), 2.5, seed + 4) * .5
    c = np.array((.085, .066, .052)) * (.45 + .75 * np.clip(e / 8, 0, 1))[..., None] * (.75 + .5 * tone)[..., None] + np.array((.02, .024, .020)) * np.clip(fractal((h, w), 9, 9), 0, 1)[..., None]
    side = np.clip(1.15 - np.abs(x / w - .12) / .14, 0, 1); s = np.clip((side - .55 + .22 * fractal((h, w), 14, seed + 6) + .12 * (1 - np.clip(e / 6, 0, 1))) / .12, 0, 1); ht = ht * (1 - .8 * s) + s * (6 + fractal((h, w), 10, 8))
    c = c * (1 - s[..., None]) + np.array((.70, .75, .82)) * s[..., None]; gy, gx = np.gradient(ndi.gaussian_filter(ht, .8)); N = np.stack([-gx, -gy, np.full_like(gx, 1.5)], -1); return c, np.ones((h, w)), N / np.linalg.norm(N, axis=-1, keepdims=True)


NEED, STEMS = [], []
if __name__ == '__main__':
    from PIL import Image
    D = np.zeros((2048, 2048, 4), np.float32); N = np.zeros((2048, 2048, 3), np.float32); N[..., 2] = 1
    rows = [(1536, snowed(branch(3), .45, 1)), (1024, snowed(branch(5), .33, 11)), (512, snowed(branch(8, .85, .38), .30, 21)), (0, snowed(hanging(4), .52, 31, True))]
    for y, (c, a, n) in rows:
        # colour runs on past the edges, so that no dark rim shows when the picture gets small
        i = ndi.distance_transform_edt(a < .35, return_distances=False, return_indices=True); c = c[i[0], i[1]]; n = np.where((a < .02)[..., None], np.array((0, 0, 1.)), n)
        D[y:y + 512, :1536, :3] = c; D[y:y + 512, :1536, 3] = a; N[y:y + 512, :1536] = n
    c, a, n = bark(512, 2048, 2); D[:, 1536:, :3] = c; D[:, 1536:, 3] = 1; N[:, 1536:] = n
    lin = np.clip(D[..., :3], 0, 1); srgb = np.where(lin < .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055)
    Image.fromarray((np.dstack([srgb, np.clip(D[..., 3], 0, 1)])[::-1] * 255 + .5).astype(np.uint8)).save(WORK + 'T_Conifer_D.png'); Image.fromarray(((N[::-1] * .5 + .5) * 255 + .5).astype(np.uint8)).save(WORK + 'T_Conifer_N.png')
