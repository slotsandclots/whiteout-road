"""Films an acted scene of the game in Blender: the camera, the movements, the props and the lights come from the scene's own C++ (tools/moment-preview writes them down frame by frame), the people are ours.
python3 film.py frames.jsonl out-folder [shots=0,1] [step=1] [size=960x402] [spp=24] [only=12,40]

The picture is split to save time: what stands still is taken once per shot (one picture lit by the moon, one by the fire, so that the fire can flicker), and in every frame only the part round the people is taken again.
FILM_PEOPLE: folder of pack.py. FILM_TREES: folder with the FBX files and pictures of the conifers."""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from mathutils import Vector, Matrix
import pose as PO, feet as FEET, boots as BOOTS, cloth as CLOTH
OPT = dict(a.split('=') for a in sys.argv[3:]); SRC, OUT = sys.argv[1], os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
PEOPLE = os.environ.get('FILM_PEOPLE', os.path.expanduser('~/film/people')); TREES = os.environ.get('FILM_TREES', '/mnt/project-files/vehicles/snow_trees/import')
W, H = (int(v) for v in OPT.get('size', '960x402').split('x')); SPP = int(OPT.get('spp', 24)); STEP = int(OPT.get('step', 1)); Y0 = 120000.
FRAMES = [json.loads(l) for l in open(SRC) if l[:1] == '{']; SHOTS = [int(v) for v in OPT['shots'].split(',')] if 'shots' in OPT else sorted({f['shot'] for f in FRAMES if f['shot'] >= 0})
FAR = {'hall1': 'walt', 'north1': 'dale', 'hall3': 'player', 'woman': 'mara'}          # strangers a long way off: only their outline shows
LOOSE = ('player', 'mara')          # whose coat hangs as cloth below the belt (cloth.py)
MV = PO.Moves(own=PO.plain()); rng = np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene


def bl(p): return np.array((p[0] / 100, -(p[1] - Y0) / 100, p[2] / 100))
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); o = T.nodes.new('ShaderNodeOutputMaterial'); return m, T, o
def node(T, kind, **kw):
    n = T.nodes.new(kind)
    for k, v in kw.items():
        if hasattr(n, k): setattr(n, k, v)
        else: n.inputs[k.replace('_', ' ')].default_value = v
    return n
def simple(name, col, rough=.9):
    m, T, o = nodes(name); b = node(T, 'ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; T.links.new(b.outputs[0], o.inputs[0]); return m
def mesh(name, V, F, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], np.asarray(F).tolist() if not isinstance(F, list) else F); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); return o


# ---------- people
def calm(o, P, rounds=14):
    """the folds of the trousers came out of the draping with crests like a saw: rubs them down without making the leg thinner"""
    e = np.array([x.vertices[:] for x in o.data.edges]); n = np.bincount(e.ravel(), minlength=len(P)).clip(1)[:, None]; Q = P.astype(np.float64)
    for r in range(rounds * 2): S = np.stack([np.bincount(e.ravel(), Q[e[:, ::-1].ravel(), a], len(P)) for a in range(3)], 1); Q = Q + (S / n - Q) * (.6 if r % 2 == 0 else -.61)
    return Q.astype(np.float32)


def tuck(o, P, coat):
    """pockets that were sewn on a little too wide stuck out past the front edge of an open coat like horns: their ends go back to the edge"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.array([x.vertices[:] for x in o.data.edges]); n, g = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P),) * 2)); P = P.copy(); front = coat[(coat[:, 1] < -.05) & (np.abs(coat[:, 0]) < .25)]; z = np.arange(.6, 1.15, .02)
    for sg in (1, -1):
        edge = np.array([np.min(front[(np.abs(front[:, 2] - h) < .015) & (front[:, 0] * sg > -.02), 0] * sg, initial=1.) for h in z])
        if edge.max() > .9: ok = edge < .9; edge = np.interp(z, z[ok], edge[ok])
        if np.median(edge) < .02: return P          # a closed coat
        lim = np.interp(P[:, 2], z, edge) + .006; x = P[:, 0] * sg; wide = np.zeros(n); np.maximum.at(wide, g, np.where((P[:, 2] > .6) & (P[:, 2] < 1.1) & (P[:, 1] < 0), x - lim, 0)); low = np.full(n, 9.); np.minimum.at(low, g, P[:, 2]); high = np.zeros(n); np.maximum.at(high, g, P[:, 2])
        m = (wide[g] > .05) & (high[g] < 1.0) & (low[g] > .6) & (x < lim) & (x > -.02); P[m, 0] = lim[m] * sg
    return P


def outer(o, P, coat):
    """which points of the trim sit on the coat. A shirt or a cord under it does not: told piece by piece, by the distance to the coat"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    e = np.array([x.vertices[:] for x in o.data.edges]); n, g = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P),) * 2)); d, i = cKDTree(coat).query(P); out = np.linalg.norm(P[:, :2], axis=1) > np.linalg.norm(coat[i][:, :2], axis=1); far = np.bincount(g, (d > .022) & ~(out & (d < .06))) / np.bincount(g); return far[g] < .3


