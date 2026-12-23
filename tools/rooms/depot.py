"""The waiting room of the bus depot at Birch Valley, built in the fifties. x 0 (the street doors) to 1000 (ticket window, staff door), y -350 to 350, z up to 340; centimetres.
python depot.py look cam0,near_bags   pictures into <work>/out/depot_<picture>.jpg
Ten pieces of luggage stand in a line for the window, one place in it is free, on every seat lies a ticket, and a lamp is still on behind the bars."""
from stopkit import *
from depot_signs import SPOT
from motel import suitcase, radiator, turned, worn
kit.SIZE.update({'Depotfloor': 200})
NAME, EVENTS, OUT = 'depot', ['p_depot_*'], (-14, -364, 1230, 364)
GLOWS = {'DepotLamp': ((1.0, .68, .36), 14.0)}
L, W, H, T = 1000, 350, 340, 14
DARK, WHITE, IVORY, BRASS, CREAM, SEA, OAK = (.022, .021, .022), (.80, .78, .72), (.62, .57, .44), (.74, .53, .25), (.80, .74, .58), (.42, .56, .48), (.52, .33, .19)
DOOR, WIN, STAFF, HATCH = (-85, 85, 0, 215), [(-310, -120, 90, 240), (120, 310, 90, 240)], (-272, -182, 0, 208), (-52, 142, 106, 214)
MID = 45
def DP(m, c, k): m.card(c, 'Depot', SPOT[k])
def back(m, x, y0, z0, w, h, k): DP(m, [(x, y0, z0), (x, y0 + w, z0), (x, y0 + w, z0 + h), (x, y0, z0 + h)], k)       # read looking to +x
def side(m, s, x, z0, w, h, k, off=.3): y = s * (W - off); a, b = (x - w / 2, x + w / 2) if s < 0 else (x + w / 2, x - w / 2); DP(m, [(a, y, z0), (b, y, z0), (b, y, z0 + h), (a, y, z0 + h)], k)       # on a side wall, x its middle
def flat_card(m, x, y, z, w, h, k, yaw=0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); DP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)

# ---------------------------------------------------------------- the building
def shell():
    m = Model('Depot_Shell'); band = [(0, 128, 'Tile', SEA), (128, 999, 'Paint', CREAM)]
    m.sheet(lambda u, v: (-14 + u * (L + 28), -W + v * 2 * W, 0), 54, 38, 'Depotfloor', size=(L + 28, 2 * W), smooth=False, shift=(0, 0)); worn(m, [([(0, 0), (160, -14), (420, -34), (700, -20), (955, 20)], 46, .58), ([(420, -40), (700, -90), (985, -226)], 34, .72), ([(180, -20), (330, 100), (700, 130)], 34, .76)], 7); m.sheet(lambda u, v: (u * L, -W + v * 2 * W, H), 10, 8, 'Plaster', (.66, .62, .52), size=(L, 2 * W), smooth=False, shift=(.2, .3))
    wall(m, 0, -T, 0, -W - T, W + T, H + 6, [DOOR, *WIN], 'Paint', bands=band); wall(m, 0, L, L + T, -W - T, W + T, H + 6, [STAFF, HATCH], 'Paint', bands=band)
    for s in (-1, 1): a, b = (-W - T, -W) if s < 0 else (W, W + T); wall(m, 1, a, b, 0, L, H + 6, [], 'Paint', bands=band)
    def trim(z0, z1, d, mat, tint, bev, gaps=True):       # a strip round the room, broken by the openings
        for s in (-1, 1): m.box((0, s * W, z0), (L, s * (W - d), z1), mat, tint, bev, along=0)
        for x, s, hs in ((0, 1, [DOOR, *WIN]), (L, -1, [STAFF, HATCH])):
            cut = sorted((h[0] - 7, h[1] + 7) for h in hs if h[2] < z1 and h[3] + 8 > z0); p = -W
            for a, b in cut + [(W, W)]:
                if a - p > 1: m.box((x, p, z0), (x + s * d, a, z1), mat, tint, bev, along=1)
                p = b
    trim(0, 14, 1.8, 'Plain', (.05, .055, .05), .5); trim(126, 129.5, 2.4, 'Chrome', (.62, .60, .55), .8); trim(133, 135, 1.4, 'Plain', (.12, .20, .17), .3); trim(138, 140, 1.4, 'Plain', (.12, .20, .17), .3)
    # the ceiling comes down into the walls in a curve; two shallow beams run across
    n = 8; q = [(26 * (1 - math.sin(math.pi / 2 * i / n)), 26 * (1 - math.cos(math.pi / 2 * i / n))) for i in range(n + 1)]
    for s in (-1, 1): m.extrude([(s * (W - a), H - b) for a, b in q], 0, 0, L, 'Plaster', (.66, .62, .52), smooth=True, closed=False)
    for x, s in ((0, 1), (L, -1)): m.extrude([(x + s * a, H - b) for a, b in q], 1, -W, W, 'Plaster', (.66, .62, .52), smooth=True, closed=False)
    for x in (333, 667):
        m.box((x - 15, -W, H - 18), (x + 15, W, H + 1), 'Plaster', (.64, .60, .50), 2.5, seg=3, along=1)
        for s in (-1, 1): m.box((x - 17, s * (W + 1), 14), (x + 17, s * (W - 11), H - 16), 'Paint', CREAM, 5, seg=4, along=2, shift=(0, 0)); m.box((x - 18, s * W, 0), (x + 18, s * (W - 12.4), 16), 'Plain', (.05, .055, .05), 3, seg=3); [m.box((x - 17.6, s * W, z), (x + 17.6, s * (W - 11.7), z + 2.2), 'Chrome', (.62, .60, .55), 1.0) for z in (126, 294, 300)]
    # round the openings
    for y0, y1, z0, z1, x, s in [(*DOOR, 0, 1), *[(*w, 0, 1) for w in WIN], (*STAFF, L, -1), (*HATCH, L, -1)]:
        st, ti = ('Steel', (.52, .50, .44)) if s > 0 else ('Pine', tuple(.8 * c for c in OAK)); lo = z0 if z0 < 1 else z0 - 5
        for a, b in ((y0 - 6, y0 + .3), (y1 - .3, y1 + 6)): m.box((x + .2 * s, a, lo), (x + 2.4 * s, b, z1 + .3), st, ti, .7, along=2)
        m.box((x + .2 * s, y0 - 7, z1), (x + 2.8 * s, y1 + 7, z1 + 7), st, ti, .8, along=1)
        for a, b in ((y0 - .3, y0 + 1.2), (y1 - 1.2, y1 + .3)): m.box((x, a, z0), (x - s * T, b, z1), st, ti, .2, along=2)
        m.box((x, y0, z1 - 1.2), (x - s * T, y1, z1 + .3), st, ti, .2, along=1)
    for a, b, c, d in WIN: m.box((-T, a - 8, c - 4), (13, b + 8, c + .4), 'Tile', (.30, .34, .30), 1.2, seg=3)
    m.box((-T - 5, DOOR[0], -1), (2, DOOR[1], 1), 'Chrome', BRASS, .4); m.box((L - 1, STAFF[0], -.6), (L + T, STAFF[1], .8), 'Chrome', BRASS, .3)
    # behind the staff door, and the ticket office
    for q0, q1, mat, ti in (((L + T, -340, -1), (1220, 230, 0), 'Plain', (.5, .5, .45)), ((L + T, -340, 262), (1220, 230, 272), 'Plaster', (.40, .37, .30)), ((1212, -340, 0), (1220, 230, 264), 'Paint', (.42, .42, .33)), ((L + T, -346, 0), (1220, -340, 264), 'Paint', (.25, .26, .22)), ((L + T, 222, 0), (1220, 230, 264), 'Paint', (.42, .42, .33)), ((L + T, -124, 0), (1220, -116, 264), 'Paint', (.42, .42, .33))): m.box(q0, q1, mat, ti, 0)
    return m

