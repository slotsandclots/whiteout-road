"""The town library: stone windows, slate, old oak, and one lamp still on. x 0 (the street doors) to 1100 (the archive), y -420 to 420, z up to 380; centimetres.
python library.py look cam0,near_desk   pictures into <work>/out/library_<picture>.jpg
The lamp burns though its plug lies beside it. The armchairs all face the stacks and still have the shape of whoever sat there. Books lie open, face down, a step
apart, from the desk round behind the shelves. The book of loans ends in one name, and a hole at eye level goes right through one row of shelves."""
from stopkit import *
from library_signs import SPOT, COLOR, COVER, linear
from motel import radiator
from farmhouse import leaf, coat, shade
from pharmacy import steps
from depot import walls_ as depot_walls
kit.SIZE.update({'Slate': 240})
NAME, EVENTS, OUT = 'library', ['p_library_*'], (-14, -434, 1114, 434)
GLOWS = {'BooksTube': ((.86, 1.0, .82), 11.0), 'BooksShade': ((.05, .62, .26), 1.3)}
L, W, H, T = 1100, 420, 380, 14
DARK, WHITE, BRASS, IVORY = (.020, .021, .022), (.72, .74, .70), (.62, .47, .24), (.56, .55, .46)
OAK, OAKD, WALL, CEIL, STONE = (.40, .275, .165), (.27, .18, .105), (.40, .50, .45), (.50, .54, .50), (1.25, 1.35, 1.36)
SAGE, MOSS, TEAL = (.085, .125, .100), (.13, .15, .085), (.060, .105, .120)
DOOR, WIN, ARCH = (-70, 70, 0, 230), [(-350, -150, 90, 300), (150, 350, 90, 300)], (-125, -29, 0, 212)
BX, BAY, NB = 716, 84, 4                 # where the stacks begin, how wide a section is, how many of them
RANGES = [(-285, 1, 2, 3), (-150, 4, 3, 1), (130, 1, 2, 6), (270, 2, 1, 8)]      # middle of a range, the books on its -y and on its +y face, its label
def BP(m, c, k): m.card(c, 'Books', SPOT[k])
def back(m, x, y0, z0, w, h, k): BP(m, [(x, y0, z0), (x, y0 + w, z0), (x, y0 + w, z0 + h), (x, y0, z0 + h)], k)          # read looking to +x
def side(m, s, x, z0, w, h, k, y): a, b = (x - w / 2, x + w / 2) if s < 0 else (x + w / 2, x - w / 2); BP(m, [(a, y, z0), (b, y, z0), (b, y, z0 + h), (a, y, z0 + h)], k)      # s -1: read looking to -y
def lying(m, x, y, z, w, h, k, yaw=0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); BP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)

# ---------------------------------------------------------------- the building
def shell():
    m = Model('Library_Shell'); m.sheet(lambda u, v: (-14 + u * (L + 28), -W + v * 2 * W, 0), 40, 30, 'Slate', size=(L + 28, 2 * W), smooth=False, shift=(0, 0))
    shade(m, 0, lambda x, y, z: (.72 + .5 * math.exp(-((y + 10 * math.sin(x * .01)) / 80) ** 2) * (x < 720)) * (.5 + .5 * min(1, max(0, min(x + 14, L - x, y + W, W - y)) / 50)))
    wall(m, 0, -T, 0, -W - T, W + T, H + 6, [DOOR, *WIN], 'Paint', WALL); wall(m, 0, L, L + T, -W - T, W + T, H + 6, [ARCH], 'Paint', WALL)
    for s in (-1, 1): a, b = (-W - T, -W) if s < 0 else (W, W + T); wall(m, 1, a, b, 0, L, H + 6, [], 'Paint', WALL)
    m.box((-T, -W - T, H), (L + T, W + T, H + 12), 'Plaster', CEIL, 0, shift=(0, 0))
    # beams of oak on stone corbels; between them the plaster is dark with a hundred winters of lamp smoke
    for x in (225, 450, 690, 900):
        m.box((x - 13, -W, H - 30), (x + 13, W, H + 1), 'Pine', OAKD, 1.6, along=1); m.box((x - 16, -W, H - 5), (x + 16, W, H + .5), 'Pine', OAKD, 1, along=1)
        for s in (-1, 1): m.extrude([(s * (W + .5), H - 30), (s * (W - 30), H - 30), (s * (W - 30), H - 40), (s * (W - 22), H - 48), (s * (W - 9), H - 58), (s * (W - 6), H - 76), (s * (W + .5), H - 80)], 0, x - 11, x + 11, 'Concrete', STONE)
    for s in (-1, 1): m.box((0, s * W, H - 16), (L, s * (W - 7), H + .5), 'Pine', OAKD, 2.5, seg=3, along=0)
    for x, s in ((0, 1), (L, -1)): m.box((x, -W, H - 16), (x + s * 7, W, H + .5), 'Pine', OAKD, 2.5, seg=3, along=1)
    # panelling up to 128
    def panel(at, s, axis, lo, hi):
        if hi - lo < 9: return
        def b(u0, u1, z0, z1, d, al, t=OAK, bev=.5): m.box((at, u0, z0) if axis == 0 else (u0, at, z0), (at + s * d, u1, z1) if axis == 0 else (u1, at + s * d, z1), 'Pine', t, bev, seg=1, along=al)
        w = 1 - axis; k = max(1, round((hi - lo) / 66)); b(lo, hi, 0, 124, 1.2, 2, tuple(.86 * c for c in OAK), 0); b(lo, hi, 0, 19, 3.4, w); b(lo, hi, 110, 122, 2.8, w); b(lo, hi, 122, 127, 5.4, w, OAK, 1.2); b(lo, hi, 0, 5, 4.2, w, OAKD, .8)
        for i in range(k + 1): c = lo + (hi - lo) * i / k; b(max(lo, c - 5), min(hi, c + 5), 18, 111, 2.8, 2)
    for x, s, holes in ((0, 1, [DOOR]), (L, -1, [ARCH])):
        p = -W
        for a, b_ in [(h[0] - 14, h[1] + 14) for h in holes] + [(W, W)]: panel(x, s, 0, p, a); p = b_
    for s in (-1, 1): panel(s * W, -s, 1, 0, L)
    # stone round the windows, cut in blocks, with a deep sill (the panelling runs up to it)
    r = random.Random(3)
    for a, b, c, d in WIN:
        for y0, s in ((a, -1), (b, 1)):
            z = 128.
            while z < d + 1: e = min(d + 14, z + r.uniform(24, 34)); wd = 12 if int(z) % 2 else 16; m.box((-T, y0 - s * .5, z + .15), (3.2 + r.uniform(0, .5), y0 + s * wd, e), 'Concrete', tuple(q * r.uniform(.85, 1.1) for q in STONE), .8, along=2); z = e
            m.box((-T, y0 - s * .5, c - 2), (.4, y0 + s * .6, d), 'Concrete', STONE, 0)
        y = a - 16
        while y < b + 15: e = min(b + 16, y + r.uniform(30, 42)); e = b + 16 if b + 16 - e < 14 else e; m.box((-T, y + .15, d - .5), (4, e, d + 18), 'Concrete', tuple(q * r.uniform(.85, 1.1) for q in STONE), .8); y = e
        m.box((-T - 6, a - 6, c - 6), (15, b + 6, c + .3), 'Concrete', STONE, 1.4, seg=3)
    for (a, b, c, d), x, s in ((DOOR, 0, 1), (ARCH, L, -1)):
        for y0, y1 in ((a - 14, a + .4), (b - .4, b + 14)): m.box((x - s * .5, y0, 0), (x + s * 5, y1, d + .4), 'Pine', OAK, 1, along=2)
        m.box((x - s * .5, a - 17, d), (x + s * 6, b + 17, d + 17), 'Pine', OAK, 1.2, along=1); m.box((x, a - 20, d + 16), (x + s * 9, b + 20, d + 20), 'Pine', OAKD, 1.2, along=1)
        for y0, y1 in ((a - .4, a + 1.4), (b - 1.4, b + .4)): m.box((x + s * .4, y0, 0), (x - s * T, y1, d), 'Pine', OAKD, .2, along=2)
        m.box((x, a, d - 1.4), (x - s * T, b, d + .4), 'Pine', OAKD, .2, along=1)
    m.box((-T - 6, DOOR[0], -2), (3, DOOR[1], 1.4), 'Concrete', STONE, .8); m.box((L - 1, ARCH[0], -.6), (L + T, ARCH[1], .8), 'Pine', OAKD, .3)
    m.box((L + T, -190, -1), (L + 120, 40, 260), 'Plain', (.02, .022, .024), 0)      # behind the archive door it is dark
    return m

