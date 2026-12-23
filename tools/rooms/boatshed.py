"""A boat shed that stands half over a frozen lake. x 0 (the double doors) to 1000 (the doors to the ice), y -300 to 300, walls 340, ridge 520
along x. python boatshed.py look cam0,near_hole
What happened: a hole was cut in the floor to measure the ice. The board by the door has the measures; from the 17th on there is no end to
it. A rope goes from the winch post down through the ice and it is taut. The jackets are laid out in the boat, a seat for everybody and one more (dark).
The boat is the MARTHA ANN of tools/vehicles/boat.py, its lines are taken from there."""
from stopkit import *
from farmhouse import shade, framed, lantern, puddle, boot
from garage import prints, vice
from cottage import boards, paddle, canoe
from back_room import rename
from boatshed_signs import SPOT
kit.GLOW.clear()
NAME, EVENTS, OUT = 'boatshed', ['p_boatshed_*'], (-14, -314, 1014, 314)
L, W, H, RIDGE = 1000, 300, 340, 520
GLOWS = {'BoatLamp': ((.78, 1.0, .84), 40.0), 'BoatDeep': ((.006, .036, .042), .14), 'BoatNight': ((.12, .24, .46), .40), 'BoatFlame': ((1.0, .58, .22), 18.0)}
DARK, IRON, RUST, ROPE = (.022, .022, .024), (.05, .05, .052), (.30, .17, .10), (.56, .46, .30)
WALL, POST, FLOOR, BLUE, RED, WHITE = (.62, .76, .82), (.42, .42, .41), (.60, .64, .64), (.050, .125, .185), (.26, .035, .025), (.62, .63, .58)
HOLE = (470, 572, -150, -48); BOAT = (650, 104, 50); GAP = 11
top = lambda y: H + (RIDGE - H) * (1 - abs(y) / W)
C, onx, ony, flat_, wrap = prints('Boat', SPOT)

