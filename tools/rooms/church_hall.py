"""The church hall of the town meeting. x 0 (the doors) to 1100 (the clerk's wall), y -340 to 340, z up; centimetres. Everybody faces +x.
python church_hall.py look <picture,...>   pictures into <work>/out/hall_<picture>.jpg
python export.py church_hall               models, surfaces and layout
The back rows are coats: each hangs on a lath tied to a chair back, with a hat on top of the lath. In the dark they pass for people."""
import sys, math, random
import numpy as np
from kit import *
from hall_signs import SPOT, NAMES
from diner import wall
L, W, H = 1100, 340, 340
CREAM, GREEN, BROWN, DARK, WHITE, TIN = (0.92, 0.90, 0.82), (0.20, 0.27, 0.23), (0.42, 0.30, 0.22), (0.022, 0.021, 0.022), (0.86, 0.84, 0.78), (0.10, 0.11, 0.11)
GLOW.update({'Bulb': ((1.0, 0.62, 0.30), 60.0), 'Opal': ((1.0, 0.70, 0.42), 2.6)})
WIN = [210, 520, 830]; LAMPS = [(640, -150), (640, 150), (300, 0)]
ROWS = [150, 260, 370]; SEATS = [112, 172, 232, 292, -112, -172, -232, -292]
HOLES = [(x - 42, x + 42, 128, 284) for x in WIN]

# ---------------------------------------------------------------- the building
def shell():
    m = Model('Hall_Shell')
    m.sheet(lambda u, v: (-12 + u * (L + 12), -W + v * 2 * W, 0), 16, 8, 'Planks', size=(L + 12, 2 * W), smooth=False, shift=(0, 0))
    m.add([(0, -W, H), (L, -W, H), (L, W, H), (0, W, H)], [[0, 1, 2, 3]], 'Bead', (0.72, 0.70, 0.62), shift=(0, 0))
    band = [(0, 92, 'Bead', GREEN), (92, 999, 'Bead', CREAM)]
    for a, b in ((-W - 12, -W), (W, W + 12)): wall(m, 1, a, b, 0, L, H + 2, HOLES, 'Bead', bands=band)
    wall(m, 0, L, L + 12, -W, W, H + 2, [], 'Bead', bands=band)
    wall(m, 0, -12, 0, -W, W, H + 2, [(-80, 80, 0, 230)], 'Bead', bands=band)
    for s in (-1, 1):       # skirting, rail, window frames
        y = lambda d: s * (W - d); m.box((0, y(0), 0), (L, y(2.4), 17), 'Wood', bevel=0.8, along=0); m.box((0, y(0), 90), (L, y(4), 95), 'Wood', bevel=1.2, along=0); m.box((0, y(0), 329), (L, y(6), 340), 'Wood', bevel=1.5, along=0)
        for x in WIN:
            a, b = x - 42, x + 42
            for x0, x1, z0, z1 in ((a - 8, a, 122, 292), (b, b + 8, 122, 292), (a - 10, b + 10, 284, 294)): m.box((x0, y(0), z0), (x1, y(2.6), z1), 'Wood', bevel=0.8, along=0 if x1 - x0 > 20 else 2)
            m.box((a - 12, y(-4), 123), (b + 12, y(9), 127.5), 'Wood', bevel=1.2, along=0)
            for x0, x1, z0, z1 in ((a, a + 4, 128, 284), (b - 4, b, 128, 284), (a, b, 128, 133), (a, b, 280, 284), (a, b, 203, 208), (x - 1.5, x + 1.5, 128, 284), (a, b, 167, 169.5), (a, b, 243, 245.5)): m.box((x0, y(-9), z0), (x1, y(-4), z1), 'Bead', (0.62, 0.60, 0.54), bevel=0.5, shift=(.2, .2))
            r = random.Random(x + s)        # snow on the sill outside
            m.sheet(lambda u, v, a=a, b=b, s=s: (a + (b - a) * u, s * (W + 9.5 + 9 * v), 128 + (7 + 5 * math.sin(4 * u + x)) * min(1, 9 * u, 9 * (1 - u)) * (1 - 0.7 * v)), 16, 4, 'Snow', size=(b - a, 9))
    for x, s in ((0, 1), (L, -1)):
        for a, b in (((-W, -90), (90, W)) if x == 0 else ((-W, W),)): m.box((x, a, 0), (x + s * 2.4, b, 17), 'Wood', bevel=0.8, along=1); m.box((x, a, 90), (x + s * 4, b, 95), 'Wood', bevel=1.2, along=1)
        m.box((x, -W, 329), (x + s * 6, W, 340), 'Wood', bevel=1.5, along=1)
    for a, b, z0, z1 in ((-90, -80, 0, 238), (80, 90, 0, 238), (-90, 90, 230, 240)): m.box((-13.5, a, z0), (2.4, b, z1), 'Wood', bevel=0.8, along=1 if b - a > 20 else 2)
    for x in (90, 300, 470, 640, 800, 970):      # tie beams, each with a pair of brackets
        m.box((x - 9, -W, 316), (x + 9, W, 339), 'Wood', (0.9, 0.9, 0.9), bevel=1.6, along=1)
        for s in (-1, 1): m.extrude([(s * W, 316), (s * W, 252), (s * (W - 7), 252), (s * (W - 50), 309), (s * (W - 50), 316)], 0, x - 6, x + 6, 'Wood', (0.9, 0.9, 0.9), along=None) if x not in WIN else None
    return m

def front():
    """What the first picture sees: weatherboards, the porch that carries the steeple, snow that has blown against the wall."""
    m = Model('Hall_Front'); PA = (0.60, 0.60, 0.57)
    def boards(y0, y1, z0, z1, x=-12, top=None):
        n = max(1, int(round((z1 - z0) / 13))); h = (z1 - z0) / n
        for i in range(n):
            z = z0 + i * h; a, b = (y0, y1) if top is None else (max(y0, -top(z + h * .5)), min(y1, top(z + h * .5)))
            if b - a > 3: m.add([(x - 3.0, a, z), (x - 3.0, b, z), (x - 1.0, b, z + h), (x - 1.0, a, z + h), (x, a, z), (x, b, z)], [[0, 1, 2, 3], [4, 5, 1, 0]], 'Enamel', PA, along=1)
    boards(-368, -90, -20, 344); boards(90, 368, -20, 344); boards(-90, 90, 240, 344); boards(-360, 360, 344, 590, top=lambda z: (592 - z) * 1.46)
    for s in (-1, 1): m.box((-17, s * 356, -20), (-10, s * 370, 344), 'Enamel', PA, bevel=0.8, along=2); m.box((-17, s * 90, -5), (-11, s * 101, 240), 'Enamel', PA, bevel=0.8, along=2)
    m.box((-18, -101, 240), (-11, 101, 253), 'Enamel', PA, bevel=0.8, along=1)
    for s in (-1, 1):       # the main roof, thick with snow
        m.sheet(lambda u, v, s=s: (-40 + 1180 * u, s * (395 * v), 612 - 268 * v), 6, 6, 'Plain', (0.05, 0.05, 0.05)); m.sheet(lambda u, v, s=s: (-46 + 1192 * u, s * (402 * v + 3 * math.sin(9 * u)), 636 - 268 * v + 5 * math.sin(11 * u + 3 * v) - 22 * v ** 14 - 24 * max(0, 1 - 40 * u)), 40, 12, 'Snow', size=(1190, 480))
    # porch: four posts, a deck, a small roof, and the foot of the steeple above it
    m.box((-112, -118, -9), (-12, 118, -0.5), 'Planks', (0.62, 0.62, 0.62), bevel=0.6, along=1); m.box((-150, -96, -14), (-110, 96, -5), 'Planks', (0.55, 0.55, 0.55), bevel=0.8, along=1)
    for s in (-1, 1):
        for x in (-104, -22): m.box((x - 6, s * 108 - 6, -8), (x + 6, s * 108 + 6, 262), 'Enamel', PA, bevel=1.2, along=2); m.box((x - 8, s * 108 - 8, 0), (x + 8, s * 108 + 8, 14), 'Enamel', PA, bevel=1)
        m.tube([(-104, s * 108, 84), (-22, s * 108, 84)], 2.6, 'Enamel', PA); [m.tube([(x, s * 108, 0), (x, s * 108, 84)], 1.4, 'Enamel', PA, seg=6) for x in range(-90, -30, 13)]
    m.box((-114, -120, 256), (-12, 120, 272), 'Enamel', PA, bevel=1.2, along=1); m.box((-112, -118, 252), (-14, 118, 256.5), 'Bead', (0.6, 0.6, 0.55), 0)
    m.box((-110, -92, 272), (-13, 92, 520), 'Enamel', PA, bevel=1, along=2); boards(-92, 92, 274, 520, -110)
    m.sheet(lambda u, v: (-124 + 114 * u, -128 + 256 * v, 272 + 15 * min(1, 7 * u, 7 * v, 7 * (1 - v)) ** .5 + 2.5 * math.sin(7 * v + 4 * u) - 4 * (u < .02)), 12, 24, 'Snow', size=(114, 256))
    m.card([(-119.2, -84, 284), (-119.2, 84, 284), (-119.2, 84, 320), (-119.2, -84, 320)], 'Hall', SPOT['door']); m.box((-119, -86, 282), (-109, 86, 322), 'Wood', bevel=0.8, along=1)
    def drift(u, v, s):
        y = s * (128 + 420 * u); h = (34 + 52 * u + 9 * math.sin(y * .021) + 5 * math.sin(y * .057)) * min(1, 6 * u) ** .7; return (-13 - (60 + 130 * u) * v, y, -8 + h * (1 - v) ** 1.6 + 1.5 * math.sin(y * .09 + 8 * v) * (1 - v) - 12 * v ** 3)
    for s in (-1, 1): m.sheet(lambda u, v, s=s: drift(u, v, s), 34, 12, 'Snow', size=(420, 160))
    for s in (-1, 1): m.sheet(lambda u, v, s=s: (-126 + 108 * u, s * (60 + 6 * math.sin(7 * u + s) + 42 * v), -1.4 + 7 * max(0, math.sin(math.pi * min(1, max(0, u)))) * max(0, math.sin(math.pi * (.06 + .8 * v))) + .9 * math.sin(9 * u + 5 * v) * v), 14, 6, 'Snow', size=(100, 40))      # what was swept off the way in
    return m