class Person:
    def __init__(s, who, bare, shadow=False):
        s.who, s.bare = who, bare; Z = np.load(PEOPLE + '/%s.npz' % who); s.body = PO.Body(Z); s.parts = []; s.Z = {k: Z[k] for k in Z.files}
        with bpy.data.libraries.load(PEOPLE + '/%s.blend' % who) as (a, b): b.objects = [x for x in a.objects if 'LOD0' not in x and not (bare and x.endswith('boots'))]
        for o in b.objects:
            SC.collection.objects.link(o); k = o.name.split('_', 1)[1].split('.')[0]; n = len(o.data.vertices); P = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); P = calm(o, P) if k == 'pants' else P; s.parts.append((o, k, P, Z['wi_' + k], Z['ww_' + k]))
            q = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); q.data.foreach_set('vector', P.ravel())
            for m in o.data.materials:          # skin, eyes and cloth are painted by place: by the place on the person, not in the world
                for g in [x for x in m.node_tree.nodes if x.type == 'NEW_GEOMETRY']:
                    a = node(m.node_tree, 'ShaderNodeAttribute'); a.attribute_name = 'rest'; [m.node_tree.links.new(a.outputs['Vector'], l.to_socket) for l in list(g.outputs['Position'].links)]
            if shadow: o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(DARK)
        s.tone = (.17, .085, .052) if who == 'mara' else (.42, .24, .17); s.feet = []
        if bare:
            for e, side in (('_l', 1), ('_r', -1)):
                o, V = FEET.build(bpy, who + '_foot' + e, side, s.tone); i = s.body.i; f = s.body.ref[i['foot' + e]] @ PO.F / 100; b = s.body.ref[i['ball' + e]] @ PO.F / 100; d = b - f; a = math.atan2(d[0], -d[1]); R = PO.rz(math.degrees(a))
                P = np.c_[V[:, 0] * side, -V[:, 1], V[:, 2]] @ R.T + (f[0], f[1], FEET.ANKLE - .022); t, c = FEET.bend(V); s.feet.append((o, P.astype(np.float32), t, c, i['foot' + e], i['ball' + e], i['calf' + e]))
        for m in {m for p in s.parts for m in p[0].data.materials if who == 'player' and not shadow and m.name.startswith('eyeP')}:          # brown eyes, not the pale ones of the look-dev head
            e = next(n for n in m.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements; e[1].color = (.030, .013, .006, 1); e[2].color = (.075, .034, .015, 1)
        if who == 'player' and not shadow: s.hair()
        P = {k: (P, wi, ww) for _, k, P, wi, ww in s.parts}; s.parts = [(o, k, tuck(o, Q, P['jacket'][0]) if k == 'jackettrim' else Q, wi, ww) for o, k, Q, wi, ww in s.parts]; P = {k: (Q, wi, ww) for _, k, Q, wi, ww in s.parts}; s.skirt = None; s.then = s.seen = None
        if who in LOOSE and not shadow: s.skirt = CLOTH.Skirt(Z['bones'], Z['B'], {k: (*P[k], outer(next(p[0] for p in s.parts if p[1] == k), P[k][0], P['jacket'][0])) for k in ('jacket', 'jackettrim')}, P['pants'][0])

    def hair(s):
        """short dark hair: the hair of the game's player is a groom of Epic's that is not here"""
        o, _, P, wi, ww = next(p for p in s.parts if p[1] == 'face'); eye = s.Z['eye'].mean(0); n = np.empty(len(P) * 3, np.float32); o.data.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); mi = {v for p in o.data.polygons if p.material_index != 0 for v in p.vertices}
        d = P - eye; back = d[:, 1]; line = .0035 * np.sin(P[:, 0] * 420) * np.sin(P[:, 0] * 173 + 1) + np.interp(back, (-.03, .01, .035, .055, .07, .10, .115, .2), (.066, .060, .052, .030, .030, -.004, -.05, -.06)); ok = (d[:, 2] > line) & (np.linalg.norm(d - (0, .09, .02), axis=1) < .16); ok[list(mi)] = False; at_ = o.data.attributes.new('scalp', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.clip((d[:, 2] - line) / .006 + .3, 0, 1) * ok)
        F = np.array([p.vertices[:3] for p in o.data.polygons if all(ok[v] for v in p.vertices)]); A = P[F]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); k = rng.choice(len(F), 60000, p=ar / ar.sum()); u = rng.dirichlet((1, 1, 1), len(k)); q = (A[k] * u[..., None]).sum(1); nn = n[F[k]].mean(1)
        # from the parting it lies to the side and back; short over the ears and in the neck
        part = q - eye - (.022, .02, .11); f = np.c_[part[:, 0] * 1.6 - .02, np.full(len(q), .05), -.02 - .5 * np.abs(part[:, 0])]; f -= nn * (f * nn).sum(1, keepdims=True); f /= np.linalg.norm(f, axis=1, keepdims=True).clip(1e-5); clump = np.sin(q @ np.array((310, 170, 90.))) * .22; f += rng.normal(0, .16, f.shape) + clump[:, None] * np.array((.5, 1, .2)); top = np.clip((q[:, 2] - eye[2] - .035) / .05, 0, 1)[:, None]; L = rng.uniform(.75, 1.1, (len(q), 1)) * (.006 + .025 * top); side = np.cross(nn, f); side /= np.linalg.norm(side, axis=1, keepdims=True).clip(1e-5); side = side * .00020
        a, b, c = q - nn * .002, q + nn * L * .30 + f * L * .5, q + nn * L * .30 + f * L; roots = [(a, b, c, side)]
        for sg, e in ((1, s.Z['eye'][0]), (-1, s.Z['eye'][1])):          # brows
            m_ = 900; t = rng.uniform(0, 1, m_); x = e[0] + sg * (-.017 + .040 * t); z = e[2] + .0175 + .0065 * np.sin(math.pi * np.clip(t * .8 + .12, 0, 1)) - .004 * t + rng.normal(0, .0013, m_) * (1.3 - t); fr = P[np.abs(P[:, 0]) < .07]; fr = fr[fr[:, 1] < eye[1] + .06]; from_ = __import__('scipy.spatial', fromlist=['x']).cKDTree(fr[:, (0, 2)]); dd, ii = from_.query(np.c_[x, z], 6); y = np.array([fr[j, 1].min() for j in ii]); q = np.c_[x, y, z]; f = np.c_[np.full(m_, sg * .9), .25 * t, .55 - .9 * t] + rng.normal(0, .12, (m_, 3)); L = rng.uniform(.005, .009, (m_, 1)); up = np.tile((0, 0, .00013), (m_, 1)); roots.append((q + (0, .0008, 0), q + f * L * .5 - (0, .0011, 0), q + f * L - (0, .0006, 0), up))
        a, b, c, side = (np.concatenate(v) for v in zip(*roots)); V = np.stack([a - side, a + side, b - side, b + side, c], 1).reshape(-1, 3); i = np.arange(len(a))[:, None] * 5; T = np.concatenate([i + (0, 1, 3), i + (0, 3, 2), i + (2, 3, 4)])
        # lips and the shadow of a beard, for a face whose own pictures are not here
        sk = next(m for m in o.data.materials if m.name.startswith('skinP')); T_ = sk.node_tree; bs = next(x for x in T_.nodes if x.type == 'BSDF_PRINCIPLED'); src = bs.inputs['Base Color'].links[0].from_socket; at = node(T_, 'ShaderNodeAttribute'); at.attribute_name = 'rest'
        for (cx, cz, wx, wz, col, amt, soft) in ((0, -.079, .042, .034, (.21, .135, .115), .42, .5), (0, -.0655, .0245, .0080, (.33, .115, .095), .75, .35)):
            v = node(T_, 'ShaderNodeVectorMath', operation='SUBTRACT'); v.inputs[1].default_value = (cx, eye[1], eye[2] + cz); T_.links.new(at.outputs['Vector'], v.inputs[0]); w = node(T_, 'ShaderNodeVectorMath', operation='MULTIPLY'); w.inputs[1].default_value = (1 / wx, 1e-4, 1 / wz); T_.links.new(v.outputs[0], w.inputs[0]); l_ = node(T_, 'ShaderNodeVectorMath', operation='LENGTH'); T_.links.new(w.outputs[0], l_.inputs[0]); mr = node(T_, 'ShaderNodeMapRange'); mr.inputs[1].default_value = 1; mr.inputs[2].default_value = 1 - soft; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = amt; T_.links.new(l_.outputs['Value'], mr.inputs[0]); mx = node(T_, 'ShaderNodeMix', data_type='RGBA'); T_.links.new(mr.outputs[0], mx.inputs[0]); T_.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*col, 1); src = mx.outputs[2]
        sc_ = node(T_, 'ShaderNodeAttribute'); sc_.attribute_name = 'scalp'; mx = node(T_, 'ShaderNodeMix', data_type='RGBA'); T_.links.new(sc_.outputs['Fac'], mx.inputs[0]); T_.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (.020, .013, .009, 1); T_.links.new(mx.outputs[2], bs.inputs['Base Color'])
        m, N, out = nodes('hair'); h = node(N, 'ShaderNodeBsdfPrincipled'); h.inputs['Base Color'].default_value = (.022, .014, .009, 1); h.inputs['Roughness'].default_value = .42; N.links.new(h.outputs[0], out.inputs[0])
        g = mesh(s.who + '_hair', V, T, m); hw = np.zeros((len(V), 4), np.int16); hw[:, 0] = s.body.i['head']; w = np.zeros((len(V), 4), np.float32); w[:, 0] = 1; s.parts.append((g, 'hair', V.astype(np.float32), hw, w))

    def act(s, c, t):
        b = s.body; R = b.pose(MV, '~stand', (t * .93 + len(s.who) * 1.7) % 9, t)
        if c.get('ww', 0) > .01: R = b.mix(R, b.pose(MV, '~walk', (c.get('wt', 0) % 1) * MV.M['~walk']['length'], t), min(1, c['ww']))
        for m, k, w, mi in (('hv', 'ht', 'hw', 'hir'), ('mv', 'mt', 'mw', 'mir')):
            if c.get(m) and c.get(w, 0) > .01: L = MV.M[c[m]]; q = c[k] % L['length'] if L.get('loop') else min(max(c[k], 0), L['length']); R = b.mix(R, b.pose(MV, c[m], q, t, bool(c.get(mi))), min(1, c[w]))
        M = b.matrices(*b.arms(*b.feet(*R, c), 1 - c.get('mw', 0) * (c.get('mv') in ('fall', 'cashier_apron'))))
        x, y = np.array(c['x'], float), np.array(c['y'], float); A = np.eye(3); fw = np.array((x[0], -x[1], x[2])); lf = -np.array((y[0], -y[1], y[2])); up = np.array((0, 0, np.linalg.norm(x))); A = np.stack([lf, -fw, up], 1); return np.concatenate([np.einsum('ij,bjk->bik', A, M[:, :, :3]), np.einsum('ij,bj->bi', A, M[:, :, 3])[..., None] + bl(c['o'])[None, :, None]], 2).astype(np.float32)

    def hang(s, c, t, M, shot):
        """the skirt of the coat up to this picture: it has a past, so the pictures before are played too"""
        if s.then is None or not 0 <= t - s.then < .05 or shot != s.seen:
            back = [(f['t'], k) for f in FRAMES if f['shot'] == shot and t - 1 < f['t'] < t - .001 and (s.then is None or f['t'] > s.then or t < s.then) for k in f['c'] if k['k'] == 'person' and k['who'] == s.who and any(k['o'])]
            if s.then is not None and (t < s.then or t - s.then > 1 or shot != s.seen): s.skirt.X = None
            for u, k in back: s.skirt.low = k['o'][2] / 100; s.skirt.step(s.act(k, u), u - s.then if s.then is not None else 0); s.then = u
        s.skirt.low = c['o'][2] / 100
        if s.skirt.X is None or t != s.then: s.skirt.step(M, t - s.then if s.then is not None else 0)
        s.then, s.seen = t, shot

    def show(s, c, t, lid=0., jaw=0., look=(0., 0.)):
        M = s.act(c, t); lo, hi = [], []
        if s.skirt: s.hang(c, t, M, next((f['shot'] for f in FRAMES if f['t'] == t), 0))
        def put(o, Q): o.data.vertices.foreach_set('co', Q.ravel()); o.data.update(); lo.append(Q.min(0)); hi.append(Q.max(0))
        for o, k, P, wi, ww in s.parts:
            if k == 'face' and (lid or jaw or look != (0, 0)): P = s.face(P, lid, jaw, look)
            T = np.einsum('vk,vkij->vij', ww, M[wi]); Q = np.einsum('vij,vj->vi', T[:, :, :3], P) + T[:, :, 3]; put(o, s.skirt.wear(k, M, Q) if s.skirt and k in s.skirt.parts else Q)
        for o, P, t_, c_, f, b, l in s.feet:
            T = M[f][None] * (1 - t_ - c_)[:, None, None] + M[b][None] * t_[:, None, None] + M[l][None] * c_[:, None, None]; put(o, np.einsum('vij,vj->vi', T[:, :, :3], P) + T[:, :, 3])
        s.lo, s.hi = np.min(lo, 0), np.max(hi, 0)

    def face(s, P, lid, jaw, look):
        P = P.copy(); Z = s.Z
        for k in (0, 1):
            e = Z['eye'][k]
            for w, d in ((Z['lid'][k], 36 * lid - 6 * max(0, -look[1]) * 0), (Z['lidlow'][k], -7 * lid)):
                i = np.nonzero(w > .003)[0]; q = P[i] - e; a = np.radians(d) * w[i]; ca, sa = np.cos(a), np.sin(a); P[i, 1] = e[1] + q[:, 1] * ca - q[:, 2] * sa; P[i, 2] = e[2] + q[:, 1] * sa + q[:, 2] * ca
        if jaw:
            w = Z['jaw']; i = np.nonzero(w > .003)[0]; piv = Z['eye'].mean(0) + (0, .085, -.045); q = P[i] - piv; a = np.radians(13 * jaw) * w[i]; ca, sa = np.cos(a), np.sin(a); P[i, 1] = piv[1] + q[:, 1] * ca - q[:, 2] * sa; P[i, 2] = piv[2] + q[:, 1] * sa + q[:, 2] * ca
        return P

    def hide(s, off):
        for o in [p[0] for p in s.parts] + [f[0] for f in s.feet]: o.hide_render = off


