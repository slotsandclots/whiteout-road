"""The roof of 212 Alder Street, ten stories over Carrow, under the open sky. x 0 (the door of the stair hut) to 1200 (the parapet to the street), y -450 to 450; behind the hut
the roof goes on to x -330. Centimetres; z 0 is the roof under the snow, people walk in paths on about 1. python roof.py look cam0,cam1   pictures into <work>/out/roof_<picture>.jpg
Two poles stand ready for the painted sheet (SM_Roof_Sheet, 240 x 180, on a rope between them, z 70 to 250); it is made elsewhere, and so are the city, the lit window and the rain barrels: Roof_Sheet, Roof_City and Roof_Barrels are
stand-ins for the pictures, build() places them only when STANDINS is set."""
from stopkit import *
import lobby
from lobby import onback, onfront, onside, lying, turn, stood, inside, shade, cloth, crate, ring, PRINTS, CP
from farmhouse import lantern
from lobby_signs import SPOT
NAME, EVENTS = 'roof', []
L, W, B0 = 1200, 450, -330
OUT = (B0 - 30, -W - 30, L + 30, W + 30)
HUT = (-300, -120, 0, 120)       # the stair hut; its door is in the face at x 0
DOOR = (-46, 46, 8, 212)
PX, PY = 1040, (50, 330)         # the two poles: 280 apart, their tops at 260
GLOWS = {'RoofFlame': ((1.0, .62, .24), 40.0), 'RoofWindow': ((1.0, .62, .25), 9.0)}
BRICK, TAR, IRON, ZINC, DARK, STONE = (.50, .27, .20), (.13, .13, .14), (.085, .085, .088), (.52, .54, .55), (.022, .022, .024), (.80, .78, .72)
STANDINS = False
BARRELS = [(330, -372), (424, -376), (518, -371), (612, -375)]       # four barrels, 62 across, along the parapet

# ---------------------------------------------------------------- the snow and the ways through it
WAYS = [([(4, 0), (90, 2), (200, -20), (340, -10), (520, 40), (700, 120), (860, 170), (985, 190)], 27), ([(985, 190), (1000, 60), (1010, -40)], 24), ([(985, 190), (1000, 320), (1004, 400)], 24), ([(200, -20), (270, -160), (350, -290), (470, -312), (640, -308)], 25), ([(520, 40), (760, -80), (960, -190), (1140, -262)], 21), ([(1140, -262), (1150, -200), (1152, -140)], 24), ([(130, -10), (250, 0), (350, 10), (400, 16)], 160)]
_W = [(np.array(curve(p, 8)), w) for p, w in WAYS]
def off(x, y):      # how far a place is from the nearest way, in half widths; where two ways meet the corner between them is round
    s = 0.
    for P_, w in _W:
        a, b = P_[:-1], P_[1:]; d = b - a; t = np.clip(((x - a[:, 0]) * d[:, 0] + (y - a[:, 1]) * d[:, 1]) / (d ** 2).sum(1), 0, 1); s += math.exp(-min(60, np.hypot(a[:, 0] + t * d[:, 0] - x, a[:, 1] + t * d[:, 1] - y).min() / w / .12))
    return min(9., -.12 * math.log(s + 1e-30))
SOLID = []          # (x, y, r, melt): the snow lies up against these; melt: warm air keeps it down to this height round them
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, t)))
def swept(x, y): return math.hypot(max(0, x - 88, -40 - x), max(0, abs(y + 2) - 52))      # before the door, so that it can turn
def deep(x, y):
    """How high the snow lies."""
    h = 21 + 4.5 * math.sin(x * .011 + 1.3) * math.sin(y * .013 + .4) + 2.0 * math.sin(x * .031 + y * .017) + .5 * math.sin(x * .083 - y * .06)
    h += 30 * math.exp(-(L - x) / 62) + 20 * math.exp(-(W - y) / 50) + 13 * math.exp(-(y + W) / 46) + 12 * math.exp(-(x - B0) / 50)      # drifts along the parapet
    if -30 < x < 190: h += 13 * math.exp(-max(0, x) / 60) * math.exp(-((abs(y) - 96) / 44) ** 2)
    for a, b, r_, melt in SOLID:
        d = max(0, math.hypot(x - a, y - b) - r_)
        if d < 130:
            h += 9 * math.exp(-d / 24) * (1 + .5 * (x - a) / (d + r_ + 9))
            if melt: g = math.exp(-(d / 13) ** 2); h = h * (1 - g) + melt * g
    k = off(x, y); wob = .07 * math.sin(x * .045 + y * .03) + .035 * math.sin(x * .10 - y * .085); t = ease((k - .66 + wob) / .78); low = 1.1 + .7 * math.sin(x * .11 + 2 * math.sin(y * .07)) * math.sin(y * .13 + x * .03) + .25 * math.sin(x * .24) * math.sin(y * .21)      # trodden, not flat
    s = ease(swept(x, y) / 26); return low + (h - low) * t * s + 2.6 * math.exp(-((k - 1.50) / .26) ** 2) * (.6 + .4 * math.sin(x * .07 - y * .05)) * s
