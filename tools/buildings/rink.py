"""The town's ice rink (`s_rink`), seen from the street: a lobby of painted blocks before a great round tin roof. The doors are barred from outside, there is light under them.
python rink.py look front,near,road [full] [lit]"""
from bkit import *
NAME = 'rink'
GLOWS = {'ColdPane': ((.62, .80, 1.0), .5), 'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0), 'DoorLine': ((.80, .92, 1.0), 9.0)}
W0, W1, L, H = -520 - T, 520 + T, 600, 372; HW, HL, HX = 1500, 3000, 590; OUT = (-T, W0, HX, W1); BLOCK, BLUE, STEEL = (2.0, 2.0, 1.9), (.05, .12, .24), (.42, .44, .46)
def build():
    m = Model('Rink_Shell'); s = Model('Rink_Snow'); dk, lt = Model('Rink_Dark'), Model('Rink_Lit'); W = W1 - W0; u = lambda y: y - W0
    front = Face((-T, W0), 90, W, H, holes=[(u(-190), u(-10), 0, 215), (u(10), u(190), 0, 215), (u(300), u(420), 110, 210)], z0=-20); left = Face((L, W0), 180, L + T, H, holes=[(200, 420, 190, 260)], z0=-20); right = Face((-T, W1), 0, L + T, H, holes=[(200, 420, 190, 260)], z0=-20)
    for F in (front, left, right): flatwall(F, m, 'Cast', BLOCK); F.on(m); [m.add([(a, .3, z0), (b, .3, z0), (b, .3, z1), (a, .3, z1)], [[0, 1, 2, 3]], 'Rust', c) for z0, z1, c in ((262, 300, BLUE), (306, 314, (.40, .05, .04))) for a, b in ((0, F.W),)]
    # joints of the blocks, only where a hand could touch them
    front.on(m); [m.box((a, -.4, z), (b, .5, z + 1.1), 'Plain', (.16, .16, .15), 0) for z in range(0, 260, 20) for a, b in ((0, u(-196)), (u(196), W)) if not (z > 95 and z < 215 and a > 1)]
    flatroof(m, -T + .5, L, W0 + .5, W1 - .5, H - 40, 40, mat='Cast', tint=BLOCK, cap=BLUE)
    for k, h in enumerate(front.holes[:2]):
        front.on(m); frame(m, *h, -T, 2, 5, 'Rust', STEEL, bottom=False)
        for j in range(2):
            a = h[0] + 6 + j * 84.6; front.on(m); m.box((a, -8, 2.6), (a + 83.4, -4, 209), 'Rust', (.20, .23, .27), .8); m.box((a + 12, -4.4, 120), (a + 71, -3.4, 196), 'Plain', (.010, .012, .015), .3); m.add([(a + 12, -3.2, 120), (a + 71, -3.2, 120), (a + 71, -3.2, 196), (a + 12, -3.2, 196)], [[0, 1, 2, 3]], 'Glass'); m.card([(a + 12, -3, 120), (a + 71, -3, 120), (a + 71, -3, 196), (a + 12, -3, 196)], 'Frost'); [m.box((a + 12 + q, -4, 118), (a + 14 + q, -2.6, 198), 'Rust', IRON, .2) for q in (18, 38)]
            q = a + (74 if j == 0 else 9.4); m.tube([(q, -4, 84), (q, 2, 88), (q, 2, 112), (q, -4, 116)], 1.4, 'Steel', seg=8); front.on(lt); lt.box((a + 1, -7.5, .3), (a + 82, -5, 2.4), 'DoorLine', bevel=.2)
        b = Model('Rink_Bar%d' % (k + 1)); b.box((-92, -4.5, -4.5), (92, 4.5, 4.5), 'Pine', (.55, .47, .36), 1.2, along=0); [b.box((x - 4, -9, -8), (x + 4, -4.4, 8), 'Rust', IRON, .8) and b.box((x - 4, 4.4, -8), (x + 4, 6, 8), 'Rust', IRON, .8) for x in (-40, 40)]; ridge(b, -90, 90, -4.5, 4.5, 4.5, 4, k + 2); b.at(); place('Rink_Bar%d' % (k + 1), (-T - 7, -100 if k == 0 else 100, 100 + (0 if k == 0 else 1)), 90, 'bar%d' % (k + 1))
    # ticket window with its shelf, a lamp cage, long empty board, notice cases
    h = front.holes[2]; shopwindow(front, m, h, 0, metal=STEEL); behind(front, dk, lt, h, 'ColdPane', curtain=None, blind=150); front.on(m); m.box((h[0] - 6, 0, h[2] - 8), (h[1] + 6, 24, h[2] - 3), 'Steel', bevel=1); m.box((u(-330), 0, 320), (u(330), 10, 420), 'Rust', (.66, .67, .66), 1.5); frame(m, u(-330), u(330), 320, 420, 0, 13, 6, 'Rust', BLUE); [m.box((u(y), 0, H - 4), (u(y) + 8, 8, 416), 'Rust', IRON, .8) for y in (-280, 0, 272)]
    for y in (-420, -290): m.box((u(y), 0, 100), (u(y) + 100, 7, 220), 'Rust', STEEL, 1); m.box((u(y) + 6, 5, 106), (u(y) + 94, 7.4, 214), 'Pine', (.45, .36, .26), .3); m.add([(u(y) + 6, 8, 106), (u(y) + 94, 8, 106), (u(y) + 94, 8, 214), (u(y) + 6, 8, 214)], [[0, 1, 2, 3]], 'Glass')
    for F in (left, right): shopwindow(F, m, F.holes[0], 2, metal=STEEL); behind(F, dk, lt, F.holes[0], 'ColdPane', curtain=None)
    m.at(); m.box((-T - 230, -260, 246), (-T, 260, 262), 'Cast', BLOCK, 1.5); m.box((-T - 233, -263, 243), (-T - 229, 263, 270), 'Rust', BLUE, .8); [m.tube([(-T - 205, y, -20), (-T - 205, y, 246)], 7, 'Rust', STEEL, 14) for y in (-235, 235)]; m.box((-T - 300, -300, -34), (-T, 300, -2), 'Cast', (.85, .85, .82), 2); m.box((-T - 334, -300, -34), (-T - 300, 300, -16), 'Cast', (.85, .85, .82), 2); [m.tube([(-T - 190, y, -2), (-T - 190, y, 88), (-T - 320, y, 74), (-T - 320, y, -30)], 2.2, 'Rust', STEEL, 8) for y in (-296, 296)]
    lampshade(m, (-T, 0, 236), 180, (.05, .06, .06), arm=30)
    # the hall: ribs of steel under a round roof, block walls, a vent
    g = Model('Rink_Hall'); gs = Model('Rink_HallSnow'); n = 26; wall_h = 330; rise = 560; A = [(HW * (2 * i / n - 1), wall_h + rise * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    for x, o in ((HX, 90), (HX + HL, 270)): g.at(); g.add([(x, A[0][0], -20)] + [(x, y, z) for y, z in A] + [(x, A[-1][0], -20)], [list(range(n + 3))], 'Corrugate', (.62, .66, .70), shift=(0, 0))
    for y, o in ((-HW, 0), (HW, 0)): g.box((HX, y - 8, -20), (HX + HL, y + 8, wall_h), 'Cast', BLOCK, 0); [g.box((HX + 150 + i * 450, y - 26, -20), (HX + 180 + i * 450, y + 26, wall_h - 10), 'Cast', BLOCK, 1) for i in range(7)]
    B = [(y * 1.02, z + 6) for y, z in A]; g.add([(x, y, z) for x in (HX - 40, HX + HL + 40) for y, z in B], [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], 'Corrugate', (.40, .44, .48), smooth=True, shift=(0, 0)); [g.tube([(x, y, z - 3) for y, z in B], 7, 'Rust', BLUE, 6) for x in (HX - 40, HX + HL + 40)]
    g.at((HX + 1, 0, wall_h + 380)); g.box((-10, -70, -44), (0, 70, 44), 'Rust', STEEL, 2); [g.box((-13, -62, -36 + i * 12), (-9, 62, -29 + i * 12), 'Rust', IRON, .5) for i in range(6)]; g.at()
    snowsheet(gs, lambda a, b: (lambda x, y: (x, y, wall_h + 8 + rise * (1 - min(1, abs(y) / HW) ** 2) + (30 + 12 * n3(x, y, 3, 260) + 4 * n3(x, y, 4, 60)) * math.sqrt(max(0, 1 - (1 - min(1, min(x - HX + 48, HX + HL + 48 - x, HW * 1.03 - abs(y)) / 30)) ** 2)) - 1))(HX - 48 + (HL + 96) * a, HW * 1.03 * (2 * b - 1)), 76, 96)
    s.at(); C = [(-T - 232, -262, 268), (-T - 232, 262, 268), (-T, 262, 270), (-T, -262, 270)]; blanket(s, C, 28, 6, hang=5); icicles(s, (-T - 232, -260, 243), (-T - 232, 260, 243), 6, longest=52); s.at((-T, 0, 420), (0, 0, 90)); ridge(s, -334, 334, -2, 13, 0, 10, 4); s.at((-T + 7, 0, H + 5), (0, 0, 90)); ridge(s, W0, -335, -12, 14, 0, 16, 5); ridge(s, 335, W1, -12, 14, 0, 16, 6); s.at((-T, 0, -2), (0, 0, 90)); ridge(s, -296, 296, 130, 298, 0, 9, 7)
    drifts(s, OUT, 70, 230, 91, clear=[(-T - 130, y, 260) for y in (-140, 140)], lee=(0, 1), z=-30); drifts(gs, (HX, -HW, HX + HL, HW), 120, 330, 93, z=-30, step=30); s.at(); [place(q) for q in ('Rink_Shell', 'Rink_Snow', 'Rink_Dark', 'Rink_Lit', 'Rink_Hall', 'Rink_HallSnow')]
GROUND = -30
LAMPS = [{'at': (-T - 34, 0, 216), 'w': 22, 'size': 4}] + [{'at': (-T - 22, y, 6), 'w': 5, 'color': (.72, .88, 1), 'size': 20, 'lit': True} for y in (-140, -60, 60, 140)] + [{'at': (-T - 60, 360, 160), 'w': 5, 'color': (.66, .82, 1), 'size': 40, 'lit': True}]
SHOTS = {'front': ((-1550, -520, 140), (0, 60, 300), 64, 1.6), 'near': ((-470, -140, 130), (0, 20, 105), 64, 1.1), 'road': ((-2600, 1700, 150), (300, 100, 330), 56, 1.7)}
TREES = [(3900, -900), (3900, 900), (300, -2100), (300, 2100), (1200, 2300), (1200, -2300)]
def CLEARING(x, y): return -1900 < y < 1900 and x < 3800
run(globals())
