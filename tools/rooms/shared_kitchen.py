"""Apartment 6C in Carrow: one kitchen for a whole floor. x 0 (door) to 520 (window), y -210 to 210, 270 high; centimetres.
python shared_kitchen.py look cam0,cam1   pictures into <work>/out/shared_kitchen_<picture>.jpg
Every family brought its own chair, and everybody painted a mark on a bowl. The table is a door laid over two tables. One bowl is turned over ("bowl_x"); nobody moves it."""
from stopkit import *
import lobby
from lobby import CP, onback, onfront, onside, lying, turn, stood, inside, cushion, shade, cloth, fewer, handle, fridge, crate, farm_chairs, gym_chair, folding_chair, split, steps, PRINTS
from farmhouse import oil, kettle, plate
from motel import chair as motel_chair
from day_room import chairs as home_chairs
from lobby_signs import SPOT
NAME, EVENTS = 'shared_kitchen', []
L, W, H, T = 520, 210, 270, 12
OUT = (-2400, -2400, 2400, 2400)      # six floors up: no snow near the window
DOOR, HALL, WIN = (-172, -84, 0, 206), (-192, -112, 0, 206), (-36, 84, 92, 224)
GLOWS = {'KitchenFlame': ((1.0, .64, .26), 46.0), 'KitchenEmber': ((1.0, .20, .03), 3.6)}
BUTTER, SKY, WHITE, STEEL, IRON, DARK = (1.12, .95, .60), (.20, .37, .46), (.78, .77, .72), (.62, .63, .62), (.055, .052, .05), (.022, .022, .024)
TA, TT = 74, 78.6      # the two tables; the door that lies on them

# ---------------------------------------------------------------- the room
def shell():
    m = Model('Kitchen_Shell'); r = random.Random(2)
    m.sheet(lambda u, v: (-T + (L + T) * u, -W + 2 * W * v, 0), 38, 30, 'Lino', (1.05, .74, .50), size=(L + T, 2 * W), smooth=False); shade(m, 0, lambda x, y, z: (.50 + .50 * min(1, max(0, min(x + 8, L - x, y + W, W - y)) / 40)) * (1 + .16 * math.exp(-((y + 120) / 40) ** 2)))
    P_ = [(0, 999, 'Wallcoat', BUTTER)]
    wall(m, 0, -T, 0, -W - T, W + T, H + 8, [DOOR], 'Wallcoat', bands=P_); wall(m, 0, L, L + T, -W - T, W + T, H + 8, [HALL, WIN], 'Wallcoat', bands=P_)
    for a, b in ((-W - T, -W), (W, W + T)): wall(m, 1, a, b, 0, L, H + 8, [], 'Wallcoat', bands=P_)
    m.box((-T, -W - T, H), (L + T, W + T, H + 12), 'Wallcoat', (1.12, 1.02, .82), 0)
    for s in (-1, 1): m.box((0, s * W, 0), (L, s * (W - 1.6), 13), 'Enamel', WHITE, .5, along=0); m.box((0, s * W, H - 7), (L, s * (W - 5), H + .5), 'Enamel', WHITE, 1.6)
    for x, s, hs in ((0, 1, [DOOR]), (L, -1, [HALL])):
        m.box((x, -W, H - 7), (x + 5 * s, W, H + .5), 'Enamel', WHITE, 1.6); p = -W
        for a, b in [(h[0] - 9, h[1] + 9) for h in hs] + [(W, W)]:
            if a - p > 1: m.box((x, p, 0), (x + 1.6 * s, a, 13), 'Enamel', WHITE, .5)
            p = b
        for a, b, _, d in hs:
            for y0, y1, z0, z1 in ((a - 9, a + .4, 0, d + 9), (b - .4, b + 9, 0, d + 9), (a, b, d - .4, d + 9)): m.box((x - .4 * s, y0, z0), (x + 2.2 * s, y1, z1), 'Enamel', WHITE, .7)
            for y0, y1, z0, z1 in ((a - .2, a + 1.4, 0, d), (b - 1.4, b + .2, 0, d), (a, b, d - 1.4, d + .2)): m.box((x + .3 * s, y0, z0), (x - T * s, y1, z1), 'Enamel', tuple(.8 * c for c in WHITE), .2)
    # white tiles over the counter; the hall behind the door, the dark passage behind the curtain
    m.box((112, W - 1.1, 90), (404, W, 146), 'Tile', (1.05, 1.02, .92), .3, shift=(0, .1))
    for x0, x1, y0, y1 in ((-T - 150, -T, DOOR[0] - 60, DOOR[1] + 60), (L + T, L + T + 170, HALL[0] - 16, HALL[1] + 60)):
        C = (.55, .50, .40); m.box((x0, y0, -8), (x1, y1, -.2), 'Lino', (.6, .45, .34), 0); m.box((x0, y0 - 10, -8), (x1, y0, 250), 'Wallcoat', C, 0); m.box((x0, y1, -8), (x1, y1 + 10, 250), 'Wallcoat', C, 0); m.box((x0, y0 - 10, 240), (x1, y1 + 10, 250), 'Wallcoat', C, 0); e = x0 if x0 < 0 else x1; m.box((e - 5, y0 - 10, -8), (e + 5, y1 + 10, 250), 'Wallcoat', C, 0)
    # a dead lamp, an alarm, switches, a pipe in the corner boxed in
    m.at((262, -10, H)); m.lathe([[17, -1], [17, -5], [15, -8], [.1, -9.4]], 'Enamel', (.62, .62, .58), seg=30, cap=False); m.at((150, 60, H)); m.lathe([[6.5, 0], [6.5, -2.6], [5, -3.6], [.1, -3.6]], 'Plain', WHITE, seg=20, cap=False); m.at()
    m.box((.1, -70, 112), (1, -62, 124), 'Plain', WHITE, .3); m.box((.8, -67, 116), (2, -65, 120), 'Plain', WHITE, .2); m.box((L - 24, W - 24, 0), (L, W, H), 'Wallcoat', BUTTER, .5)

