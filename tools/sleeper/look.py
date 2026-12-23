"""Pictures of the Sleeper at dawn. python3 look.py <view> [pose] [--small] [--game: the baked game files]      views: ferry ice arm eye under storm clay turn face
Sea, ice, ferry rail and people here are stand-ins for the pictures; nothing of them is for the game.
Blender draws light and surfaces; the haze and the low cloud are laid over afterwards by depth, like the height fog in the game."""
import sys, math, os
import bpy, numpy as np, numba as nb
from mathutils import Matrix, Vector, Euler
from sleeper import WORK, POSE, PIVOT, LIGHT, LAMP, LIDS, NAMES, EYE, part, lidturn
from field import noise, fbm
import skin
D = bpy.data; R = math.radians


def lay(name, V, F, mat, col=None):
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.shade_smooth(); me.materials.append(mat); o = D.objects.new(name, me); (col or bpy.context.collection).objects.link(o); return o


def stand(pose, far, turn=0., side=0.):
    """puts the creature `far` metres out along +Y, facing the camera at the origin"""
    p = dict(POSE[pose]) if isinstance(pose, str) else pose; root = D.objects.new('Root', None); bpy.context.collection.objects.link(root)
    root.matrix_world = Matrix.Translation((side, far, p['down'])) @ Euler((0, 0, R(-90 + turn))).to_matrix().to_4x4() @ Euler((0, R(p['lean']), 0)).to_matrix().to_4x4()
    for n in ['Body', 'Head'] + list(PIVOT): o = D.objects[n]; o.parent = root; o.rotation_euler = [R(a) for a in part(n, p['open'])] if n in PIVOT else (0, 0, 0)
    if p['open'] > .05:
        l = D.lights.new('glow', 'POINT'); l.energy = 7e4 * p['open']; l.color = (.62, .86, 1.); l.shadow_soft_size = 9; o = D.objects.new('glow', l); o.location = LAMP; o.parent = root; bpy.context.collection.objects.link(o)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=6, location=LIGHT); b = bpy.context.object; b.parent = root; b.data.materials.append(skin.glow((.70, .90, 1.), 2.4 * p['open']))
    return root


def drop(*names):
    for n in names: [D.objects.remove(D.objects[k]) for k in (n + '_ice', n) if k in D.objects]


def person():
    """a figure in a long coat, about 1.75 m, from round cones"""
    from skimage import measure
    from field import cone, smin
    B = [((0, 0, .10), (0, 0, .55), .17, .19), ((0, 0, .55), (0, 0, 1.36), .23, .17), ((0, 0, 1.58), (0, .01, 1.66), .105, .115), ((-.2, 0, 1.36), (-.26, .02, .82), .075, .06), ((.2, 0, 1.36), (.26, .02, .82), .075, .06), ((-.09, 0, .5), (-.10, 0, .05), .09, .08), ((.09, 0, .5), (.10, 0, .05), .09, .08)]
    h = .035; X = np.arange(-.45, .45, h); Z = np.arange(-.05, 1.9, h); G = np.empty((len(X), len(X), len(Z)), np.float32)
    for i, x in enumerate(X):
        for j, y in enumerate(X):
            for k, z in enumerate(Z):
                d = 9.
                for a, b, r, q in B: d = smin(d, cone(np.array((x, y * 1.25, z)), np.array(a, float), np.array(b, float), r, q)[0], .07)
                G[i, j, k] = d
    V, F, _, _ = measure.marching_cubes(G, 0); return V * h + (X[0], X[0], Z[0]), F


def crowd(n, near, far, spread, seed=3, clear=0., z=0.):
    rng = np.random.default_rng(seed); V, F = person(); proto = [lay('p%d' % i, V, F, skin.cloth(c)) for i, c in enumerate(((.030, .034, .045), (.060, .040, .032), (.10, .022, .018), (.045, .055, .045), (.075, .065, .05)))]
    for o in proto: o.location.z = -500
    for i in range(n):
        y = near + (far - near) * rng.random() ** 1.3; x = (rng.random() - .5) * spread * (.35 + y / far)
        if abs(x) < clear * y: continue
        o = D.objects.new('c', proto[rng.integers(5)].data); s = rng.uniform(.88, 1.06); o.location = (x, y, z); o.scale = (s, s, s); o.rotation_euler = (0, 0, rng.normal(0, .12)); bpy.context.collection.objects.link(o)


