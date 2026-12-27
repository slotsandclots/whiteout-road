"""Between two cars of the train: the open ends of two coaches face each other over the coupling. z 0 is the top of the rails, x along the train, the middle of the gap is x 0; centimetres. Car A lies at -x, car B at +x.
python train_platform.py look cam0,near_wheel [small]     python export_stop.py train_platform
The coach of tools/vehicles is shut 18 cm behind its end sill, nobody could stand there. These ends are its open twin: same width, floor, sill, steps (coach x 925 to 1010), colours and roof, only the vestibule has no walls.
Everything of car A has an id a_..., everything of car B b_..., so that one of them can roll away. The coupler and its pin come from the other workshop; they are only a stand-in in the pictures, and so are the bogies (SM_Train_Bogie, at BOGIE)."""
from stopkit import *
kit.PRINTS = PRINTS = tuple(dict.fromkeys((*kit.PRINTS, 'Plat')))
from farmhouse import shade
from train_platform_signs import SPOT
import train_car
kit.GLOW.clear()
GAP, COUPLER = 95, 88              # between the two end sills; height of the coupler over the rails. Change them here, all else follows
NAME, EVENTS = 'train_platform', []
GLOWS = {'PlatLamp': ((1.0, .74, .42), 16.0), 'PlatRed': ((1.0, .035, .02), 5.0), 'PlatPane': ((1.0, .40, .13), .4)}
DECK, DEEP, WIDE, BACK, EAVE = 129, 133, 146, 520, 360           # floor; from the sill to the wall with the door; half the body; how much of the car is built; where the roof begins
A, B = -GAP / 2, GAP / 2; OUT = (-3000, -260, 3000, 260); BOGIE = (A - 298, B + 298)
OTHERS = [{'shape': 'model', 'mesh': '/Game/Vehicles/Train/SM_Train_Bogie', 'at': [x, 0, 0]} for x in BOGIE]
GREEN, STRIPE, CREAM, STEEL, DARK, RUST = (.042, .092, .066), (.62, .58, .46), (.56, .53, .42), (.105, .105, .105), (.022, .022, .024), (.30, .19, .13)
def PP(m, c, k): m.card(c, 'Plat', SPOT[k])
def fore(m, x, y, z, w, h, k): PP(m, [(x, y + w / 2, z - h / 2), (x, y - w / 2, z - h / 2), (x, y - w / 2, z + h / 2), (x, y + w / 2, z + h / 2)], k)       # on a face that looks to +x (read looking to -x)
def arch(w, up, n=22): return [(w * math.cos(a), EAVE + up * max(0, math.sin(a)) ** .8) for a in np.linspace(0, math.pi, n)]
def chain(m, P, r=1.5, t=(.34, .30, .26)):
    """Links along a line of points, every other one turned."""
    P = [Vector(p) for p in P]; D = [0]
    for a, b in zip(P, P[1:]): D.append(D[-1] + (b - a).length)
    n = max(2, int(D[-1] / (r * 2.15))); at = lambda d: Vector([float(np.interp(d, D, [p[k] for p in P])) for k in range(3)])
    for i in range(n):
        c, e = at(D[-1] * (i + .5) / n), at(min(D[-1], D[-1] * (i + .6) / n)); f = (e - c).normalized() if (e - c).length > 1e-6 else (c - at(D[-1] * (i + .4) / n)).normalized(); s = f.cross(Vector((0, 1, 0)) if abs(f.y) < .9 else Vector((1, 0, 0))).normalized(); u = f.cross(s); s = s if i % 2 else u; m.tube([c + f * r * 1.5 * math.cos(a) + s * r * .85 * math.sin(a) for a in np.linspace(0, 6.283, 9)[:-1]], r * .26, 'Steel', t, seg=5, closed=True)
def rivets(m, P, n, r=.9, t=STEEL): q = Vector(n); [m.tube([Vector(p) - q * .1, Vector(p) + q * .55], r, 'Steel', t, seg=6) for p in P]

