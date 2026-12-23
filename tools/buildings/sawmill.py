"""Sawmill, room `sawmill`: a site office of rough boards, and beside it the open saw shed with its bench, a pile of logs, stacks of sawn boards.
python sawmill.py look front,near,saw,road [full] [lit]"""
from bkit import *
NAME = 'sawmill'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -220 - T, 220 + T, 500 + 2 * T, 274; OUT = (-T, W0, L - T, W1); WOOD, TRIM, NEW = (.36, .32, .27), (.46, .42, .36), (1.05, .86, .60); SY0, SY1, SX0, SX1 = 330, 1130, 60, 760      # the saw shed
def build():
    m = Model('Sawmill_Shell'); s = Model('Sawmill_Snow'); dk, lt = Model('Sawmill_Dark'), Model('Sawmill_Lit'); W = W1 - W0; u = lambda y: y - W0
    front = Face((-T, W0), 90, W, H, holes=[(u(65), u(155), 0, 206), (u(-150), u(10), 95, 200)], z0=-14); left = Face((L - T, W0), 180, L, H, holes=[(200, 300, 100, 195)], z0=-14); right = Face((-T, W1), 0, L, H, holes=[(210, 310, 100, 195)], z0=-14); back = Face((L - T, W1), 270, W, H, z0=-14)
    front.H = H + 78      # the roof falls to the back
    clapboards(front, m, WOOD, 101, step=19, mat='Pine', lip=2.4, fallen=.01); [clapboards(F, m, WOOD, 102 + i, step=19, mat='Pine', lip=2.4) for i, F in enumerate((left, right, back))]
    for F, sl in ((left, 1), (right, -1)): F.on(m); a = (0, F.W) if sl < 0 else (F.W, 0); m.add([(a[0], .5, H), (a[1], .5, H), (a[0], .5, H + 78)], [[0, 1, 2]], 'Pine', WOOD, along=0)
    for h, F, k in ((front.holes[1], front, 1), (left.holes[0], left, 2), (right.holes[0], right, 3)): window(F, m, h, s, (3, 2) if k == 1 else (2, 2), TRIM, seed=k, casing=9, mat='Pine', hung=False, broken=((1, 0),) if k == 3 else ()); behind(F, dk, lt, h, curtain=None, blind=h[2] + 62 if k == 1 else None)
    doorframe(front, m, front.holes[0], TRIM, casing=9, mat='Pine'); behind(front, dk, lt, front.holes[0], curtain=None); door('Sawmill_Door', 90, 206, (.20, .28, .22), light=116); shut(front, 'Sawmill_Door', front.holes[0], id='front_door'); lampshade(m, (-T, 40, 236), 180, (.05, .06, .055))
    m.at(); m.box((-T - 4, -170, 262), (-T, 170, 318), 'Pine', (.55, .50, .40), .8, 1, along=1); [m.box((-T - 60 - 30 * i, 40, -30), (-T - 30 * i, 180, -5 - 11 * i), 'Pine', WOOD, 1, along=1) for i in range(2)]
    A = [(L + 26, W0 - 30, H - 6), (L + 26, W1 + 30, H - 6), (-T - 46, W1 + 30, H + 86), (-T - 46, W0 - 30, H + 86)]; m.add(A + [(p[0], p[1], p[2] + 7) for p in A], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4], [1, 2, 6, 5], [2, 3, 7, 6]], 'Corrugate', (.62, .52, .46), shift=(0, 0)); blanket(s, [(p[0], p[1], p[2] + 7) for p in A], 27, 5, open_top=False); icicles(s, (-T - 47, W0 - 28, H + 85), (-T - 47, W1 + 28, H + 85), 4, longest=34)
    m.at((330, -110, 0)); m.lathe([[8, H], [8, H + 170]], 'Rust', (.10, .09, .09), 16); m.lathe([[17, H + 180], [2, H + 192]], 'Rust', (.10, .09, .09), 16); m.at(); m.at((-T - 34, -190, -14)); m.box((-18, -22, 0), (18, 22, 60), 'Rust', (.32, .30, .05), 2)
    # the shed: posts, a tin roof, the back wall of boards
    q = Model('Sawmill_Shed'); sh = 400; r = random.Random(2); qs = Model('Sawmill_ShedSnow')
    for y in (SY0, (SY0 + SY1) / 2, SY1):
        for x in (SX0, (SX0 + SX1) / 2, SX1): q.box((x - 11, y - 11, -40), (x + 11, y + 11, sh + (24 if x == SX0 else 0)), 'Pine', tone(WOOD, r, .12), 1.2, 1, along=2); [q.tube([(x, y + k * 6, sh - 70), (x, y + k * 74, sh + 2)], 6, 'Pine', WOOD, 6) for k in (-1, 1) if SY0 <= y + k * 74 <= SY1]
    for x in (SX0, (SX0 + SX1) / 2, SX1): q.box((x - 9, SY0 - 40, sh), (x + 9, SY1 + 40, sh + 22), 'Pine', WOOD, 1, 1, along=1)
    B = Face((SX1 + 8, SY1), 270, SY1 - SY0, sh, z0=-14); battens(B, q, WOOD, 107, 29); Q = gableroof(q, SX0 - 20, SX1 + 20, SY0 - 10, SY1 + 10, sh + 22, .34, 'x', over=44, rake=40, mat='Corrugate', tint=(.56, .44, .38), trim=TRIM)
    for g in (Face((SX0 - 6, SY0 - 10), 90, SY1 - SY0 + 20, sh + 22, gable=(SY1 - SY0 + 20) / 2 * .34, z0=sh + 22),): battens(g, q, WOOD, 108, 26)
    for q_, k in zip(Q, (5, 17)): blanket(qs, q_, 30, k, bare=.1 if k == 5 else 0, cell=15); icicles(qs, (q_[0].x + 4, q_[0].y, q_[0].z - 9), (q_[1].x - 4, q_[1].y, q_[1].z - 9), 5 + k, longest=80)
    # the saw bench: rails, carriage with a log on it, the blade, belt and motor
    b = Model('Sawmill_Bench'); cy = 0
    for y in (-46, 46): b.box((-330, y - 6, 58), (330, y + 6, 70), 'Pine', (.45, .38, .3), 1, 1, along=0); [b.box((x - 7, y - 7, -20), (x + 7, y + 7, 58), 'Pine', (.42, .36, .29), 1, 1, along=2) for x in (-310, -110, 110, 310)]; b.box((-330, y - 2, 70), (330, y + 2, 73), 'Rust', IRON, .4)
    for x in range(-300, 301, 60): b.tube([(x, -44, 66), (x, 44, 66)], 5, 'Rust', (.34, .33, .32), 10)
    M = b.at((0, 66, 88)).M.copy(); b.M = M @ Matrix.Rotation(math.pi / 2, 4, 'X'); N_ = 48; P = [((52 if i % 2 else 57) * math.cos(2 * math.pi * (i + (.7 if i % 2 else 0)) / (2 * N_)), (52 if i % 2 else 57) * math.sin(2 * math.pi * (i + (.7 if i % 2 else 0)) / (2 * N_))) for i in range(2 * N_)]
    b.add([(p[0], p[1], z) for z in (-.3, .3) for p in P], [list(range(2 * N_)), list(range(2 * N_, 4 * N_))] + [[i, (i + 1) % (2 * N_), 2 * N_ + (i + 1) % (2 * N_), 2 * N_ + i] for i in range(2 * N_)], 'Steel', (.72, .66, .60)); b.lathe([[11, -3], [11, 3], [5, 3], [5, 9]], 'Rust', IRON, 18); b.M = M; b.tube([(0, 0, 0), (0, 130, 0)], 3.4, 'Rust', IRON, 10); b.at((0, 196, 88)); b.M = b.M @ Matrix.Rotation(math.pi / 2, 4, 'X'); b.lathe([[20, 0], [21, -4], [21, -16], [20, -20]], 'Rust', (.25, .06, .04), 24)
    b.at(); b.box((-40, 150, -14), (190, 240, 14), 'Cast', (.7, .7, .68), 2); b.box((80, 168, 14), (170, 226, 78), 'Rust', (.10, .19, .14), 4); [b.box((86 + 9 * i, 165, 24), (90 + 9 * i, 229, 68), 'Rust', (.08, .15, .11), .6) for i in range(9)]; b.tube([(20, 206, 104), (112, 206, 72)], 1.6, 'Plain', DARK, 6); b.tube([(-8, 206, 72), (106, 206, 42)], 1.6, 'Plain', DARK, 6)
    b.at((-70, 20, 104)); lg = 26; M = b.M.copy(); b.M = M @ Matrix.Rotation(math.pi / 2, 4, 'Y'); n = 20; b.lathe([[lg, -190], [lg * 1.03, -90], [lg * .98, 20], [lg * .95, 150]], 'Bark', (1.1, 1.05, 1), n, cap=False); [b.lathe([[.1, z], [lg * k, z + (.02 if z > 0 else -.02)]], 'Pine', NEW, n, cap=False) for z, k in ((-190, 1), (150, .95))]; b.at(); place('Sawmill_Bench', (420, 700, 0), 0)
    d = Model('Sawdust_Heap'); snowsheet(d, lambda a, c: (lambda t, R_: (R_ * math.cos(t), R_ * 1.3 * math.sin(t), 74 * (1 - (R_ / 120)) ** 1.25 + 3 * n3(R_ * math.cos(t), R_ * math.sin(t), 2, 24) - 4))(2 * math.pi * a, 120 * c), 30, 14); d.mats = ['Pine' if k == 'Drift' else k for k in d.mats]; [l.__setitem__(d.col, (1.0, .80, .52, 1)) for f in d.bm.faces for l in f.loops]; place('Sawdust_Heap', (600, 870, 0), 20)
    # logs and boards
    p = Model('Log_Pile'); r = random.Random(12); y = 0
    for row, n in enumerate((6, 5, 4, 2)):
        for i in range(n):
            R_ = r.uniform(24, 30); y = (i - (n - 1) / 2) * 57 + (6 if row == 3 else 0); z = 26 + row * 48; o = r.uniform(-24, 24); p.at((o, y, z), (0, 0, r.uniform(-.8, .8))); M = p.M.copy(); p.M = M @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z'); k = tone((1, .95, .9), r, .18); p.lathe([[R_, -240], [R_ * 1.02, -80], [R_ * .97, 80], [R_ * .94, 240]], 'Bark', k, 16, cap=False); [p.lathe([[.1, z0], [R_ * q0, z0 + (.02 if z0 > 0 else -.02)]], 'Pine', tone((.92, .76, .54), r, .1), 16, cap=False) for z0, q0 in ((-240, 1), (240, .94))]; p.M = M
            if row == 3 or (row < 3 and i in (0, n - 1)): ridge(p, -232, 232, -17, 17, R_ - 5, 17, row * 7 + i)
    p.at(); [p.tube([(x, k * 176, -30), (x, k * 172, 118)], 6, 'Bark', (.9, .9, .9), 8) for x in (-150, 150) for k in (-1, 1)]; drifts(p, (-240, -170, 240, 170), 46, 150, 6); place('Log_Pile', (-420, 1010, -14), 84)
    t = Model('Board_Stack'); r = random.Random(5)
    for lay in range(9): [t.box((-205 + r.uniform(-6, 6), -62 + i * 25, 8 + lay * 8.6), (205 + r.uniform(-6, 6), -39 + i * 25, 12.6 + lay * 8.6), 'Pine', tone((.95, .78, .56), r, .13), .4, 1, along=0) for i in range(5)]; [t.box((x - 3, -64, 4 + lay * 8.6), (x + 3, 64, 8 + lay * 8.6), 'Pine', (.6, .5, .38), .3, 1, along=1) for x in (-160, 0, 160)]
    ridge(t.at((0, 0, 82)), -207, 207, -64, 62, 0, 21, 3); t.at(); drifts(t, (-205, -62, 205, 62), 26, 110, 9); place('Board_Stack', (-240, 520, -14), 90); place('Board_Stack', (250, 1330, -14), 4)
    drifts(s, OUT, 50, 190, 51, clear=[(-T - 60, 110, 150)], lee=(0, -1), z=-14); drifts(qs, (SX1 - 4, SY0, SX1 + 10, SY1), 70, 200, 8, z=-14); s.at(); [place(q_) for q_ in ('Sawmill_Shell', 'Sawmill_Snow', 'Sawmill_Dark', 'Sawmill_Lit', 'Sawmill_Shed', 'Sawmill_ShedSnow')]
GROUND = -14
def track(x, y): return -11 * ss(20, 110, min(x - SX0 + 60, SX1 - x + 60, y - SY0 + 60, SY1 - y + 60))
LAMPS = [{'at': (-T - 34, 40, 218), 'w': 24, 'size': 3}, {'at': (400, 730, 370), 'w': 40, 'size': 8, 'lit': True}, {'at': (-90, -70, 150), 'w': 6, 'size': 50, 'lit': True}]
SHOTS = {'front': ((-1350, 60, 150), (100, 480, 200), 64, 1.5), 'near': ((-460, -170, 140), (0, 60, 155), 66, 1.3), 'saw': ((-160, 420, 160), (460, 760, 110), 66, 1.3), 'road': ((-1900, -900, 160), (0, 420, 220), 48, 1.6)}
TREES = [(1050, -400), (1050, 200), (1100, 800), (1000, 1400), (300, -700), (300, 1750)]
def CLEARING(x, y): return x < 900 and -300 < y < 1600
run(globals())