# ---------------------------------------------------------------- the building
def floor():
    """Boards along x, sawn through for the hole; below it posts, black water long since hard, and what light there is under the ice."""
    m = Model('Boat_Floor'); P_ = 160 / 12; r = random.Random(3); xs = sorted({*np.linspace(0, L, 37), HOLE[0], HOLE[1]}); y0, y1 = -18 * P_ - 60, 18 * P_ + 60; ys = [-W + i * (2 * W / 45) for i in range(46)]; a, b, c, d = HOLE; c, d = ys[min(range(46), key=lambda i: abs(ys[i] - c))], ys[min(range(46), key=lambda i: abs(ys[i] - d))]
    V = [(x, y, 0) for x in xs for y in ys]; n = len(ys); F = [[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(len(xs) - 1) for j in range(n - 1) if not (a <= (xs[i] + xs[i + 1]) / 2 <= b and c <= (ys[j] + ys[j + 1]) / 2 <= d)]
    m.add(V, F, 'Planks', FLOOR, shift=(0, 0)); wet = lambda x, y: math.exp(-(max(0, max(a - x, x - b, c - y, y - d)) / 46) ** 2)
    shade(m, 0, lambda x, y, z: (.50 + .50 * min(1, max(0, min(x + 20, L - x, y + W, W - y)) / 60)) * (.86 + .22 * math.exp(-(min(abs(y + 20 - .1 * x), math.hypot(x - 420, y + 210)) / 60) ** 2)) * (1 - .52 * wet(x, y)) * (1 + .06 * math.sin(x * .13) * math.sin(y * .17)))
    for i in range(8):      # sawn ends, none like the next
        y = c + (d - c) * i / 8; q = (d - c) / 8
        for x, s in ((a, 1), (b, -1)): m.box((x - s * 2, y + .4, -5), (x + s * r.uniform(.4, 5), y + q - .4, .12), 'Pine', (.50, .48, .43), .3, along=0)
    for y, s in ((c, -1), (d, 1)): m.box((a - 2, y + s * 2, -5), (b + 2, y, .1), 'Pine', (.36, .36, .34), 0, along=0); m.box((a - 60, y + s * 14, -22), (b + 60, y + s * 4, -5), 'Pine', (.26, .26, .25), .6, along=0)
    m.box((-14, -182, -4), (2, 182, .8), 'Pine', POST, .5, along=1); m.box((L - 2, -192, -4), (L + 14, 192, .8), 'Pine', POST, .5, along=1)
    for x in (a - 40, b + 40): m.tube([(x, -170, -60), (x, -170, -5)], 9, 'Pine', (.22, .23, .22), seg=10); m.tube([(x, -20, -60), (x, -20, -5)], 9, 'Pine', (.22, .23, .22), seg=10)
    k = Model('Boat_Ice'); x0, x1, y0, y1, z = a - 90, b + 90, c - 80, d + 80, -44; m2 = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; k.add([(x, y, q - 9) for x, y, q in m2], [[0, 1, 2, 3]], 'BoatDeep'); C(k, [(x0, y1, z - 1), (x0, y0, z - 1), (x1, y0, z - 1), (x1, y1, z - 1)], 'ice'); k.add(m2, [[0, 1, 2, 3]], 'Glass')
    [k.box(p, q, 'Plain', (.012, .016, .018), 0) for p, q in (((x0 - 6, y0 - 6, -60), (x0, y1 + 6, -5)), ((x1, y0 - 6, -60), (x1 + 6, y1 + 6, -5)), ((x0, y0 - 6, -60), (x1, y0, -5)), ((x0, y1, -60), (x1, y1 + 6, -5)), ((x0 - 6, y0 - 6, -66), (x1 + 6, y1 + 6, -60)))]
    rr = np.random.default_rng(5)       # what was chopped out lies on it, and where the rope goes in the ice has closed
    for _ in range(26): x, y = rr.uniform(a - 4, b + 4), rr.uniform(c - 6, d + 6); s = rr.uniform(1.5, 6); k.at((x, y, z + s * .4), tuple(rr.uniform(-40, 40, 3))); k.box((-s, -s * .7, -s * .4), (s, s * .7, s * .4), 'Snow', (.26, .36, .39), .5, seg=1)
    k.at((515, -98, z)); k.lathe([[15, .1], [13, 2.4], [8, 2.6], [5, .6], [.1, .3]], 'Snow', (.12, .20, .22), seg=18, cap=False); k.at(); return m
def shell():
    m = Model('Boat_Shell'); f, b = [(-180, 180, 0, 292)], [(-190, 190, 0, 300)]; gab = lambda y: top(y) + 8
    for s in (-1, 1): wall(m, 1, min(s * (W + 4), s * (W + 14)), max(s * (W + 4), s * (W + 14)), -14, L + 14, H + 6, [], 'Planks', WALL, along=0)
    wall(m, 0, -14, -4, -W - 4, W + 4, gab, f, 'Planks', WALL, along=1); wall(m, 0, L + 4, L + 14, -W - 4, W + 4, gab, b, 'Planks', WALL, along=1)
    shade(m, 0, lambda x, y, z: (.45 + .55 * min(1, max(0, z) / 70)) * (1 - .30 * min(1, max(0, z - 250) / 200)))
    n0 = len(m.bm.faces)
    for x in (3, 100, 200, 300, 400, 500, 600, 700, 800, 900, 997):
        for s in (-1, 1): m.box((x - 4, s * (W + 4), 0), (x + 4, s * (W - 7), H - 6), 'Pine', POST, .7, along=2)
    for s in (-1, 1): m.box((0, s * (W + 4), 0), (L, s * (W - 6), 12), 'Pine', POST, .7, along=0); m.box((0, s * (W + 4), H - 8), (L, s * (W - 8), H + 5), 'Pine', POST, .7, along=0); [m.box((x0 + 4.3, s * (W + 4), 168), (x1 - 4.3, s * (W - 5), 175), 'Pine', POST, .6, along=0) for x0, x1 in zip((3, 100, 200, 300, 400, 500, 600, 700, 800, 900), (100, 200, 300, 400, 500, 600, 700, 800, 900, 997))]
    for x, q, zt in ((-4, 180, 292), (L + 4, 190, 300)):
        e = 1 if x < 0 else -1
        for y in (-q - 7, q + 7): m.box((x, y - 7, 0), (x + e * 13, y + 7, top(y) - 8), 'Pine', POST, .9, along=2)
        m.box((x, -q - 14, zt), (x + e * 13.6, q + 14, zt + 16), 'Pine', POST, .9, along=1); [m.box((x, y - 4, zt + 16), (x + e * 10, y + 4, top(y) - 8), 'Pine', POST, .7, along=2) for y in (-120, -60, 0, 60, 120)]
        for s in (-1, 1): m.box((x, s * (q + 14), 0), (x + e * 10, s * W, 12), 'Pine', POST, .7, along=1); m.box((x, s * (q + 14), 168), (x + e * 9, s * W, 175), 'Pine', POST, .7, along=1); m.box((x, s * 246 - 4, 0), (x + e * 9.6, s * 246 + 4, top(246) - 8), 'Pine', POST, .7, along=2)
    k = (RIDGE - H) / W
    for s in (-1, 1):
        m.sheet(lambda u, v, s=s: (-14 + u * (L + 28), s * (W + 14) * (1 - v), RIDGE + 9 - k * (W + 14) * (1 - v)), 20, 8, 'Planks', tuple(.72 * c for c in WALL), size=(L + 28, 366), smooth=False); m.extrude([(s * (W + 24), H - 6), (s * (W + 24), H + 6), (0, RIDGE + 22), (0, RIDGE + 9)], 0, -20, L + 20, 'Plain', DARK)
        for i in range(17): x = 25 + 59.4 * i; m.extrude([(s * (W + 4), H + 2), (s * (W + 4), H - 11), (s * 1, RIDGE - 12), (s * 1, RIDGE + 5), (s * (W + 4), H + 6)], 0, x - 3, x + 3, 'Pine', POST)
    m.box((-4, -2, RIDGE - 18), (L + 4, 2, RIDGE + 6), 'Pine', POST, .5, along=0)
    for x in (200, 400, 600, 800): [m.box((x + d - 3, -W - 2, H - 20), (x + d + 3, W + 2, H - 2), 'Pine', POST, .8, along=1) for d in (-7.4, 7.4)]; m.box((x - 4, -5, H - 14), (x + 4, 5, RIDGE - 8), 'Pine', POST, .8, along=2)
    # rails of the slip, on sleepers, out below the back doors
    for y in (BOAT[1] - 44, BOAT[1] + 44): m.box((320, y - 3.4, 0), (L + 12, y + 3.4, 2), 'Steel', (.34, .25, .20), .3); m.box((320, y - 1.2, 2), (L + 12, y + 1.2, 7), 'Steel', (.34, .25, .20), .3); m.box((320, y - 2.6, 6.4), (L + 12, y + 2.6, 9), 'Steel', (.46, .40, .36), .6)
    return m
def doors():
    for n, room, w, h in (('DoorA', 1, 177, 288), ('DoorB', -1, 177, 288), ('LakeA', -1, 190 - GAP / 2, 296), ('LakeB', 1, 190 - GAP / 2, 296)): boards('Boat_' + n, w, h, (.13, .25, .32), room, 11)
    m = Model('Boat_Chain'); c = curve([(L - 6, -26, 128), (L - 12, -10, 118), (L - 12.5, 6, 116), (L - 6, 24, 127)], 5)       # it lets the doors open a hand's width
    for i, (p, q) in enumerate(zip(c, c[1:])): p, q = Vector(p), Vector(q); d = (q - p).normalized(); s = d.cross(Vector((0, 0, 1))).normalized() if i % 2 else Vector((0, 0, 1)); e = p.lerp(q, .5); m.tube([e + d * 3.0 * math.cos(t) + s * 1.3 * math.sin(t) for t in np.linspace(0, 6.2832, 11)[:-1]], .42, 'Steel', (.45, .42, .40), seg=5, closed=True)
    [m.tube(curve([(L - 1, y, 131), (L - 7, y, 131), (L - 7, y, 124), (L - 1, y, 124)], 3), .8, 'Steel', (.4, .36, .33), seg=6) for y in (-27, 25)]; m.box((L - 15.4, -6, 106), (L - 11.6, 1, 114), 'Steel', (.56, .46, .28), .8); m.tube(curve([(L - 13.4, -5, 113), (L - 13.4, -5, 118), (L - 13.4, 0, 118), (L - 13.4, 0, 113)], 3), .55, 'Steel', seg=6)
def outside():
    """The lake through the gap, and the yard through the door that is ajar."""
    m = Model('Boat_Lake'); q = np.random.default_rng(4).uniform(0, 6.3, 6); m.sheet(lambda u, v: (L + 14 + 900 * u, -420 + 840 * v, -20 + 3 * math.sin(9 * u + q[0]) * math.sin(11 * v + q[1]) + 1.2 * math.sin(37 * u + 21 * v)), 26, 24, 'Snow', (.8, .9, 1), size=(900, 840)); m.add([(1900, -900, -40), (1900, 900, -40), (1900, 900, 700), (1900, -900, 700)], [[0, 1, 2, 3]], 'BoatNight')
    r = random.Random(6); [flat_(m, 1040 + 34 * i, (-4 if i % 2 else 12) + 2 * math.sin(i), -14.6, 11, 25, 'foot', r.uniform(-7, 7), i % 2 == 0) for i in range(16)]
    y = Model('Boat_Yard')
    def h(x, yy): return -7 + 3 * math.sin(x * .02 + q[2]) * math.sin(yy * .025 + q[3]) + 1.4 * math.sin(x * .07 + yy * .04) + (95 + 25 * math.sin(yy * .012 + q[4])) * math.exp(-((x + 420) / 95) ** 2) * (1 - .8 * math.exp(-((yy - 60) / 60) ** 2))
    y.sheet(lambda u, v: (lambda x, yy: (x, yy, h(x, yy) - 40 * max(0, .06 - u) * 9))(-640 + 626 * u, -520 + 1040 * v), 44, 60, 'Snow', (.84, .90, 1), size=(626, 1040))
    f_ = Model('Boat_Fir'); f_.tube([(0, 0, -20), (0, 0, 420)], [10, 2], 'Pine', (.10, .09, .08), seg=6); n = 22; r = random.Random(3)
    for k in range(8):
        z, a = 60 + 46 * k, 120 * (1 - k / 8.6) ** .85; j = [r.uniform(.72, 1.1) for _ in range(n + 1)]; j[n] = j[0]
        for up, c, e in ((0, (.020, .032, .034), 1), (4, (.34, .44, .54), .74)): f_.sheet(lambda u, v: (lambda i, t: ((4 + a * e * j[i] * (1 if i % 2 else .62) * v) * math.cos(t), (4 + a * e * j[i] * (1 if i % 2 else .62) * v) * math.sin(t), z + 54 * (1 - v) ** 1.4 - (14 if i % 2 else 2) * v * v + up * (1 - .8 * v)))(int(round(u * n)), 2 * math.pi * u), n, 3, 'Snow' if up else 'Plain', c, size=(240, 130))
    s = Model('Boat_Blown'); ph = np.random.default_rng(3).uniform(0, 6.3, 4)
    def f(u, v): a = 2 * v - 1; reach = 92 + 26 * math.sin(3 * a + ph[0]) + 12 * math.sin(9 * a + ph[1]); x = -14 + (reach + 14) * u; yy = 58 + a * (62 + 26 * u); return (x, yy, 6 * (1 - u) ** 1.5 * (.4 + abs(a)) + .5 + .6 * math.sin(x * .2 + yy * .13) * math.sin(yy * .24) * u ** .5 - 1.9 * u ** 3 - 4 * max(0, abs(a) - .84))
    s.sheet(f, 26, 30, 'Snow', size=(110, 150)); [s.ball((r.uniform(60, 180), r.uniform(-60, 120), .2), (r.uniform(1, 3), r.uniform(1, 2.6), .7), 'Snow', seg=7, rings=4) for _ in range(26)]

# ---------------------------------------------------------------- the boat
BL = 520.
def hull(t, s, off=0.):
    """The lines of tools/vehicles/boat.py, in centimetres. t: 0 stern to 1 bow; s: -1 to 1 from gunwale to gunwale."""
    x = -2.6 + 5.2 * t; b = .86 * (1 - max(0, (t - .42) / .58) ** 2.5) * (1 - .10 * (1 - t) ** 2); k = .26 * max(0, (t - .62) / .38) ** 2.4 * 1.3; sh = .70 + .22 * max(0, t - .3) ** 1.7
    a = abs(s); st = (a * 5) % 1 if a < .999 else 1; lap = .013 * (1 - st) if off == 0 else 0; f = math.sin(a * math.pi / 2 * .96) ** (1.0 - .25 * (1 - t)) if a else 0; g = (1 - math.cos(a * math.pi / 2)) ** 1.05
    x += .30 * g * max(0, t - .72) / .28; y = b * f + (lap - off) * (.3 + .7 * a); z = k + (sh - k) * (.16 * a + .84 * g) - lap * .8 * (1 - a) + off * (1 - .6 * a); return (100 * x, 100 * math.copysign(max(0, y), s), 100 * z)
def boat():
    m = Model('Boat_Boat'); nt = 56; S = []
    for i in range(5): S += [i / 5 + 1e-4, i / 5 + .07, i / 5 + .14, i / 5 + .1999]
    S = [-s for s in (S + [1.0])[::-1]] + S + [1.0]; ns = len(S); WOOD = (1.25, 1.05, .9); IN = (.30, .37, .35); r = random.Random(1); V = [hull(i / nt, s) for i in range(nt + 1) for s in S]; lots = {}
    for i in range(nt):
        for j in range(ns - 1):
            s = (S[j] + S[j + 1]) / 2; a = abs(s); st = int(a * 5); c = RED if a < .40 else WHITE if a < .80 else BLUE; mat = 'Paint'
            if s > 0 and st == 2 and 20 <= i < 36: mat, c = 'Pine', (1.0, .84, .64)         # a new strake, not painted yet
            elif a < .8 and s > 0 and st == 1 and 24 <= i < 33: c = (.34, .30, .27)      # scraped
            lots.setdefault((mat, c), []).append([i * ns + j, i * ns + j + 1, (i + 1) * ns + j + 1, (i + 1) * ns + j])
    for (mat, c), F in lots.items(): m.add(V, F, mat, c, smooth=True, along=0, shift=(.1, .3))
    shade(m, 0, lambda x, y, z: (.80 + .2 * min(1, z / 30)) * (1 + .10 * math.sin(x * .09 + z * .2) * math.sin(x * .031)))
    V = [hull(i / nt, s, .022) for i in range(nt + 1) for s in S[::2] + [1.0]]; q = len(S[::2]) + 1; m.add(V, [[i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j] for i in range(nt) for j in range(q - 1)], 'Paint', IN, smooth=True)
    T = [hull(0, s) for s in np.linspace(-1, 1, 41)]; m.add([(-260, y, z) for _, y, z in T] + [(-256, y, z) for _, y, z in T], [list(range(41)), list(range(41, 82))[::-1], [40, 0, 41, 81]], 'Paint', BLUE); m.box((-264, -14, 34), (-260, 14, 66), 'Pine', WOOD, .6)
    for s in (-1, 1): m.tube([tuple(np.add(hull(t, s), (0, 0, 1))) for t in np.linspace(0, 1, 44)], 2.7, 'Wood', WOOD, seg=8); m.tube([tuple(np.add(hull(t, s, .022), (0, 0, -6))) for t in np.linspace(0, .97, 36)], 1.6, 'Wood', WOOD, seg=6)
    m.tube([tuple(np.add(hull(t, 0), (0, 0, -2))) for t in np.linspace(0, .97, 36)] + [tuple(np.add(hull(1, s), (1.4, 0, 0))) for s in np.linspace(.06, 1, 10)], 3.0, 'Paint', RED, seg=6)
    for t in np.arange(.06, .95, .06): m.tube([hull(t, s, .030) for s in np.linspace(-.96, .96, 19)], 1.3, 'Paint', IN, seg=5)
    for t, w, z in ((.10, 34, 44), (.40, 24, 43), (.66, 24, 47)): y = abs(hull(t, .74, .03)[1]) - .5; x = -260 + BL * t; m.box((x - w / 2, -y, z - 1.7), (x + w / 2, y, z + 1.7), 'Wood', WOOD, .8, along=1)
    for i in range(7): y = -36 + 12 * i; m.box((-205, y - 5.2, 14 + .7 * abs(i - 3) ** 1.3), (135, y + 5.2, 16 + .7 * abs(i - 3) ** 1.3), 'Wood', (1.0, .9, .8), .4, along=0)
    for s in (-1, 1): p = np.array(hull(.60, s)); m.tube([p, p + (0, 0, 8)], 2, 'Steel', (.5, .46, .40), seg=9); m.tube(curve([p + (-5, 0, 15), p + (-3.6, 0, 9.5), p + (3.6, 0, 9.5), p + (5, 0, 15)], 3), 1.0, 'Steel', (.5, .46, .40), seg=7)
    p = np.array(hull(.955, 0, .022)) * (1, 0, 1); m.tube([(236, 0, 62), (236, 0, 92)], 3, 'Wood', WOOD, seg=8); m.tube([(236, -8, 86), (236, 8, 86)], 1.2, 'Steel', (.5, .46, .4), seg=6)
    # the names: letters laid on the top strake
    u0, v0, u1, v1 = SPOT['bow']; k = 16
    for s in (-1, 1):
        # bow to +x: the letters run towards the bow on the +y side of the boat and towards the stern on the other
        G_ = [[tuple(np.add(hull(.70 + .22 * i / k, s * (.835 + .13 * j)), (0, s * .7, 0))) for j in (0, 1)] for i in range(k + 1)]; m.add([G_[i][j] for i in range(k + 1) for j in (0, 1)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(k)], 'Boat', uv=[[(U(i), v0), (U(i + 1), v0), (U(i + 1), v1), (U(i), v1)] for i in range(k) for U in [lambda e: u0 + (u1 - u0) * (e / k if s > 0 else 1 - e / k)]])
    C(m, [(-264.4, -31, 48), (-264.4, 31, 48), (-264.4, 31, 59), (-264.4, -31, 59)], 'port')
    # clamps on the new strake
    for t in (.40, .50, .60): p = np.array(hull(t, .60)); m.box(p + (-2, -1, -5), p + (2, 3, 7), 'Pine', (.7, .6, .5), .4); m.tube([p + (0, 1, 0), p + (0, 11, 0)], .8, 'Steel', seg=7); m.box(p + (-1.4, 6, -2), p + (1.4, 8, 34), 'Steel', (.35, .10, .06), .4)
    # a jacket on every place, dropped there: some flat, some on their side, some slumped; the straps lie on the foam
    O = (.55, .17, .035)
    def jacket(x, y, top_, rot, c=O, slump=0., wide=12):
        """Built standing, then let down until its lowest point over the bench (half as wide as `wide`) touches it. slump: how far it folds forward, in radians."""
        n0 = len(m.bm.verts); m.at((x, y, 0), rot)
        def B(p): px, py, pz = p; k = slump / 46; a = k * max(0, pz); return (px, py, pz) if not k else (px * math.cos(a) + (1 - math.cos(a)) / k, py + 2.5 * slump * math.sin(pz * .06), (-px * math.sin(a) + math.sin(a) / k) if pz > 0 else pz)
        ends = lambda v: max(0, 1 - (2 * v - 1) ** 8) ** .5; thick = lambda v: 5.2 * (.7 + .3 * abs(math.sin(9.4 * v)))
        [m.sheet(lambda u, v, s=s: B((4 + thick(v) * ends(v) * math.cos(6.2832 * u) - 3 * v, s * (8 + 6.8 * ends(v) * math.sin(6.2832 * u)), 2 + 42 * v)), 14, 14, 'Canvas', c, size=(40, 46)) for s in (-1, 1)]
        for h in (13, 29):
            v = (h - 2) / 42; P_ = []
            for q in np.linspace(-14.9, 14.9, 23): e = max(0, abs(q) - 8) / 6.95; P_.append((4 + thick(v) * max(0, 1 - e * e) ** .5 - 3 * v, q))
            V = [B((p + o, q, h + e)) for p, q in P_ for o, e in ((-.7, -1.4), (.35, -1.3), (.35, 1.3), (-.7, 1.4))]; m.add(V, [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(len(P_) - 1) for j in range(4)] + [[0, 1, 2, 3], [4 * len(P_) - 4 + j for j in range(4)]], 'Canvas', (.50, .48, .38)); p0 = 4 + thick(v) - 3 * v; k0 = len(m.bm.verts); V = [B((p0 + o, q, h + e)) for o in (0, 1.3) for q, e in ((-2.6, -2), (2.6, -2), (2.6, 2), (-2.6, 2))]; m.add(V, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'Plain', DARK)
        m.tube([B(p) for p in curve([(2, -8, 36), (-2, -7.4, 47), (-5, 0, 53), (-2, 7.4, 47), (2, 8, 36)], 4)], [4.0] * 17, 'Canvas', c, seg=9); m.at(); m.bm.verts.ensure_lookup_table(); N = m.bm.verts[n0:]; low = min(q.co.z for q in N if abs(q.co.x - x) < wide)
        for q in N: q.co.z += top_ - low
    # x, y, top of the bench, turned
    jacket(-208, -34, 45.7, (0, -86, 78), wide=17); jacket(-206, 30, 45.7, (0, 4, -20), slump=1.25, wide=17); jacket(-54, 2, 44.7, (0, -87, -84)); jacket(-52, 50, 44.7, (86, 0, 12), wide=12); jacket(80, 10, 48.7, (-84, 0, -8), wide=12); jacket(84, -40, 48.7, (0, 2, 14), slump=.6)
    jacket(176, 0, 40, (0, -8, 180), (.10, .13, .15)); return m
def blocks():
    """What it stands on: two stacks of timber below the keel and props against its sides."""
    m = Model('Boat_Blocks'); r = random.Random(8); T = lambda: (lambda g: (g, .97 * g, .92 * g))(r.uniform(.40, .62))
    for x, h in ((-150, 48), (110, 47)):
        for j in range(4): z = j * h / 4; [m.box((x + e - 7, -34, z), (x + e + 7, 34, z + h / 4 - .1), 'Pine', T(), .8, along=1) if j % 2 == 0 else m.box((x - 24, e * 1.6 - 7, z), (x + 24, e * 1.6 + 7, z + h / 4 - .1), 'Pine', T(), .8, along=0) for e in (-14, 14)]
        for s in (-1, 1):
            t = (x + 260) / BL; p = np.array(hull(t, s * .55)) + (0, 0, BOAT[2]); f = (x, p[1] + s * 34, 0); m.box((x - 14, f[1] - 14, 0), (x + 14, f[1] + 14, 4), 'Pine', T(), .5, along=0); m.tube([(x, f[1], 4), (x, p[1] + s * 3, p[2] - 6)], 4.4, 'Pine', T(), seg=4); d = np.array(hull(t, s * .62)) + (0, 0, BOAT[2]); m.add([(x + e, p[1] + s * 1 + q, p[2] - 7 + g) for e in (-15, 15) for q, g in ((0, -3), (s * 5, -3), ((d[1] - p[1]) + s * 5, d[2] - p[2] + 5), ((d[1] - p[1]) + s * .6, d[2] - p[2] + 6))], [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], 'Pine', T())
    m.at((-40, 118, 0)); trestle(m, 58, 90); m.at(); return m
def trestle(m, h, l):
    """A saw horse round m's own zero, along x."""
    o = m.M; T = (.62, .56, .48); m.box((-l / 2, -4.5, h - 6), (l / 2, 4.5, h), 'Pine', T, .7, along=0)
    for x in (-l / 2 + 10, l / 2 - 10):
        for s in (-1, 1): m.tube([(x + (3 if x > 0 else -3), s * 20, 0), (x, s * 5, h - 2)], 3.2, 'Pine', T, seg=4)
        m.box((x - 1.5, -13, h * .42), (x + 1.5, 13, h * .42 + 7), 'Pine', T, .4, along=1)
    m.M = o

# ---------------------------------------------------------------- the hole, the rope, the winch
def hole():
    """The rope from the winch post over a roller at the edge of the hole, straight down, into the ice."""
    m = Model('Boat_Winch'); P_ = 'Plain'; m.box((-16, -16, 0), (16, 16, 5), 'Pine', POST, .8); m.box((-9, -9, 5), (9, 9, 98), 'Pine', (.50, .48, .44), 1.2, along=2); [m.box((-8, s * 17, 58), (8, s * 14.6, 92), P_, IRON, .6) for s in (-1, 1)]; [m.box((-6, s * 9, 70), (6, s * 15, 76), P_, IRON, .5) for s in (-1, 1)]
    m.at((14, 0, 76), (90, 0, 0)); m.lathe([[12, -13], [12, -12], [6, -11.6], [6, 11.6], [12, 12], [12, 13]], P_, IRON, seg=24); [m.lathe([[q, z - 1.05], [q + .7, z], [q, z + 1.05]], 'Wool', ROPE, seg=20, cap=False) for q, n in ((6.6, 10), (8.4, 9)) for z in np.linspace(-10, 10, n)]; m.at(); m.box((8, -15, 72), (18, -13, 80), P_, IRON, .4); m.box((8, 13, 72), (18, 15, 80), P_, IRON, .4)
    m.tube([(14, -15, 76), (14, -20, 76), (14, -20, 98), (14, -31, 98)], 1.3, 'Steel', (.45, .40, .36), seg=7); m.tube([(14, -22, 98), (14, -31, 98)], 2.2, 'Wood', seg=10); m.tube([(2, 14, 88), (12, 14.4, 89)], 1.2, 'Steel', seg=6)
    n = Model('Boat_Rope'); a, b, c, d = HOLE; W_ = np.array((430., -98., 70.)); x = 522.
    # two saw horses over the hole with a bar between them, the rope over its block
    for y in (c - 24, d + 24): n.at((x, y, 0), (0, 0, 0)); trestle(n, 82, 74)
    n.at(); n.tube([(x, c - 34, 85.4), (x, d + 34, 85.4)], 3.4, 'Steel', (.40, .33, .28), seg=12); n.at((x, -98, 85.4), (90, 0, 0)); n.lathe([[8.4, -3], [8.6, -2.4], [6.4, -1.4], [6.2, 0], [6.4, 1.4], [8.6, 2.4], [8.4, 3]], P_, IRON, seg=22); n.at()
    def lay(p, q, k): p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); n.tube([p + (q - p) * t for t in (0, 1)], 1.15, 'Wool', ROPE, seg=8); d_ = (q - p) / l; o = np.cross(d_, (.3, 1, .2)); o /= np.linalg.norm(o); e = np.cross(d_, o); [n.tube([p + d_ * l * t + (o * math.cos(l * t * .55 + f) + e * math.sin(l * t * .55 + f)) * .75 for t in np.linspace(0, 1, int(l / 2.4))], .78, 'Wool', ROPE, seg=5) for f in (0, 2.094, 4.189)]
    lay((632, -98, 83), (x + 4.6, -98, 91.4), 0); lay((x - 6.9, -98, 86), (x - 6.9, -98, -44), 0); n.tube([(x - 6.9 * math.cos(t), -98, 85.4 + 6.9 * math.sin(t)) for t in np.linspace(2.2, 0, 8)], 1.6, 'Wool', ROPE, seg=8)
    n.at((x - 9.2, -98, 60), (0, 0, 12)); n.tube([(0, 0, 1), (.4, 1.4, -3)], .16, 'Wool', seg=4); n.box((.4, -5.4, -20), (.6, 5.4, -3), 'Plain', DARK, 0); C(n, [(.3, -5.4, -20), (.3, 5.4, -20), (.3, 5.4, -3), (.3, -5.4, -3)], 'tag'); n.at()
    t = Model('Boat_Tracks'); flat_(t, 521, -99, .25, 178, 178, 'salt', 8); r = random.Random(5)
    for i, (x, y, w) in enumerate(((610, -60, 80), (700, -30, 90), (800, -12, 80), (900, -4, 90), (440, -170, 70))): flat_(t, x, y, .16 + .01 * i, w, w * .8, 'wet', 40 * i)
    for i in range(12): x = 590 + 34 * i; flat_(t, x, -62 + 58 * min(1, i / 9) + (8 if i % 2 else -8), .30, 10.6, 24.6, 'foot', 7 + r.uniform(-8, 8), i % 2 == 0)      # bare and wet, from the hole to the doors
    for i in range(8): flat_(t, 30 + 30 * i, 40 - 9 * i + (9 if i % 2 else -9), .22, 11, 28, 'print', -14 + r.uniform(-8, 8), i % 2 == 0)
    [flat_(t, x, y, .2 + .01 * i, w, w, 'shave', 70 * i) for i, (x, y, w) in enumerate(((560, -215, 90), (640, -205, 110), (720, -222, 90), (660, 226, 120), (590, 232, 100)))]