def door():
    """The door of an apartment, flat steel, a peephole and a number. Zero: hinge, floor; it reaches to +y, the outside is -x."""
    m = Model('Kitchen_Door'); G = (.115, .20, .23); m.box((-2.2, 0, .8), (2.2, 84.6, 203), 'Enamel', G, .5)
    onback(m, -2.3, 42, 158, 13, 6.2, 'aptdoor'); m.at((-2.2, 42, 148), (0, -90, 0)); m.lathe([[1.6, 0], [1.6, .4], [.8, .5]], 'Steel', (.62, .46, .22), seg=14); m.at()
    for s in (-1, 1): m.at((s * 2.2, 76, 100), (0, 90 * s, 0)); m.lathe([[3.4, 0], [3.4, .5], [1.4, .8], [1.2, 3], [2.8, 4.4], [2.9, 6], [2.2, 7], [.1, 7.2]], 'Steel', (.62, .46, .22), seg=20); m.at((s * 2.2, 76, 118), (0, 90 * s, 0)); m.lathe([[2.8, 0], [2.6, 1], [.1, 1.2]], 'Steel', (.62, .46, .22), seg=18); m.at()
    for z in (26, 104, 182): m.tube([(2.4, -.2, z - 5), (2.4, -.2, z + 5)], .9, 'Steel', STEEL, seg=7)
    m.tube([(3, 70, 140), (4, 76, 139), (3, 82, 140)], .3, 'Steel', STEEL, seg=5); shade(m, 0, lambda x, y, z: 1 - .3 * math.exp(-(((y - 74) / 11) ** 2 + ((z - 104) / 22) ** 2)) - .25 * max(0, 1 - z / 22))
    c = Model('Kitchen_Curtain'); a, b = HALL[0] - 6, HALL[1] + 6; x = L - 6; c.tube([(x, a, 199), (x, b, 199)], 1.1, 'Steel', (.5, .5, .48), seg=8); t = (.30, .10, .085)       # a blanket for a door, pulled half open
    f = lambda u, v: (x + (3.6 * math.sin(u * 31 + .7 * math.sin(3 * v)) + 1.4 * math.sin(u * 67 + 2)) * (.72 + .3 * v), a + 2 + (36 + 9 * v * v) * u + 1.5 * math.sin(6 * v + 4 * u), 198 - 190 * v + 2 * math.sin(u * 15) * (v > .9)); cloth(c, f, 56, 22, 'Wool', t, (110, 190), .35); [c.tube([(x + 1.6 * math.cos(q), f(u, 0)[1], 199 + 1.8 * math.sin(q)) for q in np.linspace(0, 6.2832, 11)[:-1]], .25, 'Steel', STEEL, seg=4, closed=True) for u in np.linspace(.03, .97, 7)]

def window():
    """A cheap new window in the old hole: white plastic, two sashes. For the pipe one pane had to go; a baking sheet stands in for it."""
    m, g, f = Model('Kitchen_Window'), Model('Kitchen_Glass'), Model('Kitchen_Frost'); a, b, c, d = WIN; V = (.80, .81, .80); mid = 158
    m.box((-0 + L - 5, a - 10, c - 4), (L + T, b + 10, c), 'Enamel', WHITE, .8)
    for y0, y1, z0, z1 in ((a - 9, a + .3, c, d + 9), (b - .3, b + 9, c, d + 9), (a, b, d - .3, d + 9)): m.box((L - 2.2, y0, z0), (L + .4, y1, z1), 'Enamel', WHITE, .7)
    for x, z0, z1 in ((L + 5, c, mid + 3), (L + 8.6, mid - 3, d)):
        for y0, y1, e0, e1 in ((a, a + 6, z0, z1), (b - 6, b, z0, z1), (a, b, z0, z0 + 6), (a, b, z1 - 6, z1)): m.box((x - 1.7, y0, e0), (x + 1.7, y1, e1), 'Plain', V, .4)
        y1 = b - 6 if z0 < mid - 10 else 22; g.box((x - .2, a + 5, z0 + 5), (x + .2, y1 + 1, z1 - 5), 'Glass', bevel=0); f.card([(x - .5, a + 6, z0 + 6), (x - .5, y1, z0 + 6), (x - .5, y1, z1 - 6), (x - .5, a + 6, z1 - 6)], 'Frost')
    m.box((L + 6.4, 20, mid + 1), (L + 8, b - 5, d - 5), 'Steel', (.42, .40, .37), .3); [m.ball((L + 6.3, y, z), .6, 'Steel', STEEL, seg=6, rings=4) for y in (24, 50, 75) for z in (mid + 6, d - 9)]; m.box((L + 6, 18.6, mid + 1), (L + 9, 23, d - 5), 'Plain', (.32, .33, .34), .2)
    m.box((L + 2.6, 18, mid - 1), (L + 7, 30, mid + 5), 'Plain', V, .5)
    s = Model('Kitchen_Outside'); s.sheet(lambda u, v: (L + 9 + 11 * v, a + (b - a) * u, c - 4 + (9 + 4 * math.sin(5 * u)) * min(1, 9 * u, 9 * (1 - u)) * (1 - .7 * v)), 18, 4, 'Snow', (.6, .66, .74), size=(120, 11))       # the fire escape
    for z in (108, 150): s.tube([(L + 95, -170, z), (L + 95, 230, z)], 1.6, 'Plain', DARK, seg=7); s.sheet(lambda u, v, z=z: (L + 95 + 3.2 * (v - .5), -170 + 400 * u, z + 1.4 + 2.6 * math.sin(math.pi * v)), 20, 4, 'Snow', (.30, .36, .46), size=(400, 5))
    [s.tube([(L + 95, -170 + 25 * i, 50), (L + 95, -170 + 25 * i, 150)], .9, 'Plain', DARK, seg=5) for i in range(17)]; s.sheet(lambda u, v: (L + T + 90 * u, -170 + 400 * v, 56 + 5 * math.sin(3 * u + 4 * v)), 8, 16, 'Snow', (.22, .28, .38), size=(90, 400))

def across():
    """The house on the other side of the street. Nobody has cleared its ledges; every window is dark."""
    m = Model('Kitchen_Across'); x = L + 1050; m.box((x, -1300, -1500), (x + 40, 1500, 760), 'Brick', (.30, .20, .18), 0, scale=3); m.box((x - 26, -1300, 740), (x + 60, 1500, 775), 'Concrete', (.5, .5, .5), 2)
    for i in range(12):
        for j in range(5):
            y, z = -1180 + 230 * i, -560 + 270 * j; m.box((x - 2, y, z), (x + 1, y + 104, z + 158), 'Plain', (.012, .015, .022), 0); m.box((x - 5, y + 49, z), (x - 1, y + 55, z + 158), 'Plain', (.30, .30, .30), 0); m.box((x - 5, y, z + 76), (x - 1, y + 104, z + 82), 'Plain', (.30, .30, .30), 0); m.box((x - 16, y - 10, z - 12), (x + 1, y + 114, z), 'Concrete', (.6, .6, .58), 0); m.sheet(lambda u, v: (x - 17 + 18 * v, y - 10 + 124 * u, z + (9 + 3 * math.sin(5 * u + i + j)) * min(1, 8 * u, 8 * (1 - u)) * v), 8, 2, 'Snow', (.6, .68, .8), size=(124, 18))

