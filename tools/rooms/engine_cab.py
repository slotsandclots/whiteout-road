"""The cab of the old streamlined diesel. z 0 is the top of the rails, the engine looks and runs to +x: inside x 355 (bulkhead, the hot engine behind it) to 555 (front wall), y -140 to 140, floor 205, ceiling 395; centimetres.
python engine_cab.py look cam0,near_dials   pictures into <work>/out/engine_cab_<picture>.jpg
The engineer sits on the right (+y). Everything one can take hold of is a part of its own with an id, its zero at its pivot. Snow in the headlight is only in the pictures."""
from stopkit import *
kit.PRINTS = PRINTS = tuple(dict.fromkeys((*kit.PRINTS, 'Engine')))
from engine_cab_signs import SPOT, DIALS
from library import cushion
from farmhouse import shade
NAME, EVENTS, OUT = 'engine_cab', [], (40, -152, 572, 152)
GLOWS = {'EngineHot': ((1.0, .15, .015), 5.0), 'EngineWarm': ((.40, .035, .004), 1.0), 'EngineDome': ((1.0, .80, .52), 5.0), 'EngineGauge': ((1.0, .62, .25), 6.0)}
F, C, W, X0, X1, T = 205, 395, 140, 355, 555, 11
GLASS, LEAN = (568, 285), (538, 360)                          # the foot and the head of the leaning windscreen, x and z
TILT = -math.degrees(math.atan2(GLASS[0] - LEAN[0], LEAN[1] - GLASS[1])); TALL = math.dist(GLASS, LEAN)
SIDEWIN, SIDEDOOR = (440, 535, 280, 355), (360, 420, F + 2, 388)
SAGE, MOSS, CREAM, IRON, DARK, BRASS, SKIN, STRIPE, RUB = (.29, .42, .37), (.10, .15, .115), (.66, .64, .52), (.09, .095, .09), (.022, .022, .024), (.74, .53, .25), (.035, .065, .085), (.50, .19, .03), (.030, .030, .032)
def EP(m, c, k): m.card(c, 'Engine', SPOT[k])
def fore(m, x, y, z, w, h, k): EP(m, [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)], k)         # read looking to +x; y, z its middle
def aft(m, x, y, z, w, h, k): EP(m, [(x, y + w / 2, z - h / 2), (x, y - w / 2, z - h / 2), (x, y - w / 2, z + h / 2), (x, y + w / 2, z + h / 2)], k)          # read looking to -x
def port(m, x, y, z, w, h, k): EP(m, [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], k)         # read looking to -y
def flat(m, x, y, z, w, h, k, yaw=0): c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); EP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)
def screws(m, P, n, r=.55, t=(.42, .43, .40)):        # n: the way they look
    q = Vector(n); [m.tube([Vector(p) - q * .1, Vector(p) + q * .3], r, 'Steel', t, seg=6) for p in P]
def glasspane(m, s0, s1, y0, y1, n=0): return [(n, y0, s0), (n, y1, s0), (n, y1, s1), (n, y0, s1)]
def lean(m): return m.at((GLASS[0], 0, GLASS[1]), (0, TILT, 0))          # from here on: z up along the windscreen, x out of it

# ---------------------------------------------------------------- the box
def shell():
    m = Model('Engine_Shell'); band = [(0, 262, 'Enamel', MOSS), (262, 999, 'Enamel', SAGE)]; r = random.Random(3)
    m.box((X0 - 12, -W - T, F - 8), (X1 + 12, W + T, F), 'Steel', (.17, .17, .165), 0)
    for s in (-1, 1): a, b = (-W - T, -W) if s < 0 else (W, W + T); wall(m, 1, a, b, X0 - 12, 536, C + 6, [SIDEWIN, SIDEDOOR], 'Enamel', bands=band, bottom=F - 8); m.extrude([(536, F - 8), (572, F - 8), (572, 283), (544, 360), (544, C + 6), (536, C + 6)], 1, a, b, 'Enamel', SAGE)
    wall(m, 0, X1, X1 + 12, -W, W, 284, [(-27, 27, F + 3, 278)], 'Enamel', bands=band, bottom=F - 8); wall(m, 0, X0 - 12, X0, -W, W, C + 6, [(-34, 34, F + 2, 386), (52, 122, 228, 304), (-122, -52, 228, 304)], 'Enamel', bands=band, bottom=F - 8)
    m.box((530, -W, 359), (549, W, C + 6), 'Enamel', SAGE, 1.5, along=1); m.box((549, -W, F - 8), (555.4, W, F + 9), 'Enamel', MOSS, .8, along=1)
    # the lining of the ceiling: perforated sheet with battens, rounded into the sides
    q = [(-W, 366)] + [(-W + 26 * (1 - math.cos(t)), 366 + 29 * math.sin(t)) for t in np.linspace(.2, math.pi / 2, 6)]; q = q + [(-a, b) for a, b in q[::-1]]; m.extrude(q, 0, X0, 532, 'Acoustic', (.80, .80, .68), smooth=True, closed=False)
    m.box((X0 - 12, -W - T, C + 2), (549, W + T, C + 9), 'Enamel', SKIN, 1.5)
    for x in (X0 + 1.5, 413, 472, 529): m.tube([(x, a * .996, b - .3) for a, b in q], 1.3, 'Steel', (.50, .53, .46), seg=6)
    for y in (-52, 52): m.box((X0, y - 1.4, C - .9), (530, y + 1.4, C + .2), 'Steel', (.50, .53, .46), .4, along=0)
    screws(m, [(x + d, y, C - .5) for x in range(362, 528, 22) for y in (-109, -55, 55, 109) for d in (0,)], (0, 0, -1), .5)
    # a rail at the height of the sills, where dark paint meets light; seams and screws of the wall sheets
    for s in (-1, 1): m.box((422, s * W, 260), (X1, s * (W - 1.6), 264), 'Steel', (.40, .43, .38), .6, along=0); [m.box((x - 1.6, s * W, F), (x + 1.6, s * (W - .8), z), 'Enamel', MOSS, .3, along=2) for x, z in ((428, 260), (490, 260))]; screws(m, [(x, s * (W - .8), z) for x in (428, 490) for z in range(214, 258, 11)], (0, -s, 0))
    for y in (-46, 46): m.box((X0, y - 1.6, F), (X0 + .8, y + 1.6, 388), 'Enamel', SAGE, .3, along=2)
    # the floor: a ribbed mat between the seats, worn bright beside it
    m.box((X0 + 6, -47, F), (546, 25, F + .9), 'Plain', RUB, .3); [m.box((X0 + 8, -45 + 3.5 * i, F + .8), (544, -43.6 + 3.5 * i, F + 1.35), 'Plain', (.045, .044, .044), .2, seg=1, along=0) for i in range(20)]
    # window frames of the sides: two panes, the rear one slides; an arm rest below
    for s in (-1, 1):
        a, b, c, d = SIDEWIN; y0, y1 = s * (W - 1.5), s * (W + T + 1.5); st = (.40, .43, .38)
        for p, q in (((a - 3, c - 3), (b + 3, c + 1)), ((a - 3, d - 1), (b + 3, d + 3)), ((a - 3, c), (a + 1.5, d)), ((b - 1.5, c), (b + 3, d))): m.box((p[0], y0, p[1]), (q[0], y1, q[1]), 'Steel', st, .9, along=0 if q[0] - p[0] > 10 else 2)
        for x0, x1, y in ((a, 490, W + 3.4), (486, b, W + 6.6)): [m.box((p, s * (y - 1.3), u), (q, s * (y + 1.3), v), 'Steel', (.55, .56, .54), .5, along=0 if q - p > 9 else 2) for p, q, u, v in ((x0, x1, c, c + 4), (x0, x1, d - 4, d), (x0, x0 + 4, c, d), (x1 - 4, x1, c, d))]
        m.tube([(a + 7, s * (W + 1.6), c + 30), (a + 7, s * (W - 1), c + 30), (a + 7, s * (W - 1), c + 40), (a + 7, s * (W + 1.6), c + 40)], .7, 'Chrome', seg=7); cushion(m, (478, s * (W - 5), 276.4), (27, 5.6, 2.8), 'Vinyl', (.42, .40, .34), nu=26, nv=10); m.box((452, s * W, 270), (504, s * (W - 9), 273.8), 'Steel', st, .6)
    return m