# ---------- the place
def snow_height(x, y):
    h = np.zeros_like(x)
    for (kx, ky, p, a) in ((.31, .17, .4, .05), (-.22, .41, 1.7, .04), (.93, -.55, 2.2, .018), (-1.4, -1.1, .9, .011), (2.3, 1.9, 3.1, .006)): h += a * np.sin(kx * x + ky * y + p)
    return h - .02
def ground(prints, cam, ways=()):
    """a fine sheet where people walk, a coarse one to the horizon. prints: (x, y, angle, depth). ways: places where somebody stands or walks in this shot; the scene knows flat ground only, so there the snow is level and nobody hovers over a hollow"""
    m, T, o = nodes('snow'); b = node(T, 'ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (.80, .83, .88, 1); b.inputs['Roughness'].default_value = .62; b.inputs['Subsurface Weight'].default_value = .0; b.inputs['Specular IOR Level'].default_value = .25
    g = node(T, 'ShaderNodeNewGeometry'); a = node(T, 'ShaderNodeTexNoise', Scale=7., Detail=8., Roughness=.62); c = node(T, 'ShaderNodeTexNoise', Scale=240., Detail=2.); u = node(T, 'ShaderNodeBump', Strength=.55, Distance=.035); v = node(T, 'ShaderNodeBump', Strength=.35, Distance=.002)
    for n in (a, c): T.links.new(g.outputs['Position'], n.inputs['Vector'])
    T.links.new(a.outputs[0], u.inputs['Height']); T.links.new(c.outputs[0], v.inputs['Height']); T.links.new(u.outputs[0], v.inputs['Normal']); T.links.new(v.outputs[0], b.inputs['Normal']); T.links.new(b.outputs[0], o.inputs[0])
    def sheet(name, xs, ys, cut=None):
        X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = snow_height(X, Y); return X, Y, Z
    x0, x1, y0, y1 = -3.4, 7.2, -9.5, 5.0; st = .022; xs, ys = np.arange(x0, x1, st), np.arange(y0, y1, st); X, Y, Z = sheet('near', xs, ys)
    e = np.minimum.reduce([X - x0, x1 - X, Y - y0, y1 - Y]); Z -= .0; fire = np.hypot(X - 2.6, Y + .2); Z -= .06 * np.exp(-(fire / .75) ** 2); flat = np.exp(-(fire / 2.6) ** 4); Z = Z * (1 - flat) + (-.012) * flat          # trodden round the fire
    tr = rng.random(X.shape); from scipy.ndimage import gaussian_filter as gf
    Z += (gf(tr, 4) - .5) * .16 * flat + (gf(tr, 1.6) - .5) * .02 * flat
    if len(ways):
        from scipy.spatial import cKDTree
        k = np.exp(-(cKDTree(np.unique(np.round(np.array(ways), 1), axis=0)).query(np.stack([X, Y], -1))[0] / 1.1) ** 4) * (1 - flat); Z = Z * (1 - k) + (-.012 + (gf(tr, 5) - .5) * .06) * k
    pr = list(prints)
    for px, py, an, dp in pr:
        i0, i1 = np.searchsorted(xs, (px - .3, px + .3)); j0, j1 = np.searchsorted(ys, (py - .3, py + .3))
        if i1 - i0 < 2 or j1 - j0 < 2: continue
        x, y = X[i0:i1, j0:j1] - px, Y[i0:i1, j0:j1] - py; f = x * math.cos(an) + y * math.sin(an); s = -x * math.sin(an) + y * math.cos(an); w = np.where(f > 0, .048, .038); r = np.sqrt((f / .135) ** 2 + (s / w) ** 2); q = np.clip((1.18 - r) / .30, 0, 1); q = q * q * (3 - 2 * q); rim = np.exp(-((r - 1.32) / .16) ** 2)
        Z[i0:i1, j0:j1] += -dp * q * (1 + .25 * np.clip(f / .1, -1, 1)) + dp * .22 * rim
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); a_, b_ = len(xs), len(ys); I = np.arange(a_ * b_).reshape(a_, b_); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('near'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); me.materials.append(m); near = bpy.data.objects.new('near', me); SC.collection.objects.link(near)
    q = np.r_[np.arange(-130, -12, 2.), np.arange(-12, 16, .25), np.arange(16, 130, 2.)]; X, Y, Z = sheet('far', q, q); inside = (X > x0 + .3) & (X < x1 - .3) & (Y > y0 + .3) & (Y < y1 - .3); Z = np.where(inside, Z - .6, Z + np.where((X > x0 - .4) & (X < x1 + .4) & (Y > y0 - .4) & (Y < y1 + .4), -.004, 0))
    n = len(q); V = np.stack([X, Y, Z], -1).reshape(-1, 3); I = np.arange(n * n).reshape(n, n); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); mesh('far', V, F, m); return near