# ---------------------------------------------------------------- along the walls
def counter():
    """Blue cupboards from the nineties, painted by hand; a sink without water; a range without gas that carries the big pots."""
    m = Model('Kitchen_Counter'); r = random.Random(4); F = W - 60; B = lambda a, b, c=SKY, bv=.5, mat='Enamel', **k: m.box(a, b, mat, c, bv, **k)
    for x0, x1 in ((116, 306),):
        B((x0, F + 5, 0), (x1, W, 9), DARK, .2, 'Plain'); B((x0, F + 1, 9), (x1, W, 87), tuple(.8 * c for c in SKY), .3); B((x0 - 1, F - 3, 87), (x1 + 1, W, 91), (.80, .64, .47), .8, 'Pine', along=0)
    for i in range(4):
        a = 117 + 47.2 * i; b = a + 46; B((a, F - 1, 11), (b, F + 1.4, 69)); B((a + 6, F - 1.7, 17), (b - 6, F - .6, 63), tuple(1.12 * c for c in SKY), .6); B((a, F - 1, 71), (b, F + 1.4, 85)); x = b - 5 if i % 2 == 0 else a + 5
        for p in ((x, 60), ((a + b) / 2, 78)): m.at((p[0], F - 1, p[1]), (90, 0, 0)); m.lathe([[.8, 0], [.7, 1.2], [1.6, 2.2], [1.4, 3.2], [.1, 3.5]], 'Plain', WHITE, seg=12); m.at()
    sx = 212; B((sx - 30, F + 8, 90.8), (sx + 30, W - 8, 91.7), STEEL, .3, 'Steel'); B((sx - 26, F + 11, 91.72), (sx + 26, W - 17, 91.8), (.05, .055, .06), 0, 'Plain')      # the sink, full of what stands in it
    m.tube(curve([(sx, W - 12, 91), (sx, W - 12, 112), (sx, W - 20, 121), (sx, W - 32, 117), (sx, W - 34, 110)], 5), 1.2, 'Steel', STEEL, seg=9); m.box((sx - 9, W - 14, 91), (sx + 9, W - 9, 93.4), 'Steel', STEEL, .8); m.tube([(sx + 1, W - 12, 97), (sx + 8, W - 13, 101)], .8, 'Steel', STEEL, seg=7)
    m.at((sx + 2, F + 26, 90)); m.lathe([[17, 0], [18, .8], [20, 14], [21, 14.4], [20.4, 15], [17.6, 1.6], [.1, 1.4]], 'Plain', (.42, .10, .08), seg=30, cap=False); m.lathe([[19, 9.4], [.1, 9.4]], 'Glass', seg=24, cap=False); m.lathe([[18.8, 9], [.1, 9]], 'Plain', (.08, .10, .10), seg=24, cap=False); m.at()
    # the range
    x0, x1 = 308, 382; E = (.76, .75, .70); B((x0, F + 2, 6), (x1, W - 2, 88), E, .8); B((x0 + 2, F + 6, 0), (x1 - 2, W - 4, 7), DARK, .2, 'Plain'); B((x0 + 1, F - 1.4, 24), (x1 - 1, F + 2.4, 74), E, 1.0); B((x0 + 12, F - 2, 36), (x1 - 12, F - 1, 60), (.02, .02, .022), .3, 'Plain'); B((x0 + 1, F - 1.4, 8), (x1 - 1, F + 2.4, 22), E, 1.0); m.tube(curve([(x0 + 8, F - 1, 69), (x0 + 9, F - 5, 69), (x1 - 9, F - 5, 69), (x1 - 8, F - 1, 69)], 3), 1.1, 'Steel', STEEL, seg=8)
    B((x0, F - 1, 76), (x1, F + 3, 88), E, .8); [(m.at((x0 + 10 + 13.5 * i, F - 1, 82), (90, 0, 0)), m.lathe([[2.4, 0], [2.4, .6], [1.9, .8], [1.7, 2.6], [.1, 2.8]], 'Plain', DARK, seg=16), m.at()) for i in range(5)]; B((x0, W - 6, 88), (x1, W, 104), E, .8); B((x0 + 1, F + 4, 88), (x1 - 1, W - 6, 89), (.07, .07, .072), .2)
    for x in (x0 + 19, x1 - 19):
        for y in (F + 17, W - 20): m.at((x, y, 89)); m.lathe([[4, 0], [4, 1.2], [.1, 1.4]], 'Plain', DARK, seg=14); [m.tube([(4 * math.cos(q), 4 * math.sin(q), 2.4), (13 * math.cos(q), 13 * math.sin(q), 2.4), (13 * math.cos(q), 13 * math.sin(q), 0)], .7, 'Plain', DARK, seg=5) for q in np.arange(4) * 1.571 + .785]; m.at()
    # open shelves above; one long, bowed under cans
    for z, dd in ((166, 26), (204, 24)):
        m.sheet(lambda u, v, z=z, dd=dd: (120 + 280 * u, W - dd * v, z - 2.2 * math.sin(math.pi * u)), 20, 1, 'Pine', (.80, .64, .47), size=(280, dd)); m.sheet(lambda u, v, z=z, dd=dd: (120 + 280 * u, W - dd * v, z - 2.6 - 2.2 * math.sin(math.pi * u)), 20, 1, 'Pine', (.5, .4, .3), size=(280, dd)); m.sheet(lambda u, v, z=z, dd=dd: (120 + 280 * u, W - dd, z - 2.6 * v - 2.2 * math.sin(math.pi * u)), 20, 1, 'Pine', (.80, .64, .47), size=(280, 3)); [m.box((e, W - dd, z - 2.6), (e + .3, W, z), 'Pine', (.7, .56, .4), 0) for e in (119.8, 399.8)]
        [m.extrude([(W, z - 3.6), (W - dd + 3, z - 3.6), (W - dd + 3, z - 5.4), (W - 2.4, z - 20), (W, z - 20)], 0, x - .5, x + .5, 'Steel', (.10, .10, .10)) for x in (138, 260, 382)]
    sag = lambda x, z: z - 2.2 * math.sin(math.pi * (x - 120) / 280); C = ((.50, .10, .07), (.10, .26, .16), (.60, .46, .14), (.12, .20, .36), (.60, .58, .52), (.45, .22, .08))
    x = 126
    while x < 394:       # cans below, jars of dry things above
        if r.random() < .82:
            q = r.choice((3.7, 3.7, 4.2, 5.2)); hh = q * r.choice((2.7, 3.0)); c = r.choice(C)
            for k in range(1 + (r.random() < .35)): m.at((x + q, W - 12 + r.uniform(-3, 3), sag(x, 166) + k * (hh + .3))); m.lathe([[q - .2, 0], [q, .3], [q, .9], [q - .15, 1.1]], 'Steel', STEEL, seg=16, cap=False); m.lathe([[q - .1, 1], [q - .1, hh - 1]], 'Plain', tuple(e * r.uniform(.8, 1.1) for e in c), seg=16, cap=False); m.lathe([[q - .06, hh * .34], [q - .06, hh * .66]], 'Plain', (.66, .62, .52), seg=16, cap=False); m.lathe([[q - .1, hh - 1], [q, hh - .8], [q, hh], [q - .5, hh], [q - .6, hh - .4], [.1, hh - .4]], 'Steel', STEEL, seg=16, cap=False)
            m.at(); x += 2 * q + r.uniform(.4, 3)
        else: x += r.uniform(8, 22)
    x = 130
    for c, fill_ in (((.50, .36, .17), .8), ((.62, .60, .50), .5), ((.30, .09, .05), .7), ((.42, .34, .20), .25), (None, 0), ((.62, .50, .26), .9), ((.20, .16, .10), .4), (None, 0), ((.60, .58, .48), .65), ((.35, .20, .09), .3), ((.5, .4, .2), .55)):
        q, hh = r.choice(((5.2, 17), (4.4, 13), (5.8, 21))); m.at((x + q, W - 12 + r.uniform(-2, 2), sag(x, 204))); m.lathe([[q - .4, 0], [q, .8], [q, hh - 3], [q - 1.2, hh - 1.2], [q - 1.2, hh]], 'Glass', seg=18, cap=False); m.lathe([[q - .9, hh - .6], [q - .8, hh + 1], [.1, hh + 1.2]], 'Steel', (.62, .50, .30), seg=18, cap=False); c and m.lathe([[q - .5, .4], [q - .5, (hh - 3) * fill_], [.1, (hh - 3) * fill_ + .8]], 'Plain', c, seg=16, cap=False); x += 2 * q + r.uniform(3, 17)
    m.at(); shade(m, 0, lambda x, y, z: (1 if z > 24 else .72 + .28 * z / 24))