def snow():
    """One skin in squares of 12, near the ways, the door and whatever stands in it in squares of 4. A square that touches finer ones takes their points along, so there are no cracks."""
    m = Model('Roof_Snow'); X = np.r_[B0, np.arange(-324, L + 1, 12.)]; Y = np.arange(-W, W + 1, 12.); nx, ny = len(X) - 1, len(Y) - 1
    out = lambda i, j: not (0 <= i < nx and 0 <= j < ny) or (X[i] >= HUT[0] + 11 and X[i + 1] <= 0 and Y[j] >= -115 and Y[j + 1] <= 115)
    def near(x, y):
        d = min(abs(np.hypot(np.clip(((x - A[:-1, 0]) * (e := A[1:] - A[:-1])[:, 0] + (y - A[:-1, 1]) * e[:, 1]) / (e ** 2).sum(1), 0, 1) * e[:, 0] + A[:-1, 0] - x, np.clip(((x - A[:-1, 0]) * e[:, 0] + (y - A[:-1, 1]) * e[:, 1]) / (e ** 2).sum(1), 0, 1) * e[:, 1] + A[:-1, 1] - y).min() - (w if w > 60 else 0)) for A, w in _W)
        return d < 58 or swept(x, y) < 34 or any(math.hypot(x - a, y - b) - r_ < 26 for a, b, r_, _ in SOLID)
    fine = {(i, j): X[i + 1] - X[i] > 11 and near((X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2) for i in range(nx) for j in range(ny)}; V, at = [], {}
    def p(x, y):
        k = (round(x, 2), round(y, 2))
        if k not in at: at[k] = len(V); V.append((x, y, deep(x, y)))
        return at[k]
    F = []
    for i in range(nx):
        for j in range(ny):
            if out(i, j): continue
            x0, x1, y0, y1 = X[i], X[i + 1], Y[j], Y[j + 1]
            if fine[i, j]: F += [[p(x0 + 4 * a, y0 + 4 * b), p(x0 + 4 * a + 4, y0 + 4 * b), p(x0 + 4 * a + 4, y0 + 4 * b + 4), p(x0 + 4 * a, y0 + 4 * b + 4)] for a in range(3) for b in range(3)]; continue
            C = [(x0, y0, x1, y0, (i, j - 1)), (x1, y0, x1, y1, (i + 1, j)), (x1, y1, x0, y1, (i, j + 1)), (x0, y1, x0, y0, (i - 1, j))]; E = [p(a + (c - a) * q, b + (d - b) * q) for a, b, c, d, n in C for q in ((0, 1 / 3, 2 / 3) if fine.get(n) else (0,))]
            if len(E) == 4: F.append(E)
            else: c = p((x0 + x1) / 2, (y0 + y1) / 2); F += [[c, E[q], E[(q + 1) % len(E)]] for q in range(len(E))]
    m.add(V, F, 'Snow', (.96, .98, 1), uv=[[(V[k][0] / 200, V[k][1] / 200) for k in f] for f in F], smooth=True)
    P_ = Model('Roof_Prints'); r = random.Random(4)       # boots, pressed into the hard snow of the ways, each with its own rim
    for A, w in _W:
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(A, axis=0).T))]
        for lane in (0, 1):
            k = 0
            for q in np.arange(14 + 20 * lane, s[-1] - 8, 33 if lane == 0 else 41):
                x, y = np.interp(q, s, A[:, 0]), np.interp(q, s, A[:, 1]); x2, y2 = np.interp(q + 5, s, A[:, 0]), np.interp(q + 5, s, A[:, 1]); a = math.atan2(y2 - y, x2 - x) + r.gauss(0, .14) + (math.pi if lane else 0); e = 1 if k % 2 else -1; k += 1; o = e * 8 + r.gauss(0, 4); cx, cy = x - o * math.sin(a), y + o * math.cos(a)
                if math.hypot(cx - 4, cy) < 30 or w > 60: continue
                ca, sa = math.cos(a), math.sin(a); N = 16; O = [(14.5 * math.cos(t) + (1 if math.cos(t) > 0 else 0), (5.0 + .8 * math.cos(t - .5)) * math.sin(t) * (1 - .22 * math.exp(-((math.cos(t) + .2) / .3) ** 2))) for t in np.linspace(0, 6.2832, N + 1)[:-1]]
                L_ = lambda k_, z: [(lambda X, Y: (X, Y, deep(X, Y) + z))(cx + k_ * (u * ca - v * sa), cy + k_ * (u * sa + v * ca)) for u, v in O]; V = L_(1.32, -.35) + L_(1.13, .75) + L_(.98, .30) + L_(.90, .12) + [(cx, cy, deep(cx, cy) + .10)]
                P_.add(V, [[j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i] for j in range(3) for i in range(N)], 'Snow', (.88, .92, .97), uv=[[(V[z][0] / 200, V[z][1] / 200) for z in (j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i)] for j in range(3) for i in range(N)], smooth=True); P_.add(V, [[3 * N + i, 3 * N + (i + 1) % N, 4 * N] for i in range(N)], 'Snow', (.70, .76, .84), smooth=True)

# ---------------------------------------------------------------- what is built
def parapet():
    """90 high, 30 thick, brick with a coping of stone, tar turned up on its inside. The snow on it has slid off in two places."""
    m = Model('Roof_Parapet'); r = random.Random(3); s = Model('Roof_ParapetSnow')
    def run(ax, at, sg, lo, hi):      # its inside is at `at`, it goes outwards by sg
        P_ = lambda a, b, d0, d1, z0, z1, *k, **kk: m.box((at + sg * d0, a, z0) if ax == 0 else (a, at + sg * d0, z0), (at + sg * d1, b, z1) if ax == 0 else (b, at + sg * d1, z1), *k, **kk)
        P_(lo, hi, 0, 30, -60, 80, 'Brick', BRICK, 0, shift=(0, 0)); n = round((hi - lo) / 96); w = (hi - lo) / n
        P_(lo, hi, -1, .3, 0, 44, 'Concrete', TAR, .4); P_(lo, hi, -1.8, .3, 43, 46, 'Steel', ZINC, .3)
        for i in range(n): e = r.uniform(-.5, .5); P_(lo + w * i + .4, lo + w * (i + 1) - .4, -4 + e, 34 + e, 80, 89.6 + .4 * r.random(), 'Concrete', tuple(c * r.uniform(.9, 1.15) for c in (1.25, 1.2, 1.08)), 1.3)
        N = int((hi - lo) / 14); ph = r.uniform(0, 6)
        def cap(u, v): q = lo + (hi - lo) * u; t = v * math.pi; h = 13 + 3.2 * math.sin(q * .017 + ph) + 1.4 * math.sin(q * .06 + 2 * ph); hole = min(1, max(0, (abs(((q + 170 * ph) % 640) - 320) - 26) / 22)); h *= hole * hole * (3 - 2 * hole); d = 15 - (17.6 + 1.2 * math.sin(q * .04 + ph)) * math.cos(t) * (.94 + .06 * hole); z = 89 + (h + .8) * max(0, math.sin(t)) ** .55 - .3 * (1 - math.sin(t)); return (at + sg * d, q, z) if ax == 0 else (q, at + sg * d, z)
        s.sheet(cap, N, 9, 'Snow', (.96, .98, 1), size=(hi - lo, 46))
    run(0, L, 1, -W - 30, W + 30); run(1, W, 1, B0 - 30, L); run(1, -W, -1, B0 - 30, L); run(0, B0, -1, -W, W)
