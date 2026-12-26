"""The engine shed at Tamarack Junction, a place where a run can end: one track, two big doors of their own, a smoke vent along the roof. Inside it is finished too, because the train is seen in it.
z = 0 is the field in front; the floor and the tops of the rails are at 55 (as SM_Track). Zero is the middle of the front wall's inside.
python engine_shed.py look front,open,side,inside,back [full] [lit]"""
from bkit import *
NAME = 'engine_shed'
GLOWS = {'BulbWarm': ((1.0, .66, .32), 14.0), 'WarmPane': ((1.0, .33, .07), .42)}
W0, W1, L, FL, H = -450, 450, 2500 + 2 * T, 55, 720; X = L - T; OUT = (-T, W0, X, W1); PITCH = .52; RED, TRIM, BEAM = (.40, .13, .09), (.55, .52, .45), (.34, .29, .24)
def wall_window(F, m, s, h, r):
    """A tall iron window of small panes, some of them gone."""
    F.on(m); u0, u1, z0, z1 = h; t = (.12, .13, .13); frame(m, u0, u1, z0, z1, -10, 2, 7, 'Clap', TRIM, bevel=0); m.box((u0 - 10, -2, z0 - 8), (u1 + 10, 9, z0), 'Clap', TRIM, 1, 1, along=0); m.box((u0 - 10, 0, z1), (u1 + 10, 6, z1 + 12), 'Clap', TRIM, 1, 1, along=0); nu, nz = 4, 5; a, b, c, e = u0 + 7, u1 - 7, z0 + 7, z1 - 7
    for i in range(1, nu): m.box((a + (b - a) * i / nu - 1.2, -7, c), (a + (b - a) * i / nu + 1.2, -4, e), 'Rust', t, 0)
    for j in range(1, nz): m.box((a, -7, c + (e - c) * j / nz - 1.2), (b, -4, c + (e - c) * j / nz + 1.2), 'Rust', t, 0)
    for i in range(nu):
        for j in range(nz):
            p = [(a + (b - a) * (i + x) / nu, -5.5, c + (e - c) * (j + y) / nz) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]; k = r.random()
            if k < .10: continue
            m.add(p, [[0, 1, 2, 3]], *(('Clap', (.3, .3, .27)) if k > .95 else ('Glass',)))
    m.card([(a, -5, c), (b, -5, c), (b, -5, e), (a, -5, e)], 'Frost'); s.at(); F.on(s); ridge(s, u0 - 8, u1 + 8, -3, 8, z0, 8, int(u0)); s.at(); m.at()
def leaf(name, w, h):
    m = Model(name); r = random.Random(5); n = 11; k = w / n
    for i in range(n): m.box((i * k + .3, -3, 0), ((i + 1) * k - .3, 1.2, h), 'Clap', tone(RED, r, .13), .4, 1, along=2)
    for z in (22, h * .5, h - 44): m.box((2, 1.2, z), (w - 2, 5.4, z + 24), 'Clap', tuple(.9 * c for c in TRIM), .8, 1, along=0); m.box((-2, 5.4, z + 8), (w * .62, 6.6, z + 16), 'Rust', IRON, .3, 1)
    for a, b in ((46, h * .5), (h * .5 + 24, h - 44)): L_ = math.hypot(w - 8, b - a); t = math.atan2(b - a, w - 8); m.add([(4 + q * math.cos(t) - o * math.sin(t), d, a + q * math.sin(t) + o * math.cos(t)) for d in (1.2, 4.6) for q, o in ((8, -9), (L_ - 8, -9), (L_ - 8, 9), (8, 9))], [[4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6]], 'Clap', tuple(.85 * c for c in TRIM), along=0)
    m.box((w - 14, 5.4, 130), (w - 8, 10, 172), 'Rust', IRON, .5); return m
