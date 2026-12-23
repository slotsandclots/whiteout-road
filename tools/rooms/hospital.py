"""St. Brennock's, the corridor on the fourth floor after everybody has gone. x -262 (window end) to 1112 (double doors), y 2334 to 2666, side
rooms behind both walls; z up; centimetres, the numbers of data/intro_hospital.json.
python hospital.py look <picture,...> [full]   pictures into <work>/out
python export.py hospital                      models, surfaces and layout"""
import sys, math, random
import numpy as np
from kit import *
from diner import wall
from ward_signs import SPOT
from funeral import frame
import intro_props
GREEN, CREAM, DARK, STEEL, RUB, WHITE = (.30, .42, .37), (.92, .90, .80), (.03, .03, .032), (.62, .64, .64), (.022, .022, .024), (.80, .80, .76)
TRIM, DOOR = (.30, .38, .37), (.36, .44, .42)
X0, X1, Y0, Y1, H, T = -262, 1100, 2340, 2660, 284, 12
SOUTH, NORTH = [(140, 100), (425, 110), (810, 100)], [(250, 100), (485, 110), (950, 100)]
GLOW.update({'Alarm': ((1.0, .05, .03), 9.0), 'Flame': ((1.0, .55, .20), 26.0), 'Blue': ((.16, .34, 1.0), 14.0), 'Moon': ((.42, .58, 1.0), .022), 'Room': ((1.0, .60, .28), 1.1), 'Gap': ((1.0, .62, .30), 3.0), 'Standby': ((.10, 1.0, .30), 4.0)})
lin = lambda a, b, t: a + (b - a) * t

def shell():
    m = Model('Ward_Shell')
    m.sheet(lambda u, v: (lin(X0 - 12, X1, u), lin(Y0 - T, Y1 + T, v), 0), 14, 4, 'Lino', size=(1374, 344), smooth=False)
    bands = [(0, 109, 'Paint', GREEN), (109, 112, 'Paint', (.07, .09, .085)), (112, 999, 'Paint', CREAM)]; plain = [(0, 999, 'Paint', (.62, .64, .60))]
    for y, s, doors in ((Y0, -1, SOUTH), (Y1, 1, NORTH)):
        holes = [(x - w / 2, x + w / 2, 0, 215) for x, w in doors]; a, b = sorted((y, y + s * T * .5)); wall(m, 1, a, b, X0, X1, H + 26, holes, 'Paint', bands=bands); a, b = sorted((y + s * T * .5, y + s * T)); wall(m, 1, a, b, X0 - 60, X1 + 60, H + 26, holes, 'Paint', bands=plain)
        ends = [X0] + [q for x, w in doors for q in (x - w / 2 - 7, x + w / 2 + 7)] + [X1]
        for a, b in zip(ends[::2], ends[1::2]):      # rubber skirting with a hollow foot, and the board that beds are pushed against
            m.extrude([(y, 0), (y - s * 3.2, 0), (y - s * 1.4, 1.2), (y - s * .8, 3.5), (y - s * .7, 11), (y, 11.4)], 0, a, b, 'Plain', DARK, smooth=False)
            m.box((a + 1, y, 68), (b - 1, y - s * 1.6, 84), 'Paint', (.20, .27, .25), .5, along=0)
        for x, w in doors:       # pressed steel frames, both faces and the reveal
            for q0, q1, z0, z1 in ((x - w / 2 - 6, x - w / 2 + 3, 0, 218), (x + w / 2 - 3, x + w / 2 + 6, 0, 218), (x - w / 2 - 6, x + w / 2 + 6, 211, 220)): a, b = sorted((y - s * 2.2, y + s * (T + 2.2))); m.box((q0, a, z0), (q1, b, z1), 'Enamel', TRIM, 1.0)
            a, b = sorted((y + s * 5, y + s * 8)); [m.box((q, a, 2), (q + 1.4, b, 211), 'Enamel', TRIM, .3) for q in (x - w / 2 + 3, x + w / 2 - 4.4)]; m.box((x - w / 2, y - 1 if s > 0 else y - T, -.2), (x + w / 2, y + T if s > 0 else y + 1, .5), 'Steel', (.6, .6, .6), .15)
    # the far end, a tall window; the near end with the double doors
    wall(m, 0, X0 - 12, X0, Y0 - T, Y1 + T, H + 26, [(2420, 2580, 84, 236)], 'Paint', bands=bands); wall(m, 0, 1094 - 6, 1094 + 6, Y0 - T, Y1 + T, H + 26, [(2417, 2583, 0, 212)], 'Paint', bands=bands)
    for y0, y1, z0, z1 in ((2414, 2420, 80, 240), (2580, 2586, 80, 240), (2414, 2586, 236, 242), (2408, 2592, 78, 84), (2497, 2503, 84, 236), (2420, 2580, 186, 190)): m.box((X0 - 9, y0, z0), (X0 + (5 if z1 == 84 else 1.5), y1, z1), 'Enamel', (.70, .70, .64), .8)
    for y0, y1, z0, z1 in ((2410, 2419, 0, 216), (2581, 2590, 0, 216), (2410, 2590, 209, 219)): m.box((1084, y0, z0), (1103, y1, z1), 'Enamel', TRIM, 1)
    for a, b in (((1106, 2400, 0), (1500, 2412, 290)), ((1106, 2588, 0), (1500, 2600, 290)), ((1106, 2400, 284), (1500, 2600, 292)), ((1106, 2400, -8), (1500, 2600, 0)), ((1494, 2400, 0), (1500, 2600, 290))): m.box(a, b, 'Paint', (.10, .12, .11), 0)      # the stairs they went down
    # what lies behind the doors: bare rooms
    for y0, y1, cuts in ((2080, Y0 - T, (X0 - 60, -120, 285, 620, X1 + 60)), (Y1 + T, 2920, (X0 - 60, 100, 366, 720, X1 + 60))):
        m.sheet(lambda u, v: (lin(X0 - 60, X1 + 60, u), lin(y0, y1, v), -.3), 14, 3, 'Lino', (.8, .8, .8), size=(1482, 254), smooth=False); m.sheet(lambda u, v: (lin(X0 - 60, X1 + 60, u), lin(y1, y0, v), H + 2), 14, 3, 'Paint', (.5, .5, .48), size=(1482, 254), smooth=False)
        for c in cuts: m.box((c - 5, y0, 0), (c + 5, y1, H + 4), 'Paint', (.60, .63, .58), 0, shift=(.2, 0))
        out = 2080 if y0 == 2080 else 2920; wins = [((a + b) / 2 - 62, (a + b) / 2 + 62, 92, 218) for a, b in zip(cuts, cuts[1:])]; a, b = sorted((out, out + (-14 if out == 2080 else 14))); wall(m, 1, a, b, X0 - 60, X1 + 60, H + 4, wins, 'Paint', bands=[(0, 999, 'Paint', (.60, .63, .58))]); s = 1 if out == 2080 else -1
        for q0, q1, _, _ in wins:
            for x0, x1, z0, z1 in ((q0 - 4, q0 + 2, 88, 222), (q1 - 2, q1 + 4, 88, 222), (q0 - 4, q1 + 4, 216, 222), (q0 - 8, q1 + 8, 87, 92), ((q0 + q1) / 2 - 2, (q0 + q1) / 2 + 2, 92, 218), (q0, q1, 170, 173)): m.box((x0, out - 6, z0), (x1, out + 6, z1) if z1 != 92 else (x1, out + s * 12, z1), 'Enamel', (.66, .66, .60), .6)
            y_ = out - s * 3; c = [(q0, y_, 92), (q1, y_, 92), (q1, y_, 218), (q0, y_, 218)]; m.add(c, [[0, 1, 2, 3]], 'Moon')
            m.sheet(lambda u, v, q0=q0, q1=q1: (lin(q0, q1, u), out - s * 2, lin(92, 218, v)), 1, 1, 'Frost', size=(100, 100))
    return m