def pot(m, r_, h, t, mat='Enamel', lid=True, fill_=None, seg=34):
    m.lathe([[r_ - .8, 0], [r_, .8], [r_, h - .8], [r_ + .7, h], [r_ + .1, h + .3], [r_ - .6, h - .6], [r_ - .6, 1.2], [.1, 1]], mat, t, seg=seg, cap=False)
    for s in (-1, 1): m.tube(curve([(0, s * r_, h * .78), (3.6, s * (r_ + 2.6), h * .79), (0, s * (r_ + 3.8), h * .79), (-3.6, s * (r_ + 2.6), h * .79), (0, s * r_, h * .78)], 3), .65, mat, t, seg=6)
    if lid: m.lathe([[r_ + .6, h + .3], [r_ + .4, h + 1.2], [r_ * .7, h + 2.8], [2, h + 3.6]], mat, t, seg=seg, cap=False); m.lathe([[1, h + 3.4], [.9, h + 4.6], [2.1, h + 5.4], [1.9, h + 6.6], [.1, h + 7]], 'Plain', DARK, seg=14, cap=False)
    if fill_: m.lathe([[r_ - .7, h * .8], [.1, h * .8]], 'Plain', fill_, seg=seg, cap=False)
def pots():
    m = Model('Kitchen_PotA'); pot(m, 19, 26, (.12, .20, .34)); m = Model('Kitchen_PotB'); pot(m, 22, 30, (.60, .60, .60), 'Steel'); m = Model('Kitchen_PotC'); pot(m, 15, 17, (.44, .08, .055), lid=False, fill_=(.24, .10, .035)); m.tube([(4, -3, 11), (11, -8, 20), (19, -14, 31)], .5, 'Steel', STEEL, seg=7); r = random.Random(3); [m.ball((r.uniform(-9, 9), r.uniform(-9, 9), 13.7), (r.uniform(.8, 1.8), r.uniform(.8, 1.8), .5), 'Plain', c, seg=7, rings=5) for c in ((.55, .24, .05), (.55, .42, .18), (.14, .22, .06)) for _ in range(9)]
    m = Model('Kitchen_Kettle'); kettle(m, (.48, .47, .42), 'Enamel')
def stove():
    """Somebody could weld: a tank from a water heater on legs, a plate on top, a door cut into its end. Zero: under its middle; the fire looks to -x."""
    m = Model('Kitchen_Stove'); I = IRON; r = random.Random(7); P_ = 'Plain'
    for i in range(5):
        for j in range(3): m.box((-62 + 24.6 * i, -36 + 24.4 * j, 0), (-38 + 24.6 * i, -12 + 24.4 * j, 4 + r.uniform(-.3, .3)), 'Concrete', (lambda g: (g, .96 * g, .9 * g))(r.uniform(.8, 1.3)), .8)       # paving stones from the street
    for x in (-28, 28):
        for s in (-1, 1): m.box((x - 2, s * 21 - .4, 4), (x + 2, s * 21 + .4, 42), P_, I, .2); m.box((x - 2, s * 17, 4), (x + 2, s * 21, 4.8), P_, I, .2)
        m.box((x - 2, -21, 29), (x + 2, 21, 30), P_, I, .2)
    m.M = turn(0, 0, 52, 0, 90, 0); m.lathe([[8, -42], [17, -40.6], [21.6, -37], [22.4, -33], [22.4, 33], [21.6, 37], [17, 40.6], [8, 42]], P_, (.075, .066, .060), seg=40); [m.lathe([[22.5, z], [22.9, z + .6], [22.5, z + 1.2]], P_, I, seg=40, cap=False) for z in (-33.4, 32)]; m.at()
    m.box((-33, -20, 73.4), (31, 20, 75), P_, (.085, .070, .060), .3); [m.box((x - .5, -17, 66), (x + .5, 17, 73.6), P_, I, .1) for x in (-30, 28)]
    # the door: a round plate on two hinges, five slots with the fire behind them
    m.M = turn(-42.6, 0, 50, 0, -90, 0); m.lathe([[16, 0], [16, 1.6], [15.4, 2]], P_, (.06, .054, .05), seg=36); m.at()
    for i in range(5): y = -9.6 + 4.8 * i; hh = (4.4, 6.4, 7, 6.4, 4.4)[i]; m.box((-44.72, y - 1.1, 50 - hh), (-44.5, y + 1.1, 50 + hh), 'KitchenEmber', bevel=0); m.tube([(-44.8, y - 1.3, 50 - hh - .3), (-44.8, y + 1.3, 50 - hh - .3), (-44.8, y + 1.3, 50 + hh + .3), (-44.8, y - 1.3, 50 + hh + .3)], .3, P_, I, seg=5, closed=True)
    for z in (42, 58): m.tube([(-44, 16.6, z - 2.6), (-44, 16.6, z + 2.6)], 1.1, P_, I, seg=8); m.box((-44.6, 6, z - 1.2), (-43.6, 17, z + 1.2), P_, I, .2) if z == 58 else None
    m.tube(curve([(-44, -13.4, 50), (-48, -14, 50.4), (-50, -14, 48), (-49, -14, 42)], 3), .7, 'Steel', STEEL, seg=7); m.box((-46, -7, 31), (-41, 7, 35), P_, I, .3); m.box((-52, -13, 4), (-42, 13, 5), 'Steel', (.3, .28, .26), .2); m.box((-46.4, -5, 32), (-45.9, 5, 34), 'KitchenEmber', bevel=0)
    x, zt = 22, 204; pp = (.10, .095, .09); m.tube([(x, 0, 74.6), (x, 0, 77)], 8.8, P_, I, seg=22)
    m.tube([(x, 0, 74)] + curve([(x, 0, 180), (x, -1.4, 194), (x, -8, 202), (x, -20, zt)], 4) + curve([(x, -51, zt + 2), (x + 2, -65, zt + 3), (x + 9, -73, zt + 3), (x + 22, -75, zt + 3)], 4) + [(x + 58, -75, zt + 4)], 7.4, 'Steel', pp, seg=20); [m.tube([(x, 0, z), (x, 0, z + 2)], 7.9, 'Steel', (.20, .13, .09), seg=20) for z in (116, 160)]; m.tube([(x, -36, zt + 1), (x, -38, zt + 1)], 7.9, 'Steel', (.20, .13, .09), seg=20)
    m.tube([(x, -30, zt + 8), (x, -30, H - .2)], .25, 'Steel', STEEL, seg=5); m.tube([(x - 7.7, -30, zt + 1), (x, -30, zt - 7), (x + 7.7, -30, zt + 1), (x, -30, zt + 9)], .4, 'Steel', STEEL, seg=5, closed=True); m.M = turn(x + 51.6, -75, zt + 4, 0, 90, 0); m.lathe([[7.6, 0], [12, .3], [12, .9], [7.6, 1.2]], 'Steel', (.5, .48, .45), seg=26, cap=False); m.at()
    shade(m, 0, lambda x, y, z: (1.25, 1.02, .86) if 68 < z < 120 else 1)
    w = Model('Kitchen_FireWood'); r = random.Random(9)
    for j in range(3):
        for i in range(4 - j): split(w, (r.uniform(-2, 2), -17 + 11.4 * i + 5.6 * j, 6 + 9 * j), (90 * r.randrange(4) + r.uniform(-12, 12), 0, r.uniform(-4, 4)), r.uniform(33, 39), r.uniform(6.6, 8), i + 7 * j)
    for i in range(4): w.at((-14 + 7 * i, 24, 0), (-14, r.uniform(-3, 3), 0)); w.box((-2, -1.2, 0), (2, 1.2, 46 + 5 * i), 'Pine', ((.42, .13, .09), (.70, .55, .40), (.24, .32, .36), (.72, .60, .45))[i], .4, along=2); w.at()       # painted legs and slats: it was furniture
    t = Model('Kitchen_Tin'); t.box((394, W - 2.4, 6), (494, W - 1.4, 150), 'Steel', (.40, .37, .33), .2); [t.ball((x, W - 2.6, z), .7, 'Steel', STEEL, seg=6, rings=4) for x in (400, 444, 488) for z in (12, 78, 144)]