# ---------------------------------------------------------------- one end. Zero: middle of the end sill's face, on the rails; the car runs off to -x
def body():
    m = Model('Plat_Body'); x1, x0 = -DEEP, -BACK; g = GREEN
    # the end wall: three pieces round the door, its head follows the roof
    top = arch(WIDE - 1, 60); dw, dz = 37, 128 + 200
    for s in (-1, 1): m.extrude([(s * dw, DECK - 6), (s * (WIDE - 1), DECK - 6)] + [p for p in (top if s > 0 else top[::-1]) if s * p[0] > dw] + [(s * dw, EAVE + 58)], 0, x1 - 10, x1, 'Enamel', g)
    m.extrude([(-dw, dz), (dw, dz), (dw, EAVE + 58), (0, EAVE + 60), (-dw, EAVE + 58)], 0, x1 - 10, x1, 'Enamel', g)
    for s in (-1, 1):       # panels on the wall, a rail of paint at the height the coach has it, rivets
        m.box((x1, s * 46, 140), (x1 + 1.4, s * 136, 186), 'Enamel', tuple(1.12 * q for q in g), .7, along=2); m.box((x1, s * 40, 190.4), (x1 + 2.4, s * WIDE, 195), 'Enamel', STRIPE, .8, along=1); m.box((x1, s * 40, 316), (x1 + 2.4, s * WIDE, 320.6), 'Enamel', STRIPE, .8, along=1); rivets(m, [(x1, s * 141, z) for z in range(136, 356, 11)] + [(x1, s * y, 352) for y in range(50, 140, 11)], (1, 0, 0), .8, g)
        for a, b in ((s * 38 - 3.5, s * 38 + 3.5),): m.box((x1 - 11, a, DECK), (x1 + 3, b, dz + 3), 'Enamel', STRIPE, .8, along=2)
        # sides, with the last two windows of the coach: a blanket behind them, light behind that
        W_ = [(-345, -245, 205, 295), (-474, -374, 205, 295)]; wall(m, 1, *sorted((s * (WIDE - 8), s * WIDE)), x0, x1 - 9.6, EAVE + 3, W_, 'Enamel', g, bottom=120)
        for z in (192, 318): m.box((x0, s * WIDE, z - 2.4), (x1, s * (WIDE + 2), z + 2.4), 'Enamel', STRIPE, .8, along=0)
        for a, b, c, d in W_:
            for q0, q1 in (((a - 3, c - 3), (b + 3, c + 1)), ((a - 3, d - 1), (b + 3, d + 3)), ((a - 3, c), (a + 1.6, d)), ((b - 1.6, c), (b + 3, d))): m.box((q0[0], s * (WIDE - 4), q0[1]), (q1[0], s * (WIDE + 1.6), q1[1]), 'Enamel', tuple(.6 * q for q in g), .8, along=0 if q1[0] - q0[0] > 10 else 2)
            m.box((a, s * (WIDE - 7.8), c), (b, s * (WIDE - 7.2), d), 'PlatPane', bevel=0); m.sheet(lambda u, v: (a + (b - a) * u, s * (WIDE - 5.6 + .8 * math.sin(21 * u + 2 * v) * (.3 + v)), d - (d - c) * v * (.93 if s > 0 else 1.0) * (1 - .05 * math.sin(4 * u))), 26, 4, 'Wool', (.30, .12, .075), size=(100, 90))
            P = [(a, s * (WIDE - 2.6), c), (b, s * (WIDE - 2.6), c), (b, s * (WIDE - 2.6), d), (a, s * (WIDE - 2.6), d)]; m.card(P if s < 0 else [P[1], P[0], P[3], P[2]], 'Frost')
    # the roof: a shell that runs out over the deck, ribs across it, a gutter
    o, i = arch(WIDE + 6, 66), arch(WIDE - 1, 60); m.extrude(o + i[::-1], 0, x0, 8, 'Enamel', (.10, .10, .10), smooth=False)
    m.extrude([(p[0] * .995, p[1] - .4) for p in i], 0, x1, 4, 'Enamel', CREAM, smooth=True, closed=False)
    for x in (*range(x0 + 40, 0, 120), 5): m.tube([(x, y * 1.003, z + .6) for y, z in o], 1.4, 'Enamel', (.10, .10, .10), seg=6)
    for s in (-1, 1): m.box((x0, s * (WIDE + 4), EAVE - 3), (8, s * (WIDE + 7.4), EAVE + 1.4), 'Enamel', (.10, .10, .10), .8, along=0)
    m.extrude([(p[0] * .985, p[1] - 1) for p in i] + [(p[0] * .94, p[1] - 11) for p in i[::-1]], 0, 1, 7, 'Enamel', g, smooth=False)        # the bow over the open end
    # below the floor: end sill, beams, the pocket where the coupler goes in
    m.box((-14, -145, 95), (0, 145, 127), 'Steel', STEEL, 1.2, along=1); [m.box((-1, -145, z), (3, 145, z + 4), 'Steel', STEEL, 1, along=1) for z in (95, 123)]; rivets(m, [(0, y, z) for y in (*range(-138, -28, 14), *range(40, 144, 14)) for z in (104, 118)], (1, 0, 0), 1.2)
    for s in (-1, 1): m.box((x0, s * 130, 100), (-12, s * 137, 122), 'Steel', STEEL, .8, along=0); m.box((x0, s * 17, 74), (-12, s * 23, 122), 'Steel', STEEL, .8, along=0); m.box((-16, s * 20, COUPLER - 18), (5, s * 26, COUPLER + 18), 'Steel', STEEL, 1, along=2)
    for z in (COUPLER + 16, COUPLER - 21): m.box((-16, -26, z), (6, 26, z + 4.4), 'Steel', STEEL, 1, along=1)
    m.box((-20, -20, COUPLER - 16), (-18, 20, COUPLER + 16), 'Plain', DARK, 0); m.box((x0, -138, 119), (-12, 138, 124), 'Steel', tuple(.7 * q for q in STEEL), .4)
    m.tube([(x0, 48, 84), (-30, 48, 84), (-8, 52, 82)], 2.6, 'Steel', RUST, seg=9)
    return m