def leaf(name, s):
    """One of the two doors. Zero is its hinge, it reaches to s*y and stands folded back against the wall, its inner side to the street."""
    m = Model(name); box = m.box; m.box = lambda a, b, *k, **q: box((a[0], s * a[1], a[2]), (b[0], s * b[1], b[2]), *k, **q)
    for y0, y1, z0, z1 in ((0, 11, 1, 228), (68, 79, 1, 228), (0, 79, 1, 24), (0, 79, 104, 116), (0, 79, 216, 228)): m.box((-2.4, y0, z0), (2.4, y1, z1), 'Wood', bevel=0.7, along=1 if y1 - y0 > 20 else 2)
    m.box((-1, 10, 23), (1, 69, 105), 'Bead', GREEN, 0, shift=(0, 0)); m.box((-1, 10, 115), (1, 69, 217), 'Bead', GREEN, 0, shift=(0, 0)); m.add([(-1.6, s * 13, 26), (-1.6, s * 18, 26), (-1.6, s * 66, 102), (-1.6, s * 61, 102)], [[0, 1, 2, 3]], 'Wood', along=1)
    m.box((-5.6, 2, 99), (-3.6, 77, 103.5), 'Steel', (0.5, 0.5, 0.5), bevel=0.8); [m.box((-4, y - 2, 97), (-2, y + 2, 106), 'Steel', (0.4, 0.4, 0.4), bevel=0.4) for y in (8, 72)]
    for z in (30, 115, 200): m.box((-3.0, 0, z), (-2.2, 26, z + 4), 'Plain', DARK, 0.2)
    m.sheet(lambda u, v: (-2.4 - 5 * (1 - v) ** 2, s * (2 + 75 * u), 1 + (9 + 6 * math.sin(5 * u)) * v), 10, 3, 'Snow', size=(75, 10)); return m

def panes():
    g, f = Model('Hall_Glass'), Model('Hall_Frost')
    for s in (-1, 1):
        for x in WIN:
            y = s * (W + 6.6); g.box((x - 42, y - .2, 128), (x + 42, y + .2, 284), 'Glass', bevel=0); y = s * (W + 6.0)
            for a, b in ((x - 38, x - 1.5), (x + 1.5, x + 38)):
                for c, d in ((133, 167), (169.5, 203), (208, 243), (245.5, 280)): f.card([(a, y, c), (b, y, c), (b, y, d), (a, y, d)], 'Frost')

def blown():
    """Snow that came in at the door, deepest where the draught drops it, with a trodden way through."""
    m = Model('Hall_Blown'); r = np.random.default_rng(4); ph = r.uniform(0, 6.3, 8)
    def f(u, v):
        a = (v - .5) * 2; reach = 210 + 34 * math.sin(3 * a + ph[0]) + 20 * math.sin(8 * a + ph[1]); x = -14 + reach * u; y = a * (79 + 46 * min(1, 3 * u) * (1 - .5 * u))
        way = math.exp(-((y - (-20 + 5 * math.sin(x * .03))) / 24) ** 2); h = (1 - u) ** 1.3 * (2.6 + 6.5 * abs(a) ** 1.8 + 1.5 * math.sin(x * .07 + ph[2]) * math.sin(y * .06 + ph[3])) * (1 - .8 * way) + (.9 * math.sin(x * .13 + ph[4]) * math.sin(y * .11 + ph[5]) + .7 * math.sin(x * .31 + y * .12) * math.sin(y * .27) + .4 * math.sin(x * .7 + y * .5)) * u ** .5
        return (x, y, min(h + .5 - 2.6 * u ** 3 - 10 * max(0, abs(a) - .8) * (x > 6), 12) if x > 2 else .6 + max(0, h))
    m.sheet(f, 46, 36, 'Snow', size=(210, 200), two=True)
    for _ in range(40): x, a = r.uniform(80, 330), r.normal(0, 60); q = r.uniform(.4, 1.5); m.ball((x, a - 10, .1), (q * 1.7, q * 1.3, q * .35), 'Snow', seg=7, rings=4)

# ---------------------------------------------------------------- furniture
def chair():
    """A plain hall chair, 45 to the seat. Also for the chairs the acted scene brings (AWRDirector::AddChair)."""
    m = Model('Hall_Chair'); t = (1.0, 0.95, 0.9)
    def seat(u, v): x = -20 + 41 * u; y = (-20 - 1.5 * u) * (1 - 2 * v); d = 1.2 * math.exp(-((u - .42) / .3) ** 2) * math.exp(-((abs(1 - 2 * v) - .45) / .35) ** 2); return (x, y, 45.4 - d - 1.2 * u ** 8)
    m.sheet(seat, 8, 10, 'Wood', t, size=(41, 42)); m.box((-20, -20, 41.6), (20.4, 20, 44.2), 'Wood', t, bevel=0.8, along=0)
    for s in (-1, 1):
        m.tube([(18, s * 17.5, 43), (19, s * 18.5, 22), (20, s * 19.5, 0)], [1.9, 1.8, 1.3], 'Wood', t, seg=7)
        m.tube([(-23.5, s * 19.5, 0), (-20.5, s * 18.8, 24), (-20, s * 18.6, 46), (-21.5, s * 19, 66), (-23.6, s * 19.2, 86)], [1.4, 1.8, 1.9, 1.7, 1.3], 'Wood', t, seg=7)
        m.tube([(19.2, s * 18.8, 18), (-21.2, s * 18.9, 18)], 1.0, 'Wood', t, seg=6)
    m.tube([(0, -18.9, 18), (0, 18.9, 18)], 1.0, 'Wood', t, seg=6)
    def slat(z0, z1): bow = lambda y: -1.6 * (1 - (y / 19) ** 2); x = lambda z: -20.2 - 3.0 * ((z - 48) / 38) ** 2; return lambda u, v: ((x(z0 + (z1 - z0) * v) + bow(-19 + 38 * u)), -19 + 38 * u, z0 + (z1 - z0) * v)
    for z0, z1 in ((69, 84), (55, 61)):
        g = slat(z0, z1); th = 1.5; P = [g(i / 8, j) for i in range(9) for j in (0, 1)]; Q = [(p[0] - th, p[1], p[2]) for p in P]; n = len(P); F = []
        for i in range(8): a = 2 * i; F += [[a, a + 2, a + 3, a + 1], [n + a, n + a + 1, n + a + 3, n + a + 2], [a + 1, a + 3, n + a + 3, n + a + 1], [a, n + a, n + a + 2, a + 2]]
        m.add(P + Q, F, 'Wood', t, along=1)
    return m

def names():
    """The papers with names. Zero is the middle of the paper, it is read from behind (looking towards +x)."""
    for i in range(24):
        m = Model('Hall_Name%d' % (i + 1)); r = random.Random(i); c = r.uniform(-.5, .8); w, h = 9.5, 4.8; k = 6; u0, v0, u1, v1 = SPOT['name%d' % i]
        g = lambda u, v: (-.35 - c * abs(2 * u - 1) ** 2 * (1 - v), -w + 2 * w * u, -h + 2 * h * v)
        V = [g(a / k, b) for a in range(k + 1) for b in (0, 1)]; m.add(V, [[2 * a, 2 * a + 2, 2 * a + 3, 2 * a + 1] for a in range(k)], 'Hall', uv=[[(u0 + (u1 - u0) * p / k, v0 + (v1 - v0) * q) for p, q in ((a, 0), (a + 1, 0), (a + 1, 1), (a, 1))] for a in range(k)], smooth=True)

