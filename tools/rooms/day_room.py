"""The day room of the home on Winter Street. x 0 (front wall, five windows) to 900, y -500 to 500, z up to 270; the corridor to the rooms leaves through the wall at +y. Centimetres.
python day_room.py look cam0,near_dish   pictures into <work>/out/day_room_<picture>.jpg
The only warm, lit room for miles. All the chairs used to look at the television; now they stand at the windows, and the marks of their feet show the way they were pulled.
Only the woman in bed 4 looks the other way. She took her hearing aids out on Monday; everybody's are in the dish now. SEATS says who sits where: those people are `crowd` in STAGE."""
from stopkit import *
import hospital
from hospital import castor
from library import cushion
from motel import radiator
from farmhouse import shade, cloth, fewer
from pharmacy import troffer, ceiling, steps, blown
from day_room_signs import SPOT
NAME, EVENTS, OUT = 'day_room', ['s_nursing'], (-14, -514, 914, 1180)
GLOWS = {'HomeTube': ((1.0, .80, .52), 7.0), 'HomePane': ((1.0, .76, .48), 1.6), 'HomeExit': ((1.0, .05, .03), 5.0), 'HomeStandby': ((1.0, .04, .02), 6.0)}
L, W, H, T = 900, 500, 270, 14
PEACH, MINT, CREAM, DARK, WHITE, BIRCH, BRASS, ALU = (.94, .73, .59), (.54, .74, .63), (.80, .74, .62), (.026, .025, .024), (.74, .72, .66), (.66, .47, .30), (.60, .44, .20), (.62, .63, .62)
FLOOR = (1.75, 1.52, 1.22)
DOOR, WIN, HALL = (-480, -390, 0, 208), [(-340 + 165 * i, -210 + 165 * i, 70, 215) for i in range(5)], (440, 560, 0, 214)
def HP(m, c, k): m.card(c, 'Home', SPOT[k])
def back(m, x, y0, z0, w, h, k): HP(m, [(x, y0, z0), (x, y0 + w, z0), (x, y0 + w, z0 + h), (x, y0, z0 + h)], k)          # read looking to +x
def side(m, s, x, z0, w, h, k, y): a, b = (x - w / 2, x + w / 2) if s < 0 else (x + w / 2, x - w / 2); HP(m, [(a, y, z0), (b, y, z0), (b, y, z0 + h), (a, y, z0 + h)], k)      # s -1: on the wall at -y
def lying(m, x, y, z, w, h, k, yaw=0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); HP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)

# who sits: hips (x, y), the way they look (180 is the window), height of the seat, their chair, who of crew_people.json. The last one is the woman in bed 4.
SEATS = [((152, -272), 184, 47, 'Home_Wing', 'hall3'), ((158, -108), 177, 49, 'Ward_Wheelchair', 'ringwoman'), ((160, 52), 181, 46, 'Home_Recliner', 'ringer'), ((150, 224), 186, 47, 'Home_WingB', 'local2'), ((150, 366), 174, 49, 'Ward_Wheelchair', 'dogman'),
         ((318, -190), 171, 47, 'Home_WingB', 'townswoman'), ((326, -22), 183, 47, 'Home_Wing', 'greyman'), ((312, 146), 188, 46, 'Home_ReclinerB', 'hall2'), ((470, -40), 176, 46, 'Home_Recliner', 'hall1'), ((476, 92), 187, 47, 'Home_WingB', 'hall4'), ((236, 452), 0, 62, None, 'cellarwoman')]

# ---------------------------------------------------------------- the building
def shell():
    m = Model('Home_Shell'); band = [(0, 88, 'Plaster', MINT), (88, 999, 'Plaster', PEACH)]
    m.sheet(lambda u, v: (-14 + u * (L + 28), -W + v * 2 * W, 0), 40, 40, 'Lino', FLOOR, size=(L + 28, 2 * W), smooth=False, shift=(0, .1)); shade(m, 0, lambda x, y, z: .62 + .38 * min(1, max(0, min(abs(x), abs(L - x), y + W, W - y)) / 30))
    wall(m, 0, -T, 0, -W - T, W + T, H + 40, [DOOR, *WIN], 'Plaster', bands=band); wall(m, 0, L, L + T, -W - T, W + T, H + 40, [], 'Plaster', bands=band); wall(m, 1, -W - T, -W, 0, L, H + 40, [], 'Plaster', bands=band); wall(m, 1, W, W + T, 0, L, H + 40, [HALL], 'Plaster', bands=band); m.box((-T, -W - T, H + 38), (L + T, W + T, H + 50), 'Plain', DARK, 0)
    # the corridor: doors on both sides, one of them open on the dark, a way out at the end
    a, b, e = 432, 568, 1150; m.sheet(lambda u, v: (a + (b - a) * u, W - .5 + (e - W) * v, -.03), 4, 14, 'Lino', FLOOR, size=(b - a, e - W), smooth=False, shift=(0, .1)); wall(m, 0, a - T, a, W + T, e, 262, [(712, 802, 0, 206)], 'Plaster', bands=band); wall(m, 0, b, b + T, W + T, e, 262, [], 'Plaster', bands=band); wall(m, 1, e, e + T, a - T, b + T, 262, [], 'Plaster', bands=band)
    m.box((a - T, W + T, 246), (b + T, e + T, 256), 'Plaster', (.80, .74, .64), 0); m.box((a - T - 90, 700, 0), (a - T, 712, 262), 'Plain', DARK, 0); m.box((a - T - 90, 802, 0), (a - T, 814, 262), 'Plain', DARK, 0); m.box((a - T - 102, 700, 0), (a - T - 90, 814, 262), 'Plain', (.10, .085, .07), 0); m.box((a - T - 102, 700, -3), (a, 814, -.6), 'Plain', DARK, 0); m.box((a - T - 102, 700, 246), (a - T, 814, 252), 'Plain', DARK, 0)
    def runs(z0, z1, d, mat, tint, bev, seg=1):
        for s, hs in ((-1, []), (1, [HALL])):
            p = 0
            for q0, q1 in [(h[0] - 9, h[1] + 9) for h in hs] + [(L, L)]: q0 - p > 1 and m.box((p, s * W, z0), (q0, s * (W - d), z1), mat, tint, bev, seg=seg, along=0); p = q1
        for x, s, hs in ((0, 1, [DOOR, *WIN]), (L, -1, [])):
            p = -W
            for q0, q1 in sorted((h[0] - 8, h[1] + 8) for h in hs if h[2] < z1 and h[3] > z0) + [(W, W)]: q0 - p > 1 and m.box((x, p, z0), (x + s * d, q0, z1), mat, tint, bev, seg=seg, along=1); p = q1
        for x, s in ((a, 1), (b, -1)): [m.box((x, y0, z0), (x + s * d, y1, z1), mat, tint, bev, seg=seg, along=1) for y0, y1 in (((W + T + 6, 704), (810, e)) if s > 0 else ((W + T + 6, e),))]
    runs(0, 11, 1.3, 'Pine', BIRCH, .5); runs(86, 89, 1.6, 'Pine', BIRCH, .7, 2)
    # the paper border over it
    u0, v0, u1, v1 = SPOT['border']
    def strip_(p, q, n):
        for i in range(n): c = lambda t, z: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z); m.card([c(i / n, 89.4), c((i + 1) / n, 89.4), c((i + 1) / n, 99.4), c(i / n, 99.4)], 'Home', (u0, v0, u1, v1))
    strip_((0, -W + .25), (L, -W + .25), 6); strip_((L - .25, -W), (L - .25, W), 6); strip_((L, W - .25), (HALL[1] + 9, W - .25), 2); strip_((HALL[0] - 9, W - .25), (0, W - .25), 3)
    # casings
    for y0, y1, z0, z1 in (DOOR, *WIN):
        lo = 0 if z0 < 1 else z0 - 2
        for p, q in ((y0 - 8, y0 + .3), (y1 - .3, y1 + 8)): m.box((-.3, p, lo), (2, q, z1 + .3), 'Pine', BIRCH, .6, along=2)
        m.box((-.3, y0 - 8, z1), (2.1, y1 + 8, z1 + 8), 'Pine', BIRCH, .6, along=1)
        for p, q in ((y0 - .3, y0 + 1), (y1 - 1, y1 + .3)): m.box((.1, p, z0), (-T, q, z1), 'Pine', BIRCH, .2, along=2)
        m.box((.1, y0, z1 - 1), (-T, y1, z1 + .3), 'Pine', BIRCH, .2, along=1)
        if z0 > 1: m.box((-T - 4, y0 - 10, z0 - 3.4), (13, y1 + 10, z0 + .3), 'Pine', BIRCH, 1, seg=3, along=1)
    for s, y in ((-1, W), (1, W + T)): [m.box((p, y - .3 * -s, 0), (q, y + 2 * s, HALL[3] + .3), 'Pine', BIRCH, .6, along=2) for p, q in ((HALL[0] - 8, HALL[0] + .3), (HALL[1] - .3, HALL[1] + 8))]; m.box((HALL[0] - 8, y - .3 * -s, HALL[3]), (HALL[1] + 8, y + 2.1 * s, HALL[3] + 8), 'Pine', BIRCH, .6, along=0)
    for p, q in ((HALL[0] - .3, HALL[0] + 1), (HALL[1] - 1, HALL[1] + .3)): m.box((p, W, 0), (q, W + T, HALL[3]), 'Pine', BIRCH, .2, along=2)
    m.box((HALL[0], W, HALL[3] - 1), (HALL[1], W + T, HALL[3] + .3), 'Pine', BIRCH, .2, along=0); m.box((-T - 4, DOOR[0], -2), (2, DOOR[1], 1.2), 'Steel', (.5, .5, .48), .4)
    # doors of the rooms, each with its number; the last is a way out
    k = 0
    for x, s in ((a, 1), (b, -1)):
        for y0 in ((560, 890, 1040) if s > 0 else (610, 760, 910, 1050)):
            y1 = y0 + 84 if y0 < 1050 else y0 + 80; m.box((x - .2 * s, y0 - 7, 0), (x + 2 * s, y1 + 7, 212), 'Pine', BIRCH, .6, along=2); m.box((x + 1.8 * s, y0, 1), (x + 2.6 * s, y1, 205), 'Pine', (.50, .33, .20), .3, along=2); f = y1 - 8 if s > 0 else y0 + 8; m.tube(curve([(x + 2 * s, f, 102), (x + 7 * s, f, 102), (x + 7.4 * s, f - 3 * s, 102), (x + 7.2 * s, f - 11 * s, 101.6)], 3), 1, 'Chrome', seg=8)
            for z0, z1 in ((14, 40),): m.box((x + 2.5 * s, y0 + 5, z0), (x + 2.9 * s, y1 - 5, z1), 'Steel', (.6, .58, .52), .1)
            k += 1
    m.box((a + 20, e - 2, 0), (b - 20, e + .2, 210), 'Pine', BIRCH, .6, along=2); m.box((a + 27, e - 3, 1), (b - 27, e - 1.6, 204), 'Enamel', (.34, .16, .12), .3, along=2); m.box((a + 32, e - 8, 98), (b - 32, e - 5, 104), 'Steel', ALU, .8, along=0); m.box((a + 44, e - 9, 217), (b - 44, e - 1, 237), 'Plain', DARK, .5); m.box((a + 45, e - 9.6, 218), (b - 45, e - 8.9, 236), 'HomeExit', bevel=0); side(m, 1, 500, 218.6, 44, 17, 'exit', e - 9.8)
    return m