def deck():
    m = Model('Plat_Deck'); x1 = -DEEP; r = random.Random(4); m.box((x1, -140, DECK - 4), (0, 140, DECK - .6), 'Steel', (.20, .195, .185), .8, along=1)
    for i in range(27):       # raised bars of the tread, worn where one walks
        y = -135 + 10.4 * i; k = 1 + .9 * math.exp(-(y / 34) ** 2); [m.box((x1 + 4 + 31.6 * j + (5 if i % 2 else 0), y - 1, DECK - .7), (x1 + 26 + 31.6 * j + (5 if i % 2 else 0), y + 1, DECK + .25), 'Steel', tuple(q * k for q in (.19, .185, .18)), .3, seg=1, along=0) for j in range(4)]
    for y in (-139.4, 139.4): m.box((-46, y - 1.6, DECK - 4), (0, y + 1.6, DECK + 5), 'Steel', STEEL, .5, along=0)
    P = (.36, .33, .25); rl = lambda pts, q=1.9: m.tube(pts, q, 'Enamel', P, seg=9)        # rails painted cream long ago
    for s in (-1, 1):
        m.box((-9.5, s * 137, DECK - 2), (-2.5, s * 144, EAVE + 14), 'Enamel', GREEN, 1.2, seg=2, along=2); m.box((-11, s * 135.6, DECK - 1), (-1, s * 145, DECK + 6), 'Steel', STEEL, .6)
        z = DECK + 96; rl(curve([(-6, s * 138, z), (-6, s * 60, z), (-6, s * 47, z), (-6, s * 42, z - 5), (-6, s * 42, z - 14)], 4)); rl([(-6, s * 42, z - 12), (-6, s * 42, DECK - 1)]); rl([(-6, s * 138, DECK + 12), (-6, s * 42, DECK + 12)], 1.4); rl([(-6, s * 138, DECK + 54), (-6, s * 42, DECK + 54)], 1.4); [rl([(-6, s * y, DECK + 12), (-6, s * y, z)], 1.0) for y in (58, 74, 90, 106, 122)]; m.at((-6, s * 42, DECK - .6)); m.lathe([[4.4, 0], [4.4, 1.2], [2.6, 2]], 'Steel', STEEL, seg=14); m.at()
        rl([(-6, s * 140, z), (-44, s * 140, z)]); rl(curve([(-44, s * 140, z), (-48, s * 140, z - 3), (-48, s * 140, z - 12), (-48, s * 140, DECK)], 4)); rl([(-6, s * 140, DECK + 48), (-48, s * 140, DECK + 48)], 1.3)
        # side steps at the place where the coach has them: three treads between two cheeks
        a, b = x1 + 1, -50
        for k in range(3): zz = 110 - 28 * k; y = WIDE - 5 + 11 * k; m.box((a, s * (y - 13), zz - 2), (b, s * (y + 13), zz + 2), 'Steel', (.17, .165, .16), .8, along=0); [m.box((a + 4, s * (y - 9 + 6 * j), zz + 1.8), (b - 4, s * (y - 7.4 + 6 * j), zz + 2.7), 'Steel', (.30, .29, .28), .2, seg=1, along=0) for j in range(4)]; k == 0 and [m.box((a, s * (WIDE - 6.4), zz), (b, s * (WIDE - 5.4), DECK - 1), 'Steel', STEEL, .2)]
        for x in (a - .5, b - 1.2): m.extrude([(s * 126, 124), (s * 144, 124), (s * 156, 100), (s * 180, 60), (s * 180, 48), (s * 156, 48), (s * 126, 104)], 0, x, x + 1.6, 'Steel', STEEL)
        for x in (x1 + 3, -48): # grab irons at both sides of the steps
            y = s * (WIDE + 6 if x < -100 else 146.4); m.tube(curve([(x, s * 140, 146), (x, y, 148), (x, y, 160), (x, y, 246), (x, y, 256), (x, s * 140, 259)], 3), 1.5, 'Enamel', P, seg=9)
    PP(m, [(-11, -142.2, 188), (-43, -142.2, 188), (-43, -142.2, 195), (-11, -142.2, 195)], 'step'); m.box((-43.4, -142, 187.6), (-10.6, -141.4, 195.4), 'Steel', STEEL, .1)
    PP(m, [(-43, 142.2, 188), (-11, 142.2, 188), (-11, 142.2, 195), (-43, 142.2, 195)], 'step'); m.box((-43.4, 141.4, 187.6), (-10.6, 142, 195.4), 'Steel', STEEL, .1)
    fore(m, x1 + 1.7, -88, 288, 42, 18, 'moving'); return m

