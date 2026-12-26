"""The greenhouse, room `greenhouse` (`s_greenhouse`): iron and glass on a low wall, a glow of green inside. Lit is what one sees until the room stands in it: plants against a glowing sheet.
python greenhouse.py look front,near,side,far [full] [lit]"""
from bkit import *
NAME = 'greenhouse'; GLOWS = {'GrowGreen': ((.16, 1.0, .30), .16), 'GrowTube': ((.55, 1.0, .62), 9.0)}
HW, L, SILL, EAVE, RIDGE = 400, 2000, 70, 230, 470; IRON_ = (.50, .55, .52)
def build():
    m = Model('Greenhouse_Shell'); s = Model('Greenhouse_Snow'); lt = Model('Greenhouse_Lit'); r = random.Random(4)
    # low wall all round, with a gap for the door
    [m.box(a, b, 'Bricks', (.95, .92, .9), .4) for a, b in (((-T, -HW - T, -24), (0, -60, SILL)), ((-T, 60, -24), (0, HW + T, SILL)), ((L, -HW - T, -24), (L + T, HW + T, SILL)), ((0, -HW - T, -24), (L, -HW, SILL)), ((0, HW, -24), (L, HW + T, SILL)))]; [m.box((-T - 3, y0, SILL), (3, y1, SILL + 5), 'Cast', (.9, .9, .85), .8) for y0, y1 in ((-HW - T - 3, -60), (60, HW + T + 3))]; [m.box((0, y - 9, SILL), (L, y + 9, SILL + 5), 'Cast', (.9, .9, .85), .8) for y in (-HW - 7, HW + 7)]
    top = lambda y: EAVE + (RIDGE - EAVE) * (1 - abs(y) / (HW + 7)); X = [i * L / 20 - 7 for i in range(21)]; X[-1] = L + 7
    for i, x in enumerate(X):
        w = 3.4 if i % 5 == 0 else 1.5
        for q in (-1, 1): m.box((x - w, q * (HW + 7) - w, SILL), (x + w, q * (HW + 7) + w, EAVE), 'Rust', IRON_, .4, 1); m.tube([(x, q * (HW + 7), EAVE), (x, 0, RIDGE)], w * 1.25, 'Rust', IRON_, 6)
    for y, z in ((-HW - 7, EAVE), (HW + 7, EAVE), (0, RIDGE), (-HW / 2, top(HW / 2)), (HW / 2, top(HW / 2)), (-HW - 7, 150), (HW + 7, 150)): m.tube([(-7, y, z), (L + 7, y, z)], 3.4 if z in (EAVE, RIDGE) else 1.6, 'Rust', IRON_, 6)
    def pane(P, k): m.add(P, [[0, 1, 2, 3]], 'Glass'); m.card(P, 'Frost') if k % 3 else None
    missing = {(3, 1), (11, -1), (12, -1), (17, 1)}
    for i in range(20):
        a, b = X[i], X[i + 1]
        for q in (-1, 1):
            y = q * (HW + 7); pane([(a, y, SILL + 5), (b, y, SILL + 5), (b, y, EAVE), (a, y, EAVE)], i + q)
            if (i, q) in missing: m.sheet(lambda u, v: (a + (b - a) * u, y * (1 - v * .5), top(y * (1 - v * .5)) + 3 + 2 * math.sin(9 * u + 5 * v)), 8, 10, 'Wool', (.10, .16, .28), size=(100, 200)); pane([(a, y / 2, top(y / 2)), (b, y / 2, top(y / 2)), (b, 0, RIDGE), (a, 0, RIDGE)], 0); continue
            pane([(a, y, EAVE), (b, y, EAVE), (b, 0, RIDGE), (a, 0, RIDGE)], i)
    for x in (-7, L + 7):
        ys = [-HW - 7 + i * (2 * HW + 14) / 8 for i in range(9)]
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            lo = 215 if x < 0 and i in (3, 4) else SILL + 5; m.box((x - 1.5, a - 1.5, lo), (x + 1.5, a + 1.5, top(a)), 'Rust', IRON_, .3, 1); m.add([(x, a, lo), (x, b, lo), (x, b, top(b)), (x, a, top(a))], [[0, 1, 2, 3]], 'Glass'); i % 2 and m.card([(x, a, lo), (x, b, lo), (x, b, top(b) if i < 4 else top(b)), (x, a, top(a))], 'Frost')
        m.tube([(x, -HW - 7, EAVE), (x, HW + 7, EAVE)], 2, 'Rust', IRON_, 6)
    m.box((-9, -106, 211), (-5, 106, 216), 'Rust', IRON_, .5); F = Face((-T, -60), 90, 120, 260, holes=[(0, 120, 0, 210)]); frame(F.on(m), 0, 120, 0, 210, -T, 1, 5, 'Rust', IRON_, bottom=False)
    for a, b in ((-101, -60), (60, 101)): m.at(); m.add([(-7, a, SILL + 5), (-7, b, SILL + 5), (-7, b, 212), (-7, a, 212)], [[0, 1, 2, 3]], 'Glass')
    double(F, 'Greenhouse_Door', (0, 120, 0, 210), (.20, .30, .25), light=60, panels=1)
    # inside, seen through wet glass: three tables with plants under tubes, a glowing sheet at the far end
    lt.at(); lt.add([(L - 20, -HW + 20, 60), (L - 20, HW - 20, 60), (L - 20, HW - 20, EAVE), (L - 20, 0, RIDGE - 20), (L - 20, -HW + 20, EAVE)], [[0, 1, 2, 3, 4]], 'GrowGreen')
    for y in (-275, 0, 275):
        lt.box((60 if y else 260, y - 70, 74), (L - 60, y + 70, 80), 'Pine', (.32, .26, .2), 0); [lt.box((x, y - 6, 206), (x + 200, y + 6, 212), 'GrowTube', bevel=0) for x in range(120 if y else 420, L - 260, 300)]
        [lt.box((x, y + q, -12), (x + 5, y + q + 5, 75), 'Pine', (.34, .28, .22), .4, 1, along=2) for x in range(280, L - 60, 240) for q in (-64, 58)]; [lt.tube([(x, y, 212), (x, y, EAVE + (RIDGE - EAVE) * (1 - abs(y) / (HW + 7)))], .4, 'Rust', IRON, 4) for x in range(130 if y else 430, L - 260, 150)]
        for i in range(150):
            x, h, k = 80 + (0 if y else 200) + i * (L - 160 - (0 if y else 200)) / 150 + r.uniform(-8, 8), r.uniform(50, 116), y + r.uniform(-52, 52); lt.tube([(x, k, 80), (x + r.uniform(-7, 7), k, 80 + h)], .7, 'Plain', (.05, .10, .03), 4)
            for j in range(14): z = 84 + h * (j + 1) / 14; a = r.uniform(0, 6.3); w = r.uniform(12, 26); d = Vector((math.cos(a), math.sin(a), r.uniform(-.9, .15))); e = Vector((-math.sin(a), math.cos(a), 0)); o = Vector((x, k, z)); lt.add([tuple(o), tuple(o + d * w * .5 + e * w * .32), tuple(o + d * w), tuple(o + d * w * .5 - e * w * .32)], [[0, 1, 2, 3]], 'Plain', tone((.09, .24, .06), r, .3))
            if r.random() < .5: lt.ball((x + 5, k + r.uniform(-8, 8), 90 + h * .5), 3.6, 'Plain', (.40, .04, .02), 8, 6)
    # the snow lies only where the glass is cold: at the eaves and on the cloth; melt water has frozen into icicles
    for q in (-1, 1):
        f = lambda u, v: (lambda x, y: (x, y, top(y) + 3 + (16 + 7 * n3(x, v * 3, q, 70)) * max(0, math.sin(math.pi * min(1, v / (.50 + .42 * n3(x, 0, q + 5, 230)))) if v < .50 + .42 * n3(x, 0, q + 5, 230) else 0) ** .6 - (0 if v < .50 + .42 * n3(x, 0, q + 5, 230) else 5)))(-14 + (L + 28) * u, q * (HW + 14) * (1 - .55 * v)); s.sheet(f, 150, 14, 'Drift', size=(L, 220)); icicles(s, (-7, q * (HW + 13), EAVE - 2), (L, q * (HW + 13), EAVE - 2), 5 + q, longest=60)
    m.at(); m.add([(0, -HW, -10), (L, -HW, -10), (L, HW, -10), (0, HW, -10)], [[0, 1, 2, 3]], 'Cast', (.62, .58, .52)); m.tube([(1500, 300, 340), (1500, 300, 560)], 8, 'Rust', IRON, 12); m.at((1500, 300, 560)); m.lathe([[14, 0], [1, 12]], 'Rust', IRON, 12); m.at()
    m.at((-T - 40, 190, -14)); m.lathe([[20, 0], [24, 34], [26, 34], [26, 37], [22, 37], [19, 4]], 'Rust', ZINC, 18, cap=False); m.at(); m.box((-T - 60, -80, -24), (-T, 80, -2), 'Cast', (.85, .85, .8), 1.5)
    drifts(s, (-T, -HW - T, L + T, HW + T), 52, 200, 17, clear=[(-T - 80, 0, 190)], lee=(0, 1), step=22, z=-14); s.at(); [place(q) for q in ('Greenhouse_Shell', 'Greenhouse_Snow', 'Greenhouse_Lit')]
GROUND = -14
OUT = (-T, -HW - T, L + T, HW + T)
LAMPS = [{'at': (x, y, 190), 'w': 90, 'color': (.30, 1, .42), 'size': 160, 'lit': True} for x in (300, 900, 1500) for y in (-250, 250)] + [{'at': (-80, 0, 170), 'w': 8, 'color': (.3, 1, .42), 'size': 80, 'lit': True}]
SHOTS = {'front': ((-1100, -760, 170), (250, 0, 200), 58, 1.5), 'near': ((-420, -170, 160), (60, 10, 180), 66, 1.2), 'side': ((200, -1300, 170), (900, 0, 200), 62, 1.6), 'far': ((-3600, -1700, 220), (500, 0, 240), 40, 1.7)}
TREES = [(2700, -800), (2800, 0), (2700, 900)]
def CLEARING(x, y): return x < 2500 and abs(y) < 2300
run(globals())