def windows():
    m = Model('Depot_Frames'); g = Model('Depot_Glass'); f = Model('Depot_Frost'); st = (.52, .50, .44)
    for a, b, c, d in WIN:
        for y0, y1, z0, z1 in ((a, a + 4, c, d), (b - 4, b, c, d), (a, b, c, c + 5), (a, b, d - 4, d), (a, b, c + 98, c + 101), *[(a + 190 * i / 4 - 1.1, a + 190 * i / 4 + 1.1, c, d) for i in (1, 2, 3)], (a, b, c + 48, c + 50)): m.box((-10.5, y0, z0), (-6.4, y1, z1), 'Steel', st, .4, along=1 if y1 - y0 > 20 else 2)
        g.box((-8.6, a, c), (-8.2, b, d), 'Glass', bevel=0)
        for i in range(4):
            y0, y1 = a + 47.5 * i + 1.4, a + 47.5 * (i + 1) - 1.4
            for z0, z1 in ((c + 5, c + 48), (c + 50, c + 98), (c + 101, d - 4)): k = (i * 5 + int(z0)) % 3; q = [(-7.9, y0, z0), (-7.9, y1, z0), (-7.9, y1, z1), (-7.9, y0, z1)]; f.card(q if k else [q[1], q[0], q[3], q[2]], 'Frost')
        m.tube([(-5.8, a + 96, c + 60), (-4, a + 96, c + 60), (-4, a + 96, c + 52)], .6, 'Chrome', BRASS, seg=6)
    s = Model('Depot_SillSnow')
    for k, (a, b, c, d) in enumerate(WIN): s.sheet(lambda u, v, a=a, b=b, k=k: (-24 + 13 * v, a + (b - a) * u, c - .5 + (1 + (4 + 5 * v) * (.6 + .4 * math.sin(3 + k * 2 + u * 7)) * min(1, 14 * u, 14 * (1 - u))) * (v > .02)), 26, 5, 'Snow', size=(b - a, 14))

def doors():
    """The street doors: steel and glass, a brass bar to push. Zero is the hinge on the floor; s says to which side the leaf runs."""
    st = (.50, .47, .40)
    for name, s in (('Depot_DoorL', 1), ('Depot_DoorR', -1)):
        m = Model(name); w = 83.4
        def b(y0, y1, z0, z1, x0=-2.3, x1=2.3, mat='Steel', t=st, bev=.5): m.box((x0, s * y0, z0), (x1, s * y1, z1), mat, t, bev, along=1 if y1 - y0 > z1 - z0 else 2)
        b(0, 9, 1.4, 212.6); b(w - 9, w, 1.4, 212.6); b(9, w - 9, 1.4, 27); b(9, w - 9, 202, 212.6)
        for q in (-1, 1): m.box((q * 2.2, s * 5, 4), (q * 2.6, s * (w - 5), 24), 'Steel', (.72, .55, .30), .1)
        m.box((-.35, s * 9, 27), (.35, s * (w - 9), 202), 'Glass', bevel=0)
        for q in (-1, 1): m.tube(curve([(q * 1.6, s * 7, 104), (q * 6.6, s * 9, 104), (q * 7.4, s * 14, 104), (q * 7.4, s * (w - 14), 104), (q * 6.6, s * (w - 9), 104), (q * 1.6, s * (w - 7), 104)], 4), 1.5, 'Chrome', BRASS, seg=10)
        y0, y1 = sorted((s * 10, s * (w - 10))); m.card([(.6, y0, 28), (.6, y1, 28), (.6, y1, 201), (.6, y0, 201)], 'Frost'); DP(m, [(-.6, y0 + 4, 146), (-.6, y1 - 4, 146), (-.6, y1 - 4, 164), (-.6, y0 + 4, 164)], 'glass')
        for z in (18, 104, 190): m.tube([(2.6, -s * .4, z), (2.6, -s * .4, z + 11)], .8, 'Chrome', BRASS, seg=8)
        m.box((2.2, s * 24, 205), (7.4, s * 52, 211), 'Steel', (.36, .33, .28), .8); m.tube([(5, s * 28, 212), (9, s * 12, 214.8), (6, s * 2, 217)], .8, 'Steel', (.4, .36, .3), seg=6)
    m = Model('Depot_StaffDoor'); w = 86.8; t = tuple(.86 * c for c in OAK)       # zero is the hinge; the leaf runs along +y
    for y0, y1, z0, z1 in ((0, 13, 1.2, 206), (w - 13, w, 1.2, 206), (13, w - 13, 1.2, 24), (13, w - 13, 94, 108), (13, w - 13, 193, 206), (13, w - 13, 56, 64)): m.box((-2.1, y0, z0), (2.1, y1, z1), 'Pine', t, .4, along=1 if z1 - z0 < 40 else 2)
    for z0, z1 in ((24, 56), (64, 94)): m.box((-.9, 13, z0), (.9, w - 13, z1), 'Pine', tuple(.8 * c for c in t), .1, along=1)
    m.box((-.4, 13, 108), (.4, w - 13, 193), 'Plain', (.20, .23, .22), 0); r = random.Random(3)
    m.sheet(lambda u, v: (-.55 - .16 * math.sin(97 * u + 3 * math.sin(31 * v)) * math.sin(131 * v + 2 * math.sin(23 * u)), 13 + (w - 26) * u, 108 + 85 * v), 40, 54, 'Plain', (.24, .27, .255), size=(60, 85)); DP(m, [(-.86, 19, 146), (-.86, w - 19, 146), (-.86, w - 19, 158.5), (-.86, 19, 158.5)], 'staff')
    for a, b, c, d in ((13, 14.8, 108, 193), (w - 14.8, w - 13, 108, 193), (13, w - 13, 108, 109.8), (13, w - 13, 191.2, 193)): m.box((-1.9, a, c), (-.4, b, d), 'Pine', tuple(.7 * c for c in t), .3)
    m.box((-2.6, 6, 5), (-2.1, w - 6, 22), 'Steel', (.72, .55, .30), .1); m.box((-2.7, w - 10.6, 88), (-2.1, w - 3.6, 116), 'Steel', (.72, .55, .30), .15)
    for s in (-1, 1): m.at((s * 2.4, w - 7, 98), (0, s * 90, 0)); m.lathe([[1.3, 0], [1.2, 2.4], [2.6, 3.8], [3, 5.2], [2.4, 6.8], [.1, 7.4]], 'Chrome', BRASS, seg=18)
    m.at(); m.box((-3, w - 7.6, 107), (-2.6, w - 6.4, 110), 'Plain', DARK, .1)

def snow():
    m = Model('Depot_Blown'); r = np.random.default_rng(14); ph = r.uniform(0, 6.3, 6)
    def f(u, v):
        a = (v - .5) * 2; x = 1 + (120 + 26 * math.sin(3 * a + ph[0]) + 13 * math.sin(9 * a + ph[1])) * u; y = a * (84 + 22 * min(1, 3 * u)); tread = math.exp(-((y + 14 + 8 * math.sin(x * .05)) / 24) ** 2)
        h = (1 - u) ** 1.8 * (1.2 + 6 * abs(a) ** 2.4 + .9 * math.sin(x * .11 + ph[2]) * math.sin(y * .09)) * (1 - .85 * tread) + .5 * math.sin(x * .31 + y * .2) * math.sin(y * .23 + ph[3]) * (1 - u) ** .5; return (x, y, max(-.6, h + .3 - 1.7 * u ** 2 - 6 * max(0, abs(a) - .86)))
    m.sheet(f, 40, 44, 'Snow', size=(130, 200))
    for _ in range(60): x, y = r.uniform(70, 330), r.normal(-10, 70); q = r.uniform(.4, 1.6); m.ball((x, y, .1), (q * 1.8, q * 1.3, q * .4), 'Snow', seg=7, rings=4)
    m.box((14, -76, .1), (74, 76, .9), 'Plain', DARK, .2); [m.box((15 + 3.9 * i, -74, .8), (16.8 + 3.9 * i, 74, 1.5), 'Plain', (.05, .048, .045), .2, seg=1) for i in range(15)]
    d = Model('Depot_Dirt')
    for i, (x, y, w, k, q) in enumerate(((120, 0, 210, 'dirtA', 20), (230, -60, 200, 'dirtB', 80), (380, -40, 220, 'dirtA', 140), (560, 0, 200, 'dirtB', 10), (740, 10, 200, 'dirtA', 60), (900, 40, 190, 'dirtB', 200), (880, -210, 170, 'dirtA', 310), (700, -240, 180, 'dirtB', 250), (150, 200, 170, 'dirtA', 100), (160, -220, 160, 'dirtB', 170))): flat_card(d, x, y, .12 + .02 * i, w, w, k, q)