def hut():
    """The end of the stairs: brick, an iron door, a roof of tar, a dead lamp over the door and a gutter that leads the melt to the barrels."""
    m = Model('Roof_Hut'); x0, y0, x1, y1 = HUT; HH = 262
    wall(m, 0, -16, 0, y0, y1, HH, [(*DOOR[:2], -10, DOOR[3])], 'Brick', BRICK, bottom=-10); wall(m, 0, x0, x0 + 16, y0, y1, HH, [], 'Brick', BRICK, bottom=-10); [wall(m, 1, a, b, x0 + 16, -16, HH, [], 'Brick', BRICK, bottom=-10) for a, b in ((y0, y0 + 16), (y1 - 16, y1))]
    m.box((x0 - 9, y0 - 9, HH), (x1 + 9, y1 + 9, HH + 9), 'Concrete', (1.15, 1.1, 1.0), 1.4); m.box((x0 - 10, y0 - 10, HH + 7), (x1 + 10, y1 + 10, HH + 11), 'Steel', ZINC, .5); m.box((0, DOOR[0] - 14, DOOR[3]), (2.4, DOOR[1] + 14, DOOR[3] + 22), 'Concrete', (1.2, 1.15, 1.05), .8); m.box((-18, DOOR[0] - 4, -2), (13, DOOR[1] + 4, 7.4), 'Concrete', (1.0, .97, .9), 1.0)
    for a, b, c, d in ((DOOR[0] - 1, DOOR[0] + 4, 7, DOOR[3]), (DOOR[1] - 4, DOOR[1] + 1, 7, DOOR[3]), (DOOR[0], DOOR[1], DOOR[3] - 4, DOOR[3] + 1)): m.box((-13, a, c), (-2, b, d), 'Enamel', (.10, .13, .12), .4)
    # inside: a landing and stairs down into the amber of the house
    C = (.86, .72, .48); m.box((-120, y0 + 16, -6), (-16, y1 - 16, 6), 'Concrete', (.7, .66, .6), .4); [m.box((-120 - 27 * (i + 1), y0 + 16, 6 - 17 * (i + 1) - 6), (-120 - 27 * i, y1 - 16, 6 - 17 * (i + 1)), 'Concrete', (.7, .66, .6), .4) for i in range(6)]
    for a, b in (((x0 + 16, y0 + 15.6, -120), (-16, y0 + 17, HH)), ((x0 + 16, y1 - 17, -120), (-16, y1 - 15.6, HH)), ((x0 + 15.6, y0 + 16, -120), (x0 + 17, y1 - 16, HH)), ((-17, y0 + 16, DOOR[3] + 1), (-15.6, y1 - 16, HH)), ((-17, y0 + 16, 0), (-15.6, DOOR[0] - 1, HH)), ((-17, DOOR[1] + 1, 0), (-15.6, y1 - 16, HH)), ((x0 + 16, y0 + 16, HH - 6), (-16, y1 - 16, HH - 4))): m.box(a, b, 'Wallcoat', C, 0)
    m.tube([(-30, y0 + 24, 94), (-120, y0 + 24, 94), (x0 + 20, y0 + 24, -4)], 2, 'Enamel', (.10, .13, .12), seg=8); [m.tube([(x, y0 + 24, 6), (x, y0 + 24, 94)], 1.1, 'Enamel', (.10, .13, .12), seg=7) for x in range(-118, -20, 22)]
    m.box((0, 62, 220), (7, 78, 232), 'Enamel', (.12, .14, .13), .8); m.at((8, 70, 219), (0, 24, 0)); m.lathe([[3, 4], [9, 0], [9.4, -5], [8.8, -5], [8.2, -.6], [2.4, 3]], 'Enamel', (.12, .16, .14), seg=22, cap=False); m.ball((0, 0, -2), 4.4, 'Enamel', (.6, .6, .56), seg=14, rings=9); m.at()      # the lamp, dead
    # gutter and pipe on the side of the barrels: the pipe ends over the first of them
    G = tuple(.8 * c for c in ZINC); yg = y0 - 14; m.extrude([(yg + 5 + 5.6 * math.cos(a), HH + 2 + 5.6 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 9)] + [(yg + 5 + 4.8 * math.cos(a), HH + 2 + 4.8 * math.sin(a)) for a in np.linspace(2 * math.pi, math.pi, 9)], 0, x0, x1 + 8, 'Steel', G)
    m.tube([(-8, yg + 5, HH - 4)] + curve([(-8, yg + 5, HH - 12), (-8, yg + 9, HH - 22), (-8, y0 - 5, HH - 32)], 4) + [(-8, y0 - 5, 40)] + curve([(-8, y0 - 5, 26), (-6, y0 - 9, 17), (-2, y0 - 22, 12)], 4), 3.6, 'Steel', G, seg=12); [m.box((-12.6, y0 - 9.6, z), (-3.4, y0, z + 2.4), 'Steel', tuple(.7 * c for c in ZINC), .3) for z in (70, 190)]
    s = Model('Roof_HutSnow'); X0, X1, Y0, Y1 = x0 - 12, x1 + 12, y0 - 12, y1 + 12
    def top(u, v): a, b = 2 * u - 1, 2 * v - 1; e = max(0, (1 - abs(a) ** 12) * (1 - abs(b) ** 10)) ** .5; return (X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * v, HH + 10.4 + e * (19 + 4 * math.sin(3 * a + 1) * math.sin(2 * b + 2) + 1.4 * math.sin(9 * a + 5 * b)))
    s.sheet(top, 34, 26, 'Snow', (.96, .98, 1), size=(X1 - X0, Y1 - Y0)); s.sheet(lambda u, v: (-22 + 33 * u, 14 + 38 * v, 7.0 + 2.4 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** .8 * (.45 + .75 * v)), 14, 14, 'Snow', (.96, .98, 1), size=(33, 38)); s.sheet(lambda u, v: (.2 + 9 * v * (v < .99), 60 + 20 * u, 232 + 5.5 * math.sin(math.pi * min(1, max(0, u))) ** .5 * (1 - v) ** .5), 8, 5, 'Snow', size=(20, 9))
    d = Model('Roof_Door'); g = (.12, .165, .15); w = 83.4; d.box((-2.4, 0, .4), (2.4, w, 196), 'Enamel', g, .6); [d.box((2.2, 6, z0), (3.2, w - 6, z1), 'Enamel', tuple(1.12 * c for c in g), .5) for z0, z1 in ((12, 92), (106, 186))]
    d.box((2.4, 8, 97), (6.4, w - 4, 102), 'Steel', ZINC, .8); d.tube([(7.6, 12, 99.6), (7.6, w - 8, 99.6)], 1.5, 'Steel', ZINC, seg=9); [d.box((2.4, y - 2, 97), (8.6, y + 2, 102.4), 'Steel', tuple(.7 * c for c in ZINC), .5) for y in (11, w - 7)] ; [d.tube([(2.6, -.2, z - 6), (2.6, -.2, z + 6)], 1.2, 'Steel', IRON, seg=8) for z in (24, 100, 176)]
    for x, f in ((-2.5, onback), (3.3, onfront)): f(d, x, w / 2, 150, 40, 21, 'roofdoor')
    d.at((-2.4, w - 8, 98), (0, -90, 0)); d.lathe([[3.2, 0], [3.2, .5], [1.2, .8], [1.2, 3.4], [2.7, 4.6], [2.7, 6.2], [.1, 6.8]], 'Steel', ZINC, seg=18); d.at(); shade(d, 0, lambda x, y, z: 1 - .3 * max(0, 1 - z / 30))
    c = Model('Roof_Chock'); c.box((-9.4, -9.4, 0), (9.4, 9.4, 19), 'Concrete', (.95, .92, .86), .8)

