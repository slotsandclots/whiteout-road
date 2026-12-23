"""The winch hut of the cable ferry (`s_ferry`): a tin shed on the bank, its shutter up, the winch inside, the cable going out over the river.
python winch_hut.py look front,near,side [full] [lit]"""
from bkit import *
NAME = 'winch_hut'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -170, 170, 300, 250; OUT = (-T, W0, L - T, W1); TIN, TRIM, YEL = (.40, .46, .44), (.44, .40, .34), (.42, .30, .04); CABLE = 74      # how high the cable leaves the hut, at y = -30
def build():
    m = Model('WinchHut_Shell'); s = Model('WinchHut_Snow'); w = Model('WinchHut_Winch'); W = W1 - W0; u = lambda y: y - W0
    front = Face((-T, W0), 90, W, H + 54, holes=[(u(-130), u(60), 0, 190), (u(92), u(148), 96, 170)], z0=-14); left = Face((L - T, W0), 180, L, H, holes=[(110, 200, 0, 204)], z0=-14); right = Face((-T, W1), 0, L, H, holes=[(100, 170, 100, 170)], z0=-14); back = Face((L - T, W1), 270, W, H, z0=-14)
    for F in (front, left, right, back): flatwall(F, m, 'Corrugate', TIN)
    for F, k in ((left, 1), (right, 0)): F.on(m); a = (0, F.W) if k == 0 else (F.W, 0); m.add([(a[0], 0, H), (a[1], 0, H), (a[0], 0, H + 54)], [[0, 1, 2]], 'Corrugate', TIN, shift=(0, 0))
    m.at(); m.box((-T - 30, W0 - 20, -40), (L - T + 10, W1 + 20, -4), 'Cast', (.8, .8, .76), 2); m.box((-T + 2, W0 + 2, -5), (L - T - 2, W1 - 2, -1), 'Pine', (.35, .3, .25), .5)
    for x in (-T + 6, 130, L - T - 8):      # the posts and rails one sees from inside
        for y in (W0 + 8, W1 - 8): m.box((x - 5, y - 5, -4), (x + 5, y + 5, H - 4), 'Pine', TRIM, .7, 1, along=2)
    [m.box((0, y - 3, z), (L - 20, y + 3, z + 9), 'Pine', TRIM, .5, 1, along=0) for y in (W0 + 4, W1 - 4) for z in (80, 170)]; [m.box((L - T - 7, W0 + 4, z), (L - T - 1, W1 - 4, z + 9), 'Pine', TRIM, .5, 1, along=1) for z in (80, 170)]
    frame(front.on(m), *front.holes[0], -T, 2, -9, 'Pine', TRIM, bottom=False); M = m.at((-T - 1, W0 + 34, 194), (0, 0, 90)).M.copy(); m.M = M @ Matrix.Rotation(math.radians(-104 + 180), 4, 'X'); [m.box((i * 21.4, 0, -1.2), (i * 21.4 + 20.8, 104, 1.2), 'Corrugate', (.42, .10, .07), .3) for i in range(9)]; m.box((0, 0, 1.2), (192, 8, 4), 'Pine', TRIM, .4); m.box((0, 92, 1.2), (192, 100, 4), 'Pine', TRIM, .4); m.M = M
    m.at(); [m.tube([(-T - 1, y, 118), (-T - 100, y, 214)], 1.6, 'Rust', IRON, 6) for y in (W0 + 40, W0 + 224)]
    window(front, m, front.holes[1], s, (2, 2), TRIM, seed=3, hung=False, casing=6); window(right, m, right.holes[0], s, (2, 2), TRIM, seed=4, hung=False, casing=6, broken=((1, 1),)); d = left.holes[0]; doorframe(left, m, d, TRIM, casing=7, mat='Pine'); door('WinchHut_Door', 90, 204, (.22, .26, .24), mat='Pine'); shut(left, 'WinchHut_Door', d, id='front_door')
    A = [(L + 16, W0 - 26, H - 4), (L + 16, W1 + 26, H - 4), (-T - 40, W1 + 26, H + 61), (-T - 40, W0 - 26, H + 61)]; m.add(A + [(p[0], p[1], p[2] + 6) for p in A], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4], [1, 2, 6, 5], [2, 3, 7, 6]], 'Corrugate', (.44, .38, .35), shift=(0, 0)); blanket(s, [(p[0], p[1], p[2] + 6) for p in A], 26, 5, open_top=False); icicles(s, (-T - 41, W0 - 22, H + 60), (-T - 41, W1 + 22, H + 60), 3, longest=40)
    # the winch: bed, drum with its turns of cable, spur wheels, brake lever, crank wheel, engine; the drum is its own model so that it can turn
    w.box((40, -120, -2), (190, 60, 12), 'Rust', IRON, 1.5); [w.extrude([(56, 10), (174, 10), (138, 86), (92, 86)], 1, y - 5, y + 5, 'Rust', YEL) for y in (-104, 44)]; w.tube([(115, -124, CABLE), (115, 74, CABLE)], 4.6, 'Steel', seg=14)
    def wheel(q, y, r, n, tint, z=0, x=0, th=6):
        N_ = 4 * n; P = [((r if i % 4 in (1, 2) else r - 5) * math.cos(2 * math.pi * i / N_), (r if i % 4 in (1, 2) else r - 5) * math.sin(2 * math.pi * i / N_)) for i in range(N_)]; q.extrude([(x + a, z + b) for a, b in P], 1, y - th / 2, y + th / 2, 'Rust', tint); q.at((x, y, z)); q.M = q.M @ Matrix.Rotation(math.pi / 2, 4, 'X'); q.lathe([[10, -8], [10, 8]], 'Rust', IRON, 16); q.at()
    d_ = Model('WinchHut_Drum'); d_.at(); d_.M = Matrix.Rotation(math.pi / 2, 4, 'X'); [d_.lathe([[.1, z - 2], [48, z - 2], [48, z + 2], [.1, z + 2]], 'Rust', YEL, 36) for z in (-56, 56)]; d_.lathe([[26, -54], [26, 54]], 'Rust', IRON, 30, cap=False); T_ = [(30.5 * math.cos(a), 30.5 * math.sin(a), -51 + a * 102 / (2 * math.pi * 26)) for a in np.linspace(0, 2 * math.pi * 26, 26 * 14)]; d_.tube(T_, 1.9, 'Steel', (.5, .42, .36), 5); d_.at(); wheel(d_, -66, 50, 30, (.36, .10, .05)); place('WinchHut_Drum', (115, -30, CABLE), 0, 'drum')
    wheel(w, -96, 17, 10, (.36, .10, .05), CABLE - 4, 180); w.tube([(180, -120, CABLE - 4), (180, 30, CABLE - 4)], 3, 'Steel', seg=10); w.box((206, -40, 0), (262, 56, 60), 'Rust', (.10, .20, .14), 4); [w.box((205, -30 + 12 * i, 14), (263, -24 + 12 * i, 50), 'Rust', (.08, .15, .11), .8) for i in range(7)]; w.tube(curve([(234, 40, 60), (234, 40, 150), (244, 40, 200), (L - 10, 40, 214)], 4), 4, 'Rust', IRON, 10)
    w.tube([(70, 66, 8), (58, 66, 118)], 2.2, 'Rust', IRON, 8); w.ball((57.6, 66, 121), 4.6, 'Plain', (.4, .03, .02), 12, 8); w.tube([(180 + 34 * math.cos(a), 36, CABLE - 4 + 34 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 29)[:-1]], 2, 'Rust', (.36, .10, .05), 8, closed=True); [w.tube([(180, 36, CABLE - 4), (180 + 34 * math.cos(a), 36, CABLE - 4 + 34 * math.sin(a))], 1.6, 'Rust', (.36, .10, .05), 6) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]
    # cable to a guide wheel on a post at the water; from there on it belongs to the ferry
    c = Model('WinchHut_Cable'); c.tube(curve([(115, -30, CABLE - 31), (-60, -30, 40), (-400, -30, 30)], 6), 1.9, 'Steel', (.45, .38, .33), 6); [c.box((-416 + q, -58, -70), (-404 + q, -46, 60), 'Bark', (.95, .9, .85), 1.5, along=2) and c.box((-416 + q, -14, -70), (-404 + q, -2, 60), 'Bark', (.95, .9, .85), 1.5, along=2) for q in (0,)]; c.tube([(-410, -60, 44), (-410, 0, 44)], 2.6, 'Steel', seg=10); c.at((-410, -30, 44)); c.M = c.M @ Matrix.Rotation(math.pi / 2, 4, 'X'); c.lathe([[5, -5], [17, -5], [17, -3], [13, 0], [17, 3], [17, 5], [5, 5]], 'Rust', IRON, 24); c.at(); c.box((-420, -70, 56), (-400, 10, 66), 'Pine', TRIM, 1, along=1); ridge(c.at((-410, 0, 66), (0, 0, 90)), -68, 8, -9, 9, 0, 9, 3); c.at(); place('WinchHut_Cable')
    lampshade(m, (-T, 120, 226), 180, (.05, .06, .055), arm=26); m.box((-T - 4, 74, 40), (-T, 164, 86), 'Clap', (.60, .57, .47), .8, 1, along=1); m.at((-T - 26, 128, -14)); m.box((-22, -30, 0), (22, 30, 40), 'Pine', (.42, .36, .29), 1); s.at((-T - 26, 128, 26), (0, 0, 90)); ridge(s, -29, 29, -21, 21, 0, 13, 4)
    drifts(s, OUT, 52, 160, 97, clear=[(-T - 60, -35, 190), (150, W0 - 50, 110)], lee=(0, 1), z=-14); s.at(); w.at(); [place(q) for q in ('WinchHut_Shell', 'WinchHut_Snow', 'WinchHut_Winch')]
GROUND = -14
def track(x, y): return 40 * ss(-420, -820, x)
LAMPS = [{'at': (-T - 34, 120, 206), 'w': 20, 'size': 3}, {'at': (90, 40, 215), 'w': 20, 'size': 4, 'lit': True}]
SHOTS = {'front': ((-720, -330, 125), (30, 0, 130), 54, 1.5), 'near': ((-260, -30, 135), (120, -20, 80), 66, 1.1), 'side': ((-420, 640, 130), (80, 60, 130), 56, 1.7)}
TREES = [(700, -500), (750, 100), (700, 600), (200, -750), (200, 750)]
run(globals())
