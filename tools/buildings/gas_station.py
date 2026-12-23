"""Gas station by the road: shop (room `gas_shop`), repair bay, canopy, pumps, and what a sign hangs on.
python gas_station.py look front,near,pumps,road,bay [full] [lit]"""
from bkit import *
NAME = 'gas_station'
GLOWS = {'WarmPane': ((1.0, .44, .13), .55), 'ColdPane': ((.62, .80, 1.0), .75), 'TubeCold': ((.78, .90, 1.0), 9.0), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, B1, L, H = -400 - T, 400 + T, 400 + T + 540, 900 + 2 * T, 330
OUT = (-T, W0, L - T, B1)
CREAM, RED, STEEL = (.70, .67, .56), (.36, .045, .035), (.40, .41, .42)
CX0, CX1, CY, CH = -1190, -560, 470, 440                     # the canopy over the pumps
def pump():
    """One old pump, its own zero in the middle of its foot, its dial towards -x and +x."""
    m = Model('Gas_Pump'); m.box((-24, -36, 0), (24, 36, 14), 'Rust', (.12, .12, .13), 1); m.box((-22, -34, 14), (22, 34, 96), 'Rust', (.62, .60, .55), 1.5); m.box((-21, -34.6, 98), (21, 34.6, 150), 'Rust', RED, 2)
    m.box((-24, -37, 150), (24, 37, 178), 'Rust', (.66, .64, .58), 2.5)
    for k in (-1, 1):
        x = k * 21; m.box((x - k * 1, -27, 106), (x + k * 1.6, 14, 143), 'Plain', (.02, .022, .022), .5); m.box((x, -24, 126), (x + k * 2.2, 11, 139), 'Plain', (.42, .42, .37), .3); m.box((x, -24, 110), (x + k * 2.2, 11, 122), 'Plain', (.42, .42, .37), .3)
        for z in (128.5, 112.5):
            for i in range(5): m.box((x + k * 2, -21 + i * 6.2, z), (x + k * 2.7, -16.6 + i * 6.2, z + 7.6), 'Plain', (.015, .015, .015), .2)
        m.box((k * 21, -30, 24), (k * 23, 30, 90), 'Rust', (.55, .53, .48), 1); [m.box((k * 22.6, -20, 30 + i * 5), (k * 23.6, 20, 32 + i * 5), 'Plain', DARK, .2) for i in range(5)]
        # the nozzle in its holder and the hose
        y = 30 * k; o = 36 * k; m.box((-7, o - 2, 100), (7, o + 6 * k, 128), 'Plain', DARK, 1); m.tube([(0, o + 6 * k, 108), (0, o + 9 * k, 122), (0, o + 7 * k, 134)], 2.4, 'Plain', DARK, 8); m.tube([(0, o + 7 * k, 134), (0, o + 3 * k, 141)], 1.3, 'Steel', seg=8)
        m.tube(curve([(0, o + 6 * k, 108), (4, o + 16 * k, 60), (10, o + 21 * k, 30), (15, o + 17 * k, 44), (15, o + 6 * k, 120), (12, o - 4 * k, 168)], 6), 1.7, 'Plain', DARK, 8)
    return m
def panels(F, m, tint, seed, z0=0, z1=None, w=122, h=110, mat='Rust', band=None):
    """Enamelled sheets with open joints. band: (z0, z1, tint)."""
    F.on(m); r = random.Random(seed); z1 = z1 or F.H; quads(F, m, z0, z1, -.8, -.8, 'Plain', DARK); us = np.linspace(0, F.W, max(2, round(F.W / w) + 1)); zs = [z0 + i * h for i in range(int((z1 - z0) / h) + 1)] + [z1]
    for a, b in zip(us, us[1:]):
        for c, e in zip(zs, zs[1:]):
            if e - c < 4: continue
            g = Face(F.o, F.yaw, F.W, F.H, holes=F.holes); k = tone(band[2] if band and band[0] <= c < band[1] else tint, r, .05); sh = (r.random(), r.random()); us_ = sorted({a + .5, b - .5, *[q for x in g.holes for q in x[:2] if a < q < b]}); zs_ = sorted({c + .5, e - .5, *[q for x in g.holes for q in x[2:4] if c < q < e]})
            for p, q in zip(us_, us_[1:]):
                for s, t in zip(zs_, zs_[1:]):
                    if any(x[0] < (p + q) / 2 < x[1] and x[2] < (s + t) / 2 < x[3] for x in g.holes): continue
                    m.add([(p, .4, s), (q, .4, s), (q, .4, t), (p, .4, t)], [[0, 1, 2, 3]], mat, k, shift=sh)
    for u0, u1, a, b in F.holes: m.add([(u0, .4, a), (u0, -T, a), (u0, -T, b), (u0, .4, b), (u1, .4, a), (u1, -T, a), (u1, -T, b), (u1, .4, b)], [[0, 1, 2, 3], [4, 5, 6, 7], [3, 2, 6, 7], [0, 1, 5, 4]], mat, tint, shift=(0, 0))
def shutter(m, F, h, tint, up=0, seed=1, dents=1.0):
    """A roller door: ribs, a bar at the bottom, dented. up: how far it stands open."""
    F.on(m); u0, u1, z0, z1 = h; n = int((z1 - z0 - up) / 2.6); sd = seed * 5.3
    def f(u, v): x = u0 + (u1 - u0) * u; z = z0 + up + (z1 - z0 - up) * v; return (x, -9 + .9 * math.sin(z * math.tau / 10.4) + dents * 3.2 * min(0, n3(x, z, sd, 70)) * ss(z0 + up, z0 + up + 30, z), z)
    m.sheet(f, 22, n, 'Rust', tint, size=(u1 - u0, z1 - z0)); m.box((u0 + 1, -12, z0 + up), (u1 - 1, -5, z0 + up + 9), 'Rust', tuple(.7 * c for c in tint), 1)
    for a, b in ((u0, u0 + 7), (u1 - 7, u1)): m.box((a, -14, z0), (b, .8, z1), 'Rust', STEEL, .6, 1)
    m.box((u0 - 4, -2, z1 - 3), (u1 + 4, 4, z1 + 18), 'Rust', STEEL, 1)
def tyre(m, r=31, w=20): m.lathe([[r * .62, -w / 2 + 2], [r * .66, -w / 2], [r * .93, -w / 2], [r, -w / 2 + 4], [r, w / 2 - 4], [r * .93, w / 2], [r * .66, w / 2], [r * .62, w / 2 - 2], [r * .70, w / 2 - 4], [r * .70, -w / 2 + 4], [r * .62, -w / 2 + 2]], 'Plain', (.022, .022, .024), 28, cap=False)
def build():
    m = Model('GasStation_Shell'); s = Model('GasStation_Snow'); dk, lt = Model('GasStation_Dark'), Model('GasStation_Lit'); c = Model('GasStation_Canopy'); cs = Model('GasStation_CanopySnow'); W = B1 - W0; u = lambda y: y - W0
    front = Face((-T, W0), 90, W, H + 48, holes=[(u(-50), u(50), 0, 212), (u(-350), u(-90), 70, 235), (u(90), u(350), 70, 235), (u(524), u(844), 0, 300), (u(872), u(924), 150, 210)])
    left = Face((L - T, W0), 180, L, H + 48, holes=[(150, 250, 0, 208)]); right = Face((-T, B1), 0, L, H + 48, holes=[(200, 330, 130, 220), (520, 650, 130, 220)]); back = Face((L - T, B1), 270, W, H + 48)
    panels(front, m, CREAM, 3, 0, H - 40, h=97, band=(0, 60, RED)); quads(front, m, H - 40, H + 48, .4, .4, 'Rust', CREAM)
    for F in (left, right, back): flatwall(F, m, 'Bricks', (1.5, 1.45, 1.35))
    flatroof(m, -T + .5, L - T - .5, W0 + .5, B1 - .5, H, 48, mat='Bricks', tint=(1.5, 1.45, 1.35)); m.at()
    # the long board over the front for a name, and its lamps
    m.box((-T - 16, W0 + 4, H - 38), (-T - 1, W1 + 20, H + 40), 'Rust', RED, 1.5); m.box((-T - 18, W0 + 20, H - 28), (-T - 15, W1 + 4, H + 30), 'Rust', (.72, .70, .62), 1)
    for y in (-260, 0, 260): lampshade(m, (-T - 14, y, H + 40), 180, (.06, .06, .065), arm=44)
    m.at(); m.box((-T - 150, W0 - 20, -22), (-T, W1 + 60, 0), 'Cast', (.9, .9, .9), 2.5); m.box((-T - 240, W1 + 62, -14), (-T + 2, B1 + 10, -3), 'Cast', (.75, .75, .75), 2)
    for h, k in ((front.holes[1], 1), (front.holes[2], 2)): shopwindow(front, m, h, 1, transom=200); behind(front, dk, lt, h, 'ColdPane', curtain=None, blind=None)
    behind(front, dk, lt, front.holes[0], 'ColdPane', curtain=None); front.on(m); frame(m, *front.holes[0], -T, 1.5, 3, 'Rust', (.30, .31, .32), bottom=False)
    front.on(lt)      # shelves and stock as shapes against the light
    r = random.Random(8)
    for h in front.holes[1:3]:
        for z in (92, 122):
            x = h[0] + 8
            while x < h[1] - 14:
                w, q = r.uniform(5, 13), r.uniform(9, 24)
                if r.random() < .8: lt.box((x, -T - 9, z), (x + w, -T - 4, z + q), 'Plain', (.02, .018, .02), .5, 1)
                x += w + r.uniform(1, 7)
            lt.box((h[0], -T - 9, z - 3), (h[1], -T - 3, z), 'Plain', (.03, .03, .03), 0)
    door('GasStation_Door', 100, 212, (.30, .31, .32), light=32, mat='Rust', metal=True); shut(front, 'GasStation_Door', front.holes[0], id='front_door')
    shutter(m, front, front.holes[3], (.50, .53, .54), 0, 3); front.on(m); window(front, m, front.holes[4], s, (1, 2), (.42, .42, .40), casing=6, seed=4, broken=((0, 1),)); behind(front, dk, lt, front.holes[4], curtain=None)
    for i, h in enumerate(right.holes): shopwindow(right, m, h, 2, transom=175); behind(right, dk, lt, h, curtain=None)
    left.on(m); d = left.holes[0]; doorframe(left, m, d, (.3, .3, .3), casing=5, mat='Rust'); m.box((d[0] + 3, -8, 2), (d[1] - 3, -4, d[3] - 3), 'Rust', (.22, .27, .26), .5); m.box((d[0] + 12, -4, 96), (d[0] + 15, 1, 112), 'Steel', bevel=.5)
    lampshade(m, (150 + 0 * L, W0, 250), 270, (.06, .06, .065)); meter(left, m, 640)
    # against the front: ice chest, gas bottles behind mesh, bin, tyres, telephone
    m.at((-T - 40, -300, 0)); m.box((-36, -80, 6), (36, 80, 40), 'Rust', (.66, .68, .70), 2); m.box((-34, -78, 40), (34, 78, 172), 'Rust', (.66, .68, .70), 3); [m.box((-37.5, y0, 50), (-34, y0 + 72, 160), 'Rust', (.72, .74, .76), 1.5) for y0 in (-75, 3)]; [m.box((-41, y0, 92), (-37, y0 + 3, 122), 'Steel', bevel=.6) for y0 in (-9, 7)]; s.at((-T - 76, -300, 172)); s.at(); s.at((-T - 40, -300, 172), (0, 0, 90)); ridge(s, -78, 78, -34, 34, 0, 13, 4)
    m.at((-T - 45, 250, 0)); [m.box((a, b, 4), (a + 4, b + 4, 178), 'Rust', STEEL, .4, 1) for a in (-32, 28) for b in (-85, 81)]; [m.box((-32, -85, z), (32, 85, z + 3), 'Rust', STEEL, .4, 1) for z in (8, 92, 175)]
    for y0 in range(-81, 84, 9): m.tube([(-31, y0, 8), (-31, y0, 176)], .45, 'Steel', seg=4)
    for z in range(16, 176, 9): m.tube([(-31, -83, z), (-31, 83, z)], .45, 'Steel', seg=4)
    for z in (11, 95):
        for i, y0 in enumerate((-60, -21, 19, 58)):
            if (z, i) in ((95, 2), (95, 3), (11, 1)): continue
            o = m.M.copy(); m.M = o @ Matrix.Translation((0, y0, z)); m.lathe([[12, 0], [15.4, 3], [16, 8], [16, 34], [13, 41], [5, 44], [5, 44], [3, 45], [3, 52]], 'Rust', (.62, .62, .60), 20); m.lathe([[10, 43], [10, 54], [9.2, 54], [9.2, 43]], 'Rust', (.62, .62, .60), 16, cap=False); m.M = o
    s.at((-T - 45, 250, 178), (0, 0, 90)); ridge(s, -84, 84, -32, 32, 0, 11, 6)
    r = random.Random(2)
    for y0, n in ((462, 5), (890, 3)):
        for i in range(n): m.at((-T - 40 + r.uniform(-3, 3), y0 + r.uniform(-3, 3), 8 + i * 19.5), (r.uniform(-2, 2), r.uniform(-2, 2), 0)); tyre(m)
        s.at((-T - 40, y0, 0)); s.lathe([[31, n * 19.5 - 3], [29, n * 19.5 + 4], [18, n * 19.5 + 9], [.1, n * 19.5 + 10]], 'Drift', seg=20); s.at()
    m.at((-T - 60, 960 + 40, -4), (12, 74, 0)); tyre(m)
    m.at((-T, 398, 0)); m.box((-24, -22, 118), (-1, 22, 214), 'Rust', (.12, .16, .24), 2); m.box((-23, -18, 124), (-8, 18, 206), 'Plain', (.05, .05, .055), 1); m.box((-14, -13, 138), (-7, 13, 186), 'Steel', bevel=1); m.tube([(-17, -9, 150), (-19, -9, 162), (-17, -9, 174)], 2.5, 'Plain', DARK, 8); m.tube(curve([(-15, -9, 150), (-16, -4, 116), (-14, 6, 108), (-12, 5, 140)], 5), .7, 'Steel', seg=6)
    m.at(); [pipe(m, [(L - T + 14, y, 0), (L - T + 14, y, 420), (L - T + 20, y, 428)], 3) for y in (-200, -180, -160)]; [m.box((x, y, H + 2), (x + 110, y + 90, H + 82), 'Rust', ZINC, 1.5) for x, y in ((420, -130), (560, 610))]
    # snow on the parapet, the kerb, the name board
    s.at((-T + 7, 0, H + 53), (0, 0, 90)); ridge(s, W0 - 2, B1 + 2, -12, 14, 0, 15, 11); s.at((0, W0 + 8, H + 53)); ridge(s, -T, L - T, -13, 13, 0, 14, 12); s.at((0, B1 - 8, H + 53)); ridge(s, -T, L - T, -13, 13, 0, 17, 13)
    icicles(s, (-T - 18, W0 + 6, H - 37), (-T - 18, W1 + 18, H - 37), 4, longest=34); icicles(s, (-T - 5, 512, 297), (-T - 5, 860, 297), 9, longest=22)
    drifts(s, (-T, W0, L - T, B1), 62, 230, 5, clear=[(-T - 80, 0, 260), (-T - 60, 300, 120), (-T - 130, 690, 150), (150, W0 - 40, 60)], lee=(0, 1))
    # canopy
    c.at(); c.box((CX0, -CY, CH), (CX1, CY, CH + 9), 'Rust', (.66, .66, .62), .5); r = random.Random(4)
    for y in range(-CY + 20, CY, 40): c.box((CX0 + 6, y, CH - 1.4), (CX1 - 6, y + 38, CH + .3), 'Rust', tone((.62, .62, .58), r, .06), .3, 1)
    for a, b in (((CX0, -CY - 3, CH - 12), (CX0 + 4, CY + 3, CH + 66)), ((CX1 - 4, -CY - 3, CH - 12), (CX1, CY + 3, CH + 66)), ((CX0, -CY - 4, CH - 12), (CX1, -CY, CH + 66)), ((CX0, CY, CH - 12), (CX1, CY + 4, CH + 66))): c.box(a, b, 'Rust', (.72, .70, .62), 1)
    for a, b in (((CX0 - 1.5, -CY - 5, CH + 8), (CX0 + 2, CY + 5, CH + 30)), ((CX1 - 2, -CY - 5, CH + 8), (CX1 + 1.5, CY + 5, CH + 30)), ((CX0, -CY - 5.5, CH + 8), (CX1, -CY - 2, CH + 30)), ((CX0, CY + 2, CH + 8), (CX1, CY + 5.5, CH + 30))): c.box(a, b, 'Rust', RED, .5)
    mid = (CX0 + CX1) / 2
    for y in (-330, 330): c.box((mid - 13, y - 13, -10), (mid + 13, y + 13, CH), 'Rust', (.60, .60, .56), 2, along=2); c.box((mid - 17, y - 17, -8), (mid + 17, y + 17, 90), 'Rust', (.55, .40, .06), 2)
    c.box((mid - 62, -400, -14), (mid + 62, 400, 6), 'Cast', (.9, .9, .88), 4)
    for x in (mid - 160, mid + 160):
        for i, y in enumerate((-250, 0, 250)): c.box((x - 16, y - 70, CH - 9), (x + 16, y + 70, CH - 1), 'Rust', STEEL, 1); [lt.at() or lt.box((x + q - 2, y - 64, CH - 11), (x + q + 2, y + 64, CH - 9), 'TubeCold', bevel=.8) for q in (-7, 7) if (x > mid and i != 1)]
    for y in (-400, 400): c.tube([(mid - 50, y, 4), (mid - 50, y, 82), (mid + 50, y, 82), (mid + 50, y, 4)], 5, 'Rust', (.55, .40, .06), 10)
    pump(); [place('Gas_Pump', (mid, y, 6), 0, 'pump%d' % (i + 1)) for i, y in enumerate((-225, -80, 80, 225))]
    c.at((mid, 0, 6)); c.box((-22, -16, 0), (22, 16, 78), 'Rust', (.14, .16, .15), 3); c.box((-19, -13, 60), (-23, 13, 72), 'Plain', (.01, .01, .01), .5); c.at()
    cs.at((0, 0, 0)); snowsheet(cs, lambda a, b: (lambda x, y: (x, y, CH + 64 + (26 + 9 * n3(x, y, 3, 160) + 3 * n3(x, y, 4, 40)) * math.sqrt(max(0, 1 - (1 - min(1, min(x - CX0 + 5, CX1 + 5 - x, y + CY + 8, CY + 8 - y) / 24)) ** 2)) - 1))(CX0 - 5 + (CX1 - CX0 + 10) * a, -CY - 8 + (2 * CY + 16) * b), 54, 78)
    for x in (CX0 + 1, CX1 - 1): icicles(cs, (x, -CY, CH - 12), (x, CY, CH - 12), int(x) % 7, longest=46)
    icicles(cs, (CX0, -CY - 2, CH - 12), (CX1, -CY - 2, CH - 12), 2, longest=40)
    for y in (-225, -80, 80, 225): cs.at((mid, y, 184), (0, 0, 90)); ridge(cs, -36, 36, -23, 23, 0, 7 + y % 5, y); cs.at()
    drifts(cs, (mid - 62, -400, mid + 62, 400), 13, 90, 8, clear=[(mid, y, 60) for y in (-150, 150)])
    # the tall post for a price board: an empty frame, 260 x 190
    q = Model('GasStation_Post'); [q.box((-9, y - 9, -40), (9, y + 9, 760), 'Rust', STEEL, 1.5, along=2) for y in (-95, 95)]; frame(q, -130, 130, 520, 760, -13, 13, 8, 'Rust', (.62, .10, .07)) if 0 else None
    for z in (512, 752): q.box((-14, -138, z), (14, 138, z + 9), 'Rust', RED, 1)
    for y in (-138, 129): q.box((-14, y, 512), (14, y + 9, 761), 'Rust', RED, 1)
    q.box((-9, -130, 520), (9, 130, 753), 'Rust', (.70, .68, .60), .5); drifts(q, (-9, -104, 9, 104), 34, 90, 3)
    s.at(); [place(n) for n in ('GasStation_Shell', 'GasStation_Snow', 'GasStation_Dark', 'GasStation_Lit', 'GasStation_Canopy', 'GasStation_CanopySnow')]; place('GasStation_Post', (-1300, -800, 0), 0)
mid_ = (CX0 + CX1) / 2
LAMPS = [{'at': (mid_ + 160, y, CH - 24), 'w': 48, 'color': (.70, .86, 1), 'size': 40, 'lit': True} for y in (-250, 250)] + [{'at': (-T - 58, y, H + 26), 'w': 9, 'size': 4, 'lit': True} for y in (-260, 260)] + [{'at': (-T - 40, y, 150), 'w': 14, 'color': (.66, .82, 1), 'size': 60, 'lit': True} for y in (-220, 220)] + [{'at': (150, W0 - 30, 236), 'w': 12, 'size': 4}]
SHOTS = {'front': ((-1950, -260, 175), (0, 150, 270), 60, 1.2), 'near': ((-420, -330, 160), (0, 40, 165), 72, 1.0), 'pumps': ((-1330, -420, 165), (-560, 150, 190), 66, .9), 'road': ((-2050, -1050, 180), (-300, 80, 300), 52, 1.2), 'bay': ((-560, 330, 165), (0, 760, 170), 66, 1.2)}
TREES = [(400, -900), (800, -700), (1200, 200), (1150, 700), (500, 1300), (900, 1200)]
def track(x, y): return (6 + 2.5 * n3(x, y, 9, 60)) * sum(math.exp(-((x - k + 26 * math.sin(y / 420)) / 15) ** 4) for k in (-1140, -985, -770, -610)) * ss(-2100, -1500, -abs(y) - 0)
run(globals())
