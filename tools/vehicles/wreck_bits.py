"""What lies round the crashed bus: broken lumps of dirty ploughed snow and a strip of trim torn off its side.

Modelled twice too big (SCALE), like cb_radio.py. Each has its origin on the ground in the middle.
Groups: clod_a (one big lump with crumbs), clod_b (three smaller ones), trim.
"""
from kit import *
import weather
weather.TABLE.update({
    'dirtsnow': ((.74, .77, .82), .88, 0, 0, 0, 0, .86, 2.6), 'grit': ((.045, .040, .035), .9, 0, 0, 0, 0, .5, 1.2),
    'bustrim':  ((.42, .20, .018), .45, 0, 0, 1.0, .7, .7, .3), 'trimback': ((.30, .30, .30), .42, .85, 0, .3, .5, .8, .4)})
SCALE = .5; FOLDER = 'WreckBits'; WHEELS = {}; WHEELSETS = (); PAINT = (.42, .20, .018); SEAMS = (); SPRAY = (); LOW = .42; FLAT = True; CHIP = (.34, .34, .33); SCRATCH = .9
SETS = {'ClodA': (['clod_a'], 512), 'ClodB': (['clod_b'], 512), 'BusTrim': (['trim'], 1024)}
PARTS = {'SM_Snow_ClodA': ['ClodA'], 'SM_Snow_ClodB': ['ClodB'], 'SM_Bus_Trim': ['BusTrim']}; TRANS = 'SM_Bus_Trim'; SNOW = {'trimsnow': 'SM_Bus_Trim', 'snow_a': 'SM_Snow_ClodA', 'snow_b': 'SM_Snow_ClodB'}
MOVE = {'SM_Snow_ClodB': (0, -3, 0), 'SM_Bus_Trim': (0, 3, 0)}
VIEWS = {'q': ((-4.2, 0, 2.6), (0, 0, .1), 30), 'a': ((-1.9, .9, .9), (0, 0, .25), 45), 'b': ((-2.0, 3.6, 1.0), (0, 3, .15), 42), 'trim': ((-2.2, -2.3, 1.9), (0, -3, .1), 42)}
LAMPS = []; GLOW = []; CABIN = (0, 0, -9)


def grp(n): GROUP[0] = n