def ceiling():
    """Mineral tiles on steel bars. Some have gone, one hangs; above them pipes and dust."""
    m = Model('Ward_Ceiling'); r = random.Random(7); nx, ny = 22, 5; w = (X1 - X0) / nx; d = (Y1 - Y0 - 12) / ny; gone = {(4, 1), (9, 3), (10, 3), (15, 0), (17, 2)}; hang = (10, 2); lit = {(3, 2), (4, 2), (12, 2), (13, 2), (19, 2), (20, 2)}
    for i in range(nx):
        for j in range(ny):
            x, y = X0 + i * w, Y0 + 6 + j * d
            if (i, j) in gone or (i, j) == hang or (i, j) in lit: continue
            t = r.uniform(.72, 1.0); wet = (i, j) in ((5, 1), (3, 1), (8, 3), (11, 3), (16, 1), (6, 4), (0, 3)); k = (t, t * (.80 if wet else .99), t * (.55 if wet else .95)); sag = r.uniform(0, .5) + 1.6 * wet
            m.sheet(lambda u, v: (x + u * w, y + (1 - v) * d, H + .8 - sag * math.sin(math.pi * u) * math.sin(math.pi * v)), 4 if wet else 1, 4 if wet else 1, 'Acoustic', k, size=(61, 61))
    for j in range(ny + 1): y = Y0 + 6 + j * d; m.box((X0, y - 1.2, H - .4), (X1, y + 1.2, H + .3), 'Enamel', (.80, .80, .74), .12); m.box((X0, y - .15, H), (X1, y + .15, H + 4), 'Steel', (.5, .5, .5), 0)
    for i in range(nx + 1): x = X0 + i * w; m.box((x - 1.2, Y0 + 6, H - .3), (x + 1.2, Y1 - 6, H + .3), 'Enamel', (.80, .80, .74), .12)
    for y in (Y0, Y1): a, b = sorted((y, y + (7 if y == Y0 else -7))); m.box((X0, a, H - .8), (X1, b, H + .2), 'Enamel', (.76, .76, .70), .2)
    x, y = X0 + hang[0] * w, Y0 + 6 + hang[1] * d; m.at((x + 1, y + 1, H), (0, 62, 4)); m.box((0, 0, -1.6), (w - 3, d - 3, 0), 'Acoustic', (.86, .84, .76), .3); m.at()
    m.box((X0, Y0, H + 24), (X1, Y1, H + 26), 'Plain', (.05, .05, .05), 0)
    for y, q, t in ((2400, 5, STEEL), (2414, 3, (.42, .22, .12)), (2560, 9, (.5, .5, .46))): m.tube([(X0, y, H + 14), (X1, y, H + 14)], q, 'Plain', t, seg=12)
    m.tube(curve([(lin(330, 372, k / 7), 2538 + 9 * math.sin(k), H + 8 - 26 * math.sin(math.pi * k / 7)) for k in range(8)], 4), .55, 'Plain', DARK, seg=6)      # a cable that came down with the tiles
    for i, dead in ((3, 0), (12, 1), (19, 0)):          # lamp housings, all of them dark
        x0, y0 = X0 + i * w + 3, Y0 + 6 + 2 * d + 6; x1, y1 = X0 + (i + 2) * w - 3, y0 + d - 12
        m.box((x0, y0, H - .6), (x1, y1, H + .6), 'Enamel', (.75, .75, .70), .3); m.box((x0 + 3, y0 + 4, H - 2.4), (x1 - 3, y1 - 4, H - .5), 'Steel', (.35, .35, .35), .4)
        for y in (y0 + 14, y1 - 14): m.tube([(x0 + 7, y, H - 3.6), (x1 - 7, y, H - 3.6)], 1.3, 'Plain', (.62, .64, .62), seg=10); [m.box((x - 1.5, y - 1.8, H - 5.6), (x + 1.5, y + 1.8, H - 2), 'Plain', WHITE, .3) for x in (x0 + 6, x1 - 6)]
        [m.box((lin(x0 + 5, x1 - 5, k / 14) - .2, y0 + 5, H - 7), (lin(x0 + 5, x1 - 5, k / 14) + .2, y1 - 5, H - 4.6), 'Steel', (.8, .8, .8), 0) for k in range(15)] if not dead else None
    return m

def door(name, w=96, glass=True, number=None, staff=False):
    """Zero is the hinge on the floor; the leaf runs along +x, its corridor side looks towards -y."""
    m = Model(name)
    if glass:
        for x0, x1, z0, z1 in ((0, w, 1, 118), (0, 58, 118, 182), (76, w, 118, 182), (0, w, 182, 212)): m.box((x0, -2.2, z0), (x1, 2.2, z1), 'Enamel', DOOR, .25, along=0)
        m.box((58, -.3, 118), (76, .3, 182), 'Glass', bevel=0)
        for k in range(1, 6): m.tube([(58, 0, 118 + k * 10.7), (76, 0, 118 + k * 10.7)], .09, 'Steel', seg=4)
        [m.tube([(58 + k * 6, 0, 118), (58 + k * 6, 0, 182)], .09, 'Steel', seg=4) for k in (1, 2)]
        for s in (-1, 1): [m.box((a, s * 2, z0), (b, s * 2.9, z1), 'Steel', bevel=.3) for a, b, z0, z1 in ((55, 58.6, 115, 185), (75.4, 79, 115, 185), (55, 79, 115, 118.6), (55, 79, 181.4, 185))]
    else: m.box((0, -2.2, 1), (w, 2.2, 212), 'Enamel', DOOR, .4)
    for s in (-1, 1): m.box((3, s * 2, 3), (w - 3, s * 2.5, 30), 'Steel', (.75, .75, .75), .15, along=0); m.box((w - 14, s * 2, 94), (w - 5, s * 2.7, 116), 'Steel', bevel=.3); m.tube(curve([(w - 9, s * 2.4, 104), (w - 9, s * 6.5, 104), (w - 11, s * 7, 104), (w - 22, s * 7, 104)], 3), 1.0, 'Chrome', seg=8)
    [m.tube([(-.4, -2.6, z), (-.4, -2.6, z + 11)], .9, 'Steel', seg=8) for z in (22, 100, 186)]; m.box((20, 1.5, 206), (62, 6.5, 211), 'Steel', (.5, .5, .5), .6)
    if number: k = SPOT[number]; m.box((12, -2.8, 148), (32, -2, 168), 'Plain', WHITE, .3); m.card([(31.4, -2.95, 148.6), (12.6, -2.95, 148.6), (12.6, -2.95, 167.4), (31.4, -2.95, 167.4)], 'Ward', k)
    if staff: m.card([(62, -2.5, 146), (34, -2.5, 146), (34, -2.5, 172), (62, -2.5, 172)], 'Ward', SPOT['staff'])
    return m

def lit_pane():
    """The light behind a shut door: its pane, and the gap below. Zero as for the door."""
    m = Model('Ward_LitPane'); m.box((58.2, .6, 118.2), (75.8, 1, 181.8), 'Room', bevel=0); m.box((2, -1, .1), (94, 1, 1.0), 'Gap', bevel=0); return m
def swing():
    """The double doors: each leaf hangs at its outer edge; zero is the middle of the gap. They look towards -x."""
    m = Model('Ward_Doors')
    for s in (-1, 1):
        for y0, y1, z0, z1 in ((1, 80, 1, 112), (1, 9, 112, 176), (25, 80, 112, 176), (1, 80, 176, 208)): a, b = sorted((s * y0, s * y1)); m.box((-2.4, a, z0), (2.4, b, z1), 'Enamel', DOOR, .25)
        a, b = sorted((s * 9, s * 25)); m.box((-.3, a, 112), (.3, b, 176), 'Glass', bevel=0)
        for q0, q1, z0, z1 in ((7, 10, 109, 179), (24, 27, 109, 179), (7, 27, 109, 112), (7, 27, 176, 179)): a, b = sorted((s * q0, s * q1)); m.box((-3.1, a, z0), (3.1, b, z1), 'Steel', bevel=.3)
        a, b = sorted((s * 4, s * 77)); m.box((-3, a, 4), (-2, b, 40), 'Steel', (.8, .8, .8), .2, along=1); m.box((-3, a, 84), (-2, b, 98), 'Steel', (.8, .8, .8), .2, along=1); a, b = sorted((s * .5, s * 2.6)); m.box((-3.4, a, 1), (3.4, b, 208), 'Plain', RUB, .3)
    ch = [(-5.5 - .8 * (i % 2), lin(-22, 22, i / 26), 92 - 7 * math.sin(math.pi * i / 26)) for i in range(27)]; [m.tube([(-3, s * 22, 84), (-6, s * 22, 84), (-6, s * 22, 102), (-3, s * 22, 102)], 1.1, 'Chrome') for s in (-1, 1)]      # somebody has chained the handles
    for i in range(26): a, b = ch[i], ch[i + 1]; c = [(p + q) / 2 for p, q in zip(a, b)]; m.tube([(c[0] + (.9 * math.cos(t) if i % 2 else 0), c[1] + 1.35 * math.sin(t), c[2] + (.9 * math.cos(t) if not i % 2 else 0)) for t in np.linspace(0, 6.283, 9)[:-1]], .32, 'Steel', (.7, .7, .7), closed=True, seg=5)
    m.box((-9.4, -3, 76), (-6.6, 3, 82), 'Steel', (.8, .65, .3), .6); m.tube(curve([(-8, -2, 82), (-8, -2, 86), (-8, 0, 87.6), (-8, 2, 86), (-8, 2, 82)], 3), .45, 'Chrome', seg=6)
    return m

def rail(name, long):
    """A hand rail along x; it stands off towards +y from a wall at y 0."""
    m = Model(name); a, b = -long / 2, long / 2; pr = [(5.2, -4), (7.4, -3.4), (8, -1), (8, 2), (7.2, 4), (5.6, 4.6), (4.6, 3.6), (4.4, -3)]; m.extrude(pr, 0, a + 3, b - 3, 'Wood', (.95, .95, .95), smooth=True)
    for s, x in ((-1, a), (1, b)): m.sheet(lambda u, v, s=s, x=x: (x - s * 3 + s * 3.4 * math.sin(v * 1.5708), 6.2 + (pr[int(u * 8) % 8][0] - 6.2) * math.cos(v * 1.5708), .2 + (pr[int(u * 8) % 8][1] - .2) * math.cos(v * 1.5708)), 8, 4, 'Wood', (.95, .95, .95))
    for i in range(max(2, round(long / 75) + 1)): x = lin(a + 16, b - 16, i / max(1, round(long / 75))); m.tube([(x, 0, -1), (x, 3, -1), (x, 5, 0)], 1.2, 'Steel', seg=8); m.at((x, 0, -1), (-90, 0, 0)); m.lathe([[3.4, 0], [3.2, .6], [1.2, 1]], 'Steel', seg=14); m.at()
    return m

