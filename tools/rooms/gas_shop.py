"""The shop of a gas station (stops s_cashier, s_machines, s_pumps). x 0 (forecourt) to 900, y -400 to 400, 300 high; the counter is at the back on the right.
The only place with power for miles: one row of tubes, the coolers, three machines. Dev has been behind the till since Monday.
python gas_shop.py look cam0,cam1     Shelves, packs, coolers, lamps and ceiling come from pharmacy.py."""
from stopkit import *
from pharmacy import put, pack, bottle, Good, boxed, bottled, flat, fill, bay, side, facing, cooler, troffer, ceiling, steps, blown, tiles, lin, DARK, WHITE, CREAM, GREY
from gas_shop_signs import SPOT, CRISP, CRACK, BAR, TALL2, WRAP, CIG
NAME, EVENTS = 'gas_shop', []
L, W, H, T = 900, 400, 300, 14
OUT = (-T, -W - T, L + T, W + T)
DOOR, WINS, PART, BACK = (-52, 52), [(-350, -90, 70, 235), (90, 350, 70, 235)], 770, (80, 168)      # PART: the wall behind the counter, BACK: the door in it
GLOWS = {'ShopTube': ((.72, 1.0, .74), 7.0), 'ShopCool': ((.50, .74, 1.0), 6.0), 'ShopVend': ((.30, .58, 1.0), 5.0), 'ShopRed': ((1.0, .07, .03), 6.0), 'ShopAmber': ((1.0, .46, .12), 7.0), 'ShopGreen': ((.10, 1.0, .35), 4.0), 'ShopDigit': ((.05, 1.0, .30), 1.5)}
STEEL, TRIM, SICK = (.50, .51, .50), (.05, .13, .26), (.50, .56, .43)

# ---------------------------------------------------------------- what is sold here
def wrap(m, r, h, rect, turn=0, seg=12, lid='Steel', ti=(.75, .75, .75), neck=0, low=False):
    """A tin or can with its paper all the way round. neck: how far it narrows at both ends. low: for the many on shelves, fewer faces and no underside."""
    u0, v0, u1, v1 = rect
    if low: m.lathe([[r, h - neck], [r - neck - .25, h], [.1, h - .3]], 'Plain', (.40, .41, .41), seg, cap=False)      # bright steel would only mirror the dark
    else: m.lathe([[r - neck, 0], [r, neck + .01]], lid, ti, seg, cap=False); m.lathe([[r, h - neck], [r - neck, h - .01], [r - neck - .3, h], [r - neck - .5, h - .35], [.1, h - .35]], lid, ti, seg, cap=False)
    P = [(r * math.cos(t + turn), -r * math.sin(t + turn), z) for t in np.linspace(0, 2 * math.pi, seg + 1) for z in (neck, h - neck)]; m.add(P, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(seg)], 'Shop', uv=[[(lin(u0, u1, a / seg), b) for a, b in ((i, v0), (i + 1, v0), (i + 1, v1), (i, v1))] for i in range(seg)], smooth=True)