def ground(water=0., size=9000):
    """ice to the horizon: fine near the camera. Up to `water` metres it is open sea"""
    r = np.r_[0, np.geomspace(1.5, size, 260)]; a = np.linspace(-1.25, 1.25, 420) + math.pi / 2; X, Y = r[:, None] * np.cos(a), r[:, None] * np.sin(a); Z = np.zeros_like(X); _heave(X, Y, Z, water)
    n, m = X.shape; I = np.arange(n * m).reshape(n, m); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)[:, ::-1]
    return lay('Ground', np.stack([X, Y, Z], -1).reshape(-1, 3), F, skin.ice(water))


@nb.njit(cache=True)
def _heave(X, Y, Z, water):
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            x, y = X[i, j], Y[i, j]; r = np.sqrt(x * x + y * y); k = 1 - abs(noise(x / 46, y / 34, 3.)); Z[i, j] = .10 * fbm(x / 3, y / 2, 0., 3) + 1.5 * max(0., k - .86) / .14 * (.4 + abs(noise(x / 5, y / 5, 1.))) * min(1., r / 40)
            if y < water + 9 * noise(x / 30, 0., 0.): Z[i, j] = -.8


def rail():
    """the stern rail of the ferry with three people at it, dark against the light"""
    m = skin.cloth((.02, .022, .026)); L = [((-9, 4.0, z), (9, 4.0, z), .028) for z in (.42, .74, 1.08)] + [((x, 4.0, -.2), (x, 4.0, 1.1), .035) for x in np.arange(-7.5, 8, 1.5)]
    for a, b, r in L: a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, location=(a + b) / 2, rotation=(b - a).to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; o.location.z += DECK; o.data.materials.append(m)
    V, F = person()
    for i, (x, y, s, t) in enumerate(((-1.9, 3.4, 1.0, .1), (-1.3, 3.5, .92, -.15), (2.5, 3.3, 1.04, .2))): o = lay('r%d' % i, V, F, skin.cloth(((.05, .06, .08), (.16, .03, .02), (.17, .06, .015))[i])); o.location = (x, y, DECK - .05); o.scale = (s,) * 3; o.rotation_euler = (0, 0, t)


DECK = 9.


def light(azim=-38, elev=2.5, sun=2.2, sky=.55):
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; g = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB'); b = t.nodes['Background']
    t.links.new(g.outputs['Generated'], s.inputs[0]); t.links.new(s.outputs['Z'], r.inputs[0]); t.links.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = sky; e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.42, .38, .40, 1); e[1].position = .7; e[1].color = (.10, .16, .27, 1); q = e.new(.18); q.color = (.24, .29, .38, 1)
    l = D.lights.new('sun', 'SUN'); l.energy = sun; l.angle = R(1.5); l.color = (1., .60, .36); o = D.objects.new('sun', l); bpy.context.collection.objects.link(o)
    v = Vector((math.sin(R(azim)) * math.cos(R(elev)), math.cos(R(azim)) * math.cos(R(elev)), math.sin(R(elev)))); o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); return np.array(v)


def shoot(name, eye, to, lens, size, spp):
    s = bpy.context.scene; c = D.cameras.new('c'); c.lens = lens; c.clip_end = 30000; c.clip_start = .05; o = D.objects.new('cam', c); bpy.context.collection.objects.link(o); s.camera = o; o.location = eye; o.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.preferences.addon_enable(module='cycles'); s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.max_bounces = 3; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = size
    s.view_layers[0].use_pass_position = True; im = s.render.image_settings; im.media_type = 'MULTI_LAYER_IMAGE' if hasattr(im, 'media_type') else im.media_type; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; s.render.filepath = WORK + name + '.exr'; bpy.ops.render.render(write_still=True); return o


def read(name):
    import OpenEXR
    with OpenEXR.File(WORK + name + '.exr') as f: ch = {n: np.asarray(v.pixels, np.float32) for p in f.parts for n, v in p.channels.items()}
    return ch['ViewLayer.Combined'], np.dstack([ch['ViewLayer.Position.' + c] for c in 'XYZ'])