def skin():
    """The outside, as far as a camera in front of the glass or beside the window sees it. The nose is a part of its own (id nose): leave it out where the whole engine stands."""
    m = Model('Engine_Skin'); st = (.50, .51, .48)
    for s in (-1, 1): a, b = (-W - T - 2, -W - T) if s < 0 else (W + T, W + T + 2); wall(m, 1, a, b, X0 - 12, 536, C + 4, [SIDEWIN, SIDEDOOR], 'Enamel', SKIN, bottom=150); m.extrude([(536, 150), (573, 150), (573, 283), (545, 360), (545, C + 4), (536, C + 4)], 1, a, b, 'Enamel', SKIN); m.box((X0 - 12, s * (W + T + 2), 238), (573, s * (W + T + 3), 252), 'Enamel', STRIPE, .3, along=0); y = s * (W + T + 2); screws(m, [(x, y, z) for z in (232, 258, 366) for x in range(350, 570, 12) if not 357 < x < 423], (0, s, 0), .5, SKIN); m.tube([(352, y, 215), (352, y + s * 6, 219), (352, y + s * 6, 340), (352, y, 344)], 1.5, 'Chrome', seg=8); m.tube([(428, y, 215), (428, y + s * 6, 219), (428, y + s * 6, 270), (428, y, 274)], 1.5, 'Chrome', seg=8)
    n = Model('Engine_Nose')
    def f(u, v, up=0.): a = 2 * v - 1; x = 571 + 215 * u; w = 150 - 62 * u ** 2.6; k = abs(a) ** 3.2; return (x, w * a, 282 - 62 * u ** 2.2 - 95 * k * (1 - .1 * u) + up)
    n.sheet(f, 24, 40, 'Enamel', SKIN, size=(215, 330)); n.sheet(lambda u, v: f(.12 + .8 * u, .27 + .46 * v, .4 + 5.2 * (max(0, 1 - (2 * v - 1) ** 2) * min(1, 5 * u, 5 * (1 - u))) ** .6 * (.75 + .25 * math.sin(7 * u + 4 * v))), 30, 26, 'Snow', size=(170, 140)); return m, n

def windscreen():
    m = lean(Model('Engine_Frames')); g = lean(Model('Engine_Glass')); f = lean(Model('Engine_Frost')); st = (.36, .40, .36); L_ = TALL
    m.box((-6, -W, -5), (7, W, .6), 'Steel', st, 1, along=1); m.box((-5, -W, L_ - .5), (7, W, L_ + 5), 'Steel', st, 1, along=1); m.box((-5, -6, 0), (7, 6, L_), 'Steel', st, 1.4, seg=3, along=2)
    for s in (-1, 1):
        y0, y1 = s * 6, s * 111; m.box((-5, s * 111, 0), (7, s * (W + 6), L_), 'Enamel', SAGE, 1.2, along=2)
        P = [(s * 6, 0), (s * 111, 0), (s * 111, L_), (s * 6, L_)]; m.tube(curve([(-.2, y0 + s * 2.2, 3)] + [(-.2, y0 + s * 2.2, L_ - 5), (-.2, y0 + s * 5, L_ - 2.2), (-.2, y1 - s * 5, L_ - 2.2), (-.2, y1 - s * 2.2, L_ - 5), (-.2, y1 - s * 2.2, 5), (-.2, y1 - s * 5, 2.2), (-.2, y0 + s * 5, 2.2)], 1), 1.6, 'Plain', RUB, seg=8, closed=True)      # rubber
        screws(m, [(-5, s * (117 if i % 2 else 134), z) for i, z in enumerate(np.linspace(8, L_ - 8, 8))], (-1, 0, 0), .6)
        g.box((-.35, y0, 0), (.35, y1, L_), 'Glass', bevel=0)
        # frost: thick in the corners, clear where the blade runs. The blade turns about a point at the head of the pane
        c = np.array((s * 58, L_ - 4)); k = 40; far = 66
        for i in range(k):
            Q = []
            for t in (i / k, (i + 1) / k):
                a = math.radians(-62 + 124 * t); d = np.array((math.sin(a), -math.cos(a))); e = min([q for q in ((y1 - c[0]) / d[0] if d[0] else 9e9, (y0 - c[0]) / d[0] if d[0] else 9e9, -c[1] / d[1] if d[1] else 9e9) if q > 0]); p = c + d * min(e, far * (1 + .02 * math.sin(40 * t))); q = c + d * e; Q += [p, q]
            U = lambda p: ((abs(p[0]) - 6) / 105 * .98 + .01, p[1] / L_ * .9 + .01); q = [Q[0], Q[1], Q[3], Q[2]]
            if math.dist(q[0], q[1]) > .4 or math.dist(q[2], q[3]) > .4: f.add([(-.6, *p) for p in q], [[0, 1, 2, 3]], 'Frost', uv=[[U(p) for p in q]])
        for a in (-62, 62):       # the two upper corners beside the sweep
            d = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)))); wall_ = y1 if d[0] * s > 0 else y0; t = (wall_ - c[0]) / d[0]; q = [c, c + d * t, np.array((wall_, L_)), np.array((c[0], L_))]; f.add([(-.6, *p) for p in q], [[0, 1, 2, 3]], 'Frost', uv=[[U(p) for p in q]])
    for y0, y1, z0, z1 in ((-W - 13, W + 13, L_ + 2, L_ + 40), (-W - 13, -111, -5, L_ + 2), (111, W + 13, -5, L_ + 2), (-5, 5, -2, L_ + 2), (-W - 13, W + 13, -14, -1)): m.box((7, y0, z0), (9, y1, z1), 'Enamel', SKIN, .8, along=1 if y1 - y0 > 60 else 2)
    for q in (m, g, f): q.at()
    for s in (-1, 1):
        a, b, c, d = SIDEWIN
        for x0, x1, y in ((a + 3, 487, W + 3.4), (489, b - 3, W + 6.6)): g.box((x0, s * (y - .3), c + 3), (x1, s * (y + .3), d - 3), 'Glass', bevel=0); q = [(x0, s * (y - .7), c + 3), (x1, s * (y - .7), c + 3), (x1, s * (y - .7), d - 3), (x0, s * (y - .7), d - 3)]; f.card(q if s < 0 else [q[1], q[0], q[3], q[2]], 'Frost', (.02, .02, .98, .98))
    k = Model('Engine_SillSnow'); lean(k)       # what the blades pushed aside
    for s in (-1, 1): k.sheet(lambda u, v: (.5 + 7 * v * (1 - .3 * v), s * (7 + 103 * u), max(0, (3 + 9 * abs(2 * u - 1) ** 3 + 1.2 * math.sin(11 * u + s)) * (1 - v) ** .6)), 34, 6, 'Snow', size=(103, 14))
    k.at()
    w = Model('Engine_Wiper'); w.at((0, 0, 0), (0, TILT, 0))         # zero is the pivot in the frame; it is parked along the head of the glass, out of the faces, and turns about the axis square to it (62 to 124 degrees further on it wipes)
    w.at((0, 0, 0), (0, TILT + 90, 0)); w.lathe([[2.4, -4], [2.4, 1.5], [1.6, 2.4], [.1, 2.6]], 'Steel', (.3, .3, .3), seg=14); w.at((0, 0, 0), (0, TILT, 0)); a = math.radians(-84)
    P = lambda l, o=0.: (1.7 + o, l * math.sin(a), -l * math.cos(a)); w.tube([P(-3), P(24, .8), P(31)], [1.0, .7, .5], 'Steel', (.25, .25, .25), seg=7); q = [P(l) for l in np.linspace(13, 48, 9)]; w.tube([(x + .6, y, z) for x, y, z in q], .55, 'Steel', (.3, .3, .3), seg=6); w.tube([(x - .55, y, z) for x, y, z in q], .5, 'Plain', DARK, seg=5); w.at()