def windows():
    m = Model('Library_Frames'); g = Model('Library_Glass'); f = Model('Library_Frost'); s = Model('Library_SillSnow'); t = OAKD; r = random.Random(8)
    for k, (a, b, c, d) in enumerate(WIN):
        n = 4; w = (b - a) / n
        for y0, y1, z0, z1, x1 in ((a, a + 6, c, d, -5), (b - 6, b, c, d, -5), (a, b, c, c + 7, -5), (a, b, d - 6, d, -5), ((a + b) / 2 - 4, (a + b) / 2 + 4, c, d, -5), (a, b, c + 138, c + 145, -5), *[(a + w * i - 1.2, a + w * i + 1.2, c, d, -6.4) for i in (1, 3)], (a, b, c + 71, c + 73.4, -6.4)): m.box((-11.5, y0, z0), (x1, y1, z1), 'Pine', t, .5, seg=1, along=1 if y1 - y0 > 30 else 2)
        g.box((-8.8, a, c), (-8.4, b, d), 'Glass', bevel=0)
        for i in range(n):
            y0, y1 = a + w * i + (6 if i == 0 else 1.2 if i != 2 else 4), a + w * (i + 1) - (6 if i == 3 else 1.2 if i != 1 else 4)
            for z0, z1 in ((c + 7, c + 71), (c + 73.4, c + 138), (c + 145, d - 6)): q = [(-8.1, y0, z0), (-8.1, y1, z0), (-8.1, y1, z1), (-8.1, y0, z1)]; f.card(q if r.random() < .5 else [q[1], q[0], q[3], q[2]], 'Frost')
        m.tube(curve([(-4.6, a + 96, c + 141), (-2.4, a + 96, c + 141), (-2.4, a + 96, c + 150)], 3), .6, 'Chrome', BRASS, seg=6)
        s.sheet(lambda u, v, a=a, b=b, k=k: (-24 + 13 * v, a + (b - a) * u, c - .5 + (1 + (5 + 7 * v) * (.6 + .4 * math.sin(3 + k * 2 + u * 7)) * min(1, 14 * u, 14 * (1 - u))) * (v > .02)), 26, 5, 'Snow', size=(b - a, 14))

def doors():
    P4 = [(0, 1, 0, .22), (0, 1, .22, .46)]
    for name, room in (('Library_DoorL', 1), ('Library_DoorR', -1)):
        m = leaf(name, 68.6, 228, tuple(1.1 * c for c in OAK), P4, glass=.46, lock=0, mat='Pine', room=room); s = room
        m.box((s * 2, 57.5, 92), (s * 2.6, 65, 122), 'Steel', BRASS, .2); m.tube(curve([(s * 2.6, 61, 96), (s * 6.4, 61, 98), (s * 7, 61, 107), (s * 6.4, 61, 116), (s * 2.6, 61, 118)], 4), .9, 'Chrome', BRASS, seg=8); m.box((s * 2, 5, 4), (s * 2.5, 63.6, 19), 'Steel', BRASS, .15)
        if s > 0: [m.box((2, 63.8, z), (3.6, 66.8, z + 22), 'Steel', BRASS, .2) for z in (6, 200)]
    m = leaf('Library_ArchiveDoor', 93, 210, OAK, [(0, .5, 0, .44), (.5, 1, 0, .44)], glass=.44, lock=1, mat='Pine', room=-1); BP(m, [(-.9, 12, 158), (-.9, 81, 158), (-.9, 81, 172), (-.9, 12, 172)], 'archive')

def floor_():
    m = Model('Library_Blown'); r = np.random.default_rng(24); ph = r.uniform(0, 6.3, 6)
    def f(u, v):
        a = (v - .5) * 2; x = 3 + (118 + 26 * math.sin(3 * a + ph[0]) + 13 * math.sin(9 * a + ph[1])) * u; y = a * (70 + 26 * min(1, 3 * u)); tread = math.exp(-((y + 12 + 8 * math.sin(x * .05)) / 24) ** 2)
        h = (1 - u) ** 1.8 * (1.4 + 7 * abs(a) ** 2.4 + .9 * math.sin(x * .11 + ph[2]) * math.sin(y * .09)) * (1 - .85 * tread) + .5 * math.sin(x * .31 + y * .2) * math.sin(y * .23 + ph[3]) * (1 - u) ** .5; return (x, y, max(-.6, h + .3 - 1.7 * u ** 2 - 6 * max(0, abs(a) - .86)))
    m.sheet(f, 40, 44, 'Snow', size=(130, 190))
    for _ in range(60): x, y = r.uniform(70, 330), r.normal(-10, 70); q = r.uniform(.4, 1.6); m.ball((x, y, .1), (q * 1.8, q * 1.3, q * .4), 'Snow', seg=7, rings=4)
    m.box((14, -66, .1), (84, 66, 1.0), 'Plain', DARK, .2); [m.box((15 + 4.2 * i, -64, .9), (17.4 + 4.2 * i, 64, 1.7), 'Plain', (.045, .046, .044), .2, seg=1) for i in range(16)]
    d = Model('Library_Dirt')
    for i, (x, y, w, k, q) in enumerate(((120, 0, 200, 'dirtA', 20), (230, -60, 200, 'dirtB', 80), (380, -60, 200, 'dirtA', 140), (560, -80, 200, 'dirtB', 10), (700, -30, 190, 'dirtA', 60), (900, -30, 200, 'dirtB', 200), (430, 200, 150, 'dirtA', 310), (470, -300, 180, 'dirtB', 250), (660, -230, 170, 'dirtA', 100), (900, -218, 100, 'dirtB', 170), (1030, -70, 120, 'dirtA', 0))): lying(d, x, y, .12 + .02 * i, w, w, k, q % 24 - 12 + 180 * (i % 2))
    steps(d, 'Books', SPOT['step'], [(110, -20), (260, -50), (440, 0), (560, -20), (650, -120), (690, -200), (760, -222), (900, -216), (1040, -222)], random.Random(5), gap=74, z=.40, size=(11, 28))      # they go in, they do not come out

# ---------------------------------------------------------------- books
def book(m, i, x, y, z, th, h, d, a=0, spine=True):
    """Stands at x (its left lower edge), its back to +y, and leans to -x by a (radians). Ten faces."""
    s, c = math.sin(a), math.cos(a); Q = lambda u, v, w: (x + u * c - w * s, y + v, z + w * c + u * s); t = linear(COLOR[i]); b = min(.7, .16 * th)
    V = [Q(u, v, w) for w in (0, h) for u, v in ((0, 0), (th, 0), (th, -d), (0, -d))]; F = m.add(V, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'Plain', t)
    for k in (1, 4):
        if k < len(F):
            for l in F[k].loops: l[m.col] = (.46, .44, .35, 1)
    if spine:
        u0, v0, u1, v1 = SPOT['spine%d' % i]; K = [(0, .05), (.25, .05 + b), (.75, .05 + b), (1, .05)]; V = [Q(k * th, v, w) for w in (0, h + .1) for k, v in K]
        m.add(V, [[j, j + 1, j + 5, j + 4] for j in range(3)], 'Books', uv=[[(u0 + (u1 - u0) * K[j][0], v0), (u0 + (u1 - u0) * K[j + 1][0], v0), (u0 + (u1 - u0) * K[j + 1][0], v1), (u0 + (u1 - u0) * K[j][0], v1)] for j in range(3)], smooth=True)
def flatbook(m, i, x, y, z, w, d, th, yaw=0, cover=None, title=False):
    """Lies on its back cover: boards that stand out, a block of pages."""
    old = m.M; m.M = old @ Matrix.Translation((x, y, z)) @ R((0, 0, yaw)).to_4x4(); t = linear(COVER[cover] if cover is not None else COLOR[i]); m.box((-w / 2, -d / 2, 0), (w / 2, d / 2, .3), 'Plain', t, 0); m.box((-w / 2 + .3, -d / 2 + .5, .3), (w / 2 - .5, d / 2 - .5, th - .3), 'Plain', (.46, .44, .35), 0); m.box((-w / 2, -d / 2, th - .3), (w / 2, d / 2, th), 'Plain', t, 0); m.box((-w / 2 - .25, -d / 2, 0), (-w / 2 + .1, d / 2, th), 'Plain', t, 0)
    if cover is not None: a, b = w / 2 - .1, d / 2 - .1; BP(m, [(a, b, th + .06), (a, -b, th + .06), (-a, -b, th + .06), (-a, b, th + .06)][::-1], 'cover%d' % cover)
    if title:      # its back, read lying down
        u0, v0, u1, v1 = SPOT['spine%d' % i]; e = -w / 2 - .3; m.add([(e, -d / 2, 0), (e, d / 2, 0), (e, d / 2, th), (e, -d / 2, th)], [[0, 1, 2, 3]], 'Books', uv=[[(u0, v1), (u0, v0), (u1, v0), (u1, v1)]])
    m.M = old