# ---------------------------------------------------------------- beds and cloth
def castor(m, x, y, r=5, top=16, turn=0):
    c, s = math.cos(turn), math.sin(turn); m.M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((0, r, -1.3)); m.lathe([[r - 1.6, 0], [r - .3, .1], [r, .7], [r, 1.9], [r - .3, 2.5], [r - 1.6, 2.6]], 'Plain', RUB, seg=18); m.lathe([[.1, -.3], [r - 1.8, -.2], [r - 1.8, 2.8], [.1, 2.9]], 'Plain', (.32, .33, .33), seg=14)
    m.M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(turn, 4, 'Z'); [m.box((-1.4, q - .2, r - 1), (2.4, q + .2, 2 * r + 2), 'Steel', bevel=.1) for q in (-2.1, 2.1)]; m.box((-1.6, -2.5, 2 * r + 1.6), (2.8, 2.5, 2 * r + 2.4), 'Steel', bevel=.2); m.tube([(1, 0, 2 * r + 2), (1, 0, top)], 1.1, 'Steel', seg=8); m.at()
def cloth(m, fn, nu, nv, tint, size, mat='Wool', thick=0):
    m.sheet(fn, nu, nv, mat, tint, size=size)
def pillow(m, at, yaw, seed, w=62, d=38, h=13, tint=(.72, .73, .70)):
    ph = np.random.default_rng(seed).uniform(0, 6.28, 6); m.at(at, (0, 0, yaw))
    for s in (1, -1):
        def f(u, v):
            a, b = 2 * u - 1, 2 * v - 1; e = max(0, (1 - abs(a) ** 3.2) * (1 - abs(b) ** 3.2)) ** .5; k = 1 - .12 * (1 - abs(a)) * abs(b) - .10 * (1 - abs(b)) * abs(a); dent = 3.2 * math.exp(-((a - .1) / .42) ** 2 - ((b + .05) / .5) ** 2)
            z = h * .5 + s * h * .5 * e - (dent if s > 0 else 0) * e + .6 * e * math.sin(7 * a + 3 * b + ph[0]) + .5 * (1 - e) * math.sin(9 * a + ph[1]) + .5 * e * math.sin(11 * b - 5 * a + ph[2]); return (a * w / 2 * k, b * d / 2 * k * s, max(.2, z) if s < 0 else z)
        m.sheet(f, 26, 18, 'Wool', tint, size=(w, d))
    m.at()
def bed(name='Ward_Bed', made=False, seed=1, thrown=True):
    """A steel bed on wheels, left in a hurry. 92 wide, 196 long along y, its head at +y. thrown: with its blanket and its side rail."""
    m = Model(name); g = (.70, .72, .70); ph = np.random.default_rng(seed).uniform(0, 6.28, 12)
    for x in (-42, 42):
        m.tube([(x, -97, 42), (x, 97, 42)], 2.2, 'Enamel', g, seg=8)
        [castor(m, x * .95, y, 6.5, 41, seed + y * .02 + x) for y in (-88, 88)]
    [m.tube([(-42, y, 42), (42, y, 42)], 1.8, 'Enamel', g, seg=8) for y in (-97, -40, 30, 97)]; [m.tube([(x, -95, 44), (x, 95, 44)], .5, 'Steel', seg=5) for x in range(-32, 33, 16)]
    m.tube([(-30, -80, 14), (30, 60, 38)], 1.2, 'Steel', seg=6); m.tube([(30, -80, 14), (-30, 60, 38)], 1.2, 'Steel', seg=6)
    for y, z in ((99, 96), (-99, 80)):
        m.tube(curve([(-44, y, 28), (-44, y, z - 12), (-40, y, z - 2), (-32, y, z), (32, y, z), (40, y, z - 2), (44, y, z - 12), (44, y, 28)], 4), 1.7, 'Chrome', seg=10); m.box((-42, y - .7, 50), (42, y + .7, z - 9), 'Formica', (.80, .92, .88), .4)
    m.box((-20, -102.6, 58), (2, -100, 86), 'Plain', (.20, .22, .22), .4); m.card([(1.5, -102.8, 58), (-19.5, -102.8, 58), (-19.5, -102.8, 85), (1.5, -102.8, 85)], 'Ward', SPOT['chart'])
    m.box((-43, -95, 46), (43, 95, 60), 'Plain', (.24, .30, .31), 3.5, seg=4)          # the mattress in its rubber cover
    def under(u, v):          # the sheet, pulled loose on one side
        x, y = lin(-47, 47, u), lin(-93, 92, v); e = max(0, abs(x) - 41); return (math.copysign(min(abs(x), 41 + 2.6 * min(1, e / 3)), x), y, 61.2 + .5 * math.sin(.09 * y + .1 * x + ph[0]) + .7 * abs(math.sin(.05 * x + .12 * y + ph[1])) ** 2 - (e * (1.7 + .8 * math.sin(.08 * y + ph[2])) if e > 0 else 0))
    m.sheet(under, 40, 60, 'Wool', (.66, .68, .65), size=(94, 185))
    pillow(m, (3, 72, 61.5), 6 + 4 * math.sin(seed), seed)
    if not thrown: return m
    def cover(u, v):          # a blanket thrown back over the foot end; it hangs down on the side of -x
        x = lin(-74, 44, u); q = v; y = lin(-90, 22 + 14 * math.sin(3 * u + ph[3]), q); e = max(0, -x - 43); ridge = 9 * math.exp(-((q - .86 - .06 * math.sin(4 * u + ph[4])) / .10) ** 2) + 5 * math.exp(-((q - .62 - .12 * math.sin(3 * u)) / .07) ** 2)
        z = 63 + ridge * (1 - .4 * abs(2 * u - 1)) + 1.7 * math.sin(.11 * x + .07 * y + ph[5]) + 1.1 * math.sin(.05 * x - .19 * y + ph[6]) + 1.6 * abs(math.sin(.045 * x + .06 * y + ph[7])) ** 3
        if e > 0: return (-44.5 - 2.2 * math.sin(.10 * y + ph[8]) * min(1, e / 12) - 1.8 * min(1, e / 4), y + .08 * e * math.sin(ph[9]), z - e)
        return (x, y, max(63.3, z))
    m.sheet(cover, 60, 64, 'Wool', ((.20, .30, .31), (.28, .20, .13))[seed % 2], size=(118, 112)); m.sheet(lambda u, v: tuple(np.array(cover(u, .97 + .03 * v)) + np.array([0, 1.5 * v, .4 - 1.5 * v])), 60, 2, 'Wool', (.62, .62, .56), size=(118, 5))
    for s in (1,):            # a side rail, let down
        [m.tube([(s * 47, -40, z), (s * 47, 46, z)], .9, 'Chrome', seg=8) for z in (20, 30, 40)]; [m.tube([(s * 47, y, 18), (s * 47, y, 44)], .9, 'Chrome', seg=8) for y in (-40, 3, 46)]
    return m
def heap():
    """Sheets somebody dropped on the way out."""
    m = Model('Ward_Linen'); r = np.random.default_rng(12); ph = r.uniform(0, 6.28, 14)
    def f(u, v):
        a = 6.2832 * u; q = v; edge = 1 + .22 * math.sin(2 * a + ph[0]) + .14 * math.sin(5 * a + ph[1]) + .06 * math.sin(11 * a + ph[2]); R_ = 34 * q * edge; x, y = R_ * math.cos(a) * 1.15, R_ * math.sin(a) * .8
        ridge = 6 * (1 - abs(math.sin(.10 * x + .07 * y + ph[3] + 1.5 * math.sin(.06 * y + ph[4])))) ** 2 + 4.6 * (1 - abs(math.sin(.13 * y - .07 * x + ph[5] + 1.4 * math.sin(.07 * x + ph[6])))) ** 2.4 + 2.2 * (1 - abs(math.sin(.24 * x + .17 * y + 2 * math.sin(.05 * x) + ph[7]))) ** 2
        return (x, y, .5 + max(0, (1 - q ** 1.8)) * (1.6 + ridge) * min(1, 6 * (1 - q)) + 1.1 * max(0, math.sin(7 * a + ph[8])) ** 2 * q)
    m.sheet(f, 96, 40, 'Wool', (.62, .64, .60), size=(120, 40)); return m

