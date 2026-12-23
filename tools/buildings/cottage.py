"""Summer cottage shut for the winter, room `cottage`: shuttered windows, a glazed porch, a canoe left on its racks.
python cottage.py look front,near,side [full] [lit]"""
from bkit import *
NAME = 'cottage'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -260 - T, 260 + T, 600 + 2 * T, 264; OUT = (-T, W0, L - T, W1); PITCH = .62; PAINT, TRIM, SHUT = (.62, .58, .42), (.76, .75, .70), (.10, .20, .22); G0 = -30
def leaf(F, m, u0, u1, z0, z1, seed, heart=True):
    """One closed or hanging shutter of boards."""
    F.on(m); r = random.Random(seed); n = max(3, round((u1 - u0) / 12)); w = (u1 - u0) / n
    for i in range(n): m.box((u0 + i * w, 3.4, z0), (u0 + (i + 1) * w - .5, 5.6, z1), 'Clap', tone(SHUT, r, .16), .4, 1, along=2)
    for z in (z0 + (z1 - z0) * .16, z1 - (z1 - z0) * .16 - 9): m.box((u0 + 2, 5.6, z), (u1 - 2, 7.4, z + 9), 'Clap', SHUT, .4, 1, along=0)
def build():
    m = Model('Cottage_Shell'); s = Model('Cottage_Snow'); dk, lt = Model('Cottage_Dark'), Model('Cottage_Lit'); W = W1 - W0; u = lambda y: y - W0; rise = W / 2 * PITCH
    front = Face((-T, W0), 90, W, H, gable=rise, holes=[(u(85), u(175), 0, 203), (u(-180), u(20), 90, 200)], z0=-4); side = [(120, 230, 95, 195), (380, 490, 95, 195)]
    left = Face((L - T, W0), 180, L, H, holes=side, z0=-4); right = Face((-T, W1), 0, L, H, holes=side, z0=-4); back = Face((L - T, W1), 270, W, H, gable=rise, z0=-4)
    for i, F in enumerate((front, left, right, back)): battens(F, m, PAINT, 80 + i, 19)
    m.at()
    for x in (0, 200, 400, L - T - 24):      # it stands on posts and stones, dark underneath
        for y in (W0 + 4, -10, W1 - 24): m.box((x, y, G0 - 30), (x + 22, y + 20, -4), 'Cast', (.8, .78, .74), 2)
    m.box((-T, W0, -10), (L - T, W1, -3), 'Pine', (.25, .22, .18), .5, along=0); m.box((-T - 1, W0 - 1, -5), (L - T + 1, W0 + 3, 9), 'Clap', TRIM, .5, 1, along=0); m.box((-T - 1, W1 - 3, -5), (L - T + 1, W1 + 1, 9), 'Clap', TRIM, .5, 1, along=0)
    for x in (-T, L - T):
        for y in (W0, W1): m.box((x - 2.8 if x < 0 else x - 9, y - 2.8 if y < 0 else y - 9, -4), (x + 9 if x < 0 else x + 2.8, y + 9 if y < 0 else y + 2.8, H - 5), 'Clap', TRIM, .5, 1, along=2)
    for F, hs in ((front, front.holes[1:]), (left, side), (right, side)):
        for i, h in enumerate(hs):
            window(F, m, h, s, (4, 2) if F is front else (2, 2), TRIM, seed=i + int(F.yaw)); behind(F, dk, lt, h, curtain=(.40, .40, .36), drawn=.5 if F is not front else .26)
            c = (h[0] + h[1]) / 2; w = (h[1] - h[0]) / 2
            if F is front: leaf(F, m, h[0] - 2, c - .6, h[2] - 3, h[3] + 3, 3); leaf(Face((-T, W0), 90, 1, 1), m, h[1] + 12, h[1] + 12 + w, h[2] - 9, h[3] - 2, 4)      # one leaf shut, the other swung open
            elif (int(F.yaw), i) != (0, 1): leaf(F, m, h[0] - 2, c - .6, h[2] - 3, h[3] + 3, i + 5); leaf(F, m, c + .6, h[1] + 2, h[2] - 3, h[3] + 3, i + 8); F.on(m); m.box((h[0] - 6, 7.4, (h[2] + h[3]) / 2 - 4), (h[1] + 6, 10.4, (h[2] + h[3]) / 2 + 5), 'Pine', (.4, .36, .3), .6, 1, along=0)
    doorframe(front, m, front.holes[0], TRIM); behind(front, dk, lt, front.holes[0], curtain=None); door('Cottage_Door', 90, 203, SHUT, light=112); shut(front, 'Cottage_Door', front.holes[0], id='front_door')
    # open deck with a bench, a ship's wheel of driftwood, a life ring
    m.at(); px = -T - 190; r = random.Random(3)
    for i in range(13): m.box((px + i * 14.6, W0 + 6, -8), (px + 14 + i * 14.6, W1 - 6, -3.4), 'Pine', tone((.46, .43, .38), r, .14), .5, 1, along=1)
    for y in (W0 + 14, -90, 70, W1 - 14):
        m.box((px + 4, y - 5, G0 - 30), (px + 14, y + 5, 86), 'Clap', TRIM, .7, 1, along=2)
    for a, b in ((W0 + 14, -90), (70, W1 - 14)): [m.box((px + 5.5, a, z), (px + 12, b, z + 6), 'Clap', TRIM, .5, 1, along=1) for z in (10, 80)]; n = int((b - a) / 13); [m.box((px + 7.5, a + (b - a) * (i + .5) / n - 1.8, 14), (px + 10.5, a + (b - a) * (i + .5) / n + 1.8, 82), 'Clap', TRIM, .3, 1, along=2) for i in range(n)]; s.at((px + 9, 0, 86), (0, 0, 90)); ridge(s, a + 4, b - 4, -4.5, 4.5, 0, 9, int(a)); s.at()
    [m.box((px - 32 * (i + 1), -88, G0 - 16), (px - 32 * i, 68, -8 - 11 * i), 'Pine', (.44, .40, .35), 1, along=1) for i in range(2)]
    front.on(m); M = m.M.copy(); m.M = M @ Matrix.Translation((u(40) + 22, 4.5, 236)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); R_ = [(23 * math.cos(a), 23 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]; [m.tube(R_[i * 8: i * 8 + 9] if i < 3 else R_[24:] + R_[:1], 5, 'Plain', (.42, .06, .04) if i % 2 else (.62, .60, .54), 10) for i in range(4)]; m.M = M
    m.at((-T - 26, W0 + 120, -3)); [m.box((-17 + 12 * i, -62, 42), (-7 + 12 * i, 62, 45.5), 'Pine', (.5, .46, .4), .7, along=1) for i in range(3)]; [m.box((-15, y - 3, 0), (17, y + 3, 42), 'Pine', (.45, .41, .36), .8) for y in (-48, 48)]; s.at((-T - 26, W0 + 120, 42.5), (0, 0, 90)); ridge(s, -60, 60, -18, 18, 0, 17, 4); s.at()
    Q = gableroof(m, -T, L - T, W0, W1, H, PITCH, 'x', over=42, rake=38, mat='Shingle', trim=TRIM)
    for q_, k in zip(Q, (5, 17)): blanket(s, q_, 38, k, hang=12); icicles(s, (q_[0].x + 4, q_[0].y, q_[0].z - 9), (q_[1].x - 4, q_[1].y, q_[1].z - 9), 5 + k, longest=44)
    m.at((420, -90, 0)); m.lathe([[8, H + 60], [8, H + rise + 70]], 'Rust', (.10, .10, .11), 16); m.lathe([[17, H + rise + 80], [2, H + rise + 92]], 'Rust', (.10, .10, .11), 16); m.at(); s.at((420, -90, H + rise + 82)); s.lathe([[16, 0], [12, 9], [4, 15], [.1, 15]], 'Drift', seg=14); s.at()
    # a canoe upside down on two racks under snow
    c = Model('Canoe_Racked'); N_ = 22; hull = lambda a, b: (lambda t: (230 * (2 * a - 1), 42 * t * math.cos(math.pi * b) , 62 + 34 * (t ** .6) * math.sin(math.pi * b) ** .7 - 14 * abs(2 * a - 1) ** 4))((1 - abs(2 * a - 1) ** 2.3) + .012); c.sheet(hull, N_, 12, 'Rust', (.13, .24, .15), size=(460, 110))
    c.tube([hull(i / N_, 0) for i in range(N_ + 1)], 1.6, 'Pine', (.6, .45, .3), 6); c.tube([hull(i / N_, 1) for i in range(N_ + 1)], 1.6, 'Pine', (.6, .45, .3), 6)
    for x in (-120, 120): [c.box((x - 4, k * 44 - 4, -40), (x + 4, k * 44 + 4, 62), 'Pine', (.42, .38, .33), .8, 1, along=2) for k in (-1, 1)]; c.box((x - 4, -58, 52), (x + 4, 58, 61), 'Pine', (.42, .38, .33), .8, 1, along=1)
    snowsheet(c, lambda a, b: (lambda p: (p[0], p[1] * .98, p[2] + 15 * (math.sin(math.pi * b) ** .8) * min(1, 6 * min(a, 1 - a)) ** .5 * (1 + .35 * n3(p[0], p[1], 2, 60)) - .6))(hull(.03 + .94 * a, .10 + .80 * b)), 44, 14); drifts(c, (-126, -50, 126, 50), 26, 100, 6); place('Canoe_Racked', (240, W1 + 190, G0), 4)
    drifts(s, OUT, 70, 210, 41, clear=[(px + 80, y, 230) for y in (-180, 0, 180)], lee=(0, -1), z=G0); drifts(s, (px, W0 + 8, px + 10, W1 - 8), 40, 120, 7, clear=[(px - 60, -10, 130)], z=G0); s.at((px, 0, -3.4), (0, 0, 90)); ridge(s, W0 + 10, 60, -100, -4, 0, 16, 9); ridge(s, W0 + 10, W1 - 10, -186, -100, 0, 5, 19); s.at(); [ridge(s.at((px - 32 * i, 0, -8 - 11 * i), (0, 0, 90)), -86, 66, 2, 31, 0, 8, i + 60) for i in range(2)]; s.at(); [place(q_) for q_ in ('Cottage_Shell', 'Cottage_Snow', 'Cottage_Dark', 'Cottage_Lit')]
GROUND = G0
LAMPS = [{'at': (-T - 90, 60, 150), 'w': 9, 'size': 50, 'lit': True}, {'at': (435, W1 + 70, 150), 'w': 6, 'size': 50, 'lit': True}]
SHOTS = {'front': ((-980, -330, 130), (40, 10, 180), 54, 1.9), 'near': ((-430, -160, 125), (-10, 40, 135), 66, 1.6), 'side': ((-560, 760, 125), (260, 180, 150), 60, 1.9)}
TREES = [(900, -400), (950, 100), (900, 600), (200, -700), (600, -750), (650, 800), (-100, 900)]
run(globals())
