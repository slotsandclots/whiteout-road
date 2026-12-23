"""The kit of the landscape pieces. Metres, Z up, origin on the ground. The storm blows towards +X: snow is plastered on the -X side (as in docs/snow.md).

Every piece is one mesh with up to a few material slots named after the surfaces of surfaces.py, and a vertex colour:
red = how much snow lies there, green = how much light gets in, blue = rust or ice glaze. So one material does everything and pieces share twelve small pictures.
"""
import math, os
import numpy as np
from scipy import ndimage as ndi
from surfaces import SIZE, WORK, ss
OUT = WORK + 'out/landscape/'


# ---- noise in space
_L = {}
def noise(x, y, z=0.0, s=1.0, seed=0):
    """-1..1, smooth, s = waves per metre"""
    if seed not in _L: _L[seed] = np.random.default_rng(seed + 1000).uniform(-1, 1, (32, 32, 32)).astype(np.float32)
    x, y, z = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(y, np.float32), np.asarray(z, np.float32)); q = []
    for a in (x, y, z): a = a * s + 7.3; i = np.floor(a); t = a - i; q.append(i + t * t * (3 - 2 * t))
    return ndi.map_coordinates(_L[seed], [c.ravel() for c in q], order=1, mode='grid-wrap').reshape(x.shape) * 1.5
def fbm(x, y, z=0.0, s=1.0, seed=0, n=4, gain=.5): return sum(noise(x, y, z, s * 2.03 ** i, seed + i) * gain ** i for i in range(n))


# ---- a piece
class Piece:
    def __init__(p, name): p.name = name; p.V, p.N, p.C, p.F, p.U, p.M = [], [], [], [], [], []; p.n = 0

    def add(p, V, F, mat, C=None, N=None, UV=None):
        """triangles; without UV the surface is laid on from the side it faces most"""
        V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F, int).reshape(-1, 3)
        if not len(F): return
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if N is None: N = np.zeros_like(V); [np.add.at(N, F[:, k], fn) for k in range(3)]
        N = np.asarray(N, float); N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
        if UV is None:
            t = SIZE[mat]; a = np.abs(fn).argmax(1); c = V[F]; sg = np.sign(np.take_along_axis(fn, a[:, None], 1))
            UV = np.where((a == 0)[:, None, None], np.stack([c[..., 1] * sg, c[..., 2]], -1), np.where((a == 1)[:, None, None], np.stack([-c[..., 0] * sg, c[..., 2]], -1), np.stack([c[..., 0] * sg, c[..., 1]], -1))) / t
        elif len(UV) == len(V) and np.ndim(UV) == 2: UV = np.asarray(UV, float)[F]
        C = np.tile((0, 1, 0), (len(V), 1)) if C is None else np.asarray(C, float); p.V.append(V); p.N.append(N); p.C.append(np.clip(C, 0, 1)); p.F.append(F + p.n); p.U.append(UV); p.M += [mat] * len(F); p.n += len(V)

    def tris(p): return sum(map(len, p.F))
    def move(p, M):
        """4 x 4 matrix, or (x, y, z)"""
        if len(np.shape(M)) == 1: M = shift(M)
        p.V = [v @ M[:3, :3].T + M[:3, 3] for v in p.V]; p.N = [n @ np.linalg.inv(M[:3, :3]) for n in p.N]; return p
    def join(p, q, M=None):
        if M is not None: q.move(M)
        p.V += q.V; p.N += q.N; p.C += q.C; p.F += [f + p.n for f in q.F]; p.U += q.U; p.M += q.M; p.n += q.n; return p

    def mesh(p):
        import bpy
        me = bpy.data.meshes.new(p.name); V, F = np.concatenate(p.V), np.concatenate(p.F); me.from_pydata(V.tolist(), [], F.tolist()); mats = sorted(set(p.M)); [me.materials.append(material(m)) for m in mats]
        me.polygons.foreach_set('material_index', np.array([mats.index(m) for m in p.M], np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(p.U).astype(np.float32).ravel())
        c = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); c.data.foreach_set('color_srgb', np.hstack([np.concatenate(p.C), np.ones((len(V), 1))])[F.ravel()].astype(np.float32).ravel()); me.color_attributes.active_color = c
        N = np.concatenate(p.N); me.normals_split_custom_set_from_vertices((N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)).tolist()); o = bpy.data.objects.new(p.name, me); bpy.context.collection.objects.link(o); return o