@nb.njit(parallel=True, cache=True, fastmath=True)
def haze(C, P, E, W, sun, near, low, bank, top, seed, out):
    """marches through ground haze (falls off with height) and a broken bank of cloud"""
    h, w, _ = C.shape; n = 56
    for i in nb.prange(h):
        for j in range(w):
            d = W[i, j]; a = C[i, j, 3]; far = 9000.
            if a > .5: q = P[i, j] - E; far = np.sqrt(np.dot(q, q))
            mu = max(0., np.dot(d, sun)); up = max(0., d[2]); sky = np.array([.44, .40, .41]) * np.exp(-up * 5) + np.array([.13, .18, .27]) * (1 - np.exp(-up * 5)); warm = np.array([1., .50, .24]) * (.75 * mu ** 24 + .22 * mu ** 5) * np.exp(-up * 3.2)
            sky = sky * .62 + warm; T = 1.; S = np.zeros(3); jit = .5 + .5 * noise(i * 12.9 + .5, j * 78.2 + .5, 0.)
            end = min(far, 7000.); prev = 0.
            for s in range(n):
                t = end * ((s + jit) / n) ** 1.5; dt = t - prev; prev = t; z = E[2] + d[2] * t; x = E[0] + d[0] * t; y = E[1] + d[1] * t; rho = near * np.exp(-max(0., z) / low)
                if bank > 0 and z > top - 260 and z < top + 260:
                    f = fbm(x / 520 + seed, y / 700, z / 210, 4) * 1.5 + .12; k = max(0., 1 - abs(z - top - 60 * noise(x / 900, y / 900, seed)) / 190); rho += bank * max(0., min(1., (f + k * .55 - .32) * 2.6)) * k
                e = np.exp(-rho * dt); lit = sky * (1.02 + .30 * min(1., max(0., z / 900))); S += T * (1 - e) * lit; T *= e
            base = C[i, j, :3] * 1. if a > .5 else sky; mix = C[i, j, :3] + (1 - a) * sky if a > 0 else sky
            out[i, j] = S + T * mix


def finish(name, cam, sun, near=1.6e-4, low=240., bank=2.6e-3, top=430., seed=2., expose=1.25, snow=0, water=False):
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    C, P = read(name); h, w = C.shape[:2]; f = cam.data.lens / cam.data.sensor_width * w; M = np.array(cam.matrix_world)[:3, :3]; u, v = np.meshgrid((np.arange(w) + .5 - w / 2) / f, -(np.arange(h) + .5 - h / 2) / f); W = np.stack([u, v, -np.ones_like(u)], -1); W /= np.linalg.norm(W, axis=-1, keepdims=True); W = W @ M.T
    O = np.zeros((h, w, 3)); haze(C.astype(np.float64), P.astype(np.float64), np.array(cam.location, float), W, sun.astype(float), near, low, bank, top, seed, O); O = O.astype(np.float32) * expose
    if water:        # under the ice: red goes first, then everything
        d = np.where(C[..., 3] > .5, np.linalg.norm(P - np.array(cam.location), axis=-1), 1e4)[..., None]; up = np.clip(W[..., 2:] + .35, 0, 1); O = np.nan_to_num(C[..., :3]) * np.exp(-d / np.array([26., 62., 70.])) * 4.2 + np.array([.012, .050, .060]) * (.25 + 1.6 * up) * (1 - np.exp(-d / 95)); O = O.astype(np.float32)
    g = np.clip(O - .8, 0, 4); O += .5 * np.stack([gaussian_filter(g[..., k], w / 90) for k in range(3)], -1)
    if snow:
        rng = np.random.default_rng(1); L = np.zeros((h, w), np.float32)
        for r, n, a in ((.7, 900, 1.2), (1.5, 160, 3.), (3.4, 22, 9.)): q = np.zeros((h, w), np.float32); q[rng.integers(0, h, n * snow), rng.integers(0, w, n * snow)] = 1; L += gaussian_filter(q, (r, r * 2.2)) * a * 6
        O = O + np.clip(L, 0, .5)[..., None] * np.array([.55, .6, .68], np.float32)
    x = np.maximum(O, 0) * .82; x = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; x *= (1 - .16 * (xx ** 2 + yy ** 2))[..., None]; x = np.clip(x, 0, 1) ** (1 / 2.2) + np.random.default_rng(0).normal(0, .008, (h, w, 1)); Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).save(WORK + name + '.jpg', quality=92); print(WORK + name + '.jpg', flush=True)