def lump(m, x, y, z, a, b, h, seed=0, n=20):
    """A cap of snow with a round edge that goes a little into what it lies on."""
    m.sheet(lambda u, v: (lambda t, q: (x + a * q * math.cos(t) * (1 + .05 * math.sin(3 * t + seed)), y + b * q * math.sin(t) * (1 + .05 * math.sin(2 * t + 2 * seed)), z - 1.2 + (h + 1.2) * max(0, 1 - q ** 3.4) ** .6 * (1 + .10 * math.sin(2 * t + 3 * q + seed))))(6.2832 * u, v), n, 7, 'Snow', (.96, .98, 1), size=(4 * a, a))
def vents():
    m = Model('Roof_VentA')      # a pipe of the drains, in lead
    m.tube([(0, 0, 0), (0, 0, 74)], 6, 'Steel', (.34, .35, .36), seg=16); m.lathe([[15, 0], [14, 4], [8, 9], [6.6, 13]], 'Steel', (.26, .27, .28), seg=20, cap=False); m.lathe([[6.6, 72], [6.8, 75], [5.4, 75], [5.2, 60], [.1, 60]], 'Steel', (.3, .31, .32), seg=16, cap=False)
    m = Model('Roof_VentB')      # a fan of the kitchens, a mushroom of zinc
    m.box((-31, -31, 0), (31, 31, 11), 'Concrete', TAR, 1.4); m.box((-33, -33, 10), (33, 33, 13), 'Steel', ZINC, .6); m.at((0, 0, -24)); m.lathe([[27, 39], [24.4, 40.4]], 'Steel', IRON, seg=28, cap=False); m.lathe([[24, 37], [24, 58]], 'Steel', ZINC, seg=28, cap=False); [m.box((23.6 * math.cos(a) - 1, 23.6 * math.sin(a) - 1, 38), (23.6 * math.cos(a) + 1, 23.6 * math.sin(a) + 1, 57), 'Steel', IRON, .1) for a in np.arange(12) * .5236]; m.lathe([[20, 52], [37, 54], [38, 56], [36, 63], [27, 72], [12, 78], [.1, 80]], 'Steel', ZINC, seg=32, cap=False); lump(m, 0, 0, 69, 31, 31, 20, 1, 28); m.at()
    m = Model('Roof_VentC')      # a hooded pipe turned from the wind
    m.box((-22, -22, 0), (22, 22, 12), 'Concrete', TAR, 1.2); m.tube([(0, 0, 10), (0, 0, 70)] + curve([(0, 0, 84), (4, 0, 97), (15, 0, 104), (28, 0, 100)], 4), 13, 'Steel', ZINC, seg=20); m.lathe([[13.6, 40], [14.2, 41], [13.6, 42]], 'Steel', ZINC, seg=20, cap=False); m.sheet(lambda u, v: (-7 + 26 * u, 14.5 * math.sin(3.1416 * (v - .5)) * (.75 + .25 * math.sin(3.1416 * u)), 98 + 20.5 * max(0, math.cos(3.1416 * (v - .5))) ** .7 * (.62 + .38 * math.sin(3.1416 * u)) - 6), 10, 10, 'Snow', (.96, .98, 1), size=(26, 30))
    m = Model('Roof_Chimney')    # brick, two clay pots, smokes no more... but one: somebody's stove
    m.box((-34, -58, -6), (34, 58, 168), 'Brick', BRICK, 0, shift=(0, 0)); m.box((-39, -63, 168), (39, 63, 177), 'Concrete', (1.15, 1.1, 1.0), 1.4); m.box((-36.4, -60.4, 158), (36.4, 60.4, 168), 'Brick', BRICK, .3)
    for y in (-27, 28): m.at((0, y, 177)); m.lathe([[14, 0], [15, 3], [12.4, 8], [11.6, 34], [13.4, 36], [13.6, 41], [10.6, 41], [10, 20], [.1, 20]], 'Plain', (.30, .125, .07), seg=22, cap=False); m.at()
    m.sheet(lambda u, v: (-40 + 80 * u, -64 + 128 * v, 176 + 9 * max(0, (1 - abs(2 * u - 1) ** 9) * (1 - abs(2 * v - 1) ** 9)) ** .5 * (1 + .2 * math.sin(7 * u + 5 * v)) * (1 - .9 * math.exp(-(((u - .5) * 80 / 19) ** 4 + ((v - .71) * 128 / 19) ** 4)))), 20, 28, 'Snow', (.96, .98, 1), size=(80, 128))
    m.box((-34.6, -10, 40), (-34, 14, 78), 'Steel', IRON, .2) 
