"""Boat shed by a lake, room `boatshed`: big doors to the ice, a slipway, a jetty frozen in, tin roof.
python boatshed.py look front,near,side,ice [full] [lit]"""
from bkit import *
NAME = 'boatshed'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -300 - T, 300 + T, 1000 + 2 * T, 354; OUT = (-T, W0, L - T, W1); PITCH = .5; WOOD, TRIM = (.30, .285, .27), (.34, .06, .045); ICE = -80
def tie(m, at, r=12, turns=4, tint=(.36, .30, .2), seed=1):
    """A coil of rope on a peg."""
    m.at(at); q = random.Random(seed); [m.tube([(r * k * math.cos(a), r * k * math.sin(a), i * 2.2) for a in np.linspace(0, 6.283, 17)[:-1]], 1.2, 'Wool', tint, 6, closed=True) for i in range(turns) for k in (q.uniform(.9, 1.08),)]; m.at()
def build():
    m = Model('Boatshed_Shell'); s = Model('Boatshed_Snow'); dk, lt = Model('Boatshed_Dark'), Model('Boatshed_Lit'); W = W1 - W0; u = lambda y: y - W0; rise = W / 2 * PITCH
    front = Face((-T, W0), 90, W, H, gable=rise, holes=[(u(-180), u(180), 0, 290), (u(-45), u(45), 365, 445)], z0=-20); left = Face((L - T, W0), 180, L, H, holes=[(200, 300, 130, 210), (460, 560, 130, 210), (720, 820, 130, 210)], z0=-20); right = Face((-T, W1), 0, L, H, holes=[(240, 330, 0, 206), (520, 620, 130, 210)], z0=-20); back = Face((L - T, W1), 270, W, H, gable=rise, z0=-20)
    for i, F in enumerate((front, left, right, back)): battens(F, m, WOOD, 90 + i, 27)
    for x in (-T, L - T):
        for y in (W0, W1): m.at(); m.box((x - 2.8 if x < 0 else x - 11, y - 2.8 if y < 0 else y - 11, -20), (x + 11 if x < 0 else x + 2.8, y + 11 if y < 0 else y + 2.8, H - 5), 'Clap', TRIM, .5, 1, along=2)
    doorframe(front, m, front.holes[0], TRIM, casing=14); behind(front, dk, lt, front.holes[0], curtain=None); window(front, m, front.holes[1], s, (3, 2), TRIM, seed=2, hung=False, broken=((0, 1),)); behind(front, dk, lt, front.holes[1], curtain=None)
    for F, hs in ((left, left.holes), (right, right.holes[1:])):
        for i, h in enumerate(hs): window(F, m, h, s, (3, 2), TRIM, seed=i + int(F.yaw), hung=False, casing=8, broken=((1, 0),) if i == 1 else ()); behind(F, dk, lt, h, curtain=None)
    d = right.holes[0]; doorframe(right, m, d, TRIM); door('Boatshed_SideDoor', 90, 206, TRIM, panels=2); shut(right, 'Boatshed_SideDoor', d, id='side_door')
    for k, i in ((0, 'front_door'), (1, 'front_door_2')):      # tall leaves of boards on long iron straps
        n = 'Boatshed_Door' + 'LR'[k]; q = Model(n); sg = 1 if k == 0 else -1; r = random.Random(k + 4)
        for j in range(8): a, b = j * 22.1, j * 22.1 + 21.6; q.box((sg * a, -2, 2 + r.uniform(0, 4)), (sg * b, 2, 286), 'Clap', tone(TRIM, r, .16), .4, 1, along=2)
        [q.box((sg * 1, 2, z), (sg * 175, 5, z + 15), 'Clap', TRIM, .5, 1, along=0) for z in (24, 136, 248)]; [q.tube([(sg * 6, 3.6, z0), (sg * 170, 3.6, z1)], 5.5, 'Clap', TRIM, 6) for z0, z1 in ((40, 135), (152, 247))]; [q.box((sg * 0, 5, z + 4), (sg * 120, 6.2, z + 11), 'Rust', IRON, .3) for z in (24, 248)]
        if k == 0: q.box((sg * 150, 5, 142), (sg * 190, 9, 150), 'Rust', IRON, .8); tie(q, (sg * 172, 10, 118), 9, 1)
        place(n, (-T + 4.5, -177.4 if k == 0 else 177.4, 0), 90, i)
    # rail over the doors to pull boats up, name board without a name, lamp, hooks with rope and buoys
    m.at(); m.box((-T - 70, -7, 330), (-T, 7, 348), 'Pine', (.36, .32, .27), 1, along=0); m.tube([(-T - 58, 0, 330), (-T - 58, 0, 300)], 1, 'Rust', IRON, 6); M = m.at((-T - 58, 0, 292)).M.copy(); m.M = M @ Matrix.Rotation(math.pi / 2, 4, 'X'); m.lathe([[9, -3], [11, -3], [8, 0], [11, 3], [9, 3]], 'Rust', IRON, 18); m.at()
    lampshade(m, (-T, 232, 300), 180, (.05, .06, .055), arm=30); m.box((-T - 4, 206, 190), (-T, 292, 232), 'Clap', (.60, .57, .47), .8, 1, along=1)
    for i, (y, z, c) in enumerate(((-236, 210, (.45, .10, .04)), (-262, 180, (.55, .52, .44)), (-228, 172, (.10, .20, .30)), (-254, 236, (.50, .30, .04)))): m.at((-T - 13, y, z)); m.ball((0, 0, 0), (10, 10, 15), 'Rust', c, 16, 10); m.tube([(0, 0, 14), (10, 0, 32)], .7, 'Wool', (.4, .34, .24), 6)
    for i, y in enumerate((-280, 214, 250)): M = m.at((-T - 3, y, 130)).M.copy(); m.tube([(3, 0, 14), (-9, 0, 16)], 1.2, 'Rust', IRON, 6); [m.tube([(-4 - 1.8 * j, 11 * math.sin(a) * (1 + .1 * j), -8 + 24 * math.cos(a)) for a in np.linspace(0, 6.283, 19)[:-1]], 1.3, 'Wool', (.36, .30, .2), 6, closed=True) for j in range(3)]
    # slipway down to the ice: sleepers, two rails, a cradle
    m.at(); r = random.Random(8)
    for i in range(15): x = -T - 20 - i * 42; z = -6 - max(0, i - 1) * 6.2; m.box((x - 9, -160 + r.uniform(-8, 8), z - 16), (x + 9, 160 + r.uniform(-8, 8), z), 'Pine', tone((.30, .27, .23), r, .2), 1.2, along=1)
    for y in (-70, 70): m.tube([(-T, y, 0), (-T - 60, y, 0), (-T - 610, y, -81)], 4, 'Rust', (.30, .20, .14), 8)
    # jetty at the left on piles, half of its boards gone at the end; an old rowing boat frozen in beside it
    j = Model('Boatshed_Jetty')
    for i in range(46):
        if i in (30, 37, 38, 41, 44): continue
        x = -i * 17; j.box((x - 15.8, -58 + r.uniform(-3, 3), 0), (x, 58 + r.uniform(-3, 3), 4.5), 'Pine', tone((.40, .38, .35), r, .16), .6, 1, along=1)
    for x in range(-20, -780, -150): [j.tube([(x, y, -90), (x + r.uniform(-3, 3), y, 46 if y > 0 or x % 4 else 5)], 9, 'Bark', tone((.9, .86, .82), r, .1), 10) for y in (-52, 52)]; j.box((x - 6, -60, -14), (x + 6, 60, 0), 'Pine', (.33, .3, .27), 1, along=1)
    j.box((-770, -50, -9), (0, -40, 0), 'Pine', (.33, .3, .27), 1, along=0); j.box((-770, 40, -9), (0, 50, 0), 'Pine', (.33, .3, .27), 1, along=0); [ridge(j.at((0, 0, 4.5)), a, b, -54, 54, 0, 11, i + 3) for i, (a, b) in enumerate(((-505, 0), (-624, -528)))]; j.at(); place('Boatshed_Jetty', (-T - 90, W0 - 130, -22), 0)
    b = Model('Rowboat_Frozen'); hull = lambda a, q: (lambda t: (165 * (2 * a - 1) + (8 * abs(2 * q - 1) if a > .5 else 0), 58 * t * (2 * q - 1), -14 + 50 * abs(2 * q - 1) ** 2.4 + 12 * abs(2 * a - 1) ** 3))((1 - max(0, 2 * a - 1) ** 2.4) * (1 - .42 * max(0, 1 - 2 * a) ** 2) + .01); b.sheet(hull, 26, 14, 'Clap', (.22, .34, .36), size=(330, 140)); b.sheet(lambda a, q: tuple(Vector(hull(.02 + .96 * a, .03 + .94 * q)) + Vector((0, 0, 1.8))), 26, 14, 'Pine', (.42, .38, .32), size=(330, 140)); [b.tube([hull(i / 26, q) for i in range(27)], 2, 'Pine', (.45, .38, .3), 6) for q in (0, 1)]; [b.box((x - 11, -50 + (6 if x < 0 else 0), 21), (x + 11, 50 - (6 if x < 0 else 0), 24), 'Pine', (.45, .4, .34), .8, along=1) for x in (-70, 30)]
    snowsheet(b, lambda a, q: (-146 + 270 * a, (36 + 14 * math.sin(math.pi * a)) * (2 * q - 1), 9 + 7 * n3(a * 4, q * 2, 3) + 10 * a), 22, 10); b.tube(curve([(156, 0, 34), (190, 20, 8), (240, 60, 1), (300, 120, 14)], 5), 1.2, 'Wool', (.36, .3, .2), 6); place('Rowboat_Frozen', (-430, W0 - 300, ICE + 12), 200); b.bm.transform(Matrix.Rotation(.10, 4, 'X'))
    Q = gableroof(m, -T, L - T, W0, W1, H, PITCH, 'x', over=30, rake=34, mat='Corrugate', tint=(.60, .52, .48), trim=TRIM)
    for q_, k in zip(Q, (5, 17)): blanket(s, q_, 27, k, bare=.16 if k == 5 else .02, hang=9); icicles(s, (q_[0].x + 4, q_[0].y, q_[0].z - 9), (q_[1].x - 4, q_[1].y, q_[1].z - 9), 5 + k, longest=70)
    m.at((700, 120, 0)); m.lathe([[8, H + 40], [8, H + rise + 60]], 'Rust', (.12, .11, .11), 16); m.lathe([[17, H + rise + 70], [2, H + rise + 82]], 'Rust', (.12, .11, .11), 16)
    drifts(s, OUT, 58, 200, 47, clear=[(-T - 60, y, 210) for y in (-90, 90)] + [(270, W1 + 60, 110)], lee=(0, 1), z=-16); [place(q_) for q_ in ('Boatshed_Shell', 'Boatshed_Snow', 'Boatshed_Dark', 'Boatshed_Lit')]
GROUND = -16
def track(x, y): return 64 * ss(-150, -560, x) - (0 if x > -560 else 7 * n3(x, y, 2, 90) + 8 * n3(x, y, 1, 420))
LAMPS = [{'at': (-T - 38, 232, 282), 'w': 26, 'size': 3}, {'at': (510, W0 - 70, 170), 'w': 7, 'size': 60, 'lit': True}, {'at': (-90, 0, 90), 'w': 5, 'size': 40, 'lit': True}]
SHOTS = {'front': ((-1350, 420, 70), (0, -40, 190), 58, 1.6), 'near': ((-520, 330, 110), (0, 40, 170), 66, 1.4), 'side': ((-700, 1050, 150), (330, 200, 200), 58, 1.7), 'ice': ((-1300, -900, 40), (-100, -200, 150), 60, 1.6)}
TREES = [(1300, -500), (1300, 100), (1250, 600), (400, 1000), (800, 900), (500, -900), (900, -800)]
run(globals())
