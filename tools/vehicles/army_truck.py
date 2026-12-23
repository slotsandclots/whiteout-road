"""An army truck: bonnet, three axles, a canvas back on hoops, open behind over the tailgate. No real maker's shape and no badge.

Groups: cab, body (frame and load bed), canvas, flap (the loose curtain, on its own so that it can swing), wheel, trans, snow.
People in the back stand or sit at z 1.27; the opening is at x -3.60. The flap hangs from its own origin, at FLAP.
"""
from car import *
from tent import cloth
SETS = {'ArmyCab': (['cab'], 2048), 'ArmyBody': (['body'], 2048), 'ArmyCanvas': (['canvas'], 2048), 'ArmyFlap': (['flap'], 512), 'ArmyWheel': (['wheel'], 1024)}
WHEELSETS = ('ArmyWheel',); WHEELS = {'wheel': [(2.55, .97), (-1.20, .97), (-2.52, .97)]}
PARTS = {'SM_Army_Truck': ['ArmyCab', 'ArmyBody', 'ArmyCanvas', 'ArmyWheel'], 'SM_Army_Flap': ['ArmyFlap']}; TRANS = 'SM_Army_Trans'; SNOW = {'snow': 'SM_Army_Snow'}
PAINT = (.060, .068, .045); BAKEPAINT = (.12, .135, .09); WEAR = .6; DIRT = 1.1; LOW = 2.0
SEAMS = ((1.76, .30), (1.95, .25), (1.24, .14)); SPRAY = ((2.1, 1.9, 1.5), (-1.6, 2.0, 1.5), (3.6, .9, 1.1))
LAMPS = [(3.62, .70, 1.20)]; CABIN = (1.4, 0, 2.1); GLOW = []; FOLDER = 'ArmyTruck'
VIEWS = {'q': ((9.4, 6.2, 1.8), (.2, 0, 1.5), 46), 'back': ((-9.2, -5.6, 1.9), (-.4, 0, 1.6), 46), 'side': ((0, 14, 1.7), (0, 0, 1.6), 50), 'tail': ((-7.6, 1.2, 1.7), (-3, 0, 1.95), 42), 'nose': ((6.6, -3.4, 1.8), (2.6, 0, 1.4), 42)}
R, HW, BW, FL = .58, 1.02, 1.21, 1.27          # tyre, cab, bed (half widths), floor of the bed
BX0, BX1 = -3.62, .52
HOOPS = np.linspace(BX0 + .06, BX1 - .05, 6)
FLAP = (-3.66, 1.17, 3.02)         # at the outer edge: narrowed towards it, the curtain is drawn open


# ---------------------------------------------------------------- cab, bonnet, wings
def ys(x, z): return HW - (.018 * (1.9 - z) ** 2 if z < 1.9 else (z - 1.9) * .10)
S_ = lambda off: side(ys, off)
def ws(y, z, off=0): return (2.10 - (z - 1.88) * .14 + off, y, z)
hood = lambda x, y: (x, y, 1.80 - .085 * (x - 2.1) + .050 * (1 - (abs(y) / .62) ** 4))