# ---------------------------------------------------------------- things on wheels
def wheelchair():
    """It faces x; zero is on the floor under the seat. Seat 48 high, arms 66 high and 25 out, like the box chair it replaces, so that the blanket fits."""
    m = Model('Ward_Wheelchair'); navy = (.040, .055, .10)
    for s in (-1, 1):
        m.M = Matrix.Translation((-6, s * 28, 30)) @ Matrix.Rotation(math.radians(90 + 2 * s), 4, 'X'); ring = lambda r, z, n=40: [(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 6.2832, n + 1)[:-1]]
        m.tube(ring(28.4, 0), 1.6, 'Plain', RUB, closed=True, seg=10); m.tube(ring(26.4, 0), .9, 'Chrome', closed=True, seg=8); m.tube(ring(24.4, -s * 3.4), .8, 'Chrome', closed=True, seg=8)
        [m.tube([(26 * math.cos(t), 26 * math.sin(t), 0), (24.6 * math.cos(t), 24.6 * math.sin(t), -s * 3.2)], .3, 'Steel', seg=5) for t in np.linspace(0, 6.2832, 7)[:-1]]
        for i in range(28): t = i * 6.2832 / 28; o = t + (.42 if i % 2 else -.42); m.tube([(2.4 * math.cos(o), 2.4 * math.sin(o), 2 if i % 4 < 2 else -2), (26 * math.cos(t), 26 * math.sin(t), 0)], .11, 'Chrome', seg=4)
        m.lathe([[1.2, -4], [2.6, -3.4], [2.6, 3.4], [1.2, 4]], 'Chrome', seg=14); m.at()
        y = s * 22
        m.tube(curve([(-38, y, 91), (-30, y, 92.5), (-24, y, 91), (-22.5, y, 86), (-22, y, 60), (-21, y, 30)], 4), 1.15, 'Chrome', seg=10); m.tube([(-40, y, 90.6), (-30, y, 92.4)], 1.7, 'Plain', RUB, seg=10)
        m.tube(curve([(-21, y, 66), (12, y, 66), (18, y, 64), (19.6, y, 58), (20, y, 47), (20, y, 20)], 4), 1.15, 'Chrome', seg=10); m.tube([(-21, y, 47), (21, y, 47)], 1.15, 'Chrome', seg=10); m.tube([(-21, y, 24), (20, y, 22)], 1.15, 'Chrome', seg=10)
        m.box((-17, y - 2.6 + s, 66.4), (13, y + 2.6 + s, 69.2), 'Plain', RUB, 1.1, seg=3)
        m.box((-18, y + s * .6 - .3, 48), (15, y + s * .6 + .3, 64), 'Plain', (.30, .31, .31), .2)
        castor(m, 21, y * .8, 7, 24, .3 * s); m.tube(curve([(20, y * .84, 47), (28, y * .84, 44), (36, y * .82, 26), (41, y * .8, 13)], 4), 1.05, 'Chrome', seg=8); a, b = sorted((y * .8, y * .12)); m.at((42, 0, 12), (0, 12, 0)); m.box((-7, a, -.6), (9, b, .8), 'Plain', (.10, .10, .10), .6); m.at()
    m.tube([(-20, -22, 26), (18, 22, 46)], .9, 'Chrome', seg=8); m.tube([(-20, 22, 26), (18, -22, 46)], .9, 'Chrome', seg=8)
    m.sheet(lambda u, v: (lin(-21, 21, u), lin(-22.5, 22.5, v), 48.6 - 2.6 * math.sin(math.pi * v)), 8, 14, 'Plain', navy, size=(42, 45)); m.sheet(lambda u, v: (-22.6 - 3.0 * math.sin(math.pi * u), lin(22.5, -22.5, u), lin(52, 88, v)), 14, 8, 'Plain', navy, size=(45, 36)); [m.tube([(-22.4 - 3 * math.sin(math.pi * u), lin(-22, 22, u), z) for u in np.linspace(0, 1, 13)], .55, 'Plain', (.02, .028, .05), seg=6) for z in (52, 88)]
    return m
def trolley():
    """Irene's tea: zero is its middle on the floor; 46 along x, 64 along y."""
    m = Model('Ward_Trolley')
    for x in (-21, 21):
        for y in (-30, 30): m.tube([(x, y, 12), (x, y, 97)], 1.25, 'Chrome', seg=8); castor(m, x, y, 4.6, 14, x + y)
    for z in (40, 90):
        m.box((-22, -31, z - 1), (22, 31, z), 'Steel', bevel=.3, along=1); [m.box(a, b, 'Steel', bevel=.3) for a, b in (((-22.6, -31.6, z - 1.5), (-21.8, 31.6, z + 2.4)), ((21.8, -31.6, z - 1.5), (22.6, 31.6, z + 2.4)), ((-22.6, -31.6, z - 1.5), (22.6, -30.8, z + 2.4)), ((-22.6, 30.8, z - 1.5), (22.6, 31.6, z + 2.4)))]
    m.tube(curve([(-21, 30, 95), (-21, 37, 96), (0, 38, 96), (21, 37, 96), (21, 30, 95)], 4), 1.1, 'Chrome', seg=8)
    cloth(m, lambda u, v: (lin(-15, 18, u), lin(-26, 8, v), 90.5 + .35 * abs(math.sin(9 * u + 5 * v)) + .3 * math.sin(14 * v)), 14, 14, (.60, .62, .56), (33, 34))      # a towel as tablecloth
    # below: enamel bowls, folded towels, a carton
    for i in range(3): m.at((-6, -16, 40.4 + 2.4 * i)); m.lathe([[6, 0], [8, 1], [12, 5.4], [12.6, 5.6], [12.2, 6], [7.8, 1.8], [.1, 1.2]], 'Enamel', (.95, .95, .92), seg=28, cap=False)
    m.at(); [m.box((-14 + .6 * i, 4 + .5 * i, 40.2 + 3.1 * i), (12 + .5 * i, 24, 43 + 3.1 * i), 'Wool', ((.62, .64, .60), (.40, .50, .50))[i % 2], 1.3, seg=3) for i in range(4)]
    return m
def tea():
    m = Model('Ward_Burner'); m.lathe([[6.5, 0], [7, .4], [7, 3.4], [6, 4.6], [2.4, 5.2], [2.2, 7], [3.4, 7.4], [3.4, 8.2]], 'Steel', (.8, .62, .34), seg=26); m.tube([(6, 0, 2.4), (10, 0, 2.4)], .5, 'Chrome'); m.at((10, 0, 2.4), (0, 90, 0)); m.lathe([[1.8, 0], [1.8, .8]], 'Plain', RUB, seg=12); m.at()
    for t in (0.5, 2.6, 4.7): c, s = math.cos(t), math.sin(t); m.tube([(6.4 * c, 6.4 * s, 3), (8.6 * c, 8.6 * s, 8), (8.2 * c, 8.2 * s, 12.6), (3.4 * c, 3.4 * s, 12.8)], .35, 'Steel', (.4, .4, .4), seg=6)
    for i in range(9): t = i * .698; m.tube([(2.6 * math.cos(t), 2.6 * math.sin(t), 8.2), (3.0 * math.cos(t), 3.0 * math.sin(t), 9.8), (2.5 * math.cos(t + .2), 2.5 * math.sin(t + .2), 11.6)], [.55, .5, .04], 'Blue' if i % 3 else 'Flame', seg=6)
    m = Model('Ward_Pot'); m.lathe([[7.6, 0], [8.4, .7], [8.6, 2], [8.5, 9.6], [8.9, 10], [8.7, 10.3], [8.2, 9.8], [8.2, 1.4], [.1, 1.2]], 'Steel', (.72, .73, .73), seg=32, cap=False); m.lathe([[8.2, 7.6], [.1, 7.6]], 'Plain', (.03, .016, .008), seg=32, cap=False); m.tube([(8.4, 0, 8.4), (13, 0, 9.4), (23, 0, 10)], [.7, .8, 1.0], 'Plain', RUB, seg=8)
    m = Model('Ward_Cup'); m.lathe([[2.4, 0], [2.6, .3], [3.6, 8.2], [3.8, 8.5], [3.6, 8.7], [3.35, 8.2], [2.4, .8], [.1, .7]], 'Plain', (.80, .78, .70), seg=24, cap=False); m.lathe([[3.1, 6], [.1, 6]], 'Plain', (.05, .022, .008), seg=20, cap=False)
def stand_(name='Ward_Stand', pump=True):
    """A drip stand; zero on the floor. Its cross bar lies along y at 188."""
    m = Model(name)
    for i in range(5): t = i * 1.2566 + .3; c, s = math.cos(t), math.sin(t); m.tube([(2 * c, 2 * s, 14), (12 * c, 12 * s, 12), (27 * c, 27 * s, 10.5)], [1.5, 1.4, 1.1], 'Steel', seg=8); castor(m, 27 * c - math.cos(t * 3), 27 * s, 3.2, 10, t * 3)
    m.lathe([[3, 11], [3.2, 12], [3.2, 17], [1.8, 19], [1.7, 104], [2.3, 104.5], [2.3, 110], [1.2, 111], [1.1, 187], [.8, 189]], 'Chrome', seg=14); m.at((2, 0, 107), (0, 90, 0)); m.lathe([[1.2, 0], [1.1, 3], [2, 3.6], [2, 5], [1.4, 5.4]], 'Plain', RUB, seg=10); m.at()
    m.tube([(0, -21, 187), (0, 0, 187.6), (0, 21, 187)], .7, 'Chrome', seg=8)
    for s in (-1, 1): m.tube(curve([(0, s * 21, 187), (0, s * 23, 187.6), (0, s * 23.4, 190), (0, s * 22, 191)], 3), .6, 'Chrome', seg=7)
    if not pump: return m
    m.box((1.4, -8, 120), (15, 8, 146), 'Plain', (.62, .63, .58), 1.6, seg=3); m.box((14.8, -6, 132), (15.4, 6, 142), 'Plain', (.02, .03, .03), .2); [m.ball((15.2, -4.5 + 4.5 * i, 126), (.7, 1.3, 1.3), 'Plain', ((.45, .06, .04), (.55, .50, .10), (.12, .30, .16))[i], seg=10, rings=6) for i in range(3)]; m.box((-2.6, -3, 126), (2, 3, 140), 'Steel', bevel=.5)      # the pump, dark
    return m