def fittings():
    d = Model('Plat_Door'); w = 70.6; h = 196; g = tuple(.92 * q for q in GREEN)          # zero: the hinge at the floor; it runs to +y, its face looks to +x
    for y0, y1, z0, z1 in ((0, 11, 0, h), (w - 11, w, 0, h), (11, w - 11, 0, 96), (11, w - 11, 160, h)): d.box((-4, y0, z0), (0, y1, z1), 'Enamel', g, .6, along=2)
    d.box((-.4, 9, 12), (.9, w - 9, 86), 'Enamel', tuple(1.15 * q for q in g), .8, along=2); d.box((-3.4, 11, 96), (-3.0, w - 11, 160), 'PlatPane', bevel=0); d.card([(-1.6, w - 11, 96), (-1.6, 11, 96), (-1.6, 11, 160), (-1.6, w - 11, 160)], 'Frost'); d.sheet(lambda u, v: (-2.6 + .5 * math.sin(19 * u), 11 + (w - 22) * u, 160 - (30 + 9 * u) * v), 16, 3, 'Wool', (.10, .14, .20), size=(50, 40))
    for a, b, c, e in ((9.6, 12.4, 95, 161), (w - 12.4, w - 9.6, 95, 161), (9.6, w - 9.6, 94.6, 97.4), (9.6, w - 9.6, 158.6, 161.4)): d.box((-1, a, c), (.8, b, e), 'Enamel', tuple(.6 * q for q in g), .5)
    d.box((0, w - 9.4, 82), (1.2, w - 2.6, 104), 'Steel', (.5, .5, .47), .4); d.tube(curve([(1, w - 6, 98), (5, w - 6, 98), (5.6, w - 9, 97.6), (5.2, w - 18, 97)], 4), 1.0, 'Chrome', (.74, .55, .30), seg=8); [d.tube([(.4, -.4, z), (.4, -.4, z + 10)], 1.1, 'Steel', (.4, .4, .38), seg=8) for z in (20, 92, 164)]
    # the plate one walks over, lifted and hooked back; zero: its hinge on the sill, in the middle
    p = Model('Plat_Bridge'); p.box((-1.4, -34, 1), (0, 34, 50), 'Steel', (.21, .205, .195), .5, along=1); [p.box((0, -30 + 10 * i, 5), (.7, -28 + 10 * i, 46), 'Steel', (.32, .31, .29), .2, seg=1, along=2) for i in range(7)]; p.tube([(-.6, -33, 0), (-.6, 33, 0)], 1.4, 'Steel', STEEL, seg=8); [p.box((-2, y - 4, -3), (1.4, y + 4, 3), 'Steel', STEEL, .5) for y in (-24, 24)]; p.tube([(-.6, -8, 46), (3, -8, 46), (3, 8, 46), (-.6, 8, 46)], .8, 'Steel', (.4, .4, .38), seg=7)
    for n, k in (('Plat_ChainShut', 1), ('Plat_ChainOpen', 0)):          # across the way through; or let go, hanging from its post. Zero: the post at y -42, at the top rail
        c = Model(n); c.tube([(0, 0, 1), (3, 0, 0), (3, 1, -3), (0, 1, -3)], .6, 'Steel', (.4, .4, .38), seg=6); chain(c, [(2, 1 + 82 * t, -3 - 4 * 13 * t * (1 - t)) for t in np.linspace(0, 1, 24)] if k else [(2.5, 1 + 1.5 * math.sin(5 * t), -3 - 62 * t) for t in np.linspace(0, 1, 16)], 1.7)
    s = Model('Plat_SafetyChain'); chain(s, curve([(1, -2, 104), (9, -1, 82), (13, 4, 62), (10, 10, 44), (6, 11, 38)], 6), 2.6, (.24, .17, .12)); s.tube(curve([(6, 11, 39), (6, 11, 34), (9, 12, 30), (11, 12, 34)], 4), 1.2, 'Steel', (.24, .17, .12), seg=7); s.box((-1, -5, 101), (3, 3, 109), 'Steel', STEEL, .6)
    b = Model('Plat_BrakeWheel'); b.tube([(22 * math.cos(a), 22 * math.sin(a), 0) for a in np.linspace(0, 6.283, 33)[:-1]], 1.7, 'Steel', (.16, .15, .145), seg=9, closed=True); [b.tube(curve([(3 * math.cos(a), 3 * math.sin(a), -3), (12 * math.cos(a + .12), 12 * math.sin(a + .12), -3.4), (21.4 * math.cos(a + .1), 21.4 * math.sin(a + .1), 0)], 4), [1.4] * 4 + [1.2] * 5, 'Steel', (.16, .15, .145), seg=7) for a in np.linspace(0, 6.283, 6)[:-1]]; b.lathe([[4, -6], [4.6, -5], [4.6, -1.4], [2, 0], [.1, .4]], 'Steel', (.2, .19, .18), seg=16)       # zero: its hub; it turns about z
    f = Model('Plat_BrakeStaff'); f.tube([(0, 0, 70), (0, 0, 236)], 1.8, 'Steel', (.2, .19, .18), seg=10); f.at((0, 0, DECK)); f.lathe([[9, 0], [9, 1], [5, 1.6], [5, 5], [3, 6]], 'Steel', STEEL, seg=20); [f.tube([(6.4 * math.cos(a), 6.4 * math.sin(a), 3.4), (8 * math.cos(a + .16), 8 * math.sin(a + .16), 3.4)], .9, 'Steel', (.3, .29, .27), seg=5) for a in np.linspace(0, 6.283, 19)[:-1]]; f.at(); f.box((8, -1.6, DECK + 1), (18, 1.4, DECK + 4), 'Steel', (.3, .29, .27), .5); f.box((-3, -4, DECK + 60), (12, 4, DECK + 63), 'Steel', STEEL, .5); chain(f, [(0, 2, 72), (-20, 4, 68), (-46, 6, 74)], 1.6, (.24, .17, .12)); f.box((-2.6, -13, DECK + 65), (-2, 13, DECK + 73), 'Steel', STEEL, .1); PP(f, [(-2.8, -12.6, DECK + 65.5), (-2.8, 12.6, DECK + 65.5), (-2.8, 12.6, DECK + 72.5), (-2.8, -12.6, DECK + 72.5)], 'brake')
    # the lamp: a railway shade on a hook; zero is the hook, it swings about it
    l = Model('Plat_Lamp'); D = 38; l.tube(curve([(0, 0, 2), (1.4, 0, 0), (0, 0, -1.6), (0, 0, -4)], 4), .5, 'Steel', (.4, .4, .38), seg=6); chain(l, [(0, 0, -3), (0, 0, -21 - D)], 1.2); l.at((0, 0, -D)); l.lathe([[1, -20], [2.6, -21], [2.8, -26], [5, -27.4], [13.6, -33], [14, -34.4], [13.4, -34], [4.8, -28.6]], 'Enamel', (.10, .20, .16), seg=32, cap=False); l.lathe([[2.4, -27.4], [3.6, -31], [3.9, -34], [2.8, -37.4], [.1, -38.8]], 'PlatLamp', seg=18, cap=False); [l.tube(curve([(8.6 * math.cos(a), 8.6 * math.sin(a), -30.6), (7 * math.cos(a), 7 * math.sin(a), -37), (3 * math.cos(a), 3 * math.sin(a), -41), (0, 0, -41.6)], 4), .3, 'Steel', (.4, .4, .38), seg=5) for a in np.linspace(0, 6.283, 7)[:-1]]; l.at()
    r = Model('Plat_Marker'); r.at((0, 0, 0), (0, 90, 0)); r.lathe([[7.6, 0], [7.6, 3], [6, 5], [6, 7]], 'Enamel', (.05, .05, .05), seg=22); r.lathe([[5.8, 5.6], [5.4, 8], [3, 9.8], [.1, 10.4]], 'PlatRed', seg=20, cap=False); r.at()
    n = Model('Plat_Plates'); fore(n, 0, 0, 0, 24, 12, 'num0'); q = Model('Plat_PlatesB'); fore(q, 0, 0, 0, 24, 12, 'num1')
    k = Model('Plat_PinSign'); k.box((0, -15, -6.6), (.5, 15, 6.6), 'Steel', STEEL, .1); fore(k, .6, 0, 0, 29, 12.6, 'pin')

