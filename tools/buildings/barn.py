"""The barn, `s_loft`: old boards with daylight between them, a loft with a hay door and a beam for the hoist. One door leaf stands open; inside there are posts, half a loft of black boards and a ladder, so that one can look in without a room.
python barn.py look front,near,side,road [full] [lit]"""
from bkit import *
NAME = 'barn'; GLOWS = {'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -550, 550, 1500, 420; PAINT, GREY = (.30, .075, .055), (.40, .37, .33); PIT = .92
def build():
    m, s = Model('Barn_Shell'), Model('Barn_Snow'); W = W1 - W0; r = random.Random(3); top = lambda y: H + (W / 2 - abs(y)) * PIT
    def boards(P0, P1, ztop, holes, tint, seed, inward):
        """Upright boards, each a little different, with gaps; holes (u0, u1, z0, z1)."""
        q = random.Random(seed); D = Vector(P1) - Vector(P0); n = int(D.length / 24); D.normalize(); N_ = Vector((-D.y, D.x, 0)); u = 0
        for i in range(n):
            a, b = u + q.uniform(.4, 1.7), u + 24 - q.uniform(.2, 1.0); u += 24; c = (a + b) / 2; zt = ztop(c) - q.uniform(0, 5); sp = [(-30 + q.uniform(0, 14), zt)]
            for h in holes: sp = [k for z0, z1 in sp for k in ((z0, min(z1, h[2])), (max(z0, h[3]), z1)) if k[1] - k[0] > 3] if h[0] - 12 < c < h[1] + 12 else sp
            if q.random() < .035: continue
            t = tone(tint if q.random() > .16 else GREY, q, .16); ang = math.degrees(math.atan2(D.y, D.x)); m.at((P0[0], P0[1], 0), (0, 0, ang))
            [m.box((a, -1.3, z0), (b, 1.3, z1), 'Clap', t, .4, 1, along=2) for z0, z1 in sp]
        m.at()
    F0, B0 = (0, W0), (L, W1); boards((0, W0, 0), (0, W1, 0), lambda c: top(W0 + c), [(W / 2 - 180, W / 2 + 180, -40, 340), (W / 2 - 70, W / 2 + 70, 520, 690)], PAINT, 1, 1); boards((L, W1, 0), (L, W0, 0), lambda c: top(W1 - c), [], PAINT, 2, 1); boards((L, W0, 0), (0, W0, 0), lambda c: H, [(300, 380, 150, 230), (800, 880, 150, 230)], PAINT, 3, 1); boards((0, W1, 0), (L, W1, 0), lambda c: H, [(400, 480, 150, 230), (1000, 1080, 150, 230)], PAINT, 4, 1)
    # the frame: posts, ties, rafters; the loft at the far half
    BEAM = (.36, .30, .24); Xs = [12 + i * (L - 24) / 5 for i in range(6)]
    for x in Xs:
        for y in (W0 + 12, -190, 190, W1 - 12):
            if x == Xs[0] and abs(y) == 190: m.box((x - 9, y - 9, -30), (x + 9, y + 9, top(y) - 24), 'Pine', tone(BEAM, r), 1.2, 1, along=2); continue
            m.box((x - 10, y - 10, -30), (x + 10, y + 10, top(y) - 26), 'Pine', tone(BEAM, r), 1.5, 1, along=2)
        x > Xs[0] and m.box((x - 9, W0 + 10, 330), (x + 9, W1 - 10, 350), 'Pine', tone(BEAM, r), 1.5, 1, along=1); [m.tube([(x, q * (W1 - 12), 250), (x, q * (W1 - 100), 336)], 6, 'Pine', BEAM, 4) for q in (-1, 1) if x > Xs[0]]
    for i in range(20): x = 20 + i * (L - 40) / 19; [m.tube([(x, q * (W1 - 6), H - 10), (x, 0, top(0) - 14)], 6, 'Pine', tone(BEAM, r), 4) for q in (-1, 1)]
    for i in range(37):
        y = W0 + 16 + i * 29.2; x0 = 620 + (r.uniform(60, 420) if r.random() < .28 and abs(y) < 420 else r.uniform(-12, 12)); m.box((x0, y, 350), (L - 14, y + 28, 354), 'Pine', tone((.10, .09, .08) if i % 2 else (.26, .22, .18), r, .2), .6, 1, along=0)
    [m.box((616, y - 3, -14), (622, y + 3, 430), 'Pine', (.5, .43, .34), .8, 1, along=2) for y in (-330, -286)]; [m.box((614, -330, z), (618, -286, z + 5), 'Pine', (.5, .43, .34), .5, 1, along=1) for z in range(20, 420, 32)]
    for i in range(9):      # hay, and what hangs in the loft
        x, y = r.uniform(900, 1380), r.uniform(-480, 480); m.at((x, y, 354), (0, 0, r.uniform(0, 90))); m.box((-50, -24, 0), (50, 24, 40), 'Wool', tone((.40, .31, .15), r, .15), 3)
    for i in range(12): x, y = 700 + 70 * (i % 6) + r.uniform(-14, 14), (-150, 150)[i // 6] + r.uniform(-30, 30); m.at((x, y, 0)); z = top(y) - 40; m.tube([(0, 0, z), (0, 0, 560)], .5, 'Plain', DARK, 4); m.lathe([[.1, 500], [9, 504], [13, 518], [11, 538], [4, 554], [2.5, 562], [.1, 563]], 'Wool', tone((.22, .10, .06), r, .15), 12)
    m.at(); m.add([(0, W0, -13), (L, W0, -13), (L, W1, -13), (0, W1, -13)], [[0, 1, 2, 3]], 'Pine', (.24, .19, .14)); m.tube([(330, 0, 344), (330, 0, 300)], .6, 'Plain', DARK, 6); m.ball((330, 0, 294), (4, 4, 5.4), 'BulbWarm', seg=12, rings=8)
    # doors on a rail, the right one shut, the left one open; hay door; hoist beam; trim
    m.box((-16, -420, 344), (-10, 420, 352), 'Rust', IRON, .6); d = Model('Barn_Door'); W_ = 182
    for i in range(8): d.box((i * W_ / 8, -2, 4), ((i + 1) * W_ / 8 - .8, 1, 338), 'Clap', tone(PAINT, r, .12), .5, 1, along=2)
    TR = (.62, .60, .53); [d.box((0, -5, z), (W_ - .8, -2, z + 17), 'Clap', TR, .6, 1, along=0) for z in (6, 160, 320)]; [d.box((x, -5, 6), (x + 15, -2, 337), 'Clap', TR, .6, 1, along=2) for x in (0, W_ - 16)]; [d.tube([(12, -3.6, a), (W_ - 12, -3.6, b)], 6, 'Clap', TR, 4) for a, b in ((24, 160), (178, 320))]; [d.box((x, -6, 318), (x + 6, 1, 356), 'Rust', IRON, .6) for x in (30, 146)]
    place('Barn_Door', (-13, 0, 0), 90, 'front_door_2'); place('Barn_Door', (-13, -182 - 175, 0), 90, 'front_door')      # slide along y: shut at y = -182
    [m.box((-4, a, z0), (-1, b, z1), 'Clap', TR, .6, 1, along=2) for a, b, z0, z1 in ((-192, -180, -20, 342), (180, 192, -20, 342), (-82, -70, 512, 700), (70, 82, 512, 700), (W0 - 2, W0 + 14, -26, H - 10), (W1 - 14, W1 + 2, -26, H - 10))]; [m.box((-4, a, z0), (-1, b, z1), 'Clap', TR, .6, 1, along=1) for a, b, z0, z1 in ((-82, 82, 700, 714), (-82, 82, 508, 520))]
    m.at((-3, -70, 520), (0, 0, 205)); [m.box((i * 17.4, -1.2, 0), (i * 17.4 + 17, 1.2, 168), 'Clap', tone(PAINT, r, .12), .4, 1, along=2) for i in range(8)]; m.at(); m.box((-120, -9, 772), (60, 9, 794), 'Pine', BEAM, 1.5, 1, along=0); m.tube([(-104, 0, 772), (-104, 0, 610)], 1.4, 'Wool', (.4, .33, .22), 6); m.box((-112, -4, 744), (-96, 4, 772), 'Rust', IRON, 2)
    Q = gableroof(m, 0, L, W0, W1, H, PIT, 'x', over=34, rake=30, mat='Corrugate', tint=(.38, .33, .30), trim=TR)
    for q, k in zip(Q, (3, 9)): blanket(s, q, 22, k, bare=.16, cell=19); icicles(s, (q[0].x, q[0].y, q[0].z - 9), (q[1].x, q[1].y, q[1].z - 9), k, longest=58, gap=.4)
    c = Model('Barn_Cupola'); z = top(0) - 14; c.box((-55, -55, z), (55, 55, z + 110), 'Clap', TR, 1); [c.box((-57, -44, z + 38 + 11 * i), (57, 44, z + 45 + 11 * i), 'Clap', PAINT, .5) and c.box((-44, -57, z + 38 + 11 * i), (44, 57, z + 45 + 11 * i), 'Clap', PAINT, .5) for i in range(6)]; c.add([(-72, -72, z + 110), (72, -72, z + 110), (72, 72, z + 110), (-72, 72, z + 110), (0, 0, z + 180)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]], 'Corrugate', (.38, .33, .30), shift=(0, 0)); c.tube([(0, 0, z + 176), (0, 0, z + 262)], 1.6, 'Rust', IRON, 6); c.tube([(-34, 0, z + 236), (34, 0, z + 236)], 1.2, 'Rust', IRON, 6); c.add([(18, 0, z + 226), (46, 0, z + 222), (46, 0, z + 250), (18, 0, z + 246)], [[0, 1, 2, 3]], 'Rust', IRON); place('Barn_Cupola', (L / 2, 0, 0))
    lampshade(m, (-1, 262, 400), 180, (.05, .06, .055), arm=30)
    drifts(s, (0, W0, L, W1), 80, 260, 5, clear=[(-90, -20, 260)], lee=(0, 1), step=24, z=-14); s.at(); [place(q) for q in ('Barn_Shell', 'Barn_Snow')]
GROUND = -14; OUT = (0, W0, L, W1)
LAMPS = [{'at': (-34, 262, 380), 'w': 24, 'size': 4}, {'at': (330, 0, 285), 'w': 40, 'size': 6}]
SHOTS = {'front': ((-1500, -900, 170), (200, 0, 400), 60, 1.4), 'near': ((-620, -150, 160), (200, 10, 260), 70, 1.3), 'side': ((-900, 1900, 170), (600, 300, 380), 56, 1.6), 'road': ((-3600, -1400, 200), (300, 0, 420), 38, 1.6)}
def CLEARING(x, y): return abs(y) < 1900 and x < 2300
TREES = [(2500, -800), (2600, 200), (2500, 1100)]
run(globals())