def jug(k):
    """A gallon of water, tape with the day it was filled. The label looks to +x."""
    m = Model('Kitchen_Jug%d' % k); c = (.62, .68, .70); sq = lambda a, q, e=.45: (q * math.copysign(abs(math.cos(a)) ** e, math.cos(a)), q * math.copysign(abs(math.sin(a)) ** e, math.sin(a))); R_ = [(6.6, 0), (7.4, .8), (7.4, 14), (7.2, 17), (5.4, 21), (2.6, 24), (2.2, 25.4), (2.2, 26)]
    m.sheet(lambda u, v: (lambda q: (*sq(6.2832 * u, q[0], .45 if q[1] < 18 else .7), q[1]))(R_[int(round(v * 7))]), 28, 7, 'Plain', c, size=(60, 30)); m.sheet(lambda u, v: (*sq(6.2832 * u, 6.6 * (1 - v)), 0), 16, 1, 'Plain', c); m.lathe([[2.5, 25.2], [2.5, 27.4], [.1, 27.6]], 'Plain', ((.10, .22, .50), (.50, .08, .06), (.10, .30, .16), (.10, .22, .50))[k], seg=14, cap=False)
    m.tube(curve([(-2.4, 0, 23.6), (-6.4, 0, 22), (-8.4, 0, 17), (-7, 0, 12.6)], 4), 1.1, 'Plain', c, seg=8); m.box((7.3, -5, 8.4), (7.5, 5, 11.2), 'Plain', (.6, .56, .44), 0); onfront(m, 7.56, 0, 9.8, 10, 2.6, 'date%d' % (0, 2, 5, 6)[k])
def left():
    """What stands on the left: water on half a door on crates."""
    m = Model('Kitchen_WaterShelf'); m.box((330, -W + 2, 28.2), (478, -W + 40, 32), 'Enamel', (.44, .42, .36), .5); m.box((336, -W + 34, 31.9), (344, -W + 38, 32.2), 'Steel', STEEL, .1); m.box((470, -W + 8, 28.6), (478.6, -W + 14, 31.6), 'Steel', (.62, .46, .22), .1)
    b = Model('Kitchen_Bucket'); b.lathe([[13, 0], [13.4, .6], [15, 34], [15.6, 34.4], [15.6, 36], [14.6, 36.4], [12.8, 1.2], [.1, 1]], 'Plain', (.66, .66, .62), seg=30, cap=False); b.lathe([[14.4, 29], [.1, 29]], 'Glass', seg=24, cap=False); b.lathe([[14.2, 28.6], [.1, 28.6]], 'Plain', (.06, .075, .08), seg=24, cap=False); b.tube(curve([(0, -15.4, 32), (5, -14, 24), (13, -8, 18.4), (15.6, 0, 17), (13, 8, 18.4), (5, 14, 24), (0, 15.4, 32)], 4), .3, 'Steel', STEEL, seg=5); onfront(b, 14.6, 0, 22, 14, 3.5, 'date7')

