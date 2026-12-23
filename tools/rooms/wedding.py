"""A wedding in the church hall of Pinegate (church_hall.py), today. x 0 (the double doors, open to the snow) to 1100 (the stage, the coat room), y -340 to 340, z up to 340; centimetres.
python wedding.py look cam0,near_cake   pictures into <work>/out/wedding_<picture>.jpg
Everything is laid and lit and nobody has eaten. The wine is ice and stands above the rims, the band has put its instruments down, one slice is cut,
and the place at the near end, its chair drawn out, has a card that says You. In front of the coat room lie a bouquet and one shoe."""
from stopkit import *
import church_hall as hall, farmhouse, funeral
from funeral import put, rose
from farmhouse import puddle, cloth, plate
from wedding_signs import SPOT
kit.GLOW.clear()
NAME, EVENTS, OUT = 'wedding', ['s_wedding'], (-14, -372, 1114, 372)
GLOWS = {'WeddingGold': ((1.0, .66, .30), 16.0), 'WeddingRose': ((1.0, .20, .13), 9.0), 'WeddingAmber': ((1.0, .40, .09), 11.0), 'WeddingPilot': ((1.0, .05, .02), 4.0)}
L, W, H = 1100, 340, 340
DARK, WHITE, LINEN, STEEL, OAK, BRASS, ICING, BLUSH, SAGE = (.022, .021, .022), (.80, .78, .74), (.80, .79, .76), (.42, .42, .41), (.50, .32, .18), (.95, .70, .32), (.86, .83, .77), (.72, .42, .40), (.42, .50, .44)
TY, T0 = 150, 385       # the long table: its middle, and where it begins
STAGE_Z, SX, SY = 34, 922, (-205, 88)
def tint(c, r, s=.06): k = 1 + r.uniform(-s, s); return tuple(min(1, q * k) for q in c)
def WP(m, c, k): m.card(c, 'Wedding', SPOT[k])
def back(m, x, y, z, w, h, k): WP(m, [(x, y - w / 2, z), (x, y + w / 2, z), (x, y + w / 2, z + h), (x, y - w / 2, z + h)], k)
def flat(m, x, y, z, w, h, k, yaw=0):       # lies flat, its top to +x before it is turned
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); WP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)
def sag(a, b, d, n): return [tuple(a[i] + (b[i] - a[i]) * t - (4 * d * t * (1 - t) if i == 2 else 0) for i in range(3)) for t in np.linspace(0, 1, n)]

