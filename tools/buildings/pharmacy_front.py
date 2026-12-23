"""The pharmacy on Main Street from outside, room `pharmacy`: one storey of brick between an alley and an empty lot.
python pharmacy_front.py look front,near,road,alley [full] [lit]"""
from bkit import *
NAME = 'pharmacy_front'
GLOWS = {'ColdPane': ((.62, .80, 1.0), .5), 'WarmPane': ((1.0, .33, .07), .42), 'CrossGreen': ((.06, 1.0, .25), 5.0), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -340 - T, 340 + T, 1000 + 2 * T, 372; OUT = (-T, W0, L - T, W1); TRIM, STONE, CLOTH = (.10, .17, .14), (.85, .83, .76), (.10, .23, .17)
def corbels(m, y0, y1, z, tint):
    """Three courses stepping out, with teeth below: the head of a shop front."""
    for i in range(3): m.box((-T - 4 - i * 4, y0 - i * 1.5, z + i * 7), (0, y1 + i * 1.5, z + i * 7 + 7), 'Bricks', tint, .2)
    n = int((y1 - y0) / 22)
    for i in range(n): y = y0 + (i + .25) * (y1 - y0) / n; m.box((-T - 6, y, z - 13), (0, y + 11, z), 'Bricks', tint, .2)
def awning(m, s, y0, y1, z, out, drop, tint, seed, torn=()):
    """Cloth over an iron frame, sagging under snow. torn: strips that hang down."""
    r = random.Random(seed); n = int((y1 - y0) / 27); w = (y1 - y0) / n; x0 = -T - 2
    for i in range(n):
        a, k = y0 + i * w, tint if i % 2 else (.52, .50, .43)
        if i in torn: m.sheet(lambda u, v: (x0 - 6 - 10 * v * v - 5 * math.sin(3 * v + u), a + w * (.1 + .7 * u) + 4 * v * v, z - 4 - (out * .9) * v), 4, 10, 'Wool', k, size=(w, out)); continue
        sag = lambda u, v: 6 * math.sin(math.pi * v) * (.6 + .4 * math.sin(math.pi * ((i + u) / 3 % 1)))
        m.sheet(lambda u, v: (x0 - out * v, a + w * u, z - drop * v - sag(u, v)), 4, 10, 'Wool', k, size=(w, out)); m.sheet(lambda u, v: (x0 - out - .6 * math.sin(v * 3 + i), a + w * u, z - drop - 17 * v * (1 - .25 * abs(math.sin(math.pi * u)))), 6, 3, 'Wool', k, size=(w, 17))
    for y in (y0, (y0 + y1) / 2, y1): m.tube([(x0, y, z - 1), (x0 - out, y, z - drop - 1)], 1.3, 'Rust', IRON, 8); m.tube([(x0, y, z - drop - 12), (x0 - out, y, z - drop - 1)], 1.1, 'Rust', IRON, 8)
    m.tube([(x0 - out, y0, z - drop - 1), (x0 - out, y1, z - drop - 1)], 1.3, 'Rust', IRON, 8); good = [i for i in range(n) if i not in torn]; run_ = [good[0]]
    for i in good[1:] + [None]:
        if i is not None and i == run_[-1] + 1: run_.append(i); continue
        a, b = y0 + run_[0] * w + 3, y0 + (run_[-1] + 1) * w - 3; f = lambda u, v: (x0 - out * (.12 + .9 * v), a + (b - a) * u, z - drop * (.12 + .9 * v) - 6 * math.sin(math.pi * v) * .9 + 13 * (math.sin(math.pi * v) ** .55) * (min(1, 7 * min(u, 1 - u)) ** .5) * (1 + .4 * n3(a + (b - a) * u, v * 60, seed, 40))); snowsheet(s, f, max(6, int((b - a) / 6)), 12); run_ = [i]
def build():
    m = Model('PharmacyFront_Shell'); s = Model('PharmacyFront_Snow'); dk, lt = Model('PharmacyFront_Dark'), Model('PharmacyFront_Lit'); W = W1 - W0; u = lambda y: y - W0; BR = (1, 1, 1); UP = 62
    front = Face((-T, W0), 90, W, H, holes=[(u(-190 - 50), u(-140), 0, 212), (u(-60), u(260), 60, 235)]); left = Face((L - T, W0), 180, L, H, holes=[(180, 280, 0, 208), (420, 500, 200, 262), (640, 720, 200, 262)]); right = Face((-T, W1), 0, L, H); back = Face((L - T, W1), 270, W, H, holes=[(300, 400, 0, 210)])
    for F in (front, left, right, back): flatwall(F, m, 'Bricks', BR)
    flatroof(m, -T + .5, L - T - .5, W0 + .5, W1 - .5, H - 40, 40 + UP - 20, mat='Bricks', tint=BR, cap=(.8, .78, .72), capmat='Cast'); m.at(); corbels(m, W0, W1, H + 2, BR)
    for y0, y1 in ((W0, W0 + 46), (W1 - 46, W1)): m.box((-T - 7, y0, 0), (-T, y1, H - 12), 'Bricks', (.92, .92, .92), .4); m.box((-T - 10, y0 - 2, 0), (-T, y1 + 2, 44), 'Cast', STONE, 1.2); m.box((-T - 11, y0 - 3, H - 30), (-T, y1 + 3, H - 16), 'Cast', STONE, 1.2)
    # stone sill course and the wooden shop front round door and window
    m.box((-T - 5, W0 + 46, 236), (-T, W1 - 46, 254), 'Clap', TRIM, 1, 1, along=1); m.box((-T - 9, W0 + 46, 254), (-T, W1 - 46, 259), 'Clap', TRIM, 1, 1, along=1)
    front.on(m); doorframe(front, m, front.holes[0], TRIM, casing=12); h = front.holes[1]; m.box((h[0] - 14, 0, 0), (h[1] + 14, 4, 56), 'Clap', TRIM, .5, 1, along=0)
    for i in range(4): a = h[0] - 6 + i * (h[1] - h[0] + 12) / 4; m.box((a + 5, 3, 10), (a + (h[1] - h[0] + 12) / 4 - 5, 6, 48), 'Clap', tuple(1.25 * c for c in TRIM), 1.2, 1, along=0)
    for a in (h[0] - 14, h[1]): m.box((a, 0, 56), (a + 14, 5, 236), 'Clap', TRIM, .8, 1, along=2)
    shopwindow(front, m, h, 1, metal=(.13, .19, .16), transom=198); behind(front, dk, lt, h, 'ColdPane', curtain=None); behind(front, dk, lt, front.holes[0], 'ColdPane', curtain=None)
    door('PharmacyFront_Door', 100, 212, TRIM, light=78, panels=1); shut(front, 'PharmacyFront_Door', front.holes[0], id='front_door')
    # the board for the name, lamps over it, the cross on its arm
    m.at(); m.box((-T - 7, -300, 290), (-T, 300, 350), 'Clap', (.55, .53, .46), 1, 1, along=1); frame(m.at((-T, -300, 0), (0, 0, 90)), 0, 600, 290, 350, 0, 10, 5, 'Clap', TRIM)
    for y in (-180, 0, 180): lampshade(m, (-T - 3, y, 356), 180, (.05, .07, .06), arm=40)
    g = Model('PharmacyFront_Cross'); m.at(); m.tube([(-T, 300, 306), (-T - 74, 300, 306)], 2, 'Rust', IRON, 10); m.tube([(-T, 300, 266), (-T - 40, 300, 306)], 1.2, 'Rust', IRON, 8); cx, cz = -T - 66, 262
    for a, b in (((-11, -34), (11, 34)), ((-34, -11), (34, 11))): m.box((cx + a[0] - 4, 294, cz + a[1] - 4), (cx + b[0] + 4, 306, cz + b[1] + 4), 'Rust', (.62, .64, .62), 1.5)
    for k in (292.6, 307.4):
        P = [(-9, -32), (9, -32), (9, -9), (32, -9), (32, 9), (9, 9), (9, 32), (-9, 32), (-9, 9), (-32, 9), (-32, -9), (-9, -9)]
        for i in range(12): a, b = P[i], P[(i + 1) % 12]; g.tube([(cx + a[0], k, cz + a[1]), (cx + b[0], k, cz + b[1])], 1.3, 'CrossGreen', seg=6)
    awning(m, s, -78, 280, 286, 96, 42, CLOTH, 3, torn=(9, 10))
    # left side: the alley. Iron door, high barred windows, bin, drainpipes, ladder
    left.on(m); d = left.holes[0]; doorframe(left, m, d, (.28, .28, .29), casing=5, mat='Rust'); m.box((d[0] + 3, -8, 2), (d[1] - 3, -4, d[3] - 3), 'Rust', (.26, .27, .27), .5); m.box((d[0] + 10, -4, 98), (d[0] + 14, 2, 116), 'Steel', bevel=.5)
    for w_ in left.holes[1:]: window(left, m, w_, s, (2, 1), (.3, .3, .3), casing=0, hung=False, seed=int(w_[0])); behind(left, dk, lt, w_, curtain=None); left.on(m); [m.box((w_[0] + 6 + 12 * i, 3, w_[2] - 4), (w_[0] + 8 + 12 * i, 5, w_[3] + 4), 'Rust', IRON, .3, 1) for i in range(7)]; [m.box((w_[0] - 4, 2.6, z), (w_[1] + 4, 5.4, z + 3), 'Rust', IRON, .3, 1) for z in (w_[2] + 6, w_[3] - 9)]
    left.on(m)
    for q in (560, 990): m.tube([(q, 7, 0), (q, 7, H + 20)], 5, 'Rust', (.40, .41, .40), 10); [m.box((q - 7, 0, z), (q + 7, 12.5, z + 3), 'Rust', IRON, .3, 1) for z in (60, 190, 320)]
    for a in (806, 846): m.tube([(a, 16, 60), (a, 16, H + 70)], 1.8, 'Rust', IRON, 8)
    for z in range(74, H + 66, 30): m.tube([(806, 16, z), (846, 16, z)], 1.3, 'Rust', IRON, 6)
    meter(left, m, 380, 150); lampshade(m, (L - T - 230, W0, 248), 270, (.06, .06, .065))
    b = m.at((L - T - 690, W0 - 74, 0), (0, 3, 4)); m.box((-92, -52, -8), (92, 52, 112), 'Rust', (.08, .20, .13), 2); [m.box((-96, k, 104), (96, k + 5, 113), 'Rust', (.08, .20, .13), 1) for k in (-55, 50)]; [m.box((x, -54, -6), (x + 6, -50, 108), 'Rust', (.07, .17, .11), 1) for x in (-60, -3, 54)]; m.box((-94, -54, 113), (-1, 54, 117), 'Plain', DARK, 1); m.at((L - T - 690, W0 - 74, 113), (-24, 3, 4)); m.box((1, -54, 0), (94, 54, 4), 'Plain', DARK, 1); s.at((L - T - 690, W0 - 74, 117), (0, 3, 4)); ridge(s, -93, -2, -53, 53, 0, 19, 2)
    m.at(); [m.box((x, y, H - 40), (x + a, y + c, H - 40 + z), 'Rust', ZINC, 1.5) for x, y, a, c, z in ((380, -120, 150, 110, 96), (640, 80, 90, 90, 130))]
    # step, kerb, pavement
    m.box((-T - 60, -255, -14), (-T, -125, -2), 'Cast', STONE, 1.5); m.box((-T - 330, W0 - 60, -30), (-T, W1 + 60, -13), 'Cast', (.8, .8, .8), 3)
    s.at((-T + 6, 0, H + 47), (0, 0, 90)); ridge(s, W0 - 2, W1 + 2, -13, 14, 0, 17, 11); s.at((0, W0 + 8, H + 47)); ridge(s, -T, L - T, -13, 13, 0, 14, 12); s.at((0, W1 - 8, H + 47)); ridge(s, -T, L - T, -13, 13, 0, 16, 13); s.at((-T, 0, 259), (0, 0, 90)); ridge(s, W0 + 48, -92, 0, 9, 0, 6, 14); s.at((-T, 0, 350), (0, 0, 90)); ridge(s, -300, 300, 0, 10, 0, 6, 15)
    icicles(s, (-T - 12, W0 + 2, H + 14), (-T - 12, W1 - 2, H + 14), 4, longest=30, gap=.1); icicles(s, (-T - 98, -76, 229), (-T - 98, 158, 229), 8, longest=30)
    drifts(s, OUT, 46, 200, 9, clear=[(-T - 70, -190, 150), (L - 240, W0 - 40, 130)], lee=(0, 1), floor=-20); s.at(); [place(n) for n in ('PharmacyFront_Shell', 'PharmacyFront_Snow', 'PharmacyFront_Dark', 'PharmacyFront_Lit')]; place('PharmacyFront_Cross', id='cross')
LAMPS = [{'at': (-T - 66, 288, 262), 'w': 7, 'color': (.10, 1, .30), 'size': 30}, {'at': (-T - 66, 314, 262), 'w': 5, 'color': (.10, 1, .30), 'size': 30}, {'at': (L - T - 230, W0 - 34, 232), 'w': 14, 'size': 4}, {'at': (-T - 50, 100, 140), 'w': 7, 'color': (.66, .82, 1), 'size': 80, 'lit': True}] + [{'at': (-T - 44, y, 342), 'w': 6, 'size': 4, 'lit': True} for y in (-180, 0)]
SHOTS = {'front': ((-860, -170, 165), (0, 20, 215), 58, 1.4), 'near': ((-330, -330, 160), (0, 60, 175), 66, 1.2), 'road': ((-1500, 900, 175), (0, -40, 230), 44, 1.4), 'alley': ((-420, -640, 165), (330, -360, 165), 58, 1.4)}
TREES = [(1200, -500), (1250, 100), (1200, 600), (900, 900), (500, 1200), (1300, -900)]
run(globals())