def shift(v): M = np.eye(4); M[:3, 3] = v; return M
def turn(axis, deg, at=(0, 0, 0)):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]; M = np.eye(4); M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return shift(at) @ M @ shift(-np.asarray(at, float))
def quads(a, b, close=False):
    """triangles of a grid of a rows and b points; close joins the last point to the first"""
    i, j = np.meshgrid(np.arange(a - 1), np.arange(b if close else b - 1), indexing='ij'); k = (j + 1) % b; p, q, r, s = i * b + j, (i + 1) * b + j, (i + 1) * b + k, i * b + k; return np.stack([np.stack([p, q, r], -1), np.stack([p, r, s], -1)], -2).reshape(-1, 3)


def frames(P):
    """directions along a line and two across it that never twist"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); A = []
    for t in T: u = u - t * (u @ t); u = u / (np.linalg.norm(u) + 1e-12); A.append(u)
    A = np.array(A); return T, A, np.cross(T, A)


def tube(p, P, r, mat, k=8, snow=0.0, cap=True, dark=1.0, rust=0.0, plaster=0.0, wrap=None):
    """a round thing along a line. snow = thickness of what lies on it, plaster = how much sticks to its -X side"""
    P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)); T, A, B = frames(P); a = np.linspace(0, 2 * np.pi, k + 1); D = A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]; V = P[:, None] + D * r[:, None, None]
    top = ss(.15, .7, D[..., 2]); sn = top * (snow > 0); V[..., 2] += np.minimum(snow, r * 1.8 + .004)[:, None] * top
    if plaster: s = P[0, 0] * 3 + P[0, 1]; q = np.clip(ss(.30, .80, -D[..., 0] + .38 * noise(P[:, 2:3] * 1.0, D[..., 1] * .8, s, 1.7, 77) + .22 * noise(P[:, 2:3], D[..., 1], s, 6, 78)) * plaster * (1 + .5 * noise(P[:, 2:3], s, 0, .8, 79)), 0, 1); sn = np.maximum(sn, q); V[..., 0] -= .012 * q * np.minimum(1, r[:, None] / .05)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t = SIZE[mat]; w = wrap or max(1, round(2 * np.pi * r.max() / t)); UV = np.stack(np.broadcast_arrays((a / (2 * np.pi) * w)[None], (L / t)[:, None]), -1)
    if mat == 'wood': UV = UV[..., ::-1]
    C = np.stack(np.broadcast_arrays(sn, dark, rust), -1); p.add(V.reshape(-1, 3), quads(len(P), k + 1)[:, ::-1], mat, C.reshape(-1, 3), D.reshape(-1, 3), UV.reshape(-1, 2))
    if cap:
        for e, s in ((0, -1), (-1, 1)):
            f = np.array([(0, i + 1, i + 2) for i in range(k)])[:, ::s]; p.add(np.vstack([P[e], V[e]]), f, 'wood' if mat in ('bark', 'birch') else mat, np.tile((0, dark * .85, rust), (k + 2, 1)), np.tile(T[e] * s, (k + 2, 1)))


def sheet(p, X, Y, H, low=-.12, mat='snow', col=(1, 1, 0), tris=0, dive=6, agg=5):
    """snow as a height over the ground. Its rim dives under the ground, so that uneven ground shows no edge; what is below `low` is left out"""
    if low > -9: H = np.where(H < 0, H * dive, H); low = -.22
    a, b = X.shape; V = np.stack([X, Y, np.maximum(H, low)], -1).reshape(-1, 3); F = quads(a, b); h = H.ravel(); F = F[(h[F] > low).any(1)]; i, F = np.unique(F, return_inverse=True); V, F, c = V[i], F.reshape(-1, 3), np.broadcast_to(col, (a * b, 3))[i] if np.ndim(col) < 3 else np.reshape(col, (-1, 3))[i]
    if tris and len(F) > tris:
        import fast_simplification as fs; from scipy.spatial import cKDTree; W, F = fs.simplify(V.astype(np.float32), F.astype(np.int32), 1 - tris / len(F), agg=agg); c = c[cKDTree(V).query(W)[1]]; V = W
    p.add(V, F, mat, c)
def patch(x0, x1, y0, y1, step): return np.meshgrid(np.linspace(x0, x1, max(3, round((x1 - x0) / step) + 1)), np.linspace(y0, y1, max(3, round((y1 - y0) / step) + 1)), indexing='ij')


def bar(p, a, b, w, h, mat, up=(0, 0, 1), snow=0.0, edge=.006, rust=0.0, rough=0.0, seed=0, n=1):
    """a beam from a to b, w wide and h high, edges broken; snow lies on it"""
    a, b, up = (np.asarray(q, float) for q in (a, b, up)); L = np.linalg.norm(b - a); t = (b - a) / L; s = np.cross(t, up); s /= np.linalg.norm(s); u = np.cross(s, t); e = min(edge, w * .3, h * .3); c = np.array([(-w / 2 + e, -h / 2), (w / 2 - e, -h / 2), (w / 2, -h / 2 + e), (w / 2, h / 2 - e), (w / 2 - e, h / 2), (-w / 2 + e, h / 2), (-w / 2, h / 2 - e), (-w / 2, -h / 2 + e)])
    z = np.linspace(0, L, n + 1); R = np.array([a + t * q for q in z]); off = np.array([[noise(q * 1.7, 3 * k, 0, 1.3, seed) * rough for k in (0, 1)] for q in z]).reshape(-1, 2); size = SIZE[mat]
    for k in range(8):
        i, j = c[k], c[(k + 1) % 8]; V = np.array([[R[m] + s * (q[0] + off[m, 0]) + u * (q[1] + off[m, 1]) for q in (i, j)] for m in range(n + 1)]); nn = s * (j - i)[1] - u * (j - i)[0]; al = np.stack([z, z], -1) / size; ac = np.array([(q * (1, 1)).sum() for q in (i, j)]) / size + seed * .37
        UV = np.stack([al, np.broadcast_to(ac, al.shape)], -1) if mat == 'wood' else np.stack([np.broadcast_to(ac, al.shape), al], -1); g = nn / np.linalg.norm(nn); F = quads(n + 1, 2); F = F if np.cross(V[1, 0] - V[0, 0], V[1, 1] - V[0, 0]) @ g > 0 else F[:, ::-1]; p.add(V.reshape(-1, 3), F, mat, np.tile((0, 1, rust), (2 * n + 2, 1)), np.tile(g, (2 * n + 2, 1)), UV.reshape(-1, 2))
    for q, d in ((R[0] + s * off[0, 0] + u * off[0, 1], -1), (R[-1] + s * off[-1, 0] + u * off[-1, 1], 1)): V = q + c[:, :1] * s + c[:, 1:] * u; p.add(V, np.array([(0, i, i + 1) for i in range(1, 7)])[:, ::-d], mat, np.tile((0, .9, rust), (8, 1)), np.tile(t * d, (8, 1)))
    if snow and u[2] > .3: ridge(p, a + u * h / 2, b + u * h / 2, w / 2 * .96, snow, seed)


def ridge(p, a, b, w, h, seed=0, step=.06):
    """snow that lies along a narrow thing"""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); n = max(4, int(L / step)); t = np.linspace(0, 1, n + 1); d = (b - a) / L; s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s) + 1e-9; k = 7; an = np.linspace(0, np.pi, k)
    e = np.minimum(1, np.minimum(t, 1 - t) * L / .07) ** .5; H = h * np.clip(.7 + .7 * noise(t * L * 1.7, seed, 0, 1.0, seed + 3) + .25 * noise(t * L * 6, seed, 0, 1.0, seed + 4), 0, 2) * e; c = a + d * (t * L)[:, None]
    V = c[:, None] + s * (w * np.cos(an) * np.where(H > .003, 1.05, .8)[:, None])[..., None]; V[..., 2] += H[:, None] * np.sin(an) ** .6 - .003; F = quads(n + 1, k); p.add(V.reshape(-1, 3), F if (np.cross(V[1, 3] - V[0, 3], V[0, 4] - V[0, 3]))[2] > 0 else F[:, ::-1], 'snow', np.tile((1, 1, 0), (V.size // 3, 1)))


# ---- things cut out of space: rocks, ice, logs, all with snow that really lies on them
class Block:
    """a box of space, filled with how far each point is from the surface (inside is negative)"""
    def __init__(b, lo, hi, step): b.lo, b.step = np.array(lo, float), step; n = [int(math.ceil((h - l) / step)) + 1 for l, h in zip(lo, hi)]; b.X, b.Y, b.Z = np.meshgrid(*[l + step * np.arange(k, dtype=np.float32) for l, k in zip(lo, n)], indexing='ij')

    def piece(b, name, F, mat, snow=.12, hold=.5, wind=.35, seed=0, tris=6000, ground=None, soft=1.2, glaze=None, into=None, even=0):
        """snow: how deep it lies; hold: 0 it stays on steep faces, 1 only on flat ones; ground: height of drifted snow round the foot, as an array over x and y"""
        from skimage import measure; import fast_simplification as fs
        s = b.step; F = F.astype(np.float32); S = np.full_like(F, 9)
        if snow > 0:
            G = np.mgrid[tuple(slice(0, k) for k in F.shape)].astype(np.float32); h = snow * np.clip(1 + (1 - even) * .55 * noise(b.X, b.Y, 0, .9, seed + 40), .25, 2)
            S = ndi.map_coordinates(F, [G[0] + h * wind / s, G[1], G[2] - h / s], order=1, mode='nearest') + h * hold * (1 + (1 - even) * (.5 * noise(b.X, b.Y, b.Z, 1.6, seed + 41) + .3 * noise(b.X, b.Y, b.Z, 5, seed + 42))); S = ndi.gaussian_filter(S, soft)
        if ground is not None: g = b.Z - ground[..., None] + (1 - even) * .012 * noise(b.X, b.Y, 0, 3, seed + 43); k = .10; q = np.clip(.5 + .5 * (S - g) / k, 0, 1); S = S * (1 - q) + g * q - k * q * (1 - q)
        U = np.minimum(F, S); ends = np.ndim(even) > 0        # pieces that join along X are closed at both ends, a hair past the joint
        V, T, _, _ = measure.marching_cubes(np.pad(U, ((1, 1), (0, 0), (0, 0)), constant_values=s) if ends else U, 0, method='lewiner'); V[:, 0] -= ends; T = T[:, ::-1] if _inward(V, T, U) else T
        if len(T) > tris: V, T = fs.simplify(V.astype(np.float32), T.astype(np.int32), 1 - tris / len(T), agg=5)
        at = lambda A, v: ndi.map_coordinates(A, v.T, order=1, mode='nearest'); N = np.stack([at(g, V) for g in np.gradient(ndi.gaussian_filter(U, .6))], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        open_ = ndi.gaussian_filter((U > 0).astype(np.float32), 2.5 if min(U.shape) > 20 else 1.2); ao = np.clip(at(open_, V + N * 1.6) * 1.55, .28, 1); R = ss(-.5, .7, at(F - S, V) / s) if snow > 0 or ground is not None else np.zeros(len(V)); W = V * s + b.lo; C = np.stack([R, np.maximum(ao, R * .75), glaze(W, N) if glaze else np.zeros(len(V))], -1)
        p = into or Piece(name); p.add(W, T, mat, C, N); return p


def _inward(V, T, U):
    i = np.arange(0, len(T), max(1, len(T) // 200)); a, b, c = (V[T[i, k]] for k in range(3)); n = np.cross(b - a, c - a); m = (a + b + c) / 3; g = np.stack([ndi.map_coordinates(q, m.T, order=1) for q in np.gradient(U)], -1); return (n * g).sum() < 0
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)


# ---- the game's material, for pictures; import_landscape.py builds the same one in Unreal
def material(name):
    import bpy
    if 'Land_' + name in bpy.data.materials: return bpy.data.materials['Land_' + name]
    m = bpy.data.materials.new('Land_' + name); m.use_nodes = True
    if name == 'lamp': m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .62, .30, 1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 12; return m
    T = m.node_tree; T.nodes.clear(); n = T.nodes.new; L = T.links.new
    def tex(s, k): t = n('ShaderNodeTexImage'); f = WORK + 'T_Land_%s_%s.jpg' % (s, k); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'sRGB' if k == 'D' else 'Non-Color'; return t.outputs[0]
    def do(op, a, b, clamp=False):
        q = n('ShaderNodeMath'); q.operation = op; q.use_clamp = clamp
        for i, v in enumerate((a, b)): (L(v, q.inputs[i]) if not isinstance(v, (int, float)) else setattr(q.inputs[i], 'default_value', v))
        return q.outputs[0]
    def mix(t, a, b): q = n('ShaderNodeMix'); q.data_type = 'RGBA'; L(t, q.inputs[0]); L(a, q.inputs[6]); L(b, q.inputs[7]); return q.outputs[2]
    a = n('ShaderNodeVertexColor'); a.layer_name = 'Col'; g = n('ShaderNodeGamma'); g.inputs[1].default_value = 1 / 2.2; L(a.outputs[0], g.inputs[0]); c = n('ShaderNodeSeparateColor'); L(g.outputs[0], c.inputs[0]); M = n('ShaderNodeSeparateColor'); L(tex(name, 'M'), M.inputs[0])
    lay = do('MULTIPLY', do('SUBTRACT', do('ADD', c.outputs[0], do('MULTIPLY', M.outputs[1], -.45)), .20), 3.2, True)        # snow fills the low places first
    second = 'rust' if name in ('galv', 'green', 'rail') else 'ice'; two = do('MULTIPLY', do('SUBTRACT', do('ADD', c.outputs[2], do('MULTIPLY', M.outputs[1], .35)), .45), 4, True); R2 = n('ShaderNodeSeparateColor'); L(tex(second, 'M'), R2.inputs[0])
    col = mix(two, tex(name, 'D'), tex(second, 'D')); x = n('ShaderNodeVectorMath'); x.operation = 'SCALE'; L(mix(lay, col, tex('snow', 'D')), x.inputs[0]); L(c.outputs[1], x.inputs['Scale']); col = x.outputs[0]; nm = n('ShaderNodeNormalMap'); L(mix(lay, mix(two, tex(name, 'N'), tex(second, 'N')), tex('snow', 'N')), nm.inputs[1])
    B = n('ShaderNodeBsdfPrincipled'); L(col, B.inputs['Base Color']); L(nm.outputs[0], B.inputs['Normal']); dry = do('SUBTRACT', 1, lay); bare = do('MULTIPLY', dry, do('SUBTRACT', 1, two)); L(do('ADD', do('ADD', do('MULTIPLY', M.outputs[0], bare), do('MULTIPLY', do('MULTIPLY', two, dry), R2.outputs[0])), do('MULTIPLY', lay, .78)), B.inputs['Roughness']); L(do('MULTIPLY', M.outputs[2], bare), B.inputs['Metallic'])
    L(B.outputs[0], n('ShaderNodeOutputMaterial').inputs[0]); return m
