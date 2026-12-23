"""A country chapel of one room above the sea, painted white, whole and small. x 0 (the way in) to 1100 (the plain table), y -300 (the hills) to 300 (the sea, the side door);
walls 420, open to the roof: ridge 620 along x. centimetres.
python chapel.py look cam0,near_stove   pictures into <work>/out/chapel_<picture>.jpg
The moon stands over the sea and is the only light but for the stove. Six pews have been dragged round to face the water; the other two are firewood.
In the frost of the middle window somebody keeps a hole open. Their keys are on the plate."""
from stopkit import *
import cottage, funeral
from cottage import key
from farmhouse import shade
from funeral import boards, frame, put, bar, candle, boards as planks
from chapel_signs import SPOT
kit.GLOW.clear()
NAME, EVENTS, OUT = 'chapel', ['p_chapel_*'], (-14, -314, 1114, 314)
GLOWS = {'CottageFire': ((1.0, .22, .03), 3.0), 'CottageEmber': ((1.0, .10, .012), .9)}
L, W, H, RIDGE, T = 1100, 300, 420, 620, 14
DARK, IRON, WHITE, DADO, GREY, FLOOR, OLDW, RAW, BRASS, PEWC = (.022, .021, .022), (.040, .038, .037), (.84, .86, .86), (.42, .50, .53), (.34, .33, .32), (.60, .68, .74), (.42, .36, .31), (1.0, .80, .56), (.74, .55, .28), (.55, .61, .62)
DOOR, SIDE, WIN, SILL, HEAD = (-75, 75, 0, 230), (960, 1050, 0, 206), (245, 545, 845), 120, 330
top = lambda y: H + (RIDGE - H) * (1 - abs(y) / W)
PITCH = math.degrees(math.atan2(RIDGE - H, W)); TRUSS = (95, 395, 695, 995)
def tint(c, r, s=.06): k = 1 + r.uniform(-s, s); return tuple(min(1, q * k) for q in c)
def CP(m, c, k): m.card(c, 'Chapel', SPOT[k])
def back(m, x, y, z, w, h, k): CP(m, [(x, y - w / 2, z), (x, y + w / 2, z), (x, y + w / 2, z + h), (x, y - w / 2, z + h)], k)       # read looking to +x; y its middle, z its foot
def side(m, s, x, z, w, h, k, off=.3): y = s * (W - off); a, b = (x - w / 2, x + w / 2) if s < 0 else (x + w / 2, x - w / 2); CP(m, [(a, y, z), (b, y, z), (b, y, z + h), (a, y, z + h)], k)
def flat(m, x, y, z, w, h, k, yaw=0):       # lies flat, its top to +x before it is turned
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); CP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)

# ---------------------------------------------------------------- the building
def lap(m, axis, at, s, lo, hi, z0, z1, holes, r, wide=17.6, limit=None):
    """Painted boards laid level on a wall. at: the wall's inner face, s: the side the room is on; limit(z): how far a row reaches on both sides."""
    n = round((z1 - z0) / wide); w = (z1 - z0) / n
    for i in range(n):
        a, b = z0 + i * w, z0 + (i + 1) * w; l, h = (lo, hi) if limit is None else (max(lo, -limit(a + w * .5)), min(hi, limit(a + w * .5))); runs = [(l, h)]
        for u0, u1, c0, c1 in holes:
            if c0 < b - .5 and c1 > a + .5: runs = [q for p0, p1 in runs for q in ((p0, min(p1, u0)), (max(p0, u1), p1)) if q[1] - q[0] > 1]
        for p0, p1 in runs:
            p = p0 - r.uniform(0, 200)
            while p < p1 - 1:
                q = min(p1, p + r.uniform(240, 400)); q = p1 if p1 - q < 40 else q; u, v = max(p, p0), q; p = q
                if v - u < 1: continue
                d = 1.5 + r.uniform(-.2, .25); bare = r.random() < .035; c = tint((.60, .74, .92) if bare else WHITE, r, .06 if not bare else .1); t0, t1 = (a + .25, b - .3); A, B = ((at, u + .1, t0), (at + s * d, v - .1, t1)) if axis == 0 else ((u + .1, at, t0), (v - .1, at + s * d, t1))
                m.box(A, B, 'Pine' if bare else 'Paint', c, .35, 1, along=1 - axis)
