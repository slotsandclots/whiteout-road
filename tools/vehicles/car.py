"""What cars and vans share: wheels, windows, seats, dashboards, lamps, lying snow, icicles."""
from kit import *
from snowplow import lamp, cushion, clod
RNG = np.random.default_rng(5)


def grp(n): GROUP[0] = n


def side(ys, off=0):
    """a side panel's surface: ys(x, z) is half the width there. Panels are drawn with x turned round (see P2)"""
    return lambda u, v: (-u, ys(-u, v) + off, v)
def P2(pts, r=.03, holes=()): return poly([(-x, z) for x, z in pts], r, holes)
def disc(x, z, r): return Point(-x, z).buffer(r, quad_segs=12)


def pane(op, surf, m='glass', w=.016, seal='rubber', body='body'):
    """rubber round an opening and the pane in it. surf(off) -> surface"""
    panel(op.buffer(.010).difference(op.buffer(-w)), surf(.003), .018, seal, .003, .12)
    grp('trans'); panel(op.buffer(-w + .005), surf(-.005), .005, m, .001, .16, back=False); grp(body)


class part:
    """what is made inside becomes a mesh of its own when the vehicle is exported (MOVING says where it turns)"""
    def __init__(self, n): self.n = n
    def __enter__(self): self.old = set(bpy.data.objects)
    def __exit__(self, *a):
        for o in bpy.data.objects:
            if o not in self.old and 'part' not in o.data.attributes: o.data.attributes.new('part', 'INT', 'FACE').data.foreach_set('value', [self.n] * len(o.data.polygons))


def onto(*names):
    """height of what has been built so far, looked down on: snow lies on whatever is there"""
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for o in bpy.data.objects:
        if o.get('group') in names: k = len(V); V += [v.co.copy() for v in o.data.vertices]; F += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
    T = BVHTree.FromPolygons(V, F)
    def f(x, y, low=-9):
        p = T.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1)))[0]; return (x, y, max(low, p.z if p else low))
    return f


def dome(x0, x1, hw, z0, h, m, e=.16, ev=.30, n=112, k=11, front=0, crown=.0):
    """roof: rounded box from z0 up. front: how far the front leans back at the top"""
    V, F = [], []; cx, a = (x0 + x1) / 2, (x1 - x0) / 2; sg = lambda c, q: math.copysign(abs(c) ** q, c)
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = sg(math.cos(t), e), sg(math.sin(t), e)
        for j in range(k):
            f = math.pi / 2 * j / (k - 1); r = math.cos(f) ** ev if j < k - 1 else 0; q = math.sin(f) ** (ev * 1.25)
            x = cx + a * c * r; x -= front * q * max(0, (x - cx) / a); y = hw * s * r; V.append((x, y, z0 + h * q + crown * (1 - (y / hw) ** 2)))
    for i in range(n):
        for j in range(k - 1): F.append((i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1))
    return add(V, F, m)


