"""Hunting lodge of round logs, room `lodge`: a deep porch, antlers over the door, a stone chimney.
python lodge.py look front,near,side,road [full] [lit]"""
from bkit import *
NAME = 'lodge'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -450 - T, 450 + T, 1000 + 2 * T, 330; OUT = (-T - 230, W0, L - T, W1); PITCH = .72; TRIM, WOOD = (.10, .15, .11), (.50, .42, .34); G0 = -46
def boulders(m, x0, y0, x1, y1, z0, z1, seed, size=22):
    """A wall of field stones round a block."""
    r = random.Random(seed); m.at(); m.box((x0 + 4, y0 + 4, z0), (x1 - 4, y1 - 4, z1), 'Cast', (.62, .60, .56), 0)
    for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        W = math.hypot(bx - ax, by - ay); z = z0
        while z < z1 - 3:
            h = min(z1 - z, size * r.uniform(.7, 1.1)); t = r.uniform(-8, 0)
            while t < W:
                w = size * r.uniform(.8, 1.7); c = t + w / 2; x, y = ax + (bx - ax) * min(1, max(0, c / W)), ay + (by - ay) * min(1, max(0, c / W)); k = tone((.92, .90, .86), r, .28); a = math.degrees(math.atan2(by - ay, bx - ax)); m.at((x, y, z + h / 2), (r.uniform(-6, 6), 0, a)); m.ball((0, 0, 0), (w * .53, 8 + r.uniform(0, 3), h * .54), 'Cast', k, 8, 6); t += w
            z += h
    m.at()
def antlers(m, at, yaw, s=1.0):
    m.at(at, (0, 0, yaw)); m.ball((3, 0, 0), (5, 9, 14), 'Pine', (.45, .33, .22), 14, 8); m.ball((8, 0, 2), (6, 6, 9), 'Plain', (.55, .50, .40), 12, 8)
    for k in (-1, 1):
        B = curve([(9, k * 3, 9), (14, k * 14, 17), (20, k * 32, 30), (22, k * 40, 52), (16, k * 34, 72)], 4); m.tube([tuple(s * q for q in p) for p in B], [2.4 * s * (1 - .75 * i / (len(B) - 1)) for i in range(len(B))], 'Pine', (.75, .64, .48), 8)
        for i, l in ((4, 14), (8, 21), (11, 18), (14, 12)): p = Vector(B[i]); m.tube([tuple(s * q for q in p + Vector(o)) for o in ((0, 0, 0), (7, 0, l * .5), (9, k * 2, l))], [1.6 * s, 1.1 * s, .3 * s], 'Pine', (.75, .64, .48), 6)
    m.at()