def lump(c, size, seed, m='dirtsnow', sub=5, cuts=11, sink=.30):
    """snow that was packed hard and then broken: flat breaks, crumbled edges, layers"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); R = np.random.default_rng(seed)
    P = [(Vector(R.normal(size=3)).normalized(), R.uniform(.38, .74)) for _ in range(cuts)]; tilt = Euler(R.uniform(-.5, .5, 3)).to_matrix()
    for v in bm.verts:
        p = v.co.copy()
        for n, d in P:
            e = p.dot(n) - d
            if e > 0: p -= n * e
        q = p + Vector((seed, 0, 0)); n = p.normalized()
        p += n * (.09 * noise3(q, 2.2, seed) + .045 * noise3(q, 5, seed) + .030 * noise3(q, 12, seed) + .022 * noise3(q, 27, seed))
        l = (tilt @ p).z * 7; p += n * .060 * (((l * .55 + .5 * noise3(q, 2, seed)) % 1) ** 2 - .4)        # the layers it fell in
        v.co = Vector((p.x * size[0], p.y * size[1], p.z * size[2])) * .72
    z = min(v.co.z for v in bm.verts) + sink * size[2]
    for v in bm.verts: v.co.z = max(v.co.z - z, -.02) ; v.co += Vector(c)
    o = add([tuple(v.co) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], m); bm.free(); return o


def crumbs(c, r, n, seed, big=.05):
    R = np.random.default_rng(seed)
    for i in range(n):
        a = R.uniform(0, 6.28); d = r * (1 + abs(R.normal()) * .35); s = big * R.uniform(.25, 1) ** 1.5; lump((c[0] + d * math.cos(a), c[1] + d * math.sin(a), 0), (s, s * R.uniform(.7, 1), s * .8), seed * 50 + i, 'grit' if i % 17 == 0 else 'dirtsnow', 3, 9)


def set_in(o, n, seed):
    """grit from the road, stuck in the lump"""
    R = np.random.default_rng(seed); V = o.data.vertices
    for i in R.integers(0, len(V), n):
        if V[i].co.z > .02: a = R.uniform(.004, .014); lump((V[i].co.x, V[i].co.y, V[i].co.z - a * .6), (a, a, a), int(i), 'grit', 1, 5)


def bank(x, y, r, h, seed):
    """snow drifted against it since"""
    drift(rough(Point(x, y).buffer(r), r * .35, 2.2 / r, seed), lambda u, v: (u, v, -.014), h=h, step=.03, edge=r * .75, seed=seed, lump=.5, soft=True)


def clods():
    grp('clod_a'); set_in(lump((0, 0, 0), (.56, .46, .50), 3, sub=6, cuts=13), 90, 1); crumbs((0, 0), .48, 34, 1, .085)
    grp('clod_b')
    for c, s, q in (((-.10, 3.12, 0), (.32, .27, .28), 8), ((.26, 2.80, 0), (.22, .19, .19), 14), ((-.28, 2.72, 0), (.17, .15, .14), 21)): set_in(lump(c, s, q), 26, q)
    crumbs((0, 3), .42, 26, 2, .055)
    grp('snow_a'); bank(.10, .06, .60, .10, 3); bank(-.30, -.22, .34, .09, 5)
    grp('snow_b'); bank(-.06, 3.12, .38, .07, 4); bank(.26, 2.80, .25, .06, 6); bank(-.26, 2.74, .20, .05, 7)


def trim():
    """a length of side moulding: bent where it hit, torn at both ends, its rubber insert half pulled out"""
    grp('trim'); n = 150; L = 2.3; W = [(-.072, .000), (-.070, .012), (-.050, .020), (-.022, .022), (-.018, .010), (.018, .010), (.022, .022), (.050, .020), (.070, .012), (.072, .000)]
    def axis(t):        # t 0..1 along it
        x = (t - .5) * L; kink = max(0, t - .62); return Vector((.10 * t + 1.05 * kink - .12, x * (1 - .15 * kink), .034 + .16 * max(0, .22 - t) + .42 * kink))
    def frame(t):
        a, b = axis(max(0, t - .004)), axis(min(1, t + .004)); d = (b - a).normalized(); tw = .30 + 1.3 * max(0, t - .60) - .8 * max(0, .25 - t)
        s = d.cross(Vector((0, 0, 1))).normalized(); u = s.cross(d); return axis(t), s * math.cos(tw) + u * math.sin(tw), u * math.cos(tw) - s * math.sin(tw)
    tear = lambda w, e: .035 * noise3((w * 60, e, 0), .55, 3) + .018 * noise3((w * 60, e, 5), 1.7, 4) + .02
    fine = [(a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4) for a, b in zip(W, W[1:]) for i in range(4)] + [W[-1]]; m = len(fine)
    for off, mt, flip in ((0, 'bustrim', False), (-.007, 'trimback', True)):
        V = []
        for i in range(n):
            for w, h in fine:
                a, b = tear(w, 1), 1 - tear(w, 9); t = a + (b - a) * i / (n - 1); o, s, u = frame(t); dent = .010 * max(0, noise3((w * 20, t * 14, 0), 1, 6)) + .022 * math.exp(-((t - .62) / .02) ** 2) * abs(w) / .07
                V.append(o + s * w * (1 + .02 * noise3((t * 30, 0, 0), 1, 2) * (abs(w) > .06)) + u * (h + off - dent))
        Q = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]; 
        if flip: add(V, [q[::-1] for q in Q], mt, fix=False); continue
        bare = lambda q: min(q[0] // m, n - 1 - q[0] // m) < 5 + 9 * noise3((q[0] % m * .3, q[0] // m * .15, 2), 1, 5) or abs(q[0] // m - .62 * n) < 2 + 6 * noise3((q[0] % m * .35, 0, 9), 1, 5)        # metal shows where it tore and folded
        for k_, mt_ in ((True, 'trimback'), (False, mt)): add(V, [q for q in Q if bare(q) == k_], mt_, fix=False)
    # the insert: in its groove for half the length, then loose
    P = []
    for i in range(90):
        t = .06 + .88 * i / 89; o, s, u = frame(t); free = max(0, t - .46); P.append(o + u * (.018 + .10 * math.sin(math.pi * min(1, free / .40)) ** 2) - s * (1.1 * free ** 1.7))
    P = [Vector((p.x, p.y, max(.010, p.z + (.010 - p.z) * min(1, max(0, i - 41) / 22)))) for i, p in enumerate(P)]; sweep(P, [(-.016, -.006), (.016, -.006), (.018, .002), (.010, .010), (-.010, .010), (-.018, .002)], 'rubber')
    # screws still in it, and one bent clip
    for t in (.16, .34, .52, .80):
        for w in (-.036, .036):
            o, s, u = frame(t); c = o + s * w + u * .0225; lathe([(0, .004), (.007, .004), (.010, .001), (.011, -.004)], c, u, 'steel', 12, cap=False)
            if w > 0 and t < .6: cyl(c - u * .03, c - u * .085, .0045, 'steel', 8, .001)
    grp('trimsnow')
    for t0, t1, q in ((.18, .34, 1), (.42, .56, 2)):
        base = lambda a, b: tuple(frame(b)[0] + frame(b)[1] * a + frame(b)[2] * .021); g = rough(sbox(-.05, t0 * 2, .055, t1 * 2), .02, 9, q)
        drift(g, lambda a, b: base(a, b / 2), h=.05, step=.010, edge=.05, seed=q, lump=.8, soft=True)
    for y, x, q in ((-.55, .02, 3), (.12, -.02, 4), (.72, .22, 5)): drift(rough(Point(0, 0).buffer(.3), .10, 6, q), lambda a, b, x=x, y=y: (x + a * .55, y + b * 1.1, -.014), h=.065, step=.02, edge=.2, seed=q, lump=.5, soft=True)
    for o in bpy.data.objects:
        if o['group'] in ('trim', 'trimsnow'): o.data.transform(Matrix.Translation((0, -3, 0)))


if __name__ == '__main__':
    from car import finish
    reset(); clods(); trim(); finish('wreck_bits')
