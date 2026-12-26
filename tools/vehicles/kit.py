"""Modelling helpers for our own vehicles. Metres, X forward, Y to the left, Z up, the origin on the ground in the middle.

Panels are cut from flat outlines and bent over a surface, with rounded edges and real thickness, so doors have gaps and light runs along the edges.
"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import Polygon, Point, box as sbox
from shapely.prepared import prep

WORK = os.path.expanduser(os.environ.get('VEHICLE_WORK', '~/vehicle-work')) + '/'
os.makedirs(WORK, exist_ok=True)
GROUP = ['main']                 # the mesh that new pieces go to
MATS = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()


def mat(name):
    if name not in MATS: MATS[name] = bpy.data.materials.new(name)
    return MATS[name]


def add(verts, faces, m, smooth=True, bevel=0, seg=2, angle=35, fix=True):
    me = bpy.data.meshes.new('p')
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces])
    o = bpy.data.objects.new('p', me)
    bpy.context.collection.objects.link(o)
    me.materials.append(mat(m))
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    if fix: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
        bmesh.ops.bevel(bm, geom=ed, offset=bevel, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    o['group'] = GROUP[0]
    return o


def move(o, loc=(0, 0, 0), rot=(0, 0, 0)):
    o.data.transform(Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4())
    return o


def box(c, s, m, bevel=.006, rot=(0, 0, 0), seg=2, taper=None):
    x, y, z = [a / 2 for a in s]
    tx, ty = taper or (1, 1)
    V = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x * tx, -y * ty, z), (x * tx, -y * ty, z), (x * tx, y * ty, z), (-x * tx, y * ty, z)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return move(add(V, F, m, bevel=min(bevel, min(s) * .45), seg=seg), c, rot)


def basis(d):
    d = Vector(d).normalized()
    a = Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))
    u = a.cross(d).normalized()
    return u, d.cross(u), d


def lathe(profile, at, axis, m, n=32, cap=True):
    """profile: (radius, distance along the axis)"""
    u, v, d = basis(axis); at = Vector(at); V = []; F = []; k = len(profile)
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, h in profile: V.append(at + d * h + (u * math.cos(a) + v * math.sin(a)) * r)
    for i in range(n):
        for j in range(k - 1):
            F.append((i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j))
    if cap:
        for j in (0, k - 1):
            if profile[j][0] > 1e-5: F.append([i * k + j for i in range(n)])
    return add(V, F, m)


def cyl(a, b, r, m, n=20, bevel=.004, r2=None):
    a, b = Vector(a), Vector(b); L = (b - a).length; r2 = r if r2 is None else r2; e = min(bevel, r * .4, L * .4)
    return lathe([(0, 0), (r - e, 0), (r - e * .3, e * .3), (r, e), (r2, L - e), (r2 - e * .3, L - e * .3), (r2 - e, L), (0, L)], a, b - a, m, n)


def smooth_path(P, rad, n=6):
    P = [Vector(p) for p in P]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        r = min(rad, (a - b).length * .45, (c - b).length * .45)
        p, q = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        for i in range(n + 1):
            t = i / n; out.append(p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t)
    return out + [P[-1]]


def sweep(path, section, m, up=(0, 0, 1), closed=True, caps=True, smooth=True, bevel=0):
    """section: (side, up) points carried along a path without twisting"""
    P = [Vector(p) for p in path]; V = []; F = []; k = len(section); up = Vector(up)
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        s = up.cross(t)
        s = s.normalized() if s.length > 1e-4 else Vector((0, 1, 0))
        w = t.cross(s)
        # keep the thickness through a bend
        if 0 < i < len(P) - 1:
            c = max(.5, math.sqrt(max(.01, (1 + (P[i] - P[i - 1]).normalized().dot((P[i + 1] - P[i]).normalized())) / 2)))
        else: c = 1
        for a, b in section: V.append(p + s * a + w * (b / c if abs(t.dot(up)) < 2 else b))
    for i in range(len(P) - 1):
        for j in range(k if closed else k - 1):
            F.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))
    if caps and closed: F += [list(range(k)), [(len(P) - 1) * k + j for j in range(k)]]
    return add(V, F, m, smooth=smooth, bevel=bevel)


def tube(path, r, m, bend=.05, n=10):
    P = smooth_path(path, bend) if len(path) > 2 and bend > .001 else path
    # frame carried along, so that it works in every direction
    P = [Vector(p) for p in P]; V = []; F = []; u = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = basis(t)[0] if u is None else (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        V += [p + (u * math.cos(a) + w * math.sin(a)) * r for a in np.arange(n) * 2 * math.pi / n]
    for i in range(len(P) - 1):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    return add(V, F + [list(range(n)), [(len(P) - 1) * n + j for j in range(n)]], m)


# ---------------------------------------------------------------- panels
ROUND_IN = False          # the first vehicles were fitted with edges rounded outwards by r. True: a panel keeps its outline (tools/props)


def poly(pts, r=.03, holes=()):
    p = Polygon(pts)
    if r: p = p.buffer(-r).buffer(r, quad_segs=6); p = p.buffer(r, quad_segs=6).buffer(-r, quad_segs=6)
    for h in holes: p = p.difference(h)
    return p


def ring(c, step):
    q = np.array(c.coords)[:-1]; out = []
    for a, b in zip(q, np.roll(q, -1, 0)):
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
        out += [a + (b - a) * i / k for i in range(k)]
    keep = [out[0]]
    for p in out[1:]:
        if np.linalg.norm(p - keep[-1]) > 2e-4: keep.append(p)
    return np.array(keep)


def panel(shape, surf, thick, m, r=.004, step=.08, back=True):
    """Cuts `shape` (a shapely polygon in u,v) out of sheet that follows surf(u,v) -> xyz. The outside is on the side of du x dv."""
    if hasattr(shape, 'geoms'): return [panel(g, surf, thick, m, r, step, back) for g in shape.geoms if g.area > 1e-4][0]
    rings = []
    for q in [shape.exterior] + list(shape.interiors):
        p = ring(q, step); hole = len(rings) > 0 or not ROUND_IN
        ar = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
        if (ar < 0) != hole: p = p[::-1]
        a, b = p - np.roll(p, 1, 0), np.roll(p, -1, 0) - p
        n1 = np.stack([-a[:, 1], a[:, 0]], 1) / np.linalg.norm(a, axis=1)[:, None]
        n2 = np.stack([-b[:, 1], b[:, 0]], 1) / np.linalg.norm(b, axis=1)[:, None]
        n = n1 + n2; n /= np.linalg.norm(n, axis=1)[:, None].clip(.5)
        rings.append((p, n))
    def at(P, depth):
        P = np.atleast_2d(P); e = 1e-4
        S = np.array([surf(u, v) for u, v in P], float)
        du = np.array([surf(u + e, v) for u, v in P], float) - S; dv = np.array([surf(u, v + e) for u, v in P], float) - S
        N = np.cross(du, dv); N /= np.linalg.norm(N, axis=1)[:, None]
        return S - N * depth
    def cap(rs, depth, flip):
        pts, ed = [], []
        for q in rs:
            k = len(pts); pts += [tuple(x) for x in q]; ed += [(k + i, k + (i + 1) % len(q)) for i in range(len(q))]
        nb = len(pts); core = prep(shape.buffer(-r - step * .45)); x0, y0, x1, y1 = shape.bounds
        for x in np.arange(x0 + step / 2, x1, step):
            for y in np.arange(y0 + step / 2, y1, step):
                if core.contains(Point(x, y)): pts.append((x, y))
        v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts], ed, [], 0, 1e-7)
        v = np.array([(a.x, a.y) for a in v]); full = prep(shape)
        f = [t for t in f if full.contains(Point(v[list(t)].mean(0)))]
        f = [t if (v[t[1]][0] - v[t[0]][0]) * (v[t[2]][1] - v[t[0]][1]) > (v[t[1]][1] - v[t[0]][1]) * (v[t[2]][0] - v[t[0]][0]) else t[::-1] for t in f]
        return at(v, depth), [t[::-1] for t in f] if flip else f
    V, F = [], []
    def put(v, f):
        k = sum(map(len, V)); V.append(np.asarray(v)); F.extend([tuple(i + k for i in t) for t in f])
    put(*cap([p + n * r for p, n in rings], 0, False))
    prof = [(1, 0), (.293, .293), (0, 1)]           # inwards, down: a quarter round
    for p, n in rings:
        L = [at(p + n * r * a, r * b) for a, b in prof]
        if thick > r: L.append(at(p, thick))
        k = len(p)
        put(np.vstack(L), [(j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k)[::1 if ROUND_IN else -1] for j in range(len(L) - 1) for i in range(k)])
    if back: put(*cap([p for p, n in rings], thick, True))
    return add(np.vstack(V), F, m, fix=False)


def plate(pts, axis, at, thick, m, r=.02, edge=.003, holes=(), step=.3):
    """Flat sheet: pts in the two other axes; `at` is the outer face on `axis` ('x','y','z', with '-' the other way round)"""
    s = -1 if axis[0] == '-' else 1; a = axis[-1]
    # the outside has to look along +axis (or -axis)
    if a == 'x': f = (lambda u, v: (at, u, v)) if s > 0 else (lambda u, v: (at, -u, v))
    if a == 'y': f = (lambda u, v: (-u, at, v)) if s > 0 else (lambda u, v: (u, at, v))
    if a == 'z': f = (lambda u, v: (u, v, at)) if s > 0 else (lambda u, v: (u, -v, at))
    k = {'x': s, 'y': -s, 'z': 1}[a]
    q = [((k * p[0], p[1]) if a != 'z' else (p[0], s * p[1])) for p in pts]
    hs = [Polygon([((k * x, y) if a != 'z' else (x, s * y)) for x, y in np.array(h.exterior.coords)]) for h in holes]
    return panel(poly(q, r, hs), f, thick, m, edge, step)


def rect(x0, y0, x1, y1, r=.02): return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r)


def mirror(objs):
    out = []
    for o in objs:
        c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c)
        c.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); c.data.flip_normals(); out.append(c)
    return out


class both:
    """everything made inside is also made on the other side"""
    def __enter__(self): self.old = set(bpy.data.objects)
    def __exit__(self, *a):
        if not a[0]: mirror([o for o in bpy.data.objects if o not in self.old])


def bolt(at, axis, r=.012, m='steel'):
    a = Vector(axis).normalized()
    return lathe([(0, r * .8), (r * .8, r * .8), (r, r * .55), (r, 0)], at, a, m, 6, cap=False)


def text(s, size, m, place, depth=.0006, align='CENTER'):
    """painted letters. place: function (u, v) -> xyz a hair above the panel"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.resolution_u = 4
    f = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
    if os.path.exists(f): c.font = bpy.data.fonts.load(f)
    o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    V = [place(v.co.x, v.co.y) for v in me.vertices]
    o = add(V, [tuple(p.vertices) for p in me.polygons], m, fix=False); o['letters'] = 1; return o