def dish(m, x, y, z, r_, yaw, tilt, arm=True):
    """A television dish, grey, with a crust of snow in its lower half."""
    old = m.M; m.M = old @ turn(x, y, z, 0, 0, yaw) @ turn(0, 0, 0, 0, 90 - tilt, 0); D = .17 * r_; m.lathe([[.1, 0], [r_ * .35, D * .12], [r_ * .7, D * .5], [r_, D], [r_ + .7, D + .3], [r_ + .2, D - .6], [r_ * .7, D * .5 - .9], [r_ * .35, D * .12 - .9], [.1, -.9]], 'Enamel', (.42, .43, .43), seg=32, cap=False)
    m.sheet(lambda u, v: (lambda t, q: (q * math.cos(t), q * math.sin(t), D * (q / r_) ** 2 + .3 + 5.5 * (1 - v) ** .6 * min(1, 9 * u, 9 * (1 - u)) * v ** .5))(-1.05 + 2.1 * u, r_ * (.30 + .68 * v)), 14, 6, 'Snow', (.96, .98, 1), size=(r_ * 1.6, r_ * .7)); m.tube(curve([(r_ * .92, 0, D), (r_ * .8, 0, r_ * .55), (r_ * .3, 0, r_ * .92)], 4), 1.0, 'Steel', IRON, seg=7); m.box((r_ * .3 - 3, -2.4, r_ * .86), (r_ * .3 + 3, 2.4, r_ * 1.06), 'Plain', (.30, .30, .29), .8); m.lathe([[4, -2], [4, -9], [.1, -9]], 'Steel', IRON, seg=12, cap=False); m.M = old
def aerials():
    """Three ages of television on one mast, and dishes that all look at the same dead place in the sky."""
    m = Model('Roof_Aerial'); m.tube([(0, 0, 0), (0, 0, 330)], 2.3, 'Steel', (.32, .30, .28), seg=9)
    def yagi(z, yaw, n, l, w, bend=0):
        old = m.M; m.M = turn(0, 0, z, 0, bend, yaw); m.tube([(-l * .35, 0, 0), (l * .65, 0, 0)], .9, 'Steel', (.46, .46, .45), seg=6)
        for i in range(n): x = -l * .33 + l * .96 * i / (n - 1); q = w * (1 - .45 * i / (n - 1)); k = 14 * (i == 2) ; m.tube([(x, -q, .3 - (k if q else 0)), (x, 0, .3), (x, q, .3)], .45, 'Steel', (.46, .46, .45), seg=5)
        m.box((-3, -2, -3), (3, 2, 3), 'Steel', IRON, .4); m.M = old
    yagi(318, 24, 9, 170, 62); yagi(262, -50, 6, 110, 44, 9); m.tube([(0, 0, 226)] + [(26, 0, 226)], .7, 'Steel', (.46, .46, .45), seg=5); ring(m, (40, 0, 226), 14, .5, 'Steel', (.46, .46, .45), 24, 1)
    for a in (.4, 2.5, 4.6): m.tube([(0, 0, 214), (128 * math.cos(a), 128 * math.sin(a), 6)], .28, 'Steel', (.4, .4, .4), seg=5); m.box((128 * math.cos(a) - 9, 128 * math.sin(a) - 9, 0), (128 * math.cos(a) + 9, 128 * math.sin(a) + 9, 7), 'Concrete', (.9, .88, .82), .7)
    m.box((-22, -22, 0), (22, 22, 8), 'Concrete', (.9, .88, .82), .9); m.tube(curve([(2.4, 0, 316), (3.6, 1, 240), (2.8, 2, 160), (4, 0, 60), (14, 10, 22), (40, 40, 18)], 5), .5, 'Plain', DARK, seg=5)
    d = Model('Roof_DishA'); d.tube([(0, 0, 0), (0, 0, 92)], 2.6, 'Steel', ZINC, seg=9); d.box((-24, -24, 0), (24, 24, 5), 'Steel', IRON, .5); [d.box((x - 9, y - 19, 5), (x + 9, y + 19, 24), 'Concrete', (.9, .88, .82), .7) for x, y in ((-14, 0), (14, 1))]; dish(d, 5, 0, 92, 38, 0, 34)
    d = Model('Roof_DishB'); d.tube([(-14, 0, 0), (0, 0, 0), (0, 0, 36)], 2.0, 'Steel', ZINC, seg=8); d.box((-15.6, -7, -9), (-14, 7, 9), 'Steel', IRON, .3); dish(d, 4, 0, 38, 27, 0, 30)