# ---------------------------------------------------------------- the ticket window
def tickets():
    m = Model('Depot_Window'); a, b, c, d = HATCH
    m.box((L - 30, a - 9, c - 4.5), (L + 42, b + 9, c), 'Tile', (.30, .34, .30), 1.5, seg=3); [m.extrude([(L - 25, c - 4.5), (L + .5, c - 4.5), (L + .5, c - 30), (L - 4, c - 30), (L - 8, c - 16), (L - 22, c - 9)], 1, y, y + 4, 'Chrome', BRASS) if False else m.extrude([(L - 25, c - 4.5), (L + .5, c - 4.5), (L + .5, c - 32), (L - 4, c - 32), (L - 8, c - 17), (L - 23, c - 9)], 1, y - 2, y + 2, 'Pine', OAK) for y in (a + 8, MID, b - 8)]
    for y in np.linspace(a + 15, b - 15, 2): m.box((L - 14, y - 12, c - .1), (L + 8, y + 12, c + .25), 'Chrome', BRASS, .1)      # where the coins slide
    x = L + 5; B = BRASS; z0, z1 = c + 15, 176
    for y in (a + 1.8, MID, b - 1.8): m.tube([(x, y, c), (x, y, d)], 1.7, 'Chrome', B, seg=12); [m.at((x, y, z)) and m.lathe([[1.7, 0], [2.7, .6], [2.7, 1.6], [1.7, 2.2]], 'Chrome', B, seg=14, cap=False) for z in (c, z0 - 1, z1 - 1, d - 2.4)]; m.at()
    for z in (z0, z1): m.tube([(x, a, z), (x, b, z)], 1.1, 'Chrome', B, seg=10)
    r = random.Random(4)
    for p, q in ((a + 1.8, MID), (MID, b - 1.8)):
        n = 11
        for i in range(1, n): y = p + (q - p) * i / n; m.tube([(x, y, z0), (x, y, z1)], .62, 'Chrome', B, seg=8); m.ball((x, y, (z0 + z1) / 2), (1.05, 1.05, 1.5), 'Chrome', B, seg=8, rings=6)
        for i in range(8): y = p + (q - p) * (i + .5) / 8; m.tube([(x, y + 4.6 * math.cos(t), z1 + 6.2 + 4.6 * math.sin(t)) for t in np.linspace(0, 6.283, 17)[:-1]], .5, 'Chrome', B, closed=True, seg=6)
        m.tube([(x, p, z1 + 12.4), (x, q, z1 + 12.4)], .9, 'Chrome', B, seg=8)
    m.box((x - .3, a, z1 + 13), (x + .3, b, d), 'Glass', bevel=0)
    for y, k in (((a + MID) / 2, 'wicket1'), ((b + MID) / 2, 'wicket2')): m.box((L - 3.4, y - 8, 217), (L - 2.2, y + 8, 227.6), 'Chrome', B, .2) if False else (m.box((x - 1.4, y - 7, z1 + 16), (x - .5, y + 7, z1 + 25.4), 'Chrome', B, .15), back(m, x - 1.5, y - 6.6, z1 + 16.4, 13.2, 8.6, k))
    m.box((L - 4, MID - 76, 224), (L, MID + 76, 253), 'Pine', OAK, .8, along=1); back(m, L - 4.2, MID - 73, 226.6, 146, 24, 'tickets')
    m.at((x - 1.6, 97, 128), (-3, 0, 0)); m.box((0, -15, 0), (.3, 15, 19.4), 'Plain', (.66, .62, .5), .05); back(m, -.05, -14.7, .3, 29.4, 18.8, 'back5'); m.at(); m.tube([(x - 1.5, 85, 147), (x - .2, 90, 153), (x - 1.5, 108, 146)], .1, 'Wool', (.7, .66, .56), seg=4)
    # the second place has its blind down, crooked; seen through the bars
    m.sheet(lambda u, v: (L + 14 + .8 * math.sin(6 * u + 5 * v), MID + 3 + 93 * u, 214 - (56 + 9 * u) * v), 12, 12, 'Wool', (.30, .27, .17), size=(93, 60)); m.tube([(L + 14, MID + 2, 214 - 56), (L + 14, MID + 97, 214 - 65)], 1.1, 'Pine', OAK, seg=8); m.tube(curve([(L + 14, MID + 49, 152), (L + 14.5, MID + 50, 144), (L + 14, MID + 49, 137)], 4), .15, 'Wool', (.7, .66, .56), seg=4)
    # the room behind: desk, rack of tickets, date stamp, a cup, a cardigan over the chair
    o = Model('Depot_Office'); o.box((L + 40, a - 40, 72), (L + 96, b + 30, 76), 'Pine', tuple(.8 * q for q in OAK), .8, along=1); [o.box((L + 44, y, 0), (L + 92, y + 34, 72), 'Pine', tuple(.6 * q for q in OAK), .5, along=2) for y in (a - 34, b - 10)]; o.box((L + 41, a, 40), (L + 44, b, 72), 'Pine', tuple(.6 * q for q in OAK), .3, along=1)
    o.box((1208, -60, 96), (1212, 150, 214), 'Pine', tuple(.6 * q for q in OAK), .3, along=1)
    for i in range(8): z = 98 + 14.4 * i; o.box((1190, -60, z), (1212, 150, z + 1.4), 'Pine', tuple(.8 * q for q in OAK), .3, along=1)
    for i in range(15): y = -60 + 15 * i; o.box((1190.6, y - .6, 98), (1212, y + .6, 200), 'Pine', tuple(.8 * q for q in OAK), .2, along=2)
    for i in range(14):
        for j in range(7):
            if r.random() < .62: h = r.uniform(3, 11); z = 99.5 + 14.4 * j; y = -52.4 + 15 * i; o.box((1194 + r.uniform(0, 3), y - 5.2, z), (1208, y + 5.2, z + h), 'Plain', r.choice(((.50, .32, .16), (.55, .52, .42), (.24, .33, .30), (.40, .16, .12))), .2)
    o.at((1142, 20, 0), (0, 0, 172)); o.lathe([[22, 4], [22, 5], [3, 9], [2.6, 44]], 'Steel', (.4, .38, .35), seg=16); o.box((-21, -21, 44), (21, 21, 49), 'Plain', (.05, .075, .06), 2, seg=3); o.box((-24, -19, 62), (-20, 19, 90), 'Pine', OAK, 1.4, seg=3); [o.tube([(-18, y, 47), (-25, y, 60), (-23, y, 72)], 1.1, 'Steel', (.4, .38, .35), seg=6) for y in (-10, 10)]
    o.sheet(lambda u, v: (-22 + (3.6 + .8 * math.sin(5 * u + v)) * math.cos(6.283 * v) - 2.4 * abs(math.sin(math.pi * v)) * (v > .5), -23 + 46 * u + 1.5 * math.sin(9 * v), 90.5 - 34 * abs(math.sin(math.pi * v)) ** 1.0 + (1.5 * math.sin(9 * u) if .1 < v < .9 else 0)), 22, 22, 'Wool', (.18, .085, .05), size=(46, 70)); o.at()
    o.at((L + 62, 122, 76), (0, 0, 200)); o.box((-12, -9, 0), (12, 9, 9), 'Plain', (.05, .06, .055), 1.2); o.tube([(4, 0, 9), (2, 0, 15), (-9, 0, 16)], 1.2, 'Chrome', seg=8); o.ball((-10, 0, 16), 2.4, 'Pine', seg=12, rings=8); o.at((L + 60, -20, 76)); o.lathe([[3.4, 0], [4, .4], [4.2, 8.6], [4, 8.8], [3.7, 1], [.1, .9]], 'Plain', IVORY, seg=20, cap=False); o.lathe([[3.9, 6], [.1, 6]], 'Plain', (.02, .01, .006), seg=16, cap=False); o.at()
    for i in range(6): o.box((L + 48 + r.uniform(-2, 2), -78 + r.uniform(-1, 1), 76.1 + 1.6 * i), (L + 74, -46 + r.uniform(-1, 1), 77.6 + 1.6 * i), 'Plain', (.56, .52, .40), .15)
    # a desk lamp with a green shade, pulled close to the window
    g = Model('Depot_Lamp'); g.lathe([[9, 0], [9.4, .6], [8, 2], [2, 3.4], [1, 5], [.9, 32]], 'Chrome', BRASS, seg=24); g.tube([(0, -10, 36), (0, 0, 32), (0, 10, 36)], .7, 'Chrome', BRASS, seg=8); n = 14; P = [(7.6 * math.cos(math.pi * i / n), 36 + 7.4 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    g.extrude(P, 1, -15, 15, 'Plain', (.03, .16, .08), smooth=True, closed=False); g.extrude([(p[0] * .95, 36 + (p[1] - 36) * .95) for p in P], 1, -15, 15, 'Plain', WHITE, smooth=True, closed=False); [g.add([(p[0], y, p[1]) for p in P], [list(range(n + 1))], 'Plain', (.03, .16, .08)) for y in (-15, 15)]; g.tube([(0, -11, 38.4), (0, 11, 38.4)], 1.7, 'DepotLamp', seg=10); g.tube(curve([(-8, 0, 1), (-14, 6, .4), (-18, 22, .4), (-14, 40, .4)], 4), .3, 'Plain', DARK, seg=5); g.tube([(3, 6, 35), (3.2, 6, 26)], .12, 'Chrome', seg=4); g.ball((3.2, 6, 25.4), .6, 'Chrome', BRASS, seg=8, rings=6)
    s = Model('Depot_Strip')         # six tickets, not torn off
    for i in range(2): z = .15; u = SPOT['roll']; s.card([(i * 27, -4, z), (i * 27 + 27, -4, z), (i * 27 + 27, 4, z), (i * 27, 4, z)], 'Depot', u)
    s.box((0, -4, 0), (54, 4, .1), 'Plain', (.42, .27, .15), 0)

# ---------------------------------------------------------------- what stands in the room
def benches():
    """Two seats back to back, bent oak slats on iron ends. Zero is the middle on the floor; it runs along x."""
    m = Model('Depot_Bench'); h = 125; P = curve([(3.2, 97), (4.6, 92), (8.6, 76), (13, 60), (18, 49.5), (25, 44.2), (35, 43.4), (46, 45), (53, 45.4), (57.6, 43.2), (58.6, 39.5)], 6); D = [0]
    for i in range(1, len(P)): D.append(D[-1] + math.dist(P[i], P[i - 1]))
    at = lambda d: tuple(np.interp(d, D, [p[k] for p in P]) for k in (0, 1)); n = 15; w = D[-1] / n; r = random.Random(1)
    for s in (-1, 1):
        for i in range(n):
            a, b, c = at(i * w + .35), at((i + .5) * w), at((i + 1) * w - .35); nx, nz = -(c[1] - a[1]), c[0] - a[0]; q = math.hypot(nx, nz); nx, nz = nx / q, nz / q; th = 2.0; o = [a, (b[0] + nx * .25, b[1] + nz * .25), c]; pr = [(p[0], p[1]) for p in o] + [(p[0] - nx * th, p[1] - nz * th) for p in o[::-1]]
            k = r.uniform(.82, 1.05); wear = 1 + .25 * (8 < i < 13); m.extrude([(s * p[0], p[1]) for p in pr], 0, -h + 4, h - 4, 'Pine', tuple(min(1, c_ * k * wear) for c_ in OAK), cuts=1)
        for x in (-h, -42, 42, h):       # iron ends and two arms between
            E = [(s * p[0], p[1] - (1.0 if abs(x) < h else -.8)) for p in P[::3]]; m.tube([(x, y, z) for y, z in E], 1.7 if abs(x) == h else .1, 'Plain', DARK, seg=8)
            m.tube(curve([(x, s * 22, 47), (x, s * 24, 60), (x, s * 34, 66.5), (x, s * 48, 66), (x, s * 53, 62), (x, s * 51, 57), (x, s * 46, 58)], 4), 1.5, 'Plain', DARK, seg=8); m.box((x - 2.6, s * 27, 66.6), (x + 2.6, s * 52, 69), 'Pine', tuple(.8 * c for c in OAK), .9, seg=3)
            m.tube(curve([(x, s * 52, 43), (x, s * 48, 30), (x, s * 50, 12), (x, s * 56, 2)], 4), [2.2, 2, 1.8, 1.7, 1.6, 1.6, 1.6, 1.6, 1.7, 1.8, 1.9, 2, 2.4], 'Plain', DARK, seg=8); m.box((x - 3.4, s * 51, 0), (x + 3.4, s * 60, 1.8), 'Plain', DARK, .6); m.tube(curve([(x, s * 49, 14), (x, s * 28, 26), (x, s * 6, 38), (x, 0, 40)], 4), 1.4, 'Plain', DARK, seg=8)
    for x in (-h, -42, 42, h): m.tube([(x, 0, 38), (x, 0, 96)], 1.8, 'Plain', DARK, seg=8)
    m.box((-h - 2, -4.6, 95.6), (h + 2, 4.6, 98.4), 'Pine', OAK, 1.2, seg=3, along=0); m.tube([(-h, 0, 22), (h, 0, 22)], 1.1, 'Plain', DARK, seg=8)
    t = Model('Depot_Ticket'); t.box((-4.6, -9, 0), (4.6, 9, .08), 'Plain', (.42, .27, .15), 0); flat_card(t, 0, 0, .13, 17.6, 8.6, 'ticket')

def lockers():
    """Six wide, three high. The one that stands open is empty but for a pair of shoes, set down side by side."""
    m = Model('Depot_Lockers'); cw, ch, dd = 42, 58, 46; w = 6 * cw; g = (.16, .235, .215); r = random.Random(7); z0 = 11; op = (3, 1)
    m.box((-1, 0, 0), (w + 1, dd - 4, z0 - .5), 'Plain', DARK, .3); m.box((-1.6, 0, z0 + 3 * ch), (w + 1.6, dd + 1, z0 + 3 * ch + 2.5), 'Enamel', g, .5, along=0); m.box((-1.4, 0, z0 - 1.6), (w + 1.4, dd, z0), 'Enamel', g, .4, along=0); m.box((0, 0, z0), (w, 1, z0 + 3 * ch), 'Enamel', g, 0)
    for i in range(7): m.box((i * cw - (1 if i else 1.2), 0, z0), (i * cw + (1 if i < 6 else 1.2), dd, z0 + 3 * ch), 'Enamel', g, .3, along=2)
    for j in (1, 2): m.box((0, .5, z0 + j * ch - 1), (w, dd - .3, z0 + j * ch + 1), 'Enamel', g, .3, along=0)
    def leaf(q, n, free):      # hinge at zero, runs along +x, front to +y
        q.box((.4, -1.6, .4), (cw - 2.4, 0, ch - 2.4), 'Enamel', tuple(c * r.uniform(.88, 1.1) for c in g), .5, along=2); q.box((3.4, -.4, 4), (cw - 5.4, .7, ch - 6), 'Enamel', g, .6, along=2)
        for k in range(5): q.box((9, .5, ch - 21 + 2.4 * k), (cw - 11, 1.4, ch - 19.9 + 2.4 * k), 'Enamel', tuple(.7 * c for c in g), .3)
        q.box((cw / 2 - 6, .6, ch - 33), (cw / 2 + 4, 1.1, ch - 26), 'Chrome', BRASS, .15); c = (cw / 2 - 1); DP(q, [(c - 4.6, 1.2, ch - 32.6), (c + 4.6, 1.2, ch - 32.6), (c + 4.6, 1.2, ch - 26.4), (c - 4.6, 1.2, ch - 26.4)], 'loc%d' % n)
        q.box((cw - 11, .6, ch / 2 - 13), (cw - 5.6, 1.6, ch / 2 - 1), 'Chrome', (.75, .74, .7), .3); q.at((cw - 8.3, 1.6, ch / 2 - 4.6), (-90, 0, 0)); q.lathe([[1.5, 0], [1.5, .8], [1.2, 1.2], [.1, 1.2]], 'Chrome', BRASS, seg=14); q.at()
        q.box((cw - 9.4, 1.5, ch / 2 - 11), (cw - 7.2, 1.8, ch / 2 - 10.4), 'Plain', DARK, .05)
        if free: q.box((cw - 8.5, 2.6, ch / 2 - 6.4), (cw - 8.1, 5.6, ch / 2 - 3.2), 'Chrome', seg=1, bevel=.1); q.ball((cw - 8.3, 5.4, ch / 2 - 6.4), (.5, 1.5, 1.9), 'Plain', (.35, .05, .03), seg=10, rings=6)
        [q.tube([(.2, .3, z), (.2, .3, z + 5)], .5, 'Steel', (.5, .5, .46), seg=6) for z in (6, ch - 13)]
    for j in range(3):
        for i in range(6):
            n = (2 - j) * 6 + i + 1; k = Model('Depot_Locker%d' % n); leaf(k, n, (i, j) == op or r.random() < .15); place('Depot_Locker%d' % n, (*turned_at(i * cw + 1.2, dd - .1), z0 + j * ch + 1.2), 105 if (i, j) == op else 0, 'locker_open' if (i, j) == op else None)
    for s in (0, 1):       # shoes
        m.at((3.5 * cw - 6 + 11 * s, 26, z0 + ch + 1), (0, 0, 90 + 3 * s)); d = (.07, .035, .02); m.sheet(lambda u, v: (-12 + 25 * u, (3.0 + 1.2 * math.sin(2.6 * u + .3) - .8 * (u < .3)) * math.cos(math.pi * v) * min(1, 9 * (1 - u) + .15, 9 * u + .5) ** .5, 1.4 + (7.5 - 5.4 * min(1, max(0, (u - .28) / .5)) ** .8) * math.sin(math.pi * v) ** .6), 14, 10, 'Plain', d, size=(25, 16)); m.box((-12, -3.4, 0), (12.6, 3.6, 1.5), 'Plain', DARK, .7, seg=3); m.ball((-6.4, 0, 8.6), (4.6, 2.2, .7), 'Plain', (.012, .01, .01), seg=12, rings=6)
    m.at()
LX = 690
def turned_at(x, y): return LX + x, -W + y

def phone():
    """The receiver was let go. Zero is on the wall, the set looks to +y."""
    m = Model('Depot_Phone'); h = (.10, .19, .26); m.box((-30, 0, 100), (30, 2, 206), 'Enamel', h, .4, along=2)
    for s in (-1, 1): m.extrude([(1, 100), (28, 118), (36, 150), (36, 196), (30, 206), (1, 206)], 0, s * 30 - 1.4, s * 30 + 1.4, 'Enamel', h); m.tube([(s * 30, 1, 100), (s * 30, 28, 118), (s * 30, 36, 150), (s * 30, 36, 196), (s * 30, 30, 206), (s * 30, 1, 206)], 1.5, 'Chrome', seg=8)
    m.box((-31, 0, 205), (31, 32, 209), 'Enamel', h, .8, along=0); DP(m, [(-28, 31.6, 0)] * 4, 'pay') if False else None; m.box((-29, 1.5, 108), (29, 27, 110.5), 'Steel', (.6, .58, .52), .6, along=0)
    m.box((-14, 1.5, 122), (14, 16, 176), 'Steel', (.34, .34, .35), 1.4, seg=3, along=2); m.box((-12.5, 15.6, 149), (12.5, 17, 174), 'Chrome', (.8, .8, .78), .5); DP(m, [(-3.6, 17.15, 150), (10.6, 17.15, 150), (10.6, 17.15, 164), (-3.6, 17.15, 164)], 'phone'); m.box((-11, 16, 128), (-3, 17.4, 140), 'Chrome', (.8, .8, .78), .4); DP(m, [(-10.6, 17.5, 128.4), (-3.4, 17.5, 128.4), (-3.4, 17.5, 134.6), (-10.6, 17.5, 134.6)], 'plate'); m.box((4, 16.6, 168), (10.6, 18.2, 172.6), 'Chrome', BRASS, .4); m.box((6.8, 18, 169), (7.4, 18.3, 172), 'Plain', DARK, .05); m.box((2, 15.6, 126), (11, 16.8, 143), 'Steel', (.5, .5, .5), .5); m.at((6.5, 16.8, 135), (-90, 0, 0)); m.lathe([[2, 0], [2, .6], [.1, .7]], 'Chrome', BRASS, seg=14); m.at()
    for z in (152, 166): m.tube([(-11, 16, z), (-11, 20, z), (-11, 21.6, z + 2)], .8, 'Chrome', seg=8) if z < 160 else m.tube([(-11, 16, z), (-11, 19.4, z), (-11, 20, z - 2)], .8, 'Chrome', seg=8)
    m.box((14.2, 2, 124), (27, 3, 166), 'Plain', DARK, .2) if False else DP(m, [(-27, 2.3, 180), (27, 2.3, 180), (27, 2.3, 203), (-27, 2.3, 203)], 'pay')
    m.box((-26, 6, 110.6), (-8, 20, 115), 'Plain', (.42, .34, .10), .8); m.sheet(lambda u, v: (-26 + 19 * u, 5.5 + 15 * v, 115.2 + 2.6 * math.sin(math.pi * u) ** .5 * (1 - .4 * v)), 10, 4, 'Plain', (.62, .60, .50), size=(19, 15))
    c = curve([(-8, 16.4, 125), (-9, 25, 118), (-7, 32, 113), (-4, 33.5, 98), (-3, 33, 84)], 7); m.tube(c, .75, 'Chrome', (.75, .74, .7), seg=8)
    q = Model('Depot_Receiver'); d = (.03, .03, .032); q.tube(curve([(0, 0, 0), (0, 2.2, -4), (0, 2.6, -10), (0, 2.2, -16), (0, 0, -20)], 4), [1.7, 1.6, 1.5, 1.45, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.45, 1.5, 1.5, 1.6, 1.7, 1.7], 'Plain', d, seg=12)
    for z in (0, -20): q.at((0, .6, z), (90, 0, 0)); q.lathe([[2.6, -1.4], [3.1, -.8], [3.1, 1.4], [2.2, 2.4], [.1, 2.6]], 'Plain', d, seg=20)
    q.at()

def luggage():
    """Ten pieces, no two alike. Every one stands with its front to the street doors (its front is +y before it is turned) and carries a name."""
    r = random.Random(11)
    def tag(m, x, y, z, i, yaw=0): m.at((x, y, z), (6, r.uniform(-12, 12), yaw)); m.tube([(0, -.6, 5.6), (-.4, .2, 3), (0, .2, .2)], .12, 'Wool', (.6, .55, .45), seg=4); m.box((-5.4, 0, -6.4), (5.4, .1, 0), 'Plain', (.55, .48, .32), 0); DP(m, [(-5.3, .16, -6.3), (5.3, .16, -6.3), (5.3, .16, -.1), (-5.3, .16, -.1)], 'tag%d' % i); m.at()
    def sticker(m, x, y, z, i, a, w=9): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q = lambda u, v: (x + u * c - v * s, y, z + u * s + v * c); DP(m, [q(-w / 2, -w / 2), q(w / 2, -w / 2), q(w / 2, w / 2), q(-w / 2, w / 2)], 'sticker%d' % i)
    m = suitcase('Depot_Bag0', (.21, .115, .055), 64, 44, 19); tag(m, 11, 10.6, 42, 0); sticker(m, -6, 9.65, 20, 0, 8); sticker(m, 4.6, 9.65, 12, 4, -14, 8)
    m = suitcase('Depot_Bag8', (.38, .10, .13), 34, 25, 11, False); tag(m, 8.6, 6.6, 23, 8)      # a child's, two mittens on a cord laid over it
    for s in (-1, 1): m.at((s * 7, 5.9, 25.4), (0, 8 * s, 0)); m.ball((0, .6, -6), (3.3, 1.2, 5), 'Wool', (.10, .16, .30), seg=14, rings=8); m.ball((2.6 * s, .6, -4.4), (1.2, .9, 2.4), 'Wool', (.10, .16, .30), seg=8, rings=6); m.at((s * 7, 5.9, 25.4)); m.tube([(0, .4, -2.4), (0, .2, .6)], 1.9, 'Wool', (.42, .38, .30), seg=10)
    m.at(); m.tube(curve([(-7, 5.4, 26), (-4, 0, 26.4), (0, -3, 26), (4, 0, 26.4), (7, 5.4, 26)], 4), .3, 'Wool', (.10, .16, .30), seg=5)
    def hardcase(name, g, i, up):       # a hard case on wheels, its handle drawn out or not
        m = Model(name)
        m.box((-23, -13, 5), (23, 13, 66), 'Plain', g, 4.5, seg=4); [m.box((-19 + 6.6 * i, -13.5, 11), (-16.4 + 6.6 * i, 13.6, 60), 'Plain', g, 1.1, seg=2) for i in range(6)]; m.tube([(-22.8, 0, 9), (-22.8, 0, 62), (-19, 0, 66.2), (19, 0, 66.2), (22.8, 0, 62), (22.8, 0, 9), (19, 0, 4.8), (-19, 0, 4.8)], .7, 'Plain', DARK, closed=True, seg=6)
        for s in (-1, 1): m.tube([(s * 9, -9, 64), (s * 9, -9, 100 if up else 66)], .8, 'Chrome', seg=8); [(m.at((s * 18, y, 2.7), (0, 90, 0)), m.lathe([[1, -1.2], [2.6, -1], [2.6, 1], [1, 1.2]], 'Plain', DARK, seg=14), m.at(), m.box((s * 18 - 2, y - 1.6, 3.6), (s * 18 + 2, y + 1.6, 6.4), 'Plain', DARK, .5)) for y in (-9, 9)]
        m.box((-11, -10.6, 99 if up else 65.4), (11, -7.4, 103 if up else 68.6), 'Plain', DARK, 1.2, seg=3); m.tube(curve([(-7, 0, 66), (-6, 0, 69), (6, 0, 69), (7, 0, 66)], 4), .9, 'Plain', DARK, seg=8); tag(m, 6, 14.2, 66, i)
    hardcase('Depot_Bag3', (.035, .055, .075), 3, True); hardcase('Depot_Bag1', (.16, .34, .33), 1, False)
    def duffel(name, g, web, mat, i):       # sagged in the middle
        m = Model(name)
        def duf(u, v): a = 2 * math.pi * v; e = min(1, 7 * u, 7 * (1 - u)) ** .45; s = .82 + .18 * math.cos(6.283 * (u - .5)); rr = 15.5 * e * (1 + .035 * math.sin(5 * a + 11 * u) + .03 * math.sin(23 * u + 2 * a)); return (-34 + 68 * u, rr * 1.12 * math.cos(a), max(.1, 13.4 + rr * .92 * math.sin(a) - (1 - s) * 13 * max(0, math.sin(a)) * 1.6))
        m.sheet(duf, 34, 26, mat, g, size=(70, 90)); [m.add([duf(u, k / 26) for k in range(26)], [list(range(26))], 'Wool', g) for u in (.0001, .9999)] if False else None; m.tube([(-27 + 5.4 * i, .6 * math.sin(i), duf((7 + 5.4 * i) / 68, .25)[2] + .3) for i in range(11)], .5, 'Chrome', seg=6)
        for x in (-13, 13): m.tube([tuple(np.array(duf((x + 34) / 68, t)) * [1, 1.03, 1.0] + [0, 0, .5 * math.sin(6.283 * t)]) for t in np.linspace(-.02, .52, 14)], 1.1, mat, web, seg=6)
        for s in (-1, 1): m.tube(curve([(-13, s * 9, 24), (-9, s * 5, 33), (0, s * 3, 36.5 + s), (9, s * 5, 33), (13, s * 9, 24)], 5), .9, mat, web, seg=6)
        tag(m, 4, 10.4, 34, i)
        return m
    duffel('Depot_Bag5', (.13, .125, .075), (.078, .075, .045), 'Wool', 5); m = duffel('Depot_Bag2', (.045, .075, .19), (.42, .40, .36), 'Wool', 2)      # the second is nylon, for sports: light webbing, a pocket on its side
    m.box((-10, 13.2, 6), (10, 17.4, 19), 'Wool', (.030, .050, .13), 1.6, seg=3); m.tube([(-9, 17.3, 17), (9, 17.3, 17)], .35, 'Plain', DARK, seg=5); m.tube(curve([(-31, 6, 17), (-20, 17, 5), (0, 21, 1.6), (18, 19, 1.4), (30, 10, 6), (32, 5, 15)], 5), 1.1, 'Wool', (.42, .40, .36), seg=6)
    m = Model('Depot_Bag6'); m.box((-24, -17, 0), (24, 17, 33), 'Carton', bevel=.5); m.box((-24.1, -2.6, 32.9), (24.1, 2.6, 33.15), 'Plain', (.40, .28, .14), .02); [m.tube([(x, -17.4, 0), (x, -17.4, 33.4), (x, 17.4, 33.4), (x, 17.4, 0)], .35, 'Wool', (.6, .52, .38), seg=5) for x in (-3, 9)]; m.tube([(-24.4, 1, 0), (-24.4, 1, 33.6), (24.4, -1, 33.6), (24.4, -1, 0)], .35, 'Wool', (.6, .52, .38), seg=5); m.tube(curve([(3, 0, 33.6), (-1, 5, 35), (3, 9, 34), (5, 3, 34), (9, -6, 35), (12, -2, 34), (3, 0, 34)], 4), .35, 'Wool', (.6, .52, .38), seg=5); tag(m, -8, 17.7, 27, 6)
    def rucksack(name, g, mat, strap, i):       # leaning a little
        m = Model(name)
        def ruck(u, v): a = 2 * math.pi * u; z = 50 * v; w = 17 - 2.5 * abs(2 * v - .8) ** 2 - 14 * max(0, v - .86) / .14 * .55; d = 11 - 2 * v - 7 * max(0, v - .84) / .16 * .7; c, s = math.cos(a), math.sin(a); return ((w + .7 * math.sin(9 * v + 3 * a)) * math.copysign(abs(c) ** .65, c), (d + .6 * math.sin(7 * v + 2 * a)) * math.copysign(abs(s) ** .65, s) - 4 * v, z)
        m.sheet(ruck, 36, 22, mat, g, size=(90, 50)); m.sheet(lambda u, v: (-14.6 + 29.2 * u, -14 + 24 * v + 1.0 * math.sin(6 * u), 51.5 + 1.6 * math.sin(math.pi * u) - 13 * max(0, v - .55) ** 1.3 * 2.2 - 1.8 * (abs(2 * u - 1) ** 4)), 14, 14, mat, tuple(.8 * c for c in g), size=(30, 30)); m.box((-10, 7.4, 8), (10, 13, 26), mat, g, 2.4, seg=3); [m.box((x - 1.1, 7, 14), (x + 1.1, 13.8, 38), 'Plain', DARK, .4) if False else m.tube([(x, 9.4, 41), (x, 11.6, 33), (x, 13.5, 25), (x, 13.4, 14)], .7, 'Plain', strap, seg=6) for x in (-6, 6)]
        for s in (-1, 1): m.tube(curve([(s * 5, -13.6, 47), (s * 8, -18, 36), (s * 9, -17, 20), (s * 11, -11, 6)], 4), 1.3, mat, tuple(.6 * c for c in g), seg=6)
        m.tube(curve([(-3, -10, 52), (-2, -11, 56), (2, -11, 56), (3, -10, 52)], 4), .8, mat, DARK, seg=6); tag(m, 13, 9.6, 36, i)
        return m
    rucksack('Depot_Bag7', (.045, .10, .065), 'Wool', (.10, .055, .03), 7); m = rucksack('Depot_Bag4', (.30, .035, .045), 'Wool', (.04, .04, .045), 4)      # the second is for school: a zip round its pocket, a bottle in the side, a tag that shines
    m.tube([(-9.4, 13.1, 9), (-9.4, 13.1, 24.6), (9.4, 13.1, 24.6), (9.4, 13.1, 9)], .32, 'Chrome', seg=5); m.box((-4.5, 12.9, 13), (4.5, 13.25, 15.4), 'Plain', (.62, .64, .62), .1); m.at((18.4, 0, 3)); m.lathe([[3.4, 0], [3.5, .6], [3.5, 16], [2.2, 19], [2.2, 21.4], [.1, 21.6]], 'Enamel', (.10, .34, .42), seg=18); m.sheet(lambda u, v: (4.1 * math.cos(6.283 * u) - .3, 4.3 * math.sin(6.283 * u), -1 + 11 * v), 18, 2, 'Wool', (.05, .05, .055), size=(26, 11)); m.at()
    m = Model('Depot_Bag9'); r2 = random.Random(4); KR = 'Carton', (1.05, .98, .88)       # a paper bag from the grocery, a loaf and a jumper in it
    def sack(u, v, k=1):
        a = 4 * (u % 1); j = int(a); q = a - j; c = [(-15, 9.5), (15, 9.5), (15, -9.5), (-15, -9.5)]; p, e = c[j], c[(j + 1) % 4]; x, y = p[0] + (e[0] - p[0]) * q, p[1] + (e[1] - p[1]) * q; b = math.sin(math.pi * q); s = 1 + .05 * v; w = v * (1.3 * math.sin(7 * v + 9 * u) + .7 * math.sin(23 * v - 14 * u)) * b * .6 - (1.8 * v * b if j % 2 else -.8 * b * v)
        nx, ny = ((0, 1), (1, 0), (0, -1), (-1, 0))[j]; return ((x * s + nx * w) * k, (y * s + ny * w) * k, .2 + 36 * v + (.8 * math.sin(11 * u * 6.283) * (v > .97)))
    m.sheet(sack, 48, 16, *KR, size=(100, 36)); m.sheet(lambda u, v: sack(1 - u, v, .985), 48, 16, *KR, size=(100, 36)); m.box((-14.6, -9.2, .1), (14.6, 9.2, .5), *KR, bevel=0)
    m.sheet(lambda u, v: (-14 + 28 * u, -9 + 18 * v, 27 + 5 * math.sin(math.pi * u) ** .5 * math.sin(math.pi * v) ** .5 + 1.4 * math.sin(9 * u + 4 * v) * math.sin(8 * v)), 20, 14, 'Wool', (.40, .36, .24), size=(34, 24)); m.tube(curve([(-8, 2, 24), (-6, 1, 33), (-5, 0, 42), (-4.6, -.4, 45)], 4), [4.0, 4.2, 4.0, 3.8, 3.8, 3.8, 3.8, 3.7, 3.6, 3.4, 3.0, 2.4, 1.2], 'Plain', (.42, .22, .075), seg=12)
    [m.tube(curve([(-7, y, 34), (-6.4, y, 42), (-3, y * .9, 45.4), (3, y * .9, 45.4), (6.4, y, 42), (7, y, 34)], 4), .42, *KR, seg=6) for y in (10.4, -10.4)]; tag(m, 9, 10.9, 36, 9)

def walls_():
    """The clock, the board, what hangs on the walls."""
    m = Model('Depot_Clock'); m.at((0, 0, 0), (0, -90, 0)); m.lathe([[43, 0], [44, 1], [44, 7], [42, 10.5], [38.6, 11], [38, 9]], 'Chrome', (.66, .52, .32), seg=56); m.at(); u0, v0, u1, v1 = SPOT['clock']; n = 48; r = 38.6; V = [(-8.6, r * math.cos(6.28318 * i / n), r * math.sin(6.28318 * i / n)) for i in range(n)]; m.add([(-7.4, *p[1:]) for p in V], [list(range(n))], 'Plain', WHITE); m.add([(-9.05, *p[1:]) for p in V], [list(range(n))], 'Depot', uv=[[((u0 + u1) / 2 + (u1 - u0) / 2 * p[1] / r, (v0 + v1) / 2 + (v1 - v0) / 2 * p[2] / r) for p in V]])
    for q, l, w, x in ((9 * 30 + 6, 21, 1.5, -10), (12 * 6, 31, 1.0, -10.9)): q = math.radians(q); d = (math.sin(q), math.cos(q)); m.tube([(x, -d[0] * 7, -d[1] * 7), (x, d[0] * l * .7, d[1] * l * .7), (x, d[0] * l, d[1] * l)], [w, w, .3], 'Plain', DARK, seg=8)
    m.at((-9.5, 0, 0), (0, -90, 0)); m.lathe([[2.4, 0], [2.2, 2], [.1, 2.4]], 'Chrome', BRASS, seg=16); m.at()
    b = Model('Depot_Board'); x0, x1, z0, z1 = LX - 4, LX + 256, 197, 326 if False else 322; y = -W
    for a, c, d, e in ((x0, x1, z0, z0 + 5), (x0, x1, z1 - 5, z1), (x0, x0 + 5, z0, z1), (x1 - 5, x1, z0, z1)): b.box((a, y, d), (c, y + 9, e), 'Pine', OAK, .9, along=0 if c - a > 9 else 2)
    b.box((x0 + 2, y, z0 + 2), (x1 - 2, y + 4, z1 - 2), 'Plain', DARK, 0); side(b, -1, (x0 + x1) / 2, z0 + 4, x1 - x0 - 8, z1 - z0 - 8, 'board', 4.4)
    r = random.Random(5)      # letters that fell: on the frame, on the lockers, on the floor
    for i in range(9): u = SPOT['board']; k = r.randrange(6); a = (190 + 33 * k) / 1000; du = u[2] - u[0]; dv = u[3] - u[1]; b.at((r.uniform(LX + 10, LX + 245), -W + r.uniform(56, 95) if i > 3 else -W + r.uniform(12, 40), .3 if i > 3 else 11 + 174 + 2.7), (0, 0, r.uniform(0, 360))); b.box((-1.9, -2.8, 0), (1.9, 2.8, .25), 'Plain', DARK, 0); q = (u[0] + du * (.19 + .033 * k - .001), u[3] - dv * .252, u[0] + du * (.19 + .033 * k + .031), u[3] - dv * .165); b.card([(-1.8, -2.7, .3), (-1.8, 2.7, .3), (1.8, 2.7, .3), (1.8, -2.7, .3)], 'Depot', q); b.at()
    p = Model('Depot_Papers')
    def framed(s, x, z, w, h, k): p.box((x - w / 2 - 3, s * W, z - 3), (x + w / 2 + 3, s * (W - 2.4), z + h + 3), 'Pine', tuple(.7 * c for c in OAK), .7, along=0); side(p, s, x, z, w, h, k, 2.7)
    framed(1, 420, 146, 62, 89, 'poster1'); framed(1, 580, 146, 62, 89, 'poster2'); framed(1, 860, 150, 54, 81, 'times'); framed(-1, 420, 146, 62, 89, 'poster2'); framed(-1, 130, 150, 62, 89, 'poster1')
    p.box((L - 2.4, 226, 143), (L, 294, 238), 'Pine', tuple(.7 * c for c in OAK), .7, along=2); back(p, L - 2.7, 229, 146, 62, 89, 'poster3')
    p.box((L - 1.2, 163, 146), (L, 201, 194), 'Plain', DARK, .2); back(p, L - 1.4, 164, 147, 36, 46, 'rules'); p.box((L - .8, -146, 142), (L, -104, 154), 'Plain', DARK, .1) if False else None; back(p, L - .4, -146, 146, 28, 38, 'lost'); [p.ball((L - .8, y, 183), .7, 'Chrome', BRASS, seg=7, rings=5) for y in (-144, -120)]
    side(p, 1, 128, 150, 60, 15, 'nosmoke', .5); p.box((-1, 0, 0), (0, 1, 1), 'Plain') if False else None; p.box((0, -44, 226), (3, 44, 252), 'Pine', OAK, .7, along=1); DP(p, [(3.2, 41, 228), (3.2, -41, 228), (3.2, -41, 250), (3.2, 41, 250)], 'buses')
    p.box((L - 1, -166, 100), (L, -158, 112), 'Plain', IVORY, .3); p.box((L - 2.4, -163, 105), (L - .8, -161, 108), 'Plain', IVORY, .2)
    g = Model('Depot_Globe'); g.lathe([[9, -2], [9, -.5], [2, 0]], 'Chrome', (.6, .55, .45), seg=20) if False else None; g.tube([(0, 0, 0), (0, 0, -52)], 1.0, 'Chrome', (.6, .55, .45), seg=8); g.at((0, 0, -3)); g.lathe([[2, -2], [8, 0], [8, 2.6]], 'Chrome', (.6, .55, .45), seg=20); g.at((0, 0, -58)); g.lathe([[6, 0], [8, 1], [8, 5], [3, 8], [1.2, 9]], 'Chrome', (.6, .55, .45), seg=20); g.at(); g.lathe([[.1, -87], [6, -86.4], [13, -82], [18, -74], [18.4, -68], [15, -61], [8, -57]], 'Plain', (.50, .47, .39), seg=32, cap=False); [g.at((0, 0, -57 - 26.6 + z)) or g.tube([(q * math.cos(t), q * math.sin(t), 0) for t in np.linspace(0, 6.283, 29)[:-1]], .35, 'Plain', (.10, .15, .13), closed=True, seg=5) for q, z in ((14.6, 3.0),)]; g.at()

def small():
    m = Model('Depot_Fountain'); w = (.62, .62, .56)       # to drink from: a porcelain bowl on the wall (its back at y 0, it looks to +y); the water in it is ice
    m.sheet(lambda u, v: ((17 * math.cos(6.283 * u)) * [.45, .8, 1, 1.05, 1.0, .82, .5, .02][int(round(v * 7))], 19 + (17 * math.sin(6.283 * u)) * [.45, .8, 1, 1.05, 1.0, .82, .5, .02][int(round(v * 7))], [70, 76, 86, 91.5, 92.4, 88, 83.5, 82.5][int(round(v * 7))]), 28, 7, 'Enamel', w, size=(110, 40)); m.box((-15, 0, 70), (15, 5, 108), 'Enamel', w, 2.4, seg=3); m.lathe([[.1, 0]], 'Enamel') if False else m.box((-8, 0, 40), (8, 14, 74), 'Enamel', w, 2, seg=3); m.at((0, 19, 84.4)); m.lathe([[11.4, 0], [10, .4], [.1, .5]], 'Glass', seg=20, cap=False); m.at(); m.tube(curve([(0, 5, 96), (0, 12, 97.5), (0, 15, 95)], 4), 1.1, 'Chrome', seg=8); m.at((9, 5, 98), (-90, 0, 0)); m.lathe([[2, 0], [2, 2], [.1, 2.4]], 'Chrome', seg=12); m.at(); m.tube([(0, 8, 42), (0, 8, 20), (0, 0, 18)], 1.8, 'Chrome', (.7, .6, .45), seg=8)
    m = Model('Depot_Ash'); m.lathe([[13, 0], [13.6, .6], [12, 3], [10.6, 4], [10.6, 52], [12.4, 54], [13, 58], [12.4, 58.6], [11.6, 57]], 'Chrome', (.7, .68, .62), seg=26, cap=False); m.lathe([[11.7, 56.4], [8, 57.2], [.1, 56.8]], 'Snow', (.44, .38, .28), seg=18, cap=False); r = random.Random(2); [m.tube([(p[0], p[1], 56.4), (p[0] + r.uniform(-1, 1), p[1] + r.uniform(-1, 1), 60)], .42, 'Plain', WHITE, seg=6) for p in [(r.uniform(-7, 7), r.uniform(-7, 7)) for _ in range(6)]]
    m = Model('Depot_News'); m.sheet(lambda u, v: (-19 + 38 * u, -14 + 28 * v, .9 + 1.2 * abs(math.sin(math.pi * v)) ** .5 + .6 * math.sin(5 * u + 3 * v)), 10, 8, 'Plain', (.52, .50, .44), size=(38, 28)); u0, v0, u1, v1 = SPOT['news']; n = 8; g = lambda u, v: (-19 + 38 * u, -14 + 28 * v, 1.02 + 1.2 * abs(math.sin(math.pi * v)) ** .5 + .6 * math.sin(5 * u + 3 * v))
    m.add([g(.02 + .96 * i / n, .02 + .96 * j / n) for i in range(n + 1) for j in range(n + 1)], [[i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9] for i in range(n) for j in range(n)], 'Depot', uv=[[(u0 + (u1 - u0) * b / n, v0 + (v1 - v0) * a / n) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))] for i in range(n) for j in range(n)], smooth=True)
    m = Model('Depot_Bin'); m.lathe([[15, 0], [15.4, .6], [18, 56], [18.6, 56.6], [18.6, 58], [17.4, 58], [15, 2], [.1, 1.6]], 'Steel', (.34, .38, .35), seg=28, cap=False); [m.ball((r.uniform(-8, 8), r.uniform(-8, 8), 42 + 3 * i), r.uniform(4, 6.4), 'Plain', (.55, .52, .44), seg=7, rings=5) for i in range(4)]; m.tube([(16.4 * math.cos(t), 16.4 * math.sin(t), 20) for t in np.linspace(0, 6.283, 29)[:-1]], .6, 'Steel', (.3, .34, .31), closed=True, seg=5)