# ---------------------------------------------------------------- snow and track
def icing():
    """What the wind put on each end; not the same on both. Local as body()."""
    for name, seed, k in (('Plat_SnowA', 3, 1), ('Plat_SnowB', 8, -1)):
        m = Model(name); r = random.Random(seed); ph = [r.uniform(0, 6.3) for _ in range(8)]
        o = arch(WIDE + 6, 66, 30); m.sheet(lambda u, v: (lambda i: (-BACK + (BACK + 9) * u, o[i][0] * .97, o[i][1] + .4 + (6.5 + 2.5 * math.sin(9 * u + ph[0]) + 1.4 * math.sin(6 * v + ph[1])) * max(0, math.sin(math.pi * v)) ** .7 * min(1, 30 * (1 - u))))(int(round(v * 29))), 30, 29, 'Snow', size=(BACK, 300))
        def f(u, v, s):       # a drift in a corner of the deck, against wall and rail
            x, y = -DEEP + 1 + (DEEP - 3) * u, s * (136 - 74 * v); h = 15 * (1 - v) ** 1.7 * (.35 + .65 * abs(2 * u - .75)) + 8 * max(0, .25 - u) * 4 * (1 - v) ** .8 + .9 * math.sin(8 * u + ph[2]) * math.sin(7 * v + ph[3]) * (1 - v); return (x, y, DECK + h + .7 - 1.6 * v ** 5)
        s = k; m.sheet(lambda u, v: f(u, v, s), 26, 20, 'Snow', size=(DEEP, 74))
        g = lambda u, v: (-DEEP + 2 + (DEEP - 4) * u, -k * (138 - 60 * v), DECK + 5.5 * (1 - v) ** 2 * (.5 + .5 * math.sin(5 * u + ph[4])) + .7 - 1.6 * v ** 5); m.sheet(g, 20, 12, 'Snow', size=(DEEP, 60))
        for s in (-1, 1):       # rails, steps, sill
            z = DECK + 97.6; m.sheet(lambda u, v: (-6 + 2.0 * math.cos(math.pi * v), s * (62 + 74 * u), z - .2 + (1.4 + .8 * math.sin(11 * u + ph[5] + s)) * math.sin(math.pi * v) * min(1, 9 * u, 9 * (1 - u)) ** .5), 26, 6, 'Snow', size=(76, 5))
            for j in range(3): y = WIDE - 5 + 11 * j; zz = 112.6 - 28 * j; m.sheet(lambda u, v: (-DEEP + 4 + 76 * u, s * (y - 11.4 + 23 * v), zz + (3.2 + 2 * j) * (max(0, math.sin(math.pi * u)) ** .5) * max(0, 1 - (1.7 * v - .5) ** 2 * .8) * (.55 + .45 * math.sin(5 * u + ph[6] + j)) - .3), 18, 8, 'Snow', size=(76, 24))
            m.sheet(lambda u, v: (1 - 13 * v, s * (30 + 110 * u), 127.2 + (1.0 + 1.1 * math.sin(6 * u + ph[7]) ** 2) * math.sin(math.pi * v) ** .6 * min(1, 9 * u)), 20, 5, 'Snow', size=(110, 14))
            for _ in range(15): x = r.uniform(-BACK, 0); l = r.uniform(5, 30) * r.random() ** .5; m.at((x, s * (WIDE + 6), EAVE - 3)); m.lathe([[.1, -l], [.45, -l * .6], [.9, -l * .2], [1.3, 0]], 'Glass', seg=6, cap=False); m.at()
        for _ in range(11): y = r.uniform(-120, 120); l = r.uniform(5, 22); z = EAVE + 60 * max(0, 1 - (y / 146) ** 2) ** .4 - 10; m.at((5, y, z)); m.lathe([[.1, -l], [.45, -l * .6], [.9, -l * .2], [1.2, 0]], 'Glass', seg=6, cap=False)
        m.at()

