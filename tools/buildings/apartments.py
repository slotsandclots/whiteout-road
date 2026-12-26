"""The apartment house in Carrow, a place where a run can end: ten storeys of brick, a lobby at the street, a fire escape, a water tank on the roof.
Apartments_Rooms is a model of its own with id `lit_rooms`: warm windows upstairs, to show only once people live there.
python apartments.py look street,door,up,side,back,far [full] [lit]"""
from city import *
NAME = 'apartments'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L = -1000, 1000, 1700; H0, HF, N = 400, 320, 9; H = H0 + HF * N; X = L - T; OUT = (-T, W0, X, W1)
BRICK, STONE, TRIM, PAINT = (1.05, .78, .66), (1.45, 1.36, 1.16), (.20, .25, .22), (.10, .17, .14); SIGHT = 130
ROOMS = {(3, 1), (4, 1), (8, 2), (1, 4), (6, 5)}      # bay, storey
def build():
    m, s, dk, lt, lr = (Model('Apartments_' + k) for k in ('Shell', 'Snow', 'Dark', 'Lit', 'Rooms')); W = W1 - W0; u = lambda y: y - W0; r = random.Random(12); zs = [H0 + HF * i + 80 for i in range(N)]; levels = [H0 + HF * i for i in range(N)]
    bays = [130, 330, 560, 760, 940, 1060, 1240, 1440, 1670, 1870]; D = (u(-80), u(80), 0, 225); lob = [(u(-310), u(-130), 60, 270), (u(130), u(310), 60, 270)]; low_ = [(a, b, 100, 270) for a, b in ((90, 210), (330, 450), (1550, 1670), (1790, 1910))]
    F = Face((-T, W0), 90, W, H, z0=-30, holes=[D, *lob, *low_, *grid(bays, zs, 104, 165)]); sb = [240, 620, 1080, 1460]; A = Face((X, W0), 180, L, H, z0=-30, holes=grid([240, 770, 960, 1460], zs, 100, 160)); B = Face((-T, W1), 0, L, H, z0=-30, holes=grid(sb, zs, 100, 160)); bb = [180, 480, 780, 1220, 1520, 1820]; C = Face((X, W1), 270, W, H, z0=-30, holes=[(950, 1050, 0, 210), *grid(bb, zs, 100, 160)])
    for i, f in enumerate((F, A, B, C)): age(f, m, storeys(f, m, 'Bricks', BRICK if f is F else (.92, .74, .64), levels, 60 + i, up=85), random.Random(i), top=H - 20 if f is F else H + 84)
    # the front: stone foot, bands, corner stones, brick piers between the middle windows
    for a, b in ((0, u(-350)), (u(350), W)): F.on(m); m.box((a, 0, -30), (b, 7, 100), 'Cast', STONE, 0); m.box((a, 0, 100), (b, 11, 112), 'Cast', STONE, 1, 1)
    F.on(m); m.box((0, 0, H0 - 34), (W, 12, H0 - 8), 'Cast', STONE, 1, 1); m.box((-4, 0, H0 - 8), (W + 4, 20, H0 + 4), 'Cast', STONE, 1.5, 1); m.box((0, 0, levels[8] - 6), (W, 9, levels[8] + 14), 'Cast', STONE, 1, 1)
    for i in range(int(H / 44)):
        for a, b in ((0, 52 if i % 2 else 34), (W - (52 if i % 2 else 34), W)): i > 2 and m.box((a, 0, i * 44), (b, 4, i * 44 + 42), 'Cast', shade(STONE, r, .9, 1.05), 0)
    for a in (445, 660, 850, 1150, 1340, 1555): m.box((a - 17, 0, H0 + 4), (a + 17, 6, levels[8] - 6), 'Bricks', tuple(.93 * c for c in BRICK), 0)
    m.at()
    for f in (F, A, B, C):
        for h in f.holes:
            if h[2] < H0 - 50: continue
            q = (bays.index(round((h[0] + h[1]) / 2)), round((h[2] - 80 - H0) / HF)) if f is F else None
            pane(f, m, s, h, r, TRIM, STONE, broken=0 if q in ROOMS else .05, boarded=0 if q in ROOMS else .03)
            if q in ROOMS: F.on(lr); a, b, c, e = h; k = -T + 1.4; lr.add([(a, k, c), (b, k, c), (b, k, e), (a, k, e)], [[0, 1, 2, 3]], 'WarmPane'); [lr.add([(p, k + .8, c), (o, k + .8, c), (o + g, k + .8, e), (p, k + .8, e)], [[0, 1, 2, 3]], 'Wool', (.30, .18, .10)) for p, o, g in ((a, a + 22, 9), (b, b - 24, -9))]; [lr.add([(p, k + 1, c), (p + 4, k + 1, c), (p + 4, k + 1, e), (p, k + 1, e)], [[0, 1, 2, 3]], 'Clap', DARK) for p in ((a + b) / 2 - 2,)]; lr.at()
    for h in low_: pane(F, m, s, h, r, TRIM, STONE, broken=0, boarded=0, blinds=1); F.on(m); [m.box((h[0] + 6 + 15 * i, 2, h[2] - 4), (h[0] + 8.5 + 15 * i, 4.5, h[3] + 6), 'Rust', IRON, 0) for i in range(8)]; [m.box((h[0] - 2, 1.5, z), (h[1] + 2, 5, z + 3), 'Rust', IRON, 0) for z in (h[2] + 14, h[3] - 14)]
    # the lobby: stone all round it, a stone field over the door, brass-framed windows
    F.on(m); a, b = u(-350), u(350)
    for p, q in ((a, lob[0][0]), (lob[0][1], D[0]), (D[1], lob[1][0]), (lob[1][1], b)): m.box((p, 0, -30), (q, 9, 285), 'Cast', STONE, 1.5, 1); m.box((p + 5, 9, 14), (q - 5, 12, 30), 'Cast', STONE, 1, 1)
    for h in lob: m.box((h[0], 0, -30), (h[1], 6, 56), 'Cast', tuple(.85 * c for c in STONE), 1, 1); m.box((h[0] - 3, 0, 56), (h[1] + 3, 13, 60), 'Cast', STONE, 1, 1); shopwindow(F, m, h, 1, metal=(.36, .27, .14), transom=222); behind(F, dk, lt, h, curtain=None)
    F.on(m); m.box((a, 0, 285), (b, 11, 296), 'Cast', STONE, 1.5, 1); m.box((D[0], 0, 230), (D[1], 9, 285), 'Cast', STONE, 1, 1); m.box((a, 0, 296), (b, 8, H0 - 34), 'Cast', tuple(1.08 * c for c in STONE), 1, 1); [m.box((p, 0, 270), (q, 9, 285), 'Cast', STONE, 0) for p, q in ((lob[0][0], lob[0][1]), (lob[1][0], lob[1][1]))]
    doorframe(F, m, D, (.36, .27, .14), casing=5, mat='Rust'); behind(F, dk, lt, D, curtain=None); double(F, 'Apartments_Door', D, PAINT, light=124, panels=1)      # wood up to 124: a notice board of 90 x 60 can hang across the lower half
    # canopy on two chains and two posts, lamps on both sides of the door, a low step
    m.at(); m.box((-T - 170, -135, 252), (-T, 135, 268), 'Rust', PAINT, 1.5, 1); m.box((-T - 174, -139, 262), (-T, 139, 274), 'Rust', (.30, .23, .12), 1, 1); [m.tube([(-T - 150, y, 272), (-T, y, 372)], 1.6, 'Rust', IRON, 6) for y in (-120, 120)]; s.at((-T, 0, 274), (0, 0, 90)); low(s, -136, 136, 2, 170, 0, 20, 5, 30); s.at(); icicles(s, (-T - 173, -134, 261), (-T - 173, 134, 261), 3, longest=34)
    m.box((-T - 60, -110, -30), (-T, 110, -1), 'Cast', STONE, 1.5, 1); m.box((-T - 14, -16, 238), (-T + 1, 16, 252), 'Rust', IRON, 1); m.at((-T - 80, 0, 249)); m.lathe([[14, 3], [14, 0], [9, -6], [.1, -8]], 'BulbWarm', (1, 1, 1), 14); m.at()
    # sides and back
    escape(A, m, s, 700, [H0 + HF * i + 60 for i in range(N)], top=H); C.on(m); m.box((952, -9, 0), (1048, -4, 208), 'Rust', (.2, .22, .22), .6, 1); m.box((930, 0, 214), (1070, 60, 222), 'Cast', STONE, 1, 1); m.at()
    for f, q in ((C, 330), (C, 1670), (B, 850)): f.on(m); m.tube([(q, 8, 0), (q, 8, H)], 6, 'Rust', (.26, .24, .22), 7)
    m.at(); cornice(m, s, W0, W1, H - 20, STONE, out=64, tall=96); roof(m, s, -T, X, W0, W1, H, 85, 'Bricks', (.92, .74, .64), STONE, 3); tank(m, s, 520, 480, H); s.at()
    drifts(s, (-T, W0, X, W1), 60, 190, 17, clear=[(-T - 80, 0, 230)], lee=(0, 1), floor=-6, step=26); [place('Apartments_' + k) for k in ('Shell', 'Snow', 'Dark', 'Lit')]; place('Apartments_Rooms', id='lit_rooms')
def EXTRA():
    if 'lit' not in sys.argv: PLACED[:] = [p for p in PLACED if p['model'] != 'Apartments_Rooms']
GROUND = 0
LAMPS = [{'at': (-T - 80, 0, 226), 'w': 26, 'size': 8}, {'at': (-95, -220, 170), 'w': 16, 'size': 60, 'lit': True}, {'at': (-95, 220, 170), 'w': 16, 'size': 60, 'lit': True}, {'at': (-95, 0, 170), 'w': 10, 'size': 50, 'lit': True}]
SHOTS = {'street': ((-1500, -900, 150), (0, 60, 620), 78, 2.0), 'door': ((-620, -240, 150), (0, 20, 190), 66, 1.4), 'up': ((-420, 520, 140), (0, 60, 1500), 90, 2.2), 'side': ((-1300, -2300, 170), (500, -700, 1300), 80, 2.4), 'back': ((3900, 2300, 200), (900, 0, 1500), 72, 2.6), 'far': ((-5200, -2300, 700), (300, 0, 1500), 52, 2.4)}
def CLEARING(x, y): return True
run(globals())