BAGS = [(486, 3, 0), (532, 1, -4), (579, 8, 3), (623, 0, 6), (655, 9, -5), (766, 2, 4), (806, 5, -8), (846, 4, 4), (889, 6, -3), (930, 7, 5)]       # the place at 712 is free
def build():
    shell(); windows(); doors(); snow(); tickets(); benches(); luggage(); walls_(); phone(); small(); radiator('Depot_Radiator')
    for n in ('Shell', 'Frames', 'Glass', 'Frost', 'SillSnow', 'Blown', 'Dirt', 'Window', 'Office', 'Board', 'Papers'): place('Depot_' + n)
    lockers(); place('Depot_Lockers', (LX, -W, 0))
    place('Depot_DoorL', (-7, DOOR[0] + 1.2, 0), 0, 'front_door'); place('Depot_DoorR', (-7, DOOR[1] - 1.2, 0), 0, 'front_door2'); place('Depot_StaffDoor', (L + 7, STAFF[0] + 1.6, 0), 0, 'staff_door')
    place('Depot_Lamp', (1056, 14, 76), 176, 'ticket_lamp'); place('Depot_Strip', (980, 2, 106.4), 74, 'tickets'); place('Depot_Clock', (L - .2, MID, 290), 0, 'clock')
    for i, y in enumerate((234, -196)):
        place('Depot_Bench', (570, y, 0), 0, 'bench%d' % (i + 1))
        for j, (dx, s) in enumerate(((-84, -1), (0, -1), (84, -1), (-84, 1), (0, 1), (84, 1))):
            if (i, j) not in ((0, 4), (1, 2)): place('Depot_Ticket', (570 + dx + (j * 7 % 5) - 2, y + s * 40, 46.4), 90 * s + (j * 31 + i * 17) % 40 - 20, 'ticket%d' % (6 * i + j + 1))
    place('Depot_News', (654, 234 + 38, 45.6), 100)
    for i, (x, k, a) in enumerate(BAGS): place('Depot_Bag%d' % k, (x, MID + (i * 5 % 4) - 1.5, 0), 90 + a, 'bag%d' % (i + 1))
    place('Depot_Phone', (556, -W, 0)); place('Depot_Receiver', (553, -W + 33, 84), 24, 'receiver')
    for i, (a, b, *_) in enumerate(WIN): place('Depot_Radiator', (1, (a + b) / 2, 0))
    for i, (x, y) in enumerate(((167, 0), (500, 0), (833, 0))): place('Depot_Globe', (x, y, H), 0, 'globe%d' % (i + 1))
    place('Depot_Fountain', (740, W, 0), 180); place('Depot_Ash', (424, 222, 0)); place('Depot_Ash', (722, -200, 0)); place('Depot_Bin', (960, 300, 0)); place('Depot_Bin', (420, -326, 0))