def wheel(name, x, y, R, w, style='steel', rim=None):
    """one tyre and rim standing at x, y (outside towards +y)"""
    grp(name); rim = rim or R * .60; h = w / 2; c = (x, y, R)
    T = [(rim + .004, -h * .80), (rim + .02, -h * .93), ((rim + R) / 2, -h), (R - .035, -h * .93), (R - .012, -h * .80)]; g = []
    for a in (-.45, 0, .45): g += [(R, (a - .17) * h), (R - .009, (a - .15) * h), (R - .009, (a + .15) * h), (R, (a + .17) * h)]
    lathe(T + [(R - .002, -h * .68)] + [(r, q) for r, q in g if True] + [(R - .002, h * .68)] + [(r, -q) for r, q in T[::-1]], c, (0, 1, 0), 'rubber', 64, cap=False)
    n = 52; V, F = [], []
    for s in (-1, 1):
        for i in range(n):
            a0 = 2 * math.pi * (i + (0 if s < 0 else .5)) / n; a1 = a0 + 2 * math.pi / n * .66; b = len(V)
            for a in (a0, a1):
                for r, q in ((R - .022, .90), (R + .002, .82), (R + .003, .66), (R - .012, .64)): V.append((x + math.cos(a) * r, y + s * q * h, R + math.sin(a) * r))
            F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7)]
    add(V, F, 'rubber', smooth=False)
    ym = (rim + R) / 2 + .004; yy = lambda r: y + h * (.93 + .07 * math.sin(math.pi * min(1, max(0, (r - rim - .02) / (R - rim - .055))))) + .0008
    for word, a0 in (('NORTHWAY', math.pi / 2), ('NORTHWAY', -math.pi / 2)):
        for d, m in ((.0003, 'rubber'), (.0026, 'tyreletter')): text(word, (R - rim) * .30, m, lambda u, v: (x - math.cos(a0 - u / ym) * (ym + v), yy(ym + v) + d, R + math.sin(a0 - u / ym) * (ym + v)))
    for r in (rim + .026, R - .040): lathe([(r - .002, 0), (r, .0024), (r + .002, 0)], (x, yy(r) - .001, R), (0, 1, 0), 'rubber', 64, cap=False)
    lathe([(rim - .006, -h * .82), (rim + .004, -h * .86), (rim + .006, -h * .78), (rim - .006, -h * .5), (rim - .016, 0), (rim - .006, h * .6), (rim + .006, h * .80), (rim + .004, h * .87), (rim - .006, h * .84), (rim - .016, h * .55)], c, (0, 1, 0), 'rim' if style != 'chrome' else 'chrome', 48, cap=False)
    if style == 'steel':
        ho = [Point(rim * .74 * math.cos(a), rim * .74 * math.sin(a)).buffer(rim * .085, quad_segs=5) for a in np.arange(8) * math.pi / 4]; sh = Point(0, 0).buffer(rim - .012, quad_segs=14)
        for q in ho: sh = sh.difference(q)
        dep = lambda r: h * (.10 + .55 * max(0, 1 - (r / rim / .62) ** 4)); panel(sh, lambda u, v: (x - u, y + dep(math.hypot(u, v)), R + v), .008, 'rim', .002, .022)
        for i in range(8): a = (i + .5) * math.pi / 4; bolt((x + rim * .42 * math.cos(a), y + dep(rim * .42), R + rim * .42 * math.sin(a)), (0, 1, 0), .013, 'bare')
        lathe([(rim * .30, 0), (rim * .29, .02), (rim * .22, .035), (0, .04)], (x, y + dep(0) - .004, R), (0, 1, 0), 'chrome', 28, cap=False)
    else:           # a full chrome cover with fine spokes
        k = 40; V, F = [], []; pr = [(1.0, .80), (.92, .86), (.84, .74), (.50, .70), (.36, .86), (.22, .92), (0, .93)]; n = k * 4
        for i in range(n):
            a = 2 * math.pi * i / n; q = (0, .055, 0, -.02)[i % 4]
            for r, d in pr: V.append((x + math.cos(a) * r * (rim + .002), y + h * (d + (q if .45 < r < .86 else 0)), R + math.sin(a) * r * (rim + .002)))
        m = len(pr)
        for i in range(n):
            for j in range(m - 1): F.append((i * m + j, i * m + j + 1, (i + 1) % n * m + j + 1, (i + 1) % n * m + j))
        add(V, F, 'chrome')
    # packed snow: in the tread, and in the bottom of the rim
    V, F, n, q = [], [], 160, 9
    for i in range(n):
        a = 2 * math.pi * i / n
        for j in range(q): t = -.88 + 1.76 * j / (q - 1); p = (x + math.cos(a) * R, y + t * h, R + math.sin(a) * R); r = R - .006 - .016 * abs(t) ** 6 + .008 * min(.4, noise3(p, 9, 3) + .4 * noise3(p, 30, 4)); V.append((x + math.cos(a) * r, p[1], R + math.sin(a) * r))
    add(V, [(i * q + j, i * q + j + 1, (i + 1) % n * q + j + 1, (i + 1) % n * q + j) for i in range(n) for j in range(q - 1)], 'packsnow')
    cyl((x, y - h * .9, R), (x, y - h * .1, R), rim * .72, 'steel', 24, .008)


def arch(x, z, r, y0, y1, m='steel'):
    """wheel house"""
    V, F = [], []; n = 20
    for i in range(n + 1):
        a = math.radians(-12 + 204 * i / n)
        for y in (y0, y1): V.append((x + r * math.cos(a), y, z + r * math.sin(a)))
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; b = len(V); V += [(x, y0, z)]; F += [(b, 2 * i, 2 * i + 2) for i in range(n)]
    o = add(V, F, m, fix=False); me = o.data.copy(); me.flip_normals(); d = bpy.data.objects.new('p', me); d['group'] = GROUP[0]; bpy.context.collection.objects.link(d); return o