def build():
    m = Model('Lodge_Shell'); s = Model('Lodge_Snow'); dk, lt = Model('Lodge_Dark'), Model('Lodge_Lit'); W = W1 - W0; u = lambda y: y - W0; rise = W / 2 * PITCH
    front = Face((-T, W0), 90, W, H, gable=rise, holes=[(u(-60), u(60), 0, 215), (u(-360), u(-160), 90, 210), (u(160), u(360), 90, 210), (u(-60), u(60), 420, 520)], z0=-6); side = [(160, 290, 95, 205), (640, 770, 95, 205)]
    left = Face((L - T, W0), 180, L, H, holes=side, z0=6); right = Face((-T, W1), 0, L, H, holes=[side[1]], z0=6); back = Face((L - T, W1), 270, W, H, gable=rise, z0=-6)
    for i, F in enumerate((front, left, right, back)): logs(F, m, (1, 1, 1), 70 + i)
    m.at(); m.box((-T - 6, W0 - 6, G0 - 14), (L - T + 6, W1 + 6, -2), 'Cast', (.62, .60, .56), 2)
    for F, hs in ((front, front.holes[1:]), (left, side), (right, [side[1]])):
        for i, h in enumerate(hs): window(F, m, h, s, (4, 4) if h[1] - h[0] > 150 else (2, 4), TRIM, (.42, .10, .06), casing=13, proud=8, seed=i + int(F.yaw)); behind(F, dk, lt, h, curtain=(.28, .06, .04), drawn=.18 + .06 * i)
    doorframe(front, m, front.holes[0], TRIM, casing=14, proud=8); behind(front, dk, lt, front.holes[0], curtain=None); q = door('Lodge_Door', 120, 215, (.80, .62, .42), light=None, mat='Wood', panels=1); [q.box((4, 1.5, z), (112, 4.2, z + 12), 'Rust', IRON, .6) for z in (34, 172)]; shut(front, 'Lodge_Door', front.holes[0], id='front_door'); antlers(m, (-T - 12, 0, 262), 180, 1.25)
    # porch: plank floor on stone, log posts, a roof carried on from the big one, rails of thin poles, steps
    px, ph = -T - 215, 262; r = random.Random(9)
    for i in range(14): m.box((px + i * 15.4, W0 + 4, -7), (px + 14.9 + i * 15.4, W1 - 4, -2), 'Pine', tone((.50, .43, .36), r, .13), .6, 1, along=1)
    m.box((px - 2, W0 + 2, -24), (px + 8, W1 - 2, -7), 'Pine', WOOD, 1, along=1); [m.tube([(px + 12, y, G0 - 20), (px + 12, y, -8)], 11, 'Bark', (1, 1, 1), 12) for y in (-440, -220, 0, 220, 440)]
    for y in (-440, -150, 150, 440): m.tube([(px + 12, y, -4), (px + 12 + r.uniform(-1, 1), y, 130), (px + 12, y, ph)], [12, 11, 10.4], 'Bark', tone((1, 1, 1), r, .12), 14); [m.tube([(px + 12, y + k * 6, ph - 62), (px + 12, y + k * 52, ph - 4)], 5.5, 'Bark', (1, 1, 1), 8) for k in (-1, 1) if abs(y + k * 52) < 455]
    m.tube([(px + 12, W0 - 24, ph + 4), (px + 12, 0, ph + 4), (px + 12, W1 + 24, ph + 4)], 12, 'Bark', (1, 1, 1), 14)
    for a, b in ((-440, -150), (150, 440)): [m.tube([(px + 12, a, z), (px + 12, b, z)], 4.2, 'Bark', (1.1, 1.05, 1), 8) for z in (14, 84)]; [m.tube([(px + 12, a + (b - a) * (i + .5) / 11, 14), (px + 12, a + (b - a) * (i + .5) / 11 + r.uniform(-2, 2), 84)], 2.5, 'Bark', tone((1.1, 1.05, 1), r, .15), 7) for i in range(11)]; s.at((px + 12, 0, 87.5), (0, 0, 90)); ridge(s, a + 8, b - 8, -4, 4, 0, 8, int(a)); s.at()
    A = [(px - 36, W0 - 30, ph + 6), (px - 36, W1 + 30, ph + 6), (-T, W1 + 30, ph + 96), (-T, W0 - 30, ph + 96)]; m.add(A + [(p[0], p[1], p[2] + 9) for p in A], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4], [1, 2, 6, 5]], 'Shingle', (.9, .85, .8)); [m.tube([(px - 26, y, ph + 5), (-T, y, ph + 91)], 5, 'Bark', (1, 1, 1), 7) for y in range(-420, 430, 84)]
    blanket(s, [(p[0], p[1], p[2] + 9) for p in A], 28, 7, hang=10); icicles(s, (px - 37, W0 - 26, ph + 7), (px - 37, W1 + 26, ph + 7), 5, longest=74); lampshade(m, (-T - 13, -96, 232), 180, (.04, .045, .045), arm=20)
    for i in range(3): m.box((px - 34 * (i + 1), -85, G0 - 20), (px - 34 * i, 85, -7 - 13 * i), 'Pine', (.46, .40, .34), 1.2, along=1)
    # on the porch: a stack of split wood, snow shoes, a rocking chair, skins on a line
    for i in range(15):
        for j in range(6): q_ = r.uniform(5.5, 7.8); m.at((-T - 42, -434 + i * 15.4 + (7 if j % 2 else 0), 5 + j * 12.8)); m.M = m.M @ Matrix.Rotation(math.pi / 2, 4, 'Y'); m.lathe([[q_, -20], [q_, -20], [q_ * .96, 20], [q_ * .96, 20]], 'Bark', tone((1.1, 1, .9), r, .2), 7)
    for k in (0, 1): m.at((-T - 17, 104 + 34 * k, 150), (0, 4, 90)); E = [(14 * math.cos(a) * (1 if math.sin(a) > -.6 else .55), 0, 44 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 29)[:-1]]; m.tube(E, 1.2, 'Pine', (.7, .5, .3), 6, closed=True); [m.tube([(-13 * math.sqrt(max(0, 1 - (z / 44) ** 2)), 0, z), (13 * math.sqrt(max(0, 1 - ((z + 6) / 44) ** 2)), 0, z + 6)], .4, 'Pine', (.6, .5, .36), 4) for z in range(-36, 36, 6)]; [m.tube([(13 * math.sqrt(max(0, 1 - (z / 44) ** 2)), 0, z), (-13 * math.sqrt(max(0, 1 - ((z + 6) / 44) ** 2)), 0, z + 6)], .4, 'Pine', (.6, .5, .36), 4) for z in range(-36, 36, 6)]
    c = Model('Rocking_Chair'); [c.tube(curve([(-46, y, 9), (-20, y, 2.4), (8, y, 2.4), (44, y, 13)], 5), 2, 'Pine', (.36, .27, .19), 8) or [c.tube([(x, y, 3), (x + d, y * .92, z)], 1.9, 'Pine', (.36, .27, .19), 8) for x, d, z in ((-18, 0, 66), (18, 13, 118))] or c.box((-24, y - 3.4, 65), (26, y + 3.4, 68), 'Pine', (.36, .27, .19), 1) for y in (-25, 25)]; c.box((-22, -25, 40), (22, 25, 44), 'Pine', (.38, .28, .2), 1.4); [c.tube([(20, y, 44), (31, y * .92, 114)], 1.1, 'Pine', (.36, .27, .19), 6) for y in (-15, -5, 5, 15)]; c.box((27, -25, 108), (33, 25, 121), 'Pine', (.36, .27, .19), 2); place('Rocking_Chair', (-T - 110, 300, -2), -24)
    Q = gableroof(m, -T, L - T, W0, W1, H + 4, PITCH, 'x', over=62, rake=46, mat='Shingle', tint=(.9, .85, .8), trim=(.28, .20, .13))
    for q_, k in zip(Q, (3, 13)): blanket(s, q_, 34, k, bare=.08 if k == 13 else 0, hang=12, cell=15); icicles(s, (q_[0].x + 4, q_[0].y, q_[0].z - 9), (q_[1].x - 4, q_[1].y, q_[1].z - 9), 5 + k, longest=80)
    boulders(m, 470, W1 + 4, 640, W1 + 92, G0 - 14, 330, 5, 27); boulders(m, 500, W1 + 4, 610, W1 + 76, 320, H + rise + 100, 6, 24); m.box((492, W1 - 4, H + rise + 98), (618, W1 + 84, H + rise + 110), 'Cast', (.8, .78, .74), 2); s.at((492, W1 + 40, H + rise + 110)); ridge(s, 0, 126, -43, -22, 0, 14, 4); ridge(s, 0, 126, 24, 44, 0, 14, 5)
    drifts(s, (-T, W0, L - T, W1), 88, 240, 33, clear=[(px + 60, y, 260) for y in (-300, 0, 300)] + [(555, W1 + 60, 120)], lee=(0, -1), z=G0); drifts(s, (px, W0 + 4, px + 14, W1 - 4), 34, 130, 5, clear=[(px - 80, 0, 170)], z=G0)
    s.at((px, 0, -2), (0, 0, 90)); [ridge(s, a, b, -100, 0, 0, 9, 9 + int(a)) for a, b in ((-440, -90), (90, 440))]; s.at(); [ridge(s.at((px - 34 * i, 0, -7 - 13 * i), (0, 0, 90)), -83, 83, 2, 33, 0, 7, i + 60) for i in range(3)]; s.at(); [place(q_) for q_ in ('Lodge_Shell', 'Lodge_Snow', 'Lodge_Dark', 'Lodge_Lit')]
GROUND = G0
LAMPS = [{'at': (-T - 38, -96, 212), 'w': 26, 'size': 3}, {'at': (-T - 70, 260, 160), 'w': 9, 'size': 60, 'lit': True}, {'at': (-T - 70, -260, 170), 'w': 7, 'size': 60, 'lit': True}, {'at': (240, W0 - 90, 160), 'w': 7, 'size': 60, 'lit': True}]
SHOTS = {'front': ((-1450, -480, 130), (0, 10, 260), 56, 1.4), 'near': ((-640, 250, 120), (-80, -60, 150), 66, 1.2), 'side': ((-800, 1150, 130), (300, 250, 240), 58, 1.6), 'road': ((-2100, 1000, 140), (0, 0, 280), 42, 1.5)}
TREES = [(1300, -500), (1350, 100), (1300, 600), (300, -900), (800, -950), (500, 1100), (900, 1000), (-100, -1200)]
run(globals())