def shell():
    m = Model('Chapel_Shell'); r = np.random.default_rng(1); hs = [(x - 45, x + 45, SILL, HEAD) for x in WIN]
    m.box((-T, -W - T, -9), (L + T, W + T, -3), 'Plain', (.02, .02, .02), 0); planks(m, 0, L, -W, W, -3, 0, 14.6, r, FLOOR, gap=.5, s=.13)
    m.box((-T - 4, DOOR[0], -4), (2, DOOR[1], .9), 'Pine', GREY, .8, along=1); m.box((SIDE[0], W - 2, -4), (SIDE[1], W + T + 4, .9), 'Pine', GREY, .8, along=0)
    for s in (-1, 1):
        a, b = sorted((s * W, s * (W + T))); h2 = hs + ([SIDE] if s > 0 else []); wall(m, 1, a, b, -T, L + T, H + 4, h2, 'Paint', (.40, .42, .42)); lap(m, 1, s * W, -s, 0, L, 96, H, h2, r)
    fn = lambda y: top(y) + 5
    wall(m, 0, -T, 0, -W - T, W + T, fn, [DOOR], 'Paint', (.40, .42, .42)); wall(m, 0, L, L + T, -W - T, W + T, fn, [], 'Paint', (.40, .42, .42)); lim = lambda z: W if z < H else (RIDGE - z) * W / (RIDGE - H) + 6
    lap(m, 0, 0, 1, -W, W, 96, 605, [DOOR], r, limit=lim); lap(m, 0, L, -1, -W, W, 96, 605, [], r, limit=lim)
    # matchboard to the height of the sills, a rail and a foot
    def low(axis, at, s, lo, hi, gaps):
        p = lo
        for a, b in sorted(gaps) + [(hi, hi)]:
            if a - p > 1:
                for z0, z1, d, mat, c, bv in ((0, 96, 1.2, 'Bead', DADO, 0), (0, 16, 2.8, 'Paint', DADO, .8), (94, 99, 4.6, 'Paint', WHITE, 1.2)):
                    A, B = ((at, p, z0), (at + s * d, a, z1)) if axis == 0 else ((p, at, z0), (a, at + s * d, z1)); m.box(A, B, mat, c, bv, along=2 if mat == 'Bead' else 1 - axis)
            p = b
    low(1, -W, 1, 0, L, []); low(1, W, -1, 0, L, [(SIDE[0] - 11, SIDE[1] + 11)]); low(0, 0, 1, -W, W, [(DOOR[0] - 13, DOOR[1] + 13)]); low(0, L, -1, -W, W, [])
    # round the doors
    for y0, y1, z0, z1 in ((-88, -75, 0, 243), (75, 88, 0, 243), (-88, 88, 230, 243)): m.box((-1, y0, z0), (3.4, y1, z1), 'Paint', WHITE, .8, along=1 if y1 - y0 > 20 else 2)
    m.box((-1, -93, 243), (6.5, 93, 248), 'Paint', WHITE, 1.2, along=1)
    for y0, y1, z0, z1 in ((-75.4, -73.6, 0, 230), (73.6, 75.4, 0, 230), (-75, 75, 228.4, 230.4)): m.box((-T, y0, z0), (0, y1, z1), 'Paint', WHITE, .2, along=2)
    a, b, _, h = SIDE
    for x0, x1, z0, z1 in ((a - 12, a, 0, h + 12), (b, b + 12, 0, h + 12), (a - 12, b + 12, h, h + 12)): m.box((x0, W + 1, z0), (x1, W - 3.4, z1), 'Paint', WHITE, .8, along=0 if x1 - x0 > 20 else 2)
    m.box((a - 17, W + 1, h + 12), (b + 17, W - 6.5, h + 17), 'Paint', WHITE, 1.2, along=0); [m.box((x0, W, z0), (x1, W + T, z1), 'Paint', WHITE, .2, along=2) for x0, x1, z0, z1 in ((a - .4, a + 1.4, 0, h), (b - 1.4, b + .4, 0, h), (a, b, h - 1.4, h + .4))]
    m.box((a - 4, W + T, 0), (b + 4, W + T + 3, h + 4), 'Plain', DARK, 0)      # outside is only dark
    # a beam along the walls carries the roof
    for s in (-1, 1): m.box((0, s * (W + 3), H - 12), (L, s * (W - 9), H + 2), 'Pine', GREY, 1.4, along=0)
    for x, s in ((0, 1), (L, -1)):       # boards up the slope where the end walls meet the roof
        for q in (-1, 1): bar(m, (x + s * 1.8, q * 302, H - 9), (x + s * 1.8, q * 2, RIDGE - 9), 3.4, 13, WHITE, 'Paint')
    # where a cross hung the paint is still white, and there are the two holes
    c = (.98, 1.0, 1.0); m.box((L - 1.95, -5, 205), (L - 1.7, 5, 330), 'Paint', c, 0, along=2); m.box((L - 1.97, -34, 285), (L - 1.72, 34, 295), 'Paint', c, 0, along=1); [m.box((L - 2.1, -.5, z), (L - 1.8, .5, z + 1), 'Plain', DARK, 0) for z in (222, 300)]
    CP(m, [(L - 2.2, -168, 356), (L - 2.2, 168, 356), (L - 2.2, 168, 397), (L - 2.2, -168, 397)], 'peace')
    return m

def roof():
    m = Model('Chapel_Roof'); r = np.random.default_rng(2); half = math.hypot(W, RIDGE - H) / 2; OLD = (.30, .285, .27)
    for s in (-1, 1):
        M = frame((0, s * W / 2, (RIDGE + H) / 2), (0, 0, -PITCH * -s)); m.M = M; planks(m, -20, L + 20, -half - 16, half + 16, -1.4, 1.4, 17.4, r, OLD, cut=(300, 460), s=.2); m.box((-20, -half - 18, 1.8), (L + 20, half + 18, 7), 'Plain', DARK, 0)
        for x in list(range(-5, 1110, 100)):
            if min(abs(x - t) for t in TRUSS) > 12: m.box((x - 3.6, -half, -14), (x + 3.6, half + 4, -1.2), 'Pine', tint(GREY, r, .12), .8, 1, along=1)
        m.box((0, -8 - 6, -24), (L, 6, -13.6), 'Pine', tint(GREY, r), 1.2, along=0)
    m.M = Matrix.Identity(4); m.box((0, -3, RIDGE - 26), (L, 3, RIDGE - 4), 'Pine', GREY, 1, along=0)
    t = Model('Chapel_Truss'); q = GREY      # zero on the floor in the middle: two principals, a collar, two bent braces that stand on brackets, an iron rod
    for s in (-1, 1):
        bar(t, (0, s * 298, H - 14), (0, s * 3, RIDGE - 24), 13, 17, q, 'Pine'); t.box((-7, s * 299, 296), (7, s * 285, H - 6), 'Pine', q, 1.2, along=2); t.extrude([(s * 300, 270), (s * 296, 268), (s * 288, 280), (s * 284, 297), (s * 300, 297)], 0, -8, 8, 'Pine', q)
        P = [(s * (112 + 174 * math.cos(a)), 306 + 162 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 11)]; Q = [(s * (112 + 160 * math.cos(a)), 306 + 147 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 11)]; t.extrude(P + Q[::-1], 0, -5, 5, 'Pine', tuple(.92 * c for c in q))
        for z in (312, 400): t.at((7.2, s * 292, z), (0, 90, 0)); t.lathe([[1.7, 0], [1.6, .8], [.1, 1.4]], 'Plain', IRON, seg=8); t.at()
    t.box((-6.4, -196, 462), (6.4, 196, 479), 'Pine', q, 1.3, along=1); t.box((-6, -6, 478), (6, 6, RIDGE - 10), 'Pine', q, 1, along=2); t.tube([(0, -290, H - 18), (0, 290, H - 18)], 1.1, 'Plain', IRON, seg=8); t.tube([(0, 0, H - 18), (0, 0, 464)], .9, 'Plain', IRON, seg=6); t.ball((0, 0, H - 18), 2.6, 'Plain', IRON, seg=10, rings=6)

