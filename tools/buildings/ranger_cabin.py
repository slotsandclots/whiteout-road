"""The ranger's log cabin, a place where a run can end: one room, a stove pipe, a deep porch; a woodshed and an outhouse beside it. Shed and outhouse are models of their own and can stand anywhere.
python ranger_cabin.py look front,near,side,yard,back [full] [lit]"""
from bkit import *
NAME = 'ranger_cabin'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -300 - T, 300 + T, 640 + 2 * T, 262; OUT = (-T - 180, W0, L - T, W1); PITCH = .62; G0 = -34; TRIM, WOOD, OLD = (.12, .19, .13), (.50, .42, .34), (.42, .38, .33)
def billet(m, k, r, n=6, ends=(-1,)):
    """One piece of split wood along the local z, its cut face pale: whole, halved or quartered, no two alike."""
    kind = r.random(); c = tone((1, .93, .82), r, .25); w = r.uniform(.8, 1.12) * k; o = (r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6))
    if kind < .35: P = [(w * r.uniform(.9, 1.05) * math.cos(2 * math.pi * i / 6), w * r.uniform(.9, 1.05) * math.sin(2 * math.pi * i / 6)) for i in range(6)]
    elif kind < .65: P = [(1.2 * w * math.cos(a), 1.2 * w * math.sin(a) - w * .45) for a in (0, .8, 1.57, 2.34, 3.14)]
    else: P = [(-.75 * w, -.75 * w), (w * .95, -.7 * w), (w * .62, w * .35), (-.6 * w, w * .95)]
    P = [(x + o[0], y + o[1]) for x, y in P]; n = len(P); l = 19 + r.uniform(-2.5, 1.5); m.add([(*p, z) for z in (-l, l) for p in P], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'Bark', c)
    for e in ends: m.add([(*p, e * l) for p in P], [list(range(n))], 'Pine', tone((.80, .62, .42), r, .28))
def split(m, x0, y, x1, z0, rows, seed, yaw=0):
    """Split logs in a stack, their ends to -y before turning."""
    r = random.Random(seed); n = int((x1 - x0) / 15)
    for j in range(rows):
        for i in range(n):
            if j == rows - 1 and r.random() < .4: continue
            k = r.uniform(6, 8); m.at((x0 + i * 15 + (7 if j % 2 else 0), y, z0 + 6 + j * 12.6), (0, 0, yaw)); m.M = m.M @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z'); billet(m, k, r, 6, (-1, 1))
    m.at()
def woodshed():
    m, s = Model('Woodshed'), Model('Woodshed_Snow'); r = random.Random(2)
    for x in (4, 196):
        for y in (-150, 0, 150): m.box((x - 5, y - 5, -20), (x + 5, y + 5, 206 if x < 100 else 168), 'Pine', tone(WOOD, r), 1, 1, along=2)
    F = Face((206, 160), 270, 320, 170); battens(F, m, OLD, 31, 20)
    for y, yaw, o in ((-158, 0, (206, -158)), (158, 0, (0, 158))): battens(Face(o, 180 if y < 0 else 0, 206, 160), m, OLD, 33 + int(y > 0), 20)
    m.at(); [m.box((x - 5, -166, z), (x + 5, 166, z + 10), 'Pine', WOOD, 1, 1, along=1) for x, z in ((4, 204), (196, 166))]; A = [(-46, -178, 219), (-46, 178, 219), (232, 178, 167), (232, -178, 167)]; m.add(A + [(p[0], p[1], p[2] + 5) for p in A], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4], [1, 2, 6, 5], [2, 3, 7, 6]], 'Corrugate', (.44, .30, .24), shift=(0, 0))
    blanket(s, [(p[0], p[1], p[2] + 5) for p in A], 26, 5, open_top=False); icicles(s, (-47, -174, 218), (-47, 174, 218), 3, longest=40)
    for i, x in enumerate((60, 104, 148)):
        for j in range((13, 14, 12)[i]):
            for k in range(19): q = r.uniform(6, 8); m.at((x, -140 + k * 15.4 + (6 if j % 2 else 0), 2 + j * 12.5)); m.M = m.M @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z'); (i == 0 or j > (13, 14, 12)[i] - 3 or i == 2 and k in (0, 18)) and billet(m, q, r, 6)
    m.at((-96, 40, -4)); m.lathe([[28, 0], [24, 12], [23, 46]], 'Bark', (1, 1, .95), 16, cap=False); m.lathe([[23, 46], [.1, 46.5]], 'Pine', (.80, .64, .44), 16); m.at((-96, 34, 41), (0, 26, 40)); m.tube([(0, 0, 4), (0, 0, 78)], 1.7, 'Pine', (.75, .62, .44), 8); m.box((-9, -1.6, -2), (7, 1.6, 9), 'Steel', (.45, .45, .45), .8); m.at()      # block and axe
    split(m, -150, -60, -104, -3, 2, 9, 0); m.at(); drifts(s, (0, -160, 206, 160), 34, 130, 8, clear=[(-70, 20, 170)], z=4, lee=(0, -1)); s.at()