# ---------------------------------------------------------------- the table
def tables():
    m = Model('Kitchen_TableA'); t = (1.2, .95, .72)      # an old kitchen table with a drawer, 80 x 92
    for i in range(4): m.box((-40 + 20 * i + .1, -46, TA - 3), (-20 + 20 * i - .1, 46, TA), 'Pine', tuple(c * (.62, .56, .60, .66)[i] for c in t), .5, along=1)
    for s in (-1, 1): m.box((s * 34 - 1.2, -40, TA - 13), (s * 34 + 1.2, 40, TA - 3), 'Pine', (.42, .46, .38), .4, along=1); m.box((-34, s * 40 - 1.2, TA - 13), (34, s * 40 + 1.2, TA - 3), 'Pine', (.42, .46, .38), .4, along=0); [m.tube([(s * 34, y, TA - 3), (s * 34, y, TA - 14), (s * 35, y * 1.02, 0)], [4.6, 4.4, 2.4], 'Pine', (.42, .46, .38), seg=4) for y in (-39, 39)]
    m = Model('Kitchen_TableB'); m.box((-41, -44, TA - 2.8), (41, 44, TA), 'Enamel', (.60, .20, .13), 1.0, seg=2); m.box((-41.6, -44.6, TA - 2.4), (41.6, 44.6, TA - .4), 'Steel', STEEL, .8)      # red plastic and chrome
    for sx in (-1, 1):
        for s in (-1, 1): m.tube([(sx * 34, s * 37, TA - 3), (sx * 36, s * 39, 30), (sx * 38, s * 41, 2.4)], 1.7, 'Steel', STEEL, seg=9); m.tube([(sx * 38, s * 41, 0), (sx * 38, s * 41, 2.6)], 2.1, 'Plain', DARK, seg=9)
        m.box((sx * 34 - .6, -36, TA - 8), (sx * 34 + .6, 36, TA - 2.8), 'Steel', STEEL, .2)
    b = Model('Kitchen_Crumbs'); r = random.Random(5)       # bread on a board, a knife, salt
    b.box((-19, -11, 0), (19, 11, 1.8), 'Pine', (.72, .55, .38), .7, along=0); f = lambda u, v: (lambda a, q: (-15 + 19 * v, 7.0 * q * math.cos(a) * (1 + .06 * math.sin(3 * v + a)), 1.8 + max(0, 5.4 * q * (math.sin(a) + .75)) * (1 + .05 * math.sin(9 * v + 3 * a))))(6.2832 * u, min(1, (9 * v + .05)) ** .5); b.sheet(f, 26, 14, 'Plain', (.30, .145, .05), size=(40, 19)); b.add([f(i / 26, 1) for i in range(26)], [list(range(26))], 'Plain', (.62, .50, .32))
    b.strip([(6, 13, 2.2, 1.4, .12), (24, 15, 2.2, 1.3, .12), (27, 15.4, 2.2, .6, .1)], 'Steel', STEEL); b.box((-7, 11.8, 1.5), (6, 14.2, 3), 'Pine', (.22, .12, .07), .6); [b.ball((r.gauss(9, 8), r.gauss(0, 7), 1.9 if abs(0) < 1 else .1), r.uniform(.15, .4), 'Plain', (.60, .46, .28), seg=5, rings=4) for _ in range(40)]
def bowl(k, c, r_=7.6, h=6.4):
    """Mark k is painted on both sides."""
    m = Model('Kitchen_Bowl%d' % k); pr = [(.01, .4), (3.1, .4), (3.1, .4), (3.25, .05), (3.45, 0), (3.7, .12), (3.8, .5), (3.8, .5), (5.6, 2.4), (7.0, 4.4), (r_, h), (r_ - .4, h + .1), (6.5, 4.4), (5.2, 2.9), (.1, 2.1)]; m.lathe(pr, 'Plain', c, seg=32, cap=False); m.lathe([[r_ - .15, h - .5], [r_ + .04, h - .06], [r_ - .3, h + .16]], 'Plain', tuple(q * .5 for q in c), seg=32, cap=False)
    if k != 10: m.lathe([[6.45, 4.3], [.1, 4.3]], 'Plain', (.26, .115, .04), seg=26, cap=False); q = random.Random(k); [m.ball((q.uniform(-4, 4), q.uniform(-4, 4), 4.35), (q.uniform(.5, 1.1), q.uniform(.5, 1.1), .3), 'Plain', e, seg=6, rings=4) for e in ((.55, .24, .05), (.55, .42, .18), (.14, .22, .06)) for _ in range(3)]
    n = 6; u0, v0, u1, v1 = SPOT['mark%d' % k]
    for a0 in (0, math.pi): P_ = lambda i, z, a0=a0: (lambda a, q: (q * math.cos(a), q * math.sin(a), z))(a0 + (i / n - .5) * .86, float(np.interp(z, (2.4, 4.4, 6.4), (5.6, 7.0, r_))) + .05); V = [P_(i, z) for i in range(n + 1) for z in (2.0, 3.4, 4.6, 6.0)]; m.add(V, [[4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j] for i in range(n) for j in range(3)], 'Carrow', uv=[[(u1 + (u0 - u1) * p / n, v0 + (v1 - v0) * w / 3) for p, w in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))] for i in range(n) for j in range(3)], smooth=True)
