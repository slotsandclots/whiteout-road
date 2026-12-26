"""Tibbet's Market, a family grocery since 1938. x 0 (street) to 1000 (meat counter, freezers), y -450 to 450, 320 high; centimetres.
python market.py look cam0,cam1   pictures into <work>/out/market_<picture>.jpg
A family has lived here for eight days, behind a wall of carts and sacks of flour across the middle aisle. The father asks everybody the same question, and has written it
down as well. They keep a list of what they owe. The cold end is the street: moon through paper signs. The warm end is a night light on a crate."""
from stopkit import *
from pharmacy import put, bay, side, facing, cooler, fill, steps, blown, street, lin
from gas_shop import goods
from farmhouse import shade, fewer
from gas_shop_signs import SPOT as SHOP
from market_signs import SPOT
NAME, EVENTS = 'market', ['s_market']
L, W, H, T = 1000, 450, 320, 14
OUT = (-T, -W - T, L + 170, W + T)
DOOR, WINS, BACK = (-85, 85, 0, 215), [(-410, -120, 62, 240), (120, 410, 62, 240)], (-335, -237, 0, 212)
GLOWS = {'MarketTorch': ((1.0, .90, .72), 60.0), 'MarketMoon': ((1.0, .66, .22), 2.4), 'MarketStar': ((.18, .36, 1.0), 5.0)}
DARK, RED, CREAM, WALL, GREEN, IRON = (.022, .022, .024), (.33, .055, .042), (.74, .68, .52), (1.08, 1.02, .80), (.06, .16, .10), (.40, .40, .39)
def MP(m, c, k): m.card(c, 'Market', SPOT[k])
def back(m, x, y, z, w, h, k, a=0):       # read looking to +x; y, z its middle; a: hangs crooked, in degrees
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); MP(m, [(x, y + p * c - q * s, z + p * s + q * c) for p, q in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], k)
def lying(m, x, y, z, w, h, k, yaw=0):    # its top to +x before it is turned
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); MP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)
def rename(old, new): m = MODELS.pop(old); m.name = new; MODELS[new] = m
def grid(m, f, nu, nv, mat, tint=(1, 1, 1), size=None, key=None):
    """m.sheet, or with key a picture of ours over all of it."""
    if not key: return m.sheet(f, nu, nv, mat, tint, size=size)
    u0, v0, u1, v1 = SPOT[key]; V = [tuple(f(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]; F = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv) for i in range(nu)]
    m.add(V, F, 'Market', uv=[[(lin(u0, u1, (k % (nu + 1)) / nu), lin(v0, v1, (k // (nu + 1)) / nv)) for k in q] for q in F], smooth=True)

# ---------------------------------------------------------------- the building
def shell():
    m = Model('Market_Shell'); r = random.Random(4); q = 30.0; m.bm.faces.ensure_lookup_table()
    for i in range(int(L / q) + 1):       # red and cream tiles, trodden pale down the middle and at the tills
        for j in range(-15, 15):
            x0, x1, y0 = i * q, min(L, i * q + q), j * q; c = (.50, .135, .10) if (i + j) % 2 else (.96, .88, .68); y = y0 + 15; wear = max(math.exp(-(y / 95) ** 2), .8 * math.exp(-((abs(y) - 300) / 45) ** 2)) * r.uniform(.4, 1); k = r.uniform(.80, 1.0)
            c = tuple(k * lin(a, b, .30 * wear) for a, b in zip(c, (.62, .55, .44))); m.add([(x0, y0, 0), (x1, y0, 0), (x1, y0 + q, 0), (x0, y0 + q, 0)], [[0, 1, 2, 3]], 'Shoptile', c, shift=(0, 0))
    shade(m, 0, lambda x, y, z: .5 + .5 * min(1, max(0, min(x, L - x, y + W, W - y)) / 40))
    band = [(0, 104, 'Bead', RED), (104, 999, 'Plaster', WALL)]; tile = [(0, 214, 'Tile', (.86, .86, .78)), (214, 999, 'Plaster', WALL)]
    wall(m, 0, -T, 0, -W - T, W + T, H + 14, [DOOR, *WINS], 'Paint', bands=band); wall(m, 0, L, L + T, -W - T, 190, H + 14, [BACK], 'Paint', bands=band); wall(m, 0, L, L + T, 190, W + T, H + 14, [], 'Paint', bands=tile)
    for a, b in ((-W - T, -W), (W, W + T)): wall(m, 1, a, b, 0, 840, H + 14, [], 'Paint', bands=band); wall(m, 1, a, b, 840, L, H + 14, [], 'Paint', bands=tile if a > 0 else band)
    m.box((-T, -W - T, H + 12), (L + T, W + T, H + 26), 'Plain', DARK, 0); m.sheet(lambda u, v: (lin(-T, 0, u), lin(DOOR[0], DOOR[1], v), .1), 1, 4, 'Steel', (.5, .5, .5), size=(14, 170))
    # a dark passage behind the swing door
    m.box((L + T, BACK[0] - 30, -2), (L + 160, BACK[1] + 30, 0), 'Shoptile', (.4, .36, .3), 0); m.box((L + 156, BACK[0] - 40, 0), (L + 166, BACK[1] + 40, 250), 'Paint', (.42, .40, .32), 0); m.box((L + T, BACK[0] - 40, 240), (L + 160, BACK[1] + 40, 250), 'Plain', DARK, 0); [m.box((L + T, y, 0), (L + 160, y + 10, 250), 'Paint', (.42, .40, .32), 0) for y in (BACK[0] - 40, BACK[1] + 30)]
    def run(z0, z1, d, mat, t, bev):
        for s in (-1, 1): m.box((0, s * W, z0), (L, s * (W - d), z1), mat, t, bev, along=0)
        for x, s, hs in ((0, 1, [DOOR, *WINS]), (L, -1, [BACK])):
            p = -W
            for a, b in sorted((h[0] - 9, h[1] + 9) for h in hs if h[2] < z1 and h[3] > z0) + [(W, W)]:
                if a - p > 1: m.box((x, p, z0), (x + s * d, a, z1), mat, t, bev, along=1)
                p = b
    run(0, 16, 2, 'Pine', (.16, .05, .04), .5); run(101, 107, 3.4, 'Pine', (.20, .06, .045), 1.2); run(H - 17, H - 1, 6, 'Enamel', CREAM, 2.5); run(H - 8, H - 1, 12, 'Enamel', CREAM, 2.5)
    for y0, y1, z0, z1, x, s in ((*DOOR, 0, 1), *[(*w, 0, 1) for w in WINS], (*BACK, L, -1)):
        lo = z0 - 7 if z0 else 0; t = (.22, .065, .05)
        for a, b in ((y0 - 10, y0 + .6), (y1 - .6, y1 + 10)): m.box((x - .5 * s, a, lo), (x + 2.6 * s, b, z1 + .5), 'Pine', t, .7, along=2)
        m.box((x - .5 * s, y0 - 13, z1), (x + 3.4 * s, y1 + 13, z1 + 12), 'Pine', t, .9, along=1)
        for a, b in ((y0 - .5, y0 + 2), (y1 - 2, y1 + .5)): m.box((x + .3 * s, a, z0), (x - s * T, b, z1), 'Pine', t, .3, along=2)
        m.box((x + .3 * s, y0, z1 - 2), (x - s * T, y1, z1 + .5), 'Pine', t, .3, along=1)
    for a, b, c, d in WINS: m.box((-T - 3, a - 14, c - 5), (30, b + 14, c), 'Pine', (.26, .08, .06), 1.2, along=1); [m.extrude([(1, c - 5), (24, c - 5), (3, c - 34), (1, c - 34)], 1, y - 1.6, y + 1.6, 'Pine', (.22, .065, .05)) for y in (a + 14, (a + b) / 2, b - 14)]

def tinceiling():
    """Pressed tin, painted over more often than anybody remembers. One sheet of 50 x 50."""
    m = Model('Market_Tin'); R_ = [(25, 0), (23.4, 0), (22.4, -1.3), (21, -1.3), (20, -.2), (14.5, -.2), (12.6, -1.7), (10.5, -.9), (6, -.9), (3.4, -2.6), (.05, -3.0)]; V = [(s * a, t * a, z) for a, z in R_ for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.add(V, [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(len(R_) - 1) for j in range(4)], 'Enamel', (.60, .56, .44))
    for i in range(20):
        for j in range(18): place('Market_Tin', (25 + 50 * i, -425 + 50 * j, H - .5 - (1.6 if (7 * i + 3 * j) % 23 == 0 else 0)))

def windows():
    m, g, f, p = Model('Market_Frames'), Model('Market_Glass'), Model('Market_Frost'), Model('Market_Posters'); s = Model('Market_SillSnow'); t = (.20, .06, .045)
    for k, (a, b, c, d) in enumerate(WINS):
        mids = [lin(a, b, 1 / 3), lin(a, b, 2 / 3)]
        for y0, y1, z0, z1 in ((a, a + 6, c, d), (b - 6, b, c, d), (a, b, c, c + 7), (a, b, d - 6, d), *[(q - 2.4, q + 2.4, c, d) for q in mids]): m.box((-11, y0, z0), (-6, y1, z1), 'Pine', t, .6, along=1 if y1 - y0 > 20 else 2)
        g.box((-8.8, a, c), (-8.3, b, d), 'Glass', bevel=0)
        for y0, y1 in zip([a + 6] + [q + 2.4 for q in mids], [q - 2.4 for q in mids] + [b - 6]): f.card([(-7.9, y0, c + 7), (-7.9, y1, c + 7), (-7.9, y1, d - 6), (-7.9, y0, d - 6)], 'Frost')
        s.sheet(lambda u, v, a=a, b=b, k=k: (-34 + 23 * v, a + (b - a) * u, c - 1 + (2 + (7 + 9 * v) * (.6 + .4 * math.sin(3 + k * 2 + u * 9)) * min(1, 14 * u, 14 * (1 - u))) * (v > .02)), 34, 6, 'Snow', size=(b - a, 23))
    for k, y, z, w, h, a in (('sale0', -355, 150, 72, 96, .8), ('sale1', -263, 144, 72, 96, -1.4), ('sale3', -172, 118, 84, 48, 1.0), ('sale2', 172, 146, 74, 99, -.8), ('sale0', 356, 152, 72, 96, 1.6)):       # paper on the glass, curled at one corner
        c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); q = lambda u, v, o=0.: (-5.6 + o + 3.4 * max(0, u + v - 1.72) * 3 + .35 * math.sin(6 * u + 4 * v), y - (u - .5) * w * c_ - (v - .5) * h * s_, z - (u - .5) * w * s_ + (v - .5) * h * c_); grid(p, q, 8, 8, 'Market', key=k); p.sheet(lambda u, v: q(u, v, -.35), 8, 8, 'Plain', (.60, .60, .56), size=(w, h))
    back(p, -7.4, -265, 218, 0.1, .1, 'tape')

def doors():
    for name, s in (('Market_DoorL', 1), ('Market_DoorR', -1)):       # glass in red wood; zero is the hinge, it reaches to s*y
        m = Model(name); w = 82.6; t = (.27, .05, .04); B = lambda y0, y1, z0, z1, x=2.4, mat='Pine', c=t, b=.6: m.box((-x, min(s * y0, s * y1), z0), (x, max(s * y0, s * y1), z1), mat, c, b, along=1 if abs(y1 - y0) > 20 else 2)
        B(0, 11, 1, 212); B(w - 11, w, 1, 212); B(11, w - 11, 1, 34); B(11, w - 11, 200, 212); B(11, w - 11, 92, 104); B(11, w - 11, 6, 30, 2.7, 'Steel', (.52, .44, .26), .2); B(11, w - 11, 34, 200, .3, 'Glass', (1, 1, 1), 0)
        for z0, z1 in ((34, 92), (104, 200)): a, b = (11, w - 11) if s > 0 else (-w + 11, -11); m.card([(-.8, a, z0), (-.8, b, z0), (-.8, b, z1), (-.8, a, z1)], 'Frost')
        for x in (-1, 1): m.tube(curve([(x * 2, s * 17, 98), (x * 7, s * 18, 98), (x * 7.6, s * 24, 98), (x * 7.6, s * (w - 24), 98), (x * 7, s * (w - 18), 98), (x * 2, s * (w - 17), 98)], 3), 1.3, 'Steel', (.62, .50, .26), seg=8)
        for z in (20, 104, 190): m.tube([(2.6, s * .4, z - 5), (2.6, s * .4, z + 5)], 1.1, 'Steel', (.5, .42, .26), seg=8)
        a, b = sorted((s * 16, s * (w - 16))); (MP(m, [(.8, b, 150), (.8, a, 150), (.8, a, 184), (.8, b, 184)], 'hours') if s < 0 else None)
    m = Model('Market_Swing'); w = 97          # the swing door to the back, a round window, a kick plate; hinge at zero, reaches to +y
    m.box((-2.2, .6, 1), (2.2, w - .6, 209), 'Enamel', (.40, .42, .36), .6, along=2); m.box((-2.6, 3, 3), (-2, w - 3, 58), 'Steel', (.5, .5, .48), .2); m.box((-2.6, w - 14, 98), (-2.1, w - 5, 130), 'Steel', (.55, .55, .52), .2)
    m.at((-2.3, w / 2, 160), (0, -90, 0)); m.lathe([[13, -.2], [13.4, 1], [16, 1.2], [16.6, .2]], 'Steel', IRON, seg=28, cap=False); m.lathe([[13, .1], [.1, .1]], 'Plain', (.010, .012, .016), seg=28, cap=False); [m.ball((14.8 * math.cos(a), 14.8 * math.sin(a), 1.2), .7, 'Steel', IRON, seg=6, rings=4) for a in np.arange(6) * 1.047]; m.at()

# ---------------------------------------------------------------- tills and shelves
def checkout(name, s, n):
    """230 long, the belt at the end of larger x; the cashier stands on the side s*y. Zero: middle, floor."""
    m = Model(name); G = goods(); r = random.Random(n); Y = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
    def B(x0, x1, a, b, z0, z1, mat, t, bev=.5, **k): y0, y1 = Y(a, b); m.box((x0, y0, z0), (x1, y1, z1), mat, t, bev, **k)
    B(-112, 112, -34, 24, 8, 84, 'Bead', RED, .3, shift=(0, 0)); B(-108, 108, -30, 20, 0, 8, 'Plain', DARK, .2); B(-115, 115, -38, 27, 84, 89, 'Enamel', CREAM, 1.3, along=0); B(-116, 116, -39, -37.4, 84.6, 88.4, 'Chrome', (1, 1, 1), .4); B(-114, 114, -35.4, -33.6, 30, 34, 'Pine', (.24, .16, .10), .5)
    B(-8, 108, -30, 16, 88.6, 90.2, 'Plain', (.030, .031, .034), .5); B(-8, 108, -33, -30, 89, 93, 'Steel', IRON, .6); B(-8, 108, 16, 19, 89, 93, 'Steel', IRON, .6); [m.tube([(x, s * -30, 89.2), (x, s * 16, 89.2)], 1.3, 'Steel', (.6, .6, .6), seg=8) for x in (-8.6, 108.6)]; [B(x, x + .4, -30, 16, 90.15, 90.35, 'Plain', (.05, .05, .055), 0) for x in range(6, 104, 14)]
    B(-40, -14, -30, 6, 88.8, 89.6, 'Steel', (.4, .4, .4), .2); B(-34, -20, -24, 0, 89.5, 89.9, 'Glass', (1, 1, 1), 0)       # the scanner
    with put(m, (-24, s * 14, 89), (0, 0, 90 * s + 4)):      # the till looks to the cashier: local x is towards him
        m.box((-16, -19, 0), (18, 19, 11), 'Plain', (.06, .06, .058), 1); m.add([(-14, -18, 11), (-14, 18, 11), (16, 18, 11), (16, -18, 11), (-14, -18, 27), (-14, 18, 27), (-6, 18, 27), (-6, -18, 27), (16, -18, 14), (16, 18, 14)], [[0, 1, 5, 4], [4, 5, 6, 7], [7, 6, 9, 8], [8, 9, 2, 3], [0, 4, 7, 8, 3], [1, 2, 9, 6, 5]], 'Plain', (.40, .39, .33))
        P = lambda t, y: (lin(16, -6, t) + .1, y, lin(14, 27, t) + .2); m.card([P(.08, 14), P(.08, -14), P(.80, -14), P(.80, 14)], 'Shop', SHOP['till']); m.tube([(-10, 0, 27), (-10, 0, 36)], 1.3, 'Plain', DARK); m.box((-13, -12, 34), (-7, 12, 43), 'Plain', DARK, .8)
    m.tube([(-60, s * 20, 88), (-60, s * 20, 206)], 1.6, 'Chrome', seg=10); m.box((-71, s * 20 - 9, 200), (-49, s * 20 + 9, 226), 'Enamel', CREAM, 1.2); [MP(m, [(-60 + e * 11.2, s * 20 - e * -8 * (1 if e < 0 else 1) * (1 if e < 0 else 1), 0)] * 4, 'tape') for e in ()]
    for e in (-1, 1): m.card(facing(e, s * 20 - 8, s * 20 + 8, -60 + e * 11.3, 202, 224), 'Market', SPOT['lane%d' % n])
    # paper bags on their stand, and one that was being filled
    m.tube([(-104, s * -22, 89), (-104, s * -22, 112), (-104, s * 10, 112), (-104, s * 10, 89)], .5, 'Chrome', seg=6); B(-103, -96, -20, 8, 89, 106, 'Carton', (.86, .80, .70), .3)
    q = lambda u, v, o=0: (-78 + (11 - o) * max(-1, min(1, 1.5 * math.cos(6.2832 * u))) + .5 * math.sin(9 * v + 11 * u), s * -8 + (17 - o) * max(-1, min(1, 1.5 * math.sin(6.2832 * u))), 89.2 + 36 * v + (1.4 * math.sin(17 * u)) * v)
    if n == 2: m.sheet(q, 28, 5, 'Carton', (.90, .84, .74), size=(56, 36)); m.sheet(lambda u, v: q(u, 1 - v, .5), 28, 5, 'Carton', (.62, .56, .48), size=(56, 36)); [G[k].make(m.at((-78 + a, s * -8 + b, 89.4 + z), (t, 0, 60 * i))) for i, (k, a, b, z, t) in enumerate((('cereal', -3, 6, 12, 8), ('rice', 4, -6, 10, -6), ('noodle', 1, 3, 2, 0)))]; m.at()
    # sweets at the customer's knee, almost none left
    for z in (26, 46, 66):
        B(20, 100, -46, -34, z, z + .8, 'Steel', (.6, .6, .6), .2); B(20, 100, -46.6, -45.8, z, z + 4, 'Plain', RED, .2)
        for i in range(5):
            if r.random() < .3: m.at((28 + 15 * i, s * -41, z + 1), (0, 0, -90 * s + r.uniform(-14, 14))); G[r.choice(('b1', 'b3', 'b5', 'gum'))].make(m); m.at()
    for x in (20, 100): B(x - .5, x + .5, -46.6, -34, 22, 72, 'Steel', (.55, .55, .55), .1)
    return m
def ontills():
    """What somebody was about to pay for when the lights went; it has frozen to the belt. And the list."""
    m = Model('Market_Belt'); G = goods(); r = random.Random(5)
    for k, x, y, a in (('milk', 210, 252, 10), ('t1', 226, 244, 0), ('t1', 226, 253, 30), ('t3', 236, 246, 60), ('cereal', 251, 252, -84), ('noodle', 267, 247, 20), ('d5', 280, 258, 0), ('coffee', 294, 250, 72)): m.at((x, y, 90.4), (0, 0, a)); G[k].make(m)
    m.at((311, 246, 90.3), (0, 0, 88)); m.extrude([(-1.6, 0), (1.6, 0), (0, 3)], 0, -17, 17, 'Plain', (.30, .05, .04)); m.at()
    i = Model('Market_List'); lying(i, 155, 234, 89.5, 15, 23.6, 'iou', 176); i.tube([(147, 247, 89.9), (160, 250, 89.9)], .4, 'Plain', (.03, .05, .3), seg=6); [i.ball((x, y, 89.3), (1.0, 1.0, .12), 'Steel', (.8, .55, .3) if k % 2 else (.8, .8, .8), seg=10, rings=4) for k, (x, y) in enumerate(((112, 226), (138, 226), (141, 229), (136, 231)))]
    i.box((150, 252, 89.2), (166, 258.8, 89.5), 'Plain', (.36, .42, .33), .05); m = Model('Market_Closed'); m.box((-1, -14, 0), (1, 14, 11), 'Enamel', RED, .4); [m.card(facing(e, -13.6, 13.6, e * 1.1, .4, 10.6), 'Market', SPOT['closed']) for e in (-1, 1)]

def gondola(name, l, seed, full=.10):
    """Both sides nearly bare: what is left has slid to the back."""
    G = goods(); m = Model(name); r = random.Random(seed); P = SHOP['prices']; zs = (16, 50, 82, 112)
    for s in (-1, 1):
        bay(m, l, s, 32, zs, 137, 'Shop', P, CREAM, RED, r=r)
        for j, z in enumerate(zs):
            K = [G[k] for k in ((('t2', 't4', 't6', 't3'), ('match', 'wash', 'cookie'), ('t1', 't5'), ('rice', 'coffee', 'noodle'))[(j + seed + s) % 4])]
            for x0, x1 in ((-l / 2 + 4, 0), (0, l / 2 - 4)):
                if r.random() < .72: a = r.uniform(x0, x1 - 26); fill(m, r, a, min(x1, a + r.uniform(16, 44)), 34, z, K, full * r.uniform(.6, 3), s, 26, 1.0, (1, 2), 0)
    for e in (-1, 1): m.box((min(e * l / 2, e * (l / 2 + 2.6)), -36, 2), (max(e * l / 2, e * (l / 2 + 2.6)), 36, 139), 'Pine', (.27, .08, .06), .6, along=2)
    return m
def wallshelf():
    """Along the right wall: old wood, painted, five boards high."""
    m = Model('Market_WallShelf'); l, d = 520, 34; G = goods(); r = random.Random(9); t = (.52, .47, .35); zs = (12, 50, 86, 120, 152, 184)
    for i in range(5): x = lin(-l / 2, l / 2, i / 4); m.box((x - 1.6, -d, 0), (x + 1.6, 0, 196), 'Pine', t, .5, along=2)
    for i in range(10): m.box((lin(-l / 2, l / 2, i / 10), -1.5, 4), (lin(-l / 2, l / 2, (i + 1) / 10) - .5, 0, 194), 'Pine', tuple(q * r.uniform(.6, .75) for q in t), .3, along=2)
    m.box((-l / 2 - 3, -d - 3, 194), (l / 2 + 3, 0, 200), 'Pine', t, 1, along=0)
    for z in zs[:5]:
        for i in range(4):
            x0 = lin(-l / 2, l / 2, i / 4) + 1.8; x1 = x0 + l / 4 - 3.6; g = 0 if (z, i) != (120, 2) else 7; m.at((x0, 0, z), (0, g, 0)); m.box((0, -d, -2.4), (x1 - x0, -1.5, 0), 'Pine', tuple(q * r.uniform(.9, 1.1) for q in t), .5, along=0); m.at(); m.box((x0, -d - .6, z - 3), (x1, -d + .4, z + .8), 'Plain', RED, .2) if not g else None
            if r.random() < .6 and not g: a = r.uniform(x0, x1 - 40); fill(m, r, a, a + r.uniform(18, 60), d, z, [G[k] for k in r.choice((('t1', 't4'), ('cereal', 'cookie'), ('oil', 'wash'), ('match', 't6'), ('d5', 'rice')))], r.uniform(.12, .4), -1, 30, 1.0, (1, 3), 0)
    return m

# ---------------------------------------------------------------- vegetables
def cabbage(m, at, r, s=1.):
    """Outer leaves gone glassy with frost and folded back."""
    ph = r.uniform(0, 6); m.at(at, (r.uniform(-30, 30), r.uniform(-30, 30), r.uniform(0, 360))); q = 8.2 * s
    grid(m, lambda u, v: (lambda a, t, k: (k * math.sin(t) * math.cos(a), k * math.sin(t) * math.sin(a), -.88 * k * math.cos(t)))(6.2832 * u, math.pi * v, q * (1 + .035 * math.sin(5 * 6.2832 * u + 3 * v + ph))), 16, 10, 'Market', key='cabbage')
    for i in range(5):
        a0, o = i * 1.257 + ph, r.uniform(.6, 3.2); grid(m, lambda u, v: (lambda a, t, k: (k * math.sin(t) * math.cos(a), k * math.sin(t) * math.sin(a), -.9 * k * math.cos(t)))(a0 + (u - .5) * 1.75 * (.35 + .65 * min(1, 2 * v) ** .7) * (1 - .55 * max(0, v - .6) ** 2 * 6), .35 + 1.75 * v, q * 1.05 + .4 + o * v * v + .7 * v * math.sin(11 * u + i) + .7 * abs(2 * u - 1) * v), 8, 6, 'Market', key='cabbage')
    m.at()
def stand(name, l, both):
    """A stand of boards: sloping bins with a lip, on crossed legs; both: a double one that stands free."""
    m = Model(name); r = random.Random(l); t = (.62, .47, .33); c = lambda: tuple(q * r.uniform(.78, 1.08) for q in t); d = 62; n = max(2, round(l / 66))
    for s in ((-1, 1) if both else (-1,)):
        m.at((0, 0, 0), (0, 0, 0 if s < 0 else 180))       # zero at the high back edge, sloping down to -y
        for i in range(5): m.at((0, 0, 0), (0, 0, 0 if s < 0 else 180)); m.M = m.M @ Matrix.Translation((0, -2, 92)) @ R((22, 0, 0)).to_4x4(); m.box((-l / 2, -d / 5 * (i + 1) + .3, -2), (l / 2, -d / 5 * i, 0), 'Pine', c(), .4, along=0)
        m.box((-l / 2 - 2, -d - 2, -4), (l / 2 + 2, -d, 11), 'Pine', c(), .7, along=0); m.box((-l / 2, -1.6, -2), (l / 2, 0, 15), 'Pine', c(), .5, along=0)
        for i in range(n + 1): x = lin(-l / 2, l / 2, i / n); m.box((x - 1, -d, -3), (x + 1, 0, 12), 'Pine', c(), .5, along=1)
        m.at((0, 0, 0), (0, 0, 0 if s < 0 else 180))
        for x in (-l / 2 + 6, l / 2 - 6): m.box((x - 3, -9, 0), (x + 3, -3, 90), 'Pine', c(), .6, along=2); m.box((x - 3, -58, 0), (x + 3, -52, 66), 'Pine', c(), .6, along=2); m.box((x - 1.6, -56, 14), (x + 1.6, -4, 21), 'Pine', c(), .5, along=1)
        for i in range(4): m.box((-l / 2 + 2, -56 + 13 * i, 21), (l / 2 - 2, -45 + 13 * i, 23), 'Pine', c(), .4, along=0)
    m.at()
    if both: m.box((-l / 2 - 2, -2.6, 86), (l / 2 + 2, 2.6, 108), 'Pine', c(), .7, along=0)
    return m
def slope(y): return 92 - 2 * 0 + (y + 2) * math.tan(math.radians(22))       # height of the bins' floor at y (negative) before turning
def produce():
    """Five cabbages, a few potatoes and soft onions; frost and torn green leaves in the rest."""
    r = random.Random(12)
    for name, l, sides, cab in (('Market_GreensA', 132, (-1, 1), [(-1, -46, -40), (-1, -27, -46), (-1, -38, -24), (1, 30, -44)]), ('Market_GreensB', 200, (-1,), [(-1, -80, -40), (-1, -62, -45), (-1, 74, -42)])):
        m = Model(name); n = max(2, round(l / 66)); keys = ('p0', 'p1', 'p2', 'p3', 'p4', 'p1'); q = 0
        for s in sides:
            P = lambda x, y, z=0: (x * -s, y * -s, slope(y) + z)
            m.sheet(lambda u, v: P(lin(-l / 2 + 2, l / 2 - 2, u), lin(-60, -4, v), .35 + 1.1 * (1 - v) ** 2 * (.5 + .5 * math.sin(23 * u + 5 * v)) + .3 * math.sin(51 * u) * math.sin(13 * v)), 40, 10, 'Snow', (.80, .86, .84), size=(l, 58))
            for i in range(n):
                x = lin(-l / 2, l / 2, (i + .5) / n); a, b = P(x - 11, -65), P(x + 11, -65); z = slope(-62) - 2; y = -65.8 * -s; e = 1 if y > 0 else -1; m.box((min(a[0], b[0]) - .5, min(y, y - e * .8), z - 1), (max(a[0], b[0]) + .5, max(y, y - e * .8), z + 14.4), 'Pine', (.5, .38, .27), .2); m.card(side(e, min(a[0], b[0]), max(a[0], b[0]), y + e * .15, z - .6, z + 14), 'Market', SPOT[keys[q % 6]]); q += 1
            for _ in range(26): x, y = r.uniform(-l / 2 + 6, l / 2 - 6), r.uniform(-58, -10); a = r.uniform(0, 6.3); k = r.uniform(3, 7); m.sheet(lambda u, v: P(x + k * ((u - .5) * math.cos(a) - (v - .5) * 1.1 * math.sin(math.pi * u) ** .7 * math.sin(a)), y + k * ((u - .5) * math.sin(a) + (v - .5) * 1.1 * math.sin(math.pi * u) ** .7 * math.cos(a)), 1.6 + 1.8 * (u - .5) ** 2 * k * .5 + .4 * math.sin(9 * v)), 6, 3, 'Plain', (.13 * r.uniform(.6, 1.5), .19, .09), size=(k, k), two=True)
            for _ in range(13 if s < 0 else 7): x, y = r.uniform(l / 6, l / 2 - 8), r.uniform(-57, -36); k = r.uniform(2.4, 3.6); p = P(x, y, k * .72 + .6); m.ball(p, (k * 1.35, k, k * .8), 'Plain', (.30 * r.uniform(.8, 1.2), .21, .13), seg=10, rings=7)
        for s, x, y in cab: p = (x * -s, y * -s, slope(y) + 8.0); cabbage(m, p, r, r.uniform(.9, 1.15))
    m = Model('Market_Awning'); l = 420      # striped canvas over the stands at the wall, sagging, dust on it
    n = 21
    for i in range(n):
        x0, x1 = lin(-l / 2, l / 2, i / n), lin(-l / 2, l / 2, (i + 1) / n); t = (.36, .065, .05) if i % 2 else (.70, .64, .50)
        m.sheet(lambda u, v: (lin(x0, x1, u), 74 * v, 238 - 40 * v - 5 * math.sin(math.pi * v) * (.7 + .3 * math.sin(i))), 1, 6, 'Wool', t, size=(20, 84), two=True); m.sheet(lambda u, v: (lin(x0, x1, u), 74.2 + .8 * math.sin(v * 3), 198 - v * (13 + 5 * math.sin(math.pi * u) ** .6)), 6, 2, 'Wool', tuple(.9 * q for q in t), size=(20, 18), two=True)
    m.tube([(-l / 2, 74, 197.6), (l / 2, 74, 197.6)], 1.2, 'Steel', IRON, seg=8); [m.tube([(x, 1, 170), (x, 74, 197)], 1.0, 'Steel', IRON, seg=8) for x in (-l / 2 + 3, 0, l / 2 - 3)]
    m = Model('Market_Scale'); m.tube([(0, 0, 0), (0, 0, -34)], .4, 'Steel', IRON, seg=6); m.at((0, 0, -44), (90, 0, 0)); m.lathe([[1, -4], [12.4, -4], [13, -3], [13, 3], [12.4, 4]], 'Enamel', (.62, .62, .56), seg=28, cap=False); [m.lathe([[12, e * 4.05], [.1, e * 4.05]], 'Plain', (.78, .76, .66), seg=28, cap=False) for e in (-1, 1)]; [m.box((-.35, 0, e * 4.2 - .1), (.35, 10, e * 4.2 + .1), 'Plain', (.5, .05, .04), 0) for e in (-1, 1)]; m.at()
    [m.tube([(0, 0, -57), (18 * math.cos(a), 18 * math.sin(a), -84)], .25, 'Steel', IRON, seg=5) for a in np.arange(3) * 2.094]; m.lathe([[.1, -92], [10, -91.4], [17, -88], [19.4, -84], [19.0, -83.7], [16.6, -87.4], [9.8, -90.8], [.1, -91.4]], 'Steel', (.62, .63, .62), seg=30, cap=False)

# ---------------------------------------------------------------- the barricade
def cart():
    """A shopping cart. Its nose points to +x; zero is the floor under its middle. Handle 101 high."""
    m = Model('Market_Cart'); t = (.62, .63, .64); w = lambda P, k=.22: m.tube(P, k, 'Steel', t, seg=4)
    def B(u, s, v): return (lin(-33, 34, u) + v * (-5 + 13 * u), s * (lin(23, 16.5, u) + 3.4 * v), lin(lin(50, 57, u), lin(94, 88, u), v))
    for s in (-1, 1): [w([B(i / 16, s, 0), B(i / 16, s, 1)]) for i in range(17)]; [w([B(0, s, v), B(1, s, v)]) for v in (.2, .4, .6, .8)]
    for u in (0, 1): [w([B(u, lin(-1, 1, i / 9), 0), B(u, lin(-1, 1, i / 9), 1)]) for i in range(1, 9)]; [w([B(u, -1, v), B(u, 1, v)]) for v in (.2, .4, .6, .8)]
    [w([B(i / 12, -1, 0), B(i / 12, 1, 0)]) for i in range(1, 12)]; [w([B(0, q, 0), B(1, q, 0)]) for q in np.linspace(-.8, .8, 7)]
    for v, k in ((0, .5), (1, .75)): m.tube([B(0, -1, v), B(1, -1, v), B(1, 1, v), B(0, 1, v)], k, 'Chrome', seg=8, closed=True)
    [w([(-27, -20, 74), (-10, -20, 73), (-10, 20, 73), (-27, 20, 74)], .4), [w([(-27, y, 74), (-10, y, 73)]) for y in (-10, 0, 10)]]        # the seat for a child, folded down
    for s in (-1, 1):
        m.tube(curve([(-45, s * 24, 101), (-41, s * 25, 97), (-36, s * 23.5, 80), (-34, s * 22, 46), (-36, s * 22, 22), (-32, s * 22, 17), (0, s * 19, 18), (36, s * 15, 19), (42, s * 14, 20)], 3), 1.15, 'Chrome', seg=8); m.tube([(-32, s * 21, 48), (34, s * 15, 55)], .9, 'Chrome', seg=7); m.tube([(30, s * 15, 19), (30, s * 15.5, 54)], .9, 'Chrome', seg=7); m.tube([B(0, s, 1), (-43, s * 25, 98.6)], .7, 'Chrome', seg=6)
        for x, y in ((-31, s * 22), (38, s * 14.6)): m.box((x - 2, y - 2.4, 7), (x + 2, y + 2.4, 17), 'Steel', IRON, .5); m.at((x - 2, y, 6.2), (90, 0, 0)); m.lathe([[1, -1.6], [5.4, -1.6], [6.2, -.9], [6.2, .9], [5.4, 1.6], [1, 1.6]], 'Plain', (.05, .05, .052), seg=16); m.at()
    [m.tube([(x, -18.5 + .06 * x, 18), (x, 18.5 - .06 * x, 18)], .5, 'Chrome', seg=6) for x in (-26, -12, 2, 16, 30)]; m.tube([(-45, -24, 101), (-45, 24, 101)], 1.2, 'Chrome', seg=8); m.tube([(-45, -20, 101), (-45, 20, 101)], 1.9, 'Plain', (.30, .04, .035), seg=10)
def sack(name, key, seed, dent=0.):
    """Fifty pounds, lying: 74 long, 42 wide, 15 high, sewn shut at both ends. Zero: middle of the underside."""
    m = Model(name); ph = np.random.default_rng(seed).uniform(0, 6.3, 8)
    def f(u, v, s):
        a, b = 2 * u - 1, 2 * v - 1; e = max(0, (1 - abs(a) ** 5) * (1 - abs(b) ** 3.6)) ** .5; h = 15.5 - dent * math.exp(-(a / .4) ** 2); return (a * 37 * (1 - .05 * b * b) + .8 * math.sin(5 * b + ph[0]), b * 21 * (1 - .14 * a * a + .05 * math.sin(4 * a + ph[1])), max(.1, h * .42 + s * h * (.58 if s > 0 else .42) * e + (.7 * math.sin(7 * a + 3 * b + ph[2]) + .5 * math.sin(11 * b - 5 * a + ph[3]) + .35 * math.sin(19 * a + ph[4])) * e * (s > 0) + 1.2 * (1 - e) * math.sin(6 * b + ph[5]) * (abs(a) > .8)))
    # the print is on the upper side, its head to -x
    grid(m, lambda u, v: f(1 - v, 1 - u, 1), 14, 24, 'Market', key=key); m.sheet(lambda u, v: f(u, v, -1), 18, 8, 'Wool', (.60, .54, .42), size=(74, 42))
    for s in (-1, 1): m.tube([(s * 36.6 + .6 * math.sin(9 * y + ph[6]), 18.6 * y, 6.6 + 1.2 * math.sin(6 * y + ph[5])) for y in np.linspace(-1, 1, 14)], .7, 'Wool', (.66, .60, .46), seg=5)
    return m
def barricade():
    cart(); sack('Market_SackA', 'flour', 3); sack('Market_SackB', 'flour', 8, 3.); sack('Market_SackC', 'spud', 5, 1.5); C = 'Market_Cart'
    place(C, (722, -110, 0), -97, 'cart1'); place(C, (664, 108, 0), -96, 'cart2'); place(C, (712, 112, 0), 74); m = Model('Market_CartDown'); src = MODELS[C]
    m.bm.free(); m.bm = src.bm.copy(); m.mats = list(src.mats); m.uv = m.bm.loops.layers.uv['UVMap']; m.col = m.bm.loops.layers.float_color['Tint']; [setattr(v, 'co', Vector((v.co.x, v.co.z - 50, -v.co.y + 26.6 + (v.co.z - 90) * .05))) for v in m.bm.verts]; place('Market_CartDown', (607, 100, 0), 28)      # one has gone over
    r = random.Random(6)
    for i, z in enumerate((0, 15.4, 30.8, 46, 61.2)):       # sacks, laid like bricks
        for k in ((-1, 1) if i % 2 == 0 else (0,)): place('Market_Sack' + 'ABACB'[(i + k) % 5], (664 + r.uniform(-2, 2), (39 * k if i % 2 == 0 else r.uniform(-3, 3)) + 2, z), 90 + r.uniform(-4, 4) + 180 * (i % 2))
        if i % 2: [place('Market_SackB', (690 + r.uniform(-2, 2), 46 * k, z - 15.4 * (i > 1) + 0), 90 + r.uniform(-7, 7)) for k in ()]
    place('Market_SackC', (709, -8, 0), 95); place('Market_SackA', (711, -4, 15.4), 84); place('Market_SackB', (708, -10, 30.8), 93)
    place('Market_SackA', (721, -112, 57), 84); place('Market_SackC', (722, -107, 72.6), 262); place('Market_SackB', (664, 110, 57), 266); place('Market_SackB', (572, -36, 0), 20)       # in the carts; one that burst on the way
    for n, (at, yaw, tilt) in {'Market_SackUp': ((628, -30, 0), 0, 0)}.items(): pass
    m = Model('Market_Flour'); m.sheet(lambda u, v: (lambda a, k: (572 + 34 * k * math.cos(a) * (1 + .25 * math.sin(3 * a + 1) + .12 * math.sin(7 * a)) + 26, -36 + 30 * k * math.sin(a) * (1 + .2 * math.sin(2 * a)) + 14, .12 + 5.5 * max(0, 1 - 1.15 * k) ** 1.4))(6.2832 * u, v), 40, 9, 'Snow', (.96, .93, .86), size=(100, 34)); q = random.Random(3); [m.ball((598 + q.gauss(0, 34), -20 + q.gauss(0, 32), .1), (q.uniform(.4, 1.6), q.uniform(.4, 1.6), .25), 'Snow', (.96, .93, .86), seg=6, rings=4) for _ in range(46)]
    # the question, on the side of a carton, wired to the second cart
    s = Model('Market_Sign'); s.at((0, 0, 0), (0, -8, 4)); s.box((0, -33, 0), (.7, 33, 39.4), 'Carton', bevel=.15); back(s, -.12, 0, 19.7, 65.4, 38.9, 'cold'); [s.tube([(-.4, y, 36), (4, y, 41), (7, y + 1, 36), (1, y, 35)], .16, 'Steel', IRON, seg=5) for y in (-24, 24)]; s.at(); place('Market_Sign', (634, 82, 47), 0, 'question')
    c = Model('Market_Cord'); c.tube(curve([(706, -150, 92), (692, -156, 82), (678, -160, 88), (668, -162, 100), (672, -164, 116)], 5), .45, 'Wool', (.20, .16, .10), seg=5); c.tube(curve([(692, 150, 90), (676, 156, 78), (660, 152, 86), (664, 160, 104)], 5), .45, 'Wool', (.20, .16, .10), seg=5)
    t = Model('Market_Torch'); t.at((0, 0, 3.9), (0, -86, 0)); b = (.20, .20, .21); t.lathe([[.1, -13], [2.2, -13], [2.4, -12], [2.4, 6], [3.6, 10], [3.9, 11], [3.9, 14], [3.5, 14.2], [3.2, 13.2]], 'Plain', b, 20, cap=False); t.lathe([[3.2, 13.0], [.1, 12.6]], 'MarketTorch', seg=18, cap=False); [t.lathe([[2.46, z], [2.56, z + .3], [2.46, z + .6]], 'Plain', DARK, 14, cap=False) for z in range(-10, 5, 2)]; t.at(); place('Market_Torch', (648, -14, 76.6), 2, 'torch')

# ---------------------------------------------------------------- where they live
def sleeping(name, l, w, mat, tint, inside, seed, key=None, up=True):
    """A sleeping bag, slept in and left with its corner thrown back. Head to -y; zero: middle, floor."""
    m = Model(name); ph = np.random.default_rng(seed).uniform(0, 6.3, 9)
    def f(u, v, rip=1.):
        a = 2 * u - 1; k = w / 2 * (1 - .22 * max(0, v - .45) / .55) ; y = -l / 2 + l * v; e = max(0, 1 - abs(a) ** 2.6) ** .5 * min(1, 14 * v, 9 * (1 - v)) ** .5; body = 5 * math.exp(-((v - .55) / .3) ** 2) * (1 - a * a)
        return (a * k + 2.2 * math.sin(6 * v + ph[0]), y, .4 + e * (7.0 + body + rip * (1.7 * (abs(math.sin(l / 11 * 3.1416 * v + .5 * math.sin(3 * a + ph[1]))) ** .5 - .6) + .4 * math.sin(17 * a + 9 * v + ph[4])) + 1.3 * math.sin(6 * v + 3 * a + ph[2]) * math.sin(3 * a + ph[3])))       # quilted across, every 11 cm
    if key:       # the picture is laid several times over the cloth
        for i in range(2):
            for j in range(4): grid(m, lambda u, v: f((i + u) / 2, (j + v) / 4), 12, 20, 'Market', key=key)
    else: m.sheet(f, 26, 84, mat, tint, size=(w, l))
    def lap(u, v):       # the corner, folded back: the lining shows
        a = lin(-.93, .80 - 1.0 * v * v, u); vv = .10 + .30 * v; x, y, z = f((a + 1) / 2, vv, 0); return (x + 1.5 * v, y + 1.6 * math.sin(5 * u) * v, z + 2.6 + 1.6 * math.sin(math.pi * u) ** 1. * (1 - v) + .5 * math.sin(7 * u + 5 * v + ph[5]))
    m.sheet(lap, 22, 16, 'Wool', inside, size=(w, l * .4), two=True); m.tube([lap(lin(0, 1, i / 28), .0) for i in range(29)] + [lap(1, i / 24) for i in range(25)], .4, 'Wool', tuple(.95 * q for q in inside), seg=6)
    m.tube([f(1 if False else .985, v) [:2] + (f(.985, v)[2] + .5,) for v in np.linspace(.06, .97, 26)], .35, 'Steel', (.6, .55, .4), seg=5); return m
def pillow(m, at, yaw, w, d, h, tint, seed):
    ph = np.random.default_rng(seed).uniform(0, 6.28, 5); m.at(at, (0, 0, yaw))
    for s in (1, -1): m.sheet(lambda u, v: (lambda a, b: (lambda e: (a * w / 2 * (1 - .13 * abs(b) ** 5), b * d / 2 * (1 - .13 * abs(a) ** 5), max(.2, h * .45 + s * h * .5 * e - (h * .4 * math.exp(-((a - .1) / .4) ** 2 - (b / .5) ** 2) * e if s > 0 else 0) + .6 * e * math.sin(7 * a + 3 * b + ph[0]))))(max(0, (1 - abs(a) ** 3.4) * (1 - abs(b) ** 3.4)) ** .5))(2 * u - 1, 2 * v - 1), 16, 12, 'Wool', tint, size=(w, d))
    m.at()
def crate(name, tint=(.55, .41, .28), w=46, d=32, h=30):
    m = Model(name); r = random.Random(w); c = lambda: tuple(q * r.uniform(.8, 1.1) for q in tint)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.box((a * w / 2 - a * 3, b * d / 2 - b * 3, 0), (a * w / 2 - a * .8, b * d / 2 - b * .8, h), 'Pine', c(), .3, along=2)
    for i in range(3): z = 1 + i * 10; [m.box((-w / 2, b * d / 2 - .5, z), (w / 2, b * d / 2 + .5, z + 7.6), 'Pine', c(), .3, along=0) for b in (-1, 1)]; [m.box((a * w / 2 - .5, -d / 2, z), (a * w / 2 + .5, d / 2, z + 7.6), 'Pine', c(), .3, along=1) for a in (-1, 1)]
    for i in range(4): m.box((-w / 2 + .5, -d / 2 + 8.1 * i, h - 1.2), (w / 2 - .5, -d / 2 + 8.1 * i + 7.4, h), 'Pine', c(), .3, along=0)      # upside down: its floor is the table
    [m.card(side(b, -12, 12, b * (d / 2 + .7), 11.4, 18.4), 'Market', SPOT['label']) for b in (-1, 1)]; return m
def moonlight():
    """The night light: a crescent with a sleeping face on a foot like a cloud, one star. It runs on batteries (8.99, on the list)."""
    m = Model('Market_Moon')
    for x, y, q in ((0, -6, 3.6), (0, 0, 4.6), (0, 6, 3.8), (2, -2, 3.4), (-2, 3, 3.4)): m.ball((x, y, q * .62), (q * .85, q, q * .66), 'Plain', (.58, .62, .70), seg=14, rings=9)
    n = 26; Q = []
    for i in range(n + 1): a = math.radians(-122 + 244 * i / n); k = max(.2, 4.3 * math.cos(a * 90 / 126) ** .9); Q.append((-(10 - k) * math.cos(a), (10 - k) * math.sin(a), k))      # a crescent, fat in the middle, flat from front to back
    m.at((0, 0, 15.4), (-16, 0, 0)); m.sheet(lambda u, v: (lambda q, a: (.62 * q[2] * math.sin(6.2832 * v), q[0] * 1 - q[2] * math.cos(6.2832 * v) * math.cos(a), q[1] + q[2] * math.cos(6.2832 * v) * math.sin(a)))(Q[int(round(u * n))], math.radians(-122 + 244 * u)), n, 14, 'MarketMoon'); m.at()
    m.box((-1.3, 2.4, 8), (1.3, 6, 22), 'Plain', (.5, .5, .55), .4) if False else None; m.tube([(0, 5.4, 4), (0, 5.6, 14)], .4, 'Plain', (.58, .62, .70), seg=6); s = [(0, 5.6 + q * math.sin(k * math.pi / 5), 15.6 + q * math.cos(k * math.pi / 5)) for k in range(10) for q in ((2.6 if k % 2 == 0 else 1.1),)]
    m.add([(-.8, y, z) for x, y, z in s] + [(.8, y, z) for x, y, z in s], [list(range(10)), list(range(10, 20))[::-1]] + [[k, (k + 1) % 10, 10 + (k + 1) % 10, 10 + k] for k in range(10)], 'MarketStar')
def sled():
    """A child's sled of blue plastic half loaded with what keeps: tins, water, oats; a towel thrown back from it. Zero: middle, floor; it is pulled to +x."""
    m = Model('Market_Sled'); t = (.045, .13, .30); G = goods(); r = random.Random(3)
    def f(u, v, o=0): a = 2 * u - 1; x = -58 + 116 * v; up = 13 * max(0, (v - .82) / .18) ** 2 + 3 * max(0, (.06 - v) / .06); wall_ = 9.5 * max(0, (abs(a) - .8) / .2) ** 1.6; return (x, a * (24 - 4 * max(0, v - .8) * 5 * .5), 1.2 + up + wall_ + .5 * math.cos(a * 15) * (abs(a) < .8) - o)
    m.sheet(f, 22, 22, 'Plain', t, size=(48, 116)); m.sheet(lambda u, v: f(1 - u, v, .8), 22, 22, 'Plain', t, size=(48, 116)); m.tube([f(0, i / 20) for i in range(21)] + [f(i / 8, 1) for i in range(1, 8)] + [f(1, 1 - i / 20) for i in range(21)] + [f(1 - i / 8, 0) for i in range(1, 8)], .8, 'Plain', t, seg=6, closed=True)
    for i in range(7):
        for j in range(5):
            if r.random() < .93: G[r.choice(('t1', 't2', 't3', 't5', 't6'))].make(m.at((-48 + 8.1 * i, -16.4 + 8.2 * j, 2.4), (0, 0, r.uniform(0, 360))))
            if i < 5 and 0 < j < 4: G[r.choice(('t1', 't5', 't4'))].make(m.at((-47 + 8.2 * i + r.uniform(-.4, .4), -16.4 + 8.2 * j, 13.5), (0, 0, r.uniform(0, 360))))
    for k, x, y, a in (('milk', 16, -11, 0), ('milk', 16, 0, 40), ('milk', 16.5, 11, 90), ('cereal', 28, -8, 90)): G[k].make(m.at((x, y, 2.4), (0, 0, a)))
    m.at(); m.sheet(lambda u, v: (-42 + 14 * (u - .5) * 2, 27 * (2 * v - 1), 27.6 - 21 * max(0, abs(2 * v - 1) - .55) ** 1.3 * 2.1 + .9 * math.sin(9 * u + 5 * v) + .6 * math.sin(17 * v) - 2 * u), 14, 16, 'Wool', (.22, .11, .08), size=(28, 60), two=True)       # a towel over the top
    for x in (-38,): m.tube([(x, y, z) for y, z in ((-23.6, 11), (-22, 18), (-15, 28.6), (0, 29.6), (15, 28.4), (22, 18), (23.6, 11))], .45, 'Wool', (.62, .56, .40), seg=5)
    m.tube(curve([(57, -10, 13), (70, -8, 3), (86, 2, .6), (96, 16, .6), (84, 24, .6), (68, 14, 2), (57, 10, 13)], 5), .5, 'Wool', (.62, .56, .40), seg=5)
def mitten(m, at, rot, t, k=1.):
    m.at(at, rot); m.lathe([[2.4 * k, 0], [2.6 * k, -4 * k], [3.6 * k, -7 * k], [3.8 * k, -11 * k], [2.8 * k, -14.4 * k], [.1, -15.6 * k]], 'Wool', t, 12); m.tube([(0, 3 * k, -6 * k), (0, 5.4 * k, -9 * k), (0, 5.8 * k, -11 * k)], [1.5 * k, 1.6 * k, .9 * k], 'Wool', t, seg=8); m.lathe([[2.7 * k, .4], [2.9 * k, -.4], [2.9 * k, -3 * k], [2.5 * k, -3.6 * k]], 'Wool', tuple(.6 * q for q in t), 12); m.at()
def camp():
    q = Model('Market_Cartons'); [(q.at((x, y, .1 + .5 * i), (0, 0, a)), q.box((-w / 2, -d / 2, 0), (w / 2, d / 2, .6), 'Carton', (.92, .9, .86), .1)) for i, (x, y, w, d, a) in enumerate(((884, -90, 76, 176, 2), (822, 74, 62, 150, -3), (886, 132, 62, 134, 2), (870, 20, 90, 60, 8)))]; q.at()
    sleeping('Market_BagA', 178, 74, 'Wool', (.17, .21, .13), (.40, .20, .10), 2); sleeping('Market_BagB', 142, 58, None, None, (.62, .56, .44), 5, 'stars'); sleeping('Market_BagC', 128, 56, 'Wool', (.40, .085, .07), (.62, .58, .50), 7)
    place('Market_Cartons'); place('Market_BagA', (884, -84, 1.6), 181); place('Market_BagB', (821, 72, 1.6), -2); place('Market_BagC', (888, 132, 1.6), 3); p = Model('Market_Pillows'); pillow(p, (884, -14, 8), 4, 52, 32, 12, (.56, .53, .46), 1); pillow(p, (820, 12, 6), -8, 42, 28, 10, (.30, .34, .46), 2); pillow(p, (889, 80, 6), 7, 40, 27, 10, (.58, .50, .34), 3); place('Market_Pillows')
    crate('Market_Crate'); CX, CY = 888, 33; place('Market_Crate', (CX, CY, 1), 94); place('Market_Crate', (846, -205, 0), 78); moonlight(); place('Market_Moon', (CX - 3, CY + 3, 31), -48, 'night_light')
    b = Model('Market_Book')       # open on the blanket, two pages standing up a little
    for s in (-1, 1): b.sheet(lambda u, v: (-13 + 26 * u, s * (.2 + 20.6 * v), 1.0 + 2.4 * math.sin(math.pi * min(1, .12 + v * .9)) ** .8 - 1.2 * v + .25), 4, 8, 'Plain', (.70, .67, .58), size=(26, 20), two=True); b.box((-13.5, min(s * .4, s * 21.4), 0), (13.5, max(s * .4, s * 21.4), .5), 'Plain', (.05, .08, .16), .15)
    u0, v0, u1, v1 = SPOT['book']; n = 8
    for s in (-1, 1):
        z = lambda v: 1.35 + 2.4 * math.sin(math.pi * min(1, .12 + v * .9)) ** .8 - 1.2 * v; V = [(x, s * (.2 + 20.4 * j / n), z(j / n)) for j in range(n + 1) for x in (-12.8, 12.8)]; mu = (u0 + u1) / 2; U = lambda j: lin(mu, u1 if s > 0 else u0, j / n); b.add(V, [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(n)], 'Market', uv=[[(U(j), v0), (U(j), v1), (U(j + 1), v1), (U(j + 1), v0)] for j in range(n)], smooth=True)
    place('Market_Book', (826, 92, 14.2), 158, 'picture_book'); k = Model('Market_Rabbit'); g = (.44, .38, .32)       # a cloth rabbit, one ear bent, tucked in
    k.ball((0, 0, 6), (5, 5.6, 7), 'Wool', g, seg=14, rings=10); k.ball((0, 0, 15.6), (4.6, 5, 4.6), 'Wool', g, seg=14, rings=10); k.tube(curve([(0, -2.6, 19), (-.6, -3.4, 25), (-1.2, -4.4, 30)], 4), [1.7] * 8 + [.9], 'Wool', g, seg=8); k.tube(curve([(0, 2.6, 19), (0, 3.6, 24), (3.4, 5.2, 24.6), (6, 5.8, 21)], 4), [1.7] * 12 + [.9], 'Wool', g, seg=8); [k.tube([(3, s * 4.4, 9), (7, s * 5.4, 4.6)], [2, 1.7], 'Wool', g, seg=8) for s in (-1, 1)]; [k.tube([(2, s * 3, 2.4), (9, s * 4.2, 2.2)], [2.3, 2.2], 'Wool', g, seg=8) for s in (-1, 1)]; [k.ball((4.3, s * 1.8, 16.6), .55, 'Plain', DARK, seg=7, rings=5) for s in (-1, 1)]; k.ball((4.9, 0, 15), (.6, .8, .5), 'Plain', (.30, .10, .09), seg=7, rings=5)
    place('Market_Rabbit', (892, 78, 15), 172); sled(); place('Market_Sled', (604, -108, 0), 154, 'sled')         # in the gap at the end of the sacks, where everybody sees what they came for
    # supper out of tins, crayons, a line with small mittens
    t = Model('Market_Supper'); G = goods(); [G[c].make(t.at((x, y, z), (0, 0, a))) for c, x, y, z, a in (('t3', 850, 22, 1.2, 40), ('t1', 842, 16, 1.2, 10), ('t3', 853, 12, 1.2, 200), ('d5', 838, 28, 1.2, 0))]; t.at(); [(t.at((x, y, 1.2)), t.lathe([[4, 0], [6.6, 3.4], [7.2, 5], [6.8, 5], [6, 3.4], [.1, .8]], 'Enamel', c, 20, cap=False), t.tube([(2, 1, 1.6), (7, 4, 5.4), (12, 7, 6.4)], .45, 'Chrome', seg=6)) for x, y, c in ((866, 6, (.60, .62, .60)), (858, 44, (.16, .28, .36)))]; t.at()
    for i, c in enumerate(((.5, .05, .04), (.05, .10, .40), (.55, .38, .04), (.05, .28, .10), (.40, .16, .04))): a = i * 2.1; t.tube([(870 + 4 * i, 46 + 3 * math.sin(a), 32.0 if False else 1.6), (870 + 4 * i + 7 * math.cos(a), 46 + 3 * math.sin(a) + 7 * math.sin(a), 1.6)], .5, 'Plain', c, seg=7)
    place('Market_Supper'); l = Model('Market_Line'); A, B = np.array((683, -160, 134.)), np.array((927, -118, 172.)); at = lambda q: A + (B - A) * q - np.array((0, 0, 4 * 17 * q * (1 - q))); l.tube([tuple(at(i / 24)) for i in range(25)], .28, 'Wool', (.62, .56, .40), seg=5); yaw = math.degrees(math.atan2(B[1] - A[1], B[0] - A[0]))
    for i, (q, c, s) in enumerate(((.22, (.42, .06, .05), .8), (.28, (.42, .06, .05), .8), (.42, (.10, .18, .36), .95), (.49, (.10, .18, .36), .95), (.74, (.34, .30, .22), 1.25), (.81, (.34, .30, .22), 1.25))): p = at(q); mitten(l, tuple(p + (0, 0, -.6)), (3 * (-1) ** i, 0, yaw + 14 * (-1) ** i), c, s); l.box((p[0] - .5, p[1] - .7, p[2] - 3), (p[0] + .5, p[1] + .7, p[2] + 2.4), 'Pine', (.62, .5, .36), .15)
    p = at(.62); [l.sheet(lambda u, v, e=e: (p[0] + (u - .5) * 26 * math.cos(math.radians(yaw)) - e * (.8 + 1.4 * v), p[1] + (u - .5) * 26 * math.sin(math.radians(yaw)) + e * (.8 + 1.6 * v + .8 * math.sin(6 * u + 2 * v)), p[2] + .4 - 34 * v), 10, 10, 'Wool', (.50, .44, .30), size=(26, 34), two=True) for e in (-1, 1)]; place('Market_Line')
    b = Model('Market_SmallBoots')
    for s in (-1, 1): b.at((0, s * 5, 0), (0, 0, s * 5)); b.lathe([[4.2, 0], [4.4, 1.4], [4.0, 4], [4.1, 15], [4.6, 17], [4.1, 17], [3.6, 6], [.1, 5]], 'Plain', (.36, .27, .03), 16, cap=False); b.ball((5, 0, 3), (6.4, 4.1, 3.2), 'Plain', (.36, .27, .03), seg=14, rings=8); b.box((-4, -4, 0), (11, 4, 1.2), 'Plain', (.05, .05, .05), .5)
    b.at(); place('Market_SmallBoots', (776, 24, 0), 168); place('Market_SmallBoots', (786, 0, 0), 196)
def drawings():
    m = Model('Market_Drawings'); r = random.Random(7); x = 926.6       # on the glass of the freezers, as high as a child reaches; the two last ones higher, by somebody else
    for k, y, z, a, w in ((0, -97, 111, -3, 31), (1, -64, 119, 2, 32), (3, -96, 80, 4, 31), (4, -64, 88, -4, 30), (2, -8, 109, 1.5, 38), (6, 67, 115, -2, 34), (7, -11, 74, -3, 33), (5, 71, 79, 3, 33)):
        h = w * .745; back(m, x, y, z, w, h, 'draw%d' % k, a); c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add([(x + .12, y + p * c - q * s, z + p * s + q * c) for p, q in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], [[0, 1, 2, 3]], 'Plain', (.6, .6, .55)); [back(m, x - .12, y + p * c - q * s, z + p * s + q * c, 6, 2.4, 'tape', a + r.uniform(30, 60) * (-1) ** (p > 0)) for p, q in ((-w / 2 + 1, h / 2 - 1), (w / 2 - 1, h / 2 - 1))]

# ---------------------------------------------------------------- the back
def meat():
    """The meat counter: white enamel, bent glass, trays with nothing in them, paper grass. x 846 to 934, y 208 to the wall; the butcher stood behind it."""
    m = Model('Market_Meat'); y0, y1, x0, x1 = 208, 446, 846, 930; w = (.72, .72, .66)
    m.box((x0 + 4, y0 + 2, 10), (x1, y1, 78), 'Enamel', w, 1.4, along=1); m.box((x0 + 10, y0 + 6, 0), (x1 - 4, y1, 10), 'Plain', DARK, .3); m.box((x0 + 2, y0, 40), (x0 + 5, y1, 46), 'Steel', (.62, .62, .6), .6); m.box((x0, y0, 76), (x1 + 2, y1, 82), 'Enamel', w, 1.6, seg=3, along=1); m.box((x1 - 26, y0, 122), (x1 + 4, y1, 126), 'Enamel', w, 1.2, along=1)
    P = curve([(x0 + 4, 82), (x0 + 3, 96), (x0 + 10, 112), (x0 + 26, 121), (x1 - 24, 125)], 4); m.sheet(lambda u, v: (lambda q: (q[0], lin(y0 + 3, y1, u), q[1]))(P[int(round(v * (len(P) - 1)))]), 2, len(P) - 1, 'Glass'); [m.tube([(p[0], y, p[1]) for p in P], .8, 'Chrome', seg=6) for y in (y0 + 3, (y0 + y1) / 2, y1 - 1)]; m.add([(P[0][0], y0 + 2, 82)] + [(p[0], y0 + 2, p[1]) for p in P] + [(x1 - 24, y0 + 2, 82)], [list(range(len(P) + 2))], 'Glass')
    [m.box((x1 - 4, y, 82), (x1 - 1, y + 3, 122), 'Enamel', w, .4) for y in (y0 + 1, (y0 + y1) / 2 - 1.5, y1 - 3)]
    for i in range(5):
        y = y0 + 8 + 46 * i; m.box((x0 + 12, y, 83), (x1 - 12, y + 42, 84), 'Steel', (.6, .6, .6), .3); [m.box(a, b, 'Steel', (.6, .6, .6), .3) for a, b in (((x0 + 12, y, 83), (x0 + 13, y + 42, 87)), ((x1 - 13, y, 83), (x1 - 12, y + 42, 87)), ((x0 + 12, y, 83), (x1 - 12, y + 1, 87)), ((x0 + 12, y + 41, 83), (x1 - 12, y + 42, 87)))]
        m.sheet(lambda u, v: (lin(x0 + 14, x1 - 14, u), lin(y + 2, y + 40, v), 84.6 + .5 * math.sin(9 * u + i) * math.sin(7 * v)), 8, 6, 'Plain', (.56, .54, .48), size=(50, 38))
        [m.add([(x0 + 13, y + 1.3 * j, 87), (x0 + 13, y + 1.3 * j + 1.1, 87), (x0 + 12.4, y + 1.3 * j + .5, 91)], [[0, 1, 2], [2, 1, 0]], 'Plain', (.05, .20, .07)) for j in range(32)]
    # scale, paper roll, a bell
    m.at((900, 262, 126)); m.box((-17, -16, 0), (15, 16, 9), 'Enamel', w, 2, seg=3); m.box((-19, -18, 11), (17, 18, 12.4), 'Steel', (.65, .65, .64), .5); m.tube([(0, 0, 8), (0, 0, 11.4)], 3, 'Steel', IRON); m.box((-9, 14, 8), (5, 20, 40), 'Enamel', w, 2, seg=3); m.box((-9.6, 15, 24), (-9, 19, 38), 'Plain', (.05, .06, .05), .1)
    m.at((900, 380, 126)); [m.box((-8, y, 0), (8, y + 1.6, 18), 'Steel', IRON, .4) for y in (-32, 31)]; m.tube([(0, -30, 10), (0, 30, 10)], 7.6, 'Plain', (.50, .36, .25), seg=20); m.sheet(lambda u, v: (-7.4 - 5 * v ** 2, lin(-29, 29, u), 11 - 10.6 * v), 2, 5, 'Plain', (.50, .36, .25), size=(58, 14), two=True); m.at((872, 330, 122.4)); m.lathe([[4, 0], [4.2, .8], [3.8, 1.4], [3.4, 3.2], [1.8, 5], [.5, 5.4], [.5, 6.6], [.1, 7]], 'Chrome', seg=20); m.at()
    # over it: the name on a board, a rail with hooks, the poster
    b = Model('Market_Butcher'); b.box((L - 4, 200, 232), (L, 444, 260), 'Pine', RED, .8, along=1); back(b, L - 4.3, 322, 246, 240, 26.6, 'butcher'); b.tube([(L - 16, 214, 200), (L - 16, 436, 200)], 1.4, 'Chrome', seg=8); [b.tube([(L, y, 206), (L - 16, y, 200)], 1.0, 'Steel', IRON, seg=6) for y in (218, 325, 432)]
    for i, y in enumerate((236, 252, 286, 300, 352, 372, 410)): b.tube(curve([(L - 16, y, 202.4), (L - 14, y, 201), (L - 14.6, y, 194), (L - 16, y, 188), (L - 19, y, 184), (L - 21.4, y, 187), (L - 21, y, 191)], 3), [.5] * 17 + [.4, .15], 'Steel', (.62, .62, .62), seg=6)
    back(b, L - .4, 268, 158, 62, 49, 'cuts', 1.2); b.box((L - 30, 330, 88), (L, 440, 92), 'Pine', (.62, .5, .36), 1.4, along=1); [b.box((L - 28, y, 0), (L - 22, y + 6, 88), 'Pine', (.5, .4, .3), .5) for y in (334, 430)]
def lamps_():
    m = Model('Market_Lamp'); m.lathe([[7, 0], [6.4, -2], [2, -3.4]], 'Steel', (.36, .30, .20), 18); m.tube([(0, 0, -2), (0, 0, -42)], .7, 'Steel', (.36, .30, .20), seg=8); m.lathe([[.1, -73], [6, -72.4], [13, -69], [17, -62], [16.4, -55], [11, -49.6], [7, -47]], 'Plain', (.52, .51, .46), 26, cap=False); m.lathe([[8, -47.4], [7.6, -42], [3, -40]], 'Steel', (.36, .30, .20), 20); m.lathe([[17.05, -61], [17.25, -60.4], [17.05, -59.8]], 'Plain', RED, 26, cap=False)
def onwalls():
    m = Model('Market_Aisles')
    for k, x, y in (('aisle1', 470, -190), ('aisle2', 512, 212)):       # hung from chains, read from the door
        a = 2.2 if k == 'aisle2' else 0; m.box((x - 1, y - 38, 226), (x + 1, y + 38, 260.6), 'Pine', RED, .6, along=1); back(m, x - 1.2, y, 243.3, 74, 33.4, k, 0); [m.tube([(x, y + e * 32, 260), (x, y + e * 32, H - 3)], .4, 'Steel', IRON, seg=5) for e in (-1, 1)]
    w = Model('Market_OnWalls'); xw = .4        # by the door
    w.box((40, -W, 118), (130, -W + 2.4, 182), 'Pine', (.30, .20, .12), .8, along=0); w.card(side(1, 42.6, 127.4, -W + 2.6, 120.4, 179.6), 'Market', SPOT['notices'])
    w.at((L - 4, -170, 262), (0, -90, 0)); w.lathe([[21, 0], [22, 1], [22.4, 3.4], [20.8, 4.4], [20.2, 3.2]], 'Steel', (.30, .24, .16), 34, cap=False); w.at(); back(w, L - 6.2, -170, 262, 40.4, 40.4, 'clock'); w.lathe([[.01, 0], [.02, 0]], 'Plain', DARK, 6)
    for a, l, t in ((104, 11, 1.0), (-38, 16, .7)): w.tube([(L - 6.8, -170, 262), (L - 6.8, -170 + l * math.sin(math.radians(a)), 262 + l * math.cos(math.radians(a)))], t * .5, 'Plain', DARK, seg=5)
    w.at((L - 9, -214, 96)); w.lathe([[7, 0], [7.6, 1], [7.6, 38], [6, 43], [2.4, 45], [2.4, 49]], 'Plain', (.30, .03, .025), 20); w.box((-3, -2, 48), (3, 2, 53), 'Steel', IRON, .6); w.tube(curve([(0, 3, 50), (-4, 9, 46), (-6, 10, 30), (-5, 9, 14)], 4), .9, 'Plain', DARK, seg=6); w.at(); back(w, L - .3, -214, 172, 18, 22.4, 'fire')
def underfoot():
    m = Model('Market_Dirt'); r = random.Random(4); q = SHOP['steps']; steps(m, 'Shop', q, [(40, 38), (150, 20), (300, -20), (470, 10), (560, 30)], r, 66); steps(m, 'Shop', q, [(60, 30), (170, 90), (300, 150), (420, 90)], r, 64); steps(m, 'Shop', q, [(60, 34), (200, -120), (290, -170)], r, 62)
    for x, y, s in ((90, 20, 74), (190, -10, 62), (330, -60, 66), (480, 20, 60), (600, -20, 60), (300, 150, 56), (820, -20, 58), (240, -160, 60)): t = r.uniform(0, 6.3); C, S_ = math.cos(t) * s, math.sin(t) * s; m.card([(x + a * C - b * S_, y + a * S_ + b * C, .22 + .03 * (s % 5)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], 'Shop', SHOP['grime'])
    o = Model('Market_Odds'); G = goods()       # what rolled away
    for k, x, y, a in (('t5', 452, 86, 30), ('t2', 520, -118, 110), ('cookie', 410, -120, 70), ('t1', 566, 60, 200)): g = G[k]; o.at((x, y, g.w / 2 + .1), (90, 0, a)); o.M = o.M @ Matrix.Translation((0, 0, -g.h / 2)); g.make(o)
    o.at(); m = Model('Market_CartSnow'); m.sheet(lambda u, v: (-30 + 62 * u, -20 + 40 * v * 1.0, 53 + 6 * u + 5 * math.sin(math.pi * u) ** .5 * math.sin(math.pi * v) ** .5 + .8 * math.sin(9 * u + 7 * v)), 14, 10, 'Snow', size=(62, 40), two=True)

def drift():
    """Snow that came in at the open doors: a trodden way through it, and it runs out to nothing over the last hand, in lumps that get smaller."""
    m = Model('Market_Blown'); r = np.random.default_rng(5); ph = r.uniform(0, 6.3, 8); edge = lambda a: 168 * (1 - .34 * abs(a) ** 2.4) * (1 + .10 * math.sin(2.7 * a + ph[0]) + .05 * math.sin(6.1 * a + ph[1])); wide = lambda u: 84 + 30 * min(1, 4 * u) * (1 - .6 * u)
    def f(u, v):
        a = 2 * v - 1; x = -14 + edge(a) * u; y = a * (wide(u) if x > 1 else 82); way = math.exp(-((y - 26 - 6 * math.sin(x * .04)) / 24) ** 2); out = min(1, (1 - u) / .5) * (min(1, (1 - abs(a)) / .22) if x > 1 else 1); out = out * out * (3 - 2 * out)
        h = (1 - u) ** 1.2 * (2.6 + 5.5 * abs(a) ** 1.8 + 1.4 * math.sin(x * .07 + ph[2]) * math.sin(y * .08 + ph[3])) * (1 - .75 * way) + .5 * math.sin(x * .13 + ph[4]) * math.sin(y * .15 + ph[5]) + .5; return (x, y, max(.25, h) * out + .16 - (.5 if u == 1 or (x > 1 and abs(a) == 1) else 0))
    m.sheet(f, 44, 34, 'Snow', size=(170, 200), two=True)
    for _ in range(170):
        a = r.uniform(-1, 1); d = r.exponential(11) - 5; x = -14 + edge(a) + d; y = a * wide(1) * 1.0 + r.normal(0, 4); q = r.uniform(.25, 1.5) * math.exp(-max(0, d) / 26)
        if x > 6: m.ball((x, y, .1), (q * r.uniform(1.2, 2.2), q * r.uniform(1, 1.6), q * .4), 'Snow', (.72, .76, .80), seg=7, rings=4)

def onesheet():
    """Every picture that came from the gas shop's sheet is looked up on ours, so that the sheet need not come along."""
    from market_signs import FROM_SHOP
    for m in MODELS.values():
        if 'Shop' not in m.mats: continue
        i = m.mats.index('Shop'); j = m.slot('Market')
        for f in m.bm.faces:
            if f.material_index != i: continue
            U = [l[m.uv].uv.copy() for l in f.loops]; c = sum((u for u in U), Vector((0, 0))) / len(U); k = next(k for k in FROM_SHOP if SHOP[k][0] <= c[0] <= SHOP[k][2] and SHOP[k][1] <= c[1] <= SHOP[k][3]); a, b = SHOP[k], SPOT['shop_' + k]; f.material_index = j
            for l, u in zip(f.loops, U): l[m.uv].uv = [lin(b[q], b[q + 2], (u[q] - a[q]) / (a[q + 2] - a[q])) for q in (0, 1)]
        for f in m.bm.faces: f.material_index -= f.material_index > i
        m.mats.pop(i)

def build():
    goods_ = goods(); shell(); tinceiling(); windows(); doors(); street(); rename('Pharm_Street', 'Market_Street'); ontills(); checkout('Market_Till1', -1, 1); checkout('Market_Till2', 1, 2); gondola('Market_ShelfA', 260, 1); gondola('Market_ShelfB', 130, 2); wallshelf(); stand('Market_StandA', 132, True); stand('Market_StandB', 200, False); produce(); drawings(); meat(); lamps_(); onwalls(); underfoot(); drift()
    kw = dict(glow=None, mat='Market', tint=(.52, .52, .47), w=76, head=SPOT['frozen']); cooler('Market_FreezerA', [], 0, seed=1, **kw); cooler('Market_FreezerB', [goods_[k] for k in ('cookie', 'rice', 'cereal')], .07, seed=4, **kw)
    for n in ('Shell', 'Frames', 'Glass', 'Frost', 'Posters', 'SillSnow', 'Street', 'Belt', 'List', 'Meat', 'Butcher', 'Aisles', 'OnWalls', 'Dirt', 'Odds', 'Blown', 'Drawings'): place('Market_' + n)
    place('Market_DoorL', (-3, DOOR[0] + 1, 0), -86, 'front_door'); place('Market_DoorR', (-3, DOOR[1] - 1, 0), 84, 'front_door2'); place('Market_Swing', (L + 5, BACK[0] + .5, 0), -9, 'back_door')
    place('Market_Till1', (236, -254, 0), 0, 'till1'); place('Market_Till2', (208, 256, 0), 0, 'till2'); place('Market_Closed', (318, -262, 90.4), 8)
    place('Market_ShelfA', (548, -190, 0)); place('Market_ShelfB', (612, 212, 0)); place('Market_WallShelf', (560, W - .5, 0)); place('Market_StandA', (458, 214, 0)); place('Market_GreensA', (458, 214, 0)); [(place('Market_StandB', (x, -W + 1.5, 0), 180), place('Market_GreensB', (x, -W + 1.5, 0), 180)) for x in (400, 608)]; place('Market_Awning', (504, -W + .5, 0)); place('Market_Scale', (398, -372, 196 - 0))
    [place('Market_Freezer' + k, (L - 3, y, 0), -90) for k, y in (('A', -77), ('B', 0), ('A', 77))]
    barricade(); camp(); place('Market_Cart', (47, -54, 0), 4, 'door_cart'); place('Market_CartSnow', (47, -54, 0), 4); place('Market_SackB', (52, 60, 0), 8); [place('Market_Lamp', (x, y, H)) for x in (230, 520, 810) for y in (-190, 190)]
    if sys.argv[1:2] == ['look'] and 'bare' not in sys.argv: k = Model('Market_Kids'); person(k, (800, -30), 176, (.36, .28, .05), 112); person(k, (824, -96), 170, (.08, .16, .30), 128); place('Market_Kids')
    fewer({'Chrome': 'Steel', 'Carton': 'Pine', 'Paint': 'Plaster'}); onesheet()

COLD, TORCH = (.40, .58, 1), (1, .91, .74)
GAME_LIGHTS = [light([634, -14, 84], 130, 1300, TORCH, 1.0, True, to=[230, -52, 126], cone=26),                                    # the flashlight on the sacks: the group
               light([-250, -330, 330], 420, 1500, COLD, .5, True, to=[330, -150, 0], cone=34), light([-250, 330, 330], 420, 1500, COLD, .5, True, to=[330, 190, 0], cone=34),      # moon through the signs
               light([-60, 30, 190], 26, 800, COLD, .3), light([880, 40, 62], 9, 480, (1, .62, .24), .3), light([905, 48, 66], 5, 360, (.24, .42, 1), .1),       # the open door; the night light, yellow and blue
               light([684, -40, 182], 6.5, 300, (1, .84, .62), .1), light([440, -120, 180], 13, 560, (1, .90, .76), .1), light([560, 60, 290], 22, 950, COLD, .1), light([860, 270, 250], 8, 620, COLD, .1),
               light([540, -70, 150], 5, 260, (1, .90, .76), .05)]        # the sled     # his face, theirs, the shop, the back
STAGE = {'on': True, 'origin': [0, 780000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [297, -68],
         'spots': [{'at': p} for p in ([240, -182], [173, -32], [132, -186], [164, 54], [127, 136], [330, -165], [262, 20], [370, 10])],
         'shots': [{'from': [186, 158, 152], 'look': [668, -40, 130], 'fov': 64}, {'from': [738, 236, 146], 'look': [872, 20, 58], 'fov': 60}, {'from': [571, 20, 150], 'look': [240, -38, 146], 'fov': 62}, {'from': [396, -346, 150], 'look': [206, -36, 146], 'fov': 60}],
         'trees': {'seed': 41, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-1300, -1364, 2070, 1364]], 'clear': []}, 'dry': [[-T, -W - T, -20, L + 170, W + T, 345]], 'sound': {'wind': .35}}
EXTRA = [((768, -62), 178, None), ((846, -200), 110, 31)]
SHOTS = {'near_barricade': ((520, 20, 145), (670, 10, 66), 66, .5), 'near_moon': ((820, 120, 90), (890, 28, 44), 62, .5), 'near_till': ((190, 160, 140), (230, 256, 92), 66, .7), 'near_list': ((196, 212, 122), (155, 236, 89), 50, .7), 'near_stand': ((400, 90, 140), (458, 180, 76), 66, .8), 'near_meat': ((790, 300, 150), (960, 320, 130), 70, 1.0),
         'left': ((330, -60, 150), (520, -440, 110), 74, .9), 'front': ((560, 0, 150), (0, 0, 130), 84, .7), 'top': ((500, 0, 310), (501, 0, 0), 130, 1.5), 'near_window': ((240, 60, 150), (0, 260, 140), 70, .7), 'near_drawings': ((800, -20, 130), (930, -10, 96), 70, .7), 'near_sled': ((510, -40, 135), (640, -112, 20), 60, .8)}
run(globals())