def auger():
    """An ice auger with a crank. Zero is its tip; it stands up."""
    m = Model('Boat_Auger'); A = 'Steel', (.62, .20, .10); m.tube([(0, 0, 2), (0, 0, 118)], 1.4, 'Steel', (.5, .5, .5), seg=8); n = 90
    for k in range(1): m.add([(q * math.cos(t), q * math.sin(t), 4 + 62 * i / n + (0 if q > 5 else .6)) for i, t in enumerate(np.linspace(0, 6.2832 * 5, n + 1)) for q in (1.2, 8.6)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)], *A, smooth=True); m.tube([(8.6 * math.cos(t), 8.6 * math.sin(t), 4 + 62 * i / n) for i, t in enumerate(np.linspace(0, 6.2832 * 5, n + 1))], .5, 'Steel', (.7, .7, .7), seg=5)
    m.tube(curve([(0, 0, 118), (0, 0, 122), (14, 0, 126), (18, 0, 131), (18, 0, 148), (12, 0, 152), (0, 0, 154)], 4), 1.3, 'Steel', (.5, .5, .5), seg=8); m.tube([(18, 0, 133), (18, 0, 146)], 2.1, 'Wood', seg=10); m.lathe([[1, 153], [4.6, 155], [4.8, 157], [2, 159], [.1, 159.4]], 'Wood', seg=14); return m

