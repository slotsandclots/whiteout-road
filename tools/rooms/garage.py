"""Orla Finch's repair garage. x 0 (the two roller doors) to 1000, y -450 to 450, z up; centimetres. The left door (y < 0) is up a good two
metres, the right one is shut and locked from the inside. python garage.py look cam0,near_bench
What happened: something came in with the tow for the fourth time. The car is still up on the lift, it drips. The floor under it is wet round a
dry patch of its size, its tracks run in from a door that is locked, and one line of muddy boots goes from the lift into the office."""
from stopkit import *
import garage_signs
from garage_signs import SPOT, TOOLS
NAME, EVENTS, OUT = 'garage', ['p_garage_*'], (-14, -464, 1014, 464)
GLOWS = {'GarageBulb': ((1.0, .80, .55), 10.0), 'GarageLamp': ((1.0, .62, .30), 30.0)}
L, W, H = 1000, 450, 420
DARK, IRON, STEEL, CREAM, GREEN = (.022, .022, .024), (.05, .05, .052), (.55, .56, .57), (.50, .47, .39), (.13, .18, .155)
RED, BLUE, YELL, WHITE, RUB = (.26, .022, .016), (.05, .10, .20), (.52, .34, .03), (.80, .79, .74), (.032, .032, .034)
OX, OY = 720, -150      # the office: its front wall and its side wall
LIFT = (560, 245); POSTS = (104, 386)

def prints(atlas, SPOT):
    """The five ways to put a picture of an atlas somewhere; hardware.py uses them for its own."""
    def C(m, corners, key, uv=None): u0, v0, u1, v1 = SPOT[key]; m.card(corners, atlas, (u0, v0, u1, v1) if uv is None else uv)
    def onx(m, x, y, z, w, h, key, s=-1, tilt=0):
        """A picture on a wall across x, its middle at y, z. s: -1 it is read looking towards +x, 1 towards -x."""
        c, q = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); C(m, [(x, y - s * (a * c - b * q), z + a * q + b * c) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], key)
    def ony(m, y, x, z, w, h, key, s=1, tilt=0):
        """On a wall across y. s: 1 for the wall at -y (read looking towards -y), -1 for the wall at +y."""
        c, q = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); C(m, [(x + s * (a * c - b * q), y, z + a * q + b * c) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], key)
    def flat_(m, x, y, z, w, h, key, yaw=0, flip=False):
        """On the floor or a table; the top of the picture points along yaw."""
        a = math.radians(yaw); f, r = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); u0, v0, u1, v1 = SPOT[key]; C(m, [(x + r[0] * p + f[0] * q, y + r[1] * p + f[1] * q, z) for p, q in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], key, (u1, v0, u0, v1) if flip else None)
    def wrap(m, r, z0, z1, key, turn=1.6, at=0, n=10):
        """A label round a tin or drum, its middle at angle `at`."""
        u0, v0, u1, v1 = SPOT[key]; V = [(r * math.cos(at + (i / n - .5) * turn), r * math.sin(at + (i / n - .5) * turn), z) for i in range(n + 1) for z in (z0, z1)]; U = lambda i: u1 - (u1 - u0) * i / n
        m.add(V, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], atlas, uv=[[(U(i), v0), (U(i + 1), v0), (U(i + 1), v1), (U(i), v1)] for i in range(n)], smooth=True)
    return C, onx, ony, flat_, wrap
C, onx, ony, flat_, wrap = prints('Garage', SPOT)