def row(m, r, x0, x1, y, z, room, full=1.):
    """One shelf of books from x0 to x1: runs of the same height, a few that lean, sometimes a pile, sometimes room at the end."""
    x = x0 + r.uniform(.2, 1.5); end = x0 + (x1 - x0) * full; h = r.uniform(19, room - 4)
    while x < end - 5:
        kind = r.random()
        if kind < .08 and end - x > 30:       # a pile
            w = r.uniform(17, 23); zz = z
            for _ in range(r.randrange(2, 6)): t = r.uniform(1.8, 4); l = w - r.uniform(0, 3); b = r.randrange(48); flatbook(m, b, x + 12, y - 9 + r.uniform(-1.2, .6), zz, 15, l, t, -90 + r.uniform(-4, 4), title=True) if r.random() < .85 else flatbook(m, b, x + 12, y - 9, zz, 15, l, t, 90 + r.uniform(-4, 4)); zz += t
            x += w + 2; continue
        if kind < .30: h = r.uniform(18, room - 3)
        i = r.randrange(48); n = r.randrange(4, 12) if kind > .85 else r.randrange(1, 4)
        for q in range(n):
            th = r.choice((1.6, 2.2, 2.6, 3.0, 3.4, 4.2, 5.2)) * r.uniform(.9, 1.15); hh = min(room - 1.5, h * (1 if n > 3 else r.uniform(.86, 1.08)))
            if x + th > end: break
            book(m, i if n > 3 else r.randrange(48), x, y - r.uniform(0, 1.6) - (2.5 if r.random() < .05 else 0), z, th, hh, r.uniform(12, 17)); x += th + .06; last = hh
        if r.random() < .20 and end - x > 22:      # the ones that lean on them
            a = r.uniform(.10, .30); x += min(h, room - 3) * math.sin(a)
            for q in range(r.randrange(1, 4)):
                th = r.uniform(1.8, 3.6); hh = min(h * r.uniform(.85, 1), (room - 2.5) / math.cos(a) - th)
                if x + th > end - 2: break
                book(m, r.randrange(48), x, y - r.uniform(0, 1), z, th, hh, 14, a); x += th / math.cos(a) + .1
            x += r.uniform(.3, 1.5)

ZS = [10, 43, 75, 107, 139, 171]
def cases():
    """One side of a range: four sections, six shelves, no back. Zero is its first corner on the floor; it runs along +x and looks to +y. Three fillings."""
    for k in (1, 2, 3):
        m = Model('Library_Case%d' % k); r = random.Random(40 + k); D = 25.5; w = NB * BAY; top = 208
        for i in range(NB + 1): x = i * BAY; m.box((x - 1.5, -D, 0), (x + 1.5, 0, top), 'Pine', tuple(c * r.uniform(.8, 1) for c in OAK), .5, seg=1, along=2)
        m.box((-1.5, -D, 0), (w + 1.5, -1.6, 7), 'Pine', OAKD, .3, seg=1, along=0); m.box((-3.5, -D, top), (w + 3.5, 3, top + 4), 'Pine', OAK, .9, along=0); m.box((-2, -D, top - 7), (w + 2, .6, top), 'Pine', OAK, .4, seg=1, along=0)
        for i in range(NB):
            for j, z in enumerate(ZS):
                sag = lambda q: 0; m.box((i * BAY + 1.4, -D + 1, z - 2.4), ((i + 1) * BAY - 1.4, -.6, z), 'Pine', tuple(c * r.uniform(.85, 1.05) for c in OAK), .35, seg=1, along=0)
                room = (ZS[j + 1] - 2.4 if j < 5 else top - 7) - z
                if k == 3 and (i, j) in ((1, 4), (1, 3)): 
                    if j == 3: row(m, r, i * BAY + 1.6, i * BAY + 26, -2, z, room)
                    continue      # the hole; the same section on the other side is empty too (see build)
                if (i, j) == (2, 5) and k != 3: row(m, r, i * BAY + 1.6, (i + 1) * BAY - 1.6, -2, z, room, .5); continue
                row(m, r, i * BAY + 1.6, (i + 1) * BAY - 1.6, -2.0, z, room, r.choice((1, 1, 1, .95, .8, .62)))
    m = Model('Library_End')        # the end of a range, seen from the front: a panelled board with a card holder. Zero: middle, floor; it looks to -x
    m.box((-3.4, -27, 0), (-1.4, 27, 213), 'Pine', OAK, .6, along=2)
    for q in (((-4.6, -27.4, 0), (-3.2, -20, 213)), ((-4.6, 20, 0), (-3.2, 27.4, 213)), ((-4.6, -21, 0), (-3.2, 21, 16)), ((-4.6, -21, 200), (-3.2, 21, 213)), ((-4.6, -21, 104), (-3.2, 21, 112))): m.box(*q, 'Pine', OAK, .5, seg=1, along=2 if q[1][2] - q[0][2] > 60 else 1)
    m.box((-6.4, -29.5, 211.6), (1, 29.5, 216), 'Pine', OAKD, 1, along=1)
    for i in range(10): c = Model('Library_Class%d' % i); c.box((-.6, -12.6, -8), (0, 12.6, 8), 'Steel', BRASS, .3); back(c, -.75, -11.6, -7, 23.2, 14, 'class%d' % i)

def gapped():
    """The other side of the hole: the same shelves with the second section from that side empty at the same height."""
    m = Model('Library_Case4'); r = random.Random(77); D = 25.5; w = NB * BAY; top = 208
    for i in range(NB + 1): x = i * BAY; m.box((x - 1.5, -D, 0), (x + 1.5, 0, top), 'Pine', OAK, .5, seg=1, along=2)
    m.box((-1.5, -D, 0), (w + 1.5, -1.6, 7), 'Pine', OAKD, .3, seg=1, along=0); m.box((-3.5, -D, top), (w + 3.5, 3, top + 4), 'Pine', OAK, .9, along=0); m.box((-2, -D, top - 7), (w + 2, .6, top), 'Pine', OAK, .4, seg=1, along=0)
    for i in range(NB):
        for j, z in enumerate(ZS):
            m.box((i * BAY + 1.4, -D + 1, z - 2.4), ((i + 1) * BAY - 1.4, -.6, z), 'Pine', tuple(c * r.uniform(.85, 1.05) for c in OAK), .35, seg=1, along=0)
            if (i, j) not in ((2, 3), (2, 4)): row(m, r, i * BAY + 1.6, (i + 1) * BAY - 1.6, -2, z, (ZS[j + 1] - 2.4 if j < 5 else top - 7) - z, r.choice((1, 1, .9, .7)))

def openbook():
    """A book laid open on its face: boards like a low roof, the pages bent under it. Zero is the floor; its back runs along y."""
    for k in range(4):
        m = Model('Library_Open%d' % k); c = (0, 1, 3, 5)[k]; t = linear(COVER[c]); w, d, h = (15.5, 11.5, 5.2) if k != 2 else (17, 12.5, 4.2); a0 = .5 * k
        for s in (-1, 1):
            f = lambda u, v, s=s, o=0: (s * (.9 + w * u), -d + 2 * d * v, .35 + h * (1 - u) ** .85 * (1 - .06 * math.sin(3 * v + a0)) + o)
            m.sheet(lambda u, v: f(u, v, o=.0) if s > 0 else f(u, 1 - v, o=.0), 8, 4, 'Plain', t, size=(w, 2 * d)); m.sheet(lambda u, v: f(u, 1 - v, o=-.32) if s > 0 else f(u, v, o=-.32), 8, 4, 'Plain', tuple(.7 * q for q in t), size=(w, 2 * d))
            E = [f(u, 0, o=-.16) for u in np.linspace(0, 1, 6)] + [f(1, 1, o=-.16)] + [f(u, 1, o=-.16) for u in np.linspace(1, 0, 6)]; m.tube(E, .2, 'Plain', t, seg=4)
            m.add([(s * (.8 + (w - .8) * u), y, z) for y in (-d + .5, d - .5) for u, z in ((0, h - .1), (.3, h * .72), (.6, h * .42), (1, .25), (1, .05), (.5, .05), (.08, h - 1.6))], [[0, 1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12, 13], [4, 5, 12, 11], [5, 6, 13, 12]], 'Plain', (.48, .46, .37))
            if s > 0:        # the front board, with its title: read by somebody who looks to -x, from where the line begins
                u0, v0, u1, v1 = SPOT['cover%d' % c]; n = 5; g = lambda q, v: (lambda p: (p[0], p[1], p[2] + .1))(f(q, v)); V = [g(i / n, v) for i in range(n + 1) for v in (0, 1)]; m.add(V, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], 'Books', uv=[[(u0 + (u1 - u0) * i / n, v1), (u0 + (u1 - u0) * (i + 1) / n, v1), (u0 + (u1 - u0) * (i + 1) / n, v0), (u0 + (u1 - u0) * i / n, v0)] for i in range(n)], smooth=True)
        m.tube([(0, -d, h + .15), (0, d, h + .15)], .95, 'Plain', t, seg=8)