def machine():
    """Sam's machine. It faces -x; zero is its middle on the floor, 50 deep and 44 wide."""
    m = Model('Ward_Machine'); shellc = (.66, .67, .62)
    for x in (-19, 19):
        for y in (-16, 16): castor(m, x, y, 5, 14, y + x)
    m.box((-24, -21, 13), (24, 21, 98), 'Enamel', shellc, 2.2, seg=3); m.add([(-25, -21.5, 98), (-25, 21.5, 98), (24, 21.5, 98), (24, -21.5, 98), (-13, -21.5, 140), (-13, 21.5, 140), (24, 21.5, 140), (24, -21.5, 140)], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]], 'Enamel', shellc)
    P_ = lambda y, t, o=.4: (lin(-25, -13, t) - o, y, lin(98, 140, t)); m.card([P_(-19, .04), P_(19, .04), P_(19, .96), P_(-19, .96)], 'Ward', SPOT['panel'])
    for y in (-10, 10):
        m.at((-24, y, 84), (0, -90, 0)); m.lathe([[7.6, -1], [7.8, 1.4], [7, 2.2], [6.4, 2.4], [6.4, 1.2], [.1, 1.2]], 'Chrome', seg=26, cap=False); m.lathe([[1.6, 1], [1.6, 4], [.8, 4.6]], 'Plain', DARK, seg=12); [m.tube([(4.4 * math.cos(t), 4.4 * math.sin(t), 1), (4.4 * math.cos(t), 4.4 * math.sin(t), 3.4)], 1.3, 'Plain', (.55, .56, .54), seg=10) for t in (1, 1 + math.pi)]; m.at()
        m.tube(curve([(-26, y - 6, 84), (-31, y - 7, 74), (-30, y - 3, 52), (-27, y + 3, 40), (-26.5, 4 * (y > 0) - 12, 60)], 6), .55, 'Plain', (.30, .02, .02) if y < 0 else (.55, .56, .50), seg=7)
    m.at((-27.5, -12, 46)); m.lathe([[2.4, 0], [3, .6], [3, 20], [2.4, 20.6]], 'Glass', seg=16, cap=False); m.lathe([[2.6, 1], [2.6, 19]], 'Plain', (.70, .66, .56), seg=14); m.lathe([[3.3, -.4], [3.3, 2.4]], 'Plain', (.10, .20, .42), seg=16); m.lathe([[3.3, 18.4], [3.3, 21]], 'Plain', (.42, .06, .05), seg=16); m.at()
    m.box((-24.8, -18, 18), (-23.6, 18, 38), 'Steel', (.6, .6, .6), .4); [m.box((-25.2, -15, 21 + 3.4 * i), (-24.4, 15, 22.4 + 3.4 * i), 'Plain', DARK, .2) for i in range(5)]
    m.tube([(8, 14, 140), (8, 14, 196)], 1.0, 'Chrome', seg=8); m.tube([(8, 4, 194), (8, 24, 194)], .7, 'Chrome', seg=8)
    m.tube(curve([(24, 8, 20), (34, 10, 6), (44, 0, 1), (60, -14, .8), (78, -6, .8)], 6), .7, 'Plain', DARK, seg=7); return m      # its lead, plugged into nothing