# ---------------------------------------------------------------- the bench and what hangs
def bench():
    """Along the wall at -y, x 420 to 770."""
    m = Model('Boat_Bench'); x0, x1, y0 = 420, 770, -W + 7; T = (.50, .46, .40); r = random.Random(4)
    for i in range(4): m.box((x0 + r.uniform(-3, 3), y0 + 16.4 * i, 84), (x1 + r.uniform(-3, 3), y0 + 16.4 * i + 16, 90), 'Pine', tuple(q * r.uniform(.85, 1.1) for q in T), .7, along=0)
    m.box((x0 + 4, y0 + 60, 70), (x1 - 4, y0 + 64, 84), 'Pine', T, .6, along=0)
    for x in (x0 + 14, 595, x1 - 14): [m.box((x - 5, y - 5, 0), (x + 5, y + 5, 84), 'Pine', T, .8, along=2) for y in (y0 + 7, y0 + 57)]; m.box((x - 3, y0 + 8, 20), (x + 3, y0 + 56, 28), 'Pine', T, .6, along=1)
    [m.box((x0 + 8, y0 + 6 + 17 * i, 28), (x1 - 8, y0 + 22 + 17 * i, 30.4), 'Pine', tuple(.8 * q for q in T), .4, along=0) for i in range(3)]
    # below: paint tins, a coil, a crate, a folded tarp
    for x, y, q, h, c in ((452, 24, 11, 26, BLUE), (478, 34, 11, 26, RED), (468, 48, 9, 20, WHITE), (504, 30, 8, 17, (.4, .3, .1)), (742, 28, 12, 30, (.12, .2, .16))): m.at((x, y0 + y, 30.4)); m.lathe([[q, 0], [q + .3, .4], [q, .9], [q, h - .8], [q + .3, h - .3], [q - .5, h], [q - 1, h - .8], [.1, h - .8]], 'Enamel', c, seg=22, cap=False); m.tube(curve([(q, 0, h - 5), (q + 2, 0, h - 12), (0, q + 2, h - 17), (-q - 2, 0, h - 12), (-q, 0, h - 5)], 3), .3, 'Steel', seg=4)
    m.at((655, y0 + 32, 30.4)); coil(m, 20, 5, 2); m.at((560, y0 + 30, 30.4), (0, 0, 5)); [m.box((-26 + r.uniform(-1, 1), -19, 3.6 * i), (26 + r.uniform(-2, 1), 19, 3.6 * i + 3.4), 'Canvas', (.16, .24, .25), 1.6, seg=3) for i in range(4)]; m.at()
    # on it: brushes in jars, tins, a plane, a mallet, sandpaper, a caulking iron
    z = 90
    for i, (x, y, q, h) in enumerate(((560, 14, 4.4, 12), (573, 22, 4.0, 11), (548, 24, 4.8, 13), (690, 12, 4.4, 12))):
        m.at((x, y0 + y, z)); m.lathe([[q - .5, 0], [q, .6], [q, h - 2.6], [q - .7, h - 1.4], [q - .7, h], [q - 1, h], [q - 1.0, h - 1.6], [q - .4, h - 3], [q - .4, .8], [.1, .7]], 'Glass', seg=18, cap=False); m.lathe([[.1, .9], [q - .6, .9], [q - .6, h * .42], [.1, h * .42]], 'Plain', ((.10, .16, .13), (.22, .12, .05), (.24, .23, .20), (.08, .05, .03))[i], seg=16, cap=False)
        for k in range(5): a = r.uniform(0, 6.3); e = q * .6; p, d = np.array((-e * math.cos(a), -e * math.sin(a), 1.4)), np.array((e * 1.3 * math.cos(a), e * 1.3 * math.sin(a), h + r.uniform(4, 10))); u = (d - p) / np.linalg.norm(d - p); m.tube([p, p + u * 5], [.9, 1.1], 'Wool', (.25, .2, .14), seg=6); m.tube([p + u * 5, p + u * 7.4], 1.15, 'Steel', (.6, .5, .35), seg=7); m.tube([p + u * 7.4, p + u * 12, d], [.8, 1.0, .55], 'Wood', r.choice(((1.6, 1.2, 1), (.7, .25, .2), (.4, .6, .7))), seg=7)
        m.at()
    for i, (x, y, q, h, k) in enumerate(((592, 16, 7, 16, 'label0'), (609, 14, 6, 14, 'label1'), (707, 16, 7, 17, 'label1'))): m.at((x, y0 + y, z)); m.lathe([[q, 0], [q + .2, .4], [q, .8], [q, h - .6], [q + .2, h - .2], [q - .4, h], [q - .8, h - .7], [.1, h - .7]], 'Steel', (.55, .52, .46), seg=20, cap=False); wrap(m, q + .1, 3, h - 4, k, 2.0, 1.57); m.at()
    m.at((640, y0 + 40, z), (0, 0, 24)); m.box((-17, -3.4, 0), (17, 3.4, 4.4), 'Wood', (1.4, 1.1, .9), .8, along=0); m.box((-3, -2, 4), (2, 2, 9), 'Steel', (.5, .5, .5), .3); m.tube(curve([(-10, 0, 4), (-12, 0, 9), (-9, 0, 11.4), (-7, 0, 5)], 4), 1.3, 'Wood', seg=8); m.ball((11, 0, 6), 2.2, 'Wood', seg=10, rings=8)
    m.at((672, y0 + 44, z + 3.6), (0, 90, 30)); m.lathe([[3.8, -7], [4.4, -6], [4.2, 0], [4.4, 6], [3.8, 7]], 'Wood', (1.7, 1.4, 1.1), seg=16); m.at((672, y0 + 44, z + 3.6), (0, 0, 120)); m.tube([(0, 0, 0), (27, 0, -2)], [1.4, 1.6], 'Pine', (.8, .65, .5), seg=8); m.at()
    m.at((462, y0 + 34, z), (0, 0, -8)); [m.box((-13 + i, -9, .5 * i), (13 - i, 9, .5 * i + .4), 'Canvas', (.5, .28, .14), 0) for i in range(4)]; m.at(); flat_(m, 500, y0 + 38, z + .25, 23, 32, 'list', 100); m.tube([(508, y0 + 52, z + .5), (520, y0 + 47, z + .5)], .4, 'Plain', (.5, .3, .05), seg=6)
    # planks for the next strake, on brackets above
    for x in (470, 610, 740): m.extrude([(y0 - 3, 206), (y0 + 26, 206), (y0 + 26, 203), (y0 - 3, 188)], 0, x - 2, x + 2, 'Pine', POST)
    for i in range(6): m.box((432 + r.uniform(-9, 9), y0 + 8.4 * (i % 3), 206.2 + 2.7 * (i // 3)), (770 + r.uniform(-30, 20), y0 + 8 + 8.4 * (i % 3), 208.7 + 2.7 * (i // 3)), 'Pine', (.92, .76, .56), .3, along=0)
    # hand tools on nails
    for i in range(12):
        x = 444 + 26 * i + r.uniform(-4, 4); z = 150 + r.uniform(-5, 5); y = y0 - 1.6
        if i in (3, 8): m.tube([(x, y, z + 4), (x, y + 2.4, z + 4)], .3, 'Steel', seg=5); continue          # two that are gone
        if i % 4 == 0: m.box((x - 1.6, y - .5, z - 26), (x + 1.6, y + 1.8, z + 2), 'Wood', (1.5, 1.2, 1), .5, along=2); m.box((x - 6, y - .6, z - 34), (x + 6, y + 1.8, z - 26), 'Steel', (.45, .43, .4), .4)
        elif i % 4 == 1: m.add([(x - 6, y + .6, z), (x + 6, y + .6, z), (x + 1.6, y + .6, z - 46), (x - 2, y + .6, z - 46)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'Steel', (.5, .48, .44)); m.box((x - 7, y - .2, z - 1), (x + 7, y + 1.8, z + 9), 'Wood', (1.4, 1.1, .9), 1.0)
        elif i % 4 == 2: m.tube(curve([(x - 5, y + 1, z + 2), (x - 6, y + 1, z - 22), (x + 6, y + 1, z - 22), (x + 5, y + 1, z - 2)], 4), 1.0, 'Steel', (.32, .10, .07), seg=7); m.tube([(x + 5, y + 1, z + 1), (x + 5, y + 1, z - 14)], .6, 'Steel', seg=6)
        else: m.tube([(x, y + 1, z), (x, y + 1, z - 12)], [1.5, 1.2], 'Wood', (1.6, 1.3, 1), seg=8); m.tube([(x, y + 1, z - 12), (x, y + 1, z - 30)], .5, 'Steel', seg=6)
    return m
def coil(m, r, n, w, mat='Wool', tint=ROPE, t=1.5):
    """A coil of rope lying round m's zero."""
    q = np.random.default_rng(int(r * 7)); o = [(rr, k) for k in range(n) for rr in np.linspace(r - w * t * 1.7, r, w)]; ph = q.uniform(0, 6.3, len(o)); m.tube([((rr + .8 * math.sin(3 * a + ph[i])) * math.cos(a), (rr + .8 * math.sin(3 * a + ph[i])) * math.sin(a), t + k * t * 1.75 + .5 * math.sin(2 * a + ph[i])) for i, (rr, k) in enumerate(o) for a in np.linspace(0, 6.2832, 25)[:-1]], t, mat, tint, seg=6)
def shroud(name, seed, h, wide, tint, number=False):
    """A sail hung up by its head to dry, tied round near the top, so that it has shoulders. Zero is the hook above it."""
    m = Model(name); ph = np.random.default_rng(seed).uniform(0, 6.3, 8); K = curve([(1.2, 0), (6.4, -7), (10.2, -15), (9.2, -25), (4.6, -32), (9, -39), (wide * .92, -52), (wide, -70), (wide * .86, -.55 * h), (wide * .98, -.8 * h), (wide * 1.22, -h)], 3); n = len(K) - 1
    def f(u, v):
        i = min(n - 1, int(v * n)); t = v * n - i; q, z = [K[i][k] + (K[i + 1][k] - K[i][k]) * t for k in (0, 1)]; a = 6.2832 * u; g = min(1, max(0, (-z - 30) / 60)); q *= 1 + g * (.13 * math.sin(5 * a + ph[0] + 2 * v) + .10 * math.sin(9 * a + ph[1] - 3 * v) + .05 * math.sin(17 * a + ph[2])) + .04 * math.sin(3 * a + ph[3] + 9 * v)
        return (.62 * q * math.cos(a) + 3 * g * math.sin(2 * v + ph[4]), q * math.sin(a), z + (4 * math.sin(2 * a + ph[5]) + 3 * math.sin(5 * a + ph[6])) * v ** 4)
    m.sheet(f, 60, 40, 'Canvas', tint, size=(wide * 6, h)); m.sheet(lambda u, v: (lambda p: (p[0] * (1 - v), p[1] * (1 - v), p[2] + 6 * v))(f(u, 1)), 60, 2, 'Canvas', tuple(.4 * q for q in tint), size=(wide * 6, 30)); m.tube([tuple(np.multiply(f(u, 1), (1.005, 1.005, 1))) for u in np.linspace(0, 1, 61)[:-1]], .6, 'Canvas', tuple(.8 * q for q in tint), seg=5, closed=True)
    [m.tube([(.62 * 5.3 * math.cos(a), 5.3 * math.sin(a), -32 + d + .6 * math.sin(a)) for a in np.linspace(0, 6.2832, 17)[:-1]], .8, 'Wool', ROPE, seg=6, closed=True) for d in (-1, .7)]; m.tube([(0, 0, 0), (0, 0, 60)], .8, 'Wool', ROPE, seg=6)
    if number:      # its number, on the side to the door
        u0, v0, u1, v1 = SPOT['sail']; k = 40; G_ = [f(.5 - .19 + .38 * i / k, .62 + .16 * j) for i in range(k + 1) for j in (1, 0)]; m.add([(x - 1.6, y, z) for x, y, z in G_], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(k)], 'Boat', uv=[[(U(i), v0), (U(i + 1), v0), (U(i + 1), v1), (U(i), v1)] for i in range(k) for U in [lambda e: u1 - (u1 - u0) * e / k]])
    return m
def motor():
    """An outboard on a stand of planks. It looks to +x with its tiller."""
    m = Model('Boat_Motor'); G, P_ = (.13, .145, .15), 'Plain'; T = (.55, .5, .43); m.box((-3, -28, 78), (3, 28, 96), 'Pine', T, .8, along=1); [m.box((-4, s * 27 - 4, 0), (4, s * 27 + 4, 92), 'Pine', T, .8, along=2) for s in (-1, 1)]; [m.box((-34, s * 27 - 4.6, 0), (34, s * 27 + 4.6, 8), 'Pine', T, .8, along=0) for s in (-1, 1)]; [m.tube([(e * 28, s * 27, 6), (e * 3, s * 27, 52)], 3.4, 'Pine', T, seg=4) for s in (-1, 1) for e in (-1, 1)]
    m.box((-31, -13.5, 98), (5, 13.5, 128), 'Enamel', G, 6, seg=5); m.box((-31.4, -13.9, 104), (5.4, 13.9, 108), 'Enamel', (.42, .06, .02), 1); m.box((-26, -10, 92), (0, 10, 98), P_, DARK, 1.6); m.box((-20, -5, 36), (-5, 5, 92), 'Enamel', G, 2.4, seg=3); m.box((-32, -10, 36), (3, 10, 38), 'Enamel', G, .6); m.box((-20, -1.8, 6), (-3, 1.8, 36), 'Enamel', G, .8)
    m.at((-13, 0, 24), (0, 90, 0)); m.lathe([[.1, -15], [3, -12], [5, -6], [5.2, 6], [3.2, 12], [.1, 13]], 'Enamel', G, seg=20, cap=False); m.at()
    for a in (0, 120, 240): m.at((-29, 0, 24), (a, 0, 0)); m.sheet(lambda u, v: (-3.4 * (v - .5) * (1 - .3 * u), 5.4 * (v - .5) * (1 + .9 * math.sin(3 * u)), 2 + 11 * u), 5, 5, 'Steel', (.6, .52, .38)); m.at()
    m.box((3, -10, 74), (6, 10, 98), P_, DARK, 1); [m.tube([(5, s * 6, 82), (12, s * 6, 82)], 1.2, 'Steel', seg=7) for s in (-1, 1)]; m.tube(curve([(-6, 4, 100), (14, 8, 104), (46, 12, 108)], 4), 1.7, P_, DARK, seg=9); m.tube([(34, 10.4, 106.4), (48, 12.2, 108.2)], 2.4, P_, (.04, .04, .042), seg=12)
    for s in (-1, 1): y = s * 13.8; C(m, [(-13 + s * 15, y, 113), (-13 - s * 15, y, 113), (-13 - s * 15, y, 122), (-13 + s * 15, y, 122)][::1] if s < 0 else [(-28, y, 113), (2, y, 113), (2, y, 122), (-28, y, 122)], 'motor')
    return m
def buoy(name, tint, band):
    """A foam buoy with a stick through it. Zero is the ring at its top; it hangs."""
    m = Model(name); m.lathe([[1.6, -52], [6, -50], [9.6, -44], [10.6, -36], [10.4, -30]], 'Paint', tint, seg=20, cap=False); m.lathe([[10.4, -30], [10.3, -23]], 'Paint', band, seg=20, cap=False); m.lathe([[10.3, -23], [9.6, -16], [6, -10], [1.6, -8]], 'Paint', tint, seg=20, cap=False); m.tube([(0, 0, -62), (0, 0, -2)], 1.3, 'Pine', (.6, .5, .4), seg=8); m.tube(curve([(0, 0, -3), (1.6, 0, 3), (0, 0, 7), (-1.6, 0, 3), (0, 0, -3)], 3), .5, 'Wool', ROPE, seg=5)
def onwalls():
    m = Model('Boat_Walls'); y = W - 5
    m.box((112, y, 98), (190, y - 3, 206), 'Pine', (.46, .42, .36), .8, along=2); ony(m, y - 3.3, 151, 152, 72, 103, 'board', -1); m.box((110, y, 94), (192, y - 7, 98), 'Pine', (.46, .42, .36), .6, along=0); [m.at((128 + 9 * i, y - 5, 98.7), (0, 0, 30 * i)) and m.tube([(-3, 0, 0), (3, 0, 0)], .6, 'Plain', (.8, .8, .74), seg=6) for i in range(2)]; m.at()
    m.box((212, y + 1, 118), (268, y - .6, 196), 'Pine', (.4, .4, .38), .3); ony(m, y - .9, 240, 157, 52, 74, 'chart', -1, 1); ony(m, y - .4, 52, 156, 44, 33, 'rules', -1, -2); framed(m, (62, -W + 5, 158), 90, 40, 30, 'photo', -2, 'Wood', 2.2, mat='Boat', spot=SPOT); m.box((150, -W + 4, 194), (280, -W + 6.6, 246), 'Pine', (.4, .4, .38), .5, along=0); ony(m, -W + 7, 215, 220, 122, 46, 'plate', 1)
    # pegs with ropes, a net and rings on the wall at +y
    r = random.Random(6)
    for x, q, n, c in ((318, 17, 3, ROPE), (358, 14, 3, (.50, .20, .06)), (452, 19, 4, ROPE), (846, 18, 4, (.18, .30, .34)), (888, 15, 3, ROPE)):
        m.tube([(x, y, 178), (x, y - 13, 180)], 1.4, 'Steel', RUST, seg=7)
        for k in range(n * 2): e = q * r.uniform(.9, 1.04); m.tube([(x + e * .62 * math.sin(a) + .8 * math.sin(3 * a + k), y - 2.6 - 1.6 * (k % 6) - .3 * k, 180.6 - e * 1.5 * (1 - math.cos(a))) for a in np.linspace(0, 6.2832, 25)[:-1]], 1.3, 'Wool', c, seg=6, closed=True)
        [m.tube([(x + d * 5.4 * math.cos(a), y - 6 + 7 * math.sin(a), 180.6 - q * 1.15 + d) for a in np.linspace(0, 6.2832, 13)[:-1]], 1.3, 'Wool', c, seg=6, closed=True) for d in (-1.2, 1.2)]
    m.at((404, y - 6, 168), (90, 0, 0)); m.lathe([[24 + 5.6 * math.cos(a), 5.6 * math.sin(a)] for a in np.linspace(0, 6.2832, 13)], 'Paint', (.62, .60, .54), seg=36, cap=False); m.at()
    for k in range(4): a0 = math.pi / 4 + k * math.pi / 2; m.at((404, y - 6, 168), (90, 0, 0)); m.sheet(lambda u, v: (lambda a, b: ((24 + 5.9 * math.cos(b)) * math.cos(a), (24 + 5.9 * math.cos(b)) * math.sin(a), 5.9 * math.sin(b)))(a0 - .2 + .4 * u, 6.2832 * v), 5, 12, 'Paint', (.45, .08, .04), size=(12, 36)); m.at()
    m.tube([(404, y, 195), (404, y - 9, 196)], 1.2, 'Steel', RUST, seg=6)
    # oars and a mast along the +y wall on brackets, high
    for x in (520, 760): m.extrude([(y, 236), (y - 30, 236), (y - 30, 240), (y, 240)], 0, x - 2, x + 2, 'Pine', POST)
    m.tube([(330, y - 9, 245), (930, y - 9, 245)], [4.2, 3.2], 'Pine', (.86, .70, .50), seg=12); m.tube([(420, y - 21, 243.6), (880, y - 21, 243.6)], 3.2, 'Pine', (.80, .64, .46), seg=10); return m
def oar():
    """Zero is the end of its handle on the floor, the blade is up."""
    m = Model('Boat_Oar'); T = (.86, .68, .46); m.tube([(0, 0, 0), (0, 0, 13), (0, 0, 14), (0, 0, 70), (0, 0, 196)], [1.7, 1.8, 2.5, 2.5, 1.9], 'Pine', T, seg=10); m.tube([(0, 0, 62), (0, 0, 78)], 2.9, 'Plain', (.16, .08, .04), seg=12)
    P_ = [(1.8, 190), (4, 202), (7.2, 216), (7.8, 236), (7.6, 250), (6.6, 254)]; O = P_ + [(-w, z) for w, z in P_[::-1]]; n = len(O)
    for s in (-1, 1): m.add([(s * .5, w, z) for w, z in O] + [(s * 1.4, w * .3, z) for w, z in O], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n, 2 * n))], 'Paint', BLUE, smooth=True)
    m.add([(s * .5, w, z) for s in (-1, 1) for w, z in O], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'Paint', BLUE)