def outhouse():
    m, s = Model('Outhouse'), Model('Outhouse_Snow'); r = random.Random(4); a = Face((-60, -58), 90, 116, 196, holes=[(18, 98, 6, 186)]); b = Face((60, -58), 180, 120, 196); c = Face((-60, 58), 0, 120, 196); d = Face((60, 58), 270, 116, 196)
    for i, F in enumerate((a, b, c, d)): battens(F, m, OLD, 40 + i, 17)
    a.on(m); frame(m, 0, 116, 186, 226, -3, 0, 20, 'Clap', OLD); m.at(); m.box((-66, -64, -20), (64, 64, 4), 'Pine', WOOD, 1); [m.add([(x, -58, 196), (x, 58, 196), (x, 58, 196 + (46 if x < 0 else 0)), (x, -58, 196 + (46 if x < 0 else 0))], [[0, 1, 2, 3]], 'Pine', OLD) for x in (-59,)]; [m.add([(-60, y, 194), (60, y, 194), (-60, y, 242)], [[0, 1, 2]], 'Pine', OLD) for y in (-57.6, 57.6)]
    A = [(-88, -76, 254), (-88, 76, 254), (80, 76, 188), (80, -76, 188)]; m.add(A + [(p[0], p[1], p[2] + 5) for p in A], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4], [1, 2, 6, 5], [2, 3, 7, 6]], 'Shingle', (.9, .85, .8)); blanket(s, [(p[0], p[1], p[2] + 5) for p in A], 24, 9, open_top=False, cell=9); icicles(s, (-89, -72, 253), (-89, 72, 253), 6, longest=30)
    q = Model('Outhouse_Door'); n = 6; [q.box((i * 13.1, -1.4, 0), (i * 13.1 + 12.6, 1.4, 176), 'Clap', tone(TRIM, r, .15), .4, 1, along=2) for i in range(n)]; [q.box((2, 1.4, z), (76, 3.8, z + 10), 'Clap', TRIM, .5, 1, along=0) for z in (20, 146)]; q.tube([(6, 2.6, 28), (72, 2.6, 148)], 4.4, 'Clap', TRIM, 4); q.box((66, 1.4, 92), (76, 5, 96), 'Pine', WOOD, .6)
    q.add([(39 + 9 * math.cos(t), 1.9, 128 + 9 * math.sin(t)) for t in np.linspace(-1.9, 1.9, 14)] + [(43 + 5.4 * math.cos(t), 1.9, 128 + 7 * math.sin(t)) for t in np.linspace(1.7, -1.7, 12)], [list(range(26))], 'Plain', (.004, .004, .004))      # a moon cut in the door
    m.at(); m.tube([(70, 40, 0), (70, 40, 262)], 5, 'Rust', ZINC, 10); drifts(s, (-60, -58, 60, 58), 36, 110, 12, clear=[(-110, 0, 110)], z=4, lee=(0, 1), step=10); s.at()