def window():
    """Zero is the middle of the opening on the floor, on the wall's inner face; the room is at +x."""
    m = Model('Chapel_Window'); r = np.random.default_rng(3); w, a, b = 45, SILL, HEAD; c = WHITE; zs = [a + (b - a) * i / 5 for i in range(6)]
    for y0, y1, z0, z1 in ((-w - 11, -w, a - 3, b + 11), (w, w + 11, a - 3, b + 11), (-w - 11, w + 11, b, b + 11)): m.box((-1, y0, z0), (3.6, y1, z1), 'Paint', tint(c, r), .8, along=1 if y1 - y0 > 20 else 2)
    m.box((-1, -w - 16, b + 11), (7, w + 16, b + 16), 'Paint', c, 1.2, along=1); m.box((-9, -w - 15, a - 4.5), (10, w + 15, a), 'Paint', c, 1.4, seg=3, along=1); m.box((-1, -w - 11, a - 14), (2.8, w + 11, a - 4.6), 'Paint', c, .8, along=1)
    for y0, y1, z0, z1 in ((-w - .3, -w + 1.6, a, b), (w - 1.6, w + .3, a, b), (-w, w, b - 1.6, b + .3)): m.box((-T, y0, z0), (0, y1, z1), 'Paint', c, .2, along=2)
    for y0, y1, z0, z1, x0, x1 in ((-w + 1, -w + 6, a, b, -10, -5), (w - 6, w - 1, a, b, -10, -5), (-w, w, a, a + 7, -10, -5), (-w, w, b - 5, b, -10, -5), (-w, w, zs[2] - 2.4, zs[2] + 2.4, -10.5, -4.6), (-1.1, 1.1, a, b, -9.2, -6), *[(-w + 5, w - 5, z - 1.1, z + 1.1, -9.2, -6) for z in (zs[1], zs[3], zs[4])]): m.box((x0, y0, z0), (x1, y1, z1), 'Paint', tint(c, r), .4, 1, along=1 if y1 - y0 > 20 else 2)
    m.tube([(-4.8, -6, zs[2] + 2.6), (-3.4, 0, zs[2] + 3), (-4.8, 6, zs[2] + 2.6)], .8, 'Plain', IRON, seg=6)
    m.sheet(lambda u, v: (-22 + 11 * v, -w + 2 * w * u, a - 1 + (3 + 8 * v * (.6 + .4 * math.sin(6 * u + 1)))), 16, 4, 'Snow', size=(90, 14))
    g = Model('Chapel_Glass'); g.box((-8, -w + 5, a + 5), (-7.6, w - 5, b - 4), 'Glass', bevel=0)
    for n, full in (('Frost', (0, 1, 5)), ('FrostB', (0, 4)), ('FrostHole', (0, 6))):
        f = Model('Chapel_' + n)
        for k in range(10):
            y0, y1 = ((-w + 6, -1.1), (1.1, w - 6))[k % 2]; z0, z1 = zs[k // 2] + (7 if k < 2 else 1.1), zs[k // 2 + 1] - 1.2
            if n == 'FrostHole' and k == 1:      # rubbed clear at the height of somebody's eyes; it has only begun to close
                cy, cz = 20, 146; A = sorted([*np.linspace(-math.pi, math.pi, 41)[:-1], *(math.atan2(z - cz, y - cy) for y in (y0, y1) for z in (z0, z1))]); N_ = len(A); P, Q, O = [], [], []
                for a in A:
                    c_, s_ = math.cos(a), math.sin(a); k_ = 1 + .07 * math.sin(3 * a) + .05 * math.sin(5 * a + 1); q = min(((y1 if c_ > 0 else y0) - cy) / c_ if abs(c_) > 1e-6 else 9e9, ((z1 if s_ > 0 else z0) - cz) / s_ if abs(s_) > 1e-6 else 9e9)
                    for l, d in ((P, min(q, 5.6 * k_)), (Q, min(q, 11.5 * k_)), (O, q)): l.append((cy + c_ * d, cz + s_ * d))
                V = [(-7.4, *p) for p in P + Q + O]; w_ = lambda i: .16 + .66 * (1 - abs(2 * i / N_ - 1)); v_ = (.27, .02); p_ = lambda j: (.012 + (V[j][1] - y0) / 420, .012 + (V[j][2] - z0) / 420)      # the picture's lower edge goes round it, thin ferns inside; beyond that all is white
                f.add(V, [[i, N_ + i, N_ + (i + 1) % N_, (i + 1) % N_] for i in range(N_)], 'Frost', uv=[[(w_(i), v_[0]), (w_(i), v_[1]), (w_((i + 1) % N_), v_[1]), (w_((i + 1) % N_), v_[0])] for i in range(N_)])
                f.add(V, [[N_ + i, 2 * N_ + i, 2 * N_ + (i + 1) % N_, N_ + (i + 1) % N_] for i in range(N_)], 'Frost', uv=[[p_(j) for j in (N_ + i, 2 * N_ + i, 2 * N_ + (i + 1) % N_, N_ + (i + 1) % N_)] for i in range(N_)])
            elif k in full: f.card([(-7.4, y0, z0), (-7.4, y1, z0), (-7.4, y1, z1), (-7.4, y0, z1)], 'Frost')
            else:      # only along its foot: the middle of the picture's lower edge, up to where that is clear
                h = (z1 - z0) * (.42 + .16 * ((k * 7) % 3)); u0, u1 = ((.16, .80), (.82, .20), (.20, .84))[k % 3]; f.card([(-7.4, y0, z0), (-7.4, y1, z0), (-7.4, y1, z0 + h), (-7.4, y0, z0 + h)], 'Frost', (u0, 0, u1, .36))

def doors():
    def planked(name, w, h, c, r, n, sgn):       # zero is the hinge on the floor; the leaf runs along sgn * y, the room is at +x
        m = Model(name); Y = lambda a, b: sorted((sgn * a, sgn * b))
        for i in range(n): a, b = Y(w * i / n + .15, w * (i + 1) / n - .15); m.box((-2, a, 1.4), (1.2, b, h), 'Paint', tint(c, r, .05), .45, 1, along=2)
        for z in (20, h * .5 - 8, h - 34): a, b = Y(2.5, w - 2.5); m.box((1, a, z), (3.6, b, z + 15), 'Paint', tint(c, r, .04), .8, along=1)
        for z in (27.5, h - 26.5): [m.box((3.5, Y(a, b)[0], z - e), (4.2, Y(a, b)[1], z + e), 'Plain', IRON, .2) for a, b, e in ((0, 30, 2.6), (30, 52, 2.0), (52, 58, 3.0))]
        for z in (27.5, h - 26.5): m.tube([(3.2, -sgn * .5, z - 5), (3.2, -sgn * .5, z + 5)], 1.3, 'Plain', IRON, seg=8); [m.ball((4.3, sgn * y, z), .8, 'Plain', IRON, seg=7, rings=4) for y in (6, 20, 40, 55)]
        return m
    r = np.random.default_rng(4); c = (.60, .66, .66)
    for n, s in (('DoorL', 1), ('DoorR', -1)):
        m = planked('Chapel_' + n, 73.2, 228, c, r, 5, s)
        if s > 0:
            m.box((1.1, 66, 104), (4.6, 72.6, 124), 'Plain', IRON, .4); m.at((4.6, 69, 116), (0, 90, 0)); m.lathe([[1.4, 0], [1.2, 2.4], [2.7, 3.6], [3, 5], [2, 6.6], [.1, 7]], 'Plain', (.10, .09, .08), seg=16); m.at()
            m.sheet(lambda u, v: (4 + 9 * (1 - v) ** 1.5, 2 + 70 * u, .9 + (8 + 4 * math.sin(7 * u)) * v * (1 - .7 * u)), 14, 4, 'Snow', size=(70, 14))
        else:
            for z in (8, 200): m.tube([(4.6, -68, z), (4.6, -68, z + 22)], .9, 'Plain', IRON, seg=8); [m.box((3.4, -70, z + q), (5.6, -66, z + q + 2), 'Plain', IRON, .2) for q in (3, 16)]
            m.sheet(lambda u, v: (4 + 7 * (1 - v) ** 1.5, -2 - 70 * u, .9 + (7 + 5 * math.sin(5 * u + 2)) * v * (1 - .5 * u)), 14, 4, 'Snow', size=(70, 14))
    m = planked('Chapel_SideDoor', 86.8, 204, DADO, r, 5, -1)      # placed turned by 90: its -y runs along +x
    m.box((1.1, -82, 96), (2.0, -74, 122), 'Plain', IRON, .3); m.tube(curve([(1.6, -78, 100), (5, -78, 101.5), (6.4, -78, 109), (5, -78, 116.5), (1.6, -78, 118)], 3), .8, 'Plain', IRON, seg=7); m.box((1.4, -86, 126), (4.6, -56, 129), 'Plain', IRON, .4); [m.box((1.2, y - 1, 124), (5.2, y + 1, 131), 'Plain', IRON, .3) for y in (-62, -80)]
    CP(m, [(1.45, -28, 128), (1.45, -56, 128), (1.45, -56, 164.6), (1.45, -28, 164.6)], 'notice'); [m.ball((1.6, y, 162.6), .7, 'Steel', BRASS, seg=7, rings=5) for y in (-30, -54)]

def snow():
    m = Model('Chapel_Blown'); r = np.random.default_rng(14); ph = r.uniform(0, 6.3, 6)
    def f(u, v):
        a = (v - .5) * 2; x = 2.6 + (130 + 26 * math.sin(3 * a + ph[0]) + 13 * math.sin(9 * a + ph[1])) * u; y = a * (73 + 24 * min(1, 3 * u)); tread = math.exp(-((y - 12 + 8 * math.sin(x * .05)) / 24) ** 2)
        h = (1 - u) ** 1.8 * (1.4 + 5 * abs(a) ** 2.4 + .9 * math.sin(x * .11 + ph[2]) * math.sin(y * .09)) * (1 - .85 * tread) + .5 * math.sin(x * .31 + y * .2) * math.sin(y * .23 + ph[3]) * (1 - u) ** .5; return (x, y, max(-.6, h + .3 - 1.7 * u ** 2 - 6 * max(0, abs(a) - .86)))
    m.sheet(f, 40, 40, 'Snow', size=(130, 200)); m.sheet(lambda u, v: (964 + 82 * u, W - 1 - 34 * v * (.6 + .4 * math.sin(3 * u)), -.5 + (3.4 + math.sin(9 * u)) * (1 - v) ** 1.4 * min(1, 8 * u, 8 * (1 - u)) + .4 * math.sin(20 * u + 9 * v) * (1 - v)), 24, 8, 'Snow', size=(82, 34))
    for _ in range(50): x, y = r.uniform(70, 330), r.normal(10, 60); q = r.uniform(.4, 1.5); m.ball((x, y, .1), (q * 1.8, q * 1.3, q * .4), 'Snow', seg=7, rings=4)
    d = Model('Chapel_Dirt')
    for i, (x, y, w, k, q) in enumerate(((110, 0, 210, 'dirtA', 20), (230, -40, 220, 'dirtA', 80), (340, -90, 200, 'dirtA', 140), (480, -90, 220, 'dirtA', 10), (640, -90, 200, 'dirtA', 60), (760, -140, 200, 'dirtA', 200), (900, -20, 190, 'dirtA', 310), (560, -220, 180, 'dirtA', 250), (980, 200, 150, 'dirtA', 100))): flat(d, x, y, .16 + .02 * i, w, w, k, q % 24 - 12 + 180 * (i % 2))
    for i, (x, y, w, q) in enumerate(((410, -40, 190, 20), (610, -30, 200, -25), (800, -30, 170, 60))): flat(d, x, y, .4 + .02 * i, w, w / 2, 'scrape', q)

# ---------------------------------------------------------------- pews, whole and not
HALF = 104
SEATP = lambda u: (-17 + 37 * u, 45.2 - 1.6 * math.sin(math.pi * min(1, u * 1.15)))
ENDP = [(-24, 0), (18, 0), (18, 5), (15.5, 11), (15.5, 36), (20, 44), (21.5, 54), (19, 61), (13, 64), (6, 63), (-3, 66), (-10, 74), (-14.5, 86), (-17, 97), (-21.5, 101), (-26.5, 99), (-28.6, 93), (-26.5, 74), (-25, 40)]
def end(m, y, r, sign=1, num=None):
    m.extrude(ENDP, 1, y - 2.1, y + 2.1, 'Paint', tint(PEWC, r, .05), along=2); o = y + sign * 2.3; m.tube([(x, y, z + .4) for x, z in ENDP[6:16]], 2.5, 'Pine', OLDW, seg=8)      # hands have worn the paint off the top edge
    m.extrude([(x * .66 - 1.5, z * .55 + 8) for x, z in ENDP], 1, y + sign * 1.8, y + sign * 2.7, 'Paint', tint(tuple(.86 * c for c in PEWC), r, .04), along=2)
    if num is not None:
        yy = y + sign * 3.0; a, b = (5, -5) if sign > 0 else (-5, 5); m.at((0, y + sign * 2.6, 50), (-90 * sign, 0, 0)); m.lathe([[5.4, 0], [5.4, .3], [5, .4]], 'Steel', BRASS, seg=20); m.at(); CP(m, [(a, yy + sign * .1, 45), (b, yy + sign * .1, 45), (b, yy + sign * .1, 55), (a, yy + sign * .1, 55)], 'pew%d' % num)
def slat(m, y0, y1, z0, z1, x0, x1, r, jag=0):
    """A board of the back or the seat's edge; jag: it was hacked off at y1 and ends in splinters."""
    q = lambda z: -16.5 - (z - 44) * .11; c = tint(PEWC, r, .06)
    if not jag: m.extrude([(q(z0) - 2.3, z0), (q(z0), z0), (q(z1), z1), (q(z1) - 2.3, z1)], 1, y0, y1, 'Paint', c); return
    a_ = r.uniform(-.5, .5); z = z0; E = [(y1 + jag * a_ * .5, z0)]       # an axe goes through at a slant; two or three long splinters stay
    while z < z1 - 1.2:
        w = min(z1 - z, r.uniform(1.4, 4.6)); y = y1 - jag * a_ * ((z + w / 2 - z0) / (z1 - z0) - .5); l = jag * (r.uniform(.5, 1.1) if r.random() < .3 else r.uniform(0, .10)); E += [(y + l, z + w * r.uniform(.3, .7))] * (l > 1.7) + [(y + r.uniform(-.5, .5), z + w)]; z += w
    P = [(y0, z0)] + E + [(y0, z1)]; V = [(q(z), y, z) for y, z in P] + [(q(z) - 2.3, y, z) for y, z in P]; k = len(P); m.add(V, [list(range(k)), list(range(k, 2 * k))[::-1]], 'Paint', c, along=1); m.add(V, [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], 'Pine', RAW, along=0)
def pew(name, seed, num=None, cut=None, books=True):
    """Zero is the middle on the floor, whoever sits in it looks to +x. 212 wide. cut: only this much of it is left, from -y."""
    m = Model(name); r = np.random.default_rng(seed); a, b = -HALF, HALF if cut is None else -HALF + cut; j = 0 if cut is None else 16
    m.extrude([SEATP(i / 10) for i in range(11)] + [(20, 42), (-17, 42)], 1, a, b, 'Pine', OLDW, smooth=False, along=1)
    for i, (z0, z1) in enumerate(((51, 65), (67.5, 81.5), (84, 97))): slat(m, a, b + (0, 9, -13)[i] * (cut is not None), z0, z1, 0, 0, r, j)
    m.box((12, a, 32), (14.4, b, 42), 'Paint', tint(PEWC, r), .5, along=1); m.box((-34, a + 6, 63), (-20.4, b - 6, 64.6), 'Paint', tint(PEWC, r), .4, along=1); m.box((-34.6, a + 6, 63.4), (-33, b - 6, 71), 'Paint', tint(PEWC, r), .4, along=1); [m.box((-34, y, 60), (-21, y + 2, 63.2), 'Paint', tint(PEWC, r), .3) for y in ((a + 10, b - 12) if cut is None else (a + 10,))]
    m.box((-2, a, 14), (1, b, 20), 'Paint', tint(PEWC, r), .5, along=1) if cut is None else None
    end(m, a - 2, r, -1, None); end(m, b + 2, r, 1, num) if cut is None else None
    if books:
        for y in np.arange(a + 14, b - 14, 11):
            if r.random() < .42: h, w, d = r.uniform(16, 18.5), r.uniform(1.8, 2.8), r.uniform(10.5, 11.5); m.at((-27 + r.uniform(-.8, .8), y, 64.7), (0, r.uniform(-7, 7), 90 + r.uniform(-5, 5))); c = [(.03, .045, .06), (.06, .016, .016), (.03, .03, .032)][r.integers(3)]; m.box((-d / 2, -w / 2, 0), (d / 2, w / 2, h), 'Plain', c, .3); m.box((-d / 2 + .4, -w / 2 + .35, .4), (d / 2 + .05, w / 2 - .35, h + .05), 'Plain', (.60, .56, .44), .05); m.at()
    if cut is not None:       # the seat's raw end, hacked from both sides
        for i in range(9): x = r.uniform(-16, 19); l = 2 + min(17, r.exponential(5)); z = r.uniform(42.3, 44.4); m.box((x - .9, b - 4, z - .5), (x + .9, b + l, z + .5), 'Pine', tint(RAW, r, .15), .15, 1, along=1)
    return m
def chip(m, at, rot, l, w, t, r, paint=True):
    """A length of pew board: painted on its broad side, raw at the ends. Most ends are sawn or cut clean, a few have torn."""
    m.at(at, rot)
    def e(s):
        k = r.random(); a = r.uniform(-.10, .10) * w; x = lambda f: l / 2 + a * (2 * f - 1)
        if k < .55: o = [(x(0), 0), (x(1), 1)]                                                              # a saw
        elif k < .85: f = r.uniform(.25, .75); d = r.uniform(.12, .38) * w; o = [(x(0) - d * r.uniform(.2, 1), 0), (x(f), f), (x(1) - d * r.uniform(.2, 1), 1)]      # an axe, from both sides
        else:
            o, f = [(x(0) - r.uniform(0, 2), 0)], 0
            while f < .97: q = min(1 - f, r.uniform(.12, .42)); o += ([(x(f) + r.uniform(2, 7), f + q * r.uniform(.3, .7))] if r.random() < .55 else []) + [(x(f) - r.uniform(0, 2), f + q)]; f += q
        return [(s * p, s * (-w / 2 + w * f)) for p, f in o]
    P = e(1) + e(-1); k = len(P); b = r.uniform(-.5, .5)
    V = [(x + b * (z > 0) * (1 if x > 0 else -1), y, z) for z in (0, t) for x, y in P]; c = tint(PEWC, r, .1) if paint else tint(OLDW, r); m.add(V, [list(range(k, 2 * k))], 'Paint' if paint else 'Pine', c, along=0); m.add(V, [list(range(k))[::-1]], 'Pine', tint((.62, .50, .38), r), along=0)
    n = len(P); long_ = lambda i: abs(P[i][0] - P[(i + 1) % n][0]) > l * .5; F = [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)]; m.add(V, [q for i, q in enumerate(F) if long_(i)], 'Paint' if paint else 'Pine', c, along=0); m.add(V, [q for i, q in enumerate(F) if not long_(i)], 'Pine', tint(RAW, r, .12), along=1); m.at()