def headlight(shape, surf, body='body', deep=.055, n=22):
    """a lamp behind ribbed glass: bright bowl, bulb with its cap. surf(off): the surface the glass lies in"""
    x0, y0, x1, y1 = shape.bounds; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; V, F = [], []; grp(body); f = surf(0); S = shape.buffer(-.002); q = ring(S.exterior, .012); k = 7
    nrm = (Vector(f(cx + .001, cy)) - Vector(f(cx, cy))).cross(Vector(f(cx, cy + .001)) - Vector(f(cx, cy))).normalized()
    for t in np.linspace(1, .06, k): V += [Vector(f(cx + (a - cx) * t, cy + (b - cy) * t)) - nrm * (.006 + deep * (1 - t ** 2)) for a, b in q]
    m = len(q); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(k - 1) for j in range(m)]; o = add(V, F, 'chrome', fix=False)
    if o.data.polygons[0].normal.dot(nrm) < 0 and o.data.polygons[-1].normal.dot(nrm) < 0: o.data.flip_normals()
    c = Vector(f(cx, cy)); lathe([(.011, 0), (.013, .012), (.013, .024), (.008, .032), (0, .034)], c - nrm * (deep + .004), nrm, 'lens', 18); lathe([(0, .0385), (.0125, .0375), (.0135, .030), (.0125, .028)], c - nrm * (deep + .004), nrm, 'chrome', 18, cap=False)
    grp('trans'); w = x1 - x0; panel(S, lambda u, v: Vector(f(u, v)) + nrm * (.0018 * math.sin((u - x0) / w * math.pi * 2 * n) * (1 if abs(v - cy) < (y1 - y0) * .42 else 0)), .004, 'headglass', .0015, .0055, back=False); grp(body)


def handle(x, y, z, L=.15, m='chrome'):
    box((x, y - .006, z), (L + .03, .016, .055), 'black', .006); tube([(x - L / 2, y - .005, z), (x - L / 2, y + .022, z), (x + L / 2, y + .022, z), (x + L / 2, y - .005, z)], .008, m, .015, 8)


def mirror_(x, y, z, w=.17, h=.24, m='plastic'):
    tube([(x + .02, y - .16, z - .06), (x, y - .02, z - .03)], .014, m); box((x, y + w * .2, z), (.075, w, h), m, .025, (0, 0, -10), 3); box((x - .039, y + w * .2 - .003, z), (.004, w * .86, h * .86), 'mirror', .001, (0, 0, -10))


def seat(x, y, hip, w=.50, back=.62, head=True, rake=11, m='vinyl', floor=None):
    """hip: height of the hips of whoever sits there, x: where they are"""
    top = hip - .085; cushion((x + .04, y, top - .065), (.50, w, .14), (0, -5, 0), m)
    s = math.radians(rake); b = Vector((x - .235, y, top + .02)); L = back; c = b + Vector((-math.sin(s), 0, math.cos(s))) * L / 2
    cushion(c, (L, w, .13), (0, 90 - rake, 0), m, tufts=5); box(c + Vector((-.055, 0, 0)), (.03, w * .86, L * .8), 'plastic', .014, (0, -rake, 0), 3)
    if head: t = b + Vector((-math.sin(s), 0, math.cos(s))) * (L + .12); cushion(t, (.17, w * .52, .09), (0, 90 - rake, 0), m, tufts=1); [tube([t + Vector((.01, q, -.16)), t + Vector((0, q, -.02))], .006, 'chrome', n=8) for q in (-.06, .06)]
    if floor is not None: box((x + .02, y, (floor + top - .12) / 2), (.40, w * .8, top - .12 - floor), 'plastic', .015)