def build():
    m = Model('RangerCabin_Shell'); s = Model('RangerCabin_Snow'); dk, lt = Model('RangerCabin_Dark'), Model('RangerCabin_Lit'); W = W1 - W0; u = lambda y: y - W0; rise = W / 2 * PITCH; r = random.Random(9)
    front = Face((-T, W0), 90, W, H, gable=rise, holes=[(u(-45), u(45), 0, 204), (u(-230), u(-120), 95, 195), (u(120), u(230), 95, 195), (u(-32), u(32), 342, 402)], z0=-6); side = [(140, 240, 95, 190), (430, 530, 95, 190)]
    left = Face((L - T, W0), 180, L, H, holes=side, z0=6); right = Face((-T, W1), 0, L, H, holes=[side[0]], z0=6); back = Face((L - T, W1), 270, W, H, gable=rise, z0=-6, holes=[(270, 360, 95, 190)])
    for i, F in enumerate((front, left, right, back)): logs(F, m, (.96, .90, .80), 170 + i, r0=12, out=24)
    m.at(); m.box((-T - 4, W0 - 4, G0 - 20), (L - T + 4, W1 + 4, -2), 'Cast', (.62, .60, .56), 2)
    for F in (front, left, right, back):
        for i, h in enumerate(F.holes):
            if h[2]: window(F, m, h, s, (2, 2), TRIM, casing=11, proud=8, seed=i + int(F.yaw)); behind(F, dk, lt, h, curtain=(.30, .20, .12), drawn=.17 + .05 * i)
    d = front.holes[0]; doorframe(front, m, d, TRIM, casing=12, proud=8); behind(front, dk, lt, d, curtain=None); q = door('RangerCabin_Door', 90, 204, (.70, .54, .36), mat='Wood', panels=1); [q.box((4, 1.5, z), (82, 4.2, z + 10), 'Rust', IRON, .6) for z in (32, 164)]; shut(front, 'RangerCabin_Door', d, id='front_door')
    front.on(m); m.box((u(-72), 14, 222), (u(72), 18, 258), 'Pine', (.52, .42, .30), 1.2, 1, along=0)      # the small board for a name
    # porch
    px, ph = -T - 170, 238
    for i in range(12): m.at(); m.box((px + i * 14.2, W0 + 4, -7), (px + 13.7 + i * 14.2, W1 - 4, -2), 'Pine', tone((.50, .43, .36), r, .13), .6, 1, along=1)
    m.box((px - 2, W0 + 2, -22), (px + 6, W1 - 2, -7), 'Pine', WOOD, 1, along=1)
    for y in (-296, -84, 84, 296): m.tube([(px + 10, y, G0 - 20), (px + 10, y, ph)], 10, 'Bark', tone((1, .95, .85), r, .1), 12); [m.tube([(px + 10, y + k * 5, ph - 52), (px + 10, y + k * 44, ph - 3)], 4.6, 'Bark', (1, .95, .85), 8) for k in (-1, 1) if abs(y + k * 44) < 310]
    m.tube([(px + 10, W0 - 20, ph + 4), (px + 10, W1 + 20, ph + 4)], 11, 'Bark', (1, .95, .85), 12)
    for a, b in ((-296, -84), (84, 296)): [m.tube([(px + 10, a, z), (px + 10, b, z)], 4, 'Bark', (1, .95, .85), 8) for z in (16, 80)]; [m.tube([(px + 10, a + (b - a) * (i + .5) / 8, 16), (px + 10, a + (b - a) * (i + .5) / 8 + r.uniform(-2, 2), 80)], 2.4, 'Bark', tone((1, .95, .85), r, .12), 6) for i in range(8)]; s.at((px + 10, 0, 83.5), (0, 0, 90)); ridge(s, a + 8, b - 8, -4, 4, 0, 8, int(a)); s.at()
    A = [(px - 30, W0 - 26, ph + 8), (px - 30, W1 + 26, ph + 8), (-T, W1 + 26, ph + 62), (-T, W0 - 26, ph + 62)]; m.add(A + [(p[0], p[1], p[2] + 7) for p in A], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4], [1, 2, 6, 5]], 'Shingle', (.9, .85, .8)); [m.tube([(px - 22, y, ph + 7), (-T, y, ph + 58)], 4.4, 'Bark', (1, .95, .85), 7) for y in range(-280, 290, 80)]
    blanket(s, [(p[0], p[1], p[2] + 7) for p in A], 27, 7, hang=10); icicles(s, (px - 31, W0 - 22, ph + 8), (px - 31, W1 + 22, ph + 8), 5, longest=66); lampshade(m, (-T - 11, 82, 216), 180, (.04, .045, .045), arm=20)
    for i in range(2): m.box((px - 32 * (i + 1), -70, G0 - 20), (px - 32 * i, 70, -7 - 13 * i), 'Pine', (.46, .40, .34), 1.2, along=1); ridge(s.at((px - 32 * i, 0, -7 - 13 * i), (0, 0, 90)), -68, 68, 2, 30, 0, 7, i + 60)
    s.at()
    for i in range(12):
        for j in range(6): k = r.uniform(5.6, 7.6); m.at((-T - 40, -286 + i * 15 + (7 if j % 2 else 0), 5 + j * 12.6)); m.M = m.M @ Matrix.Rotation(math.pi / 2, 4, 'Y'); billet(m, k, r, 6, (-1, 1))
    m.at((-T - 44, 200, -2)); m.box((-20, -74, 40), (20, 74, 45), 'Pine', WOOD, 1.2, along=1); [m.box((-17, y - 4, 0), (17, y + 4, 40), 'Pine', WOOD, 1) for y in (-58, 58)]; m.at()
    for y in (72, 83):      # skis against the wall, their tips bent forward
        Z = [(-T - 24, -1), (-T - 17, 90), (-T - 11, 165), (-T - 11, 178), (-T - 14, 187), (-T - 20, 194)]; m.add([(x - d, y + k * w, z) for (x, z), w in zip(Z, (4, 3.6, 4, 4, 3.4, 1.6)) for d, k in ((0, -1), (0, 1), (1.8, 1), (1.8, -1))], [[j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i] for j in range(5) for i in range(4)] + [[20, 21, 22, 23]], 'Pine', (.62, .30, .16), along=2)
    [m.tube([(-T - 26, y, -1), (-T - 12, y + 1, 122)], 1, 'Pine', (.8, .7, .5), 6) for y in (92, 98)]      # bench, skis against the wall
    Q = gableroof(m, -T, L - T, W0, W1, H + 4, PITCH, 'x', over=56, rake=40, mat='Shingle', tint=(.9, .85, .8), trim=(.28, .20, .13))
    for q_, k in zip(Q, (3, 13)): blanket(s, q_, 34, k, bare=.05 if k == 13 else 0, hang=12, cell=15); icicles(s, (q_[0].x + 4, q_[0].y, q_[0].z - 9), (q_[1].x - 4, q_[1].y, q_[1].z - 9), 5 + k, longest=74)
    z = H + (W1 - 180) * PITCH; m.at((480, 180, z - 6)); m.lathe([[17, 0], [13, 26], [10, 28]], 'Rust', ZINC, 16, cap=False); m.tube([(0, 0, 0), (0, 0, 226)], 9.5, 'Rust', (.16, .13, .12), 14); m.lathe([[9, 226], [22, 234], [.1, 250]], 'Rust', (.16, .13, .12), 16); m.at()
    right.on(m); m.box((330, 12, 120), (420, 14, 124), 'Pine', WOOD, .5); [m.tube([(342 + 22 * i, 13, 120), (342 + 22 * i + 2, 15, 52)], 1.4, 'Pine', (.75, .62, .44), 7) for i in range(4)]; [m.box((334 + 22 * i, 13, 40), (352 + 22 * i, 16, 62 + 6 * (i % 2)), 'Rust', IRON, .6) for i in range(4)]; m.at()      # tools on the wall
    drifts(s, (-T, W0, L - T, W1), 52, 180, 91, clear=[(px - 40, 0, 230), (-T - 80, -200, 150), (-T - 80, 200, 150)], lee=(0, 1), z=G0 + 4); s.at(); [place(n) for n in ('RangerCabin_Shell', 'RangerCabin_Snow', 'RangerCabin_Dark', 'RangerCabin_Lit')]
    woodshed(); outhouse(); [place(n, (40, 720, G0), 0, 'woodshed' if n == 'Woodshed' else None) for n in ('Woodshed', 'Woodshed_Snow')]; [place(n, (520, -760, G0), 25, 'outhouse' if n == 'Outhouse' else None) for n in ('Outhouse', 'Outhouse_Snow')]; a = math.radians(25); place('Outhouse_Door', (520 - 61 * math.cos(a) + 38 * math.sin(a), -760 - 61 * math.sin(a) - 38 * math.cos(a), G0 + 7), 115, 'outhouse_door')
GROUND = G0
LAMPS = [{'at': (-T - 38, 82, 196), 'w': 20, 'size': 3}, {'at': (-90, -175, 140), 'w': 7, 'size': 50, 'lit': True}, {'at': (-90, 175, 140), 'w': 7, 'size': 50, 'lit': True}, {'at': (200, W0 - 70, 140), 'w': 5, 'size': 50, 'lit': True}]
SHOTS = {'gable': ((-900, 260, 160), (0, 0, 330), 50, 1.7), 'front': ((-1250, -520, 130), (80, 60, 190), 60, 1.6), 'near': ((-430, -110, 130), (0, 20, 135), 66, 1.3), 'side': ((-700, -1500, 140), (300, -350, 170), 56, 1.7), 'yard': ((-620, 560, 130), (60, 720, 90), 60, 1.6), 'back': ((1250, 620, 170), (250, -150, 170), 66, 2.4)}
TREES = [(1100, -500), (1150, 200), (1050, 800), (300, -1250), (200, 1300), (800, 1250)]
def CLEARING(x, y): return -900 < x < 850 and -1000 < y < 1050
run(globals())