def poles():
    """The two poles and everything the sheet needs. The left one is a scaffold pole in a barrel of cement, the right one two lengths of drain pipe lashed to a ladder.
    Zero is under the pole; the top, 260, has a pulley; the ropes are up and wait: the free ends are tied to a cleat, their snap hooks hang at 236 and 66, where the sheet has its corners."""
    for k, name in enumerate(('Roof_PoleA', 'Roof_PoleB')):
        m = Model(name); s = 1 if k == 0 else -1; Q = ZINC if k == 0 else (.30, .22, .18)       # s: the side of the sheet
        m.tube([(0, 0, 0), (0, 0, 256)], 3.0 if k == 0 else 4.2, 'Steel', Q, seg=14); m.ball((0, 0, 256.4), (3.6, 3.6, 3.6) if k == 0 else (5, 5, 3.6), 'Steel', Q, seg=14, rings=9)
        if k: m.tube([(0, 0, 118), (0, 0, 131)], 5.4, 'Steel', tuple(.8 * c for c in Q), seg=14); [m.tube([(4.6 * math.cos(a), 4.6 * math.sin(a), z + .5 * a) for a in np.linspace(0, 12.5, 40)], .7, 'Wool', (.44, .36, .22), seg=5) for z in (60, 176)]
        # the foot
        if k == 0: m.lathe([[27, 0], [28, 1], [28, 14], [28.8, 15], [28, 16], [28, 32], [28.8, 33], [28, 34], [28, 50], [28.8, 51], [27.6, 51.6], [27, 46], [.1, 46.6]], 'Enamel', (.09, .16, .24), seg=30, cap=False); m.lathe([[27, 46.2], [10, 46.8], [.1, 47]], 'Concrete', (.8, .78, .74), seg=24, cap=False)
        else:
            for a in (0, 1.571): m.M = turn(0, 0, 4, 0, 0, math.degrees(a) + 8); m.box((-62, -5, 0), (62, 5, 9), 'Pine', (.62, .50, .38), .7, along=0); m.M = Matrix.Identity(4)
            for a in (8, 98, 188, 278): c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); m.tube([(57 * c, 57 * q, 12), (4 * c, 4 * q, 92)], 3.0, 'Pine', (.62, .50, .38), seg=4); m.box((48 * c - 10, 48 * q - 10, 13), (48 * c + 10, 48 * q + 10, 31), 'Concrete', (.9, .88, .82), .7)
        for a, d in (((3.35, 150), (4.25, 150)) if k == 0 else ((2.55, 106), (3.42, 150))):        # two stays against the wind, to flat stones on the roof, deep under the snow, clear of the way in
            p = (d * math.cos(a), d * math.sin(a)); m.tube([(0, 0, 244), (p[0], p[1], 7)], .55, 'Wool', (.30, .34, .40), seg=5); m.box((p[0] - 19, p[1] - 9, 0), (p[0] + 19, p[1] + 9, 8), 'Concrete', (.9, .88, .82), .8)
        # pulley, halyard, cleat
        y = s * 7.6; m.tube([(0, s * 3, 249), (0, y, 249), (0, y, 246)], .7, 'Steel', IRON, seg=6); m.M = turn(0, y, 243, 0, 90, 0); m.lathe([[1, -1.4], [3.4, -1.4], [2.6, 0], [3.4, 1.4], [1, 1.4]], 'Steel', ZINC, seg=16); m.M = Matrix.Identity(4); m.tube([(-1.7, y, 247), (-1.7, y, 241)], .5, 'Steel', IRON, seg=5); m.tube([(1.7, y, 247), (1.7, y, 241)], .5, 'Steel', IRON, seg=5)
        R_ = (.62, .60, .52); m.tube(curve([(0, y + s * 3, 243), (.4, y + s * 3.4, 238), (0, y + s * 3, 236)], 3), .5, 'Wool', R_, seg=6); m.tube(curve([(0, y + s * 2.4, 243), (0, y + s * .6, 246), (0, y - s * 2.6, 243), (.6, y - s * 3, 200), (1.2, s * 5.4, 120), (.6, s * 4.4, 98)], 6), .5, 'Wool', R_, seg=6)
        for z in (232, 66): m.tube(curve([(0, y + s * 3, z + 5), (0, y + s * 5, z + 3), (0, y + s * 5, z - 1), (0, y + s * 3, z - 3), (0, y + s * 1.2, z - 1), (0, y + s * 1.2, z + 3), (0, y + s * 3, z + 5)], 3), .35, 'Steel', (.70, .68, .60), seg=5)
        m.tube([(0, y + s * 3, 71), (0, y + s * 2.6, 78), (0, s * 5.2, 93)], .5, 'Wool', R_, seg=6); m.box((-1, s * 3, 88), (1, s * 5, 104), 'Pine', (.7, .55, .4), .4); [m.tube([(0, s * 4, z), (0, s * 6.4, z + q)], .9, 'Pine', (.7, .55, .4), seg=6) for z, q in ((90, -3), (102, 3))]; [m.tube([(1.9 * math.cos(t), s * 5 + 1.6 * math.sin(t) * 1, 96 + 6 * math.cos(t * .5 + i)) for t in np.linspace(0, 12.6, 30)], .5, 'Wool', R_, seg=5) for i in (0, 1.5)]
        c_ = [(12 * math.cos(t) * (1 + .1 * math.sin(3 * t)) - 40, 12 * math.sin(t) + s * 24, 2.6 + .1 * t) for t in np.linspace(0, 31, 90)]; m.tube(c_, .55, 'Wool', R_, seg=5)       # the rest of the rope, in a coil on the trodden snow
    m = Model('Roof_Ladder'); [m.box((-1.4, s * 21 - 3, 0), (1.4, s * 21 + 3, 214), 'Pine', (.66, .52, .38), .5, along=2) for s in (-1, 1)]; [m.tube([(0, -20, 26 + 28 * i), (0, 20, 26 + 28 * i)], 1.6, 'Pine', (.72, .57, .42), seg=8) for i in range(7)]
