"""A hunting lodge of logs, open to the roof, a gallery across its far end. x 0 (the way in) to 1000, y -450 to 450, eaves 440, ridge 640 along x; below the gallery 286.
python lodge.py look <picture,...> [full] [bare]     python export_stop.py lodge
Five deer, five hats, and on every shield a tag that says who the hat belongs to and which night they went. "The deer keep your hat until you go home."
The heads are modelled as one soft body (skull, jaw, neck: deer()), its skin found by marching cubes (needs scikit-image) and kept in <work>/cloth."""
import math, random, os
import numpy as np
from stopkit import *
from farmhouse import shade, framed, puddle, cloth, casing, leaf, thumb, coat, boot, split, fewer, chairs, kettle, BRASS, NICKEL
from cottage import boards
from lodge_signs import SPOT
kit.GLOW.clear(); kit.SIZE.update({'Lodgehide': 14})
NAME, EVENTS, OUT = 'lodge', ['p_lodge_*'], (-14, -464, 1204, 464)
L, W, EAVE, RIDGE, GX, GZ = 1000, 450, 440, 640, 740, 300       # GX: where the gallery begins, GZ: its floor
GLOWS = {'LodgeFire': ((1.0, .34, .03), 1.6), 'LodgeEmber': ((.80, .13, .006), .50), 'LodgeFlame': ((1.0, .60, .24), 24.0), 'LodgeNight': ((.16, .27, .55), .30)}
DARK, IRON, STONE, LOG = (.022, .021, .022), (.040, .038, .037), (.70, .70, .71), (.56, .53, .50)
DOOR, WINS, BACK = (-60, 60), ((-360, -160, 90, 210), (160, 360, 90, 210)), (130, 226)
FX, FW, FY = 620, 120, -385       # the chimney: its middle, half its width, how far it stands into the room
top = lambda y: EAVE + (RIDGE - EAVE) * (1 - abs(y) / W)
mixt = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))

