"""Hardware store, room `hardware`: a wooden false front on Main Street, porch along the pavement, a loading door at the side.
python hardware.py look front,near,side,road [full] [lit]"""
from bkit import *
NAME = 'hardware'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -360 - T, 360 + T, 1200 + 2 * T, 350; OUT = (-T - 170, W0, L - T, W1); PAINT, TRIM, WOOD = (.33, .10, .07), (.68, .64, .53), (.42, .38, .33); FH = 640
def barrel(m, r, tint): m.lathe([[r * .86, 0], [r * .96, 18], [r, 40], [r * .96, 62], [r * .86, 80], [r * .86, 80], [r * .80, 80], [r * .80, 74]], 'Pine', tint, 20, cap=False); m.lathe([[r * .81, 72], [r * .81, 74]], 'Pine', tint, 20); [m.lathe([[r * k + .7, z], [r * k + .7, z + 4]], 'Rust', IRON, 20, cap=False) for k, z in ((.90, 6), (.985, 26), (.985, 50), (.90, 70))]
def build():
    m = Model('Hardware_Shell'); s = Model('Hardware_Snow'); dk, lt = Model('Hardware_Dark'), Model('Hardware_Lit'); W = W1 - W0; u = lambda y: y - W0; rise = W / 2 * .5
    front = Face((-T, W0), 90, W, FH, holes=[(u(-55), u(55), 0, 215), (u(-320), u(-90), 60, 245), (u(90), u(320), 60, 245), (u(-190), u(-120), 380, 490), (u(120), u(190), 380, 490)]); right = Face((-T, W1), 0, L, H, holes=[(700, 960, 0, 260), (300, 390, 110, 210)]); left = Face((L - T, W0), 180, L, H, holes=[(300, 390, 110, 210), (800, 890, 110, 210)]); back = Face((L - T, W1), 270, W, H, gable=rise)
    clapboards(front, m, PAINT, 61, fallen=.012); battens(right, m, WOOD, 62); battens(left, m, WOOD, 63); battens(back, m, WOOD, 64)
    # back of the false front, its cornice with brackets, corner boards
    m.at(); m.box((-T + 1, W0, H - 40), (2, W1, FH), 'Pine', (.30, .27, .23), 0); m.box((-T - 26, W0 - 14, FH), (8, W1 + 14, FH + 12), 'Clap', TRIM, 1.5, 1, along=1); m.box((-T - 16, W0 - 8, FH - 16), (4, W1 + 8, FH), 'Clap', TRIM, 1, 1, along=1)
    for i in range(9): y = W0 + 20 + i * (W - 40) / 8; m.extrude([(-T - 22, FH - 2), (-T - 1, FH - 2), (-T - 1, FH - 44), (-T - 6, FH - 40), (-T - 10, FH - 22), (-T - 20, FH - 14)], 1, y - 5, y + 5, 'Clap', TRIM)
    for y in (W0, W1): m.box((-T - 3, y - 2 if y < 0 else y - 13, 0), (-T + 10, y + 13 if y < 0 else y + 2, FH - 14), 'Clap', TRIM, .6, 1, along=2)
    m.box((-T - 7, -300, 520), (-T, 300, 600), 'Clap', (.60, .57, .47), 1, 1, along=1); front.on(m); frame(m, u(-300), u(300), 520, 600, 0, 9, 6, 'Clap', TRIM)      # the empty name board
    for y in (-170, 0, 170): lampshade(m, (-T - 8, y, 606), 180, (.05, .06, .055), arm=48)
    doorframe(front, m, front.holes[0], TRIM); behind(front, dk, lt, front.holes[0], curtain=None); door('Hardware_Door', 110, 215, (.10, .16, .13), light=88, panels=1); shut(front, 'Hardware_Door', front.holes[0], id='front_door')
    for i, h in enumerate(front.holes[1:3]):
        shopwindow(front, m, h, 2, metal=TRIM, transom=205); behind(front, dk, lt, h, curtain=None); front.on(lt)
        for k in range(6):      # tools hanging in the window
            x = h[0] + 24 + k * 34; z = 190 - (k * 37 % 20); lt.box((x - 1.4, -T - 9, z - 92), (x + 1.4, -T - 7, z), 'Plain', (.02, .017, .015), .4, 1); kind = (k + i) % 3; lt.box((x - (12, 9, 3)[kind], -T - 9.4, z - (120, 98, 130)[kind]), (x + (12, 9, 3)[kind], -T - 6.6, z - 90), 'Plain', (.02, .017, .015), .8, 1)
    for i, h in enumerate(front.holes[3:]): window(front, m, h, s, (2, 4), TRIM, seed=i + 2, broken=((1, 2), (1, 3), (0, 3)) if i else ()); behind(front, dk, lt, h, curtain=(.2, .17, .13) if not i else None)
    for F in (left, right):
        for h in F.holes:
            if h[2]: window(F, m, h, s, (2, 4), WOOD, seed=int(h[0]) + int(F.yaw)); behind(F, dk, lt, h, curtain=None)
    # loading door of planks on a rail
    d = right.holes[0]; right.on(m); m.box((d[0] - 20, 1, 266), (d[1] + 250, 6, 274), 'Rust', IRON, .6); q = Model('Hardware_SideDoor')
    for i in range(12): q.box((i * 22.6, 0, 3), (i * 22.6 + 22.2, 3, 262), 'Clap', tone(PAINT, random.Random(i), .12), .4, 1, along=2)
    [q.box((2, 3, z), (269, 6, z + 14), 'Clap', PAINT, .5, 1, along=0) for z in (20, 126, 232)]; q.tube([(8, 4.5, 34), (262, 4.5, 126)], 5, 'Clap', PAINT, 6); [q.box((x, 3, 236), (x + 5, 8, 278), 'Rust', IRON, .5) for x in (40, 226)]; place('Hardware_SideDoor', (-T + d[0] - 6, W1 + 4, 0), 0, 'side_door'); m.at(); m.box((d[0] - 30, W1 + 2, -30), (d[1] + 20, W1 + 130, -2), 'Pine', WOOD, 1, along=0)
    # porch along the front
    px, ph = -T - 170, 268; m.box((px, W0, -26), (-T, W1, -4), 'Pine', (.36, .33, .29), 1, along=1)
    for i in range(12): m.box((px + 2 + i * 14, W0 + 1, -5), (px + 15 + i * 14, W1 - 1, -1.4), 'Pine', tone((.45, .41, .36), random.Random(i), .12), .5, 1, along=1)
    for y in (-352, -140, 140, 352): m.box((px + 6, y - 6, -10), (px + 18, y + 6, ph), 'Clap', TRIM, 1, 1, along=2); [m.tube([(px + 12, y + k * 4, ph - 44), (px + 12, y + k * 36, ph - 4)], 3, 'Clap', TRIM, 6) for k in (-1, 1) if abs(y + k * 36) < 356]
    m.box((px + 5, W0 + 2, ph - 4), (px + 19, W1 - 2, ph + 10), 'Clap', TRIM, 1, 1, along=1); A = [(px - 18, W0 - 6, ph + 8), (px - 18, W1 + 6, ph + 8), (-T, W1 + 6, ph + 62), (-T, W0 - 6, ph + 62)]; m.add(A + [(p[0], p[1], p[2] + 5) for p in A], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4], [1, 2, 6, 5]], 'Corrugate', (.75, .72, .70), shift=(0, 0)); blanket(s, [(p[0], p[1], p[2] + 5) for p in A], 21, 7, bare=.10, hang=8, cell=11); icicles(s, (px - 18, W0, ph + 7), (px - 18, W1, ph + 7), 5, longest=60)
    # on the porch: barrels, snow shovels, a sled, sacks of salt, a bench
    for y, k in ((-300, 24), (-246, 22)): m.at((-T - 45, y, -1)); barrel(m, k, (.62, .55, .45))
    for i in range(5): a = -5 + 3 * i; m.at((-T - 45, -300 + a, 60), (a, 14 - 5 * i, 0)); m.tube([(0, 0, 0), (0, 0, 96)], 1.5, 'Pine', (.8, .7, .55), 8); m.box((-1, -17, 96), (1.4, 17, 134), 'Rust', ((.30, .05, .04), (.36, .37, .38), (.05, .10, .20))[i % 3], .8)
    r = random.Random(4); m.at()
    for i, (x, y, z) in enumerate(((0, 0, 0), (0, 62, 0), (-3, 30, 16), (2, 95, 16), (0, 124, 0), (0, 62, 32))): m.at((-T - 52 + x, 118 + y, 7 + z), (0, 0, r.uniform(-7, 7))); m.ball((0, 0, 0), (26, 31, 9.5), 'Wool', tone((.62, .60, .52), r, .1), 18, 10)
    m.at(); [m.box((px - 32 * (i + 1), -90, -46), (px - 32 * i, 90, -18 - 14 * i), 'Pine', (.40, .37, .32), 1, along=1) for i in range(2)]
    Q = gableroof(m, 2, L - T, W0, W1, H, .5, 'x', over=26, rake=0.01, mat='Corrugate', tint=(.62, .60, .60), trim=WOOD)
    for q_, k in zip(Q, (3, 9)): blanket(s, q_, 24, k, bare=.18 if k == 9 else 0); icicles(s, (q_[0].x + 4, q_[0].y, q_[0].z - 9), (q_[1].x - 4, q_[1].y, q_[1].z - 9), 5 + k, longest=52)
    m.at((880, 150, 0)); m.lathe([[13, H + 90], [13, H + 270]], 'Rust', ZINC, 16); m.lathe([[24, H + 278], [2, H + 296]], 'Rust', ZINC, 16); m.at(); s.at((-T - 8, 0, FH + 12), (0, 0, 90)); ridge(s, W0 - 12, W1 + 12, -16, 17, 0, 19, 3); s.at((-T, 0, 600), (0, 0, 90)); ridge(s, -298, 298, 0, 9, 0, 6, 8); s.at((px, 0, -1.4), (0, 0, 90)); [ridge(s, a, b, -46, 2, 0, 10, 9 + a) for a, b in ((W0 + 4, -100), (100, W1 - 4))]; ridge(s, -100, 100, -20, 2, 0, 3, 77); meter(left, m, 600)
    drifts(s, OUT, 58, 210, 17, clear=[(px - 60, 0, 170), (820, W1 + 100, 200)], lee=(0, 1), z=-28); s.at(); [place(q_) for q_ in ('Hardware_Shell', 'Hardware_Snow', 'Hardware_Dark', 'Hardware_Lit')]
GROUND = -28
LAMPS = [{'at': (-T - 56, 0, 590), 'w': 16, 'size': 4}, {'at': (-T - 56, -170, 590), 'w': 12, 'size': 4, 'lit': True}, {'at': (-T - 70, 0, 240), 'w': 14, 'size': 8, 'lit': True}] + [{'at': (-T - 50, y, 150), 'w': 7, 'size': 80, 'lit': True} for y in (-200, 200)]
SHOTS = {'front': ((-1200, -420, 145), (0, 0, 300), 58, 1.4), 'near': ((-560, -300, 140), (-60, 60, 160), 66, 1.2), 'side': ((-760, 1050, 150), (350, 250, 230), 58, 1.6), 'road': ((-1700, 900, 150), (0, 0, 280), 44, 1.5)}
TREES = [(1500, -500), (1450, 100), (1500, 600), (700, -1100), (900, 1100), (1400, 1100)]
run(globals())