def lookout():
    """Where somebody sits by the hour and looks at the city: a chair from a kitchen, a crate, a tin with ash, a blanket. From here the lit window can be seen."""
    m = Model('Roof_Seat'); c = (.55, .52, .44); P_ = 'Plain'       # a garden chair of plastic
    m.sheet(lambda u, v: (-21 + 43 * u, (-22 + 1.6 * u) * (1 - 2 * v), 43.6 + 1.8 * u - 2.6 * math.sin(math.pi * u) * math.sin(math.pi * v) - 3.6 * max(0, u - .84) / .16), 10, 10, P_, c); m.sheet(lambda u, v: (-21 + 43 * u, (-22 + 1.6 * u) * (1 - 2 * v), 42.4 + 1.8 * u - 2.6 * math.sin(math.pi * u) * math.sin(math.pi * v) - 3.6 * max(0, u - .84) / .16), 10, 10, P_, c)
    for i in range(5): y0 = -20 + 8.6 * i; f = lambda u, v, y0=y0: (-21 - 12 * v - 2 * math.sin(3.14 * v) - 2.4 * (1 - ((y0 + 3 + 6 * u - 1) / 22) ** 2), y0 + 5.8 * u, 47 + 39 * v); m.sheet(f, 2, 8, P_, c); m.sheet(lambda u, v, f=f: tuple(np.add(f(u, v), (-1.2, 0, 0))), 2, 8, P_, c)
    m.tube(curve([(-19, -22, 45), (-24, -22, 62), (-33, -20.6, 84), (-36.4, -12, 90), (-37.6, 0, 91), (-36.4, 12, 90), (-33, 20.6, 84), (-24, 22, 62), (-19, 22, 45)], 4), 1.7, P_, c, seg=8)
    for s in (-1, 1): m.tube(curve([(-27, s * 22, 66), (-8, s * 25, 66), (14, s * 25, 64.6), (21, s * 24, 60), (22, s * 23.4, 44), (24, s * 25, 0)], 4), 2.0, P_, c, seg=8); m.tube([(-20, s * 21, 45), (-27, s * 24, 0)], 2.0, P_, c, seg=8)
    b = Model('Roof_Blanket')
    def f(u, v):       # hung over the back, pulled round to one arm; snow has not lain on it yet
        q = (v - .42) * 120; y = -27 + 33 * u; bow = 2.6 * (1 - (y / 24) ** 2); w = 1.6 * math.sin(u * 17 + 1.4 * v * 4) * min(1, abs(q) / 20)
        if q < -4: return (-41 - bow - .05 * -q + w, y, 92.6 - (-q - 4) * .98)
        if q < 4: return (-38.5 - bow + .62 * q * .9, y, 93.4 + .9 * math.cos(q * .39))
        d = q - 4; return (-36 - bow + .26 * min(d, 44) + w * .6 + max(0, d - 44) * .97, y * (1 - .0015 * d), 92.8 - .94 * min(d, 44) + max(0, d - 44) * .02)
    cloth(b, f, 34, 44, 'Wool', (.30, .085, .06), (33, 120), .45); shade(b, 0, lambda x, y, z: 1)
    t = Model('Roof_AshTin'); t.lathe([[4.8, 0], [5, .4], [5, 7.4], [5.2, 7.6], [4.8, 7.8], [4.6, 1], [.1, 3]], 'Steel', ZINC, seg=20, cap=False); r = random.Random(2); [t.tube([(r.uniform(-3, 3), r.uniform(-3, 3), 3), (r.uniform(-3, 3), r.uniform(-3, 3), 4.6)], .4, 'Plain', (.62, .50, .34) if i % 2 else (.6, .6, .56), seg=6) for i in range(7)]
def strays():
    m = Model('Roof_Cables'); C = (.030, .030, .032)      # cables that went to sets that are gone
    m.tube(curve([(-0, 100, 246), (30, 118, 200), (120, 200, 128), (232, 300, 60), (252, 316, 26)], 6), .45, 'Plain', C, seg=5); m.tube(curve([(-40, -121, 240), (-60, -170, 206), (-110, -300, 150), (-140, -447, 94)], 6), .45, 'Plain', C, seg=5)
    m.tube([(L - .5, -30, 60), (L - 6, -30, 60)], .8, 'Steel', IRON, seg=5) 
def standins():
    """Only for the pictures."""
    m = Model('Roof_Sheet'); 'nosheet' in sys.argv or place('Roof_Sheet'); m.sheet(lambda u, v: (PX + (9 * math.sin(3 * u + 1) * math.sin(math.pi * v) + 3 * math.sin(11 * u + 4 * v)) * (1 - .7 * max(0, 1 - 6 * min(v, 1 - v))), (PY[0] + PY[1]) / 2 - 120 + 240 * u, 70 + 180 * v - 3 * math.sin(math.pi * u) * v), 30, 22, 'Wool', (.62, .61, .56), size=(240, 180)); m.tube([(PX, PY[0] + (PY[1] - PY[0]) * t, 250 - 3 * math.sin(math.pi * min(1, max(0, (t * 280 - 20) / 240)))) for t in np.linspace(0, 1, 25)], .6, 'Wool', (.62, .60, .52), seg=6)
    b = Model('Roof_Barrels'); [(b.at((x, y, 5)), b.lathe([[27, 0], [28, 2], [31, 40], [31, 52], [28, 90], [28.6, 91], [27, 91], [26.4, 84], [.1, 84]], 'Plain', (.05, .10, .19), seg=24, cap=False)) for x, y in BARRELS]; b.at(); place('Roof_Barrels')
    c = Model('Roof_City'); r = random.Random(17)      # dim blocks; one window is lit
    for ring_, (d0, d1, n) in enumerate(((2600, 4200, 60), (4600, 8200, 110), (9000, 14000, 120))):
        for i in range(n):
            a = 6.2832 * (i + r.random()) / n; d = r.uniform(d0, d1); w, e = r.uniform(500, 1300), r.uniform(500, 1300); x, y = d * math.cos(a) + 400, d * math.sin(a); top = r.uniform(-1500, 300 + ring_ * 420); k = (.16 + .10 * ring_) * r.uniform(.8, 1.2)
            c.box((x - w / 2, y - e / 2, -3200), (x + w / 2, y + e / 2, top), 'Plain', (k * .9, k, k * 1.18), 0); c.box((x - w / 2 - 14, y - e / 2 - 14, top), (x + w / 2 + 14, y + e / 2 + 14, top + 30), 'Plain', (.30, .33, .38), 0); [c.box((x + q - 90, y - 90, top), (x + q + 90, y + 90, top + r.uniform(120, 330)), 'Plain', (k * .9, k, k * 1.18), 0) for q in ((-w * .2,) if r.random() < .5 else ())]
    c.box((5190, -200, -70), (5204, -130, 30), 'RoofWindow', bevel=0); c.box((5205, -900, -3200), (6200, 500, 240), 'Plain', (.17, .19, .23), 0); place('Roof_City')