def worklight():
    """A site lamp: a green-white bulb in a wire cage, hung from the tie beam by its hook; it hangs askew, as if it had just been touched. Zero is the bulb."""
    m = Model('Boat_WorkLight'); Y = 'Enamel', (.50, .34, .03); m.at((0, 0, 0), (5, 3, 0)); m.lathe([[4.4, 7], [5, 8], [5, 17], [3.4, 19], [2.6, 25], [2.2, 27]], *Y, seg=20); m.lathe([[15, 5.4], [15.4, 5], [9, 9.6], [5, 10.4]], *Y, seg=28, cap=False); m.lathe([[14.8, 5.4], [8.6, 9.2], [4.6, 10]], 'Enamel', (.85, .87, .82), seg=28, cap=False); m.ball((0, 0, 1), (5.4, 5.4, 6.6), 'BoatLamp', seg=18, rings=12)
    for i in range(8): t = i * math.pi / 4; c, s = math.cos(t), math.sin(t); m.tube(curve([(9 * c, 9 * s, 8.6), (9.4 * c, 9.4 * s, 0), (7 * c, 7 * s, -8), (1.6 * c, 1.6 * s, -11)], 3), .28, 'Steel', seg=5)
    [m.tube([(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 6.2832, 21)[:-1]], .28, 'Steel', seg=5, closed=True) for r, z in ((9.4, 1), (7.4, -7), (1.6, -11))]; m.tube([(0, 0, 27), (0, 0, 80)], .5, 'Steel', (.6, .6, .58), seg=6); m.at()
    m.tube(curve([(-3, 5, 26), (2, 9, 40), (4, 6, 70), (6, 2, 104), (30, 0, 108)], 5), .6, 'Plain', DARK, seg=6)      # its flex goes back over the beam