def build():
    m, s, lt = Model('EngineShed_Shell'), Model('EngineShed_Snow'), Model('EngineShed_Lit'); W = W1 - W0; u = lambda y: y - W0; rise = W / 2 * PITCH; r = random.Random(8); D = (u(-220), u(220), 0, FL + 535)
    wl = [(q - 75, q + 75, FL + 130, FL + 420) for q in (560, 1100, 1640, 2180)]; F = Face((-T, W0), 90, W, H, gable=rise, z0=-20, holes=[D, (u(-70), u(70), 690, 850)]); A = Face((X, W0), 180, L, H, z0=-20, holes=[*wl[:3], (L - 534, L - 434, FL, FL + 212)]); B = Face((-T, W1), 0, L, H, z0=-20, holes=wl); C = Face((X, W1), 270, W, H, gable=rise, z0=-20, holes=[(W / 2 - 75, W / 2 + 75, FL + 200, FL + 440)])
    for i, f in enumerate((F, A, B, C)): battens(f, m, RED, 90 + i, 26); f.on(m); quads(f, m, FL, f.top(), -T, -T, 'Planks', (.62, .54, .46)); e = [q for h in f.holes for q in h[:2] if h[2] <= 0]; q = [0] + sorted(e) + [f.W]; [m.box((a, 0, -20), (b, 7, 48), 'Cast', (.8, .77, .72), 1.5, 1) for a, b in zip(q[::2], q[1::2])]
    m.at(); [m.box((x - (3 if x < 0 else 20), y - (3 if y < 0 else 20), 48), (x + (20 if x < 0 else 3), y + (20 if y < 0 else 3), H - 8), 'Clap', TRIM, 1, 1, along=2) for x in (-T, X) for y in (W0, W1)]
    for f, hs in ((F, [F.holes[1]]), (A, wl[:3]), (B, wl), (C, C.holes)): [wall_window(f, m, s, h, r) for h in hs]
    F.on(m); frame(m, D[0], D[1], 0, D[3], -T, 5, -22, 'Clap', TRIM, bottom=False); m.box((D[0] - 40, 0, D[3] + 22), (D[1] + 40, 16, D[3] + 34), 'Clap', TRIM, 1, 1, along=0)
    # the doors, folded flat against the front when open
    for i, n in enumerate('LR'): q = leaf('EngineShed_Door' + n, 218.5, 528); i and q.bm.transform(Matrix.Scale(-1, 4, (1, 0, 0))); place('EngineShed_Door' + n, (-T - 8, (-219, 219)[i], FL + 3), 90 + (OPEN if i == 0 else -OPEN), ('front_door', 'front_door_2')[i])
    h = A.holes[-1]; doorframe(A, m, h, TRIM); door('EngineShed_SideDoor', 100, 212, (.16, .20, .18), light=118); shut(A, 'EngineShed_SideDoor', h, id='side_door'); A.on(m); [m.box((h[0] - 14, 0, -20), (h[1] + 14, 34 * (3 - i), 13.5 * i), 'Pine', (.46, .40, .34), 1.2, 1, along=0) for i in (1, 2)]; m.at()
    m.box((-T - 2, -219, -20), (30, 219, 42), 'Cast', (.7, .67, .62), 1.5); m.box((-T - 1, -60, 30), (20, 60, FL - 1), 'Pine', (.30, .25, .20), 1.5, along=1); [m.box((-T - 1, min(k * 84, k * 218), 30), (20, max(k * 84, k * 218), FL - 1), 'Pine', (.30, .25, .20), 1.5, along=1) for k in (-1, 1)]
    # floor with two rails sunk in it, a drain between them, posts and trusses
    y = [W0 + 4, -80, -67, -56, 56, 67, 80, W1 - 4]; [m.sheet(lambda a, b: (-T + 4 + (X + T - 8) * a, p + (q - p) * b, FL + .6 * n3(a * 40, (p + (q - p) * b) / 60)), 40, 3, 'Cast', (.62, .60, .56), size=(X, q - p)) for p, q in ((y[0], y[1]), (y[6], y[7]), (y[3], y[4]))]
    for k in (-1, 1): m.box((-T, k * 75.5 - 3.6, 39), (X - 170, k * 75.5 + 3.6, FL), 'Steel', (.42, .37, .33), .8, 2); m.box((-T, k * 73.5 - 8, 36), (X - 6, k * 73.5 + 8, 42), 'Rust', (.13, .11, .10), 0)
    m.box((X - 230, -110, FL), (X - 190, 110, FL + 26), 'Pine', (.30, .24, .18), 2, along=1); [m.box((X - 200, k * 75 - 12, FL), (X - 176, k * 75 + 12, FL + 105), 'Pine', (.30, .24, .18), 2, along=2) for k in (-1, 1)]; m.box((X - 212, -125, FL + 82), (X - 190, 125, FL + 112), 'Pine', (.42, .12, .08), 2, along=1)      # buffer stop
    for x in (290, 830, 1370, 1910, 2440):
        for k in (-1, 1):
            y0 = k * 420; m.box((x - 11, y0 - 11, FL), (x + 11, y0 + 11, H - 20), 'Pine', tone(BEAM, r), 1.5, 1, along=2); m.box((x - 16, y0 - 16, FL), (x + 16, y0 + 16, FL + 16), 'Cast', (.6, .58, .54), 1.5); m.tube([(x, y0 - k * 6, H - 190), (x, y0 - k * 150, H - 22)], 8, 'Pine', BEAM, 4); m.tube([(x, k * 434, H - 6), (x, 0, H + rise - 16)], 10, 'Pine', BEAM, 4); m.tube([(x, k * 215, H - 8), (x, k * 215, H + rise * .5 - 6)], 6, 'Pine', BEAM, 4); m.tube([(x, k * 208, H - 2), (x, 8 * k, H + rise * .82)], 6, 'Pine', BEAM, 4)
        m.box((x - 9, -434, H - 24), (x + 9, 434, H), 'Pine', tone(BEAM, r), 1.5, 1, along=1); m.tube([(x, 0, H), (x, 0, H + rise - 14)], 7, 'Pine', BEAM, 4)
    [m.box((-T, k * 215 - 7, H + rise * .5 + 2), (X, k * 215 + 7, H + rise * .5 + 14), 'Pine', BEAM, 0, along=0) for k in (-1, 1)]
    for x in (560, 1640): m.at((x, 0, H - 30)); m.tube([(0, 0, 0), (0, 0, -70)], .8, 'Rust', IRON, 5); m.lathe([[4, -66], [34, -84], [35, -88], [5, -70]], 'Rust', (.05, .10, .08), 20, cap=False); lt.at((x, 0, H - 118)); lt.lathe([[.1, -9], [7, -5], [8, 2], [4, 12], [3, 20]], 'BulbWarm', (1, 1, 1), 12)
    m.at(); lt.at(); B.on(m); m.box((1220, -T - 72, FL + 82), (1520, -T - 8, FL + 90), 'Pine', (.42, .35, .27), 1.5, along=0); [m.box((q, -T - 68, FL), (q + 9, -T - 12, FL + 82), 'Pine', BEAM, 1, along=2) for q in (1228, 1502)]; m.box((1220, -T - 6, FL + 120), (1520, -T - 2, FL + 230), 'Pine', (.40, .34, .27), .6); [m.tube([(1240 + 27 * i, -T - 8, FL + 214), (1240 + 27 * i, -T - 8, FL + 214 - 28 - 9 * (i % 4))], 1.7, 'Steel', (.3, .29, .28), 6) for i in range(10)]; m.at()      # bench and tools
    for x in (1100, 2010):      # smoke jacks from the days of steam: a bell over the track, a flue out through the roof beside the vent
        m.at((x, 0, 0)); m.lathe([[62, FL + 484], [58, FL + 500], [32, FL + 560], [30, H + rise - 60]], 'Rust', (.13, .10, .09), 20, cap=False); m.at()
    # roof: planks below, snow above, a long smoke vent on the ridge
    Q = gableroof(m, -T, X, W0, W1, H + 4, PITCH, 'x', over=50, rake=44, mat='Shingle', tint=(.72, .70, .68), trim=TRIM); top = H + rise
    m.add([(396, -72, top - 42), (2104, -72, top - 42), (2104, 72, top - 42), (396, 72, top - 42)], [[0, 1, 2, 3]], 'Plain', DARK)
    m.box((400, -62, top - 40), (2100, 62, top + 62), 'Clap', RED, 1, 1, along=0); [m.box((430 + 60 * i, k * 62 - 3, top + 4), (430 + 60 * i + 44, k * 62 + 3, top + 50), 'Plain', DARK, 0) for i in range(28) for k in (-1, 1)]; V = gableroof(m, 400, 2100, -62, 62, top + 62, .5, 'x', over=26, rake=20, mat='Shingle', tint=(.72, .70, .68), trim=TRIM)
    for q_, k in zip(Q, (3, 13)): blanket(s, q_, 36, k, bare=.04 if k == 13 else 0, hang=12, cell=34); icicles(s, (q_[0].x + 6, q_[0].y, q_[0].z - 9), (q_[1].x - 6, q_[1].y, q_[1].z - 9), 5 + k, longest=95, gap=.5, per=24)
    for q_, k in zip(V, (4, 14)): blanket(s, q_, 24, k, hang=8, cell=26)
    lampshade(m, (-T - 6, 0, D[3] + 62), 180, (.05, .10, .08), arm=62)
    s.at(); drifts(s, (-T, W0, X, W1), 70, 230, 91, clear=[(-T - 80, 0, 330), (470, W0 - 60, 150)], lee=(0, 1), z=4, floor=-13, step=26); s.at(); [place(n) for n in ('EngineShed_Shell', 'EngineShed_Snow', 'EngineShed_Lit')]