# ---------------------------------------------------------------- furniture to hire
def folding_table():
    """183 x 76, 74 high, moulded top on two steel trestles. Zero is its middle on the floor; it is long along x."""
    m = Model('Wedding_FoldingTable'); a, b, c = 91.5, 38, 5; top = (.66, .65, .61); arc = lambda d: [(sx * (a - d - c) + c * math.cos(t), sy * (b - d - c) + c * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(np.linspace(t0, t0 + 90, 5))]
    lay = [(3.2, 70.2), (1.2, 69.6), (0, 70.2), (-.1, 72.6), (.5, 73.7), (1.4, 74)]; R_ = [[(x, y, z) for x, y in arc(d)] for d, z in lay]; n = len(R_[0]); V = [p for q in R_ for p in q]
    m.add(V, [[k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i] for k in range(len(lay) - 1) for i in range(n)], 'Plain', top, smooth=True); m.add(R_[-1], [list(range(n))], 'Plain', top); m.add([(x, y, 72.2) for x, y in arc(3.2)], [list(range(n))[::-1]], 'Plain', tuple(.7 * q for q in top)); m.add([(x, y, z) for z in (72.2, 70.2) for x, y in arc(3.2)], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'Plain', tuple(.7 * q for q in top))
    for s in (-1, 1):      # rails under the edge, the trestles, the stay that folds
        m.box((-80, s * 31 - 1.3, 69), (80, s * 31 + 1.3, 72.2), 'Steel', STEEL, .4, along=0)
        x = s * 66; m.tube([(x, -30, 70.4), (x, 30, 70.4)], 1.5, 'Steel', STEEL, seg=10); m.tube([(x, -27, 11), (x, 27, 11)], 1.2, 'Steel', STEEL, seg=8); m.tube([(x, -25, 52), (x, 25, 52)], 1.1, 'Steel', STEEL, seg=8)
        for q in (-1, 1): m.tube(curve([(x, q * 25, 70), (x, q * 25, 56), (x, q * 25.6, 30), (x, q * 29, 8), (x, q * 30.5, 2)], 3), 1.45, 'Steel', STEEL, seg=10); m.tube([(x, q * 30.4, 0), (x, q * 30.4, 4)], 1.9, 'Plain', DARK, seg=10)
        m.tube([(x, 0, 52), (x - s * 20, 0, 61), (x - s * 36, 0, 70)], .8, 'Steel', STEEL, seg=8); m.at((x - s * 20, 0, 61), (90, 0, 0)); m.lathe([[1.7, -1.5], [1.7, 1.5]], 'Steel', STEEL, seg=10); m.at(); m.box((x - s * 36 - 3, -4, 69), (x - s * 36 + 3, 4, 72.2), 'Steel', STEEL, .3)
def folding_chair():
    """45 to the seat, white enamel, it looks to +x. SashChair wears a ribbon."""
    for name, bow in (('Wedding_Chair', 0), ('Wedding_SashChair', 1)):
        m = Model(name); c = (.74, .72, .67)
        for s in (-1, 1):
            m.tube(curve([(21, s * 20, 1), (11, s * 20, 24), (-6, s * 20, 52), (-17, s * 20, 72), (-20, s * 19, 81)] , 3), 1.2, 'Enamel', c, seg=8); m.tube([(-21, s * 17.4, 1), (-2, s * 17.4, 25), (14, s * 17.4, 43)], 1.15, 'Enamel', c, seg=8)
            for x, y in ((21, 20), (-21, 17.4)): m.tube([(x + .4, s * y, 0), (x, s * y, 3)], 1.6, 'Plain', DARK, seg=8)
            m.at((1.2, s * 18.8, 39.6), (90, 0, 0)); m.lathe([[1.5, -2.4], [1.5, 2.4]], 'Steel', STEEL, seg=8); m.at()
        m.tube([(-20, -19, 81), (-21, -14, 82.6), (-21, 14, 82.6), (-20, 19, 81)], 1.2, 'Enamel', c, seg=8); m.tube([(16.5, -20, 11), (16.5, 20, 11)], .8, 'Enamel', c, seg=6); m.tube([(-14, -17.4, 10), (-14, 17.4, 10)], .8, 'Enamel', c, seg=6)
        f = lambda u, v: (-18 + 37 * u, -17.6 + 35.2 * v, 44.8 + 1.0 * u - 1.3 * math.sin(math.pi * u) * math.sin(math.pi * v) - 1.6 * max(0, u - .85) * 6 * .4); m.sheet(f, 8, 6, 'Enamel', c, size=(37, 35)); m.sheet(lambda u, v: tuple(np.array(f(u, v)) - (0, 0, 1.4)), 8, 6, 'Enamel', tuple(.8 * q for q in c), size=(37, 35)); m.tube([f(u, v) for u, v in [(i / 6, 0) for i in range(6)] + [(1, i / 6) for i in range(6)] + [(1 - i / 6, 1) for i in range(6)] + [(0, 1 - i / 6) for i in range(6)]], .9, 'Enamel', c, seg=6, closed=True)
        g = lambda u, v, o=0: (-13.4 - 6 * v - 2.4 * math.sin(math.pi * u) - o, -19.4 + 38.8 * u, 62 + 18 * v); m.sheet(g, 10, 4, 'Enamel', c, size=(39, 18)); m.sheet(lambda u, v: g(u, v, 1.0), 10, 4, 'Enamel', tuple(.85 * q for q in c), size=(39, 18)); [m.tube([g(i / 10, v, .5) for i in range(11)], .75, 'Enamel', c, seg=6) for v in (0, 1)]
        if bow:
            t = BLUSH; h = lambda u, v, o: tuple(np.array(g(u, .25 + .5 * v + .05 * math.sin(9 * u))) + (o + .3 * math.sin(14 * u + 5 * v), 0, 0)); m.sheet(lambda u, v: h(u, v, .8), 14, 3, 'Wool', t, size=(39, 9)); m.sheet(lambda u, v: h(u, v, -2.0), 14, 3, 'Wool', t, size=(39, 9))
            for s in (-1, 1): m.sheet(lambda u, v, s=s: (-22.5 - 3.2 * math.sin(math.pi * u) * (1 if v < .5 else .4), s * (1 + 11 * math.sin(math.pi * u * .5) + (v - .5) * 1), 71 + (v - .5) * (2 + 8 * math.sin(math.pi * u * .8)) - 2 * u), 8, 4, 'Wool', t, size=(14, 9)); m.sheet(lambda u, v, s=s: (-22.8 - .8 * math.sin(6 * u + s), s * (1 + 6 * u ** .7) + (v - .5) * (2 + 5 * u), 70 - 26 * u - (3 * s if u > .9 else 0) * v), 10, 3, 'Wool', t, size=(26, 7))
            m.ball((-23, 0, 71), (1.8, 2.4, 2.6), 'Wool', t, seg=10, rings=6)
    m = Model('Wedding_ChairFallen'); put(m, 'Wedding_SashChair', Matrix.Translation((0, 0, 20.4)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(4), 4, 'Z'))      # on its side
    m = Model('Wedding_ChairFolded'); c = (.74, .72, .67)        # shut, leaning; its back lies against a wall at x 0
    for s in (-1, 1): m.tube([(17, s * 20, 1), (4, s * 20, 88)], 1.2, 'Enamel', c, seg=8); m.tube([(19, s * 17.4, 1), (10, s * 17.4, 62)], 1.15, 'Enamel', c, seg=8)
    m.tube([(4, -20, 88), (4, 20, 88)], 1.2, 'Enamel', c, seg=8); m.at((13.6, 0, 40), (0, -8.5 - 90 + 180, 0)); m.box((-18, -17.6, -.6), (18, 17.6, .7), 'Enamel', c, .6); m.at((6.4, 0, 76), (0, 81.5, 0)); m.box((-9, -19.4, -.6), (9, 19.4, .6), 'Enamel', c, .5); m.at()

def tablecloth():
    """One cloth over three tables. Zero is the middle on the floor; its hem hangs in folds, and at one corner it has been stepped on."""
    m = Model('Wedding_Cloth'); a, b, c = 276, 39.4, 3; r = np.random.default_rng(3); ph = r.uniform(0, 6.3, 8); per = [(a, -b, a, b), (a, b, -a, b), (-a, b, -a, -b), (-a, -b, a, -b)]; P = []
    for x0, y0, x1, y1 in per:
        n = int(math.hypot(x1 - x0, y1 - y0) / 5.4)
        for i in range(n): t = i / n; P.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, x0 + (x1 - x0) * t))
    n = len(P); D = [i * 5.4 for i in range(n)]; rows = [(0, 0), (.9, .8), (1.3, 3), (1.6, 10), (2, 22), (2.4, 36), (2.8, 50)]; V = []
    for k, (o, d) in enumerate(rows):
        for i, (x, y, _) in enumerate(P):
            s = D[i]; f = (1.0 * math.sin(s * .19 + ph[0]) + .8 * math.sin(s * .33 + ph[1] + .02 * d) + .5 * math.sin(s * .071 + ph[2])) * (d / 50) ** 1.1 * 3.0; cx, cy = min(1, max(-1, x / (a - 14))) if abs(x) > a - 14 else 0, y / b; near = max(0, 1 - math.hypot(a - abs(x), b - abs(y)) / 16); e = o + max(-.6 * o, f) + 7 * near * (d / 50)
            nx, ny = (math.copysign(1, x) if abs(x) > a - .1 else 0), (math.copysign(1, y) if abs(y) > b - .1 else 0); q = math.hypot(nx, ny) or 1; V.append((x + nx / q * e, y + ny / q * e, 74.7 - d + (1.4 * math.sin(s * .05 + ph[3]) - 3 * near) * (d / 50)))
    m.add(V, [[k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i] for k in range(len(rows) - 1) for i in range(n)], 'Wool', LINEN, smooth=True, uv=[[(D[i] / 96, rows[k][1] / 96), (D[i] / 96 + .056, rows[k][1] / 96), (D[i] / 96 + .056, rows[k + 1][1] / 96), (D[i] / 96, rows[k + 1][1] / 96)] for k in range(len(rows) - 1) for i in range(n)])
    m.sheet(lambda u, v: (-a + 2 * a * u, -b + 2 * b * v, 74.7 + .25 * math.sin(41 * u + 3 * v) * math.sin(math.pi * v) * math.sin(math.pi * u)), 60, 8, 'Wool', LINEN, size=(138, 20)); m.tube(V[-n:], .35, 'Wool', tuple(.9 * q for q in LINEN), seg=4, closed=True)
    m.sheet(lambda u, v: (-a + 3 + 2 * (a - 3) * u, -13 + 26 * v + .8 * math.sin(30 * u), 75.25 + .15 * math.sin(25 * u) * math.sin(math.pi * v)), 60, 3, 'Wool', BLUSH, size=(540, 26))      # a runner

    # rime from the open doors: white along the edge of the near end, thinner with every step into the room
    tri = lambda s: .16 + .66 * abs((s / 58) % 2 - 1); fr = Model('Wedding_Rime'); far = lambda x: max(0, (x + a) / 370)
    idx = [i for i in range(n) if P[i][0] < -a + 330]; K = [(o, d) for o, d in rows if d < 40]
    for i in idx:
        if (i + 1) % n not in idx: continue
        q = [V[k * n + j] for k in range(len(K)) for j in (i, (i + 1) % n)]; e = [P[i], P[(i + 1) % n]]; nrm = [np.array([(-1 if p[0] < -a + .1 else 0), (math.copysign(1, p[1]) if abs(p[1]) > b - .1 else 0), 0.]) * .35 for p in e]; q = [tuple(np.array(p) + nrm[c % 2]) for c, p in enumerate(q)]; sm = [D[i], D[i] + 5.4]
        fv = lambda c, k: min(.5, .012 + K[k][1] / 36 * .34 + .34 * far(e[c][0]) ** 1.2)
        fr.add(q, [[2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(len(K) - 1)], 'Frost', uv=[[(tri(sm[0]), fv(0, k)), (tri(sm[1]), fv(1, k)), (tri(sm[1]), fv(1, k + 1)), (tri(sm[0]), fv(0, k + 1))] for k in range(len(K) - 1)], smooth=True)
    top = lambda x, y: 75.05 + .35 * (abs(y) < 14)
    for (p0, p1), inw, w in ((((-a, b), (-a, -b)), (1, 0), 46), (((-a, -b), (-a + 330, -b)), (0, 1), 17), (((-a + 330, b), (-a, b)), (0, -1), 17)):      # and on the top, inwards from each edge
        m_ = 30; Q = []; U = []
        for i in range(m_ + 1):
            x, y = p0[0] + (p1[0] - p0[0]) * i / m_, p0[1] + (p1[1] - p0[1]) * i / m_
            for k in range(5): g_ = w * k / 4; X, Y = x + inw[0] * g_, y + inw[1] * g_; Q.append((X, Y, top(X, Y) + (.05 if w > 20 else 0))); U.append((tri(math.hypot(x - p0[0], y - p0[1]) + 13), min(.5, .012 + k / 4 * .36 + .34 * (far(x) if w < 20 else 0) ** 1.2)))
        fr.add(Q, [[i * 5 + k, (i + 1) * 5 + k, (i + 1) * 5 + k + 1, i * 5 + k + 1] for i in range(m_) for k in range(4)], 'Frost', uv=[[U[z] for z in (i * 5 + k, (i + 1) * 5 + k, (i + 1) * 5 + k + 1, i * 5 + k + 1)] for i in range(m_) for k in range(4)])
    for s in (-1, 1): fr.sheet(lambda u, v: (-a - .4 + (22 + 9 * math.sin(5 * v + s) + 3 * math.sin(17 * v)) * u, s * (20 + 19.2 * v), 74.4 + (2.6 * (1 - u) ** 1.3 * (.6 + .4 * math.sin(7 * v + 2 * s)) + .25 * math.sin(19 * u + 11 * v) * math.sin(14 * v) + .6) * min(1, 7 * u) ** .5 * min(1, 7 * v, 7 * (1 - v)) ** .5 - .5 * u ** 3), 22, 18, 'Snow', (.86, .90, .95), size=(30, 18))
    # snow that has settled on the seats next to the doors; zero as for the chair
    c = Model('Wedding_ChairSnow'); f = lambda u, v: (lambda e: (-15.5 + 33 * u, -16.6 + 33.2 * v, 44.6 + 4.6 * e ** .55 * (.75 + .25 * math.sin(4 * u + 3 * v + 1)) + .3 * math.sin(17 * u) * math.sin(13 * v) * e))(max(0, min(1, 5 * u, 5 * (1 - u))) * max(0, min(1, 5 * v, 5 * (1 - v)))); c.sheet(f, 16, 16, 'Snow', (.92, .95, 1), size=(33, 33))
    c.sheet(lambda u, v: (-21 + 1.7 * math.cos(math.pi * v), -15.5 + 31 * u, 83.0 + (1.0 + 1.5 * math.sin(math.pi * u) * (.7 + .3 * math.sin(9 * u))) * math.sin(math.pi * v)), 16, 5, 'Snow', (.92, .95, 1), size=(31, 5))

def glass(m, x, y, kind):
    """0 a flute, 1 a wine glass, 2 a flute that fell over, 3 a flute the ice has cracked. What was in them is frozen: clear at the glass, cloudy in the middle, and a finger's width above the rim."""
    if kind == 2: m.at((x, y, 2.6), (0, 88, 40))
    else: m.at((x, y, 0))
    if kind != 1: m.lathe([[3.2, 0], [3.1, .25], [.5, .7], [.35, 7], [.6, 8], [1.9, 11], [2.5, 16], [2.3, 21.4]], 'Glass', seg=16, cap=False); m.tube([(2.3 * math.cos(a), 2.3 * math.sin(a), 21.4) for a in np.linspace(0, 6.2832, 17)[:-1]], .09, 'Glass', seg=4, closed=True)
    else: m.lathe([[3.6, 0], [3.5, .25], [.5, .7], [.38, 7.4], [1.2, 8.4], [3.4, 11], [3.9, 14], [3.2, 18.4]], 'Glass', seg=16, cap=False)
    if kind in (0, 3):
        m.lathe([[.3, 8.4], [1.7, 11.2], [2.3, 16], [2.16, 21.2], [2.2, 21.7], [1.75, 22.3], [.9, 22.55], [.1, 22.6]], 'Glass', seg=16, cap=False)
        m.lathe([[.1, 8.8], [1.25, 11.4], [1.8, 15.6], [1.75, 19], [1.6, 20.6]], 'Snow', (.80, .60, .27), seg=14, cap=False); m.lathe([[1.6, 20.6], [1.75, 21.4], [1.5, 22.0], [.8, 22.35], [.1, 22.4]], 'Snow', (.86, .80, .64), seg=14, cap=False); [m.tube([(.9 * math.cos(q) * .6, .9 * math.sin(q) * .6, 10 + q * .4), (1.7 * math.cos(q), 1.7 * math.sin(q), 13 + q)], [.16, .05], 'Plain', (.80, .78, .66), seg=4) for q in (.4, 2.0, 3.7, 5.2)]
    if kind == 3:
        for a, z0, z1 in ((2.6, 9.5, 21.2), (3.5, 12, 20)):
            P_ = [(R_ * math.cos(a + e), R_ * math.sin(a + e), z) for z, e, R_ in ((z0 + (z1 - z0) * k / 6, .28 * (-1) ** k * (.4 + .1 * k), 2.56 - .5 * max(0, (14 - z0 - (z1 - z0) * k / 6) / 5)) for k in range(7))]; m.tube(P_, .06, 'Plain', (.84, .90, .92), seg=3); m.tube([P_[3], (2.5 * math.cos(a + .7), 2.5 * math.sin(a + .7), P_[3][2] + 1.8)], .05, 'Plain', (.84, .90, .92), seg=3)
        m.at((x - 5, y + 4, .25), (3, 4, 30)); m.add([(-1.6, -.9, 0), (1.9, -.3, .3), (.2, 1.3, .1), (-1.6, -.9, .16), (1.9, -.3, .46), (.2, 1.3, .26)], [[2, 1, 0], [3, 4, 5], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]], 'Glass')
    if kind == 1: m.lathe([[.9, 8.6], [3.2, 11.1], [3.6, 12.6], [3.4, 13.0], [2, 13.5], [.1, 13.8]], 'Plain', (.13, .008, .018), seg=16, cap=False)
    m.at()
