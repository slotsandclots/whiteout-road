"""The site office of a sawmill and the saw floor behind its glass. Office x 0 (the way in) to 500, y -220 to 220, 260 high; the hall x 514 to
1500, y -430 to 430, 500 high, open at its far end to the snow. python sawmill.py look cam0,near_clock
What happened: eight people punched in on the 16th at 6:02 and none punched out. Their boots stand in a row before the glass, toes to the saw.
Bare feet went from there through the door. The blade stopped half way through one log. One of them took the ear defenders along."""
from stopkit import *
from farmhouse import shade, framed, casing, leaf, boot, kettle, split, puddle
from garage import prints
from back_room import rename
import motel
from sawmill_signs import SPOT
kit.GLOW.clear()
NAME, EVENTS, OUT = 'sawmill', ['p_sawmill_*'], (-14, -444, 1514, 444)
L, W, H, X1, HW, HH = 500, 220, 260, 1500, 430, 500
GLOWS = {'MillSodium': ((1.0, .52, .13), 46.0), 'MillEmber': ((1.0, .13, .015), 2.2), 'MillNight': ((.10, .19, .42), .34)}
DARK, IRON, MINT, TRIM, CEIL, RUB = (.022, .022, .024), (.045, .043, .042), (.42, .52, .46), (.20, .27, .25), (.50, .52, .48), (.030, .031, .033)
DUST, OAK, GREY, RED, YELL = (.60, .40, .20), (.80, .60, .42), (.40, .36, .32), (.28, .030, .020), (.55, .34, .035)
DOOR, WIN, GL, IN = (65, 155), (-150, 10, 95, 200), (-205, 62, 94, 226), (96, 186)
SAW = (900, 10, 98); BR = 88         # the middle of the blade and how far it reaches
C, onx, ony, flat_, wrap = prints('Mill', SPOT)
g2 = lambda x, y, a, b, w, v: math.exp(-(((x - a) / w) ** 2 + ((y - b) / v) ** 2))

# ---------------------------------------------------------------- the office
def shell():
    m = Model('Mill_Office'); m.sheet(lambda u, v: (u * L, -W + v * 2 * W, 0), 40, 36, 'Lino', (.80, .80, .74), size=(L, 2 * W), smooth=False)
    way = lambda x, y: math.exp(-(min(abs(y - 112), math.hypot(x - 250, (y - 20) * .7), math.hypot(x - 110, y + 80)) / 60) ** 2)
    shade(m, 0, lambda x, y, z: (.50 + .50 * min(1, max(0, min(x, L - x, y + W, W - y)) / 46)) * (.74 + .30 * way(x, y)) * (1 + .05 * math.sin(x * .19) * math.sin(y * .23)))
    f, b, B = [(*DOOR, 0, 206), WIN], [GL, (*IN, 0, 208)], [(0, 104, 'Bead', TRIM), (104, 999, 'Paint', MINT)]
    wall(m, 0, -14, 0, -W - 14, W + 14, H + 6, f, 'Paint', bands=B); n0 = 0
    for s in (-1, 1): wall(m, 1, min(s * W, s * (W + 14)), max(s * W, s * (W + 14)), 0, L, H + 6, [], 'Paint', bands=B)
    wall(m, 0, L - 3, L, -W, W, H + 6, b, 'Paint', bands=B)
    # a rail over the boards, skirting, a strip below the ceiling
    for (z0, z1, d) in ((0, 13, 1.8), (102, 108, 2.6), (H - 8, H, 2.2)):
        for y0, y1 in (((-W, DOOR[0] - 9), (DOOR[1] + 9, W)) if z0 < 100 else ((-W, WIN[0] - 9), (WIN[1] + 9, DOOR[0] - 9), (DOOR[1] + 9, W)) if z0 < 200 else ((-W, W),)): m.box((0, y0, z0), (d, y1, z1), 'Paint', TRIM, .6, along=1)
        for y0, y1 in (((-W, IN[0] - 9), (IN[1] + 9, W)) if z0 < 100 else ((IN[1] + 9, W),) if z0 < 200 else ((-W, W),)): m.box((L - 3, y0, z0), (L - 3 - d, y1, z1), 'Paint', TRIM, .6, along=1)
        for s in (-1, 1): m.box((0, s * W, z0), (L - 3, s * (W - d), z1), 'Paint', TRIM, .6, along=0)
    casing(m, 'x', 0, 1, *DOOR, 0, 206, 13, 8, TRIM); casing(m, 'x', 0, 1, *WIN, 13, 8, TRIM); casing(m, 'x', L - 3, -1, *IN, 0, 208, 17, 8, TRIM); casing(m, 'x', L - 3, -1, *GL, 17, 7, TRIM)
    m.box((-1, WIN[0] - 12, 91), (12, WIN[1] + 12, 95.4), 'Paint', TRIM, .9, along=1); m.box((L - 14, GL[0] - 8, 90), (L + 2, GL[1] + 8, 94.4), 'Paint', TRIM, .9, along=1)
    m.box((-14, DOOR[0], -4), (3, DOOR[1], 1.2), 'Pine', GREY, .6, along=1); m.box((L - 5, IN[0], -4), (L + 16, IN[1], 1.2), 'Pine', GREY, .6, along=1)
    # ceiling of boards, stained round the stove pipe, and two tube lamps that are off
    n0 = len(m.bm.faces); m.sheet(lambda u, v: (u * L, W - v * 2 * W, H), 20, 18, 'Bead', CEIL, size=(L, 2 * W), smooth=False); m.box((-14, -W - 14, H + 2), (L, W + 14, H + 9), 'Planks', GREY, 0, along=0)
    shade(m, n0, lambda x, y, z: 1 - .62 * g2(x, y, 410, -178, 60, 60) - .30 * g2(x, y, 180, 90, 60, 34))
    for y, t in ((-60, 0), (110, 2.4)):
        m.at((250, y, H - 9)); m.box((-62, -7, 5), (62, 7, 9), 'Enamel', (.62, .62, .56), 1.2); [m.tube([(-59, s * 4, 2.6 - (t if s > 0 else 0)), (59, s * 4, 2.6)], 1.8, 'Plain', (.44, .45, .42), seg=8) for s in (-1, 1)]; [m.box((e - 1.4, -7, -.6), (e + 1.4, 7, 6), 'Plain', (.5, .5, .46), .4) for e in (-60, 60)]; m.at()
    return m
def panes():
    """The glass to the saw floor in two rows of three, dusty but where a sleeve went over it; and the window to the yard."""
    m, g, d = Model('Mill_Sash'), Model('Mill_Glass'), Model('Mill_Dust'); a, b, c, e = GL; q = (b - a) / 3; x = L + 3; mid = 176
    for i in range(4): m.box((x - 3, a + i * q - 2.4, c), (x + 3, a + i * q + 2.4, e), 'Paint', TRIM, .7, along=2)
    for z in (c + 1.6, mid, e - 1.6): m.box((x - 3.2, a, z - 2.4), (x + 3.2, b, z + 2.4), 'Paint', TRIM, .7, along=1)
    g.box((x - .2, a, c), (x + .2, b, e), 'Glass', bevel=0); u0, v0, u1, v1 = SPOT['dust']
    for i in range(3):
        for z0, z1, k in ((c + 4, mid - 2.4, ('dust', 'dust2', 'dust')[i]), (mid + 2.4, e - 4, 'dust2')): p = SPOT[k]; f = (p[2], p[1], p[0], p[3]) if (i + (z0 > 120)) % 2 else p; C(d, [(x - .5, a + i * q + 2.4, z0), (x - .5, a + (i + 1) * q - 2.4, z0), (x - .5, a + (i + 1) * q - 2.4, z1), (x - .5, a + i * q + 2.4, z1)], k, f)
    a, b, c, e = WIN; x = -6; y1 = (a + b) / 2
    for p0, p1, z0, z1 in ((a, a + 4.5, c, e), (b - 4.5, b, c, e), (y1 - 2, y1 + 2, c, e), (a, b, c, c + 5), (a, b, e - 4.5, e), (a, b, 146, 149)): m.box((x - 1.8, p0, z0), (x + 1.8, p1, z1), 'Paint', TRIM, .5, along=1 if p1 - p0 > 20 else 2)
    g.box((x - .2, a + 2, c + 2), (x + .2, b - 2, e - 2), 'Glass', bevel=0); m.tube([(-3.6, y1 - 6, 150), (-2.6, y1 - 6, 152), (-2.6, y1 + 6, 152), (-3.6, y1 + 6, 150)], .7, 'Steel', (.5, .45, .35), seg=6)
    fr = Model('Mill_Frost')
    for p0, p1 in ((a + 4.5, y1 - 2), (y1 + 2, b - 4.5)):
        for z0, z1 in ((c + 5, 146), (149, e - 4.5)): fr.card([(x + .5, p1, z0), (x + .5, p0, z0), (x + .5, p0, z1), (x + .5, p1, z1)], 'Frost')
    m.sheet(lambda u, v: (-14 + 8.5 * v, a - 4 + (b - a + 8) * u, c - 2 + 7 * (1 - v) ** 1.5 + 9 * v ** 2 * (.6 + .4 * math.sin(9 * u + 1)) + math.sin(19 * u) * .8), 26, 5, 'Snow', size=(160, 12))