OPEN = 168 if 'open' in ' '.join(sys.argv) or 'inside' in ' '.join(sys.argv) else 0
def EXTRA():
    if 'lit' not in sys.argv: PLACED[:] = [p for p in PLACED if p['model'] != 'EngineShed_Lit']
GROUND = 0
LAMPS = [{'at': (-90, 0, 610), 'w': 40, 'size': 6}, {'at': (560, 0, H - 150), 'w': 130, 'size': 10, 'lit': True}, {'at': (1640, 0, H - 150), 'w': 130, 'size': 10, 'lit': True}]
SHOTS = {'side_door': ((300, -1000, 170), (480, -440, 180), 60, 1.8), 'front': ((-1700, -900, 190), (100, 40, 440), 64, 2.0), 'open': ((-1500, 420, 190), (100, -20, 420), 66, 1.7), 'side': ((-900, -2300, 220), (900, -350, 430), 66, 2.2), 'inside': ((60, -330, 230), (1700, 90, 330), 84, 1.6), 'back': ((4100, 1700, 260), (1700, 200, 430), 60, 2.4)}
TREES = [(3000, -900), (3100, 300), (2900, 1300)]; SIGHT = 60
def CLEARING(x, y): return x < 2800 or x < 4400 and y > 200
run(globals())