def smalls():
    m = Model('Kitchen_Spoon'); m.strip(curve([(-9.5, 0, .5, .8, .12), (-3, 0, .8, .4, .14), (4, 0, .7, .45, .13), (6.4, 0, .4, 1.6, .1), (9, 0, .35, 1.7, .1), (10.4, 0, .6, .7, .1)], 3), 'Steel', STEEL)
    for k, c in enumerate(((.60, .57, .48), (.12, .20, .30), (.48, .12, .08))): m = Model('Kitchen_Mug%d' % k); m.lathe([[3.6, 0], [4, .4], [4, 8.8], [3.8, 9], [3.6, 8.6], [3.6, 1], [.1, .8]], 'Plain', c, seg=20, cap=False); m.lathe([[3.6, 6.4], [.1, 6.4]], 'Plain', (.10, .045, .02), seg=16, cap=False); m.tube(curve([(3.9, 0, 7.4), (6.6, 0, 7), (6.7, 0, 3.4), (3.9, 0, 2.2)], 4), .45, 'Plain', c, seg=6)
    m = Model('Kitchen_Candle'); m.lathe([[3.6, 0], [4, .5], [4, 8.4], [3.7, 9]], 'Glass', seg=20, cap=False); m.lathe([[3.7, .4], [3.7, 4.2], [1.5, 4.0], [.1, 3.8]], 'Plain', (.80, .74, .58), seg=16, cap=False); m.lathe([[.2, 4.2], [.55, 5.2], [.4, 6.4], [.05, 7.8]], 'KitchenFlame', seg=10, cap=False)
    m = Model('Kitchen_Sprouts'); r = random.Random(4)      # onions and herbs that grow again on the sill
    for y, q, g in ((-24, 3.8, 8), (-11, 4.4, 11), (3, 3.6, 6), (17, 4.2, 12)):
        m.at((0, y, 0)); m.lathe([[q - .3, 0], [q, .5], [q, 9], [q - .4, 10]], 'Glass', seg=16, cap=False); m.lathe([[q - .4, .4], [q - .4, 4], [.1, 4]], 'Plain', (.09, .10, .07), seg=14, cap=False)
        for i in range(g): a = r.uniform(0, 6.3); l = r.uniform(9, 22); e = r.uniform(1, 5); m.tube(curve([(q * .4 * math.cos(a), q * .4 * math.sin(a), 3), (q * .6 * math.cos(a), q * .6 * math.sin(a), 3 + l * .6), ((q * .6 + e) * math.cos(a), (q * .6 + e) * math.sin(a), 3 + l)], 3), [.42, .4, .4, .38, .34, .24, .08], 'Plain', (.12 * r.uniform(.8, 1.4), .30, .07), seg=5)
    m.at()
    m = Model('Kitchen_Line'); A, B_ = (L - 3, -58, 232), (404, W - 4, 226); P_ = [tuple(A[i] + (B_[i] - A[i]) * t - (30 * t * (1 - t) if i == 2 else 0) for i in range(3)) for t in np.linspace(0, 1, 30)]; m.tube(P_, .25, 'Wool', (.60, .56, .46), seg=5); d = np.subtract(B_, A); d = d / np.linalg.norm(d); yaw = math.degrees(math.atan2(d[1], d[0]))       # what dries over the fire
    for i, (c, kind) in enumerate((((.42, .07, .05), 's'), ((.42, .07, .05), 's'), ((.10, .22, .36), 'm'), ((.10, .22, .36), 'm'), ((.55, .50, .38), 's'), ((.55, .50, .38), 's'), ((.14, .30, .16), 'c'))):
        t = .20 + .10 * i; p = P_[int(t * 29)]; m.at((p[0], p[1], p[2]), (4 * math.sin(i * 2), 0, yaw)); O = {'s': [(-4, 0), (4, 0), (4.4, -17), (6, -21), (13, -24), (14, -28), (11, -30), (0, -29), (-4, -25), (-4.6, -17)], 'm': [(-4, 0), (4, 0), (4.4, -7), (8, -8.4), (9, -12), (7.6, -13.4), (5.4, -12), (5.4, -17), (2.4, -20), (-2.6, -20), (-5.6, -16)], 'c': [(-10, 0), (10, 0), (10.6, -10), (8, -17), (3, -20.6), (-3, -20.6), (-8, -17), (-10.6, -10)]}[kind]
        O = [q[:2] for q in curve([(*q, 0) for q in O + O[:1]], 3)[:-1]]; n = len(O); mid = (sum(q[0] for q in O) / n, sum(q[1] for q in O) / n)
        for s in (-1, 1): m.add([(mid[0], s * 1.8, mid[1])] + [(mid[0] + (q[0] - mid[0]) * .7, s * 1.5, mid[1] + (q[1] - mid[1]) * .7) for q in O] + [(q[0], s * .25, q[1]) for q in O], [[0, 1 + k, 1 + (k + 1) % n] for k in range(n)] + [[1 + k, 1 + n + k, 1 + n + (k + 1) % n, 1 + (k + 1) % n] for k in range(n)], 'Wool', c, smooth=True)
        [m.box((e - .5, -.7, -2.4), (e + .5, .7, 3), 'Pine', (.75, .60, .42), .2) for e in ((-3, 3) if kind != 'c' else (-8, 8))]
    m.at()
    m = Model('Kitchen_Chain'); C = ((.50, .07, .05), (.62, .47, .12), (.10, .30, .18), (.14, .26, .44), (.62, .58, .48)); k = 0      # paper rings, made by children, across the ceiling
    for a, b, sg in (((8, 60, 258), (268, -14, 246), 34), ((268, -14, 246), (512, -100, 256), 30), ((268, -14, 246), (300, 204, 256), 26)):
        N = int(math.dist(a, b) / 6.2) + 3; X = [np.array([a[i] + (b[i] - a[i]) * t - (4 * sg * t * (1 - t) if i == 2 else 0) for i in range(3)]) for t in np.linspace(0, 1, N)]
        for p, q in zip(X, X[1:]):
            c = (p + q) / 2; d = (q - p) / np.linalg.norm(q - p); up = np.array([0, 0, 1.]) - d * d[2]; up /= np.linalg.norm(up); sd = np.cross(d, up); e, f_ = (up, sd) if k % 2 else (sd, up); A = np.linspace(0, 6.2832, 13); V = [tuple(c + 4.3 * math.cos(t) * d + 3.4 * math.sin(t) * e + w * f_) for t in A for w in (-1.1, 1.1)]; m.add(V, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(12)], 'Plain', C[k % 5]); m.add([tuple(np.array(v) * 1.0 - .06 * (np.array(v) - c)) for v in V], [[2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i] for i in range(12)], 'Plain', tuple(.8 * h for h in C[k % 5])); k += 1
    m = Model('Kitchen_Stool'); c = (.55, .40, .10)     # a step stool, yellow
    for s in (-1, 1): m.tube([(17, s * 18, 0), (6, s * 15, 62)], 1.3, 'Steel', STEEL, seg=8); m.tube([(-19, s * 17, 0), (-7, s * 15, 62)], 1.3, 'Steel', STEEL, seg=8); m.tube([(20, s * 17, 0), (20, s * 16.4, 24), (9, s * 16, 26)], 1.0, 'Steel', STEEL, seg=7)
    m.box((-15, -17, 61), (15, 17, 65), 'Enamel', c, 1.2, seg=2); m.box((9, -17, 24), (24, 17, 26.4), 'Enamel', c, .8); m.tube([(-15, -14, 20), (-15, 14, 20)], .8, 'Steel', STEEL, seg=6)
    m = Model('Kitchen_Towel'); cloth(m, lambda u, v: (22 * u - 11, -5.2 - .4 * math.sin(9 * u) - (.9 if v > .5 else 0) * 0 - 1.6 * abs(math.sin(3.14 * min(1, 6 * v))) * (v < .17), 1.4 - 40 * v + 1.2 * math.sin(5 * u)), 12, 14, 'Canvas', (.60, .56, .46), (22, 40), .25)