def small():
    m = Model('Boat_Small')         # by the doors: a sled with a drum for measuring line, a pike pole, crab floats on a cord, a bucket
    m.at((64, -238, 0), (0, 0, 12)); [m.tube(curve([(-52, s * 17, 9), (-44, s * 17, 2), (40, s * 17, 2), (54, s * 17, 11), (58, s * 17, 20)], 4), 1.7, 'Wood', (1.5, 1.3, 1.1), seg=7) for s in (-1, 1)]; [m.box((-40 + 15 * i, -21, 12), (-29 + 15 * i, 21, 14.4), 'Wood', (1.4, 1.1, .95), .5, along=1) for i in range(6)]; [m.tube([(x, s * 17, 2), (x, s * 17, 12)], 1.5, 'Wood', (1.4, 1.2, 1), seg=6) for x in (-32, 0, 32) for s in (-1, 1)]
    m.at((60, -238, 32), (90, 0, 12)); m.lathe([[17, -16], [17, -14.6], [8, -14], [8, 14], [17, 14.6], [17, 16]], 'Pine', (.6, .5, .4), seg=26); [m.lathe([[q, z - 1.2], [q + .8, z], [q, z + 1.2]], 'Wool', ROPE, seg=22, cap=False) for q in (9.6,) for z in np.linspace(-12, 12, 10)]; m.at()
    m.at((372, -262, 0)); m.lathe([[11, 0], [14.6, 30], [15.2, 30.6], [14.6, 31], [13.8, 30], [10.4, 1], [.1, .8]], 'Steel', (.55, .57, .57), seg=26, cap=False); m.lathe([[12.6, 20], [.1, 20.6]], 'Snow', (.6, .8, .85), seg=20, cap=False); m.tube(curve([(0, -14.6, 29), (8, -11, 20), (12, 0, 17), (8, 11, 20), (0, 14.6, 29)], 4), .4, 'Steel', seg=5); m.at()
    for i in range(5): x, z = 930 + 1.5 * i, 206 - 26 * i; m.ball((x - 4, W - 18, z), (10.5, 10.5, 9.6), 'Paint', ((.5, .10, .05), (.60, .56, .46), (.55, .32, .04), (.5, .10, .05), (.10, .22, .30))[i], seg=16, rings=12)
    m.tube([(926, W - 5, 236), (926, W - 18, 232), (932, W - 18, 90)], .8, 'Wool', ROPE, seg=6); m.at((905, 262, 0), (0, 0, 30)); coil(m, 26, 6, 3); m.at(); return m