def conifers(cones, cam):
    m, T, o = nodes('M_Conifer'); t = {}
    for k in 'DN': t[k] = node(T, 'ShaderNodeTexImage'); t[k].image = bpy.data.images.load(TREES + '/T_Conifer_%s.png' % k); t[k].image.colorspace_settings.name = 'sRGB' if k == 'D' else 'Non-Color'
    L = T.links.new; nm = node(T, 'ShaderNodeNormalMap'); L(t['N'].outputs[0], nm.inputs[1]); d = node(T, 'ShaderNodeBsdfDiffuse'); L(t['D'].outputs[0], d.inputs[0]); L(nm.outputs[0], d.inputs['Normal']); tr = node(T, 'ShaderNodeBsdfTranslucent'); L(t['D'].outputs[0], tr.inputs[0]); ms = node(T, 'ShaderNodeMixShader'); ms.inputs[0].default_value = .2; L(d.outputs[0], ms.inputs[1]); L(tr.outputs[0], ms.inputs[2])
    al = node(T, 'ShaderNodeMath', operation='GREATER_THAN'); al.inputs[1].default_value = .4; L(t['D'].outputs[1], al.inputs[0]); tp = node(T, 'ShaderNodeBsdfTransparent'); mx = node(T, 'ShaderNodeMixShader'); L(al.outputs[0], mx.inputs[0]); L(tp.outputs[0], mx.inputs[1]); L(ms.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); kinds = {}
    for k, h in (('SM_Pine_A', 14.5), ('SM_Pine_B', 11.5), ('SM_Pine_Slim', 13.), ('SM_Pine_Young', 4.2), ('SM_Pine_Dead', 12.)):
        was = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=TREES + '/' + k + '.fbx'); o_ = next(x for x in bpy.data.objects if x not in was and x.type == 'MESH'); me = o_.data; me.transform(o_.matrix_world); me.materials.clear(); me.materials.append(m); kinds[k] = (me, h)
        for x in set(bpy.data.objects) - was: bpy.data.objects.remove(x)
    fw = PO.unit(cam[1] - cam[0]); n = 0
    for c in cones:
        p = bl(c['o']); p[2] = 0; h = 2 * c['z'][2] / 100; d = p - cam[0]
        if np.linalg.norm(d) > 75 or (d @ fw < -12): continue
        r = np.random.default_rng(int(abs(c['o'][0]) * 7 + abs(c['o'][1]))); k = r.choice(['SM_Pine_A', 'SM_Pine_B', 'SM_Pine_Slim', 'SM_Pine_Dead'], p=(.38, .32, .22, .08)) if h > 5.5 else r.choice(['SM_Pine_Young', 'SM_Pine_B', 'SM_Pine_Slim']); me, full = kinds[k]
        o_ = bpy.data.objects.new('t', me); SC.collection.objects.link(o_); s = h * 1.25 / full; o_.scale = (s * .82, s * .82, s); o_.location = (p[0], p[1], float(snow_height(p[0], p[1]))); o_.rotation_euler = (0, 0, r.uniform(-.5, .5)); n += 1
    # the wood behind the wood, so that no picture ends in an empty field
    for a in range(230):
        r = np.random.default_rng(900 + a); x, y = r.uniform(-85, 85), r.uniform(-90, 60)
        if math.hypot(x - 2, y) < 42: continue
        k = r.choice(['SM_Pine_A', 'SM_Pine_B', 'SM_Pine_Slim']); me, full = kinds[k]; o_ = bpy.data.objects.new('t', me); SC.collection.objects.link(o_); s = r.uniform(.6, 1.1); o_.scale = (s, s, s); o_.location = (x, y, 0); o_.rotation_euler = (0, 0, r.uniform(-.5, .5))
    return n