def noise3(p, s, seed=0):
    from mathutils import noise
    return noise.noise(Vector(p) * s + Vector((seed * 7.3, seed * 3.1, seed * 1.7)))


def rough(shape, amp=.10, size=2.5, seed=0):
    """an outline with bays and tongues, as snow breaks off"""
    p = ring(shape.exterior, .05); c = np.array(shape.centroid.coords[0]); out = []
    for q in p: d = (q - c) / np.linalg.norm(q - c); out.append(q - d * amp * (.5 + noise3((*q, seed), size, seed) + .6 * noise3((*q, seed), size * 2.7, seed + 1)))
    g = Polygon(out).buffer(-.012).buffer(.024).buffer(-.012); return max(g.geoms, key=lambda a: a.area) if hasattr(g, 'geoms') else g


def drift(shape, base, m='snow', h=.05, step=.035, edge=.06, seed=0, lump=.35, lean=(0, 0), soft=False):
    """Snow lying on something: thickest in the middle, rounded at the rim. base(u,v) -> xyz of what it lies on"""
    x0, y0, x1, y1 = shape.bounds; pts, ed = [], []
    c = ring(shape.exterior, step); pts = [tuple(p) for p in c]; ed = [(i, (i + 1) % len(c)) for i in range(len(c))]
    core = prep(shape.buffer(-step * .4))
    for x in np.arange(x0 + step / 2, x1, step):
        for y in np.arange(y0 + step / 2, y1, step):
            if core.contains(Point(x, y)): pts.append((x, y))
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts], ed, [], 0, 1e-7); full = prep(shape)
    V = []
    for a in v:
        d = shape.boundary.distance(Point(a.x, a.y)); q = min(1, d / edge); q = q * q * (3 - 2 * q) if soft else math.sqrt(max(0, 1 - (1 - q) ** 2))
        b = Vector(base(a.x, a.y)); n = noise3(b, 3.2, seed) + .5 * noise3(b, 9, seed)
        V.append(b + Vector((lean[0], lean[1], 1)) * (q * h * (1 + lump * n)) - Vector((0, 0, .004)))
    F = [t for t in f if full.contains(Point(np.mean([(v[i].x, v[i].y) for i in t], 0)))]
    F = [t if (v[t[1]] - v[t[0]]).cross(v[t[2]] - v[t[0]]) > 0 else t[::-1] for t in F]
    return add(V, F, m, fix=False)