def supper(m, k, r):
    """Sliced chicken with its brown skin, roast potatoes, beans, and the fat set hard round them. Zero is the middle of the plate; k: which of three helpings."""
    M0 = m.M; o = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 6.2832, 19)[:-1]]; ph = r.uniform(0, 6)
    pool = [(8.6 * x * (1 + .13 * math.sin(3 * i * .349 + ph)), 7.6 * y * (1 + .16 * math.sin(2 * i * .349 + ph)), 0) for i, (x, y) in enumerate(o)]; m.add([(0, 0, .42)] + [(p * .86, q * .86, .34) for p, q, _ in pool] + pool, [[0, i + 1, (i + 1) % 18 + 1] for i in range(18)] + [[i + 1, i + 19, (i + 1) % 18 + 19, (i + 1) % 18 + 1] for i in range(18)], 'Plain', (.44, .37, .25), smooth=True)
    meat, skin = [(.60, .47, .33), (.56, .42, .28), (.62, .50, .37)][k], [(.24, .105, .035), (.20, .085, .03), (.29, .14, .05)][k]
    for i in range((4, 3, 4)[k]):       # slices that lie on one another like roof tiles
        a, b = 4.5 - .35 * i, 2.7 - .1 * i; m.M = M0 @ Matrix.Translation((-4.4 + 2.5 * i, -3.6 + .5 * math.sin(i * 2 + k), 1.05 + .12 * i)) @ R((0, 16 if i else 6, r.uniform(-9, 9))).to_4x4()
        P_ = [(b * x * (1 + .06 * math.sin(3 * j)), a * y * (1 - .12 * x)) for j, (x, y) in enumerate(o)]; V = [(x, y, z) for z in (-.35, .35) for x, y in P_]; m.add(V, [list(range(18, 36)), list(range(18))[::-1]], 'Snow', tuple(c * r.uniform(.92, 1.08) for c in meat)); m.add(V, [[j, (j + 1) % 18, 18 + (j + 1) % 18, 18 + j] for j in range(18)], 'Snow', skin, smooth=True); m.tube([(x, y, .30) for x, y in P_[3:15]], .26, 'Snow', skin, seg=5)
    for i, (x, y, s) in enumerate((((-4.6, 4.6, 1.0), (-.6, 6.0, .9), (-1.6, 3.0, .8)), ((-5.0, 3.4, 1.1), (-1.4, 5.6, .95), (5.4, -4.4, .8)), ((3.6, 5.6, .95), (.2, 6.4, .85), (6.6, 2.6, 1.0)))[k]):      # potatoes: cut with a knife, so they have corners
        m.M = M0 @ Matrix.Translation((x, y, .3 + 1.45 * s)) @ R((r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(0, 180))).to_4x4(); f = lambda u, v, e=r.uniform(0, 6): (lambda a, q: tuple(np.array([math.cos(a) * math.sin(q), math.sin(a) * math.sin(q), math.cos(q)]) * np.array([2.7, 1.9, 1.6]) * s * min(1.12, .80 / max(abs(math.cos(a) * math.sin(q)) * .86, abs(math.sin(a) * math.sin(q)) * .9, abs(math.cos(q)) * .95, .72)) * (1 + .05 * math.sin(3 * a + e))))(6.2832 * u, .02 + 3.10 * v); n0 = len(m.bm.faces); m.sheet(f, 14, 8, 'Snow', (.60, .40, .16), size=(12, 6))
        m.bm.faces.ensure_lookup_table(); [l.__setitem__(m.col, (*(c * (.45 + .55 * min(1, abs(math.sin(j * 1.7 + i)) + .25)) for c in (.60, .40, .16)), 1)) for j, q in enumerate(m.bm.faces[n0:]) for l in q.loops]
    cx, cy, ca = ((3.6, 3.4, 12), (2.6, 3.2, -24), (-4.4, 4.2, 38))[k]
    for i in range(11):      # beans
        m.M = M0 @ Matrix.Translation((cx + r.uniform(-1.6, 1.6), cy + (i % 6 - 2.5) * .75, .62 + .62 * (i // 6))) @ R((0, 0, ca + r.uniform(-13, 13))).to_4x4(); b = r.uniform(-.8, .8); l = r.uniform(2.6, 3.6); m.tube(curve([(-l, 0, 0), (-l * .4, b, .15), (l * .4, b, .1), (l, 0, 0)], 2), [.14, .34, .40, .40, .40, .34, .12], 'Plain', tuple(c * r.uniform(.75, 1.3) for c in (.085, .125, .045)), seg=6)
    m.M = M0
def setting():
    """What stands before one guest. Zero is the table's edge at his place, on the cloth; he looks to +x."""
    for k, n in [(k, n) for n in ('A', 'B', 'C', 'RA', 'RB', 'RC') for k in ['ABC'.index(n[-1])]]:       # R: the ones near the doors, white with rime
        m = Model('Wedding_Setting' + n); r = random.Random(k + 4); cold = len(n) > 1; n = n[-1]; CUT = ('Snow', (.66, .71, .78)) if cold else ('Chrome',); m.at((17, 0, 0), (0, 0, 30 * k)); plate(m, 13.4, (.84, .83, .79), (.62, .44, .18), 26); m.at()
        for x0, y, mat in ((14, -18, 'fork'), (14, 17.6, 'knife')):
            m.at((x0, y + r.uniform(-.6, .6), .2), (0, 0, r.uniform(-4, 4)))
            if mat == 'fork': m.strip([(-9, 0, .3, .7, .14), (-3, 0, .7, .38, .15), (3, 0, .3, .5, .15), (5, 0, .3, 1.1, .12), (8.6, 0, .6, 1.0, .08)], *CUT, seg=6)
            else: m.strip([(-10, 0, .4, .7, .35), (-1, 0, .5, .8, .4), (0, 0, .45, .85, .14), (7, .1, .4, .95, .1), (10, .4, .4, .4, .08)], *CUT, seg=6)
        m.at()
        if n == 'B':       # the napkin still stands folded on the plate
            m.at((17, 0, .9)); [m.sheet(lambda u, v, a=a: (2.4 * a * (1 - .4 * v) - 2.2 * abs(u - .5) * (1 - v), (u - .5) * 13 * (1 - v ** 1.7) + 3.4 * a * v ** 1.4, (13 - 1.6 * abs(a)) * v), 6, 6, 'Wool', (.70, .44, .42) if a else (.78, .52, .50), size=(13, 13)) for a in (-1, 0, 1)]; m.at()
        else:       # supper, and nobody has touched it
            m.at((17, 0, .95), (0, 0, (15, 0, 160)[k])); supper(m, k if k != 2 else 2, r); m.at()
            m.at((13, -27, .2), (0, 0, 8)); m.box((-9, -5, 0), (9, 5, .7), 'Wool', (.72, .46, .44), .3); m.at()
        glass(m, 34, 17 + r.uniform(-1, 1), 2 if n == 'C' else 3 if cold and n == 'A' else 0); glass(m, 31, 9 + r.uniform(-1, 1), 1)
        if cold:      # rime stands on the rim of the plate and along the napkin
            m.at((17, 0, 0)); w_ = lambda a: .16 + .66 * abs((a / 1.05) % 2 - 1); A = np.linspace(0, 6.2832, 37); m.add([(R_ * math.cos(q), R_ * math.sin(q), z) for q in A for R_, z in ((13.55, 2.45), (11.6, 1.95), (9.4, 1.4))], [[3 * i + e, 3 * i + 3 + e, 3 * i + 4 + e, 3 * i + 1 + e] for i in range(36) for e in (0, 1)], 'Frost', uv=[[(w_(A[i]), (.01, .13, .30)[e]), (w_(A[i + 1]), (.01, .13, .30)[e]), (w_(A[i + 1]), (.01, .13, .30)[e + 1]), (w_(A[i]), (.01, .13, .30)[e + 1])] for i in range(36) for e in (0, 1)]); m.at()
            if n != 'B': m.at((13, -27, .95), (0, 0, 8)); m.card([(-9, 5, 0), (-9, -5, 0), (9, -5, 0), (9, 5, 0)], 'Frost', (.16, 0, .84, .34)); m.at()
        m.ball((36, -9, 1.9), (2.6, 2.6, 1.9), 'Plain', (.80, .78, .73), seg=12, rings=6)      # sugared almonds in a paper cup
    for i in range(15):
        m = Model('Wedding_Card%d' % i)      # it stands behind the plate like a small roof, read by who sits down (looking to +x)
        for s in (-1, 1): m.add([(s * 1.9 + 34.4, -5, 0), (s * 1.9 + 34.4, 5, 0), (34.4, 5, 5), (34.4, -5, 5)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'Plain', WHITE)
        WP(m, [(32.44, -4.9, .1), (32.44, 4.9, .1), (34.3, 4.9, 4.95), (34.3, -4.9, 4.95)], 'card%d' % i)

def cake():
    """Four tiers, one slice cut, one side of it grown white. Zero is the middle of its stand."""
    m = Model('Wedding_Cake'); r = np.random.default_rng(8); m.lathe([[9, 0], [9.6, .6], [5, 2], [4, 6], [6, 8], [27, 9], [28, 9.6], [27.6, 10.4], [.1, 10.4]], 'Chrome', (.86, .82, .74), seg=48, cap=False); A0, A1 = math.radians(200), math.radians(238); sponge, jam, cream = (.86, .66, .36), (.42, .04, .05), (.86, .82, .74)
    def swag(R_, z, n, d, rr): 
        for i in range(n): m.tube([(R_ * math.cos(a), R_ * math.sin(a), z - d * math.sin(math.pi * k / 6)) for k in range(7) for a in [2 * math.pi * (i + k / 6) / n]], rr, 'Plain', ICING, seg=5)
    z = 10.4
    for k, (R_, h) in enumerate(((23, 13), (17, 12), (11.6, 11), (6.6, 9))):
        a0, a1 = (A1, A0 + 2 * math.pi) if k == 0 else (0, 2 * math.pi); n = 48; prof = [(R_, z), (R_ + .1, z + h - 1.2), (R_ - .5, z + h - .2), (R_ - 1.4, z + h)]
        m.sheet(lambda u, v: (lambda p: (p[0] * math.cos(a0 + (a1 - a0) * u), p[0] * math.sin(a0 + (a1 - a0) * u), p[1]))(prof[int(round(v * 3))]), n, 3, 'Plain', ICING, size=(2 * R_, h)); T_ = [((R_ - 1.4) * math.cos(a0 + (a1 - a0) * i / n), (R_ - 1.4) * math.sin(a0 + (a1 - a0) * i / n), z + h) for i in range(n + 1)]; m.add([(0, 0, z + h)] + T_, [[0, i + 1, i + 2] for i in range(n)], 'Plain', ICING)
        if k == 0:
            for a in (A0, A1):
                q = 0
                for f, c in ((.24, sponge), (.05, jam), (.24, sponge), (.06, cream), (.24, sponge), (.05, jam), (.12, cream)): z0, z1 = z + h * q, z + h * (q + f); q += f; R0 = R_ - 1; m.add([(0, 0, z0), (R0 * math.cos(a), R0 * math.sin(a), z0), (R0 * math.cos(a), R0 * math.sin(a), z1), (0, 0, z1)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'Snow' if c == sponge else 'Plain', c)
        N = round(R_ * 2.6)      # pearls at the foot, swags at the edge
        for i in range(N):
            a = 2 * math.pi * i / N
            if k or not A0 - .03 < a < A1 + .03: m.ball((R_ * 1.02 * math.cos(a), R_ * 1.02 * math.sin(a), z + .8), .95, 'Plain', ICING, seg=7, rings=5)
        if k: swag(R_ + .3, z + h - 1.6, (0, 9, 7, 5)[k], 3.4, .42)
        else:
            for i in range(11): a = A1 + (2 * math.pi - A1 + A0) * i / 11; b = A1 + (2 * math.pi - A1 + A0) * (i + 1) / 11; m.tube([((R_ + .3) * math.cos(a + (b - a) * q / 6), (R_ + .3) * math.sin(a + (b - a) * q / 6), z + h - 1.6 - 3.6 * math.sin(math.pi * q / 6)) for q in range(7)], .42, 'Plain', ICING, seg=5)
        z += h
    for i in range(15): a = 2.1 + i * .27; k = i // 4; R_, zz = ((20, 23.4), (14.3, 35.4), (9.1, 46.4), (9.1, 46.4))[min(3, k)]; rose(m, (R_ * math.cos(a), R_ * math.sin(a), zz), r, r.uniform(1.6, 2.4), (.50, .27, .20) if i % 3 else (.36, .22, .12))      # roses, gone brown
    zz = 10.4      # rime on the side that looks to the doors, tier by tier
    for k, (R_, h) in enumerate(((23, 13), (17, 12), (11.6, 11), (6.6, 9))):
        A = np.linspace(math.radians(112), math.radians(198 if k == 0 else 248), 15); wv = lambda q: .16 + .66 * abs((q * R_ / 26) % 2 - 1); ev = lambda q: .30 * abs((q - A[0]) / (A[-1] - A[0]) * 2 - 1) ** 3
        for lo, hi, f0, f1 in ((zz + .3, zz + h * .78, .005, .34),): m.add([((R_ + .22) * math.cos(q), (R_ + .22) * math.sin(q), z) for q in A for z in (lo, hi)], [[2 * i + 2, 2 * i, 2 * i + 1, 2 * i + 3] for i in range(14)], 'Frost', uv=[[(wv(A[i + 1]), f0 + ev(A[i + 1])), (wv(A[i]), f0 + ev(A[i])), (wv(A[i]), min(.6, f1 + ev(A[i]))), (wv(A[i + 1]), min(.6, f1 + ev(A[i + 1])))] for i in range(14)], smooth=True)
        R2 = (17.2, 11.8, 6.8, 1.6)[k]; m.add([(q_ * math.cos(q), q_ * math.sin(q), zz + h + .12) for q in A for q_ in (R_ - 1.0, R2)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(14)], 'Frost', uv=[[(wv(A[i]), .005 + ev(A[i])), (wv(A[i + 1]), .005 + ev(A[i + 1])), (wv(A[i + 1]), .28 + ev(A[i + 1])), (wv(A[i]), .28 + ev(A[i]))] for i in range(14)]); zz += h
    # only the groom is on it. Beside him are two small holes
    m.at((-1.6, 0, z)); m.tube([(0, -.6, 0), (0, -.5, 4)], [.5, .55], 'Plain', DARK, seg=7); m.tube([(0, .6, 0), (0, .5, 4)], [.5, .55], 'Plain', DARK, seg=7); m.lathe([[.9, 3.6], [1.25, 5], [1.35, 7.4], [.6, 8.2], [.4, 8.6]], 'Plain', DARK, seg=12); m.ball((0, 0, 9.6), (.85, .8, 1.1), 'Plain', (.52, .36, .28), seg=10, rings=7); m.ball((-.1, 0, 10.2), (.9, .86, .75), 'Plain', (.10, .06, .04), seg=10, rings=6); [m.tube([(0, s * 1.3, 7.3), (.3, s * 1.7, 5.4), (.8, s * 1.2, 4)], .4, 'Plain', DARK, seg=6) for s in (-1, 1)]; m.at(); [(m.at((1.4, y, z)), m.lathe([[.4, .02], [.1, .03]], 'Plain', DARK, seg=8)) for y in (-.6, .6)]; m.at()
    s = Model('Wedding_Slice'); plate(s, 10, (.84, .83, .79), (.62, .44, .18), 24); s.at((-9, 0, 1.4)); h, w = 6.4, 5.4; q = 0      # the slice, laid on its side, whole
    for f, c in ((.24, sponge), (.05, jam), (.24, sponge), (.06, cream), (.24, sponge), (.05, jam), (.12, cream)): y0, y1 = -5 + 11 * q, -5 + 11 * (q + f); q += f; s.extrude([(0, 0), (17, 0), (17.4, 3), (17, 6.6)], 1, y0, y1, 'Snow' if c == sponge else 'Plain', c)
    s.extrude([(17.05, 0), (18.2, 0), (18.6, 3), (18.2, 6.9), (17.05, 6.6)], 1, -5, 6.2, 'Plain', ICING); s.at((2, 15, .3), (0, 0, 70)); s.strip([(-9, 0, .3, .7, .14), (-3, 0, .7, .38, .15), (3, 0, .3, .5, .15), (5, 0, .3, 1.1, .12), (8.6, 0, .6, 1.0, .08)], 'Chrome', seg=6); s.at()
    s.at((20, -4, .4), (0, 0, -30)); s.strip([(-26, 0, .8, 1.1, .7), (-14, 0, .9, 1.3, .8), (-13, 0, .8, 1.6, .16), (6, 0, .8, 1.9, .12), (12, .6, .8, .5, .08)], 'Chrome', seg=8); s.at()

def flowers():
    """In a glass vase, hanging their heads; what has fallen lies round it."""
    m = Model('Wedding_Flowers'); r = np.random.default_rng(5); m.lathe([[4.6, 0], [4.8, .4], [3.8, 6], [4.4, 13], [5.4, 16.6], [5.1, 16.6], [3.6, 6], [.1, .9]], 'Glass', seg=20, cap=False); m.lathe([[4.3, 1], [3.6, 6], [3.9, 9.6], [.1, 9.9]], 'Plain', (.24, .27, .24), seg=16, cap=False)
    for i in range(9):
        a = i * 2.4 + r.uniform(-.3, .3); R_, z = r.uniform(11, 20), r.uniform(12, 27); c, s = math.cos(a), math.sin(a); p = curve([(-1.6 * c, -1.6 * s, 3), (2.6 * c, 2.6 * s, 17), (R_ * .5 * c, R_ * .5 * s, z + 10), (R_ * .9 * c, R_ * .9 * s, z + 6), (R_ * c, R_ * s, z)], 4); m.tube(p, .3, 'Plain', (.10, .115, .05), seg=5)
        old = m.M; m.M = Matrix.Translation((R_ * c, R_ * s, z + 1)) @ Matrix.Rotation(math.radians(r.uniform(125, 160)), 4, (-s, c, 0)); rose(m, (0, 0, 0), r, r.uniform(2.2, 3.1), [(.50, .26, .20), (.62, .52, .38), (.34, .13, .11)][i % 3]); m.M = old
        for k in range(2): b = a + r.uniform(-.6, .6); l = r.uniform(7, 11); q = p[6 + 3 * k]; cb, sb = math.cos(b), math.sin(b); m.sheet(lambda u, v: (q[0] + cb * l * v - sb * 3 * (u - .5) * math.sin(math.pi * min(.97, v + .03)), q[1] + sb * l * v + cb * 3 * (u - .5) * math.sin(math.pi * min(.97, v + .03)), q[2] - 7 * v * v + abs(u - .5)), 2, 4, 'Plain', (.12, .115, .05))
    for i in range(16): a, d = r.uniform(0, 6.28), r.uniform(7, 27); x, y = d * math.cos(a), .6 * d * math.sin(a); b = r.uniform(0, 6.28); m.sheet(lambda u, v: (x + 2.2 * (u - .5) * math.cos(b) - 2.6 * (v - .5) * math.sin(b), y + 2.2 * (u - .5) * math.sin(b) + 2.6 * (v - .5) * math.cos(b), .15 + 1.6 * (u - .5) ** 2 + 1.4 * (v - .5) ** 2), 3, 3, 'Plain', (.42, .20, .14))
    b = Model('Wedding_Bouquet'); b.tube([(-15, 0, 2), (0, 0, 4)], [1.5, 2.2], 'Plain', (.13, .15, .07), seg=9); b.tube([(-9, 0, 3), (-3, 0, 3.8)], 2.5, 'Wool', (.76, .74, .70), seg=10)       # dropped
    for i in range(13): a = i * 2.4; d = (i / 13) ** .6; old = b.M; b.M = Matrix.Translation((5 + 4 * (1 - d), 7.4 * d * math.cos(a), max(1.6, 6 + 6.4 * d * math.sin(a)))) @ Matrix.Rotation(math.radians(80), 4, 'Y'); rose(b, (0, 0, 0), r, 3.5, (.95, .91, .84) if i % 4 else (.80, .44, .40)); b.ball((0, 0, 1.8), (3.1, 3.1, 3), 'Wool', (.86, .82, .74) if i % 4 else (.70, .36, .33), seg=10, rings=6); b.M = old
    for s in (-1, 1): b.sheet(lambda u, v, s=s: (-6 - 24 * u, s * (2 + 9 * u + 2 * math.sin(7 * u)) + 2.4 * (v - .5), .3 + 2.4 * (1 - u) ** 2 + .7 * abs(math.sin(8 * u))), 14, 2, 'Wool', (.76, .74, .70), size=(26, 3))
    t = Model('Wedding_Shoe'); c = (.80, .77, .70)      # white satin; the other one is not here
    t.sheet(lambda u, v: (-10 + 23 * u, (2.6 + 1.3 * math.sin(2.8 * u + .2) - .7 * (u < .3)) * math.cos(math.pi * v) * min(1, 9 * (1 - u) + .1, 9 * u + .5) ** .5, 1 + 5.4 * max(0, 1 - 1.7 * u) ** 1.3 + (3.6 - 1.5 * u - 1.7 * math.sin(math.pi * min(1, u * 1.6)) * (u < .62)) * math.sin(math.pi * v) ** .6), 16, 10, 'Wool', c, size=(23, 14)); t.extrude([(-10, 6.2), (-3, 4.4), (4, 1.2), (12.6, .6), (12.8, 0), (4, .3), (-3, 3.4), (-10, 5.4)], 1, -2.6, 2.6, 'Plain', (.56, .46, .34)); t.tube([(-8.6, 0, 5.4), (-8.2, 0, 2), (-8.0, 0, 0)], [1.6, .8, .7], 'Wool', c, seg=8)

# ---------------------------------------------------------------- overhead
def strings():
    """Bulbs on a cord across the hall, tied up to a beam in the middle. Zero is the middle of the beam's underside. B: half of them are out. S: along the edge of the stage."""
    G_ = ('WeddingGold', 'WeddingAmber', 'WeddingGold', 'WeddingRose'); off = {'WeddingGold': (.40, .30, .18), 'WeddingAmber': (.30, .14, .04), 'WeddingRose': (.22, .035, .03)}
    for n, gone in (('A', (3, 10)), ('B', (1, 2, 6, 7, 8, 12, 15)), ('S', (2, 3))):
        m = Model('Wedding_String' + n); w = 334 if n != 'S' else 140; pts = sag((0, -w, -4), (0, 0, -3), 40 if n == 'A' else 52, 17)[:-1] + sag((0, 0, -3), (0, w, -4), 46 if n == 'A' else 36, 17) if n != 'S' else [(1.2 * math.sin(i), -w + 2 * w * i / 32, -2.2 - 1.6 * abs(math.sin(i * .55))) for i in range(33)]
        m.tube(pts, .45, 'Plain', DARK, seg=5); k = 0
        for i in range(1, 33, 2):
            x, y, z = pts[i]; g = G_[k % 4]; lit = k not in gone; k += 1; m.at((x, y, z), (6 * math.sin(5 * i), 5 * math.cos(3 * i), 0)); m.lathe([[1.5, -4.6], [1.6, -1], [.8, .4]], 'Plain', DARK, seg=9); m.lathe([[.1, -12], [1.6, -11.4], [2.7, -9], [2.5, -7], [1.4, -4.6]], g if lit else 'Plain', off[g] if not lit else (1, 1, 1), seg=12, cap=False)
        m.at()
def twist(m, a, b, d, t, w=5.4, turns=5, n=44, ph=0.):
    P_ = sag(a, b, d, n + 1); f = np.array([b[0] - a[0], b[1] - a[1], 0.]); f /= np.linalg.norm(f); s = np.array([-f[1], f[0], 0.])
    m.sheet(lambda u, v: tuple(np.array(P_[int(round(u * n))]) + (v - .5) * w * (1 - .35 * abs(math.sin(math.pi * turns * u + ph))) * (s * math.cos(math.pi * turns * u + ph) + np.array([0, 0, 1.]) * math.sin(math.pi * turns * u + ph))), n, 1, 'Plain', t, size=(200, w))
def pompom(m, c, R_, t, half=False):
    m.sheet(lambda u, v: (lambda a, q, k: (c[0] + R_ * k * math.sin(q) * math.cos(a), c[1] + R_ * k * math.sin(q) * math.sin(a), c[2] - R_ * .92 * math.cos(q)))((3.6 if half else 6.2832) * u, math.pi * v, 1 + .09 * (-1) ** int(round(u * 36))), 36, 9, 'Plain', t, smooth=False)
def garlands():
    A, B, C = (.74, .70, .66), (.66, .36, .35), (.40, .48, .50)
    for n, d in (('A', (46, 58, 40)), ('B', (70, 44, 62))):       # from wall to wall; zero as for the strings
        m = Model('Wedding_Garland' + n); X = [-332, -112, 108, 332]
        for i in range(3): twist(m, (0, X[i], -4), (0, X[i + 1], -4), d[i], (A, B, A)[i], turns=7, ph=i); twist(m, (1.5, X[i], -4), (1.5, X[i + 1], -4), d[i] - 9, (B, C, B)[i] if n == 'A' else (C, B, C)[i], turns=6, ph=2 + i)
        for i, x in enumerate(X[1:3]): m.tube([(0, x, 0), (0, x, -13)], .12, 'Plain', A, seg=4); pompom(m, (0, x, -26 - 4 * i), (15, 12)[i], (B, A)[i] if n == 'A' else (A, C)[i])
    m = Model('Wedding_GarlandLoose')      # one end has let go: it hangs to the floor, and trails
    P_ = curve([(0, 0, -4), (3, 34, -70), (6, 62, -160), (5, 78, -258), (12, 92, -311), (36, 110, -314.6), (74, 104, -314.4), (112, 122, -314.8)], 9); n = len(P_) - 1
    for t, o, k in ((A, 0, 9), (B, 1.5, 8)): m.sheet(lambda u, v: (lambda p, q: (p[0] + o + (v - .5) * 5 * math.cos(q), p[1] + (v - .5) * 5 * math.sin(q) * (.6 if p[2] > -300 else 1), max(-315.7 + o * .1, p[2] + (v - .5) * 2.0 * math.sin(q))))(P_[int(round(u * n))], k * u * 3.1416), n, 1, 'Plain', t, size=(400, 5))
    pompom(m, (128, 128, -308), 9, C)
    m = Model('Wedding_Banner'); x = L - 9; f = lambda u, v: (x - 1.2 * math.sin(math.pi * u) - .8 * math.sin(9 * u), -158 + 200 * u, 236 + 42 * v - 7 * math.sin(math.pi * u) * (1 - .15 * v) + (5 * u ** 6 * (1 - v)) - 12 * u ** 9 * v)      # a sheet of cloth on a line; one corner is giving
    nu, nv = 24, 4; u0, v0, u1, v1 = SPOT['banner']; idx = lambda i, j: j * (nu + 1) + i; m.sheet(lambda u, v: tuple(np.array(f(u, v)) + (.5, 0, 0)), nu, nv, 'Wool', LINEN, size=(200, 42)); m.add([f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)], [[idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)] for j in range(nv) for i in range(nu)], 'Wedding', uv=[[(u0 + (u1 - u0) * (i + p) / nu, v0 + (v1 - v0) * (j + q) / nv) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(nv) for i in range(nu)], smooth=True)
    for u, y in ((0, -176), (1, 60)): p = f(u, 1); m.tube([p, (L - 3, y, 300 if u == 0 else 286)], .3, 'Wool', (.6, .55, .45), seg=5); m.ball((L - 2, y, 300 if u == 0 else 286), 1, 'Steel', seg=7, rings=5)

# ---------------------------------------------------------------- the stage and the band's things
def form(half): return [(w, z) for w, z in half] + [(-w, z) for w, z in half[::-1] if w > .01]
def band():
    m = Model('Wedding_Stage'); r = np.random.default_rng(9); y0, y1 = SY; n = 9
    for i in range(n): a = SX + (L - SX) * i / n; m.box((a + .15, y0, STAGE_Z - 3), (a + (L - SX) / n - .15, y1, STAGE_Z), 'Wood', tint((.62, .60, .58), r, .12), .5, 1, along=1)
    for y in (y0 + 4, (y0 + y1) / 2, y1 - 4): m.box((SX + 6, y - 3, 0), (L - 2, y + 3, STAGE_Z - 3), 'Wood', (.4, .4, .4), .4, along=0)
    skirt = lambda y, z, o=0: SX - 1.6 - 1.5 * math.sin(y * .52) - .7 * math.sin(y * .21 + 1) * (1 - z / 34); m.sheet(lambda u, v: (skirt(y0 + (y1 - y0) * u, 32 * v), y0 + (y1 - y0) * u, 1 + 31 * v), 170, 3, 'Wool', LINEN, size=(293, 31)); m.sheet(lambda u, v: (SX + (L - SX - 2) * u, y1 + 1.6 + 1.5 * math.sin(u * 82), 1 + 31 * v), 90, 3, 'Wool', LINEN, size=(176, 31)); m.tube([(SX - 1.5, y0, STAGE_Z - 1.2), (SX - 1.5, y1 + 1, STAGE_Z - 1.2), (L - 2, y1 + 1, STAGE_Z - 1.2)], 1.3, 'Wool', BLUSH, seg=7)
    m.box((L - 90, y1 + 5, 0), (L - 40, y1 + 34, 17), 'Wood', (.7, .7, .7), .8, along=0)        # a step
    d = Model('Wedding_Drums'); red = (.16, .025, .03)      # zero on the stage, the drummer sits behind (+x)
    def drum(c, R_, h, axis=0, skin=(.70, .66, .56)):
        d.at(c, (0, axis, 0)); d.lathe([[R_, 0], [R_, h]], 'Plain', red, seg=36, cap=False); [d.lathe([[R_ + .2, z - 1.4], [R_ + 1.1, z - 1.2], [R_ + 1.1, z + 1.2], [R_ + .2, z + 1.4], [R_ - .8, z + .6]], 'Chrome', (.8, .8, .78), seg=36, cap=False) for z in (0, h)]
        for z, f in ((0, -1), (h, 1)): d.lathe([[R_ - .5, z + .1 * f], [.1, z + .1 * f]], 'Plain', skin, seg=36, cap=False)
        for i in range(8): a = i * math.pi / 4 + .2; d.tube([((R_ + 1.6) * math.cos(a), (R_ + 1.6) * math.sin(a), 1), ((R_ + 1.6) * math.cos(a), (R_ + 1.6) * math.sin(a), h - 1)], .35, 'Chrome', (.8, .8, .78), seg=5); d.box(((R_ + .4) * math.cos(a) - 1, (R_ + .4) * math.sin(a) - 1, h / 2 - 2.2), ((R_ + .4) * math.cos(a) + 1, (R_ + .4) * math.sin(a) + 1, h / 2 + 2.2), 'Chrome', (.8, .8, .78), .4)
        d.at()
    drum((-18, 0, 29), 28, 36, 90)
    n = 40; u0, v0, u1, v1 = SPOT['drum']; V = [(-18.6, 26 * math.cos(6.2832 * i / n), 29 + 26 * math.sin(6.2832 * i / n)) for i in range(n)]; d.add(V, [list(range(n))], 'Wedding', uv=[[((u0 + u1) / 2 + (u1 - u0) / 2 * .97 * math.cos(6.2832 * i / n), (v0 + v1) / 2 + (v1 - v0) / 2 * .97 * math.sin(6.2832 * i / n)) for i in range(n)]])
    drum((34, 34, 48), 18, 15); drum((38, -40, 22), 20, 38); drum((8, -15, 62), 15, 20); drum((8, 17, 63), 13.5, 18)
    for x, y, z, R_, tl in ((16, 56, 104, 22, 9), (22, -62, 112, 25, -8), (40, 62, 84, 17, 0), (40, 62, 87.6, 17, 180)):       # cymbals
        d.at((x, y, z), (tl, 5 if tl != 180 else 0, 0)); d.lathe([[R_, 0], [R_ * .3, 1.4], [R_ * .16, 3.2], [.6, 3.4]], 'Steel', BRASS, seg=36, cap=False); d.lathe([[R_, -.1], [R_ * .3, 1.2], [.6, 3.1]], 'Steel', tuple(.8 * c for c in BRASS), seg=36, cap=False); d.at()
        if tl != 180: d.tube([(x, y, z + 6), (x, y, 26)], .9, 'Chrome', seg=8); [d.tube([(x, y, 30), (x + 20 * math.cos(a), y + 20 * math.sin(a), .8)], .8, 'Chrome', seg=6) for a in (.4, 2.5, 4.6)]
    for x, y in ((34, 34),): [d.tube([(x, y, 30), (x + 18 * math.cos(a), y + 18 * math.sin(a), .8)], .9, 'Chrome', seg=6) for a in (.9, 3, 5.1)]; d.tube([(x, y, 28), (x, y, 47)], 1, 'Chrome', seg=8)
    for a in (.7, 2.4, 4.2): d.tube([(38 + 21.4 * math.cos(a), -40 + 21.4 * math.sin(a), 40), (38 + 21.4 * math.cos(a), -40 + 21.4 * math.sin(a), .5)], .8, 'Chrome', seg=6)
    for s in (-1, 1): d.tube([(-10, s * 27, 22), (-16, s * 36, .8)], .8, 'Chrome', seg=6)
    d.at((62, 6, 0)); d.lathe([[1.6, 20], [1.6, 46]], 'Chrome', seg=8); d.lathe([[15, 46], [16.4, 47.6], [16.4, 52], [14, 54], [.1, 54.4]], 'Plain', DARK, seg=22, cap=False); [d.tube([(0, 0, 28), (18 * math.cos(a), 18 * math.sin(a), .8)], .9, 'Chrome', seg=6) for a in (0, 2.1, 4.2)]; d.at((34, 30, 63.6), (0, 0, 40)); [d.tube([(-19, q, .7), (12, q * .6, .7), (19, q * .5, .7)], [.75, .7, .4], 'Wood', (1, .85, .62), seg=6) for q in (-2, 2.6)]; d.at()      # the sticks, laid side by side
    b = Model('Wedding_Bass'); c = (.46, .20, .09); K = Matrix.Rotation(math.radians(9), 4, 'Y'); b.M = K      # it leans against the wall behind it, its front to -x; zero is its foot
    P_ = form(curve([(.0, 8), (16, 8.6), (28, 15), (33, 28), (30, 43), (21.5, 54), (20.5, 63), (24, 74), (25.5, 86), (21, 98), (10, 108), (4, 117), (0, 117)], 3)); b.extrude(P_, 0, -9, 9, 'Wood', c, along=2); Q = [(y * .97, 62 + (z - 62) * .975) for y, z in P_]; [b.extrude(Q, 0, *q, 'Wood', c2, along=2) for q, c2 in (((-10.2, -8.9), (.72, .34, .15)), ((8.9, 10.2), c))]; [b.tube([(x, y, z) for y, z in P_], .8, 'Wood', tuple(.6 * q for q in c), seg=5, closed=True) for x in (-9.2, 9.2)]
    b.box((-8, -2.6, 112), (-3, 2.6, 166), 'Wood', c, 1, along=2); b.extrude([(-3.4, 74), (3.4, 74), (2.3, 164), (-2.3, 164)], 0, -11.6, -9.4 + 1.2, 'Plain', DARK); b.box((-8.6, -4, 165), (-2.4, 4, 180), 'Wood', c, 1.4); b.at(); b.M = K; [b.tube([(-5.4, s * 3, z), (-5.4, s * 9, z)], .7, 'Chrome', BRASS, seg=6) for s in (-1, 1) for z in (169, 175)]; b.ball((-5.4, 0, 183), (3.4, 3.4, 4.6), 'Wood', c, seg=12, rings=8); b.extrude([(-6, 49), (6, 49), (3.6, 60), (-3.6, 60)], 0, -15.6, -10, 'Wood', (1, .82, .58)); b.extrude([(-3.4, 18), (3.4, 18), (4.6, 40), (-4.6, 40)], 0, -13, -10.8, 'Plain', DARK); b.tube([(0, 0, 8), (0, 0, 0)], .8, 'Steel', seg=6)
    for q in (-1.8, -.6, .6, 1.8): b.tube([(-13.2, q * 1.5, 39), (-16, q * 1.6, 60), (-12.2, q * .8, 164)], .16, 'Steel', seg=4)
    for s in (-1, 1): b.tube(curve([(-10.35, s * 11, 43), (-10.35, s * 9, 47), (-10.35, s * 11.6, 56), (-10.35, s * 9, 64), (-10.35, s * 11, 67)], 4), .7, 'Plain', DARK, seg=5)
    b.at()
    g = Model('Wedding_Guitar'); c = (.80, .50, .22)       # laid flat on its back; zero under its middle, the neck to +x
    P_ = form(curve([(0, -24), (12, -23.4), (19, -16), (19.4, -6), (13.6, 5), (12.4, 11), (14.4, 19), (11, 25), (4, 27), (0, 27)], 3)); q = [(z, w) for w, z in P_]; g.extrude(q, 2, 0, 10, 'Wood', (.42, .20, .09)); g.extrude([(x * .985, y * .985) for x, y in q], 2, 9.95, 10.4, 'Pine', c, along=0); g.tube([(x, y, 10.1) for x, y in q], .5, 'Plain', (.70, .66, .52), seg=5, closed=True); g.at((5, 0, 10.42)); g.lathe([[5, 0], [.1, .01]], 'Plain', DARK, seg=24, cap=False); g.lathe([[6, .02], [5, .05]], 'Wood', (.5, .3, .2), seg=24, cap=False); g.at(); g.box((8, -2.7, 10.3), (68, 2.7, 11.6), 'Plain', (.05, .03, .02), .2, along=0); g.box((24, -2.4, 6.6), (68, 2.4, 10.3), 'Wood', (.6, .3, .16), .8, along=0); g.extrude([(67, -2.7), (83, -3.8), (84, 3.8), (67, 2.7)], 2, 8, 10, 'Wood', (.42, .20, .09)); g.box((-13, -7, 10.4), (-10, 7, 11.6), 'Plain', (.05, .03, .02), .3)
    [g.tube([(-11.5, k, 11.8), (67, k * .7, 12)], .07, 'Steel', BRASS, seg=3) for k in (-2.5, -1.5, -.5, .5, 1.5, 2.5)]; [g.box((x, -2.6, 11.6), (x + .3, 2.6, 11.75), 'Steel', bevel=0) for x in (30, 34, 38.4, 43, 48, 53.4, 59)]; [g.tube([(70 + 4.4 * i, s * 2.6, 9), (70 + 4.4 * i, s * 6, 9)], .55, 'Chrome', seg=6) for i in range(3) for s in (-1, 1)]
    a = Model('Wedding_Accordion'); c = (.32, .03, .035)       # shut and strapped, standing on its feet; it looks to -x
    a.box((-10, 6, 1), (9, 20, 40), 'Plain', c, 2, seg=3); a.box((-10, -20, 1), (9, -7, 40), 'Plain', c, 2, seg=3); [a.box((-9, -7 + 1.86 * i, 2 - .5 * (i % 2)), (8, -5.3 + 1.86 * i, 39 + .5 * (i % 2)), 'Plain', DARK if i % 2 else (.52, .10, .09), .3, 1) for i in range(7)]; a.box((-14, 19, 3), (-4, 23, 38), 'Plain', (.82, .79, .70), .5); [a.box((-14.4, 19.5, 4.6 + 1.94 * i), (-8, 23.4, 5.6 + 1.94 * i), 'Plain', DARK, .15) for i in range(17) if i % 7 not in (2, 6)]; [a.ball((-10.3, -16 + 2.6 * j, 9 + 3.4 * i), .75, 'Plain', (.82, .79, .70), seg=7, rings=5) for i in range(8) for j in range(3)]; a.box((-10.4, 8, 26), (-9.8, 18, 37), 'Chrome', (.85, .8, .7), .2); [a.sheet(lambda u, v, y=y: (9 + 9 * math.sin(math.pi * u), y + 4 * v, 5 + 30 * u), 8, 1, 'Plain', DARK, size=(34, 4)) for y in (9, -15)]
    k = Model('Wedding_Mic'); k.lathe([[12, 0], [12.4, 1], [11, 2.4], [2, 3.4], [1.1, 4]], 'Plain', DARK, seg=26); k.tube([(0, 0, 3), (0, 0, 92)], .9, 'Chrome', seg=8); k.tube([(0, 0, 90), (0, 0, 138)], .6, 'Chrome', seg=8); k.tube([(0, 0, 90), (0, 0, 95)], 1.4, 'Plain', DARK, seg=10); k.tube([(0, 0, 138), (3, 0, 141), (-6, 0, 145)], [.8, 1.3, 1.6], 'Plain', DARK, seg=9); k.ball((-8.4, 0, 146), (3, 2.5, 2.5), 'Chrome', (.55, .55, .54), seg=14, rings=9); k.tube(curve([(4, 0, 140.6), (5, 2, 120), (3, 3, 70), (6, 4, 10), (14, 8, .6), (40, 20, .5), (70, 6, .5), (96, 14, .5)], 4), .35, 'Plain', DARK, seg=5)
    p = Model('Wedding_Amp'); p.box((-13, -30, 0), (13, 30, 48), 'Plain', (.06, .058, .06), 1.4, seg=3); p.box((-13.6, -27, 4), (-12.8, 27, 37), 'Wool', (.17, .15, .12), .3); back(p, -13.3, 0, 38, 54, 8, 'amp'); p.ball((-13.6, 25, 42), .8, 'WeddingPilot', seg=8, rings=6); p.tube(curve([(0, -9, 48), (0, -8, 51), (0, 8, 51), (0, 9, 48)], 3), .9, 'Plain', DARK, seg=6); [p.ball((s * 11.6, y, z), 1.9, 'Chrome', seg=7, rings=5) for s in (-1, 1) for y in (-28.4, 28.4) for z in (1.6, 46.4)]
    s = Model('Wedding_MusicStand'); s.tube([(0, 0, 24), (0, 0, 106)], .8, 'Plain', DARK, seg=8); [s.tube([(0, 0, 26), (24 * math.cos(t), 24 * math.sin(t), .8)], .7, 'Plain', DARK, seg=6) for t in (.5, 2.6, 4.7)]; s.at((0, 0, 104), (0, 18, 0)); s.box((-.4, -24, 0), (.4, 24, 30), 'Plain', DARK, .2); s.box((-.4, -24, -.6), (5, 24, .4), 'Plain', DARK, .2); WP(s, [(.6, 21, .8), (.6, -21, .8), (.6, -21, 27.6), (.6, 21, 27.6)], 'music'); s.at()      # it is read from the stage, looking to -x
    e = Model('Wedding_Battery'); e.box((-12, -17, 0), (12, 17, 19), 'Plain', (.05, .055, .06), .9); e.box((-12, -17, 19), (12, 17, 21), 'Plain', (.32, .05, .04), .6); [e.lathe([[1.4, 21], [1.2, 23.4]], 'Steel', seg=10) for y in (-11, 11) if e.at((-6, y, 0))]; e.at((4, 0, 21)); e.box((-6, -13, 0), (6, 13, 7), 'Steel', (.4, .4, .42), .8); e.ball((-6.2, 9, 4), .5, 'WeddingPilot', seg=7, rings=5); e.at(); [e.tube(curve([(-6, y, 22.6), (-9, y * .8, 27), (0, y * .5, 29), (4, y * .6, 25)], 4), .5, 'Plain', c, seg=6) for y, c in ((-11, DARK), (11, (.35, .03, .03)))]

# ---------------------------------------------------------------- the rest of the room
def coatroom():
    """A door in the far wall, shut, and locked from inside. Zero is the middle of its sill, the wall is at x 0, the room at -x."""
    m = Model('Wedding_CoatDoor'); w = 44; t = (.80, .78, .70); g = hall.GREEN
    for y0, y1, z0, z1 in ((-w - 11, -w, 0, 219), (w, w + 11, 0, 219), (-w - 11, w + 11, 207, 219)): m.box((-7, y0, z0), (.5, y1, z1), 'Wood', bevel=.9, along=1 if y1 - y0 > 20 else 2)
    m.box((-9, -w - 14, 219), (.5, w + 14, 223.5), 'Wood', bevel=1.2, along=1); m.box((-1, -w, 0), (0, w, 207), 'Plain', DARK, 0); m.box((-8, -w, -.5), (.5, w, 1.2), 'Wood', (.7, .7, .7), .4, along=1)
    for y0, y1, z0, z1 in ((-w + .4, -w + 12, 1.6, 206), (w - 12, w - .4, 1.6, 206), (-w + 12, w - 12, 1.6, 24), (-w + 12, w - 12, 92, 106), (-w + 12, w - 12, 193, 206)): m.box((-5, y0, z0), (-1, y1, z1), 'Wood', (.85, .85, .85), .6, along=1 if y1 - y0 > 20 else 2)
    for z0, z1 in ((24, 92), (106, 193)): m.box((-3.4, -w + 12, z0), (-1.4, w - 12, z1), 'Bead', g, 0, shift=(0, 0))
    m.box((-5.6, -w + 3, 86), (-4.9, -w + 9, 112), 'Steel', BRASS, .3); m.at((-5.6, -w + 6, 100), (0, -90, 0)); m.lathe([[1.2, 0], [1.1, 2.4], [2.6, 3.4], [2.9, 4.8], [1.9, 6.2], [.1, 6.6]], 'Steel', BRASS, seg=16); m.at(); m.box((-5.75, -w + 5.4, 90), (-5.5, -w + 6.6, 93), 'Plain', DARK, 0)
    [m.tube([(-5.6, w - .4, z), (-5.6, w - .4, z + 9)], .8, 'Steel', BRASS, seg=8) for z in (22, 100, 180)]; m.box((-2, -26, 229), (0, 26, 247), 'Wood', bevel=.6, along=1); back(m, -2.3, 0, 230.4, 48, 15.4, 'coats')
    m = Model('Wedding_Hooks'); hall.hung(); put(m, 'Hall_Rail')      # twelve hooks and not one coat. The tickets hang there
    for i in (1, 4, 6): m.at((-90 + 30 * i, -10.4, -4), (4, 8 * (i - 3), 0)); m.box((-3, 0, -6), (3, .1, 0), 'Plain', BLUSH, 0); WP(m, [(2.9, -.1, -5.9), (-2.9, -.1, -5.9), (-2.9, -.1, -.1), (2.9, -.1, -.1)], 'ticket'); m.at()
def presents():
    m = Model('Wedding_Presents'); r = np.random.default_rng(21)
    def box(x, y, z, a, b, h, yaw, k, rib):
        m.at((x, y, z), (0, 0, yaw)); u0, v0, u1, v1 = SPOT['wrap' + k]; m.box((-a + .2, -b + .2, 0), (a - .2, b - .2, h - .2), 'Plain', WHITE, 0)
        Q = [((-a, -b, 0), (a, -b, 0), (a, -b, h), (-a, -b, h)), ((a, -b, 0), (a, b, 0), (a, b, h), (a, -b, h)), ((a, b, 0), (-a, b, 0), (-a, b, h), (a, b, h)), ((-a, b, 0), (-a, -b, 0), (-a, -b, h), (-a, b, h)), ((-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h))]
        for q in Q: p = math.dist(q[0], q[1]) / 60; s = math.dist(q[0], q[3]) / 60; m.card(q, 'Wedding', (u0, v0, u0 + (u1 - u0) * min(1, p), v0 + (v1 - v0) * min(1, s)))
        for e in ((-a - .25, -1.6, -.0, a + .25, 1.6), (-1.6, -b - .25, 0, 1.6, b + .25)): m.box((e[0], e[1], 0), (e[3], e[4], h + .25), 'Wool', rib, 0)
        for i in range(6): t = i * 1.047; m.sheet(lambda u, v: ((1 + 6.4 * math.sin(math.pi * u)) * math.cos(t) + (v - .5) * 2.4 * math.sin(t), (1 + 6.4 * math.sin(math.pi * u)) * math.sin(t) - (v - .5) * 2.4 * math.cos(t), h + .4 + 4.6 * math.sin(math.pi * u * .5) * (1 - .35 * u)), 8, 1, 'Wool', rib, size=(16, 2.4))
        m.at()
    for q in ((-58, 6, 0, 17, 22, 21, 8, 'A', (.80, .77, .70)), (-20, -8, 0, 14, 17, 14, -12, 'B', (.62, .26, .28)), (-56, 4, 21, 11, 14, 11, 26, 'C', (.30, .38, .40)), (-22, -8, 14, 9, 9, 13, 20, 'A', (.80, .77, .70)), (14, 10, 0, 12, 15, 9, 4, 'C', (.62, .26, .28))): box(*q)
    m.at((56, -6, 0), (0, 0, 90)); m.box((-16, -23, 0), (16, 23, .7), 'Plain', (.60, .56, .50), .2); [m.box((-15, s * .4, .7), (15, s * 22, 2.4), 'Plain', WHITE, .6) for s in (-1, 1)]; flat(m, 0, 0, 2.52, 43, 29, 'guests'); m.tube([(-6, 12, 3.1), (8, 17, 3.1)], .45, 'Chrome', BRASS, seg=6); m.at()       # read by who stands before it, looking to the wall
    e = Model('Wedding_Easel'); [e.tube([(0, y * .3, 158), (0, y, .6)], 1.2, 'Pine', (.8, .62, .42), seg=7) for y in (-27, 27)]; e.tube([(1, 0, 150), (38, 0, .6)], 1.1, 'Pine', (.8, .62, .42), seg=7); e.box((-5, -34, 62), (2, 34, 65), 'Pine', (.8, .62, .42), .5, along=1); e.at((-3.4, 0, 65), (0, 4, 0)); e.box((-1, -29, 0), (1, 29, 77), 'Wood', bevel=.6, along=2); back(e, -1.2, 0, 1.5, 54.6, 74, 'chart'); e.at()
def wet(m, x, y, a, b, seed, fl):
    """Melted snow on the boards: a few pools that run along the boards, hardly darker than they are, with a skin that shines."""
    r = random.Random(seed)
    for k in range(5):
        k_ = [r.uniform(0, 6.3) for _ in range(4)]; q = (1, .5, .36, .24, .16)[k]; cx, cy = (x, y) if k == 0 else (x + a * r.uniform(-1.5, 1.5), y + b * r.choice((-1, 1)) * r.uniform(.9, 1.5)); n = 34
        o = [(q * a * math.cos(t) * (1 + .22 * math.sin(3 * t + k_[0]) + .15 * math.sin(5 * t + k_[1]) + .07 * math.sin(11 * t + k_[2])), .7 * q * b * math.sin(t) * (1 + .25 * math.sin(2 * t + k_[3]) + .15 * math.sin(7 * t + k_[0]))) for t in np.linspace(0, 6.2832, n + 1)[:-1]]
        for f, z, mat, c in ((1, .14 + .012 * k, 'Planks', (.70, .70, .72)), (.90, .20 + .012 * k, 'Planks', (.52, .52, .54)), (.86, .27 + .012 * k, 'Glass', (1, 1, 1))): m.add([(cx, cy, z)] + [(cx + p * f, cy + v * f, z) for p, v in o], [[0, i + 1, (i + 1) % n + 1] for i in range(n)], mat, c, shift=fl)
def underfoot():
    """What was thrown and what the snow did with it: wet boards, slush, confetti trodden flat, the marks of dancing on one spot."""
    m = Model('Wedding_Wet'); r = np.random.default_rng(31); fl = (12 / 160, 340 / 160 % 1)
    for i, (x, y, a, b) in enumerate(((255, -40, 60, 40), (352, -120, 44, 26), (420, 20, 34, 20), (560, -140, 62, 34), (690, -90, 40, 24), (330, 90, 30, 18), (770, -190, 34, 20))): wet(m, x, y, a, b, i + 3, fl)
    for x, y, w, k, q in ((180, -20, 220, 'dirtA', 10), (330, -60, 220, 'dirtB', 70), (620, -110, 330, 'dirtC', 0), (500, -150, 220, 'dirtB', 200), (610, -90, 240, 'dirtA', 120), (780, -150, 200, 'dirtA', 40), (800, 40, 200, 'dirtA', 300), (1010, 240, 150, 'dirtA', 130), (430, -200, 200, 'dirtA', 250)): flat(m, x, y, .34 + .01 * (x % 7), w, w, k, q if k == 'dirtC' else q % 24 - 12)
    s = Model('Wedding_Slush'); ph = r.uniform(0, 6.3, 6)       # the snow has crept on, past what the hall's own drift covers, and it is trodden grey
    for i, (x, y, a, b, h) in enumerate(((236, 86, 44, 22, 2.6), (262, -140, 52, 20, 2.8), (176, -122, 52, 34, 6), (176, 122, 40, 30, 5), (150, -150, 40, 26, 5))): s.sheet(lambda u, v: (lambda q, t: (x + a * q * math.cos(t) * (1 + .2 * math.sin(3 * t + ph[i % 6]) + .13 * math.sin(7 * t + i) + .07 * math.sin(13 * t)), y + b * q * math.sin(t) * (1 + .12 * math.sin(4 * t + ph[i % 6])), -.5 + h * (1 - q * q) * (.7 + .3 * math.sin(.15 * x * q + 5 * t) * math.sin(9 * q + 2 * t)) + .5 * math.sin(11 * t + 6 * q) * q * (1 - q)))(v, 6.2832 * u), 36, 8, 'Snow', (.66, .69, .72), size=(2 * a, 2 * b))
    c = Model('Wedding_Confetti'); K = [(.80, .78, .72), (.70, .26, .30), (.78, .52, .50), (.24, .38, .48), (.74, .54, .20)]; V = {k: [] for k in range(5)}
    for i in range(1500):
        q = r.random(); x, y = (r.normal(610, 90), r.normal(-110, 62)) if q < .5 else (r.uniform(20, 420), r.normal(-15, 52)) if q < .85 else (r.uniform(300, 900), r.uniform(-280, 320)); x = min(max(x, 12), 915); a, w, l = r.uniform(0, 6.28), r.uniform(.5, .9), r.uniform(.6, 1.6); z = .62 + r.uniform(0, .3) + (4.2 * max(0, 1 - x / 215) * r.random() if x < 215 else 0); u = (math.cos(a) * l, math.sin(a) * l); t = (-math.sin(a) * w, math.cos(a) * w); f = r.uniform(-.25, .5)
        V[int(r.integers(5))] += [(x - u[0] - t[0], y - u[1] - t[1], z), (x + u[0] - t[0], y + u[1] - t[1], z + max(0, f)), (x + u[0] + t[0], y + u[1] + t[1], z + max(0, f)), (x - u[0] + t[0], y - u[1] + t[1], z + .1)]
    for k, P_ in V.items(): c.add(P_, [[i, i + 1, i + 2, i + 3] for i in range(0, len(P_), 4)], 'Plain', K[k])
    n = Model('Wedding_Napkin'); n.sheet(lambda u, v: (18 * u + 3 * math.sin(5 * v), 19 * v + 3 * math.sin(4 * u), .5 + 3.4 * abs(math.sin(5 * u + 3 * v)) * abs(math.sin(4 * v - 2 * u)) * math.sin(math.pi * min(1, max(0, u))) + .8 * math.sin(3 * v) ** 2), 14, 14, 'Wool', (.72, .46, .44), size=(20, 20))
def lamps():
    m = Model('Wedding_Lamp'); hall.lamp_(); put(m, 'Hall_Lamp', None, {'Opal': ('Enamel', (.72, .72, .70))})      # the hall's own lamps are dead

def build():
    hall.shell(); hall.front(); hall.leaf('Hall_Door', 1); hall.leaf('Hall_DoorL', -1); hall.panes(); hall.blown(); hall.stove(); lamps(); folding_table(); folding_chair(); tablecloth(); setting(); cake(); flowers(); strings(); garlands(); band(); coatroom(); presents(); underfoot()
    for n in ('Shell', 'Front', 'Glass', 'Frost', 'Blown'): place('Hall_' + n)
    for n in ('Stage', 'Banner', 'Wet', 'Slush', 'Confetti'): place('Wedding_' + n)
    place('Hall_Door', (-20, 82, 0), 0, 'door_right'); place('Hall_DoorL', (-20, -82, 0), 0, 'door_left'); place('Hall_Stove', (1046, -262, 0), 0, 'stove'); place('Hall_Scuttle', (992, -306, 0), 40)
    for i, (x, y) in enumerate(hall.LAMPS): place('Wedding_Lamp', (x, y, 238), 0, 'lamp%d' % (i + 1))
    for i in range(3): place('Wedding_FoldingTable', (T0 + 92 + 183.4 * i, TY, 0))
    cx = T0 + 275; place('Wedding_Cloth', (cx, TY, 0)); place('Wedding_Rime', (cx, TY, 0)); place('Wedding_FoldingTable', (700, -292, 0), 1.5); place('Wedding_Presents', (700, -292, 74), 0); place('Wedding_Easel', (846, -300, 0), 62)
    r = random.Random(4); z = 75.42; cards = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]; r.shuffle(cards); k = 0
    for i in range(7):
        x = T0 + 66 + 70 * i
        for s in (-1, 1):
            y = TY + s * 38.4; yaw = -90 * s + r.uniform(-2, 2); x_ = x + (12 if s > 0 else 0) + r.uniform(-2, 2); place('Wedding_Setting' + 'R' * (i < 4) + 'ABACABB'[(i + (s > 0) * 3) % 7], (x_, y, z), yaw); place('Wedding_Card%d' % cards[k], (x_, y, z), yaw + r.uniform(-3, 3)); k += 1
            out = (4, 30, 8, 44, 12, 26, 6)[(i * 3 + (s > 0) * 2) % 7]; a = -90 * s + r.uniform(-9, 9) + (out > 25) * r.choice((-24, 28)); cy = TY + s * (38 + 27 + out); name = 'Wedding_Chair' if (i * 2 + s) % 5 == 0 else 'Wedding_SashChair'
            if (i, s) == (2, -1): place('Wedding_ChairFallen', (x_ + 6, TY - 104, 0), 24, 'chair_fallen')
            else:
                at = (x_ + r.uniform(-4, 4), min(cy, W - 34), 0); place(name, at, a, 'chair%d' % k)
                if i == 0: place('Wedding_ChairSnow', at, a)
    place('Wedding_SettingRB', (T0 - .5, TY, z)); place('Wedding_Card14', (T0 - .5, TY, z), 0, 'card_you'); place('Wedding_SashChair', (T0 - 50, TY - 3, 0), -13, 'chair_you'); place('Wedding_ChairSnow', (T0 - 50, TY - 3, 0), -13)      # yours
    place('Wedding_Cake', (T0 + 190, TY, z), 0, 'cake'); place('Wedding_Slice', (T0 + 106, TY + 1, z), 8, 'cake_slice'); place('Wedding_Flowers', (T0 + 44, TY + 2, z)); place('Wedding_Flowers', (T0 + 330, TY, z), 130); place('Wedding_Flowers', (T0 + 470, TY + 3, z), 250)
    for i, x in enumerate((300, 470, 640, 800, 970)): place('Wedding_String' + 'ABABA'[i], (x + 10, 0, 316), 180 * (i % 2), 'bulbs%d' % (i + 1))
    for i, (x, n) in enumerate(((484, 'B'), (300, 'A'), (640, 'B'), (800, 'A'))): place('Wedding_Garland' + n, (x - 10, 0, 316), 180 * (i % 2))
    place('Wedding_GarlandLoose', (470 - 10, -170, 316), 0, 'garland_loose'); place('Wedding_StringS', (SX - 3, (SY[0] + SY[1]) / 2, STAGE_Z - 3), 0, 'bulbs_stage')
    place('Wedding_Drums', (1000, -118, STAGE_Z), 0, 'drums'); place('Wedding_Bass', (1062, 6, STAGE_Z), -4, 'bass'); place('Wedding_Mic', (944, -20, STAGE_Z), 0, 'mic'); place('Wedding_Guitar', (958, 40, STAGE_Z), 74); place('Wedding_Amp', (1070, 60, STAGE_Z), -8); place('Wedding_Chair', (1006, 32, STAGE_Z), 186); place('Wedding_Accordion', (1008, 32, STAGE_Z + 45), 8); place('Wedding_MusicStand', (962, 2, STAGE_Z), 6); place('Wedding_Battery', (950, 112, 0), 20)
    place('Wedding_CoatDoor', (L, 250, 0), 0, 'coat_door'); place('Wedding_Hooks', (680, W, 178)); place('Wedding_Bouquet', (1046, 236, 0), 150, 'bouquet'); place('Wedding_Shoe', (1008, 276, 0), 70, 'shoe')
    for i, (x, y, a) in enumerate(((596, -190, 20), (742, 20, 130), (468, 250, 70))): place('Wedding_Napkin', (x, y, .3), a)
    for i in range(3): place('Wedding_ChairFolded', (2.8 + 5.5 * i, -262 + 4 * i, 0), i)

# ---------------------------------------------------------------- light
WARM, ROSY, COLD = (1, .69, .40), (1, .54, .38), (.42, .60, 1)
GAME_LIGHTS = [light((-420, 30, 330), 420, 1500, COLD, .9, True, to=(240, -20, 0), cone=34), light((590, 60, 262), 14, 900, WARM, .3, True), light((860, -80, 236), 13, 620, ROSY, .4, True),
               light((330, -70, 186), 6, 380, (.90, .92, 1), .05), light((160, -20, 215), 6.5, 380, (.70, .80, 1), .05), light((690, -170, 230), 6.5, 440, WARM, .1), light((1010, 240, 205), 7, 360, WARM, .1), light((420, 120, 200), 15, 400, (.60, .76, 1), .05), light((-150, 0, 215), 9, 420, COLD, .3)]
STAGE = {'on': True, 'origin': [0, 750000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-820, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [232, 6],
         'spots': [{'at': p} for p in ([250, -164], [146, 20], [320, -13], [66, -20], [84, -92], [130, -230], [120, 130], [44, 90])],
         'shots': [{'from': [24, 236, 160], 'look': [860, -66, 172], 'fov': 68}, {'from': [470, 22, 134], 'look': [574, 158, 100], 'fov': 62}, {'from': [474, -196, 150], 'look': [120, 20, 150], 'fov': 60}, {'from': [884, 292, 162], 'look': [250, -40, 140], 'fov': 62}],
         'trees': {'seed': 75, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1272, 2014, 1272]], 'clear': []}, 'dry': [[-14, -354, -20, 1114, 354, 345]], 'sound': {'wind': .5}}
EXTRA = [((470, -36), 176, None)]
SHOTS = {'near_cake': ((520, 70, 126), (578, 150, 104), 54, .3), 'near_you': ((330, 90, 140), (412, 150, 78), 56, .3), 'near_stage': ((800, 10, 150), (1040, -60, 80), 74, .5), 'near_door': ((900, 200, 150), (1070, 250, 66), 74, .7), 'near_gifts': ((640, -150, 146), (730, -300, 84), 70, .7), 'near_table': ((560, -330, 60), (700, -292, 50), 80, 1.4), 'near_floor': ((500, -20, 120), (620, -120, 0), 70, .5), 'near_ceil': ((200, 100, 150), (700, 0, 300), 80, .5), 'near_out': ((420, 0, 150), (0, 0, 130), 70, .5), 'near_chair': ((420, -10, 110), (500, 80, 40), 66, .7), 'back': ((1080, -190, 190), (300, 60, 80), 84, .6)}
run(globals())