def dashboard(x, hw, top, y, floor, wood=False, wx=None, deep=.34):
    """x: the edge towards the driver, y: the driver's side"""
    prof = [(x + deep, top), (x + .12, top + .03), (x + .02, top + .01), (x - .015, top - .05), (x + .01, top - .20), (x + .09, top - .28), (x + deep, top - .30)]; k = len(prof)
    V = [(a, s * hw, z) for s in (-1, 1) for a, z in prof]; add(V, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)] + [tuple(range(k)), tuple(range(k, 2 * k))], 'plastic', bevel=.012, seg=3, angle=20)
    fx = x - .012; box((x + .045, y, top + .035), (.15, .44, .08), 'plastic', .028, (0, -6, 0), 3); box((fx - .008, y, top - .035), (.02, .40, .12), 'gaugeplate', .008, (0, -6, 0))
    for d, z, r in ((.09, -.03, .046), (-.09, -.03, .046), (0, -.005, .022), (0, -.062, .022)):
        lathe([(r, 0), (r + .005, .002), (r + .005, .010), (r, .010), (r - .002, .003), (0, .003)], (fx - .019, y + d, top + z), (-1, 0, .10), 'chrome', 24, cap=False); lathe([(0, .0045), (r - .002, .0045)], (fx - .019, y + d, top + z), (-1, 0, .10), 'gauge', 24, cap=False)
        tube([(fx - .025, y + d, top + z), (fx - .025, y + d + r * .5, top + z + r * .5)], .0013, 'needle', n=4)
    if wood: box((fx - .003, -y * .55, top - .075), (.02, hw * 1.02, .10), 'wood', .006, (0, 4, 0))
    box((fx - .008, 0, top - .09), (.02, .20, .06), 'black', .004, (0, 4, 0)); box((fx - .019, 0, top - .085), (.004, .10, .022), 'screen', .001)
    for q in (-.075, .075): cyl((fx - .015, q, top - .09), (fx - .034, q, top - .088), .012, 'chrome', 14)
    for q in range(6): box((fx + .002, -.09 + q * .036, top - .16), (.018, .016, .026), 'plastic', .003)
    for q in (-hw * .87, -hw * .30, hw * .93): box((fx - .004, q, top - .045), (.012, .12, .06), 'black', .004); [box((fx - .010, q, top - .067 + i * .015), (.008, .11, .004), 'plastic', .001) for i in range(4)]
    wx = wx or x - .13; c = Vector((wx, y, top + .035)); ax = Vector((-.90, 0, .45)).normalized(); u, v, d = basis(ax); R = .185; n = 40
    tube([c + (u * math.cos(a) + v * math.sin(a)) * R for a in np.arange(n + 1) * 2 * math.pi / n], .0135, 'plastic', .0001, 10)
    for a in (0, math.pi, -math.pi / 2): tube([c - ax * .025 + (u * math.cos(a) + v * math.sin(a)) * .04, c + (u * math.cos(a) + v * math.sin(a)) * (R - .003)], .012, 'plastic', n=8)
    cyl(c - ax * .05, c - ax * .008, .062, 'plastic', 28, .016); cyl(c - ax * .22, c - ax * .04, .035, 'plastic', 18); tube([c - ax * .09, c - ax * .08 + Vector((0, .17, .02))], .006, 'plastic', n=8)
    for q in (-.10, .06): box((x + .20, y + q, floor + .13), (.02, .07, .09), 'rubber', .004, (0, -35, 0))


def wiper(a, b, arm, off=Vector((.018, 0, .012))):
    """a, b: ends of the blade on the glass, arm: where it turns"""
    a, b, arm = Vector(a) + off, Vector(b) + off, Vector(arm); tube([a, b], .006, 'rubber', n=6); tube([arm, (a + b) / 2 + off * .6], .006, 'plastic', n=6); cyl(arm - Vector((0, 0, .02)), arm + Vector((0, 0, .015)), .014, 'plastic', 12)


def icicles(rows, seed=3):
    """rows: (start, along, how many clusters, how long)"""
    R = np.random.default_rng(seed); grp('snow')
    for p, d, n, k in rows:
        for t in R.uniform(.02, .98, n):
            top = min(.30, .05 + R.exponential(.07)) * k
            for _ in range(R.integers(2, 7)):
                e = R.normal(0, .03); h = top * max(.18, 1 - abs(e) * 14) * R.uniform(.6, 1.1); c0 = Vector(p) + Vector(d) * t + Vector(d).normalized() * e; r = .005 + h * .040; V, F = [], []; m, q = 8, 8; bx, by = R.normal(-.10, .05), R.normal(0, .05); ph = R.uniform(0, 6)
                for j in range(q):
                    s = j / (q - 1); c = c0 + Vector((bx * h * s * s, by * h * s * s, .008 - s * h)); w = r * (1.9 * math.exp(-s * 9) + (1 - s) ** .8) * (1 + .14 * math.sin(s * 24 + ph)) if j < q - 1 else .0006
                    for i in range(m): a = 2 * math.pi * i / m; V.append(c + Vector((math.cos(a) * w, math.sin(a) * w, 0)))
                add(V, [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m) for j in range(q - 1) for i in range(m)] + [tuple(range((q - 1) * m, q * m))], 'ice')


def finish(name):
    """joins every group into one mesh and saves"""
    n = 0
    for o in bpy.data.objects:          # letters on a side must look away from the middle (of their own track, every 10 m), or the game does not draw them
        if o.get('letters'):
            d = sum((p.normal * p.area for p in o.data.polygons), Vector()); y = np.mean([v.co.y for v in o.data.vertices])
            if abs(d.y) > .7 * d.length and d.y * (y - round(y / 10) * 10) < 0: o.data.flip_normals(); n += 1
    print(n, 'words turned to look outwards')
    dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for o in list(bpy.data.objects):
        if o.modifiers: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
        out.setdefault(o['group'], []).append(o)
    for g, L in out.items():
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
        if len(L) > 1: bpy.ops.object.join()
        L[0].name = g; L[0].data.name = g; co = np.array([v.co for v in L[0].data.vertices]); print(g, sum(len(p.vertices) - 2 for p in L[0].data.polygons), 'tris', co.min(0).round(2), co.max(0).round(2))
    bpy.ops.wm.save_as_mainfile(filepath=WORK + name + '.blend')