LAMP = (404, 40, 236)
def build():
    floor(); shell(); doors(); outside(); boat(); blocks(); hole(); auger(); bench(); vice(); rename('Garage_Vice', 'Boat_Vice'); motor(); onwalls(); oar(); worklight(); small(); canoe(); rename('Cottage_Canoe', 'Boat_Canoe'); lantern('Boat_Lantern', 'BoatFlame', (.10, .16, .20))
    shroud('Boat_SailA', 3, 186, 27, (.66, .66, .60), True); shroud('Boat_SailB', 8, 168, 23, (.44, .24, .15)); shroud('Boat_SailC', 15, 176, 25, (.60, .62, .60))
    for n, a, b in (('A', (.50, .10, .05), WHITE), ('B', WHITE, (.05, .20, .28)), ('C', (.52, .30, .04), (.10, .10, .10))): buoy('Boat_Buoy' + n, a, b)
    for n in ('Floor', 'Ice', 'Shell', 'Chain', 'Lake', 'Yard', 'Blown', 'Rope', 'Tracks', 'Bench', 'Walls', 'Small'): place('Boat_' + n)
    place('Boat_DoorA', (-6, -178.6, 1.4), 0, 'front_door'); place('Boat_DoorB', (-8, 178.6, 1.4), 157, 'front_door2'); place('Boat_LakeA', (L + 7, -190, 1.4), 0, 'lake_door'); place('Boat_LakeB', (L + 7, 190, 1.4), 180, 'lake_door2')
    place('Boat_Boat', BOAT, 180, 'boat'); place('Boat_Blocks', (BOAT[0], BOAT[1], 0), 180); place('Boat_Winch', (646, -98, 0), 180, 'winch'); place('Boat_Auger', (608, -188, .2), 40, 'auger')
    place('Boat_Vice', (446, -254, 90), -90); place('Boat_Motor', (292, -248, 0), 100, 'motor'); place('Boat_Lantern', (728, -266, 90), 20, 'lantern'); place('Boat_WorkLight', LAMP, 20, 'work_light'); place('Boat_Canoe', (640, 190, H - 1), 2)
    place('Boat_SailA', (800, -238, 262), 4, 'sail1'); place('Boat_SailB', (806, -184, 250), -8, 'sail2'); place('Boat_SailC', (800, -128, 258), 10, 'sail3')
    for i, (x, z, k) in enumerate(((212, 214, 'A'), (238, 206, 'B'), (262, 216, 'C'), (288, 208, 'A'))): place('Boat_Buoy' + k, (x + 340, W - 18, z), 40 * i)
    for i, (x, t) in enumerate(((640, 0), (662, 0), (690, 0), (716, 0))): place('Boat_Oar', (x, W - 16 + 1.2 * (i % 2), 0), 90)
    for i, (x, y) in enumerate(((-520, 20), (-600, 190), (-560, -160), (-690, 90), (-640, -60))): place('Boat_Fir', (x, y, -20 - 20 * (i % 2)), 50 * i)