def doors():
    m = Model('Engine_SideDoor'); w, h = 58.6, 180         # zero: hinge on the floor; it runs to +x, its inside looks to -y
    for x0, x1, z0, z1 in ((0, 11, 0, h), (w - 11, w, 0, h), (11, w - 11, 0, 90), (11, w - 11, 150, h)): m.box((x0, 0, z0), (x1, 4, z1), 'Enamel', SAGE if z1 > 95 and z0 > 80 else (.24, .31, .25), .5, along=2)
    for x0, x1, z0, z1 in ((0, 11.4, 0, h), (w - 11.4, w, 0, h), (11, w - 11, 0, 90.4), (11, w - 11, 149.6, h)): m.box((x0, 3.9, z0), (x1, 5, z1), 'Enamel', SKIN, .4, along=2)
    m.box((8, -.7, 8), (w - 8, 0, 82), 'Enamel', (.20, .27, .22), .6, along=2); m.box((11, 1.6, 90), (w - 11, 2.2, 150), 'Glass', bevel=0); m.card([(11, 1.3, 90), (w - 11, 1.3, 90), (w - 11, 1.3, 150), (11, 1.3, 150)], 'Frost', (.02, .02, .98, .98))
    m.tube(curve([(12.4, 0, 94), (12.4, 0, 146), (15, 0, 148.6), (w - 15, 0, 148.6), (w - 12.4, 0, 146), (w - 12.4, 0, 94), (w - 15, 0, 91.4), (15, 0, 91.4)], 1), 1.3, 'Plain', RUB, seg=7, closed=True)
    m.box((w - 9.6, -1.4, 76), (w - 3, 0, 92), 'Steel', (.5, .5, .47), .4); m.at((w - 6.4, -1.4, 86), (90, 0, 0)); m.lathe([[1.5, 0], [1.4, 3]], 'Chrome', seg=12); m.at(); m.tube(curve([(w - 6.4, -4, 86), (w - 12, -4.4, 85.5), (w - 19, -4, 85)], 4), .95, 'Chrome', BRASS, seg=8)
    for z in (22, 90, 156): m.tube([(-.4, .4, z), (-.4, .4, z + 10)], 1, 'Steel', (.45, .46, .43), seg=8)
    screws(m, [(x, -.1, z) for x in (3, w - 3) for z in (6, 40, 110, 140, 172)], (0, -1, 0))
    n = Model('Engine_NoseDoor')         # zero: hinge at the foot; it runs to +y, looks to -x
    n.box((-1.6, 0, 0), (2.6, 53, 72.6), 'Enamel', MOSS, 1.4, seg=3, along=2); n.box((-2.6, 5, 5), (-1.6, 48, 67), 'Enamel', (.12, .18, .14), 1, along=2); [n.tube([(-2.4, -.4, z), (-2.4, -.4, z + 8)], 1.1, 'Steel', (.45, .46, .43), seg=8) for z in (9, 56)]; [n.box((-3, 0, z + 1), (-1.4, 10, z + 7), 'Steel', (.32, .35, .31), .3) for z in (9, 56)]
    n.at((-2.6, 44, 36), (0, -90, 0)); n.lathe([[4, 0], [4, .8], [1.4, 1.2], [1.4, 4]], 'Steel', (.45, .45, .42), seg=16); n.at(); n.tube([(-6.6, 44, 30), (-6.6, 44, 42)], 1.1, 'Chrome', seg=8); n.box((-3, 14, 48), (-2.7, 38, 58), 'Plain', DARK, .05)
    b = Model('Engine_BackDoor'); w, h = 66.6, 182         # zero: hinge; it runs to +y, its cab side looks to +x
    for y0, y1, z0, z1 in ((0, 10, 0, h), (w - 10, w, 0, h), (10, w - 10, 0, 112), (10, w - 10, 164, h)): b.box((-4, y0, z0), (0, y1, z1), 'Enamel', (.40, .49, .40) if z0 > 5 else (.30, .38, .31), .5, along=2)
    b.box((-.4, 7, 10), (.9, w - 7, 104), 'Enamel', (.28, .36, .29), .8, along=2); b.box((-2.4, 10, 112), (-1.8, w - 10, 164), 'Glass', bevel=0); b.tube(curve([(0, 11.4, 116), (0, 11.4, 160), (0, 14, 162.6), (0, w - 14, 162.6), (0, w - 11.4, 160), (0, w - 11.4, 116), (0, w - 14, 113.4), (0, 14, 113.4)], 1), 1.4, 'Plain', RUB, seg=7, closed=True)
    for y in (24, 33.3, 42.6): b.tube([(.9, y, 113), (.9, y, 163)], .5, 'Steel', (.4, .42, .38), seg=6)       # bars before the glass
    aft(b, 1.02, w / 2, 86, 46, 24.6, 'shut'); aft(b, 1.02, w / 2, 66, 26, 10.4, 'hot'); b.box((.0, w - 9, 84), (1.4, w - 2.4, 100), 'Steel', (.5, .5, .47), .4); b.tube(curve([(1, w - 5.6, 94), (5, w - 5.6, 94), (5.4, w - 9, 93.6), (5, w - 18, 93)], 4), 1, 'Chrome', BRASS, seg=8); [b.tube([(.6, -.4, z), (.6, -.4, z + 10)], 1.1, 'Steel', (.45, .46, .43), seg=8) for z in (18, 88, 158)]; screws(b, [(0, y, z) for y in (4, w - 4) for z in (8, 44, 70, 124, 150, 176)], (1, 0, 0))