def cab():
    grp('cab')
    S = [(.70, 1.02), (2.08, 1.02), (2.10, 1.88), (1.975, 2.74), (.70, 2.74)]; D = [(.92, 1.10), (2.00, 1.10), (2.03, 1.88), (1.915, 2.66), (.92, 2.66)]
    dp = P2(D, .06); W = P2([(1.00, 1.97), (1.945, 1.97), (1.855, 2.60), (1.00, 2.60)], .05)
    with both():
        panel(P2(S, .02).difference(dp.buffer(.006)), S_(0), .035, 'paint', .005, .09)
        panel(dp.difference(W), S_(.004), .04, 'paint', .007, .08); panel(dp.buffer(.025).difference(dp.buffer(-.025)), S_(-.04), .018, 'rubber', .003, .2); pane(W, S_, 'glass', body='cab')
        panel(P2([(1.02, 1.22), (1.90, 1.22), (1.92, 1.78), (1.02, 1.78)], .06), S_(.012), .02, 'paint', .009, .1)          # a pressed field in the door
        handle(1.03, ys(1, 1.86), 1.86, .13, 'steel'); [cyl((2.045, ys(2, z) + .012, z - .05), (2.045, ys(2, z) + .012, z + .05), .012, 'steel', 10) for z in (1.3, 1.75)]
        for z in (2.05, 2.55): tube([(2.02, ys(2, z), z), (2.13, 1.26, z), (2.10, 1.32, z)], .009, 'steel', .03, 8)
        tube([(2.10, 1.32, 2.0), (2.10, 1.32, 2.60)], .011, 'steel'); box((2.12, 1.32, 2.32), (.045, .19, .36), 'plastic', .016, (0, 0, -8), 3); box((2.095, 1.317, 2.32), (.004, .165, .325), 'mirror', .001, (0, 0, -8))
        tube([(.715, 1.0, 1.04), (.715, 1.015, 1.88), (.715, .935, 2.74)], .022, 'paint', .08, 12); tube([(2.095, 1.005, 1.1), (2.095, 1.015, 1.88), (1.975, .93, 2.74)], .022, 'paint', .04, 12)
        # steps, wing, inner wall
        box((1.45, 1.05, .74), (.62, .24, .03), 'steel', .006); [box((1.45 + q, 1.02, .90), (.03, .05, .34), 'steel', .005) for q in (-.27, .27)]
        wing()
        # bonnet side with louvres
        sh = rect(-3.50, 1.22, -2.12, 1.74, .03); f = lambda off: lambda u, v: (-u, .60 + off, v); panel(sh, f(0), .02, 'paint', .005, .12)
        for i in range(9): x = 2.35 + i * .10; box((x, .607, 1.50), (.045, .022, .30), 'paint', .008, (0, 0, 14)); box((x + .026, .604, 1.50), (.010, .012, .28), 'black', .001)
        box((2.22, .64, 1.70), (.05, .03, .09), 'steel', .006); box((3.38, .64, 1.62), (.05, .03, .09), 'steel', .006)
    o = [(-1.005, 1.72), (1.005, 1.72), (.925, 2.74), (-.925, 2.74)]; A = [poly([(s * .05, 1.98), (s * .90, 1.98), (s * .855, 2.60), (s * .05, 2.60)][::s], .04) for s in (1, -1)]
    q = poly(o, .01)
    for a in A: q = q.difference(a)
    panel(q, lambda y, z: ws(y, z), .035, 'paint', .005, .1)
    for a in A: pane(a, lambda off: (lambda y, z: ws(y, z, off)), body='cab')
    for s in (1, -1): wiper(ws(s * .20, 2.05), ws(s * .52, 2.42), ws(s * .42, 2.66, .02), Vector((.016, 0, 0)))
    plate([(-.95, 1.02), (.95, 1.02), (.95, 1.9), (-.95, 1.9)], 'x', 2.09, .02, 'paint', .03)
    rw = rect(-.42, 2.05, .42, 2.5, .05); panel(poly([(-1.0, 1.02), (1.0, 1.02), (1.01, 1.88), (.925, 2.74), (-.925, 2.74), (-1.01, 1.88)], .02).difference(rw), lambda u, v: (.70, -u, v), .035, 'paint', .005, .2); pane(rw, lambda off: (lambda u, v: (.70 - off, -u, v)), body='cab')
    dome(.69, 2.02, .935, 2.735, .10, 'paint', .14, .5, front=.04, crown=.015); dome(.74, 1.95, .89, 2.71, .06, 'liner', .14, .5).data.flip_normals()
    tube([(2.03, -.86, 2.755), (2.03, .86, 2.755)], .016, 'paint'); box((1.40, 0, 1.06), (1.36, 1.92, .05), 'plastic', .01)
    dashboard(1.80, .93, 1.90, .52, 1.10)
    for y in (.52, -.52): seat(1.12, y, 1.62, .48, .55, False, floor=1.08)
    # bonnet, grille, lamps in cages, bumper
    panel(poly([(2.10, -.62), (3.52, -.60), (3.57, -.52), (3.585, 0), (3.57, .52), (3.52, .60), (2.10, .62)], .02), hood, .03, 'paint', .008, .07)
    panel(rect(2.25, -.045, 3.50, .045, .02), lambda x, y: (hood(x, y)[0], y, hood(x, y)[2] + .010), .012, 'paint', .005, .1); box((3.545, 0, 1.70), (.03, .22, .03), 'steel', .006)
    gr = rect(-.44, 1.02, .44, 1.60, .04); panel(rect(-.62, .92, .62, 1.70, .05).difference(gr), lambda y, z: (3.545, y, z), .04, 'paint', .007, .1); box((3.40, 0, 1.31), (.02, .92, .62), 'black', .004)
    for y in np.linspace(-.38, .38, 9): box((3.525, y, 1.31), (.035, .030, .58), 'paint', .006)
    for s in (1, -1):
        box((3.50, s * .80, 1.20), (.10, .24, .26), 'paint', .03, seg=3); lamp((3.565, s * .80, 1.20), .088, 'lens', .05)
        [tube([(3.55, s * .80 + a, 1.08), (3.625, s * .80 + a, 1.10), (3.625, s * .80 + a, 1.30), (3.55, s * .80 + a, 1.32)], .006, 'steel', .03, 6) for a in (-.05, .05)]; tube([(3.625, s * .80 - .10, 1.20), (3.625, s * .80 + .10, 1.20)], .006, 'steel', n=6)
        box((3.42, s * 1.0, 1.36), (.09, .07, .06), 'plastic', .012); box((3.455, s * 1.0, 1.36), (.03, .055, .045), 'amber', .01)
    box((3.72, 0, .82), (.12, 2.30, .24), 'steel', .012); box((3.66, 0, .82), (.05, 2.30, .19), 'steel', .004)
    for s in (1, -1):
        tube([(3.76, s * .55, .80), (3.88, s * .55, .80), (3.88, s * .55, .70), (3.78, s * .55, .68)], .020, 'steel', .04, 10); box((3.55, s * .42, .86), (.30, .10, .16), 'steel', .01)
        tube([(3.72, s * 1.11, .94), (3.72, s * 1.13, 1.55)], .007, 'steel', n=8)
    # air filter on the right wing, exhaust up behind the cab
    lathe([(0, 0), (.13, 0), (.14, .015), (.14, .28), (.12, .30), (.17, .33), (.17, .40), (0, .43)], (2.35, -.83, 1.39), (0, 0, 1), 'paint', 28)
    tube([(.60, -.95, .95), (.60, -1.10, 1.05), (.60, -1.10, 2.95), (.54, -1.14, 3.06)], .045, 'steel', .08, 16); lathe([(.075, 0), (.08, .02), (.08, .92), (.075, .94)], (.60, -1.10, 1.55), (0, 0, 1), 'steel', 22, cap=False)