# ---------------------------------------------------------------- the building
def blocks(m, axis, at, lo, hi, top=H, holes=(), seed=1):
    """The painted blocks of a wall one by one, a hair in front of it: each takes its face from another block of the picture and has its own
    tone, some have lost their paint, all are black with splash and oil at the floor and streaked below the roof."""
    r = random.Random(seed); h, w = 180 / 14, 45; ph = [r.uniform(0, 6.3) for _ in range(6)]; V, F, U, T = [], [], [], []
    wave = lambda y: .5 + .22 * math.sin(y * .021 + ph[0]) + .17 * math.sin(y * .053 + ph[1]) + .11 * math.sin(y * .137 + ph[2])
    def dirt(y, z):
        low = math.exp(-z / (30 + 34 * wave(y))); run = max(0, wave(y * 2.3 + 90) - .42) * 1.5 * math.exp(-(top - z) / 95); d = min(.88, .80 * low + run + .16 * wave(y + 1.7 * z) + .10 * wave(3 * z - y)); return 1 - d, 1 - 1.07 * d, 1 - min(.97, 1.16 * d)
    for k in range(int(top // h) + 1):
        for i in range(int(lo // w) - 1, int(hi // w) + 2):
            y0 = i * w + (0 if k % 2 else w / 2); tone = r.uniform(.74, 1.12) * (.72 if r.random() < .07 else 1); bare = r.random() < .035 + .05 * (k < 4); du, dv = r.randrange(4) / 4, 2 * r.randrange(7) / 14; hue = r.uniform(-.03, .03)
            for z0, z1, c in ((k * h, min(132, k * h + h), GREEN), (max(132, k * h), min(141, k * h + h), RED), (max(141, k * h), min(top, k * h + h), CREAM)):
                a, b = max(lo, y0), min(hi, y0 + w)
                if z1 - z0 < .1 or b - a < .5: continue
                P = [(a, b, z0, z1)]
                for q0, q1, e0, e1 in holes: P = [t for a, b, z0, z1 in P for t in (((a, b, z0, z1),) if b <= q0 or a >= q1 or z1 <= e0 or z0 >= e1 else ((a, min(b, q0), z0, z1), (max(a, q1), b, z0, z1), (max(a, q0), min(b, q1), max(z0, e1), z1), (max(a, q0), min(b, q1), z0, min(z1, e0)))) if t[1] - t[0] > .3 and t[3] - t[2] > .1]
                for a, b, z0, z1 in P:
                    n = len(V); Q = [(a, z0), (b, z0), (b, z1), (a, z1)]; V += [(at, y, z) if axis == 0 else (y, at, z) for y, z in Q]; F.append([n, n + 1, n + 2, n + 3]); U.append([(y / 180 + du, z / 180 + dv) for y, z in Q]); base = (.27, .25, .215) if bare else tuple(tone * q * (1 + hue * (1 - o)) for o, q in enumerate(c)); T.append([tuple(q * g for q, g in zip(base, dirt(y, z))) for y, z in Q])
    for f, t in zip(m.add(V, F, 'Brick', uv=U), T):
        for l, c in zip(f.loops, t): l[m.col] = (*c, 1)
def shell():
    m = Model('Garage_Shell'); band = [(0, 132, 'Brick', GREEN), (132, 141, 'Brick', RED), (141, 999, 'Brick', CREAM)]; k = dict(scale=1.8)
    m.sheet(lambda u, v: (-14 + u * (L + 14), -W + v * 2 * W, 0), 20, 18, 'Concrete', (.80, .78, .74), size=(L + 14, 2 * W), smooth=False, shift=(0, 0))
    wall(m, 0, -14, 0, -W, W, H, [(-400, -90, 0, 330), (90, 400, 0, 330), (-46, 46, 0, 210)], 'Brick', bands=band, **k); wall(m, 0, L, L + 14, -W, W, H, [], 'Brick', bands=band, **k)
    for a, b in ((-W - 14, -W), (W, W + 14)): wall(m, 1, a, b, 0, L, H, [], 'Brick', bands=band, **k)
    for x in (330, 660):        # piers that carry the trusses
        for s in (-1, 1):
            if not (s < 0 and x > OX): m.box((x - 22, s * W, 0), (x + 22, s * (W - 13), 344), 'Brick', CREAM, bevel=.8, **k); m.box((x - 22.6, s * W, 0), (x + 22.6, s * (W - 13.6), 132), 'Brick', GREEN, bevel=.8, **k)
    blocks(m, 0, .2, -W, W, H, [(-400, -90, 0, 330), (90, 400, 0, 330), (-46, 46, 0, 210)], 1); blocks(m, 0, L - .2, -W, W, seed=2); blocks(m, 1, -W + .2, 0, L, seed=3); blocks(m, 1, W - .2, 0, L, seed=4)
    for x in (330, 660):
        for s in (-1, 1): blocks(m, 1, s * (W - 14), x - 22, x + 22, 343, seed=5 + s + x); [blocks(m, 0, x + e * 22.9, min(s * W, s * (W - 14)), max(s * W, s * (W - 14)), 343, seed=x + e) for e in (-1, 1)]
    for y0, y1 in ((-400, -90), (90, 400)):     # steel edges of the two openings, bent where somebody backed into them
        for y, s in ((y0, 1), (y1, -1)): m.box((-15, y, 0), (.8, y + s * .9, 330), 'Enamel', YELL, bevel=.3); m.box((0, y - s * 9, 0), (.9, y, 200), 'Enamel', YELL, bevel=.3); m.box((.5, y - s * 5, 0), (6, y + s * 4, 338), 'Steel', (.34, .34, .35), bevel=.4)
        m.box((-15, y0, 329), (.8, y1, 331.2), 'Steel', (.4, .4, .4), .3)
        m.box((1, y0 - 14, 334), (40, y1 + 14, 374), 'Enamel', (.34, .37, .36), bevel=1.6); [m.box((0, y, 326), (42, y + 2.4, 378), 'Steel', (.4, .4, .4), .5) for y in (y0 - 16, y1 + 14)]
    m.box((-2, -402, .1), (4, -88, .7), 'Steel', (.4, .4, .4), .2); m.box((-2, 88, .1), (4, 402, .7), 'Steel', (.4, .4, .4), .2)
    # the pit drain between the bays, with its grating
    m.box((150, -12, -.3), (790, 12, .35), 'Plain', DARK, 0); [m.box((150, y, .2), (790, y + 1.4, .9), 'Steel', (.34, .33, .31), .2) for y in (-12, 10.6)]
    for i in range(80): m.box((152 + 8 * i, -11, .25), (155 + 8 * i, 11, .8), 'Steel', (.30, .29, .27), 0)
    for y0, y1 in ((-W, -400), (-90, -52), (52, 90), (400, W)): m.box((0, y0, 0), (1.2, y1, 11), 'Plain', DARK, .3)
    return m

def roof():
    """Corrugated deck on five steel trusses, dead tube lamps, a heater that has not run since the power went."""
    m = Model('Garage_Roof'); n = 60; pr = [(-W + 2 * W * (i + q) / n, H - 1 + 3.6 * p) for i in range(n) for q, p in ((0, 0), (.42, 0), (.5, 1), (.92, 1))] + [(W, H - 1)]; m.extrude(pr, 0, -14, L + 14, 'Steel', (.40, .41, .42), closed=False)
    P = 'Enamel', (.24, .27, .27)
    for x in (165, 330, 495, 660, 860):
        for z, t in ((346, 5), (412, 5)): m.box((x - 5, -W, z), (x - .6, W, z + t), *P, bevel=.3); m.box((x + .6, -W, z), (x + 5, W, z + t), *P, bevel=.3)
        k = 12; ys = [-W + 2 * W * i / k for i in range(k + 1)]
        for i in range(k): m.tube([(x, ys[i] + 3, 349 if i % 2 else 415), (x, ys[i + 1] - 3, 415 if i % 2 else 349)], 1.5, *P, seg=5); m.box((x - .5, ys[i + 1] - 11, 346) if not i % 2 else (x - .5, ys[i + 1] - 11, 404), (x + .5, ys[i + 1] + 11, 360) if not i % 2 else (x + .5, ys[i + 1] + 11, 417), *P, bevel=.2)
    for y in (-300, -150, 0, 150, 300): m.box((-14, y - 3, 416.6), (L, y + 3, 419.5), *P, bevel=.3)
    for x, y, t in ((240, -245, 0), (450, -245, 3), (250, 245, 0), (800, 40, 0)):     # tube lamps on chains, dead
        z = 338; m.at((x, y, z), (0, 0, 90)); m.extrude([(-13, 0), (-6, 6), (6, 6), (13, 0), (12, 0), (5.4, 5), (-5.4, 5), (-12, 0)], 0, -62, 62, 'Enamel', (.60, .62, .58))
        [m.tube([(-60, s * 6, 1.2 - (t if s > 0 else 0)), (60, s * 6, 1.2)], 1.9, 'Plain', (.50, .52, .50), seg=8) for s in (-1, 1)]; [m.box((e - 1, -9, 0), (e + 1, 9, 4), 'Plain', WHITE, .3) for e in (-61, 61)]; [m.tube([(e, 0, 6), (e + 4, 0, 75)], .25, 'Steel', seg=4) for e in (-50, 50)]
    m.at(); m.box((78, 405, 300), (146, 448, 345), 'Enamel', (.50, .48, .40), 1.5); [m.box((82, 403, 305 + 5 * i), (142, 406, 307.6 + 5 * i), 'Enamel', (.42, .40, .34), .3) for i in range(8)]; m.tube([(112, 430, 345), (112, 430, 418)], 7, 'Steel', (.5, .5, .5), seg=14); [m.tube([(x, 415, 344), (x, 415, 418)], .7, 'Steel', seg=5) for x in (84, 140)]
    pts = [(12, -60, 250), (12, -60, 340), (14, -60, 409), (900, -60, 409), (980, -60, 402), (996, -60, 390), (996, -60, 232)]; m.tube(pts, 1.1, 'Steel', (.5, .5, .5), seg=6); [m.tube([(x, -60, 409), (x, y, 409), (x, y, 412)], .9, 'Steel', (.5, .5, .5), seg=5) for x, y in ((240, -245), (450, -245), (250, 245))]
    return m

def slats(m, z0, z1, x=4.2, y0=-153, y1=153):
    n = int(round((z1 - z0) / 9)); h = (z1 - z0) / n; pr = [(x + q, z0 + (i + t) * h) for i in range(n) for t, q in ((0, 0), (.08, 1.7), (.45, 2.6), (.82, 1.7), (.92, 0))] + [(x, z1)]; m.extrude(pr, 1, y0, y1, 'Enamel', (.50, .53, .52), closed=False, smooth=False)
def doors():
    m = Model('Garage_RollerUp'); slats(m, 233, 340); m.box((3, -153, 227), (7.6, 153, 234), 'Steel', (.45, .45, .45), .8); m.box((4, -152, 223.5), (6.6, 152, 227.2), 'Plain', RUB, .8); [m.tube([(7, y, 229), (11, y, 229), (11, y + 12, 229), (7, y + 12, 229)], .6, 'Steel', seg=6) for y in (-70, 58)]
    rr = random.Random(6)
    for i in range(30): y = -150 + 10.2 * i + rr.uniform(-3, 3); l = rr.uniform(2, 13) * (1 + (i % 7 == 0)); m.tube([(5.2, y, 224), (5.2, y + .3, 224 - l * .6), (5.4, y + .2, 224 - l)], [.8, .45, .06], 'Glass', seg=6)
    m.tube([(9, 160, 352), (9, 160, 120), (9, 161, 112), (12, 162, 112), (13, 162, 120), (13, 162, 352)], .45, 'Steel', (.4, .4, .4), seg=4)       # the hand chain
    m = Model('Garage_RollerShut'); slats(m, 6, 141); slats(m, 177, 338); m.box((3, -153, 0), (7.6, 153, 7), 'Steel', (.45, .45, .45), .8)
    for z in (139, 175): m.box((2.4, -153, z), (8.6, 153, z + 4), 'Enamel', (.42, .45, .44), .6)
    for i in range(5): y = -153 + 306 * i / 4; m.box((2.6, max(-153, y - 5), 142), (8.2, min(153, y + 5), 176), 'Enamel', (.42, .45, .44), .5)
    for i in range(4): y = -114.7 + 76.5 * i; m.box((4.6, y - 34, 142), (5, y + 34, 176), 'Glass', bevel=0); m.card([(5.8, y + 34, 142), (5.8, y - 34, 142), (5.8, y - 34, 176), (5.8, y + 34, 176)], 'Frost')
    m.tube([(9, -160, 352), (9, -160, 120), (9, -161, 112), (12, -162, 112), (13, -162, 120), (13, -162, 352)], .45, 'Steel', (.4, .4, .4), seg=4)
    for s in (-1, 1): m.box((7.4, s * 118, 60), (9, s * 153, 65), 'Steel', (.5, .5, .5), .4); m.tube([(9.6, s * 122, 62.5), (9.6, s * 159, 62.5)], 1, 'Steel', (.7, .7, .7), seg=8); m.at((12, s * 128, 55)); m.box((-1.4, -3, -4), (1.4, 3, 2), 'Steel', (.75, .58, .28), .6); m.tube([(0, -2, 2), (0, -2, 5.6), (0, 0, 7.4), (0, 2, 5.6), (0, 2, 2)], .5, 'Steel', seg=6); m.at()
    m = Model('Garage_SideDoor')        # between the two: steel, hinge at y -45, shut
    m.box((-6, -44, 1), (-1.4, 44, 206), 'Enamel', (.24, .30, .29), .5); m.box((-1.7, -24, 122), (-.9, 24, 182), 'Steel', (.3, .33, .32), .4); m.box((-1.4, -20, 126), (-.5, 20, 178), 'Plain', (.03, .045, .07), 0); m.card([(-.3, 20, 126), (-.3, -20, 126), (-.3, -20, 178), (-.3, 20, 178)], 'Frost')
    for y0, y1, z0, z1 in ((-51, -44, 0, 213), (44, 51, 0, 213), (-51, 51, 206, 213)): m.box((-13, y0, z0), (2, y1, z1), 'Enamel', (.20, .24, .23), .6)
    [m.tube([(.6, -44.6, z), (.6, -44.6, z + 11)], .9, 'Steel', (.5, .5, .5), seg=8) for z in (24, 100, 180)]; m.box((-1.8, 32, 92), (-.6, 40, 110), 'Steel', (.5, .5, .5), .4); m.tube([(-1, 36, 103), (4.2, 36, 103), (4.8, 34, 103), (4.8, 23, 103)], .9, 'Steel', (.8, .8, .8), seg=8); m.box((-1.4, -40, 4), (-.7, 40, 26), 'Steel', (.4, .4, .4), .2)
    m.box((.2, -20, 220), (6, 20, 238), 'Plain', DARK, .8); onx(m, 6.2, 0, 229, 36, 15.4, 'exit', 1)

def floor():
    """What lies on the floor and has no thickness worth the name: lines, oil, the melted ring, tyre tracks, boots."""
    m = Model('Garage_Marks'); z = .16
    for y in (-395, -95, 95, 395): [C(m, [(103 + 165 * i, y + 2.8, z), (268 + 165 * i, y + 2.8, z), (268 + 165 * i, y - 2.8, z), (103 + 165 * i, y - 2.8, z)], 'line') for i in range(4)]
    for k, x, y, s, a in (('stain1', 330, -280, 120, 20), ('stain2', 470, -140, 150, 100), ('stain2', 850, 30, 130, 0), ('stain1', 860, 330, 150, 70), ('stain2', 250, 330, 120, 200), ('stain1', 640, 20, 70, 140)): flat_(m, x, y, z + .10, s, s, k, a)
    C(m, [(305, 245 + 104, z + .22), (795, 245 + 104, z + .22), (795, 245 - 104, z + .22), (305, 245 - 104, z + .22)], 'melt')
    for y in (170, 316):      # in from the shut door
        for i in range(2): C(m, [(8 + 165 * i, y + 10 + 2 * i, z + .34), (173 + 165 * i, y + 12 + 2 * i, z + .34), (173 + 165 * i, y - 8 + 2 * i, z + .34), (8 + 165 * i, y - 10 + 2 * i, z + .34)], 'track')
    P = curve([(455, 235), (450, 120), (492, 20), (570, -84), (650, -168), (709, -205)], 10); d = [0]; [d.append(d[-1] + math.dist(P[i], P[i - 1])) for i in range(1, len(P))]; n = int(d[-1] // 33); rr = random.Random(3)
    for i in range(n + 1):
        t = min(d[-1] - .1, i * 33 + 6); j = next(q for q in range(1, len(d)) if d[q] >= t); f = (t - d[j - 1]) / (d[j] - d[j - 1]); x, y = (P[j - 1][a] + (P[j][a] - P[j - 1][a]) * f for a in (0, 1)); a = math.degrees(math.atan2(P[j][1] - P[j - 1][1], P[j][0] - P[j - 1][0])); s = 1 if i % 2 else -1; q = math.radians(a)
        flat_(m, x - math.sin(q) * s * 9, y + math.cos(q) * s * 9, z + .5 + .02 * i, 13, 30, 'foot', a + s * 7 + rr.uniform(-5, 5), s < 0)
    for i in range(3): flat_(m, 752 + 32 * i, -205 - 26 * i + (9 if i % 2 else -9), 1.0, 13, 30, 'foot', -36, i % 2 == 0)
    w = Model('Garage_Water')       # wet that still stands: under the four pads, and before the open door
    for x, y, r, s in ((488, 180, 26, 1), (632, 178, 18, 2), (490, 312, 21, 3), (634, 310, 30, 4), (418, 262, 14, 5), (96, -210, 34, 6), (170, -300, 22, 7)):
        g = random.Random(s); a = [g.uniform(0, 6.28) for _ in range(3)]; rad = lambda t: r * (1 + .22 * math.sin(2 * t + a[0]) + .16 * math.sin(3 * t + a[1]) + .08 * math.sin(7 * t + a[2])); w.sheet(lambda u, v: (x + rad(2 * math.pi * u) * v * 1.25 * math.cos(2 * math.pi * u), y + rad(2 * math.pi * u) * v * math.sin(2 * math.pi * u), .95 - .4 * v ** 6), 30, 5, 'Glass')
def blown():
    """Snow that came in under the raised door, with the way the group trod through it, and a few lumps from their boots."""
    m = Model('Garage_Snow'); r = np.random.default_rng(8); ph = r.uniform(0, 6.3, 8)
    def f(u, v):
        a = (v - .5) * 2; reach = 215 + 46 * math.sin(2.6 * a + ph[0]) + 24 * math.sin(7 * a + ph[1]); x = -60 + (reach + 60) * u; y = -245 + a * (153 + 34 * min(1, max(0, x) / 60) * (1 - u)); y = min(y, -92 if x < 4 else 0); y = max(y, -398 if x < 4 else -447)
        way = sum(math.exp(-((y - c - 9 * math.sin(x * .03)) / 17) ** 2) for c in (-190, -255)); q = min(1, max(0, x) / reach); h = (1 - q) ** 1.5 * (3.2 + 9 * abs(a) ** 2.2 * min(1, (1 - abs(a)) * 5) ** .7 + 2.6 * math.sin(x * .05 + ph[2]) * math.sin(y * .045 + ph[3])) * (1 - .75 * min(1, way))
        h += (.9 * math.sin(x * .13 + ph[4]) * math.sin(y * .11 + ph[5]) + .7 * math.sin(x * .31 + y * .12) * math.sin(y * .27) + .4 * math.sin(x * .7 + y * .5)) * min(1, max(0, q) * 3) ** .5; return (x, y, (h + .6 - 3.2 * q ** 2.4 - 12 * max(0, abs(a) - .86) * (x > 8)) if x > 0 else h + .6 - 6 * (x < -40))
    m.sheet(f, 56, 60, 'Snow', size=(260, 310))
    for _ in range(70): x, y = 60 + abs(r.normal(0, 150)), r.normal(-230, 80); q = r.uniform(.4, 1.9); (m.ball((x, y, .2), (q * 1.8, q * 1.4, q * .5), 'Snow', seg=7, rings=4) if x < 480 and y < 60 and y > -440 else None)
    for x, y0, y1, h in ((-90, -470, -404, 60), (-90, -86, 60, 38), (-90, 60, 470, 52)): m.sheet(lambda u, v: (-15 - 120 * (1 - v), y0 + (y1 - y0) * u, -10 + (h + 8 * math.sin(9 * u + h)) * v ** 1.7), 14, 8, 'Snow', size=(y1 - y0, 120))

def yard():
    """What the raised door looks out on: the way the tow truck came, a bank the plough left, a rail fence and firs. The car of the group stands left of it (x -620, y -520)."""
    m = Model('Garage_Yard'); r = np.random.default_rng(4); ph = r.uniform(0, 6.3, 12); g = lambda a, c, w: math.exp(-((a - c) / w) ** 2)
    def h(x, y):
        n = 2.6 * math.sin(x * .021 + ph[0]) * math.sin(y * .024 + ph[1]) + 1.5 * math.sin(x * .061 + y * .03 + ph[2]) + .8 * math.sin(y * .11 + x * .05 + ph[3]); ridge = -345 + 34 * math.sin(y * .011 + ph[4]) + 12 * math.sin(y * .037 + ph[5]); end = 1 / (1 + math.exp(-(y + 250) / 62)); a = x - ridge
        up = (92 + 30 * math.sin(y * .013 + ph[6]) + 15 * math.sin(y * .041 + ph[7])) * end * (math.exp(-(a / 74) ** 2) if a > 0 else math.exp(-(a / 120) ** 2)); lump = (6 * math.sin(x * .09 + ph[8]) * math.sin(y * .083 + ph[9]) + 4 * math.sin(x * .19 + y * .07) * math.sin(y * .17 + ph[10])) * min(1, up / 50)
        way = -235 - 90 * (min(0, x + 60) / 300) ** 2; rut = sum(g(y, way + s, 13) - .5 * g(y, way + s + 22, 9) - .5 * g(y, way + s - 22, 9) for s in (-38, 38)); return 3 + n + up + lump - 8 * rut * min(1, -x / 60) * (up < 25) - 9 * g(x, -15, 34)
    m.sheet(lambda u, v: (lambda x, y: (x, y, h(x, y) - 26 * max(0, abs(2 * v - 1) - .9) * 10 - 26 * max(0, .08 - u) * 12))(-600 + 585 * u, -470 + 960 * v), 64, 88, 'Snow', (.86, .90, 1), size=(585, 960))
    for i in range(46): y = r.uniform(-240, 460); x = -300 + r.normal(0, 40); k = r.uniform(3, 10); m.ball((x, y, h(x, y) + k * .15), (k * 1.3, k, k * .8), 'Snow', (.82, .87, 1), seg=7, rings=5)       # clods from the blade
    for i, y in enumerate(range(-300, 500, 130)): t = .03 * math.sin(3 * i); m.box((-520, y - 5, -10), (-511, y + 5, 118 + 5 * math.sin(i)), 'Pine', (.20, .17, .15), .8); m.ball((-515, y, 120 + 5 * math.sin(i)), (8, 8, 5), 'Snow', seg=8, rings=5); (m.tube([(-509, y, 98), (-509, y + 130, 98 + 6 * math.sin(2 * i))], 4, 'Pine', (.20, .17, .15), seg=6), m.tube([(-509, y, 103), (-509, y + 65, 103.5 + 3 * math.sin(2 * i)), (-509, y + 130, 103 + 6 * math.sin(2 * i))], 3.3, 'Snow', seg=6), m.tube([(-509, y, 62), (-509, y + 130, 60)], 4, 'Pine', (.20, .17, .15), seg=6)) if y < 340 else None
    f = Model('Garage_Fir'); r = random.Random(2); f.tube([(0, 0, -20), (0, 0, 560)], [13, 2], 'Pine', (.12, .09, .07), seg=7); n = 26
    for k in range(9):
        z, a = 70 + 56 * k, 158 * (1 - k / 9.6) ** .85; j = [r.uniform(.72, 1.1) for _ in range(n + 1)]; j[n] = j[0]
        for up, mat, c, e in ((0, 'Wool', (.016, .032, .026), 1), (5, 'Snow', (.55, .62, .74), .80)): f.sheet(lambda u, v: (lambda i, t: ((4 + a * e * j[i] * (1 if i % 2 else .62) * v) * math.cos(t), (4 + a * e * j[i] * (1 if i % 2 else .62) * v) * math.sin(t), z + 62 * (1 - v) ** 1.4 - (16 if i % 2 else 2) * v * v + up * (1 - .8 * v)))(int(round(u * n)), 2 * math.pi * u), n, 3, mat, c, size=(300, 160))
def car_for_size():
    """A plain car where STAGE['vehicles'] puts the game's own, 484 x 190 x 180, for our pictures only. Never exported."""
    v = STAGE['vehicles'][0]; m = Model('Garage_Car'); G = 'Enamel', (.16, .15, .13); B = [(-242, 34), (-242, 78), (-232, 104), (196, 104), (232, 92), (242, 70), (242, 34), (180, 24), (178, 50), (160, 68), (136, 68), (118, 50), (116, 24), (-116, 24), (-118, 50), (-136, 68), (-160, 68), (-178, 50), (-180, 24)]
    m.extrude(B, 1, -93, 93, *G); m.extrude([(-226, 104), (-206, 172), (-190, 178), (20, 180), (52, 172), (128, 104)], 1, -76, 76, *G); m.box((-180, -78, 22), (180, 78, 34), 'Plain', DARK, 1); m.box((116, -90, 24), (180, 90, 40), 'Plain', DARK, 0)
    [m.extrude(P_, 1, s * 76.2, s * 77, 'Plain', (.02, .022, .026)) for s in (-1, 1) for P_ in ([(-196, 110), (-182, 164), (-110, 168), (-110, 110)], [(-102, 110), (-102, 168), (-20, 170), (-20, 110)], [(-12, 110), (-12, 170), (42, 168), (108, 110)])]; m.box((-229, -66, 112), (-212, 66, 160), 'Plain', (.02, .022, .026), 1)
    [m.lathe([[1, -10], [23, -10], [32, -8], [33, 0], [32, 8], [23, 10], [1, 10]], 'Plain', RUB, seg=28) for x in (-148, 148) for s in (-1, 1) if m.at((x, s * 82, 33), (90, 0, 0))]; m.at(); [m.tube([(x, -72, 33), (x, 72, 33)], 4, 'Steel', (.2, .19, .18)) for x in (-148, 148)]; m.tube([(-238, 40, 26), (-60, 34, 20), (90, 10, 20)], 4, 'Steel', (.3, .24, .2))
    [m.box((-243, s * 60 - 14, 74), (-240, s * 60 + 22 * s, 92), 'Plain', (.16, .01, .01), .4) for s in (-1, 1)]; place('Garage_Car', (*v['at'], v['z']), v['yaw'])
def fallen():
    """The sign that hung over the doors, down in the snow of the yard, one corner up."""
    m = Model('Garage_FallenSign'); C(m, [(4.2, 126, -30), (4.2, -126, -30), (4.2, -126, 33), (4.2, 126, 33)], 'name'); m.box((-3, -134, -38), (3.6, 134, 40), 'Enamel', (.46, .44, .37), .8); [m.box((-4, -136, z), (5, 136, z + 5), 'Steel', (.34, .33, .32), .5) for z in (-41, 38)]; [m.tube([(-3, y, 40), (-6, y + 5, 58), (-2, y + 16, 70)], 1.6, 'Steel', (.34, .3, .27), seg=6) for y in (-90, 92)]
    m.sheet(lambda u, v: (-3 + 7 * v, -134 + 268 * u, 43.4 + (3 + 2 * math.sin(11 * u)) * math.sin(math.pi * v) - .6), 24, 6, 'Snow', size=(268, 10))
def flakes():
    """Snow in the air, for our own pictures only: in the game the weather makes it, and it moves."""
    m = Model('Garage_Flakes'); r = np.random.default_rng(6)
    for _ in range(1500): x, y, z = r.uniform(-560, 40), r.uniform(-520, 420), r.uniform(5, 330); q = r.uniform(.25, .75); l = q * r.uniform(1.5, 5); (m.add([(x, y, z - q), (x, y + q, z), (x - l * .4, y + l, z + l * .3), (x, y - q, z + q)], [[0, 1, 2], [0, 2, 3], [1, 2, 3]], 'Snow') if x < -8 or (-390 < y < -100 and z < 215) else None)
    place('Garage_Flakes')

# ---------------------------------------------------------------- the office
def office():
    m = Model('Garage_Office'); a, b = OX, OX + 10; hf, hs = [(-248, -162, 0, 208), (-425, -275, 100, 200)], [(785, 945, 100, 200)]; band = [(0, 96, 'Bead', (.24, .31, .28)), (96, 999, 'Bead', (.74, .72, .62))]
    wall(m, 0, a, b, -W, OY, 246, hf, 'Bead', bands=band); wall(m, 1, OY - 10, OY, b, L, 246, hs, 'Bead', bands=band)
    m.box((a - 6, -W, 245.5), (L, OY + 6, 250), 'Pine', (.55, .48, .40), .4, along=1); m.box((a - 3, -W, 232), (a, OY + 3, 245), 'Pine', (.5, .42, .34), .6, along=1); m.box((a, OY, 232), (L, OY + 3, 245), 'Pine', (.5, .42, .34), .6, along=0); m.box((b, -W, 240), (L, OY - 10, 244.6), 'Bead', (.5, .48, .42), 0)
    m.sheet(lambda u, v: (a + 1 + u * (L - a - 1), -W + v * (OY - 10 + W), .5), 4, 4, 'Concrete', (.40, .43, .37), size=(280, 290), smooth=False)
    T = 'Pine', (.36, .30, .24)
    for y0, y1, z0, z1 in ((-255, -248, 0, 215), (-162, -155, 0, 215), (-255, -155, 208, 215), (-432, -425, 93, 207), (-275, -268, 93, 207), (-432, -268, 200, 207), (-352, -348, 100, 200)): m.box((a - 1.8, y0, z0), (b + 1.8, y1, z1), *T, bevel=.5, along=1 if y1 - y0 > 20 else 2)
    m.box((a - 7, -436, 95), (b + 4, -264, 99.5), *T, bevel=.8, along=1); m.box((779, OY - 14, 95), (951, OY + 7, 99.5), *T, bevel=.8, along=0)
    for x0, x1, z0, z1 in ((779, 785, 93, 207), (945, 951, 93, 207), (779, 951, 200, 207), (863, 867, 100, 200)): m.box((x0, OY - 11.8, z0), (x1, OY + 1.8, z1), *T, bevel=.5, along=0 if x1 - x0 > 20 else 2)
    m.box((a - 1.5, -W, 0), (a, -255, 10), 'Plain', DARK, .3); m.box((a, OY, 0), (L, OY + 1.4, 10), 'Plain', DARK, .3); m.box((a - 1, -255, .3), (b + 1, -155, 1.4), 'Steel', (.4, .38, .34), .3)
    g = Model('Garage_OfficeGlass'); [g.box((a + 4.6, y0, 100), (a + 5.0, y1, 200), 'Glass', bevel=0) for y0, y1 in ((-425, -352), (-348, -275))]; [g.box((x0, OY - 5.4, 100), (x1, OY - 5.0, 200), 'Glass', bevel=0) for x0, x1 in ((785, 863), (867, 945))]
    d = Model('Garage_OfficeDoor'); T = 'Pine', (.44, .36, .28)       # hinge at 0, reaches to +y; glass above, a panel below
    for y0, y1, z0, z1 in ((.6, 12, 1.6, 206), (73, 84.4, 1.6, 206), (.6, 84.4, 1.6, 22), (.6, 84.4, 92, 108), (.6, 84.4, 194, 206)): d.box((-2.1, y0, z0), (2.1, y1, z1), *T, bevel=.6, along=1 if y1 - y0 > 20 else 2)
    d.box((-.9, 11, 21), (.9, 74, 93), *T, bevel=0, along=2); d.box((-.3, 11, 107), (.3, 74, 195), 'Glass', bevel=0); onx(d, -.7, 42.5, 160, 54, 16, 'office', -1); d.box((-2.9, 74, 84), (-2, 82, 106), 'Steel', (.70, .54, .28), .3); d.ball((-6.4, 78, 98), 2.9, 'Steel', (.80, .62, .32), seg=14, rings=10); d.tube([(-2, 78, 98), (-6, 78, 98)], 1, 'Steel', (.7, .54, .28)); d.ball((6.4, 78, 98), 2.9, 'Steel', (.80, .62, .32), seg=14, rings=10); d.tube([(2, 78, 98), (6, 78, 98)], 1, 'Steel', (.7, .54, .28))
    [d.tube([(-2.6, -.2, z), (-2.6, -.2, z + 9)], .8, 'Steel', (.5, .4, .25), seg=8) for z in (20, 100, 180)]
    m = Model('Garage_OfficeThings')        # a desk under the front window; whoever sat here got up and is nowhere
    m.at((772, -352, 0), (0, 0, 90)); G = 'Enamel', (.30, .34, .32); m.box((-74, -36, 71), (74, 34, 75), 'Enamel', (.42, .46, .40), .8); [m.tube([(-74, y, 73), (74, y, 73)], .9, 'Steel', seg=6) for y in (-36, 34)]
    m.box((-72, -32, 6), (-32, 30, 71), *G, bevel=.6); [(m.box((-70, -34 , 10 + 20 * i), (-34, -31, 28 + 20 * i), *G, bevel=.5), m.tube([(-58, -34, 22 + 20 * i), (-58, -36, 22 + 20 * i), (-46, -36, 22 + 20 * i), (-46, -34, 22 + 20 * i)], .5, 'Steel', seg=6)) for i in range(3)]; [m.box((66, y - 2, 0), (70, y + 2, 71), *G, bevel=.4) for y in (-30, 28)]; [m.box((x - 2, y - 2, 0), (x + 2, y + 2, 7), *G, bevel=.4) for x in (-69, -35) for y in (-29, 27)]
    # telephone, its receiver lying on the desk
    m.at((782, -398, 75), (0, 0, 160)); m.extrude([(-9, 0), (9, 0), (9, 4), (0, 9), (-6, 9.6), (-9, 8)], 1, -10, 10, 'Plain', (.05, .05, .05)); [m.box((2.0 + 2.3 * i, -5 + 3.6 * j, 6.6 - 1.1 * i), (3.6 + 2.3 * i, -2.6 + 3.6 * j, 8.4 - 1.1 * i), 'Plain', WHITE, .3) for i in range(3) for j in range(3)]; m.at((792, -372, 76.4), (0, 0, 70)); m.tube(curve([(-10, 0, 1.6), (-6, 0, 2.6), (0, 0, 3.0), (6, 0, 2.6), (10, 0, 1.6)], 3), 1.5, 'Plain', (.05, .05, .05), seg=8); [m.ball((s * 10, 0, 1.2), (3.1, 3.0, 2.2), 'Plain', (.05, .05, .05), seg=12, rings=8) for s in (-1, 1)]
    m.at(); m.tube([(784 + 3 * math.sin(i * 1.4) + i * .1, -381 + i * .28, 76.4 + .8 * math.cos(i * 1.4)) for i in range(26)], .35, 'Plain', DARK, seg=5)
    flat_(m, 757, -302, 75.3, 22, 30, 'slip', 172); flat_(m, 764, -296, 75.45, 22, 30, 'slip', 195); m.at((752, -384, 75)); m.lathe([[3.6, 0], [4, .5], [4.2, 9], [3.9, 9.2], [3.6, 1], [.1, .8]], 'Enamel', (.12, .22, .34), seg=20, cap=False); m.lathe([[3.8, 7.6], [.1, 7.6]], 'Plain', (.03, .014, .007), seg=16, cap=False); m.tube([(4, 0, 7.6), (6.6, 0, 7), (6.4, 0, 3), (4, 0, 2.4)], .5, 'Enamel', (.12, .22, .34), seg=6); m.at()
    # the lamp stands on the desk and is clamped to a car battery
    m.at((764, -342, 75)); m.lathe([[8, 0], [8.4, .6], [8, 1.6], [2, 2.6], [1, 3]], 'Enamel', (.10, .20, .15), seg=24); m.tube([(0, 0, 2), (-1, 0, 20), (3, 0, 37)], .7, 'Steel', (.8, .8, .8), seg=8); m.at((764 + 5, -342, 75 + 35), (0, -24, 0)); m.lathe([[12, -7], [12.3, -7.2], [10.6, -1], [5, 5], [2.6, 6.4], [2.4, 9]], 'Enamel', (.10, .20, .15), seg=28); m.lathe([[11.7, -6.8], [10, -1], [4.6, 4], [.1, 4.6]], 'Enamel', WHITE, seg=28, cap=False); m.ball((0, 0, -1.6), (3.0, 3.0, 3.6), 'GarageLamp', seg=14, rings=10)
    m.at((790, -310, 75), (0, 0, 6)); battery(m); m.at(); m.tube(curve([(764, -342, 77), (768, -326, 75.6), (776, -316, 76), (786, -302, 95)], 5), .35, 'Plain', DARK, seg=5); m.tube(curve([(764, -342, 77), (774, -332, 75.6), (784, -326, 80), (786, -318, 95)], 5), .35, 'Plain', (.3, .02, .02), seg=5)
    # a swivel chair pushed back, a coat still over it
    m.at((852, -372, 0), (0, 0, 28)); [m.tube([(0, 0, 9), (26 * math.cos(t), 26 * math.sin(t), 6)], [2.2, 1.4], 'Steel', (.3, .3, .3), seg=6) or m.ball((26 * math.cos(t), 26 * math.sin(t), 2.8), (2.8, 2, 2.8), 'Plain', DARK, seg=10, rings=6) for t in np.arange(5) * 1.2566]; m.tube([(0, 0, 8), (0, 0, 42)], 2.4, 'Steel', (.5, .5, .5)); m.lathe([[19, 42], [22, 43.5], [22.6, 47], [20, 49], [10, 49.8], [.1, 49.4]], 'Plain', (.05, .05, .058), seg=24)
    m.tube([(16, 0, 44), (25, 0, 48), (27, 0, 70)], 1.4, 'Steel', (.4, .4, .4), seg=6); m.sheet(lambda u, v: (25 - 3 * math.cos((u - .5) * 2.4), -21 + 42 * u, 62 + 30 * v - 3 * (2 * u - 1) ** 4 * v), 10, 6, 'Plain', (.05, .05, .058), size=(42, 30))
    m.sheet(lambda u, v: (25 + (13 * abs(v - .5) + 2.5) * (1 if v > .5 else -1) * (.42 + .15 * math.sin(9 * u)) + 1.2 * math.sin(17 * u + 4 * v), -25 + 50 * u + 2 * math.sin(5 * v), 95 - 118 * abs(v - .5) ** 1.15 * (1 - .12 * math.sin(6 * u)) + 1.2 * math.sin(11 * u)), 26, 24, 'Wool', (.16, .13, .08), size=(52, 118)); m.at()
    # filing cabinet, key board with one key left, calendar
    m.at((962, -416, 0)); m.box((-32, -30, 0), (34, 30, 132), 'Enamel', (.32, .36, .34), .8); [(m.box((-34, -27, 4 + 32 * i), (-31, 27, 34 + 32 * i), 'Enamel', (.36, .40, .38), .6), m.tube([(-34, -8, 24 + 32 * i), (-36.4, -8, 24 + 32 * i), (-36.4, 8, 24 + 32 * i), (-34, 8, 24 + 32 * i)], .6, 'Steel', seg=6)) for i in range(4)]; m.box((-20, -20, 132), (16, 14, 150), 'Carton', (1, 1, 1), .4); m.at()
    m.box((L - 2.4, -320, 128), (L, -276, 184), 'Wood', bevel=.6); onx(m, L - 2.7, -298, 156, 40, 51, 'keys')
    for i in range(15): y, z = -298 - 20 + 3.7 + 1.7 + (i % 5) * 7.1, 156 + 25.5 - 14 - (i // 5) * 14.2; m.tube([(L - 2.6, y, z), (L - 5, y, z), (L - 5.2, y, z + 1)], .2, 'Steel', seg=4); (m.box((L - 5.4, y - 1.4, z - 6), (L - 5.0, y + 1.4, z - .4), 'Plain', (.5, .06, .04), .15), m.box((L - 5.3, y - .4, z - 10.5), (L - 5.1, y + .4, z - 6), 'Steel', bevel=.05)) if i == 8 else None
    onx(m, L - .5, -230, 158, 32, 45, 'calendar', -1, 1.5); onx(m, L - .5, -186, 150, 46, 36, 'map', -1, -1)
    # what is kept on the roof of it
    m = Model('Garage_OfficeTop'); m.at((770, -300, 250), (0, 0, 8)); m.box((-26, -40, 0), (26, 36, 34), 'Carton', bevel=.5); m.box((-20, -30, 34), (22, 20, 58), 'Carton', (.8, .8, .8), .5); m.at((762, -408, 250), (0, 0, -6)); m.box((-24, -28, 0), (24, 28, 40), 'Carton', (.9, .88, .85), .5); m.at()
    m.tube(curve([(745, -190, 257), (790, -188, 257), (850, -196, 262), (930, -186, 258)], 5), 3.2, 'Steel', (.42, .30, .22), seg=10); m.at((880, -230, 262), (90, 0, 90)); m.lathe([[3.4, -48], [10, -42], [11, -36], [11, 30], [10, 36], [3.4, 42]], 'Steel', (.40, .33, .28), seg=18); m.at()
def battery(m): m.box((-9, -13, 0), (9, 13, 17), 'Plain', (.03, .03, .032), .6); m.box((-9.3, -13.3, 15), (9.3, 13.3, 19), 'Plain', (.05, .05, .055), .6); [(m.tube([(-4, y, 18), (-4, y, 21)], 1, 'Steel', (.4, .4, .42), seg=8), m.box((-6, y - 1.2, 20.4), (3, y + 1.2, 23), 'Plain', c, .4)) for y, c in ((-8, (.32, .02, .02)), (8, DARK))]

# ---------------------------------------------------------------- the lift
def lift():
    m = Model('Garage_LiftPost'); B = 'Enamel', (.10, .17, .28)      # zero under the middle of the post, its open side to +y
    m.box((-26, -24, 0), (26, 20, 2.2), *B, bevel=.5); [m.tube([(x, y, 2), (x, y, 5.4)], 1.7, 'Steel', (.45, .45, .45), seg=6) for x in (-21, 21) for y in (-19, 14)]
    for a, b in (((-17, -13, 2), (17, -10.5, 390)), ((-17, -13, 2), (-14.6, 11, 390)), ((14.6, -13, 2), (17, 11, 390)), ((-17, 8.8, 2), (-10, 11, 390)), ((10, 8.8, 2), (17, 11, 390))): m.box(a, b, *B, bevel=.5, along=2)
    [m.add([(s * 17, -12, 2.2), (s * 25, -12, 2.2), (s * 17, -12, 22), (s * 17, -11, 2.2), (s * 25, -11, 2.2), (s * 17, -11, 22)], [[0, 1, 2], [3, 5, 4], [1, 4, 5, 2], [0, 3, 4, 1]], *B) for s in (-1, 1)]
    m.tube([(0, -3, 3), (0, -3, 150)], 4.2, 'Steel', (.45, .45, .45), seg=14); m.tube([(0, -3, 150), (0, -3, 382)], 2.6, 'Chrome', seg=12); m.tube([(7, -5, 60), (7, -5, 386)], .8, 'Steel', (.2, .19, .18), seg=5)
    m.box((-14, -8, 128), (14, 13, 186), *B, bevel=.8); m.box((-15, 10, 156), (15, 24, 172), *B, bevel=1); m.box((-13, 11.5, 174), (13, 14.6, 186), 'Plain', RUB, .6)
    for s, a1, l in ((-1, 50, 76), (1, 54, 70)):       # the two arms, swung in, each a beam in a beam with a screw pad on its end
        m.at((s * 11, 18, 0)); m.lathe([[4, 153], [4, 175], [2.6, 176.5]], 'Steel', (.4, .4, .4), seg=14); m.at((s * 11, 18, 0), (0, 0, 90 - s * a1)); m.box((-6, -5.4, 158), (56, 5.4, 169), *B, bevel=.6); m.box((20, -3.8, 159.8), (l + 26, 3.8, 167), 'Steel', (.40, .40, .40), .5); [m.tube([(x, 0, 168.6), (x, 0, 170.2)], 1, 'Steel', seg=6) for x in (4, 48)]
        x = l + 22; m.at((s * 11 + x * math.cos(math.radians(90 - s * a1)), 18 + x * math.sin(math.radians(90 - s * a1)), 0)); m.lathe([[2.4, 156], [2.4, 173]], 'Chrome', seg=12); m.lathe([[6.6, 173], [7, 174], [7, 175.4]], 'Steel', (.4, .4, .4), seg=20); m.lathe([[6.4, 175.4], [6.6, 177.2], [6, 177.8]], 'Plain', RUB, seg=20)
        for i, l_ in enumerate((3.2, 1.7)): q = 5.2 - 9 * i; m.tube([(q, 1.5 * i, 172.6 if i == 0 else 157), (q, 1.5 * i, (172.6 if i == 0 else 157) - l_ * .6), (q, 1.5 * i, (172.6 if i == 0 else 157) - l_)], [.25, .42, .08], 'Glass', seg=6)
        m.at()
    m.box((-15, -12, 386), (15, 10, 394), *B, bevel=.6)
    m = Model('Garage_LiftTop'); x, y0, y1 = LIFT[0], *POSTS; m.box((x - 10, y0 - 8, 394), (x + 10, y1 + 8, 397), *B, bevel=.5); [m.box((x + s * 10, y0 - 8, 386), (x + s * 8.4, y1 + 8, 397), *B, bevel=.4) for s in (-1, 1)]
    m.at((x - 23, y0 - 2, 0)); m.box((-4, -7, 118), (6, 9, 160), 'Steel', (.4, .4, .4), .6); m.tube([(-6, 1, 160), (-6, 1, 190)], 8, 'Enamel', (.24, .25, .25), seg=18); m.box((-13, -8, 134), (2, 10, 158), 'Plain', (.05, .05, .055), 1.2); m.tube([(-10, -9, 152), (-14, -12, 152), (-24, -14, 158)], .8, 'Steel', seg=6); m.ball((-25, -14, 158.6), 1.9, 'Plain', DARK, seg=10, rings=8); m.at()
    m.tube(curve([(x - 26, y0 + 6, 136), (x - 24, y0 + 12, 90), (x - 14, y0 + 14, 60), (x - 4, y0 + 8, 40)], 5), 1, 'Plain', RUB, seg=6)
    m.box((x - 17.8, y0 - 12, 196), (x - 17.2, y0 + 10, 210), 'Plain', DARK, 0); onx(m, x - 18.1, y0 - 1, 203, 21, 13, 'warn')
def worklamp():
    """The hand lamp hung by its hook from the beam of the lift; its flex runs back over the beam and down to a jump starter on the floor. Zero is the bulb."""
    m = Model('Garage_WorkLamp'); Y = 'Plain', (.50, .22, .02); m.tube([(0, 0, 10), (0, 0, 24)], [2.6, 2.2], *Y, seg=12); m.tube([(0, 0, 8), (0, 0, 11)], 3.2, 'Plain', DARK, seg=12); m.ball((0, 0, 2.6), (3.2, 3.2, 4.4), 'GarageBulb', seg=16, rings=10)
    for i in range(6): t = i * math.pi / 3; c, s = math.cos(t), math.sin(t); m.tube(curve([(3 * c, 3 * s, 9), (5.6 * c, 5.6 * s, 4), (5.4 * c, 5.4 * s, -3), (1.4 * c, 1.4 * s, -7.4)], 3), .26, 'Steel', seg=5)
    [m.tube([(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 19)[:-1]], .26, 'Steel', closed=True, seg=5) for r, z in ((5.7, 3), (5.2, -4))]; m.sheet(lambda u, v: (6.4 * math.cos(-1.1 + 2.2 * u), 6.4 * math.sin(-1.1 + 2.2 * u), -5 + 14 * v), 8, 1, 'Steel', (.8, .8, .8))
    m.tube(curve([(0, 0, 24), (0, 0, 41), (3.2, -4, 45.6), (7.6, -10, 45.4), (10, -13.4, 40), (9.6, -14, 10), (8, -20, -60), (4, -34, -122), (12, -44, -126.6), (16, -52, -112)], 6), .5, 'Plain', DARK, seg=6)     # over the arm, and down to the starter
    m = Model('Garage_Starter'); m.box((-16, -9, 0), (16, 9, 26), 'Plain', (.42, .20, .02), 2.2, seg=3); m.box((-16.4, -9.4, 0), (16.4, 9.4, 5), 'Plain', DARK, 1); m.box((-10, -9.8, 9), (10, -8.8, 20), 'Plain', DARK, .4); m.tube([(-11, 0, 25), (-11, 0, 33), (11, 0, 33), (11, 0, 25)], 1.4, 'Plain', DARK, seg=8); m.tube([(6, -9.9, 14.5), (6, -10.6, 14.5)], 1, 'Plain', (.10, .30, .06), seg=8)
    [m.tube(curve([(s * 12, 9, 18), (s * 17, 13, 9), (s * 10, 17, 1), (s * -4, 20 + 3 * s, 1)], 5), .8, 'Plain', c, seg=6) for s, c in ((-1, DARK), (1, (.28, .02, .02)))]

# ---------------------------------------------------------------- the back wall: bench and tools
def bench():
    m = Model('Garage_Bench'); x0, x1, y0, y1 = 932, 998, -118, 168; w = 'Pine', (.34, .26, .19)      # planks black with oil, a steel edge
    for i in range(4): m.box((x0 + 16.6 * i, y0, 84), (x0 + 16.6 * i + 16.2, y1, 89), *w, bevel=.5, along=1)
    m.box((x0 - 1.2, y0, 79), (x0, y1, 89.4), 'Steel', (.35, .34, .33), .3); A = 'Enamel', (.20, .22, .21)
    for y in (y0 + 6, 24, y1 - 6):
        for x in (x0 + 5, x1 - 5): m.box((x - 3, y - 3, 0), (x + 3, y - 2.2, 84), *A, bevel=.2); m.box((x - 3, y - 3, 0), (x - 2.2, y + 3, 84), *A, bevel=.2); m.box((x - 5, y - 5, 0), (x + 5, y + 5, .8), *A, bevel=.2)
        m.box((x0 + 2, y - 3, 76), (x1 - 2, y + 3, 84), *A, bevel=.4); m.box((x0 + 4, y - 2, 22), (x1 - 4, y + 2, 26), *A, bevel=.3)
    m.box((x0 + 4, y0 + 4, 26), (x1 - 2, y1 - 4, 28.4), 'Pine', (.42, .34, .26), .4, along=1)
    m.box((x0 + 1, 34, 66), (x0 + 50, 92, 83), 'Pine', (.38, .30, .22), .6, along=1); m.box((x0 - 1.4, 36, 67), (x0 + 1, 90, 82), 'Pine', (.44, .35, .26), .6, along=1); m.tube([(x0 - 1.4, 56, 75), (x0 - 4, 56, 74), (x0 - 4, 70, 74), (x0 - 1.4, 70, 75)], .6, 'Steel', seg=6)
    rr = random.Random(11)          # below: boxes, a crate of rags, cans, a coil of hose
    m.at((958, -84, 28.4), (0, 0, 6)); m.box((-20, -22, 0), (20, 22, 26), 'Carton', bevel=.4); m.at((960, -30, 28.4), (0, 0, -4)); [m.box((-20, -20, z), (20, -18.6, z + 7), 'Pine', (.7, .6, .5), .2, along=0) or m.box((-20, 18.6, z), (20, 20, z + 7), 'Pine', (.7, .6, .5), .2, along=0) or m.box((-20, -20, z), (-18.6, 20, z + 7), 'Pine', (.7, .6, .5), .2, along=1) or m.box((18.6, -20, z), (20, 20, z + 7), 'Pine', (.7, .6, .5), .2, along=1) for z in (0, 9, 18)]
    m.sheet(lambda u, v: (-18 + 36 * u, -18 + 36 * v, 17 + 6 * math.sin(6 * u + 2) * math.sin(5 * v) + 3 * math.sin(17 * u + 9 * v)), 16, 16, 'Wool', (.34, .10, .08), size=(50, 50)); m.at((960, 58, 28.4)); [m.tube([(16 * math.cos(t) + rr.uniform(-1, 1), 18 * math.sin(t), 2 + 3.4 * k) for t in np.linspace(0, 6.28, 23)[:-1]], 1.6, 'Plain', RUB, closed=True, seg=6) for k in range(5)]
    for y, r, h, c in ((112, 9, 24, (.16, .18, .20)), (134, 10, 27, (.30, .04, .03)), (152, 7, 18, (.30, .28, .20))): m.at((955 + r, y, 28.4)); m.lathe([[r, 0], [r + .3, .4], [r, .9], [r, h - .8], [r + .3, h - .3], [r - .5, h], [r - 1, h - .8], [.1, h - .8]], 'Enamel', c, seg=20, cap=False); m.tube([(0, 0, h - 1), (0, 0, h + 2)], 1.8, 'Plain', DARK, seg=10)
    m.at(); return m
def vice():
    m = Model('Garage_Vice'); G = 'Enamel', (.10, .16, .20)      # zero on the bench, its jaws towards -x
    m.lathe([[10, 0], [10.4, .6], [10, 2.4], [6, 4], [5.4, 7]], *G, seg=22); m.box((-9, -6, 6), (11, 6, 15), *G, bevel=1.8, seg=3); m.box((2, -7.4, 13), (8, 7.4, 21), *G, bevel=1.4); m.box((8, -5, 14.5), (17, 5, 18.6), *G, bevel=1.4); m.box((1, -7.4, 17.4), (2.4, 7.4, 21.2), 'Steel', (.7, .7, .7), .2)
    m.box((-20, -3.6, 8), (0, 3.6, 13), *G, bevel=.8); m.box((-14, -7.4, 8), (-7, 7.4, 21), *G, bevel=1.6); m.box((-7.2, -7.4, 17.4), (-5.8, 7.4, 21.2), 'Steel', (.7, .7, .7), .2); m.tube([(-31, 0, 10.6), (-14, 0, 10.6)], 1.7, 'Steel', (.7, .7, .7), seg=10); m.tube([(-31.5, 0, 10.6), (-27.5, 0, 10.6)], 2.7, 'Steel', (.5, .5, .5), seg=12); m.tube([(-29.5, -9, 3), (-29.5, 9, 18)], .8, 'Steel', (.8, .8, .8), seg=7); [m.ball((-29.5, s * 9, 10.6 + s * 7.6), 1.4, 'Steel', (.8, .8, .8), seg=8, rings=6) for s in (-1, 1)]
def benchthings():
    m = Model('Garage_BenchThings'); z = 89.2
    m.at((978, -96, z)); m.box((-14, -17, 0), (14, 17, 1), 'Plain', DARK, .3); m.box((-9, -15.6, 1), (9, 15.6, 21), 'Plain', (.045, .04, .036), 1.6, seg=3); onx(m, -9.2, 0, 11, 29, 17, 'radio'); [m.tube([(-9, s * 12, 4.2), (-11, s * 12, 4.2)], 1.8, 'Steel', (.7, .6, .4), seg=12) for s in (-1, 1)]; m.tube([(4, 14, 20), (4, 34, 62)], [.35, .2], 'Chrome', seg=5)
    m.at((950, -62, z), (0, 0, 12)); m.box((-12, -16, 0), (12, 16, .5), 'Pine', (.6, .45, .3), .2); flat_(m, 0, 0, .75, 22, 28.6, 'order', 4); m.box((9.4, -5, .5), (12.6, 5, 2), 'Steel', (.8, .8, .8), .5); m.tube([(-6, 9, 1.3), (5, 12, 1.3)], .4, 'Plain', (.05, .08, .3), seg=6)
    for x, y, r, h, k in ((984, -58, 5.4, 15, 'can'), (984, -44, 7.4, 19, 'oil'), (976, 118, 7.4, 19, 'oil')): m.at((x, y, z), (0, 0, 180)); m.lathe([[r, 0], [r + .25, .3], [r, .7], [r, h - .6], [r + .25, h - .2], [r - .5, h], [r - .8, h - .6], [.1, h - .5]], 'Steel', (.7, .7, .68), seg=22, cap=False); wrap(m, r + .12, 1.4, h - 1.4, k, 2.3)
    m.at((982, -26, z)); m.lathe([[5.6, 0], [5.8, .4], [5.8, 13], [5.4, 13], [5.2, .8], [.1, .7]], 'Steel', (.6, .55, .45), seg=20, cap=False); rr = random.Random(2)
    for i in range(6): a, b = rr.uniform(0, 6.28), rr.uniform(2.6, 5); m.tube([(-1.5 * math.cos(a), -1.5 * math.sin(a), 1), (b * math.cos(a), b * math.sin(a), 17 + 3 * (i % 3))], [.5, .6], 'Pine' if i % 2 else 'Plain', (.6, .4, .2) if i % 2 else (.3, .03, .02), seg=6); m.box((b * math.cos(a) - 1, b * math.sin(a) - 1.6, 17 + 3 * (i % 3)), (b * math.cos(a) + 1, b * math.sin(a) + 1.6, 23 + 3 * (i % 3)), 'Plain', DARK, .5) if i < 3 else None
    for i, (x, y) in enumerate(((986, 84), (987, 93), (985, 102))): m.at((x, y, z)); m.lathe([[3.6, 0], [3.8, .5], [3.8, 9], [3.2, 10.4]], 'Glass', seg=14, cap=False); m.lathe([[3.4, .5], [3.4, 4.5 + 2 * i], [.1, 5.2 + 2 * i]], 'Steel', (.5, .42, .30), seg=12, cap=False); m.lathe([[3.6, 10.2], [3.6, 12], [3.2, 12.3]], 'Steel', (.8, .8, .8), seg=14)
    m.at((944, 20, z)); m.sheet(lambda u, v: (-11 + 26 * u + 2 * math.sin(7 * v), -15 + 32 * v + 2 * math.sin(6 * u), .5 + 2.6 * max(0, math.sin(8 * u + 5 * v)) + 1.4 * max(0, math.sin(13 * v - 5 * u))), 18, 18, 'Wool', (.36, .09, .07), size=(28, 32))
    m.at((958, 118, z), (0, 0, 14)); m.box((-15, -20, 0), (15, 20, .6), 'Steel', (.55, .55, .55), .2); [m.box(a, b, 'Steel', (.55, .55, .55), .2) for a, b in (((-15, -20, 0), (-14.2, 20, 4)), ((14.2, -20, 0), (15, 20, 4)), ((-15, -20, 0), (15, -19.2, 4)), ((-15, 19.2, 0), (15, 20, 4)))]
    for i in range(16): x, y = rr.uniform(-12, 12), rr.uniform(-16, 16); m.tube([(x, y, 1.2), (x + rr.uniform(-4, 4), y + rr.uniform(-4, 4), 1.2)], rr.uniform(.5, .9), 'Steel', (.5, .46, .4), seg=6)
    m.at((948, 62, z), (90, 0, 24)); m.tube([(-15, .7, 0), (12, .7, 0)], .7, 'Steel', (.8, .8, .8), seg=6); m.at(); m.box((L - 3.4, 176, 108), (L, 186, 122), 'Steel', (.5, .5, .5), .5)
def pegboard():
    m = Model('Garage_Tools'); y0, z0 = -108, 104; m.box((L - 2.2, y0 - 1.5, z0 - 1.5), (L - .4, y0 + 251.5, z0 + 106.5), 'Pine', (.5, .4, .3), .5); x = L - 2.5; C(m, [(x, y0, z0), (x, y0 + 250, z0), (x, y0 + 250, z0 + 105), (x, y0, z0 + 105)], 'peg'); rr = random.Random(5)
    for parts, u, v, here in TOOLS:
        top = max(b for q in parts for _, b in q[0]); a = math.radians(rr.uniform(-3, 3))
        for s in ((-1.6, 1.6) if len(parts) > 2 else (0,)): m.tube([(x, y0 + u + s, z0 + v + top * .72), (x - 3.4, y0 + u + s, z0 + v + top * .72), (x - 3.6, y0 + u + s, z0 + v + top * .72 + 1.4)], .26, 'Steel', (.6, .6, .6), seg=5)
        if here:
            for pts, mat, tint, t in parts: m.extrude([(y0 + u + p * math.cos(a) - (q - top) * math.sin(a), z0 + v + top + p * math.sin(a) + (q - top) * math.cos(a)) for p, q in pts], 0, x - .9 - t, x - .7 + .05 * t, mat, tint)
def chest():
    m = Model('Garage_Chest'); R_ = 'Enamel', RED       # a roll cabinet with a box on top. Zero on the floor, its front to -x
    [m.tube([(x, y - 1.6, 5.6), (x, y + 1.6, 5.6)], 5.6, 'Plain', DARK, seg=16) or m.box((x - 3, y - 3, 6), (x + 3, y + 3, 13), 'Steel', (.5, .5, .5), .5) for x in (-19, 19) for y in (-28, 28)]
    m.box((-24, -35, 12), (24, 35, 82), *R_, bevel=1); m.box((-22, -33, 82), (20, 33, 118), *R_, bevel=1); m.box((-22.6, -33.4, 117), (20.4, 33.4, 120), *R_, bevel=.8)
    z = 14
    for i, h in enumerate((9, 9, 9, 13, 24)): o = 9 if i == 1 else 0; m.box((-25.6 - o, -33, z), (-23 - o, 33, z + h), 'Enamel', (.24, .02, .015), .6); m.box((-27.2 - o, -32, z + h - 2.4), (-25 - o, 32, z + h - .6), 'Chrome', bevel=.5); (m.box((-24 - o, -32, z + .4), (-23, 32, z + 1), 'Steel', (.4, .4, .4), 0), [m.box((-24 - o, s * 32, z + .4), (-23, s * 31.4, z + h - 1.5), 'Steel', (.4, .4, .4), 0) for s in (-1, 1)]) if o else None; z += h + .8
    z = 84
    for i, h in enumerate((9.4, 9.4, 11)): m.box((-23.4, -31, z), (-21, 31, z + h), 'Enamel', (.24, .02, .015), .6); m.box((-25, -30, z + h - 2.4), (-23, 30, z + h - .6), 'Chrome', bevel=.5); z += h + .7
    onx(m, -25.8, 14, 17.6, 13, 3, 'drawer'); m.tube([(20, -35, 72), (20, -41, 72), (-14, -41, 72), (-14, -35, 72)], 1, 'Chrome', seg=8)
    m.sheet(lambda u, v: (-20 + 34 * u, -34.8 - 1.5 * abs(math.sin(7 * u)) if v < .4 else -33 + 20 * (v - .4), 118.6 - 26 * (1 - v / .4) if v < .4 else 120.5 + .8 * math.sin(9 * u + 6 * v)), 14, 10, 'Wool', (.30, .28, .24), size=(34, 36))
    m.at((2, 14, 120.2)); m.lathe([[3.8, 0], [4.1, .5], [4.1, 9.4], [3.8, 9.5], [3.6, 1], [.1, .8]], 'Enamel', (.70, .68, .60), seg=18, cap=False); m.lathe([[3.7, 6.6], [.1, 6.6]], 'Plain', (.03, .014, .007), seg=14, cap=False); m.tube([(3.9, 0, 8), (6.6, 0, 7.4), (6.4, 0, 3), (3.9, 0, 2.4)], .5, 'Enamel', (.7, .68, .6), seg=6); m.at()

# ---------------------------------------------------------------- what stands about
def tyre():
    """Zero is its middle, lying flat, 66 across and 21 high."""
    m = Model('Garage_Tyre'); P = [(21, 3.4), (20.4, 1.4), (22, .2), (26, 0), (30, 1), (32, 3), (33, 4.6), (33.2, 6.4), (32.4, 6.6), (32.4, 7.4), (33.4, 7.6), (33.6, 10.2), (32.6, 10.3), (32.6, 11)]; P = P + [(r, 21 - z) for r, z in P[::-1][1:]] + [(27, 17), (26.4, 10.5), (27, 4), (21, 3.4)]; n = 54
    def f(u, v): i = int(round(v * (len(P) - 1))); r, z = P[i]; j = int(round(u * n)); return ((r - (.9 if r > 31.5 and j % 3 == 0 else 0)) * math.cos(2 * math.pi * j / n), (r - (.9 if r > 31.5 and j % 3 == 0 else 0)) * math.sin(2 * math.pi * j / n), z)
    m.sheet(f, n, len(P) - 1, 'Plain', RUB, size=(200, 90)); m.tube([(27.5 * math.cos(t), 27.5 * math.sin(t), -.1) for t in np.linspace(0, 6.283, 41)[:-1]], .35, 'Plain', RUB, closed=True, seg=4)
def rack():
    m = Model('Garage_Rack'); G = 'Enamel', (.12, .20, .30)        # zero: its middle, at the wall (y 0, the room is at -y); two floors of standing tyres
    for x in (-125, 0, 125): [m.box((x - 2, y - 2, 0), (x + 2, y + 2, 178), *G, bevel=.4) for y in (-8, -52)]; [m.box((x - 1.5, -52, z), (x + 1.5, -8, z + 3), *G, bevel=.3) for z in (14, 100, 174)]
    for z in (16, 102): [m.tube([(-127, y, z), (127, y, z)], 2.0, *G, seg=8) for y in (-16, -44)]
def drum():
    for n, c, l in (('A', (.05, .11, .19), 1), ('B', (.20, .10, .05), 0)):
        m = Model('Garage_Drum' + n); r = 28.6; m.lathe([[r - 1, 0], [r + .6, .4], [r + .6, 1.8], [r, 2.4], [r, 28], [r + 1.2, 29.4], [r, 30.8], [r, 57], [r + 1.2, 58.4], [r, 59.8], [r, 85], [r + .6, 85.6], [r + .6, 87.6], [r - .6, 87.8], [r - .8, 85.8], [.1, 85.8]], 'Enamel', c, seg=36, cap=False); m.tube([(16, 6, 85.6), (16, 6, 87.4)], 3.2, 'Steel', (.5, .5, .5), seg=12); m.tube([(-18, -4, 85.6), (-18, -4, 87)], 1.8, 'Steel', (.5, .5, .5), seg=10)
        if l: wrap(m, r + .2, 32, 56, 'drum', 1.15, math.pi, 12)
        else: m.tube([(16, 6, 87), (16, 6, 128)], 1.8, 'Steel', (.5, .5, .5), seg=10); m.tube([(16, 6, 118), (4, 2, 118), (0, 0, 114)], 1.6, 'Steel', (.5, .5, .5), seg=8); m.tube([(16, 6, 128), (18, 7, 131), (40, 16, 124)], .9, 'Steel', (.4, .4, .4), seg=6); m.tube([(16, 6, 122), (16, 6, 130)], 3, 'Enamel', RED, seg=12)
def hoist():
    """A folding engine crane. Zero between its rear wheels, its legs and boom to +x."""
    m = Model('Garage_Hoist'); O = 'Enamel', (.46, .15, .02)
    m.box((-6, -42, 10), (6, 42, 18), *O, bevel=.8); [m.box((0, s * 34 - 4, 10), (128, s * 34 + 4, 17.5), *O, bevel=.8) for s in (-1, 1)]; [m.tube([(x, s * 34 - 2, 5.4), (x, s * 34 + 2, 5.4)], 5.4, 'Steel', (.34, .34, .34), seg=16) or m.box((x - 3, s * 34 - 3.4, 6), (x + 3, s * 34 + 3.4, 11), 'Steel', (.4, .4, .4), .4) for x in (0, 122) for s in (-1, 1)]
    m.box((-6, -5, 16), (4, 5, 152), *O, bevel=.8); [m.tube([(-4, s * 38, 18), (-1, s * 5, 92)], 1.8, *O, seg=7) for s in (-1, 1)]
    a = 16; m.at((-2, 0, 148), (0, -a, 0)); m.box((-8, -4, -4), (92, 4, 5), *O, bevel=.7); m.box((60, -3, -2.8), (132, 3, 3.6), 'Steel', (.4, .4, .4), .5); [m.tube([(x, -4.6, .5), (x, 4.6, .5)], 1.2, 'Steel', (.7, .7, .7), seg=7) for x in (0, 40, 84)]; m.at()
    q = math.radians(a); at = lambda d, h=0: (-2 + d * math.cos(q) - h * math.sin(q), 0, 148 + d * math.sin(q) + h * math.cos(q)); e = at(42, -5); m.tube([(5, 0, 84), tuple(np.add((5, 0, 84), np.subtract(e, (5, 0, 84)) * .62))], 4.2, 'Plain', (.05, .05, .055), seg=14); m.tube([(5, 0, 84), e], 2, 'Chrome', seg=10); m.box((3, -4, 78), (9, 4, 86), *O, bevel=.6)
    x, _, z = at(130); n = 16
    for i in range(n): c = z - 4 - i * 3.6; m.tube([(x + (1.0 if i % 2 else 0) * s, (0 if i % 2 else 1.0) * s, c + dz) for s, dz in ((1, 1.4), (1, -1.4), (0, -2.6), (-1, -1.4), (-1, 1.4), (0, 2.6))], .42, 'Steel', (.5, .5, .5), closed=True, seg=5)
    b = z - 4 - n * 3.6; m.tube(curve([(x, 0, b + 1), (x, 0, b - 4), (x + 3.4, 0, b - 8), (x + 1, 0, b - 12), (x - 3.4, 0, b - 9.4), (x - 3.8, 0, b - 6)], 4), curve([1.1, 1.2, 1.3, 1.4, 1.1, .3], 4), 'Steel', (.45, .45, .45), seg=8)
def creeper():
    m = Model('Garage_Creeper'); [m.box((-52, y, 7), (52, y + 9.4, 9), 'Pine', (.52, .36, .22), .5, along=0) for y in (-20, -10, 0.4, 10.6)]; [m.box((x - 3, -21, 5), (x + 3, 21, 7), 'Pine', (.4, .3, .2), .4, along=1) for x in (-42, 0, 42)]; [m.tube([(x, y - 1.3, 2.6), (x, y + 1.3, 2.6)], 2.6, 'Plain', DARK, seg=12) for x in (-42, 0, 42) for y in (-17, 17)]; m.box((-52, -16, 9), (-28, 16, 14), 'Plain', (.05, .05, .055), 2, seg=3)
def reel():
    """An air hose on a drum, for the wall at y 0; the room is at +y. Its end hangs down."""
    m = Model('Garage_Reel'); G = 'Enamel', RED; m.box((-16, 0, -16), (16, 1.4, 20), 'Steel', (.4, .4, .4), .4); [m.box((s * 13 - 1, 0, -6), (s * 13 + 1, 24, 6), 'Steel', (.4, .4, .4), .4) for s in (-1, 1)]
    for s in (-1, 1): m.at((s * 11, 22, 0), (0, 90, 0)); m.lathe([[24, -.5], [24.6, 0], [24, .5], [6, .5]], *G, seg=30); m.at()
    for k in range(3):
        for j in range(4 if k < 2 else 2): x = -7.6 + j * 5 + 1.2 * k; r = 13 + 3 * k; m.tube([(x + .5 * math.sin(t), 22 + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 6.283, 29)[:-1]], 1.45, 'Plain', (.30, .05, .02), closed=True, seg=6)
    m.tube(curve([(4, 41, 0), (5, 42, -30), (4, 40, -90), (6, 34, -170), (2, 30, -214), (-20, 36, -223), (-46, 52, -224), (-40, 80, -224), (-10, 78, -224)], 6), 1.45, 'Plain', (.30, .05, .02), seg=7); m.tube([(-10, 78, -224), (-2, 78, -224), (4, 78, -223)], [1.8, 1.6, .8], 'Steel', (.7, .6, .35), seg=8)
def belts():
    """A board with pegs and the belts on them. Zero: the wall at y 0, the room at +y; read looking towards -y."""
    m = Model('Garage_Belts'); m.box((-86, 0, -4), (86, 2.2, 8), 'Pine', (.5, .4, .3), .5, along=0); rr = random.Random(4)
    for i in range(9):
        x = -76 + 19 * i; m.tube([(x, 2, 2), (x, 12, 3), (x, 13, 5)], .7, 'Steel', (.6, .6, .6), seg=6)
        for j in range((3, 2, 4, 0, 2, 3, 1, 0, 2)[i]):
            l, w, y = 32 + 9 * (i % 4) + 3 * j, 5.5 + 1.2 * (i % 3) + .8 * j, 3.6 + 2.1 * j; a = rr.uniform(-.06, .06); P = [(w * math.sin(t) * (1 - .25 * math.cos(t)), -l + l * math.cos(t)) for t in np.linspace(0, 6.283, 25)[:-1]]; m.tube([(x + p + a * q, y + .5 * math.sin(3 * p), 3.2 + q) for p, q in P], .85, 'Plain', RUB, closed=True, seg=5)
    [C(m, [(-66 + 38 * i - 6 + a, 2.45, 2 + b) for a, b in ((0, -2.8), (12, -2.8), (12, 2.8), (0, 2.8))], 'belt', (SPOT['belt'][0], SPOT['belt'][3] - (i + 1) * (SPOT['belt'][3] - SPOT['belt'][1]) / 4, SPOT['belt'][2], SPOT['belt'][3] - i * (SPOT['belt'][3] - SPOT['belt'][1]) / 4)) for i in range(4)]
def hung():
    m = Model('Garage_Boards'); x = L - .5
    onx(m, x, 82, 282, 290, 72.5, 'name'); m.box((L - 2.4, 196, 132), (L, 300, 220), 'Pine', (.4, .3, .2), .6); onx(m, L - 2.7, 248, 176, 98, 82, 'jobs'); m.box((L - 7, 210, 129), (L, 286, 132), 'Pine', (.4, .3, .2), .4); m.tube([(L - 5, 230, 132.8), (L - 5, 237, 132.8)], .6, 'Plain', WHITE, seg=6)
    for y in (-W + 13.6,): m.box((315, y - .2, 150), (345, y + .8, 176), 'Plain', DARK, .1); ony(m, y + 1, 330, 163, 28, 21, 'photo')
    m.box((190, W - 1.4, 150), (252, W, 212), 'Plain', DARK, .2); ony(m, W - 1.7, 221, 181, 58, 58, 'rates', -1); m.box((280, W - .8, 160), (302, W, 171), 'Plain', DARK, .1); ony(m, W - 1.1, 291, 165.5, 21, 10, 'plate', -1, 2)
    for i in range(7): C(m, [(L - .45, -110 + 80 * i, .5), (L - .45, -30 + 80 * i, .5), (L - .45, -30 + 80 * i, 15), (L - .45, -110 + 80 * i, 15)], 'grime') if i > 3 else None
    for i in range(6): C(m, [(120 + 100 * i, -W + .45, .5), (20 + 100 * i, -W + .45, .5), (20 + 100 * i, -W + .45, 19), (120 + 100 * i, -W + .45, 19)], 'grime'); C(m, [(350 + 100 * i, W - .45, .5), (450 + 100 * i, W - .45, .5), (450 + 100 * i, W - .45, 19), (350 + 100 * i, W - .45, 19)], 'grime')
def cones():
    m = Model('Garage_Cone'); m.box((-17, -17, 0), (17, 17, 2.4), 'Plain', (.05, .05, .05), 1); m.lathe([[12.4, 2.4], [8.6, 22], [8.6, 22], [5.6, 37], [5.6, 37], [2.6, 51], [1.4, 51.4]], 'Plain', (.55, .12, .02), seg=20); m.lathe([[8.8, 22], [5.8, 37]], 'Plain', (.7, .7, .68), seg=20, cap=False)
    m = Model('Garage_Jack'); m.box((-34, -9, 5), (24, -6, 15), 'Enamel', RED, .7); m.box((-34, 6, 5), (24, 9, 15), 'Enamel', RED, .7); m.box((-30, -6, 8), (-8, 6, 17), 'Enamel', RED, 1); [m.tube([(x, s * 11 - 2, 4), (x, s * 11 + 2, 4)], 4, 'Steel', (.4, .4, .4), seg=14) for x in (-30, 20) for s in (-1, 1)]; m.tube([(-4, 0, 12), (18, 0, 19)], 3, 'Enamel', RED, seg=8); m.box((12, -6, 18), (25, 6, 21), 'Steel', (.4, .4, .4), .8); m.tube([(-30, 0, 15), (-58, 0, 62), (-76, 0, 92)], 1.5, 'Steel', (.5, .5, .5), seg=8); m.tube([(-76, 0, 92), (-84, 0, 105)], 2.2, 'Plain', DARK, seg=8)

def build():
    shell(); roof(); doors(); floor(); blown(); office(); lift(); worklamp(); bench(); vice(); benchthings(); pegboard(); chest(); tyre(); rack(); drum(); hoist(); creeper(); reel(); belts(); hung(); cones(); yard(); fallen()
    if sys.argv[1:2] == ['look']: flakes(); car_for_size()
    place('Garage_Yard'); place('Garage_FallenSign', (-196, -330, 30), 24, 'fallen_sign'); [place('Garage_Fir', (x, y, -10 - 25 * (i % 3)), 50 * i) for i, (x, y) in enumerate(((-690, -170), (-830, -20), (-700, 130), (-860, -330), (-780, 300), (-690, 470)))]
    for n in ('Shell', 'Roof', 'Marks', 'Water', 'Snow', 'Office', 'OfficeGlass', 'OfficeThings', 'OfficeTop', 'LiftTop', 'Bench', 'BenchThings', 'Tools', 'Boards'): place('Garage_' + n)
    place('Garage_RollerUp', (0, -245, 0), 0, 'roller_door'); place('Garage_RollerShut', (0, 245, 0), 0, 'roller_shut'); place('Garage_SideDoor', id='side_door'); place('Garage_OfficeDoor', (OX + 5, -247.4, 0), 0, 'office_door')
    place('Garage_LiftPost', (LIFT[0], POSTS[0], 0)); place('Garage_LiftPost', (LIFT[0], POSTS[1], 0), 180); place('Garage_WorkLamp', (603, 153, 128), 0, 'work_lamp'); place('Garage_Starter', (620, 88, 0), 20)
    place('Garage_Vice', (946, -14, 89.2), 8); place('Garage_Chest', (962, 232, 0), 0); place('Garage_Rack', (800, W, 0)); place('Garage_Hoist', (888, 388, 0), 264); place('Garage_Creeper', (400, 300, 0), 24); place('Garage_Reel', (420, -W, 226)); place('Garage_Belts', (560, -W, 214)); place('Garage_Jack', (842, 52, 0), 24); place('Garage_Cone', (30, -58, 0), 12)
    r = random.Random(9); rim = [(610, -408, 5), (532, -412, 4), (470, -404, 1), (960, 408, 3), (890, -106, 0)]
    for x, y, n in rim: [place('Garage_Tyre', (x + r.uniform(-3, 3), y + r.uniform(-3, 3), 21.1 * i), r.uniform(0, 360)) for i in range(n)]
    [place('Garage_Tyre', (820 + 6 * i, -390 + 4 * i, 250 + 21.1 * i), 40 * i) for i in range(3)]
    for z in (19, 105): [place('Garage_TyreStand', (694 + 26.4 * i + r.uniform(-1, 1), W - 30, z + 33), 0) for i in range(9) if (z, i) not in ((105, 6), (105, 7), (19, 2))]
    place('Garage_DrumA', (380, 410, 0), 60); place('Garage_DrumB', (446, 414, 0), 160); place('Garage_DrumA', (512, 416, 0), 95)
def stand():
    """The same tyre, standing across x."""
    a, m = MODELS['Garage_Tyre'], Model('Garage_TyreStand'); a.bm.verts.index_update(); uv = a.uv
    m.add([(v.co.z - 10.5, v.co.x, v.co.y) for v in a.bm.verts], [[v.index for v in f.verts] for f in a.bm.faces], 'Plain', RUB, uv=[[tuple(l[uv].uv) for l in f.loops] for f in a.bm.faces], smooth=True)
_t = tyre
def tyre(): _t(); stand()

WARM, WORK_, COLD = (1, .64, .34), (1, .82, .60), (.42, .58, 1.0)
SKY = (.0022, .0042, .0095)
GAME_LIGHTS = [light((777, -341, 97), 26, 950, WARM, .5, True), light((820, -270, 170), 8, 340, WARM, .1),
               light((606, 153, 126), 42, 1050, WORK_, .6, True), light((440, 190, 225), 9, 520, (1, .80, .58), .1), light((440, -150, 192), 12, 460, (1, .80, .60), .1), light((640, -60, 200), 5, 360, (1, .76, .50), .1), light((190, -110, 185), 5, 330, (1, .84, .66), .1),       # the last one is for the faces that are near the first camera
               light((-240, -245, 290), 46, 760, COLD, .8, True, to=[240, -230, 0], cone=40), light((-120, -270, 240), 6, 520, COLD, .8), light((880, 110, 225), 10, 400, (.95, .88, .76), .1), light((520, 20, 120), 24, 460, WORK_, .05, to=[640, -160, 0], cone=32),       # along the boot prints from the lift to the office
               light((110, 40, 205), 4.5, 400, (.86, .86, 1.0), .1), light((300, 20, 262), 9, 420, (.74, .84, 1.0), .1)]       # the last one finds the back and the side of the car
STAGE = {'on': True, 'origin': [0, 700000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'vehicles': [{'v': 'sedan', 'at': [560, 245], 'yaw': 0, 'z': 154}], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [345, -250],
         'spots': [{'at': p} for p in ([260, -205], [165, -203], [238, -299], [405, -325], [98, -160], [165, -370], [95, -270], [330, -380])],
         'shots': [{'from': [34, -63, 138], 'look': [600, -16, 246], 'fov': 68}, {'from': [352, 262, 122], 'look': [606, 146, 150], 'fov': 58}, {'from': [530, -40, 148], 'look': [212, -272, 146], 'fov': 64}, {'from': [60, 84, 150], 'look': [700, -70, 172], 'fov': 62}],
         'trees': {'seed': 41, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1364, 1914, 1364]], 'clear': []}, 'dry': [[-14, -464, -20, 1014, 464, 440]], 'sound': {'wind': .35}}
# the car on the lift is one of the game's own (data/scenes.json, cars): 484 long, 190 wide, 180 high, zero on the ground under its middle; its sills lie on the pads at 178
EXTRA = [((545, -262), 172, None)]
SHOTS = {'bay': ((130, -215, 150), (-196, -330, 116), 62, .9), 'near_bench': ((845, 20, 150), (985, 10, 120), 66, .9), 'near_office': ((640, -330, 150), (800, -330, 110), 62, .5), 'near_lift': ((430, 150, 150), (590, 300, 130), 66, .5), 'steps': ((560, 60, 150), (690, -190, 20), 62, .5), 'front': ((560, -60, 160), (0, 10, 150), 84, .9), 'right': ((400, -100, 160), (800, 450, 120), 74, .9), 'left': ((330, 100, 160), (560, -450, 130), 70, .9), 'top': ((60, -400, 180), (900, 300, 330), 80, 1.0), 'jobs': ((860, 190, 160), (1000, 230, 160), 60, .9), 'inside': ((985, -200, 160), (740, -350, 90), 74, .4)}
run(globals())