def track():
    m = Model('Plat_Track'); r = np.random.default_rng(5); X, Y = 620, 240; ph = r.uniform(0, 6.3, 8)
    m.sheet(lambda u, v: (-X + 2 * X * u, -Y + 2 * Y * v, -19 + 1.2 * math.sin(40 * u + 9 * v) * math.sin(31 * v)), 40, 24, 'Concrete', (.42, .41, .40), size=(2 * X, 2 * Y))
    for s in (-1, 1): m.extrude([(s * 71.8 - 7, -17), (s * 71.8 + 7, -17), (s * 71.8 + 7, -16), (s * 71.8 + 1.2, -13.6), (s * 71.8 + 1.0, -4.4), (s * 71.8 + 3.6, -3.2), (s * 71.8 + 3.5, -.5), (s * 71.8 + 2.7, 0), (s * 71.8 - 2.7, 0), (s * 71.8 - 3.5, -.5), (s * 71.8 - 3.6, -3.2), (s * 71.8 - 1.0, -4.4), (s * 71.8 - 1.2, -13.6), (s * 71.8 - 7, -16)], 0, -X, X, 'Steel', (.34, .25, .20)); m.box((-X, s * 71.8 - 2.6, -.1), (X, s * 71.8 + 2.4, .12), 'Steel', (.80, .80, .80), .05, along=0)
    for i in range(21):
        x = -X + 20 + 60 * i + r.uniform(-2, 2); m.at((x, 0, 0), (0, 0, r.uniform(-1.2, 1.2))); m.box((-11, -130, -35), (11, 130, -17.2), 'Pine', tuple(q * r.uniform(.8, 1.15) for q in (.27, .22, .18)), 1.2, along=1)
        for s in (-1, 1): m.box((-9, s * 71.8 - 15, -17.4), (9, s * 71.8 + 15, -16.2), 'Steel', RUST, .3); [m.box((e * 6 - 1.2, s * 71.8 + q * 8.6 - 1.4, -17), (e * 6 + 1.2, s * 71.8 + q * 8.6 + 1.4, -13.4), 'Steel', RUST, .4, seg=1) for e, q in ((-1, 1), (1, -1))]
    m.at()
    for i in range(620):       # stones, where the wind keeps them free: between the rails under the cars, and along the ties
        x, y = r.uniform(-X, X) if i % 3 else r.normal(0, 90), r.uniform(-120, 120); a, b, c = r.uniform(2, 4.6, 3); m.at((x, y, -18.6 + .3 * c), tuple(r.uniform(-60, 60, 3)));
        V = [(a * math.cos(t) * q, b * math.sin(t) * q, z * c) for z, q in ((-.6, .6), (.05, 1), (.65, .55)) for t in np.linspace(0, 6.283, 6)[:-1] + .3 * z]; m.add(V, [[j, (j + 1) % 5, 5 + (j + 1) % 5, 5 + j] for j in range(5)] + [[5 + j, 5 + (j + 1) % 5, 10 + (j + 1) % 5, 10 + j] for j in range(5)] + [[4, 3, 2, 1, 0], [10, 11, 12, 13, 14]], 'Concrete', tuple((.62, .60, .57) * np.full(3, r.uniform(.55, 1.1))))
    m.at(); s_ = Model('Plat_Drift')
    def f(u, v):
        x, y = -X + 2 * X * u, -Y + 2 * Y * v; a = abs(y); wind = 1.0 + .5 * math.sin(x * .011 + ph[0]) + .35 * math.sin(x * .027 + y * .02 + ph[1]); out = 1 / (1 + math.exp(-(a - 146) / 13)); gap = math.exp(-(x / 62) ** 2)
        z = -21 + 13 * out * (1 + .10 * wind) + (7.4 + 3.0 * wind) * gap * (.55 + .45 * math.sin(y * .021 + ph[2]) ** 2) + 2.4 * wind * math.exp(-((a - 71.8) / 22) ** 2) + 1.4 * math.sin(x * .05 + ph[3]) * math.sin(y * .043 + ph[4]) + .5 * math.sin(x * .13 + y * .09); return (x, y, z)
    s_.sheet(f, 150, 62, 'Snow', size=(2 * X, 2 * Y))
    # steps of one person, out of the car B side and along the train; none come back
    p = Model('Plat_Steps')
    for i in range(7): q = i / 6; x, y = 96 + 330 * q, -196 - 14 * math.sin(2.4 * q); e = (-1) ** i * 9; xx, yy = x, y + e; z = f((xx + X) / (2 * X), (yy + Y) / (2 * Y))[2] + .25; h, w = 27, 11; PP(p, [(xx - h / 2, yy - w / 2, z), (xx - h / 2, yy + w / 2, z), (xx + h / 2, yy + w / 2, z), (xx + h / 2, yy - w / 2, z)], 'print')

