"""Old farmhouse, room `farmhouse` (the kitchen, at the porch side): two storeys, a wing, a wrap of porch, a dead tree of a windmill in the yard.
python farmhouse.py look front,near,side,road [full] [lit]"""
from bkit import *
NAME = 'farmhouse'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -290 - T, 290 + T, 720 + 2 * T, 270; HX, HY1, HL, HH = 90, 900, 640, 560; PAINT, TRIM = (.70, .69, .63), (.76, .75, .70); OUT = (-T - 190, W0, L - T, HY1); G0 = -38     # the kitchen wing stands at the left, the tall house from W1 to HY1, its front at x = HX
def build():
    m = Model('Farmhouse_Shell'); s = Model('Farmhouse_Snow'); dk, lt = Model('Farmhouse_Dark'), Model('Farmhouse_Lit'); W = W1 - W0; u = lambda y: y - W0; P1 = .52
    front = Face((-T, W0), 90, W, H, holes=[(u(102), u(198), 0, 206), (u(-200), u(-60), 95, 195)], z0=-8); left = Face((L - T, W0), 180, L, H, gable=L / 2 * P1, holes=[(180, 270, 95, 195), (470, 560, 95, 195)], z0=-8); back = Face((L - T, W1), 270, W, H, z0=-8)
    HW = HY1 - W1; hf = [(40, 130, 90, 230), (210, 300, 90, 230), (430, 520, 90, 230), (40, 130, 360, 490), (250, 340, 360, 490), (460, 550, 360, 490)]; tall = Face((HX, W1), 90, HW, HH, holes=hf, z0=-8); hr = Face((HX, HY1), 0, HL, HH, gable=HL / 2 * .95, holes=[(90, 180, 90, 230), (430, 520, 90, 230), (90, 180, 360, 490), (430, 520, 360, 490), (285, 355, 640, 740)], z0=-8); hl = Face((HX + HL, W1), 180, HL, HH, gable=HL / 2 * .95, holes=[(285, 355, 640, 740)], z0=-8); hb = Face((HX + HL, HY1), 270, HW, HH, z0=-8)
    for i, F in enumerate((front, left, back, tall, hr, hl, hb)): clapboards(F, m, PAINT, 131 + i, fallen=.02 if i in (0, 3, 4) else .01)
    m.at(); m.box((-T - 2, W0 - 2, G0 - 20), (L - T + 2, W1, -2), 'Cast', (.7, .68, .64), 1); m.box((HX - 2, W1, G0 - 20), (HX + HL + 2, HY1 + 2, -2), 'Cast', (.7, .68, .64), 1)
    for x, y, z in ((-T, W0, H), (L - T, W0, H), (HX, W1, HH), (HX, HY1, HH), (HX + HL, HY1, HH), (HX + HL, W1, HH)): m.box((x - 3 if x < 300 else x - 11, y - 3 if y in (W0, W1) else y - 11, -8), (x + 11 if x < 300 else x + 3, y + 11 if y in (W0, W1) else y + 3, z - 4), 'Clap', TRIM, .5, 1, along=2)
    for F, hs in ((front, front.holes[1:]), (left, left.holes), (tall, hf), (hr, hr.holes), (hl, hl.holes)):
        for i, h in enumerate(hs): window(F, m, h, s, (2, 4) if h[1] - h[0] < 120 else (4, 4), TRIM, seed=i + int(F.yaw), casing=10, broken=((0, 2), (1, 3)) if (F is tall and i == 5) else ((1, 0),) if (F is hr and i == 3) else ()); on = F is front or F is left or (F is tall and i == 4); behind(F, dk, lt if on else None, h, curtain=(.42, .38, .30) if on else (.16, .14, .11), drawn=(.26, .34, .2, .44, .36, .2)[i])
    lt.at()
    for F, hs in ((tall, hf), (hr, hr.holes), (hl, hl.holes)):      # the rest of the house stays dark even when the kitchen is lit
        for i, h in enumerate(hs):
            if F is tall and i == 4: continue
            F.on(lt); lt.add([(h[0] - 5, -T - 8, h[2] - 5), (h[1] + 5, -T - 8, h[2] - 5), (h[1] + 5, -T - 8, h[3] + 5), (h[0] - 5, -T - 8, h[3] + 5)], [[0, 1, 2, 3]], 'Plain', (.005, .005, .006))
    for F, i in ((tall, 0), (tall, 1), (tall, 2), (tall, 3), (tall, 4), (tall, 5)):      # shutters, some gone, one hanging by a hinge
        h = hf[i]; F.on(m)
        for k, a in ((0, h[0] - 10 - 40), (1, h[1] + 10)):
            if (i, k) in ((1, 1), (5, 0)): continue
            o = m.M.copy(); tilt = 11 if (i, k) == (3, 1) else 0; m.M = o @ Matrix.Translation((a if tilt else 0, 0, h[2] if tilt else 0)) @ Matrix.Rotation(math.radians(tilt), 4, 'Y') @ Matrix.Translation((-a if tilt else 0, 0, -h[2] if tilt else 0)); frame(m, a, a + 40, h[2] - 2, h[3] + 2, 1, 4.4, 6, 'Clap', (.09, .14, .12), bevel=.3); n = int((h[3] - h[2] - 10) / 7); [m.box((a + 6, 1.5, h[2] + 5 + j * 7), (a + 34, 3.6, h[2] + 10 + j * 7), 'Clap', (.10, .16, .135), .3, 1, along=0) for j in range(n)]; m.M = o
    doorframe(front, m, front.holes[0], TRIM); behind(front, dk, lt, front.holes[0], curtain=None); door('Farmhouse_Door', 96, 206, (.16, .22, .19), light=112); shut(front, 'Farmhouse_Door', front.holes[0], id='front_door')
    # porch along the kitchen and round to the tall front
    m.at(); px, ph = -T - 180, 238; r = random.Random(6); y1 = HY1 - 40
    for i in range(12): m.box((px + i * 15, W0 + 4, -7), (px + 14.5 + i * 15, y1, -2), 'Pine', tone((.46, .44, .40), r, .13), .5, 1, along=1)
    m.box((-T, W1 + 2, -7), (HX, y1, -2), 'Pine', (.45, .43, .39), .5, along=1); m.box((px, W0 + 4, -22), (px + 5, y1, -6), 'Clap', TRIM, .8, 1, along=1)
    ps = [W0 + 14, -100, 70, 230, 440, 650, y1 - 12]
    for y in ps: m.at((px + 14, y, 0)); m.lathe([[6, -4], [6, 28], [6, 28], [4, 32], [5.6, 60], [4.6, 120], [4, 170], [5.4, 176], [5.4, 176], [6, 180], [6, ph]], 'Clap', tone(TRIM, r, .06), 12); m.at(); m.box((px + 9, y - 5, G0 - 20), (px + 19, y + 5, -4), 'Cast', (.7, .7, .66), 1); [m.tube([(px + 14, y + k * 6, ph - 30), (px + 14, y + k * 12, ph - 12), (px + 14, y + k * 28, ph - 3)], 2.2, 'Clap', TRIM, 6) for k in (-1, 1)]
    for a, b in zip(ps, ps[1:]):
        if (a, b) == (70, 230): continue
        [m.box((px + 11, a + 4, z), (px + 17, b - 4, z + 5), 'Clap', TRIM, .5, 1, along=1) for z in (10, 78)]; n = int((b - a) / 13); [m.box((px + 12.4, a + (b - a) * (i + .5) / n - 1.7, 14), (px + 15.6, a + (b - a) * (i + .5) / n + 1.7, 80), 'Clap', TRIM, .3, 1, along=2) for i in range(n) if r.random() > .06]; s.at((px + 14, 0, 83), (0, 0, 90)); ridge(s, a + 8, b - 8, -3.4, 3.4, 0, 7, int(a)); s.at()
    m.box((px + 7, W0 + 4, ph - 4), (px + 21, y1, ph + 8), 'Clap', TRIM, .8, 1, along=1)
    for a, b, x1, z1 in ((W0 - 16, W1, -T, ph + 38), (W1, y1 + 20, HX, ph + 58)): A = [(px - 18, a, ph + 6), (px - 18, b, ph + 6), (x1, b, z1), (x1, a, z1)]; m.add(A + [(p[0], p[1], p[2] + 6) for p in A], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4], [1, 2, 6, 5]], 'Asphalt', shift=(0, 0)); blanket(s, [(p[0], p[1], p[2] + 6) for p in A], 23, 7, hang=8)
    icicles(s, (px - 19, W0, ph + 6), (px - 19, y1 + 14, ph + 6), 5, longest=64); lampshade(m, (-T, 226, 212), 180, (.05, .06, .055), arm=20)
    [m.box((px - 32 * (i + 1), 78, G0 - 20), (px - 32 * i, 222, -7 - 13 * i), 'Pine', (.46, .42, .37), 1.2, along=1) for i in range(2)]; [ridge(s.at((px - 32 * i, 0, -7 - 13 * i), (0, 0, 90)), 80, 220, 2, 31, 0, 7, i + 60) for i in range(2)]; s.at()
    # roofs
    Q = gableroof(m, -T, L - T, W0, W1 + 10, H, P1, 'y', over=34, rake=.01, trim=TRIM) ; Q2 = gableroof(m, HX, HX + HL, W1, HY1, HH, .95, 'y', over=36, rake=30, trim=TRIM)
    for q_, k in zip(Q + Q2, (5, 17, 23, 31)): blanket(s, q_, 25, k, bare=.24 if k == 23 else .03, cell=15); icicles(s, (q_[0].x, q_[0].y + 4, q_[0].z - 9), (q_[1].x, q_[1].y - 4, q_[1].z - 9), 5 + k, longest=52)
    chimney(m, 620, -150, H, H + 330, 50, 60, snow=s); chimney(m, HX + HL / 2 + 60, HY1 - 120, HH + 180, HH + HL / 2 * .95 + 100, 50, 64, snow=s); meter(left, m, 120)
    # a porch swing, the milk cans, a hand pump, a mail box, the wind pump without its sails
    w = Model('Farmhouse_Swing'); [w.box((-24 + 11 * i, -76, 44), (-14 + 11 * i, 76, 47), 'Clap', (.5, .53, .48), .6, 1, along=1) for i in range(4)]; [w.box((22, -76, 54 + 13 * i), (25, 76, 63 + 13 * i), 'Clap', (.5, .53, .48), .6, 1, along=1) for i in range(3)]; [w.tube([(x, y, 47), (4, y, 268)], .8, 'Rust', IRON, 6) or w.box((-24, y - 3, 66), (26, y + 3, 70), 'Clap', (.5, .53, .48), .6, 1) for y in (-74, 74) for x in (-22, 22)]; ridge(w.at((0, 0, 47), (0, 0, 90)), -72, 72, -20, 20, 0, 5, 3); w.at(); place('Farmhouse_Swing', (-60, 540, 0), 0, 'porch_swing')
    for i, (x, y) in enumerate(((-40, -252), (-44, -214))): m.at((x, y, -2)); m.lathe([[15, 0], [16, 2], [16, 40], [15, 46], [8, 56], [8, 62], [11, 66], [11, 70], [4, 73], [.1, 73]], 'Steel', (.6, .6, .58), 20)
    m.at((-560, 520, G0)); m.lathe([[14, -10], [14, 6], [6, 8], [5.4, 74], [8, 76], [8, 92], [5, 96], [.1, 97]], 'Rust', (.10, .22, .13), 16); m.tube([(0, 0, 80), (-20, 0, 82), (-27, 0, 74)], [4, 3.6, 3.2], 'Rust', (.10, .22, .13), 10); m.tube(curve([(6, 0, 92), (20, 0, 98), (36, 0, 74), (44, 0, 40)], 5), 1.8, 'Rust', (.10, .22, .13), 8); s.at((-560, 520, G0 + 94)); s.lathe([[8, 0], [6, 6], [.1, 9]], 'Drift', seg=12)
    t = Model('Farm_Windpump'); th = 900
    for x in (-1, 1):
        for y in (-1, 1): t.tube([(x * 105, y * 105, -40), (x * 16, y * 16, th)], 4, 'Rust', ZINC, 8)
    for i in range(7):
        a, b = i / 7, (i + 1) / 7; q0, q1 = 105 - 89 * (a * th + 40) / (th + 40), 105 - 89 * (b * th + 40) / (th + 40); C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for k in range(4): p, q = C[k], C[(k + 1) % 4]; t.tube([(p[0] * q0, p[1] * q0, a * th), (q[0] * q1, q[1] * q1, b * th)], 1.6, 'Rust', ZINC, 5); t.tube([(p[0] * q1, p[1] * q1, b * th), (q[0] * q1, q[1] * q1, b * th)], 1.8, 'Rust', ZINC, 5)
    t.box((-34, -34, th - 26), (34, 34, th - 20), 'Pine', (.4, .37, .32), 1); t.box((-20, -12, th), (24, 12, th + 26), 'Rust', ZINC, 3); O = Vector((-34, 0, th + 14)); [t.tube([tuple(O), tuple(O + Vector((0, 118 * math.cos(a), 118 * math.sin(a))))], 1.4, 'Rust', ZINC, 5) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]; t.tube([tuple(O + Vector((0, 78 * math.cos(a), 78 * math.sin(a)))) for a in np.linspace(0, 2 * math.pi, 31)[:-1]], 1.2, 'Rust', ZINC, 5, closed=True)
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 19)[:-1]):
        if i in (3, 4, 9, 13): continue
        d = lambda q_, a_: (0 + 9 * (a_ - a) / .13, q_ * math.cos(a_), q_ * math.sin(a_)); t.add([tuple(O + Vector(d(*z))) for z in ((52, a - .11), (118, a - .12), (118, a + .13), (52, a + .12))], [[0, 1, 2, 3]], 'Rust', (.50, .47, .43))
    t.box((24, -1, th + 10), (120, 1, th + 16), 'Rust', ZINC, .4); t.add([(110, 0, th - 26), (190, 0, th - 34), (190, 0, th + 60), (110, 0, th + 50)], [[0, 1, 2, 3]], 'Rust', (.45, .12, .08)); drifts(t, (-100, -100, 100, 100), 40, 160, 4); place('Farm_Windpump', (760, -900, G0), 24)
    drifts(s, (px + 4, W0, L - T, W1), 62, 200, 81, clear=[(px - 50, 150, 190)], lee=(0, -1), z=G0); drifts(s, (px + 4, W1 + 60, HX + HL, HY1), 66, 230, 83, clear=[(px - 50, 150, 190)], lee=(0, 1), z=G0); s.at(); [place(q_) for q_ in ('Farmhouse_Shell', 'Farmhouse_Snow', 'Farmhouse_Dark', 'Farmhouse_Lit')]
GROUND = G0
LAMPS = [{'at': (-T - 28, 226, 192), 'w': 22, 'size': 3}, {'at': (-90, -130, 140), 'w': 8, 'size': 50, 'lit': True}, {'at': (330, W0 - 80, 150), 'w': 7, 'size': 50, 'lit': True}]
SHOTS = {'front': ((-1650, -520, 140), (100, 270, 330), 60, 1.5), 'near': ((-640, -240, 120), (0, 120, 150), 66, 1.3), 'side': ((-900, 1900, 140), (300, 600, 330), 58, 1.7), 'road': ((-2300, -1200, 150), (200, 150, 380), 50, 1.6)}
TREES = [(1400, 100), (1450, 700), (1300, 1300), (1700, -700), (900, 1700)]
def CLEARING(x, y): return (x < 1250 and -1500 < y < 1500) or (y < -500 and x < 1700)
run(globals())
