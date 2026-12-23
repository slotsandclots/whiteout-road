"""Bus depot, room `depot`: painted concrete from the fifties, a long flat roof over the bays, a clock that has stopped.
python depot.py look front,near,bays,road [full] [lit]"""
from bkit import *
NAME = 'depot'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'ColdPane': ((.62, .80, 1.0), .5), 'TubeCold': ((.78, .90, 1.0), 9.0), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -500 - T, 500 + T, 900 + 2 * T, 352; OUT = (-T, W0, L - T, W1); WALL, BLUE, STEEL = (1.9, 1.85, 1.65), (.07, .15, .24), (.42, .43, .44); BY = 1500     # the bays run on to the right as far as BY
def build():
    m = Model('Depot_Shell'); s = Model('Depot_Snow'); dk, lt = Model('Depot_Dark'), Model('Depot_Lit'); W = W1 - W0; u = lambda y: y - W0; TOP = H + 60
    front = Face((-T, W0), 90, W, TOP, holes=[(u(-85), u(85), 0, 215), (u(-420), u(-130), 80, 250), (u(130), u(420), 80, 250)]); side = [(140, 330, 120, 250), (480, 670, 120, 250)]
    left = Face((L - T, W0), 180, L, TOP, holes=side); right = Face((-T, W1), 0, L, TOP, holes=[(100, 200, 0, 212), (300, 560, 80, 250)]); back = Face((L - T, W1), 270, W, TOP)
    for F in (front, left, right, back): flatwall(F, m, 'Cast', WALL); F.on(m); m.box((-1, -1, 0), (F.W + 1, 1.6, 58), 'Bricks', (.8, .85, .9), 0) if F is not front else None
    front.on(m); [m.box((a, -1, 0), (b, 1.8, 58), 'Bricks', (.8, .85, .9), 0) for a, b in ((0, u(-85)), (u(85), W))]; flatroof(m, -T + .5, L - T - .5, W0 + .5, W1 - .5, H, 60, mat='Cast', tint=WALL)
    for i, h in enumerate(front.holes[1:]): shopwindow(front, m, h, 2, metal=STEEL, transom=205); behind(front, dk, lt, h, 'ColdPane', curtain=None)
    for F in (left, right):
        for h in F.holes:
            if h[2]: shopwindow(F, m, h, 1 if h[1] - h[0] < 200 else 2, metal=STEEL, transom=h[3] - 45); behind(F, dk, lt, h, 'ColdPane', curtain=None)
    front.on(lt)
    for h in front.holes[1:]:      # benches and the backs of seats, someone's bag
        for i in range(4): a = h[0] + 14 + i * 68; lt.box((a, -T - 9, 78), (a + 58, -T - 5, 112), 'Plain', (.02, .02, .022), 4, 3)
    lt.box((u(200), -T - 9, 112), (u(236), -T - 5, 138), 'Plain', (.02, .017, .015), 5, 3); front.on(m); frame(m, *front.holes[0], -T, 1.5, 4, 'Rust', STEEL, bottom=False); behind(front, dk, lt, front.holes[0], 'ColdPane', curtain=None)
    for k, i in ((0, 'front_door'), (1, 'front_door_2')):
        n = 'Depot_Door' + 'LR'[k]; q = door(n, 85.6, 214, STEEL, light=34, mat='Rust', metal=True)
        if k: q.bm.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        place(n, (-T + 5, -80.5 if k == 0 else 80.5, 0), 90, i)
    d = right.holes[0]; doorframe(right, m, d, STEEL, casing=0, mat='Rust'); door('Depot_SideDoor', 100, 212, STEEL, light=34, mat='Rust', metal=True); shut(right, 'Depot_SideDoor', d, id='side_door'); behind(right, dk, lt, d, 'ColdPane', curtain=None)
    # a fin of brick with the clock, and an empty upright board
    m.at(); m.box((-T - 34, W0 + 8, -20), (-T + 30, W0 + 66, TOP + 190), 'Bricks', (.8, .85, .9), .5); m.box((-T - 38, W0 + 4, TOP + 190), (-T + 34, W0 + 70, TOP + 199), 'Cast', WALL, 1.5)
    m.at((-T - 34, W0 + 37, TOP + 120)); m.M = m.M @ Matrix.Rotation(-math.pi / 2, 4, 'Y'); m.lathe([[44, -2], [44, 8], [40, 9], [40, 6]], 'Rust', STEEL, 36, cap=False); m.lathe([[.01, 5], [40, 5]], 'Plain', (.62, .60, .52), 36, cap=False)
    for i in range(12): a = i * math.pi / 6; r0 = 30 if i % 3 else 27; m.box((r0 * math.cos(a) - 1.6, r0 * math.sin(a) - 1.6, 5), (r0 * math.cos(a) + 1.6, r0 * math.sin(a) + 1.6, 5.8), 'Plain', DARK, .2)
    for a, l, w in ((.35, 20, 1.8), (2.3, 31, 1.2)): m.tube([(-5 * math.cos(a), -5 * math.sin(a), 6.6), (l * math.cos(a), l * math.sin(a), 6.6)], w, 'Plain', DARK, 6)
    m.at(); m.box((-T - 14, -330, TOP + 14), (-T - 1, 330, TOP + 84), 'Rust', BLUE, 1); [m.box((-T - 1, y - 3, TOP - 10), (-T + 5, y + 3, TOP + 78), 'Rust', IRON, .6) for y in (-290, -100, 100, 290)]; m.box((-T - 15.2, -322, TOP + 21), (-T - 13, 322, TOP + 77), 'Rust', (.66, .66, .62), .6)
    # canopy over the pavement and out over three bays
    cx, ch = -T - 330, 285; m.box((cx, W0 + 80, ch), (-T, BY, ch + 14), 'Cast', (1.7, 1.7, 1.6), 1.5); m.box((-T, W1 + 2, ch), (520, BY, ch + 14), 'Cast', (1.7, 1.7, 1.6), 1.5); m.box((cx - 4, W0 + 76, ch - 4), (cx, BY + 4, ch + 30), 'Rust', BLUE, .8); m.box((cx, BY, ch - 4), (524, BY + 4, ch + 30), 'Rust', BLUE, .8); m.box((520, W1, ch - 4), (524, BY, ch + 30), 'Rust', BLUE, .8); m.box((cx, W0 + 76, ch - 4), (-T, W0 + 80, ch + 30), 'Rust', BLUE, .8)
    for x, y in [(cx + 40, y) for y in (-380, -20, 340, 700, 1060, 1440)] + [(470, y) for y in (700, 1060, 1440)]: m.tube([(x, y, -20), (x, y, ch)], 8, 'Rust', (.60, .60, .56), 16); m.at((x, y, 0)); m.lathe([[14, -10], [14, 46], [12, 50], [8, 50]], 'Rust', (.50, .36, .05), 18); m.at()
    for y in (-200, 160, 520, 880, 1240):
        for x in (cx + 150,): m.box((x - 12, y - 66, ch - 8), (x + 12, y + 66, ch), 'Rust', STEEL, 1); lt.at(); [lt.box((x + q - 1.8, y - 60, ch - 10), (x + q + 1.8, y + 60, ch - 8), 'TubeCold', bevel=.8) for q in (-5, 5) if y in (160, 1240)]
    m.box((cx + 20, W0 - 10, -26), (-T, W1 + 30, -2), 'Cast', (.8, .8, .78), 3)
    # three platforms between the bays, low rails, an empty number board on each
    for i, y in enumerate((700, 1060)): m.box((cx + 60, y - 42, -20), (500, y + 42, 0), 'Cast', (.85, .85, .8), 3); m.tube(curve([(cx + 90, y, 0), (cx + 90, y, 92), (cx + 110, y, 100), (120, y, 100), (140, y, 92), (140, y, 0)], 3), 2.4, 'Rust', (.50, .36, .05), 8); m.box((cx + 62, y - 26, ch - 62), (cx + 66, y + 26, ch - 14), 'Rust', (.62, .62, .57), .8); [m.tube([(cx + 64, y + k * 20, ch - 14), (cx + 64, y + k * 20, ch)], .7, 'Rust', IRON, 6) for k in (-1, 1)]; s.at((0, y, 0)); ridge(s, cx + 62, 498, -40, 40, 0, 7, i + 3)
    # a bench by the door, luggage nobody came back for, a bin, a ticket box, a chain across the last bay
    m.at((-T - 38, -270, -2)); [m.box((-24 + 12 * i, -110, 42), (-13 + 12 * i, 110, 46), 'Pine', (.36, .28, .2), .8, along=1) for i in range(4)]; [m.box((-22, y - 3, 0), (22, y + 3, 42), 'Rust', IRON, 1) for y in (-92, 0, 92)]
    r = random.Random(6)
    for (x, y, a, w, h, d_), c in zip(((-60, 40, 12, 62, 44, 19), (-88, 30, -20, 48, 34, 16), (-30, 130, 4, 70, 48, 22), (-52, -20, 80, 54, 38, 18)), ((.20, .09, .04), (.05, .09, .15), (.10, .11, .09), (.26, .05, .05))): m.at((-T - 60 + x, 120 + y, -2), (0, 0, a)); m.box((-w / 2, -d_ / 2, 1), (w / 2, d_ / 2, h), 'Wool', c, 3, 3); m.tube([(-8, 0, h), (-7, 0, h + 5), (7, 0, h + 5), (8, 0, h)], 1.1, 'Plain', DARK, 6); [m.box((q - 1.6, -d_ / 2 - .5, 1), (q + 1.6, d_ / 2 + .5, h + .5), 'Wood', (.6, .5, .4), .4, 1) for q in (-w * .28, w * .28)]; s.at((-T - 60 + x, 120 + y, h - 2), (0, 0, a)); ridge(s, -w / 2, w / 2, -d_ / 2, d_ / 2, 0, 7, int(w))
    m.at((-T - 40, 470, -2)); m.lathe([[24, 0], [26, 70], [28, 72], [28, 80], [20, 84], [8, 84]], 'Rust', (.10, .16, .13), 18); s.at((-T - 40, 470, 82)); s.lathe([[26, -1], [22, 8], [10, 13], [.1, 14]], 'Drift', seg=16)
    m.at(); m.tube(curve([(cx + 40, 1072, 78), (cx + 40, 1160, 52), (cx + 40, 1250, 44), (cx + 40, 1340, 52), (cx + 40, 1430, 78)], 5), 1.6, 'Rust', STEEL, 6)
    f = lambda x0, x1, y0, y1, zz, k: snowsheet(s, lambda a, b: (lambda x, y: (x, y, zz + (24 + 8 * n3(x, y, k, 170) + 3 * n3(x, y, 4, 40)) * math.sqrt(max(0, 1 - (1 - min(1, min(x - x0, x1 - x, y - y0, y1 - y) / 24)) ** 2)) - 1))(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b), int((x1 - x0) / 13), int((y1 - y0) / 14)); s.at(); f(cx - 9, -T, W0 + 71, BY + 9, ch + 26, 1); f(-T - 10, 529, W1 + 1, BY + 9, ch + 26, 1)
    s.at((-T + 7, 0, TOP + 5), (0, 0, 90)); ridge(s, W0 + 66, W1 + 2, -12, 14, 0, 16, 11); s.at((0, W0 + 37, TOP + 199)); ridge(s, -T - 37, -T + 33, -32, 32, 0, 19, 2); icicles(s, (cx - 3, W0 + 78, ch - 4), (cx - 3, BY, ch - 4), 4, longest=50)
    s.at((0, W0 + 8, TOP + 5)); ridge(s, 30, L - T, -13, 13, 0, 14, 12); s.at((0, W1 - 8, TOP + 5)); ridge(s, -T, L - T, -13, 13, 0, 17, 13)
    drifts(s, OUT, 50, 220, 26, clear=[(-T - 80, 0, 300), (-T - 80, -300, 120), (150, W1 + 60, 170)], lee=(0, -1)); s.at(); [place(q) for q in ('Depot_Shell', 'Depot_Snow', 'Depot_Dark', 'Depot_Lit')]
LAMPS = [{'at': (-194, y, 262), 'w': 46, 'color': (.70, .86, 1), 'size': 40, 'lit': True} for y in (160, 1240)] + [{'at': (-T - 60, -270, 170), 'w': 8, 'color': (.66, .82, 1), 'size': 80, 'lit': True}, {'at': (-T - 120, 0, 250), 'w': 18, 'size': 8}]
SHOTS = {'front': ((-1450, -420, 160), (0, 200, 240), 62, 1.3), 'near': ((-560, -250, 150), (0, 60, 150), 66, 1.0), 'bays': ((-900, 1500, 160), (0, 500, 200), 62, 1.3), 'road': ((-1800, 1900, 170), (0, 300, 240), 46, 1.4)}
TREES = [(1200, -600), (1250, 100), (1300, 800), (1000, 1500), (900, 1900), (500, -1000)]
def CLEARING(x, y): return x < 900 and 0 < y < 2100
run(globals())