THINGS = [('Roof_VentA', 206, 214, 20), ('Roof_VentB', 470, 250, 12), ('Roof_VentA', 780, -330, 90), ('Roof_VentC', 720, -262 + 40, 150), ('Roof_VentB', -190, 300, 40), ('Roof_VentA', 470, -190, 0)]
def build():
    lobby.fittings(); hut(); parapet(); vents(); aerials(); poles(); lookout(); strays(); crate(); lantern('Roof_Lantern', 'RoofFlame', (.36, .07, .05)); SOLID.clear(); SOLID.extend([(x, y, *{'A': (6, 0), 'B': (24, 17), 'C': (13, 15.5)}[n[-1]]) for n, x, y, _ in THINGS] + [(620, 306, 50, 0), (300, 330, 6, 0), (890, 350, 28, 0), (PX, PY[0], 30, 0), (PX, PY[1], 34, 0)]); snow()
    for n in ('Hut', 'HutSnow', 'Parapet', 'ParapetSnow', 'Snow', 'Prints', 'Cables'): place('Roof_' + n)
    place('Roof_Door', (-1.5, DOOR[0] + 4.4, 7.8), -84, 'front_door'); place('Roof_Chock', (62, -62, 6), 20, 'chock')
    for i, (n, x, y, a) in enumerate(THINGS): place(n, (x, y, 0), a)
    place('Roof_Chimney', (620, 306, 0), 0, 'chimney'); place('Roof_Aerial', (300, 330, 0), 0, 'aerial'); place('Roof_DishA', (890, 350, 0), -36, 'dish1'); place('Roof_DishA', (150, 356, 0), -30); place('Roof_DishB', (L - 1, 300, 62), 180, 'dish2')
    place('Roof_PoleA', (PX, PY[0], 0), 0, 'pole1'); place('Roof_PoleB', (PX, PY[1], 0), 0, 'pole2')
    stood('Roof_LadderLean', 'Roof_Ladder', turn(0, 0, 0, 0, 15, 0)); place('Roof_LadderLean', (-190, -186, 14), 90, 'ladder')
    place('Roof_Seat', (1112, -236, 5), -4, 'seat'); place('Roof_Blanket', (1112, -236, 5), -4, 'blanket'); place('Lobby_Crate', (1110, -300, 5), 12); place('Roof_AshTin', (1106, -306, 33), 0); place('Roof_Lantern', (206, 62, 29), 40, 'lantern'); place('Lobby_Crate', (206, 62, .8), 20)
    stood('Roof_ShovelLean', 'Lobby_Shovel', turn(0, 0, 0, 0, -13, 0)); place('Roof_ShovelLean', (32, 96, 8), 0, 'shovel')
    if STANDINS: standins()

AMBER, FIRE, COLD, SKYL = (1, .62, .28), (1, .60, .26), (.42, .56, 1), (.50, .62, 1)
GAME_LIGHTS = [light((206, 62, 58), 26, 900, FIRE, .4, True, flicker=.10), light((-110, 10, 200), 60, 900, AMBER, .5, True, to=[220, 6, 30], cone=30), light((-900, -1500, 1900), 5200, 5200, COLD, .2, True, to=[700, 60, 0], cone=30),
               light((330, 40, 225), 5, 420, (1, .84, .66), .1), light((240, -120, 230), 4, 380, SKYL, .1), light((900, 190, 260), 12, 700, SKYL, .1), light((500, -330, 230), 7, 520, SKYL, .1), light((1090, -300, 190), 5, 380, SKYL, .1)]
STAGE = {'on': True, 'origin': [0, 0, 0], 'moon': .16, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0},
         'player': [179, 2], 'spots': [{'at': [191, 123]}, {'at': [123, -76]}, {'at': [268, 173]}, {'at': [236, -126]}, {'at': [110, 87]}, {'at': [330, -70]}, {'at': [300, 60]}, {'at': [380, 130]}],
         'shots': [{'from': [64, -330, 178], 'look': [820, 60, 160], 'fov': 66}, {'from': [936, -122, 150], 'look': [1180, -219, 104], 'fov': 56}, {'from': [640, -30, 152], 'look': [250, 10, 150], 'fov': 60}, {'from': [1150, -390, 186], 'look': [380, 60, 120], 'fov': 62}],
         'trees': {'seed': 21, 'count': 0, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1264, 2200, 1264]], 'clear': []}, 'dry': [[-300, -120, -20, 0, 120, 270]], 'sound': {'wind': .8}}
EXTRA = [((520, 130), 190, None)]
SHOTS = {'near_poles': ((770, 130, 160), (1040, 190, 158), 74, .7), 'near_door': ((330, 60, 160), (0, -10, 120), 64, .6), 'near_seat': ((980, -170, 140), (1120, -270, 60), 60, .7), 'near_snow': ((420, -60, 130), (560, 60, 5), 60, .7), 'near_dish': ((700, 210, 150), (900, 350, 80), 60, .8), 'top': ((-250, -900, 900), (560, 40, 0), 60, 1.0)}
BRIGHT, SKY = .7, (.020, .030, .058)
def preview():
    """For the pictures: the stand-ins, and a sky all round instead of the snow of the stops."""
    global STANDINS; import stopkit; STANDINS = True
    def night(G): w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*SKY, 1)
    stopkit.night = night
if __name__ == '__main__': preview()
run(globals())