def vending():
    """It looks towards +y; zero is the middle of its back on the floor, 88 wide, 66 deep, 184 high. Toby has been at it."""
    m = Model('Ward_Vending'); c = (.24, .028, .022); r = random.Random(4)
    m.box((-44, 0, 4), (44, 6, 184), 'Enamel', c, 1); m.box((-44, 0, 4), (-39, 64, 184), 'Enamel', c, 1); m.box((22, 0, 4), (44, 64, 184), 'Enamel', c, 1); m.box((-44, 0, 158), (44, 64, 184), 'Enamel', c, 1); m.box((-44, 0, 4), (44, 64, 40), 'Enamel', c, 1); m.box((-41, 4, 0), (41, 58, 5), 'Plain', DARK, .5)
    m.card([(-42, 64.4, 160), (42, 64.4, 160), (42, 64.4, 183), (-42, 64.4, 183)], 'Ward', SPOT['vend'])
    for k in range(5):
        z = 46 + 22 * k; m.box((-39, 8, z), (22, 52, z + 1), 'Steel', (.5, .5, .5), .2)
        for i in range(5):
            x = -33 + 12 * i; m.tube([(x + 3.4 * math.cos(t), 48 - t * .9, z + 5 + 3.4 * math.sin(t)) for t in np.linspace(0, 25, 60)], .25, 'Chrome', seg=5)
            if r.random() < (.42, .5, .3, .5, .62)[k] and not (k == 2 and i == 2):
                q = r.choice(('crisps', 'crisps2', 'nuts', 'choc')); d = 45 - 9 * r.randint(0, 2); h = 15 if 'cris' in q else 9; w = 4.9; tilt = r.uniform(-.8, .8); u0, v0, u1, v1 = SPOT[q]; n = 6; V = [(x - w + 2 * w * i_ / n + tilt * j_ / n, d + 2.6 * math.sin(math.pi * i_ / n) * math.sin(math.pi * j_ / n) ** .6, z + 1.2 + h * j_ / n) for j_ in range(n + 1) for i_ in range(n + 1)]; F = [[j_ * 7 + i_, j_ * 7 + i_ + 1, j_ * 7 + i_ + 8, j_ * 7 + i_ + 7] for j_ in range(n) for i_ in range(n)]; m.add(V, F, 'Ward', uv=[[(lin(u0, u1, (f % 7) / n), lin(v0, v1, (f // 7) / n)) for f in fc] for fc in F], smooth=True)
    # the glass: a hole with cracks round it
    hole = [(-9 + (15 + 7 * r.random()) * math.cos(t), 92 + (20 + 11 * r.random()) * math.sin(t)) for t in np.linspace(.1, 6.3832, 15)[:-1]]; rim_ = []
    for x, z in hole: k = min((23 - (-9)) / abs(x + 9) if x > -9 else 30 / abs(x + 9), (158 - 92) / abs(z - 92) if z > 92 else 52 / abs(z - 92)); rim_.append((-9 + (x + 9) * k, 92 + (z - 92) * k))
    for i in range(14): a, b = i, (i + 1) % 14; m.add([(*q, 61.8 + .35 * math.sin(i * 2.3))[:1] + (61.8 + .35 * math.sin(i * 2.3), q[1]) for q in (hole[a], hole[b], rim_[b], rim_[a])], [[0, 1, 2, 3]], 'Glass'); m.tube([(rim_[a][0], 62, rim_[a][1]), (hole[a][0], 62, hole[a][1])], .06, 'Plain', (.75, .82, .80), seg=4); m.tube([(hole[a][0], 62, hole[a][1]), (hole[b][0], 62, hole[b][1])], .11, 'Plain', (.75, .82, .80), seg=4)
    m.box((26, 63, 118), (40, 64.8, 134), 'Plain', (.03, .03, .03), .4); [m.box((27 + 4.4 * (i % 3), 64.4, 120 + 3.4 * (i // 3)), (30 + 4.4 * (i % 3), 65.6, 122.4 + 3.4 * (i // 3)), 'Plain', WHITE, .3) for i in range(12)]; m.box((30, 64, 104), (36, 65.4, 112), 'Chrome', bevel=.4); m.box((-34, 62, 14), (16, 65, 32), 'Plain', (.03, .03, .03), .8); m.box((-40, 62, 38), (24, 65.4, 41), 'Chrome', bevel=.6); m.box((-40, 62, 156), (24, 65.4, 159), 'Chrome', bevel=.6)
    for i in range(34): x, y, s, t = r.gauss(-8, 24), 72 + abs(r.gauss(0, 18)), r.uniform(.8, 3.4), r.uniform(0, 6.3); m.add([(x + s * math.cos(t), y + s * math.sin(t), .3 + .2 * r.random()), (x + s * math.cos(t + 2.3), y + s * math.sin(t + 2.3), .3), (x + s * .8 * math.cos(t + 4), y + s * .8 * math.sin(t + 4), .3 + .5 * r.random())], [[0, 1, 2]], 'Glass')
    return m

def smalls():
    m = Model('Ward_Ledger')          # open in her hands: x is up the page, y across; zero is the back at the fold
    m.box((-14, -19, -1.1), (14, 19, -.7), 'Vinyl', (.6, .8, .8), .15); m.box((-14, -1.2, -1.6), (14, 1.2, -.6), 'Vinyl', (.6, .8, .8), .3)
    for s, k in ((-1, 'left'), (1, 'right')):
        n = 10; g = lambda t: 1.7 * math.sin(math.pi * min(1, t * 1.15 + .05)) ** .7 * (1 - .55 * t); th = 1.4 if s < 0 else .9
        V = [(x, s * 18 * i / n, -.6 + (g(i / n) + th * .4) * (1 if i else .15)) for i in range(n + 1) for x in (-13.4, 13.4)]; u0, v0, u1, v1 = SPOT[k]; uv = lambda i, j: (lin(u0, u1, 1 - i / n) if s < 0 else lin(u0, u1, i / n), v1 if j else v0)
        m.add(V, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)], 'Ward', uv=[[uv(i, 0), uv(i, 1), uv(i + 1, 1), uv(i + 1, 0)] for i in range(n)], smooth=True)
        for x in (-13.4, 13.4): m.add([(x, s * 18 * i / n, z) for i in range(n + 1) for z in (-.7, V[2 * i][2] - .02)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], 'Plain', (.70, .66, .54))
        m.add([(-13.4, s * 18, -.7), (13.4, s * 18, -.7), (13.4, s * 18, V[-1][2]), (-13.4, s * 18, V[-1][2])], [[0, 1, 2, 3]], 'Plain', (.70, .66, .54))
    for i, k in enumerate(('sheet1', 'sheet2', 'chart')):
        m = Model('Ward_Sheet%d' % (i + 1)); u0, v0, u1, v1 = SPOT[k]; n = 8; f = lambda a, b: .25 + 1.5 * (max(0, a - .75) * 4) ** 2 * (i != 1) + 2.2 * (max(0, .2 - b) * 5) ** 2 * (i == 1) + .3 * abs(math.sin(4 * a + 3 * b + i))
        V = [(10.5 - 21 * a / n, 14.8 - 29.6 * b / n, 0) for b in range(n + 1) for a in range(n + 1)]; V = [(x, y, f(j % 9 / n, j // 9 / n)) for j, (x, y, _) in enumerate(V)]; F = [[b * 9 + a, b * 9 + a + 9, b * 9 + a + 10, b * 9 + a + 1] for b in range(n) for a in range(n)]
        m.add(V, F, 'Ward', uv=[[(lin(u0, u1, (q % 9) / n), lin(v1, v0, (q // 9) / n)) for q in fc] for fc in F], smooth=True)
    m = Model('Ward_Torch'); m.at((0, 0, 0), (0, 90, 0)); m.lathe([[1.9, -10], [2.1, -9.4], [2.1, 4], [3, 7], [3.2, 7.4], [3.2, 10], [2.8, 10.2]], 'Plain', (.03, .03, .034), seg=18); [m.lathe([[2.2, -7 + 2 * i], [2.3, -6.6 + 2 * i], [2.2, -6.2 + 2 * i]], 'Plain', (.02, .02, .022), seg=18, cap=False) for i in range(5)]; m.lathe([[2.9, 9.8], [.1, 9.9]], 'Bulb', seg=18, cap=False); m.at()
    m = Model('Ward_Extinguisher'); m.lathe([[6.4, 0], [6.8, .8], [6.8, 36], [6, 40], [3, 43], [1.8, 44], [1.8, 46]], 'Enamel', (.40, .022, .016), seg=24); m.box((-2, -1.4, 45), (7, 1.4, 47), 'Chrome', bevel=.4); m.box((-2, -1.2, 48.6), (8, 1.2, 50), 'Plain', DARK, .4); m.tube(curve([(1, 0, 46), (6, 2, 48), (9.4, 3, 40), (8.4, 2.4, 22), (8, 2, 12)], 5), .8, 'Plain', RUB, seg=8); u0, v0, u1, v1 = SPOT['fire']; n = 8; V = [(6.95 * math.cos(t), 6.95 * math.sin(t), z) for t in np.linspace(.9, -.9, n + 1) for z in (14, 28)]; m.add(V, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], 'Ward', uv=[[(lin(u0, u1, i / n), v0), (lin(u0, u1, (i + 1) / n), v0), (lin(u0, u1, (i + 1) / n), v1), (lin(u0, u1, i / n), v1)] for i in range(n)], smooth=True)
    m = Model('Ward_Chair'); bl = (.10, .15, .16)      # waiting chairs: a plastic shell on steel legs; it faces +y
    sh = lambda u, v: ((lin(-22, 22, u)) * (1 - .10 * max(0, v - .5)), (20 - 42 * min(1, v / .52) + (-5 * max(0, v - .52) / .48)), (45 - 2.4 * math.sin(math.pi * min(1, v / .5)) * math.sin(math.pi * u) - 2 * max(0, .12 - v) * 9) + 38 * max(0, v - .46) / .54 + 2.0 * (2 * u - 1) ** 2)
    m.sheet(sh, 16, 26, 'Plain', bl); m.sheet(lambda u, v: tuple(np.array(sh(1 - u, v)) - np.array([0, .7 if v > .5 else 0, .7 if v < .5 else 0])), 16, 26, 'Plain', bl)
    for s in (-1, 1): m.tube(curve([(s * 20, 20, 0), (s * 18, 17, 40), (s * 16, 12, 44), (s * 16, -14, 43), (s * 18, -19, 38), (s * 20, -24, 0)], 4), 1.0, 'Chrome', seg=8); [m.at((s * 20, y, 0)) or m.lathe([[1.6, 0], [1.6, 2.4]], 'Plain', RUB, seg=10) for y in (20, -24)]; m.at()
    m = Model('Ward_Oxygen'); m.lathe([[10, 9], [11, 10], [11, 112], [9.6, 120], [6, 126], [3, 128], [3, 132]], 'Enamel', (.05, .16, .12), seg=26); m.lathe([[11.06, 104], [11.06, 111]], 'Enamel', (.85, .85, .80), seg=26, cap=False); m.tube([(0, 0, 132), (0, 0, 138)], 1.6, 'Chrome'); m.tube([(-4, 0, 138), (4, 0, 138)], 1.2, 'Plain', DARK); m.at((6, 0, 134), (0, 90, 0)); m.lathe([[3.4, 0], [3.6, 2], [3, 2.6]], 'Chrome', seg=18); m.at(); m.box((-13, -13, 6), (13, 13, 9), 'Steel', (.5, .5, .5), .5); [m.tube([(-14, y, 6), (-15, y, 100), (-22, y, 108)], 1.1, 'Steel', (.6, .6, .6), seg=8) for y in (-9, 9)]; [castor(m, -11, y, 5, 10, 0) for y in (-13, 13)]; m.tube([(-14.4, -9, 70), (11.6, -9, 70), (11.6, 9, 70), (-14.4, 9, 70)], .7, 'Steel', seg=6)
    m = Model('Ward_Radiator')        # against a wall at y 0, 11 sections along x
    for i in range(12): x = -52 + 9.5 * i; m.extrude([(3, 14), (15, 14), (16.4, 16), (16.4, 72), (15, 75), (3, 75), (2, 72), (2, 16)], 0, x - 3.4, x + 3.4, 'Enamel', (.70, .70, .64), smooth=False); [m.box((x - 3.6, y - .5, 20), (x + 3.6, y + .5, 69), 'Plain', DARK, 0) for y in (6.4, 11)]
    [m.tube([(-54, 9, z), (54, 9, z)], 2.2, 'Enamel', (.66, .66, .60), seg=8) for z in (18, 71)]; m.tube([(56, 9, 18), (62, 9, 18), (62, 9, 0)], 1.4, 'Plain', (.42, .24, .14), seg=8); [m.box((x - 1.5, 4, 0), (x + 1.5, 14, 14), 'Enamel', (.6, .6, .55), .5) for x in (-42, 43)]
    m = Model('Ward_Hamper'); [m.tube([(x, y, 8), (x, y, 84)], 1.0, 'Chrome', seg=8) or castor(m, x, y, 3.6, 9, x * y) for x in (-24, 24) for y in (-20, 20)]; m.tube([(-24, -20, 84), (24, -20, 84), (24, 20, 84), (-24, 20, 84)], 1.0, 'Chrome', closed=True, seg=8)
    m.sheet(lambda u, v: ((22.6 * max(-1, min(1, 1.35 * math.cos(6.2832 * u))) * (1 - .22 * v ** 3) + 1.4 * math.sin(25 * u + 2 * v) * v), 18.8 * max(-1, min(1, 1.35 * math.sin(6.2832 * u))) * (1 - .22 * v ** 3) + 1.3 * math.sin(31 * u - 3 * v) * v, 85.4 - 70 * v + 1.2 * math.sin(12 * u)), 72, 20, 'Wool', (.42, .47, .44), size=(170, 70)); m.at((0, 0, 14)); m.sheet(lambda u, v: (18 * v * math.cos(6.2832 * u), 15 * v * math.sin(6.2832 * u), 1.5 * (1 - v)), 24, 3, 'Wool', (.42, .47, .44)); m.at((2, 0, 70)); m.sheet(lambda u, v: (23 * v * math.cos(6.2832 * u), 18.6 * v * math.sin(6.2832 * u), 17 * (1 - v ** 2) * (.6 + .3 * math.sin(9 * u * 2 + 5 * v)) + 5 * abs(math.sin(8 * v + 12.566 * u)) * (1 - v)), 60, 16, 'Wool', (.62, .64, .60), size=(120, 23)); m.at()
    m = Model('Ward_Slipper'); m.sheet(lambda u, v: (12.5 * (2 * v - 1), 4.4 * math.cos(6.2832 * u) * (.55 + .45 * math.sin(math.pi * min(1, .15 + v))) , .9 + .9 * math.sin(6.2832 * u)), 16, 14, 'Wool', (.12, .10, .14), size=(24, 26)); m.sheet(lambda u, v: (0 + 12 * v, 4.4 * math.cos(math.pi * u) * (1 - .55 * v ** 2.4), 1.2 + (5.6 - 3.2 * v) * math.sin(math.pi * u) ** .8), 14, 10, 'Wool', (.15, .13, .18), size=(14, 12))
    m = Model('Ward_Lantern'); m.lathe([[8, 0], [8.4, 1], [8.4, 5], [6, 7], [4.4, 8]], 'Enamel', (.06, .12, .10), seg=22); m.lathe([[4.4, 8], [6.4, 13], [6.4, 17], [4.6, 23]], 'Glass', seg=22, cap=False); m.lathe([[4.8, 23], [5.4, 24], [5, 27], [2, 30]], 'Enamel', (.06, .12, .10), seg=22); m.ball((0, 0, 14), (1.2, 1.2, 3.4), 'Flame', seg=10, rings=8); [m.tube([(s * 7.4, 0, 5), (s * 8.6, 0, 15), (s * 5.4, 0, 25)], .5, 'Steel', seg=6) for s in (-1, 1)]; m.tube(curve([(-7, 0, 22), (-7, 0, 34), (0, 0, 40), (7, 0, 34), (7, 0, 22)], 5), .3, 'Steel', seg=6)
    m = Model('Ward_Locker'); m.box((-22, -20, 6), (22, 20, 82), 'Enamel', (.62, .66, .62), 1.2); m.box((-23, -21, 82), (23, 21, 84.5), 'Formica', bevel=.8); m.box((-20, 19.6, 62), (20, 20.8, 79), 'Enamel', (.55, .60, .56), .6); m.box((-20, 19.6, 9), (20, 20.8, 59), 'Enamel', (.55, .60, .56), .6); m.tube([(-5, 21, 70), (-5, 23, 70), (5, 23, 70), (5, 21, 70)], .6, 'Chrome'); m.tube([(14, 21, 40), (14, 23, 40), (14, 23, 48), (14, 21, 48)], .6, 'Chrome'); [castor(m, x, y, 2.6, 7, 1) for x in (-18, 18) for y in (-16, 16)]

def fixtures():
    """What hangs on the walls and from the ceiling."""
    m = Model('Ward_CallLamp'); m.at((0, 0, 0), (-90, 0, 0)); m.lathe([[7, 0], [7.2, 1.6], [6.2, 2.2]], 'Enamel', (.7, .7, .65), seg=22); m.sheet(lambda u, v: (5.8 * math.cos(6.2832 * u) * math.cos(v * 1.5708), 5.8 * math.sin(6.2832 * u) * math.cos(v * 1.5708), 2 + 7.4 * math.sin(v * 1.5708)), 24, 8, 'Alarm'); [m.tube([(6.6 * math.cos(t), 6.6 * math.sin(t), 1.4), (6.6 * math.cos(t), 6.6 * math.sin(t), 6), (3.4 * math.cos(t), 3.4 * math.sin(t), 10), (0, 0, 10.8)], .28, 'Steel', seg=5) for t in np.linspace(0, 6.2832, 7)[:-1]]; m.at()
    m = Model('Ward_CallDead'); m.at((0, 0, 0), (-90, 0, 0)); m.lathe([[5, 0], [5.2, 1.4], [4.4, 2]], 'Enamel', (.7, .7, .65), seg=18); m.sheet(lambda u, v: (4.2 * math.cos(6.2832 * u) * math.cos(v * 1.5708), 4.2 * math.sin(6.2832 * u) * math.cos(v * 1.5708), 1.8 + 5 * math.sin(v * 1.5708)), 18, 6, 'Plain', (.20, .05, .04)); m.at()
    m = Model('Ward_Way'); m.box((-1, -70, 0), (1, 70, 35), 'Plain', (.06, .14, .17), .4); u = SPOT['way']; m.card([(-1.2, -69, .8), (-1.2, 69, .8), (-1.2, 69, 34.2), (-1.2, -69, 34.2)], 'Ward', u); m.card([(1.2, 69, .8), (1.2, -69, .8), (1.2, -69, 34.2), (1.2, 69, 34.2)], 'Ward', u); [m.tube([(0, y, 35), (0, y, 46)], .5, 'Steel', seg=6) for y in (-50, 50)]
    for k, w, h in (('Evac', 42, 57), ('Quiet', 42, 22.5)):
        m = Model('Ward_' + k); u0, v0, u1, v1 = SPOT[k.lower()]; n = 6; lift = lambda a, b: .25 + (2.6 * max(0, a - .7) * max(0, .3 - b) * 12 if k == 'Evac' else 0); V = [(w * (a / n - .5), lift(a / n, b / n), h * b / n) for b in range(n + 1) for a in range(n + 1)]; F = [[b * 7 + a, b * 7 + a + 1, b * 7 + a + 8, b * 7 + a + 7] for b in range(n) for a in range(n)]; m.add(V, F, 'Ward', uv=[[(lin(u0, u1, (q % 7) / n), lin(v0, v1, (q // 7) / n)) for q in fc] for fc in F], smooth=True)
        [m.box((x - 3, .3, z - 1.2), (x + 3, .5, z + 1.2), 'Plain', (.70, .66, .50), 0) for x in (-w / 2 + 2, w / 2 - 2) for z in ((h - 1,) if k == 'Evac' else (1, h - 1))]
    m = Model('Ward_Rail'); m.tube([(-90, 0, 0), (90, 0, 0)], .9, 'Chrome', seg=8); [m.tube([(x, 0, 0), (x, 0, 70)], .6, 'Chrome', seg=6) for x in (-88, 0, 88)]; ph = np.random.default_rng(2).uniform(0, 6, 6)       # a bed curtain on its rail
    m.sheet(lambda u, v: (lin(-86, -14, u) + 2 * math.sin(20 * u + ph[0]) * v, (3.2 + 1.8 * v) * math.sin(6.2832 * 9 * u + ph[1] + .8 * math.sin(3 * v)) + 1.2 * math.sin(11 * u + 4 * v), -1.5 - 170 * v), 150, 14, 'Wool', (.30, .42, .42), size=(170, 170)); [m.tube([(lin(-86, -14, k / 9), .9 * math.cos(t), .9 * math.sin(t) - .4) for t in np.linspace(0, 6.2832, 9)[:-1]], .16, 'Chrome', closed=True, seg=4) for k in range(10)]

def build():
    shell(); ceiling(); swing(); rail('Ward_RailLong', 400); rail('Ward_RailShort', 150); bed(); bed('Ward_BedB', seed=2); heap(); wheelchair(); trolley(); tea(); stand_(); machine(); vending(); smalls(); fixtures(); intro_props.blanket(); intro_props.drip_bag()
    door('Ward_DoorOpen'); door('Ward_Door408', number='room1'); lit_pane(); door('Ward_DoorShut', number='room3'); door('Ward_DoorStaff', number='room6', staff=True)
    e = Model('Ward_End')         # the window at the end: night, frost, and what has blown in through the broken pane
    [e.add([(X0 - 8, b, z0), (X0 - 8, a, z0), (X0 - 8, a, z1), (X0 - 8, b, z1)], [[0, 1, 2, 3]], 'Moon') for a, b, z0, z1 in ((2420, 2500, 84, 236), (2500, 2580, 188, 236))]; e.box((X0 - 60, 2494, 60), (X0 - 58, 2600, 200), 'Plain', (.006, .009, .016), 0); [e.card([(X0 - 6, b, z0), (X0 - 6, a, z0), (X0 - 6, a, z1), (X0 - 6, b, z1)], 'Frost') for a, b, z0, z1 in ((2420, 2497, 84, 186), (2503, 2580, 190, 236), (2420, 2497, 190, 236))]
    ph = np.random.default_rng(5).uniform(0, 6, 5)
    def blown(u, v): a = lin(-1.45, 1.45, u); q = v; R_ = (92 + 20 * math.sin(3 * a + ph[0]) + 9 * math.sin(8 * a + ph[1])) * q; return (X0 + .5 + R_ * math.cos(a) * 1.1, 2540 + R_ * math.sin(a), .4 + (19 + 3 * math.sin(4 * a + ph[2])) * (1 - q * q) ** 2.4 + .5 * math.sin(.3 * R_ + 5 * a) * (1 - q) - .8 * q ** 6)
    e.sheet(blown, 40, 24, 'Snow', size=(200, 100)); e.sheet(lambda u, v: (X0 + lin(-6, 5, v), lin(2504, 2579, u), 84 + (2 + 6 * (1 - v)) * math.sin(math.pi * u) ** .5 * (.7 + .3 * math.sin(9 * u))), 20, 4, 'Snow', size=(76, 11))
    r = random.Random(9)
    for y, z, dy, dz in ((2503, 84, 22, 40), (2580, 84, -16, 62), (2580, 186, -34, -26), (2503, 186, 18, -30)): e.add([(X0 - 5.6, y, z), (X0 - 5.6, y + dy, z), (X0 - 5.6, y + dy * .3, z + dz * .5), (X0 - 5.6, y, z + dz)], [[0, 1, 2, 3]], 'Frost', uv=[[(0, 0), (.3, 0), (.1, .3), (0, .5)]])
    # ---- where everything stands
    for n in ('Shell', 'Ceiling', 'End'): place('Ward_' + n)
    place('Ward_Doors', (1094, 2500, 0)); place('Ward_RailShort', (560, Y0, 92)); place('Ward_RailLong', (-20, Y1, 92), 180)
    # open leaves hang at the far edge and stand into the rooms, out of the way of whoever looks through (the intro does), the closed ones fill their frames
    for (x, w), y, yaw, n, i in ((SOUTH[1], Y0 - 8, -62, 'Open', 2), (NORTH[0], Y1 + 8, 64, 'Open', 3)): place('Ward_Door' + n, (x + w / 2 - 4, y, 0), {2: -62, 3: 64}[i], 'door%d' % i)
    # the door that rings: shut, somebody has a light on behind it
    place('Ward_Door408', (140 + 48, Y0 - 5, 0), 180, 'door1'); place('Ward_LitPane', (140 + 48, Y0 - 5, 0), 180, 'door1_light')
    place('Ward_DoorShut', (810 + 48, Y0 - 5, 0), 180, 'door4'); place('Ward_DoorStaff', (950 - 48, Y1 + 5, 0), 0, 'door5')
    place('Ward_Trolley', (404.9, 2370, 0), 230); place('Ward_Burner', (416.4, 2368.2, 90.6), 140, 'burner'); place('Ward_Pot', (416.4, 2368.2, 103.4), 60, 'pot'); [place('Ward_Cup', (x, y, 90.8), 40 * i, 'cup%d' % (i + 1)) for i, (x, y) in enumerate(((393.1, 2374.7), (386.2, 2380.5), (379.3, 2386.3), (387.4, 2367.8), (380.5, 2373.6)))]
    place('Ward_Wheelchair', (520, 2560, 0), 160, 'wheelchair'); place('Blanket', (520, 2560, 0), 160, 'blanket'); place('Ward_Machine', (500, 2700, 0), id='machine'); place('Ward_Stand', (605.8, 2453.2, 0), id='drip_stand'); place('Drip_Bag', (605.8, 2453.2 - 22.6, 187), id='drip_bag')
    place('Ward_Bed', (740, 2604, 0), 88)
    place('Ward_Ledger', (232.2, 2607.9, 111.3), 184, 'ledger', rot=[30, 184, 0]); place('Ward_Torch', (169.71, 2354.37, 106.51), 183.41, 'torch', rot=[-19.6, -176.59, 0])
    for i, (x, y, a) in enumerate(((330, 2460, 24), (210, 2520, -50), (302, 2438, 71), (690, 2440, 12), (72, 2470, 130), (455, 2620, -20), (20, 2560, 85), (820, 2520, 40), (980, 2440, -60), (236, 2492, 10))): place('Ward_Sheet%d' % (i % 3 + 1), (x, y, 0), a)
    for x, a in ((286, 3), (338, -2)): place('Ward_Chair', (x, 2366, 0), a)
    place('Ward_Vending', (-206, Y0 + 1, 0), id='vending'); place('Ward_Extinguisher', (336, Y1 - 8, 60), -90); place('Ward_Oxygen', (668, 2362, 0), 80); place('Ward_Radiator', (984, Y0, 0)); place('Ward_Hamper', (1044, 2616, 0), 8); place('Ward_Slipper', (470, 2470, 0), 200); place('Ward_Slipper', (522, 2431, 0), 80)
    place('Ward_CallLamp', (203, Y0, 206), id='call_lamp'); [place('Ward_CallDead', (x, Y0 if y == 0 else Y1, 233), 0 if y == 0 else 180) for x, y in ((425, 0), (810, 0), (250, 1), (485, 1), (950, 1))]
    place('Ward_Way', (905, 2500, 238)); place('Ward_Evac', (560, Y0, 122), id='evac'); place('Ward_Quiet', (372, Y1, 150), 180)
    # behind the doors
    place('Ward_BedB', (443, 2190, 0), 4); place('Ward_Locker', (400, 2112, 0), 0); place('Ward_Lantern', (404, 2116, 84.6), 30, 'lantern'); place('Ward_Bed', (170, 2800, 0), 180); place('Ward_Rail', (240, 2740, 214), 12); place('Ward_Chair', (560, 2770, 0), 150)

ACTED = set()
G = lambda at, cd, radius, color, haze=.4, shadow=False, **k: {'at': at, 'cd': cd, 'radius': radius, 'color': color, 'haze': haze, 'shadow': shadow, **k}
FIRE, COLD = [1, .58, .25], [.46, .62, 1]
GAME_LIGHTS = [G([431, 2378, 118], 7, 900, FIRE, 1.0, True, flicker=.22, phase=1), G([404, 2150, 128], 20, 900, [1, .60, .27], 1.2, True), G([172, 2392, 226], 3.4, 1300, [1, .07, .04], 1.3, True, flicker=.12, phase=3), G([-70, 2430, 214], 6, 1100, [1, .09, .05], .2), G([140, 2360, 10], 1.2, 260, [1, .6, .3], 0), G([250, 2900, 226], 60, 1100, COLD, 1.2, True, to=[235, 2540, 10], cone=34), G([-240, 2500, 180], 26, 1300, COLD, 1.2, True, to=[420, 2500, 40], cone=48),
    G([1060, 2540, 262], 20, 900, COLD, 1.2, True, to=[620, 2480, 40], cone=48, flicker=.12, phase=5, stutter=11), G([179.4, 2352.58, 112], 14, 2600, [1, .95, .85], 3, False, to=[-85.48, 2211.74, 59.1], cone=15),
    G([470, 2470, 205], 1.6, 330, [1, .66, .38], 0), G([190, 2500, 200], 1.2, 330, [.70, .76, 1], 0), G([690, 2480, 205], .9, 300, [.62, .72, 1], 0), G([450, 2690, 150], .12, 160, [.3, 1, .5], 0)]
STAGE = {'fill': [-30, 10, .10]}

# ---------------------------------------------------------------- pictures
def people():
    """Grey bars in the poses of the scene, so that size and hiding can be judged."""
    here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(here, '..', 'scenes')]; import make_rooms as mr
    mv = {}; [mv.update({k: v for k, v in mr.load(f).items() if isinstance(v, dict) and 'tracks' in v}) for f in ('moves.json', 'moves_scenes.json', 'moves_hospital.json')]; s = mr.load('scenes.json')['scenes']['hospital']; m = Model('People'); idle = 'june_glance' if 'june_glance' in mv else next(iter(mv))
    for i, p in enumerate(s['spots'] + [{'at': s['player'], 'yaw': 0}]):
        v = mv.get(p.get('move')); q = {}
        if v: q = {k: mr.world(p, list(w)[:3]) for k, w in mr.moves.pose(v['tracks'], min(p.get('moveAt', 0), v['length'] - .01)).items() if k != 'over' and hasattr(w, '__len__') and len(w) == 3}
        else: x, y = p['at'][:2]; q = {'hips': (x, y, 96), 'neck': (x, y, 150), 'head': (x, y, 166), 'hpL': (x, y - 9, 94), 'knL': (x, y - 10, 50), 'ftL': (x, y - 10, 8), 'hpR': (x, y + 9, 94), 'knR': (x, y + 10, 50), 'ftR': (x, y + 10, 8), 'shL': (x, y - 18, 142), 'elL': (x, y - 22, 115), 'haL': (x, y - 20, 88), 'shR': (x, y + 18, 142), 'elR': (x, y + 22, 115), 'haR': (x, y + 20, 88)}
        c = [(.10, .14, .26), (.14, .11, .09), (.24, .16, .26), (.06, .14, .08), (.20, .05, .14), (.05, .05, .055), (.1, .12, .12)][i % 7]
        for a, d, r in (('hips', 'neck', 16), ('hpL', 'knL', 8.5), ('knL', 'ftL', 6), ('hpR', 'knR', 8.5), ('knR', 'ftR', 6), ('shL', 'elL', 5.5), ('elL', 'haL', 4.2), ('shR', 'elR', 5.5), ('elR', 'haR', 4.2), ('neck', 'head', 6)):
            if a in q and d in q: m.tube([q[a], q[d]], r, 'Wool', c, seg=12); [m.ball(q[k], r, 'Wool', c, seg=12, rings=8) for k in (a, d)]
        m.ball(q['head'], (9, 9, 11.5), 'Plain', (.45, .28, .2))
    place('People')
def outside(): w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.008, .014, .030, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0; lamp((-30, 2500, 250), 5, (.45, .6, 1), 60)
def lamps():
    for l in GAME_LIGHTS: lamp(l['at'], l['cd'] * 2.4, l['color'], 8, **({'to': l['to'], 'cone': 2 * l['cone']} if 'to' in l else {}))
SHOTS = {'cam0': ((-236, 2516, 150), (420, 2478, 184), 56, .6), 'cam1': ((206, 2530, 146), (470, 2486, 164), 56, .6), 'cam2': ((-63, 2467, 146), (336, 2488, 176), 62, .6), 'cam3': ((880, 2446, 162), (330, 2520, 154), 52, .6),
         'near_tea': ((350, 2420, 128), (406, 2368, 98), 52, .4), 'near_chair': ((420, 2510, 118), (512, 2562, 66), 58, .8), 'near_bed': ((648, 2540, 118), (740, 2606, 66), 60, 1.0), 'near_vend': ((-170, 2470, 140), (-211, 2380, 100), 62, .8), 'near_machine': ((440, 2650, 132), (486, 2700, 100), 62, 1.4), 'near_ledger': ((262, 2612, 158), (229, 2612, 112), 52, .8),
         'end': ((180, 2560, 150), (-262, 2480, 130), 62, .8), 'doors': ((820, 2480, 150), (1094, 2510, 130), 58, .9), 'room2': ((440, 2370, 150), (430, 2100, 100), 70, .5), 'ceil': ((60, 2500, 120), (420, 2480, 290), 66, 1.0)}
if __name__ == '__main__' and sys.argv[1:2] == ['look']:
    bpy.ops.wm.read_factory_settings(use_empty=True); build()
    if 'bare' not in sys.argv: people()
    outside(); T_ = assemble(); mir = Matrix.Diagonal((1, -1, 1, 1))
    for p in PLACED:
        if p.get('rot'): o = bpy.data.objects[p.get('id')]; o.matrix_world = Matrix.Translation(o.location) @ (mir @ frame((0, 0, 0), p['rot']) @ mir)
    count = {}
    for q in PLACED: count[q['model']] = count.get(q['model'], 0) + 1
    lamps(); print('models', sum(T_.values()), 'on screen', sum(T_[k] * n for k, n in count.items()), sorted(T_.items(), key=lambda q: -q[1])[:14]); os.makedirs(WORK + 'out', exist_ok=True); full = 'full' in sys.argv
    for n in sys.argv[2].split(','): e, l, f, x = SHOTS[n]; shot(WORK + 'out/ward_%s.jpg' % n, e, l, f, (1600, 900) if full else (960, 540), 40 if full else 24, x)
