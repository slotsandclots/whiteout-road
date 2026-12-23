"""One-room country chapel, room `chapel`: white boards, a small belfry, graves in the snow.
python chapel.py look front,near,side,graves [full] [lit]"""
from bkit import *
NAME = 'chapel'
GLOWS = {'WarmPane': ((1.0, .44, .13), .55), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -300 - T, 300 + T, 1100 + 2 * T, 432; OUT = (-T, W0, L - T, W1); PITCH = 1.05; PAINT, TRIM = (.80, .80, .77), (.86, .85, .80); TX0, TX1, TY = 40, 250, 105
def arched(F, m, h, seed, trim=TRIM, glow=None):
    """A tall window with a pointed head on top of the square hole h: the head is a false one, dark, with bars."""
    F.on(m); u0, u1, z0, z1 = h; mid, w = (u0 + u1) / 2, (u1 - u0) / 2; P = [(u0 + 2 * w * t, z1 + w * 1.25 * (1 - abs(2 * t - 1) ** 1.6)) for t in np.linspace(0, 1, 17)]
    m.add([(p, 1.9, z) for p, z in P], [list(range(17))], 'Plain', (.012, .013, .016)); m.add([(p, 2.4, z) for p, z in P], [list(range(17))], 'Glass')
    for (a, b), (c, d) in zip(P, P[1:]): m.tube([(a, 2, b), (c, 2, d)], 4.6, 'Clap', trim, 6)
    m.box((mid - 1.2, 1.5, z1), (mid + 1.2, 4, z1 + w * 1.22), 'Clap', trim, .3, 1); m.tube([(mid - w * .55, 2.6, z1 + 3), (mid - w * .1, 2.6, z1 + w * .72), (mid, 2.6, z1 + w * 1.05)], 1, 'Clap', trim, 6); m.tube([(mid + w * .55, 2.6, z1 + 3), (mid + w * .1, 2.6, z1 + w * .72), (mid, 2.6, z1 + w * 1.05)], 1, 'Clap', trim, 6)
def cross(m, h, w, t, mat, tint, arm=.68): m.box((-t, -t, 0), (t, t, h), mat, tint, .8, 1, along=2); m.box((-t, -w / 2, h * arm), (t, w / 2, h * arm + 2 * t), mat, tint, .8, 1, along=1)
def stone(name, kind, seed):
    """A grave stone: round head, square, a cross, a small lamb-sized block. Weathered, tilted by whoever places it."""
    m = Model(name); r = random.Random(seed); c = tone((.80, .80, .76), r, .12)
    if kind == 'round': n = 14; P = [(-23, -30), (23, -30)] + [(23 * math.cos(math.pi * i / n), 52 + 20 * math.sin(math.pi * i / n)) for i in range(n + 1)]; m.extrude(P, 0, -5, 5, 'Cast', c); m.extrude([(q[0] * .8, q[1] * .93 if q[1] > 0 else 8) for q in P], 0, -5.6, -5, 'Cast', tuple(.75 * k for k in c))
    elif kind == 'square': m.box((-7, -30, -30), (7, 30, 58), 'Cast', c, 1.6); m.box((-9, -34, 58), (9, 34, 64), 'Cast', c, 1.5); m.box((-7.8, -23, 14), (-6, 23, 50), 'Cast', tuple(.72 * k for k in c), .6)
    elif kind == 'cross': m.box((-12, -24, -30), (12, 24, 14), 'Cast', c, 1.5); m.box((-6, -8, 14), (6, 8, 98), 'Cast', c, 1.4); m.box((-6, -28, 62), (6, 28, 77), 'Cast', c, 1.4)
    else: m.box((-13, -20, -20), (13, 20, 26), 'Cast', c, 3)
    top = {'round': (72, 20), 'square': (64, 33), 'cross': (98, 8), 'low': (26, 19)}[kind]; m.M = Matrix.Translation((0, 0, top[0])) @ Matrix.Rotation(math.pi / 2, 4, 'Z'); ridge(m, -top[1], top[1], -8, 8, -2 if kind == 'round' else 0, 9, seed); m.at(); drifts(m, (-7, -26, 7, 26), 22, 60, seed); return m
def build():
    m = Model('Chapel_Shell'); s = Model('Chapel_Snow'); dk, lt = Model('Chapel_Dark'), Model('Chapel_Lit'); W = W1 - W0; u = lambda y: y - W0; rise = W / 2 * PITCH; X = lambda a, b: (a + T, b + T)
    front = Face((-T, W0), 90, W, H, gable=rise, holes=[(u(-75), u(75), 0, 230)]); right = Face((-T, W1), 0, L, H, holes=[(*X(a, a + 90), 120, 330) for a in (200, 500, 800)] + [(*X(960, 1050), 0, 206)]); left = Face((L - T, W0), 180, L, H, holes=[(L - T - a - 90, L - T - a, 120, 330) for a in (200, 500, 800)]); back = Face((L - T, W1), 270, W, H, gable=rise)
    for i, F in enumerate((front, left, right, back)): clapboards(F, m, PAINT, 31 + i, step=12.5, fallen=.006)
    m.at(); m.box((-T - 3, W0 - 3, -40), (L - T + 3, W1 + 3, 4), 'Cast', (.75, .75, .73), 1)
    for x in (-T, L - T):
        for y in (W0, W1): m.box((x - 3 if x < 0 else x - 14, y - 3 if y < 0 else y - 14, 0), (x + 14 if x < 0 else x + 3, y + 14 if y < 0 else y + 3, H - 4), 'Clap', TRIM, .6, 1, along=2)
    doorframe(front, m, front.holes[0], TRIM, casing=14); arched(front, m, (u(-75), u(75), 0, 244), 1); front.on(m)
    for q, r_ in ((u(0), 34),): m.tube([(q + r_ * math.cos(a), 2, H + 118 + r_ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 4, 'Clap', TRIM, 6, closed=True); m.add([(q + r_ * math.cos(a), 2.6, H + 118 + r_ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], [list(range(24))], 'Plain', (.012, .013, .016)); [m.tube([(q - r_ * math.cos(a), 3, H + 118 - r_ * math.sin(a)), (q + r_ * math.cos(a), 3, H + 118 + r_ * math.sin(a))], 1.1, 'Clap', TRIM, 6) for a in (0, math.pi / 3, 2 * math.pi / 3)]
    for F in (left, right):
        for i, h in enumerate(F.holes[:3]): window(F, m, h, s, (2, 6), TRIM, seed=i + 2, casing=9, broken=((1, 3), (0, 3)) if (F is right and i == 1) else ()); arched(F, m, (h[0], h[1], 0, h[3] + 9), i); behind(F, dk, lt, h, curtain=None)
    d = right.holes[3]; doorframe(right, m, d, TRIM); door('Chapel_SideDoor', 90, 206, (.30, .33, .31)); shut(right, 'Chapel_SideDoor', d, id='side_door'); behind(front, dk, lt, front.holes[0], curtain=None)
    for k, i in ((0, 'front_door'), (1, 'front_door_2')):      # two leaves
        n = 'Chapel_Door' + 'LR'[k]; q = Model(n); w, h = 72, 225; z = 2; sg = 1 if k == 0 else -1; bx = lambda a, b, *c, **e: q.box((sg * a[0], *a[1:]), (sg * b[0], *b[1:]), *c, **e)
        bx((0, -2.2, z), (w, 2.2, z + h), 'Clap', (.235, .06, .05), .4, along=2); [bx((9, 2, a), (w - 9, 3, b), 'Clap', (.20, .05, .042), .8, along=2) for a, b in ((14, 84), (96, 212))]; [q.tube([(sg * 2, 3.4, a), (sg * 52, 3.4, a)], 1.6, 'Rust', IRON, 6) for a in (34, 196)]; q.tube([(sg * (w - 6), 2, 100), (sg * (w - 6), 7, 102), (sg * (w - 6), 7, 118), (sg * (w - 6), 2, 120)], 1.1, 'Rust', IRON, 8)
        place(n, (-T + 4.5, -74 if k == 0 else 74, 0), 90, i)
    m.at(); [m.box((-T - 60 - 34 * i, -130 - 12 * i, -16 * i - 15), (-T - 1, 130 + 12 * i, -16 * i - 3), 'Cast', (.85, .85, .82), 1.5) for i in range(3)]; [m.tube([(-T - 4, y, 88), (-T - 60, y, 86), (-T - 126, y, 48), (-T - 134, y, 40)], 2, 'Rust', IRON, 8) or [m.tube([(x, y, -45), (x, y, z)], 1.6, 'Rust', IRON, 8) for x, z in ((-T - 60, 86), (-T - 126, 48))] for y in (-122, 122)]
    lampshade(m, (-T, 104, 262), 180, (.05, .05, .055), arm=24)
    Q = gableroof(m, -T, L - T, W0, W1, H, PITCH, 'x', over=34, rake=26, mat='Shingle', trim=TRIM)
    for q, k in zip(Q, (3, 21)): blanket(s, q, 22, k, bare=.26 if k == 21 else .05); icicles(s, (q[0].x + 4, q[0].y, q[0].z - 9), (q[1].x - 4, q[1].y, q[1].z - 9), 5 + k, longest=60)
    # belfry: a box astride the ridge, open louvres, a steep cap, a cross
    top = H + rise; z0, z1, z2 = H + rise - TY * PITCH - 6, top + 96, top + 236
    for F in (Face((TX0, -TY), 90, 2 * TY, z1, z0=z0), Face((TX1, -TY), 180, TX1 - TX0, z1, z0=z0), Face((TX0, TY), 0, TX1 - TX0, z1, z0=z0), Face((TX1, TY), 270, 2 * TY, z1, z0=z0)): clapboards(F, m, PAINT, 50 + int(F.yaw), step=12.5, grime=0)
    m.at(); m.box((TX0 - 8, -TY - 8, z1), (TX1 + 8, TY + 8, z1 + 9), 'Clap', TRIM, 1, 1)
    for x in (TX0, TX1):
        for y in (-TY, TY): m.box((x - 2 if x == TX0 else x - 13, y - 2 if y < 0 else y - 13, z1 + 8), (x + 13 if x == TX0 else x + 2, y + 13 if y < 0 else y + 2, z2), 'Clap', TRIM, .7, 1, along=2)
    m.box((TX0 - 4, -TY - 4, z1 + 8), (TX1 + 4, TY + 4, z1 + 34), 'Clap', TRIM, .8, 1); m.box((TX0 - 12, -TY - 12, z2), (TX1 + 12, TY + 12, z2 + 10), 'Clap', TRIM, 1, 1); cx = (TX0 + TX1) / 2; b = Model('Chapel_Bell'); b.at(); b.lathe([[39, -74], [40, -72], [34, -62], [27, -48], [23, -26], [19, -12], [10, -4], [.1, -3]], 'Rust', (.34, .27, .13), 32, cap=False); b.lathe([[4, -86], [6, -80], [4, -74], [1.4, -70], [1.4, -10]], 'Rust', IRON, 12); b.box((-5, -58, 0), (5, 58, 10), 'Bark', (.9, .85, .8), 1.5, along=1); place('Chapel_Bell', (cx, 0, z2 - 24), id='bell')
    e = 24; a0, a1, zc = TX0 - e, TX1 + e, z2 + 10; tip = (cx, 0, zc + 300); base = [(a0, -TY - e, zc), (a1, -TY - e, zc), (a1, TY + e, zc), (a0, TY + e, zc)]
    for i in range(4): p, q = base[i], base[(i + 1) % 4]; m.add([p, q, tip], [[0, 1, 2]], 'Shingle', uv=[[(0, 0), (1.6, 0), (.8, 2)]]); w_ = Vector(((p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2, 0)).normalized() * 6; tt = Vector(tip); pp, qq = Vector(p), Vector(q); snowsheet(s, lambda a, b_, pp=pp, qq=qq, w_=w_, i=i: tuple((pp + (qq - pp) * a) * (1 - b_) + tt * b_ + Vector((0, 0, 1)) * (-.5) + w_ * 1.6 * max(-.3, ss(-.25, .2, n3(a * 6 + i * 9, b_ * 7, 4) + .25 - .9 * b_) - .1) * min(1, 6 * min(a, 1 - a) + .1)), 14, 18)
    m.at((cx, 0, zc + 288)); cross(m, 96, 52, 2.4, 'Rust', IRON); m.at()
    chimney(m, 940, -110, H + 60, H + rise + 20, snow=s)
    # notice board by the steps, for somebody else's paper; fence and gate of the graveyard
    n = Model('Chapel_Board'); [n.box((-4, y - 4, -40), (4, y + 4, 168), 'Clap', TRIM, .7, 1, along=2) for y in (-62, 62)]; n.box((-3, -58, 78), (3, 58, 152), 'Clap', (.10, .11, .10), .5); frame(n.at((0, -58, 0), (0, 0, 90)), 0, 116, 78, 152, -5, 5, 5, 'Clap', TRIM); n.at(); n.box((-14, -74, 168), (14, 74, 172), 'Shingle', (1, 1, 1), .8); n.at((0, 0, 172), (0, 0, 90)); ridge(n, -73, 73, -13, 13, 0, 11, 2); place('Chapel_Board', (-330, 300, 0), 14)
    f = Model('Chapel_Fence'); r = random.Random(3)
    for i in range(13): a = -120 + i * 20; f.at((0, a, 0), (r.uniform(-2, 2), r.uniform(-2, 2), 0)); f.tube([(0, 0, -30), (0, 0, 92)], 1.0, 'Rust', IRON, 6); f.lathe([[1, 90], [2.6, 95], [.05, 104]], 'Rust', IRON, 6)
    f.at(); [f.box((-1.6, -122, z), (1.6, 122, z + 3.4), 'Rust', IRON, .3, 1) for z in (18, 78)]; f.box((-4, -126, -40), (4, -118, 118), 'Rust', IRON, .8); f.lathe([[0.1, 0], [.1, 1]], 'Rust', IRON, 6); f.at((0, 0, 81), (0, 0, 90)); ridge(f, -118, 118, -1.6, 1.6, 0, 4, 8); f.at(); drifts(f, (-3, -122, 3, 122), 30, 80, 4)
    for i in range(6): place('Chapel_Fence', (60 + i * 0, W1 + 160 + i * 244 + 0, 0), 0) if i != 0 else None
    for k, z in enumerate(('round', 'square', 'cross', 'low')): stone('Grave_' + z.title(), z, k + 1)
    r = random.Random(12)
    for i in range(4):
        for j in range(5):
            if r.random() < .12: continue
            place('Grave_' + r.choice(('Round', 'Round', 'Square', 'Cross', 'Low')), (190 + i * 210 + r.uniform(-22, 22), W1 + 300 + j * 150 + r.uniform(-16, 16), r.uniform(-12, 2)), r.uniform(-9, 9))
    drifts(s, OUT, 60, 210, 4, clear=[(-T - 110, 0, 170), (1005, W1 + 50, 80)], lee=(0, -1), floor=-26); [s.at((-T - 2, 0, z), (0, 0, 90)) and ridge(s, -128 - 12 * i, 128 + 12 * i, 2 if i == 0 else 60 + 34 * (i - 1), 60 + 34 * i, 0, 5, i + 30) for i, z in enumerate((-3, -19, -35))]
    s.at(); [place(q) for q in ('Chapel_Shell', 'Chapel_Snow', 'Chapel_Dark', 'Chapel_Lit')]
LAMPS = [{'at': (-T - 26, 104, 244), 'w': 24, 'size': 3}, {'at': (300, W1 + 70, 220), 'w': 7, 'size': 60, 'lit': True}, {'at': (600, W1 + 70, 220), 'w': 7, 'size': 60, 'lit': True}, {'at': (-90, 0, 180), 'w': 8, 'size': 60, 'lit': True}]
SHOTS = {'front': ((-1500, -420, 165), (150, 40, 430), 58, 1.4), 'near': ((-480, -210, 150), (0, 30, 200), 66, 1.2), 'side': ((-1150, 1150, 170), (320, 200, 330), 58, 1.5), 'graves': ((420, 1290, 130), (330, 300, 260), 66, 1.6)}
TREES = [(500, -700), (900, -600), (1400, -200), (1500, 400), (1400, 1300), (300, 1700)]
def CLEARING(x, y): return W1 < y < 1550 and x < 1250
run(globals())