def fallen():
    """The other books of the line: two that lie open on their backs, one shut, one somebody stood on. Zero is the floor."""
    for k, (w, d, c) in enumerate(((15.5, 11.5, 6), (14, 10.5, 2))):
        m = Model('Library_Back%d' % k); t = linear(COVER[c]); share = (.38, .62)[k]      # opened nearer the front, or nearer the end
        m.box((-w - .8, -d, 0), (-.7, d, .3), 'Plain', t, 0); m.box((.7, -d, 0), (w + .8, d, .3), 'Plain', t, 0); m.box((-.8, -d, .02), (.8, d, .26), 'Plain', tuple(.7 * q for q in t), 0)
        for s, q in ((-1, share), (1, 1 - share)):
            h = 3.6 * q; f = lambda u, v, s=s, h=h, o=0: (s * (.1 + (w - .5) * u), -d + .5 + (2 * d - 1) * v, .32 + o + h * min(1, u * 7) ** .6 * (1 - .16 * u) + (1.1 * math.sin(math.pi * v) * u ** 3 if s > 0 else 0)); g = lambda u, v, s=s, f=f: f(u if s > 0 else 1 - u, v, o=.05)
            m.sheet(lambda u, v: f(u, v) if s > 0 else f(u, 1 - v), 9, 6, 'Plain', (.50, .48, .39), size=(w, 2 * d)); wrap(m, g, 9, 6, 'text')
            E = [(u, v) for u, v in [(i / 9, 0) for i in range(10)] + [(1, i / 6) for i in range(1, 7)] + [(1 - i / 9, 1) for i in range(1, 10)]]; V = [f(u, v) for u, v in E] + [(f(u, v)[0], f(u, v)[1], .3) for u, v in E]; n = len(E); m.add(V, [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'Plain', (.44, .42, .34))
        for a in ((.4, .7) if k == 0 else (.55,)):      # leaves that stand up from the fold
            m.sheet(lambda u, v: (3 * math.sin(a * 3) * u + 6 * (a - .5) * u * u * 2, -d + .8 + (2 * d - 1.6) * v, 3.4 * max(share, 1 - share) * .7 + (w * .62) * u * (1 - .35 * u) * a), 6, 4, 'Plain', (.50, .48, .39), size=(w, 2 * d), two=True)
    m = Model('Library_Shut'); flatbook(m, 0, 0, 0, .05, 15, 22, 3.4, 0, cover=7); m = Model('Library_ShutB'); flatbook(m, 0, 0, 0, .05, 14, 21, 2.6, 0, cover=4)
    m = Model('Library_Trodden'); t = linear(COVER[1]); w, d = 15.5, 11.5       # face down and flat: the back is broken, a boot has been on it, pages come out
    f = lambda u, v, s, o=0: (s * (.7 + w * u), -d + 2 * d * v, .5 + o + 1.7 * (1 - u) ** .6 * (1 - .5 * math.exp(-((v - .45) / .3) ** 2)) + (1.4 * u ** 4 * (1 - v) if s > 0 else 0))
    for s in (-1, 1): m.sheet(lambda u, v: f(u, v, s) if s > 0 else f(u, 1 - v, s), 8, 6, 'Plain', t, size=(w, 2 * d)); m.sheet(lambda u, v: f(u, 1 - v, s, -.3) if s > 0 else f(u, v, s, -.3), 8, 6, 'Plain', tuple(.7 * q for q in t), size=(w, 2 * d))
    m.box((-w + 1, -d + .7, .05), (w - 1.4, d - .7, .75), 'Plain', (.44, .42, .34), .1); m.tube([(0, -d, 2.1), (.3, -2, 1.3), (0, d, 2.3)], .7, 'Plain', t, seg=7)
    u0, v0, u1, v1 = SPOT['step']; q = lambda a, b: (lambda x, y: (x, y, f(min(1, abs(x) / (w + .7)), (y + d) / (2 * d), 1 if x > 0 else -1)[2] + .16))(1.5 + a * 9 - b * 5, -.5 + b * 21); N_, K = 5, 8; V = [q(i / N_ - .5, j / K - .5) for j in range(K + 1) for i in range(N_ + 1)]
    m.add(V, [[j * (N_ + 1) + i, j * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i][::-1] for j in range(K) for i in range(N_)], 'Books', uv=[[(u0 + (u1 - u0) * (i + p) / N_, v0 + (v1 - v0) * (j + e) / K) for p, e in ((0, 0), (1, 0), (1, 1), (0, 1))][::-1] for j in range(K) for i in range(N_)])
    for x, y, a in ((21, -9, 24), (-15, 15, -40)): m.at((x, y, .12), (0, 0, a)); m.sheet(lambda u, v: (-7 + 14 * u, -10 + 20 * v, .1 + 1.6 * u * u * v), 5, 5, 'Plain', (.48, .46, .37), size=(14, 20), two=True); m.at()

# ---------------------------------------------------------------- the desk
DX, DY0, DY1 = 470, 62, 318
def desk():
    m = Model('Library_Desk'); d, h = 62, 102; x0, x1 = DX, DX + d; r = random.Random(6)
    def b(q0, q1, t=OAK, bev=.5, al=1, seg=1): m.box(q0, q1, 'Pine', t, bev, seg=seg, along=al)
    b((x0 + 6, DY0 + 6, 0), (x0 + 9, DY1 - 6, 9), OAKD, .2); b((x0 + 3, DY0 + 3, 8), (x0 + 5, DY1 - 3, h - 4), tuple(.85 * c for c in OAK), 0, 2)
    n = 4; w = (DY1 - DY0) / n
    for z0, z1, o in ((8, 22, 0), (h - 16, h - 4, 0)): b((x0 + o, DY0 + 1, z0), (x0 + 4, DY1 - 1, z1))
    for i in range(n + 1): y = DY0 + w * i; b((x0 - .4, max(DY0, y - 6), 8), (x0 + 4, min(DY1, y + 6), h - 4), OAK, .6, 2)
    for i in range(n):        # raised fields
        y0, y1 = DY0 + w * i + 9, DY0 + w * (i + 1) - 9; q = 3; V = [(x0 + 2.9, y0, 26), (x0 + 2.9, y1, 26), (x0 + 2.9, y1, h - 20), (x0 + 2.9, y0, h - 20), (x0 + 1, y0 + q, 26 + q), (x0 + 1, y1 - q, 26 + q), (x0 + 1, y1 - q, h - 20 - q), (x0 + 1, y0 + q, h - 20 - q)]; m.add(V, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'Pine', tuple(c * r.uniform(.9, 1.08) for c in OAK), along=2)
    # the two arms that go back from it, and the top with its rounded nose
    for y0, y1, xe in ((DY0, DY0 + 52, 612), (DY1 - 52, DY1, 612)):
        s = 1 if y0 == DY0 else -1; y = DY0 if s > 0 else DY1; b((x0 + 4, y + s * 3, 8), (xe - 3, y + s * 5, h - 4), OAK, 0, 2); b((x0 + 6, y + s * 6, 0), (xe - 8, y + s * 9, 9), OAKD, .2, 0)
        for a, c in ((x0, x0 + 9), (538, 548), (xe - 11, xe)): b((a, y - s * .4, 8), (c, y + s * 4, h - 4), OAK, .6, 2)
        for z0, z1 in ((8, 22), (h - 16, h - 4)): b((x0 + 2, y, z0), (xe - 1, y + s * 4, z1), OAK, .5, 0)
        b((xe - 5, y0 + 1, 0), (xe - 2, y1 - 1, h - 4), OAK, .4, 2); b((x1 - 4, y0 - 4 if s > 0 else y0 - 1, h - 4), (xe + 3, y1 + 1 if s > 0 else y1 + 4, h), OAK, 1.4, 0, 3)
    b((x0 - 5, DY0 - 5, h - 4), (x1, DY1 + 5, h), OAK, 1.5, 1, 3); b((x0 - 2, DY0 - 2, h - 7), (x0 + 6, DY1 + 2, h - 3.6), OAKD, 1.2, 1, 3)
    b((x1 - 6, DY0 + 52, 20), (x1 - 4, DY1 - 52, 23), OAK, .3); m.box((x0 + 14, DY0 + 60, h - .1), (x1 - 6, DY1 - 84, h + .25), 'Plain', (.035, .075, .058), .1)       # green leather let into the top
    # a slot for what is brought back, in brass, with its board
    y = 256; m.box((x0 - 1.4, y - 21, 66), (x0 + 2, y + 21, 78), 'Steel', BRASS, .5); m.box((x0 - 1.7, y - 18, 69), (x0 - .9, y + 18, 75), 'Plain', DARK, .1); m.box((x0 - 1.4, y - 22, 80.4), (x0 + 1, y + 22, 90), 'Pine', OAKD, .3, seg=1); back(m, x0 - 1.6, y - 21, 81, 42, 8.4, 'returns')
    # what lies on it
    o = Model('Library_DeskThings'); z = h + .25
    o.box((x0 + 17, 146, z), (x0 + 49, 190, z + 1.1), 'Plain', (.12, .04, .035), .4); f = lambda u, v: (x0 + 18.5 + 29 * v, 147.5 + 41 * u, z + 1.3 + 1.7 * abs(math.sin(math.pi * 2 * u)) ** .6 * (1 if .02 < u < .98 else 0)); wrap(o, lambda u, v: f(u, v), 20, 4, 'ledger', flip=True); o.box((x0 + 18.4, 147.4, z + 1), (x0 + 47.6, 188.6, z + 1.3), 'Plain', (.46, .44, .35), 0)
    o.tube([(x0 + 26, 184, z + 3.4), (x0 + 38, 176, z + 3.6)], .42, 'Plain', DARK, seg=6)
    o.box((x0 + 5, 222, h + .1), (x0 + 15, 250, h + 1), 'Pine', OAKD, .3); o.at((x0 + 9, 236, h + 1), (0, -14, 0)); o.box((0, -14.5, 0), (.8, 14.5, 20.4), 'Pine', OAKD, .25); back(o, -.12, -14, .4, 28, 19.4, 'quiet'); o.at()
    lying(o, x0 + 36, 205, z + .1, 9, 13, 'due', 12); lying(o, x0 + 33, 209, z + .2, 9, 13, 'due', -9); lying(o, x0 + 13, 132, h + .3, 25, 2.7, 'tape', 4)
    o.at((x0 + 26, 218, z), (0, 0, 20)); o.box((-3.4, -5.5, 0), (3.4, 5.5, 1.8), 'Steel', (.3, .3, .3), .5); o.box((-2.8, -4.9, 1.7), (2.8, 4.9, 2), 'Wool', (.05, .02, .06), .05); o.at((x0 + 40, 222, z), (0, 0, -30)); o.box((-2.6, -2, 0), (2.6, 2, 1), 'Plain', DARK, .2); o.box((-1.6, -1.6, 1), (1.6, 1.6, 6), 'Chrome', seg=1, bevel=.4); o.lathe([[1, 6], [.9, 7], [1.7, 9], [1.8, 12], [1, 13.4], [.1, 13.7]], 'Pine', OAKD, seg=14); o.at()
    for i, (k, w_, t) in enumerate(((2, 15, 3.6), (0, 16, 4.4), (4, 14, 2.8), (6, 13, 3.4))): flatbook(o, 0, x0 + 116 + i % 2, 294, h + sum((3.6, 4.4, 2.8, 3.4)[:i]), w_, 22, t, (4, -9, 14, -3)[i], cover=k)
    o.at((x0 + 48, 92, h)); o.lathe([[3.2, 0], [3.9, .4], [4.1, 8.4], [3.9, 8.7], [3.6, 1], [.1, .9]], 'Plain', (.30, .38, .34), seg=22, cap=False); o.lathe([[3.8, 6.4], [.1, 6.4]], 'Plain', (.03, .018, .010), seg=16, cap=False); o.tube(curve([(0, 3.9, 7), (0, 6.6, 6.6), (0, 6.8, 3.4), (0, 3.9, 2)], 4), .45, 'Plain', (.30, .38, .34), seg=6); o.at()
    o.at((x0 + 24, 84, h)); o.lathe([[4, 0], [4.3, .5], [4.2, 1.2], [3.8, 1.6], [3.4, 3.4], [1.9, 5.2], [.5, 5.7], [.5, 6.6], [.9, 7.2], [.1, 7.8]], 'Chrome', BRASS, seg=22); o.at()        # a bell to ring
    for s in (-1, 1): o.tube([(x0 + 30 + 2.1 * math.cos(q), 200 + s * 3 + 2.5 * math.sin(q), z + 3.4 * 0 + .5) for q in np.linspace(0, 6.283, 15)[:-1]], .16, 'Chrome', BRASS, closed=True, seg=5); o.tube([(x0 + 30, 200 + s * 5.4, z + .6), (x0 + 38, 200 + s * 5, z + .5), (x0 + 42, 200 + s * 4.6, z + .3)], .14, 'Chrome', BRASS, seg=5)
    o.tube([(x0 + 30, 199.6, z + .7), (x0 + 30, 200.4, z + .7)], .15, 'Chrome', BRASS, seg=5)
    # what they lend books with now, and it is dead: a flat screen turned to the stool, a keyboard, a scanner in its stand
    G_ = (.030, .031, .033); o.at((x0 + 34, 287, h), (0, 0, 14)); o.box((-9, -12, 0), (9, 12, 1.2), 'Plain', G_, .5); o.box((-3.4, -2.6, 1), (-1.6, 2.6, 23), 'Plain', G_, .5); o.box((-2.2, -5, 17), (0, 5, 29), 'Plain', G_, .5)
    o.at((x0 + 34, 287, h + 26), (0, 5, 14)); o.box((-.6, -25.5, -15.5), (2.2, 25.5, 15.5), 'Plain', G_, .7); o.box((-2.0, -14, -9), (-.4, 14, 9), 'Plain', tuple(.8 * q for q in G_), .8); o.box((2.1, -24.4, -13.4), (2.32, 24.4, 14.4), 'Glass', bevel=0); o.box((2.05, -24.4, -13.4), (2.25, 24.4, 14.4), 'Plain', (.006, .007, .008), 0); [o.box((-2.2, -9 + 2.2 * i, 4), (-1.9, -8 + 2.2 * i, 7), 'Plain', (.01, .01, .01), 0) for i in range(9)]; o.box((-2.15, 5, -7), (-1.95, 12, -3.4), 'Plain', (.50, .50, .46), 0)
    o.at((x0 + 53, 281, h), (0, 0, 14)); o.box((-6.6, -21, .2), (6.6, 21, 1.7), 'Plain', G_, .5); [o.box((-5.8 + 2.35 * j, -20.2 + 2.72 * i + .4 * j, 1.6), (-3.8 + 2.35 * j, -17.9 + 2.72 * i + .4 * j, 2.3), 'Plain', (.055, .056, .058), .2, seg=1) for j in range(5) for i in range(14)]
    o.at((x0 + 18, 262, h), (0, 0, 200)); o.box((-5, -4, 0), (5, 4, 1.3), 'Plain', G_, .5); o.tube(curve([(-1, 0, 1), (-1.6, 0, 8), (.6, 0, 13)], 3), .8, 'Plain', G_, seg=7); o.at((x0 + 18, 262, h + 14.5), (0, -28, 200)); o.box((-3.4, -3.2, -1.8), (6.4, 3.2, 2.4), 'Plain', (.42, .43, .40), 1.1, seg=3); o.box((6.2, -2.7, -1.2), (6.7, 2.7, 1.8), 'Plain', (.12, .015, .012), .1); o.at((x0 + 18, 262, h + 12), (0, 14, 200)); o.box((-4.4, -1.7, -8), (-1.2, 1.7, 1), 'Plain', (.42, .43, .40), .9, seg=3); o.at()
    for P_ in ([(x0 + 22, 263, h + 4), (x0 + 26, 266, h + .5), (x0 + 22, 274, h + .3), (x0 + 27, 283, h + .4)], [(x0 + 30, 287, h + 14), (x0 + 25, 289, h + 5), (x0 + 24, 299, h + .4), (x0 + 40, 310, h + .4), (x0 + 60, 312, h + .4)], [(x0 + 47, 284, h + .8), (x0 + 43, 285, h + .4), (x0 + 38, 283, h + .9)]): o.tube(curve(P_, 5), .28, 'Plain', DARK, seg=5)
    # a stool behind it, a cardigan left on it
    q = Model('Library_Stool'); [q.tube([(a * 12, c * 12, 62), (a * 17, c * 17, 0)], [1.5, 1.3], 'Pine', OAKD, seg=8) for a in (-1, 1) for c in (-1, 1)]; [q.tube([(a * 15.4, -15.4, 22), (a * 15.4, 15.4, 22)], .9, 'Pine', OAKD, seg=6) for a in (-1, 1)]; [q.tube([(-14.6, a * 14.6, 32), (14.6, a * 14.6, 32)], .9, 'Pine', OAKD, seg=6) for a in (-1, 1)]; q.lathe([[17, 61], [18, 62], [18, 64], [16, 65], [.1, 64.4]], 'Pine', OAK, seg=28)
    q.sheet(lambda u, v: (-19.6 + 39 * u + 1.2 * math.sin(9 * v), (v - .5) * 50 * (.9 + .1 * math.sin(6 * u)) * (1 if abs(v - .5) < .36 else .36 / abs(v - .5)), 66 + .8 * math.sin(7 * u + 5 * v) - max(0, abs(v - .5) - .36) * 170 * (1 + .12 * math.sin(11 * u)) - 2.5 * max(0, abs(2 * u - 1) - .8) * 4), 22, 26, 'Wool', (.10, .15, .17), size=(40, 60), two=True)

def wrap(m, f, nu, nv, key, flip=False):
    """A picture over a bent surface. f(u, v): u to the reader's right, v upward."""
    u0, v0, u1, v1 = SPOT[key]; n = nu + 1; V = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(n)]; U = lambda i, j: (u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv)
    m.add(V, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(nv) for i in range(nu)], 'Books', uv=[[U(i, j), U(i + 1, j), U(i + 1, j + 1), U(i, j + 1)] for j in range(nv) for i in range(nu)], smooth=True)