def handrails():
    m = Model('Home_Rails')          # what old hands hold on to, along every free wall
    for A, B, n in (((250, -W), (880, -W), (0, 1)), ((L, -470), (L, -290), (-1, 0)), ((L, 330), (L, 480), (-1, 0)), ((590, W), (880, W), (0, -1)), ((432, 816), (432, 880), (1, 0)), ((568, 520), (568, 1140), (-1, 0))):
        k = math.dist(A, B); d = ((B[0] - A[0]) / k, (B[1] - A[1]) / k); P_ = lambda t, o, z: (A[0] + d[0] * t + n[0] * o, A[1] + d[1] * t + n[1] * o, z); m.tube(curve([P_(0, .5, 80), P_(2, 6, 80), P_(6, 7.6, 80), P_(k - 6, 7.6, 80), P_(k - 2, 6, 80), P_(k, .5, 80)], 3), 2.1, 'Pine', BIRCH, seg=10)
        for t in np.arange(20, k - 5, 88): m.tube(curve([P_(t, 0, 73), P_(t, 5, 73.4), P_(t, 7.6, 78)], 3), .8, 'Steel', ALU, seg=6); m.box(*[tuple(np.add(P_(t + q * 2, .0 + .8 * (q > 0), 73 + q * 3), 0)) for q in (-1, 1)], 'Steel', ALU, .2)

def windows():
    m = Model('Home_Frames'); g = Model('Home_Glass'); f = Model('Home_Frost'); s = Model('Home_SillSnow'); c = Model('Home_Curtains'); fl = Model('Home_Flakes'); r = random.Random(8)
    for k, (a, b, z0, z1) in enumerate(WIN):
        mid = (a + b) / 2; zm = 146
        for y0, y1, q0, q1, x in ((a, a + 5, z0, z1, 0), (b - 5, b, z0, z1, 0), (mid - 3.5, mid + 3.5, z0, z1, 0), (a, b, z0, z0 + 6, 0), (a, b, z1 - 5, z1, 0), (a, b, zm - 2, zm + 2, .8)): m.box((-11, y0, q0), (-5.5 + x, y1, q1), 'Pine', BIRCH, .5, seg=1, along=1 if y1 - y0 > 20 else 2)
        g.box((-8.7, a, z0), (-8.3, b, z1), 'Glass', bevel=0)
        for y0, y1 in ((a + 5, mid - 3.5), (mid + 3.5, b - 5)):
            for q0, q1 in ((z0 + 6, zm - 2), (zm + 2, z1 - 5)): f.card([(-8.0, y0, q0), (-8.0, y1, q0), (-8.0, y1, q1), (-8.0, y0, q1)], 'Frost')
        for y in (mid - 30, mid + 30): m.box((-6, y - 3, zm + 1.5), (-3.4, y + 3, zm + 3), 'Chrome', BRASS, .3)
        s.sheet(lambda u, v: (-24 + 12 * v, a + (b - a) * u, z0 - .5 + (1 + (4 + 6 * v) * (.6 + .4 * math.sin(3 + k * 2 + u * 7)) * min(1, 14 * u, 14 * (1 - u))) * (v > .02)), 22, 5, 'Snow', size=(b - a, 14))
        # curtains pulled right back, as far as they go, and tied
        c.tube([(7, a - 16, 229), (7, b + 16, 229)], 1.1, 'Chrome', BRASS, seg=8); [c.ball((7, y, 229), 2.2, 'Chrome', BRASS, seg=10, rings=7) for y in (a - 17, b + 17)]
        for e, y0 in ((1, a - 14), (-1, b + 14)):
            ph = r.uniform(0, 6)
            def drape_(u, v):
                w = 25 * (1 - .50 * math.exp(-((v - .60) / .17) ** 2) * (1 - .0)); fo = math.sin(u * 21 + ph) ; return (7 + 2.5 * fo * (.7 + .3 * v) + .8 * math.sin(9 * u + 4 * v), y0 + e * (w * u + .8 * fo * math.cos(u * 21)), 229 - 165 * v)
            c.sheet(drape_, 24, 9, 'Canvas', (.62, .74, .62), size=(60, 165), two=True); c.tube([(7 + 4.4 * math.cos(t) - 1, y0 + e * 6.4 + 7.6 * math.sin(t), 130 + 1.2 * math.sin(t)) for t in np.linspace(0, 6.283, 15)[:-1]], 1, 'Canvas', (.90, .60, .46), closed=True, seg=6)
        c.sheet(lambda u, v: (9 + 1.6 * math.sin(u * 60) * v + 1.5 * v, a - 15 + (b - a + 30) * u, 231 - (23 + 5 * abs(math.sin(u * 3.1416 * 4))) * v), 60, 2, 'Canvas', (.90, .64, .50), size=(200, 26), two=True)
        for i in range(2 + k % 2): y, z, w = r.uniform(a + 20, b - 20), r.uniform(164, 200), r.uniform(13, 21); t = r.uniform(0, 1.2); y = y if abs(y - mid) > w / 2 + 5 else mid + w * .5 + 6; P_ = [(-7.6, y + w * .7 * math.cos(t + q), z + w * .7 * math.sin(t + q)) for q in (.785, 2.356, 3.927, 5.498)]; fl.card(P_, 'Home', SPOT['flake' + 'ABC'[(i + k) % 3]])

def door():
    m = Model('Home_Door'); w = 87.4; t = (.42, .55, .46)         # zero is the hinge, it reaches to +y
    for y0, y1, z0, z1 in ((0, 14, 1, 205), (w - 14, w, 1, 205), (14, w - 14, 1, 30), (14, w - 14, 188, 205), (14, w - 14, 88, 104)): m.box((-2.3, y0, z0), (2.3, y1, z1), 'Pine', t, .6, along=1 if y1 - y0 > 20 else 2)
    m.box((-1, 13, 29), (1, w - 13, 89), 'Pine', tuple(.9 * q for q in t), .1, along=2); m.box((-.35, 13, 103), (.35, w - 13, 189), 'Glass', bevel=0); m.card([(.6, 14, 104), (.6, w - 14, 104), (.6, w - 14, 188), (.6, 14, 188)], 'Frost'); [m.box((x - .6, 13, 103 + q), (x + .6, w - 13, 104.4 + q), 'Pine', t, .2, along=1) for x in (-1.4, 1.4) for q in (0, 83.6)]
    m.box((2.2, 7, 12), (2.7, w - 7, 28), 'Steel', (.6, .55, .44), .1); m.box((2.2, w - 10.4, 88), (2.9, w - 4.4, 112), 'Chrome', BRASS, .3); m.tube(curve([(2.4, w - 7.4, 101), (7, w - 7.4, 101), (7.6, w - 10, 101), (7.4, w - 20, 100.4)], 4), 1.1, 'Chrome', BRASS, seg=9); m.box((2.2, 30, 194), (7.4, 58, 200), 'Steel', (.4, .38, .34), .8); m.tube([(5, 34, 201), (9, 14, 208), (4, 2, 211)], .8, 'Steel', (.45, .43, .4), seg=6)
    m.tube([(5, 16, 172), (5, w - 16, 172)], .3, 'Chrome', seg=5)
    r = random.Random(3); n0 = len(m.bm.faces)      # a wreath of twigs, bow gone flat
    for i in range(150): a = r.uniform(0, 6.283); q = 13 + r.gauss(0, 1.6); p = (3.6 + r.uniform(-1, 2.4), 43.7 + q * math.cos(a), 146 + q * math.sin(a)); b = a + 1.2 + r.uniform(-.7, .7); d = r.uniform(5, 8); m.tube([p, (p[0] + r.uniform(0, 1.6), p[1] - d * math.sin(b - .6) * 1, p[2] + d * math.cos(b - .6))], [.55, .05], 'Plain', (.05, r.uniform(.10, .17), .07), seg=3)
    for e in (-1, 1): m.sheet(lambda u, v: (6 + 2 * math.sin(math.pi * u), 43.7 + e * 10 * u, 133 + 4 * math.sin(math.pi * u) * (v - .5) * 2 - 2 * u), 8, 3, 'Canvas', (.50, .06, .05), size=(10, 8), two=True); m.sheet(lambda u, v: (5.6, 43.7 + e * (1 + 6 * u) + 3 * (v - .5), 132 - 13 * u), 5, 2, 'Canvas', (.50, .06, .05), size=(10, 4), two=True)