def bulkhead():
    """The two grilles of the bulkhead and what hangs on it. The engine's heat comes through them."""
    m = Model('Engine_Bulkhead'); g = (.36, .45, .37)
    for s in (-1, 1):
        a, b = (52, 122) if s > 0 else (-122, -52)
        for y0, y1, z0, z1 in ((a - 4, b + 4, 224, 229), (a - 4, b + 4, 303, 308), (a - 4, a + 1, 228, 304), (b - 1, b + 4, 228, 304), ((a + b) / 2 - 1.5, (a + b) / 2 + 1.5, 228, 304)): m.box((X0 - 12, y0, z0), (X0 + 1.6, y1, z1), 'Enamel', g, .6, along=1 if y1 - y0 > 10 else 2)
        for i in range(9): z = 233 + 8.2 * i; m.at((X0 - 6, 0, z), (0, 38, 0)); m.box((-5, a, -.35), (5, b, .35), 'Enamel', tuple(q * (.9 + .02 * i) for q in g), .2, along=1)
        m.at(); screws(m, [(X0 + 1.6, y, z) for y in (a - 1.5, (a + b) / 2, b + 1.5) for z in (226.5, 305.5)], (1, 0, 0), .7)
    # over the right one: the breaker box, its cable, the builder's plate. Over the left one: hooks
    m.box((X0, 56, 318), (X0 + 11, 118, 372), 'Steel', (.30, .33, .30), 1, seg=3, along=2); m.box((X0 + 11, 59, 321), (X0 + 12.4, 115, 369), 'Steel', (.34, .37, .33), .7, along=2); aft(m, X0 + 12.6, 80, 352, 30, 15, 'plate'); aft(m, X0 + 12.55, 101, 334, 20, 8, 'hot')
    for y in (66, 78, 90): m.tube([(X0 + 5, y, 372), (X0 + 5, y, 388)], 1.3, 'Steel', (.42, .44, .40), seg=8)
    for z in (330, 360): m.tube([(X0 + 12, 56.4, z), (X0 + 12, 56.4, z + 8)], .9, 'Steel', (.5, .5, .47), seg=7)
    m.box((X0 + 12, 111, 340), (X0 + 14.4, 113.6, 352), 'Chrome', bevel=.5); m.box((X0, -122, 332), (X0 + 1.6, -56, 338), 'Plain', (.20, .12, .065), .5, along=1)
    for y in (-112, -89, -66): m.tube(curve([(X0 + 1.6, y, 336), (X0 + 7, y, 334), (X0 + 9, y, 338)], 4), .6, 'Steel', (.5, .5, .47), seg=6)
    # a fire extinguisher in its strap, beside the door
    m.at((X0 + 9, 45, F + 26)); m.lathe([[5.6, 0], [6.4, 1], [6.4, 32], [5, 36.4], [2.4, 38.6], [2, 41]], 'Enamel', (.40, .03, .025), seg=24); m.box((-2, -1.4, 41), (2, 6, 43.4), 'Steel', (.1, .1, .1), .4); m.tube([(0, 0, 41), (0, 0, 45), (0, 7, 47.6)], .9, 'Steel', (.5, .5, .5), seg=7); m.tube(curve([(0, -1.6, 42), (3, -7, 40), (5, -7.6, 26), (4, -6.6, 12)], 5), .9, 'Plain', DARK, seg=7); m.lathe([[6.5, 15], [6.7, 15.4], [6.7, 17.6], [6.5, 18]], 'Steel', (.4, .4, .4), seg=24, cap=False); m.at(); m.box((X0, 41, F + 40), (X0 + 3, 49, F + 45), 'Steel', (.4, .4, .4), .4)

def engine():
    """What stands behind the bulkhead: the end of the generator, two rows of covers, the exhaust between them, dull red."""
    m = Model('Engine_Motor'); g = (.17, .19, .17); D = (.055, .056, .052)
    for q0, q1, t in (((40, -W, F - 4), (X0 - 12, W, F), D), ((34, -W, F), (40, W, C), D), ((40, -W - 10, F), (X0 - 12, -W, C), (.10, .11, .10)), ((40, W, F), (X0 - 12, W + 10, C), (.10, .11, .10)), ((34, -W - 10, C), (X0 - 12, W + 10, C + 8), D)): m.box(q0, q1, 'Enamel', t, 0)
    m.at((258, 0, 262), (0, 90, 0)); m.lathe([[1, 0], [48, 0], [52, 4], [52, 34], [46, 38], [30, 40], [30, 44], [10, 46], [.1, 46]], 'Enamel', g, seg=40); [m.at((258, 0, 262), (0, 90, 0)) and m.tube([(49 * math.cos(a), 49 * math.sin(a), 34), (49 * math.cos(a), 49 * math.sin(a), 37)], 1.8, 'Steel', (.3, .3, .28), seg=6) for a in np.linspace(0, 6.283, 13)[:-1]]; m.at()
    m.box((70, -46, F), (258, 46, 300), 'Enamel', g, 3)
    for s in (-1, 1):
        for i in range(7): m.at((84 + 25 * i, s * 34, 304), (-s * 32, 0, 0)); m.box((-11, -17, 0), (11, 17, 13), 'Enamel', (.21, .235, .21), 3, seg=3); m.box((-2, -18.6, 5), (2, 18.6, 7.6), 'Steel', (.4, .4, .37), .5)
        m.at(); m.tube([(70, s * 60, 290), (300, s * 60, 290), (330, s * 74, 290)], 4, 'Steel', (.33, .22, .13), seg=10); m.tube([(70, s * 122, 372), (342, s * 122, 372)], 5.5, 'Steel', (.40, .40, .37), seg=10)
    # the exhaust: a long box of steel, glowing at its joints; it goes up through the roof
    m.box((78, -9, 318), (262, 9, 338), 'EngineWarm', bevel=2.5); [m.box((90 + 25 * i, -11, 316), (96 + 25 * i, 11, 340), 'Steel', (.16, .10, .07), 1) for i in range(7)]; [m.box((97.5 + 25 * i, -9.6, 319), (99.6 + 25 * i, 9.6, 338.6), 'EngineHot', bevel=.4) for i in range(7)]
    m.tube(curve([(262, 0, 328), (284, 0, 330), (292, 0, 346), (292, 0, 400)], 6), 9, 'EngineWarm', seg=16); [m.tube([(292, 0, z), (292, 0, z + 3)], 11.5, 'Steel', (.16, .10, .07), seg=16) for z in (352, 384)]; m.tube([(292, 0, 358), (292, 0, 360)], 9.6, 'EngineHot', seg=16)