def pillow(m, rect, w, h, t, tilt=0, n=4):
    """A bag of crisps or a bar: two printed skins, fat in the middle. Looks to +x, zero in the middle of its lower edge."""
    u0, v0, u1, v1 = rect
    for s in (1, -1):
        V = [(s * t / 2 * (math.sin(math.pi * a / n) * math.sin(math.pi * b / (n + 1))) ** .6 + tilt * b / n, (w / 2 - w * a / n) * s * (1 - .06 * math.sin(math.pi * b / (n + 1))), h * b / (n + 1)) for b in range(n + 2) for a in range(n + 1)]; F = [[b * (n + 1) + a, b * (n + 1) + a + 1, (b + 1) * (n + 1) + a + 1, (b + 1) * (n + 1) + a] for b in range(n + 1) for a in range(n)]
        m.add(V, F, 'Shop', uv=[[(lin(u0, u1, (k % (n + 1)) / n), lin(v0, v1, (k // (n + 1)) / (n + 1))) for k in f] for f in F], smooth=True)
def goods():
    G = {k: Good(13, 6, 18, lambda m, k=k: pillow(m, SPOT[k], 13, 18, 5.6, n=3)) for k in CRISP}; G.update({k: Good(10, 3.4, 6.6, lambda m, k=k: pillow(m, SPOT[k], 10, 6.6, 3.2, n=3)) for k in CRACK}); G.update({k: Good(13, 2.6, 4, lambda m, k=k: pillow(m, SPOT[k], 13, 4, 2.4, n=3)) for k in BAR})
    G.update({k: boxed('Shop', SPOT[k], *q) for k, q in {'cereal': (17, 26, 6), 'noodle': (11, 13, 10), 'coffee': (10, 15, 7), 'rice': (13, 19, 5), 'cookie': (13, 18, 6), 'oil': (12, 21, 8), 'wash': (13, 24, 11), 'match': (9, 6, 6)}.items()})
    r = random.Random(1); G.update({k: Good(2 * q[0] + .1, 2 * q[0], q[1], lambda m, k=k, q=q: wrap(m, *q, SPOT[k], 1.55 + r.uniform(-.12, .12), 9, low=True)) for k, q in {'t1': (3.8, 11), 't2': (3.8, 11), 't3': (3.4, 10), 't4': (4.2, 4.4), 't5': (3.8, 11), 't6': (3.4, 10)}.items()})
    G.update({k: Good(6.6, 6.6, 12.2, lambda m, k=k: wrap(m, 3.3, 12.2, SPOT[k], 1.55 + r.uniform(-.7, .7), 9, neck=.7, low=True)) for k in ('d1', 'd2', 'd3', 'd4', 'd6')})
    G['d5'] = bottled('Shop', SPOT['d5'], 3.2, 20, (.42, .56, .62), (.03, .12, .35), seg=10); G['d7'] = bottled('Shop', SPOT['d7'], 3.4, 18, (.30, .17, .09), WHITE, seg=10); G['big'] = bottled('Shop', SPOT['d1'], 5, 27, (.05, .012, .008), (.4, .02, .02), seg=12); G['milk'] = bottled('Shop', SPOT['d5'], 4.6, 24, (.76, .76, .73), (.04, .15, .45), seg=10, neck=.5); return G
SNACK, CANDY, TIN, BOX_, AUTO = tuple(CRISP), (*BAR, *CRACK), ('t1', 't2', 't3', 't5', 't6', 't4'), ('cereal', 'rice', 'cookie', 'coffee', 'noodle'), ('oil', 'wash', 'match')

def digits(m, text, y, z, x, h=7, s=-1, glow='ShopDigit'):
    """Seven glowing bars for each figure, on a face at x that looks to s*x; y is the middle of the row. A dot takes a third of a place."""
    w, t = h * .54, h * .11; adv = [w * .55 if c in '.:' else w * 1.42 for c in text]; at = -sum(adv) / 2; on = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', '$': 'afgcd'}
    def bar(p0, z0, p1, z1): e = [y - s * v for v in (p0, p1)]; m.box((min(x, x + .25 * s), min(e), z + z0), (max(x, x + .25 * s), max(e), z + z1), glow, bevel=0)
    for c, a in zip(text, adv):
        p = at + (a - w) / 2; g = t * .25; k = h / 2; at += a
        if c in '.:': [bar(at - a / 2 - t * .6, q, at - a / 2 + t * .6, q + t * 1.2) for q in ((0,) if c == '.' else (h * .22, h * .66))]; continue
        for n, q in {'a': (p + t, h - t, p + w - t, h), 'g': (p + t, k - t / 2, p + w - t, k + t / 2), 'd': (p + t, 0, p + w - t, t), 'f': (p, k + g, p + t, h - g), 'b': (p + w - t, k + g, p + w, h - g), 'e': (p, g, p + t, k - g), 'c': (p + w - t, g, p + w, k - g)}.items():
            if n in on[c]: bar(*q)

# ---------------------------------------------------------------- the house
NX, NY = 15, 13; X, D = L / NX, 2 * W / NY
LIT, DEAD = [(2, 9), (6, 9), (10, 9)], [(2, 2), (6, 2), (10, 2), (2, 5), (6, 5), (10, 5)]
def shell():
    m = Model('Shop_Shell'); lo = (.33, .38, .30); band = [(0, 96, 'Paint', lo), (96, 104, 'Plain', TRIM), (104, 238, 'Paint', SICK), (238, 250, 'Plain', TRIM), (250, 999, 'Paint', SICK)]
    tiles(m, L, W, (.74, .80, .72), lambda x, y: .60 * math.exp(-((y - .19 * x + 5) / 55) ** 2) * (x < 580) + .04); m.box((-T, DOOR[0], -4), (1, DOOR[1], -.1), 'Plain', (.8, .8, .8), 0)
    wall(m, 0, -T, 0, -W - T, W + T, H + 40, [(*DOOR, 0, 214), *WINS], 'Paint', bands=band); wall(m, 0, L, L + T, -W - T, W + T, H + 40, [], 'Paint', bands=band)
    for y0, y1 in ((-W - T, -W), (W, W + T)): wall(m, 1, y0, y1, 0, L, H + 40, [], 'Paint', bands=band)
    wall(m, 0, PART, PART + 10, 60, W, H + 40, [(*BACK, 0, 208)], 'Paint', bands=band); wall(m, 1, 60, 70, PART + 10, L, H + 40, [], 'Paint', bands=band)
    base = lambda p, q: m.box(np.minimum(p, q), np.maximum(p, q), 'Plain', DARK, .4)
    base((0, -W, 0), (L, -W + 1.4, 11)); base((0, W, 0), (PART, W - 1.4, 11)); base((L, -W, 0), (L - 1.4, 60, 11)); base((PART + 10, 60, 0), (L, 58.6, 11)); base((PART, BACK[1] + 6, 0), (PART - 1.4, W, 11)); base((PART, 60, 0), (PART - 1.4, BACK[0] - 6, 11)); base((0, -W, 0), (1.4, DOOR[0] - 6, 11)); base((0, DOOR[1] + 6, 0), (1.4, W, 11))
    m.box((0, -W, H + 39), (L, W, H + 40), 'Plain', DARK, 0); al = (.40, .41, .41)
    for y0, y1, z0, z1 in ((DOOR[0], DOOR[0] + 3, 0, 214), (DOOR[1] - 3, DOOR[1], 0, 214), (DOOR[0], DOOR[1], 209, 214)): m.box((-11, y0, z0), (-1, y1, z1), 'Steel', al, .5)
    m.box((-12, DOOR[0], -.2), (0, DOOR[1], .8), 'Steel', al, .3)
    for y0, y1, z0, z1 in ((DOOR[0] - 6, DOOR[0] + 1, 0, 221), (DOOR[1] - 1, DOOR[1] + 6, 0, 221), (DOOR[0] - 6, DOOR[1] + 6, 213, 221)): m.box((-1, y0, z0), (1.8, y1, z1), 'Steel', (.33, .34, .34), .4)
    for a, b, c, d in WINS:
        for y0, y1, z0, z1 in ((a, a + 4, c, d), (b - 4, b, c, d), (a, b, c, c + 4), (a, b, d - 4, d), ((a + b) / 2 - 2, (a + b) / 2 + 2, c, d)): m.box((-10, y0, z0), (-4, y1, z1), 'Steel', al, .5)
        for y0, y1, z0, z1 in ((a - 6, a + 1, c, d + 7), (b - 1, b + 6, c, d + 7), (a - 6, b + 6, d, d + 7)): m.box((-1, y0, z0), (1.8, y1, z1), 'Steel', (.33, .34, .34), .4)
        m.box((-4, a - 5, c - 4), (16, b + 5, c), 'Formica', (.7, .7, .62), .8, along=1)
    for y0, y1, z0, z1 in ((BACK[0] - 6, BACK[0] + 1, 0, 215), (BACK[1] - 1, BACK[1] + 6, 0, 215), (BACK[0] - 6, BACK[1] + 6, 207, 215)): m.box((PART - 2, y0, z0), (PART + 11, y1, z1), 'Enamel', (.30, .32, .29), .6)
    m.box((PART + 9, BACK[0], 0), (PART + 10, BACK[1], 208), 'Plain', (.004, .004, .004), 0)
    # switches, wires, a pipe along the wall
    m.tube([(PART - 3, BACK[0] - 14, 118), (PART - 3, BACK[0] - 14, 232), (PART - 3, 64, 234), (PART - 3, 64, H)], 1.1, 'Steel', (.45, .45, .44), 8); m.box((PART - 4, BACK[0] - 18, 108), (PART, BACK[0] - 10, 120), 'Plain', (.55, .54, .46), .5); m.tube([(4, W - 4, 11), (4, W - 4, H)], 2.4, 'Enamel', SICK, 10)
    return m

def forecourt():
    """Outside: the roof over the pumps, dark; two pumps, the price board. Seen only through the windows."""
    m = Model('Shop_Forecourt'); m.box((-760, -420, 440), (-240, 420, 500), 'Enamel', (.24, .26, .28), 2); m.box((-764, -424, 462), (-236, 424, 480), 'Enamel', (.22, .03, .03), 1); m.sheet(lambda u, v: (lin(-764, -236, u), lin(-424, 424, v), 500 + 22 * (min(1, 8 * u, 8 * (1 - u)) * min(1, 10 * v, 10 * (1 - v))) ** .5 + 3 * math.sin(9 * u + 14 * v)), 20, 30, 'Snow', size=(528, 848))
    for y in (-250, 250):
        m.box((-520, y - 10, -10), (-500, y + 10, 442), 'Steel', (.4, .4, .4), 1); m.box((-640, y - 40, -10), (-380, y + 40, 6), 'Plain', (.45, .46, .46), 2)
        m.sheet(lambda u, v: (lin(-660, -360, u), lin(y - 70, y + 70, v), -9 + 26 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** .7 + 2 * math.sin(20 * u + 9 * v)), 24, 14, 'Snow', size=(300, 140))
        for x in (-445, -590):
            m.box((x - 22, y - 34, 4), (x + 22, y + 34, 92), 'Enamel', (.22, .03, .03), 2); m.box((x - 20, y - 32, 92), (x + 20, y + 32, 172), 'Enamel', (.42, .43, .42), 2); m.box((x + 19, y - 24, 122), (x + 21, y + 24, 160), 'Plain', (.008, .010, .012), .4); m.sheet(lambda u, v: (lin(x - 23, x + 23, u), lin(y - 35, y + 35, v), 171 + 9 * (min(1, 5 * u, 5 * (1 - u)) * min(1, 5 * v, 5 * (1 - v))) ** .5), 8, 8, 'Snow', size=(46, 70))
            for e in (-1, 1): m.tube(curve([(x, y + e * 35, 118), (x + 8, y + e * 52, 60), (x + 4, y + e * 48, 20), (x + 2, y + e * 38, 60), (x, y + e * 36, 100)], 5), 1.6, 'Plain', DARK, 6); m.box((x - 4, y + e * 34, 98), (x + 4, y + e * 39, 124), 'Plain', DARK, 1)
    for a, b, c, d in WINS: m.sheet(lambda u, v: (-T - 1 - 95 * v, lin(a - 60, b + 60, u), -9 + (62 + 13 * math.sin(6 * u + a)) * min(1, 7 * u, 7 * (1 - u)) ** .5 * (1 - v) ** 1.8 + 2 * math.sin(v * 9 + u * 20) * (1 - v)), 34, 10, 'Snow', size=(380, 95))
    return m

def door():
    """The glass door, shut. Zero is its hinge on the floor, it reaches to +y, the inside is towards +x."""
    m = Model('Shop_Door'); al = (.40, .41, .41); w = 97
    for y0, y1, z0, z1 in ((0, 8, 1, 208), (w - 8, w, 1, 208), (0, w, 1, 24), (0, w, 199, 208)): m.box((-2.2, y0, z0), (2.2, y1, z1), 'Steel', al, .5)
    m.box((-.3, 8, 24), (.3, w - 8, 199), 'Glass', bevel=0); m.card(facing(1, 8, w - 8, -.8, 24, 199), 'Frost')
    for x in (-5.5, 5.5): m.tube([(x * .4, w - 6, 86), (x, w - 6, 87), (x, w - 6, 126), (x * .4, w - 6, 127)], 1.3, 'Chrome', seg=8)
    m.card(facing(1, w - 26, w - 11, .5, 128, 135.5), 'Shop', SPOT['push']); m.card(facing(1, 18, 50, .5, 142, 165), 'Shop', SPOT['blank']); m.box((-.9, 17.6, 141.6), (.45, 50.4, 165.4), 'Plain', DARK, 0); m.card(facing(-1, 18, 50, -1.0, 142, 165), 'Shop', SPOT['open'])      # it says OPEN to the outside
    m.box((-5, 4, 200), (7, 44, 206), 'Steel', (.3, .3, .3), .8); m.tube([(5, 30, 207), (14, 60, 210), (6, 82, 211)], .8, 'Steel', (.4, .4, .4), 6)
    for z in (18, 104, 190): m.tube([(2.6, .6, z - 5), (2.6, .6, z + 5)], 1.2, 'Steel', (.55, .55, .55), 8)
    m.tube(curve([(3, 60, 198), (6, 62, 188), (5, 60, 180)], 4), .15, 'Plain', DARK, 4)
    with put(m, (5, 60, 172)): m.lathe([[4, 0], [3.6, .6], [2.6, 5], [1.6, 7.6], [.1, 8.4]], 'Chrome', (.9, .7, .4), 16, cap=False)      # the bell
    return m

def panes():
    g, f = Model('Shop_Glass'), Model('Shop_Frost')
    for a, b, c, d in WINS:
        q = (a + b) / 2
        for y0, y1 in ((a + 4, q - 2), (q + 2, b - 4)): g.box((-7.3, y0, c + 4), (-6.7, y1, d - 4), 'Glass', bevel=0); f.card(facing(-1, y0, y1, -7.8, c + 4, d - 4), 'Frost')
    p = Model('Shop_Posters'); a = WINS[0][0]
    for k, y, z, w, h in (('lotto', -330, 120, 52, 66), ('gas', 292, 118, 50, 69), ('card', -146, 104, 40, 30)): p.box((-6.3, y, z), (-6.0, y + w, z + h), 'Plain', (.5, .5, .46), 0); p.card(facing(1, y + .3, y + w - .3, -5.8, z + .3, z + h - .3), 'Shop', SPOT[k])

def inner():
    """The door to the back room, shut. Zero is the hinge; it reaches to +y and is seen from smaller x."""
    m = Model('Shop_Inner'); w = BACK[1] - BACK[0] - 2; m.box((0, 0, .8), (4, w, 206), 'Wood', (.62, .66, .60), .5, along=2)
    for z0, z1 in ((14, 88), (112, 190)): [m.box(p, q, 'Wood', (.52, .55, .50), .4) for p, q in (((-.8, 12, z0), (0, 14, z1)), ((-.8, w - 14, z0), (0, w - 12, z1)), ((-.8, 12, z0), (0, w - 12, z0 + 2)), ((-.8, 12, z1 - 2), (0, w - 12, z1)))]
    m.box((-.9, 4, 3), (0, w - 4, 12), 'Steel', (.5, .5, .48), .2); m.box((-1, w - 11, 90), (0, w - 5, 108), 'Steel', (.6, .6, .55), .4); m.tube([(-1, w - 8, 99), (-5, w - 8, 99)], 1, 'Chrome'); m.ball((-6.6, w - 8, 99), (2, 2.9, 2.9), 'Chrome', seg=14, rings=8)
    for z in (22, 100, 180): m.tube([(-1, .4, z - 5), (-1, .4, z + 5)], 1.1, 'Steel', (.6, .6, .55), 8)
    m.card(facing(-1, 21, 65, -1.1, 142, 163), 'Shop', SPOT['staff']); m.box((-.95, 20.6, 141.6), (-.1, 65.4, 163.4), 'Plain', (.4, .4, .36), .1); return m

# ---------------------------------------------------------------- the machines
def vend(name, head, tint, seed, top, low):
    """A snack machine, lit blue. Zero is the middle of its back, it looks to +y; 88 wide, 66 deep, 184 high."""
    m = Model(name); r = random.Random(seed); G = goods()
    for p, q in (((-44, 0, 4), (44, 5, 184)), ((-44, 0, 4), (-39, 64, 184)), ((22, 0, 4), (44, 62, 184)), ((-44, 0, 162), (44, 62, 184)), ((-44, 0, 4), (44, 62, 38))): m.box(p, q, 'Enamel', tint, 1)
    m.box((-41, 4, 0), (41, 56, 5), 'Plain', DARK, .4); m.box((-39, 5, 38), (22, 5.4, 162), 'Enamel', (.42, .46, .50), 0); m.box((-39, 5, 161.4), (22, 60, 162), 'Enamel', (.4, .42, .46), 0); m.box((21.5, 5, 38), (22, 60, 162), 'Enamel', (.4, .42, .46), 0); m.box((-39, 5, 38), (-38.5, 60, 162), 'Enamel', (.4, .42, .46), 0)
    m.card(side(1, -42, 42, 62.4, 164, 183), 'Shop', SPOT[head]); m.box((-37.6, 57, 42), (-36, 58.6, 160), 'ShopVend', bevel=0); m.box((19.4, 57, 42), (21, 58.6, 160), 'ShopVend', bevel=0); m.box((-36, 55, 159.6), (20, 58, 161.2), 'ShopVend', bevel=0)
    for k in range(5):
        z = 44 + 23 * k; n = 5; m.box((-38, 6, z - 1), (21, 53, z), 'Steel', (.55, .57, .6), .2); m.box((-38, 52.8, z - 3.4), (21, 53.6, z + 1), 'Plain', (.03, .05, .09), .2)
        for i in range(n):
            x = -31.5 + 11.4 * i; m.tube([(x + 3.8 * math.cos(t), 50 - t * 1.05, z + 4.4 + 3.8 * math.sin(t)) for t in np.linspace(0, 30, 44)], .22, 'Chrome', seg=4); m.card(side(1, x - 3, x + 3, 53.8, z - 3, z + .4), 'Shop', (SPOT['prices'][0], SPOT['prices'][1], lin(SPOT['prices'][0], SPOT['prices'][2], .2), SPOT['prices'][3]))
            kind = (low if k < 2 else top); g = G[kind[(i + 2 * k + seed) % len(kind)]]
            if (i, k) == (1, 2) and seed == 1: g = G['pbc']
            for q in range(r.choice((0, 2, 4, 5, 5))):
                with put(m, (x + r.uniform(-.4, .4), 47 - 6.6 * q, z + .3), (r.uniform(-3, 3), 0, 90 + r.uniform(-7, 7))), put(m): m.M = m.M @ Matrix.Diagonal((1, min(1, 9.6 / g.w), 1, 1)); g.make(m)
    m.box((-38.6, 60.4, 40), (21.6, 60.9, 160), 'Glass', bevel=0)
    for p, q in (((-39, 60, 38), (22, 63, 41)), ((-39, 60, 159.4), (22, 63, 162.4)), ((-41, 60, 38), (-38, 63, 162)), ((21, 60, 38), (24, 63, 162))): m.box(p, q, 'Chrome', bevel=.5)
    m.box((26, 61, 112), (41, 62.8, 134), 'Plain', DARK, .4); m.card(side(1, 27, 40, 63, 113, 133), 'Shop', SPOT['keypad']); m.box((28, 62, 137), (39, 62.8, 142), 'ShopGreen', bevel=0); m.box((29, 61, 98), (38, 63, 108), 'Chrome', bevel=.5); m.box((33, 62.8, 100), (34, 63.3, 106), 'Plain', DARK, 0); m.box((28, 61, 74), (39, 63.2, 84), 'Chrome', bevel=.6); m.box((30, 62.9, 76), (37, 63.4, 81), 'Plain', DARK, .1)
    m.box((-32, 61, 12), (16, 63.4, 32), 'Plain', DARK, .8); m.box((-30, 63, 14), (14, 64, 29), 'Plain', (.05, .052, .058), .4); [m.box((26, 61.8, 14 + 2.6 * i), (40, 62.6, 15 + 2.6 * i), 'Plain', DARK, 0) for i in range(7)]; return m
def drinks():
    m = Model('Shop_VendC'); m.box((-46, 0, 4), (46, 60, 184), 'Enamel', (.03, .07, .16), 2, 3); m.box((-43, 4, 0), (43, 54, 5), 'Plain', DARK, .4); m.box((-43, 58, 30), (22, 63, 180), 'Plain', (.02, .05, .12), 1.6); m.box((-41.6, 62, 31.6), (20.6, 63.6, 178.4), 'ShopVend', bevel=.4); m.card(side(1, -39.4, 18.4, 63.9, 34, 176), 'Shop', SPOT['vendd'])
    m.box((24, 58, 30), (44, 62, 180), 'Enamel', (.30, .32, .34), 1)
    for i, k in enumerate(('d1', 'd1', 'd2', 'd3', 'd6', 'd5')): z = 158 - 11 * i; m.box((26, 61, z), (42, 63, z + 8.6), 'Plain', DARK, .5); u = SPOT[k]; m.card(side(1, 27, 41, 63.2, z + .8, z + 7.8), 'Shop', (u[0], u[1], (u[0] + u[2]) / 2, u[3])); m.box((39.6, 63, z + 1.4), (40.6, 63.5, z + 2.4), 'ShopRed' if i in (1, 3) else 'ShopGreen', bevel=0)
    m.box((29, 61, 84), (39, 63.4, 94), 'Chrome', bevel=.5); m.box((33.4, 63.2, 86), (34.4, 63.7, 92), 'Plain', DARK, 0); m.box((-34, 58, 10), (14, 63.6, 28), 'Plain', DARK, .8); m.box((28, 61, 62), (40, 63.4, 72), 'Chrome', bevel=.6); return m

# ---------------------------------------------------------------- the counter
def counter():
    """x 570 to 630, y 172 to the right wall. Customers stand on the side of smaller x."""
    m = Model('Shop_Counter'); x0, x1, y0, y1 = 570, 632, 172, W; G = goods(); r = random.Random(4)
    m.box((x0 + 14, y0 + 2, 9), (x1 - 6, y1, 92), 'Bead', (.24, .33, .36), 0, shift=(0, 0)); m.box((x0 + 18, y0 + 6, 0), (x1 - 10, y1, 9), 'Plain', DARK, .3); m.box((x0, y0 - 3, 92), (x1, y1, 96), 'Formica', (.62, .66, .56), 1.3, along=1); m.box((x0 - .7, y0 - 3.4, 93), (x0 + .3, y1, 95), 'Chrome', bevel=.3); m.box((x0 + 6, y0 + .6, 10), (x0 + 15, y0 + 3, 92), 'Steel', (.5, .5, .5), .4)
    # sweets below the edge, in three neat rows
    for j, z in enumerate((26, 48, 70)):
        d = 13 - 2.5 * j; m.box((x0 + 15 - d, y0 + 4, z), (x0 + 15, y1 - 96, z + 1), 'Steel', (.6, .6, .6), .2); m.box((x0 + 14.4 - d, y0 + 4, z), (x0 + 15.2 - d, y1 - 96, z + 5), 'Plain', TRIM, .2)
        for i in range(9):
            y = y0 + 12 + 14.2 * i; k = (*BAR, 'gum', 'nut', 'pbc')[(i + 3 * j) % 9]
            for q in range(int(d / 2.8)):
                with put(m, (x0 + 13.4 - 2.8 * q, y + r.uniform(-.3, .3), z + 1), (0, 0, 180)): G[k].make(m)
    # the till
    with put(m, (606, 246, 96), (0, 0, 4)):
        m.box((-17, -20, 0), (19, 20, 10), 'Plain', (.05, .052, .055), 1); m.box((18, -17, 2), (19.6, 17, 8.6), 'Plain', (.09, .09, .09), .4); m.add([(-15, -19, 10), (-15, 19, 10), (17, 19, 10), (17, -19, 10), (-15, -19, 26), (-15, 19, 26), (-7, 19, 26), (-7, -19, 26), (17, -19, 13), (17, 19, 13)], [[0, 1, 5, 4], [4, 5, 6, 7], [7, 6, 9, 8], [8, 9, 2, 3], [0, 4, 7, 8, 3], [1, 2, 9, 6, 5]], 'Plain', (.42, .42, .37))
        P = lambda t, y, o=.15: (lin(17, -7, t) + o * .5, y, lin(13, 26, t) + o); m.card([P(.08, 14), P(.08, -14), P(.80, -14), P(.80, 14)], 'Shop', SPOT['till'])
        m.tube([(-11, 0, 26), (-11, 0, 36)], 1.4, 'Plain', DARK); m.box((-14, -13, 34), (-8, 13, 45), 'Plain', (.05, .052, .055), .8); m.box((-14.2, -11.5, 35.6), (-13.8, 11.5, 43.4), 'Plain', (.004, .008, .006), .2); digits(m, '8.53', 0, 36.4, -14.2, 6.2); m.box((-8.2, -11.5, 35.6), (-7.8, 11.5, 43.4), 'Plain', (.004, .008, .006), .2); digits(m, '8.53', 0, 36.4, -7.8, 6.2, 1)      # what Dev owes; it has stood there since Friday
        m.box((-15, 24, 0), (-2, 35, 5), 'Plain', DARK, .8); m.box((-15.3, 25.4, 1), (-14.8, 33.6, 3.8), 'Plain', (.03, .06, .04), .1); m.box((-15.5, 32, 4.1), (-14.9, 32.8, 4.6), 'ShopRed', bevel=0)      # card reader
        m.tube(curve([(10, 20, 4), (20, 30, 1), (26, 34, -20), (24, 34, -90)], 5), .5, 'Plain', DARK, 6)
    # scratch cards in their box
    with put(m, (592, 320, 96), (0, 0, -6)):
        for p, q in (((-12, -26, 0), (12, 26, 1)), ((-12, -26, 0), (-11.6, 26, 26)), ((11.6, -26, 0), (12, 26, 26)), ((-12, -26, 0), (12, -25.6, 26)), ((-12, 25.6, 0), (12, 26, 26)), ((-12, -26, 25.6), (12, 26, 26))): m.box(p, q, 'Glass', bevel=0)
        for i in range(4):
            for j in (0, 1): y = -19 + 12.6 * i; m.card(facing(-1, y - 4.6, y + 4.6, -8 + 9 * j, 2 + 10 * j, 13.6 + 10 * j), 'Shop', SPOT['s%d' % ((i + j) % 4)]); m.tube([(-4 + 9 * j, y - 4.4, 5 + 10 * j), (-4 + 9 * j, y + 4.4, 5 + 10 * j)], 3, 'Plain', (.62, .6, .55), 12)
    # roller grill, still turning
    with put(m, (600, 366, 96)):
        m.box((-22, -28, 0), (24, 28, 7), 'Steel', STEEL, 1); m.box((-22, -29, 0), (24, -27, 16), 'Steel', STEEL, .6); m.box((-22, 27, 0), (24, 29, 16), 'Steel', STEEL, .6)
        for i in range(9): m.tube([(-18 + 4.6 * i, -27, 9 + .45 * i), (-18 + 4.6 * i, 27, 9 + .45 * i)], 1.7, 'Chrome', seg=10)
        for i, y, a in ((1, -14, .5), (1, 3, .4), (3, -8, .55), (4, 10, .35), (6, -12, .3)): x, z = -18 + 4.6 * i + 2.3, 9 + .45 * i + 2.5; P = [(x, y + 7.4 * t, z - .5 * t * t) for t in np.linspace(-1, 1, 9)]; m.tube(P, [.4, 1.0, 1.25, 1.3, 1.3, 1.3, 1.25, 1.0, .4], 'Plain', (a, .32 * a / .5, .3), 9)      # what has been turning since Monday
        m.sheet(lambda u, v: (-22 + 44 * u, lin(-28, 28, v), 17 + 15 * math.sin(math.pi * (.12 + .76 * u)) ** .8), 10, 1, 'Glass'); m.box((-22.6, -20, 1), (-22, 20, 6), 'Plain', DARK, .2); m.box((-23, 16, 2.6), (-22.4, 18, 4.4), 'ShopAmber', bevel=0); m.card(facing(-1, -22, 14, -22.8, 1.2, 5.8), 'Shop', SPOT['grill'])
    # his papers, his supper, money nobody took
    for k, x, y, t, w, h, z in (('ledger', 618, 282, 78, 26, 18, 96.1), ('news', 583, 196, 95, 21, 29, 96.1), ('bill', 584, 276, 60, 13, 6, 96.2), ('bill', 582, 273, 84, 13, 6, 96.35), ('paid', 588, 280, 82, 8, 5.4, 96.6), ('bill', 586, 218, 112, 13, 6, 96.3)):
        with put(m, (x, y, z), (0, 0, t)): m.card([(-w / 2, h / 2, 0), (w / 2, h / 2, 0), (w / 2, -h / 2, 0), (-w / 2, -h / 2, 0)], 'Shop', SPOT[k])
    m.tube([(612, 276, 96.7), (623, 284, 96.7)], .4, 'Plain', (.03, .05, .3), 6)
    for i in range(5): m.at((622 + .1 * i, 186, 96 + 2.6 * i)); m.lathe([[3.4, 0], [4.6, 10], [4.9, 10.2], [4.5, 9.8], [3.3, .4], [.1, .4]], 'Plain', (.72, .70, .62), 16, cap=False)       # five noodle cups, one in the other
    m.at((620, 198, 96)); m.lathe([[3.2, 0], [3.3, 11], [3.0, 11], [2.9, .5], [.1, .5]], 'Plain', (.05, .13, .22), 16, cap=False); [m.tube([(0, 0, 1), (a, b, 17)], .25, 'Plain', (.7, .68, .6), 5) for a, b in ((2, 1), (-2.4, 1))]; m.at()
    m.box((576, 178, 96), (588, 190, 97), 'Plain', DARK, .3); [m.ball((582 + 3.2 * math.cos(i * 2.2), 184 + 3 * math.sin(i * 2.2), 97.4), (.95, .95, .12), 'Steel', (.8, .5, .3) if i % 2 else (.8, .8, .8), 10, 4) for i in range(6)]      # take a penny
    # under the top on his side
    m.box((x1 - 7, y0 + 4, 50), (x1 - 2, y1 - 2, 52), 'Steel', (.5, .5, .5), .2); return m

def receipt():
    """The till has printed all week and nobody has torn it off: down the front of the counter and out over the floor."""
    m = Model('Shop_Receipt'); P = curve([(595, 264, 110), (590, 264.5, 110.5), (580, 265, 103), (572, 265.5, 98), (568.4, 266, 96.6), (566, 266.4, 90), (565.4, 267, 60), (563, 267, 24), (559, 266, 6), (550, 264, 1.0), (532, 258, 2.6), (512, 248, .8), (494, 240, 4.2), (478, 238, .9), (466, 244, 1.6), (462, 256, 5), (470, 266, 7), (483, 264, 3), (490, 254, 6), (482, 246, 7.4), (470, 250, 9)], 5); w = 3.9; V, L_ = [], [0]
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; t = np.subtract(b, a); n = np.array([t[1], -t[0], 0.0]); n = n / (np.linalg.norm(n) or 1) if np.hypot(*t[:2]) > .6 else np.array([0, 1.0, 0]); n = -n if i < 45 and n[1] < 0 or i >= 45 and V and np.dot(n, np.subtract(V[-1], V[-2])) < 0 else n; k = .35 * math.sin(i * .5)
        V += [tuple(np.array(p) - n * w + (0, 0, max(0, k))), tuple(np.array(p) + n * w + (0, 0, max(0, -k)))]; L_.append(L_[-1] + float(np.linalg.norm(t)) / 2)
    F = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(P) - 1)]; u0, v0, u1, v1 = SPOT['receipt']; U = []
    for i in range(len(P) - 1): a = (L_[i] / 30) % 1; b = a + (L_[i + 1] - L_[i]) / 30; b = min(b, 1); U.append([(u0, lin(v0, v1, 1 - a)), (u1, lin(v0, v1, 1 - a)), (u1, lin(v0, v1, 1 - b)), (u0, lin(v0, v1, 1 - b))])
    m.add(V, F, 'Shop', uv=U, smooth=True); m.add([(x + .06, y, z - .06) for x, y, z in V], F, 'Plain', (.62, .62, .58), smooth=True)
    m.box((590, 258, 96), (602, 271, 108), 'Plain', (.05, .052, .055), 1); m.box((589.6, 259.5, 107.6), (597, 269.5, 108.6), 'Plain', DARK, .2); return m

def smokes():
    """The cigarettes behind him."""
    m = Model('Shop_Smokes'); r = random.Random(8); y0, y1, x = 212, 392, PART - 1; ks = list(CIG)
    m.box((x - 16, y0, 116), (x, y0 + 2, 214), 'Enamel', (.10, .11, .12), .3); m.box((x - 16, y1 - 2, 116), (x, y1, 214), 'Enamel', (.10, .11, .12), .3); m.box((x - 1.2, y0, 116), (x, y1, 214), 'Enamel', (.16, .17, .18), 0); m.box((x - 18, y0 - 1, 212), (x, y1 + 1, 232), 'Plain', (.02, .022, .026), .6); m.card(facing(-1, y0 + 4, y1 - 4, x - 18.3, 213.5, 230.5), 'Shop', SPOT['smoke']); m.box((x - 14, y0 + 3, 210.4), (x - 11, y1 - 3, 212), 'ShopCool', bevel=0)
    for j in range(8):
        z = 118 + 11.4 * j; m.box((x - 15, y0 + 1, z - 1), (x - .5, y1 - 1, z - .4), 'Steel', (.4, .4, .4), .1); m.box((x - 15.6, y0 + 1, z - 1.4), (x - 14.8, y1 - 1, z + 1.2), 'Plain', TRIM, .1); k = ks[r.randrange(8)]; n = 0
        for i in range(29):
            if n == 0: k = r.choice(ks); n = r.randint(2, 5)
            n -= 1
            if r.random() < .13: continue
            with put(m, (x - 12.6 + r.choice((0, 0, 3)), y0 + 5.6 + 5.95 * i, z), (0, 0, 180 + r.gauss(0, 1.5))): pack(m, 'Shop', SPOT[k], 5.5, 8.7, 2.3)
    # below: a bench with drawers, cartons, his things
    m.box((x - 38, y0, 86), (x, y1, 90), 'Formica', (.55, .58, .50), .8, along=1); m.box((x - 34, y0 + 2, 8), (x, y1, 86), 'Enamel', (.28, .31, .30), .5); m.box((x - 30, y0 + 4, 0), (x, y1, 8), 'Plain', DARK, .2)
    for i in range(3): [(m.box((x - 35.4, y0 + 5 + 59 * i, z), (x - 34, y0 + 60 + 59 * i, z + h), 'Enamel', (.33, .36, .35), .5), m.tube([(x - 35, y0 + 24 + 59 * i, z + h - 5), (x - 37.4, y0 + 24 + 59 * i, z + h - 5), (x - 37.4, y0 + 41 + 59 * i, z + h - 5), (x - 35, y0 + 41 + 59 * i, z + h - 5)], .5, 'Chrome', seg=6)) for z, h in ((11, 48), (62, 21))]
    with put(m, (x - 22, 236, 90), (0, 0, 172)): m.box((-13, -20, 0), (13, 20, 25), 'Steel', (.10, .10, .11), 1.2); m.box((12.6, -18, 3), (13.4, 8, 22), 'Plain', (.012, .014, .018), .3); m.box((13, 10, 3), (13.6, 18, 22), 'Plain', DARK, .2); digits(m, '0:00', 14, 17.6, 13.6, 2.2, 1)      # microwave
    G = goods()
    for i, (k, y) in enumerate((('noodle', 280), ('noodle', 292), ('t1', 306), ('d5', 318))):
        with put(m, (x - 20 + i % 2 * 4, y, 90.05), (0, 0, 180 + 9 * i)): G[k].make(m)
    m.box((x - 30, 336, 90), (x - 8, 372, 101), 'Carton', bevel=.2)
    # what is stuck to the wall: his hours, the note, the phone
    m.card(facing(-1, 177, 207, PART - .5, 146, 186), 'Shop', SPOT['hours']); m.card(facing(-1, 178, 206, PART - .5, 190, 206), 'Shop', SPOT['relief']); [m.box((PART - .8, y - 2, z), (PART - .4, y + 2, z + 1.6), 'Plain', (.6, .56, .3), 0) for y, z in ((192, 185), (180, 205), (204, 205))]
    m.box((PART - 7, 181, 114), (PART, 201, 138), 'Plain', (.36, .33, .25), 1.4, 3); m.box((PART - 9, 183, 131), (PART - 6, 187, 137), 'Plain', (.30, .27, .2), .7); m.box((PART - 9, 183, 115), (PART - 6, 187, 119), 'Plain', (.30, .27, .2), .7); [m.box((PART - 7.8, 190 + 3.2 * (i % 3), 117 + 3.4 * (i // 3)), (PART - 6.8, 192.4 + 3.2 * (i % 3), 119.4 + 3.4 * (i // 3)), 'Plain', (.6, .58, .5), .3) for i in range(12)]
    m.card(facing(-1, 184, 200, PART - .5, 140, 145.6), 'Shop', SPOT['phone'])
    P = [(PART - 5 - 1.1 * math.cos(i * .85) - 6 * math.sin(math.pi * i / 170), 185 - 3 * i / 170 + 1.1 * math.sin(i * .85), 114 - 70 * i / 170) for i in range(170)]; m.tube(P, .28, 'Plain', (.30, .27, .2), 5)
    with put(m, (PART - 5.5, 182, 44), (188, 6, 30)): m.tube([(0, 0, 0), (2.6, 0, 1), (3.6, 0, 6), (3.6, 0, 14), (2.6, 0, 19), (0, 0, 20)], [2.9, 2.0, 1.5, 1.5, 2.0, 2.9], 'Plain', (.36, .33, .25), 10)      # off the hook; it has stopped making the sound
    m.tube([(PART - 2, 206, 128), (PART - 4, 206, 128), (PART - 4, 206, 126)], .3, 'Chrome', seg=5); return m

def seat():
    """The high chair behind the counter: he has slept on it. A folded blanket, his apron over the back. Zero on the floor, it looks to -x."""
    m = Model('Shop_Stool'); ch = (.60, .60, .60)
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)): m.tube([(a * 21, b * 20, 0), (a * 16, b * 16, 58)], 1.3, 'Chrome', ch, 8)
    m.tube([(a * 19.3, b * 18.6, 20) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1, 'Chrome', ch, 8, closed=True); m.lathe([[17, 57], [20, 58], [20.6, 61], [19, 63.4], [10, 64.4], [.1, 64]], 'Plain', (.12, .12, .13), 28)
    for b in (-1, 1): m.tube(curve([(16, b * 15, 58), (22, b * 16, 72), (25, b * 15, 96)], 4), 1.2, 'Chrome', ch, 8)
    m.sheet(lambda u, v: (23.4 + 1.6 * v - 2.5 * math.cos(math.pi * (u - .5)), lin(-17, 17, u), 78 + 20 * v), 10, 5, 'Plain', (.12, .12, .13), size=(34, 20)); m.sheet(lambda u, v: (26 + 1.6 * v - 2.5 * math.cos(math.pi * (u - .5)), lin(-17, 17, u), 78 + 20 * v), 10, 5, 'Plain', (.10, .10, .11), size=(34, 20))
    for i in range(3): m.sheet(lambda u, v, i=i: (-15 + 30 * u + .6 * math.sin(9 * v + i), lin(-16, 16, v) + .8 * math.sin(7 * u + 2 * i), 64.6 + 1.5 * i + 1.5 * (min(1, 7 * u, 7 * (1 - u)) * min(1, 7 * v, 7 * (1 - v))) ** .4 + .4 * math.sin(6 * u + 5 * v + i)), 14, 14, 'Plain', (.34, .07, .06), size=(30, 32))
    m.sheet(lambda u, v: (28.4 + 1.2 * math.sin(u * 9) * v + (-3.5 if v < .5 else 0) * (1 - 2 * abs(v - .25)) * (v < .5), lin(-13, 12, u) + 1.5 * math.sin(v * 5), 100.4 - (abs(v - .28) * 62 if v > .28 else (.28 - v) * 40) + .5 * math.sin(u * 14)), 14, 18, 'Plain', (.10, .22, .20), size=(26, 60)); return m

def coffee():
    """The coffee bar at the right wall: zero is the middle of its back, it looks to -y. One pot is full, one has burnt dry on its plate."""
    m = Model('Shop_Coffee'); a = 85; r = random.Random(3)
    m.box((-a, -52, 9), (a, -1, 88), 'Bead', (.24, .33, .36), 0, shift=(0, 0)); m.box((-a + 3, -48, 0), (a - 3, -1, 9), 'Plain', DARK, .3); m.box((-a - 2, -55, 88), (a + 2, 0, 92), 'Formica', (.62, .66, .56), 1.2, along=0); m.box((-a, -2, 92), (a, 0, 112), 'Tile', (.9, .9, .84), 0)
    for i in range(3): x = -a + 4 + 55 * i; m.box((x, -53.6, 13), (x + 52, -52, 84), 'Wood', (.62, .66, .60), .5, along=2); m.tube([(x + 44, -53.4, 62), (x + 44, -55.6, 62), (x + 44, -55.6, 72), (x + 44, -53.4, 72)], .5, 'Chrome', seg=6)
    m.box((-60, -3, 178), (60, 0, 210), 'Plain', (.05, .03, .02), .5); m.card(side(-1, -59, 59, -3.4, 179, 209), 'Shop', SPOT['joe'])
    with put(m, (-34, -26, 92)):
        m.box((-22, -19, 0), (22, 20, 5), 'Steel', STEEL, 1); m.box((-22, 8, 5), (22, 20, 44), 'Steel', STEEL, 1); m.box((-22, -17, 36), (22, 20, 48), 'Steel', STEEL, 1.4)
        for e in (-1, 1): m.tube([(e * 11, -6, 5), (e * 11, -6, 5.8)], 8, 'Plain', DARK, 20); m.tube([(e * 11, -5, 30), (e * 11, -5, 36)], [6, 8], 'Plain', DARK, 16); m.box((e * 11 - 1.5, -19.5, 1.6), (e * 11 + 1.5, -18.8, 3.6), 'ShopRed', bevel=0)
        for e in (-1, 1):
            with put(m, (e * 11, -6, 5.9), (0, 0, -90 + 14 * e)):
                m.lathe([[6.4, 0], [7.6, 1.2], [8, 4], [7.4, 8], [5.6, 12], [5, 14]], 'Glass', seg=20, cap=False); m.lathe([[5.1, 13.8], [5.5, 14.2], [5.5, 15.6], [.1, 16.4]], 'Plain', (.30, .09, .02) if e > 0 else DARK, 20, cap=False); m.tube(curve([(5.2, 0, 14.6), (11, 0, 14.8), (12.6, 0, 12.6), (12.2, 0, 7), (11, 0, 4.4), (8, 0, 7.6)], 4), 1.1, 'Plain', DARK, 8)
                m.lathe([[6.3, .4], [7.4, 1.4], [7.75, 4], [7.3, 7.4 if e > 0 else 4.3], [6.9, 7.4 if e > 0 else 4], [.1, 7.4 if e > 0 else .7]], 'Plain', (.02, .008, .004) if e > 0 else (.012, .008, .006), 20, cap=False)
                if e < 0: m.lathe([[7.8, 3.6], [7.5, 8], [6.2, 10.6]], 'Plain', (.05, .025, .012), 20, cap=False)      # the brown skin of what boiled away
    for i, x in enumerate((6, 16, 26)):
        for k in range((9, 6, 3)[i]): m.at((x, -14, 92 + 1.5 * k)); m.lathe([[2.9, 0], [4.0, 10], [4.2, 10.2], [3.9, 9.8], [2.8, .4], [.1, .4]], 'Plain', (.70, .68, .60), 14, cap=False)
    m.at(); m.box((40, -34, 92), (76, -8, 101), 'Plain', (.07, .07, .075), .6)
    for i in range(3): m.box((41.5 + 11.6 * i, -33, 96), (51.6 + 11.6 * i, -9, 100.6), 'Plain', DARK, .2); [m.box((43 + 11.6 * i + .9 * q, -30, 98), (43.6 + 11.6 * i + .9 * q, -12 + r.uniform(-1, 1), 104 + r.uniform(-1, 1)), 'Plain', ((.75, .74, .68), (.60, .24, .20), (.35, .20, .1))[i], .05) for q in range(8)]
    m.sheet(lambda u, v: (-2 + 24 * u, -44 + 17 * v, 92.3 + .5 * math.sin(u * 7) * math.sin(v * 5) + .3), 8, 6, 'Plain', (.30, .36, .36), size=(24, 17)); return m

# ---------------------------------------------------------------- shelves, small things
def shelves():
    G = goods(); P = SPOT['prices']; pick = lambda k: [G[q] for q in k]; edge = TRIM; tint = (.60, .62, .55); LEFT = (.7, .4, .8, .55, .3)      # nothing has come for a week
    for name, seed, zs, sides, mess in (('Shop_ShelfA', 1, (16, 50, 82, 112), (SNACK, CANDY), .35), ('Shop_ShelfB', 2, (16, 44, 70, 94, 117), (TIN, TIN), 0)):
        m = Model(name); r = random.Random(seed)
        for s, k in ((-1, sides[0]), (1, sides[1])):
            bay(m, 260, s, 32, zs, 137, 'Shop', P, tint, edge, r=r)
            for j, z in enumerate(zs):
                room = (*zs, 146)[j + 1] - z; d = 35 if j == 0 else 32 - 3 * (j == len(zs) - 1)
                if name.endswith('B'):        # he has pulled what is left to the front of this one, more than once
                    kinds = [G[('t1', 't5', 't2')[(j + n) % 3]] for n in range(3)] if j % 2 else [G[('t3', 't6')[(j // 2 + n) % 2]] for n in range(3)]
                    for n, g in enumerate(kinds): a = -128 + 86 * n; fill(m, r, a, a + 85, d, z, [g], LEFT[(j + 2 * n + (s > 0)) % 5], s, 60, .3, (2, 5), rows=2)
                else: fill(m, r, -128, 128, d, z, pick(('cookie', 'cereal', 'rice', 'coffee') if j == 0 and s > 0 else k), (.75, .62, .5, .7)[j], s, room, mess, (2, 4))
        for e in (-1, 1): m.box((min(e * 130, e * 132.5), -34, 2), (max(e * 130, e * 132.5), 34, 137), 'Enamel', (.52, .55, .48), .5); m.card(facing(e, -28, 28, e * 132.8, 108, 132), 'Shop', SPOT['aisle'])
    for x, y, z, k, yaw in ((-60, -14, 70, 't1', 80), (38, -20, 94, 't5', 20), (92, -16, 44, 't3', 130), (-20, 20, 70, 't2', 60), (71, 18, 94, 't6', -40)): flat(m, G[k], (x, y, z + .1), yaw)       # tins that fell over when the one beside them was taken
    m = Model('Shop_Wall'); r = random.Random(9); zs = (16, 52, 88, 122, 154); bay(m, 380, 1, 34, zs, 192, 'Shop', P, tint, edge, r=r)
    for j, z in enumerate(zs): fill(m, r, -188, 188, 37 if j == 0 else 34 - 3 * (j == 4), z, pick((AUTO, BOX_, BOX_, (*BOX_, 'big'), ('cookie', 'coffee', 'match', 'rice'))[j]), (.6, .35, .45, .3, .5)[j], 1, 32, .5)
    for e in (-1, 1): m.box((min(e * 190, e * 192), 0, 2), (max(e * 190, e * 192), 38, 192), 'Enamel', (.52, .55, .48), .4)
    # a pyramid of beans at the end of the aisle, perfect
    m = Model('Shop_Pyramid'); r = random.Random(2)
    m.box((-19, -19, 0), (19, 19, 14), 'Carton', bevel=.4)
    for j in range(4):
        n = 4 - j
        for a in range(n):
            for b in range(n):
                if j == 3 or a in (0, n - 1) or b in (0, n - 1): m.at((-3.9 * (n - 1) + 7.8 * a, -3.9 * (n - 1) + 7.8 * b, 14.1 + 11.05 * j)); wrap(m, 3.8, 11, SPOT['t1'], 3.14 + r.uniform(-.05, .05))
    m.at()

def small():
    m = Model('Shop_Dirt'); r = random.Random(4); q = SPOT['steps']; steps(m, 'Shop', q, [(30, 6), (150, 0), (330, 60), (540, 130), (700, 118)], r, 66); steps(m, 'Shop', q, [(60, -10), (170, -60), (230, -190), (212, -300)], r, 64)
    for x, y, s, t in ((90, 4, 66, .05), (200, 22, 62, .15), (330, 58, 66, .25), (460, 100, 58, .35), (548, 176, 46, 1.2)): C, S_ = math.cos(t), math.sin(t); m.card([(x + a * s * C - b * .5 * s * S_, y + a * s * S_ + b * .5 * s * C, .22 + .03 * (s % 5)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], 'Shop', SPOT['grime'])
    m = Model('Shop_Mat'); m.box((14, -56, .1), (128, 56, 1.0), 'Plain', (.05, .055, .06), .3); [m.box((13, y - 1.6, .1), (129, y + 1.6, 1.3), 'Plain', DARK, .3) for y in (-56, 56)]; [m.box((x - 1.6, -57, .1), (x + 1.6, 57, 1.3), 'Plain', DARK, .3) for x in (14, 128)]
    m = Model('Shop_Bucket')      # mop and bucket by the back door
    y = (.45, .30, .02); m.box((-16, -12, 6), (16, 12, 9), 'Plain', y, 1); [m.add([(-16, e * 12, 8), (16, e * 12, 8), (19, e * 14, 34), (-19, e * 14, 34)], [[0, 1, 2, 3]], 'Plain', y) for e in (-1, 1)]; [m.add([(e * 16, -12, 8), (e * 16, 12, 8), (e * 19, 14, 34), (e * 19, -14, 34)], [[0, 1, 2, 3]], 'Plain', y) for e in (-1, 1)]
    m.tube([(-19, -14, 34), (19, -14, 34), (19, 14, 34), (-19, 14, 34)], .9, 'Plain', y, 6, closed=True); m.add([(-18, -13, 24), (18, -13, 24), (18, 13, 24), (-18, 13, 24)], [[0, 1, 2, 3]], 'Plain', (.06, .06, .05)); [m.ball((a * 13, b * 10, 3), (3, 1.4, 3), 'Plain', DARK, 10, 6) for a in (-1, 1) for b in (-1, 1)]
    m.tube([(4, 2, 14), (20, 9, 142)], 1.3, 'Wood', (1.2, 1.1, .9), 8); [m.tube([(4, 2, 28), (4 + 5 * math.cos(t), 2 + 5 * math.sin(t), 22), (4 + 7 * math.cos(t), 2 + 7 * math.sin(t), 12)], .7, 'Plain', (.35, .34, .30), 5) for t in np.linspace(0, 6, 14)]
    m = Model('Shop_Keys'); m.tube([(-2.2 + 2.2 * math.cos(t), 2.2 * math.sin(t), .2) for t in np.linspace(0, 6.283, 15)[:-1]], .16, 'Chrome', seg=5, closed=True); [m.box((0, -.5 + 1.5 * k, .05 + .2 * k), (5.5, .5 + 1.5 * k, .25 + .2 * k), 'Steel', (.8, .65, .35), .05) for k in (-1, 0, 1)]
    m = Model('Shop_Calendar'); m.box((0, -15, 0), (.6, 15, 37), 'Plain', (.6, .6, .55), 0); m.card(facing(-1, -14.7, 14.7, -.3, .3, 36.7), 'Shop', SPOT['calendar'])
    m = Model('Shop_Sill')        # a row of paper cups on the window board where he has watched the road, a torch, a radio
    for i, y_ in enumerate((112, 121, 131, 140)): m.at((6 + i % 2, y_, 70.05)); m.lathe([[2.9, 0], [4.0, 10], [4.2, 10.2], [3.9, 9.8], [2.8, .4], [.1, .4]], 'Plain', (.70, .68, .60), 14, cap=False); m.lathe([[3.1, 2.4], [.1, 2.4]], 'Plain', (.03, .015, .008), 14, cap=False)
    m.at(); m.box((2, 176, 70), (10, 200, 84), 'Plain', (.05, .055, .06), 1.2); [m.box((10, 178 + 1.6 * i, 72), (10.3, 178.8 + 1.6 * i, 82), 'Plain', (.12, .12, .12), 0) for i in range(8)]; m.tube([(6, 198, 84), (3, 214, 122)], .25, 'Chrome', seg=5)
    m = Model('Shop_Bin'); m.lathe([[15, 0], [17, 58], [18, 59], [18, 62], [16.4, 62], [16, 58], [14, 2], [.1, 2]], 'Plain', (.05, .055, .06), 20, cap=False); m.sheet(lambda u, v: ((15 + 3.6 * v + .7 * math.sin(u * 44)) * math.cos(6.2832 * u), (15 + 3.6 * v + .7 * math.sin(u * 44)) * math.sin(6.2832 * u), 48 + 15 * v ** .5 - 9 * max(0, v - .8) * 4), 40, 6, 'Plain', (.03, .03, .035), size=(90, 16))

def notes():
    """PAID, on every door he has taken something from. Yellow slips on tape."""
    m = Model('Shop_Notes')
    for x, y, z, t in ((L - 72.4, -352, 132, 4), (L - 72.4, -268, 118, -7), (L - 72.4, -126, 140, 3)):
        with put(m, (x, y, z), (t, 0, 0)): m.box((0, -6, -4), (.12, 6, 4), 'Plain', (.55, .46, .12), 0); m.card(facing(-1, -6, 6, -.05, -4, 4), 'Shop', SPOT['paid'])
    return m

def build():
    notes(); shell(); forecourt(); door(); panes(); inner(); vend('Shop_VendA', 'vend1', (.05, .07, .10), 1, tuple(CRISP), ('pbc', 'chc', 'nut', 'gum')); vend('Shop_VendB', 'vend2', (.10, .03, .08), 2, tuple(BAR), ('b1', 'chc', 'b4', 'pbc', 'b6')); drinks(); counter(); receipt(); smokes(); seat(); coffee(); shelves(); small(); blown('Shop_Blown', -50, 50, 60, 1, 6, .45)
    G = goods(); kw = dict(glow='ShopCool', mat='Shop', tint=(.13, .15, .17), w=74)
    cooler('Shop_CoolA', [G[k] for k in ('d1', 'd2', 'd3', 'd6')], .5, seed=1, head=SPOT['cold'], **kw); cooler('Shop_CoolB', [G[k] for k in ('d5', 'd4', 'd7')], .4, seed=2, head=SPOT['cold'], **kw); cooler('Shop_CoolC', [G[k] for k in ('milk', 'd7', 'd5')], .45, seed=3, head=SPOT['milk'], **kw)
    cooler('Shop_CoolD', [G[k] for k in ('d1', 'd2', 'd3', 'd6')], .3, seed=5, head=SPOT['cold'], **{**kw, 'glow': None})      # two have gone out
    holes = {(i + k, j) for i, j in LIT + DEAD for k in (0, 1)}; ceiling('Shop_Ceiling', L, W, H, holes, {(5, 4)}, {(4, 4), (9, 7), (10, 7), (12, 3)}, 8, .85); troffer('Shop_LampOn', 'ShopTube', w=2 * X, d=D); troffer('Shop_Lamp', w=2 * X, d=D)
    [place('Shop_LampOn' if (i, j) in LIT else 'Shop_Lamp', ((i + 1) * X, -W + (j + .5) * D, H), id='tubes%d' % (LIT.index((i, j)) + 1) if (i, j) in LIT else None) for i, j in LIT + DEAD]
    for n in ('Shell', 'Forecourt', 'Glass', 'Frost', 'Posters', 'Counter', 'Receipt', 'Notes', 'Smokes', 'Dirt', 'Mat', 'Sill', 'Blown', 'Ceiling'): place('Shop_' + n)
    place('Shop_Door', (-6, DOOR[0] + 3.5, 0), id='front_door'); place('Shop_Inner', (PART + 2, BACK[0] + 1, 0), id='back_door')
    for i, n in enumerate(('VendA', 'VendB', 'VendC')): place('Shop_' + n, (106 + 97 * i, -W + 4, 0), id='machine%d' % (i + 1))
    for i, n in enumerate('ABDCDA'): place('Shop_Cool' + n, (L - 3, -355 + 76 * i, 0), -90)
    place('Shop_ShelfA', (630, -245, 0)); place('Shop_ShelfB', (630, -86, 0)); place('Shop_Wall', (620, -W + 1.5, 0)); place('Shop_Pyramid', (474, -86, 0), 3); place('Shop_Coffee', (418, W - 1, 0)); place('Shop_Stool', (722, 292, 0), 24, id='chair')
    place('Shop_Bucket', (742, 40, 0), 70); place('Shop_Keys', (PART - 4.6, 206, 120), 90, id='keys'); place('Shop_Calendar', (PART - .8, 71, 150)); place('Shop_Bin', (30, 78, 0))

TUBE, BLUE_, COLD = (.74, 1, .74), (.40, .66, 1), (.42, .60, 1)
GAME_LIGHTS = [light([660, 185, 286], 46, 780, TUBE, .4, True, to=[655, 215, 0], cone=58), light([420, 185, 286], 8, 600, TUBE, .3, False, to=[420, 170, 0], cone=60), light([180, 185, 286], 6, 480, TUBE, .3, False, flicker=.5, phase=1, stutter=5),       # the one row that burns; the first one stutters
               light([812, -215, 120], 11, 520, BLUE_, .4), light([203, -300, 118], 22, 620, BLUE_, .6, True),            # coolers, machines
               light([430, 30, 188], 6.5, 460, (.88, 1, .82), .1), light([215, 20, 178], 3.2, 320, (.80, .92, 1), .1), light([646, 262, 142], 1.7, 200, (1, .74, .46), .1),   # the faces; the glow of the till on his
               light([-140, -200, 230], 16, 800, COLD, .5, False, to=[160, -120, 0], cone=44)]
STAGE = {'on': True, 'origin': [0, 650000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [319, -98],
         'spots': [{'at': p} for p in ([316, -210], [234, -20], [414, -149], [265, 60], [222, -110], [345, 20], [160, 40], [180, -190])],
         'shots': [{'from': [25, 300, 150], 'look': [560, -34, 132], 'fov': 68}, {'from': [476, 182, 160], 'look': [700, 252, 150], 'fov': 54}, {'from': [521, 140, 150], 'look': [305, -69, 142], 'fov': 64}, {'from': [480, 230, 150], 'look': [325, -27, 140], 'fov': 60}],
         'trees': {'seed': 22, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1314, 1814, 1314]], 'clear': []}, 'dry': [[-T, -W - T, -20, L + T, W + T, 340], [-764, -424, -20, -236, 424, 440]], 'sound': {'wind': .35}}
EXTRA = [((690, 255), 180, None)]
SHOTS = {'near_till': ((520, 236, 140), (606, 262, 104), 62, .3), 'near_vend': ((170, -230, 140), (150, -345, 104), 66, .3), 'near_hours': ((700, 196, 152), (770, 196, 150), 60, .4), 'near_coffee': ((400, 280, 138), (400, 390, 102), 66, .5), 'near_grill': ((520, 370, 126), (606, 366, 102), 54, .4), 'near_tins': ((520, 10, 130), (610, -70, 80), 64, .5), 'near_aisle': ((470, -166, 140), (860, -166, 100), 66, .5), 'near_stool': ((660, 230, 130), (724, 296, 60), 62, .5),
         'top': ((40, 0, 285), (640, 0, 40), 88, 1.2), 'front': ((560, 20, 150), (0, 0, 130), 72, .8), 'back': ((740, 116, 150), (100, -100, 120), 80, .6)}
run(globals())