def wing():
    """flat army wings: a level top that falls away behind the wheel"""
    P = smooth_path([(3.60, 0, 1.06), (3.44, 0, 1.36), (2.10, 0, 1.36), (1.78, 0, .98)], .10, 6)
    sec = [(.60, 0), (1.15, 0), (1.17, -.008), (1.17, -.075), (1.155, -.075), (1.15, -.02), (.60, -.02)]; k = len(sec); V, F = [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((t.z, 0, -t.x)); n = n if n.z > 0 or abs(n.z) < .01 else -n
        V += [p + n * h + Vector((0, y, 0)) for y, h in sec]
        if i: q = (i - 1) * k; F += [(q + j, q + (j + 1) % k, q + k + (j + 1) % k, q + k + j) for j in range(k)]
    add(V, F + [tuple(range(k)), tuple(range((len(P) - 1) * k, len(P) * k))], 'paint', bevel=0)
    plate([(1.80, .72), (3.55, .72), (3.55, 1.34), (1.80, 1.34)], 'y', .61, .015, 'steel', .04)


# ---------------------------------------------------------------- frame and load bed
def body():
    grp('body')
    with both():
        C = [(-.045, -.12), (.045, -.12), (.045, -.108), (-.033, -.108), (-.033, .108), (.045, .108), (.045, .12), (-.045, .12)]; V = [(x, .42 - a, .90 + b) for x in (-3.55, 3.60) for a, b in C]
        add(V, [(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)] + [tuple(range(8)), tuple(range(8, 16))], 'steel', bevel=.004, seg=1)
        for i in range(5): L = .62 - i * .09; tube([(2.55 - L, .46, .78 - i * .015), (2.55, .46, .69 - i * .015), (2.55 + L, .46, .78 - i * .015)], .011, 'steel', .4, 6); L = .78 - i * .10; box((-1.86, .50, .84 - i * .021), (2 * L, .085, .018), 'steel', .004, seg=1)
        box((-1.86, .50, .72), (.28, .14, .20), 'steel', .03)
        for x in (2.55, -1.20, -2.52): cyl((x, .05, R), (x, .82, R), .08, 'steel', 18)
        cyl((-.55, .86, .86), (.42, .86, .86), .27, 'paint', 36, .03); [lathe([(.274, 0), (.280, .004), (.280, .044), (.274, .048)], (x, .86, .86), (1, 0, 0), 'steel', 36, cap=False) for x in (-.38, .20)]
        # side of the bed: pressed steel with stakes, a bench folded inside
        panel(P2([(BX0, FL - .06), (BX1, FL - .06), (BX1, 1.80), (BX0, 1.80)], .01), lambda u, v: (-u, BW + .006 * noise3((-u, 0, v), 1.7, 3), v), .012, 'paint', .003, .10)
        for x in HOOPS: box((x, BW + .028, 1.51), (.075, .055, .58), 'paint', .010); [bolt((x, BW + .056, z), (0, 1, 0), .010) for z in (1.30, 1.72)]
        for z in (1.21, 1.80, 1.50): box(((BX0 + BX1) / 2, BW + .018, z), (BX1 - BX0 + .01, .055 if z != 1.5 else .02, .065), 'paint', .012)
        for x in np.linspace(BX0 + .3, BX1 - .3, 9): tube([(x, BW + .046, 1.69), (x, BW + .075, 1.685), (x, BW + .075, 1.655), (x, BW + .046, 1.65)], .005, 'steel', .008, 6)
        box((-1.55, 1.02, 1.70), (3.9, .34, .035), 'wood', .008); [tube([(x, .88, 1.69), (x, 1.17, 1.30)], .012, 'steel', n=8) for x in np.linspace(-3.3, .2, 5)]
        # mud flaps, rear lamps, reflectors, step
        plate([(.74, .30), (1.21, .30), (1.21, 1.12), (.74, 1.12)], '-x', -3.20, .012, 'rubber', .02); box((-3.60, .92, 1.02), (.06, .30, .13), 'steel', .01)
        box((-3.635, .99, 1.02), (.02, .10, .08), 'lampred', .01); box((-3.635, .86, 1.02), (.02, .08, .08), 'amber', .01); tube([(-3.62, .62, 1.16), (-3.66, .62, .62), (-3.66, .34, .62), (-3.62, .34, 1.16)], .012, 'steel', .03, 8)
        tube([(-3.625, BW - .03, 1.74), (-3.70, 1.10, 1.60), (-3.66, 1.0, 1.40)], .006, 'steel', .1, 6)
        # hoops: from the stakes up and over
        for x in HOOPS: tube([(x, z_, h) for z_, h in ((BW - .03, 1.75), (BW - .035, 2.70))], .017, 'steel', n=8)
    for x in HOOPS: tube([(x, BW - .035, 2.70), (x, BW - .12, 2.98), (x, .70, 3.075), (x, 0, 3.11), (x, -.70, 3.075), (x, -BW + .12, 2.98), (x, -BW + .035, 2.70)], .017, 'steel', .14, 8)
    for y in (-.62, 0, .62): tube([(HOOPS[0], y, 3.085 if y else 3.115), (HOOPS[-1], y, 3.085 if y else 3.115)], .010, 'steel', n=6)
    for x in (-1.20, -2.52): lathe([(0, -.24), (.10, -.21), (.18, -.12), (.21, 0), (.18, .12), (.10, .20), (0, .23)], (x, 0, R), (1, 0, 0), 'steel', 22)
    cyl((2.2, 0, .82), (-1.1, 0, .64), .05, 'steel', 14); cyl((-1.3, 0, .62), (-2.4, 0, .62), .045, 'steel', 14)
    for x in (-3.5, -1.86, -.2, 1.0, 3.2): box((x, 0, .90), (.09, .82, .18), 'steel', .01)
    box(((BX0 + BX1) / 2, 0, FL - .03), (BX1 - BX0, 2 * BW, .05), 'wood', .006)
    for y in np.linspace(-1.05, 1.05, 8): box(((BX0 + BX1) / 2, y, FL + .001), (BX1 - BX0 - .02, .008, .004), 'black', .0005, seg=1)
    for x in np.linspace(BX0 + .15, BX1 - .15, 7): box((x, 0, FL - .10), (.07, 2.3, .09), 'steel', .006)
    panel(rect(-BW, FL, BW, 1.80, .01), lambda u, v: (BX1, u, v), .02, 'paint', .004, .2)
    # tailgate with ribs, chains, number painted out
    panel(rect(-BW + .01, FL - .05, BW - .01, 1.78, .015), lambda u, v: (BX0 - .02, -u, v), .018, 'paint', .005, .12)
    for y in (-.98, -.49, 0, .49, .98): box((BX0 - .035, y, 1.50), (.03, .07, .50), 'paint', .009)
    for z in (1.27, 1.75): box((BX0 - .035, 0, z), (.035, 2 * BW - .04, .06), 'paint', .010)
    for y in (-1.10, 1.10): box((BX0 - .05, y, 1.74), (.04, .05, .10), 'steel', .008); cyl((BX0 - .03, y - .06, 1.20), (BX0 - .03, y + .06, 1.20), .018, 'steel', 12)
    box((BX0 - .04, 0, 1.51), (.004, .62, .17), 'markdark', .001); cyl((-3.55, 0, .86), (-3.80, 0, .86), .035, 'steel', 14); lathe([(.075, -.018), (.093, 0), (.075, .018), (.057, 0), (.075, -.018)], (-3.86, 0, .86), (0, 1, 0), 'steel', 24, cap=False)


# ---------------------------------------------------------------- canvas
ARC = None
def arc(v):
    """across the back: v from -1 (right edge) over the top to 1 (left edge) -> y, z"""
    global ARC
    if ARC is None:
        p = smooth_path([(0, -BW - .012, 1.66), (0, -BW + .005, 2.72), (0, -BW + .10, 3.01), (0, -.70, 3.105), (0, 0, 3.14), (0, .70, 3.105), (0, BW - .10, 3.01), (0, BW - .005, 2.72), (0, BW + .012, 1.66)], .16, 8); d = np.r_[0, np.cumsum([(a - b).length for a, b in zip(p, p[1:])])]
        ARC = d / d[-1] * 2 - 1, np.array([(a.y, a.z) for a in p])
    return np.array([np.interp(v, ARC[0], ARC[1][:, i]) for i in (0, 1)])


def cover(u, v):
    """the canvas between the hoops hangs in, most on the roof; the wind has left folds along the sides"""
    x = BX0 - .10 + (BX1 + .02 - BX0 + .10) * u; y, z = arc(v); e = 1e-3; a, b = arc(max(-1, v - e)), arc(min(1, v + e)); t = b - a; n = np.array([-t[1], t[0]]) / max(1e-9, np.hypot(*t)); n = n if n[1] > 0 or n[0] * y > 0 else -n
    i = np.searchsorted(HOOPS, x); s = 0
    if 0 < i < len(HOOPS): w = (x - HOOPS[i - 1]) / (HOOPS[i] - HOOPS[i - 1]); s = math.sin(math.pi * w) ** .8
    roofish = max(0, min(1, (z - 2.6) / .4)); hang = s * (.030 + .030 * roofish); f = .012 * noise3((x * 1.2, y, z * .35), 3.0, 5) + .010 * noise3((x * 4, y * .6, z * .5), 2.0, 6) * (1 - roofish)
    low = max(0, 1 - (z - 1.66) / .25) if z < 1.95 else 0; f += .016 * low * math.sin(x * 14.0 + 1.5 * noise3((x, 0, 0), 2, 3))
    return x, y + n[0] * (f - hang + .012), z + n[1] * (f - hang + .012)


def curtain(y0, y1, foot, seed, tie=None):
    """hangs across the opening from the last hoop; `tie` gathers it there"""
    def f(u, v):
        y = y0 + (y1 - y0) * u; top = min(3.06, 3.06 - .06 * max(0, abs(y) - .7) / .4 - (.25 * max(0, abs(y) - 1.06) / .1)); z = top + (foot - top) * v; g = 0
        if tie: g = math.exp(-((z - tie) / .42) ** 2) * .82; y = y1 + (y - y1) * (1 - g)
        d = (.030 + .05 * g) * math.sin(u * abs(y1 - y0) * 34 + seed + 1.2 * math.sin(v * 3)) * min(1, v * 3) + .020 * noise3((y, z, seed), 3, seed); return -3.685 + d - .03 * v, y, z
    return f


def canvas():
    # tent's cloth() makes a sheet with two sides and a rolled edge
    grp('canvas'); cloth(cover_, 110, 96, 'canvas', 'canvas', .006)
    cloth(lambda u, v: (BX1 + .025 + .012 * noise3((0, u * 3, v * 2), 2, 8), -BW + .02 + (2 * BW - .04) * u, 1.68 + ((3.10 - .10 * max(0, abs(2 * u - 1) - .55) / .3) - 1.68) * v), 30, 20, 'canvas', 'canvas', .006)
    cloth(curtain(-1.17, -.70, 1.62, 2, 2.05), 34, 36, 'canvas', 'canvas', .005)
    # lashings from the hem to the hooks of the bed, a patch, the seams
    for s in (1, -1):
        X = np.linspace(BX0 + .3, BX1 - .3, 9)
        for a, b in zip(X, (X[1:] + X[:-1]) / 2): tube([(a, s * (BW + .078), 1.665), (b, s * (BW + .030), 1.755)], .004, 'canvas', n=5); 
        for a, b in zip(X[1:], (X[1:] + X[:-1]) / 2): tube([(a, s * (BW + .078), 1.665), (b, s * (BW + .030), 1.755)], .004, 'canvas', n=5)
    for x in HOOPS[1:-1]:
        u = (x - BX0 + .10) / (BX1 + .02 - BX0 + .10); tube([Vector(cover(u + .006, v)) for v in np.linspace(-.97, .97, 90)], .0045, 'canvas', .0001, 5)
    # the loose one, made round its own hanging point
    grp('flap'); f = curtain(-.66, 1.17, 1.60, 7); cloth(lambda u, v: tuple(np.array(f(u, v)) - FLAP), 80, 44, 'canvas', 'flap', .005)
cover_ = lambda u, v: cover(u, v * 2 - 1)


def snow():
    grp('snow'); on = onto('canvas', 'cab', 'body')
    drift(rough(rect(BX0 + .02, -1.02, BX1 - .02, 1.02, .12), .10, 2.2, 3), lambda x, y: on(x, y), h=.085, seed=3, edge=.22, step=.055); drift(rough(rect(.80, -.80, 1.92, .80, .08), .08, 3, 5), lambda x, y: on(x, y), h=.075, seed=5, edge=.14, step=.045)
    drift(rough(rect(2.18, -.54, 3.42, .54, .06), .10, 3, 6), lambda x, y: on(x, y), h=.030, seed=6, edge=.12, step=.04)
    for s in (1, -1): drift(rough(rect(2.62 if s < 0 else 2.12, s * .88 - .22, 3.35, s * .88 + .22, .05), .06, 4, 7), lambda x, y: on(x, y), h=.045, seed=8 + s, edge=.08, step=.035)
    icicles([((BX0, BW + .05, 1.18), (BX1 - BX0, 0, 0), 9, .6), ((BX0, -BW - .05, 1.18), (BX1 - BX0, 0, 0), 9, .6), ((BX0 - .04, -1.1, 1.20), (0, 2.2, 0), 7, .7)])


def build():
    reset(); cab(); body(); canvas(); x, y = WHEELS['wheel'][0]; wheel('wheel', x, y, R, .36, rim=.31); snow(); finish('army_truck')


if __name__ == '__main__': build()