def land():
    """What lies beyond the line: snow that rises on both sides as in a cutting, with firs on it, so that no level horizon is seen. The near side stays flat as far as the camera of the wide picture."""
    m = Model('Plat_Bank'); r = np.random.default_rng(12); p = r.uniform(0, 6.3, 9); ease = lambda t: min(1, max(0, t)) ** 2 * (3 - 2 * min(1, max(0, t)))
    def h(x, y):
        a = abs(y); foot, top_ = (290, 720) if y > 0 else (700, 1150); k = ease((a - foot) / (top_ - foot + 90 * math.sin(x * .0031 + p[0]))); far = ease((a - top_) / 1500)
        return -24 + 21 * ease((a - 222) / 34) + k * (96 + 34 * math.sin(x * .0042 + p[1]) + 15 * math.sin(x * .011 + a * .004 + p[2])) + far * 330 + min(1, max(0, a - 240) / 120) * (5 * math.sin(x * .012 + a * .017 + p[3]) * math.sin(a * .013 - x * .005 + p[4]) + 1.8 * math.sin(x * .031 + 2 * math.sin(a * .012) + p[5])) + 9 * k * math.sin(x * .019 + p[6]) * math.sin(a * .015 + p[7])
    for s in (-1, 1): m.sheet(lambda u, v: (lambda x, y: (x, y, h(x, y)))(-3000 + 6000 * u, s * (222 + 2080 * v ** 1.5)), 130, 40, 'Snow', size=(6000, 2080))
    for name, tall, wide, seed in (('Plat_FirA', 620, 150, 2), ('Plat_FirB', 430, 98, 5)):
        f = Model(name); q = random.Random(seed); f.tube([(0, 0, -40), (0, 0, tall * .97)], [tall * .021, 1.5], 'Pine', (.10, .08, .065), seg=7); n = 22; K = 10
        for k in range(K):
            z, a = tall * (.10 + .087 * k), wide * (1 - k / (K + .5)) ** .85; j = [q.uniform(.66, 1.12) for _ in range(n)]; tw = q.uniform(0, 6)
            def tier(e, up): return lambda u, v: (lambda i, t: ((3 + a * e * j[i] * (1 if i % 2 else .60) * v) * math.cos(t), (3 + a * e * j[i] * (1 if i % 2 else .60) * v) * math.sin(t), z + tall * .115 * (1 - v) ** 1.4 - (18 if i % 2 else 3) * v * v + up * (1 - .8 * v)))(int(round(u * n)) % n, tw + 2 * math.pi * u)
            f.sheet(tier(1, 0), n, 3, 'Wool', (.014, .026, .022), size=(300, 160)); f.sheet(tier(.74, 5), n, 3, 'Snow', (.60, .66, .76), size=(300, 160))
    F_ = ((-2150, 1300), (-1720, 900), (-1420, 1250), (-1150, 860), (-930, 1120), (-690, 900), (-480, 1330), (-300, 960), (-60, 1180), (170, 900), (390, 1290), (560, 980), (800, 1160), (1010, 850), (1260, 1210), (1580, 930), (1890, 1240), (2250, 1000), (-1900, -1500), (-1300, -1250), (-820, -1560), (640, -1500), (960, -1230), (1330, -1450), (1800, -1280))
    for i, (x, y) in enumerate(F_): place('Plat_Fir' + 'AAB'[i % 3], (x, y, h(x, y) - 6), 67 * i % 360)

def left_behind():
    """On car B: a suitcase that is already over, a mitten frozen to the rail."""
    import motel; motel.suitcase('Plat_Case', (.17, .095, .05), 56, 38, 17); m = Model('Plat_Mitten'); t = (.45, .05, .045); m.ball((0, 0, 1.6), (7, 4.2, 1.8), 'Wool', t, seg=16, rings=8); m.ball((1.4, 4.4, 1.4), (3.2, 1.7, 1.3), 'Wool', t, seg=10, rings=6); m.tube([(-6, 0, 1.6), (-10.6, 0, 1.2)], [2.9, 3.2], 'Wool', (.6, .56, .48), seg=12)

LAMP = (A - 24, -34, EAVE + 34)
def build():
    body(); deck(); fittings(); icing(); track(); land(); left_behind(); place('Plat_Bank'); place('Plat_Track'); place('Plat_Drift'); place('Plat_Steps')
    for c, x, yaw, s in (('a', A, 0, 1), ('b', B, 180, -1)):         # s turns a local place into the world's
        P = lambda dx, y, z=0: (x + s * dx, s * y, z)
        for n in ('Body', 'Deck'): place('Plat_' + n, P(0, 0), yaw, '%s_%s' % (c, n.lower()))
        place('Plat_Snow' + c.upper(), P(0, 0), yaw, c + '_snow'); place('Plat_Door', P(-DEEP - 2, -35.3, DECK + .6), yaw, c + '_door'); place('Plat_Bridge', P(-1, 0, 129.6), yaw, c + '_plate'); place('Plat_ChainOpen' if c == 'a' else 'Plat_ChainShut', P(-5, -42, DECK + 84), yaw, c + '_chain')
        for y in (-62, 62): place('Plat_SafetyChain', P(0, y), yaw, '%s_safety_chain_%s' % (c, 'l' if y < 0 else 'r'))
        for y in (-105, 105): place('Plat_Marker', P(-DEEP + .4, y, 334), yaw, '%s_marker_%s' % (c, 'l' if y < 0 else 'r'))
        place('Plat_Plates' if c == 'a' else 'Plat_PlatesB', P(-DEEP + .5, 0, 341), yaw, c + '_number'); place('Plat_PinSign', P(3.2, -96, 111), yaw, c + '_pin_sign')
    place('Plat_BrakeStaff', (A - 24, 104, 0), 0, 'a_brake_staff'); place('Plat_BrakeWheel', (A - 24, 104, 238), 11, 'a_brake_wheel'); place('Plat_Lamp', LAMP, 0, 'a_lamp'); place('Plat_Case', (B + 112, 112, DECK + .4), 96, 'b_suitcase'); place('Plat_Mitten', (B + 8, -84, DECK + 97.4), 84, 'b_mitten')