# ---------------------------------------------------------------- what they sit in
def chairs():
    """All look to +x; zero is the floor under the hips of whoever sits there."""
    for name, t, wood in (('Home_Wing', (.33, .16, .17), BIRCH), ('Home_WingB', (.17, .33, .30), (.42, .28, .17))):
        m = Model(name); dk = tuple(.7 * c for c in t); cushion(m, (3, 0, 40.5), (27, 25.5, 6.4), 'Canvas', t, [(-5, -8, 10, 2.6), (-5, 8, 10, 2.6), (12, 0, 14, 1.6)], nu=28, nv=14); m.box((-22, -25, 28), (26, 25, 35), 'Canvas', dk, 1.5, seg=2)
        cushion(m, (-24, 0, 82), (40, 26, 7), 'Canvas', t, [(20, 0, 15, 3), (-26, 0, 9, 2.4)], nu=30, nv=16, rot=(0, 79, 0)); cushion(m, (-22.5, 0, 111), (9, 21, 6), 'Canvas', tuple(1.12 * c for c in t), nu=24, nv=12, rot=(0, 80, 0))
        for s in (-1, 1):
            m.extrude([(-31, 62), (-16, 64), (-6, 76), (-7, 96), (-15, 114), (-26, 122), (-37, 120)], 1, s * 25, s * 29.4, 'Canvas', t); m.tube([(x, s * 27.2, z) for x, z in ((-31, 62), (-16, 64), (-6, 76), (-7, 96), (-15, 114), (-26, 122), (-37, 120))], 2.3, 'Canvas', dk, seg=7)
            m.tube(curve([(-27, s * 31, 64), (-14, s * 31.6, 66.4), (10, s * 32, 66), (24, s * 32, 64), (28.4, s * 32, 60), (27.4, s * 31.6, 55)], 4), 2.5, 'Pine', wood, seg=9); m.box((22, s * 31.4 - 2.2, 1), (27, s * 31.4 + 2.2, 63), 'Pine', wood, .9, seg=2, along=2); m.tube([(-30, s * 30.5, 1), (-26, s * 30.5, 34), (-29, s * 30.5, 66)], 2.3, 'Pine', wood, seg=8); m.box((-26, s * 30.6 - 1.6, 26), (24, s * 30.6 + 1.6, 33), 'Pine', wood, .6, along=0); [m.lathe([[2.6, 0], [2.6, 1.4]], 'Plain', DARK, seg=8) for x, y in ((24.5, s * 31.4), (-30, s * 30.5)) if m.at((x, y, 0))]; m.at()
    for name, t in (('Home_Recliner', (.31, .25, .17)), ('Home_ReclinerB', (.19, .22, .30))):
        m = Model(name); dk = tuple(.7 * c for c in t); m.box((-26, -28, 6), (28, 28, 30), 'Canvas', dk, 2, seg=2); m.box((-24, -26, 0), (22, 26, 6), 'Plain', DARK, .5); cushion(m, (3, 0, 38), (28, 26, 8), 'Canvas', t, [(-5, -8, 10, 3), (-5, 8, 10, 3)], nu=28, nv=14); cushion(m, (28.6, 0, 21), (12.5, 25, 3.6), 'Canvas', t, nu=24, nv=10, rot=(0, 84, 0))
        cushion(m, (-25, 0, 74), (36, 27, 9), 'Canvas', t, [(14, 0, 14, 3)], nu=30, nv=16, rot=(0, 76, 0)); cushion(m, (-20, 0, 60), (10, 23, 6), 'Canvas', t, nu=24, nv=12, rot=(0, 76, 0)); cushion(m, (-25, 0, 98), (11, 23, 7.4), 'Canvas', t, [(0, 0, 9, 2)], nu=24, nv=12, rot=(0, 78, 0))
        for s in (-1, 1): m.box((-28, s * 27, 6), (28, s * 36, 48), 'Canvas', dk, 2, seg=2); cushion(m, (1, s * 32, 54), (30, 7, 7), 'Canvas', t, [(14, 0, 7, 2)], nu=26, nv=12, p=.45)
        m.tube([(4, -37, 40), (10, -40, 42), (22, -40.6, 43)], [1.2, 1.4, 1.7], 'Pine', BIRCH, seg=8)
        m.sheet(lambda u, v: (lambda p: (p[0], p[1], p[2]))((-19.5 + 2 * abs(2 * u - 1) ** 3 * 0 - 8 * max(0, v - .72) / .28 - .16 * 24 * (v if v < .72 else .72), (u - .5) * 34, 88 + 24 * min(v, .72) + (3 * math.sin((v - .72) / .28 * 1.57) if v > .72 else 0))), 12, 8, 'Knit', (.80, .74, .60), size=(34, 30), two=True)
    m = Model('Home_Chair')      # a plain chair with arms, for the tables
    for s in (-1, 1): m.tube([(19, s * 20, 0), (19, s * 20, 44), (18, s * 22, 62)], [1.5, 1.9, 1.7], 'Pine', BIRCH, seg=8); m.tube(curve([(-22, s * 19, 0), (-19, s * 19, 44), (-21, s * 19, 62), (-26, s * 18.6, 88)], 4), 1.8, 'Pine', BIRCH, seg=8); m.tube(curve([(-21, s * 20, 64), (0, s * 23.4, 65), (17, s * 22.4, 63.4), (22, s * 21, 61)], 4), 1.7, 'Pine', BIRCH, seg=8); m.box((-18, s * 19.5 - 1, 36), (18, s * 19.5 + 1, 42), 'Pine', BIRCH, .4, along=0)
    for z in (58, 70, 82): m.tube(curve([(-20.6 - (z - 58) * .17, -18, z), (-24.4 - (z - 58) * .17, 0, z), (-20.6 - (z - 58) * .17, 18, z)], 5), 1.7, 'Pine', BIRCH, seg=7)
    m.box((17, -19, 36), (19, 19, 42), 'Pine', BIRCH, .4, along=1); m.box((-19, -19, 36), (-17, 19, 42), 'Pine', BIRCH, .4, along=1); cushion(m, (0, 0, 43.6), (20, 20, 3), 'Canvas', (.60, .36, .27), [(-2, 0, 12, 1)], nu=24, nv=10)
    m = Model('Home_Walker')     # a frame to walk with, tennis balls on its back feet
    for s in (-1, 1): m.tube(curve([(18, s * 22, 8), (12, s * 21, 60), (8, s * 20, 82), (0, s * 20, 86), (-14, s * 20.6, 85), (-19, s * 21.4, 78), (-22, s * 25, 6)], 4), 1.3, 'Steel', (.78, .78, .76), seg=8); m.tube([(0, s * 20, 86.2), (-13, s * 20.5, 85.3)], 1.9, 'Plain', (.16, .17, .18), seg=8); m.tube([(14.6, s * 21.4, 34), (-20.6, s * 23.4, 34)], .9, 'Steel', (.78, .78, .76), seg=6); m.ball((-22, s * 25, 3.4), 3.3, 'Canvas', (.62, .74, .10), seg=12, rings=8); m.M = Matrix.Translation((18, s * 22, 6)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); m.lathe([[4, -1.2], [6, -1], [6, 1], [4, 1.2]], 'Plain', DARK, seg=16); m.at()
    for z, x in ((62, 11.8), (44, 13.9)): m.tube([(x, -21, z), (x, 21, z)], 1.1, 'Steel', (.78, .78, .76), seg=8)
    m.box((12, -16, 52), (22, 16, 53), 'Steel', (.7, .7, .68), .2); [m.tube([(x, -16, z), (x, 16, z)], .3, 'Steel', (.7, .7, .68), seg=5) for x in (12.6, 21.6) for z in (57, 62, 66)]; [m.tube([(x, y, 52), (x, y, 66)], .3, 'Steel', (.7, .7, .68), seg=5) for x in (12.6, 21.6) for y in (-16, -8, 0, 8, 16)]; m.at((17, 2, 53)); m.box((-3, -12, 0), (3, 10, 9), 'Canvas', (.30, .20, .34), 2.4, seg=3); m.at()