def firewood():
    m = Model('Chapel_Stack'); r = np.random.default_rng(6)       # neat, against the wall: whoever did this had time. It lies along x, 110 long
    for x in (-34, 34): m.box((x - 3, -20, 0), (x + 3, 20, 4), 'Pine', OLDW, .5, along=1)
    for j in range(8):
        w = 0
        while w < 35:
            q = r.uniform(8, 14)
            for x in (-28, 28): l = r.uniform(26, 45); chip(m, (x + r.uniform(-7, 7), -19 + w + q / 2 + r.uniform(-.8, .8), 4 + 3.3 * j + r.uniform(0, .6)), (r.uniform(-2.5, 2.5), r.uniform(-1.2, 1.2), r.uniform(-7, 7) + 180 * (r.random() < .5)), l, q - 1.2, 2.5, r, r.random() < .55)
            w += q
    for i in range(11): chip(m, (r.uniform(-42, 42), r.uniform(-9, 11), 31.2 + 2.9 * (i // 4)), (r.uniform(-5, 5), r.uniform(-5, 5), r.uniform(0, 360)), r.uniform(25, 40), r.uniform(6, 12), 2.4, r, r.random() < .5)
    m = Model('Chapel_Block'); r = np.random.default_rng(7); n = 26; H_ = 41      # a round of a log to chop on, cut and cut again
    R_ = [22 * (1 + .05 * math.sin(3 * t + 1) + .03 * math.sin(7 * t)) for t in np.linspace(0, 6.2832, n + 1)[:-1]]; ring = lambda z, k=1.: [(R_[i] * k * math.cos(6.2832 * i / n), R_[i] * k * math.sin(6.2832 * i / n), z) for i in range(n)]; V = ring(0, 1.06) + ring(6) + ring(H_ - 1) + ring(H_, .96)
    m.add(V, [[k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i] for k in range(3) for i in range(n)], 'Pine', (.24, .19, .16), along=2); m.add(ring(H_, .96), [list(range(n))], 'Pine', (.80, .64, .47))
    for i in range(11): m.at((r.uniform(-11, 11), r.uniform(-11, 11), H_), (0, 0, r.uniform(-30, 30) + 90 * (i % 4 == 0))); a = r.uniform(3.5, 6.5); m.add([(-a, -.5, .12), (a, -.5, .12), (a, .5, .12), (-a, .5, .12)], [[0, 1, 2, 3]], 'Plain', (.05, .035, .025)); m.add([(-a, .5, .12), (a, .5, .12), (a * .9, 1.5, .9), (-a * .9, 1.4, .8)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'Pine', RAW, along=0); m.at()
    chip(m, (3, -2, H_ + .3), (0, 0, 64), 36, 13, 2.5, r)
    s = Model('Chapel_Splinters')      # round the block at (0, 0)
    for i in range(230):
        a, d = r.uniform(0, 6.2832), abs(r.normal(0, 60)) + 20; x, y = d * math.cos(a), .62 * d * math.sin(a); l = r.uniform(1.5, 9) * (1.8 if r.random() < .12 else 1); s.at((x, y, .1 + r.uniform(0, .5)), (r.uniform(-8, 8), r.uniform(-6, 6), r.uniform(0, 180))); w = r.uniform(.25, 1.1); s.add([(-l / 2, 0, 0), (0, -w, 0), (l / 2, .2, 0), (0, w, 0), (-l * .2, 0, .5), (l * .2, 0, .5)], [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]], 'Pine' if r.random() < .75 else 'Paint', RAW if r.random() < .8 else PEWC, along=0)
    s.at()
    for x, y, a, l, w in ((-46, 24, 30, 38, 12), (38, -34, -50, 45, 9), (52, 18, 80, 30, 13), (-30, -36, 12, 41, 8), (8, 44, -20, 27, 12)): chip(s, (x, y, .4), (r.uniform(-1, 1), 0, a), l, w, 2.5, r)
    e = Model('Chapel_LooseEnd'); end(e, 0, r, 1, 5)      # an end that was kept: it leans against the wall

# ---------------------------------------------------------------- the far end
def table():
    m = Model('Chapel_Table'); r = np.random.default_rng(8); w, d = 88, 36; c = OLDW      # zero its middle; long along y
    for i in range(4): m.box((-d + 18 * i + .1, -w, 72), (-d + 18 * (i + 1) - .1, w, 75), 'Pine', tint(c, r, .1), .7, along=1)
    for x in (-28, 28):
        for y in (-76, 76): m.extrude([(x - 3.6, 72), (x + 3.6, 72), (x + 2.4, 0), (x - 2.4, 0)], 1, y - 3, y + 3, 'Pine', tint(c, r), along=2)
        m.box((x - 1.4, -74, 60), (x + 1.4, 74, 72), 'Pine', tint(c, r), .5, along=1)
    for y in (-76, 76): m.box((-27, y - 1.3, 60), (27, y + 1.3, 72), 'Pine', tint(c, r), .5, along=0); m.box((-27, y - 1.6, 16), (27, y + 1.6, 21), 'Pine', tint(c, r), .5, along=0)
    m.box((-1.8, -75, 16.6), (1.8, 75, 20.4), 'Pine', tint(c, r), .5, along=1)
    def runner(u, v):       # a strip of linen across it, hanging down in front and behind
        y = -27 + 54 * u; s = (v - .5) * 2 * 66; a = min(abs(s), d + .7); h = max(0, abs(s) - d - .7); f = (1.0 * math.sin(y * .21 + 1) + .6 * math.sin(y * .5)) * min(1, h / 12); return (math.copysign(a + .5 * (h > 0) + max(0, f) * 1.1, s), y + .02 * h * math.sin(3 * u), 75.5 - h)
    m.sheet(runner, 34, 44, 'Wool', (.70, .72, .72), size=(54, 132))
    m.at((-8, -6, 75.7)); m.lathe([[9, 0], [10, .6], [16, 2.4], [17, 3.4], [16.4, 3.5], [10, 1.6], [.1, 1.2]], 'Steel', BRASS, seg=34, cap=False); m.lathe([[10, 1.7], [.1, 1.75]], 'Wool', (.10, .02, .03), seg=20, cap=False); m.at(); q = random.Random(5)      # the plate, and thirty-eight households on it
    for i in range(46): a, b = q.uniform(0, 6.28), 10.5 * q.random() ** .6; key(m, q, -8 + b * math.cos(a), -6 + b * math.sin(a), 78.4 + 2.2 * (1 - b / 11) + q.uniform(0, 1.0), 1.25)
    for i, (x, y, a) in enumerate(((-20, 2, 30), (-3, 9, 80), (-16, -17, -20), (2, -12, 150), (-24, -9, 200))): m.at((x, y, 78.4 if math.hypot(x + 8, y + 6) < 15 else 76.2), (6, 4, a)); m.box((-2.6, -5, 0), (2.6, 5, .15), 'Plain', (.55, .48, .34), 0); CP(m, [(-2.5, -4.9, .2), (-2.5, 4.9, .2), (2.5, 4.9, .2), (2.5, -4.9, .2)], 'tag%d' % i); m.at()
    m.at((4, 50, 75.1), (0, 0, 8)); m.box((-15, -21, 0), (15, 21, .8), 'Plain', (.05, .02, .02), .3); [m.box((-14, s * .4, .8), (14, s * 20, 3.4), 'Plain', (.60, .56, .44), .9) for s in (-1, 1)]; CP(m, [(-13.6, -19.6, 3.55), (-13.6, 19.6, 3.55), (13.6, 19.6, 3.55), (13.6, -19.6, 3.55)], 'open'); m.at()
    for y, h in ((-66, 5), (72, 9)): m.at((14, y, 75)); m.lathe([[6, 0], [6.2, .7], [2.6, 1.8], [1.3, 4], [1.9, 9], [1.2, 13], [1.6, 17], [3.8, 18.6], [4, 19.4], [1.8, 19.6]], 'Steel', BRASS, seg=20); m.at(); candle(m, 14, y, 94, h, False)
    for i in range(5): m.at((-6 + 1.5 * (i % 2), -48 - (i % 3), 75 + 2.6 * i), (0, 0, 5 * i - 9)); m.box((-9, -6, 0), (9, 6, 2.4), 'Plain', (.03, .045, .06), .3); m.box((-8.6, -5.6, .4), (9.05, 6.05, 2), 'Plain', (.58, .54, .42), 0)
    m.at()

def farwall():
    m = Model('Chapel_Boards'); y, x = -128, L - 1.9; m.box((x + .5, y - 27, 148), (x - 2.2, y + 27, 250), 'Pine', (.16, .12, .09), .9, along=2); m.extrude([(y - 31, 249), (y + 31, 249), (y, 266)], 0, x + .4, x - 3.4, 'Pine', (.14, .105, .08)); back(m, x - 2.5, y, 235, 44, 11, 'hymns')
    for i in range(3): z = 152 + 27.5 * i; m.box((x - 2, y - 24, z - 2.6), (x - 4.4, y + 24, z), 'Pine', (.20, .15, .11), .3, along=1); back(m, x - 3.1, y + (0, 1.2, -1)[i], z, 16.8, 24, 'num%d' % i)      # one tune, three times
    m.box((WIN[0] + 150 - 38, -W + 1.4, 150), (WIN[0] + 150 + 38, -W + 4.2, 247), 'Pine', (.16, .12, .09), 1, along=2); side(m, -1, WIN[0] + 150, 153, 70, 90, 'lost', 4.5)      # on the wall of the hills, among the two windows
    m.box((695 - 25, -W + 1.4, 156), (695 + 25, -W + 4, 230), 'Pine', (.16, .12, .09), .9, along=2); side(m, -1, 695, 158.5, 45, 67.5, 'roll', 4.3)
    m.box((95 - 31, -W + 1.4, 160), (95 + 31, -W + 3.8, 207), 'Pine', (.16, .12, .09), .8, along=0); side(m, -1, 95, 162.5, 56, 42, 'photo', 4.1)

def harmonium():
    """The pump organ of the other church (it looks to +y), with two boards nailed over its keys."""
    funeral.organ(); m = Model('Chapel_Harmonium'); put(m, 'Church_Organ', swap={}); r = np.random.default_rng(12)
    for z, x0, x1, yy, a in ((96, -66, 60, 13, 3), (88, -58, 67, 22, -4)):
        m.at((0, yy, z), (0, a, 0)); m.box((x0, -1.4, -6.5), (x1, 1.4, 6.5), 'Paint', tint(PEWC, r), .4, along=0); [m.ball((x, 1.5, q), .7, 'Plain', IRON, seg=6, rings=4) for x in (x0 + 5, x1 - 6) for q in (-3, 3)]
    m.at((-30, -14, 129), (0, 0, 6)); m.box((-11, -8, 0), (11, 8, 2.4), 'Plain', (.03, .045, .06), .3); m.at((24, -13, 129)); m.lathe([[5, 0], [6, 1], [7.4, 9], [5, 16], [3.6, 19], [4.4, 21], [3.8, 21], [3, 19], [.1, 3]], 'Plain', (.30, .36, .36), seg=24, cap=False); m.at()
    [m.tube(curve([(24 + p, -13 + q, 146), (24 + 2.6 * p, -13 + 2 * q, 160 + i), (24 + 5 * p, -13 + 3 * q, 163 + 2 * i), (24 + 7 * p, -13 + 4 * q, 156 + i)], 3), .22, 'Plain', (.12, .095, .06), seg=5) for i, (p, q) in enumerate(((1.8, .4), (-1.6, .6), (.6, 1.7), (-.8, -1.4), (1.4, -1.2)))]      # stalks

def rope():
    """The bell rope: it comes through the roof, has been wound up as high as a ladder goes, and tied there. Zero on the floor below it."""
    m = Model('Chapel_Rope'); c = (.62, .56, .46); a = [(0, 0, z) for z in np.linspace(596, 372, 12)]; m.tube(a, 1.4, 'Wool', c, seg=8)
    for i in range(6): t = i * .55; k = 5 + 1.1 * (i % 3); m.tube([(k * math.sin(p) * math.cos(t) * .8, k * math.sin(p) * math.sin(t) * .8 + 1.5 * math.cos(t), 330 + (40 + 2.4 * (i % 4)) * math.cos(p)) for p in np.linspace(0, 6.2832, 21)[:-1]], 1.35, 'Wool', tint(c, np.random.default_rng(i), .08), seg=7, closed=True)
    m.tube([(5.6 * math.cos(p), 5.6 * math.sin(p), 336 + .42 * p) for p in np.linspace(0, 6.2832 * 5, 80)], 1.35, 'Wool', c, seg=7); m.tube(curve([(5, 0, 348), (8, 2, 342), (7, 3, 326), (8, 2, 306), (7, 3, 284)], 5), 1.35, 'Wool', c, seg=7); m.tube([(7, 3, 284), (7, 3, 278), (6.6, 3, 262)], [2.8, 3.4, 2.4], 'Wool', (.22, .26, .30), seg=10)

def small():
    m = Model('Chapel_Lamp')      # electric, dead; zero is the shade's edge, it hangs from the collar 180 higher
    m.lathe([[19, 0], [19.4, .5], [14, 7], [6, 11], [4, 15], [3.4, 20], [1, 21]], 'Paint', (.40, .50, .48), seg=30, cap=False); m.lathe([[18.8, .5], [13.6, 6.6], [5, 10.4], [.1, 11]], 'Paint', WHITE, seg=30, cap=False); m.lathe([[1.6, 10], [2, 7], [3.4, 3], [3.2, 0], [1.6, -1.6], [.1, -2]], 'Plain', (.52, .54, .52), seg=16, cap=False); m.tube([(0, 0, 20), (0, 0, 164)], .4, 'Plain', DARK, seg=6)
    m = Model('Chapel_Stubs')      # burnt down on the sill, one for every night
    r = np.random.default_rng(15)
    for i in range(9): x = -38 + 9.4 * i + r.uniform(-1.5, 1.5); h = r.uniform(1.4, 6); candle(m, x, r.uniform(-2, 3), 0, h, False); m.at((x, 0, 0)); m.lathe([[r.uniform(2.6, 4), 0], [2.2, .5], [1.8, 1.2]], 'Plain', (.74, .68, .52), seg=12); m.at()
    m = Model('Chapel_Pipe'); m.tube([(0, 0, 404), (0, 0, 530)], 6.6, 'Plain', (.060, .055, .052), seg=16); m.at((0, 0, 462), (0, 0, 0)); m.box((-15, -15, 2), (15, 15, 4), 'Steel', (.5, .5, .48), .3); m.at()
    m = Model('Chapel_Blanket')      # left folded over the back of a pew
    def f(u, v): s = (v - .42) * 96; y = -34 + 68 * u; k = 1.6 + .8 * math.sin(7 * u) * math.sin(9 * v + 2 * u); a = max(-1, min(1, s / 5)); return ((-23.5 + a * 4.6 + math.copysign(k * min(1, max(0, abs(s) - 3) / 8), s)) + (s > 0) * (s * .09), y + .03 * s, 100.6 - max(0, abs(s) - 3) * .98 + 1.0 * (1 - a * a))
    m.sheet(f, 26, 34, 'Wool', (.20, .24, .27), size=(68, 96)); m.sheet(lambda u, v: tuple(np.array(f(u, .86 + .06 * v)) + (.35, 0, 0)), 26, 3, 'Wool', (.55, .56, .52), size=(68, 6))
    m = Model('Chapel_Book'); m.box((-8.6, -12.4, 0), (8.6, 12.4, .5), 'Plain', (.03, .045, .06), .15); [m.box((-8.2, s * .3, .5), (8.2, s * 11.9, 1.7), 'Plain', (.58, .54, .42), .5) for s in (-1, 1)]; CP(m, [(-8, -11.7, 1.85), (-8, 11.7, 1.85), (8, 11.7, 1.85), (8, -11.7, 1.85)], 'sheet')

PEWS = [('A', 470, 30, 2), ('B', 712, 38, -3), ('C', 466, 128, -1.5), ('A', 716, 134, 1), ('B', 474, 222, 2.5), ('C', 708, 218, -1)]
BLOCK = (560, -196)
def build():
    shell(); roof(); window(); doors(); snow(); [pew('Chapel_Pew' + n, i + 2, i) for i, n in enumerate('ABC')]; pew('Chapel_PewHalf', 11, None, 92, False); firewood(); table(); farwall(); harmonium(); rope(); small(); cottage.stove()
    for n in ('Shell', 'Roof', 'Blown', 'Dirt', 'Boards'): place('Chapel_' + n)
    for x in TRUSS: place('Chapel_Truss', (x, 0, 0))
    for i, x in enumerate(WIN):
        for s in (-1, 1): [place('Chapel_' + n, (x, s * W, 0), -90 * s) for n in ('Window', 'Glass', ('Frost', 'FrostHole', 'FrostB')[i] if s > 0 else ('FrostB', 'Frost', 'Frost')[i])]
    place('Chapel_DoorL', (-6, DOOR[0] + 1.6, 0), 0, 'front_door'); place('Chapel_DoorR', (-6, DOOR[1] - 1.6, 0), 0, 'front_door2'); place('Chapel_SideDoor', (SIDE[1] - 1.6, W + 5, 0), -90, 'side_door')
    for i, (n, x, y, a) in enumerate(PEWS): place('Chapel_Pew' + n, (x, y, 0), 90 + a, 'pew%d' % (i + 1))
    place('Chapel_PewHalf', (404, -236, 0), 84, 'pew_cut'); place('Chapel_Block', (*BLOCK, 0), 20); place('Chapel_Splinters', (*BLOCK, 0)); place('Chapel_Stack', (590, -W + 28, 0)); place('Chapel_LooseEnd', (672, -W + 9, 0), 6)
    place('Cottage_Stove', (742, -196, 0), 0, 'stove'); place('Chapel_Pipe', (764, -196, 0)); place('Chapel_Table', (1028, 0, 0), 0, 'table'); place('Chapel_Harmonium', (1066, -226, 0), 90, 'harmonium'); place('Church_Stool', (1006, -222, 0), 40); place('Chapel_Rope', (1034, 150, 0), 0, 'bell_rope')
    for x, y in ((395, 0), (695, 62)): place('Chapel_Lamp', (x, y, 300))
    for x in WIN[1:]: place('Chapel_Stubs', (x, W - 4, SILL))
    place('Chapel_Blanket', (712, 38, 0), 87); place('Chapel_Book', (498, 236, 45.4), 100); place('Chapel_Book', (690, 142, 45.4), 78)

# ---------------------------------------------------------------- light
MOON, COLD, FIRE = (.56, .72, 1), (.50, .66, 1), (1, .46, .16)
GAME_LIGHTS = [light((800, 1800, 892), 9000, 3400, MOON, .9, True, to=(545, 300, 225), cone=17),      # one moon for the three windows
               light((694, -196, 52), 9, 620, FIRE, .5, True), light((640, -120, 120), 2.4, 330, (1, .56, .28), .1),
               light((330, -100, 182), 7.5, 400, (.78, .86, 1), .05), light((130, -140, 190), 5, 340, (.74, .84, 1), .05), light((420, 0, 215), 4.6, 400, (.70, .80, 1), .05), light((290, -36, 168), 4, 300, (.72, .84, 1), .05), light((935, 14, 218), 10, 470, COLD, .1), light((500, 0, 400), 9, 900, COLD, .05), light((480, -190, 110), 4.5, 420, MOON, .05)]
STAGE = {'on': True, 'origin': [0, 710000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [262, 52],
         'spots': [{'at': p} for p in ([214, -72], [150, 92], [290, 146], [112, 32], [70, 108], [66, -70], [196, 200], [70, 210])],
         'shots': [{'from': [26, -262, 160], 'look': [860, 86, 172], 'fov': 68}, {'from': [446, -92, 146], 'look': [640, -226, 78], 'fov': 64}, {'from': [440, -160, 150], 'look': [140, 60, 148], 'fov': 62}, {'from': [300, -262, 154], 'look': [760, 40, 156], 'fov': 66}],
         'trees': {'seed': 71, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1214, 2014, 1214]], 'clear': []}, 'dry': [[-14, -314, -20, 1114, 314, 640]], 'sound': {'wind': .35}}
EXTRA = [((476, -46), 172, None)]
SHOTS = {'near_stove': ((610, -120, 130), (720, -205, 60), 66, .4), 'near_block': ((470, -110, 130), (560, -220, 30), 66, .8), 'near_table': ((940, -30, 130), (1030, 0, 80), 60, 1.), 'near_far': ((800, 0, 160), (1100, 0, 240), 80, 1.), 'near_pew': ((600, -20, 130), (470, 60, 60), 66, .8), 'near_window': ((560, 180, 146), (545, 300, 150), 62, .3), 'near_roof': ((200, -200, 160), (800, 100, 480), 74, 1.6), 'near_front': ((440, 0, 160), (0, 0, 180), 74, 1.4),
         'near_harm': ((940, -140, 140), (1070, -226, 90), 60, 1.2), 'near_wall': ((560, 40, 160), (560, -300, 170), 80, 1.2), 'near_side': ((880, 100, 150), (1010, 300, 120), 66, 1.)}
run(globals())