def stove():
    """A pot-bellied stove on a sheet of tin, nearly out. Zero is its middle on the floor, its doors look to -x and +y between."""
    m = Model('Mill_Stove'); P_ = 'Plain'; T = (.052, .049, .047); m.box((-44, -44, 0), (44, 44, 1), 'Steel', (.26, .24, .21), .4)
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; k, s = math.cos(a), math.sin(a); m.tube(curve([(18 * k, 18 * s, 22), (24 * k, 24 * s, 17), (22 * k, 22 * s, 9), (27 * k, 27 * s, 1.6)], 4), curve([3.6, 3.0, 2.0, 3.0], 4), P_, T, seg=8)
    m.lathe([[1, 18], [20, 18.4], [23, 20], [23, 23], [19, 25], [18.6, 34], [21, 36], [21, 38.4], [18.6, 40], [22, 46], [26, 55], [27.4, 64], [26, 73], [22, 81], [18.4, 86], [18, 88], [23, 89.6], [24, 91.4], [23, 93], [20, 94.4], [8, 96], [8, 99]], P_, T, seg=36)
    [m.lathe([[27.1, z], [27.9, z + .8], [27.1, z + 1.6]], P_, T, seg=36, cap=False) for z in (58, 68)]
    for z0, z1, w, r0 in ((25.6, 33.4, .34, 18.9), (52, 72, .36, 26.6)):       # ash door with its slots, fire door
        A = [math.pi * .80 + w * k for k in (-1, -.5, 0, .5, 1)]; q = [(r0 + 1.6) * np.array((math.cos(a), math.sin(a))) for a in A]; p = [(r0 - 2) * np.array((math.cos(a), math.sin(a))) for a in A]; n = len(A)
        m.add([(x, y, z) for z in (z0, z1) for x, y in q] + [(x, y, z) for z in (z0, z1) for x, y in p], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)] + [[n + i, n + i + 1, 3 * n + i + 1, 3 * n + i] for i in range(n - 1)] + [[i, i + 1, 2 * n + i + 1, 2 * n + i] for i in range(n - 1)] + [[0, n, 3 * n, 2 * n], [n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1]], P_, (.065, .061, .058))
        a = math.pi * .80
        for i in range(4 if z0 < 40 else 5): t = a - .20 + (.133 if z0 < 40 else .10) * i; x, y = (r0 + 1.75) * math.cos(t), (r0 + 1.75) * math.sin(t); m.at((x, y, (z0 + z1) / 2), (0, 0, math.degrees(t))); m.box((-.2, -.55, -2.4), (.1, .55, 2.4), 'MillEmber', bevel=0); m.at()
        t = a - w - .02; x, y = (r0 + 1.8) * math.cos(t), (r0 + 1.8) * math.sin(t); m.tube([(x, y, z0 + 1), (x, y, z1 - 1)], 1.2, P_, T, seg=7); t = a + w * .8; x, y = (r0 + 1.8) * math.cos(t), (r0 + 1.8) * math.sin(t); m.tube([(x, y, (z0 + z1) / 2 + 1), (x * 1.16, y * 1.16, (z0 + z1) / 2 + 2), (x * 1.2, y * 1.2, (z0 + z1) / 2 - 3)], .8, 'Steel', (.5, .48, .45), seg=6)
    m.tube([(0, 0, 97), (0, 0, H + 1)], 7.6, P_, (.060, .056, .053), seg=20); [m.tube([(0, 0, z), (0, 0, z + 2)], 8.1, P_, (.12, .075, .048), seg=20) for z in (110, 168, 226)]; m.at((0, 0, H - 5)); m.lathe([[8, 0], [14, .8], [14.4, 1.8], [12.6, 5]], 'Steel', (.4, .34, .28), seg=24, cap=False); m.at((-3, 8, 94.6), (0, 0, 40)); kettle(m, (.36, .37, .36), 'Enamel'); m.at()
    r = random.Random(4); [m.ball((-26 + r.gauss(0, 8), 22 + r.gauss(0, 8), 1.1), (r.uniform(.5, 2), r.uniform(.5, 1.6), .4), P_, (.22, .21, .20) if i % 3 else (.03, .03, .03), seg=6, rings=4) for i in range(20)]
    b = Model('Mill_Offcuts'); b.box((-28, -22, 0), (28, 22, 2), 'Pine', GREY, .4, along=0); [b.box((x - 1.2, y - 1.2, 0), (x + 1.2, y + 1.2, 34), 'Pine', GREY, .4, along=2) for x in (-27, 27) for y in (-21, 21)]; [b.box((-27, y - .7, z), (27, y + .7, z + 8), 'Pine', GREY, .4, along=0) for y in (-22, 22) for z in (6, 18)]; [b.box((x - .7, -21, z), (x + .7, 21, z + 8), 'Pine', GREY, .4, along=1) for x in (-28, 28) for z in (6, 18)]
    for i in range(20): b.at((r.uniform(-7, 7), -16 + 8 * (i % 5) + r.uniform(-1, 1), 5 + 6.4 * (i // 5)), (r.uniform(-9, 9), r.uniform(-6, 6), r.uniform(-9, 9))); b.box((-r.uniform(14, 20), -3.4, -2), (r.uniform(14, 20), 3.4, 2.2), 'Pine', tuple(q * r.uniform(.8, 1.1) for q in (1, .82, .62)), .4, along=0)
    b.at()
def chest():
    """The plan chest: seven flat drawers, one not quite shut, a sheet hanging out. On it the log book, a plan and the model. Zero: its middle at the wall, front to +y."""
    m = Model('Mill_Chest'); w, d = 82, 64; T = (1.0, .92, .84); m.box((-w, 1, 9), (w, d - 2, 85), 'Wood', tuple(.55 * q for q in T), .5, along=0); m.box((-w - 3, 0, 85), (w + 3, d + 2, 89), 'Wood', T, .9, along=0); m.box((-w + 3, 4, 0), (w - 3, d - 7, 9), 'Plain', DARK, .3)
    for x in (-w, w): m.box((x - 1.6, .6, 2), (x + 1.6, d, 85), 'Wood', T, .5, along=2)
    m.box((-w, d - 3, 6), (w, d, 10.4), 'Wood', T, .5, along=0)
    for i in range(7):
        z = 11 + 10.4 * i; o = 9 if i == 4 else .4 * (i % 2); m.box((-w + 2.2, d - 2.4 + o, z), (w - 2.2, d + .4 + o, z + 9.6), 'Wood', tuple(q * (.92 + .05 * (i % 3)) for q in T), .6, along=0)
        if i == 4: m.box((-w + 4, d - 30, z), (w - 4, d - 2 + o, z + 1), 'Wood', T, 0); [m.box((x - .7, d - 30, z), (x + .7, d - 2 + o, z + 8), 'Wood', T, .3) for x in (-w + 4, w - 4)]
        for x in (-48, 48): m.box((x - 7, d + .4 + o, z + 3), (x + 7, d + .9 + o, z + 7.4), 'Steel', (.50, .42, .28), .2); m.sheet(lambda u, v: (x - 5 + 10 * u, d + .8 + o + 2.6 * math.sin(math.pi * v * .8), z + 6.6 - 3.8 * v), 6, 5, 'Steel', (.50, .42, .28)); m.sheet(lambda u, v: (x - 5 + 10 * (1 - u), d + .75 + o + 2.4 * math.sin(math.pi * v * .8), z + 6.5 - 3.8 * v), 6, 5, 'Steel', (.3, .26, .18))
    u0, v0, u1, v1 = SPOT['plan']; n = 8         # the plan, its end over the open drawer
    z4 = 11 + 41.6 + 9; P_ = [(-16, d - 1.0, z4 - 3), (-16, d + 4, z4 + .8), (-16, d + 9.8, z4 + .9), (-16, d + 12.4, z4 - 3), (-16, d + 13, z4 - 14)]; P_ = curve(P_, 3); k = len(P_) - 1; m.add([(x, y, z) for _, y, z in P_ for x in (-20, 26)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(k)], 'Mill', uv=[[(u0, v1 - (v1 - v0) * i / k * .4), (u1, v1 - (v1 - v0) * i / k * .4), (u1, v1 - (v1 - v0) * (i + 1) / k * .4), (u0, v1 - (v1 - v0) * (i + 1) / k * .4)] for i in range(k)], smooth=True)
    shade(m, 0, lambda x, y, z: (.66 + .34 * min(1, z / 20)))
    flat_(m, 14, 34, 89.3, 58, 41, 'plan', -90 + 7); [m.box((x - 2.4, y - 2.4, 89.3), (x + 2.4, y + 2.4, 91.2), 'Steel', (.4, .38, .35), .4) for x, y in ((-12, 14), (40, 50))]
    m.at((-52, 38, 89), (0, 0, 4)); m.box((-23, -16, 0), (23, 16, 1), 'Plain', (.05, .10, .07), .3); u0, v0, u1, v1 = SPOT['book']; um = (u0 + u1) / 2
    for s in (-1, 1): h = lambda t: (s * (.2 + 21.6 * t), 1.1 + 1.9 * min(1, 6 * t) ** .5 - .7 * t); m.add([(h(i / 8)[0], y, h(i / 8)[1]) for i in range(9) for y in (14.6, -14.6)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(8)], 'Mill', uv=[[(um + s * (u1 - um) * i / 8, v0), (um + s * (u1 - um) * (i + 1) / 8, v0), (um + s * (u1 - um) * (i + 1) / 8, v1), (um + s * (u1 - um) * i / 8, v1)] for i in range(8)], smooth=True); m.box((s * .3, -14.6, 1), (s * 21.6, 14.6, 1.7), 'Plain', (.70, .66, .54), 0)
    m.tube([(6, 6, 3.4), (18, -2, 3.0)], .42, 'Plain', YELL, seg=6); m.at(); return m
def logmodel():
    """Somebody's winter work: a log deck and a saw to scale."""
    m = Model('Mill_Model'); r = random.Random(12); m.box((-30, -19, 0), (30, 19, 2.4), 'Pine', OAK, .4, along=0); m.sheet(lambda u, v: (-29 + 58 * u, -18 + 36 * v, 2.5 + .7 * math.sin(9 * u) * math.sin(8 * v) + .5 * math.sin(23 * u + 9 * v)), 20, 14, 'Snow', size=(60, 40))
    for j in range(5):
        for i in range(9 - j): q = r.uniform(1.25, 1.6); y = -13 + 3.1 * i + 1.55 * j; e = r.uniform(-1.5, 1.5); m.tube([(-27 + e, y, 4.2 + 2.7 * j), (-3 + e, y + r.uniform(-.2, .2), 4.2 + 2.7 * j)], [q, q * .9], 'Wood', (.55, .5, .45), seg=8); [m.tube([(x + e, y, 4.2 + 2.7 * j), (x + e + .12 * (1 if x > -10 else -1), y, 4.2 + 2.7 * j)], q * .86, 'Pine', (1, .82, .6), seg=8) for x in (-27.05, -2.95)]
    for x in (-23, -7): [m.tube([(x, y, 2), (x, y + e, 19)], .5, 'Pine', GREY, seg=6) for y, e in ((-15.4, -1), (14.6, 1))]
    m.at((13, 0, 3)); m.box((-7, -3, 0), (7, 3, 3.4), 'Pine', OAK, .3); m.at((13, -.2, 6), (90, 0, 0)); m.lathe([[3.4, 0], [3.4, .25]], 'Steel', (.7, .7, .7), seg=22); m.at()
    r = random.Random(5); [m.at((8 + r.uniform(-4, 17), r.choice((-1, 1)) * r.uniform(6, 14), 3.4), (0, 0, r.uniform(0, 180))) and m.box((-4, -.7, 0), (4, .7, .5), 'Pine', OAK, .1, along=0) for _ in range(7)]       # its boards, like matches
    m.at(); return m
def clock():
    """The time clock between its racks: IN with eight cards, OUT with none."""
    m = Model('Mill_Clock'); y = -W; m.box((190, y, 122), (232, y + 16, 190), 'Wood', (1.1, .95, .85), 1.0, along=2); m.box((186, y, 188), (236, y + 19, 193), 'Wood', (1.1, .95, .85), 1.2, along=0); m.box((187, y, 118), (235, y + 18, 123), 'Wood', (1.1, .95, .85), 1.0, along=0); m.at((211, y + 16, 169), (-90, 0, 0)); m.lathe([[17.4, 0], [17.4, 1.6], [15.4, 2.6], [14.8, 1.4]], 'Steel', (.55, .46, .30), seg=32, cap=False); m.at()
    k = 32; u0, v0, u1, v1 = SPOT['dial']; q = 15.2; ce = lambda t: (211 + q * math.cos(t), y + 17.0, 169 + q * math.sin(t)); m.add([ce(2 * math.pi * i / k) for i in range(k)], [list(range(k))], 'Mill', uv=[[((u0 + u1) / 2 + (u1 - u0) / 2 * .97 * math.cos(2 * math.pi * i / k), (v0 + v1) / 2 + (v1 - v0) / 2 * .97 * math.sin(2 * math.pi * i / k)) for i in range(k)]])
    m.box((198, y + 16, 128), (224, y + 24, 146), 'Steel', (.34, .34, .33), 1.4); m.box((201, y + 18, 145.6), (221, y + 21, 146.6), 'Plain', DARK, 0); m.tube([(228, y + 14, 140), (236, y + 18, 140), (238, y + 26, 138)], .9, 'Steel', (.6, .58, .55), seg=7); m.ball((238, y + 27, 137.6), 2.1, 'Plain', DARK, seg=12, rings=8)
    r = random.Random(5)
    for k_, x0 in enumerate((134, 252)):        # each rack two wide, four high
        m.box((x0, y, 112), (x0 + 36, y + 1.4, 200), 'Steel', (.24, .27, .26), .3); [m.box((x0 + e - .8, y, 112), (x0 + e + .8, y + 5, 200), 'Steel', (.28, .31, .30), .3) for e in (.8, 18, 35.2)]
        for j in range(4):
            z = 113 + 21.5 * j; m.add([(x0 + 1, y + 1.6, z), (x0 + 35, y + 1.6, z), (x0 + 35, y + 5, z + 11), (x0 + 1, y + 5, z + 11), (x0 + 1, y + 1.2, z), (x0 + 35, y + 1.2, z), (x0 + 35, y + 4.6, z + 11), (x0 + 1, y + 4.6, z + 11)], [[0, 1, 2, 3], [4, 7, 6, 5], [3, 2, 6, 7]], 'Steel', (.30, .33, .32))
            for i in range(2):
                if k_ == 0: c = j * 2 + i; t = r.uniform(-1.5, 1.5); e = r.uniform(0, 1.6); X = x0 + 9.4 + 17.4 * i; ony(m, y + 2.8, X, z + 13.0 + .4 * e, 8.2, 17, 'card%d' % (7 - c), 1, t)
        m.box((x0, y, 200.6), (x0 + 36, y + 2, 208), 'Plain', DARK, .3); u0, v0, u1, v1 = SPOT['racks']; um = (u0 + u1) / 2 - .012; C(m, [(x0 + 1, y + 2.1, 201), (x0 + 35, y + 2.1, 201), (x0 + 35, y + 2.1, 207.6), (x0 + 1, y + 2.1, 207.6)], 'racks', ((u0, v0, um, v1), (um, v0, u1, v1))[k_])
    m.tube([(211, y + 4, 193), (211, y + 1.4, 197), (211, y + 1.4, H - 8)], .9, 'Steel', (.5, .5, .48), seg=6); return m
def hats():
    """Eight hooks, eight hard hats, seven pairs of ear defenders."""
    m = Model('Mill_Hooks'); y = W; r = random.Random(9); X = [370 + 31 * i for i in range(4)]
    for z in (196, 146): m.box((354, y, z - 4), (480, y - 2.2, z + 5), 'Pine', OAK, .6, along=0)
    for i in range(8):
        x, z = X[i % 4], (196, 146)[i // 4]; m.tube(curve([(x, y - 2, z + 1), (x, y - 6, z), (x, y - 7.4, z + 3)], 3), .5, 'Steel', (.5, .5, .48), seg=6); ony(m, y - 2.4, x + 7, z + 1.4, 14, 5.4, 'who%d' % i, -1, r.uniform(-3, 3))
        col = (YELL, (.62, .62, .58), YELL, (.50, .16, .02), YELL, (.07, .16, .30), YELL, (.62, .62, .58))[i]; t = r.uniform(-13, 13)
        m.at((x, y - 2.6, z - 13), (90 - 7, t, 0)); m.lathe([[14.6, 0], [15, .5], [13.2, 1.4], [12.8, 4], [12, 8], [9.6, 12], [5.4, 14.4], [.1, 15]], 'Plain', col, seg=28, cap=False); m.lathe([[14.4, .1], [12.6, 1], [12, 7], [6, 13.4], [.1, 14]], 'Plain', tuple(.4 * q for q in col), seg=20, cap=False); m.tube(curve([(0, -12.6, 3), (0, -11.4, 9), (0, -5.6, 14.6), (0, 0, 15.6), (0, 6, 14.6), (0, 11.4, 9), (0, 12.6, 3)], 3), 1.2, 'Plain', col, seg=7)
        m.add([(q * math.cos(a), q * math.sin(a) * (1.0 if q < 14 else 1.0), h) for q, h in ((13, 1.2), (19, .2)) for a in np.linspace(-2.35, -.79, 9)], [[k, k + 1, k + 10, k + 9] for k in range(8)], 'Plain', col, smooth=True); m.at()
        if i != 6: q = r.uniform(-4, 4); m.at((x, y - 7.4, z + 2), (0, q, 0)); red = RED if i % 3 else (.06, .10, .18); m.tube(curve([(-9.4, -8, -27), (-10, -8.6, -18), (-6.6, -8, -9), (0, 0, 1.6), (6.6, -8, -9), (10, -8.6, -18), (9.4, -8, -27)], 4), .7, 'Plain', DARK, seg=6); [(m.at((x + s * 8.6, y - 16, z - 28), (0, 90 * s, 0)), m.lathe([[3.4, -2.6], [4.6, -2], [4.8, 0], [4.2, 2.6], [2.6, 3.4], [.1, 3.6]], 'Plain', red, seg=16), m.lathe([[4.3, -3.8], [4.7, -3], [4.3, -2]], 'Plain', DARK, seg=16)) for s in (-1, 1)]; m.at()
    return m
def onwalls():
    m = Model('Mill_Walls'); fr = lambda at, yaw, w, h, k, t=0, f='Pine', e=2.0, **q: framed(m, at, yaw, w, h, k, t, f, e, mat='Mill', spot=SPOT, **q); pin = lambda x, y, z: m.ball((x, y, z), .6, 'Steel', (.6, .55, .4), seg=6, rings=5)
    fr((209, W - .1, 160), -90, 112, 74, 'safety', 0, 'Pine', 2.4, tint=(.42, .40, .36)); ony(m, W - 1.4, 176, 171.4, 34, 14.6, 'digits', -1); fr((60, W - .1, 160), -90, 44, 32, 'crew', -2, 'Wood', 2); ony(m, W - .3, 126, 158, 26, 36, 'calendar', -1, 1); pin(126, W - .5, 175)
    ony(m, W - .4, 418, 224, 44, 30, 'wear', -1, -1.5); [pin(418 + s * 20, W - .6, 236) for s in (-1, 1)]; ony(m, -W + .4, 211, 224, 96, 21, 'name', 1); m.box((162, -W, 212.6), (260, -W + .35, 235.4), 'Pine', OAK, .1)
    m.box((L - 4.4, IN[0] + 17, 219), (L - 3, IN[1] - 17, 251), 'Plain', DARK, .2); onx(m, L - 4.6, 141, 235, 54, 31, 'danger')
    # the painted blade, with its teeth
    b = Model('Mill_OldBlade'); disc(b, 29, 36, .5, 'Steel', (.42, .36, .30)); k = 40; u0, v0, u1, v1 = SPOT['art']; q = 25.6; V = [(.7, -q * math.cos(2 * math.pi * i / k), q * math.sin(2 * math.pi * i / k)) for i in range(k)]; b.add(V, [list(range(k))], 'Mill', uv=[[((u0 + u1) / 2 + (u1 - u0) / 2 * .97 * math.cos(2 * math.pi * i / k), (v0 + v1) / 2 + (v1 - v0) / 2 * .97 * math.sin(2 * math.pi * i / k)) for i in range(k)]]); b.at((.7, 0, 0), (0, 90, 0)); b.lathe([[3, 0], [2.8, .3], [.1, .3]], 'Plain', DARK, seg=16, cap=False); b.at()
    # broom, shovel, extinguisher in the corner behind the door
    y = W - 6; m.tube([(24, y - 8, 4), (12, y, 150)], 1.2, 'Pine', OAK, seg=8); m.at((24.4, y - 8.4, 0), (0, -4, 20)); m.box((-4, -17, 7), (4, 17, 12), 'Pine', GREY, .7, along=1); r = random.Random(2)
    for i in range(70): a, q = r.uniform(-3.4, 3.4), r.uniform(-16, 16); m.tube([(a, q, 8), (a * 1.3, q * 1.04 + r.uniform(-.6, .6), r.uniform(0, .8))], .3, 'Pine', (.50, .36, .20), seg=4)
    m.at((38, W - 12, 0)); m.lathe([[7, 0], [7.4, 1], [7.4, 40], [5, 45], [2.4, 47], [2.4, 50]], 'Enamel', (.40, .03, .02), seg=22); m.tube(curve([(0, 2, 50), (5, 5, 52), (10, 3, 44), (9.6, 1, 22)], 4), .9, 'Plain', RUB, seg=7); m.box((-1, -5, 50), (2, 4, 53), 'Steel', (.4, .4, .4), .4); m.at(); return m
def desk():
    """Below the window: a table with one block of drawers, and what the day began with."""
    m = Model('Mill_Desk'); y0, y1 = -168, -36; T = OAK; m.box((8, y0, 71), (76, y1, 75), 'Pine', T, .9, along=1); m.box((11, y0 + 3, 62), (73, y1 - 3, 71), 'Pine', GREY, .4, along=1); [m.box((x - 2.8, y - 2.8, 0), (x + 2.8, y + 2.8, 63), 'Pine', GREY, .6, along=2) for x, y in ((14, y1 - 6), (70, y1 - 6), (14, y0 + 6))]
    m.box((12, y0 + 3, 4), (73, y0 + 45, 62), 'Pine', GREY, .5, along=2)
    for i in range(3): z = 7 + 18.6 * i; m.box((72, y0 + 5, z), (74.6, y0 + 43, z + 17), 'Pine', T, .6, along=1); m.tube([(74.6, y0 + 18, z + 9), (77.4, y0 + 18, z + 8.4), (77.4, y0 + 30, z + 8.4), (74.6, y0 + 30, z + 9)], .6, 'Steel', (.5, .45, .35), seg=6)
    flat_(m, 46, -100, 75.3, 14, 27, 'slip', 180 + 12); m.at((24, -130, 75), (0, 0, 12)); [m.box((-14, -11, 1.0 * i), (14, 11, 1.0 * i + .9), 'Plain', (.60, .58, .50) if i % 3 else (.30, .36, .30), .1) for i in range(7)]; m.at()
    # a lamp on a bent neck, off; eight mugs, all full
    m.at((22, -52, 75)); G = (.10, .20, .17); m.lathe([[9, 0], [9.2, .8], [7, 2.4], [1.4, 3.4]], 'Enamel', G, seg=26); m.tube(curve([(0, 0, 3), (-1, 0, 20), (3, -2, 34), (13, -6, 38), (19, -8, 33)], 5), .8, 'Steel', (.5, .46, .36), seg=7); m.at((20, -60.4, 107.6), (0, 24, -20)); m.at((42, -60.6, 101), (0, 26, 0)); m.lathe([[8.6, 0], [7.6, 5], [4, 9], [2.4, 9.6], [2.4, 12]], 'Enamel', G, seg=24, cap=False); m.ball((0, 0, 4), (2.4, 2.4, 3.6), 'Plain', (.5, .5, .46), seg=12, rings=8); m.at(); r = random.Random(3)
    for i in range(8): x, y = 30 + 10.4 * (i % 2) + (i // 2) * 1.0, -160 + 10.6 * (i // 2); c = ((.62, .60, .52), (.12, .20, .30), (.40, .08, .05), (.55, .40, .10))[(i * 3) % 4]; m.at((x + 14, y, 75), (0, 0, r.uniform(0, 360))); m.lathe([[3.6, 0], [4.1, .5], [4.2, 9], [3.9, 9.2], [3.7, 8.6], [3.6, 7.6]], 'Enamel', c, seg=18, cap=False); m.lathe([[3.7, 7.7], [.1, 7.8]], 'Plain', (.035, .020, .012), seg=16, cap=False); m.tube(curve([(4, 0, 7.4), (6.8, 0, 7), (6.8, 0, 3), (4, 0, 2)], 3), .55, 'Enamel', c, seg=6)
    m.at(); return m
def boots():
    """Seven kinds of boots for eight people; one pair is worn twice."""
    for i, (t, s, h) in enumerate(((RUB, 1.05, 32), ((.10, .13, .07), 1.0, 33), ((.42, .27, .03), .98, 31), ((.045, .05, .055), 1.1, 27))):
        m = Model('Mill_Boots%d' % i); r = random.Random(i)
        for k in (-1, 1): m.at((r.uniform(-1, 1), k * 6.4 * s, 0), (0, 0, k * r.uniform(0, 3))); boot(m, s, t, h, False, 'Plain', (.16, .07, .02) if i in (0, 3) else (.05, .045, .03))
def fallen():
    """What makes the row look left and not laid out: a pair that fell over, socks pushed into two of them, melt water that froze round some."""
    m = Model('Mill_BootsDown'); s, t, h = .98, (.42, .27, .03), 31; so = (.05, .045, .03)
    m.at((-4, -7, 5.1), (90, 0, 24)); boot(m, s, t, h, False, 'Plain', so); m.at((3, 11, 5.0), (-90, 0, -38)); boot(m, s, t, h, False, 'Plain', so); m.at()
    for k, (c, e, sd) in enumerate((((.34, .33, .30), (.26, .05, .04), 1), ((.20, .22, .17), (.42, .40, .34), 4))):       # a thick sock hangs out of the shaft over its front
        q = Model('Mill_Sock%d' % k); ph = np.random.default_rng(sd).uniform(0, 6.3, 4)
        def f(u, v):
            a = 6.2832 * u; w = 1 + .10 * math.sin(3 * a + ph[0]) + .06 * math.sin(5 * a + ph[1] + 4 * v)
            if v < .35: z = -5 + 8.5 * v / .35; e_ = 1.0
            else: z = 3.5 + 1.3 * math.sin(math.pi * min(1, (v - .35) / .3)) - (15 if math.cos(a) > 0 else 5) * abs(math.cos(a)) ** .7 * (v - .35) ** 1.1; e_ = 1.0 + .5 * min(1, (v - .35) / .16)
            return (-7.7 + 5.7 * e_ * w * math.cos(a), 4.5 * e_ * w * math.sin(a), z)
        q.sheet(f, 26, 18, 'Wool', c, size=(34, 26)); [q.sheet(lambda u, v, o=o: tuple(np.multiply(np.subtract(f(u, o + .07 * v), (-7.7, 0, 0)), (1.035, 1.035, 1)) + np.array((-7.7, 0, 0))), 26, 2, 'Wool', e, size=(34, 2)) for o in (.80,)]
    p = Model('Mill_Melt'); r = random.Random(3)
    for x, y, a, b, sd in ((470, -170, 25, 19, 1), (463, -52, 27, 21, 2), (474, 46, 22, 17, 3)):
        g = [r.uniform(0, 6.3) for _ in range(4)]; n = 30; O = [(x + a * math.cos(t) * (1 + .15 * math.sin(2 * t + g[0]) + .12 * math.sin(5 * t + g[1]) + .06 * math.sin(9 * t + g[2])), y + b * math.sin(t) * (1 + .17 * math.sin(3 * t + g[3]) + .10 * math.sin(4 * t + g[1]))) for t in np.linspace(0, 6.2832, n + 1)[:-1]]
        p.add([(min(u, 494), v, .10) for u, v in O], [list(range(n))], 'Lino', (.34, .34, .31)); p.add([(min(x + (u - x) * .95, 493), y + (v - y) * .95, .2) for u, v in O], [list(range(n))], 'Glass')
def floorthings():
    m = Model('Mill_Tracks'); r = random.Random(7); z = .22          # pale, dry prints: bare feet that had walked in the dust
    for k, (y, n) in enumerate(((-120, 5), (-46, 4), (20, 3), (56, 3))):
        a, b = np.array((446., y)), np.array((478., 128. + 6 * k)); d = b - a; yaw = math.degrees(math.atan2(d[1], d[0])); u = d / np.hypot(*d); v = np.array((-u[1], u[0]))
        for i in range(int(np.hypot(*d) / 31) + 1): p = a + u * (31 * i + r.uniform(-3, 3)) + v * (8 if i % 2 else -8); x = p[0] - 26 * math.sin(math.pi * min(1, 31 * i / np.hypot(*d))); flat_(m, x, p[1], z + .02 * k + .004 * i, 10.4, 24, 'foot', yaw + r.uniform(-9, 9), i % 2 == 0)
    for i in range(9): x = 24 + 27 * i; flat_(m, x, 104 + 9 * (-1) ** i - 4 * i, .2 + .003 * i, 11, 28, 'print', -8 + r.uniform(-8, 8), i % 2 == 0)
    for x, y, w, a in ((440, 130, 130, 10), (470, 40, 110, 80), (300, 40, 150, 30)): flat_(m, x, y, .15 + .0001 * x, w, w, 'grime', a)
    s = Model('Mill_Blown'); q = np.random.default_rng(3).uniform(0, 6.3, 4)
    def f(u, v): a = 2 * v - 1; reach = 58 + 17 * math.sin(3 * a + q[0]) + 9 * math.sin(9 * a + q[1]); x = 1 + reach * u; y = 110 + a * (43 + 16 * u); return (x, y, 2.6 * (1 - u) ** 1.4 * (.4 + abs(a)) + .5 + .5 * math.sin(x * .3 + y * .13) * math.sin(y * .24) * u ** .5 - 1.7 * u ** 3 - 3 * max(0, abs(a) - .84))
    s.sheet(f, 22, 26, 'Snow', size=(80, 110))

# ---------------------------------------------------------------- the saw floor
def disc(m, r, teeth, t, mat='Steel', tint=(1, 1, 1)):
    """A saw blade across x, its middle at zero, teeth leaning one way."""
    P_ = []
    for i in range(teeth): a = 2 * math.pi * i / teeth; w = 2 * math.pi / teeth; P_ += [(q * math.cos(a + k * w), q * math.sin(a + k * w)) for q, k in ((r, 0), (r * .985, .16), (r * .945, .42), (r * .915, .72), (r * .925, .93))]
    m.extrude(P_, 0, -t, t, mat, tint)
BARK = lambda x, y, z: (.21 + .05 * math.sin(x * .7 + z) * math.sin(y * .5), .165, .125)
def bark(m, f, n, k, l):
    """Bark over f(u, v), u round and v along: furrows that run along the log, the grain with them."""
    V = [tuple(f(i / n, j / k)) for j in range(k + 1) for i in range(n + 1)]; s_ = 150; m.add(V, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(k) for i in range(n)], 'Pine', uv=[[(l * (j + b) / k / s_, 1.6 * (i + a) / n) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(k) for i in range(n)], smooth=True)
def furrow(w, v, ph): t = 17 * w + 2.2 * math.sin(9 * v + ph) + 1.1 * math.sin(23 * v + 3 * w + ph); return .035 * abs(math.sin(t)) ** .6 + .02 * math.sin(5 * w + 40 * v + ph) * math.sin(31 * v)
def log(m, a, b, r, seed, ends=True):
    """A log from a to b with ridged bark; pale ends."""
    q = np.random.default_rng(seed); ph = q.uniform(0, 6.3, 8); a, b = Vector(a), Vector(b); t = (b - a).normalized(); up = Vector((0, 0, 1)); s = t.cross(up).normalized(); up = s.cross(t); l = (b - a).length; n = 48; k = max(8, int(l / 13)); n0 = len(m.bm.faces)
    def f(u, v): w = 6.2832 * u; e = r * (1 - .10 * v) * (1 + .03 * math.sin(2 * w + ph[0] + v) + furrow(w, v * l / 330, ph[1]) + .015 * math.sin(11 * v + ph[4])); p = a + t * (l * v) + s * (e * math.cos(w)) + up * (e * math.sin(w) + 2.5 * math.sin(2.4 * v + ph[5])); return tuple(p)
    bark(m, f, n, k, l); shade(m, n0, BARK)
    if ends: [m.add([f(i / n, v) for i in range(n)], [list(range(n))], 'Pine', (1.0, .78, .55)) for v in (0, 1)]
def hall():
    m = Model('Mill_Hall'); T = (.46, .42, .38); m.sheet(lambda u, v: (L + 14 + u * (X1 - L - 14), -HW + v * 2 * HW, 0), 30, 26, 'Planks', (.60, .54, .48), size=(986, 2 * HW), smooth=False); shade(m, 0, lambda x, y, z: .8 + .4 * g2(x, y, 860, 0, 200, 200))
    op = (60, 330, 0, 380); wall(m, 0, L, L + 14, -HW - 14, HW + 14, HH + 10, [GL, (*IN, 0, 208)], 'Planks', T, along=2); wall(m, 0, X1, X1 + 14, -HW - 14, HW + 14, HH + 10, [op], 'Planks', T, along=2)
    for s in (-1, 1): wall(m, 1, min(s * HW, s * (HW + 14)), max(s * HW, s * (HW + 14)), L + 14, X1, HH + 10, [], 'Planks', T, along=2)
    m.box((L, -HW - 14, HH), (X1 + 14, HW + 14, HH + 12), 'Planks', T, 0, along=0); P_ = (.44, .37, .31)
    for x in (560, 760, 960, 1160, 1360, 1480):
        for s in (-1, 1): m.box((x - 9, s * HW, 0), (x + 9, s * (HW - 18), HH), 'Pine', P_, 1.2, along=2); m.tube([(x, s * (HW - 20), 330), (x, s * (HW - 110), 418)], 7, 'Pine', P_, seg=4)
        m.box((x - 9, -HW, 414), (x + 9, HW, 440), 'Pine', P_, 1.2, along=1); [m.box((x - 5, y - 6, 440), (x + 5, y + 6, HH), 'Pine', P_, .8, along=2) for y in (-250, 0, 250)]
    for y in (-300, -100, 100, 300): m.box((L + 14, y - 5, 440), (X1, y + 5, 458), 'Pine', P_, .8, along=0)
    for y in op[:2]: m.box((X1 - 6, y - 12 if y < 100 else y, 0), (X1 + 18, y if y < 100 else y + 12, 392), 'Pine', P_, 1, along=2)
    m.box((X1 - 6, op[0] - 12, 380), (X1 + 18, op[1] + 12, 396), 'Pine', P_, 1, along=1); m.box((X1 - 12, op[1] + 14, 4), (X1 - 6, op[1] + 88, 376), 'Planks', (.5, .46, .42), .5, along=2)       # the big door, slid aside
    m.box((X1 - 14, -40, 378), (X1 - 5, 430, 386), 'Steel', (.3, .28, .26), .5)
    return m
def saw():
    """The husk, the blade, the arbor with its pulley; the carriage with a log on it that is cut half way."""
    m = Model('Mill_Saw'); X, Y, Z = SAW; T = (.52, .42, .33)
    for y in (Y - 62, Y + 62): m.box((X - 150, y - 9, 0), (X - 12, y + 9, 20), 'Pine', T, 1.4, along=0); m.box((X - 150, y - 9, 62), (X - 12, y + 9, 82), 'Pine', T, 1.4, along=0); [m.box((x - 9, y - 8, 20), (x + 9, y + 8, 62), 'Pine', T, 1.2, along=2) for x in (X - 138, X - 24)]
    [m.box((X - 150 + 20 * i, Y - 74, 82), (X - 132 + 20 * i, Y + 74, 86), 'Pine', tuple(q * (1.1 + .12 * (i % 3)) for q in T), .6, along=1) for i in range(7)]
    m.tube([(X - 170, Y, Z), (X + 8, Y, Z)], 3.4, 'Steel', (.5, .48, .45), seg=14); [m.box((x - 7, Y - 14, 86), (x + 7, Y + 14, 102), 'Plain', (.06, .10, .085), 2) for x in (X - 128, X - 34)]; [m.tube([(x, Y + e, 86), (x, Y + e, 104)], 1.4, 'Steel', seg=6) for x in (X - 128, X - 34) for e in (-10, 10)]
    m.at((X - 160, Y, Z), (0, 90, 0)); m.lathe([[20, -12], [21, -11], [20.4, 0], [21, 11], [20, 12]], 'Plain', (.07, .068, .065), seg=32); m.at((X - 3, Y, Z), (0, 90, 0)); m.lathe([[15, -2], [15, 2]], 'Steel', (.40, .38, .36), seg=30); [m.tube([(9 * math.cos(a), 9 * math.sin(a), -2), (9 * math.cos(a), 9 * math.sin(a), -4)], 1.4, 'Steel', seg=6) for a in np.linspace(0, 6.283, 7)[:-1]]; m.at()
    b = Model('Mill_Blade'); disc(b, BR, 46, .45, 'Plain', (.40, .41, .42)); [b.sheet(lambda u, v, s=s, r0=r0, r1=r1: (s * (.47 + .02 * k), (r0 + (r1 - r0) * v) * math.cos(6.2832 * u * s), (r0 + (r1 - r0) * v) * math.sin(6.2832 * u * s)), 48, 1, 'Plain', c, size=(120, 30)) for s in (-1, 1) for k, (r0, r1, c) in enumerate(((16, 40, (.20, .14, .10)), (40, 52, (.32, .27, .22)), (66, 70, (.62, .62, .60)), (75, 77, (.40, .38, .36))))]
    # carriage
    for x in (X + 16, X + 88): m.box((x - 3, -HW + 30, 0), (x + 3, HW - 30, 7), 'Steel', (.34, .28, .24), .6); [m.box((x - 14, y - 7, -.4), (x + 14, y + 7, 2.4), 'Pine', T, .6) for y in range(-380, 400, 60)] if x < X + 20 else None
    c0, c1 = -120, 250
    for x in (X + 16, X + 88): m.box((x - 7, c0, 22), (x + 7, c1, 42), 'Pine', T, 1.2, along=1); [(m.at((x, y, 16), (0, 90, 0)), m.lathe([[9, -5], [9, 3], [11, 3.4], [11, 5]], 'Plain', IRON, seg=22), m.at()) for y in (c0 + 40, c1 - 40)]
    for y in (c0 + 24, 64, c1 - 24):       # headblocks, with a dog into the log
        m.box((X + 4, y - 10, 42), (X + 104, y + 10, 66), 'Pine', T, 1); m.box((X + 5, y - 9, 66), (X + 100, y + 9, 70), 'Plain', IRON, .6); m.box((X + 62, y - 8, 70), (X + 78, y + 8, 148), 'Plain', (.17, .05, .03), 1.4); m.add([(X + 78, y - 6, 70), (X + 98, y - 6, 70), (X + 78, y - 6, 130), (X + 78, y + 6, 70), (X + 98, y + 6, 70), (X + 78, y + 6, 130)], [[0, 1, 2], [3, 5, 4], [1, 4, 5, 2]], 'Plain', (.17, .05, .03)); m.tube([(X + 64, y, 142), (X + 46, y, 140), (X + 38, y, 126)], 1.8, 'Steel', seg=7)
    # the log: round where the saw has not been, flat where it has; what is cut off leans away
    r = 30; cx, cz = X + 30, 70 + r; yb = Y + math.sqrt(BR ** 2 - 14 ** 2) * .55; n = 30; q = np.random.default_rng(3); ph = q.uniform(0, 6.3, 4); rad = lambda a, y: r * (1 + .025 * math.sin(3 * a + ph[0] + y * .01) + furrow(a, y / 330, ph[1]))
    def full(u, v): a = 6.2832 * u; y = yb + (252 - yb) * v; return (cx + rad(a, y) * math.cos(a), y, cz + rad(a, y) * math.sin(a))
    n0 = len(m.bm.faces); bark(m, full, 60, 18, 230); shade(m, n0, BARK); [m.add([full(i / n, v) for i in range(n)], [list(range(n))], 'Pine', (1, .78, .55)) for v in (0, 1)]
    a0 = math.acos(-(cx - X - 1.2) / r + 0)       # the angle at which the kerf meets the bark
    def part(u, v): a = -a0 + 2 * a0 * u; y = -196 + (yb + 196) * v; return (cx + rad(a, y) * math.cos(a), y, cz + rad(a, y) * math.sin(a))
    n2 = 50; n0 = len(m.bm.faces); bark(m, part, n2, 18, 230); shade(m, n0, BARK); m.add([part(0, 0), part(0, 1), part(1, 1), part(1, 0)], [[0, 1, 2, 3]], 'Pine', (1.0, .80, .56), along=1); m.add([part(i / n2, 0) for i in range(n2 + 1)], [list(range(n2 + 1))], 'Pine', (1, .78, .55))
    # three rollers that take the boards away, and the last board on them
    for i in range(5): y = -110 - 62 * i; m.tube([(X - 62, y, 80), (X - 6, y, 80)], 5, 'Steel', (.4, .38, .36), seg=14); [m.box((x - 4, y - 5, 0), (x + 4, y + 5, 80), 'Pine', T, .8, along=2) for x in (X - 66, X - 3)]
    [m.box((x - 3, -375, 64), (x + 3, -80, 76), 'Pine', T, .8, along=1) for x in (X - 66, X - 3)]
    m.at((X - 32, -190, 85.4), (0, 2, 1.5)); m.box((-17, -150, 0), (17, 128, 4.4), 'Pine', (1.0, .80, .56), .4, along=1); m.at((X - 36, -240, 90.2), (0, 0, -3)); m.box((-14, -130, 0), (14, 130, 4), 'Pine', (.95, .74, .50), .4, along=1); m.at()
    [m.tube([(X + 120, Y - 60 + 14 * i, 0), (X + 118 + 6 * (i - 1), Y - 60 + 14 * i, 104)], 1.8, 'Steel', (.4, .36, .33), seg=8) for i in range(3)]; [m.ball((X + 118 + 6 * (i - 1), Y - 60 + 14 * i, 106), 3, 'Plain', RED, seg=10, rings=8) for i in range(3)]
    return m
def belts():
    """The shaft below the beams with its pulleys, and the flat belts, one still on the saw, one thrown."""
    m = Model('Mill_Belts'); X, Y, Z = SAW; sy, sz = -250, 372; m.tube([(L + 30, sy, sz), (1460, sy, sz)], 3.6, 'Steel', (.42, .40, .37), seg=12); [(m.box((x - 5, sy - 8, sz - 10), (x + 5, sy + 8, sz + 8), 'Plain', IRON, 1.4), m.box((x - 4, sy - 4, sz + 8), (x + 4, sy + 4, 416), 'Plain', IRON, .6)) for x in (560, 760, 960, 1160, 1360)]
    def pulley(x, r, w): m.at((x, sy, sz), (0, 90, 0)); m.lathe([[r, -w], [r + .8, 0], [r, w], [r - 1.6, w], [r - 1.6, -w], [r, -w]], 'Plain', (.07, .067, .064), seg=36, cap=False); m.lathe([[7, -w], [7, w]], 'Plain', IRON, seg=16); [m.tube([(6 * math.cos(a), 6 * math.sin(a), 0), ((r - 1) * math.cos(a), (r - 1) * math.sin(a), 0)], [2.6, 1.8], 'Plain', IRON, seg=6) for a in np.linspace(.3, 6.583, 7)[:-1]]; m.at()
    pulley(X - 160, 40, 13); pulley(660, 26, 10); pulley(1180, 32, 12); pulley(1290, 24, 9); B_ = (.17, .10, .055)
    d = np.array((Y - sy, Z - sz), float); l = np.hypot(*d); d /= l; n = np.array((-d[1], d[0])); r1, r2 = 41, 21.6; th = math.asin((r1 - r2) / l); P_ = []
    base = math.atan2(d[1], d[0]); P_ += [(sy + r1 * math.cos(a), sz + r1 * math.sin(a)) for a in np.linspace(base + math.pi / 2 - th, base + 1.5 * math.pi + th, 20)]
    e0, e1 = np.array(P_[-1]), np.array((Y + r2 * math.cos(base - math.pi / 2 + th), Z + r2 * math.sin(base - math.pi / 2 + th))); P_ += [tuple(e0 + (e1 - e0) * t - n * 7 * math.sin(math.pi * t)) for t in np.linspace(.1, .9, 8)]; P_ += [(Y + r2 * math.cos(a), Z + r2 * math.sin(a)) for a in np.linspace(base - math.pi / 2 + th, base + math.pi / 2 - th, 14)]; e0, e1 = np.array(P_[-1]), np.array(P_[0]); P_ += [tuple(e0 + (e1 - e0) * t - np.array((0, 9)) * math.sin(math.pi * t)) for t in np.linspace(.1, .9, 8)]
    N = len(P_); x0, x1 = X - 170, X - 151; [m.add([(x, y, z) for x in (x0, x1) for y, z in P_] + [(x, y + .5 * k, z + .5) for x in (x0, x1) for y, z in P_], [[i, (i + 1) % N, N + (i + 1) % N, N + i] for i in range(N)], 'Plain', B_, smooth=True) for k in (1,)]
    # the thrown one, hanging down from its pulley to the floor
    S_ = curve([(26, -250 - 27, 330), (0, sy - 24, sz + 14), (0, sy, sz + 33), (0, sy + 24, sz + 10), (2, sy + 34, 250), (6, sy + 30, 120), (10, sy + 44, 14), (18, sy + 74, 2.4), (30, sy + 60, 4), (30, sy + 20, 2), (10, sy - 20, 9), (4, sy - 34, 120), (8, sy - 32, 240), (26, sy - 27, 330)][1:], 5); m.add([(1180 + s * 9 + x, y, z) for x, y, z in S_ for s in (-1, 1)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(len(S_) - 1)], 'Plain', B_, smooth=True); return m
def dust():
    """Sawdust: the heap under the blade, drifts along everything, a thin skin where people walked; bare feet cross it to the open end."""
    m = Model('Mill_Sawdust'); X, Y, Z = SAW; q = np.random.default_rng(6); ph = q.uniform(0, 6.3, 8)
    def h(x, y): n = 1 + .25 * math.sin(x * .031 + ph[0]) * math.sin(y * .028 + ph[1]) + .12 * math.sin(x * .09 + y * .05 + ph[2]) + .06 * math.sin(x * .21 + ph[3]) * math.sin(y * .19); return n * (56 * g2(x, y, X - 60, Y - 4, 58, 40) + 30 * g2(x, y, X - 10, Y - 130, 40, 80) + 24 * g2(x, y, 600, -360, 80, 90) + 20 * g2(x, y, 700, 400, 120, 50) + 4.5 * g2(x, y, X - 60, 0, 230, 260)) - 1.3 + .5 * math.sin(x * .05 + ph[4]) * math.sin(y * .06 + ph[5])
    m.sheet(lambda u, v: (lambda x, y: (x, y, h(x, y) - 6 * max(0, abs(2 * v - 1) - .95) * 20))(L + 20 + 560 * u, -HW + 6 + (2 * HW - 12) * v), 64, 84, 'Snow', DUST, size=(280, 420))
    b = Model('Mill_HallPrints'); r = random.Random(4)
    for k, (P_, n) in enumerate((([(520, 138), (610, 150), (720, 170), (820, 205)], 11), ([(524, 128), (620, 120), (730, 140), (830, 180)], 11), ([(522, 146), (600, 190), (700, 250), (780, 330)], 10))):
        c = curve([(*p, 0) for p in P_], 12); n = len(c)
        for j in range(0, n - 1, 3): a, e = np.array(c[j][:2]), np.array(c[j + 1][:2]); u = (e - a) / np.hypot(*(e - a)); s = 1 if (j // 3) % 2 else -1; p = a + s * 8 * np.array((-u[1], u[0])); flat_(b, p[0], p[1], max(0, h(*p)) + .9 + .02 * k, 10.4, 24, 'foot2', math.degrees(math.atan2(u[1], u[0])) + r.uniform(-8, 8), s < 0)
def stacks():
    m = Model('Mill_Stacks'); r = random.Random(10)
    for ox, oy, n, a in ((1150, -300, 7, 4), (1370, -330, 6, -3)):         # boards on sticks
        for j in range(n):
            m.at((ox, oy, 12 + 10 * j), (0, 0, a + r.uniform(-.6, .6))); [m.box((-86 + r.uniform(-5, 5), -62 + 25 * i, 0), (88 + r.uniform(-5, 9), -40 + 25 * i, 5), 'Pine', tuple(q * r.uniform(.6, .9) for q in (1, .8, .6)), .3, seg=1, along=0) for i in range(5)]; [m.box((x - 2.5, -66, -5), (x + 2.5, 66, 0), 'Pine', GREY, 0) for x in (-70, 0, 70)]
        m.at((ox, oy, 0), (0, 0, a)); [m.box((x - 8, -64, 0), (x + 8, 64, 7), 'Pine', GREY, 1) for x in (-70, 70)]
    m.at(); d = Model('Mill_LogDeck')
    for j, row in enumerate((4, 3, 2)):
        for i in range(row): q = r.uniform(24, 29); log(d, (-160 + r.uniform(-14, 14), -78 + 54 * i + 27 * j, 26 + 47 * j), (160 + r.uniform(-20, 20), -78 + 54 * i + 27 * j + r.uniform(-4, 4), 25 + 47 * j), q, i + 7 * j)
    for i in range(9): x = -150 + 37 * i; d.ball((x + r.uniform(-9, 9), 3 + r.uniform(-30, 30), 146 + r.uniform(-4, 2)), (30, 34, 8), 'Snow', seg=10, rings=6) if i % 4 else None
def outside():
    """What the open end looks at: snow blown in over the sill, a bank, firs black before a sky that is hardly lighter."""
    m = Model('Mill_Outside'); q = np.random.default_rng(12); ph = q.uniform(0, 6.3, 8)
    def f(u, v): x = 1330 + 800 * u; y = -280 + 960 * v; inn = min(1, max(0, (x - 1330) / 190)); y = 195 + (y - 195) * (1 if x > 1516 else .28 + .02 * math.sin(x * .05)); z = -3 + 13 * inn ** 1.5 + (3 * math.sin(x * .03 + ph[0]) * math.sin(y * .04 + ph[1]) + 1.2 * math.sin(x * .1 + y * .07)) * inn + (max(0, x - 1620) / 380) ** 1.2 * (120 + 30 * math.sin(y * .012 + ph[2])); return (x, y, z)
    m.sheet(f, 40, 40, 'Snow', (.80, .87, 1), size=(800, 960)); m.add([(2150, -700, -30), (2150, 1100, -30), (2150, 1100, 900), (2150, -700, 900)], [[0, 1, 2, 3]], 'MillNight'); r = random.Random(3)
    f_ = Model('Mill_Fir'); f_.tube([(0, 0, -20), (0, 0, 420)], [10, 2], 'Pine', (.10, .08, .06), seg=6); n = 22
    for k in range(8):
        z, a = 60 + 46 * k, 120 * (1 - k / 8.6) ** .85; j = [r.uniform(.72, 1.1) for _ in range(n + 1)]; j[n] = j[0]
        for up, c, e in ((0, (.020, .030, .028), 1), (4, (.34, .42, .54), .74)): f_.sheet(lambda u, v: (lambda i, t: ((4 + a * e * j[i] * (1 if i % 2 else .62) * v) * math.cos(t), (4 + a * e * j[i] * (1 if i % 2 else .62) * v) * math.sin(t), z + 54 * (1 - v) ** 1.4 - (14 if i % 2 else 2) * v * v + up * (1 - .8 * v)))(int(round(u * n)), 2 * math.pi * u), n, 3, 'Snow' if up else 'Plain', c, size=(240, 130))
def tag():
    m = Model('Mill_Tag'); m.tube([(0, -.4, 0), (-1, -2.6, -11), (-1, 2.6, -11), (0, .4, 0)], .16, 'Wool', (.6, .55, .4), seg=4); m.box((-1.2, -5, -31), (-.9, 5, -11), 'Plain', DARK, 0); C(m, [(-1.3, -5, -31), (-1.3, 5, -31), (-1.3, 5, -11), (-1.3, -5, -11)], 'tag')
def lamps():
    """A cage lamp on its flex: zero is the bulb, the flex goes up."""
    m = Model('Mill_Lamp'); m.lathe([[27, 0], [27.4, -.6], [20, 7], [10, 13], [5, 15], [5, 21]], 'Enamel', (.10, .20, .17), seg=32, cap=False); m.lathe([[26.6, 0], [19.4, 6.4], [9.6, 12]], 'Enamel', (.80, .78, .70), seg=32, cap=False); m.ball((0, 0, 2), (5, 5, 8), 'MillSodium', seg=16, rings=12); m.tube([(0, 0, 20), (.6, 0, 80), (0, 0, 165)], .7, 'Plain', DARK, seg=6)
    for i in range(6): a = i * math.pi / 3; k, s = math.cos(a), math.sin(a); m.tube(curve([(20 * k, 20 * s, 3), (17 * k, 17 * s, -8), (7 * k, 7 * s, -14), (0, 0, -15)], 3), .3, 'Steel', seg=5)
    [m.tube([(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 6.2832, 25)[:-1]], .3, 'Steel', seg=5, closed=True) for r, z in ((18, -6), (10, -12.4))]

LAMP, FAR = (800, -30, 262), (1385, -34, 250)
def build():
    motel.chair(); rename('Motel_ChairB', 'Mill_Chair'); MODELS.pop('Motel_Chair'); shell(); panes(); stove(); chest(); logmodel(); clock(); hats(); onwalls(); desk(); boots(); floorthings(); hall(); saw(); belts(); dust(); stacks(); outside(); lamps(); tag()
    leaf('Mill_Door', 87, 203, TRIM, [(0, 1, 0, .22), (0, 1, .22, .46)], glass=.46); leaf('Mill_HallDoor', 87, 205, TRIM, [(0, 1, 0, .42)], glass=.42, room=-1)
    for n in ('Office', 'Sash', 'Glass', 'Dust', 'Frost', 'Clock', 'Hooks', 'Walls', 'Desk', 'Tracks', 'Blown', 'Hall', 'Saw', 'Belts', 'Sawdust', 'HallPrints', 'Stacks', 'Outside'): place('Mill_' + n)
    place('Mill_Door', (-6, DOOR[0] + 1.6, 1.6), 0, 'front_door'); place('Mill_HallDoor', (L + 9, IN[0] + 1.8, 1.4), -24, 'hall_door'); a = math.radians(-24); place('Mill_Tag', (L + 9 - 7.4 * math.cos(a) - 80 * math.sin(a), IN[0] + 1.8 + 80 * math.cos(a) - 7.4 * math.sin(a), 103), -24); place('Mill_Stove', (410, -166, 0), 0, 'stove'); place('Mill_Offcuts', (330, -192, 0), 4)
    place('Mill_Chest', (210, -W + 1, 0), 0, 'plan_chest'); place('Mill_Model', (252, -186, 89), 8, 'log_model'); place('Mill_OldBlade', (330, -W + 1, 168), 90, 'painted_blade'); place('Mill_Chair', (100, -126, 0), 171)
    fallen(); place('Mill_Melt')
    B_ = ((0, 475, -186, 5), (1, 478, -157, -4), (3, 475, -125, 9), ('Down', 454, -77, 8), (0, 478, -28, -7), (1, 447, -17, 14), (3, 478, 9, 3), (0, 473, 46, -11))       # one pair has gone over, one was left behind the next
    for i, (k, x, y, t) in enumerate(B_): place('Mill_Boots%s' % k, (x, y, 0), t, 'boots%d' % (i + 1))
    for n, i, k, h, s in ((0, 1, -1, 33, 1.0), (1, 6, 1, 27, 1.1)): _, x, y, t = B_[i]; a = math.radians(t); place('Mill_Sock%d' % n, (x - k * 6.4 * s * math.sin(a), y + k * 6.4 * s * math.cos(a), h * s), t)
    place('Mill_Blade', (SAW[0], SAW[1], SAW[2]), 0, 'saw_blade'); place('Mill_Lamp', LAMP, 0, 'saw_lamp'); place('Mill_Lamp', FAR, 40, 'far_lamp'); place('Mill_LogDeck', (1180, 330, 0), 3); place('Mill_LogDeck', (1760, 250, 20), 74)
    for i, (x, y) in enumerate(((1960, 60), (2030, 210), (1940, 330), (2050, 420), (2010, -60), (1930, 520))): place('Mill_Fir', (x, y, 90 - 24 * (i % 3)), 50 * i)

SOD, COLD, EMB = (1, .56, .17), (.40, .58, 1.0), (1, .34, .10)
SKY = (.0022, .0042, .0095)
GAME_LIGHTS = [light((LAMP[0], LAMP[1], LAMP[2] - 4), 230, 1500, SOD, .7, True), light((FAR[0], FAR[1], FAR[2] - 6), 26, 700, SOD, .7), light((1760, 200, 420), 420, 1500, COLD, 1.0, True, to=[1000, 60, 0], cone=34),
               light((-190, -70, 230), 90, 800, COLD, .8, True, to=[130, -60, 40], cone=34), light((170, 20, 205), 9, 420, (1, .72, .42), .1), light((330, 40, 195), 6, 360, (1, .70, .40), .1), light((372, -140, 48), 5, 260, EMB, .4), light((70, 50, 190), 5, 320, (.60, .72, 1.0), .1)]
STAGE = {'on': True, 'origin': [0, 720000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [176, 92],
         'spots': [{'at': p} for p in ([120, 20], [96, 118], [60, -4], [160, 180], [40, 84], [245, 182], [132, -40], [38, 176])],
         'shots': [{'from': [24, -148, 152], 'look': [500, 62, 152], 'fov': 68}, {'from': [262, 12, 140], 'look': [212, -215, 158], 'fov': 62}, {'from': [336, -62, 148], 'look': [80, 96, 146], 'fov': 64}, {'from': [326, -176, 152], 'look': [266, 200, 146], 'fov': 66}],
         'trees': {'seed': 43, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1344, 2414, 1344]], 'clear': []}, 'dry': [[-14, -444, -20, 1514, 444, 512]], 'sound': {'wind': .35}}
EXTRA = [((314, 120), 182, None)]
SHOTS = {'near_clock': ((215, -110, 160), (211, -220, 158), 60, .8), 'near_boots': ((372, -14, 112), (478, -48, 2), 66, .8), 'near_chest': ((190, -90, 150), (205, -200, 92), 66, .8), 'near_hats': ((400, 90, 170), (418, 220, 165), 66, .8), 'hall': ((560, -120, 170), (1000, 60, 130), 74, .5), 'near_glass': ((400, 10, 152), (900, 10, 120), 50, .5), 'near_desk': ((150, -90, 150), (30, -100, 90), 66, .8), 'near_stove': ((330, -90, 130), (410, -166, 60), 60, .8), 'near_board': ((250, 60, 150), (255, 220, 160), 62, .8), 'top': ((520, -400, 420), (1100, 60, 60), 84, 1.2)}
run(globals())