def things(F):
    """stones, logs, the car, the boots that stayed"""
    st = simple('stone', (.075, .078, .085), .8); log = simple('log', (.035, .020, .012)); dark = simple('car', (.085, .095, .11), .85); capm = bpy.data.materials['snow']; boots = []
    import mathutils.noise as mn
    for c in F['c']:
        if c['k'] == 'sphere' and c['col'][0] > .25 and c['z'][2] > 15:
            V, T = ico(4); s = np.array((np.linalg.norm(c['x']), np.linalg.norm(c['y']), c['z'][2])) / 100; p = bl(c['o']); q = V * (1 + np.array([.22 * mn.fractal(Vector(v * 1.7 + p[:2].sum()), 1, 2, 4) for v in V])[:, None]); q[:, 2] = np.where(q[:, 2] > .72, .72 + (q[:, 2] - .72) * .3, q[:, 2]); q = q * s + p; mesh('stone', q, T, st)
            cap = V[:, 2] > .55; k = V.copy(); k = (V * 1.03 * np.array((1, 1, 1.0))); k = k * (1 + np.array([.22 * mn.fractal(Vector(v * 1.7 + p[:2].sum()), 1, 2, 4) for v in V])[:, None]); k[:, 2] = np.where(k[:, 2] > .72, .72 + (k[:, 2] - .72) * .3, k[:, 2]) + .10 * np.clip((V[:, 2] - .55) / .25, 0, 1)
            if s.max() > .45: mesh('cap', k * s + p, [t for t in T.tolist() if all(cap[v] for v in t)], capm)
        if c['k'] == 'box' and c['id'] == next((x['id'] for x in F['c'] if x['k'] == 'box' and x['z'][2] > 30), -1): CAR.append(c)
    f = next((c for c in F['c'] if c['k'] == 'cone' and c.get('em')), None)
    if f:
        p = bl(f['o']); p[2] = 0
        for i in range(9):
            a = i * .72 + .3 * (i % 2); r = .26 if i < 6 else .10; L = .56 if i < 6 else .40; d = np.array((math.cos(a), math.sin(a), 0)); cyl(p + d * (r + L / 2) * .9 + (0, 0, .055), p + d * (r - L / 2) * .9 + (0, 0, .13 + .03 * (i % 3)), .038 + .008 * (i % 3), log, EMB)
        for i in range(60): r = np.random.default_rng(i); a, q = r.uniform(0, 7), abs(r.normal(0, .17)); V, T = ico(1); mesh('ember', V * r.uniform(.012, .035) + p + (math.cos(a) * q, math.sin(a) * q, .02), T, EMB if r.random() < .75 else log)
    b = [c for c in F['c'] if c['k'] == 'cylinder' and 12.5 < c['z'][2] < 13.5]
    if b:
        o0 = np.mean([bl(c['o']) for c in b], 0); d = PO.unit(np.array((b[0]['x'][0], -b[0]['x'][1], 0))); an = math.atan2(d[1], d[0]) + math.pi / 2
        o = BOOTS.build(bpy); o.location = (o0[0], o0[1], -.016); o.rotation_euler = (0, 0, an)
    for c in CAR[:1]: car(c, dark, capm)
CAR = []


def ico(n):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return V, T
def cyl(a, b, r, m, tip=None):
    n = 14; d = PO.unit(b - a); s = PO.unit(np.cross(d, (.1, .2, 1))); q = np.cross(s, d); V, F = [], []; rs = np.linspace(0, 1, 7)
    for i, t in enumerate(rs):
        for j in range(n): g = 2 * math.pi * j / n; k = r * (1 + .12 * math.sin(3 * g + 5 * t) + .06 * math.sin(7 * g)); V.append(a + (b - a) * t + (s * math.cos(g) + q * math.sin(g)) * k)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(6) for j in range(n)] + [tuple(range(n))[::-1], tuple(range(6 * n, 7 * n))]; o = mesh('log', V, F, m)
    if tip: o.data.materials.append(tip); [setattr(p, 'material_index', 1) for p in o.data.polygons if min(p.vertices) >= 4 * n]
def car(c, m, snow):
    """the party's car is an Epic model that is not here: a plain dark one with snow on it, for the background only"""
    p = bl(c['o']); p[2] = 0; a = math.atan2(-c['x'][1], c['x'][0]); R = PO.rz(math.degrees(a)); prof = [(-2.35, .35), (-2.42, .75), (-2.30, 1.0), (-1.95, 1.62), (-1.75, 1.74), (.55, 1.74), (.95, 1.62), (1.45, 1.12), (2.15, .98), (2.38, .80), (2.42, .35)]; V, F = [], []; n = len(prof)
    for y, k in ((-.93, 1), (-.80, 0), (.80, 0), (.93, 1)):
        for x, z in prof: V.append(R @ np.array((x * (1 if k else 1), y * (1 if z < 1.1 else .82), z + (0 if k else .0))) + p)
    for i in range(3): F += [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for j in range(n - 1)]
    F += [tuple(range(n)), tuple(range(3 * n, 4 * n))[::-1]]; o = mesh('car', V, F, m, False); b = o.modifiers.new('b', 'BEVEL'); b.width = .07; b.segments = 3
    gl = simple('glass', (.008, .010, .013), .25)
    for y in (-.815, .815):
        for x0, x1 in ((-1.72, -.95), (-.88, -.05), (.02, .72)): mesh('pane', [R @ np.array(q) + p for q in ((x0, y * 1.12, 1.16), (x1 + (.22 if x1 > .7 else 0), y * 1.12, 1.16), (x1, y * 1.03, 1.60), (x0, y * 1.03, 1.60))], [(0, 1, 2, 3)], gl, False)
    for x0, x1, z, w in ((-1.9, .75, 1.76, .72), (1.35, 2.3, 1.06, .80)):
        nx, ny = 24, 14; V = [R @ np.array((x0 + (x1 - x0) * i / nx, w * (2 * j / ny - 1), z + (.10 * (1 - abs(2 * i / nx - 1) ** 6) * (1 - abs(2 * j / ny - 1) ** 6)) - (.10 * i / nx if z < 1.5 else 0))) + p for i in range(nx + 1) for j in range(ny + 1)]; mesh('cap', V, [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)], snow)
    for x in (-1.45, 1.5):
        for y in (-.9, .9): V, F = [], []; q = R @ np.array((x, y, .34)) + p; ax = R @ np.array((0, .11, 0)); cyl(q - ax, q + ax, .34, simple('tyre', (.01, .01, .011)))