WARM, COLD = (1, .72, .42), (.42, .58, 1)
# the lamp behind the bars is three lights: one stays in the office, one without shadow fills the edges of the bright field as a wide shade would, one comes through the opening, slantwise over the line of luggage, so that every piece has its own shadow
GAME_LIGHTS = [light((1056, 14, 152), 11, 300, WARM, .4), light((1056, 8, 152), 62, 1300, WARM, .5, True, to=(330, 30, 60), cone=62), light((1040, 8, 152), 44, 1100, WARM, .1, to=(330, 30, 60), cone=34), light((330, -40, 178), 8, 420, (1, .80, .58), .1), light((196, -30, 188), 9, 400, (1, .88, .74), .1), light((112, 160, 186), 4.5, 280, (1, .88, .74), .1), light((900, -225, 205), 5, 330, (1, .74, .46), .1),
               light((-150, -215, 235), 80, 1100, COLD, .6, True, to=(280, -170, 0), cone=40), light((-150, 215, 235), 80, 1100, COLD, .6, True, to=(330, 180, 0), cone=40), light((60, 0, 215), 5, 400, COLD, .1), light((690, -60, 235), 4.5, 420, (1, .80, .58), .05)]
STAGE = {'on': True, 'origin': [0, 670000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [172, -122],
         'spots': [{'at': p} for p in ([180, 74], [64, -98], [226, -191], [135, -193], [64, 80], [130, -270], [250, 30], [215, -275])],
         'shots': [{'from': [32, 240, 156], 'look': [760, -130, 160], 'fov': 68}, {'from': [430, 140, 154], 'look': [720, -30, 78], 'fov': 58}, {'from': [450, -40, 148], 'look': [130, -64, 146], 'fov': 66}, {'from': [246, 146, 152], 'look': [800, -140, 146], 'fov': 60}],
         'trees': {'seed': 67, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1264, 2130, 1264]], 'clear': []}, 'dry': [[-14, -364, -20, 1230, 364, 380]], 'sound': {'wind': .35}}
EXTRA = [((492, -102), 172, None)]
SHOTS = {'near_bags': ((470, -60, 120), (600, 45, 30), 62, 1.2), 'near_window': ((860, 70, 150), (1000, 50, 150), 62, .5), 'near_bench': ((380, -120, 140), (560, -200, 50), 64, 1.2), 'near_lockers': ((790, -110, 150), (814, -330, 120), 74, 1.4), 'near_phone': ((520, -220, 150), (556, -345, 130), 62, 1.6), 'near_door': ((330, 0, 150), (0, 0, 120), 70, 1.4), 'near_board': ((818, -60, 160), (818, -350, 260), 56, 1.6), 'near_staff': ((800, -200, 150), (1000, -226, 130), 60, 1.2), 'near_side': ((560, 60, 150), (700, 350, 130), 74, 1.4), 'back': ((960, -310, 170), (300, 80, 100), 76, 1.2), 'ceil': ((60, 0, 150), (700, 0, 330), 70, 1.6), 'office': ((1010, 40, 150), (1200, 40, 130), 80, .5)}
run(globals())