# ---------------------------------------------------------------- what the engineer holds
PIVOT = (492, 46.6, 270)
def stand():
    """The stand between the seats: throttle on its right cheek, the two brake valves on it."""
    m = Model('Engine_Stand'); g = (.20, .215, .20); m.box((472, 25, F), (511, 48, F + 5), 'Steel', (.15, .15, .15), .8); m.extrude([(478, F + 4), (507, F + 4), (507, 284), (502, 288), (484, 288), (478, 282)], 1, 28, 46, 'Enamel', g); m.box((476.6, 27, 281), (508.4, 47, 283), 'Steel', (.5, .5, .47), .5, along=0)
    x, y, z = PIVOT; port(m, x, y - .3, z + 2.4, 19.8, 19.8, 'notch'); screws(m, [(x + a, y - .4, z + 2.4 + b) for a in (-9, 9) for b in (-9, 9)], (0, 1, 0), .5); port(m, x, y - .3, 252, 16, 4, 'reverser')
    m.box((480, 46, 216), (505, 46.9, 246), 'Enamel', tuple(.85 * q for q in g), .5); screws(m, [(a, 46.9, b) for a in (482, 503) for b in (219, 243)], (0, 1, 0), .5)
    for (a, b, c), k in (((496, 37, 288), 'l_brake'), ((468, 37, 262), 'l_engine')):       # the valves: turned bodies with flanges and pipes
        m.at((a, b, c)); m.lathe([[7, -12 if c < 280 else 0], [7, -3], [8.4, -2], [8.4, 1], [6.6, 2], [6, 6], [4.4, 8], [3, 8.6], [3, 10]], 'Steel', (.34, .35, .33), seg=26); [m.tube([(7.4 * math.cos(t), 7.4 * math.sin(t), 1), (7.4 * math.cos(t), 7.4 * math.sin(t), 2.4)], .8, 'Steel', (.5, .5, .47), seg=6) for t in np.linspace(.3, 6.58, 7)[:-1]]; m.at()
    m.tube(curve([(468, 37, 252), (468, 37, 240), (474, 37, 232), (479, 37, 232)], 4), 2, 'Steel', (.42, .30, .20), seg=9); m.box((474, 30, 252), (480, 44, 258), 'Steel', (.34, .35, .33), .6)
    for y0 in (30.5, 37, 43.5): m.tube(curve([(506, y0, 226), (514, y0, 224), (524, y0 - 3, 214), (546, y0 - 4, 212)], 5), 1.5, 'Steel', (.42, .30, .20), seg=8)
    t = Model('Engine_Throttle'); a = math.radians(-72 + 16 * 5)       # zero: its pivot; it turns about y. It stands on the fourth notch
    t.at((0, 0, 0), (-90, 0, 0)); t.lathe([[3.4, -.2], [3.4, 1.4], [1.6, 2.2], [1.2, 3.2]], 'Steel', (.5, .5, .47), seg=18); t.at((0, 0, 0), (0, math.degrees(a), 0)); t.tube([(0, 1.6, -3), (0, 1.8, 13), (0, 4, 20), (0, 5, 24)], [1.3, 1.0, 1.0, 1.0], 'Steel', (.55, .55, .52), seg=9); t.tube([(0, 4, 23.6), (0, 15, 24.2)], .9, 'Steel', (.55, .55, .52), seg=8); t.tube(curve([(0, 5.6, 23.7), (0, 9, 24), (0, 13, 24.1), (0, 16.2, 24.3)], 4), curve([1.4, 2.0, 1.9, 1.3], 4), 'Plain', (.20, .02, .018), seg=12); t.at()
    v = Model('Engine_Reverser'); v.at((0, 0, 0), (-90, 0, 0)); v.lathe([[2, 0], [2, 1.4], [.1, 1.8]], 'Steel', (.5, .5, .47), seg=14); v.at(); v.tube([(0, 1.4, 0), (3.4, 2, 7.4)], .8, 'Steel', (.55, .55, .52), seg=7); v.ball((3.6, 2, 8.4), 1.7, 'Plain', DARK, seg=12, rings=8)
    for n, l, k in (('Engine_BrakeTrain', 23, (.40, .035, .025)), ('Engine_BrakeEngine', 17, DARK)):       # zero: the head of the valve; they turn about z and stand on release
        b = Model(n); b.lathe([[2.8, 0], [3.1, .4], [3.1, 2.6], [2, 3.6], [.1, 4]], 'Chrome', BRASS, seg=18); b.tube(curve([(0, 0, 1.6), (-l * .4, 0, 2.2), (-l * .7, 0, 3.6), (-l, 0, 3.8)], 4), 1.0, 'Chrome', BRASS, seg=9); b.tube([(-l + 1, 0, 3.8), (-l, 0, 10)], [1.0, .9], 'Chrome', BRASS, seg=8); b.tube(curve([(-l + .8, 0, 5), (-l + .4, 0, 7), (-l, 0, 10), (-l - .2, 0, 12)], 4), curve([1.3, 1.8, 1.7, 1.2], 4), 'Plain', k, seg=11)

GAUGES = [('main', 43, 12.5, 132), ('pipe', 57.2, 12.5, 88), ('speed', 78, 21, 25), ('cylinder', 98.8, 12.5, 6), ('load', 113, 12.5, 640), ('water', 127.2, 12.5, 171)]
GX, GZ = 534, 270.5
def desk():
    m = Model('Engine_Desk'); g = (.20, .215, .20); m.extrude([(554, F + 6), (536, F + 6), (522, 250), (508, 250), (506.6, 252), (508, 255), (554, 255)], 1, 32, 137, 'Enamel', g); m.box((GX, 34, 254), (554, 136, 282.4), 'Enamel', g, 1.4, seg=3, along=1); m.at((GX, 78, GZ), (0, 90, 0)); m.lathe([[11.8, 0], [12.4, .6], [12.4, 18]], 'Enamel', g, seg=36, cap=False); m.at()
    m.box((GX - 1.0, 36, 255.2), (GX, 134, 256.4), 'Steel', (.5, .5, .47), .2, along=1)
    for k, y, d, v in GAUGES:
        m.at((GX, y, GZ), (0, -90, 0)); m.lathe([[d / 2 + .1, 0], [d / 2 + 1.1, 0], [d / 2 + 1.1, 1.0], [d / 2 + .5, 1.7], [d / 2 - .1, 1.4], [d / 2 - .1, .3]], 'Chrome', (.62, .62, .58), seg=36, cap=False); m.at(); fore(m, GX - .35, y, GZ, d, d, k)
        lo, hi = DIALS[k][:2]; a = math.radians(-135 + 270 * (v - lo) / (hi - lo)); n = Model('Engine_Needle' + k.capitalize()); l = d / 2 * .84; q = lambda s, o=0.: (-.9, s * math.sin(a) + o * math.cos(a), s * math.cos(a) - o * math.sin(a)); t = (.85, .30, .05) if k == 'speed' else (.86, .84, .76); e = .034 * d
        n.add([q(-l * .28, e * .8), q(-l * .28, -e * .8), q(l * .7, -e * .5), q(l, 0), q(l * .7, e * .5)], [[0, 1, 2, 3, 4]], 'Plain', t); n.add([(p[0] + .25, p[1], p[2]) for p in (q(-l * .28, e * .8), q(-l * .28, -e * .8), q(l, 0))], [[0, 1, 2]], 'Plain', DARK); n.at((-.4, 0, 0), (0, -90, 0)); n.lathe([[.09 * d / 2 + .3, 0], [.09 * d / 2 + .3, .8], [.1, 1.1]], 'Plain', DARK, seg=12); n.at(); place('Engine_Needle' + k.capitalize(), (GX - .4, y, GZ), 0, 'needle_' + k)
    # a hood over the dials with two small lamps under it
    m.box((GX - 3.4, 35, 282), (GX + 8, 66, 283), 'Steel', (.18, .19, .18), .4, along=1); m.box((GX - 3.4, 90, 282), (GX + 8, 135, 283), 'Steel', (.18, .19, .18), .4, along=1); [m.tube([(GX - 2, a, 281.3), (GX - 2, b, 281.3)], .6, 'EngineGauge', seg=8) for a, b in ((44, 56), (106, 120))]
    m.box((506.4, 33, 251), (507.6, 136, 254), 'Steel', (.55, .55, .5), .4, along=1)
    # over the glass: switches, the radio with its handset, the card of the bridges
    o = Model('Engine_Overhead'); o.box((524, 38, 366), (531, 122, 385), 'Steel', (.18, .19, .18), .8, along=1); fore(o, 523.9, 80, 374.6, 80, 14, 'switches')
    for i in range(8): y = 45 + 10 * i; on = i in (0, 2, 3, 5, 6); o.at((523.8, y, 374.2), (0, -90, 0)); o.lathe([[1.6, 0], [1.6, .4], [.8, .8]], 'Chrome', seg=12, cap=False); o.at(); o.tube([(523.6, y, 374.2), (520.6, y, 374.2 + (1.5 if on else -1.5))], [.5, .75], 'Chrome', seg=7)
    o.box((502, -34, 379), (524, -2, 392), 'Plain', (.030, .031, .034), 1, seg=3); fore(o, 501.8, -20, 386, 16, 4.8, 'lcd'); [(o.at((502, y, 385.4), (0, -90, 0)), o.lathe([[1.7, 0], [1.6, 1.6], [.1, 1.8]], 'Plain', (.06, .06, .065), seg=14)) for y in (-8, -4.4)]; o.at(); [o.box((501.6, -33 + 1.4 * i, 380), (502.2, -32.4 + 1.4 * i, 382), 'Plain', DARK, .05) for i in range(20)]; [o.box((506, y, 391), (520, y + 1.6, C + .2), 'Steel', (.4, .4, .38), .2) for y in (-33, -4.6)]
    o.box((500, -40, 374), (505, -36, 390), 'Plain', (.030, .031, .034), 1.2, seg=3); th = np.linspace(0, 1, 150); o.tube([(503 + 1.1 * math.cos(150 * t) - 6 * math.sin(math.pi * t), -38 + 22 * t + 1.1 * math.sin(150 * t), 374 - 17 * math.sin(math.pi * t) + 4 * t) for t in th], .3, 'Plain', DARK, seg=5)
    fore(o, 529.6, -70, 375, 27, 22, 'cards'); [o.box((529.2, -70 + s * 11 - 3, 383), (529.5, -70 + s * 11 + 3, 387), 'Plain', (.46, .44, .36), .05) for s in (-1, 1)]
    h = Model('Engine_Horn')          # zero: where the cord leaves the ceiling
    h.lathe([[2, 0], [2, -.6], [.6, -1.4]], 'Steel', (.5, .5, .47), seg=12); h.tube(curve([(0, 0, 0), (.4, .3, -14), (0, 0, -29)], 5), .35, 'Wool', (.40, .33, .20), seg=6); h.at((0, 0, -29), (6, 0, 0)); h.tube(curve([(0, -5.6, -1), (0, -3, -1), (0, 3, -1), (0, 5.6, -1)], 3), curve([1.2, 1.6, 1.6, 1.2], 3), 'Plain', (.22, .11, .05), seg=10); h.at()

