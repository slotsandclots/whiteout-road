"""The small railroad station at Tamarack Junction: one waiting room under a wide roof, a bay for the station master, a platform of planks. The room is not finished inside: dark or lit sheets stand behind the glass.
z = 0 is the platform and the floor, the field lies 40 lower. The front (-x) looks at the track. Zero is the middle of the front wall's inside.
python station.py look front,near,end,back [full] [lit]"""
from bkit import *
NAME = 'station'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -500 - T, 500 + T, 520 + 2 * T, 330; X = L - T; PF = 330; OUT = (-T - PF, -640, X, 640); PITCH = .58; WALL, TRIM, BROWN = (.70, .58, .34), (.24, .13, .08), (.38, .22, .13)
def clock(m, at, yaw):
    """A round station clock that has stopped at ten to four."""
    m.at(at, (0, 0, yaw)); m.tube([(0, -64, 34), (0, -8, 34), (0, 0, 27)], 1.8, 'Rust', IRON, 8); m.tube([(0, -64, 14), (0, -34, 34)], 1.4, 'Rust', IRON, 6); m.box((-4, -65, 8), (4, -62, 40), 'Rust', IRON, .5); m.M = m.M @ Matrix.Rotation(math.pi / 2, 4, 'Y'); m.lathe([[27, -7], [29, -5], [29, 5], [27, 7]], 'Rust', (.06, .07, .07), 32, cap=False); [m.lathe([[.1, z], [27.5, z]], 'Enamel', (.85, .83, .74), 32, cap=False) for z in (-6, 6)]
    for z in (-6.7, 6.7):
        for i in range(12): a = i * math.pi / 6; m.box((22 * math.cos(a) - 1.4, 22 * math.sin(a) - 1.4, z - .2), (22 * math.cos(a) + 1.4, 22 * math.sin(a) + 1.4, z + .2), 'Plain', DARK, 0)
        for q, l, w in ((115, 13, 1.3), (300, 20, .9)): a = math.atan2(math.copysign(1, z) * math.sin(math.radians(q)), -math.cos(math.radians(q))); m.add([(-w * math.sin(a), w * math.cos(a), z), (w * math.sin(a), -w * math.cos(a), z), (l * math.cos(a), l * math.sin(a), z)], [[0, 1, 2]], 'Plain', DARK)
    m.at()
