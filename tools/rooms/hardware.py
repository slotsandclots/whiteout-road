"""Tarrant & Lund, hardware, in a small town. x 0 (street door, two shop windows) to 1100 (stock room door), y -330 to 330, z up; centimetres.
The counter and its wall of drawers stand at -y, two aisles of high shelves at +y. python hardware.py look cam0,near_chimes
What happened: every wind chime sold this winter came back, and there was no wind. They lie on the counter wrapped in cloth, so that they make
no sound: thirteen of them, and a fourteenth cloth that is open and empty: its chimes hang over it. The bell of the street door has a rag round its clapper too."""
from stopkit import *
from hardware_signs import SPOT
from garage import prints
from motel import worn, cardreader
from garage_signs import spanner, hammer, driver, pliers
NAME, EVENTS, OUT = 'hardware', ['p_hardware_*'], (-14, -344, 1420, 344)
GLOWS = {'StoreFlame': ((1.0, .54, .19), 16.0)}
L, W, H = 1100, 330, 340
DARK, CREAM, GREEN, WHITE, RUB = (.022, .021, .022), (.86, .80, .66), (.17, .23, .19), (.82, .80, .74), (.028, .027, .027)
BRASS, IRON, ZINC, OAK = ('Steel', (.80, .60, .28)), ('Plain', (.045, .043, .042)), ('Steel', (.62, .64, .64)), ('Wood', (1.25, 1.15, 1.0))
WIN, STOCK = ((-290, -80), (80, 290)), (-120, -30); CX, CY = (420, 860), (-215, -150)      # shop windows; stock room door; counter
C, onx, ony, flat_, wrap = prints('Store', SPOT)
ring = lambda r, z, n=24, x=0, y=0: [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
def paper(m, x, y, z, w, h, key, face, tilt=0):
    """A sheet pinned to something, with the pin. face: 'x' read towards +x, 'X' towards -x, 'y' read towards -y, 'Y' towards +y."""
    onx(m, x, y, z, w, h, key, -1 if face == 'x' else 1, tilt) if face in 'xX' else ony(m, y, x, z, w, h, key, 1 if face == 'y' else -1, tilt); a = math.radians(tilt); s = {'x': -1, 'X': 1, 'y': 1, 'Y': -1}[face]; q = h / 2 - 1.6; m.ball((x, y + s * q * math.sin(a), z + q * math.cos(a)) if face in 'xX' else (x - s * q * math.sin(a), y, z + q * math.cos(a)), .6, *BRASS, seg=7, rings=5)

# ---------------------------------------------------------------- the building
def shell():
    m = Model('Store_Shell'); band = [(0, 96, 'Bead', GREEN), (96, 999, 'Paint', CREAM)]; T = 'Wood', (1, .95, .9)
    m.sheet(lambda u, v: (-14 + u * (L + 28), -W + v * 2 * W, 0), 60, 36, 'Planks', (.86, .84, .82), size=(L + 28, 2 * W), smooth=False, shift=(0, 0)); worn(m, [([(0, 0), (190, -10), (420, -105), (860, -108), (1090, -78)], 44, .52), ([(250, -30), (380, 100), (640, 104), (940, 105), (1040, 0)], 34, .66), ([(380, 120), (400, 250), (960, 256)], 30, .72)], 4)
    wall(m, 0, -14, 0, -W, W, H, [(-57, 57, 0, 220), *[(a, b, 60, 240) for a, b in WIN]], 'Bead', bands=band); wall(m, 0, L, L + 14, -W, W, H, [(*STOCK, 0, 208)], 'Bead', bands=band)
    for a, b in ((-W - 14, -W), (W, W + 14)): wall(m, 1, a, b, 0, L, H, [], 'Bead', bands=band)
    for s in (-1, 1): m.box((0, s * W, 0), (L, s * (W - 2.2), 16), *T, bevel=.8, along=0); m.box((0, s * W, 93), (L, s * (W - 3), 98), *T, bevel=1, along=0); m.extrude([(s * W, H), (s * (W - 14), H), (s * (W - 13), H - 4), (s * (W - 6), H - 8), (s * (W - 3.5), H - 15), (s * W, H - 16)], 0, 0, L, 'Enamel', (.66, .63, .54))
    for x, s in ((0, 1), (L, -1)):
        m.extrude([(x, H), (x + s * 14, H), (x + s * 13, H - 4), (x + s * 6, H - 8), (x + s * 3.5, H - 15), (x, H - 16)], 1, -W, W, 'Enamel', (.66, .63, .54))
        for a, b in (((-W, -68), (68, W)) if x == 0 else ((-W, STOCK[0] - 8), (STOCK[1] + 8, W))): m.box((x, a, 0), (x + s * 2.2, b, 16), *T, bevel=.8, along=1); (m.box((x, a, 93), (x + s * 3, b, 98), *T, bevel=1, along=1) if x else None)
    # the pressed tin ceiling, a panel every 60 cm: a frame, a sunk field, a small boss
    V, F = [], []; R_ = ((30.55, 0), (28.4, 0), (27.4, 1.5), (24.4, 1.5), (23.2, .3), (13, .3), (11.4, 1.7), (8, 2.2), (4.4, .9), (.4, 2.4)); r = random.Random(8)
    for i in range(18):
        for j in range(11):
            cx, cy = (i + .5) * L / 18, -W + (j + .5) * 60; n = len(V); sag = 2.4 * math.exp(-((cx - 760) / 60) ** 2 - ((cy - 60) / 60) ** 2)
            for q, d in R_: V += [(cx + a * min(q, 30.555), cy + b * min(q, 30.0), H - 1 - d - sag * (q < 29)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            F += [[n + 4 * k + e, n + 4 * k + (e + 1) % 4, n + 4 * k + 4 + (e + 1) % 4, n + 4 * k + 4 + e] for k in range(len(R_) - 1) for e in range(4)]
    m.add(V, F, 'Enamel', (.70, .67, .57), shift=(0, 0))
    m.sheet(lambda u, v: (u * L, -W + 2 * W * v, H + 1), 1, 1, 'Plain', DARK)
    # round the windows, the door, and the stock room door
    for a, b in WIN:
        for y0, y1, z0, z1 in ((a - 9, a, 52, 250), (b, b + 9, 52, 250), (a - 11, b + 11, 240, 251)): m.box((0, y0, z0), (2.6, y1, z1), *T, bevel=.8, along=1 if y1 - y0 > 20 else 2)
        for y0, y1, z0, z1 in ((a, a + 5, 60, 240), (b - 5, b, 60, 240), (a, b, 60, 66), (a, b, 235, 240), (a, b, 200, 205), ((a + b) / 2 - 2, (a + b) / 2 + 2, 60, 240)): m.box((-11, y0, z0), (-5, y1, z1), *T, bevel=.6, along=1 if y1 - y0 > 20 else 2)
        m.box((0, a - 10, 50), (62, b + 10, 54), *T, bevel=.8, along=1); m.box((58, a - 8, 0), (60.5, b + 8, 50), 'Bead', GREEN, 0, shift=(0, 0)); [m.box((0, y0, 0), (60, y0 + 2.4, 50), 'Bead', GREEN, 0) for y0 in (a - 8, b + 5.6)]; m.box((60, a - 9, 0), (62, b + 9, 12), *T, bevel=.6, along=1); m.box((60.4, a - 10, 44), (63, b + 10, 50.4), *T, bevel=.7, along=1)
        m.box((-14, a, 54), (1, b, 60.5), *T, bevel=.6, along=1)
    for y0, y1, z0, z1 in ((-68, -57, 0, 232), (57, 68, 0, 232), (-70, 70, 220, 233)): m.box((-.5, y0, z0), (2.8, y1, z1), *T, bevel=.8, along=1 if y1 - y0 > 20 else 2)
    for y0, y1, z0, z1 in ((-57, -50.6, 0, 220), (50.6, 57, 0, 220), (-57, 57, 213, 220)): m.box((-13, y0, z0), (-.4, y1, z1), *T, bevel=.6, along=1 if y1 - y0 > 20 else 2)
    m.box((-14, -57, -.2), (3, 57, 1.6), *BRASS, bevel=.6)
    a, b = STOCK
    for y0, y1, z0, z1 in ((a - 8, a, 0, 216), (b, b + 8, 0, 216), (a - 10, b + 10, 208, 217)): m.box((L - 2.6, y0, z0), (L + 15, y1, z1), *T, bevel=.8, along=1 if y1 - y0 > 20 else 2)
    m.box((L - 2.4, -98, 222), (L - .2, -52, 238), 'Plain', DARK, .3); onx(m, L - 2.6, -75, 230, 44, 15, 'stock'); return m
def stockroom():
    """Three metres of darkness with shelves in it, so that the open door shows something. Nobody goes there."""
    m = Model('Store_Stock'); x0, x1, y0, y1 = L + 14, L + 306, -262, 90; G = 'Paint', (.40, .38, .33)
    m.sheet(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, -.2), 4, 4, 'Planks', (.6, .6, .6), size=(292, 352), smooth=False); m.box((x1, y0, 0), (x1 + 8, y1, 262), *G, bevel=0); m.box((x0, y0 - 8, 0), (x1, y0, 262), *G, bevel=0); m.box((x0, y1, 0), (x1, y1 + 8, 262), *G, bevel=0); m.box((x0, y0, 260), (x1, y1, 266), *G, bevel=0); r = random.Random(4)
    for y in (-240, -130, -20): [m.box((x1 - 48, y - 1.5, 0), (x1 - 44, y + 1.5, 220), 'Pine', (.5, .42, .34), .3), m.box((x1 - 5, y - 1.5, 0), (x1 - 1, y + 1.5, 220), 'Pine', (.5, .42, .34), .3)]
    for z in (18, 78, 138, 198):
        m.box((x1 - 48, -244, z), (x1 - 1, -16, z + 2.4), 'Pine', (.5, .42, .34), .3, along=1); y = -238
        while y < -60:
            w, h = r.uniform(22, 44), r.uniform(16, 42)
            if r.random() < .7: m.at((x1 - 25, y + w / 2, z + 2.5), (0, 0, r.uniform(-6, 6))); m.box((-17, -w / 2, 0), (17, w / 2, h), 'Carton', (.8, .8, .8), .4); m.at()
            y += w + r.uniform(3, 14)
    m.at((x0 + 120, 40, 0)); [m.box((-24, -24, 38 * i), (24, 24, 38 * i + 37.6), 'Carton', (.7, .7, .7), .5) for i in range(3)]; m.at()
    m = Model('Store_StockDoor')      # zero: its hinge, it reaches to +y
    m.box((-2, 0, 1), (2, 88, 206), 'Bead', (.24, .30, .26), .4, shift=(0, 0)); [(m.box((-3.8, 3, z), (-1.9, 85, z + 13), 'Pine', (.34, .36, .30), .5, along=1), m.box((1.9, 3, z), (3.8, 85, z + 13), 'Pine', (.34, .36, .30), .5, along=1), m.box((-4.3, 0, z + 4), (-3.7, 34, z + 8), *IRON, bevel=.2)) for z in (20, 104, 180)]
    for s in (-1, 1): m.box((s * 2, 78, 88), (s * 2.7, 84, 104), *IRON, bevel=.2); m.tube([(s * 2.6, 81, 97), (s * 6, 81, 97)], .9, *IRON); m.ball((s * 7, 81, 97), 2.7, 'Plain', (.60, .56, .48), seg=14, rings=10)
def panes():
    g, f, n = Model('Store_Glass'), Model('Store_Frost'), Model('Store_Name')
    for a, b in WIN:
        g.box((-8.2, a + 3, 63), (-7.8, b - 3, 237), 'Glass', bevel=0); c = (a + b) / 2
        for y0, y1 in ((a + 5, c - 2), (c + 2, b - 5)): f.card([(-7.2, y1, 66), (-7.2, y0, 66), (-7.2, y0, 200), (-7.2, y1, 200)], 'Frost'); f.card([(-7.2, y1, 205), (-7.2, y0, 205), (-7.2, y0, 235), (-7.2, y1, 235)], 'Frost')
    for a, b in WIN: c = (a + b) / 2; onx(n, -7.5, c, 150, 168, 70, 'name', -1)       # written for the street, so from in here it is the wrong way round
def door():
    m = Model('Store_Door'); T = 'Wood', (1.05, 1, .95)       # hinge at 0, reaches 100 to +y, glass above and two panels below
    for y0, y1, z0, z1 in ((.5, 13, 2, 212), (87, 99.5, 2, 212), (.5, 99.5, 2, 26), (.5, 99.5, 78, 92), (.5, 99.5, 200, 212), (48, 52, 26, 78)): m.box((-2.3, y0, z0), (2.3, y1, z1), *T, bevel=.7, along=1 if y1 - y0 > 20 else 2)
    for y0, y1 in ((12, 49), (51, 88)): m.box((-1, y0, 25), (1, y1, 79), *T, bevel=0, along=2); m.box((-1.7, y0 + 6, 31), (1.7, y1 - 6, 73), *T, bevel=1.4, along=2)
    m.box((-.3, 12, 91), (.3, 88, 201), 'Glass', bevel=0); m.card([(.9, 87, 92), (.9, 13, 92), (.9, 13, 200), (.9, 87, 200)], 'Frost'); m.box((2.2, 14, 6), (2.7, 86, 22), *BRASS, bevel=.2)
    m.box((2.2, 90.5, 86), (3, 96.5, 112), *BRASS, bevel=.3); m.tube(curve([(3, 93.5, 109), (7, 93.5, 107), (7.6, 93.5, 99), (6.6, 93.5, 91), (3, 93.5, 89)], 4), .9, *BRASS); [m.tube([(2.6, .3, z), (2.6, .3, z + 10)], .8, *BRASS) for z in (18, 100, 188)]
    b = Model('Store_DoorBell')         # on its spring over the door; somebody has tied a rag round it
    b.box((2.8, -4, 222), (3.8, 4, 231), *BRASS, bevel=.3); b.tube(curve([(3.6, 0, 228), (10, 0, 236), (18, 0, 238), (24, 0, 232), (25, 0, 224)], 5), .35, *BRASS, seg=6); b.at((25, 0, 212)); b.lathe([[4.8, 0], [4.6, .8], [3.6, 3], [3.2, 7], [2, 9.4], [.8, 10], [.6, 12]], *BRASS, seg=20, cap=False)
    b.sheet(lambda u, v: ((5.2 - 1.6 * v + .5 * math.sin(9 * 2 * math.pi * u) * (1 - v) + .3 * math.sin(4 * 2 * math.pi * u)) * math.cos(2 * math.pi * u), (5.2 - 1.6 * v + .5 * math.sin(9 * 2 * math.pi * u) * (1 - v)) * math.sin(2 * math.pi * u), -4 - 1.2 * math.sin(3 * 2 * math.pi * u) + 12 * v), 36, 6, 'Canvas', (.70, .64, .52)); b.tube(ring(4.4, 4.6, 16), .4, 'Canvas', (.4, .3, .2), closed=True, seg=5); b.tube([(4.4, 0, 4.6), (6, 1, 2), (6.4, 1.6, -3)], .35, 'Canvas', (.4, .3, .2), seg=5); b.at()
def lamps_():
    """The shop's own lamps: milk glass on rods, dead."""
    m = Model('Store_Globe'); m.lathe([[7, 92], [7.4, 91], [5, 88], [1.4, 86]], *BRASS, seg=20); m.tube([(0, 0, 18), (0, 0, 88)], .9, *BRASS); m.lathe([[5.6, 13], [6.2, 14], [5.4, 17], [2, 19]], *BRASS, seg=20); m.lathe([[.1, -14], [7, -13], [14, -8], [17, 0], [15, 7], [9, 11], [5.6, 13.6]], 'Plain', (.42, .40, .35), seg=28, cap=False)
def floor_():
    m = Model('Store_Marks'); r = random.Random(5)
    for x, y, s, a in ((130, -6, 170, 8), (330, -78, 150, -24)): flat_(m, x, y, .16 + .02 * (x % 7), s, s * .8, 'dirt', a)
    for i in range(11): x = 60 + 34 * i; y = -4 - 9.2 * i + (9 if i % 2 else -9); flat_(m, x, y, .5 + .02 * i, 13, 30, 'foot', -15 + (6 if i % 2 else -6) + r.uniform(-5, 5), i % 2 == 0)
    s = Model('Store_Snow'); q = np.random.default_rng(3); ph = q.uniform(0, 6.3, 6)
    def f(u, v): a = 2 * v - 1; reach = 64 + 18 * math.sin(3 * a + ph[0]) + 9 * math.sin(9 * a + ph[1]); x = 3 + reach * u; y = a * (52 + 14 * u); return (x, y, 2.4 * (1 - u) ** 1.4 * (.4 + abs(a)) + .5 + .5 * math.sin(x * .3 + y * .13) * math.sin(y * .24) * u ** .5 - 1.6 * u ** 3 - 3 * max(0, abs(a) - .82))
    s.sheet(f, 22, 30, 'Snow', size=(80, 120)); [s.ball((x, y, .15), (k * 1.8, k * 1.3, k * .45), 'Snow', seg=7, rings=4) for x, y, k in [(70 + abs(q.normal(0, 90)), q.normal(-30, 45), q.uniform(.4, 1.5)) for _ in range(40)]]
    for a, b in WIN: s.sheet(lambda u, v: (-12.5 - 26 * (1 - v), a + (b - a) * u, 56 + (9 + 5 * math.sin(5 * u + a)) * min(1, 9 * u, 9 * (1 - u)) ** .5 * v), 22, 4, 'Snow', size=(b - a, 26))

# ---------------------------------------------------------------- the counter and the wall of drawers
def counter():
    m = Model('Store_Counter'); (x0, x1), (y0, y1) = CX, CY; T = 'Wood', (1.1, 1.05, 1)
    m.box((x0 - 4, y0, 92), (x1 + 4, y1 + 4, 96.4), *T, bevel=1.4, seg=3, along=0); m.box((x0 - 2, y0 + 2, 88.6), (x1 + 2, y1 + 2, 92), *T, bevel=.8, along=0); m.box((x0 + 2, y1 - 8, 0), (x1 - 2, y1 - 5, 9), 'Plain', DARK, .3); m.box((x0, y1 - 4, 9), (x1, y1 - 1.5, 89), *OAK, bevel=.3, along=0)
    n = 6; w = (x1 - x0) / n
    for i in range(n + 1): x = x0 + i * w; m.box((x - 5 if i else x, y1 - 2, 9), (x + 5 if i < n else x, y1 + 1, 89), *OAK, bevel=.6, along=2)
    for z0, z1 in ((9, 20), (80, 89)): m.box((x0, y1 - 2, z0), (x1, y1 + .8, z1), *OAK, bevel=.6, along=0)
    for i in range(n): m.box((x0 + i * w + 11, y1 - 2, 26), (x0 + (i + 1) * w - 11, y1 - .4, 74), *OAK, bevel=1.4, along=2)
    for x, s in ((x0, 1), (x1, -1)): m.box((x, y0 + 3, 0), (x + s * 3, y1 - 1, 89), *OAK, bevel=.4, along=2)
    m.box((x0 + 3, y0 + 4, 44), (x1 - 3, y1 - 5, 46), 'Pine', (.6, .5, .4), .3, along=0); m.box((x0 + 3, y0 + 4, 8), (x1 - 3, y1 - 5, 10), 'Pine', (.6, .5, .4), .3, along=0)
    m.box((x0 + 160, y1 + .6, 96.1), (x0 + 344, y1 + 2.6, 96.8), *BRASS, bevel=.15); [m.box((x0 + 160 + 5 * i, y1 + .6, 96.7), (x0 + 160.4 + 5 * i, y1 + (2.6 if i % 6 == 0 else 1.6), 96.95), 'Plain', DARK, 0) for i in range(37)]       # the yard in brass, let into the edge
    paper(m, x0 + 2.5 * w, y1 + 1.35, 58, 27, 36, 'notice', 'y', -2)
    # over it a brass rail with hooks: where the chimes used to hang
    z = 226; m.tube([(x0 + 20, -183, z), (x1 - 20, -183, z)], 1.1, *BRASS, seg=10); [m.tube([(x, -183, z), (x, -183, H - 1)], .7, *BRASS, seg=6) for x in (x0 + 40, x0 + 220, x1 - 40)]; r = random.Random(7)
    for i in range(14): x = x0 + 34 + 28.5 * i + r.uniform(-7, 7); a = r.uniform(-1.4, 1.4); c, s = math.cos(a), math.sin(a); m.tube([(x + p * c, -183 + p * s, z + q) for p, q in ((-1.4, .6), (0, 1.9), (1.6, .4), (1.2, -2), (0, -4.4), (-1.8, -6.6), (-.4, -8.6), (1.4, -7.4))], .26, 'Steel', seg=5); (m.tube([(x, -183, z - 8.2), (x + .3, -183.2, z - 13), (x - .2, -183, z - 14 - 9 * r.random())], .12, 'Canvas', (.6, .5, .4), seg=4) if i % 3 == 0 else None)
def till():
    """The cash register. Zero under its middle, its keys to -y; the drawer is out and empty."""
    m = Model('Store_Till'); m.box((-23, -20, 0), (23, 21, 12), 'Wood', bevel=1.2, along=0); m.box((-20, -31, 2), (20, -19, 3), 'Wood', bevel=.2); [m.box(a, b, 'Wood', bevel=.3) for a, b in (((-21, -33, 1.6), (21, -31, 11)), ((-20, -31, 2), (-19, -19, 9)), ((19, -31, 2), (20, -19, 9)), ((-7, -31, 2), (-6, -19, 8)), ((6, -31, 2), (7, -19, 8)))]; m.ball((0, -34, 6.4), 1.5, *BRASS, seg=10, rings=8)
    pr = [(-18, 12), (19, 12), (19, 40), (15, 44), (3, 44), (-3, 37), (-17, 19)]; m.extrude(pr, 0, -20, 20, *BRASS); C(m, [(18, -17.8, 19.4), (-18, -17.8, 19.4), (-18, -3.6, 36.9), (18, -3.6, 36.9)], 'keys')
    for i in range(6):
        for j in range(5): f = .10 + j * .20; x = 14.8 - i * 5.95; y, z = -17.8 + 14.2 * f, 19.4 + 17.5 * f; m.tube([(x, y - .2, z + .2), (x, y - 1.9, z + 1.5)], [1.2, 1.35], 'Plain', WHITE if i < 5 else (.35, .04, .03), seg=9)
    [m.tube([(s * 20.4, -17, 14), (s * 20.4, -3, 36), (s * 20.4, 4, 43), (s * 20.4, 16, 43), (s * 20.4, 19, 39), (s * 20.4, 19, 13)], 1, *BRASS, seg=8) for s in (-1, 1)]
    m.box((-17, 3, 44), (17, 14, 57), *BRASS, bevel=1.6); m.box((-14.5, 2.6, 46.5), (14.5, 3.2, 54.5), 'Plain', DARK, .1); m.box((-3, 2, 47.4), (3, 2.7, 53.6), 'Plain', WHITE, .2); m.tube(curve([(-17, 8.5, 57), (-10, 8.5, 60), (0, 8.5, 62), (10, 8.5, 60), (17, 8.5, 57)], 4), 1, *BRASS); m.tube([(20, 4, 26), (24, 4, 26), (24, -6, 34)], .9, 'Steel', seg=8); m.tube([(24, -6, 34), (30, -6, 34)], 1.5, 'Wood', seg=10)
def drawers():
    m = Model('Store_Drawers'); x0, x1 = CX; y = -W + 27; T = 'Wood', (1.15, 1.05, .95); r = random.Random(12)
    m.box((x0, -W, 0), (x1, y - 1.2, 254), *T, bevel=.4, along=0); m.box((x0 - 3, -W, 254), (x1 + 3, y + 5, 260), *T, bevel=1.4, along=0); m.box((x0 - 2, -W, 74), (x1 + 2, y + 5, 78), *T, bevel=1, along=0); m.box((x0, y - 2, 0), (x1, y + .6, 9), 'Plain', DARK, .3)
    for i in range(6): a = x0 + 4 + i * 72.7; m.box((a, y - 1.4, 11), (a + 68, y + 1, 72), *OAK, bevel=.8, along=2); m.box((a + 10, y, 20), (a + 58, y + 1.9, 63), *OAK, bevel=1.2, along=2); m.ball((a + (62 if i % 2 == 0 else 6), y + 2.6, 46), 1.5, *BRASS, seg=9, rings=7)
    n, k = 20, 11; w, h = (x1 - x0 - 6) / n, 15.6
    for j in range(k):
        for i in range(n):
            a, z = x0 + 3 + i * w, 80.5 + j * h; o = {(4, 5): 13, (9, 3): 5, (13, 7): 8, (6, 8): 3}.get((i, j), 0); t = r.uniform(1.0, 1.4)
            if (i, j) == (11, 5): m.box((a + 1, y - 1.3, z + .8), (a + w - .6, y - 1.0, z + h - .6), 'Plain', DARK, 0); continue        # one drawer is gone altogether
            if o: [m.box((q, y - 2, z + 1.4), (q + .8, y + o, z + h - 3), 'Pine', (.6, .5, .4), 0) for q in (a + 1.4, a + w - 2)]; m.box((a + 1.4, y - 2, z + 1.4), (a + w - 1.4, y + o, z + 2.2), 'Pine', (.5, .4, .3), 0)
            m.box((a + .7, y - 1 + o, z + .6), (a + w - .4, y + .9 + o, z + h - .4), 'Wood', (t, t * .92, t * .84), .5, seg=1, along=0); f = y + .98 + o; b, c = a + w / 2, z + h - 4.2; C(m, [(b - 5.6, f + .06, c - 1.6), (b + 5.6, f + .06, c - 1.6), (b + 5.6, f + .06, c + 1.6), (b - 5.6, f + .06, c + 1.6)], 'label%d' % ((i * 5 + j * 7) % 24))
            m.add([(b - 3.2, f, z + 7.4), (b + 3.2, f, z + 7.4), (b + 2.8, f + 2.2, z + 6.4), (b - 2.8, f + 2.2, z + 6.4), (b - 3.2, f, z + 3.8), (b + 3.2, f, z + 3.8), (b + 2.6, f + 2.4, z + 4.4), (b - 2.6, f + 2.4, z + 4.4)], [[0, 1, 2, 3], [3, 2, 6, 7], [0, 3, 7, 4], [1, 5, 6, 2]], *BRASS)
    m.tube([(x0 - 10, y + 9, 246), (x1 + 10, y + 9, 246)], 1.3, *IRON, seg=10); [m.tube([(x, y + 3, 252), (x, y + 9, 250), (x, y + 9, 246)], .8, *IRON, seg=6) for x in (x0 + 4, (x0 + x1) / 2, x1 - 4)]
    paper(m, x0 + 214, y + 1.3, 166, 30, 44, 'returns', 'y', 2.5)
    m = Model('Store_Ladder')       # hangs on that rail; zero under the rail
    for s in (-1, 1): m.tube([(s * 20, 42, 5), (s * 19, 0, 252)], 2.1, 'Pine', (.75, .55, .36), seg=6); m.tube([(s * 19, .6, 250), (s * 19, -3.6, 251), (s * 19, -3, 246)], .7, *IRON, seg=6); m.tube([(s * 19 - 1, -2.6, 249.4), (s * 19 + 1, -2.6, 249.4)], 2.2, *IRON, seg=12); m.tube([(s * 20 - 1.3, 42, 3.4), (s * 20 + 1.3, 42, 3.4)], 3.4, *IRON, seg=14)
    [m.box((-19, 42 - 42 * z / 252 - 5, z - 1.1), (19, 42 - 42 * z / 252 + 5, z + 1.1), 'Pine', (.70, .52, .34), .5, along=0) for z in range(32, 250, 29)]
CHIME = ((5, 1.05, (.54, .60, .67)), (6, .88, (.38, .43, .49)), (5, 1.05, (.60, .62, .62)))        # how many tubes, how thick, their metal: always bright, never red
def chimes():
    """Wind chimes laid flat, the tubes side by side from the longest to the shortest, a cloth round the middle so that they cannot touch: three kinds.
    Zero on the counter; the wooden disc they hung by to -y, the open ends of the tubes, the striker and the sail to +y. A fourth still hangs, unwrapped."""
    cl = (('Canvas', (.62, .58, .49)), ('Canvas', (.25, .31, .38)), ('Canvas', (.40, .42, .36))); W0, W1 = ('Wood', (1.0, .95, .85)), ('Pine', (.52, .42, .30)); STR = 'Canvas', (.55, .43, .28)
    for k in range(3):
        m = Model('Store_Chime%d' % k); r = random.Random(20 + k); n, q, metal = CHIME[k]; wood = (W1, W0, W1)[k]; ph = [r.uniform(0, 6.3) for _ in range(4)]; p = 2.62 * q; s = 1 if k % 2 else -1; X = [s * p * (i - (n - 1) / 2) for i in range(n)]; zc = 5.3
        for i, x in enumerate(X):         # each a good hand shorter than its neighbour
            b = -13.6 + r.uniform(-.5, .5); e = 19.0 - (20.0 / n) * i + r.uniform(-.5, .5); w = r.uniform(-.022, .022); u = lambda y: x + w * (y - b); m.tube([(u(b), b, q + .05), (u(e), e, q + .05)], q, 'Enamel', metal, seg=14); [m.tube([(u(y), y + d, q + .05), (u(y), y + d * 2, q + .05)], q * .80, 'Plain', DARK, seg=14) for y, d in ((b, -.01), (e, .01))]
            m.tube([(u(b + 1.8) - q * 1.02, b + 1.8, q + .1), (u(b + 1.8) + q * 1.02, b + 1.8, q + .1)], .2, 'Plain', DARK, seg=5); a = math.pi * (.08 + .84 * i / (n - 1)); m.tube(curve([(u(b + 1.8) - q * .9, b + 1.8, q * 1.6), (u(b) * .96, b - 1.8, q * 1.3), (-s * 4.0 * math.cos(a), -20.2, 1.6 + 5.6 * math.sin(a))], 3), .15, *STR, seg=4)
        m.at((0, -21.2, zc), (90 - 8, 0, 0)); m.lathe([[4.7, -.7], [5.2, -.4], [5.2, .4], [4.7, .7]], *wood, seg=26); m.at()        # the disc everything hangs from, leaning on its edge
        m.tube(curve([(0, -21.8, zc + 1), (.6, -24.0, 2.6), (.3, -25.4, .5)], 3), .17, *STR, seg=4); m.tube([(.3 + 1.6 * math.cos(t), -26.8 + 1.6 * math.sin(t), .4) for t in np.linspace(0, 6.283, 15)[:-1]], .24, *BRASS, closed=True, seg=5)
        rx, rz, zt = abs(X[0]) + q + .55, .42, 2 * q + .1; y0, y1 = -9.5, -1.0        # the cloth lies over the row like a sleeve: flat, it dips between the tubes
        def f(u, v, o=0):
            t = 2 * math.pi * u; c, sn = math.cos(t), math.sin(t); lip = max(0, abs(2 * v - 1) - .80) * 5; tie = math.exp(-((v - .28) / .06) ** 2) + math.exp(-((v - .74) / .06) ** 2); x = (rx + .35 * lip - .25 * tie + .10 * math.sin(9 * v + ph[0]) + o * .4) * (1 if c > 0 else -1) * abs(c) ** .72
            top = zt + .34 + .30 * lip - .12 * tie + .15 * math.cos(2 * math.pi * x / p + (math.pi if n % 2 == 0 else 0)) + .16 * math.sin(6 * v + .5 * x + ph[1]) * (1 - tie) + o; e = abs(sn) ** .5; return (x, y0 + (y1 - y0) * v + (.55 * math.sin(3 * t + ph[3]) + .3 * math.sin(8 * t)) * (abs(2 * v - 1) > .97), .04 + (zt * .5 + (top - zt * .5) * e if sn > 0 else zt * .5 * (1 - e) + .0))
        m.sheet(f, 60, 22, *cl[k], size=(34, 10)); m.sheet(lambda u, v: f(.07 + .19 * v * (1 + .1 * math.sin(9 * u)), .03 + .94 * u, .10 + .08 * (v > .9)), 18, 6, *cl[k], size=(10, 7))        # and the flap that ends on top
        for v in (.28, .74):
            for o in (0, .05): m.tube([f(i / 34, v + o, .12) for i in range(34)], .2, *STR, closed=True, seg=5)
            x, y, z = f(.25, v, .16); m.ball((x, y, z + .1), (.65, .55, .45), *STR, seg=8, rings=5); [m.tube(curve([(x, y, z), (x + g * 1.6, y + .7, z + .9), (x + g * 3.0, y + .2, z + .3), (x + g * 1.7, y - .6, z + .1), (x, y, z)], 3), .16, *STR, seg=4) for g in (-1, 1)]; [m.tube(curve([(x, y, z), (x + g * 1.2, y + 1.3, z + .3), (x + g * 2.8, y + 2.1, z + .1)], 3), .16, *STR, seg=4) for g in (-1, 1)]
        # striker and sail, drawn out to the side where the tubes are short
        x = X[-1] * .62; m.at((x, 6.6 + 1.5 * k % 2, .75)); m.lathe([[2.5, -.6], [2.8, -.3], [2.8, .3], [2.5, .6]], *wood, seg=22); m.at(); m.tube(curve([(x, 3, .5), (x, 6.6, 1.5), (x * .9, 12, .3), (x * 1.0, 17.6, .8)], 4), .17, *STR, seg=4)
        m.at((x, 17.2, .15), (0, 0, s * -9)); m.extrude([(-.5, 0), (.5, 0), (2.1, 2.4), (2.3, 5.2), (1.4, 7), (0, 7.6), (-1.4, 7), (-2.3, 5.2), (-2.1, 2.4)], 2, 0, .55, *wood); m.at()
    m = Model('Store_ChimeUp'); n, q = 6, 1.05; wood = W1         # zero: the hook it hangs from. Six tubes round a striker, long to short; it does not move
    m.tube([(0, 0, 0), (.1, 0, -22)], .16, *STR, seg=5); m.tube([(1.5 * math.cos(t), 0, -23.4 + 1.5 * math.sin(t)) for t in np.linspace(0, 6.283, 15)[:-1]], .22, *BRASS, closed=True, seg=5); m.at((0, 0, -31)); m.lathe([[5.6, -.7], [6.2, -.4], [6.2, .4], [5.6, .7]], *wood, seg=30); m.at()
    [m.tube([(0, 0, -24.8), (5.0 * math.cos(t), 5.0 * math.sin(t), -30.3)], .14, *STR, seg=4) for t in (.4, 2.5, 4.6)]
    for i in range(n): t = 2 * math.pi * (i + .3) / n; x, y = 4.9 * math.cos(t), 4.9 * math.sin(t); l = 37 - 4.2 * i; m.tube([(x, y, -35), (x, y, -35 - l)], q, 'Enamel', (.80, .83, .87), seg=14); [m.tube([(x, y, z), (x, y, z + d)], q * .8, 'Plain', DARK, seg=14) for z, d in ((-35, .02), (-35 - l, -.02))]; m.tube([(x - q * 1.03, y, -36.8), (x + q * 1.03, y, -36.8)], .2, 'Plain', DARK, seg=5); [m.tube([(x + g * q, y, -36.8), (x, y, -31.6)], .13, *STR, seg=4) for g in (-1, 1)]
    m.tube([(0, 0, -31.6), (0, 0, -81)], .15, *STR, seg=4); m.at((0, 0, -53)); m.lathe([[2.9, -.7], [3.2, -.4], [3.2, .4], [2.9, .7]], *wood, seg=24); m.at((0, 0, -81), (0, 0, 24)); m.extrude([(-.5, 0), (.5, 0), (2.4, -2.8), (2.7, -6.0), (1.6, -8.2), (0, -8.8), (-1.6, -8.2), (-2.7, -6.0), (-2.4, -2.8)], 1, -.3, .3, *wood); m.at()
    m = Model('Store_OpenCloth')        # the fourteenth: undone, and nothing in it
    m.sheet(lambda u, v: (-19 + 38 * u + 1.6 * math.sin(7 * v + 1), -25 + 50 * v + 1.4 * math.sin(6 * u), .35 + 2.4 * max(0, math.sin(6.5 * u + 2.2 * v + .5)) ** 3 + 1.7 * max(0, math.sin(9 * v - 4 * u)) ** 4 + 5.0 * max(0, u - .82) * (1 + math.sin(8 * v))), 34, 34, 'Canvas', (.74, .69, .58), size=(38, 50)); m.tube(curve([(-14, 6, 1.6), (-4, 9, 3.2), (3, 2, 3.4), (10, 9, 2.4), (5, 15, 2.2), (-5, 13, 2.6), (-10, 19, 1.8)], 5), .3, 'Canvas', (.46, .33, .20), seg=5)
def lantern():
    m = Model('Store_Lantern'); T = 'Enamel', (.028, .060, .042); m.lathe([[8.4, 0], [8.8, .6], [8.8, 1.4], [8, 2], [8, 6.4], [6.4, 7.6], [3.4, 8], [3.2, 10.4]], *T, seg=26); m.lathe([[3.4, 10], [4.2, 10.4], [4.2, 11.4], [3, 12]], *BRASS, seg=18); m.tube([(7.4, 0, 4), (8.6, 0, 4.4), (9.4, 0, 6)], 1.1, *BRASS, seg=8)
    m.lathe([[4.2, 11.4], [6.4, 15], [6.9, 18.6], [5.8, 23], [4.4, 26]], 'Glass', seg=20, cap=False); m.lathe([[4.8, 25.6], [5.2, 26.2], [5.2, 28], [4, 29], [4, 32], [5.4, 32.6], [5, 34], [2, 35.6], [.1, 36]], *T, seg=22, cap=False); m.lathe([[.1, 12.6], [.95, 13.2], [1.4, 14.6], [1.15, 16.6], [.55, 18.8], [.05, 20.6]], 'StoreFlame', seg=12, cap=False)
    for s in (-1, 1): m.tube(curve([(0, s * 7.4, 5), (0, s * 9.8, 8), (0, s * 10.2, 18), (0, s * 9, 27), (0, s * 4.6, 30.6)], 4), .85, *T, seg=8)
    for t in (.6, 2.2, 3.9, 5.5): m.tube([(4.4 * math.cos(t), 4.4 * math.sin(t), 11.4), (7.2 * math.cos(t), 7.2 * math.sin(t), 18.6), (4.8 * math.cos(t), 4.8 * math.sin(t), 26)], .18, 'Steel', seg=4)
    m.tube(ring(7.2, 18.6, 20), .18, 'Steel', closed=True, seg=4); m.tube(curve([(0, -9.6, 24), (9, -8, 21), (14, 0, 18), (9, 8, 21), (0, 9.6, 24)], 5), .3, 'Steel', seg=5)
def onthecounter():
    m = Model('Store_Papers'); z = 96.5
    m.at((512, -174, z), (0, 0, -4)); m.box((-22, -14, 0), (22, 14, .8), 'Plain', (.12, .03, .02), .3); m.box((-20.6, -13, .8), (20.6, 13, 2.2), 'Plain', (.62, .57, .45), .2); flat_(m, 0, 0, 2.35, 41, 24.6, 'ledger', -90); m.tube([(-3, 6, 2.8), (9, 9, 2.8)], .4, 'Plain', (.5, .32, .05), seg=6); m.at()
    y = -148; m.add([(694, y, z), (720, y + 1, z), (719, y - 4, z + 18), (695, y - 5, z + 18), (695, y - 11, z), (719, y - 10, z)], [[0, 1, 2, 3], [3, 2, 5, 4]], 'Plain', (.80, .77, .68)); C(m, [(695.4, y + .1, z + .6), (718.6, y + 1.0, z + .6), (717.8, y - 3.8, z + 17.2), (696.2, y - 4.7, z + 17.2)], 'note')
    m.at((664, -153, z), (0, 0, 20)); m.lathe([[3.8, 0], [4, .5], [4, 7], [3.7, 7.2], [3.6, .8], [.1, .7]], 'Plain', (.5, .47, .4), seg=18, cap=False); m.ball((0, 0, 5.4), (3.4, 3.4, 3.4), 'Canvas', (.5, .36, .22), seg=12, rings=8); m.at()     # the ball of twine
    m.at((752, -152, z), (0, 0, 8)); m.tube([(-9, -1.4, .7), (0, .3, .8), (8, 1.2, .5)], [.5, .6, .15], 'Steel', seg=6); m.tube([(-9, 1.4, .7), (0, -.3, .8), (8, -1.0, .5)], [.5, .6, .15], 'Steel', seg=6); [m.tube(ring(2.1, .8, 12, -11.4, s * 2.2), .5, *IRON, closed=True, seg=5) for s in (-1, 1)]; m.at()

# ---------------------------------------------------------------- the aisles
LEV = (14, 58, 102, 146, 190)
def shelves():
    P_ = 'Pine', (.50, .40, .30); G = 'Paint', (.30, .36, .32)
    m = Model('Store_Gondola'); x0, x1, y0, y1 = 430, 930, 150, 200       # two-sided, 226 high
    for x in (x0, x0 + 125, x0 + 250, x0 + 375, x1): m.box((x - 1.8, y0 + 1, 0), (x + 1.8, y1 - 1, 224), *G, bevel=.5, along=2)
    m.box((x0 - 3, y0 - 1, 223), (x1 + 3, y1 + 1, 227), *G, bevel=.8, along=0); m.box((x0, 174, 10), (x1, 176, 223), *G, bevel=0)
    for z in LEV: m.box((x0, y0, z - 2.6), (x1, y1, z), *P_, bevel=.5, along=0); [m.box((x0, y, z - 4.4), (x1, y + 1.2, z + .5), *G, bevel=.3) for y in (y0 - 1.2, y1)]
    m.box((x0 + 1, y0 + 4, 0), (x1 - 1, y1 - 4, 11), 'Plain', DARK, .2); r = random.Random(3)
    for i, z in enumerate(LEV): [m.card([(x + 9.4, y0 - 1.35, z - 4.2), (x, y0 - 1.35, z - 4.2), (x, y0 - 1.35, z + .4), (x + 9.4, y0 - 1.35, z + .4)], 'Store', SPOT['price']) for x in range(x0 + 30 + 7 * i, x1 - 20, 62)]
    for y in (160, 176, 191):     # hooks on the end board, to the door: the coils of rope are sold, the wood behind them has kept its colour
        m.tube([(x0 - 1.8, y, 172), (x0 - 7, y, 172), (x0 - 8, y, 174.5)], .6, 'Steel', (.5, .5, .5), seg=6)
        O = [(6.6 * math.sin(t) * (1 - .22 * math.cos(t)), 155 + 17 * math.cos(t)) for t in np.linspace(0, 6.283, 21)[:-1]]; I = [(.72 * a, 155 + .84 * (b - 155)) for a, b in O]; m.add([(x0 - 2.0, y + a, b) for a, b in O + I], [[j, (j + 1) % 20, 20 + (j + 1) % 20, 20 + j] for j in range(20)], 'Paint', (.44, .50, .45)); onx(m, x0 - 8.6, y, 166, 8, 4.2, 'rope', -1, (y % 7) - 3)
    onx(m, x0 - 2.0, 175, 196, 26, 13.5, 'rope', -1, 1.5); m.box((x0 - 3.4, y0 + 1, 0), (x0 - 1.6, y1 - 1, 10), 'Plain', DARK, .3)
    m = Model('Store_WallShelf')     # against the wall at y 0, the room at -y; 280 long, zero its left end
    for x in (1.8, 93, 187, 278.2): m.box((x - 1.8, -34, 0), (x + 1.8, 0, 224), *G, bevel=.5, along=2)
    m.box((-1, -36, 223), (281, 0, 227), *G, bevel=.8, along=0); m.box((0, -1.4, 10), (280, -.2, 223), *G, bevel=0); m.box((2, -31, 0), (278, -2, 11), 'Plain', DARK, .2)
    for z in LEV: m.box((0, -35, z - 2.6), (280, 0, z), *P_, bevel=.5, along=0); m.box((0, -36.2, z - 4.4), (280, -35, z + .5), *G, bevel=.3)
def goods():
    for i in range(6): m = Model('Store_Tin%d' % i); r = 8.4; m.lathe([[r, 0], [r + .35, .3], [r, .8], [r, 17.6], [r + .4, 18], [r + .4, 18.8], [r - .7, 18.9], [r - .9, 18.1], [r - 1.6, 18.1], [r - 1.8, 18.7], [.1, 18.7]], *ZINC, seg=22, cap=False); wrap(m, r + .14, 1.4, 16.8, 'paint%d' % i, 2.7, -math.pi / 2, 10); m.tube(curve([(r + .3, 0, 15), (5.5, -r - .9, 10.6 - 3), (-5.5, -r - .9, 7.4), (-r - .3, 0, 15)], 4), .18, 'Steel', seg=4)
    r = random.Random(6)
    for i, (w, d, h, t) in enumerate(((30, 22, 20, (.95, .92, .88)), (22, 24, 28, (.8, .78, .74)), (38, 26, 15, (1, 1, 1)))): m = Model('Store_Box%d' % i); m.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), 'Carton', t, .5); m.box((-w / 2 - .06, -3, h - 7), (w / 2 + .06, 3, h + .08), 'Plain', (.42, .34, .22), 0); m.box((-7, -d / 2 - .12, h * .3), (7, -d / 2, h * .3 + 8), 'Plain', (.62, .58, .48), 0); [m.box((-5, -d / 2 - .2, h * .3 + 1.6 + 2 * j), (5 - 3 * (j == 2), -d / 2 - .1, h * .3 + 2.3 + 2 * j), 'Plain', DARK, 0) for j in range(3)]
    m = Model('Store_Jar'); m.lathe([[4.6, 0], [4.9, .6], [4.9, 11.6], [3.6, 13.4]], 'Glass', seg=14, cap=False); m.lathe([[4.5, .6], [4.5, 8.4], [.1, 9.2]], 'Steel', (.45, .38, .26), seg=12, cap=False); m.lathe([[3.9, 13.2], [4, 15], [3.6, 15.3]], *ZINC, seg=14)
    m = Model('Store_Oil'); m.box((-7, -5, 0), (7, 5, 21), 'Enamel', (.10, .22, .30), 1.0); m.lathe([[1.8, 20.8], [1.8, 23.4]], *IRON, seg=10); m.box((-5, -5.15, 5), (5, -4.9, 16), 'Plain', (.60, .54, .36), .1)
    m = Model('Store_Kettle'); m.lathe([[10, 0], [11, .6], [11.6, 4], [10.4, 11], [6, 15], [5, 15.4], [4.8, 16.4], [1.6, 17.2], [1.4, 19], [.1, 19.4]], 'Enamel', (.12, .20, .34), seg=24, cap=False); m.tube([(9, 0, 6), (15, 0, 10), (17.6, 0, 15)], [2.2, 1.6, 1.1], 'Enamel', (.12, .20, .34), seg=10); m.tube(curve([(-8, 0, 13), (-6, 0, 23), (6, 0, 23), (8, 0, 13)], 4), .7, *IRON, seg=7)
    m = Model('Store_Bucket'); m.lathe([[10.6, 0], [11, 0], [14.6, 26], [15.4, 26.4], [15.2, 27], [14.4, 26.6], [10.6, 1.4], [.1, 1.4]], *ZINC, seg=26, cap=False); [m.lathe([[q, z], [q + .5, z + .7], [q + .2, z + 1.4]], *ZINC, seg=26, cap=False) for q, z in ((11.8, 6), (13.6, 19))]; m.tube(curve([(-15, 0, 24), (-10, 13, 23), (0, 17, 22.4), (10, 13, 23), (15, 0, 24)], 4), .35, 'Steel', seg=5)
    m = Model('Store_Tub'); m.lathe([[24, 0], [24.4, .3], [29, 27], [30.4, 27.6], [30, 28.4], [28.4, 27.4], [24, 1.6], [.1, 1.6]], *ZINC, seg=36, cap=False); [m.tube(curve([(s * 28, -6, 21), (s * 32, -5, 22), (s * 32, 5, 22), (s * 28, 6, 21)], 3), .7, 'Steel', seg=6) for s in (-1, 1)]
    m = Model('Store_Sack')         # 50 lb of salt, lying; it sags over what is under it
    def f(u, v): t = 2 * math.pi * u; y = -30 + 60 * v; e = min(1, (1 - abs(2 * v - 1)) * 4.2) ** .5; c, s = math.cos(t), math.sin(t); return ((19 + 1.4 * math.sin(5 * v + 1)) * (.86 + .14 * e) * abs(c) ** .7 * (1 if c > 0 else -1), y, 5.6 + (5.6 * e + .3) * abs(s) ** .8 * (1 if s > 0 else -1) + .5 * math.sin(7 * v + 3 * t) * e)
    m.sheet(f, 32, 18, 'Canvas', (.72, .68, .60), size=(80, 60)); u0, v0, u1, v1 = SPOT['salt']; n = 8; Q = [f(.06 + .38 * i / n, .16 + .68 * j / n) for j in range(n + 1) for i in range(n + 1)]; m.add([(x, y, z + .28) for x, y, z in Q], [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(n) for i in range(n)], 'Store', uv=[[(u0 + (u1 - u0) * (j + b) / n, v1 - (v1 - v0) * (i + a) / n) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(n) for i in range(n)], smooth=True)
    [m.tube([(x, s * 30, 5.8 + .3 * math.sin(x)) for x in np.linspace(-15, 15, 9)], .35, 'Canvas', (.6, .5, .4), seg=4) for s in (-1, 1)]
def stock_up():
    """Fills the shelves. More is gone than there: the town came by before the storm."""
    r = random.Random(14)
    for lv, z in enumerate(LEV):
        x = 440
        while x < 920:          # the side of the counter: paint, in runs of one colour
            if min(abs(x - q) for q in (430, 555, 680, 805, 930)) < 11: x += 6; continue
            seg = int((x - 430) // 62.5); keep = random.Random(seg * 7 + lv).random()
            if keep < .56 and lv < 4: k = (seg + 2 * lv) % 6; place('Store_Tin%d' % k, (x, 160.5 + r.uniform(-1, 1), z), r.uniform(-16, 16)); (place('Store_Tin%d' % k, (x + r.uniform(-1, 1), 160.8, z + 18.9), r.uniform(-24, 24)) if keep < .30 and r.random() < .7 else None); x += 18.6
            elif lv == 4 and keep < .6: b = seg % 3; place('Store_Box%d' % b, (x + 12, 163, z), r.uniform(-7, 7)); x += 42
            else: x += r.choice((22, 30, 44))
        x = 446
        while x < 915:          # its other side, seen from the far aisle
            if min(abs(x - q) for q in (430, 555, 680, 805, 930)) < 17: x += 8; continue
            what = r.choice(('Box0', 'Box1', 'Jar', 'Jar', 'Oil', 'Kettle', None, None, None)); (place('Store_' + what, (x, 187, z), 180 + r.uniform(-9, 9)) if what else None); x += {'Box0': 33, 'Box1': 27, 'Jar': 11, 'Oil': 16, 'Kettle': 32}.get(what, 30)
        for a in (430, 712):
            x = a + 16
            while x < a + 268:
                if min(abs(x - a - q) for q in (2, 93, 187, 278)) < 18: x += 8; continue
                what = r.choice(('Box0', 'Box1', 'Jar', 'Oil', 'Bucket', 'Kettle', 'Tin5', 'Tin1', None, None, None, None)); (place('Store_' + what, (x, W - 17, z), r.uniform(-12, 12)) if what else None); x += {'Box0': 33, 'Box1': 26, 'Jar': 11, 'Oil': 16, 'Bucket': 33, 'Kettle': 34, 'Tin5': 19, 'Tin1': 19}.get(what, 34)
def seeds():
    """A wire rack of last year's seed at the end of the shelves; read towards +x. Zero on the floor under its front."""
    m = Model('Store_Seeds'); G = 'Enamel', (.12, .20, .12); m.box((0, -25, 0), (22, 25, 3), *G, bevel=.6); [m.box((14, s * 23 - 1, 3), (16.4, s * 23 + 1, 176), *G, bevel=.4) for s in (-1, 1)]; m.box((12, -26, 174), (14.4, 26, 188), *G, bevel=.4); onx(m, 11.8, 0, 181, 50, 12, 'seedtop'); r = random.Random(2)
    for j in range(6):
        z = 26 + 24.5 * j; [m.tube([(x, -24, z + q), (x, 24, z + q)], .35, 'Steel', (.6, .6, .6), seg=5) for x, q in ((4, 0), (4, 6), (13, 0))]; [m.tube([(4, y, z + 6), (4, y, z), (14, y, z)], .3, 'Steel', (.6, .6, .6), seg=5) for y in (-24, -12, 0, 12, 24)]
        for i in range(4):
            n = r.choice((0, 0, 1, 2, 3))
            for q in range(n): y = -18 + 12 * i + r.uniform(-.6, .6); x = 12 - 1.3 * q; t = r.uniform(-.3, .3); k = (i + 4 * (j % 2)) % 8; m.box((x - .05, y - 5.1, z + .3), (x + .25, y + 5.1, z + 16.4), 'Plain', (.74, .70, .56), 0) if q == n - 1 else None; onx(m, x - .1, y, z + 8.3, 10.2, 16.1, 'seed%d' % k)
def reels():
    """Rope and chain on spools, on two rods. The rope is sold out: six bare spools; chain is left, it is too heavy to walk with. Zero: the wall at y 0, the room at -y; read towards +y."""
    m = Model('Store_Reels'); m.box((-140, -3, 88), (140, 0, 96), 'Pine', (.5, .4, .3), .5, along=0)
    for x in (-138, 0, 138): m.box((x - 2.4, -44, 100), (x + 2.4, 0, 105), *IRON, bevel=.5); m.box((x - 2.4, -44, 164), (x + 2.4, 0, 169), *IRON, bevel=.5); m.box((x - 2.4, -4, 88), (x + 2.4, 0, 214), *IRON, bevel=.5)
    [m.tube([(-140, -34, z), (140, -34, z)], 1.3, 'Steel', seg=8) for z in (108, 172)]; r = random.Random(9)
    for i, (x, z, kind, full) in enumerate(((-112, 172, 'rope', 14), (-68, 172, 'rope', 9), (-26, 172, 'chain', 12), (26, 172, 'rope', 6), (72, 172, 'chain', 7), (114, 172, 'rope', 11), (-108, 108, 'chain', 14), (-58, 108, 'chain', 9), (-22, 108, 'rope', 5), (30, 108, 'chain', 6), (84, 108, 'rope', 13))):
        w = (15, 13, 12)[i % 3]; m.at((x, -34, z), (0, 90, 0)); [m.lathe([[1.6, s * w - .6], [21, s * w - .6], [21.4, s * w], [21, s * w + .6], [1.6, s * w + .6]], 'Pine', (.62, .48, .32) if i % 2 else (.45, .14, .10), seg=28) for s in (-1, 1)]; m.lathe([[full, -w + .6], [full, w - .6]], 'Pine', (.5, .4, .3), seg=20, cap=False) if full < 7 and kind != 'rope' else None; m.at((x, -34, z))
        t = (.62, .47, .28) if i % 4 else (.70, .70, .64); q = 1.15 if kind == 'rope' else .95; k = int((2 * w - 3) // (2.1 * q))
        if kind == 'rope':       # sold to the last foot: the bare core, rubbed pale, and the staple the end was held with
            m.at((x, -34, z), (0, 90, 0)); m.lathe([[5.4, -w + .6], [5.2, 0], [5.4, w - .6]], 'Pine', (.72, .58, .42), seg=20, cap=False); m.at((x, -34, z)); m.tube([(w * .4, -5.1, 1), (w * .4, -6, 1), (w * .4, -6, -1), (w * .4, -5.1, -1)], .2, 'Steel', seg=4); m.at(); continue
        if full >= 7: [m.tube([(-w + 2 + 2.1 * q * j, full * math.cos(a), full * math.sin(a)) for a in np.linspace(0, 6.283, 17)[:-1]], q, 'Canvas' if kind == 'rope' else 'Steel', t if kind == 'rope' else (.40, .40, .40), closed=True, seg=5) for j in range(k + 1)]
        d = r.uniform(24, 46); e = [(3, -full, 0), (3, -full - .4, -10), (3.6, -full + 1, -d)]
        if kind == 'rope': m.tube(curve(e, 4), q, 'Canvas', t, seg=6); m.ball(e[-1], (1.7, 1.7, 2.2), 'Canvas', t, seg=8, rings=6)
        else:
            for c in range(int(d // 3)): a = c % 2; m.tube([(3 + p * a * 1.1, -full - .2 + p * (1 - a) * 1.1, -3 * c + o) for p, o in ((1, 1.2), (1, -1.2), (0, -2.1), (-1, -1.2), (-1, 1.2), (0, 2.1))], .42, 'Steel', (.40, .40, .40), closed=True, seg=5)
        m.at()
    for x in (-112, -68, 26, 114): ony(m, -.4, x, 199, 13, 6.8, 'rope', -1)
    for x in (-26, 72): ony(m, -.4, x, 199, 13, 6.8, 'chain', -1)
    m.box((-52, -2.4, 214), (52, 0, 254), 'Wood', bevel=.6); ony(m, -2.7, 0, 234, 98, 35, 'byfoot', -1)
def bins():
    """Five nail bins, tipped to the front, with the scoop. Zero: the wall at y 0, the room at -y."""
    m = Model('Store_Bins'); T = 'Pine', (.52, .38, .25); n = 5; w = 38; r = random.Random(5)
    for i in range(n + 1): x = -95 + w * i; m.extrude([(-54, 0), (0, 0), (0, 82), (-14, 82), (-54, 46)], 0, x - 1, x + 1, *T)
    m.box((-95, -54, 0), (95, -52, 42), *T, bevel=.4, along=0); m.box((-96, -56, 40), (96, -50, 44.4), *T, bevel=.6, along=0); m.box((-96, -14, 81), (96, 0, 84), *T, bevel=.6, along=0); m.box((-95, -2, 0), (95, -.4, 82), *T, bevel=0)
    u0, v0, u1, v1 = SPOT['nails']
    for i in range(n):
        x = -95 + w * (i + .5); lv = (26, 8, 30, 16, 5)[i]; m.sheet(lambda u, v: (x - 18 + 36 * u, -52 + 49 * v, 14 + lv * .5 + lv * .62 * v + 1.6 * math.sin(9 * u + i) * math.sin(7 * v)), 8, 8, 'Steel', (.13, .125, .12), size=(36, 50)); C(m, [(x + 8, -54.3, 24), (x - 8, -54.3, 24), (x - 8, -54.3, 39), (x + 8, -54.3, 39)], 'nails', (u0 + (u1 - u0) * i / n, v0, u0 + (u1 - u0) * (i + 1) / n, v1))
        for _ in range(60): a, b, t = r.uniform(-15, 15), r.uniform(.06, .94), r.uniform(0, 3.14); z = 14 + lv * .5 + lv * .62 * b + 1.8 + r.uniform(-.8, .6); y = -52 + 49 * b; l = 1.8 + .7 * i; d = r.uniform(-.8, .8); m.tube([(x + a - l * math.cos(t), y - l * math.sin(t) * .6, z - d), (x + a + l * math.cos(t), y + l * math.sin(t) * .6, z + d)], [.24, .16], 'Steel', (.45, .45, .45), seg=4)
    m.at((-20, -30, 42), (0, 0, 60)); m.sheet(lambda u, v: (-8 + 18 * u, (4.6 - 1.2 * (u < .1)) * math.cos(math.pi * v), 1 - 4.0 * math.sin(math.pi * v)), 6, 8, *ZINC); m.tube([(-8, 0, -1), (-17, 0, 1.5)], 1.2, 'Pine', (.6, .4, .25), seg=8); m.at()
def scale():
    """A hanging scale with a pan, from a bracket. Zero: the wall at y 0, the room at -y; its face to -y."""
    m = Model('Store_Scale'); m.box((-3, -1, 60), (3, 0, 92), *IRON, bevel=.4); m.tube([(0, -1, 88), (0, -64, 88)], 1.5, *IRON, seg=8); m.tube([(0, -1, 64), (0, -46, 87)], 1.1, *IRON, seg=7); m.tube(curve([(0, -62, 88), (0, -62, 84), (0, -62, 79)], 2), .6, 'Steel', seg=6); c = (0, -62, 62)
    m.at(c, (90, 0, 0)); m.lathe([[16.4, -3], [17, -2.4], [17, 2.4], [16.4, 3], [15.6, 3.2], [15.4, 2.7], [.1, 2.7]], 'Enamel', (.62, .60, .52), seg=34); m.at(); u0, v0, u1, v1 = SPOT['scale']; O = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 37)[:-1]]; m.add([(-14.6 * a, -62 - 2.95, 62 + 14.6 * b) for a, b in O], [list(range(36))], 'Store', uv=[[((u0 + u1) / 2 + .487 * (u1 - u0) * a, (v0 + v1) / 2 + .487 * (v1 - v0) * b) for a, b in O]]); m.tube([(0, -65.4, 62), (5.6, -65.4, 71.8)], [.6, .2], 'Plain', (.4, .03, .02), seg=5); m.ball((0, -65.4, 62), 1.2, *BRASS, seg=10, rings=6)
    m.tube([(0, -62, 45), (0, -62, 38)], .6, 'Steel', seg=6); m.at((0, -62, 8)); [m.tube([(0, 0, 30), (17 * math.cos(t), 17 * math.sin(t), 4)], .3, 'Steel', seg=4) for t in (.5, 2.6, 4.7)]; m.lathe([[.1, 0], [9, .6], [15, 2.4], [18, 5], [18.4, 5.4], [17.8, 5.4], [14.6, 3], [.1, .9]], *ZINC, seg=30, cap=False); m.at()
def empties():
    """The board on the back wall where the axes and lanterns hung. Zero: its middle on the floor, the wall at x 0; read towards +x."""
    m = Model('Store_Empties'); m.box((-2, -72, 112), (0, 72, 224), 'Pine', (.52, .42, .32), .5, along=1); [m.box((-2.8, -74, z), (-.2, 74, z + 5), 'Wood', bevel=.6, along=1) for z in (110, 222)]; r = random.Random(1)
    for i in range(6): y = -60 + 24 * i; [m.tube([(-2, y + s, 204), (-10, y + s, 204), (-11.4, y + s, 207)], .5, 'Steel', (.5, .5, .5), seg=6) for s in (-2.4, 2.4)]; onx(m, -12.6, y, 195, 10.6, 5, 'axe', -1, r.uniform(-12, 12)) if i != 4 else None; m.tube([(-11.2, y - 2.4, 204), (-12.5, y - 2, 197)], .1, 'Canvas', (.6, .5, .4), seg=4) if i != 4 else None; m.sheet(lambda u, v: (-2.15, y - 1.7 + 3.4 * u, 132 + 62 * v), 1, 1, 'Pine', (.38, .29, .21))      # pale wood kept dark behind each handle
    for i in range(5): y = -56 + 28 * i; m.tube([(-2, y, 158), (-12, y, 158), (-13.4, y, 161.4)], .55, 'Steel', (.5, .5, .5), seg=6); onx(m, -14, y + .4, 151, 10.6, 5, 'lantern', -1, r.uniform(-12, 12)); m.tube([(-13, y, 158.6), (-13.9, y + .4, 153)], .1, 'Canvas', (.6, .5, .4), seg=4)
    onx(m, -15.2, 12, 176, 46, 22, 'soldout', -1, -3); m.add([(-15.0, 12 + a * 23, 176 + b * 11 - a * 1.2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]], 'Plain', (.75, .70, .58)); [m.tube([(-15, 12 + s * 19, 186 - s), (-11, 12 + s * 14, 204)], .12, 'Canvas', (.6, .5, .4), seg=4) for s in (-1, 1)]
def soldout():
    """What everybody came for before the storm. Zero: the back wall at x 0, the room at -x, y the middle; read towards +x. Above, the board for locks: empty hooks,
    each with its price and the pale shape of what hung there. Below, the candle rack: three steps with holes, wax in some of them, not one candle."""
    m = Model('Store_Locks'); r = random.Random(8); m.box((-2, -56, 126), (0, 56, 208), 'Pine', (.50, .40, .30), .5, along=1); [m.box((-3, -58, z), (0, 58, z + 4), 'Wood', bevel=.6, along=1) for z in (124, 206)]; [m.box((-3, s * 57 - 1.6, 124), (0, s * 57 + 1.6, 210), 'Wood', bevel=.6) for s in (-1, 1)]
    for j in range(3):
        for i in range(7):
            y, z = -46.5 + 15.5 * i, 194 - 24 * j; q = r.uniform(.8, 1.15); m.tube([(-2, y, z), (-10, y, z), (-11.2, y, z + 2.4)], .4, 'Steel', (.6, .6, .6), seg=6); m.box((-2.6, y - 2.4, z - 2), (-1.9, y + 2.4, z + 2), 'Steel', (.5, .5, .5), .2)
            m.sheet(lambda u, v: (-2.14, y - 3.4 * q + 6.8 * q * u, z - 15 * q + 8 * q * v), 1, 1, 'Pine', (.70, .57, .42)); m.tube([(-2.1, y + 2.4 * q * math.cos(t), z - 7 * q + 5 * q * math.sin(t)) for t in np.linspace(0, math.pi, 9)], .45, 'Pine', (.70, .57, .42), seg=4)
            if (i, j) not in ((2, 1), (5, 2)): onx(m, -10.6, y + r.uniform(-.5, .5), z - 4.4, 7.4, 3.9, 'lockp', -1, r.uniform(-9, 9)); m.tube([(-10.5, y, z + .2), (-10.7, y, z - 2.6)], .08, 'Canvas', (.6, .5, .4), seg=4)
    m.box((-2.4, -26, 212), (0, 26, 229.6), 'Wood', bevel=.6); onx(m, -2.7, 0, 220.8, 49, 16.4, 'locks')
    m = Model('Store_Candles'); T = 'Pine', (.42, .33, .25)
    for s in (-1, 1): m.extrude([(-46, 0), (0, 0), (0, 104), (-14, 104), (-14, 78), (-30, 78), (-30, 52), (-46, 52)], 1, s * 55 - 1.4, s * 55 + 1.4, *T)
    m.box((-1.4, -54, 0), (-.2, 54, 104), *T, bevel=0, along=1); m.box((-44, -54, 0), (-42, 54, 44), *T, bevel=.3, along=1)
    for k, (x, z) in enumerate(((-46, 50), (-30, 76), (-15, 102))):
        m.box((x, -54, z - 2.4), (x + 17, 54, z), *T, bevel=.4, along=1); m.box((x - 1.2, -56, z - 7), (x + .4, 56, z + 1), *T, bevel=.4, along=1); [onx(m, x - 1.5, -40 + 26.6 * i + r.uniform(-1, 1), z - 3, 11, 5.7, 'candlep', -1, r.uniform(-4, 4)) for i in range(4)]
        for j in range(2):
            for i in range(12):
                y, q = -49.5 + 9 * i, x + 5 + 7 * j; m.lathe([[2.0, z + .06], [.1, z + .06]], 'Plain', (.018, .014, .012), seg=12, cap=False) if m.at((q, y, 0)) else None; m.lathe([[2.0, z + .05], [2.5, z + .3], [2.7, z + .05]], *T, seg=12, cap=False)
                if r.random() < .3: a = r.uniform(0, 6.28); m.ball((2.6 * math.cos(a), 2.6 * math.sin(a), z), (1.5, 1.1, .55), 'Plain', (.74, .68, .54), seg=8, rings=5)
        m.at()
    m.at((-10, 20, 102), (0, 0, 24)); m.box((-5, -9, 0), (5, 9, .25), 'Carton', bevel=0); m.box((-5, -9, 0), (-4.7, 9, 5), 'Carton', bevel=0); m.box((4.7, -9, 0), (5, 9, 5), 'Carton', bevel=0); m.sheet(lambda u, v: (5 + 7 * u, -9 + 18 * v, 5 - 2.5 * u * u), 4, 1, 'Carton'); m.at()     # the last carton, torn open
    m.tube([(-39, 22, 50.6), (-39, 25, 50.7)], .9, 'Plain', (.74, .68, .54), seg=8)       # a stump as long as a thumbnail
    m.box((-2.4, -26, 106), (0, 26, 122), 'Wood', bevel=.6); onx(m, -2.7, 0, 114, 49, 15, 'candles')
    m.at((-24, -26, 76.4), (0, 14, 0)); m.box((0, -13, 0), (.5, 13, 15), 'Plain', (.75, .70, .58), 0); onx(m, -.15, 0, 7.5, 25.6, 14.2, 'none'); m.at()
def shopwindow():
    m = Model('Store_Shovels'); T = 'Pine', (.72, .54, .36)       # three snow shovels in a stand; there is room for eight
    for x in (18, 34): m.box((x - 1.5, -60, 86), (x + 1.5, 60, 91), 'Pine', (.45, .36, .27), .4, along=1)
    for s in (-1, 1): [m.box((x - 2, s * 60 - 2, 54), (x + 2, s * 60 + 2, 92), 'Pine', (.45, .36, .27), .4) for x in (18, 34)]; m.box((14, s * 60 - 2, 54), (38, s * 60 + 2, 57), 'Pine', (.45, .36, .27), .4)
    for y, t, c in ((-44, 4, (.20, .03, .02)), (-2, -3, (.10, .16, .24)), (41, 6, (.20, .03, .02))):
        m.at((26, y, 54.4), (0, 0, t)); m.sheet(lambda u, v: (3.4 * (1 - (2 * u - 1) ** 2) * .9 + 2.5 * v, -22 + 44 * u, .4 + 38 * v), 14, 6, 'Enamel', c, size=(44, 38)); m.sheet(lambda u, v: (3.4 * (1 - (2 * u - 1) ** 2) * .9 + .9 + 2.5 * v, -22 + 44 * u, .4 + 38 * v), 14, 6, 'Enamel', tuple(.8 * q for q in c), size=(44, 38)); m.tube([(3.4 * (1 - (2 * u - 1) ** 2) * .9 + .4, -22 + 44 * u, .7) for u in np.linspace(0, 1, 13)], .8, 'Steel', seg=6); m.tube([(6, 0, 18), (5.8, 0, 40), (5, 0, 130)], [1.7, 1.7, 1.5], *T, seg=9); m.tube([(5, 0, 128), (5, -6, 133), (5, -6, 142), (5, 6, 142), (5, 6, 133), (5, 0, 128)], 1.0, *IRON, seg=7); m.tube([(5, -6, 142), (5, 6, 142)], 1.7, *T, seg=9); m.at()
    m = Model('Store_Sled'); T = 'Pine', (.74, .52, .30); m.at((27, 0, 60), (0, -74, 0))       # a runner sled stood on its tail against a post, its deck to the street and its runners to the room
    for y, w in ((-15, 4), (-7.6, 3), (7.6, 3), (15, 4)): m.box((0, y - w, 12), (104 - abs(y) * .5, y + w, 13.8), *T, bevel=.5, along=0)
    m.box((4, -4.4, 13.0), (98, 4.4, 14.6), *T, bevel=.5, along=0); m.card([(12, -4, 14.9), (90, -4, 14.9), (90, 4, 14.9), (12, 4, 14.9)], 'Store', SPOT['sled'])
    [m.box((x - 2, -21, 9.6), (x + 2, 21, 12), *T, bevel=.5, along=1) for x in (16, 52, 84)]; m.box((104, -30, 12), (108.4, 30, 14.4), *T, bevel=.7, along=1)
    for s in (-1, 1): m.tube(curve([(0, s * 19, .8), (30, s * 19, .6), (84, s * 19, .6), (106, s * 18, 3), (116, s * 15, 8), (114, s * 11, 12.6), (106, s * 9, 12.6)], 5), .9, 'Enamel', (.30, .03, .02), seg=7); [m.tube([(x, s * 19, .8), (x - 2, s * 17, 6), (x, s * 18, 10)], .8, 'Enamel', (.30, .03, .02), seg=6) for x in (16, 52, 84)]
    m.at(); m.tube(curve([(52, -26, 160), (50, -20, 130), (52, 0, 112), (50, 20, 130), (52, 26, 160)], 6), .5, 'Canvas', (.6, .5, .36), seg=5)
def odds():
    m = Model('Store_Boards')
    m.box((330, -W, 150), (374, -W + 2, 194), 'Wood', bevel=.6); ony(m, -W + 2.3, 352, 172, 40, 40, 'credit', 1); m.box((90, -W, 146), (150, -W + 2, 192), 'Wood', bevel=.6); ony(m, -W + 2.3, 120, 169, 55, 41, 'print', 1)
    for i in range(3):      # brooms and a rake, hung by the neck
        x = 214 + 26 * i; m.tube([(x, -W + 3, 132), (x + 1, -W + 4, 262)], 1.3, 'Pine', (.7, .52, .34), seg=8); m.tube([(x - 3, -W, 206), (x - 3, -W + 7, 206), (x - 3, -W + 7, 209)], .5, 'Steel', seg=5); m.tube([(x + 4, -W, 206), (x + 4, -W + 7, 206), (x + 4, -W + 7, 209)], .5, 'Steel', seg=5)
        if i < 2: m.sheet(lambda u, v: (x + (4 + 11 * v) * math.cos(2 * math.pi * u) + .5 * math.sin(40 * u) * v, -W + 5 + (2.6 + 1.0 * v) * math.sin(2 * math.pi * u), 134 - 34 * v + .8 * math.sin(31 * u) * v), 40, 5, 'Pine', (.70, .52, .24), smooth=False); [m.tube([(x + (5 + 9 * v) * math.cos(t), -W + 5 + (3 + v) * math.sin(t), 134 - 34 * v) for t in np.linspace(0, 6.283, 15)[:-1]], .3, 'Canvas', (.4, .06, .04), closed=True, seg=4) for v in (.18, .36)]
        else: m.box((x - 18, -W + 2, 129), (x + 18, -W + 5, 132.4), *IRON, bevel=.5); [m.tube([(x - 16.5 + 3 * k, -W + 4, 130), (x - 16.5 + 3 * k, -W + 6, 124), (x - 16.5 + 3 * k, -W + 10, 119)], [.45, .4, .15], *IRON, seg=5) for k in range(12)]

def build():
    shell(); stockroom(); panes(); door(); lamps_(); floor_(); counter(); till(); drawers(); chimes(); lantern(); onthecounter(); shelves(); goods(); seeds(); reels(); bins(); scale(); empties(); soldout(); shopwindow(); odds()
    for n in ('Shell', 'Stock', 'Glass', 'Frost', 'Name', 'DoorBell', 'Marks', 'Snow', 'Counter', 'Drawers', 'Papers', 'Gondola', 'Boards'): place('Store_' + n)
    place('Store_Door', (-6, -50, 0), 0, 'front_door'); place('Store_StockDoor', (L + 15, STOCK[0] + 1.5, 0), -56, 'stock_door'); [place('Store_Globe', (x, y, H - 93)) for x, y in ((230, -40), (560, -70), (900, -70))]
    place('Store_Till', (456, -184, 96.4), -78, 'till'); place('Store_Ladder', (786, -W + 36, 0)); place('Store_Lantern', (556, -190, 96.4), 7, 'lantern'); r = random.Random(3)
    for i in range(13): place('Store_Chime%d' % ((i * 2 + i // 4) % 3), (590 + 18.4 * i, -188 + r.uniform(-1.6, 1.6), 96.4), r.uniform(-5, 5), 'chime%d' % (i + 1))
    place('Store_OpenCloth', (841, -184, 96.4), 6, 'open_cloth'); place('Store_ChimeUp', (712.2, -183.2, 217.6), 12, 'chime14'); cardreader('Store_CardReader'); place('Store_CardReader', (545, -160, 96.4), -84, 'card_reader'); place('Store_WallShelf', (430, W, 0)); place('Store_WallShelf', (712, W, 0)); stock_up(); place('Store_Seeds', (957, 175, 0), 180); place('Store_Reels', (226, W, 0)); place('Store_Bins', (212, W, 0)); place('Store_Scale', (386, W, 90)); place('Store_Empties', (L, -226, 0)); place('Store_Shovels', (0, -185, 0)); place('Store_Shovels', (-34, -196, -5), 176, 'shovels_outside'); place('Store_Locks', (L, 78, 0), 0, 'locks'); place('Store_Candles', (L, 78, 0), 0, 'candles'); place('Store_Sled', (0, 170, 0))
    for x, y, z, a in ((128, -276, 0, 88), (128, -236, 0, 92), (126, -258, 11.4, 90), (129, -290, 11.8, 86), (127, -272, 22.8, 91)): place('Store_Sack', (x, y, z), a)
    for i in range(3): place('Store_Tub', (222, -290, 7 * i), 37 * i)
    for i in range(4): place('Store_Bucket', (290, -302, 6.4 * i), 50 * i)
    place('Store_Bucket', (322, -298, 0), 20); place('Store_Box2', (30, 262, 54), 70); place('Store_Kettle', (30, 104, 54), 210); place('Store_Box1', (985, 240, 0), 14); place('Store_Box0', (984, 242, 28), -8)

WARM, SOFT, COLD = (1, .62, .30), (1, .74, .50), (.42, .58, 1.0)
GAME_LIGHTS = [light((573, -160, 143), 30, 1000, WARM, .5, True, flicker=.05), light((440, -40, 190), 9, 460, SOFT, .1), light((690, -60, 195), 7, 420, SOFT, .1), light((960, -130, 215), 4.6, 400, (1, .72, .46), .1),
               light((-250, -185, 340), 55, 800, COLD, .8, True, to=[190, -170, 0], cone=32), light((-250, 185, 340), 55, 800, COLD, .8, True, to=[190, 170, 0], cone=32), light((130, 90, 215), 7, 460, (.80, .84, 1.0), .1), light((600, 70, 205), 4.2, 420, (.98, .82, .62), .1), light((1230, -90, 200), .25, 300, (.6, .7, 1.0), .1), light((1000, 60, 215), 5, 330, (.72, .82, 1.0), .1)]
STAGE = {'on': True, 'origin': [0, 710000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [345, -115],
         'spots': [{'at': p} for p in ([315, 28], [210, -35], [245, -125], [135, -109], [350, -205], [190, -200], [225, 45], [130, -20])],
         'shots': [{'from': [300, 95, 152], 'look': [1000, -190, 146], 'fov': 64}, {'from': [736, -8, 150], 'look': [664, -190, 138], 'fov': 60}, {'from': [545, 20, 148], 'look': [240, -108, 146], 'fov': 64}, {'from': [985, 70, 156], 'look': [330, -150, 146], 'fov': 60}],
         'trees': {'seed': 47, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1244, 2320, 1244]], 'clear': []}, 'dry': [[-14, -344, -20, 1420, 344, 360]], 'sound': {'wind': .35}}
EXTRA = [((610, -45), 185, None)]
SHOTS = {'near_gone': ((900, 20, 150), (1100, 78, 118), 62, .7), 'near_reels': ((226, 110, 150), (226, 330, 150), 66, .7), 'end': ((330, 110, 150), (430, 175, 160), 56, .7), 'near_scale': ((350, 200, 150), (386, 270, 148), 60, .7), 'near_till': ((400, -110, 146), (500, -190, 112), 60, .5), 'near_chimes': ((770, -100, 140), (700, -190, 98), 58, .5), 'front': ((520, 40, 160), (0, 0, 140), 86, .9), 'right': ((330, 60, 155), (240, 330, 130), 84, .9), 'left': ((330, 20, 155), (200, -330, 130), 80, .9), 'aisle': ((380, 60, 150), (900, 165, 110), 66, .9), 'far': ((400, 245, 150), (1000, 250, 110), 66, .9), 'empties': ((900, -160, 155), (1100, -200, 165), 66, .7), 'ceil': ((200, 100, 170), (800, -60, 330), 76, .9), 'stock': ((960, -40, 150), (1150, -85, 125), 60, .7), 'back': ((1060, 60, 170), (100, -60, 130), 80, .7)}
run(globals())