def seat():
    """Worn brown leather cloth on a post; tape over a tear. Zero: the post on the floor; looks to +x. The seat is 50 high."""
    m = Model('Engine_Seat'); v = (.34, .52, .40); st = (.26, .27, .25); m.lathe([[15, 0], [15, 1.4], [5, 3], [4, 5], [4, 36], [9, 38], [9, 40]], 'Steel', st, seg=22); [m.tube([(12 * math.cos(a), 12 * math.sin(a), 1.4), (12 * math.cos(a), 12 * math.sin(a), 2.4)], 1.1, 'Steel', (.45, .45, .42), seg=6) for a in np.linspace(.6, 6.88, 5)[:-1]]
    v = (.17, .60, .48); m.box((-21, -21, 39), (21, 21, 41.4), 'Steel', st, .8); cushion(m, (0, 0, 46), (24, 23.6, 5.2), 'Vinyl', v, dents=((-2, 0, 13, 1.8), (6, 9, 6, .6)), nu=40, nv=18)
    m.at((-24, 0, 50), (0, -9, 0)); cushion(m, (0, 0, 26), (4.6, 21.6, 23), 'Vinyl', v, nu=32, nv=18, p=.30); m.box((-6.6, -18, 6), (-4.8, 18, 44), 'Steel', st, .8); [m.tube([(-5, s * 13, 8), (-4, s * 13, -8), (6, s * 13, -10)], 1.4, 'Steel', st, seg=8) for s in (-1, 1)]
    m.box((4.6, -13, 17), (5.6, -1, 21.6), 'Plain', (.30, .31, .31), .3); m.box((4.8, -10, 13), (5.75, -5.6, 26), 'Plain', (.32, .33, .33), .3); m.at()
    for s in (-1, 1): m.tube(curve([(-24, s * 23, 62), (-10, s * 25.4, 66), (12, s * 25.4, 66)], 4), 1.3, 'Steel', st, seg=8); cushion(m, (-1, s * 25.4, 68), (13, 3, 2), 'Vinyl', tuple(.8 * q for q in v), nu=22, nv=10); m.tube([(8, s * 25.4, 66), (8, s * 21, 41)], 1.1, 'Steel', st, seg=7)
    b = Model('Engine_Cover')         # a blanket over the back of the other seat
    def f(u, v):
        s = -30 + 92 * u; y = (v - .5) * 38; fold = 1.1 * math.sin(v * 15 + 1.4 * u) + .6 * math.sin(v * 31 + 2)
        if s < 0: return (-31.5 + .9 * fold - .05 * s, y * (1 + .06 * math.sin(s * .1)), 98 + s)
        if s < 14: a = math.pi * s / 14; return (-28.6 - 5.2 * math.cos(a), y, 98 + 4 * math.sin(a) + .3 * fold)
        d = s - 14; return (-22.6 + .5 * fold + .17 * d if d < 40 else -15.8 + (d - 40), y * (1 + .1 * math.sin(d * .06)), 98 - d if d < 38 else 55.5 + .5 * fold + max(0, 4 - (d - 38)))
    b.sheet(f, 60, 34, 'Plaid', (.55, .62, .62), size=(92, 44)); b.tube([f(0, i / 24) for i in range(25)], .5, 'Wool', (.10, .02, .02), seg=5)

def glove(m, at, rot, s, t):
    """A leather work glove, lying on its palm, fingers to +x. s: which hand."""
    o = Matrix.Translation(at) @ R(rot).to_4x4(); m.M = o; m.ball((0, 0, 2.2), (6, 5, 2.2), 'Plain', t, seg=18, rings=10)
    for i, (y, l, c) in enumerate(((-3.6, 6.8, .4), (-1.2, 8.2, .9), (1.3, 7.8, .5), (3.7, 6.0, 1.1))): m.tube(curve([(3, y * s, 2.2), (6.4, y * 1.1 * s, 2.7 + c), (3 + l, y * 1.16 * s, 1.5)], 4), curve([1.3, 1.35, .95], 4), 'Plain', t, seg=8)
    m.tube(curve([(-2, -3.6 * s, 2), (1.6, -6.4 * s, 2.2), (4.8, -7.4 * s, 1.5)], 4), curve([1.6, 1.5, 1.0], 4), 'Plain', t, seg=8); m.tube(curve([(-4, 0, 2.2), (-8, 0, 2.5), (-12.6, .4, 2.9)], 4), curve([3.0, 3.5, 4.2], 4), 'Wool', (.36, .30, .18), seg=14); m.at()