GRN, ICE, COLD, WARM = (.74, 1.0, .84), (.26, .84, .88), (.42, .60, 1.0), (1, .60, .28)
SKY = (.0022, .0042, .0095)
GAME_LIGHTS = [light((LAMP[0], LAMP[1], LAMP[2] - 13), 78, 1000, GRN, .6, True), light((500, -76, -16), 5.5, 400, ICE, .7, True), light((1190, 0, 170), 420, 900, COLD, 1.0, True, to=[600, -40, 0], cone=16),
               light((180, -20, 215), 10, 440, (.86, 1.0, .92), .1), light((330, -90, 190), 4, 320, (.80, 1.0, .92), .1), light((728, -262, 108), 7, 330, WARM, .3), light((820, -90, 250), 10, 520, (.50, .76, .90), .2), light((-200, 90, 230), 60, 700, COLD, .8, to=[60, 20, 30], cone=34)]
STAGE = {'on': True, 'origin': [0, 730000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [236, 32],
         'spots': [{'at': p} for p in ([98, -66], [115, 50], [58, -118], [216, 212], [52, 6], [58, 92], [132, 130], [122, 212])],
         'shots': [{'from': [30, -226, 152], 'look': [560, 14, 140], 'fov': 68}, {'from': [398, -214, 146], 'look': [540, -70, 44], 'fov': 62}, {'from': [380, -150, 150], 'look': [130, 25, 148], 'fov': 64}, {'from': [328, -226, 152], 'look': [252, 71, 146], 'fov': 64}],
         'trees': {'seed': 47, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1214, 1914, 1214]], 'clear': []}, 'dry': [[-14, -314, -20, 1014, 314, 540]], 'sound': {'wind': .35}}
EXTRA = [((400, -80), 168, None)]
SHOTS = {'near_hole': ((440, -190, 150), (522, -98, -20), 66, .7), 'near_boat': ((330, -40, 160), (520, 90, 100), 70, .6), 'in_boat': ((480, -30, 235), (680, 110, 90), 66, .7), 'near_bench': ((600, -130, 150), (600, -290, 110), 72, .8), 'near_sails': ((560, -150, 150), (800, -180, 160), 62, .8), 'near_board': ((170, 120, 150), (170, 300, 150), 70, .8), 'near_motor': ((190, -150, 140), (292, -248, 80), 60, .8), 'side': ((520, 262, 150), (800, 60, 110), 74, 1.0), 'back': ((700, -60, 160), (1000, 10, 130), 70, .8), 'front': ((600, -60, 170), (0, 0, 130), 80, .8), 'top': ((60, -260, 330), (700, 60, 60), 80, 1.0), 'stern': ((960, -40, 150), (800, 110, 110), 74, .9)}
run(globals())