# ---------- light
def emit(name, col, power):
    m, T, o = nodes(name); e = node(T, 'ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = power; T.links.new(e.outputs[0], o.inputs[0]); return m
EMB = emit('ember', (1, .17, .025), 9.); DARK = simple('faraway', (.010, .011, .013))
def lights(F, cam):
    w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; T = w.node_tree; T.nodes.clear(); o = node(T, 'ShaderNodeOutputWorld'); b = node(T, 'ShaderNodeBackground'); c = node(T, 'ShaderNodeTexCoord'); s = node(T, 'ShaderNodeSeparateXYZ'); r = node(T, 'ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.0068, .0116, .0228, 1); e[1].position = .55; e[1].color = (.0016, .0031, .0075, 1); T.links.new(c.outputs['Generated'], s.inputs[0]); T.links.new(s.outputs[2], r.inputs[0]); T.links.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1.; T.links.new(b.outputs[0], o.inputs[0])
    m = bpy.data.lights.new('moon', 'SUN'); m.energy = .34; m.color = (.52, .69, 1); m.angle = .025; q = bpy.data.objects.new('moon', m); SC.collection.objects.link(q)
    # the moon stands over the sea: whoever walks there walks into it, and it draws an edge on everybody
    q.rotation_euler = Vector((.50, .66, -.36)).to_track_quat('-Z', 'Y').to_euler(); fire = []
    f = next((c for c in F['c'] if c['k'] == 'point' and c['cd'] > 5), None)
    if f:
        for i, (z, p, r_) in enumerate(((.42, 24., .16), (.20, 10., .22))): l = bpy.data.lights.new('fire%d' % i, 'POINT'); l.energy = p; l.color = (1, .40, .115); l.shadow_soft_size = r_; k = bpy.data.objects.new('fire%d' % i, l); g = bl(f['o']); k.location = (g[0], g[1], z); SC.collection.objects.link(k); fire.append(k)
    return q, fire, f and bl(f['o'])


def flames(at):
    """the fire: tongues of light that turn and climb. Each is a thin skin that glows most where you look along it"""
    m, T, o = nodes('flame'); g = node(T, 'ShaderNodeAttribute'); g.attribute_name = 'h'; a = node(T, 'ShaderNodeNewGeometry'); mp = node(T, 'ShaderNodeVectorMath', operation='MULTIPLY_ADD'); mp.inputs[1].default_value = (9, 9, 3.6); n = node(T, 'ShaderNodeTexNoise', Scale=1., Detail=3.); L = T.links.new; L(a.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector'])
    r = node(T, 'ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (1, .52, .16, 1); e[1].position = 1; e[1].color = (.55, .05, .004, 1); x = e.new(.45); x.color = (1, .27, .045, 1); L(g.outputs['Fac'], r.inputs[0])
    s = node(T, 'ShaderNodeMath', operation='SUBTRACT'); L(n.outputs[0], s.inputs[0]); q = node(T, 'ShaderNodeMath', operation='MULTIPLY'); q.inputs[1].default_value = .62; L(g.outputs['Fac'], q.inputs[0]); L(q.outputs[0], s.inputs[1]); k = node(T, 'ShaderNodeMapRange'); k.inputs[1].default_value = .0; k.inputs[2].default_value = .42; L(s.outputs[0], k.inputs[0]); em = node(T, 'ShaderNodeEmission'); L(r.outputs[0], em.inputs[0]); st = node(T, 'ShaderNodeMath', operation='MULTIPLY'); st.inputs[1].default_value = 2.1; L(k.outputs[0], st.inputs[0]); L(st.outputs[0], em.inputs[1]); tp = node(T, 'ShaderNodeBsdfTransparent'); ad = node(T, 'ShaderNodeAddShader'); L(em.outputs[0], ad.inputs[0]); L(tp.outputs[0], ad.inputs[1]); L(ad.outputs[0], o.inputs[0]); obs = []
    R = np.random.default_rng(3)
    for i in range(8): nz, na = 15, 12; F = [(z * na + j, z * na + (j + 1) % na, (z + 1) * na + (j + 1) % na, (z + 1) * na + j) for z in range(nz - 1) for j in range(na)]; o_ = mesh('flame', np.zeros((nz * na, 3)), F, m); at_ = o_.data.attributes.new('h', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.repeat(np.linspace(0, 1, nz), na)); o_.visible_shadow = o_.visible_diffuse = False; obs.append((o_, R.uniform(0, 6.3), R.uniform(0, .13) if i else 0, R.uniform(.34, .62) if i else .72, R.uniform(.055, .085), R.uniform(0, 9)))
    def set_(t):
        mp.inputs[2].default_value = (0, 0, -4.4 * t)
        for o_, a, r, h, w, p in obs:
            nz, na = 15, 12; V = np.empty((nz, na, 3)); hh = h * (1 + .13 * math.sin(6.1 * t + p) + .07 * math.sin(11.3 * t + 2 * p))
            for z in range(nz):
                u = z / (nz - 1); rr = w * (1.0 + .9 * u) * (1 - u) ** .8 * (u + .12) ** .22 + .001; sx = u * u * .10 * math.sin(5.1 * t - 5 * u + p) + u * .03; sy = u * u * .10 * math.cos(4.3 * t - 4 * u + 2 * p); g = np.arange(na) * 2 * math.pi / na; k = rr * (1 + .3 * np.sin(2 * g + 6 * u - 8 * t + p)); V[z, :, 0] = at[0] + r * math.cos(a) * (1 - .6 * u) + sx + k * np.cos(g); V[z, :, 1] = at[1] + r * math.sin(a) * (1 - .6 * u) + sy + k * np.sin(g); V[z, :, 2] = .05 + hh * u
            o_.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); o_.data.update()
    return set_, [o[0] for o in obs]
def flicker(t): return 1 + .10 * math.sin(9.1 * t) + .08 * math.sin(14.7 * t + 1) + .06 * math.sin(23.3 * t + 2)


HAZE = []
def haze(per=38., col=(.0070, .0120, .0235)):
    """blown snow in the air: far things go pale and blue. In the materials, because real fog would take minutes per picture"""
    HAZE.clear()
    for m in bpy.data.materials:
        T = m.node_tree; o = next((n for n in T.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not o or not o.inputs[0].links or m.name.startswith(('flame', 'ember', 'tp')): continue
        s = o.inputs[0].links[0].from_socket; c = node(T, 'ShaderNodeCameraData'); p = node(T, 'ShaderNodeLightPath'); d = node(T, 'ShaderNodeMath', operation='DIVIDE'); d.inputs[1].default_value = -per; T.links.new(c.outputs['View Distance'], d.inputs[0]); x = node(T, 'ShaderNodeMath', operation='EXPONENT'); T.links.new(d.outputs[0], x.inputs[0]); y = node(T, 'ShaderNodeMath', operation='SUBTRACT'); y.inputs[0].default_value = 1; T.links.new(x.outputs[0], y.inputs[1]); z = node(T, 'ShaderNodeMath', operation='MULTIPLY'); T.links.new(y.outputs[0], z.inputs[0]); T.links.new(p.outputs['Is Camera Ray'], z.inputs[1])
        e = node(T, 'ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); HAZE.append(e.inputs[1]); mx = node(T, 'ShaderNodeMixShader'); T.links.new(z.outputs[0], mx.inputs[0]); T.links.new(s, mx.inputs[1])
        a = next((n for n in T.nodes if n.type == 'MIX_SHADER' and any(l.from_node.type == 'BSDF_TRANSPARENT' for l in n.inputs[1].links) and n.outputs[0].links and n.outputs[0].links[0].to_node in (o, mx)), None)
        if a: s2 = a.inputs[2].links[0].from_socket; T.links.new(s2, mx.inputs[1]); T.links.new(e.outputs[0], mx.inputs[2]); T.links.new(mx.outputs[0], a.inputs[2]); T.links.new(a.outputs[0], o.inputs[0])      # leaves are cut out first
        else: T.links.new(e.outputs[0], mx.inputs[2]); T.links.new(mx.outputs[0], o.inputs[0])
def wind(on):
    for i in HAZE: i.default_value = on


# ---------- the camera and the pictures
def camera(F):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); SC.collection.objects.link(o); SC.camera = o; aim(o, F); return o
def aim(o, F):
    a, b = bl(F['p']), bl(F['l']); o.location = a; o.rotation_euler = Vector(b - a).to_track_quat('-Z', 'Y').to_euler(); o.data.sensor_fit = 'HORIZONTAL'; o.data.angle = math.radians(F['fov']); o.data.clip_start = .05; o.data.clip_end = 400
def boxof(o, lo, hi, pad=.03):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    q = [w2c(SC, o, Vector((x, y, z))) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    if any(p.z < .05 for p in q): return 0, 0, 1, 1
    x, y = [p.x for p in q], [p.y for p in q]; return max(0, min(x) - pad), max(0, min(y) - pad * 1.6), min(1, max(x) + pad), min(1, max(y) + pad * 1.6)
def take(name, spp, box=None, z=False):
    r = SC.render; SC.cycles.samples = spp; r.use_border = r.use_crop_to_border = box is not None
    if box: r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = box
    r.filepath = OUT + '/_' + name + '.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath, check_existing=False); w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); os.remove(r.filepath); return p.reshape(h, w, 4)[::-1, :, :3].astype(np.float32)


def shot(n):
    global SC
    for x in list(bpy.data.objects): bpy.data.objects.remove(x)
    for m in list(bpy.data.materials):
        if m not in (EMB, DARK): bpy.data.materials.remove(m)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True) if False else None
    fs = [f for f in FRAMES if f['shot'] == n][::STEP]
    if 'only' in OPT: fs = [fs[int(float(k) * len(fs))] for k in OPT['only'].split(',')]
    F = fs[0]; cam = camera(F); ca = (bl(F['p']), bl(F['l'])); t0 = time.time()
    pr = []; seen = set()
    for c in F['c']:
        if c['k'] == 'sphere' and c['z'][2] < 1.2:
            p = bl(c['o']); k = (round(p[0], 2), round(p[1], 2))
            if k not in seen: seen.add(k); pr.append((p[0], p[1], math.atan2(-c['y'][1], c['y'][0]) if np.linalg.norm(c['y']) > np.linalg.norm(c['x']) else math.atan2(-c['x'][1], c['x'][0]), .05))
    # who has walked here in this shot leaves prints as well: they are in the snow from its first frame, under the feet that will make them, so only what lies ahead would show. Kept to the ones already passed
    ground(pr, ca, [bl(c['o'])[:2] for f in FRAMES if f['shot'] == n for c in f['c'] if c['k'] == 'person' and any(c['o'])]); conifers([c for c in F['c'] if c['k'] == 'cone' and not c.get('em')], ca); things(F); moon, fire, at = lights(F, ca); fl, fo = flames(at) if at is not None else (lambda t: 0, [])
    if at is not None:          # tips of a fire that burns under the picture would only flash up in it
        from bpy_extras.object_utils import world_to_camera_view as w2c
        bpy.context.view_layer.update(); v = w2c(SC, cam, Vector((at[0], at[1], .12)))
        if v.z > 0 and v.y < 0 and v.z < 3: [bpy.data.objects.remove(o) for o in fo]; fo = []; fl = lambda t: 0; at = None
    who = {}
    for f in fs:
        for c in f['c']:
            if c['k'] == 'person' and any(c['o']) and not c.get('sit') and c['who'] not in who: who[c['who']] = Person(FAR.get(c['who'], c['who']), bool(c.get('bare')), c['who'] in FAR)
    here = lambda f: {c['who']: c for c in f['c'] if c['k'] == 'person' and any(c['o']) and not c.get('sit')}
    haze(); r = SC.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W, H; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '16'; r.use_persistent_data = True; cy = SC.cycles; cy.device = 'CPU'; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_prefilter = 'NONE'; cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.glossy_bounces = 1; cy.transparent_max_bounces = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.sample_clamp_indirect = 2; cy.caustics_reflective = cy.caustics_refractive = False; SC.view_settings.view_transform = 'Raw'
    # who lies still all through is part of the background
    still = {w for w in who if all(here(f).get(w, {}).get('mv') == 'lie' for f in fs)}
    print('shot', n, 'built', round(time.time() - t0, 1), 's', list(who), flush=True)
    full = 'whole' in OPT; bgm = bgf = None; meta = []
    def seen_by(p): b = boxof(cam, p.lo, p.hi); return b if b[2] - b[0] > .004 and b[3] - b[1] > .004 and b[0] < .999 and b[1] < .999 and b[2] > .001 and b[3] > .001 else None
    if not full:
        for w_, p in who.items():
            if w_ in still: p.show(here(F)[w_], F['t'], 1., 0.)
            else: p.hide(True)
        for o in fo: o.hide_render = True
        for l in fire: l.hide_render = True
        bgm = take('bgm', SPP * 3)
        for l in fire: l.hide_render = False
        moon.hide_render = True; bg = SC.world.node_tree.nodes['Background']; k = bg.inputs[1].default_value; bg.inputs[1].default_value = 0; wind(0); bgf = take('bgf', SPP * 3); bg.inputs[1].default_value = k; wind(1); moon.hide_render = False; print('background', round(time.time() - t0, 1), 's', flush=True)
        for o in fo: o.hide_render = False
    depth = None
    for i, f in enumerate(fs):
        t = f['t']; h = here(f); aim(cam, f); fl(t); q = flicker(t); boxes = []
        t1 = time.time()
        for l, e in zip(fire, (24., 10.)): l.data.energy = e * q
        for w_, p in who.items():
            if w_ in still and not full: continue
            on = w_ in h; p.hide(not on)
            if not on: continue
            lid, jaw = ACT(w_, f); p.show(h[w_], t, lid, jaw); b = seen_by(p)
            if b: boxes.append(shade(b, p, cam))
        if at is not None: b = boxof(cam, np.array((at[0] - .3, at[1] - .3, 0)), np.array((at[0] + .3, at[1] + .3, 1.0)), .012); boxes += [b] if b[2] > b[0] + .003 and b[3] > b[1] + .003 and b[0] < 1 and b[2] > 0 and (b != (0, 0, 1, 1)) else []
        TP = time.time() - t1; t1 = time.time()
        if 'close' in OPT:          # a portrait, to look at a face
            p = who[OPT['close']]; o_ = next(x for x in p.parts if x[1] == 'face')[0]; v = np.empty(len(o_.data.vertices) * 3, np.float32); o_.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)[p.Z['eye_v']]; e = v.mean(0); c_ = h[OPT['close']]; d = np.array((c_['x'][0], -c_['x'][1], 0.)); sd = np.array((d[1], -d[0], 0)) * float(OPT.get('side', .4)); aim(cam, dict(p=[(e + (PO.unit(d + sd)) * .8)[0] * 100, -(e + PO.unit(d + sd) * .8)[1] * 100 + Y0, e[2] * 100 + 2], l=[e[0] * 100, -e[1] * 100 + Y0, e[2] * 100 - 3], fov=24))
        if full: img = take('f', SPP)
        else:
            img = bgm + bgf * q
            for b in join(boxes):
                x0, y0, x1, y1 = b; a = take('f', SPP, b); hh, ww = a.shape[:2]; X = int(round(x0 * W)); Y = int(round((1 - y1) * H)); X = min(X, W - ww); Y = min(max(Y, 0), H - hh); m = np.ones((hh, ww), np.float32); e = 10
                for k in range(e):
                    v = (k + .5) / e
                    if X > 0: m[:, k] *= v
                    if X + ww < W: m[:, -1 - k] *= v
                    if Y > 0: m[k] *= v
                    if Y + hh < H: m[-1 - k] *= v
                img[Y:Y + hh, X:X + ww] = img[Y:Y + hh, X:X + ww] * (1 - m[..., None]) + a * m[..., None]
        TT = time.time() - t1
        np.save(OUT + '/s%d_%04d.npy' % (n, i), img.astype(np.float16)); meta.append(dict(t=t, shot=n, i=i, p=f['p'], l=f['l'], fov=f['fov'], fade=f['fade']))
        if i % 12 == 0: print('  ', n, i, '/', len(fs), 'pose', round(TP, 2), 'take', round(TT, 2), round(time.time() - t0, 1), 's', [round((b[2] - b[0]) * (b[3] - b[1]), 2) for b in join(boxes)], flush=True)
    json.dump(meta, open(OUT + '/s%d.json' % n, 'w'))


def shade(b, p, cam):
    """room for the shadow, which falls away from the moon and away from the fire"""
    lo, hi = p.lo.copy(), p.hi.copy(); lo[2] = min(lo[2], 0); c = (lo + hi) / 2; h = hi[2]
    for d in ((.55 * h * 1.35, .62 * h * 1.35),): lo[:2] = np.minimum(lo[:2], c[:2] + d); hi2 = np.maximum(hi[:2], c[:2] + d)
    q = boxof(cam, np.r_[np.minimum(p.lo[:2], c[:2] + d), 0], np.r_[np.maximum(p.hi[:2], c[:2] + d), .05], .01); return (min(b[0], q[0]), min(b[1], q[1]), max(b[2], q[2]), max(b[3], q[3])) if q != (0, 0, 1, 1) else (0, 0, 1, 1) if b == (0, 0, 1, 1) else b
def join(bs):
    bs = [list(b) for b in bs]; go = True
    while go:
        go = False
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                a, b = bs[i], bs[j]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]: bs[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]; del bs[j]; go = True; break
            if go: break
    return [tuple(b) for b in bs]
def ACT(who, f):
    """eyelids and jaw. The game does this with the real face rig; here only enough that nobody stares"""
    c = next(c for c in f['c'] if c['k'] == 'person' and c['who'] == who and any(c['o'])); t = f['t']; m = c.get('mv', ''); mt = c.get('mt', 0); bl_ = max(0, 1 - abs(((t * 1.0 + len(who)) % 3.7) - .1) / .09)
    if m in ('lie', 'watch_doze'): return 1., 0.
    if m == 'watch_wake': return max(1 - max(0, mt - .5) * 1.6, bl_, .12) if mt < 2 else max(.05, bl_), 0. if mt < 2.2 else .12
    if m.startswith('called'): u = max(0, mt - 2.2) if m == 'called_wake' else 0; talk = .5 * abs(math.sin(9 * mt)) * (1 if 1.6 < mt < 3.0 else 0) if m == 'called_answer' else 0; return .42 * (1 - min(1, u)), talk
    if m == 'call_her': return bl_, .55 * max(0, math.sin(7 * mt)) if .3 < mt < 1.7 else .05
    return max(.06, bl_), 0.


for n in SHOTS: shot(n)