def things():
    m = Model('Engine_Heater'); g = (.30, .38, .31)         # zero: its middle on the floor, against the front wall; it blows to -x
    m.box((-13, -24, 7), (13, 24, 50), 'Enamel', g, 2.2, seg=3, along=2); [m.box((x - 1.5, y - 1.5, 0), (x + 1.5, y + 1.5, 8), 'Steel', IRON, .3) for x in (-10, 10) for y in (-20, 20)]; m.box((-13.6, -20, 13), (-12.6, 20, 38), 'Plain', DARK, .2)
    for i in range(8): m.at((-13.6, 0, 15 + 3.1 * i), (0, -34, 0)); m.box((-1.8, -20, -.25), (1.8, 20, .25), 'Steel', (.42, .45, .40), .1, along=1)
    m.at(); fore(m, -13.3, 0, 44, 18, 4.6, 'heat'); m.at((-13, 16, 44), (0, -90, 0)); m.lathe([[2.4, 0], [2.4, 1], [1.8, 2.4], [.1, 2.6]], 'Plain', DARK, seg=16); m.at(); [m.tube(curve([(4, s, 7), (4, s, 3.4), (14, s - 3, 3), (24, s - 4, 3)], 4), 1.8, 'Steel', (.42, .30, .20), seg=8) for s in (-26, -30)]; [m.box((-9 + 4 * i, -18, 49.9), (-7 + 4 * i, 18, 50.3), 'Plain', DARK, .1) for i in range(5)]
    d = Model('Engine_Things'); glove(d, (517, 60, 255.1), (0, 0, -28), 1, (.42, .27, .13)); glove(d, (523, 73, 255.3), (0, 0, 14), -1, (.40, .255, .125))       # his gloves, off, within reach
    d.at((516, 108, 255.1), (0, 0, 78)); d.box((-9, -6.4, 0), (9, 6.4, 1.3), 'Plain', (.05, .055, .05), .4); d.box((-8.7, -6.1, 1.2), (8.7, 6.1, 1.7), 'Plain', (.62, .59, .48), .1); d.tube([(-6, 7, 1), (7, 7.6, 1)], .4, 'Plain', (.50, .30, .04), seg=6); d.at()
    # phone in a clip on the stand, its map still knows where they are
    d.at((507.6, 29, 297), (0, -24, 0)); d.box((0, -3.9, -7.6), (.9, 3.9, 7.6), 'Plain', DARK, .35, seg=3); fore(d, -.05, 0, 0, 7.0, 14.2, 'phone'); d.box((.9, -1, -9), (2, 1, -4), 'Plain', (.05, .05, .055), .3); d.at(); d.tube(curve([(508, 29, 289), (512, 29, 286), (510, 30, 282), (506, 30, 280)], 4), .7, 'Plain', (.05, .05, .055), seg=6)
    # a towel pushed into the gap below the left door; a rag round a pipe; mittens on the heater
    n = 40; d.sheet(lambda u, v: (360 + 60 * u, -W + 7 + (4.4 + .8 * math.sin(9 * u)) * math.cos(6.283 * v) + 1.6 * math.sin(5 * u), F + 4 + (3.9 + .9 * math.sin(14 * u + 1) + .5 * math.sin(29 * u + 6 * v)) * math.sin(6.283 * v)), 40, 14, 'Wool', (.34, .30, .24), size=(60, 30)); [d.ball((x, -W + 7.4, F + 4), (1.6, 4, 3.6), 'Wool', (.30, .26, .21), seg=12, rings=8) for x in (360.6, 419.4)]
    for s in (-1, 1): d.at((536 + 1.6 * s, -96 + 9 * s, F + 51.6), (0, 0, 172 + 9 * s)); d.ball((0, 0, 1.2), (7.4, 4.4, 1.7), 'Wool', (.42, .06, .05), seg=16, rings=8); d.ball((1.6, 4.6 * s, 1.1), (3.4, 1.7, 1.3), 'Wool', (.42, .06, .05), seg=10, rings=6); d.tube([(-6, 0, 1.4), (-10.4, 0, 1.5)], [2.9, 3.1], 'Wool', (.62, .58, .48), seg=12)
    d.at()
    t = Model('Engine_Thermos'); t.lathe([[4.4, 0], [4.7, .5], [4.7, 21], [4.2, 23], [3.5, 24]], 'Enamel', (.07, .15, .11), seg=26); t.lathe([[4.8, 2], [4.8, 3]], 'Chrome', seg=26, cap=False); t.lathe([[3.9, 23.6], [4.1, 24], [4, 30.4], [3.2, 31], [.1, 31]], 'Chrome', (.66, .66, .62), seg=24); t.tube(curve([(0, 4.4, 19), (0, 8.4, 18), (0, 8.8, 11), (0, 4.6, 7)], 5), .75, 'Plain', DARK, seg=8)
    c = Model('Engine_Cup'); c.lathe([[3.4, 0], [3.8, .3], [4.1, 7.4], [3.9, 7.4], [3.6, .8], [.1, .7]], 'Chrome', (.66, .66, .62), seg=24, cap=False); c.lathe([[3.8, 5.4], [.1, 5.4]], 'Plain', (.030, .014, .007), seg=20, cap=False)
    # lamp in the ceiling: a cage of wire round a small bulb
    l = Model('Engine_Lamp'); l.lathe([[7, 0], [7, -1.4], [5, -2.4]], 'Steel', (.5, .52, .46), seg=22); l.lathe([[3.4, -2.2], [4.2, -4.4], [3.4, -7], [1.6, -8.4], [.1, -8.7]], 'EngineDome', seg=18, cap=False); [l.tube(curve([(5.6 * math.cos(a), 5.6 * math.sin(a), -2), (6 * math.cos(a), 6 * math.sin(a), -6), (2.4 * math.cos(a), 2.4 * math.sin(a), -10.4), (0, 0, -10.8)], 4), .28, 'Steel', (.5, .52, .46), seg=5) for a in np.linspace(0, 6.283, 7)[:-1]]
    # wet soles from the left door, blown snow at its foot
    w = Model('Engine_Wet'); z = F + 1.5
    for i, (x, y, a) in enumerate(((388, -96, 80), (394, -76, 96), (404, -44, 60), (414, -28, 20), (440, -20, -6), (462, -29, 8))): flat(w, x, y, (z if -47 < y < 25 else F + .2) + .02 * i, 10, 24, 'print', a - 0)
    flat(w, 392, -112, F + .15, 46, 34, 'wet', 40); flat(w, 505, -100, F + .16, 30, 24, 'wet', 200)
    s = Model('Engine_Blown'); s.sheet(lambda u, v: (366 + 50 * u, -W + 11 + 26 * v * (.7 + .3 * math.sin(7 * u)), F + max(-.4, 3.2 * (1 - v) ** 1.6 * math.sin(math.pi * u) ** .6 - .35)), 24, 10, 'Snow', size=(50, 26))
    p = Model('Engine_Pipes')          # conduits along the corners, a small fan on the left post
    for s in (-1, 1): p.tube(curve([(X0 + 5, s * 127, 384), (X0 + 9, s * 127, 386), (520, s * 127, 384), (527, s * 127, 379), (527, s * 127, 364)], 3), 1.2, 'Steel', (.42, .45, .40), seg=8); [p.box((x - 1.4, s * 124.6, 384), (x + 1.4, s * 129.6, 390), 'Steel', (.4, .42, .38), .3) for x in (400, 470)]
    p.tube(curve([(X0 + 4, -132, F), (X0 + 4, -132, 300), (X0 + 4, -132, 380)], 3), 2.4, 'Steel', (.42, .30, .20), seg=10); p.at((522, 0, 379), (0, 62, 0)); p.lathe([[3, -3], [3.4, 0], [2, 1.6], [.1, 2]], 'Plain', DARK, seg=16); [p.tube([(r_ * math.cos(a), r_ * math.sin(a), z_) for a in np.linspace(0, 6.283, 25)[:-1]], .25, 'Chrome', closed=True, seg=5) for r_, z_ in ((9.4, 0), (9, 2.4), (5.6, 3.4))]; [p.tube([(2 * math.cos(a), 2 * math.sin(a), 3.6), (6 * math.cos(a), 6 * math.sin(a), 3.3), (9.4 * math.cos(a), 9.4 * math.sin(a), 1)], .18, 'Chrome', seg=4) for a in np.linspace(0, 6.283, 17)[:-1]]
    for a in (0, 2.09, 4.19): p.add([(1.6 * math.cos(a - .3), 1.6 * math.sin(a - .3), .6), (1.6 * math.cos(a + .3), 1.6 * math.sin(a + .3), 1.8), (8 * math.cos(a + .55), 8 * math.sin(a + .55), 2.0), (8.4 * math.cos(a), 8.4 * math.sin(a), 1.0), (7 * math.cos(a - .35), 7 * math.sin(a - .35), .4)], [[0, 1, 2, 3, 4]], 'Steel', (.5, .5, .47))
    p.at(); p.tube([(526, 0, 381), (531, 0, 383)], 1.4, 'Steel', (.3, .3, .3), seg=8)