def main():
    a = [x for x in sys.argv[1:] if x[0] != '-']; view = a[0]; pose = a[1] if len(a) > 1 else 'awake'; small = '--small' in sys.argv; size = (800, 450) if small else (1600, 900); spp = 24 if small else 64; name = view + '-' + pose
    game = '--game' in sys.argv; bpy.ops.wm.open_mainfile(filepath=WORK + ('out/light_look.blend' if game else 'sleeper.blend')); game or skin.dress(clay=view in ('clay', 'turn')); name += '-game' * game; kw = {}
    if view in ('clay', 'turn'):
        drop('Arm', 'Eye', 'LidTop', 'LidLow', 'Socket'); stand(pose, 2300, 55 if view == 'turn' else 0); sun = light(-60, 35, 4.); cam = shoot(name, (0, 0, 300), (0, 2300, 500), 40, size, spp); kw = dict(near=1e-6, bank=0.)
    elif view == 'face': drop('Arm', 'Eye', 'LidTop', 'LidLow', 'Socket'); stand(dict(POSE[pose], down=0, lean=0), 1300, 14); sun = light(-50, 12, 3.); cam = shoot(name, (0, 0, 640), (0, 1300, 825), 72, size, spp); kw = dict(near=6e-5, bank=0.)
    elif view == 'ferry':
        drop('Eye', 'LidTop', 'LidLow', 'Socket'); stand(pose, 2250, 12, 60); o = D.objects['Arm']; o.matrix_world = Matrix.Translation((-430, 1150, POSE[pose]['arm'])) @ Euler((0, 0, R(-32))).to_matrix().to_4x4(); ground(170); crowd(1100, 260, 900, 700); rail(); sun = light(); cam = shoot(name, (0, 0, DECK + 1.75), (20, 1000, 165), 25, size, spp)
    elif view == 'ice':
        drop('Eye', 'LidTop', 'LidLow', 'Socket'); stand(pose, 1900, -8, -40); o = D.objects['Arm']; o.matrix_world = Matrix.Translation((330, 640, POSE[pose]['arm'])) @ Euler((0, 0, R(205))).to_matrix().to_4x4(); ground(); crowd(420, 7, 420, 330, clear=.05); sun = light(-30); cam = shoot(name, (0, 0, 1.7), (-20, 500, 160), 24, size, spp); kw = dict(near=2.2e-4)
    elif view == 'arm':
        drop(*[n for n in NAMES if n != 'Arm']); D.objects['Arm'].matrix_world = Matrix.Translation((30, 430, POSE[pose]['arm'])) @ Euler((0, 0, R(-118))).to_matrix().to_4x4(); ground(); crowd(130, 9, 330, 300, clear=.08); sun = light(-42, 4); cam = shoot(name, (0, 0, 1.75), (10, 300, 48), 24, size, spp); kw = dict(near=7e-4, low=120., bank=0.)
    elif view == 'storm':
        drop('Arm', *EYE); stand(pose, 1500, 10); sun = light(150, 30, .05, .35); cam = shoot(name, (0, 0, 2), (0, 1500, 420), 28, size, spp); kw = dict(near=1.05e-3, low=900., bank=1.2e-3, top=600., snow=1, expose=.55)
    elif view in ('eye', 'under'):        # the pose is how far it is open
        k = float(a[1]) if len(a) > 1 else 1.; name = '%s-%d' % (view, k * 100) + '-game' * game; drop(*[n for n in NAMES if n not in EYE])
        for n in LIDS: D.objects[n].rotation_euler.x = R(lidturn(n, k))
        D.objects['Eye'].rotation_euler.x = R(27)        # it looks at us
        if view == 'eye':
            g = 2500; lay('Ice', [(-g, -g, 0), (g, -g, 0), (g, g, 0), (-g, g, 0)], [(0, 1, 2, 3)], skin.clearice()); lay('Deep', [(-4000, -4000, -95), (4000, -4000, -95), (4000, 4000, -95), (-4000, 4000, -95)], [(0, 1, 2, 3)], skin.cloth((.004, .008, .010))); crowd(46, -46, 60, 150, 5, z=0.); sun = light(-50, 7, 1.6, 1.0); cam = shoot(name, (-20, -80, 46), (0, -14, -8), 32, size, spp); kw = dict(near=4e-4, low=90., bank=0.)
        else: sun = light(-20, 78, .5, .10); D.objects['sun'].data.color = (.45, .8, .9); cam = shoot(name, (-26, -70, 18), (2, 0, -22), 25, size, spp); kw = dict(water=True)
    finish(name, cam, sun, **kw)


if __name__ == '__main__': main()