def table():
    m = Model('Hall_Table'); m.box((849, -75, 72.6), (911, 75, 76.4), 'Wood', bevel=1.0, along=1)
    for x in (856, 904):
        for y in (-68, 68): m.tube([(x, y, 0), (x, y, 8), (x, y, 12), (x, y, 50), (x, y, 54), (x, y, 58), (x, y, 73)], [1.8, 2.6, 2.0, 2.9, 3.6, 2.8, 3.2], 'Wood', seg=10)
        m.box((x - 1.4, -66, 62), (x + 1.4, 66, 73), 'Wood', bevel=0.4, along=1)
    for y in (-68, 68): m.box((856, y - 1.4, 62), (904, y + 1.4, 73), 'Wood', bevel=0.4, along=0); m.box((856, y - 1.2, 14), (904, y + 1.2, 18), 'Wood', bevel=0.6, along=0)
    m.box((878, -68, 14.5), (882, 68, 17.5), 'Wood', bevel=0.6, along=1)
    # the register lies open towards the clerk; the acted scene writes on it at z 79.9
    m = Model('Hall_Register'); m.box((-17, -26, 0), (17, 26, 1.0), 'Plain', (0.10, 0.012, 0.012), 0.35); r = random.Random(3)
    for s in (-1, 1):
        m.box((-15.6, s * 3.4, 1.0), (15.6, s * 23.8, 2.95), 'Plain', (0.66, 0.60, 0.46), 0.25)
        u0, v0, u1, v1 = SPOT['book']; um = (u0 + u1) / 2; k = 10
        g = lambda t: (s * (.2 + 23.1 * t), 1.6 + 1.65 * min(1, 7 * t) ** .5 - .12 * t); V = [(x, *g(j / k)) for j in range(k + 1) for x in (15.3, -15.3)]      # read from the clerk's chair, looking towards -x: right is -y
        U = lambda j: um - s * (u1 - um) * j / k; m.add(V, [[2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1] for j in range(k)], 'Hall', uv=[[(U(j), v0), (U(j + 1), v0), (U(j + 1), v1), (U(j), v1)] for j in range(k)], smooth=True)
    m.box((-19, -.9, 1.0), (17, .1, 1.7), 'Plain', (0.35, 0.03, 0.03), 0.1)
    m = Model('Hall_Desk')      # what else lies on the clerk's table
    m.at((904, 34, 76.4)); m.lathe([[3.4, 0], [3.5, .4], [3.3, 3.2], [1.6, 4.4], [1.6, 5.4], [1.9, 5.6]], 'Glass', seg=16, cap=False); m.lathe([[3.1, .3], [3.1, 2.6], [.1, 2.6]], 'Plain', (.01, .01, .016), seg=16, cap=False); m.at((898, 44, 76.7), (0, 0, 24)); m.tube([(-9, 0, .3), (-2, 0, .5), (8, 0, .4)], [.25, .45, .35], 'Wood', (1.6, 1.4, 1.2), seg=6); m.tube([(-9, 0, .3), (-12, 0, .1)], [.3, .05], 'Steel', seg=5)
    m.at((872, 58, 76.4)); m.lathe([[4.4, 0], [4.2, .8], [3.6, 1.2]], 'Wood', seg=18); m.lathe([[4.4, 1.6], [4.0, 3], [3.0, 5.4], [1.0, 6.6], [.6, 7.0], [.7, 7.4]], 'Steel', (1, .74, .36), seg=20, cap=False); m.tube([(0, 0, 7), (0, 0, 9), (0, 0, 14)], [.8, 1.3, 1.0], 'Wood', seg=8)
    m.at((896, 62, 76.4), (0, 0, 8)); [m.box((-5 + .2 * (i % 3), -9.6, .32 * i), (5 + .2 * (i % 2), 9.6, .32 * i + .28), 'Plain', (.70, .64, .50), 0) for i in range(9)]; m.tube([(5.6, 1, 0), (5.7, 1, 3.1), (-5.4, 1, 3.1), (-5.5, 1, 0)], .18, 'Wool', (.5, .4, .3), seg=5); m.at()
    m = Model('Hall_Trestle'); m.box((0, 0, 71.5), (130, 52, 75), 'Planks', bevel=.6, along=0)
    for x in (18, 112): [m.box((x - 2, y0, 0), (x + 2, y1, 4), 'Wood', bevel=.4) for y0, y1 in ((6, 46),)]; m.box((x - 2, 23, 3), (x + 2, 29, 72), 'Wood', bevel=.5, along=2); m.box((x - 2, 8, 67), (x + 2, 44, 71.6), 'Wood', bevel=.5)
    m.box((18, 24.5, 30), (112, 27.5, 36), 'Wood', bevel=.5, along=0)
    m.sheet(lambda u, v: (-1 + 132 * u, 53.0 + .5 * math.sin(30 * u) + 1.2 * v * math.sin(19 * u), 75.4 - 19 * v), 60, 4, 'Wool', (.55, .53, .47), size=(130, 20)); m.box((-1, -1, 75.05), (131, 53.4, 75.5), 'Wool', (.55, .53, .47), 0)
    def dish(x, y, r, h, t, fill): m.at((x, y, 75.5)); m.lathe([[r * .72, 0], [r * .8, .5], [r, h - .4], [r + 1.0, h], [r + .9, h + .3], [r - .5, h], [r * .74, 1]], 'Enamel', t, seg=24, cap=False); m.lathe([[r * .95, h * .72], [r * .5, h * .80], [.1, h * .76]], 'Snow', fill, seg=24, cap=False)
    dish(26, 28, 13, 8, (.75, .75, .72), (.22, .11, .04)); dish(60, 24, 15, 7, (.10, .16, .30), (.30, .17, .06)); m.at((104, 22, 75.5)); m.lathe([[12, 0], [12.4, 3], [11, 4], [11, 32], [11.6, 33], [9, 36], [2, 38.5], [1.4, 41], [.2, 41.4]], 'Steel', (.75, .72, .68), seg=26); m.tube([(0, 10, 7), (0, 15, 7), (0, 16, 4)], [1.2, 1.1, .8], 'Steel', seg=8)
    for i in range(9): m.at((82 + (i % 3) * 8.4 - 4, 14 + (i // 3) * 9, 75.5), (0, 0, 40 * i)); m.lathe([[2.6, 0], [3.0, .4], [4, 7.4], [3.8, 7.6], [2.7, 1], [.1, 1]], 'Enamel', (.8, .8, .76), seg=14, cap=False); m.tube([(3.4, 0, 6), (5.6, 0, 5.8), (5.4, 0, 3), (3.1, 0, 2.2)], .42, 'Enamel', (.10, .16, .30), seg=6)
    m.at()

def stove():
    m = Model('Hall_Stove'); IR = (.035, .034, .034); m.box((-44, -44, 0), (44, 44, 3), 'Steel', (.25, .24, .22), 1)
    for t in range(4): a = math.pi / 4 + t * math.pi / 2; m.tube([(17 * math.cos(a), 17 * math.sin(a), 20), (22 * math.cos(a), 22 * math.sin(a), 9), (24 * math.cos(a), 24 * math.sin(a), 3)], [2.4, 1.9, 2.6], 'Plain', IR, seg=8)
    m.lathe([[14, 17], [21, 19], [23, 22], [23, 25], [20, 28], [23, 38], [25.4, 50], [25, 62], [22, 73], [20, 77], [23, 79], [23, 82], [17, 85], [6, 87], [5, 90], [.1, 91]], 'Plain', IR, seg=30); m.lathe([[25.9, 48], [26.6, 50], [25.8, 52]], 'Steel', (.4, .4, .4), seg=30, cap=False)
    m.box((-27.5, -8, 32), (-20, 8, 46), 'Plain', IR, 1.2); [m.box((-28, -6.4 + 3.6 * i, 35), (-26.8, -4.6 + 3.6 * i, 43), 'Plain', DARK, .2) for i in range(4)]
    m.tube([(10, 0, 84), (10, 0, 236), (12, 0, 250), (20, 0, 258), (54, 0, 262)], 7.5, 'Plain', (.05, .048, .046), seg=14); [m.tube([(10, 0, z), (10, 0, z + 2.4)], 8.1, 'Plain', (.06, .058, .056), seg=14) for z in (120, 170, 226)]
    m = Model('Hall_Scuttle'); m.lathe([[12, 0], [12.6, .5], [15, 26], [15.4, 26.6], [14.6, 26.2], [12, 2], [.1, 2]], 'Steel', (.35, .34, .33), seg=22, cap=False); m.lathe([[13.6, 19], [8, 23], [.1, 24]], 'Snow', (.012, .012, .013), seg=14, cap=False); m.tube(curve([(-15, 0, 26), (-9, 0, 40), (9, 0, 40), (15, 0, 26)], 5), .5, 'Steel', (.4, .4, .4), seg=5)

def lamp_():
    """Zero is the middle of the globe; it hangs from a beam 78 higher."""
    m = Model('Hall_Lamp'); m.tube([(0, 0, 14), (0, 0, 79)], .9, 'Plain', DARK, seg=6); m.lathe([[4.5, 77], [5, 79]], 'Plain', DARK, seg=14)
    m.lathe([[25.5, 5.6], [26, 5.2], [25.7, 6.4], [18, 10.6], [9, 13.4], [4, 15], [3.4, 20], [1, 22]], 'Enamel', TIN, seg=32, cap=False); m.lathe([[25.2, 5.6], [17.6, 9.8], [8.4, 12.7], [.1, 13.4]], 'Enamel', WHITE, seg=32, cap=False)
    m.lathe([[3.6, 13], [4.4, 11], [4.4, 8], [3.8, 7]], 'Steel', (1, .74, .36), seg=16, cap=False); m.ball((0, 0, 0), (9.5, 9.5, 8.6), 'Opal', seg=24, rings=14)

# ---------------------------------------------------------------- the coats on the chairs
TOP = 131.0     # where the lath ends, above the floor, in a coat that is not bent
class Coat:
    """A coat over a chair back and a lath, zero is the chair's. body(a, v): a round it (0 is the front, positive to +y), v from the collar to the hem."""
    UP = [(6.8, 6.6, -18.5, 108.5), (11.5, 8.4, -18.3, 107), (17.2, 10.2, -18, 103.8), (21.2, 11.4, -17.6, 98.4), (22.8, 12.4, -17.2, 90), (22.4, 12.9, -17, 79), (22.2, 13.2, -16.8, 66)]
    def __init__(self, name, mat, tint, seed, hem=1.0, lean=(3, 0, 0), wide=1.0, slack=1.0):
        self.m = Model('Hall_' + name); self.mat, self.tint, self.dark = mat, tint, tuple(q * .6 for q in tint); self.ph = np.random.default_rng(seed).uniform(0, 6.3, 16); self.hem, self.lean, self.wide, self.slack = hem, lean, wide, slack
        f = [(-3.6, 66), (-.5, 57), (4.5, 50.5), (13, 48.2), (20, 47.4), (24.6, 43), (26.2, 34), (26.8, 20)]; b = [(-30.9, 66), (-31.2, 58), (-31.4, 51), (-31.6, 45), (-31.8, 40), (-32, 34), (-32.2, 28), (-32.6, 22)]; n = 7 if hem >= 1 else max(1.2, 7 * hem)
        self.f, self.b, self.low = f, b, n
    def bend(self, p):
        x, y, z = p; k = max(0, z - 52) / 62; q = k * k; fx, sy, roll = self.lean; return (x + fx * q, y + sy * q, z + roll * (y / 20) * min(1, k) - .3 * abs(sy) * q * 0)
    def body(self, a, v, out=0.0, plain=False):
        a = math.atan2(math.sin(a), math.cos(a)); U = self.UP; n = len(U) - 1; t = v * (n + self.low); c, s = math.cos(a), math.sin(a); ph = self.ph
        if t <= n:
            i = min(n - 1, int(t)); f = t - i; w, d, cx, z = [U[i][k] + (U[i + 1][k] - U[i][k]) * f for k in range(4)]; w *= 1 + (self.wide - 1) * min(1, t); x = cx + d * c; y = w * s; g = min(1, t / 3)
            sq = min(1, max(0, (95 - z) / 9))
            if c < 0 and sq: x = cx + d * -(abs(c) ** (1 - .5 * sq)) - .9 * sq; y = w * abs(s) ** (1 - .32 * sq) * (1 if s > 0 else -1)      # square enough to hold the chair back
            if not plain: x -= g * 2.6 * math.exp(-(a / .75) ** 2) * math.exp(-((z - 86) / 11) ** 2)       # nothing behind the buttons: the chest has sunk in
            z -= .8 * abs(s) ** 4 * math.sin(ph[7]) * g
        else:
            q = t - n; i = min(6, int(q)); f = q - i; F, B = self.f, self.b; fx, fz = (F[i][k] + (F[i + 1][k] - F[i][k]) * f for k in (0, 1)); bx, bz = (B[i][k] + (B[i + 1][k] - B[i][k]) * f for k in (0, 1)); e = min(1, q / 2.5)
            l = .5 + .5 * c; h = min(1, max(0, (c + .25) / .8)); h = h * h * (3 - 2 * h); l = (l if c > 0 else .5 - .5 * abs(c) ** .5); l = l + (h - l) * e; x = bx + (fx - bx) * l; z = bz + (fz - bz) * l; w = (22.2 + 3.6 * min(1, q / 3)) * self.wide; y = w * (abs(s) ** (1 - .42 * (e if c > 0 else max(e, .76)))) * (1 if s > 0 else -1); g = 1
        kf = lambda r: 1 - 2 * abs(math.sin(r)) ** .75
        low = max(0, t - n) / 7; fold = 0 if plain else self.slack * g * (.55 * math.sin(3 * a + 40 * v + ph[5]) * math.sin(5 * a - 23 * v + ph[6]) + .5 * kf(7 * a + ph[10] + 9 * v) * (.5 + low) + 1.5 * math.exp(-((abs(a) - 1.15) / .22) ** 2) * math.exp(-((t - 4.4) / 1.7) ** 2) + 1.5 * kf(2 * a + ph[0] + .5 * v) * (.4 + 1.1 * low) + 1.1 * kf(4 * a + ph[1] - 2 * v) * (.35 + low) + .75 * math.sin(26 * v + 2.4 * math.sin(2 * a + ph[2])) * (.6 + .7 * math.exp(-((t - 6) / 1.6) ** 2)) + .35 * math.sin(9 * a + ph[3] + 14 * v))
        lap = t > n + 2.2 and c > .2      # on the seat the folds go up, not forward, and never down into the wood
        fold += out + (.4 if plain else 0)
        if lap: k = min(1, (t - n - 2.2) / 1.0) * min(1, (c - .2) / .4); on = k * (1 if t < n + 4.6 else max(0, 1 - (t - n - 4.6))); x += (1 - on) * max(-.3, fold) * c; z += on * (max(-.3, fold) + .9); y += (1 - k) * .8 * fold * s
        else: x += fold * c; y += .85 * fold * s
        return self.bend((x, y, z))
    def shell(self, nu=46, nv=29):
        long = 150 * self.hem ** .5; self.m.sheet(lambda u, v: self.body(2 * math.pi * u + math.pi, v), nu, nv, self.mat, self.tint, size=(120, 60 + 11 * self.low))
        self.m.tube([(-26.5, -.4, 28), (-26.2, -.2, 60), (-25.6, 0, 80), self.bend((-20.5, 0, 108)), self.bend((-19, 0, TOP))], 1.25, 'Planks', (1.2, 1.1, .95), seg=6)      # the lath; the hat hides its end
        return self
    def patch(self, a0, a1, v0, v1, out, tint=None, nu=6, nv=8, shape=None, mat=None, edge=.7, size=(14, 14)):
        """Something sewn on: it stands off the cloth in the middle and meets it at its edge."""
        def f(u, v):
            if shape: a, w = shape(u, v)
            else: a, w = a0 + (a1 - a0) * u, v0 + (v1 - v0) * v
            e = min(1, 5 * u, 5 * (1 - u), 5 * v, 5 * (1 - v)) if edge else 1; return self.body(a, w, out * (1 - edge + edge * e))
        self.m.sheet(f, nu, nv, mat or self.mat, tint or self.dark, size=size)
    def v(self, z): return next(t for t in np.linspace(0, 1, 400) if self.body(0, t)[2] <= z + 0) if self.body(0, 1)[2] <= z else 1.0
    def buttons(self, zs, a=.05, r=1.25, tint=DARK):
        for z in zs: v = self.v(z); p = self.body(a, v, 1.3); self.m.at(p, (0, 78, 0)); self.m.lathe([[r, -.5], [r, .4], [r * .8, .6], [.1, .4]], 'Plain', tint, seg=9, cap=False)
        self.m.at()
    def edge(self, v0=.05, v1=.99, a=-.13, tint=None):
        self.patch(a, .16, v0, v1, .85, self.tint, 4, 32, edge=.5, size=(6, 95))      # buttoned over
        self.m.tube([self.body(a, t, 1.0) for t in np.linspace(v0, v1, 44)], .5, self.mat, tint or self.dark, seg=5)
    def lapels(self, down=80, tint=None):
        v1 = self.v(down)
        for s in (-1, 1): self.patch(0, 0, 0, 0, 1.3, tint, 6, 9, lambda u, v, s=s: (s * (.03 + (.10 + .62 * math.sin(math.pi * min(1, .25 + .72 * v)) ** .8 * (1 - .25 * v)) * u), .012 + (v1 - .012) * v), edge=.55)
        for s in (-1, 1): self.m.tube([self.body(s * (.03 + .10 + .62 * math.sin(math.pi * min(1, .25 + .72 * v)) ** .8 * (1 - .25 * v)), .012 + (v1 - .012) * v, .9) for v in np.linspace(0, 1, 12)], .42, self.mat, tint or self.dark, seg=5)
        self.m.sheet(lambda u, v: self.body(.42 + (2 * math.pi - .84) * u, .012 + .085 * v, .4 + 2.0 * math.sin(math.pi * min(1, .15 + v))), 30, 4, self.mat, tint or self.dark, size=(50, 9))
    def stand(self, high=9, flare=2.4, gap=.45, tint=None, mat=None):
        """A collar turned up against a wind that isn't there. Nothing in it but the lath."""
        for off in (0, -.8): self.m.sheet(lambda u, v, off=off: self.bend(((-18.5 + (7.2 + off + flare * v + .5 * math.sin(5 * u + self.ph[4])) * math.cos(gap + (2 * math.pi - 2 * gap) * u)), (7.0 + off + (flare + .6) * v) * math.sin(gap + (2 * math.pi - 2 * gap) * u), 106.4 + high * v * (.86 + .14 * math.cos(2 * math.pi * u - math.pi)) + .5 * math.sin(9 * u))), 30, 5, mat or self.mat, tint or (self.tint if off == 0 else self.dark), size=(48, high))
    def sleeve(self, s, way, r0=6.6, cuff=None):
        """Empty. way: 'lap' (laid as if hands were folded), 'hang', or 'over' (thrown across the lap)."""
        P = {'lap': [(-17.5, 11, 99.5), (-17.5, 18, 99.4), (-16.5, 23.4, 91), (-14, 25.2, 77), (-6.5, 24.8, 63.5), (5, 21, 56.4), (14, 11.5, 54.4), (18.5, 6, 53.6)], 'hang': [(-17.5, 11, 99.5), (-17.5, 18, 99.4), (-17.2, 23.6, 91), (-17, 25.4, 78), (-16, 26.2, 64), (-15.4, 26.4, 51), (-15, 26.2, 40)],
             'over': [(-17.5, 11, 99.5), (-17.5, 18, 99.4), (-16.5, 23.4, 91), (-13.5, 25.2, 77), (-5, 24.8, 64), (7, 24.4, 56.6), (19, 20.5, 53.4), (27.4, 18, 46), (29.6, 17, 36)]}[way]
        C = curve([(x, s * y * (.55 + .45 * self.wide), z) for x, y, z in P], 6); C = [Vector(self.bend(p)) for p in C]; D = [0]
        for i in range(1, len(C)): D.append(D[-1] + (C[i] - C[i - 1]).length)
        T = D[-1]; ph = self.ph; ref = Vector((.5, 0, .87)); k = 0 if s > 0 else 5
        def at(t): i = min(len(C) - 2, int(np.searchsorted(D, t * T, 'right')) - 1); i = max(0, i); f = (t * T - D[i]) / (D[i + 1] - D[i]); return C[i].lerp(C[i + 1], f), (C[min(len(C) - 1, i + 2)] - C[max(0, i - 1)]).normalized()
        def ring(u, t, into=0.0):
            p, d = at(t); n1 = d.cross(ref).normalized(); n2 = n1.cross(d); a = 2 * math.pi * u; crush = math.exp(-((t - .52) / .15) ** 2)
            r = (r0 * min(1, .12 + 5.5 * t) - 1.7 * t - into) * (1 + .07 * math.sin(3 * a + ph[8 + k % 3] + 4 * t) + (.05 + .13 * crush) * math.sin(34 * t + 2.2 * math.sin(a + ph[9]) + k)); fl = .80 - .24 * min(1, 1.6 * t)
            q = p + n1 * (r * (.84 + .3 * min(1, max(0, 2.6 * t - 1.3))) * math.cos(a)) + n2 * (r * fl * math.sin(a)); return tuple(q)
        self.m.sheet(lambda u, v: ring(u, v), 14, 24, self.mat, self.tint, size=(40, T)); self.m.sheet(lambda u, v: ring(u, 1 - .13 * v, .15 + .9 * min(1, 4 * v)), 16, 3, 'Plain', (.05, .04, .035), size=(40, 8))
        if cuff: self.m.sheet(lambda u, v: ring(u, .84 + .165 * v, -.7), 16, 3, cuff[0], cuff[1], size=(40, 9))
        else: self.m.tube([ring(i / 14, 1.0) for i in range(14)], .45, self.mat, self.dark, seg=5, closed=True)
    def scarf(self, mat, tint, tail=62, side=1, high=112, fat=3.6):
        ph = self.ph
        for k, (r, z) in enumerate(((8.2, high), (8.8, high + 4.6))): P = [self.bend((-18.3 + (r + .5 * math.sin(3 * t + k)) * math.cos(t), (r + .3 + .5 * math.sin(2 * t + ph[k])) * math.sin(t), z - 1.5 * math.cos(t) + 1.1 * math.sin(2 * t + 2 * k))) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]; self.m.tube(P, [fat - .7 * k + .45 * math.sin(5 * i / 4 + ph[2 + k]) for i in range(24)], mat, tint, seg=9, closed=True)
        for s_, e in ((side, tail), (-side, tail + 12)):
            v1 = self.v(e); self.m.sheet(lambda u, v, s_=s_: self.body(s_ * (.12 + .10 * v) + (u - .5) * (.42 + .12 * v), .02 + (v1 - .02) * v, 2.5 + .6 * math.sin(9 * u + 5 * v) + 2.4 * (1 - v) ** 5 + (.9 if s_ == side else 0), True), 8, 18, mat, tint, size=(11, 45))
    def hood(self, tint, fur):
        """Its own hood, up over the end of the lath, and nothing in it."""
        m, ph = self.m, self.ph; gap = 1.02
        def h(u, v, off=0.0):       # u round it, open to the front; v from the shoulders to the crown
            a = gap * (1 - .15 * v) + (2 * math.pi - 2 * gap * (1 - .15 * v)) * u; t = 1.5708 * v; r = max(.02, math.cos(t)) ** .42 * (1 - .10 * (1 - v) ** 2); z = 105 + 29.5 * math.sin(t) ** .86 + (.9 * math.sin(4 * u + ph[5]) - 1.2 * abs(2 * u - 1) ** 8 * v)
            return self.bend((-19 - off * math.cos(a) * 0 + (11.2 + off) * r * math.cos(a) + 4.5 * v * v, (10.6 + off) * r * math.sin(a) + .5 * math.sin(7 * v + 5 * u), z + off * v))
        m.sheet(h, 30, 16, self.mat, tint, size=(60, 40)); m.sheet(lambda u, v: h(u, v, -.9), 24, 8, 'Wool', (.035, .030, .026), size=(60, 40))
        r_ = random.Random(6); E = [h(0, v, .3) for v in np.linspace(.02, .93, 13)] + [h(1, v, .3) for v in np.linspace(.93, .02, 13)]; E = curve(E, 4)      # sheepskin round the opening, in curls
        m.sheet(lambda u, v: (lambda p, q, d: tuple(p + (d.cross(q) * math.cos(6.2832 * u) + q * math.sin(6.2832 * u)) * (2.4 + .25 * math.sin(6.2832 * u * 3 + 61 * v) + .22 * math.sin(6.2832 * u * 2 - 97 * v) + .22 * math.sin(6.2832 * u * 5 + 170 * v))))(Vector(E[int(v * (len(E) - 1))]), Vector((.96, 0, .28)), (Vector(E[min(len(E) - 1, int(v * (len(E) - 1)) + 1)]) - Vector(E[max(0, int(v * (len(E) - 1)) - 1)])).normalized()), 14, len(E) - 1, 'Snow', fur, size=(60, 340))
    def head(self): return self.bend((-19, 0, TOP))
    def paper(self, z=90):
        v = min((abs(self.body(math.pi, t)[2] - z), t) for t in np.linspace(0, .7, 200))[1]; return (min(self.body(math.pi + d, t)[0] for d in np.linspace(-.45, .45, 7) for t in (v - .035, v, v + .035)) - .3, self.body(math.pi, v)[1], z)

COATS = {}
def coats():
    W_ = 'Wool'
    def keep(c, hat=True): COATS[c.m.name[5:]] = (c.head(), c.paper(), hat); return c
    c = keep(Coat('SeatA', W_, (.050, .052, .060), 31, 1.0, (4, 1.2, -1.2)).shell()); c.lapels(84); c.edge(); c.buttons((80, 70, 60)); c.sleeve(1, 'lap'); c.sleeve(-1, 'lap'); c.scarf('Knit', (.16, .022, .020))                              # long dark overcoat, scarf, as if the hands were folded
    c = keep(Coat('SeatB', 'Plaid', (1, 1, 1), 32, .34, (2.0, -1.6, 1.0), 1.0).shell(46, 24)); c.stand(10, 3.0, tint=(.9, .9, .9)); c.edge(tint=(.25, .25, .25)); c.buttons((98, 88, 78, 68, 59), tint=(.03, .02, .015)); c.sleeve(1, 'hang', 7.2, ('Plaid', (.8, .8, .8))); c.sleeve(-1, 'over', 7.2, ('Plaid', (.8, .8, .8)))
    [c.patch(s * .55 - .24, s * .55 + .24, c.v(88), c.v(76), 1.0, (.85, .85, .85)) for s in (-1, 1)]                                                                                    # a woodsman's jacket
    c = keep(Coat('SeatC', W_, (.052, .062, .034), 33, .80, (5.5, .6, .6), 1.0).shell(), False); c.hood((.052, .062, .034), (.19, .15, .105)); c.edge(); c.buttons((97, 85, 73, 61), .07, 1.6, (.16, .09, .035)); c.sleeve(1, 'over', 7.0); c.sleeve(-1, 'lap', 7.0)
    [c.patch(s * .8 - .30, s * .8 + .30, c.v(70), c.v(58), 1.2) for s in (-1, 1)]                                                                                                        # parka with the hood up
    c = keep(Coat('SeatD', W_, (.215, .15, .085), 34, 1.0, (3, 2.2, -1.8), .92).shell()); c.stand(8, 3.2, .7, (.045, .024, .014), 'Snow'); c.edge(); c.buttons((96, 82, 68), .08, 1.7, (.07, .03, .015)); c.sleeve(1, 'hang', 6.0, ('Snow', (.045, .024, .014))); c.sleeve(-1, 'hang', 6.0, ('Snow', (.045, .024, .014)))         # a woman's camel coat, dark fur at the neck
    c = keep(Coat('SeatE', W_, (.040, .056, .088), 35, .62, (6, -1.0, 1.6), 1.02).shell()); c.lapels(92); c.edge(); c.buttons((88, 79, 70, 61), .16, 1.3, (.30, .22, .09)); c.buttons((88, 79, 70, 61), -.30, 1.3, (.30, .22, .09)); c.sleeve(1, 'lap', 6.8); c.sleeve(-1, 'hang', 6.8); c.scarf('Knit', (.30, .27, .20), 74, -1)     # pea jacket
    c = keep(Coat('SeatF', W_, (.115, .098, .080), 36, .92, (2.5, -2.4, 2.0), .97, 1.15).shell()); c.stand(9.5, 2.0, .5); c.edge(); c.buttons((97, 87, 77, 67), .06, 1.4); c.sleeve(1, 'lap', 6.2); c.sleeve(-1, 'over', 6.2)
    [c.patch(s * .62 - .22, s * .62 + .22, c.v(75), c.v(64), .9) for s in (-1, 1)]
    c = keep(Coat('SeatG', W_, (.105, .026, .022), 37, 1.0, (4.5, -1.8, -1.0), .90).shell()); c.lapels(88); c.edge(); c.buttons((84, 73, 62)); c.sleeve(1, 'hang', 5.9); c.sleeve(-1, 'lap', 5.9); c.scarf(W_, (.20, .19, .17), 82, 1, 111, 3.2)                 # wine red

def hats():
    """Zero is the end of the lath, under the crown. They face +x."""
    def put(name, tilt): m = Model('Hall_' + name); m.at((0, 0, 0), tilt); return m
    m = put('Felt', (2, 7, 0)); t = (.075, .058, .045); el = 1.14       # a felt hat pulled low
    m.sheet(lambda u, v: ((9.4 + 6.2 * v) * math.cos(6.2832 * u) * el, (9.0 + 6.0 * v) * math.sin(6.2832 * u), -10 + 1.9 * v * v * math.sin(6.2832 * u) ** 2 - 1.4 * v * max(0, math.cos(6.2832 * u))), 32, 4, 'Wool', t, size=(80, 7))
    m.sheet(lambda u, v: ((9.4 + 6.2 * v) * math.cos(6.2832 * u) * el, (9.0 + 6.0 * v) * math.sin(6.2832 * u), -10.5 + 1.9 * v * v * math.sin(6.2832 * u) ** 2 - 1.4 * v * max(0, math.cos(6.2832 * u))), 32, 2, 'Wool', tuple(q * .6 for q in t), size=(80, 7))
    R_ = [(9.4, -10), (9.3, -6), (8.9, -1), (8.1, 1.8), (6.0, 2.6), (3, 1.4), (.2, .7)]; m.sheet(lambda u, v: (lambda i, f: ((R_[i][0] + (R_[i + 1][0] - R_[i][0]) * f) * math.cos(6.2832 * u) * el, (R_[i][0] + (R_[i + 1][0] - R_[i][0]) * f) * math.sin(6.2832 * u) * (.97 - .16 * (i + f > 2) * max(0, math.cos(6.2832 * u))), R_[i][1] + (R_[i + 1][1] - R_[i][1]) * f + .5 * math.sin(12.56 * u) * (i + f) / 6))(min(5, int(v * 6)), v * 6 - min(5, int(v * 6))), 30, 12, 'Wool', t, size=(60, 26)); m.sheet(lambda u, v: (9.62 * math.cos(6.2832 * u) * el, 9.3 * math.sin(6.2832 * u), -9.6 + 3.2 * v), 30, 1, 'Plain', (.02, .018, .017), size=(60, 3))
    m = put('Flaps', (-3, 5, 0)); t, f_ = (.060, .050, .030), (.12, .085, .055); r = random.Random(2)        # a cap with its flaps down over ears that aren't there
    m.lathe([[10, -8], [10.6, -5], [10.2, -1], [8.6, 1.6], [5, 2.8], [.1, 3.0]], 'Wool', t, seg=24, cap=False)
    m.sheet(lambda u, v: ((10.4 + 1.5 * math.sin(math.pi * v)) * math.cos(-.95 + 1.9 * u), (10.4 + 1.5 * math.sin(math.pi * v)) * math.sin(-.95 + 1.9 * u), -7 + 8.4 * v), 16, 6, 'Snow', f_, size=(20, 9))
    for s in (-1, 1): 
        for off in (0, -1.3): m.sheet(lambda u, v, s=s, off=off: ((10.4 + off - 1.2 * v) * math.cos(s * (1.0 + 2.14 * u)), s * ((10.8 + off - 1.6 * v) * math.sin(1.0 + 2.14 * u)), -6 - (17 - 9.5 * max(0, abs(2 * u - .62) - .15) ** 1.3) * v), 10, 8, 'Wool' if off == 0 else 'Snow', t if off == 0 else f_, size=(15, 17))
        m.tube([(4.4, s * 8.6, -20), (5, s * 8.2, -25), (4.6, s * 7.4, -31)], .3, 'Wool', (.02, .02, .02), seg=5)
    m = put('KnitCap', (4, -4, 0)); t = (.055, .085, .15); m.sheet(lambda u, v: ((9.8 * math.cos(min(1.5, v * 1.62)) ** .62 + .3 * math.sin(5 * v + 9 * u)) * math.cos(6.2832 * u), (9.4 * math.cos(min(1.5, v * 1.62)) ** .62) * math.sin(6.2832 * u), -12 + 14.4 * v ** 1.1), 26, 12, 'Knit', t, size=(62, 26)); m.tube([(10 * math.cos(q), 9.6 * math.sin(q), -11.6 + .3 * math.sin(3 * q)) for q in np.linspace(0, 6.2832, 27)[:-1]], 1.9, 'Knit', tuple(q * .7 for q in t), seg=8, closed=True); m.ball((-.4, .4, 4.2), 2.9, 'Snow', (.36, .34, .30), seg=12, rings=8)
    m = put('Shawl', (0, 4, 0)); t = (.14, .115, .10); g = .82       # a headscarf, tied under a chin that isn't there
    def sh(u, v, off=0.): a = g + (6.2832 - 2 * g) * u; q = v * 1.5; r_ = (9.6 + off) * (math.cos(q) ** .55 if q < 1.5 else 0) * (1 + .36 * (1 - min(1, 3 * v)) ** 1.3); return (1.2 + r_ * 1.08 * math.cos(a) + .4 * math.sin(16 * u + 5 * v), r_ * math.sin(a), -25 + 26.4 * math.sin(min(1.5708, q * 1.05)) ** .9 + .5 * math.sin(9 * u))
    m.sheet(sh, 30, 16, 'Wool', t, size=(60, 40)); m.sheet(lambda u, v: sh(u, v, -.6), 30, 8, 'Wool', tuple(q * .3 for q in t), size=(60, 40)); m.tube([sh(0, v, .1) for v in np.linspace(0, .98, 12)] + [sh(1, v, .1) for v in np.linspace(.98, 0, 12)], .55, 'Wool', (.30, .06, .045), seg=6)
    m.ball((14.2, 0, -21), (2.2, 2.6, 2.0), 'Wool', t, seg=10, rings=7); [m.sheet(lambda u, v, s=s: (15.0 + .3 * v + .5 * math.sin(6 * u), s * (1 + 5.0 * v) + (u - .5) * (1.5 + 4 * v), -21 - 9 * v), 5, 5, 'Wool', t, size=(6, 10)) for s in (-1, 1)]
    m = put('FlatCap', (0, 9, 0)); t = (.10, .088, .072); m.sheet(lambda u, v: (.8 + (9.6 + 2.0 * math.sin(math.pi * min(1, v * 1.5)) * (1 + .5 * math.cos(6.2832 * u))) * math.cos(v * 1.57) ** .5 * math.cos(6.2832 * u), (9.4 + 2.2 * math.sin(math.pi * min(1, v * 1.5))) * math.cos(v * 1.57) ** .5 * math.sin(6.2832 * u), -8 + 9.6 * math.sin(v * 1.57) - 2.4 * v * math.cos(v * 1.57) * max(0, math.cos(6.2832 * u)) + .35 * math.sin(25 * u) * (1 - v)), 28, 12, 'Wool', t, size=(60, 26)); m.sheet(lambda u, v: ((9.4 + 6.2 * v * math.sin(math.pi * (.08 + .84 * u)) ** .6) * math.cos(-.95 + 1.9 * u), 9.4 * math.sin(-.95 + 1.9 * u) * (1 - .10 * v), -7.6 - 1.6 * v), 14, 4, 'Wool', tuple(q * .8 for q in t), size=(18, 6))
    for q in ('Felt', 'Flaps', 'KnitCap', 'Shawl', 'FlatCap'): MODELS['Hall_' + q].at()

def hung():
    """The wall: a rail with hooks, and five plainer coats for it. Zero is the hook; they hang from the wall side of +y."""
    m = Model('Hall_Rail'); m.box((-104, -2.6, -6), (104, 0, 6), 'Wood', bevel=.8, along=0); [(m.tube([(x, -2, 1), (x, -7, 0), (x, -9.5, 2), (x, -9.5, 4.6)], .6, 'Steel', (.5, .5, .5), seg=6), m.ball((x, -9.5, 5), 1.0, 'Steel', (.5, .5, .5), seg=7, rings=5)) for x in range(-90, 91, 30)]
    Q = ((0, 4.6, 3.4, 2), (.04, 7.2, 4.8, -2), (.10, 11.6, 6.0, -6), (.18, 14.4, 7, -13), (.32, 15.2, 7.4, None), (.62, 16, 8, None), (1, 18, 9, None))
    for k, (n, mat, tint, long, wide, arm) in enumerate((('HungA', 'Wool', (.055, .056, .062), 112, .95, 60), ('HungB', 'Plaid', (.9, .9, .9), 72, 1.08, 56), ('HungC', 'Wool', (.05, .06, .034), 90, 1.05, 58), ('HungD', 'Wool', (.17, .115, .065), 106, .88, 56), ('HungE', 'Wool', (.04, .055, .085), 82, 1.0, 58))):
        m = Model('Hall_' + n); ph = np.random.default_rng(60 + k).uniform(0, 6.3, 12); dark = tuple(q * .62 for q in tint)
        def at(v): i = next((i for i in range(6) if v <= Q[i + 1][0]), 5); f = (v - Q[i][0]) / (Q[i + 1][0] - Q[i][0]); zz = lambda q: q[3] if q[3] is not None else -13 - (long - 13) * (q[0] - .18) / .82; return [Q[i][j] + (Q[i + 1][j] - Q[i][j]) * f for j in (1, 2)] + [zz(Q[i]) + (zz(Q[i + 1]) - zz(Q[i])) * f]
        def body(u, v): 
            a = 6.2832 * u; w, d, z = at(v); g = min(1, 3.5 * v); kf = lambda r: 1 - 2 * abs(math.sin(r)) ** .7; o = g * (1.4 * kf(2 * a + ph[0] + .8 * v) * (.6 + .6 * v) + .8 * kf(4.5 * a + ph[1] - 1.5 * v) * (.4 + v) + .4 * math.sin(20 * v + 2 * math.sin(2 * a + ph[2])))
            return ((.86 * w * wide + .5 * o) * math.sin(a), min(-.8, -8.4 - .92 * (d + o) * math.cos(a)), z - 3.2 * abs(math.sin(a)) ** 3 * min(1, 6 * v) + 1.2 * math.sin(2 * a + ph[3]) * v ** 4)
        m.sheet(body, 38, 20, mat, tint, size=(110, long)); m.sheet(lambda u, v: (lambda p: (p[0] * 1.06, p[1] - 1.2, p[2] + 1))(body(u, .015 + .10 * v)), 24, 3, mat, dark, size=(40, 9)); m.tube([(-1 + 1.4 * v, body(0, v)[1] - .5, body(0, v)[2]) for v in np.linspace(.1, .98, 18)], .5, mat, dark, seg=5)
        for s in (-1, 1): m.sheet(lambda u, v, s=s: (lambda a, r: (s * (8.6 + 2.0 * min(1, 4 * v) ** .6 - .3 * v) + .7 * math.sin(ph[5 + (s > 0)]) * v + .82 * r * math.sin(a), -13.4 - 2.4 * math.sin(math.pi * v) - r * .7 * math.cos(a), -11 - 3 * (s > 0) - arm * v))(6.2832 * u, (1.4 + 4.5 * min(1, 5 * v) ** .6 - v) * (1 + .10 * math.sin(3 * 6.2832 * u + ph[7] + 3 * v) + .10 * math.sin(25 * v + 2 * math.sin(6.2832 * u + ph[8])))), 12, 18, mat, tint, size=(38, arm))
        for z in range(4): v = .2 + .15 * z; p = body(.004, v); m.at((1.6, p[1] - .9, p[2]), (90, 0, 0)); m.lathe([[1.1, 0], [1.1, .5], [.1, .7]], 'Plain', DARK, seg=8)
        m.at()

def boards():
    m = Model('Hall_Boards')
    def on(face, u, z, w, h, key, frame='Wood', edge=3):     # face: 'x' the clerk's wall, 'y' the wall at -y, 'Y' the wall at +y
        if face == 'x': m.box((L - 2.5, u - w / 2 - edge, z - h / 2 - edge), (L, u + w / 2 + edge, z + h / 2 + edge), frame, bevel=.7, along=1); x = L - 2.8; m.card([(x, u - w / 2, z - h / 2), (x, u + w / 2, z - h / 2), (x, u + w / 2, z + h / 2), (x, u - w / 2, z + h / 2)], 'Hall', SPOT[key])
        else:
            s = -1 if face == 'y' else 1; y = s * (W - 2.8); m.box((u - w / 2 - edge, s * (W - 2.5), z - h / 2 - edge), (u + w / 2 + edge, s * W, z + h / 2 + edge), frame, bevel=.7, along=0); a, b = u + s * w / 2, u - s * w / 2; m.card([(a, y, z - h / 2), (b, y, z - h / 2), (b, y, z + h / 2), (a, y, z + h / 2)], 'Hall', SPOT[key])
    on('x', -168, 190, 84, 95, 'home'); on('x', 0, 262, 190, 51, 'banner', 'Wood', 1.5)
    m.box((L - 2, 112, 138), (L, 234, 232), 'Wood', bevel=.7, along=1); m.box((L - 2.6, 117, 143), (L - 1.6, 229, 227), 'Wool', (.22, .15, .09), 0)
    for y, z, w, h, k, t in ((140, 188, 34, 45, 'supper', -2), (178, 192, 32, 42, 'rota', 1.5), (212, 186, 26, 34, 'count', -1), (150, 154, 20, 15, 'page', 4), (190, 155, 20, 15, 'page', -5)):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); P_ = lambda a, b: (L - 2.9, y + a * c - b * s, z + a * s + b * c); m.card([P_(-w / 2, -h / 2), P_(w / 2, -h / 2), P_(w / 2, h / 2), P_(-w / 2, h / 2)], 'Hall', SPOT[k]); m.ball(P_(0, h / 2 - 1.5), .7, 'Steel', (1, .7, .3), seg=7, rings=5)
    on('y', 365, 196, 66, 45, 'photo1'); on('y', 675, 196, 66, 45, 'photo2'); on('Y', 365, 196, 66, 45, 'photo2')

# ---------------------------------------------------------------- where everything stands
ORDER = {370: ['SeatE:FlatCap', 'SeatC:', 'SeatA:Felt', 'SeatG:Shawl', 'SeatF:Flaps', 'SeatD:Shawl', 'SeatB:KnitCap', 'SeatA:FlatCap'],
         260: ['SeatD:Felt', 'SeatB:Flaps', 'SeatF:Shawl', 'SeatA:KnitCap', 'SeatC:', 'SeatE:Felt', 'SeatG:Shawl', 'SeatF:FlatCap'],
         150: ['SeatF:KnitCap', 'SeatA:Felt', 'SeatE:Flaps', 'SeatB:FlatCap', 'SeatA:Shawl', 'SeatB:Felt', 'SeatC:', 'SeatD:KnitCap']}
def turned(p, yaw): c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]
def build():
    shell(); front(); leaf('Hall_Door', 1); leaf('Hall_DoorL', -1); panes(); blown(); chair(); names(); table(); stove(); lamp_(); coats(); hats(); hung(); boards()
    for n in ('Shell', 'Front', 'Glass', 'Frost', 'Blown', 'Boards', 'Table', 'Desk'): place('Hall_' + n)
    place('Hall_Register', (896, -14, 76.4)); place('Hall_Door', (-20, 82, 0), 0, 'door_right');
    place('Hall_DoorL', (-20, -82, 0), 0, 'door_left')
    for i, (x, y) in enumerate(LAMPS): place('Hall_Lamp', (x, y, 238), 0, 'lamp%d' % (i + 1))
    r = random.Random(12); k = 0
    for x in ROWS:
        for (y, what) in zip(SEATS, ORDER[x]):
            c, h = what.split(':'); yaw = round(r.uniform(-7, 7), 1); p = (x + r.uniform(-3, 3), y + r.uniform(-2, 2), 0); head, pap, _ = COATS[c]
            at = lambda q: tuple(a + b for a, b in zip(p, turned(q, yaw))); k += 1
            place('Hall_Chair', p, yaw); place('Hall_' + c, p, yaw, 'coat%d' % k); place('Hall_Name%d' % (k * 5 % 24 + 1), at(pap), yaw)
            if h: place('Hall_' + h, at(head), yaw + r.uniform(-14, 14), 'hat%d' % k)
    for i, (x, y) in enumerate(((700, -182), (700, -122), (700, 122), (700, 182), (480, 112), (480, -112), (480, -182))): place('Hall_Chair', (x, y, 0)); place('Hall_Name%d' % (4 if (x, y) == (480, -112) else (3, 5, 6, 7, 8, 9, 10)[i]), (x - 26.4, y, 77))
    place('Hall_Chair', (950, 0, 0), 180)
    for x0 in (676, 962): place('Hall_Rail', (x0, W, 178))
    for i, (h, n) in enumerate(((-3, 'A'), (-2, 'D'), (-1, 'C'), (0, 'B'), (1, 'E'), (2, 'A'), (3, 'D'), (4.5333, 'C'), (6.5333 - 1, 'E'), (6.5333, 'A'), (7.5333, 'B'), (8.5333, 'D'))): place('Hall_Hung' + n, (676 + 30 * h if h < 4 else 962 - 90 + 30 * (round(h - 4.5333)), W, 180 + (i * 7 % 3)), 0, 'hung%d' % (i + 1))
    place('Hall_Stove', (1046, -262, 0)); place('Hall_Scuttle', (1010, -318, 0), 40); place('Hall_Trestle', (1090, 214, 0), 90)

GAME_G = lambda at, cd, radius, color=(1, .74, .45), haze=.4, shadow=False, **k: {'at': at, 'cd': cd, 'radius': radius, 'color': list(color), 'haze': haze, 'shadow': shadow, **k}
# Two lamps over the people, a weaker one over the coats; round each of the first two a soft lamp without shadow for the faces, and one at the clerk's table.
GAME_LIGHTS = [GAME_G([640, -150, 222], 17, 900, shadow=True), GAME_G([640, 150, 222], 17, 900, shadow=True), GAME_G([300, 0, 222], 4, 700, shadow=True),
               GAME_G([650, 0, 170], 4.5, 420, haze=.1), GAME_G([850, 0, 165], 3, 260, haze=.1), GAME_G([180, 0, 190], 60, 1300, (1, .72, .42), 1.0, True, to=[-420, 0, 0], cone=36)]
ACTED = set()       # the acted scene brings only the party's chairs (AddChair) and the candle; neither is placed here
STAGE = {'snow': {'from': [-1150, -900], 'size': [1032, 1800], 'step': 12, 'flat': [{'at': [-150, -10], 'r': [70, 190], 'z': .8}], 'trails': [[[-640, 10], [-150, -8]], [[-560, -300], [-170, -20]], [[-900, 40], [-560, 20]]]}}

SHOTS = {'out': ((-900, -170, 150), (0, 20, 150), 46, .6, 'lit'), 'dark': ((1010, 100, 145), (560, -10, 100), 62, 1.6, 'dark'), 'dark2': ((930, -280, 140), (520, 60, 96), 58, 1.6, 'dark'), 'clerk': ((408, 0, 190), (700, 20, 96), 84, .4, 'lit'),
         'greet': ((388, -156, 150), (462, 6, 142), 54, .4, 'lit'), 'lamp': ((640, 44, 156), (300, 110, 104), 54, .6, 'hand'), 'behind': ((18, 62, 152), (620, -20, 104), 54, .6, 'dark'), 'lapels': ((500, 30, 132), (350, 150, 100), 56, .4, 'lit'),
         'near1': ((425, 112, 118), (352, 114, 108), 60, .4, 'lit'), 'near2': ((425, 172, 122), (352, 172, 110), 60, .4, 'lit'), 'near3': ((292, 175, 112), (346, 175, 98), 60, .6, 'lit'), 'near4': ((425, 292, 118), (352, 292, 108), 60, .4, 'lit'), 'c1': ((500, 150, 112), (345, 150, 88), 62, 0, 'check'), 'c2': ((500, -210, 112), (345, -205, 88), 66, 0, 'check'), 'c3': ((40, 190, 130), (240, 190, 90), 60, 0, 'check'), 'c4': ((420, 215, 128), (350, 235, 104), 60, 0, 'check'), 'room': ((60, -20, 190), (1000, 60, 120), 80, 0, 'check'), 'hang': ((720, 215, 140), (640, 335, 128), 60, 0, 'check'), 'n1': ((425, 172, 122), (352, 172, 110), 60, 0, 'check'), 'n3': ((425, 292, 118), (352, 292, 108), 60, 0, 'check'), 'n2': ((290, 112, 118), (240, 114, 108), 66, 0, 'check'), 'top': ((500, 60, 170), (0, 40, 260), 50, 0, 'check'), 'back': ((1040, 0, 190), (0, 0, 110), 80, 0, 'check'), 'desk': ((952, -44, 142), (884, -6, 82), 44, .3, 'lit')}
def crowd():
    """Plain grey shapes where people sit. Only for the pictures."""
    m = Model('Dummy'); g = (.12, .11, .10); m.ball((-6, 0, 76), (13, 21, 32), 'Plain', g); m.ball((-3, 0, 119), (9.5, 8, 12), 'Plain', (.42, .30, .22)); [m.tube([(-4, s * 10, 53), (38, s * 11, 54), (40, s * 11, 4)], [8, 7, 5], 'Plain', (.05, .05, .06)) for s in (-1, 1)]; [m.tube([(-5, s * 21, 98), (0, s * 25, 74), (26, s * 10, 62)], [6, 5, 4], 'Plain', g) for s in (-1, 1)]
    for x, y in ((480, -112), (480, 112), (700, -122), (700, 182), (700, 122), (700, -182), (480, -182), (590, 112), (590, 172), (590, 232), (590, -112), (590, -172)): place('Dummy', (x, y, 0))
    for y in (112, 172, 232, -112, -172): place('Hall_Chair', (590, y, 0))
    place('Dummy', (945, 0, 0), 180)
def outside():
    g = Model('Out'); g.sheet(lambda u, v: (-3000 + 5200 * u, -2600 + 5200 * v, -8 + (5 * math.sin(u * 61) * math.sin(v * 47) + 3 * math.sin(u * 130 + v * 90)) * (abs(-3000 + 5200 * u + 80) > 160 or abs(-2600 + 5200 * v) > 700) - 14 * (-3000 + 5200 * u > -20 and abs(-2600 + 5200 * v) < 390)), 180, 180, 'Snow', size=(5200, 5200)); place('Out')
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .020, .042, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    lamp((-900, 1500, 1100), 420, (.40, .58, 1.0), 200, to=(100, 0, 0), cone=80)
def lamps(kind):
    if kind == 'lit':
        for l in GAME_LIGHTS: lamp(l['at'], l['cd'] * 2.4, l['color'], 8 if 'to' in l else 12, **({'to': l['to'], 'cone': 2 * l['cone']} if 'to' in l else {}))
    elif kind != 'check': lamp((868, 24, 97), 12 * 2.4, (1, .6, .26), 4)
    if kind == 'check': [lamp((x, y, 260), w, (1, .95, .9), 30) for x, y, w in ((560, 120, 130), (560, -140, 90), (60, 60, 70))]
    if kind == 'hand': lamp((470, -14, 168), 20 * 2.4, (1, .7, .4), 5)
def lights_off(off):
    for n in ('Opal', 'Bulb'):
        if n in bpy.data.materials: bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0 if off else GLOW[n][1]

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); build()
    if sys.argv[1] == 'look':
        crowd(); outside(); T_ = assemble(); print('placed', sum(T_[p['model']] for p in PLACED if p['model'] not in ('Out', 'Dummy')), sorted(T_.items(), key=lambda q: -q[1])[:16]); os.makedirs(WORK + 'out', exist_ok=True); full = 'full' in sys.argv; now = None
        for n in sorted(sys.argv[2].split(','), key=lambda n: SHOTS[n][4]):
            e, l, f, x, kind = SHOTS[n]
            if kind != now:
                for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.get('room')]: bpy.data.objects.remove(o)
                old = set(bpy.data.objects); lamps(kind); lights_off(kind != 'lit'); now = kind
                for o in set(bpy.data.objects) - old: o['room'] = 1
            shot(WORK + 'out/hall_%s.jpg' % n, e, l, f, (1600, 900) if full else (960, 540), 48 if full else 24, x)