def build():
    m, s, dk, lt = (Model('Station_' + k) for k in ('Shell', 'Snow', 'Dark', 'Lit')); W = W1 - W0; u = lambda y: y - W0; rise = L / 2 * PITCH; r = random.Random(7); BX = -T - 96; bay = (60, 330)
    F = Face((-T, W0), 90, W, H, z0=-60, holes=[(u(-215), u(-115), 0, 214), (u(-420), u(-290), 88, 214), (u(bay[0]), u(bay[1]), 0, 250), (u(385), u(470), 88, 214)]); A = Face((X, W0), 180, L, H, gable=rise, z0=-60, holes=[(120, 240, 88, 214), (330, 450, 88, 214), (L / 2 - 40, L / 2 + 40, 350, 440)]); B = Face((-T, W1), 0, L, H, gable=rise, z0=-60, holes=[(100, 340, 0, 230), (L / 2 - 40, L / 2 + 40, 350, 440)]); C = Face((X, W1), 270, W, H, z0=-60, holes=[(u(-60), u(40), 0, 210), (u(-380), u(-260), 88, 214), (u(180), u(300), 88, 214)])
    for i, f in enumerate((F, A, B, C)): clapboards(f, m, WALL, 120 + i, step=13); f.on(m); e = [0] + sorted(q for h in f.holes if h[2] == 0 for q in h[:2]) + [f.W]; [m.box((p, 0, -60), (q, 4.5, 74), 'Clap', BROWN, .6, 1, along=0) for p, q in zip(e[::2], e[1::2])]; [m.box((p, 0, 74), (q, 8, 81), 'Clap', TRIM, .8, 1, along=0) for p, q in zip(e[::2], e[1::2])]
    m.at(); [m.box((x - (3 if x < 0 else 13), y - (3 if y < 0 else 13), -40), (x + (13 if x < 0 else 3), y + (13 if y < 0 else 3), H - 4), 'Clap', TRIM, .8, 1, along=2) for x in (-T, X) for y in (W0, W1)]
    for f in (F, A, B, C):
        for i, h in enumerate(f.holes):
            if h[2] > 80: window(f, m, h, s, (3, 4) if h[3] - h[2] > 100 else (2, 2), TRIM, (.62, .56, .42), hung=h[2] < 200, seed=i + int(f.yaw)); behind(f, dk, lt, h, curtain=None)
    d = F.holes[0]; doorframe(F, m, d, TRIM); behind(F, dk, lt, d, curtain=None); door('Station_Door', 100, 214, BROWN, light=108); shut(F, 'Station_Door', d, id='front_door'); d = C.holes[0]; doorframe(C, m, d, TRIM); behind(C, dk, None, d, curtain=None); C.on(m); m.box((d[0] + 3, -8, 2), (d[1] - 3, -4, d[3] - 3), 'Clap', BROWN, .6); m.box((d[0] - 12, 0, -60), (d[1] + 12, 44, -16), 'Pine', (.42, .37, .32), 1.5, along=0)
    d = B.holes[0]; doorframe(B, m, d, TRIM); behind(B, dk, None, d, curtain=None); B.on(m); [m.box((d[0] + 4 + 14.5 * i, -8, 2), (d[0] + 18 + 14.5 * i, -4, d[3] - 4), 'Clap', tone(BROWN, r, .12), .4, 1, along=2) for i in range(16)]; [m.box((d[0] + 6, -4, z), (d[1] - 6, -1, z + 16), 'Clap', TRIM, .8, 1, along=0) for z in (26, 186)]      # sliding door for freight
    # the station master's bay: windows on three sides, so that both ways along the track can be seen
    y0, y1 = bay; m.at(); m.box((BX, y0, -60), (-T, y1, 0), 'Cast', (.7, .67, .62), 1); m.box((BX, y0, 250), (-T, y1, 262), 'Clap', TRIM, 1, 1)
    for f in (Face((BX, y0), 90, y1 - y0, 250, holes=[(35, 235, 88, 214)]), Face((-T, y0), 180, -T - BX, 250, holes=[(18, 78, 88, 214)]), Face((BX, y1), 0, -T - BX, 250, holes=[(18, 78, 88, 214)])): clapboards(f, m, WALL, 140 + int(f.yaw), step=13); h = f.holes[0]; window(f, m, h, s, (4, 4) if h[1] > 100 else (2, 4), TRIM, (.62, .56, .42), seed=int(f.yaw)); behind(f, dk, lt, h, curtain=None, d=-9); f.on(m); m.box((0, 0, 0), (f.W, 4.5, 74), 'Clap', BROWN, .6, 1, along=0); m.box((-3, 0, 74), (f.W + 3, 8, 81), 'Clap', TRIM, .8, 1, along=0)
    m.at(); [m.box((BX - 3, y - 6, 0), (BX + 10, y + 6, 250), 'Clap', TRIM, .8, 1, along=2) for y in (y0 + 3, y1 - 3)]
    # platform: planks on heavy timbers, worn edge
    r = random.Random(3); P0 = -T - PF
    for i in range(80): y = -640 + 16 * i; m.box((P0 + r.uniform(-2, 2), y + .3, -8), (X + 40 if abs(y + 8) > 520 else -T - 1, y + 15.6, -.6), 'Pine', tone((.46, .41, .35), r, .15), .6, 1, along=0)
    m.box((P0 + 4, -638, -34), (P0 + 20, 638, -8), 'Pine', (.34, .30, .26), 1.5, 1, along=1); [m.box((P0 + 6, y - 10, -64), (P0 + 26, y + 10, -34), 'Pine', (.34, .30, .26), 1.5, along=2) for y in range(-620, 640, 155)]; [m.box((P0 + 10, y - 6 * k, -30), (X + 36, y, -8), 'Pine', (.34, .30, .26), 1, along=0) for k, y in ((-1, -640), (1, 640))]; [m.box((P0 - 34, a, -64), (P0 + 2, a + 160, -24), 'Pine', (.42, .37, .32), 1.5, along=1) for a in (-300,)]
    # wide eaves on brackets on every side, a low hipped feel from the deep roof
    Q = gableroof(m, -T, X, W0, W1, H + 4, PITCH, 'y', over=170, rake=120, mat='Shingle', tint=(.62, .66, .60), trim=TRIM)
    for f, us in ((F, (12, 260, 540, 860, W - 12)), (C, (12, 340, 690, W - 12)), (A, (10, L - 10)), (B, (10, L - 10))):
        f.on(m); reach = 140 if f in (F, C) else 105; drop = reach * PITCH if f in (F, C) else 0
        for q in us:
            if f is F and q == 540: q = u(bay[0]) - 14
            if f is F and q == 860: q = u(bay[1]) + 16
            z = H - 4; m.box((q - 6, 0, z - 125), (q + 6, 8, z), 'Clap', TRIM, 1, 1, along=2); m.tube([(q, 6, z - 112), (q, reach * .45, z - 78 - drop * .2), (q, reach, z - 14 - drop)], 6.5, 'Clap', TRIM, 4); m.tube([(q, 0, z - 2), (q, reach + 8, z - 4 - drop)], 6.5, 'Clap', TRIM, 4)
    m.at(); chimney(m, 330, -240, H, H + rise + 90, 60, 74, s)
    # name boards at both ends and over the front, left empty; clock, lamps, a bench, a hand cart, a semaphore
    for f, q, z in ((A, L / 2, 262), (B, L / 2, 262)): f.on(m); m.box((q - 150, 4, z), (q + 150, 9, z + 46), 'Clap', (.52, .50, .43), 1, 1, along=0); frame(m, q - 154, q + 154, z - 4, z + 50, 3, 11, 5, 'Clap', TRIM)
    m.at(); m.box((-T - 163, -330, 190), (-T - 157, -30, 233), 'Clap', (.52, .50, .43), 1, 1, along=1); [m.tube([(-T - 160, y, 233), (-T - 160, y, 243)], 1.4, 'Rust', IRON, 6) for y in (-300, -60)]; clock(m, (-T - 64, -30, 214), 90); lampshade(m, (-T - 4, -90, 250), 180, (.05, .10, .08), arm=30); lampshade(m, (-T - 4, 430, 250), 180, (.05, .10, .08), arm=30)
    m.at((-T - 40, -400, 0)); [m.box((-22 + 12 * i, -90, 43), (-12 + 12 * i, 90, 46), 'Clap', BROWN, .8, 1, along=1) for i in range(4)]; [m.box((26 + 1 * i, -90, 54 + 13 * i), (28 + 1 * i, 90, 64 + 13 * i), 'Clap', BROWN, .8, 1, along=1) for i in range(3)]; [m.box((-20, y - 3, 0), (26, y + 3, 43), 'Rust', IRON, 1) or m.tube([(24, y, 40), (30, y, 94)], 2, 'Rust', IRON, 6) for y in (-76, 76)]
    m.at((-T - 190, 520, 0), (0, 0, 14)); [m.box((-110, -56 + 14 * i, 40), (110, -43 + 14 * i, 44), 'Pine', tone((.44, .37, .29), r), .8, 1, along=0) for i in range(8)]; [m.tube([(x + 26 * math.cos(a), y, 26 + 26 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], 2, 'Rust', IRON, 6, closed=True) or [m.tube([(x, y, 26), (x + 26 * math.cos(a), y, 26 + 26 * math.sin(a))], 1, 'Rust', IRON, 4) for a in np.arange(0, 6.2, 1.05)] for x in (-66, 66) for y in (-50, 50)]; m.tube([(110, -40, 42), (158, -30, 84), (158, 30, 84), (110, 40, 42)], 2, 'Rust', IRON, 6)      # baggage cart
    m.at((P0 + 40, -560, 0)); m.box((-9, -9, -60), (9, 9, 20), 'Cast', (.7, .67, .6), 1); m.tube([(0, 0, 0), (0, 0, 560)], 6, 'Rust', (.40, .39, .36), 10); [m.tube([(12, q, 0), (12, q, 540)], 1, 'Rust', IRON, 5) for q in (-14, 14)]; [m.box((11, -14, 26 + 30 * i), (13, 14, 28 + 30 * i), 'Rust', IRON, 0) for i in range(17)]; m.lathe([[7, 556], [9, 562], [.1, 586]], 'Rust', IRON, 10); m.M = m.M @ Matrix.Translation((-8, 0, 520)) @ Matrix.Rotation(math.radians(28), 4, 'X'); m.box((-2, 8, -9), (0, 128, 9), 'Clap', (.52, .09, .05), .5, 1); m.box((-3, 100, -9), (.6, 110, 9), 'Clap', (.75, .73, .66), .3, 1); m.box((-3, -24, -8), (4, 6, 8), 'Rust', IRON, 1)
    m.at(); s.at()
    for q_, k in zip(Q, (3, 13)): blanket(s, q_, 34, k, hang=12, cell=22); icicles(s, (q_[0].x, q_[0].y + (4 if q_[0].y < q_[1].y else -4), q_[0].z - 9), (q_[1].x, q_[1].y, q_[1].z - 9), 5 + k, longest=80, per=16)
    def fallen(a, b):      # snow on the half of the platform that the roof does not cover, thin at both ends and towards the wall
        w = 178 - 44 * n3(b * 14, 1, 3); x = -7 + w * a; e = min(1, (x + 7) / 16) ** .5 * min(1, b * 14, (1 - b) * 14) ** .5 * min(1, (1 - a) * 3) ** .8; return (P0 + x, -641 + 1282 * b, -9 * max(0, 1 - (x + 7) / 6) - .8 * min(1, (x + 7) / 6) + (19 + 7 * n3(a * 3, b * 24, 2)) * e)
    snowsheet(s, fallen, 16, 72, lip=1.7)
    drifts(s, (-T, W0 - 130, X + 40, W1 + 130), 44, 170, 91, clear=[(-T - 60, y, 260) for y in (-300, 0, 300)], lee=(0, 1), z=-36, floor=-13, step=20); s.at(); [place(n) for n in ('Station_Shell', 'Station_Snow', 'Station_Dark', 'Station_Lit')]
GROUND = -40
LAMPS = [{'at': (-T - 36, -90, 230), 'w': 22, 'size': 4}, {'at': (-T - 36, 430, 230), 'w': 22, 'size': 4}, {'at': (-100, -355, 150), 'w': 8, 'size': 50, 'lit': True}, {'at': (-T - 170, 195, 150), 'w': 12, 'size': 60, 'lit': True}]
SHOTS = {'clock': ((-420, 40, 160), (-60, -60, 210), 60, 1.3), 'front': ((-1300, -900, 170), (0, 0, 200), 62, 1.6), 'near': ((-330, -330, 160), (0, 130, 170), 76, 1.3), 'end': ((-900, 1500, 150), (100, 200, 200), 56, 1.8), 'back': ((1700, -1100, 160), (200, 0, 200), 60, 2.2)}
TREES = [(1500, -700), (1450, 300), (1300, 1100)]
def CLEARING(x, y): return x < 1200
run(globals())