# ---------------------------------------------------------------- the deer
EYE = np.array((34.6, 5.3, 36.6))
def body():
    """The skin of a deer's head and neck as a field of soft shapes, in centimetres: x out of the wall, y sideways, z up. Gives its points and triangles."""
    f = WORK + 'cloth/Lodge_Deer.npz'
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(__file__) - 9e9 and 'anew' not in sys.argv: q = np.load(f); return q['v'], q['f']
    from skimage.measure import marching_cubes
    h = .62; X, Y, Z = np.meshgrid(np.arange(-3, 59, h), np.arange(0 - 2 * h, 19, h), np.arange(-34, 50, h), indexing='ij')      # one half; the other is its mirror
    def ell(c, r): k = np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2); return (k - 1) * min(r) * (.5 + .5 * k / (k + .001))
    def cap(a, b, ra, rb, sy=1.):
        a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / d.dot(d), 0, 1); return np.sqrt((X - a[0] - t * d[0]) ** 2 + ((Y - a[1] - t * d[1]) / sy) ** 2 + (Z - a[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)
    def add(a, b, k): h_ = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h_ - k * h_ * (1 - h_)
    def cut(a, b, k): return -add(-a, b, k)
    d = cap((-2, 0, -7), (9, 0, 2), 19, 15.6, .80); d = add(d, cap((9, 0, 2), (17.5, 0, 16), 15, 10.6, .80), 5); d = add(d, cap((17.5, 0, 16), (24, 0, 33), 10.2, 7.4, .80), 5); d = add(d, ell((9, 0, -9), (10, 8, 13)), 5)       # breast and neck
    d = add(d, cap((6, 4.5, -10), (20, 4.6, 26), 4.4, 2.2), 5)       # the long muscle down its side
    s = ell((28.6, 0, 37.2), (8.8, 5.9, 6.6)); s = add(s, cap((33, 0, 34.6), (50.6, 0, 27.0), 5.2, 3.05, .74), 2.6)            # skull and muzzle
    s = add(s, cap((31, 0, 39.6), (45, 0, 32.0), 2.6, 1.7, 1.25), 2.2)     # the bridge of the nose, flat on top
    s = add(s, ell((31.0, 3.5, 31.4), (6.4, 2.3, 5.0)), 2.2); s = add(s, cap((27.6, 3.0, 29.4), (46.0, 1.2, 24.0), 2.5, 1.7), 1.8)       # cheek and jaw
    s = add(s, ell((34.4, 4.55, 39.2), (3.2, 1.7, 1.5)), 1.4); s = add(s, ell((35.6, 4.9, 34.6), (3.0, 1.1, 1.1)), 1.2)        # the brow over the eye, the bone below it
    s = add(s, ell((25.0, 3.9, 42.2), (2.3, 2.1, 2.4)), 1.6); s = add(s, ell((22.6, 5.4, 39.6), (2.4, 2.4, 2.6)), 1.6)     # where the antlers sit; the root of the ear
    s = add(s, ell((52.2, 0, 27.5), (2.0, 2.5, 2.1)), 1.0); s = add(s, ell((50.2, 1.4, 25.4), (2.6, 1.6, 1.9)), 1.0); s = add(s, ell((47.4, 0, 23.0), (2.8, 1.7, 1.35)), .8)      # nose, upper lip, chin
    s = cut(s, ell(tuple(EYE + (.1, .9, 0)), (2.0, 1.8, 1.5)), .8); s = cut(s, cap((36.8, 5.2, 35.4), (40.2, 4.1, 33.4), .55, .35), .7)          # the socket and the furrow before it
    s = cut(s, ell((53.3, 1.45, 27.7), (1.0, .62, .8)), .4); s = cut(s, cap((52.6, 1.0, 24.6), (50.4, 2.5, 24.0), .30, .30), .3); s = cut(s, cap((50.4, 2.5, 24.0), (44.0, 2.9, 25.3), .30, .22), .35)      # nostril and mouth
    s = cut(s, cap((53.9, 0, 26.6), (52.9, 0, 24.6), .22, .22), .2); d = add(d, s, 3.0); d = np.maximum(d, 1.4 - X); d += .16 * np.sin(X * .9 + 2) * np.sin(Z * .7) * (Z < 24)
    full = np.concatenate([d[:, :1:-1], d[:, 2:]], 1) if False else None; g = np.concatenate([d[:, :2:-1], d[:, 2:]], 1); y0 = -(d.shape[1] - 3) * h
    v, t, _, _ = marching_cubes(g, 0, spacing=(h, h, h)); v = v + (-3, y0, -34); me = bpy.data.meshes.new('d'); me.from_pydata(v.tolist(), [], t.tolist()); o = bpy.data.objects.new('d', me); bpy.context.collection.objects.link(o)
    q = o.modifiers.new('s', 'SMOOTH'); q.factor = .4; q.iterations = 2; q = o.modifiers.new('d', 'DECIMATE'); q.ratio = min(1, 4800 / len(t)); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v = np.array([p.co[:] for p in e.vertices]); t = np.array([p.vertices[:] for p in e.loop_triangles]); bpy.data.objects.remove(o); os.makedirs(WORK + 'cloth', exist_ok=True); np.savez(f, v=v, f=t); return v, t
def turned(m, a, n0=0):
    """The head looks aside by a degrees; the neck follows, the breast stays."""
    for v in list(m.bm.verts)[n0:]: x, y, z = v.co; w = math.radians(a) * st(-8, 21, max(z, x - 24)); c, s = math.cos(w), math.sin(w); v.co = Vector((12 + (x - 12) * c - y * s, (x - 12) * s + y * c, z))
def antler(m, s, pts, tines, r0, tint):
    """One side: the beam, and on it the tines (where along it, which way, how long). A crown of pearls at the root, pale worn points."""
    P_ = curve([(x, s * y, z) for x, y, z in pts], 5); n = len(P_); R_ = [r0 * (1 - .78 * (i / (n - 1)) ** 1.3) * (1 + .07 * math.sin(i * 2.3)) for i in range(n)]; R_[-1] = .12; k0 = len(m.bm.faces); m.tube(P_, R_, 'Pine', tint, seg=8)
    a = Vector(P_[0]); d = (Vector(P_[1]) - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); [m.ball(a + d * .5 + (u * math.cos(t) + w * math.sin(t)) * r0 * 1.12, r0 * .42, 'Pine', tint, seg=5, rings=3) for t in np.linspace(0, 6.2832, 10)[:-1]]
    for t, way, l in tines:
        i = int(t * (n - 1)); b = Vector(P_[i]); w = Vector((way[0], s * way[1], way[2])).normalized(); r = R_[i] * .86; C = curve([b - w * r * .3, b + w * l * .35 + Vector((-.6, -s * .4, 0)), b + w * l * .7 + Vector((-.3, -s * .5, 0)), b + w * l + Vector((.9, -s * 1.1, 0))], 4); k = len(C) - 1; m.tube(C, [r * (1.12 - .95 * (j / k) ** .9) for j in range(k)] + [.1], 'Pine', tint, seg=8)
        m.bm.faces.ensure_lookup_table()
        for f in m.bm.faces[-8 * k - 2:]:
            for q in f.loops: g = st(.45, 1, (q.vert.co - m.M @ b).length / l); q[m.col] = (*mixt(tint, (.95, .86, .70), g), 1)
    return P_
def ear(m, s, turn=0., notch=False):
    """A leaf with a hollow, open to the front: grey behind, pale inside with long hair at the root."""
    b = Vector((22.4, s * 5.6, 40.6)); d = Vector((-.20 + turn, s * .86, .46 - .2 * abs(turn))).normalized(); n = Vector((.93, s * .30, -.10 + .4 * turn)); n = (n - d * n.dot(d)).normalized(); q = d.cross(n); l = 17.5; N_, M_ = 12, 13
    def p(i, j, off=0.):
        t = j / M_; w = 5.1 * (math.sin(math.pi * min(1, t ** .72 * .97 + .03)) ** .72) * (1 - .25 * t) + .12 + 1.4 * (1 - t) ** 6; A = math.radians(150 - 105 * st(0, .55, t)); a = A * (2 * i / N_ - 1); r = w / max(.35, math.sin(min(A, 1.57))); c = b + d * (l * t) + n * (r * (1 - math.cos(a)) - .55 * r * (1 - math.cos(A)) - 2.4 * t * t + off * math.cos(a) * -1) + q * (r * math.sin(a) + off * math.sin(a))
        if notch and .50 < t < .72 and i > N_ - 3: c -= q * (i - N_ + 3) * 1.1 * math.sin(math.pi * (t - .5) / .22)
        return c
    B, I, EDGE = (.27, .20, .14), (.66, .58, .48), (.055, .043, .034)
    for off, sg in ((0., 1), (.42, -1)):      # outside, inside
        V = [tuple(p(i, j, off * (-1))) for j in range(M_ + 1) for i in range(N_ + 1)]; k0 = len(m.bm.faces); F = [[j * (N_ + 1) + i, j * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i][::sg] for j in range(M_) for i in range(N_)]
        uv = [[((g % (N_ + 1)) / N_ * .8, (g // (N_ + 1)) / M_ * 1.25) for g in f] for f in F]; made = m.add(V, F, 'Lodgehide', B, uv=uv, smooth=True)
        for f, g in zip(made, F):
            for q_, h in zip(f.loops, g): i, j = h % (N_ + 1), h // (N_ + 1); e = max(st(.80, 1, abs(2 * i / N_ - 1)), st(.88, 1, j / M_)); c = mixt(B if off == 0 else mixt(I, (.34, .24, .19), .55 * (1 - abs(2 * i / N_ - 1))), EDGE, .85 * e); q_[m.col] = (*c, 1)
    R_ = [p(0, j, -.2) for j in range(M_ + 1)] + [p(N_, j, -.2) for j in range(M_, -1, -1)]; m.tube(R_, .30, 'Lodgehide', EDGE, seg=5)
    r = random.Random(3 if s > 0 else 4)
    for _ in range(16): i = r.choice((1, 2, 3, 4, N_ - 4, N_ - 3, N_ - 2, N_ - 1)); j = r.uniform(1, 7); a = p(i, j, -.5); c = p(N_ / 2 + (i - N_ / 2) * .45, j + r.uniform(4, 6.5), -.6) + n * 1.6; m.tube([a, (a + c) / 2 + n * .5, c], [.26, .18, .03], 'Lodgehide', (.92, .86, .74), seg=3)
def deer(name, look_, beam, tines, r0=1.75, coat_=1., notch=False, bone=(.50, .38, .27)):
    """A mounted head. Zero is the middle of its shield on the wall, it looks to +x."""
    m = Model(name); v, t = body(); C = np.array(curve([(1, 0, -12), (8, 0, 0), (16.5, 0, 14), (22, 0, 26), (27, 0, 34.5), (35, 0, 34), (44, 0, 30), (54, 0, 26)], 12)); T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; S_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    i = np.argmin(((v[:, None] - C[None]) ** 2).sum(2), 1); d = v - C[i]; al = (d * T_[i]).sum(1); up = np.stack([-T_[i][:, 2], np.zeros(len(i)), T_[i][:, 0]], 1); a = np.arctan2(v[:, 1], (d * up).sum(1)); U = a / 6.2832 * 5; Q = (S_[i] + al) / 14
    B, BK, TH, WH, NO = (.36, .235, .140), (.175, .112, .068), (.72, .66, .56), (.78, .73, .64), (.012, .011, .011); r = np.random.default_rng(3)
    def tint(x, y, z):
        y = abs(y); c = mixt(B, BK, st(5, 0, y) * st(-14, 10, z - 1.25 * x + 18))       # dark along the back of the neck
        c = mixt(c, (.36, .27, .19), st(3, 9, y) * st(30, 12, z)); c = mixt(c, (.115, .078, .052), .85 * st(4.8, 1.5, y) * st(26, 30, x) * st(37, 39.5, z + (x - 34) * .42) * st(50, 44, x))      # the dark crown and the bridge
        c = mixt(c, TH, .94 * st(6.4, 3.4, y) * st(19, 23, x) * st(18, 22.5, z) * st(30.5, 28.2, z + .1 * (x - 28)) * st(47, 42, x))     # white throat
        e = math.dist((x, y, z), EYE); c = mixt(c, (.62, .53, .42), .85 * st(3.9, 2.6, e)); c = mixt(c, (.05, .038, .03), st(2.7, 2.0, e)); c = mixt(c, (.10, .07, .05), .7 * st(1.7, .6, math.dist((x, y, z), (38.4, 4.5, 34.2))))
        c = mixt(c, WH, .9 * st(46.4, 48.2, x) * st(51.6, 50.4, x)); c = mixt(c, WH, .9 * st(25.0, 23.8, z) * st(41, 44, x)); c = mixt(c, NO, st(50.7, 51.5, x + .35 * (z - 27)) * st(24.4, 25.4, z)); m_ = min(math.dist((x, y, z), (50.4 - s_, 2.5 + .06 * s_, 24.0 + .2 * s_)) for s_ in (0, 2, 4, 6)); return tuple(coat_ * q for q in mixt(c, (.03, .022, .02), .6 * st(1.2, .3, m_)))
    cv = [tint(*p) for p in v]; F, UV = [], []
    for q in t:
        u = U[q].copy()
        if u.max() - u.min() > 2.5: u[u < 0] += 5
        F.append(list(q)); UV.append([(u[k], Q[q[k]]) for k in range(3)])
    nose = [k for k, q in enumerate(t) if v[q].mean(0)[0] + .35 * (v[q].mean(0)[2] - 27) > 52.0 and v[q].mean(0)[2] > 25.6]; ns = set(nose); order = [k for k in range(len(F)) if k not in ns]; bm = m.bm; vs = [bm.verts.new(p) for p in v]; a_, b_ = m.slot('Lodgehide'), m.slot('Enamel')
    for k in range(len(F)):
        try: f = bm.faces.new([vs[j] for j in F[k]])
        except ValueError: continue
        f.smooth = True; f.material_index = b_ if k in ns else a_
        for l, uv, j in zip(f.loops, UV[k], F[k]): l[m.uv].uv = uv; l[m.col] = (*((.016, .015, .015) if k in ns else cv[j]), 1)
    for s in (-1, 1):       # eyes of glass, set by a hand; lids
        e = Vector((EYE[0], s * EYE[1] * .93, EYE[2])); m.ball(e, 1.78, 'Enamel', (.020, .010, .006), seg=16, rings=9); m.ball(e, 1.86, 'Glass', seg=16, rings=9); n = Vector((.46, s * .88, .10)).normalized(); w = Vector((n.y * s, -n.x * s, 0)).normalized(); u = n.cross(w); u = u if u.z > 0 else -u
        P_ = []; 
        for t_ in np.linspace(0, 6.2832, 23)[:-1]: q = (n * 1.0 + w * 1.18 * math.cos(t_) + u * (.62 + .10 * math.cos(t_)) * math.sin(t_)).normalized(); P_.append(e + q * 1.92)
        m.tube(P_, [.30 + .16 * max(0, math.sin(t_)) for t_ in np.linspace(0, 6.2832, 23)[:-1]], 'Plain', (.016, .012, .010), seg=7, closed=True); [m.tube([e + (n * 1.0 + w * 1.18 * math.cos(t_) + u * .70 * math.sin(t_)).normalized() * 2.1, e + (n * 1.0 + w * 1.55 * math.cos(t_) + u * .62 * math.sin(t_)).normalized() * 3.1 + n * .5], [.07, .015], 'Plain', (.01, .01, .01), seg=3) for t_ in np.linspace(.5, 2.6, 9)]
        ear(m, s, (.10, -.05)[s > 0], notch and s > 0); antler(m, s, [(x, y * (1 + .02 * s), z + .5 * s) for x, y, z in beam], tines, r0, bone)
    for s in (-1, 1): [m.tube([(48.6 - j * 1.3, s * (2.7 + .1 * j), 26 + .4 * j), (49.5 - j * 1.5, s * 5.0, 25.2 + .3 * j), (49 - j * 1.7, s * 6.8, 23.6 + .3 * j)], [.05, .035, .012], 'Plain', (.02, .018, .016), seg=3) for j in range(4)]
    turned(m, look_)
    o = [(0, -33), (9, -30.5), (16, -24), (20, -13), (20.6, 2), (18.4, 15), (19.6, 23), (12, 26.5), (6, 25), (0, 29)]; O = [(-y, z) for y, z in o[1:-1]][::-1]; O = o + O; g = (1.5, 1.25, 1.05); m.extrude(O, 0, .2, 1.6, 'Wood', g); m.extrude([(y * .93, z * .93) for y, z in O], 0, 1.5, 2.7, 'Wood', g); shade(m, 0, lambda x, y, z: 1)
    return m
def shieldthings():
    """One for every head: its brass plate, and the tag that hangs from a tack beside it."""
    for i in range(6): m = Model('Lodge_Plate%d' % i); m.box((2.5, -6.6, -29.2), (3.0, 6.6, -25.6), 'Steel', BRASS, .1); m.card([(3.08, 6.4, -29), (3.08, -6.4, -29), (3.08, -6.4, -25.8), (3.08, 6.4, -25.8)], 'Lodge', SPOT['plate%d' % i])
    for i in range(5):
        m = Model('Lodge_Tag%d' % i); m.at((3.4, 13, -19), ((8, -10, 5, -6, 12)[i], 0, 0)); m.ball((0, 0, 0), .5, 'Steel', BRASS, seg=8, rings=6); m.tube([(0, 0, 0), (.4, .9, -2.8), (.3, 0, -5.4)], .09, 'Wool', (.7, .6, .45), seg=4); w, h = 12.6, 7.6
        for x, F_ in ((.35, 1), (.27, -1)): m.sheet(lambda u, v, x=x: (x + 1.1 * u * u, 1.6 - w * u if False else 2 - w * u, -4.4 - h * (1 - v)), 5, 1, 'Plain', (.60, .50, .32)) if F_ < 0 else m.add([(x + .06 + 1.1 * u * u, 2 - w * (1 - u) if False else 2 - w * u, -4.4 - h * (1 - v)) for v in (0, 1) for u in np.linspace(0, 1, 6)], [[i_, i_ + 1, i_ + 7, i_ + 6][::-1] for i_ in range(5)], 'Lodge', uv=[[(SPOT['tag%d' % i][0] + (SPOT['tag%d' % i][2] - SPOT['tag%d' % i][0]) * (1 - 0 - a) if False else SPOT['tag%d' % i][0] + (SPOT['tag%d' % i][2] - SPOT['tag%d' % i][0]) * a, SPOT['tag%d' % i][1 + 2 * b]) for a, b in ((k / 5, 0), ((k + 1) / 5, 0), ((k + 1) / 5, 1), (k / 5, 1))][::-1] for k in range(5)])
        m.at()

# hats, each made for the head that wears it: rim round (X0, 0, Z0), leaning
def put(m, at, tilt): m.at(at, tilt)
def hats():
    def dome(m, rx, ry, h, mat, tint, folds=0., n=24, k=8, p=.62, sag=(0, 0), seed=0, rib=0):
        """A soft crown: from the rim up; sag: where its top falls to."""
        def f(u, v, off=0.): a = 6.2832 * u; q = (1 - v ** 2.4) ** p; w = 1 + folds * v * (1 - v) * (math.sin(5 * a + seed + 5 * v) + .6 * math.sin(9 * a - 7 * v + seed)) + (rib * .022 * math.cos(26 * a) if rib else 0); return (rx * q * w * math.cos(a) + sag[0] * v ** 3 + off * math.cos(a), ry * q * w * math.sin(a) + sag[1] * v ** 3 + off * math.sin(a), h * (1 - (1 - v) ** 1.35) + folds * 6 * v * math.sin(3 * a + seed))
        m.sheet(f, n, k, mat, tint, size=(6.2832 * rx, h * 1.5)); return f
    # 0 a sun hat of straw: the antlers have gone through it
    m = Model('Lodge_HatSun'); put(m, (29.2, 0, 45.6), (0, 10, 0)); T = (.80, .62, .34); dome(m, 9.6, 8.6, 11, 'Canvas', T, .03, p=.36); n = 44
    def br(u, v): a = 6.2832 * u; r = 1 + 1.25 * v; return (9.7 * math.cos(a) * r + (.8 * v if math.cos(a) > 0 else 0), 8.7 * math.sin(a) * r, .3 - 3.6 * v ** 1.6 * (1 + .7 * math.sin(2 * a + 1) + .35 * math.sin(5 * a)))
    m.sheet(br, n, 7, 'Canvas', T, size=(110, 13)); [m.tube([br(i / n, v) for i in range(n)], .24, 'Canvas', tuple(.82 * q for q in T), seg=4, closed=True) for v in (.0, .28, .52, .76, 1)]; m.tube([(9.75 * math.cos(a), 8.75 * math.sin(a), 1.6) for a in np.linspace(0, 6.2832, 37)[:-1]], 1.15, 'Wool', (.36, .035, .03), seg=8, closed=True)
    r = random.Random(2)
    for i in range(26): u = r.choice((.02, .3, .55, .72, .9)) + r.uniform(-.02, .02); a = Vector(br(u, 1)); m.tube([a, a + Vector((a.x * .09 + r.uniform(-.6, .6), a.y * .09 + r.uniform(-.6, .6), r.uniform(-1, .8)))], .07, 'Canvas', T, seg=3)
    [m.tube(curve([(s * 0 + 1, s * 9, .6), (3, s * 7.6, -9), (4, s * 3, -17), (4.6, s * .4, -21)], 4), .28, 'Wool', (.36, .035, .03), seg=5) for s in (-1, 1)]      # tied under its chin
    # 1 a hard hat, scraped
    m = Model('Lodge_HatHard'); put(m, (29.4, 0, 46.8), (0, 11, 4)); T = (.78, .30, .035)
    def hh(u, v, o=0.): a = 6.2832 * u; q = (1 - v ** 2.6) ** .5; c = math.cos(a); y = (10.6 - o) * q * math.sin(a); return ((12.8 - o) * q * c, y, (12.6 - o) * (1 - (1 - v) ** 1.6) + (.9 * math.exp(-(y / 1.3) ** 2) + .55 * math.exp(-((abs(y) - 4.4) / .8) ** 2)) * st(.25, .6, v))
    m.sheet(hh, 32, 10, 'Enamel', T, size=(80, 24)); m.sheet(lambda u, v: hh(u, v, .5), 30, 8, 'Plain', (.05, .045, .04)); lip = lambda u, v: (lambda a: ((12.8 + v * (1.5 + 4.6 * max(0, math.cos(a)) ** 1.6)) * math.cos(a), (10.6 + v * 1.5) * math.sin(a), -.1 - .9 * v * max(0, math.cos(a))))(6.2832 * u); m.sheet(lip, 44, 3, 'Enamel', T, size=(80, 4)); m.tube([lip(i / 44, 1) for i in range(44)], .32, 'Enamel', T, seg=6, closed=True)
    m.card([(12.4, 3, 3.2), (12.4, -3, 3.2), (11.3, -2.8, 6.8), (11.3, 2.8, 6.8)], 'Lodge', SPOT['key4']); shade(m, 0, lambda x, y, z: 1 - .35 * math.exp(-((math.sin(x * .9) + math.sin(y * 1.3 + z)) / .35) ** 2)); [m.tube(curve([(-2, s * 10.4, -.4), (0, s * 8.4, -9), (3, s * 3.6, -17), (4, 0, -20)], 4), .34, 'Wool', (.05, .05, .05), seg=5) for s in (-1, 1)]
    # 2 a knitted cap with a turned-up edge, pulled down on one side
    m = Model('Lodge_HatKnit'); put(m, (28.6, 0, 43.8), (5, 9, 0)); T = (.10, .17, .22); dome(m, 9.6, 8.4, 14, 'Knit', T, .05, n=78, sag=(-3.2, 2.2), p=.55, seed=1, rib=1); cuff = lambda u, v: (lambda a, o: ((9.8 + o) * math.cos(a), (8.6 + o) * math.sin(a), -1.4 + 6.0 * v + .35 * math.sin(3 * a)))(6.2832 * u, 1.15 * math.sin(math.pi * min(1, .15 + .8 * v)) ** .5 + .16 * math.cos(26 * 6.2832 * u)); m.sheet(cuff, 78, 5, 'Knit', tuple(.8 * q for q in T), size=(60, 7)); m.tube([cuff(i / 36, 0) for i in range(36)], .5, 'Knit', tuple(.8 * q for q in T), seg=5, closed=True)
    # 3 a party hat of card, its elastic under the jaw
    m = Model('Lodge_HatParty'); put(m, (30.6, .4, 43.2), (7, 13, 0)); f = lambda u, v: (lambda a, r: (r * math.cos(a), r * math.sin(a), 19.5 * v))(6.2832 * u, 6.1 * (1 - v) + .15); n = 36
    m.sheet(f, n, 10, 'Plain', (.42, .030, .035), size=(38, 20)); [m.tube([tuple(1.012 * q if k < 2 else q for k, q in enumerate(f(j / 14 * .9 + i / 5, j / 14 * .96))) for j in range(15)], [.55 * (1 - j / 16) + .06 for j in range(15)], 'Chrome', (1, .76, .34), seg=5) for i in range(5)]; m.tube([f(i / n, 0) for i in range(n)], .22, 'Chrome', (1, .76, .34), seg=5, closed=True); r = random.Random(7)
    for _ in range(46): a, b = r.uniform(0, 6.28), r.uniform(-1.2, 1.4); m.tube([(0, 0, 19.2), (1.5 * math.cos(a) * math.cos(b), 1.5 * math.sin(a) * math.cos(b), 19.6 + 1.7 * math.sin(b)), (2.7 * math.cos(a) * math.cos(b), 2.7 * math.sin(a) * math.cos(b), 19.3 + 2.4 * math.sin(b))], [.10, .16, .05], 'Chrome', (1, .76, .34), seg=3)
    m.tube(curve([(0, 6, .4), (1.5, 6.9, -7), (3.6, 4.2, -15.6), (4.4, 0, -18.2), (3.6, -4.2, -15.6), (1.5, -6.9, -7), (0, -6, .4)], 5), .08, 'Wool', (.8, .8, .76), seg=4)
    # 4 a child's hat with a bobble and ear flaps
    m = Model('Lodge_HatBobble'); put(m, (29.6, 0, 44.2), (-6, 8, 0)); T = (.50, .055, .045); dome(m, 8.6, 7.7, 10.5, 'Knit', T, .03, n=78, sag=(-1, -.8), p=.5, seed=2, rib=1); w = (.80, .77, .70)
    for z, q in ((2.4, 1.0), (4.8, .955)): m.tube([(8.75 * q * math.cos(a), 7.85 * q * math.sin(a), z + .5 * math.sin(12 * a)) for a in np.linspace(0, 6.2832, 49)[:-1]], .42, 'Wool', w, seg=5, closed=True)
    m.tube([(8.7 * math.cos(a), 7.8 * math.sin(a), 0) for a in np.linspace(0, 6.2832, 37)[:-1]], .95, 'Knit', w, seg=8, closed=True); r = random.Random(5); c = Vector((-1, -.8, 12.4)); m.ball(c, 2.5, 'Wool', w, seg=12, rings=8)
    for _ in range(70): a, b = r.uniform(0, 6.28), math.asin(r.uniform(-1, 1)); d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); m.tube([c + d * 2.0, c + d * r.uniform(3.2, 3.9) + Vector((0, 0, -.3))], [.42, .12], 'Wool', w, seg=3)
    for s in (-1, 1): m.tube(curve([(2, s * 7.8, -.6), (3, s * 8.4, -6), (2.6, s * 8.0, -13), (3.6, s * 7.4, -19)], 4), .38, 'Wool', w, seg=5); m.ball((3.7, s * 7.3, -20), 1.3, 'Wool', w, seg=9, rings=6)
BEAM = [(25.0, 4.1, 43.0), (24.2, 5.8, 46.4), (21.5, 10.2, 49.6), (18.4, 15.4, 53.8), (17.6, 20.4, 59.2), (20.5, 24.0, 64.6), (27, 24.6, 68.6), (35, 21.6, 70.6), (41, 17.0, 70.4)]
BEAM2 = [(25.0, 4.1, 43.0), (24.0, 6.2, 46.2), (20.5, 11.4, 49.0), (16.6, 17.6, 53.4), (15.2, 23.6, 60.0), (18.0, 28.0, 67.0), (25.6, 28.4, 72.4), (35, 24.4, 75.0), (43.6, 17.6, 74.4)]
def heads():
    deer('Lodge_DeerA', 20, BEAM, ((.13, (.25, .1, 1), 6.5), (.42, (-.1, .1, 1), 20), (.60, (0, -.05, 1), 17), (.77, (.1, -.2, 1), 10)))
    deer('Lodge_DeerB', -17, BEAM2, ((.12, (.3, .05, 1), 7), (.38, (-.2, .1, 1), 24), (.54, (-.1, 0, 1), 22), (.69, (0, -.1, 1), 17), (.84, (.2, -.2, 1), 8)), 2.05, .80, True, (.40, .29, .20))
    deer('Lodge_DeerC', 16, [(25 + (x - 25) * .8, 4.1 + (y - 4.1) * .78, 43 + (z - 43) * .78) for x, y, z in BEAM], ((.45, (-.1, .1, 1), 13), (.66, (0, -.1, 1), 9)), 1.45, 1.16, False, (.58, .46, .34))

# ---------------------------------------------------------------- the house of logs
def logs(m, ax, at, s, lo, hi, z1, holes, seed, gable=False):
    """Courses of peeled logs, 30 high, their round side in the room, mortar in the furrows. at: where the logs come to; s: the side of the room."""
    r = random.Random(seed); C_ = 30
    for k in range(int(math.ceil(z1 / C_))):
        z0, zc = k * C_, k * C_ + C_ / 2; a, b = lo, hi
        if gable and z0 > EAVE - 5: w = W * (RIDGE + 14 - z0) / (RIDGE - EAVE) + 2; a, b = max(lo, -w), min(hi, w)
        seg = [(a, b)]
        for h in holes:
            if z0 + 6 < h[3] and z0 + C_ - 6 > h[2]: seg = [q for p in seg for q in ((p[0], min(p[1], h[0])), (max(p[0], h[1]), p[1])) if q[1] - q[0] > 3]
        g = r.uniform(.76, 1.12); T = (LOG[0] * g, LOG[1] * g * r.uniform(.97, 1.02), LOG[2] * g * r.uniform(.93, 1.05)); p1, p2 = r.uniform(0, 6), r.uniform(0, 6)
        for u0, u1 in seg:
            def f(u, v): q = u0 + (u1 - u0) * u; t = math.radians(-84 + 168 * v); w = .8 * math.sin(q * .011 + p1) + .5 * math.sin(q * .037 + p2); d = 8.2 * (1 - math.cos(t)) + .5 + .5 * w; z = zc + (14.7 + .5 * w) * math.sin(t) + .7 * math.sin(q * .008 + p2); return (at - s * d, q, z) if ax == 'x' else (q, at - s * d, z)
            m.sheet(f, max(1, int((u1 - u0) / 70)), 5, 'Pine', T, size=(u1 - u0, 40), shift=(r.random(), r.random()))
def beam(m, a, b, r, tint=(.40, .33, .27), seed=0, seg=12, knots=True):
    a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / 60)); q = random.Random(seed); m.tube([a + (b - a) * (i / n) for i in range(n + 1)], [r * q.uniform(.95, 1.05) for _ in range(n + 1)], 'Pine', tint, seg=seg)
    if knots:
        for _ in range(int((b - a).length / 90)): t = q.uniform(.08, .92); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); g = q.uniform(0, 6.28); n_ = u * math.cos(g) + w * math.sin(g); m.ball(a + (b - a) * t + n_ * r * .92, (r * .24, r * .24, r * .24), 'Pine', tuple(.6 * c for c in tint), seg=7, rings=5)
FLOOR_T, FLOOR_S = (.80, .80, .82), (16 / 160, 466 / 160)
def shell():
    m = Model('Lodge_Shell'); m.sheet(lambda u, v: (-16 + u * (L + 32), -W - 16 + v * 2 * (W + 16), 0), 36, 32, 'Planks', FLOOR_T, size=(L + 32, 2 * W + 32), smooth=False)
    walk = lambda x, y: min(abs(y) + max(0, x - 260) * .7, math.hypot((x - 330) * .7, y - 90), math.hypot((x - 850) * .5, y - 170) + 10, math.hypot(x - 620, (y + 270) * .8) + 8)
    shade(m, 0, lambda x, y, z: (.52 + .48 * min(1, max(0, min(x, L - x, y + W, W - y)) / 60)) * (.80 + .34 * math.exp(-(walk(x, y) / 70) ** 2)) * (1 + .05 * math.sin(x * .13) * math.sin(y * .19))); m.box((-20, -W - 20, -14), (L + 20, W + 20, -1), 'Plain', DARK, 0)
    CH = (.40, .385, .36); n0 = len(m.bm.faces); dh = [(*DOOR, 0, 215), *WINS]; bh = [(*BACK, 0, 208)]
    wall(m, 0, -18, -6.5, -W - 18, W + 18, lambda y: top(y) + 10, dh, 'Plaster', CH); wall(m, 0, L + 6.5, L + 18, -W - 18, W + 18, lambda y: top(y) + 10, bh, 'Plaster', CH)
    for s in (-1, 1): wall(m, 1, *sorted((s * (W + 6.5), s * (W + 18))), -18, L + 18, EAVE + 14, [], 'Plaster', CH)
    logs(m, 'x', 0, 1, -W - 4, W + 4, RIDGE, dh, 1, True); logs(m, 'x', L, -1, -W - 4, W + 4, RIDGE, bh, 2, True); logs(m, 'y', -W, 1, -4, L + 4, EAVE + 10, [(FX - FW + 6, FX + FW - 6, 0, 600)], 3); logs(m, 'y', W, -1, -4, L + 4, EAVE + 10, [], 4)
    def age(x, y, z):       # smoke over the fire, damp at the floor and by the door
        k = 1 - .50 * math.exp(-((x - FX) / 150) ** 2 - ((y + 420) / 160) ** 2 - ((z - 430) / 190) ** 2); k *= .66 + .34 * min(1, z / 40); return k * (1 - .28 * math.exp(-((z - 105) / 30) ** 2) * (1 if x < 60 or y > 400 else .3))
    T = (.48, .44, .40); D = 14
    for s in (-1, 1): m.extrude([(s * (W + 30), top(W + 30) + 2), (0, RIDGE + 2), (0, RIDGE + 2 + D), (s * (W + 30), top(W + 30) + 2 + D)], 0, -30, L + 30, 'Planks', (.86, .78, .72), cuts=8)
    m.extrude([(-14, RIDGE + 10), (14, RIDGE + 10), (0, RIDGE + 40)], 0, -30, L + 30, 'Planks', (.5, .45, .4))
    beam(m, (-10, 0, RIDGE - 12), (L + 10, 0, RIDGE - 12), 12, T, 1); [beam(m, (-10, s * y, top(y) - 8), (L + 10, s * y, top(y) - 8), 9, T, 3 + i + (s > 0)) for i, y in enumerate((150, 300)) for s in (-1, 1)]; [beam(m, (-8, s * (W - 6), EAVE + 4), (L + 8, s * (W - 6), EAVE + 4), 11, T, 9) for s in (-1, 1)]
    for i, x in enumerate((250, 496)):
        beam(m, (x, -W - 4, EAVE - 4), (x, W + 4, EAVE - 4), 12, T, 20 + i); beam(m, (x, 0, EAVE + 6), (x, 0, RIDGE - 20), 8, T, 22, knots=False); [beam(m, (x, s * 16, EAVE + 10), (x, s * 160, top(160) - 16), 7, T, 24, knots=False) for s in (-1, 1)]; [beam(m, (x, s * (W + 4), EAVE - 2), (x, 0, RIDGE - 28), 9, T, 26 + i) for s in (-1, 1)]
        [m.box((x - 13, s * 40 - 3, EAVE - 17), (x + 13, s * 40 + 3, EAVE + 9), 'Plain', IRON, .4) for s in (-1, 1)]
    shade(m, n0, age); C = (.33, .27, .23)
    casing(m, 'x', 0, 1, *DOOR, 0, 215, 18, 11, C); [casing(m, 'x', 0, 1, *w, 18, 10, C) for w in WINS]; [m.box((-6, w[0] - 14, 86), (13, w[1] + 14, 90.4), 'Paint', C, .9, along=1) for w in WINS]; casing(m, 'x', L, -1, *BACK, 0, 208, 18, 10, C); m.box((-16, DOOR[0], -3), (2, DOOR[1], 1.2), 'Pine', (.36, .32, .28), .6, along=1)
    # behind the open door: a passage, some shelves, and a wall
    a, b, c, d = L + 18, L + 190, 84, 276; Q = (.42, .37, .33); m.box((a, c, -2), (b, d, 0), 'Planks', Q, 0); m.box((a - 2, c - 12, -2), (b + 12, c, 262), 'Planks', Q, 0, along=0); m.box((a - 2, d, -2), (b + 12, d + 12, 262), 'Planks', Q, 0, along=0); m.box((b, c - 12, -2), (b + 12, d + 12, 262), 'Planks', Q, 0, along=1); m.box((a - 2, c - 12, 250), (b + 12, d + 12, 262), 'Planks', Q, 0, along=0)
    for z in (96, 134, 172): m.box((b - 26, c + 6, z), (b, d - 40, z + 2.6), 'Pine', (.40, .34, .28), .5, along=1)
    r = random.Random(4)
    for z in (98.8, 136.8, 174.8):
        y = c + 18
        while y < d - 60: w = r.uniform(5, 9); m.at((b - 13, y, z)); m.lathe([[w * .8, 0], [w, 1], [w, r.uniform(8, 20)], [w * .7, 22], [.1, 22]], 'Enamel', r.choice(((.55, .53, .48), (.30, .06, .05), (.2, .2, .2))), seg=14, cap=False); m.at(); y += w * 2 + r.uniform(3, 22)
    return m
def windows():
    m, g = Model('Lodge_Windows'), Model('Lodge_Glass'); T = (.34, .10, .08); f = Model('Lodge_Frost'); sn = Model('Lodge_SillSnow')
    for k, (a, b, c, d) in enumerate(WINS):
        x = -10; mid = (a + b) / 2
        for p, q, e, h in ((a, a + 5, c, d), (b - 5, b, c, d), (mid - 3, mid + 3, c, d), (a, b, c, c + 6), (a, b, d - 5, d)): m.box((x - 2, p, e), (x + 2, q, h), 'Paint', T, .5, along=1 if q - p > 20 else 2)
        for y0, y1 in ((a + 5, mid - 3), (mid + 3, b - 5)):
            m.box((x - 1.2, y0, 149), (x + 1.2, y1, 151.6), 'Paint', T, .4, along=1); g.box((x - .2, y0 - 1, c + 5), (x + .2, y1 + 1, d - 4), 'Glass', bevel=0); w = (y0 + y1) / 2; m.box((x - 1.2, w - 1.2, c + 5), (x + 1.2, w + 1.2, d - 4), 'Paint', T, .4, along=2)
            for e0, e1 in ((c + 6, 149), (151.6, d - 5)):
                for p, q in ((y0, w - 1.2), (w + 1.2, y1)): f.card([(x + .4, q, e0), (x + .4, p, e0), (x + .4, p, e1), (x + .4, q, e1)], 'Frost')
        m.tube(curve([(x + 2, mid - 1, 146), (x + 5, mid - 1, 146), (x + 5.4, mid - 1, 138)], 3), .6, 'Steel', (.4, .34, .26), seg=6)
        sn.sheet(lambda u, v: (-19 - 12 * v, a + (b - a) * u, c - 3 + (10 + 5 * math.sin(6 * u + k) + 2 * math.sin(17 * u)) * (1 - v) * min(1, 9 * u, 9 * (1 - u)) ** .5), 26, 4, 'Snow', size=(200, 14))
        rod = Model('Lodge_Rod%d' % k); rod.tube([(10, a - 26, 226), (10, b + 26, 226)], 1.4, 'Wood', (.8, .7, .6), seg=8); [rod.ball((10, y, 226), 2.6, 'Wood', (.8, .7, .6), seg=10, rings=7) for y in (a - 28, b + 28)]; [rod.box((-2, y - 1.4, 223), (11, y + 1.4, 229), 'Wood', (.8, .7, .6), .4) for y in (a - 18, b + 18)]
        for s, (y0, y1) in ((-1, (a - 22, a + 34)), (1, (b - 26, b + 22))):
            def cu(u, v, y0=y0, y1=y1, s=s): t = 1 - (.42 if (k, s) != (1, -1) else .06) * math.sin(math.pi * min(1, v * 1.18)) ** 2; e = y0 if s < 0 else y1; o = y1 if s < 0 else y0; return (10 + (2.6 * math.sin(u * 34 + .8 * math.sin(4 * v)) + 1.1 * math.sin(u * 71 + s)) * (.6 + .5 * v), e + (o - e) * u * t + .8 * math.sin(5 * v + 7 * u), 225 - (152 + 2 * math.sin(8 * u)) * v)
            cloth(rod, cu, 44, 10, 'Wool', (.23, .030, .026), (110, 150), .32)

# ---------------------------------------------------------------- field stones
def stones(m, rect, to, seed, size=(27, 19), deep=6.5, gap=1.5, tint=STONE):
    """A wall of field stones: every one a cell round its own point, rounded and domed. to(u, v, d) gives the place in the room, d is how far out."""
    r = random.Random(seed); u0, u1, v0, v1 = rect; nu, nv = max(1, round((u1 - u0) / size[0])), max(1, round((v1 - v0) / size[1])); P_ = []
    for j in range(nv):
        n = max(1, nu + r.choice((-1, 0, 0, 1)) if nu > 2 else nu); [P_.append((u0 + (i + .5 + r.uniform(-.30, .30)) * (u1 - u0) / n, v0 + (j + .5 + r.uniform(-.30, .30)) * (v1 - v0) / nv)) for i in range(n)]
    for i, p in enumerate(P_):
        c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for j, q in enumerate(P_):
            if i == j or math.dist(p, q) > 3.4 * max(size): continue
            nx, ny = q[0] - p[0], q[1] - p[1]; w = ((q[0] + p[0]) * nx + (q[1] + p[1]) * ny) / 2 + r.uniform(-.0, .0); out = []
            for a, b in zip(c, c[1:] + c[:1]):
                fa, fb = a[0] * nx + a[1] * ny - w, b[0] * nx + b[1] * ny - w
                if fa <= 0: out.append(a)
                if fa * fb < 0: t = fa / (fa - fb); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            c = out
        if len(c) < 3: continue
        for _ in range(1): c = [q for a, b in zip(c, c[1:] + c[:1]) if math.dist(a, b) > 1.6 for q in ((a[0] * .78 + b[0] * .22, a[1] * .78 + b[1] * .22), (a[0] * .22 + b[0] * .78, a[1] * .22 + b[1] * .78))]
        cx, cy = np.mean(c, 0); n = len(c); D = deep * r.uniform(.55, 1.15); tl = (r.uniform(-.09, .09), r.uniform(-.09, .09)); V = []
        rad = max(math.dist(q, (cx, cy)) for q in c); g_ = lambda k: max(.2, 1 - gap * r.uniform(.8, 1.2) / rad) * k
        for k, d in ((1.0, -1.6), (.98, .42), (.86, .84), (.48, 1.03)):
            for a, b in c: q = g_(k) if k == 1.0 else max(.2, 1 - gap / rad) * k; x, y = cx + (a - cx) * q, cy + (b - cy) * q; V.append(to(x, y, (D * d if d > 0 else d) + (((x - cx) * tl[0] + (y - cy) * tl[1]) if d > 0 else 0) + (.45 * math.sin(x * .8 + i) * math.sin(y * .9 + i) if d > .5 else 0)))
        F = [[j * n + a, j * n + (a + 1) % n, (j + 1) * n + (a + 1) % n, (j + 1) * n + a] for j in range(3) for a in range(n)] + [[3 * n + a for a in range(n)]]; g = r.uniform(.42, 1.12); h = r.choice(((1, .97, .92), (1, .90, .80), (.90, .95, 1), (1, 1, .98), (.92, .84, .78))); m.add(V, F, 'Concrete', tuple(tint[k] * g * h[k] for k in range(3)), smooth=True, scale=.42)
def fireplace():
    m = Model('Lodge_Fireplace'); MO = (.36, .34, .315); x0, x1 = FX - FW, FX + FW; o0, o1, oz0, oz1 = FX - 60, FX + 60, 26, 116; Z = 492; y = FY; n0 = 0
    for a, b in (((x0 + 2, -W - 6, 0), (o0, y - 2, Z)), ((o1, -W - 6, 0), (x1 - 2, y - 2, Z)), ((o0 - 1, -W - 6, oz1 + 4), (o1 + 1, y - 2.2, Z)), ((o0 - 1, -W - 6, 0), (o1 + 1, y - 2.2, oz0 - 1)), ((o0 - 1, -W - 6, oz0 - 2), (o1 + 1, -W + 5, oz1 + 6))): m.box(a, b, 'Plaster', MO, 0)
    front = lambda u, v, d: (u, y - 1 + d, v); left = lambda u, v, d: (x0 + 1 - d, u, v); right = lambda u, v, d: (x1 - 1 + d, u, v)
    stones(m, (x0, o0, 0, 146), front, 1, (30, 21)); stones(m, (o1, x1, 0, 146), front, 2, (30, 21)); stones(m, (x0, x1, 162, Z), front, 3, (34, 23)); stones(m, (-W, y, 0, Z), left, 5, (32, 22)); stones(m, (-W, y, 0, Z), right, 6, (32, 22)); stones(m, (o0, o1, 0, oz0), front, 7, (30, 14), 3)
    # one long stone carries it all, cracked long ago
    for a, b in ((o0 - 9, FX + 21), (FX + 22, o1 + 9)): m.box((a, y - 40, oz1), (b, y + 5.5, 147), 'Concrete', (.50, .48, .46), 2.4, seg=3)
    # the hearth, one step high; the back is black
    m.box((x0 - 24, y - 4, 0), (x1 + 24, -317, 20), 'Plaster', MO, 0); stones(m, (x0 - 26, x1 + 26, y + 2, -314), lambda u, v, d: (u, v, 19.6 + .55 * d), 8, (40, 34), 4.5, 1.2, (.56, .55, .54)); stones(m, (x0 - 26, x1 + 26, 0, 21), lambda u, v, d: (u, -318 + d, v), 9, (32, 21), 4); [stones(m, (y, -316, 0, 21), (lambda u, v, d, s=s: ((x0 - 24.5 - d) if s < 0 else (x1 + 24.5 + d), u, v)), 10 + s, (32, 21), 4) for s in (-1, 1)]
    r = random.Random(3)
    m.box((o0 - 2, -W + 3, oz0 - 1), (o1 + 2, -W + 5.2, oz1 + 5), 'Concrete', (.012, .010, .010), 0)
    for i in range(4):       # fire brick at the back, black with soot from edge to edge
        for j in range(8): x = o0 + 1 + 17.2 * j + 8.6 * (i % 2); g = r.uniform(.8, 1.2); x < o1 + 6 and m.box((x - 8, -W + 4, oz0 + 22 * i + .4), (min(o1 + 1, x + 8.6), -W + 7 + r.uniform(0, .7), oz0 + 22 * i + 21.6), 'Concrete', (.020 * g, .016 * g, .014 * g), .7)
    [m.box((o0 - 3 if s < 0 else o1 - 1, -W + 4, oz0 - 1), (o0 + 1 if s < 0 else o1 + 3, y, oz1 + 1), 'Concrete', (.024, .019, .017), .5) for s in (-1, 1)]; m.box((o0, -W + 4, oz0 - 2), (o1, y + 2, oz0 + .5), 'Concrete', (.12, .11, .105), .4)
    # the shelf: half a log on two stones
    for s in (-1, 1): m.box((FX + s * 88 - 10, y - 2, 134), (FX + s * 88 + 10, y + 17, 149.5), 'Concrete', (.55, .53, .5), 3, seg=3)
    pr = [(y - 3, 163)] + [(y + 14 + 14 * math.cos(t), 163 - 14 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)] + [(y - 3, 149)]; m.extrude(pr, 0, x0 - 16, x1 + 16, 'Pine', (.40, .30, .23), cuts=6, bend=lambda v: (v[0], v[1] + (.9 * math.sin(v[0] * .05) if v[1] > y + 3 else 0), v[2]))
    shade(m, 0, lambda x, yy, z: (1 - .72 * math.exp(-((x - FX) / 62) ** 2 - ((z - 128) / 34) ** 2) * (z > 100)) * (.72 + .28 * min(1, max(0, z - 20) / 50 if yy < y + 9 else 1)))
    f = Model('Lodge_Fire'); P_ = 'Plain'      # irons, three logs that are nearly gone, what glows under them
    for s in (-1, 1): m_ = f; f.box((s * 27 - 1.6, -36, 6), (s * 27 + 1.6, 12, 9), P_, IRON, .5); f.tube(curve([(s * 27, 12, 0), (s * 27, 12.6, 14), (s * 27, 12, 26)], 3), [1.6, 1.2, 1.4, 1.4, 1.2, 1.1, 1.1][:7], P_, IRON, seg=8); f.ball((s * 27, 12, 28), 2.8, 'Steel', BRASS, seg=12, rings=8); [f.tube([(s * 27, q, 0), (s * 27, q, 7)], 1.3, P_, IRON, seg=6) for q in (-34, 8)]
    CH = (.020, .016, .015)
    for a, b, q in (((-42, -22, 13), (38, -17, 14), 7), ((-34, -4, 12.6), (44, -9, 12.6), 6), ((-20, -14, 23), (30, -11, 21), 5.4)): n = 14; r2 = random.Random(int(q * 10)); f.tube([Vector(a).lerp(Vector(b), i / n) + Vector((0, 0, r2.uniform(-.5, .5))) for i in range(n + 1)], [q * r2.uniform(.78, 1.05) * (1 - .35 * math.exp(-((i / n - .5) / .16) ** 2)) for i in range(n + 1)], 'Shingle', CH, seg=9)
    for i in range(110):
        x, yy = r.gauss(0, 20), r.gauss(-13, 8); q = r.uniform(.8, 2.4); f.at((max(-46, min(46, x)), max(-34, min(9, yy)), .8 + 6 * math.exp(-(x / 22) ** 2) * r.random()), (r.uniform(-50, 50), r.uniform(-30, 30), r.uniform(0, 90))); f.box((-q, -.8 * q, -.6 * q), (q, .8 * q, .6 * q), r.choice(('LodgeEmber', 'LodgeEmber', 'LodgeEmber', 'LodgeFire', P_, P_)) if abs(x) < 30 else P_, (.04, .035, .033), bevel=.3, seg=1)
    for i in range(30): x = r.uniform(-24, 28); f.at((x, r.choice((-14, -17)) + r.uniform(-2, 2), 19 + r.uniform(-2, 0)), (r.uniform(-40, 40), 0, r.uniform(0, 90))); f.box((-1.7, -1, -.5), (1.7, 1, .5), r.choice(('LodgeEmber', 'LodgeFire')), bevel=.3, seg=1)
    f.at(); f.sheet(lambda u, v: (-46 + 92 * u, -34 + 44 * v, .4 + 3.4 * math.exp(-((u - .5) / .3) ** 2 - ((v - .45) / .3) ** 2) + .4 * math.sin(40 * u) * math.sin(23 * v)), 20, 10, 'Concrete', (.42, .40, .39))
    for x, h in ((-8, 9), (3, 13)): f.sheet(lambda u, v, x=x, h=h: (x + 2.6 * (1 - v) ** .8 * math.cos(6.2832 * u) * (.4 + 2 * v if v < .3 else 1) + 1.6 * math.sin(4 * v + x), -13 + 1.5 * (1 - v) * math.sin(6.2832 * u), 17 + h * v), 7, 6, 'LodgeFire')
    f.at()
    t = Model('Lodge_Tools')      # poker, shovel and broom on a stand; tongs are missing
    t.lathe([[10, 0], [10.4, .8], [3, 2.4], [1, 4], [.8, 62]], P_, IRON, seg=20); t.tube([(-9, 0, 58), (9, 0, 58)], .6, P_, IRON, seg=6); t.tube(curve([(-2, 0, 62), (0, 0, 70), (2, 0, 62)], 4), .5, 'Steel', BRASS, seg=6)
    for k, x in enumerate((-8, 8, 0)): yy = 3 if k < 2 else -3; t.tube([(x, yy, 6), (x, yy, 64)], .5, P_, IRON, seg=6); t.ball((x, yy, 65), 1.3, 'Steel', BRASS, seg=9, rings=6)
    t.box((-12, 2.6, 5), (-4, 3.4, 16), P_, IRON, .3); [t.tube([(0, -3, 16), (.8 * (i - 4), -3 + .3 * (i % 3), 3)], .3, 'Canvas', (.45, .33, .17), seg=3) for i in range(9)]
    k = Model('Lodge_Cradle')     # iron cradle for the logs: three are left
    for y_ in (-18, 18): k.tube(curve([(-26, y_, 44), (-24, y_, 20), (-14, y_, 5), (0, y_, 2.6), (14, y_, 5), (24, y_, 20), (26, y_, 44)], 5), 1.1, P_, IRON, seg=7); [k.tube([(x, y_, 0), (x * .8, y_, 6)], 1.1, P_, IRON, seg=6) for x in (-14, 14)]
    [k.tube([(x, -18, z), (x, 18, z)], .8, P_, IRON, seg=6) for x, z in ((-24, 20), (24, 20), (0, 2.6), (-26, 44), (26, 44))]; split(k, (-6, 0, 11), (200, 0, 92), 44, 9, 1); split(k, (9, 1, 12), (30, 0, 87), 46, 8.4, 2); split(k, (1, -1, 20), (110, 0, 96), 42, 8.6, 3)

# ---------------------------------------------------------------- the gallery and the stairs
def gallery():
    m = Model('Lodge_Gallery'); T, T2 = (.47, .42, .37), (.58, .51, .45); m.box((GX, -W - 2, GZ - 7), (L + 2, W + 2, GZ), 'Planks', (.74, .68, .62), .4, along=1); m.box((GX + 1, -W, GZ - 9), (L, W, GZ - 7.2), 'Planks', (.60, .54, .48), 0, along=1); beam(m, (GX + 9, -W - 3, GZ - 22), (GX + 9, W + 3, GZ - 22), 13, T, 40)
    for i in range(8): beam(m, (GX + 2, -392 + 112 * i, GZ - 16), (L + 4, -392 + 112 * i, GZ - 16), 7.4, T, 41 + i, 10)
    for y in (-215, 52, 334): beam(m, (GX + 9, y, 0), (GX + 9, y, GZ - 30), 12, T2, 60 + int(y)); m.box((GX - 5, y - 14, 0), (GX + 23, y + 14, 7), 'Pine', T, 1.2); [beam(m, (GX + 9, y + s * 7, GZ - 88), (GX + 9, y + s * 48, GZ - 33), 5.5, T, 70, knots=False) for s in (-1, 1)]
    r = random.Random(5); x = GX + 5
    for y in (-442, -215, 52, 334, 442) : beam(m, (x, y, GZ - 4), (x, y, GZ + 104), 6.5, T2, 80, 10, False) if y != 442 else None
    beam(m, (x, -W, GZ + 94), (x, 336, GZ + 94), 5.6, T2, 81, 10); beam(m, (x, -W, GZ + 13), (x, 336, GZ + 13), 4.2, T2, 82, 9)
    y = -430
    while y < 326:
        if min(abs(y - q) for q in (-215, 52)) > 9: p = [(x + r.uniform(-1.5, 1.5) * (k in (1, 2)), y + r.uniform(-2.4, 2.4) * (k in (1, 2)), GZ + 12 + 82 * k / 3) for k in range(4)]; m.tube(curve(p, 2), [2.0, 1.9, 1.8, 2.0, 1.7, 1.8, 1.7], 'Pine', tuple(q * r.uniform(.85, 1.15) for q in T2), seg=6)
        y += r.uniform(15, 18)
    # the wall up there: two doors, a window between them
    for a, b, n in ((-196, -112, 0), (30, 114, 1)):
        C = (.33, .27, .23); X = L - .5; m.box((X - 2, a, GZ), (X + 1, b, GZ + 200), 'Paint', (.26, .055, .045), .3, along=2); [m.box((X - 5, p, GZ), (X + 1, q, GZ + 208), 'Paint', C, .7, along=2) for p, q in ((a - 9, a + 1), (b - 1, b + 9))]; m.box((X - 6, a - 10, GZ + 199), (X + 1, b + 10, GZ + 209), 'Paint', C, .7, along=1)
        for z0, z1 in ((20, 90), (104, 184)): [m.box((X - 3.4, p, GZ + z0), (X - 1.6, q, GZ + z1), 'Paint', (.24, .05, .042), .7, along=2) for p, q in ((a + 11, (a + b) / 2 - 4), ((a + b) / 2 + 4, b - 11))]
        m.at((X - 2, b - 9, GZ + 98), (0, -90, 0)); m.lathe([[2, 0], [1.2, 2], [2.8, 4], [2.6, 6.4], [.1, 7]], 'Steel', BRASS, seg=14); m.at(); m.card([(X - 2.3, (a + b) / 2 - 4, GZ + 150), (X - 2.3, (a + b) / 2 + 4, GZ + 150), (X - 2.3, (a + b) / 2 + 4, GZ + 158), (X - 2.3, (a + b) / 2 - 4, GZ + 158)], 'Lodge', SPOT['key%d' % (2 * n)])
    a, b, c, d = -84, 4, 402, 500; X = L - 1; m.box((X - 1.4, a, c), (X, b, d), 'LodgeNight', bevel=0); C = (.33, .27, .23); [m.box((X - 6, p, e), (X + .5, q, f), 'Paint', C, .6, along=1 if q - p > 30 else 2) for p, q, e, f in ((a - 8, a + 1, c - 8, d + 8), (b - 1, b + 8, c - 8, d + 8), (a - 9, b + 9, d - 1, d + 9), (a - 9, b + 9, c - 9, c + 1), (-42, -38, c, d), (a, b, 449, 453))]
    f = Model('Lodge_FrostHigh'); [f.card([(X - 1.7, p, e), (X - 1.7, q, e), (X - 1.7, q, g), (X - 1.7, p, g)], 'Frost') for p, q in ((a + 1, -42), (-38, b - 1)) for e, g in ((c + 1, 449), (453, d - 1))]
    # fourteen steps, each half a log, worn in the middle
    n, x0, y0, y1 = 14, 320, 348, 444; h = GZ / n; t = (GX - x0) / n
    for i in range(n - 1):
        z = h * (i + 1); xx = x0 + t * i - 2; p = [(xx, z), (xx + t + 3, z)] + [(xx + (t + 3) / 2 + (t + 3) / 2 * math.cos(q), z - 9.6 * math.sin(q) - .4) for q in np.linspace(.12, math.pi - .12, 8)]; g = r.uniform(.85, 1.1)
        m.extrude(p, 1, y0, y1, 'Pine', tuple(q * g for q in T2), cuts=8, bend=lambda v, z=z: (v[0], v[1], v[2] - (1.3 * math.exp(-((v[1] - 398) / 22) ** 2) if v[2] > z - .3 else 0)))
    for y in (y0 + 13, y1 - 13): beam(m, (x0 - 6, y, -2), (GX + 4, y, GZ - 20), 8, T, 90, 10)
    for k, xx in enumerate((x0 + 6, x0 + 146, x0 + 286, GX - 8)): z = GZ * (xx - x0) / (GX - x0); beam(m, (xx, y0 - 2, max(0, z - 14)), (xx, y0 - 2, z + 104), 5, T2, 95 + k, 9, False)
    beam(m, (x0 - 10, y0 - 2, 90), (GX + 8, y0 - 2, GZ + 94), 4.8, T2, 99, 9); beam(m, (x0 + 4, y0 - 2, 34), (GX, y0 - 2, GZ + 28), 3.4, T2, 98, 8, False); m.ball((x0 + 6, y0 - 2, 110), 7, 'Pine', T2, seg=14, rings=9)
    shade(m, 0, lambda x, y, z: (.74 + .26 * min(1, z / 30)) * (1 - .30 * math.exp(-((x - 640) / 160) ** 2 - ((y + 380) / 130) ** 2 - ((z - 290) / 70) ** 2)))
    b = Model('Lodge_Banner'); u0, v0, u1, v1 = SPOT['banner']; n = 40; w, hh = 252, 38      # painted on a sheet, tied to the rail, one corner down
    f = lambda i, j: (-1.0 - 2.4 * math.sin(math.pi * i / n * 5) * (1 - j / 6) ** 1.2 * .8 - 1.2 * (1 - j / 6), -w / 2 + w * i / n + .8 * math.sin(j), hh * j / 6 - 9 * math.sin(math.pi * i / n) - (16 * st(.82, 1, i / n) if True else 0) - 2.0 * abs(math.sin(math.pi * i / n * 5)) * (j == 6))
    for off, mt in ((0, 'Lodge'), (.25, 'Canvas')): V = [tuple(np.add(f(i, j), (off, 0, 0))) for j in range(7) for i in range(n + 1)]; F = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i][::(1 if off == 0 else -1)] for j in range(6) for i in range(n)]; b.add(V, F, mt, (.35, .06, .05) if off else (1, 1, 1), uv=[[(u0 + (u1 - u0) * i_ / n, v0 + (v1 - v0) * j_ / 6) for i_, j_ in [(q % (n + 1), q // (n + 1)) for q in fc]] for fc in F] if off == 0 else None, smooth=True)
    [b.tube([f(i, 6), (6, f(i, 6)[1] - 2, hh + 11)], .35, 'Wool', (.6, .55, .45), seg=4) for i in (0, 10, 20, 30)]; b.tube([f(n, 6), tuple(np.add(f(n, 6), (0, 2, -14)))], .3, 'Wool', (.6, .55, .45), seg=4)

# ---------------------------------------------------------------- leather, table, cards
def chester(name, w, seats):
    """A sofa of buttoned leather; whoever sits looks to +x. The seat has kept the shape of people."""
    m = Model(name); V_ = 'Vinyl'; T = (.52, .62, .60); a = w / 2; IN = a - 17
    prof = curve([(-19, 36), (-24, 52), (-27, 66), (-28, 72), (-31, 78.6), (-37, 81), (-43, 78), (-45, 71), (-43, 62), (-42, 40), (-42, 9)], 3); n = len(prof) - 1; L_ = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(prof, prof[1:])])]); N_ = (np.roll(np.array(prof), -1, 0) - np.roll(np.array(prof), 1, 0)); N_[0] = np.subtract(prof[1], prof[0]); N_[-1] = np.subtract(prof[-1], prof[-2]); N_ /= np.linalg.norm(N_, axis=1)[:, None]
    def tuft(s, l):     # s along the leather, l up the profile: diamonds of buttons
        if l > 46: return 0
        cs, cl = 17., 15.; k = 0; best = 9e9
        for q in (0, 1):
            y = ((s / cs + .5 * q) % 1 - .5) * cs; z = ((l / cl + .5 * q) % 1 - .5) * cl; best = min(best, math.hypot(y, z))
        d1 = abs(((s / cs + l / cl) % 1) - .5); d2 = abs(((s / cs - l / cl) % 1) - .5); return 2.1 * min(1, best / 7) ** .7 - .7 * math.exp(-(min(.5 - d1, .5 - d2) / .05) ** 2) - .3
    def roll(along, lo, hi, flip, at_):
        nu = int((hi - lo) / 4.6); 
        def f(u, v): i = min(n, int(round(v * n))); s = lo + (hi - lo) * u; e = tuft(s, L_[i]) * min(1, 8 * u, 8 * (1 - u)); p = prof[i]; x, z = p[0] - e * -N_[i][1] * -1 * -1, p[1] + e * -N_[i][0] * -1; x = p[0] + e * N_[i][1]; z = p[1] - e * N_[i][0]; return (x, s, z) if along == 'y' else (s, flip * (at_ + (-19 - x)), z)
        m.sheet(f, nu, n, V_, T, size=(hi - lo, L_[-1])); 
        for j, u in ((0, 0), (1, 1)): m.add([f(u, i / n) for i in range(n + 1)], [list(range(n + 1))], V_, T)
        for q in (0, 1):
            for i in range(-8, 9):
                s = (i + .5 * q) * 17
                if lo + 5 < s < hi - 5:
                    for k in range(1, 4): l = (k - .5 * q) * 15; j = int(np.argmin(abs(L_ - l))); (4 < l < 44) and m.ball(f((s - lo) / (hi - lo), j / n), 1.0, V_, tuple(.7 * c for c in T), seg=8, rings=5)
    roll('y', -a + 3, a - 3, 1, 0); [roll('x', -30, 36, s, IN) for s in (-1, 1)]
    for s in (-1, 1): m.sheet(lambda u, v, s=s: (36.4 + 1.2 * math.sin(math.pi * v), s * (IN + 14 + (10.8 - .0) * math.cos(6.2832 * u) * v * 1), 70 + 11 * math.sin(6.2832 * u) * v), 20, 3, V_, T); m.box((-30, s * IN, 8), (36, s * (IN + 22), 62), V_, T, 2.5, seg=3)
    m.box((-40, -a + 6, 8), (37, a - 6, 32), V_, T, 2.4, seg=3); m.box((-38, -a + 8, 6), (35, a - 8, 9), 'Wood', (.7, .6, .5), .5); q = 2 * IN / seats; r = random.Random(3)
    for i in range(seats):
        y0 = -IN + q * i; k = r.uniform(1.6, 4.2)
        def cu(u, v, up, y0=y0, k=k): x, y = 2 * u - 1, 2 * v - 1; e = (1 - x ** 6) ** .5 * (1 - y ** 6) ** .5; return (8.5 + 30.5 * x, y0 + q / 2 + (q / 2 - .6) * y, 39 + up * 6.6 * e ** .7 - (k * math.exp(-((x + .1) / .55) ** 2 - (y / .5) ** 2) + .5 * math.sin(7 * y + 3 * x) * (1 - x * x) if up > 0 else 0))
        [m.sheet(lambda u, v, up=up: cu(u, v, up), 11, 11, V_, T, size=(60, q)) for up in (1, -1)]; m.tube([cu(u, v, .3) for u, v in [(i_ / 8, 0) for i_ in range(8)] + [(1, i_ / 8) for i_ in range(8)] + [(1 - i_ / 8, 1) for i_ in range(8)] + [(0, 1 - i_ / 8) for i_ in range(8)]], .6, V_, tuple(.8 * c for c in T), seg=5, closed=True)
    [(m.at((x, y, 0)), m.lathe([[1.6, 0], [2.6, 2], [3.4, 4], [3.6, 7]], 'Wood', (.8, .7, .6), seg=12)) for x in (-34, 30) for y in (-a + 12, a - 12)]; m.at(); shade(m, 0, lambda x, y, z: 1 + .5 * math.exp(-((z - 80) / 5) ** 2) * (abs(math.sin(y * .05 + 1)) > .6) - .25 * (z < 20)); return prof
def plaid(name, f, nu, nv, turns=(1, 1)):
    m = Model(name); u0, v0, u1, v1 = SPOT['plaid']; 
    for off, sg in ((0, 1), (.5, -1)):
        V = [tuple(np.add(f(i / nu, j / nv), (0, 0, -off))) for j in range(nv + 1) for i in range(nu + 1)]; F = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i][::sg] for j in range(nv) for i in range(nu)]
        m.add(V, F, 'Lodge', (1, 1, 1), uv=[[(u0 + (u1 - u0) * (q % (nu + 1)) / nu, v0 + (v1 - v0) * (q // (nu + 1)) / nv) for q in fc] for fc in F], smooth=True)
    E = [f(i / nu, 0) for i in range(nu)] + [f(1, j / nv) for j in range(nv)] + [f(1 - i / nu, 1) for i in range(nu)] + [f(0, 1 - j / nv) for j in range(nv)]; m.tube(E, .5, 'Wool', (.10, .02, .018), seg=5, closed=True); return m
def longtable():
    m = Model('Lodge_LongTable'); r = random.Random(2); T = (.46, .34, .25)
    for i, (a, b) in enumerate(((-44, -15.4), (-15, 13.6), (14, 44))): m.box((-162 + r.uniform(-2, 2), a, 70), (162 + r.uniform(-2, 2), b, 76), 'Pine', tuple(q * r.uniform(.88, 1.1) for q in T), 1.3, seg=3, along=0)
    for s in (-1, 1):
        x = s * 112; [beam(m, (x, -34, 0), (x, 26, 70), 5.4, T, 1, 9, False), beam(m, (x + 1, 34, 0), (x + 1, -26, 70), 5.4, T, 2, 9, False)]; m.box((x - 5, -40, 64), (x + 5, 40, 70), 'Pine', T, .8, along=1)
    beam(m, (-124, 0, 33), (124, 0, 33), 4.6, T, 3, 9)
    shade(m, 0, lambda x, y, z: 1 - .35 * max(0, math.sin(x * .021 + 1) * math.sin(y * .05)) - .3 * (z < 12)); b = Model('Lodge_Bench')
    b.extrude([(-15, 45), (15, 45)] + [(15 * math.cos(q), 45 - 11 * math.sin(q)) for q in np.linspace(.1, math.pi - .1, 9)], 0, -140, 140, 'Pine', (.50, .38, .28), cuts=8, bend=lambda v: (v[0], v[1] + .6 * math.sin(v[0] * .03), v[2] - (.8 * math.exp(-(math.sin(v[0] * .045) / .5) ** 2) if v[2] > 44.5 else 0))); [beam(b, (x + 5 * s_, y * 1.5, 0), (x, y * .7, 37), 3.4, (.44, .33, .24), 4, 8, False) for x, s_ in ((-112, -1), (112, 1)) for y in (-9, 9)]
def cup(m, tint, fill=True): m.lathe([[3.7, 0], [4.1, .4], [4.3, 8.6], [4.05, 8.6], [3.9, 1], [.1, .9]], 'Enamel', tint, seg=18, cap=False); m.tube(curve([(4.1, 0, 7), (6.8, 0, 6.8), (6.7, 0, 3), (4.0, 0, 2.2)], 4), .4, 'Enamel', tint, seg=6); fill and m.add([(3.95 * math.cos(q), 3.95 * math.sin(q), 5.4) for q in np.linspace(0, 6.2832, 15)[:-1]], [list(range(14))], 'Plain', (.05, .028, .016))
def candle(m, h, r, flame=None, tint=(.80, .74, .60)):
    m.lathe([[r * 1.5, 0], [r * 1.1, .5], [r, 1.4], [r, h - .4], [r * .92, h], [r * .5, h - .7], [.1, h - .8]], 'Plain', tint, seg=14, cap=False); [m.tube([(r * math.cos(a), r * math.sin(a), h - .3), (r * 1.06 * math.cos(a), r * 1.06 * math.sin(a), h * (1 - q))], [.45, .3], 'Plain', tint, seg=5) for a, q in ((.4, .5), (2.1, .8), (3.9, .35), (5.2, .66))]; m.tube([(0, 0, h - .9), (.2, 0, h + .9)], .12, 'Plain', DARK, seg=4)
    if flame: m.lathe([[.15, h + .4], [.62, h + 1.6], [.5, h + 3], [.05, h + 5]], flame, seg=10, cap=False)
def tablethings():
    W_ = (.70, .68, .62); c = Model('Lodge_Candles'); c.lathe([[19, 0], [19.6, .3], [21, 1.8], [21.3, 1.8], [19.6, .7], [.1, .5]], 'Steel', (.55, .50, .45), seg=36, cap=False)      # what is left of a box of them, in a tin lid
    for x, y, h, r_, l in ((-8, -5, 9, 2.6, 1), (3, 6, 6, 3.0, 1), (9, -6, 12.6, 2.2, 1), (-4, 10, 3, 2.8, 0), (12, 5, 2.4, 2.6, 0), (-13, 4, 4.4, 2.2, 1), (2, -13, 2, 2.8, 0)):
        old = c.M; c.at((x, y, .6)); candle(c, h, r_, 'LodgeFlame' if l else None); c.at()
    k = Model('Lodge_Cake'); k.lathe([[15, 0], [16, .4], [17.4, 1.6], [17.2, 1.9], [15, .9], [.1, .8]], 'Enamel', W_, seg=36, cap=False); a0, a1 = 1.05, 6.2832; R = 12.4; IC, SP, JA = (.74, .67, .57), (.40, .21, .10), (.26, .025, .02); r = random.Random(8); ph = [r.uniform(0, 6.3) for _ in range(9)]      # a birthday cake somebody made: two slices gone, gone hard
    side = lambda a, z: R + .28 * math.sin(3 * a + ph[0]) + .16 * math.sin(7 * a + z * .5 + ph[1]) + .20 * math.sin(2.3 * z + 1.6 * math.sin(4 * a + ph[2])) - .5 * (z / 10) ** 6        # icing put on with a knife, in strokes
    def lid(a, q): t = (a * 2.1 + q * .55) + .5 * math.sin(2 * a + ph[3]); return 10.1 + .30 * math.sin(5.2 * t) * min(1, q / 3) + .35 * math.sin(a + ph[4]) * q / R + .45 * math.exp(-((q - R + 1.3) / 1.0) ** 2) * (.6 + .5 * math.sin(6 * a + ph[5])) - .45 * math.exp(-((q * math.sin(a + 2.2) - 2) / .7) ** 2)       # turns of the knife, a rim pushed up, one long scrape
    A = lambda u: a0 + (a1 - a0) * u
    k.sheet(lambda u, v: (side(A(u), 1 + 9.2 * v) * math.cos(A(u)), side(A(u), 1 + 9.2 * v) * math.sin(A(u)), 1 + v * (lid(A(u), R) - 1.05)), 72, 12, 'Plain', IC, size=(70, 10)); k.sheet(lambda u, v: ((side(A(u), 10.2) * v + .02) * math.cos(A(u)), (side(A(u), 10.2) * v + .02) * math.sin(A(u)), lid(A(u), max(.4, R * v))), 72, 12, 'Plain', IC, size=(70, 12))
    for a, s in ((a0, -1), (a1, 1)):       # the cut: two layers of crumb with jam between, icing on top and outside, dragged down by the knife
        c, d = math.cos(a), math.sin(a); g = lambda u, z, o=0.: ((R - .1) * u * c + s * d * -o, (R - .1) * u * d + s * c * o, z); zt = lid(a, R * .6) - .02
        def cut(u, v): o = .22 * math.sin(23 * u + 31 * v + s) * math.sin(17 * u - 13 * v) - .1; return g(u, 1 + (zt - 1) * v, o)
        k.sheet(cut, 20, 14, 'Concrete', SP, size=(12, 9), scale=.3); jam = lambda e, w: [g(u, 5.3 + .25 * math.sin(9 * u + s) + e * w * (.5 + .3 * math.sin(31 * u)), .14) for u in np.linspace(.01, .97, 24)]
        J, K_ = jam(-1, .7), jam(1, .7); k.add(J + K_, [[i, i + 1, 25 + i, 24 + i] for i in range(23)], 'Plain', JA); J, K_ = [g(u, zt - 1.0 - .6 * max(0, math.sin(13 * u + 2 * s)) ** 3, .16) for u in np.linspace(0, 1, 30)], [g(u, zt + .02, .16) for u in np.linspace(0, 1, 30)]; k.add(J + K_, [[i, i + 1, 31 + i, 30 + i] for i in range(29)], 'Plain', IC)
        J, K_ = [g(.93 + .02 * math.sin(3 * z), z, .16) for z in np.linspace(1, 10, 10)], [g(1.0, z, .16) for z in np.linspace(1, 10, 10)]; k.add(J + K_, [[i, i + 1, 11 + i, 10 + i] for i in range(9)], 'Plain', IC)
    def rose(x, y, z, q, h): n_ = r.uniform(0, 6); k.at((x, y, z)); k.sheet(lambda u, v: (lambda w: (q * w * math.cos(6.2832 * u), q * w * math.sin(6.2832 * u), h * v ** .8))((1 - v ** 1.5) * (1 + .20 * math.sin(6 * 6.2832 * u + 5 * v + n_))), 24, 5, 'Plain', (.56, .20, .17), size=(8, 3)); k.at()       # piped, and no two the same
    for i, a in enumerate(np.arange(1.3, 6.2, .44)):
        if i != 6: q = 10.8 + r.uniform(-.4, .4); rose(q * math.cos(a), q * math.sin(a), lid(a, q) - .15, r.uniform(1.15, 1.5), r.uniform(.9, 1.6))
    for i in range(9): a = 1.4 + .52 * i; k.at((7.2 * math.cos(a), 7.2 * math.sin(a), lid(a, 7.2) - .1), (r.uniform(-14, 14), r.uniform(-14, 14), 0)); l = r.uniform(2.4, 5); c = ((.5, .08, .08), (.66, .66, .60), (.10, .17, .28))[i % 3]; k.tube([(0, 0, 0), (0, 0, l)], .3, 'Plain', c, seg=6); k.tube([(0, 0, l), (.1, 0, l + .5)], .07, 'Plain', DARK, seg=4); k.lathe([[.8, 0], [.5, .12], [.3, .3]], 'Plain', c, seg=8, cap=False); k.at()
    def crumb(m, x, y, z, q, t=SP): h = q * r.uniform(.25, .5); n_ = r.choice((4, 5, 6)); o = r.uniform(0, 6); P_ = [(q * r.uniform(.55, 1.2) * math.cos(o + 6.2832 * i / n_), q * r.uniform(.55, 1.2) * math.sin(o + 6.2832 * i / n_)) for i in range(n_)]; m.add([(x + p, y + w, z) for p, w in P_] + [(x + .7 * p, y + .7 * w, z + h * r.uniform(.7, 1.2)) for p, w in P_], [[i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i] for i in range(n_)] + [[n_ + i for i in range(n_)]], 'Concrete', tuple(c * r.uniform(.8, 1.3) for c in t))
    def smear(m, x, y, z, a, l, w, t): c, s = math.cos(a), math.sin(a); f = lambda u, v: (lambda p, q: (x + p * c - q * s, y + p * s + q * c, z + (.16 * math.sin(math.pi * v) + .10 * math.sin(9 * v * 2 + 1)) * (1 - u) ** .5 * min(1, 6 * u)))(l * u, w * (v - .5) * (1 - .55 * u) * (1 + .25 * math.sin(11 * u + 3 * v)) * min(1, 5 * u + .3)); m.sheet(f, 12, 6, 'Plain', t)
    for i in range(34): a = r.uniform(.05, 1.0); q = 3 + 12 * r.random() ** .7; crumb(k, q * math.cos(a), q * math.sin(a), 1.0 + .5 * max(0, q - 13), r.uniform(.12, .55))
    smear(k, 5, 3.2, 1.0, .5, 8, 2.4, IC); smear(k, 7, 6.6, 1.0, .9, 5, 1.2, JA)
    p = Model('Lodge_Plates'); [(p.at((r.uniform(-.5, .5), r.uniform(-.5, .5), 1.5 * i)), p.lathe([[6, 0], [6.6, .3], [10.6, 1.7], [10.9, 2.1], [10.4, 2.0], [6.4, .8], [.1, .7]], 'Enamel', W_, seg=26, cap=False)) for i in range(6)]; p.at()
    p = Model('Lodge_Plate'); p.lathe([[6, 0], [6.6, .3], [10.6, 1.7], [10.9, 2.1], [10.4, 2.0], [6.4, .8], [.1, .7]], 'Enamel', W_, seg=26, cap=False); [crumb(p, r.gauss(1, 2.6), r.gauss(-1, 2.4), .85, r.uniform(.12, .7)) for _ in range(26)]; smear(p, -3.5, -2.6, .86, .4, 7, 1.9, IC); smear(p, 1.5, 1.4, .86, 2.2, 4, 1.1, JA); p.strip(curve([(-9.4, 3, 2.4, .75, .16), (-3, 3.6, 1.8, .42, .17), (3.4, 4.2, 1.4, .75, .16), (5.7, 4.4, 1.5, 1.1, .11)], 2), 'Chrome', seg=6)
    [(lambda mm: cup(mm, t_, f_))(Model('Lodge_Mug' + k_)) for k_, t_, f_ in (('A', (.36, .045, .04), True), ('B', (.62, .60, .55), False), ('C', (.10, .11, .13), True))]
    g = Model('Lodge_Guests'); g.box((-15, -21, 0), (15, 21, .8), 'Plain', (.20, .03, .025), .25); u0, v0, u1, v1 = SPOT['guest']; um = (u0 + u1) / 2; n = 8      # read by who stands at -x and looks to +x: right is +y
    for s in (-1, 1): h = lambda t: (s * (.2 + 19.6 * t), 1.0 + 1.5 * min(1, 6 * t) ** .5 - .5 * t); g.add([(x, h(i / n)[0], h(i / n)[1]) for i in range(n + 1) for x in (-13.5, 13.5)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::s] for i in range(n)], 'Lodge', uv=[[(um + s * (u1 - um) * q / n, w) for q, w in ((i, v0), (i + 1, v0), (i + 1, v1), (i, v1))][::s] for i in range(n)], smooth=True)
    g.tube([(-10, 12, 3.0), (5, 17, 2.6)], .4, 'Plain', (.05, .08, .2), seg=6)
def cards():
    """A round table with the game on it: five hands dealt face down, one of them looked at, and the score."""
    m = Model('Lodge_CardTable'); T = (.95, .75, .58); m.lathe([[50, 70.6], [53, 71.2], [54, 73], [53.4, 74.8], [52, 75.2]], 'Wood', T, seg=44, cap=False); m.sheet(lambda u, v: (52 * v * math.cos(6.2832 * u), 52 * v * math.sin(6.2832 * u), 75.2), 44, 3, 'Wood', T, size=(100, 50)); m.sheet(lambda u, v: (50 * v * math.cos(-6.2832 * u), 50 * v * math.sin(-6.2832 * u), 70.6), 30, 1, 'Wood', T); m.lathe([[43, 75.25], [43, 75.5]], 'Wool', (.16, .025, .022), seg=44)
    m.lathe([[7, 16], [9, 20], [6, 30], [5, 46], [8, 60], [12, 70.6]], 'Wood', T, seg=20); [m.tube(curve([(5 * math.cos(a), 5 * math.sin(a), 22), (20 * math.cos(a), 20 * math.sin(a), 17), (32 * math.cos(a), 32 * math.sin(a), 6), (38 * math.cos(a), 38 * math.sin(a), 2.2)], 4), [4, 4, 3.8, 3.6, 3.3, 3, 2.8, 2.6, 2.4, 2.2, 2.1, 2.1, 2.2], 'Wood', T, seg=9) for a in (.6, 2.17, 3.74, 5.31)]
    c = Model('Lodge_Cards'); r = random.Random(11); z = 0
    def card_(x, y, z, a, key='back'):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); q = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, z + w); c.add([q(*p, .02) for p in ((-3.1, -4.4), (3.1, -4.4), (3.1, 4.4), (-3.1, 4.4))], [[0, 1, 2, 3]], 'Plain', (.75, .72, .64)); c.card([q(3.1, -4.4, .05), q(-3.1, -4.4, .05), q(-3.1, 4.4, .05), q(3.1, 4.4, .05)], 'Lodge', SPOT[key])       # read by somebody at -y of it... the hand turns it
    for i in range(5):
        a = 72 * i + 90; x, y = 31 * math.cos(math.radians(a)), 31 * math.sin(math.radians(a))
        for k in range(5):
            if i == 0: card_(x * 1.02 - 9 + 4.4 * k, y + .4 * abs(k - 2), .1 + .07 * k, a - 90 + 9 * (k - 2) + r.uniform(-2, 2), ('face1', 'face5', 'face0', 'face3', 'face4')[k])
            else: card_(x + r.uniform(-2.2, 2.2), y + r.uniform(-2.2, 2.2), .1 + .07 * k, a - 90 + r.uniform(-24, 24))
    c.box((-3.2, -4.5, 0), (3.2, 4.5, 1.5), 'Plain', (.75, .72, .64), .1); c.card([(3.1, -4.4, 1.56), (-3.1, -4.4, 1.56), (-3.1, 4.4, 1.56), (3.1, 4.4, 1.56)], 'Lodge', SPOT['back']); card_(9, 1, .1, 12, 'face6'); card_(9.6, .4, .2, -7, 'face2')
    s = Model('Lodge_Score'); s.box((-7.6, -10, 0), (7.6, 10, .7), 'Plain', (.7, .68, .6), .1); s.card([(7.5, -9.9, .78), (-7.5, -9.9, .78), (-7.5, 9.9, .78), (7.5, 9.9, .78)][::-1] if False else [(-7.5, 9.9, .78), (7.5, 9.9, .78), (7.5, -9.9, .78), (-7.5, -9.9, .78)], 'Lodge', SPOT['score']); s.tube([(-4, 2, 1.1), (6, 8, 1.1)], .35, 'Wood', (1.6, 1.2, .5), seg=6)

# ---------------------------------------------------------------- what hangs and lies about
def rack():
    """For seven guns. Nothing in it, and the dust shows for how short a time."""
    m = Model('Lodge_Rack'); T = (1.05, .85, .70); m.box((0, -60, -44), (1.6, 60, 44), 'Wood', T, .4, along=1); [m.box((0, a, -46), (6, b, 46), 'Wood', T, .8, along=2) for a, b in ((-62, -57), (57, 62))]; m.box((0, -64, 44), (9, 64, 48), 'Wood', T, .9, along=1); m.box((0, -62, -64), (11, 62, -46), 'Wood', T, .8, along=1)
    for i in range(7):
        z = 34 - 12.4 * i; m.box((1.62, -50 + 3 * i, z + 2), (1.72, 48 - 5 * (i % 3), z + 3.6), 'Wood', (1.7, 1.5, 1.35), 0)
        for y in (-34, 34): m.box((1.6, y - 3, z - 3.4), (4.4, y + 3, z + 1.6), 'Wood', T, .5); m.tube(curve([(4, y, z - 1.8), (9, y, z - 2), (11, y, z - .4), (11.2, y, z + 2.2)], 3), 1.1, 'Wool', (.17, .025, .02), seg=7)
    for y in (-30, 30): m.box((11, y - 24, -61), (11.8, y + 24, -49), 'Wood', T, .5, along=1); m.at((11.8, y, -55), (0, 90, 0)); m.lathe([[.8, 0], [.7, 1], [1.7, 2], [1.4, 3], [.1, 3.3]], 'Steel', BRASS, seg=12); m.at()
    m.tube([(8, 58, 40), (8, 58, -40)], .5, 'Steel', (.4, .39, .37), seg=6); m.at((8.6, 58, -43)); m.box((-.9, -2, -3), (.9, 2, 1), 'Steel', BRASS, .4); m.tube(curve([(0, -1.4, 1), (0, -1.6, 4), (0, 0, 5.4), (0, 1.6, 4.4), (0, 2.6, 3.4)], 3), .35, 'Steel', (.6, .6, .58), seg=6); m.at()      # the lock hangs open
def onwalls():
    m = Model('Lodge_Walls'); fr = lambda at, yaw, w, h, k, t=0, e=2.6, **q: framed(m, at, yaw, w, h, k, t, 'Wood', e, mat='Lodge', spot=SPOT, **q); P_ = 'Plain'
    fr((1, 109, 152), 0, 33, 44, 'rules', 1); fr((236, W - 1, 160), -90, 86, 62, 'map', -1); fr((70, W - 1, 178), -90, 32, 23, 'photo0', 2); fr((118, W - 1, 172), -90, 32, 23, 'photo1', -1); fr((92, W - 1, 138), -90, 32, 23, 'photo2', 1); fr((870, -W + 1, 176), 90, 112, 78, 'paint', -2, 5); fr((8, -108, 160) if False else (1, -110, 158), 0, 0.1, .1, 'back') if False else None
    # over the door, a name on a board; a shield that nobody has filled
    m.box((GX - 6.5, -56, GZ - 36), (GX - 3.2, 56, GZ - 14), 'Pine', (.35, .10, .08), .7, along=1); depot = [(GX - 6.7, -54, GZ - 34.6), (GX - 6.7, 54, GZ - 34.6), (GX - 6.7, 54, GZ - 15.4), (GX - 6.7, -54, GZ - 15.4)]; m.card(depot, 'Lodge', SPOT['house']); [m.tube([(GX - 6, y, GZ - 15), (GX - 4, y, GZ - 4)], .3, P_, IRON, seg=5) for y in (-46, 46)]
    # keys
    m.box((286, W - 2.4, 136), (330 - 6, W + 1, 166), 'Wood', (.9, .7, .55), .6, along=0); m.card([(322, W - 2.6, 158), (288, W - 2.6, 158), (288, W - 2.6, 164), (322, W - 2.6, 164)], 'Lodge', SPOT['room'])
    for i in range(6): x = 318.6 - 5.5 * i; m.card([(x + 2, W - 2.6, 152), (x - 2, W - 2.6, 152), (x - 2, W - 2.6, 156), (x + 2, W - 2.6, 156)], 'Lodge', SPOT['key%d' % i]); m.tube([(x, W - 2, 150), (x, W - 5, 150), (x, W - 5.4, 151.4)], .25, 'Steel', BRASS, seg=5); i in (0, 5) or (m.tube([(x + .9 * math.cos(q), W - 4.6, 148.6 + 1.1 * math.sin(q)) for q in np.linspace(0, 6.2832, 9)[:-1]], .22, 'Steel', BRASS, seg=4, closed=True), m.tube([(x, W - 4.6, 147.6), (x, W - 4.4, 142.6)], .24, 'Steel', BRASS, seg=5), m.box((x - .1, W - 4.7, 142.6), (x + 1.1, W - 4.3, 144), 'Steel', BRASS, 0))
    # a rail with pegs, cut from a branch
    m.box((58, -W - 2, 160), (326, -W + 2.6, 172), 'Pine', (.40, .31, .24), .8, along=0); r = random.Random(9)
    for i in range(7): x = 82 + 36.6 * i; m.tube(curve([(x, -W + 2, 165), (x + r.uniform(-1, 1), -W + 8, 166), (x + r.uniform(-2, 2), -W + 13, 170 + r.uniform(0, 2))], 3), [1.8, 1.7, 1.6, 1.6, 1.5, 1.4, 1.2], 'Pine', (.55, .43, .32), seg=8)
    s = Model('Lodge_Shield'); o = [(0, -33), (9, -30.5), (16, -24), (20, -13), (20.6, 2), (18.4, 15), (19.6, 23), (12, 26.5), (6, 25), (0, 29)]; O = o + [(-y, z) for y, z in o[1:-1]][::-1]; s.extrude(O, 0, .2, 1.6, 'Wood', (1.5, 1.25, 1.05)); s.extrude([(y * .93, z * .93) for y, z in O], 0, 1.5, 2.7, 'Wood', (1.5, 1.25, 1.05)); s.tube([(2.6, 0, 6), (5.6, 0, 7)], .3, 'Steel', (.4, .39, .37), seg=5)
def chandelier():
    """Shed antlers, wired in a ring, a cup for a candle on each. Burnt down."""
    m = Model('Lodge_Chandelier'); B = (.46, .36, .26)
    for i in range(8):
        a = math.pi / 4 * i; ca, sa = math.cos(a), math.sin(a); q = lambda r, t, z: (r * ca - t * sa, r * sa + t * ca, z); P_ = curve([q(6, 0, 6), q(20, -4, -5), q(36, 2, -9), q(50, 9, -1), q(56, 12, 14)], 4); n = len(P_); m.tube(P_, [2.1 - 1.8 * (k / (n - 1)) ** 1.4 for k in range(n)], 'Pine', B, seg=8)
        for t, l, d in ((.35, 15, -3), (.6, 18, 3), (.8, 11, 2)): b = Vector(P_[int(t * (n - 1))]); m.tube(curve([b, b + Vector((0, 0, l * .5)) + Vector(q(2, d, 0)), b + Vector((0, 0, l)) + Vector(q(-1, d * .6, 0))], 3), [1.3, 1.2, 1.1, .9, .7, .45, .1], 'Pine', mixt(B, (.9, .8, .64), .4), seg=7)
        c = Vector(P_[int(.5 * (n - 1))]); m.at(c + Vector((0, 0, 1))); m.lathe([[1, 0], [3.4, 1], [3.6, 1.6], [3, 1.4], [.1, 1]], 'Steel', (.35, .30, .24), seg=12, cap=False); candle(m, 3 + (i * 5 % 4), 1.3); m.at()
    m.lathe([[1, -4], [4, 0], [4, 12], [1, 16]], 'Pine', (.36, .28, .2), seg=12); z = 16
    while z < 88: k = int(z / 4) % 2; m.tube([(1.1 * math.cos(q) * (k == 0), 1.1 * math.cos(q) * (k == 1), z + 2 + 2.5 * math.sin(q)) for q in np.linspace(0, 6.2832, 9)[:-1]], .32, 'Plain', IRON, seg=4, closed=True); z += 3.9
def rug(name, key, w, d, round_):
    m = Model(name); u0, v0, u1, v1 = SPOT[key]; k, n = 44, 18
    def f(i, j): t = 6.2832 * i / k; q = j / n; c, s = math.cos(t), math.sin(t); p = 1 if round_ else (max(abs(c), abs(s)) ** -1) * .985 ; e = q * p if round_ else q * (abs(c) ** 8 + abs(s) ** 8) ** (-1 / 8); return e * c, e * s, .7 + .8 * abs(math.sin(q * 15 * math.pi)) * min(1, q * 8) + .7 * max(0, math.sin(3 * t + 1)) * q ** 6
    V = [(f(i, j)[0] * w / 2, f(i, j)[1] * d / 2, f(i, j)[2]) for j in range(1, n + 1) for i in range(k)]; U = lambda i, j: ((u0 + u1) / 2 + (u1 - u0) / 2 * .985 * f(i, j)[0], (v0 + v1) / 2 + (v1 - v0) / 2 * .985 * f(i, j)[1]); m.add(V, [[(j - 1) * k + i, (j - 1) * k + (i + 1) % k, j * k + (i + 1) % k, j * k + i] for j in range(1, n) for i in range(k)] + [list(range(k))], 'Lodge', uv=[[U(i, j), U(i + 1, j), U(i + 1, j + 1), U(i, j + 1)] for j in range(1, n) for i in range(k)] + [[U(i, 1) for i in range(k)]], smooth=True); m.tube([(x, y, .7) for x, y, z in V[-k:]], .9, 'Wool', (.05, .04, .045), seg=6, closed=True)
def onfloor():
    m = Model('Lodge_Blown'); r = np.random.default_rng(9); ph = r.uniform(0, 6.3, 6); y0, y1 = DOOR
    def bl(u, v): y = y0 - 8 * u + (y1 - y0 + 16 * u) * v; e = min(1, 7 * v, 7 * (1 - v)) ** .6; reach = 58 + 18 * math.sin(5 * v + ph[0]) + 10 * math.sin(13 * v + ph[1]); return (-4 + reach * u, y, (6.4 * (1 - u) ** 2 * (1 + .4 * math.sin(6 * v + ph[2])) + .7 * math.sin(9 * u + 14 * v) * (1 - u)) * e + 1.7 * e - .5 - 2.6 * u ** 3)
    m.sheet(bl, 16, 34, 'Snow', size=(60, 126)); [m.ball((20 + abs(r.normal(0, 70)), r.normal(0, 50), .5), (q * 1.6, q * 1.3, q * .5), 'Snow', seg=6, rings=4) for q in r.uniform(.4, 1.6, 60)]
    m = Model('Lodge_Wet'); fl = FLOOR_S
    for i, (x, y, a_, b_) in enumerate(((190, -30, 25, 6.5), (232, 26, 18, 4.6), (268, -72, 21, 5.4), (150, 128, 19, 5), (336, 60, 13, 3.6), (110, -388, 46, 13), (212, -392, 38, 11))):       # melted snow: it runs along the boards
        q = random.Random(40 + i); k = [q.uniform(0, 6.3) for _ in range(3)]; e = q.choice((-1, 1)) * .30; g = lambda t, s: (lambda f: (x + s * 1.2 * a_ * math.cos(t) * f, y + s * .9 * b_ * math.sin(t) * f * (1 + e * math.cos(t)) + .9 * math.sin(1.7 * math.cos(t) + k[2])))(1 + .035 * math.sin(3 * t + k[0]) + .02 * math.sin(5 * t + k[1])); T_ = np.linspace(0, 6.2832, 41)[:-1]
        m.add([(*g(t, 1), .18) for t in T_], [list(range(40))], 'Planks', (.50, .49, .49), shift=fl); m.add([(*g(t, .95), .30) for t in T_], [list(range(40))], 'Glass')
    for i, (s, t, h) in enumerate(((1.0, (.10, .055, .03), 26), (.92, (.05, .045, .04), 24), (.98, (.16, .10, .05), 25), (.66, (.42, .05, .04), 20))): b = Model('Lodge_Boots%d' % i); [(b.at((0, k * 7.0 * s, 0), (0, 0, k * 6 + 3 * i)), boot(b, s, t, h, i < 3)) for k in (-1, 1)]; b.at()
def coats():
    coat('Lodge_Coat0', 'Canvas', (.17, .18, .13), 86, 71, False, lining=(.30, .09, .05), sleeve=56); coat('Lodge_Coat1', 'Wool', (.24, .035, .030), 82, 72, False, sleeve=54, lining=(.05, .045, .045)); coat('Lodge_Coat2', 'Wool', (.075, .078, .085), 98, 78, False, sleeve=58); coat('Lodge_Coat3', 'Canvas', (.08, .15, .26), 54, 74, False, sleeve=36, slim=.76, lining=(.45, .25, .06))
def thin(name, k):
    """Fewer triangles where a surface is nearly flat."""
    m = MODELS[name]; me = bpy.data.meshes.new('t'); m.bm.to_mesh(me); [me.materials.append(None) for _ in m.mats]; o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = k; e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.bm.free(); m.bm = bmesh.new(); m.bm.from_mesh(e); m.uv = m.bm.loops.layers.uv['UVMap']; m.col = m.bm.loops.layers.float_color['Tint']; bpy.data.objects.remove(o)
def rename(old, new): m = MODELS.pop(old); m.name = new; MODELS[new] = m
def build():
    body(); shell(); windows(); boards('Lodge_Door', 116, 212, (.34, .07, .055), n=7); boards('Lodge_BackDoor', 93, 205, (.30, .25, .21), room=-1); fireplace(); gallery(); prof = chester('Lodge_Sofa', 214, 3); chester('Lodge_Armchair', 104, 1); longtable(); tablethings(); cards(); rack(); onwalls(); chandelier(); rug('Lodge_RugRound', 'rug', 170, 170, True); rug('Lodge_RugLong', 'runner', 236, 128, False); onfloor(); coats(); heads(); hats(); shieldthings(); chairs()
    def over(u, v): t = v * 1.5; i = min(len(prof) - 1.001, 2 + v * (len(prof) - 9)); k = int(i); f = i - k; x, z = [prof[k][q] + (prof[k + 1][q] - prof[k][q]) * f for q in (0, 1)]; c = (-36, 66); d = math.hypot(x - c[0], z - c[1]) + .01; g = 2.0 + .7 * math.sin(9 * u + 3 * v) + .5 * math.sin(21 * u); return (x + g * (x - c[0]) / d, 40 + 46 * u + 5 * v * (u - .5) + 2 * math.sin(3 * v), z + g * (z - c[1]) / d * (z > 40))
    plaid('Lodge_Throw', over, 26, 30)
    for n in ('Shell', 'Windows', 'Glass', 'Frost', 'SillSnow', 'Rod0', 'Rod1', 'Fireplace', 'Gallery', 'FrostHigh', 'Walls', 'Blown', 'Wet'): place('Lodge_' + n)
    place('Lodge_Door', (-7, DOOR[0] + 2, 1.6), 0, 'front_door'); place('Lodge_BackDoor', (L + 9, BACK[0] + 2, 1), -76, 'back_door'); place('Lodge_Fire', (FX, FY - 10, 26.6), 0, 'fire'); place('Lodge_Tools', (FX - 100, -346, 22), 20); place('Lodge_Cradle', (FX + 106, -350, 22), 86)
    place('Lodge_Sofa', (868, -262, 0), 196, 'sofa'); place('Lodge_Throw', (868, -262, 0), 196); place('Lodge_Armchair', (418, -262, 0), -24); place('Lodge_RugLong', (640, -238, 0), 2); place('Lodge_RugRound', (118, 0, 0), 14)
    place('Lodge_LongTable', (566, -78, 0), -2, 'long_table'); place('Lodge_Bench', (560, -146, 0), -3); place('Lodge_Bench', (580, -4, 0), 1); Z = 76.4
    for n, x, y, a, i in (('Candles', 448, -78, 30, 'candles'), ('Cake', 566, -70, 160, 'cake'), ('Plates', 616, -98, 0, None), ('Plate', 520, -106, 40, None), ('Plate', 548, -48, 200, None), ('MugA', 500, -52, 80, None), ('MugC', 640, -60, 200, None), ('MugB', 588, -110, 10, None), ('Guests', 690, -72, 176, 'guest_book')): place('Lodge_' + n, (x, y, Z), a, i)
    X, Y = 640, 214; place('Lodge_CardTable', (X, Y, 0), 10); place('Lodge_Cards', (X, Y, 75.5), 100, 'cards'); place('Lodge_Score', (X - 13, Y + 12, 75.5), 60, 'score')
    for n, x, y, a in (('MugA', 20, -42, 40), ('MugC', -30, 28, 190), ('MugB', 40, 20, 300)): place('Lodge_' + n, (X + x * .86, Y + y * .86, 75.5), a)
    for i, (n, d, tw) in enumerate((('Ladder', 74, 4), ('Hoop', 78, -12), ('Bent', 92, 30), ('Hoop', 72, 6), ('Ladder', 84, -18))): a = 72 * i + 190; place('Farm_Chair' + n, (X + d * math.cos(math.radians(a)), Y + d * math.sin(math.radians(a)), 0), a + 180 + tw)
    place('Lodge_Rack', (L, 32, 168), 180, 'gun_rack'); place('Lodge_Chandelier', (372, 60, 340), 11); place('Lodge_Banner', (GX - 3, -80, GZ + 42), 0, 'banner')
    for i, (d, h, at, yaw) in enumerate((('A', 'Sun', (FX, FY + 9, 262), 90), ('C', 'Hard', (690, W - .5, 322), -90), ('B', 'Knit', (190, -W + .5, 262), 90), ('B', 'Party', (L - .5, -176, 184), 180), ('A', 'Bobble', (.5, 0, 266), 0))): tw = {'A': 20, 'B': -17, 'C': 16}[d]; turned(MODELS['Lodge_Hat' + h], tw); place('Lodge_Deer' + d, at, yaw, 'deer%d' % (i + 1)); place('Lodge_Hat' + h, at, yaw, 'hat%d' % (i + 1)); place('Lodge_Plate%d' % i, at, yaw); place('Lodge_Tag%d' % i, at, yaw, 'tag%d' % (i + 1))
    place('Lodge_Shield', (150, W - .5, 248), -90); place('Lodge_Plate5', (150, W - .5, 248), -90)
    for i, x in enumerate((118, 155, 228, 301)): place('Lodge_Coat%d' % i, (x, -W + 11, 166), 180, 'coat%d' % (i + 1))
    for i, (x, a) in enumerate(((112, 80), (152, 96), (226, 88), (296, 70))): place('Lodge_Boots%d' % i, (x, -W + 48, .4), a)
    [thin('Lodge_Coat%d' % i, .42) for i in range(4)]; [thin('Lodge_' + n, k) for n, k in (('Sofa', .55), ('Armchair', .55), ('Fire', .6), ('Gallery', .8), ('Blown', .5), ('Throw', .5), ('Cake', .5), ('Fireplace', .6))]
    for a, k in (('Plaster', (2.7, 2.6, 2.5)), ('Paint', (1.6, 2.0, 2.7)), ('Wood', (0.192, 0.091, 0.047))):       # so that the colour stays when the surface changes
        for m in MODELS.values():
            if a in m.mats:
                i = m.mats.index(a)
                for f in m.bm.faces:
                    if f.material_index == i:
                        for l in f.loops: c = l[m.col]; l[m.col] = (*(c[q] * k[q] for q in range(3)), 1)
    fewer({'Quilt': 'Vinyl', 'Shingle': 'Pine', 'Canvas': 'Wool', 'Plaster': 'Concrete', 'Paint': 'Pine', 'Knit': 'Wool', 'Enamel': 'Plain', 'Wood': 'Pine'})

WARM, FIRE, COLD = (1, .66, .36), (1, .33, .10), (.40, .56, 1)
GAME_LIGHTS = [light((FX, -350, 72), 40, 1000, FIRE, .5, True, flicker=.35), light((448, -78, 114), 16, 800, WARM, .35, True, flicker=.12), light((-210, 330, 250), 520, 1000, COLD, .8, True, to=[220, 130, 10], cone=32),
               light((622, -296, 296), 5, 420, (1, .60, .34), .1), light((930, -146, 216), 3.5, 240, (1, .68, .44), .1), light((660, 384, 332), 3.5, 260, (1, .74, .52), .1), light((604, 196, 176), 6, 280, (1, .72, .48), .1), light((300, 60, 196), 13, 500, (1, .78, .58), .1), light((110, -120, 232), 9, 480, (1, .76, .56), .1), light((890, -30, 440), 16, 640, COLD, .4), light((880, -20, 200), 12, 520, (1, .60, .38), .1), light((556, 250, 232), 9, 560, (1, .66, .44), .1)]
STAGE = {'on': True, 'origin': [0, 700000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0},
         'player': [250, -55], 'spots': [{'at': [120, 25]}, {'at': [100, -48]}, {'at': [175, 98]}, {'at': [130, -215]}, {'at': [70, 185]}, {'at': [200, -150]}, {'at': [60, 100]}, {'at': [215, -215]}],
         'shots': [{'from': [56, 304, 152], 'look': [640, 97, 266], 'fov': 68}, {'from': [528, 116, 142], 'look': [660, 236, 108], 'fov': 60}, {'from': [436, 36, 150], 'look': [60, -14, 224], 'fov': 66}, {'from': [716, 60, 158], 'look': [180, -40, 196], 'fov': 66}],
         'trees': {'seed': 31, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1364, 2104, 1364]], 'clear': []}, 'dry': [[-18, -468, -20, 1204, 468, 660]], 'sound': {'wind': .35}}
