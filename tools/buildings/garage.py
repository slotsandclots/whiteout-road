"""Orla Finch's repair garage, room `garage`: two bays, one roller door half up, a narrow door between them, wrecks along the side.
python garage.py look front,near,side,road [full] [lit]"""
from bkit import *
from gas_station import shutter, tyre
NAME = 'garage'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -450 - T, 450 + T, 1000 + 2 * T, 434; OUT = (-T, W0, L - T, W1); WALL, GREEN, STEEL = (1.55, 1.5, 1.4), (.16, .23, .20), (.42, .43, .44)
def build():
    m = Model('Garage_Shell'); s = Model('Garage_Snow'); dk, lt = Model('Garage_Dark'), Model('Garage_Lit'); W = W1 - W0; u = lambda y: y - W0; FH = H + 150
    front = Face((-T, W0), 90, W, H + 70, holes=[(u(-400), u(-90), 0, 330), (u(90), u(400), 0, 330), (u(-46), u(46), 0, 210)], z0=-14); side = [(180, 380, 190, 310), (620, 820, 190, 310)]; left = Face((L - T, W0), 180, L, H, holes=side, z0=-14); right = Face((-T, W1), 0, L, H, holes=side, z0=-14); back = Face((L - T, W1), 270, W, H, z0=-14)
    for F in (front, left, right, back): flatwall(F, m, 'Bricks', WALL)
    top = Face((-T, W0 + W * .22), 90, W * .56, FH, z0=H + 70); flatwall(top, m, 'Bricks', WALL); m.at(); m.box((-T + 1, W0 + 1, H - 20), (14, W1 - 1, H + 70), 'Bricks', WALL, 0); m.box((-T + 1, W0 + W * .22 + 1, H + 60), (14, W0 + W * .78 - 1, FH), 'Bricks', WALL, 0)
    m.at(); y_ = lambda f: W0 + W * f      # stepped gable in front of a round tin roof
    for a, b, z in ((0, .22, H + 70), (.22, .78, FH), (.78, 1, H + 70)): m.box((-T - 4, y_(a) - 3, z), (18, y_(b) + 3, z + 8), 'Cast', (.9, .88, .82), 1.2)
    n = 18; arc = [(W0 + W * i / n, H + 118 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]; V = [(x, y, z) for x in (8, L - T) for y, z in arc]; m.add(V, [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], 'Corrugate', (.6, .55, .52), smooth=True, shift=(0, 0)); m.add([(L - T, y, z) for y, z in arc], [list(range(n + 1))], 'Bricks', WALL, shift=(0, 0))
    snowsheet(s, lambda a, b: (lambda x, t: (x, W0 - 8 + (W + 16) * t, H + 118 * max(0, math.sin(math.pi * min(1, max(0, t)))) ** .8 + (24 + 8 * n3(x, t * 9, 3, 150)) * math.sqrt(max(0, 1 - (1 - min(1, min(x - 10, L + 4 - x, (W + 16) * min(t, 1 - t) * 1.5) / 22)) ** 2)) - 1))(12 + (L - 10) * a, b), 64, 54)
    front.on(m); m.box((u(-330), 0, 362), (u(330), 8, 452), 'Clap', (.60, .57, .47), 1, 1, along=0); frame(m, u(-330), u(330), 362, 452, 0, 11, 6, 'Clap', GREEN)
    for y in (-200, 0, 200): lampshade(m, (-T - 8, y, 458), 180, (.05, .06, .055), arm=52)
    shutter(m, front, front.holes[0], GREEN, 230, 3); shutter(m, front, front.holes[1], GREEN, 0, 5, 1.6); front.on(m)
    for h in front.holes[:2]: [m.box((a, 0, -14), (b, 9, 120), 'Rust', (.50, .36, .05), 1.2) for a, b in ((h[0] - 12, h[0]), (h[1], h[1] + 12))]
    for k in range(4): h = front.holes[1]; q0 = h[0] + 26 + k * 68; m.box((q0, -8, 150), (q0 + 54, -5.4, 182), 'Rust', STEEL, .6); m.add([(q0 + 4, -5, 154), (q0 + 50, -5, 154), (q0 + 50, -5, 178), (q0 + 4, -5, 178)], [[0, 1, 2, 3]], 'Plain', (.008, .009, .012)); m.add([(q0 + 4, -4.8, 154), (q0 + 50, -4.8, 154), (q0 + 50, -4.8, 178), (q0 + 4, -4.8, 178)], [[0, 1, 2, 3]], 'Glass')
    h = front.holes[0]; behind(front, dk, Model('_none'), (h[0], h[1], 0, 232), curtain=None, d=-T - 60); MODELS.pop('_none'); doorframe(front, m, front.holes[2], (.40, .42, .40), casing=7, mat='Rust'); door('Garage_Door', 92, 210, GREEN, light=120, mat='Rust', metal=True); shut(front, 'Garage_Door', front.holes[2], id='front_door'); behind(front, dk, lt, front.holes[2], curtain=None)
    # under the raised door the shapes of a lift, a bench and a barrel against the light
    lt.at(); a, b, D, C = -440, -20, 520, 400; warm = (.80, .74, .62)
    lt.add([(0, a, 0), (D, a, 0), (D, b, 0), (0, b, 0)], [[0, 1, 2, 3]], 'Cast', (.7, .68, .64)); lt.add([(D, a, 0), (D, b, 0), (D, b, C), (D, a, C)], [[0, 1, 2, 3]], 'Bricks', warm); [lt.add([(0, y, 0), (D, y, 0), (D, y, C), (0, y, C)], [[0, 1, 2, 3]], 'Bricks', warm) for y in (a, b)]; lt.add([(0, a, C), (D, a, C), (D, b, C), (0, b, C)], [[0, 1, 2, 3]], 'Pine', (.4, .36, .3))
    for y in (-370, -120): lt.box((250, y - 14, 0), (278, y + 14, 330), 'Rust', (.07, .13, .24), 2, along=2); lt.box((225, y - 24, -1), (303, y + 24, 5), 'Rust', (.07, .13, .24), 1); [lt.box((264 + k * 20, min(y, y + 90 * (1 if y < -200 else -1)), 96), (264 + k * 90, max(y, y + 90 * (1 if y < -200 else -1)), 106), 'Rust', (.40, .30, .05), 1) for k in (-1, 1)]
    lt.box((455, -400, 78), (518, -150, 86), 'Pine', (.45, .36, .27), 1, along=1); [lt.box((460, y, 0), (512, y + 8, 78), 'Rust', IRON, 1) for y in (-395, -160)]; lt.box((512, -390, 120), (517, -170, 230), 'Pine', (.5, .42, .32), .6, along=1); q = random.Random(9); [lt.box((507, -380 + i * 19, 150 + 22 * (i % 2)), (512, -377 + i * 19 + q.uniform(0, 5), 190 + 22 * (i % 2)), 'Steel', bevel=.8) for i in range(11)]
    lt.at((264, -245, 372)); lt.lathe([[3, 14], [5, 6], [22, -2], [23, -4]], 'Rust', GREEN, 20, cap=False); lt.ball((0, 0, -3), (5, 5, 6), 'BulbWarm', seg=12, rings=8); lt.at()
    for F in (left, right):
        for i, q in enumerate(side): window(F, m, q, s, (5, 3), STEEL, casing=0, mat='Rust', hung=False, seed=i + int(F.yaw), broken=((1, 1), (3, 0)) if i else ((4, 2),)); behind(F, dk, lt, q, curtain=None)
    # what stands about: tyres, barrels, an engine under a sheet, a tow hook post, a bumper, a drinks machine that is off
    r = random.Random(4)
    for x, y, n_ in ((-T - 44, -426, 4), (-T - 46, 424, 6), (-T - 108, 440, 3)):
        for i in range(n_): m.at((x + r.uniform(-3, 3), y + r.uniform(-3, 3), -4 + i * 19.5), (r.uniform(-2, 2), r.uniform(-2, 2), 0)); tyre(m)
        s.at((x, y, -14)); s.lathe([[31, n_ * 19.5 - 3], [29, n_ * 19.5 + 4], [18, n_ * 19.5 + 9], [.1, n_ * 19.5 + 10]], 'Drift', seg=20)
    for x, y, c in ((90, W1 + 40, (.06, .13, .24)), (150, W1 + 46, (.30, .06, .04)), (120, W1 + 98, (.24, .25, .24))): m.at((x, y, -14)); m.lathe([[28, 0], [29, 1], [28, 28], [29.4, 29], [28, 31], [28, 58], [29.4, 59], [28, 61], [28, 86], [29, 88], [27, 88], [26.6, 85], [.1, 85]], 'Rust', c, 24); s.at((x, y, 71)); s.lathe([[27, 0], [22, 9], [10, 13], [.1, 14]], 'Drift', seg=16)
    m.at((-T - 40, 68, -14)); m.box((-34, -30, 0), (34, 30, 6), 'Pine', (.4, .35, .3), 1); s.at(); m.at((420, W1 + 90, -14)); m.box((-60, -40, 0), (60, 40, 14), 'Pine', (.4, .35, .3), 1.2); m.at((420, W1 + 90, 0)); m.sheet(lambda a, b: (lambda t, q: (62 * q * math.cos(t) * (1 + .12 * math.sin(4 * t)), 42 * q * math.sin(t) * (1 + .1 * math.cos(3 * t)), 74 * (1 - q ** 3.2) * (1 + .12 * n3(math.cos(t) * q * 3, math.sin(t) * q * 3, 4)) + 3 * math.sin(9 * t) * q ** 3))(2 * math.pi * a, b), 40, 14, 'Wool', (.10, .16, .20), size=(180, 90))
    # poles and wires of a small yard, a gate leaning open
    y0 = W1 + 34; f = Model('Garage_Fence'); [f.tube([(0, y, -40), (0, y, 205)], 3, 'Rust', STEEL, 10) for y in (0, 250)]; f.tube([(0, 0, 200), (0, 250, 200)], 2, 'Rust', STEEL, 8)
    for i in range(-14, 21): a, b = i * 12.5, i * 12.5 + 200; [f.tube([(0, min(250, max(0, p)), 200 - (min(250, max(0, p)) - p0) if k else (min(250, max(0, p)) - p0)) for p, p0 in ((a, a), (b, a))], .3, 'Rust', STEEL, 3) for k in (0, 1) if b > 0 and a < 250]
    drifts(f, (-3, 0, 3, 250), 46, 120, 3); [place('Garage_Fence', (40, W1 + 160 + i * 250, -14), 0) for i in range(3)]
    pipe(m, [(L - 220, W0 - 12, 0), (L - 220, W0 - 12, H + 190)], 9, (.16, .15, .15)); meter(left, m, 90, 150); front.on(s); ridge(s, u(-330), u(330), 0, 11, 452, 8, 3); s.at((4, 0, FH + 8), (0, 0, 90)); ridge(s, y_(.22) - 3, y_(.78) + 3, -14, 20, 0, 19, 4); s.at((4, 0, H + 78), (0, 0, 90)); ridge(s, W0 - 2, y_(.22), -14, 20, 0, 17, 5); ridge(s, y_(.78), W1 + 2, -14, 20, 0, 17, 6); icicles(s, (-T - 3, u(90) + W0, 332), (-T - 3, u(400) + W0, 332), 5, longest=40); icicles(s, (-T - 10, -326, 362), (-T - 10, 326, 362), 8, longest=30)
    drifts(s, OUT, 58, 220, 71, clear=[(-T - 100, -245, 290), (-T - 60, 0, 170), (110, W1 + 70, 90)], lee=(0, 1), z=-14); s.at(); [place(q) for q in ('Garage_Shell', 'Garage_Snow', 'Garage_Dark', 'Garage_Lit')]
GROUND = -14
def track(x, y): return (6 + 2 * n3(x, y, 9, 60)) * sum(math.exp(-((y - k - 60 * math.sin(x / 700)) / 13) ** 4) for k in (-320, -170)) * ss(60, -60, x)
LAMPS = [{'at': (-T - 60, -200, 440), 'w': 22, 'size': 4}, {'at': (-T - 60, 0, 440), 'w': 14, 'size': 4, 'lit': True}, {'at': (264, -245, 350), 'w': 110, 'size': 8, 'lit': True}, {'at': (300, W1 + 80, 230), 'w': 8, 'size': 60, 'lit': True}]
SHOTS = {'front': ((-1450, -520, 150), (0, 40, 260), 60, 1.4), 'near': ((-620, 40, 130), (0, -190, 150), 66, 1.1), 'side': ((-900, 1300, 150), (300, 420, 210), 56, 1.6), 'road': ((-2100, 1000, 160), (0, 60, 270), 44, 1.5)}
TREES = [(1400, -500), (1400, 100), (1350, 700), (500, -1000), (900, 1300), (500, 1500)]
run(globals())