def underfoot():
    m = Model('Kitchen_Floor'); r = random.Random(3); lying(m, 60, -128, .16, 96, 76, 'wetA', 30); lying(m, 130, -60, .2, 60, 60, 'wetB', 100); steps(m, 'Carrow', (SPOT['print'], SPOT['print2']), [(20, -128), (110, -116), (200, -128), (330, -124)], r, 60, .26, (11, 26)); lying(m, 398, 124, .22, 66, 50, 'burn', 0)
    k = Model('Kitchen_Rug'); k.sheet(lambda u, v: (-38 + 76 * u, -56 + 112 * v, (.9 + .3 * math.sin(19 * u) * math.sin(11 * v)) if .02 < u < .98 and .02 < v < .98 else .1), 30, 34, 'Wool', (.40, .15, .10), size=(76, 112)); shade(k, 0, lambda x, y, z: ((1, 1, 1), (.5, 1.6, 2.2), (1.3, 2.6, 2.6))[int((y + 56) // 9) % 3])

PLACES = [(228, 36, -90, 0, TA), (300, 27, -90, 1, TT), (376, 28, -90, 2, TT), (226, -36, 90, 3, TA), (300, -28, 90, 4, TT), (376, -27, 90, 10, TT), (456, -27, 90, 6, TA), (216, 1, 0, 7, TA)]       # x, y, where the eater looks, whose bowl, how high; the seats
SEATS = [('Farm_ChairLadder', 230, 78, -92), ('Gym_Chair', 304, 82, -84), ('Farm_ChairHoop', 380, 76, -96), ('Home_Chair', 226, -84, 88), ('Farm_ChairTube', 300, -86, 96), ('Farm_ChairSlat', 376, -74, 90), ('Farm_ChairBent', 456, -82, 84), ('Farm_ChairPlain', 172, 2, 5), ('Motel_ChairB', 480, -158, 0), ('Wedding_Chair', 418, 74, 32)]
def build():
    shell(); door(); window(); across(); counter(); pots(); stove(); [jug(k) for k in range(4)]; left(); tables(); smalls(); underfoot(); fridge('Kitchen_Fridge', E=(.80, .69, .50), side=-1, notes=((14, 143, .30, .47, 4.6), (40, 88, .76, 1, 6), (47, 62, .54, .71, 4.6)), worn=(.43, .57)); crate(); farm_chairs(); gym_chair(); folding_chair(); motel_chair(); home_chairs(); oil('Kitchen_Oil', 'KitchenFlame', (.62, .46, .22))
    BC = ((.66, .64, .56), (.60, .52, .36), (.46, .54, .52), (.66, .64, .56), (.62, .60, .55), (.52, .22, .14), (.66, .62, .50), (.40, .48, .56), (.66, .64, .56), (.55, .50, .40), (.60, .57, .50)); [bowl(k, BC[k]) for k in range(11)]
    fewer({'Vinyl': 'Plain', 'Shingle': 'Wood', 'Carton': 'Pine', 'Chrome': 'Steel', 'Formica': 'Enamel', 'Concrete': 'Wallcoat'})
    for n in ('Shell', 'Window', 'Glass', 'Frost', 'Outside', 'Across', 'Curtain', 'Counter', 'Tin', 'WaterShelf', 'Line', 'Chain', 'Floor'): place('Kitchen_' + n)
    place('Kitchen_Door', (-6, DOOR[0] + 1.6, 0), 0, 'front_door'); place('Kitchen_Fridge', (246, -W + 2, 0), 90, 'fridge'); place('Kitchen_Rug', (398, 40, .1), 86)
    place('Kitchen_Stove', (450, 126, 0), 0, 'stove'); place('Kitchen_FireWood', (484, 186, 0), 0); place('Kitchen_PotA', (436, 127, 75), 20, 'pot'); place('Kitchen_PotB', (327, W - 40, 92), 40); place('Kitchen_Kettle', (362, W - 38, 91.4), 160)
    # the table: two tables, a door over both
    place('Kitchen_TableA', (232, 0, 0), 0, 'table'); place('Kitchen_TableB', (466, 0, 0), 1.5); stood('Kitchen_DoorTop', 'Kitchen_Door', turn(0, 0, 0, 0, 90, 0)); place('Kitchen_DoorTop', (252, -42.5, TA + 2.35), 0, 'table_door')
    for i, (n, x, y, a) in enumerate(SEATS): place(n, (x, y, 0), a, 'chair%d' % (i + 1))
    r = random.Random(8)
    for x, y, a, k, z in PLACES:
        t = math.radians(a); c, s = math.cos(t), math.sin(t)
        if k == 10: stood('Kitchen_BowlOver', 'Kitchen_Bowl10', turn(0, 0, 6.5, 180, 0, 0)); place('Kitchen_BowlOver', (x, y, z + .05), a, 'bowl_x'); place('Kitchen_Spoon', (x + 12, y, z + .05), 90)
        else: place('Kitchen_Bowl%d' % k, (x, y, z + .05), a + r.uniform(-12, 12), 'bowl%d' % k); place('Kitchen_Spoon', (x - 12.5 * s * (1 if r.random() < .8 else -1), y + 12.5 * c, z + .05), a + r.uniform(-14, 14))
    for k, x, y, z, a in ((0, 318, 6, TT, 40), (1, 398, 14, TT, 200), (2, 250, 18, TA, 120), (0, 440, -12, TT, 300)): place('Kitchen_Mug%d' % k, (x, y, z + .05), a)
    place('Kitchen_Oil', (336, 2, TT + .05), 30, 'table_lamp'); place('Kitchen_Candle', (268, 0, TT + .05), 0, 'candle1'); place('Kitchen_Candle', (422, 6, TT + .05), 60, 'candle2'); place('Kitchen_Crumbs', (296, 4, TT + .05), 74); place('Kitchen_PotC', (466, 10, TA + .05), 200, 'soup')
    for i, (x, y, k) in enumerate(((342, -196, 0), (358, -195, 1), (374, -196, 0), (391, -195, 1), (408, -196, 2), (425, -195, 1), (443, -195, 2), (460, -196, 2), (350, -179, 0), (367, -178, 1), (384, -179, 3), (418, -178, 2))): place('Kitchen_Jug%d' % k, (x, y, 32.1), 90 + (i * 37) % 23 - 11)
    for x in (350, 404, 458): place('Lobby_Crate', (x, -191, 0), 3)
    place('Kitchen_Bucket', (140, W - 76, 0), -110); place('Kitchen_Sprouts', (L + .5, 4, 92), 0, 'sprouts')
    for i, k in enumerate((5, 8, 9)): place('Kitchen_Bowl%d' % k, (146 + 1.0 * i, W - 34, 91 + 3.4 * i), 200 + 50 * i)       # three more, clean

WARM, FIRE, COLD, SOFT = (1, .76, .48), (1, .40, .13), (.42, .58, 1), (1, .88, .70)
GAME_LIGHTS = [light((336, 2, 112), 17, 560, WARM, .3, True, flicker=.08), light((394, 126, 52), 8, 340, FIRE, .4, True, flicker=.35), light((760, 60, 380), 40, 700, COLD, .5, True, to=[330, -10, 60], cone=30),
               light((150, -40, 205), 5, 380, SOFT, .1), light((250, 90, 215), 4, 360, SOFT, .1), light((250, -130, 190), 2.6, 300, SOFT, .1), light((470, -110, 160), 1.6, 260, (.8, .85, 1), .1), light((600, -150, 190), 1.4, 260, (1, .7, .4), .1), light((330, 176, 140), 2, 260, WARM, .1)]
STAGE = {'on': True, 'origin': [0, 0, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0},
         'player': [112, -70], 'spots': [{'at': [50, -8]}, {'at': [84, -182]}, {'at': [50, -124]}, {'at': [40, 112]}, {'at': [36, 50]}, {'at': [44, 176]}, {'at': [110, 112]}],
         'shots': [{'from': [40, 186, 152], 'look': [420, -60, 122], 'fov': 68}, {'from': [262, -120, 138], 'look': [384, -8, 84], 'fov': 56}, {'from': [422, -50, 152], 'look': [80, -62, 140], 'fov': 66}, {'from': [502, -150, 158], 'look': [183, 147, 106], 'fov': 58}],
         'trees': {'seed': 21, 'count': 0, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1264, 1900, 1264]], 'clear': []}, 'dry': [[-180, -230, -20, 720, 230, 300]], 'sound': {'wind': .2}}
EXTRA = [((340, -140), 165, None)]
SHOTS = {'near_bowl': ((390, -70, 122), (374, -20, 82), 52, .3), 'near_stove': ((330, 90, 128), (446, 140, 72), 60, .3), 'near_sink': ((250, 60, 145), (260, 210, 130), 66, .4), 'near_fridge': ((270, -70, 145), (300, -210, 110), 66, .5), 'near_water': ((400, -110, 110), (404, -205, 44), 60, .5), 'top': ((20, 200, 250), (330, -30, 40), 84, .6)}
run(globals())