SEATS = ((452, 84), (452, -84))
def build():
    shell(); skin(); windscreen(); doors(); bulkhead(); engine(); stand(); desk(); seat(); things()
    for n in ('Shell', 'Skin', 'Frames', 'Glass', 'Frost', 'SillSnow', 'Bulkhead', 'Motor', 'Stand', 'Desk', 'Overhead', 'Things', 'Wet', 'Blown', 'Pipes'): place('Engine_' + n)
    place('Engine_Nose', id='nose'); q = (TALL - 4) / TALL; [place('Engine_Wiper', (GLASS[0] + (LEAN[0] - GLASS[0]) * q + 1, y, GLASS[1] + (LEAN[1] - GLASS[1]) * q), 0, 'wiper_' + i) for y, i in ((58, 'right'), (-58, 'left'))]
    place('Engine_SideDoor', (360.7, W + 1.4, F + 2.6), 0, 'door_right'); place('Engine_SideDoor', (419.3, -W - 1.4, F + 2.6), 180, 'door_left'); place('Engine_NoseDoor', (X1 - 1, -26.5, F + 3.7), 0, 'nose_door'); place('Engine_BackDoor', (X0 - 3, -33.3, F + 2.6), 0, 'engine_door')
    place('Engine_Throttle', PIVOT, 0, 'throttle'); place('Engine_Reverser', (492, 46.4, 255.4), 0, 'reverser'); place('Engine_BrakeTrain', (496, 37, 298), 58, 'brake_train'); place('Engine_BrakeEngine', (468, 37, 272), -12, 'brake_engine'); place('Engine_Horn', (498, 118, 390.6), 0, 'horn_cord')
    place('Engine_Seat', (*SEATS[0], F), 0, 'seat_right'); place('Engine_Seat', (*SEATS[1], F), 9, 'seat_left'); place('Engine_Cover', (*SEATS[1], F), 9); place('Engine_Heater', (540, -84, F), 0, 'heater'); place('Engine_Thermos', (521, 124, 255.2), 70, 'thermos'); place('Engine_Cup', (513, 92, 255.2), 0); place('Engine_Cup', (562, -92, 286.2), 0, 'second_cup'); place('Engine_Lamp', (508, 14, C - .4), 0, 'cab_lamp')

GAME_LIGHTS = [
    light((504, 14, 372), 5, 330, (1.0, .86, .66), .1), light((548, -8, 366), 6, 420, (.90, .90, .88), 0), light((486, 88, 300), .9, 90, (1.0, .66, .32), 0),                   # the caged lamp; the glow of the dials
    light((326, 4, 352), 75, 560, (1.0, .32, .09), .7, True, to=(470, 0, 330), cone=62, flicker=.05), light((190, 74, 384), 16, 420, (1.0, .30, .08), .3), light((300, 86, 300), 26, 420, (1.0, .32, .09), .5, True, to=(470, 84, 240), cone=60),            # the engine, through the door's window and the grille
    light((800, -30, 420), 130, 900, (.62, .76, 1.0), 0, True, to=(440, 0, 300), cone=26), light((478, -330, 380), 60, 600, (.55, .68, .92), 0, False, to=(440, 0, 300), cone=30), light((500, -112, 350), 3.5, 260, (.78, .86, 1.0), 0),         # what the snow throws back from the headlight; night at the side
]
STAGE = {'on': True, 'origin': [0, 0, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-1500, -900], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [402, -28, F],
         'spots': [{'at': [452, 84, F], 'yaw': 0, 'sit': 51}, {'at': [452, -84, F], 'yaw': 0, 'sit': 51}, {'at': [396, 42, F]}, {'at': [390, -100, F]}, {'at': [390, 106, F]}, {'at': [452, 2, F]}],
         'shots': [{'from': [742, -40, 306], 'look': [430, 4, 344], 'fov': 50}, {'from': [424, 20, 362], 'look': [548, 62, 292], 'fov': 66}, {'from': [728, 96, 304], 'look': [420, 46, 354], 'fov': 34}, {'from': [574, -238, 306], 'look': [396, -10, 362], 'fov': 42}],
         'trees': {'seed': 44, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-3600, -420, 4800, 420]], 'clear': []}, 'dry': [[40, -150, 195, 556, 150, 410]], 'sound': {'wind': .45}}
BRIGHT = 1.1
SHOTS = {'near_dials': ((478, 74, 296), (536, 80, 268), 62, 1.1), 'near_stand': ((458, 78, 312), (498, 34, 284), 62, 1.1), 'near_back': ((545, 30, 345), (355, 4, 300), 78, 1.0), 'near_left': ((400, 36, 350), (540, -90, 262), 66, 1.1), 'near_track': ((372, -8, 352), (560, 6, 322), 74, 1.0)}

def small():
    """While working: smaller pictures, and no reflections of the lamps themselves."""
    import stopkit; old, one = stopkit.shot, stopkit.lamp; q = 'small' in sys.argv
    def lamp_(*a, **k): o = one(*a, **k); o.visible_glossy = False; return o
    stopkit.lamp = lamp_; stopkit.shot = lambda p, e, l, f, res, n, x: old(p, e, l, f, (640, 360) if q else res, 12 if q else n, x)
def preview():
    """Only for the pictures: snow in the headlight, rails that run off into it."""
    build(); r = np.random.default_rng(6); m = Model('Night_Flakes'); GLOW['NightFlake'] = ((.75, .85, 1.0), 1.4); V, F_ = [], []
    for i in range(1100):
        x = 600 + 1900 * r.random() ** 1.4; q = (x, r.normal(0, 60 + .22 * (x - 560)), 330 + r.normal(0, 50 + .14 * (x - 560))); e = r.uniform(.5, 1.3); l = e * r.uniform(3, 9)
        if x < 1000: continue
        k = len(V); V += [(q[0], q[1] - e / 2, q[2]), (q[0] + l, q[1] - e / 2, q[2] + l * .12), (q[0] + l, q[1] + e / 2, q[2] + l * .12 + e), (q[0], q[1] + e / 2, q[2] + e)]; F_.append([k, k + 1, k + 2, k + 3])
    m.add(V, F_, 'NightFlake'); [m.box((560, s * 74 - 3.5, -14), (4000, s * 74 + 3.5, 0), 'Steel', (.4, .4, .4), 1) for s in (-1, 1)]; place('Night_Flakes'); lamp((790, 0, 372), 9000, (1, .9, .72), 14, (2400, 0, 60), 46)
if __name__ == '__main__': small(); run({**globals(), 'build': preview})