EXTRA = [((470, 130), 190, None)]
SHOTS = {'near_fire': ((560, -200, 120), (640, -385, 110), 66, .4), 'near_sun': ((585, -270, 262), (622, -384, 290), 62, .6), 'near_party': ((880, -150, 205), (960, -176, 214), 70, .9), 'near_hard': ((602, 330, 345), (682, 410, 352), 66, .9), 'near_bobble': ((130, 30, 290), (25, 0, 300), 62, .9), 'near_knit': ((250, -330, 240), (190, -440, 280), 62, .9), 'near_cards': ((560, 190, 128), (642, 216, 76), 58, .6), 'near_table': ((430, 20, 130), (550, -90, 80), 62, .4), 'near_pegs': ((190, -230, 145), (200, -450, 120), 70, .8), 'near_sofa': ((770, -130, 135), (868, -262, 60), 64, .6), 'near_rack': ((850, 60, 160), (1000, 40, 165), 66, .9), 'near_stairs': ((250, 200, 150), (560, 440, 150), 70, .8), 'gallery': ((560, 60, 330), (1000, -40, 380), 66, .9), 'roof': ((80, -200, 160), (600, 80, 420), 78, 1.0), 'top': ((330, 200, 600), (560, -60, 0), 90, 1.2)}
run(globals())
