"""The office of the Hollow Pine Motel. x 0 (front wall) to 700 (key board and the door to the back), y -300 to 300, z up to 260; centimetres.
python motel.py look cam0,near_keys   pictures into <work>/out/motel_<picture>.jpg
The office is open and every key is on its hook, although the guest book is full and nobody in it left; the pictures hang with their faces to the wall,
and six towels, six glasses and room 12 are ready for whoever comes in now."""
from stopkit import *
from motel_signs import SPOT
kit.SIZE.update({'Motelpanel': 122, 'Motelcarpet': 120})
NAME, EVENTS, OUT = 'motel', ['p_motel_*'], (-14, -314, 910, 314)
VEN = (.50, .30, .17)       # veneer: pale softwood under this colour
GLOWS = {'MotelLamp': ((1.0, .66, .34), 6.0)}
L, W, H, T = 700, 300, 260, 14
DARK, WHITE, IVORY, BRASS, TEAL, BROWN = (.022, .021, .022), (.80, .78, .72), (.62, .57, .44), (.72, .50, .22), (.060, .115, .105), (.10, .052, .028)
MUSTARD = (.36, .44, .45)      # what the walls above the panels are now: a cold grey green
FRONT, WIN, BACK = (-217.5, -122.5, 0, 206), (20, 240, 80, 205), (-190, -100, 0, 206)
C0, C1, CZ = 458, 530, 105       # the counter: front, back, top
KY = lambda i: 41.5 + 23 * (i % 8)
CLOCKS = [(38, 'city0', 10, 10), (96, 'city1', 3, 41), (154, 'city3', 1, 25), (212, 'city4', 8, 52)]        # four, each stopped at another time; the last one says HERE
SP = lambda m, c, k: m.card(c, 'Motel', SPOT[k])
def back_card(m, x, y0, z0, w, h, k): SP(m, [(x, y0, z0), (x, y0 + w, z0), (x, y0 + w, z0 + h), (x, y0, z0 + h)], k)       # read looking to +x
def flat_card(m, x, y, z, w, h, k, yaw=0):
    """A paper that lies on something, read by whoever looks to +x (yaw 0). x, y: its middle."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); SP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)

def worn(m, lanes, seed=1):
    """Darkens the floor that m has just begun with, softly, where people walk: into the colour of its corners, so it has no edge.
    lanes: (points, half width, how much of the light is left in the middle). depot.py and hardware.py use it too."""
    r = np.random.default_rng(seed); p = r.uniform(0, 6.3, 6)
    for f in m.bm.faces:
        for l in f.loops:
            c = l.vert.co; x, y = c.x, c.y; k = 1.0
            for P, w, dark in lanes:
                d = 1e9
                for a, b in zip(P, P[1:]): q = max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + 1e-9))); d = min(d, math.hypot(x - a[0] - q * (b[0] - a[0]), y - a[1] - q * (b[1] - a[1])))
                k *= 1 - (1 - dark) * math.exp(-(d / (w * (1 + .16 * math.sin(x * .031 + p[0]) + .12 * math.sin(y * .043 + p[1]) + .08 * math.sin((x + y) * .09 + p[2])))) ** 2)
            t = l[m.col]; l[m.col] = (t[0] * k, t[1] * k, t[2] * k, 1)
def cardreader(name):
    """A card reader on its charging foot, dead. Zero under its middle, its keys to -x."""
    m = Model(name); G, S = (.040, .042, .046), (.24, .25, .26); m.box((-5, -4.6, 0), (7, 4.6, 1.8), 'Plain', G, .7, seg=3); m.at((0, 0, 3.0), (0, 24, 0)); m.box((-8.6, -3.9, 0), (8.6, 3.9, 2.6), 'Plain', G, 1.1, seg=3); m.box((1.2, -3.1, 2.5), (7.4, 3.1, 2.8), 'Glass', bevel=0); m.box((1.0, -3.2, 2.45), (7.6, 3.2, 2.62), 'Plain', (.012, .014, .016), .1)
    for i in range(4):
        for j in range(3): m.box((-6.9 + 1.75 * i, -2.8 + 2.0 * j, 2.4), (-5.6 + 1.75 * i, -1.2 + 2.0 * j, 3.0), 'Plain', S if i else ((.30, .03, .02), (.40, .30, .04), (.05, .22, .07))[j], .25)
    m.box((-9.2, -2.9, .9), (-8.4, 2.9, 1.4), 'Plain', DARK, .1); m.at(); m.tube(curve([(6.8, 0, 1), (10, 1, .5), (14, 4, .4), (17, 5, .4), (19, 5, -3)], 4), .28, 'Plain', DARK, seg=5); return m
def screen(name):
    """A flat screen on its foot and a keyboard before it, both dead. Zero under the foot, the glass to -x."""
    m = Model(name); G = (.034, .035, .038); m.box((-9, -11, 0), (9, 11, 1.2), 'Plain', G, .5, seg=3); m.box((2, -2.6, 1), (5, 2.6, 14), 'Plain', G, .6); m.at((1, 0, 7), (0, -5, 0)); m.box((-2.2, -22, 0), (1.8, 22, 26), 'Plain', G, .8, seg=3); m.box((-2.35, -20.8, 2.6), (-2.1, 20.8, 24.8), 'Plain', (.010, .012, .015), .05); m.box((-2.6, -20.8, 2.6), (-2.45, 20.8, 24.8), 'Glass', bevel=0); m.box((1.6, -12, 5), (4.4, 12, 19), 'Plain', G, 1.2)
    m.at((-19, 2, 0), (0, 0, 5)); m.box((-7, -21, .3), (7, 21, 1.6), 'Plain', G, .5, seg=3); [m.box((5.2 - 2.35 * i - 1.0, -20 + 2.24 * j, 1.5), (5.2 - 2.35 * i + 1.0, -18.1 + 2.24 * j, 2.4), 'Plain', (.085, .087, .09), .25, seg=1) for i in range(5) for j in range(18) if not (i == 4 and 4 < j < 11)]; m.box((-5.2, -8.7, 1.5), (-3.2, 4.4, 2.4), 'Plain', (.085, .087, .09), .25, seg=1); m.at(); m.tube(curve([(4, 3, 9), (10, 5, 5), (15, 8, .6), (18, 9, -4)], 4), .35, 'Plain', DARK, seg=5); return m

# ---------------------------------------------------------------- the room
def shell():
    m = Model('Motel_Shell'); P = 'Motelpanel'
    m.sheet(lambda u, v: (-14 + u * (L + 28), -W + v * 2 * W, 0), 52, 42, 'Motelcarpet', size=(L + 28, 2 * W), smooth=False, shift=(0, 0))
    worn(m, [([(-10, -168), (110, -150), (260, -70), (440, -10)], 52, .50), ([(430, -90), (440, 60), (436, 240)], 34, .62), ([(300, -80), (520, -120), (700, -145)], 34, .68), ([(150, -80), (170, 60), (200, 200)], 36, .74)])
    wall(m, 0, -T, 0, -W - T, W + T, H + 4, [FRONT, WIN], P); wall(m, 0, L, L + T, -W - T, W + T, H + 4, [BACK], P)
    for s in (-1, 1):
        a, b = (-W - T, -W) if s < 0 else (W, W + T); wall(m, 1, a, b, 0, L, H + 4, [], P, bands=[(0, 112, P, (1, 1, 1)), (112, 999, 'Plaster', MUSTARD)])
        m.box((0, s * W, 110), (L, s * (W - 2.6), 116), 'Wood', bevel=.9, along=0); m.box((0, s * W, 0), (L, s * (W - 1.8), 10), 'Wood', (.6, .6, .6), .5, along=0); m.box((0, s * W, H - 7), (L, s * (W - 2), H), 'Wood', (.7, .7, .7), .8, along=0)
    for x, s, hs in ((0, 1, [FRONT]), (L, -1, [BACK])):
        cuts = [-W, hs[0][0] - 8, hs[0][1] + 8, W]
        for a, b in ((cuts[0], cuts[1]), (cuts[2], cuts[3])): m.box((x, a, 0), (x + s * 1.8, b, 10), 'Wood', (.6, .6, .6), .5, along=1)
        m.box((x, -W, H - 7), (x + s * 2, W, H), 'Wood', (.7, .7, .7), .8, along=1)
        for y0, y1, z1, _ in [(h[0], h[1], h[3], 0) for h in hs]:       # casings on both sides, and the lining between them
            for q in (x - .1 * s, x - s * (T + .0)):
                d = s if q == x - .1 * s else -s
                for a, b in ((y0 - 8, y0 + .4), (y1 - .4, y1 + 8)): m.box((q, a, 0), (q + d * 2.2, b, z1 + .2), 'Wood', bevel=.7, along=2)
                m.box((q, y0 - 9.5, z1), (q + d * 2.6, y1 + 9.5, z1 + 9), 'Wood', bevel=.8, along=1)
            for a, b in ((y0 - .3, y0 + 1.4), (y1 - 1.4, y1 + .3)): m.box((x, a, 0), (x - s * T, b, z1), 'Wood', bevel=.2, along=2)
            m.box((x, y0, z1 - 1.4), (x - s * T, y1, z1 + .3), 'Wood', bevel=.2, along=1)
    m.box((-T - 4, FRONT[0], -1), (1.5, FRONT[1], 1.2), 'Steel', (.55, .5, .42), .5, along=1); m.box((L - 2, BACK[0], -.5), (L + T, BACK[1], .9), 'Wood', bevel=.4, along=1)
    # window: lining, two sashes side by side, a deep sill
    a, b, c, d = WIN
    for y0, y1, z0, z1 in ((a - 7, a + .5, c - 2, d), (b - .5, b + 7, c - 2, d), (a - 8.5, b + 8.5, d - .3, d + 8)): m.box((-.2, y0, z0), (2, y1, z1), 'Wood', bevel=.7, along=1 if y1 - y0 > 20 else 2)
    m.box((-T, a - 10, c - 3.6), (9, b + 10, c + .4), 'Wood', bevel=1, along=1)
    for y0, y1, z0, z1 in ((a, a + 4, c, d), (b - 4, b, c, d), (a, b, c, c + 5), (a, b, d - 4, d), (128, 132, c, d)): m.box((-11.5, y0, z0), (-6.5, y1, z1), 'Steel', (.62, .60, .55), .4, along=1 if y1 - y0 > 20 else 2)
    m.box((-13, 122, c + 40), (-6, 128, c + 48), 'Steel', (.5, .5, .48), .5)
    # behind the door to the back: a linen passage that goes on round a corner
    for q0, q1 in (((L + T, -240, -1), (904, -50, 0)), ((L + T, -240, 236), (904, -50, 246)), ((L + T, -250, 0), (904, -240, 240)), ((L + T, -50, 0), (820, -40, 240)), ((894, -240, 0), (904, -50, 240)), ((820, -50, 0), (828, 40, 240)), ((894, -50, 0), (904, 40, 240)), ((820, 30, 0), (904, 40, 240)), ((820, -50, 236), (904, 40, 246)), ((820, -50, -1), (904, 40, 0))): m.box(q0, q1, 'Plaster' if q0[2] >= 0 and q1[2] < 242 else 'Plain', (.34, .33, .27), 0)
    r = random.Random(6)
    for z in (40, 84, 128, 172):
        m.box((848, -238, z), (892, -120, z + 2.5), 'Pine', (.45, .36, .26), .4, along=1)
        for k in range(3):
            y = -232 + 38 * k
            for j in range(r.choice((0, 3, 4, 5)) if z != 84 else 0): m.box((852 + r.uniform(-1, 1), y + r.uniform(-1, 1), z + 2.6 + 5.2 * j), (888, y + 31 + r.uniform(-1, 1), z + 7.6 + 5.2 * j), 'Wool', (.50, .49, .45), 2.0, seg=3)
    for y in (-238, -122): m.box((848, y, 0), (892, y + 2.5, 200), 'Pine', (.45, .36, .26), .4, along=2)
    return m

def ceiling():
    """A grid of light steel with mineral tiles in it. Water came through more than once. Two lights, both out; one tile has been pushed aside."""
    m = Model('Motel_Ceiling'); r = random.Random(3); g = 61; X = [min(L, i * g + 14) for i in range(-1, 13)]; Y = [max(-W, min(W, -W + 26 + j * g)) for j in range(-1, 11)]; X[0] = 0; Y[0] = -W; X = sorted({x for x in X if x <= L} | {L}); Y = sorted(set(Y)); z = H - .8
    wet = {(2, 2): 'tileA', (3, 2): 'tileB', (8, 6): 'tileC', (8, 7): 'tileB', (5, 8): 'tileA', (10, 1): 'tileC'}; dead = {(4, 4), (5, 4), (8, 3), (9, 3)}; hole = (6, 6)
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            a, b, c, d = X[i], X[i + 1], Y[j], Y[j + 1]
            if (i, j) in dead or (i, j) == hole or b - a < 1 or d - c < 1: continue
            s = r.uniform(0, .5)
            if (i, j) in wet and b - a > 50 and d - c > 50: SP(m, [(a, c, z - s), (a, d, z - s), (b, d, z - s), (b, c, z - s)], wet[i, j]); continue
            t = r.uniform(.66, .80); m.add([(a, c, z), (b, c, z - s), (b, d, z), (a, d, z - s)], [[0, 1, 2, 3]], 'Acoustic', (t, t * .95, t * .82), shift=(-a / 61, -c / 61))
    for x in X[1:-1]: m.box((x - 1.2, -W, H - 2.6), (x + 1.2, W, H - .4), 'Enamel', (.62, .60, .52), .2, seg=1, along=1)
    for y in Y[1:-1]: m.box((0, y - 1.2, H - 2.5), (L, y + 1.2, H - .4), 'Enamel', (.62, .60, .52), .2, seg=1, along=0)
    for i, j in ((4, 4), (8, 3)):       # troffers: a yellowed ribbed cover in a frame, dead flies in it
        a, b, c, d = X[i] + 1, X[i + 2] - 1, Y[j] + 1, Y[j + 1] - 1; n = 60; m.extrude([(a + 3 + (b - a - 6) * k / n, H - 2.2 - .5 * (k % 2)) for k in range(n + 1)], 1, c + 3, d - 3, 'Plain', (.42, .40, .31), closed=False)
        for q0, q1 in (((a, c), (b, c + 3.2)), ((a, d - 3.2), (b, d)), ((a, c), (a + 3.2, d)), ((b - 3.2, c), (b, d))): m.box((*q0, H - 3.4), (*q1, H - .3), 'Enamel', (.60, .58, .50), .3)
        for _ in range(9): m.ball((r.uniform(a + 8, b - 8), r.uniform(c + 6, d - 6), H - 2.75), (.7, .4, .2), 'Plain', DARK, seg=6, rings=4)
    a, b, c, d = X[6], X[7], Y[6], Y[7]; m.box((a - 30, c - 30, H + .5), (b + 30, d + 30, H + 46), 'Plain', (.012, .012, .013), 0) if False else None
    for q0, q1 in (((a - 40, c - 1, H), (b + 40, c, H + 40)), ((a - 40, d, H), (b + 40, d + 1, H + 40)), ((a - 1, c, H), (a, d, H + 40)), ((b, c, H), (b + 1, d, H + 40)), ((a - 40, c, H + 40), (b + 40, d, H + 41))): m.box(q0, q1, 'Pine', (.10, .08, .065), 0)
    m.at((a + 26, c + 20, H + 6), (14, 0, 9)); m.box((-30, -30, 0), (30, 30, 1.6), 'Acoustic', (.62, .58, .48), .3); m.at()
    m.tube(curve([(a + 46, c + 52, H + 38), (a + 47, c + 50, H + 6), (a + 43, c + 47, H - 16), (a + 48, c + 44, H - 27)], 5), .45, 'Plain', DARK, seg=6); m.tube([(a + 48, c + 44, H - 27), (a + 49.5, c + 43, H - 30)], .16, 'Chrome', BRASS, seg=5)

def doors():
    """Zero is the hinge on the floor; the leaf runs along +y."""
    m = Model('Motel_FrontDoor'); t = VEN; w = 91.6
    for y0, y1, z0, z1 in ((0, 12, 1.4, 204), (w - 12, w, 1.4, 204), (12, w - 12, 1.4, 25), (12, w - 12, 92, 104), (12, w - 12, 190, 204)): m.box((-2.2, y0, z0), (2.2, y1, z1), 'Pine', t, .4, along=1 if z1 - z0 < 40 else 2)
    m.box((-1, 12, 25), (1, w - 12, 92), 'Pine', t, .1, along=1); [m.box((s * .9, 18, 31), (s * 1.8, w - 18, 86), 'Pine', t, .8, along=1) for s in (-1, 1)]
    for s in (-1, 1):
        for y0, y1, z0, z1 in ((12, 13.6, 104, 190), (w - 13.6, w - 12, 104, 190), (12, w - 12, 104, 105.6), (12, w - 12, 188.4, 190)): m.box((s * .5, y0, z0), (s * 1.9, y1, z1), 'Pine', (.36, .21, .12), .3)
        m.box((s * 2.1, 6, 3), (s * 2.5, w - 6, 22), 'Steel', (.62, .56, .44), .1); m.box((s * 2.1, w - 9.4, 88), (s * 2.7, w - 3.4, 112), 'Steel', (.70, .52, .28), .2)
        m.at((s * 2.6, w - 6.4, 97), (0, s * 90, 0)); m.lathe([[1.3, 0], [1.2, 2.4], [2.2, 3.4], [3, 5], [2.7, 6.8], [1.4, 7.8], [.1, 8]], 'Chrome', BRASS, seg=18); m.at(); m.box((s * 2.6, w - 7.2, 107), (s * 3.6, w - 5.6, 110), 'Chrome', BRASS, .3)
    m.box((-.3, 12, 104), (.3, w - 12, 190), 'Glass', bevel=0); m.card([(.5, 13, 105), (.5, w - 13, 105), (.5, w - 13, 189), (.5, 13, 189)], 'Frost'); SP(m, [(-.45, 21, 138), (-.45, w - 21, 138), (-.45, w - 21, 154.5), (-.45, 21, 154.5)], 'office')
    for z in (22, 100, 182): m.tube([(2.4, -.6, z), (2.4, -.6, z + 10)], .7, 'Chrome', BRASS, seg=8); m.box((2, 0, z + .5), (2.5, 4, z + 9.5), 'Steel', (.70, .52, .28), .1)
    m.box((2.3, 30, 196), (7, 56, 202), 'Steel', (.36, .32, .28), .8); m.tube([(5, 34, 203), (8, 14, 207), (7.4, 4, 209.5)], .8, 'Steel', (.4, .36, .3), seg=6)       # the closer
    m = Model('Motel_BackDoor'); w = 86.6; t = (.34, .20, .115); m.box((-1.9, 0, 1.4), (1.9, w, 203.5), 'Pine', t, .4, along=2)
    for s in (-1, 1):
        for z0, z1 in ((14, 90), (106, 192)):
            for y0, y1, q0, q1 in ((11, 13.4, z0, z1), (w - 13.4, w - 11, z0, z1), (11, w - 11, z0, z0 + 2.4), (11, w - 11, z1 - 2.4, z1)): m.box((s * 1.7, y0, q0), (s * 2.9, y1, q1), 'Pine', (.38, .225, .13), .5, along=1 if q1 - q0 < 10 else 2)
        m.at((s * 2, w - 6.5, 97), (0, s * 90, 0)); m.lathe([[3, 0], [3, .5], [1.2, .9], [1.1, 2.6], [2.6, 4], [3, 5.4], [2.4, 7], [.1, 7.6]], 'Chrome', BRASS, seg=18); m.at()
        for z in (24, 172): m.tube([(-2, -.5, z), (-2, -.5, z + 9)], .65, 'Chrome', BRASS, seg=8)
    m.box((-2.6, 27, 146), (-1.8, 61, 155.6), 'Plain', DARK, .2); SP(m, [(-2.7, 27.3, 146.2), (-2.7, 60.7, 146.2), (-2.7, 60.7, 155.4), (-2.7, 27.3, 155.4)], 'private')

def window():
    m = Model('Motel_Glass'); a, b, c, d = WIN; m.box((-9.2, a, c), (-8.8, b, d), 'Glass', bevel=0)
    f = Model('Motel_Frost'); [f.card([(-8.3, y0, c + 4), (-8.3, y1, c + 4), (-8.3, y1, d - 3), (-8.3, y0, d - 3)][::1], 'Frost') for y0, y1 in ((a + 3, 129), (131, b - 3))]
    # the blind: a cord has let go on the side of the door, the other end is still up
    m = Model('Motel_Blind'); r = random.Random(5); y0, y1 = a - 3, b + 3; m.box((-3.5, y0, 201), (3.5, y1, 206), 'Enamel', (.60, .57, .48), .5, along=1); n = 25; top = 199.5
    lo, hi = 118, 158       # height of the bottom rail at y0 and at y1
    zat = lambda k, v: top - (top - (lo + (hi - lo) * v)) * (k / n) ** (.80 + .35 * v)
    for k in range(1, n + 1):
        tilt = r.gauss(.62, .07) if k < 21 else r.gauss(.35, .2); w = 2.4 if k < n else 1.6; bend = {9: (.62, 5.0), 10: (.60, 3.2), 16: (.30, -4.0), 17: (.31, -2.4)}.get(k); sh = r.uniform(-.5, .5)
        def fn(u, v, k=k, tilt=tilt, bend=bend, sh=sh):
            q = (v - .5) * 2; z = zat(k, u) - .5 * math.sin(math.pi * ((u * 3) % 1)) * .5; e = (bend[1] * math.exp(-((u - bend[0]) / .035) ** 2)) if bend else 0; return (q * 2.4 * math.cos(tilt) + .4, y0 + 1 + sh + (y1 - y0 - 2) * u, z + q * 2.4 * math.sin(tilt) + .35 * (1 - q * q) - e * (.6 + .4 * q))
        if k < n: m.sheet(fn, 26 if bend else 9, 2, 'Enamel', (.72, .69, .58), size=(220, 5))
        else: m.extrude([(-1.6, -.9), (1.6, -.9), (1.6, .9), (-1.6, .9)], 1, y0 + 1, y1 - 1, 'Enamel', (.62, .58, .48), bend=lambda p: (p[0], p[1], p[2] + zat(n, (p[1] - y0) / (y1 - y0))), cuts=6)
    for u in (.10, .5, .90):
        for x in (-2.1, 2.5): m.tube([(x, y0 + (y1 - y0) * u, zat(k, u)) for k in range(0, n + 1, 3)] + [(x, y0 + (y1 - y0) * u, zat(n, u))], .12, 'Wool', (.62, .58, .48), seg=4)
    m.tube(curve([(3.6, y1 - 14, 202), (4.2, y1 - 14, 160), (4.4, y1 - 13, 118), (4, y1 - 14, 100)], 4), .16, 'Wool', (.7, .66, .56), seg=5); m.lathe([[.5, 0]], 'Plain') if False else m.ball((4, y1 - 14, 98.6), (.8, .8, 1.8), 'Plain', IVORY, seg=8, rings=6); m.tube(curve([(3.6, y0 + 12, 202), (4.6, y0 + 13, 150), (6, y0 + 16, 100), (7.4, y0 + 24, 81.2), (5.6, y0 + 40, 80.9), (7, y0 + 52, 80.9)], 5), .16, 'Wool', (.7, .66, .56), seg=5)
    # the sign: tubes with blacked-out bends on a steel frame, made to be read from the road (looking to +x, right is +y)
    m = Model('Motel_Neon'); G = {'V': [[(0, 1), (.38, 0), (.76, 1)]], 'A': [[(0, 0), (.4, 1), (.8, 0)], [(.16, .36), (.64, .36)]], 'C': [[(.74, .82), (.60, .96), (.38, 1), (.12, .86), (0, .5), (.12, .14), (.38, 0), (.60, .04), (.74, .18)]], 'N': [[(0, 0), (0, 1), (.7, 0), (.7, 1)]], 'Y': [[(0, 1), (.38, .48), (.76, 1)], [(.38, .48), (.38, 0)]]}
    y = 62; s = 17; z0 = 90; pal = (.66, .60, .55); last = None
    for ch in 'VACANCY':
        for st in G[ch]:
            pts = [(-4.6, y + p[0] * s, z0 + p[1] * s) for p in st]; fine = curve(pts, 3) if ch == 'C' else [q for i in range(len(pts) - 1) for q in [tuple(np.array(pts[i]) * (1 - t) + np.array(pts[i + 1]) * t) for t in (0, .06, .5, .94)]] + [pts[-1]]
            m.tube(fine, .62, 'Plain', pal, seg=8); m.tube([(-4.6, *pts[0][1:]), (-2.4, *pts[0][1:])], .66, 'Plain', DARK, seg=8); m.tube([(-4.6, *pts[-1][1:]), (-2.4, *pts[-1][1:])], .66, 'Plain', DARK, seg=8)
            if last: m.tube(curve([last, (-1.9, (last[1] + pts[0][1]) / 2, min(last[2], pts[0][2]) - 2.6), (-2.4, *pts[0][1:])], 4), .3, 'Plain', DARK, seg=5)
            last = (-2.4, *pts[-1][1:])
        y += s * .80 + 5.2
    for z in (z0 + 2.4, z0 + s - 2.4): m.box((-3.2, 56, z - .5), (-2.4, 190, z + .5), 'Steel', (.25, .24, .23), .2, along=1)
    for q in (56, 122, 189): m.box((-3.3, q, z0 - 3), (-2.5, q + 1, z0 + s + 3), 'Steel', (.25, .24, .23), .2, along=2)
    for q in (57, 189.4): m.tube([(-2.8, q, z0 + s + 3), (-2.8, q, 201)], .12, 'Chrome', seg=4)
    m.box((-8, 196, 80.6), (3, 214, 88), 'Plain', (.05, .05, .052), .8); m.tube(curve([last, (-2, 193, 100), (-3, 197, 92), (-3, 200, 87)], 4), .35, 'Plain', DARK, seg=6); m.tube(curve([(3, 208, 83), (7, 210, 82), (8.6, 212, 76), (4, 214, 50), (3, 214, 34)], 4), .35, 'Plain', DARK, seg=6); m.box((.2, 209, 24), (1.2, 219, 36), 'Plain', IVORY, .3); m.box((1, 211.5, 29), (4, 216.5, 34), 'Plain', DARK, .5)

def radiator(name='Motel_Radiator'):
    m = Model(name); I = (.36, .34, .29); n = 15
    for i in range(n):
        y = -63 + 9 * i
        for x in (6, 15): m.tube([(x, y, 11), (x, y, 14), (x, y, 60), (x, y, 64)], [2.6, 2.0, 2.0, 2.6], 'Enamel', I, seg=8)
        for z in (11, 64): m.tube([(4, y, z - 1.4), (6, y, z), (15, y, z), (17, y, z - 1.4)], [2.4, 3.6, 3.6, 2.4], 'Enamel', I, seg=10)
        if i in (0, n - 1): [m.tube([(x, y, 11), (x, y, 1.5), (x, y, 0)], [1.8, 2, 2.6], 'Enamel', I, seg=8) for x in (6, 15)]
    for z in (13, 62): m.tube([(10.5, -63, z), (10.5, 63, z)], 1.8, 'Enamel', I, seg=8)
    m.tube([(10.5, 63, 13), (10.5, 73, 13), (10.5, 76, 11), (10.5, 76, 0)], 1.3, 'Steel', (.45, .36, .26), seg=8); m.at((10.5, 76, 13)); m.lathe([[1.8, 0], [1.8, 3], [.7, 3.4], [.7, 6], [2.6, 6.4], [2.8, 7.6], [.1, 8]], 'Chrome', BRASS, seg=12); m.at()

def snow():
    """What came in with whoever came in, and the mat."""
    m = Model('Motel_Blown'); r = np.random.default_rng(4); ph = r.uniform(0, 6.3, 6)
    def f(u, v):
        a = (v - .5) * 2; x = 1 + (96 + 22 * math.sin(3 * a + ph[0]) + 11 * math.sin(9 * a + ph[1])) * u; y = -170 + a * (46 + 20 * min(1, 3 * u)); tread = math.exp(-((y + 166 + 6 * math.sin(x * .05)) / 17) ** 2)
        h = (1 - u) ** 1.7 * (1.4 + 5.2 * abs(a) ** 2.2 + .8 * math.sin(x * .13 + ph[2]) * math.sin(y * .1)) * (1 - .8 * tread) + .5 * math.sin(x * .31 + y * .2) * math.sin(y * .27 + ph[3]) * (1 - u) ** .5; swept = -218 < y < -118 and x < 9 + (y + 216) * .52; return (x, y, max(-.6, min(h, .7 + .2 * math.sin(x * .4) * math.sin(y * .3)) if swept else h + .35 - 1.6 * u ** 2 - 6 * max(0, abs(a) - .84)))
    m.sheet(f, 34, 34, 'Snow', size=(100, 130))
    for _ in range(46): x, y = r.uniform(60, 250), -170 + r.normal(20, 46); q = r.uniform(.4, 1.5); m.ball((x, y, .1), (q * 1.8, q * 1.3, q * .4), 'Snow', seg=7, rings=4)
    m.sheet(lambda u, v: (50 + 62 * u, -220 + 100 * v + 3 * u, 1.0 + .9 * max(0, u - .85) / .15 * math.sin(3 * v + .4) ** 6 * 3), 16, 10, 'Wool', (.075, .065, .055), size=(62, 100)); m.box((50, -220, .1), (111, -120, .7), 'Plain', DARK, .2)
    d = Model('Motel_Dirt')       # where people walk
    for i, (x, y, w, k, q) in enumerate(((120, -150, 150, 'dirtA', 20), (190, -110, 170, 'dirtB', 80), (300, -100, 170, 'dirtA', 140), (400, -40, 130, 'dirtB', 10), (425, 90, 120, 'dirtA', 60), (560, -120, 170, 'dirtB', 200), (610, 100, 130, 'dirtA', 310), (90, -210, 110, 'dirtB', 250), (110, 190, 130, 'dirtB', 30))): flat_card(d, x, y, .12 + .02 * i, w, w, k, q)

# ---------------------------------------------------------------- the counter and what is behind it
def counter():
    m = Model('Motel_Counter'); y0, y1 = -60, W - .5; f = C0 + 9; t = VEN
    m.box((f, y0 + 3, 9), (f + 3, y1, 98), 'Motelpanel', (.75, .7, .62), .1); m.box((f + 6, y0 + 6, 0), (C1 - 8, y1, 9), 'Plain', DARK, .2)
    m.box((f, y0 + 2, 6), (C1 - 4, y0 + 5, 99), 'Pine', t, .4, along=2)
    for y in np.linspace(y0 + 2, y1 - 6, 6): m.box((f - 2.2, y, 10), (f + .6, y + 6, 97), 'Pine', t, .7, along=2)
    for z0, z1 in ((9, 17), (90, 98)): m.box((f - 1.8, y0 + 2, z0), (f + .6, y1, z1), 'Pine', t, .7, along=1)
    m.box((f - .9, y0 + 3, 17), (f + .3, y1, 27), 'Steel', (.40, .36, .30), .1, along=1)        # shoes have been at it
    # the top: laminate, its front edge worn through to the board in the middle
    m.box((C0, y0 - 3, 98), (C1, y1, CZ), 'Formica', (.62, .50, .38), 1.6, seg=3, along=1); r = random.Random(2)
    pts = np.linspace(-34, 150, 44); w = [max(.08, 1.15 * math.exp(-((y - 20) / 48) ** 2) + r.uniform(-.14, .2)) for y in pts]
    V = [(C0 + .02 + (0 if a > 0 else 0), y, 0) for y in pts for a in (0, 1)]; V = []
    for y, q in zip(pts, w): V += [(C0 - .06, y, CZ - 1.3 - 1.5 * q), (C0 - .06, y, CZ - 1.5), (C0 + .42, y, CZ - .42), (C0 + 1.6, y, CZ + .07), (C0 + 1.6 + 2.3 * q, y, CZ + .07)]
    m.add(V, [[5 * i + j, 5 * i + 5 + j, 5 * i + 6 + j, 5 * i + 1 + j] for i in range(len(pts) - 1) for j in range(4)], 'Pine', (.62, .47, .33), smooth=True, along=1)
    for z in (36, 66): m.box((f + 3, y0 + 5, z), (C1 - 8, y1, z + 2), 'Pine', (.5, .38, .26), .3, along=1)
    for y in (60, 180): m.box((f + 3, y, 9), (C1 - 8, y + 2, 98), 'Pine', (.5, .38, .26), .3, along=2)
    for i in range(7): z = 38.2 + 4.3 * (i % 4); y = 12 + 26 * (i // 4); m.box((490, y + r.uniform(-1, 1), z), (516 + r.uniform(-2, 2), y + 21, z + 4.1), 'Plain', ((.40, .32, .06), (.16, .04, .03), (.35, .34, .30))[i % 3], .4)
    m.box((494, 90, 68), (518, 124, 80), 'Steel', (.14, .20, .17), 1); m.tube([(510, 100, 80), (510, 102, 83), (510, 112, 83), (510, 114, 80)], .5, 'Chrome', seg=6)
    # behind: a low cabinet along the wall
    b = Model('Motel_Cabinet'); b.box((656, 8, 6), (L - 2, 288, 74), 'Wood', (.75, .7, .62), .5, along=1); b.box((662, 12, 0), (L - 2, 284, 6), 'Plain', DARK, .2); b.box((651, 4, 74), (L - .5, 292, 78), 'Formica', (.55, .44, .33), 1, along=1)
    for i in range(6): y = 10 + 46 * i; b.box((654.4, y, 9), (657, y + 44, 71), 'Wood', (.88, .82, .74), .7, along=2); q = y + (39 if i % 2 == 0 else 5); b.tube([(654.6, q, 50), (652.4, q, 50), (652.4, q, 60), (654.6, q, 60)], .45, 'Chrome', BRASS, seg=6)
    for i, (y, w, c) in enumerate(((40, 30, (.10, .03, .025)), (41, 28, (.04, .06, .09)), (39, 31, (.22, .19, .12)))): b.at((676, y, 78 + 4 * i), (0, 0, (4, -7, 2)[i])); b.box((-11, -w / 2, 0), (11, w / 2, 3.9), 'Plain', c, .4)
    b.at((672, 88, 78)); b.lathe([[3.2, 0], [3.8, .4], [4.1, 9], [3.9, 9.2], [3.5, 1], [.1, .9]], 'Plain', IVORY, seg=20, cap=False); b.lathe([[3.8, 5], [.1, 5]], 'Plain', (.02, .01, .006), seg=16, cap=False); b.at((676, 203, 78), (0, 0, 6)); b.box((-14, -18, 0), (14, 18, 14), 'Carton', bevel=.4); b.at()
    s = Model('Motel_Stool'); s.lathe([[20, 0], [20, 1.5], [17, 3], [4, 6], [2.6, 9], [2.6, 58]], 'Chrome', seg=22); s.tube([(16 * math.cos(q), 16 * math.sin(q), 24) for q in np.linspace(0, 6.283, 25)[:-1]], .9, 'Chrome', closed=True, seg=6); [s.tube([(2, 0, 24), (16 * math.cos(q), 16 * math.sin(q), 24)], .6, 'Chrome', seg=6) for q in (0, 2.1, 4.2)]; s.lathe([[17, 58], [18, 59], [18.6, 63], [17.6, 66], [12, 67.2], [.1, 66.4]], 'Plain', TEAL, seg=26)

def keyboard():
    """Sixteen holes for letters, and sixteen hooks with a key on each."""
    m = Model('Motel_KeyBoard'); x = L; y0, y1, z0, z1 = 26, 218, 109, 197; r = random.Random(12); t = (.42, .25, .14)
    m.box((x - 2, y0, z0), (x, y1, z1), 'Pine', t, .3, along=1)
    for a, b, c, d in ((y0 - 2, y1 + 2, z1 - 1, z1 + 2.4), (y0 - 2, y0 + 1, z0, z1), (y1 - 1, y1 + 2, z0, z1)): m.box((x - 11, a, c), (x, b, d), 'Pine', t, .5, along=1 if b - a > 9 else 2)
    m.box((x - 3.6, y0 - 2, z0 - 2.4), (x, y1 + 2, z0 + 1), 'Pine', t, .5, along=1)
    for row in (0, 1):
        zb = 179 - 42 * row - .5; m.box((x - 10, y0, zb - 1.2), (x - 1, y1, zb), 'Pine', t, .25, along=1)
        if row: m.box((x - 10.4, y0, zb + 16.5), (x - 1, y1, zb + 18), 'Pine', t, .3, along=1)
        for i in range(8):
            y = KY(i); n = row * 8 + i
            if i: m.box((x - 9.6, y - 12, zb), (x - 1, y - 11, zb + 17), 'Pine', t, .2, along=2)
            for q in range(0 if n == 11 else r.choice((1, 1, 2, 3))):      # a card for everybody who came
                w = 11 + r.uniform(-1, 1); a = r.uniform(-9, 9); m.at((x - 4 - 1.3 * q, y + r.uniform(-1.5, 1.5), zb + .2), (a, -8 + 4 * q, 0)); m.box((0, -w / 2, 0), (.12, w / 2, 11.5 + r.uniform(0, 5)), 'Plain', r.choice(((.60, .56, .44), (.46, .36, .22), (.55, .56, .52))), 0); m.at()
            m.box((x - 2.6, y - 3.6, zb - 7.4), (x - 1.9, y + 3.6, zb - 2.8), 'Chrome', BRASS, .15); back_card(m, x - 2.68, y - 3.4, zb - 7.2, 6.8, 4.2, 'no%d' % (n + 1))
            m.at((x - 2, y, zb - 9.6), (0, -90, 0)); m.lathe([[1.1, 0], [1, .4], [.4, .6]], 'Chrome', BRASS, seg=10); m.at(); m.tube(curve([(x - 2.4, y, zb - 9.6), (x - 4.4, y, zb - 9.8), (x - 5.3, y, zb - 11.2), (x - 4.8, y, zb - 12.6), (x - 5.6, y, zb - 12.9)][:4], 4), .24, 'Chrome', BRASS, seg=6)
    # the keys: ring, blade with its teeth, a worn tag with its number. Each hangs a little differently; 12 has been turned to face the room
    k = Model('Motel_Keys'); r = random.Random(5)
    for n in range(16):
        a, b, o = (3, -4, (L - 5.4, KY(n), 168.5 - 42 * (n // 8) - 1)) if n == 11 else (r.uniform(-9, 9), r.uniform(-16, 12), (L - 5.4, KY(n), 168.5 - 42 * (n // 8) - 1)); k.at(o, (a, 0, b)); s = r.choice((-1, 1))
        k.tube([(0, 1.5 * math.sin(q), -1.35 + 1.5 * math.cos(q)) for q in np.linspace(0, 6.283, 17)[:-1]], .13, 'Chrome', closed=True, seg=5); k.M = k.M @ Matrix.Translation((.7, s * 1.0, -2.4)) @ R((s * -14 + r.uniform(-6, 6), 0, 0)).to_4x4()
        k.extrude([(1.25 * math.cos(q), -1.5 + 1.35 * math.sin(q)) for q in np.linspace(0, 6.283, 13)[:-1]], 0, -.13, .13, 'Chrome', BRASS); k.extrude([(-.42, -2.6), (.42, -2.6), (.42, -6.9), (.1, -7.4), (-.42, -7), (-.42, -6.4), (-.16, -6.1), (-.42, -5.7), (-.42, -5.2), (-.1, -4.9), (-.42, -4.5), (-.42, -4), (-.2, -3.7), (-.42, -3.4)], 0, -.12, .12, 'Chrome', BRASS)
        k.at(o, (a, 0, b)); k.M = k.M @ Matrix.Translation((-.7, s * -.7, -2.6)) @ R((s * 5, 0, 0)).to_4x4(); P = [(0, 0), (1.3, -1.1), (2.9, -4.4), (1.3, -8.4), (0, -9.2), (-1.3, -8.4), (-2.9, -4.4), (-1.3, -1.1)]; f = r.uniform(.8, 1.15); k.extrude(P, 0, -.16, .16, 'Plain', (.24 * f, .035, .02)); SP(k, [(-.24, -2.1, -5.7), (-.24, 2.1, -5.7), (-.24, 2.1, -3.1), (-.24, -2.1, -3.1)], 'no%d' % (n + 1))
    k.at()

def clocks():
    m = Model('Motel_Clock'); m.at((0, 0, 0), (0, -90, 0)); m.lathe([[16.2, 0], [17, .8], [17, 3], [15.9, 4.4], [15.2, 3.8]], 'Wood', (.45, .36, .28), seg=36); m.at(); u0, v0, u1, v1 = SPOT['face']; n = 32; r = 15.4; V = [(-3.95, r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    m.add(V, [list(range(n))], 'Motel', uv=[[((u0 + u1) / 2 + (u1 - u0) / 2 * p[1] / r, (v0 + v1) / 2 + (v1 - v0) / 2 * p[2] / r) for p in V]])
    h = Model('Motel_Hands')
    for y, k, a, b in CLOCKS:
        for q, l, w in ((a * 30 + b / 2, 7.6, .95), (b * 6, 12.6, .62)): q = math.radians(q); d = (math.sin(q), math.cos(q)); h.tube([(L - 4.6 - (.9 if l > 8 else 0), y - d[0] * 1.8, 230 - d[1] * 1.8), (L - 4.6 - (.9 if l > 8 else 0), y + d[0] * l, 230 + d[1] * l)], [w, w * .55], 'Plain', DARK, seg=6)
        h.ball((L - 5.6, y, 230), 1.2, 'Chrome', BRASS, seg=8, rings=6); h.box((L - .8, y - 14, 206.2), (L, y + 14, 212.4), 'Plain', DARK, .1); back_card(h, L - .9, y - 13.6, 206.5, 27.2, 5.6, k)

def small():
    """What stands on the counter and the cabinet."""
    m = Model('Motel_Lantern')       # battery lantern: base with a switch, lit tube behind ribs, cap, wire handle
    g = (.10, .13, .10); m.lathe([[7.4, 0], [7.8, .6], [7.8, 5], [7, 6.4], [6.2, 7]], 'Plain', g, seg=24); m.lathe([[2.2, 7], [2.3, 8], [2.3, 16.5], [1.4, 17.4]], 'MotelLamp', seg=16); m.lathe([[5.7, 7], [6.0, 8], [6.0, 17], [5.6, 18]], 'Glass', seg=20, cap=False); m.lathe([[6.4, 18], [7, 18.4], [6.8, 20], [5, 22], [2, 23], [.1, 23.2]], 'Plain', g, seg=24)
    for q in np.arange(4) * math.pi / 2 + .5: m.tube([(6.5 * math.cos(q), 6.5 * math.sin(q), 6.6), (6.6 * math.cos(q), 6.6 * math.sin(q), 18.4)], .3, 'Chrome', seg=6)
    m.tube(curve([(0, -7, 19.4), (2, -7.4, 24), (5, -4, 30), (5.6, 0, 31.4), (5, 4, 30), (2, 7.4, 24), (0, 7, 19.4)], 4), .28, 'Chrome', seg=6); m.box((-8.6, -1, 2), (-7.4, 1, 4), 'Plain', (.4, .04, .02), .3)
    m = Model('Motel_Bell'); m.lathe([[4.4, 0], [4.6, .5], [4.4, 1.2], [4.2, 1.6]], 'Wood', seg=22); m.lathe([[4.1, 1.8], [4, 3.1], [3.1, 4.9], [1.1, 5.8], [.5, 5.9], [.5, 6.6], [.95, 6.8], [.85, 7.3], [.1, 7.4]], 'Chrome', (.9, .74, .46), seg=26, cap=False)
    m = Model('Motel_Book'); m.box((-16, -24.5, 0), (16, 24.5, .9), 'Plain', (.045, .06, .05), .3)      # open towards the guest, who looks to +x
    u0, v0, u1, v1 = SPOT['book']; um = (u0 + u1) / 2; k = 10
    for s in (-1, 1):
        m.box((-14.8, s * 1.8, .9), (14.8, s * 22.4, 2.3), 'Plain', (.64, .60, .48), .2); g = lambda t: (s * (.15 + 22.3 * t), 1.0 + 1.75 * min(1, 7 * t) ** .5 - .2 * t); V = [(x, *g(j / k)) for j in range(k + 1) for x in (-14.6, 14.6)]; U = lambda j: um + s * (u1 - um) * j / k
        m.add(V, [[2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1] for j in range(k)], 'Motel', uv=[[(U(j), v0), (U(j + 1), v0), (U(j + 1), v1), (U(j), v1)] for j in range(k)], smooth=True)
    m.at((-7.5, 12, 3.15), (0, 0, 64)); m.tube([(-6.6, 0, 0), (-5.4, 0, .1), (5, 0, .3), (6.6, 0, .3)], [.06, .36, .42, .3], 'Plain', (.03, .04, .12), seg=8); m.at()
    m.tube(curve([(-1, 17.5, 3.1), (-2, 23, 2.6), (-5, 27, .5), (-1, 31, .3), (6, 33, .3), (13, 36, .3)], 4), .14, 'Chrome', seg=5); m.lathe([[0.1, 0]], 'Chrome') if False else m.ball((13.5, 36.2, .5), (1.3, 1.3, .5), 'Chrome', seg=10, rings=6)
    m = Model('Motel_Cards'); r = random.Random(8)      # rack of cards to be filled in, and the little sign
    for i in range(4): x = -9 + 5 * i; z = 3 + 3.2 * i; m.box((x, -11, 0), (x + .8, 11, z + 5), 'Wood', (.8, .74, .66), .3, along=1); [m.at((x + 1.2 + .5 * j, r.uniform(-1, 1), z - 1), (0, 9, 0)) and m.box((0, -9.6, 0), (.12, 9.6, 12.5), 'Plain', (.62, .58, .44), 0) and back_card(m, -.05, -9.4, .2, 18.8, 12, 'card') for j in range(2 + i % 2)]; m.at()
    for s in (-1, 1): m.box((-9.4, s * 11, 0), (10, s * 12.2, 6), 'Wood', (.8, .74, .66), .3, along=0)
    m.box((-9.4, -12, 0), (10, 12, 1), 'Wood', (.8, .74, .66), .3, along=1)
    m = Model('Motel_Ring'); m.add([(-4, -8, 0), (-4, 8, 0), (0, 8, 9), (0, -8, 9), (4, -8, 0), (4, 8, 0)], [[0, 1, 2, 3], [5, 4, 3, 2]], 'Plain', (.66, .62, .5)); q = .06; SP(m, [(-4 - q, -7.8, .1), (-4 - q, 7.8, .1), (-q, 7.8, 8.9), (-q, -7.8, 8.9)], 'ring')
    m = Model('Motel_Phone'); m.extrude([(-10, 0), (10, 0), (10, 7.6), (6, 8.2), (-10, 3)], 1, -11, 11, 'Plain', (.17, .16, .13)); u = SPOT['phone']; m.card([(-9.3, -3.6, 3.5), (-9.3, 8.4, 3.5), (4, 8.4, 7.72), (4, -3.6, 7.72)], 'Motel', u)      # off the hook
    for y in (-9.4, -5.6): m.box((-8, y - 1, 3.4), (-5.6, y + 1, 6.6), 'Plain', (.17, .16, .13), .4) if False else None
    m.box((-8, -10, 4), (7, -4.8, 9), 'Plain', (.14, .13, .11), .8)
    m.at((-20, 2, 2.4), (0, 0, 74)); m.tube([(-9, 0, .4), (-6, 0, 1.6), (0, 0, 2.2), (6, 0, 1.6), (9, 0, .4)], [2.0, 1.6, 1.4, 1.6, 2.0], 'Plain', (.17, .16, .13), seg=12); [m.lathe([[.1, 0]], 'Plain') if False else m.ball((x, 0, -.4), (3.1, 3.1, 1.9), 'Plain', (.17, .16, .13), seg=14, rings=8) for x in (-9, 9)]; m.at()
    a, b = np.array((-17.6, -7.4, 1.5)), np.array((-6, -11.4, 1.5)); c = [a + (b - a) * t + np.array((-7 * math.sin(math.pi * t), -7 * math.sin(math.pi * t), 0)) for t in np.linspace(0, 1, 100)]; m.tube([(p[0] + .75 * math.cos(i * .95), p[1] + .4 * math.cos(i * .95), .95 + .75 * math.sin(i * .95)) for i, p in enumerate(c)], .2, 'Plain', (.12, .11, .09), seg=4); m.tube(curve([(10, 4, 1.5), (16, 6, .5), (22, 9, .4), (29, 9, .3), (30.5, 9, -4), (30.5, 9, -30)], 4), .28, 'Plain', DARK, seg=5)
    m = Model('Motel_Buckets')      # five ice buckets in each other, one lid
    for i in range(5): m.at((.4 * math.sin(i * 2), .4 * math.cos(i * 3), 5.2 * i), (1.2 * math.sin(i), 1.2 * math.cos(2 * i), 0)); c = (.20, .12, .055) if i != 2 else (.33, .30, .22); m.lathe([[7.6, 0], [8, .5], [9.6, 14.6], [10.2, 15], [10.2, 16.2], [9.6, 16.4], [9.2, 15.8], [7.7, 1.2], [.1, 1.1]], 'Plain', c, seg=26, cap=False); m.lathe([[9.05, 10.0], [9.35, 10.4], [9.45, 12.4], [9.25, 12.8]], 'Chrome', BRASS, seg=26, cap=False)
    m.at((0, 0, 20.8 + 16.4), (3, 0, 0)); m.lathe([[10.4, 0], [10.6, .6], [9.6, 1.8], [2, 2.8], [1, 3], [1, 4], [1.8, 4.6], [1.4, 5.6], [.1, 5.8]], 'Plain', (.20, .12, .055), seg=26); m.at()
    m = Model('Motel_Tray'); m.box((-14, -21, 0), (14, 21, .8), 'Plain', (.17, .06, .035), .3); [m.tube(q, .7, 'Plain', (.17, .06, .035), seg=6) for q in ([(-14, -21, 1), (-14, 21, 1)], [(14, -21, 1), (14, 21, 1)], [(-14, -21, 1), (14, -21, 1)], [(-14, 21, 1), (14, 21, 1)])]
    for i in range(6):       # six glasses upside down, paper caps on two of them
        m.at((-6.2 + 12.4 * (i % 2), -13 + 13 * (i // 2), .85)); m.lathe([[3.7, 0], [3.8, .3], [3.2, 9.6], [2.9, 10], [.1, 9.4]], 'Glass', seg=18, cap=False)
        m.lathe([[3.95, 0], [3.95, .2], [3.7, 4.0]] if i % 3 else [[3.3, 9], [3.35, 10.2], [.1, 10.4]], 'Plain', (.66, .64, .56), seg=18, cap=False)
    m.at()
    m = Model('Motel_Slip'); m.box((-5, -3.8, 0), (5, 3.8, .7), 'Plain', (.64, .61, .5), .1); flat_card(m, 0, 0, .78, 7.4, 9.8, 'slip')
    m = Model('Motel_Radio'); m.box((-8, -17, 0), (8, 17, 19), 'Wood', bevel=2.2, seg=3, along=1); m.box((-8.6, -15, 2.4), (-7.8, 4, 17), 'Wool', (.30, .23, .14), .3); [m.box((-9, -14.6, 3.6 + 2.2 * i), (-8.4, 3.6, 4.4 + 2.2 * i), 'Chrome', BRASS, .2) for i in range(6)]; m.box((-8.8, 5.6, 9), (-7.8, 15.6, 16.6), 'Plain', (.36, .32, .2), .3)
    for y in (7.8, 13.4): m.at((-8, y, 5), (0, -90, 0)); m.lathe([[1.9, 0], [1.8, 1.6], [1.5, 2.2], [.1, 2.3]], 'Plain', IVORY, seg=14); m.at()
    m = Model('Motel_Clip'); m.box((-.6, -12, -16), (0, 12, 16), 'Pine', (.45, .30, .18), .3, along=2); m.box((-1.8, -5, 12.6), (-.4, 5, 16.6), 'Chrome', bevel=.5); back_card(m, -.75, -10.6, -14.6, 21.2, 28, 'wake')

# ---------------------------------------------------------------- the lobby
def chair():
    """Bent steel tube, seat and back in vinyl; it looks to +x."""
    for name, tint, tape in (('Motel_Chair', TEAL, 0), ('Motel_ChairB', (.13, .055, .03), 1)):
        m = Model(name); w = 26
        for s in (-1, 1): m.tube(curve([(-26, s * w, 1.2), (24, s * w, 1.2), (27, s * w, 6), (25, s * w, 40), (22, s * w, 60), (16, s * w, 63), (-22, s * w, 60), (-27, s * w, 56)], 4) + [(-31, s * w, 80)], 1.3, 'Chrome', seg=10); m.sheet(lambda u, v, s=s: (-20 + 38 * u, s * w + 2.7 * math.cos(math.pi * 2 * v), 62.8 + 1.3 * math.sin(math.pi * 2 * v) - 1.2 * (1 - u)), 6, 10, 'Wood', (.9, .85, .8), size=(38, 14)); [m.add([(x, s * w + 2.7 * math.cos(q), 62.8 + 1.3 * math.sin(q) - (1.2 if x < 0 else 0)) for q in np.linspace(0, 6.283, 11)[:-1]], [list(range(10))], 'Wood', (.9, .85, .8)) for x in (-20, 18)]
        for x in (-24, 20): m.tube([(x, -w, 1.2 if x < 0 else 1.2), (x, w, 1.2)], 1.0, 'Chrome', seg=8)
        def seat(u, v):       # a loaf with a welt round it, flattened where people sit
            a = 2 * math.pi * u; q = math.copysign(abs(math.cos(a)) ** .45, math.cos(a)); p = math.copysign(abs(math.sin(a)) ** .45, math.sin(a)); k = [1, 1.02, 1.0, .93, .80, .5, .02][v]; z = [36, 38, 43.4, 46, 46.8, 46.2, 45.2][v]; return (2 + 25 * q * k, 23.5 * p * k, z + .06 * (2 + 25 * q * k) + .25 * math.sin(3 * a + v))
        m.sheet(lambda u, v: seat(u, int(round(v * 6))), 40, 6, 'Plain', tint, size=(150, 40)); m.box((-22, -22, 34.6), (25, 22, 38), 'Plain', DARK, .8); m.tube([tuple(np.array(seat(i / 40, 1)) * [1.005, 1.005, 1]) for i in range(40)], .55, 'Plain', tuple(.7 * c for c in tint), closed=True, seg=6)
        def rest(u, v): y = -23 + 46 * u; z = 52 + 33 * v; e = (min(1, 9 * u, 9 * (1 - u)) * min(1, 7 * v, 7 * (1 - v))) ** .4; return z, y, e
        for s in (1, -1): m.sheet(lambda u, v, s=s: (lambda z, y, e: (-23.6 - .27 * (z - 52) + s * (3.2 if s > 0 else 1.2) * e - 1.2 * (1 - ((y) / 23) ** 2), y, z))(*rest(u, v)), 14, 12, 'Plain', tint, size=(46, 33))
        for y in (-12, 0, 12): m.ball((-23.4 - .27 * 17 + 2.0 - (1.2 * (1 - (y / 23) ** 2)), y, 69), (.5, 1, 1), 'Plain', tuple(.6 * c for c in tint), seg=10, rings=6)
        for s in (-1, 1): m.tube([(-30.4, s * w, 78), (-29, s * 21, 76)], .9, 'Chrome', seg=6); m.tube([(-26, s * w, 60), (-25.4, s * 22, 60)], .9, 'Chrome', seg=6); m.tube([(24.6, s * w, 38), (18, s * 20, 35.5)], .9, 'Chrome', seg=6); m.tube([(-25, s * w, 57), (-22, s * 21, 36)], .9, 'Chrome', seg=6)
        if tape: m.at((13, -7, 47.95), (0, -4, 28)); m.box((-1.6, -8, 0), (1.6, 8, .14), 'Plain', (.30, .30, .29), .02); m.at((12, -6, 48.1), (0, -4, -52)); m.box((-1.6, -7, 0), (1.6, 7, .14), 'Plain', (.27, .27, .26), .02); m.at()
def lobby():
    m = Model('Motel_SideTable')
    m.box((-26, -22, 42), (26, 22, 45), 'Wood', bevel=.9, along=0); m.box((-22, -18, 14), (22, 18, 16), 'Wood', bevel=.6, along=0); [m.tube([(x * .9, y * .9, 42), (x, y, 0)], [2, 1.1], 'Wood', seg=8) for x in (-22, 22) for y in (-18, 18)]
    m.at((-12, 8, 45)); m.lathe([[8, 0], [8.4, 1], [5, 3], [3.4, 6], [7.6, 14], [8.4, 20], [6, 27], [2, 30], [1.2, 36]], 'Plain', (.14, .085, .03), seg=24); m.lathe([[17, 34], [17.2, 34.4], [11, 58], [10.8, 58.4], [10.6, 58], [16.6, 34.4]], 'Wool', (.36, .30, .19), seg=30, cap=False); m.tube([(0, 0, 36), (0, 0, 60)], .4, 'Chrome', BRASS, seg=6); m.at()
    m.at((12, -8, 45.1), (0, 0, 14)); m.box((-10.5, -14, 0), (10.5, 14, .5), 'Plain', (.55, .52, .44), .1); SP(m, [(10.4, -13.9, .6), (-10.4, -13.9, .6), (-10.4, 13.9, .6), (10.4, 13.9, .6)][::-1] if False else [(10.4, 13.9, .6), (-10.4, 13.9, .6), (-10.4, -13.9, .6), (10.4, -13.9, .6)][::1], 'mag1'); m.at((14, -5, 45.75), (0, 0, -9)); m.box((-10.5, -14, 0), (10.5, 14, .4), 'Plain', (.55, .52, .44), .1); SP(m, [(10.4, 13.9, .5), (-10.4, 13.9, .5), (-10.4, -13.9, .5), (10.4, -13.9, .5)], 'mag2')
    m.at((6, 16, 45)); m.lathe([[5, 0], [6.4, .4], [7, 2.6], [6.6, 3], [5.6, 1.2], [.1, .9]], 'Glass', (1, 1, 1), seg=20, cap=False); m.at((0, 0, 16.1), (0, 0, 6)); m.box((-17, -13, 0), (17, 13, 1.6), 'Plain', (.60, .57, .5), .3); SP(m, [(17, 12.9, 1.7), (-17, 12.9, 1.7), (-17, -12.9, 1.7), (17, -12.9, 1.7)], 'news'); m.at()
    # a small set on a wire stand, its glass dark; a chair was pulled away from it. It looks to +x
    m = Model('Motel_TV'); c = (.055, .05, .045); m.box((-19, -26, 50), (12, 26, 90), 'Plain', c, 2.2, seg=3); m.box((-34, -17, 54), (-18, 17, 84), 'Plain', c, 3, seg=3); m.box((11.5, -24.6, 52), (13.6, 12.6, 88.6), 'Wood', (.8, .7, .6), .8, along=1)
    def tube(u, v): a, b = 2 * u - 1, 2 * v - 1; k = 1 - .05 * b * b; k2 = 1 - .05 * a * a; return (14.4 - 1.5 * (a * a + b * b), -6 + 16.2 * a * k, 70.4 + 14.6 * b * k2)
    m.sheet(tube, 14, 12, 'Glass', size=(30, 30)); m.sheet(lambda u, v: tuple(np.array(tube(u, v)) - [.25, 0, 0]), 14, 12, 'Chrome', (.016, .020, .020), size=(200, 200)); m.tube([tuple(np.array(tube(u, v)) + [.1, 0, 0]) for u, v in [(i / 10, 0) for i in range(10)] + [(1, i / 10) for i in range(10)] + [(1 - i / 10, 1) for i in range(10)] + [(0, 1 - i / 10) for i in range(10)]], .8, 'Plain', DARK, closed=True, seg=6)
    for z in (80, 71): m.at((12, 19.4, z), (0, 90, 0)); m.lathe([[3.4, 0], [3.4, .6], [2.2, .8], [2, 3], [.1, 3.2]], 'Chrome', seg=18); m.at()
    for i in range(7): m.box((12, 15.6, 54 + 1.5 * i), (12.8, 23.4, 54.7 + 1.5 * i), 'Plain', DARK, .1)
    for s, h in ((-1, 44), (1, 36)): m.tube([(-10, s * 1.5, 91), (-14 if s > 0 else -8, s * (h * .7), 91 + h)], [.35, .16], 'Chrome', seg=6)
    m.box((-14, -4, 89.6), (-6, 4, 92), 'Plain', DARK, 1); [m.tube([(x, y, 50), (x * 1.1, y * 1.05, 24), (x * 1.2, y * 1.1, 5)], .8, 'Chrome', BRASS, seg=8) for x in (-20, 14) for y in (-24, 24)]; [m.tube([(-20, -24, z), (14, -24, z), (14, 24, z), (-20, 24, z)], .7, 'Chrome', BRASS, closed=True, seg=6) for z in (49.2, 22)]; [m.tube([(x, -24, 22), (x, 24, 22)], .3, 'Chrome', BRASS, seg=5) for x in range(-16, 14, 5)]; [m.at((x * 1.2, y * 1.1, 2.6), (90, 0, 20)) and m.lathe([[2.4, -.8], [2.6, -.4], [2.6, .4], [2.4, .8]], 'Plain', DARK, seg=14) for x in (-20, 14) for y in (-24, 24)]; m.at()
    m.tube(curve([(-34, 5, 60), (-39, 8, 40), (-38, 12, 8), (-36, 22, .6), (-30, 34, .5), (-34, 42, .5)], 4), .35, 'Plain', DARK, seg=5)
    # what is told about the county: a wooden rack on the wall, some of it taken. It looks to +y
    m = Model('Motel_Leaflets'); r = random.Random(4); t = (.85, .78, .7); m.box((-33, 0, 0), (33, 1.6, 104), 'Wood', t, .4, along=2); [m.box((x - 1, 0, 0), (x + 1, 14 if abs(x) > 30 else 11, 104), 'Wood', t, .4, along=2) for x in (-33, 33)]
    for j in range(3):
        z = 4 + 33 * j; m.at(); m.box((-33, 1, z), (33, 13, z + 1.4), 'Wood', t, .3, along=0); m.box((-33, 11.6, z), (33, 13, z + 9), 'Wood', t, .4, along=0)
        for i in range(5):
            k = (j * 2 + i) % 6; q = {(0, 1): 0, (1, 3): 0, (2, 4): 1, (0, 4): 2, (1, 0): 5}.get((j, i), r.choice((3, 4)))
            for n in range(q): m.at((-26 + 13 * i + r.uniform(-.4, .4), 2.6 + 1.15 * n + .6, z + 1.5), (9 + r.uniform(-2, 1), r.uniform(-3.5, 3.5) if n == q - 1 else 0, 0)); m.box((-5.2, -.3, 0), (5.2, .3, 22), 'Plain', (.60, .56, .48), .05); n == q - 1 and SP(m, [(-5.1, .4, .1), (5.1, .4, .1), (5.1, .4, 21.9), (-5.1, .4, 21.9)], 'leaf%d' % k)
    m.at(); m.box((-33, 0, 103), (33, 3, 112), 'Wood', t, .6, along=0)
    # pictures: we see brown paper, the wire and the nail. They hang on the wall at y 0 and look to +y
    for n, w, h, k in (('A', 52, 40, 'back'), ('B', 62, 46, 'back2'), ('C', 44, 54, 'back3')):
        m = Model('Motel_Picture' + n); f = 3; m.at((0, 0, 0), (0, {'A': 3.5, 'B': -2, 'C': -3}[n], 0))
        for a, b, c, d in ((-w / 2, w / 2, -h / 2, -h / 2 + f), (-w / 2, w / 2, h / 2 - f, h / 2), (-w / 2, -w / 2 + f, -h / 2, h / 2), (w / 2 - f, w / 2, -h / 2, h / 2)): m.box((a, .2, c), (b, 2.6, d), 'Pine', (.78, .62, .44) if n == 'A' else (.60, .46, .32), .3, along=0 if b - a > 9 else 2)
        m.box((-w / 2 + 1, .6, -h / 2 + 1), (w / 2 - 1, 1.6, h / 2 - 1), 'Carton', (.6, .55, .5), 0); q = w / 2 - f - .3; p = h / 2 - f - .3; k and SP(m, [(-q, 1.72, -p), (q, 1.72, -p), (q, 1.72, p), (-q, 1.72, p)], k)
        for s in (-1, 1): m.ball((s * (w / 2 - 1.6), 2.8, h * .2), .8, 'Chrome', BRASS, seg=8, rings=6); m.tube([(s * (w / 2 - 1.6), 3.2, h * .2), (s * 2, 2.9, h / 2 + 3.6), (0, 1.9, h / 2 + 5.4)], .24, 'Chrome', (.9, .88, .82), seg=5)
        m.tube([(0, 0, h / 2 + 5.0), (0, 2.6, h / 2 + 5.6)], .25, 'Steel', seg=6)
    m = Model('Motel_Plant'); r = random.Random(9); m.lathe([[13, 0], [14, 1], [17, 27], [18, 28], [18, 31], [16.4, 31], [15.6, 27], [.1, 26]], 'Plain', (.20, .085, .045), seg=26, cap=False); m.lathe([[15.4, 26.6], [8, 27.8], [.1, 27.4]], 'Snow', (.05, .035, .025), seg=16, cap=False)      # nobody has watered it
    for a, h, l in ((.4, 118, 12), (2.6, 96, 18), (4.4, 74, 22)):
        st = curve([(2 * math.cos(a), 2 * math.sin(a), 26), (l * .4 * math.cos(a), l * .4 * math.sin(a), 26 + h * .45), (l * math.cos(a + .2), l * math.sin(a + .2), 26 + h)], 6); m.tube(st, [1.1 - .06 * i for i in range(len(st))], 'Pine', (.30, .22, .13), seg=7)
        for i in range(3, len(st)):
            q = a + 2.4 * i + r.uniform(-.4, .4); s = r.uniform(17, 27); d = r.uniform(.5, 1.5); p = st[i]; col = r.choice(((.035, .060, .022), (.06, .065, .02), (.15, .085, .03)))
            m.sheet(lambda u, v, q=q, s=s, d=d, p=p: (lambda x, y, z: (p[0] + x * math.cos(q) - y * math.sin(q), p[1] + x * math.sin(q) + y * math.cos(q), p[2] + z))(3 + s * u * (1 - .25 * d * u), (v - .5) * 2 * 5.2 * math.sin(math.pi * min(1, .06 + .94 * u) ** .8) ** .8, 3 * u - d * 13 * u * u + 1.6 * abs(v - .5) * 2), 7, 4, 'Plain', col, size=(20, 10)); m.tube([p, (p[0] + 3 * math.cos(q), p[1] + 3 * math.sin(q), p[2])], .25, 'Plain', col, seg=5)
    for i in range(6): a = r.uniform(0, 6.3); d = r.uniform(22, 40); q = r.uniform(0, 6); m.sheet(lambda u, v, a=a, d=d, q=q: (d * math.cos(a) + (18 * u - 9) * math.cos(q) - (v - .5) * 9 * math.sin(math.pi * u) ** .7 * math.sin(q), d * math.sin(a) + (18 * u - 9) * math.sin(q) + (v - .5) * 9 * math.sin(math.pi * u) ** .7 * math.cos(q), .4 + 2.2 * abs(v - .5) + 1.4 * u * u), 6, 4, 'Plain', (.16, .09, .035), size=(18, 9))
    m = Model('Motel_Bin'); m.lathe([[10, 0], [10.4, .5], [13, 29], [13.5, 29.4], [13, 29.8], [12.6, 29], [10, 1.4], [.1, 1.2]], 'Enamel', (.16, .19, .15), seg=24, cap=False); [m.ball((r.uniform(-6, 6), r.uniform(-6, 6), 15 + 3 * i), r.uniform(3, 4.6), 'Plain', (.60, .57, .48), seg=7, rings=5) for i in range(3)]

def suitcase(name, tint, w=58, h=40, d=17, straps=True):
    """Stands on its long side; its front looks to +y, its middle is zero."""
    m = Model(name); m.box((-w / 2, -d / 2, .6), (w / 2, d / 2, h), 'Wool' if not straps else 'Plain', tint, 2.4, seg=3)
    e = tuple(.45 * c for c in tint)
    for s in (-1, 1): m.tube([(-w / 2 + 2, s * (d / 2 - 1.2), .7), (w / 2 - 2, s * (d / 2 - 1.2), .7), (w / 2 - .2, s * (d / 2 - 1.2), 3), (w / 2 - .2, s * (d / 2 - 1.2), h - 3), (w / 2 - 2, s * (d / 2 - 1.2), h - .2), (-w / 2 + 2, s * (d / 2 - 1.2), h - .2), (-w / 2 + .2, s * (d / 2 - 1.2), h - 3), (-w / 2 + .2, s * (d / 2 - 1.2), 3)], .75, 'Plain', e, closed=True, seg=6)
    for x in (-w / 2, w / 2):
        for z in (.4, h - 5.6): s = 1 if x > 0 else -1; m.box((x + s * .5, -d / 2 - .4, z), (x - s * 5.5, d / 2 + .4, z + 6), 'Plain', e, 2.2, seg=3)
    if straps:
        for x in (-w * .27, w * .27): m.box((x - 1.7, -d / 2 - .5, .2), (x + 1.7, d / 2 + .5, h + .5), 'Plain', e, .5); m.box((x - 2.2, d / 2 + .3, h * .66), (x + 2.2, d / 2 + 1.0, h * .66 + 4), 'Chrome', BRASS, .3)
    m.box((-w * .18, -1, h - .2), (w * .18, 1, h + .5), 'Chrome', BRASS, .2) if False else [m.box((x - 1.6, -1.2, h - .1), (x + 1.6, 1.2, h + 1.6), 'Chrome', BRASS, .4) for x in (-8, 8)]; m.tube(curve([(-8, 0, h + 1), (-7.4, 0, h + 3.6), (0, 0, h + 4.6), (7.4, 0, h + 3.6), (8, 0, h + 1)], 4), 1.0, 'Plain', e, seg=8)
    [m.box((x - 2.4, d / 2, h - 7.4), (x + 2.4, d / 2 + .8, h - 3.8), 'Chrome', BRASS, .3) for x in (-w * .38, w * .38)]; return m
def trolley():
    """The porter's trolley, brass gone dull: six towels on it, folded, and one bag that nobody came for."""
    m = Model('Motel_Trolley'); B = (.62, .44, .20); m.box((-50, -28, 20), (50, 28, 24), 'Wood', (.7, .65, .6), .8, along=0); m.box((-47, -25, 23.8), (47, 25, 24.8), 'Wool', (.17, .022, .02), .3); m.tube([(-50, -28, 22), (50, -28, 22), (50, 28, 22), (-50, 28, 22)], 2.0, 'Plain', DARK, closed=True, seg=8)
    for x in (-46, 46): m.tube(curve([(x, -25, 24), (x, -25, 120), (x, -23, 150), (x * .97, -12, 168), (x * .96, 0, 173), (x * .97, 12, 168), (x, 23, 150), (x, 25, 120), (x, 25, 24)], 4), 1.5, 'Chrome', B, seg=10)
    m.tube([(-44, 0, 173), (44, 0, 173)], 1.5, 'Chrome', B, seg=10); [m.tube([(x, -25, 70), (x, 25, 70)], 1.0, 'Chrome', B, seg=8) for x in (-46,)]; [m.ball((x, 0, 173), 2.4, 'Chrome', B, seg=12, rings=8) for x in (-44, 44)]
    for x in (-40, 40):
        for y in (-20, 20): m.box((x - 2.2, y - 3, 14), (x + 2.2, y + 3, 20), 'Steel', (.4, .38, .35), .5); m.at((x, y, 8), (90, 0, 12 * (x > 0))); m.lathe([[2, -1.4], [6.6, -1.6], [8, -1], [8, 1], [6.6, 1.6], [2, 1.4]], 'Plain', DARK, seg=20); m.at()
    [m.tube([(x, 6, 173), (x, 6 - 4, 176.4), (x, 0, 175.4)], .3, 'Chrome', seg=5) for x in ()]
    for j in range(3): m.tube(curve([(-12 + 13 * j, 0, 171.4), (-12 + 13 * j, 1.8, 175.4), (-12 + 13 * j, -1, 175.6), (-12 + 13 * j, -1.2, 170), (-12 + 13 * j, 0, 167)], 4), .22, 'Chrome', seg=5); m.tube([(-12 + 13 * j, 0, 167), (-13 + 13 * j, -20, 157), (-11 + 13 * j, 20, 157)], .35, 'Chrome', seg=5, closed=True)      # empty hangers
    t = Model('Motel_Towels'); r = random.Random(3)
    for i in range(6):
        a, b = 17 + r.uniform(-.6, .4), 12 + r.uniform(-.5, .4); z = 4.1 * i; c = (.60, .59, .54)
        for k in range(2): t.box((-a, -b, z + 2.0 * k), (a, b - .5 * k, z + 2.0 * k + 2.15), 'Wool', c, 1.0, seg=3)
        t.tube([(-a + 1, b - .6, z + 2.05), (a - 1, b - .6, z + 2.05)], 1.95, 'Wool', c, seg=10); t.box((-a + .1, -b - .05, z + .9), (a - .1, -b + 3, z + 1.3), 'Wool', (.34, .10, .07), 0) if False else None
    suitcase('Motel_Bag', (.19, .095, .045))