def blankets():
    """Over knees and on the back of a chair: crocheted squares. Zero as the chair's; made for a seat of 47."""
    for i, (a, b) in enumerate((((.55, .30, .22), (.72, .66, .50)), ((.20, .34, .36), (.70, .50, .40)))):
        m = Model('Home_Knees%d' % i); f = lambda u, v: ((lambda t, y: ((t if t < 52 else 52 + 3.2 * math.sin(min(1, (t - 52) / 8)) + .8 * math.sin(.16 * y)), y * (1 + .02 * math.sin(v * 9)), (62 + 1.4 * math.cos(y / 5.8) * 1.4 - 4 * min(1, abs(y / 30)) ** 4 * 6 - .05 * abs(t - 20) if t < 52 else 60 + 1.6 * math.cos(y / 5.8) - (t - 52) * .97 - 3 * min(1, abs(y / 30)) ** 4)))(2 + 88 * v, (u - .5) * 60)); cloth(m, f, 30, 40, 'Knit', a, (60, 90), .6); n0 = 0; shade(m, n0, lambda x, y, z: tuple(b[q] / a[q] for q in range(3)) if (int((y + 30) // 10) + int((x if x < 52 else 52 + 62 - z) // 10)) % 2 else 1)

# ---------------------------------------------------------------- bed 4
BX, BY = 268, 451
def bed4():
    """Pushed under the bingo board, its head to the windows: whoever lies in it sees the room, not the snow. 200 long along x, 90 across."""
    m = Model('Home_Bed'); g = (.74, .70, .62); x0, x1, y0, y1 = 168, 368, BY - 45, BY + 45
    for y in (y0 + 3, y1 - 3): m.tube([(x0 + 2, y, 40), (x1 - 2, y, 40)], 2.2, 'Enamel', g, seg=8)
    [m.tube([(x, y0 + 3, 40), (x, y1 - 3, 40)], 1.6, 'Enamel', g, seg=8) for x in (x0 + 3, x0 + 70, x0 + 130, x1 - 3)]; m.box((x0 + 14, y0 + 12, 24), (x1 - 14, y1 - 12, 36), 'Plain', (.10, .10, .10), 1)
    for x in (x0 + 12, x1 - 12):
        for y in (y0 + 6, y1 - 6): castor(m, x, y, 6, 40, x * .3 + y)
    for x, z in ((x0 - 2, 104), (x1 + 2, 86)): m.box((x - 1.6, y0 + 1, 40), (x + 1.6, y1 - 1, z - 4), 'Pine', BIRCH, 1.2, seg=3, along=1); m.tube(curve([(x, y0, 34), (x, y0, z - 8), (x, y0 + 8, z), (x, y1 - 8, z), (x, y1, z - 8), (x, y1, 34)], 4), 2, 'Pine', BIRCH, seg=9)
    m.box((x0 + 1, y0 + 1, 42), (x1 - 1, y1 - 1, 58), 'Canvas', (.66, .66, .58), 4, seg=4); cushion(m, (x0 + 16, BY, 76), (22, 34, 8), 'Canvas', (.80, .78, .70), [(4, 0, 14, 4)], nu=28, nv=14, rot=(0, -62, 0)); cushion(m, (x0 + 12, BY + 3, 90), (17, 30, 7), 'Canvas', (.82, .74, .68), [(2, 0, 12, 4)], nu=28, nv=14, rot=(0, -58, 0))
    m.box((x0 + 2, y0 + 3, 57), (x0 + 70, y1 - 3, 60), 'Canvas', (.78, .77, .72), 1.4, seg=3)
    hx = 236       # her hips; the cover rises over her knees, falls to her feet, and hangs down the side of the room
    def legs(x): t = x - hx; return 14 * min(1, max(0, (t + 12) / 14)) if t < 0 else 17 + 5 * math.exp(-((t - 40) / 16) ** 2) if t < 46 else max(3, 22 - (t - 46) * .30)
    def cov(u, v):
        x = hx - 6 + (x1 - 5 - hx) * u; q = (v - .42) * 142; e = max(0, abs(q) - 43); y = BY + max(-43, min(43, q)); h = legs(x); two = .72 + .28 * abs(math.sin((q / 11.5) * .9 + .6)); body = h * math.exp(-(abs(q) / 25) ** 4) * (two if h > 6 else 1); z = 60.6 + body + .7 * math.sin(.21 * x + .13 * q) + .8 * abs(math.sin(.07 * x - .10 * q)) ** 3 + 2.4 * math.exp(-u * 9)
        if e > 0: s = -1 if q < 0 else 1; return (x + .05 * e * math.sin(u * 5), y + s * (2.6 * min(1, e / 3) + 1.2 * math.sin(.16 * x) * min(1, e / 14)), z - e * .96)
        return (x, y, z)
    c = Model('Home_Cover'); cloth(c, cov, 40, 40, 'Canvas', (.56, .66, .60), (130, 140), .5); shade(c, 0, lambda x, y, z: (1.45, .92, .84) if (x - 100) % 34 < 9 else 1); cloth(c, lambda u, v: tuple(np.add(cov(.13 * u, v), (-1.5, 0, .9))), 5, 64, 'Canvas', (.82, .80, .74), (16, 140), .4)
    # what she knits: it starts between her hands, goes over the edge, and has reached the floor long ago
    k = Model('Home_Knitting'); K = curve([(268, 440, 89), (270, 428, 84), (274, 414, 76), (276, 404, 67), (277, 400.6, 60), (278, 399, 40), (278, 397, 14), (279, 390, 2.0), (283, 370, 1.4), (292, 352, 1.4), (305, 341, 1.6), (322, 338, 1.5), (334, 346, 1.6), (336, 360, 3.6), (326, 368, 5.2), (310, 362, 5.8), (303, 350, 5.4), (310, 338, 5.4), (326, 330, 3.6), (345, 324, 1.4), (362, 322, 1.2)], 5); n = len(K) - 1
    def sc(u, v):
        i = min(n - 1, int(v * n)); t = v * n - i; p = [K[i][q] + (K[i + 1][q] - K[i][q]) * t for q in range(3)]; j = min(n - 1, i + 1); dx, dy = K[j + 1][0] - K[i][0] if j < n else K[n][0] - K[n - 1][0], K[j + 1][1] - K[i][1] if j < n else K[n][1] - K[n - 1][1]; q = math.hypot(dx, dy); sx, sy = (-dy / q, dx / q) if q > 1.2 else (1, 0); sx, sy = (1, 0) if v < .36 else (-sy * 0 + (sx if sx * 1 >= 0 or v > .5 else -sx), sy if sx >= 0 or v > .5 else -sy); w = (u - .5) * 21 * (1 - .12 * math.sin(v * 40) ** 2); return (p[0] + sx * w, p[1] + sy * w, p[2] + .5 * math.sin(u * 9 + v * 60))
    cloth(k, sc, 6, 130, 'Knit', (.62, .20, .14), (21, 260), .5); shade(k, 0, lambda x, y, z: (.55, 1.9, 2.4) if int((y * .7 + z * .8 + x * .5) // 9) % 3 == 0 else 1); [k.tube([(262 + 3 * i, 436 - 18 * s, 88 - 2 * i), (264 + 2 * i, 440 + 12 * s, 91 + i)], [.32, .36], 'Plain', (.60, .62, .66), seg=6) for i, s in ((0, 1), (1, -1))]
    # six balls of wool in a basket beside the bed
    b = Model('Home_Basket'); n = 22
    for i in range(8): z = 1 + 2.7 * i; q = 16 + .5 * i; b.tube([((q + .7 * (1 if (j + i) % 2 else -1)) * math.cos(j * 6.2832 / 32), (q + .7 * (1 if (j + i) % 2 else -1)) * math.sin(j * 6.2832 / 32), z) for j in range(32)], 1.35, 'Pine', (.72, .50, .28), seg=4, closed=True)
    b.lathe([[.1, .6], [16, .6]], 'Pine', (.5, .34, .2), seg=20, cap=False); b.tube(curve([(-19.6, 0, 20), (-17, 0, 34), (0, 0, 42), (17, 0, 34), (19.6, 0, 20)], 5), 1.3, 'Pine', (.72, .50, .28), seg=7)
    for i, (x, y, z, t) in enumerate(((-8, -5, 12, (.62, .20, .14)), (7, -8, 12, (.70, .62, .44)), (1, 8, 12, (.22, .36, .42)), (-7, 7, 21, (.60, .42, .46)), (8, 3, 21.5, (.62, .20, .14)), (-1, -8, 22.5, (.34, .44, .30)))): b.ball((x, y, z), 7.2, 'Knit', t, seg=16, rings=10); q = random.Random(i); [b.tube([tuple(np.add((x, y, z), 7.35 * (math.cos(a) * np.array(e1) + math.sin(a) * np.array(e2)))) for a in np.linspace(0, 6.283, 17)[:-1]], .28, 'Knit', tuple(1.15 * c for c in t), seg=3, closed=True) for e1, e2 in [(lambda A: (A[:, 0], A[:, 1]))(np.linalg.qr(np.array([[q.gauss(0, 1) for _ in range(3)] for _ in range(3)]))[0]) for _ in range(6)]]
    return m

def chest():
    """The little chest at the foot of the bed; zero: middle of its back on the floor, it looks to -y. 44 wide, 40 deep, 74 high."""
    m = Model('Home_Chest'); m.box((-22, -38, 6), (22, 0, 72), 'Pine', BIRCH, .6, along=2); m.box((-20, -35, 0), (20, -2, 6), 'Pine', (.4, .27, .17), .2); m.box((-23.6, -40.4, 72), (23.6, 0, 74.6), 'Pine', BIRCH, 1, seg=3, along=0)
    for i, o in enumerate((0, 13, 0)):
        z0, z1 = 8 + 21.4 * i, 28 + 21.4 * i; m.box((-20.6, -39.6 - o, z0), (20.6, -37.6 - o, z1), 'Pine', tuple(1.08 * c for c in BIRCH), .5, along=0); m.tube(curve([(-6, -39.6 - o, z0 + 11), (-5, -42.4 - o, z0 + 10.4), (5, -42.4 - o, z0 + 10.4), (6, -39.6 - o, z0 + 11)], 3), .7, 'Chrome', BRASS, seg=7)
        if o: [m.box((s * 19.4 - .6, -38, z0 + 2), (s * 19.4 + .6, -37 + o * 0 - o + 1, z1 - 3), 'Pine', BIRCH, .1) for s in (-1, 1)]; m.box((-19.4, -38 - o, z0 + 1), (19.4, -30, z0 + 2), 'Pine', BIRCH, 0); q = random.Random(4); [m.ball((q.uniform(-15, 15), q.uniform(-47, -39.5), z1 - 7 + q.uniform(-2, 3)), (q.uniform(3.5, 5.5), q.uniform(3, 4), q.uniform(2.6, 4)), 'Canvas', (.92, .92, .90), seg=12, rings=8) for _ in range(12)]; side(m, 1, 0, z0 + 13.4, 15, 3.8, 'drawer', -39.8 - o)
    # the dish: seven pairs and hers, side by side, each on a strip with a name
    d = Model('Home_Dish'); d.box((-17, -12, 0), (17, 12, .5), 'Enamel', (.80, .80, .76), .2); [d.box(a, b, 'Enamel', (.80, .80, .76), .5, seg=2) for a, b in (((-18, -13, 0), (18, -11.6, 2.2)), ((-18, 11.6, 0), (18, 13, 2.2)), ((-18, -13, 0), (-16.6, 13, 2.2)), ((16.6, -13, 0), (18, 13, 2.2)))]; HP(d, [(15.8, -10.8, .62), (-15.8, -10.8, .62), (-15.8, 10.8, .62), (15.8, 10.8, .62)], 'names')
    for i in range(12):
        cx, cy = 13.2 - 5.2 * (i % 6), 3.0 - 10.8 * (i // 6); t = ((.62, .44, .33), (.50, .50, .48), (.56, .38, .28))[i % 3]
        if i == 10: continue           # one name has nothing on it
        for s in (-1, 1): x = cx + s * 1.15; d.tube(curve([(x - .5 * s, cy - 2.2, 1.1), (x + .1 * s, cy - .6, 1.3), (x, cy + 1.0, 1.25), (x - .3 * s, cy + 2.0, 1.1)], 3), [.2, .28, .34, .39, .41, .42, .41, .37, .31, .2], 'Plain', t, seg=7); d.tube(curve([(x - .3 * s, cy + 2.0, 1.1), (x - .2 * s, cy + 3.9, 1.5), (x + .6 * s, cy + 3.6, 1.1), (x + .7 * s, cy + 1.8, .95)], 3), .13, 'Glass', seg=4); d.ball((x + .7 * s, cy + 1.6, .95), (.42, .5, .36), 'Plain', (.70, .56, .46), seg=8, rings=6)
    o = Model('Home_OnChest'); o.at((-9, -8, 0)); o.lathe([[3.4, 0], [3.8, .4], [4, 10.4], [3.7, 10.4], [3.5, 1], [.1, .9]], 'Glass', seg=20, cap=False); o.lathe([[3.4, 1], [3.55, 5.6], [.1, 5.7]], 'Glass', seg=18, cap=False); o.at((13.0, -6.6, 0)); o.lathe([[5.4, 0], [5.6, .4], [5.5, 9], [.1, 9.2]], 'Canvas', (.92, .92, .90), seg=20, cap=False); o.lathe([[5.7, .4], [5.7, 6.4]], 'Plain', (.24, .34, .56), seg=20, cap=False); o.ball((7.6, -21.4, 1.8), (3.6, 2.6, 1.8), 'Canvas', (.92, .92, .90), seg=12, rings=8); o.ball((5.2, -15.6, 1), (1.6, 1.2, 1), 'Canvas', (.92, .92, .90), seg=8, rings=6); o.at()

def cage():
    """The budgie under his cloth, on a stand, turned to the wall of windows like the rest. Zero on the floor."""
    m = Model('Home_Cage'); m.lathe([[19, 0], [19.6, 1], [18, 2.4], [4, 4], [2, 7], [1.5, 10]], 'Chrome', BRASS, seg=28); m.tube([(0, 0, 8), (0, 0, 104)], 1.3, 'Chrome', BRASS, seg=10); m.lathe([[1.4, 100], [6, 103], [18, 104.6], [20, 105], [20, 109], [19.4, 109]], 'Plain', (.70, .66, .54), seg=28); m.lathe([[.1, 106.4], [19.6, 106.4]], 'Plain', (.42, .34, .22), seg=28, cap=False)
    for i in range(26): a = i * 6.2832 / 26; m.tube(curve([(19 * math.cos(a), 19 * math.sin(a), 107), (19 * math.cos(a), 19 * math.sin(a), 140), (15 * math.cos(a), 15 * math.sin(a), 153), (2 * math.cos(a), 2 * math.sin(a), 160)], 3), .16, 'Chrome', BRASS, seg=4)
    m.tube([(0, -18.6, 124), (0, 18.6, 124)], .7, 'Pine', BIRCH, seg=6); m.ball((0, 3, 129), (2.8, 2.4, 4.4), 'Plain', (.20, .50, .58), seg=12, rings=8); m.ball((-1.2, 3, 134), 2.1, 'Plain', (.70, .66, .24), seg=10, rings=8); m.tube([(1.4, 3, 126), (4.4, 3, 116)], [1.1, .3], 'Plain', (.10, .24, .40), seg=6)
    def cl(u, v):       # the cloth: over the dome, down, and pushed up on the side of the glass
        a = 6.2832 * u; t = v * 52; fo = min(1, max(0, (t - 18) / 30)); q = 22 * math.sin(min(1.5, t / 13.5)) if t < 20 else 22; q = q + fo * (2.0 + 1.9 * math.sin(9 * a + 1) + 1.1 * math.sin(14 * a + v * 3)) if t > 18 else q; z = 163 - (15 * (1 - math.cos(min(1.5708, t / 15))) if t < 23.6 else 15 + (t - 23.6)); lift = 26 * math.exp(-((a - 3.14) / .62) ** 2) * v ** 2.5; return (q * math.cos(a), q * math.sin(a), z + lift)
    cloth(m, cl, 48, 14, 'Canvas', (.30, .36, .50), (140, 52), .3); m.tube([(0, 0, 160), (0, 0, 168)], .5, 'Chrome', BRASS, seg=6); m.tube([(1.8 * math.cos(a), 0, 169.6 + 1.8 * math.sin(a)) for a in np.linspace(0, 6.28, 13)[:-1]], .4, 'Chrome', BRASS, seg=5, closed=True)

# ---------------------------------------------------------------- tables, piano, cart, television
def tables():
    for name, a, b in (('Home_Table', 62, 46), ('Home_TableB', 50, 50)):
        m = Model(name); m.box((-b, -a, 71), (b, a, 74.6), 'Enamel', (.90, .80, .64), 1.2, seg=3, along=1); m.box((-b + 6, -a + 6, 65), (b - 6, a - 6, 71), 'Pine', (.44, .30, .19), .4, along=1); [m.tube([(x * (b - 7), y * (a - 7), 0), (x * (b - 8), y * (a - 8), 66)], [1.7, 2.6], 'Pine', BIRCH, seg=8) for x in (-1, 1) for y in (-1, 1)]
    j = Model('Home_Jigsaw'); lying(j, 0, 0, .34, 62, 46.5, 'sea', 180); [j.box(a, b, 'Plain', (.30, .26, .20), 0) for a, b in (((-23.2, -31, .02), (23.2, 31, .3)),)]; r = random.Random(6); u0, v0, u1, v1 = SPOT['sea']; cw, ch = (u1 - u0) / 32, (v1 - v0) / 24
    for i, (x, y) in enumerate(((-29, -6), (-31, 4), (-28, 15), (30, 22))):      # four pieces lie ready; there are five holes
        a = r.uniform(0, 6.3); q = [(x + 1.25 * math.cos(a + t), y + 1.25 * math.sin(a + t)) for t in (.785, 2.356, 3.927, 5.498)]; uu, vv = u0 + cw * (4 + 5 * i), v0 + ch * 6; j.add([(p, s, .02) for p, s in q] + [(p, s, .34) for p, s in q], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'Plain', (.3, .26, .2)); j.add([(p, s, .35) for p, s in q], [[0, 1, 2, 3]], 'Home', uv=[[(uu, vv), (uu + cw, vv), (uu + cw, vv + ch), (uu, vv + ch)]])
    j.at((4, 47, 0), (0, 0, 14)); j.box((-13, -10, 0), (13, 10, 4), 'Plain', (.24, .33, .28), .2); j.box((-12.4, -9.4, 4.02), (12.4, 9.4, 4.1), 'Plain', (.12, .10, .08), 0); j.at((-14, 50, 4.6), (0, 9, 24)); j.box((-13.4, -10.4, -.9), (13.4, 10.4, .8), 'Plain', (.24, .33, .28), .2); lying(j, 0, 0, .9, 26.4, 20.4, 'lid', 180); j.at((26, -44, 0)); cup_(j, (.62, .44, .36), .3); j.at((-21, -47, .3), (0, 0, 40)); [j.tube([(5.6 * math.cos(t) * .55 + e * 3.4, 2.6 * math.sin(t) + 0, .4) for t in np.linspace(0, 6.28, 15)[:-1]], .22, 'Plain', (.24, .12, .08), seg=5, closed=True) for e in (-1, 1)]; [j.tube([(e * 6.4, 0, .4), (e * 6.8, -5, .9), (e * 5.8, -12, .4)], .22, 'Plain', (.24, .12, .08), seg=5) for e in (-1, 1)]; j.at()
    b = Model('Home_BingoGame'); r = random.Random(12)
    for i, (x, y, a) in enumerate(((-30, -3, 180), (30, 4, 0), (2, -31, 90), (-3, 30, -90))):
        u0, v0, u1, v1 = SPOT['cards']; q = (u0 + (u1 - u0) * .5 * (i % 2) + .001, v1 - (v1 - v0) * .5 * (i // 2 + 1) + .001, u0 + (u1 - u0) * .5 * (i % 2 + 1) - .001, v1 - (v1 - v0) * .5 * (i // 2) - .001); b.at((x, y, .05), (0, 0, a + r.uniform(-7, 7))); b.box((-10, -13.4, 0), (10, 13.4, .25), 'Plain', (.6, .58, .5), 0); b.card([(-9.6, -13, .3), (-9.6, 13, .3), (9.6, 13, .3), (9.6, -13, .3)], 'Home', q)
        for _ in range(8): b.at((x + r.uniform(-8, 8), y + r.uniform(-9, 9), .32)); b.lathe([[.95, 0], [1, .2], [.1, .24]], 'Plain', ((.50, .05, .05), (.06, .16, .40), (.08, .32, .14), (.55, .36, .04))[i], seg=10, cap=False)
    b.at((26, -30, 0)); [b.tube([(-7, s * 9, 0), (-1, s * 9, 14), (7, s * 9, 0)], .5, 'Chrome', BRASS, seg=6) for s in (-1, 1)]; b.tube([(-1, -9, 14), (-1, 12, 14), (-1, 12, 9)], .5, 'Chrome', BRASS, seg=6)
    for i in range(12): a = i * math.pi / 12; b.tube([(-1 + 8 * math.cos(a) * math.cos(t), 8 * math.sin(t), 14 + 8 * math.sin(a) * math.cos(t)) for t in np.linspace(0, 6.283, 21)[:-1]], .14, 'Chrome', BRASS, seg=4, closed=True)
    [b.ball((-1 + r.uniform(-4, 4), r.uniform(-4, 4), 8.6 + r.uniform(0, 3)), 1.1, 'Plain', (.76, .72, .62), seg=8, rings=6) for _ in range(14)]; b.at()
    for i, (x, y) in enumerate(((40, -20), (-20, 40))): b.at((x, y, 0), (0, 0, 70 * i)); cup_(b, ((.40, .50, .46), (.70, .62, .46))[i], .1 + .5 * i)
    b.at()
def cup_(m, t, full=.5):
    m.lathe([[2.8, 0], [3.2, .3], [4, 4], [4.2, 8], [3.9, 8], [3.6, 4], [2.6, .8], [.1, .7]], 'Plain', t, seg=20, cap=False); m.lathe([[.1, 1.4 + 5 * full], [3.3 + .4 * full, 1.4 + 5 * full]], 'Plain', (.10, .05, .02), seg=16, cap=False); m.tube(curve([(3.9, 0, 6.6), (6.6, 0, 6.2), (6.8, 0, 3.4), (3.8, 0, 2.2)], 4), .5, 'Plain', t, seg=6)

def piano():
    """An upright, 146 wide, 58 deep, 118 high. Zero is the middle of its back on the floor, it looks to +y. Its lid is up; one key stays down."""
    m = Model('Home_Piano'); K = (.30, .17, .10); P_ = 'Pine'
    for s in (-1, 1): m.box((s * 73, 0, 0), (s * 69, 30, 116), P_, K, .8, along=2); m.box((s * 73, 28, 56), (s * 67, 58, 72), P_, K, 1.2, seg=3, along=1); m.box((s * 73, 26, 0), (s * 67, 58, 7), P_, K, 1, seg=2, along=1); m.lathe([[3, 7], [3.4, 10], [2.2, 16], [3.4, 34], [2.4, 48], [3.6, 54], [3.6, 57]], P_, K, seg=16) if m.at((s * 70, 52, 0)) else 0; m.at()
    m.box((-69, 2, 4), (69, 24, 114), P_, tuple(.7 * c for c in K), .3, along=0); m.box((-74.5, -1, 116), (74.5, 32, 119), P_, K, 1, seg=3, along=0); m.box((-66, 24, 8), (66, 26.4, 52), P_, tuple(1.1 * c for c in K), .5, along=0); m.box((-68, 24, 58), (68, 56, 64), P_, K, .6, along=0); m.box((-68, 55, 60), (68, 57.4, 67.4), P_, K, .6, along=0)
    m.box((-66, 24, 76), (66, 26, 112), P_, tuple(1.1 * c for c in K), .5, along=0); m.at((0, 27.4, 72), (8, 0, 0)); m.box((-68, 0, 0), (68, 1.8, 22), P_, K, .6, along=0); m.at(); m.box((-34, 28, 95), (34, 33, 96.6), P_, K, .4, along=0)
    for i in range(52): x = -61 + i * 2.348; d = 1.0 if i == 23 else 0; m.box((x + .06, 38, 66 - d), (x + 2.28, 54.6, 68.2 - d), 'Plain', (.82, .77, .62), .15, seg=1)
    for i in range(51):
        if i % 7 not in (1, 4): x = -61 + (i + 1) * 2.348; m.box((x - .62, 38, 68), (x + .62, 48, 69.6), 'Plain', DARK, .2, seg=1)
    m.box((-66, 33, 64), (66, 38, 71), P_, K, .4, along=0); m.box((-61.4, 37.4, 68), (61.4, 38.4, 69), 'Canvas', (.40, .05, .05), .1); [m.tube([(x, 30, 5), (x, 42, 4), (x, 45, 3.4)], [.9, 1.2, 1.4], 'Chrome', BRASS, seg=8) for x in (-7, 7)]
    m.at((-2, 33.6, 97), (-12, 0, 0)); m.box((-21, -.5, 0), (21, .1, 21), 'Plain', (.6, .56, .48), .1); [HP(m, [(x, .2, .6), (x + 20, .2, .6), (x + 20, .2, 20.6), (x, .2, 20.6)], 'hymn') for x in (-20.4, .2)]; m.at()
    # on top: a runner, cards, a small tree, the metronome
    m.sheet(lambda u, v: (-62 + 124 * u, 3 + 34 * v if v < .85 else 31.9 + 1.2, 119.4 + .2 * math.sin(40 * u) if v < .85 else 119 - 40 * (v - .85) - 1.2 * abs(math.sin(u * 40))), 48, 12, 'Knit', (.82, .78, .66), size=(124, 40), two=True)
    for i, (x, a) in enumerate(((-50, 10), (-32, -8), (30, 6))): m.at((x, 16, 119.6), (0, 0, a)); [m.sheet(lambda u, v: ((u - .5) * 13, e * (5 * (1 - v)), 17.6 * v), 1, 1, 'Plain', (.70, .66, .56), size=(13, 18), smooth=False, two=True) for e in (-1, 1)]; HP(m, [(-6.5, 5.15, 0), (6.5, 5.15, 0), (6.5, .15, 17.6), (-6.5, .15, 17.6)], 'xmas%d' % i)
    m.at((2, 15, 119.6)); m.lathe([[5, 0], [6, 1], [5.4, 5], [.1, 5]], 'Canvas', (.44, .08, .06), seg=16, cap=False); r = random.Random(8)
    for i in range(170): z = 6 + 34 * (i / 170) ** .9; q = 11.5 * (1 - (z - 5) / 38); a = i * 2.4; m.tube([(.4 * math.cos(a), .4 * math.sin(a), z + 1.2), (q * math.cos(a), q * math.sin(a), z - 1.6)], [.9, .12], 'Plain', (.05, r.uniform(.10, .18), .07), seg=3)
    [m.ball((q * math.cos(a), q * math.sin(a), z), 1.2, 'Chrome', c, seg=8, rings=6) for q, a, z, c in [(10.6 * (1 - (z - 5) / 38), i * 2.0, z, ((.6, .06, .05), (.65, .48, .16))[i % 2]) for i, z in enumerate(np.linspace(8, 34, 13))]]; m.at((56, 15, 119.6)); m.lathe([[7, 0], [7, 2], [3, 20], [.1, 21]], P_, K, seg=4, cap=False); m.at()
    s = Model('Home_Stool'); s.lathe([[17, 44], [18, 45], [18, 48], [16, 50.4], [.1, 51]], 'Canvas', (.33, .16, .17), seg=28, cap=False); s.lathe([[.1, 42], [16, 42], [17, 44]], 'Pine', K, seg=28, cap=False); s.tube([(0, 0, 14), (0, 0, 43)], 2.2, 'Steel', ALU, seg=10); [s.tube(curve([(2 * math.cos(a), 2 * math.sin(a), 18), (11 * math.cos(a), 11 * math.sin(a), 15), (19 * math.cos(a), 19 * math.sin(a), 2)], 4), [2.4, 2.3, 2.2, 2, 1.9, 1.8, 1.8, 1.9, 2.1], 'Pine', K, seg=8) for a in np.arange(4) * 1.5708 + .78]

def cart():
    """The medicine cart, left in the middle of its round. It looks to -y; zero: middle, floor. 62 wide, 46 deep."""
    m = Model('Home_Cart'); C, B_ = (.70, .72, .68), (.20, .36, .42); m.box((-30, -21, 14), (30, 23, 96), 'Enamel', C, 1.2, seg=3, along=2); m.box((-33, -24, 96), (33, 25, 99), 'Plain', B_, 1.4, seg=3); [m.box(a, b, 'Plain', B_, .8, seg=2) for a, b in (((-33, 23, 99), (33, 25, 103)), ((-33, -24, 99), (-31, 25, 102)), ((31, -24, 99), (33, 25, 102)))]
    z = 17
    for i, h in enumerate((22, 18, 12, 12, 12)): o = 9 if i == 4 else 0; m.box((-28.4, -22.6 - o, z), (28.4, -20.4 - o, z + h - 1), 'Enamel', B_ if i < 2 else C, .5, seg=2); m.box((-24, -24.4 - o, z + h - 4.4), (24, -22.2 - o, z + h - 2.4), 'Plain', DARK, .5); o and (m.box((-27, -21 - o, z + 1), (27, -20, z + 2), 'Enamel', C, 0), [m.box((s * 27 - .5, -21 - o, z + 1), (s * 27 + .5, -20, z + h - 3), 'Enamel', C, 0) for s in (-1, 1)], side(m, 1, 0, z + 3, 34, 5, 'pills', -22.9 - o)); z += h
    [castor(m, x, y, 6, 15, x + y * .3) for x in (-25, 25) for y in (-16, 18)]; m.tube(curve([(33, -18, 88), (39, -17, 90), (39, 18, 90), (33, 19, 88)], 4), 1.2, 'Chrome', seg=8); m.box((-40, -12, 60), (-31, 14, 84), 'Plain', (.42, .10, .08), 1, seg=2)
    r = random.Random(5)
    for i in range(9):      # little paper cups with a number, nine of them; nobody has come for theirs
        x, y = -24 + 9 * (i % 5), -14 + 11 * (i // 5); m.at((x, y, 99.1)); m.lathe([[1.6, 0], [2.4, 3.4], [2.5, 3.5], [2.2, 3.4], [1.5, .4], [.1, .4]], 'Plain', (.80, .78, .72), seg=14, cap=False); [m.ball((r.uniform(-.9, .9), r.uniform(-.9, .9), .8), (.5, .5, .3), 'Plain', r.choice(((.60, .16, .12), (.74, .72, .62), (.20, .34, .56))), seg=6, rings=4) for _ in range(3)]
    m.at((22, 2, 99.2), (0, 0, 8)); m.box((-9, -13, 0), (9, 13, .5), 'Pine', (.40, .27, .16), .15); HP(m, [(8.4, 11.6, .6), (-8.4, 11.6, .6), (-8.4, -11.6, .6), (8.4, -11.6, .6)][2:] + [(8.4, 11.6, .6), (-8.4, 11.6, .6)], 'chart'); m.box((-4, 10.6, .4), (4, 13, 1.4), 'Chrome', bevel=.3); m.at((14, 18, 99.1)); m.lathe([[4, 0], [4.4, .6], [5, 17], [4.6, 17], [4, 1], [.1, .9]], 'Glass', seg=20, cap=False); m.lathe([[4, .8], [4.4, 7], [.1, 7]], 'Glass', seg=18, cap=False); m.at()

def tv():
    """What they used to look at. On a low bookcase against the back wall; zero: middle of the back on the floor, it looks to -x."""
    m = Model('Home_TV'); m.box((-38, -70, 5), (0, 70, 8), 'Pine', BIRCH, .4, along=1); m.box((-36, -68, 0), (-2, 68, 5), 'Pine', (.4, .27, .17), .2); m.box((-40, -73, 58), (0, 73, 61.4), 'Pine', BIRCH, 1, seg=3, along=1); m.box((-37, -70, 32), (0, 70, 34.4), 'Pine', BIRCH, .3, along=1); [m.box((-38, y - 1.4, 5), (0, y + 1.4, 58), 'Pine', BIRCH, .4, along=2) for y in (-70, -1, 70)]; m.box((-2, -70, 5), (-.6, 70, 58), 'Pine', (.5, .35, .22), 0)
    r = random.Random(3); T_ = ((.42, .12, .10), (.14, .24, .34), (.56, .46, .26), (.16, .30, .22), (.40, .36, .32), (.34, .20, .30))
    for z in (8, 34.4):
        for y0, y1 in ((-67, -4), (3, 67)):
            y = y0
            while y < y1 - r.uniform(4, 22): w, h, d = r.uniform(2, 5.6), r.uniform(15, 21.6), r.uniform(12, 16); m.box((-33 + (16 - d) + r.uniform(-2, 1), y, z), (-33 + 16, y + w, z + h), 'Plain', r.choice(T_), .3, seg=1); y += w + .15
    for i, t in enumerate(((.50, .16, .12), (.16, .30, .44), (.60, .50, .20))): m.box((-34 + i, 38 + i, 34.6 + 4.2 * i), (-6 + i, 66 - 2 * i, 38.6 + 4.2 * i), 'Plain', t, .2)       # board games
    m.box((-24, -20, 61.4), (-8, 20, 63), 'Plain', DARK, .6); m.box((-18, -4, 62), (-13, 4, 72), 'Plain', DARK, .6); m.box((-19, -56, 70), (-13, 56, 134), 'Plain', DARK, 1, seg=2); HP(m, [(-19.2, -54.4, 72.4), (-19.2, 54.4, 72.4), (-19.2, 54.4, 132.6), (-19.2, -54.4, 132.6)], 'tv'); m.box((-19.35, -54.4, 72.4), (-19.25, 54.4, 132.6), 'Glass', bevel=0); m.box((-19.4, 50, 70.8), (-19, 51, 71.4), 'HomeStandby', bevel=0); m.box((-30, 34, 61.5), (-26, 50, 63.4), 'Plain', DARK, .6)
    s = Model('Home_Slippers')      # still where his chair stood, side by side, toes to the television
    for e in (-1, 1): s.at((0, e * 5.6, 0), (0, 0, e * 2)); s.sheet(lambda u, v: (-13 + 27 * u, 4.7 * (math.sin(math.pi * min(1, .12 + u * .96)) ** .45) * math.cos(math.pi * v) * (1 - .08 * (u < .4)), .9 + (max(0, math.sin(math.pi * v)) ** .6) * (7 * math.exp(-((u - .55) / .20) ** 2) + 3.4 * (u > .5) * (1 - u) * 1.4 if u > .40 else .2)), 22, 12, 'Canvas', (.28, .10, .09), size=(27, 16), two=True); s.box((-13, -4.4, 0), (13, 4.4, 1.1), 'Plain', (.16, .10, .06), .5); s.tube([(-2.4, 4.5 * math.cos(t), 1.4 + 6.4 * math.sin(t) ** .7) for t in np.linspace(.05, 3.09, 13)], .9, 'Canvas', (.70, .62, .50), seg=6)
    s.at()

# ---------------------------------------------------------------- walls and floor
def onwalls():
    m = Model('Home_Walls')
    def board(s, x, z0, w, h, k, t=BIRCH): y = s * W; m.box((x - w / 2 - 2, y, z0 - 2), (x + w / 2 + 2, y - s * 1.8, z0 + h + 2), 'Pine', t, .6, along=0); side(m, s, x, z0, w, h, k, y - s * 2.0)
    board(-1, 196, 112, 62, 87, 'today'); board(-1, 318, 112, 122, 115, 'calendar'); board(1, 270, 140, 168, 63, 'bingo', (.34, .22, .14)); side(m, -1, 110, 146, 30, 20, 'plan', -W + .4)
    m.box((101, -W, 118), (119, -W + 8, 132), 'Plain', (.72, .72, .68), 1.4, seg=3); m.box((106, -W, 109), (114, -W + 7, 119), 'Plain', (.55, .60, .60), 1)      # soap for the hands of visitors
    # the eight of them, in frames, over the piano
    for i in range(8): x, z = 446 + 42 * (i % 4) + (i % 3 - 1) * .7, 176 - 40 * (i // 4) + 14; a = (i * 7 % 5 - 2) * .5; m.at((x, -W, z), (0, a, 0)); m.box((-13.6, 0, -16.6), (13.6, 1.6, 16.6), 'Pine', (.40, .25, .15), .5, along=2); HP(m, [(-12, 1.75, -15), (12, 1.75, -15), (12, 1.75, 15), (-12, 1.75, 15)], 'photo%d' % i); m.at()
    side(m, 1, 500, 224, 60, 16, 'rooms', W - .3); side(m, 1, 398, 122, 12, 12, 'four', W - .6); m.box((391.6, W - .3, 121.6), (404.4, W, 134.4), 'Plain', DARK, 0)
    back(m, L - .4, 120, 128, 72, 48, 'wish'); side(m, -1, 640, 130, 45, 12, 'nurse', -W + .4)
    # chains of coloured paper from corner to corner of the front wall, made by the children of Grade 2
    r = random.Random(2); T_ = ((.52, .08, .07), (.10, .30, .16), (.62, .50, .18))
    for (A, B, dip) in (((3, -350, 262), (3, 60, 262), 20), ((3, 60, 262), (3, 480, 262), 24), ((40, W - 3, 262), (430, W - 3, 262), 22)):
        n = int(math.dist(A, B) / 6.4)
        for i in range(n):
            t = (i + .5) / n; p = [A[q] + (B[q] - A[q]) * t for q in range(3)]; p[2] -= dip * 4 * t * (1 - t); d = Vector((B[0] - A[0], B[1] - A[1], -dip * 4 * (1 - 2 * t))).normalized(); o = Vector((1, 0, 0)) if abs(d.x) < .5 else Vector((0, -1, 0)); e = Vector((0, 0, 1)) if i % 2 else o; f_ = o if i % 2 else Vector((0, 0, 1)); P_ = [Vector(p) + o * 3.4 + d * 4.3 * math.cos(a) + e * 2.9 * math.sin(a) for a in np.linspace(0, 6.283, 13)[:-1]]; m.add([tuple(v + f_ * s) for v in P_ for s in (-.8, .8)], [[2 * j, (2 * j + 2) % 24, (2 * j + 3) % 24, 2 * j + 1] for j in range(12)], 'Plain', T_[i % 3], smooth=True)
    # the clock, a call cord by the bed, a smoke alarm, sockets
    c = Model('Home_Clock'); c.at((0, 0, 0), (0, -90, 0)); c.lathe([[17, 0], [18, .6], [18, 3], [17, 4], [16.4, 3.2]], 'Pine', BIRCH, seg=36); c.lathe([[16.6, 3.1], [.1, 3.1]], 'Plain', WHITE, seg=36, cap=False); [c.box((13.6 * math.cos(q) - .5, 13.6 * math.sin(q) - .5, 3.1), (13.6 * math.cos(q) + .5, 13.6 * math.sin(q) + .5, 3.35), 'Plain', DARK, 0) for q in np.arange(12) * math.pi / 6]; c.at()
    for q, l, w in ((6 * 30 + 10, 8.6, .6), (4 * 30, 13, .42)): q = math.radians(q); d = (math.sin(q), math.cos(q)); c.tube([(-3.8, -d[0] * 2, -d[1] * 2), (-3.8, d[0] * l, d[1] * l)], w, 'Plain', DARK, seg=6)
    m.tube(curve([(330, W - 1, 122), (328, W - 5, 104), (322, W - 8, 88), (318, W - 14, 80)], 5), .35, 'Plain', WHITE, seg=5); m.box((326, W - 1, 118), (334, W, 130), 'Plain', WHITE, .3); m.box((316, W - 16, 78), (320, W - 12, 85), 'Plain', (.60, .10, .08), .8)
    for x in (420, 610, 760): m.box((x - 3.6, -W, 28), (x + 3.6, -W + .8, 40), 'Plain', CREAM, .2)
    m.box((.2, -372, 118), (1.2, -364, 130), 'Plain', CREAM, .2); m.box((1, -369.4, 122), (2.2, -366.6, 127), 'Plain', CREAM, .3)

def onfloor():
    r = random.Random(9); blown('Home_Blown', DOOR[0] + 4, DOOR[1] - 4, 92, x0=1, seed=9, high=.8); n = Model('Home_Mat'); n.box((12, DOOR[0] - 2, .1), (84, DOOR[1] + 2, 1.0), 'Plain', DARK, .3); [n.box((13.5 + 4.2 * i, DOOR[0], .9), (15.8 + 4.2 * i, DOOR[1], 1.6), 'Canvas', (.16, .10, .06), .2, seg=1) for i in range(17)]
    d = Model('Home_Dirt')
    for i, (x, y, w, k, q) in enumerate(((150, -420, 170, 'dirtA', 20), (270, -400, 150, 'dirtB', 80), (500, 420, 170, 'dirtA', 140), (470, 200, 150, 'dirtB', 10), (640, -110, 200, 'dirtA', 60))): lying(d, x, y, .12 + .02 * i, w, w, k, q)
    steps(d, 'Home', SPOT['step'], [(100, -430), (190, -412), (300, -372), (380, -300)], r, gap=70, z=.34, size=(11, 28))
    was = [(560, -250), (600, -150), (575, -20), (600, 70), (560, 190), (690, -210), (705, -40), (690, 100)]       # where each chair used to stand; two lines from there to where it is now
    for i, ((p, yaw, *_), (x, y)) in enumerate(zip(SEATS, was)):
        dx, dy = p[0] + 30 - x, p[1] - y; l = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx))
        if i in (1, 4, 6): continue         # these came on wheels, or were lifted
        for e in (-1, 1):
            Q = [(x + dx * t - dy / l * (24 * e + b * math.sin(3.1 * t)), y + dy * t + dx / l * (24 * e + b * math.sin(3.1 * t))) for b in (10 - 5 * i % 23,) for t in np.linspace(0, 1, 5)]
            for j, (p0, p1) in enumerate(zip(Q, Q[1:])):
                if (i + j + (e > 0)) % 4: lying_long(d, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, .20 + .012 * i + .003 * j, math.dist(p0, p1) * 1.06, 5, math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])))
    # paper that fell off the board, a sock
    s = Model('Home_Bits'); s.at((410, -330, .3), (0, 0, 40)); HP(s, [(-10, -8, 0), (-10, 8, .3), (10, 8, 0), (10, -8, .6)], 'xmas1'); s.at()
def lying_long(m, x, y, z, l, w, yaw): c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); HP(m, [q(l / 2, w / 2), q(-l / 2, w / 2), q(-l / 2, -w / 2), q(l / 2, -w / 2)], 'drag')

def smooth():
    """The walls of a home that was in use last week: painted board, no chips. The surface of small things, six times as large."""
    k = SIZE['Plain'] / SIZE['Plaster']
    for m in MODELS.values():
        if 'Plaster' not in m.mats: continue
        i = m.mats.index('Plaster')
        for f in m.bm.faces:
            if f.material_index != i: continue
            for l in f.loops: c = l[m.col]; l[m.uv].uv *= k; l[m.col] = (c[0] * .64, c[1] * .60, c[2] * .51, 1)

def build():
    shell(); handrails(); windows(); door(); chairs(); blankets(); bed4(); chest(); cage(); tables(); piano(); cart(); tv(); onwalls(); onfloor(); radiator('Home_Radiator'); hospital.wheelchair()
    nx = math.ceil(L / 61); ny = math.ceil(2 * W / 61); X, D = L / nx, 2 * W / ny; lamps_ = [(3, 2, 1), (3, 9, 1), (3, 14, 0), (10, 2, 0), (10, 9, 0), (10, 14, 2)]; ceiling('Home_Ceiling', L, W, H, holes=[(i + k, j) for i, j, _ in lamps_ for k in (0, 1)], wet=((12, 5), (13, 5), (12, 6)), seed=7, dirt=1.08); troffer('Home_TrofferLit', 'HomeTube', w=2 * X - 2, d=D - 2).box((-X + 5, -D / 2 + 5, 1.6), (X - 5, D / 2 - 5, 2.2), 'HomePane', bevel=0); troffer('Home_Troffer', w=2 * X - 2, d=D - 2)
    for n in ('Shell', 'Rails', 'Frames', 'Glass', 'Frost', 'SillSnow', 'Curtains', 'Flakes', 'Walls', 'Ceiling', 'Blown', 'Mat', 'Dirt', 'Bits', 'Bed', 'Cover', 'Knitting'): place('Home_' + n)
    for k, (i, j, on) in enumerate(lamps_): place('Home_Troffer' + ('Lit' if on else ''), ((i + 1) * X, -W + (j + .5) * D, H), 0, 'ceiling_lamp%d' % (k + 1))
    place('Home_TrofferLit', (500, 690, 246), 90, 'hall_lamp'); place('Home_Door', (-7, DOOR[0] + 1.3, 0), 0, 'front_door')
    for i, (p, yaw, z, chair, who) in enumerate(SEATS):
        if chair: place(chair, (*p, 0), yaw, 'chair%d' % (i + 1))
    place('Home_Knees0', (*SEATS[0][0], 0), SEATS[0][1]); place('Home_Knees1', (*SEATS[1][0], 2), SEATS[1][1]); place('Home_Knees0', (*SEATS[4][0], 2), SEATS[4][1]); place('Home_Knees1', (*SEATS[6][0], 0), SEATS[6][1])
    for i, y in enumerate((-110, 55, 220)): place('Home_Radiator', (2, y - 5, 0), 0)
    place('Home_Walker', (246, -86, 0), 160, 'walker1'); place('Home_Walker', (238, 296, 0), 205, 'walker2'); place('Home_Walker', (548, 600, 0), 262)
    place('Home_Chest', (404, W - 1, 0), 0, 'cotton_drawer'); place('Home_Dish', (402, W - 27, 74.7), 4, 'hearing_aids'); place('Home_OnChest', (404, W - 1, 74.7), 0); place('Home_Basket', (222, 372, 0), 30, 'wool_basket'); place('Home_Cage', (62, 462, 0), 0, 'cage')
    place('Home_Table', (636, -110, 0), 8); place('Home_Jigsaw', (636, -110, 74.7), 11, 'jigsaw'); place('Home_Chair', (716, -96, 0), 184); place('Home_Chair', (566, -150, 0), 42); place('Home_TableB', (670, 190, 0), -6); place('Home_BingoGame', (670, 190, 74.7), -4); [place('Home_Chair', p, a) for p, a in (((604, 184, 0), 4), ((744, 214, 0), 196), ((664, 266, 0), 262))]
    place('Home_Piano', (508, -W + 1, 0), 0, 'piano'); place('Home_Stool', (520, -W + 84, 0), 20); place('Home_Cart', (646, 440, 0), -7, 'med_cart'); place('Home_TV', (L - 1, -40, 0), 0, 'television'); place('Home_Slippers', (612, 42, 0), 5, 'slippers'); place('Home_Clock', (L - .1, 60, 226), 0, 'clock'); smooth(); fewer({'Enamel': 'Plain', 'Plaster': 'Plain'})

WARM, SOFT, COLD, RED = (1, .74, .46), (1, .82, .62), (.40, .58, 1), (1, .10, .05)
GAME_LIGHTS = [light((240, 60, 256), 60, 760, WARM, .3, True, to=(240, 60, 0), cone=74, stutter=11), light((240, -350, 256), 52, 620, WARM, .3, True, to=(240, -370, 0), cone=74), light((240, 60, 222), 11, 620, SOFT, .05), light((330, -350, 200), 6.5, 420, SOFT, .05), light((660, 370, 252), 34, 560, WARM, .3, True, to=(650, 360, 0), cone=70, flicker=.25),
               light((330, 330, 200), 6, 380, SOFT, .05), light((640, -140, 210), 4.5, 460, (1, .78, .60), .05), light((44, 40, 176), 5, 420, COLD, .05), light((500, 700, 226), 13, 420, WARM, .2), light((500, 1105, 224), 5, 330, RED, .5)]
STAGE = {'on': True, 'origin': [0, 780000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [270, -392],
         'spots': [{'at': p} for p in ([214, -326], [120, -436], [330, -462], [250, -466], [402, -420], [366, -330], [470, -340], [60, -340])],
         'shots': [{'from': [828, -424, 158], 'look': [70, 170, 140], 'fov': 66}, {'from': [482, 252, 146], 'look': [318, 470, 106], 'fov': 66}, {'from': [548, -170, 152], 'look': [170, -440, 146], 'fov': 62}, {'from': [30, -352, 146], 'look': [250, 420, 130], 'fov': 62}],
         'crowd': [{'who': who, 'at': [*p, z - 45], 'yaw': yaw, 'move': 'hall_sit'} for p, yaw, z, _, who in SEATS],
         'trees': {'seed': 83, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1414, 1814, 2080]], 'clear': []}, 'dry': [[-14, -514, -20, 914, 1180, 330]], 'sound': {'wind': .28}}
EXTRA = [(p, yaw, z) for p, yaw, z, *_ in SEATS]          # nobody else comes to this one; a stranger would have (520, -300)
SHOTS = {'near_dish': ((420, 420, 122), (402, 478, 76), 56, .6), 'near_jigsaw': ((560, -110, 138), (640, -104, 74), 60, .5), 'near_board': ((420, -300, 150), (270, -500, 158), 60, .5), 'near_cage': ((190, 330, 150), (50, 470, 126), 60, .7), 'near_cart': ((560, 350, 140), (650, 450, 84), 62, .6), 'near_piano': ((400, -330, 140), (520, -480, 90), 66, .7), 'back': ((330, -60, 150), (880, 20, 90), 76, .6), 'hall': ((490, 330, 150), (500, 900, 110), 64, .7),
         'near_chairs': ((420, 40, 140), (200, -120, 70), 64, .5), 'near_bed': ((400, 330, 130), (260, 460, 70), 64, .5), 'outside': ((-420, 60, 170), (100, 20, 140), 80, .5), 'near_door': ((330, -260, 150), (0, -440, 110), 64, .7)}
run(globals())