L = (LAMP[0], LAMP[1], LAMP[2] - 76)
GAME_LIGHTS = [
    light(L, 44, 700, (1.0, .74, .44), .8, True, flicker=.04), light((0, -130, 330), 11, 460, (1.0, .82, .62), 0), light((0, 110, 320), 7, 420, (.80, .86, 1.0), 0),          # the lamp; soft light for faces on both cars
    light((B + 118, 0, 334), 3, 260, (1.0, .10, .05), .4), light((-10, 60, 165), 14, 240, (.80, .88, 1.0), 0),          # the red markers of car B; a little light on the coupling
    light((-160, -900, 620), 260, 1900, (.46, .62, 1.0), 0, True, to=(0, 0, 150), cone=30), light((260, 700, 520), 110, 1500, (.42, .56, .95), 0, False, to=(0, 0, 160), cone=36),            # the night
    light((0, 640, 820), 60, 2000, (.52, .66, 1.0), 0), light((0, -1150, 760), 45, 1700, (.52, .66, 1.0), 0),          # what light there is lies on the snow beside the line
]
STAGE = {'on': True, 'origin': [0, 0, 0], 'moon': .2, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-2600, -2200], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [A - 62, -8, DECK],
         'spots': [{'at': [B + 60, 6, DECK]}, {'at': [A - 104, -82, DECK]}, {'at': [B + 104, -78, DECK]}, {'at': [A - 54, 70, DECK]}, {'at': [B + 52, 74, DECK]}],
         'shots': [{'from': [-30, -540, 230], 'look': [4, 0, 268], 'fov': 54}, {'from': [A + 4, 40, 268], 'look': [4, -4, 100], 'fov': 58}, {'from': [-20, -250, 292], 'look': [140, 4, 272], 'fov': 52}, {'from': [20, -250, 292], 'look': [-140, 4, 272], 'fov': 52}],
         'trees': {'seed': 46, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-4000, -2200, 4800, 2200]], 'clear': []}, 'dry': [[A - BACK, -146, 120, A, 146, 430], [B, -146, 120, B + BACK, 146, 430]], 'sound': {'wind': .8}}
BRIGHT = 1.1
SHOTS = {'near_wheel': ((16, 168, 276), (A - 26, 100, 226), 60, 1.1), 'near_steps': ((60, -330, 210), (B + 90, -150, 130), 56, 1.2), 'near_lamp': ((60, -20, 300), (A - 40, -30, 330), 62, 1.0), 'near_mitten': ((8, -120, 262), (B + 10, -80, 224), 56, 1.1), 'under': ((-10, -250, 60), (0, 0, 60), 60, 1.6)}

def preview():
    """For the pictures: couplers and a pin as stand-ins, the bogies of tools/vehicles, flakes."""
    build(); m = Model('Night_Coupler'); t = (.12, .11, .10)
    for s in (-1, 1): m.at((s * GAP / 2, 0, COUPLER), (0, 0, 0 if s < 0 else 180)); m.box((-20, -9, -11), (30, 9, 11), 'Steel', t, 3, seg=3); m.box((26, -14, -15), (52, 5, 15), 'Steel', t, 5, seg=3); m.box((38, -4, -13), (56, 14, 13), 'Steel', t, 4, seg=3); m.tube(curve([(-2, 34, -6), (16, 36, -26), (34, 30, -34), (52, 20, -24)], 5), 3, 'Plain', DARK, seg=9)
    m.at((0, 0, COUPLER)); m.tube([(0, 0, -20), (0, 0, 22)], 2.6, 'Steel', (.5, .30, .16), seg=12); m.tube([(5 * math.cos(a), 0, 27 + 5 * math.sin(a)) for a in np.linspace(0, 6.283, 17)[:-1]], 1.1, 'Steel', (.5, .30, .16), seg=8, closed=True); m.at(); place('Night_Coupler'); r = np.random.default_rng(6); q = Model('Night_Flakes'); GLOW['NightFlake'] = ((.75, .85, 1.0), .5)
    for i in range(700): x, y, z = r.uniform(-420, 420), r.uniform(-420, 300), r.uniform(-10, 460); e = r.uniform(.4, 1.1); (abs(x) < 60 or abs(y) > 190) and math.dist((x, y), (0, -400)) > 130 and q.ball((x, y, z), (e * 1.8, e, e * .7), 'NightFlake', seg=5, rings=3)
    place('Night_Flakes'); w = bpy.data.libraries
    with w.load(train_car.COACH_BLEND) as (a, b): b.objects = ['TBogie']
    for m_ in [m_ for m_ in bpy.data.materials if m_.name in ('steel', 'bare')]: T_ = m_.node_tree; T_.nodes.clear(); o = T_.nodes.new('ShaderNodeOutputMaterial'); p = T_.nodes.new('ShaderNodeBsdfPrincipled'); T_.links.new(p.outputs[0], o.inputs[0]); p.inputs['Base Color'].default_value = (.05, .045, .04, 1); p.inputs['Roughness'].default_value = .6
    for x in BOGIE: o = bpy.data.objects.new('bogie', bpy.data.meshes['TBogie']); bpy.context.collection.objects.link(o); o.location = (x / 100, 0, 0)
if __name__ == '__main__': train_car.small(); run({**globals(), 'build': preview})