def waited():
    """Somebody sat facing the door: a folded blanket on the arm, a flask, a cup, one glove."""
    m = Model('Motel_Blanket'); r = random.Random(2)
    def f(u, v):       # over the arm of the chair, both ends down
        a = (u - .5) * 58; w = 11; k = a / 58; q = abs(a); y = min(q, 7) * (1 if a > 0 else -1) + (0 if q < 7 else (1 if a > 0 else -1) * .5 * math.sin(v * 6)); z = 66.2 - (0 if q < 5 else (q - 5) ** 1.0 * .97) - .02 * a * a * (q < 5); return (-4 + (v - .5) * 2 * w + 1.2 * math.sin(3 * k + 1), y, z + .5 * math.sin(v * 9 + k * 3))
    g = lambda u, v: tuple(np.array(f(u * .94 + .03, v * .95 + .025)) + [0, (u - .5) * 2.2, 1.0 if .4 < u < .6 else .3]); nu, nv = 44, 20; RED, MID, INK = (.30, .035, .025), (.11, .018, .016), (.022, .018, .020)
    for fn, k in ((f, 1), (g, .85)):       # two folds of a checked blanket: the checks are in the weave, four cells wide
        V = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
        for n, tint in enumerate((RED, MID, INK)):
            C = [(i, j) for j in range(nv) for i in range(nu) if (i // 4) % 2 + (j // 4) % 2 == n]; q = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for i, j in C]; m.add(V, q, 'Wool', tuple(k * c for c in tint), uv=[[((i + a) * .045, (j + b) * .04) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for i, j in C], smooth=True)
    m = Model('Motel_Flask'); m.lathe([[4, 0], [4.2, .5], [4.2, 20], [3.8, 22], [2.9, 23.4], [2.9, 25]], 'Enamel', (.06, .12, .085), seg=20); m.lathe([[3.3, 25], [3.4, 25.6], [3.3, 28], [2, 29], [.1, 29]], 'Chrome', seg=18); m.lathe([[4.3, 17.6], [4.3, 18.6]], 'Chrome', seg=20, cap=False); m.at((11, 5, 0)); m.lathe([[3.4, 0], [4.2, 5.6], [4.4, 5.8], [4.1, 5.8], [3.3, .6], [.1, .5]], 'Chrome', seg=20, cap=False); m.lathe([[3.75, 3], [.1, 3]], 'Plain', (.02, .010, .006), seg=16, cap=False); m.at()

def build():
    shell(); ceiling(); doors(); window(); radiator(); snow(); counter(); keyboard(); clocks(); small(); chair(); lobby(); trolley(); waited()
    for n in ('Shell', 'Ceiling', 'Glass', 'Frost', 'Blind', 'Neon', 'Blown', 'Dirt', 'Counter', 'Cabinet', 'KeyBoard', 'Hands'): place('Motel_' + n, id={'Neon': 'vacancy'}.get(n))
    place('Motel_FrontDoor', (-7, FRONT[0] + 1.7, 0), -27, 'front_door'); place('Motel_BackDoor', (L + 10.5, BACK[0] + 1.7, 0), -19, 'back_door')
    place('Motel_Radiator', (0, 118, 0)); place('Motel_Stool', (588, 150, 0), 30)
    for i, (y, *_) in enumerate(CLOCKS): place('Motel_Clock', (L - .2, y, 230), 0, 'clock%d' % (i + 1))
    place('Motel_Keys', id='keys')
    place('Motel_Lantern', (494, 74, CZ), 25, 'lantern'); place('Motel_Book', (480, -14, CZ), -4, 'guest_book'); place('Motel_Bell', (476, 38, CZ), 0, 'bell'); place('Motel_Ring', (498, 32, CZ), 8); place('Motel_Cards', (506, 118, CZ), 3); place('Motel_Phone', (500, 170, CZ), -8, 'phone'); place('Motel_Tray', (486, 226, CZ), 4, 'glasses'); place('Motel_Buckets', (502, 274, CZ), 0); place('Motel_Slip', (472, 192, CZ), 24)
    place('Motel_Radio', (680, 250, 78), 8, 'radio'); screen('Motel_Screen'); place('Motel_Screen', (684, 150, 78), 4, 'screen'); cardreader('Motel_CardReader'); place('Motel_CardReader', (668, 110, 78), -14, 'card_reader'); place('Motel_Clip', (L, 254, 168), 0)
    b = Model('Motel_Papers'); b.box((L - 1.6, -80, 140), (L, -34, 176), 'Wood', (.8, .74, .66), .4, along=1); back_card(b, L - 1.75, -78, 142, 42, 32, 'plan')       # the plan beside the door
    y = W - .3; SP(b, [(566, y, 142), (532, y, 142), (532, y, 188), (566, y, 188)], 'calendar'); b.box((456, W - 2, 142), (412, W, 192), 'Wood', (.7, .65, .6), .5); SP(b, [(454, W - 2.2, 144), (414, W - 2.2, 144), (414, W - 2.2, 190), (454, W - 2.2, 190)], 'rates')
    b.box((L - 1, -90, 100), (L, -83, 111), 'Plain', IVORY, .3); b.box((L - 2.2, -87.2, 104), (L - .8, -85.8, 107), 'Plain', IVORY, .2); place('Motel_Papers')
    for i, (n, x, yaw) in enumerate((('Chair', 118, -88), ('Chair', 250, -93), ('ChairB', 318, -108))): place('Motel_' + n, (x, 256 - (8 if i == 2 else 0), 0), yaw)
    place('Motel_SideTable', (184, 268, 0)); place('Motel_TV', (408, 254, 0), -142, 'tv')
    place('Motel_ChairB', (352, -248, 0), 164, 'waiting_chair'); place('Motel_Blanket', (*turned((0, -26), 164, (352, -248)), 0), 164); place('Motel_Flask', (306, -272, 0), 20)
    place('Motel_Leaflets', (238, -W, 92)); place('Motel_Trolley', (550, -264, 0), 3, 'trolley'); place('Motel_Towels', (528, -264, 25), 90, 'towels'); place('Motel_Bag', (574, -264, 25), 93)
    place('Motel_Plant', (662, -262, 0)); place('Motel_Bin', (440, 232, 0) if False else (60, 262, 0))
    place('Motel_PictureC', (110, -W, 176)); place('Motel_PictureB', (392, -W, 178), 0); place('Motel_PictureC', (592, -W, 172)); place('Motel_PictureC', (130, W, 178), 180); place('Motel_PictureA', (222, W, 180), 180); place('Motel_PictureC', (314, W, 174), 180)
def turned(p, yaw, o): c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return o[0] + p[0] * c - p[1] * s, o[1] + p[0] * s + p[1] * c

WARM, COLD = (1, .70, .40), (.42, .58, 1)
# the lantern is the only warm thing; it gives out before the corners. The side of the window belongs to the night
GAME_LIGHTS = [light((490, 70, 146), 20, 520, WARM, .3, True), light((345, -80, 172), 4.8, 330, (.90, .90, .92), .1), light((170, 10, 185), 6.5, 340, (.94, .94, 1), .1), light((560, -108, 176), 6.5, 270, (1, .80, .58), .05),       # the last one: whoever stands beside the door marked PRIVATE
               light((640, 118, 222), 1.6, 170, (1, .78, .52), .05), light((590, -170, 196), 3.6, 300, (.50, .66, 1), .1), light((-110, 130, 175), 110, 950, COLD, .5, True, to=(300, 60, 20), cone=50),
               light((-90, -170, 190), 60, 700, COLD, .4, True, to=(190, -165, 0), cone=30), light((56, 40, 205), 5, 360, COLD, .1), light((800, -150, 190), 3.0, 260, (.55, .66, 1), .1)]
STAGE = {'on': True, 'origin': [0, 660000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [161, -98],
         'spots': [{'at': p} for p in ([171, 6], [82, -56], [101, -190], [211, -196], [123, 73], [55, 30], [262, -262], [160, -262])],
         'shots': [{'from': [60, 246, 177], 'look': [600, -96, 138], 'fov': 66}, {'from': [396, -34, 158], 'look': [600, 62, 112], 'fov': 58}, {'from': [440, -18, 148], 'look': [120, -72, 146], 'fov': 66}, {'from': [330, -282, 150], 'look': [612, -62, 138], 'fov': 66}],
         'trees': {'seed': 66, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1214, 1810, 1214]], 'clear': []}, 'dry': [[-14, -314, -20, 910, 314, 300]], 'sound': {'wind': .35}}
EXTRA = [((632, -64), 176, None)]
SHOTS = {'gap': ((190, -120, 150), (0, -165, 100), 62, .5), 'near_clocks': ((520, 125, 165), (700, 125, 232), 64, .7), 'near_keys': ((612, 96, 152), (700, 112, 138), 60, .7), 'near_counter': ((420, 60, 150), (500, 20, 106), 62, .5), 'near_book': ((452, -14, 150), (482, -12, 105), 50, .5), 'near_window': ((190, 60, 150), (0, 130, 130), 62, 1.2), 'near_lobby': ((250, 60, 150), (230, 290, 90), 70, 1.2), 'near_wall': ((330, -60, 150), (330, -290, 100), 74, 1.2), 'near_trolley': ((500, -110, 145), (550, -270, 90), 66, 1.2), 'ceil': ((60, 0, 120), (500, 40, 250), 70, 1.2), 'near_door': ((250, -150, 150), (0, -170, 105), 56, 1.2), 'near_tv': ((330, 170, 130), (410, 256, 80), 50, 1.2), 'near_back': ((560, -110, 150), (720, -140, 120), 62, 1.2), 'behind': ((680, 60, 150), (440, 130, 90), 74, 1.2)}
run(globals())