def lamp_():
    """The lamp of the desk, brass with a green shade. Zero is under its foot, it looks to -x. Its plug lies beside it."""
    g = Model('Library_Lamp'); g.lathe([[10, 0], [10.4, .7], [9, 2.2], [2.4, 3.6], [1.2, 5.4], [1.5, 9], [1, 11], [.9, 33]], 'Chrome', BRASS, seg=28); g.tube(curve([(0, -11.5, 40), (0, -9, 36), (0, 0, 33.4), (0, 9, 36), (0, 11.5, 40)], 4), .7, 'Chrome', BRASS, seg=8)
    n = 16; P = [(9.4 * math.cos(math.pi * i / n) - 1, 38 + 7.6 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
    g.extrude(P, 1, -17, 17, 'BooksShade', smooth=True, closed=False, cuts=1); g.extrude([((p[0] + 1) * .95 - 1, 38 + (p[1] - 38) * .94) for p in P], 1, -16.8, 16.8, 'Plain', WHITE, smooth=True, closed=False)
    for y in (-17, 17): g.add([(p[0], y, p[1]) for p in P], [list(range(n + 1))], 'BooksShade'); g.tube([(p[0], y, p[1]) for p in P], .35, 'Chrome', BRASS, seg=6)
    for x in (P[0][0], P[-1][0]): g.tube([(x, -17, 38), (x, 17, 38)], .35, 'Chrome', BRASS, seg=6)
    g.tube([(-1, -13, 41), (-1, 13, 41)], 1.5, 'BooksTube', seg=10); g.tube([(4, 7, 38), (4.2, 7, 28)], .12, 'Chrome', BRASS, seg=4); g.ball((4.2, 7, 27.4), .7, 'Chrome', BRASS, seg=8, rings=6)
    c = curve([(9, 0, 1), (15, 4, .4), (19, 16, .35), (13, 27, .35), (2, 29, .35), (-9, 25, .5)], 6); g.tube(c, .3, 'Plain', DARK, seg=6); g.tube([(-9, 25, .9), (-11, 24.4, 1.2), (-12.6, 24, 1.2)], [.8, 1.3, 1.1], 'Plain', DARK, seg=8); [g.tube([(-12.6 + q * .3, 24 + q, 1.2), (-14.6 + q * .3, 23.4 + q, 1.2)], .2, 'Chrome', BRASS, seg=4) for q in (-.6, .6)]

def catalogue():
    """Thirty drawers of cards on a stand. It looks to -x; one drawer is drawn right out of its row. Zero: middle, floor."""
    m = Model('Library_Catalogue'); n, k = 6, 5; w, h = 21, 13.6; W2 = n * w / 2; z0 = 46; d = 44; r = random.Random(9); ZT = z0 + k * h
    for y in (-W2, W2):
        for x in (3, d - 3): m.box((x - 2.6, y - 2.6 * (1 if y > 0 else -1) - 2.6, 0), (x + 2.6, y - 2.6 * (1 if y > 0 else -1) + 2.6, z0 - 2), 'Pine', OAKD, .7, along=2)
    for q in (((2, -W2, 12), (d - 2, W2, 14)), ((0, -W2 - .5, z0 - 7), (3, W2 + .5, z0 - 1)), ((1, -W2 - 1.4, z0 - 2), (d, W2 + 1.4, z0)), ((-2, -W2 - 4, ZT + 1), (d + 1, W2 + 4, ZT + 4.4)), ((1, -W2 - 1.4, z0), (d, -W2, ZT + 1)), ((1, W2, z0), (d, W2 + 1.4, ZT + 1)), ((d - 1, -W2, z0), (d, W2, ZT))): m.box(*q, 'Pine', OAK, .6, along=2 if q[1][2] - q[0][2] > 50 else 1)
    for i in range(1, n): m.box((.6, -W2 + i * w - .8, z0), (d - 2, -W2 + i * w + .8, ZT + .5), 'Pine', OAKD, .2, seg=1, along=2)
    for j in range(k + 1): m.box((.7, -W2, z0 + j * h - .7), (d - 2, W2, z0 + j * h + .7), 'Pine', OAKD, .2, seg=1, along=1)
    for i in range(n):
        for j in range(k):
            y, z = -W2 + (i + .5) * w, z0 + (j + .5) * h; o = 27 if (i, j) == (5, 2) else r.choice((0, 0, 0, 0, .7, 2.2)); a = -o + r.uniform(-.1, .1); q = i * k + (k - 1 - j)
            m.box((a, y - w / 2 + 1, z - h / 2 + 1), (a + 1.6, y + w / 2 - 1, z + h / 2 - 1), 'Pine', tuple(c * r.uniform(.88, 1.15) for c in OAK), .4, seg=1, along=1)
            m.box((a - .5, y - 4.6, z - .4), (a + .1, y + 4.6, z + 4.6), 'Steel', BRASS, .15, seg=1); back(m, a - .56, y - 3.9, z + .1, 7.8, 4, 'drawer%d' % q); m.tube(curve([(a, y - 2.6, z - 1.6), (a - 1.8, y - 2, z - 2.8), (a - 1.8, y + 2, z - 2.8), (a, y + 2.6, z - 1.6)], 3), .4, 'Chrome', BRASS, seg=6)
            if o > 9:
                for s in (-1, 1): m.box((a + 1.5, y + s * (w / 2 - 1.2) - .5, z - h / 2 + 1), (1, y + s * (w / 2 - 1.2) + .5, z + 1.5), 'Pine', OAKD, .2, seg=1, along=0)
                m.box((a + 1.5, y - w / 2 + 1.4, z - h / 2 + 1), (1, y + w / 2 - 1.4, z - h / 2 + 1.8), 'Pine', OAKD, 0)
                for t in np.arange(a + 2.6, -.4, .75):
                    if 10 < t - a < 13: continue
                    e = .35 if t - a < 12 else -.35; hh = 7.2 + r.uniform(-.3, .3); m.add([(t, y - 7.4, z - 4.8), (t, y + 7.4, z - 4.8), (t - e * 3, y + 7.4, z - 4.8 + hh), (t - e * 3, y - 7.4, z - 4.8 + hh), (t + .4, y - 7.4, z - 4.8), (t + .4, y + 7.4, z - 4.8), (t + .4 - e * 3, y + 7.4, z - 4.8 + hh), (t + .4 - e * 3, y - 7.4, z - 4.8 + hh)], [[0, 1, 2, 3], [4, 5, 6, 7], [3, 2, 6, 7], [0, 3, 7, 4], [1, 2, 6, 5]], 'Plain', tuple(c * r.uniform(.8, 1.1) for c in (.56, .54, .44)))
                for s in range(1): m.at((a + 12, y, z + 2), (0, -20, 5)); m.box((-.05, -7.2, -5), (.05, 7.2, 5.4), 'Plain', (.56, .54, .44), 0); back(m, -.1, -7.1, -4.9, 14.2, 10.2, 'card'); m.at()      # one card stands up: Tides, the
    for i, (kk, t) in enumerate(((5, 4.2), (3, 3.2), (7, 3.8))): flatbook(m, 0, 22, -38 + i, ZT + 4.4 + sum((4.2, 3.2, 3.8)[:i]), 15, 21, t, (12, -4, 20)[i], cover=kk)
    m.at((22, 34, ZT + 4.4)); m.lathe([[8, 0], [9.6, 1], [11, 6], [11.4, 12], [10.6, 12.4], [10, 11], [.1, 10.4]], 'Plain', (.12, .17, .15), seg=22, cap=False); q = random.Random(4)      # a fern that nobody watered
    for i in range(16): a, l = i * .3927 + q.uniform(-.2, .2), q.uniform(14, 27); m.tube(curve([(0, 0, 11), (l * .4 * math.cos(a), l * .4 * math.sin(a), 20 + q.uniform(-2, 7)), (l * .8 * math.cos(a), l * .8 * math.sin(a), 16 + q.uniform(-4, 3)), (l * math.cos(a), l * math.sin(a), 3 + q.uniform(-1, 6))], 3), [.35, .35, .3, .3, .28, .25, .22, .2, .15, .1], 'Plain', (.11, .085, .04), seg=4)
    m.at()

# ---------------------------------------------------------------- the reading corner
def cushion(m, c, s, mat, tint, dents=(), nu=36, nv=20, p=.36, rot=(0, 0, 0)):
    """A stuffed cushion: middle, half sizes, and hollows (x, y, how wide, how deep) pressed into its top."""
    old = m.M; m.M = old @ Matrix.Translation(c) @ R(rot).to_4x4(); sg = lambda q, e: math.copysign(abs(q) ** e, q)
    def f(u, v):
        a, b = 2 * math.pi * u, math.pi * (v - .5); k = max(0, math.cos(b)) ** p; x, y, z = s[0] * k * sg(math.cos(a), p), s[1] * k * sg(math.sin(a), p), s[2] * sg(math.sin(b), .7)
        puff = 1 + .30 * (1 - (x / s[0]) ** 2) * (1 - (y / s[1]) ** 2); z *= puff
        if z > 0: z -= sum(dp * math.exp(-((x - dx) / wd) ** 2 - ((y - dy) / (wd * .8)) ** 2) for dx, dy, wd, dp in dents) * min(1, z / (s[2] * .6)); z += .35 * math.sin(.35 * x + 2 * math.sin(.2 * y)) * math.sin(.3 * y + 1) * (len(dents) > 0)
        return x, y, z
    m.sheet(f, nu, nv, mat, tint, size=(4 * (s[0] + s[1]), 2 * (s[0] + s[2])), two=False); m.tube([f(i / 40, .5) for i in range(40)], .55, mat, tuple(.7 * q for q in tint), seg=6, closed=True); m.M = old
def armchairs():
    """Club chairs in wool cloth, 84 wide; they look to +x. Somebody has sat in each of them for a long time."""
    for name, t, dy in (('Library_ArmA', SAGE, 0), ('Library_ArmB', TEAL, 5)):
        m = Model(name); dk = tuple(.75 * c for c in t)
        for x in (-32, 32):
            for y in (-32, 32): m.at((x, y, 0)).lathe([[1.8, 0], [2.6, 1], [3.2, 8], [3.4, 12]], 'Pine', OAKD, seg=12); m.at()
        m.box((-36, -38, 11), (36, 38, 27), 'Wool', dk, 2.5, seg=3)
        for s in (-1, 1):       # arms that roll over at the top, dark where the hands lay
            pr = [(s * 28, 24), (s * 28, 48), (s * 28, 54)] + [(s * (36 - 9.4 * math.cos(q)), 55 + 9 * math.sin(q)) for q in np.linspace(.15, math.pi + .5, 11)] + [(s * 41, 46), (s * 41, 12), (s * 30, 12)]; n0 = len(m.bm.faces); m.extrude(pr, 0, -34, 37, 'Wool', t, smooth=True, cuts=8, bend=lambda v: (v[0], v[1], v[2] - (1.6 * math.exp(-((v[0] - 14) / 12) ** 2) if v[2] > 50 else 0))); shade(m, n0, lambda x, y, z: 1 - .45 * math.exp(-((x - 24) / 13) ** 2) * (z > 54)); m.tube([(37, *p) for p in pr], .6, 'Wool', dk, seg=6, closed=True)
        # the back leans, has a roll at the top, and a hollow where the shoulders were
        n0 = len(m.bm.faces); cushion(m, (-30, 0, 56), (9, 36, 40), 'Wool', t, nu=40, nv=24, p=.30, rot=(0, -9, 0)); m.box((-45, -36, 14), (-34, 36, 52), 'Wool', dk, 3, seg=3)
        cushion(m, (-19, dy * .5, 60), (26, 27, 7.5), 'Wool', t, [(3, 0, 13, 6.5), (-13, 0, 9, 3)], rot=(0, 78, 0)); cushion(m, (6, 0, 34.5), (30, 27.5, 8.5), 'Wool', t, [(-6, -9 + dy, 11, 6.5), (-6, 9 + dy, 11, 6.2), (12, -9 + dy, 9, 3.4), (12, 10 + dy, 9, 3.2)])
        bmesh.ops.remove_doubles(m.bm, verts=m.bm.verts[:], dist=.002)      # the ends of the arms belong to the arms, or nobody knows which way they look
    m = Model('Library_Round'); m.lathe([[34, 47], [35, 47.6], [35, 49.4], [34.2, 50], [.1, 50]], 'Pine', OAK, seg=40); m.lathe([[5, 9], [4, 14], [6, 20], [3.4, 30], [4, 42], [14, 47]], 'Pine', OAKD, seg=18)
    for k in range(3): a = k * 2.094; m.tube(curve([(2 * math.cos(a), 2 * math.sin(a), 14), (14 * math.cos(a), 14 * math.sin(a), 11), (27 * math.cos(a), 27 * math.sin(a), 2.4)], 4), [3, 2.9, 2.8, 2.6, 2.5, 2.4, 2.3, 2.3, 2.4], 'Pine', OAKD, seg=8)
    for x, y, t in ((14, 16, (.30, .38, .34)), (-4, -22, (.44, .43, .36)), (-19, 9, (.30, .38, .34))): m.at((x, y, 50)); m.lathe([[3.1, 0], [3.8, .4], [4, 8], [3.8, 8.3], [3.5, 1], [.1, .9]], 'Plain', t, seg=20, cap=False); m.lathe([[3.7, 5.6], [.1, 5.6]], 'Plain', (.025, .016, .010), seg=14, cap=False); m.tube(curve([(3.7, 0, 6.6), (6.3, 0, 6.2), (6.5, 0, 3.2), (3.7, 0, 1.9)], 4), .42, 'Plain', t, seg=6)      # three cups, all with the handle to the stacks
    m.at(); lying(m, 4, -2, 50.15, 21, 27, 'news', 160)
    m = Model('Library_Rug'); n = 0; m.sheet(lambda u, v: ((150 * v) * math.cos(6.2832 * u), (108 * v) * math.sin(6.2832 * u), 1.1 + .25 * math.sin(9 * v + 5 * math.sin(6.28 * u)) * v if v < .97 else .1), 48, 14, 'Wool', (.10, .13, .125), size=(500, 130)); shade(m, 0, lambda x, y, z: .55 if .70 < math.hypot(x / 150, y / 108) < .80 or math.hypot(x / 150, y / 108) > .94 else 1.5 if .80 < math.hypot(x / 150, y / 108) < .87 else 1)

def globe():
    m = Model('Library_Globe'); r = 24; c = 78; wrap(m, lambda u, v: (r * math.cos(math.pi * (v - .5)) * math.cos(-6.2832 * u), r * math.cos(math.pi * (v - .5)) * math.sin(-6.2832 * u), c + r * math.sin(math.pi * (v - .5))), 36, 18, 'map')
    m.tube([(0, 26.4 * math.cos(q), c + 26.4 * math.sin(q)) for q in np.linspace(0, 6.2832, 41)[:-1]], .8, 'Chrome', BRASS, closed=True, seg=6); m.at((0, 0, c - 1.6)); m.lathe([[26.6, 0], [33, 0], [33.4, .6], [33.4, 2.6], [33, 3.2], [26.6, 3.2], [26.6, 0]], 'Pine', OAK, seg=44, cap=False); m.at()
    for k in range(4): a = k * math.pi / 2 + .785; m.at((30 * math.cos(a), 30 * math.sin(a), 0)); m.lathe([[1.6, 0], [2.4, 1], [2, 6], [1.6, 20], [2.4, 26], [2.4, 30], [1.6, 34], [1.9, 58], [2.6, 66], [2.4, c - 1.6]], 'Pine', OAKD, seg=12)
    m.at(); [m.tube([(30 * math.cos(a), 30 * math.sin(a), 28), (-30 * math.cos(a), -30 * math.sin(a), 28)], 1.3, 'Pine', OAKD, seg=8) for a in (.785, 2.356)]; m.lathe([[2, 26], [3.4, 28], [2.6, 32], [1, 50], [1.2, 52]], 'Pine', OAKD, seg=12)

def trolley():
    """Two shelves on wheels for what is brought back. It runs along y; zero is the middle on the floor; the books show their backs to -x."""
    m = Model('Library_Trolley'); r = random.Random(17); t = (.10, .145, .125)
    for s in (-1, 1):
        m.extrude([(-19, 14), (19, 14), (17, 98), (12, 104), (-12, 104), (-17, 98)], 1, s * 43 - 1.2, s * 43 + 1.2, 'Plain', t)
        for x in (-14, 14): m.box((x - 1.6, s * 37 - 2.4, 8), (x + 1.6, s * 37 + 2.4, 14), 'Steel', (.4, .4, .38), .3); m.at((x, s * 37 + 2, 5), (90, 0, 20 * s)); m.lathe([[1.5, -1.5], [5, -1.3], [5, 1.3], [1.5, 1.5]], 'Plain', DARK, seg=18); m.at()
        m.tube(curve([(-9, s * 44.6, 88), (-9, s * 49, 89), (9, s * 49, 89), (9, s * 44.6, 88)], 4), 1.0, 'Chrome', seg=8)
    for z in (26, 64):
        old = m.M; m.M = Matrix.Translation((0, 0, z)) @ R((0, 14, 0)).to_4x4() @ R((0, 0, 90)).to_4x4()       # the shelf tips back, so that nothing falls out
        m.box((-42, -13, -1.4), (42, 14, 0), 'Plain', t, .3, along=0); m.box((-42, -14.4, -1.4), (42, -13, 14), 'Plain', t, .3, along=0); row(m, r, -41, 40, 11, .1, 30, .92 if z < 50 else .55); m.M = old

def walls():
    m = Model('Library_Walls'); y = -W + .2
    def framed_(x, z, w, h, k, tilt=0): m.at((x, y, z), (0, tilt, 0)); [m.box(*q, 'Pine', OAKD, .8, along=2 if q[1][2] - q[0][2] > 20 and q[1][0] - q[0][0] < 9 else 0) for q in (((-w / 2 - 5, 0, -h / 2 - 5), (w / 2 + 5, 3.4, -h / 2)), ((-w / 2 - 5, 0, h / 2), (w / 2 + 5, 3.4, h / 2 + 5)), ((-w / 2 - 5, 0, -h / 2), (-w / 2, 3.4, h / 2)), ((w / 2, 0, -h / 2), (w / 2 + 5, 3.4, h / 2)))]; m.box((-w / 2, 0, -h / 2), (w / 2, 1, h / 2), 'Plain', DARK, 0); BP(m, [(-w / 2, 1.2, -h / 2), (w / 2, 1.2, -h / 2), (w / 2, 1.2, h / 2), (-w / 2, 1.2, h / 2)], k); m.at()
    framed_(330, 218, 60, 76, 'portrait', 1.5); framed_(560, 212, 88, 84, 'town'); framed_(150, 205, 40, 48, 'story')
    c = Model('Library_Clock'); c.at((0, 0, 0), (0, -90, 0)); c.lathe([[27, 0], [28, 1], [28, 5], [26, 8], [23, 8.6], [22.4, 7]], 'Pine', OAK, seg=48); c.at(); u0, v0, u1, v1 = SPOT['clock']; n = 40; r = 22.8; V = [(-7.35, r * math.cos(6.28318 * i / n), r * math.sin(6.28318 * i / n)) for i in range(n)]; c.add([(-6, *p[1:]) for p in V], [list(range(n))], 'Plain', WHITE); c.add(V, [list(range(n))], 'Books', uv=[[((u0 + u1) / 2 + (u1 - u0) / 2 * p[1] / r, (v0 + v1) / 2 + (v1 - v0) / 2 * p[2] / r) for p in V]])
    for q, l, w in ((6 * 30 + 21, 11, .9), (42 * 6, 17, .6)): q = math.radians(q); d = (math.sin(q), math.cos(q)); c.tube([(-7.8, -d[0] * 4, -d[1] * 4), (-7.8, d[0] * l * .7, d[1] * l * .7), (-7.8, d[0] * l, d[1] * l)], [w, w, .2], 'Plain', DARK, seg=6)
    # by the door: hours, calendar; a stand with one umbrella
    f = Model('Library_ByDoor'); f.box((0, 92, 150), (2, 138, 194), 'Pine', OAKD, .5); BP(f, [(2.2, 136, 152), (2.2, 94, 152), (2.2, 94, 192), (2.2, 136, 192)], 'hours'); BP(f, [(.5, -96, 150), (.5, -122, 150), (.5, -122, 188), (.5, -96, 188)], 'calendar'); f.at((30, 112, 0)); f.lathe([[11, 0], [11.6, .6], [11.6, 2], [10.4, 3], [10.8, 48], [11.6, 49], [11, 50], [10, 48], [9.8, 3], [.1, 3]], 'Steel', (.32, .34, .32), seg=26, cap=False)
    f.tube([(-3, 2, 4), (4, -4, 58)], [.6, 3.0], 'Wool', DARK, seg=10); f.tube(curve([(4, -4, 58), (5.4, -5.2, 74), (5.8, -5.6, 80), (8, -7.6, 83), (10, -9.6, 80), (9.6, -9.2, 77)], 4), 1.0, 'Pine', OAKD, seg=8); f.at()

LINE = curve([(452, 20), (560, -28), (640, -100), (684, -196), (760, -224), (900, -214), (1050, -220)], 10)
def build():
    shell(); windows(); doors(); floor_(); cases(); gapped(); openbook(); fallen(); desk(); lamp_(); catalogue(); armchairs(); globe(); trolley(); walls(); depot_walls(); radiator('Library_Radiator'); coat('Library_Coat', 'Wool', (.075, .095, .10), 100, 61, lining=(.10, .11, .11))
    for n in ('Shell', 'Frames', 'Glass', 'Frost', 'SillSnow', 'Blown', 'Dirt', 'Desk', 'DeskThings', 'Walls', 'ByDoor'): place('Library_' + n)
    place('Library_DoorL', (-7, DOOR[0] + 1, 0), 0, 'front_door'); place('Library_DoorR', (-7, DOOR[1] - 1, 0), 180, 'front_door2'); place('Library_ArchiveDoor', (L + 6, ARCH[0] + 1.5, 0), 0, 'archive_door')
    for i, (y, a, b, k) in enumerate(RANGES): place('Library_Case%d' % a, (BX + NB * BAY, y - 25.6, 0), 180); place('Library_Case%d' % b, (BX, y + 25.6, 0)); place('Library_End', (BX, y, 0)); place('Library_Class%d' % k, (BX - 4.8, y, 156))
    for i, x in enumerate((372, 716)): place('Library_Case%d' % (2 - i), (x + NB * BAY, W - 27, 0), 180)      # along the wall behind the desk
    place('Library_Lamp', (504, 112, 102), 0, 'desk_lamp'); place('Library_Stool', (594, 176, 0), 15); place('Library_Catalogue', (650, 212, 0), 0, 'catalogue'); place('Library_Trolley', (690, 40, 0), 14, 'trolley'); place('Library_Clock', (L - .2, -77, 292), 0, 'clock')
    for i, (x, y, a, k) in enumerate(((366, -290, -4, 'A'), (478, -362, 7, 'B'), (470, -222, 3, 'A'), (592, -346, -9, 'B'))): place('Library_Arm' + k, (x, y, 1.2), a, 'armchair%d' % (i + 1))
    place('Library_Rug', (480, -292, 0), 4); place('Library_Round', (566, -268, 1.1), 10); place('Library_Globe', (290, -376, 0), 40, 'globe')
    P_ = np.array(LINE); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]
    WHAT = ('Open1', 'Open3', 'Back0', 'Open0', 'Trodden', 'Shut', 'Open2', 'Back1', 'Open1', 'Open3', 'ShutB', 'Back0', 'Open2'); GAP = (0, 48, 31, 74, 62, 27, 38, 80, 52, 29, 66, 44, 71); r = random.Random(8); q = 0      # dropped, not laid out
    for i, (n, g) in enumerate(zip(WHAT, GAP)):
        q += g
        if q > s[-1] - 8: break
        x, y, x2, y2 = np.interp(q, s, P_[:, 0]), np.interp(q, s, P_[:, 1]), np.interp(q + 6, s, P_[:, 0]), np.interp(q + 6, s, P_[:, 1]); a = math.atan2(y2 - y, x2 - x); e = r.uniform(-13, 13); place('Library_' + n, (x - e * math.sin(a), y + e * math.cos(a), .1), round(math.degrees(a) + 90 + r.uniform(-62, 62), 1), 'open%d' % (i + 1))
    for i, (a, b, *_) in enumerate(WIN): place('Library_Radiator', (5.5, (a + b) / 2, 0))
    for i, (x, y) in enumerate(((338, -180), (338, 180), (580, -180), (580, 180), (960, -20))): place('Depot_Globe', (x, y, H), 0, 'globe_lamp%d' % (i + 1))

GREEN, SOFT, COLD = (.80, 1, .82), (.86, 1, .94), (.42, .60, 1)
GAME_LIGHTS = [light((503, 112, 139), 80, 560, GREEN, .5, True, to=(500, 125, 60), cone=66), light((462, 110, 172), 15, 620, GREEN, .3), light((300, -20, 190), 8, 420, SOFT, .05), light((130, -70, 205), 6.5, 380, SOFT, .05),
               light((-150, -250, 330), 150, 1200, COLD, .6, True, to=(410, -310, 10), cone=34), light((960, -30, 232), 9, 420, SOFT, .1), light((1060, -219, 170), 46, 700, COLD, .3, True, to=(700, -218, 20), cone=46), light((590, 270, 262), 14, 560, GREEN, .05), light((350, 200, 176), 6, 360, SOFT, .05), light((560, -150, 215), 13, 560, SOFT, .05)]
STAGE = {'on': True, 'origin': [0, 690000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [216, -112],
         'spots': [{'at': p} for p in ([178, 46], [150, -224], [268, -190], [96, 2], [82, -100], [156, -50], [56, -178], [88, -302])],
         'shots': [{'from': [34, 336, 162], 'look': [820, -84, 176], 'fov': 68}, {'from': [458, 14, 152], 'look': [742, -214, 66], 'fov': 62}, {'from': [452, 30, 150], 'look': [130, -100, 146], 'fov': 66}, {'from': [262, 150, 154], 'look': [800, -150, 156], 'fov': 62}],
         'trees': {'seed': 71, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1334, 2014, 1334]], 'clear': []}, 'dry': [[-14, -434, -20, 1230, 434, 400]], 'sound': {'wind': .35}}
EXTRA = [((424, -98), 172, None)]
SHOTS = {'near_desk': ((400, 60, 160), (510, 190, 104), 66, .5), 'near_chair': ((640, -180, 150), (470, -300, 40), 66, 1.2), 'near_books': ((560, 10, 110), (690, -190, 6), 66, 1), 'near_hole': ((800, 20, 150), (850, -150, 140), 66, 1), 'near_cat': ((560, 150, 150), (660, 230, 84), 64, .9), 'near_globe': ((370, -250, 150), (290, -376, 80), 60, 1.2),
         'near_door': ((400, 0, 150), (0, 0, 120), 74, 1.2), 'right': ((300, -60, 160), (560, 400, 120), 76, 1), 'aisle': ((720, -220, 150), (1100, -200, 60), 70, 1), 'arch': ((860, -30, 150), (1100, -70, 130), 66, .8), 'left': ((300, 100, 170), (420, -420, 130), 80, 1.2)}
run(globals())
