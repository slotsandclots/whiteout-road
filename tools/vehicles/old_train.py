"""The train that people get running again: an old streamlined diesel with a wedge plow, and a boxcar. The passenger cars and the bogies are those of train.py.
Same rules as there: every car on its own origin on the rails, along x, the engine looks to +X. Car k is made at y = k * 10.
Cab of the engine, for whoever makes its room: inside x 3.55 to 5.55, 2.80 wide, floor z 2.05, ceiling z 3.95; the engineer sits on the right (-Y)."""
from train import *
weather.TABLE.update({'plowred': ((.16, .024, .014), .58, .1, 0, 1.0, 1.1, 1.0, .35), 'boxbrown': ((.105, .034, .020), .68, 0, 0, .9, 1.0, 1.0, .35), 'plankgrey': ((.15, .12, .09), .9, 0, 0, 0, 0, .5, 1.6), 'deadamber_': ((.34, .10, .010), .22, 0, 0, 0, 0, .8, .1), 'desk': ((.10, .13, .11), .5, 0, 0, .3, .2, .4, .2)})
SETS = {'OldEngine': (['engine'], 4096), 'OldBoxcar': (['boxcar'], 2048)}; PARTS = {'SM_Old_Engine': ['OldEngine'], 'SM_Boxcar': ['OldBoxcar']}; TRANS = {0: 'SM_Old_Engine_Lit'}; FOLDER = 'OldTrain'
MOVING = {3: ('SM_Old_Engine_Door_L', (4.24, 1.47, 1.95), (0, 0, 1)), 4: ('SM_Old_Engine_Door_R', (4.24, -1.47, 1.95), (0, 0, 1)), 5: ('SM_Old_Engine_Wiper_L', (5.50, .60, 3.62), (1, 0, .3)), 6: ('SM_Old_Engine_Wiper_R', (5.50, -.60, 3.62), (1, 0, .3))}; WHOLE = {}
SNOW = {'snow_engine': 'SM_Old_Engine_Lit', 'snow_boxcar': 'SM_Boxcar_Lit'}; MOVE = {'SM_Boxcar': (0, -10, 0), 'SM_Boxcar_Lit': (0, -10, 0)}
BOGIES = {'engine': (4.7, -4.9), 'boxcar': (4.3, -4.3)}; LENGTH = {'engine': 18.6, 'boxcar': 13.4}; LOW = 1.6; SEAMS = ((3.28, .7), (1.86, .4), (2.75, .4)); LAMPS = [(7.75, 0, 2.48)]; CABIN = (4.6, 0, 3.6); GLOW = []
VIEWS = {'q': ((17.5, 8.6, 1.9), (2.2, 0, 2.2), 36), 'side': ((0, -26, 2.2), (.6, 0, 2.2), 40), 'front': ((18.5, -3.2, 1.7), (5, 0, 2.2), 46), 'nose': ((12.2, 5.2, 3.0), (6.0, .1, 2.5), 40), 'back': ((-16, -8, 2.2), (-3, 0, 2.3), 38), 'box': ((13, 0.6, 2.0), (0, 10, 2.1), 34), 'boxside': ((-3, 28, 2.2), (0, 10, 2.2), 38), 'top': ((12, 9, 9), (0, 0, 3), 36)}
W, XS, XB, ZT = 1.47, 5.65, -7.70, 3.74


def nose(a, z, off=0):
    """a: how far round, -1 (right) to 1 (left); z: height, the top of the nose is at 2.92"""
    z0, H, L, p, q = 2.0, .92, 2.10, 2.7, 2.5; t = a * math.pi / 2; g = lambda c, e: math.copysign(abs(c) ** e, c); s = min(1, max(0, (z - z0) / H)); r = (1 - s ** q) ** (1 / q)
    n = Vector((max(.0, math.cos(t)), math.sin(t), .9 * s ** 3)).normalized(); return Vector((XS + L * r * g(math.cos(t), 2 / p) - .10 * max(0, 1.6 - z), W * r ** .55 * g(math.sin(t), 2 / p), z)) + n * off
def wall(y, z, off=0): return (XS + .10 * (1 - (y / W) ** 2) - .32 * max(0, (z - 2.72) / 1.0) + off, y, z)


def engine():
    grp('engine'); S_ = lambda off=0: side(lambda x, z: W, off); D = (3.62, 4.24, 1.95, 3.66); C = (4.40, 5.30, 2.80, 3.55); ports = [(-5.6, 2.78), (-3.5, 2.78), (-1.4, 2.78), (.7, 2.78)]
    for s in (1, -1):
        old = set(bpy.data.objects); O = P2([(XB, .98), (XS, .98), (XS, 2.72), (XS - .32, ZT), (XB, ZT)], .01); win = P2([(C[0], C[2]), (C[1], C[2]), (C[1] - .18, C[3]), (C[0], C[3])], .07); d = P2([(D[0], D[2]), (D[1], D[2]), (D[1], D[3]), (D[0], D[3])], .06); H = [disc(x, z, .20) for x, z in ports]
        for h in [win, d] + H: O = O.difference(h)
        panel(O, S_(), .05, 'coachgreen', .006, .3); pane(win, S_, w=.025, body='engine')
        for (x, z), h in zip(ports, H): pane(h, S_, w=.02, body='engine'); lathe([(.20, .0), (.21, .022), (.245, .020), (.25, 0)], (x, W, z), (0, 1, 0), 'alu', 36, cap=False)
        dw = P2([(D[0] + .12, 2.85), (D[1] - .12, 2.85), (D[1] - .12, 3.50), (D[0] + .12, 3.50)], .05)
        with part(3 if s > 0 else 4): panel(d.buffer(-.008).difference(dw), S_(-.02), .05, 'coachgreen', .008, .2); pane(dw, lambda o: S_(o - .02), w=.02, body='engine'); handle(D[0] + .10, W - .012, 2.62, .12)
        # the long grille high on the side
        n = 8; x0, x1 = -7.35, 3.30; w_ = (x1 - x0) / n; panel(P2([(x0, 3.26), (x1, 3.26), (x1, 3.68), (x0, 3.68)], .02), S_(.002), .004, 'black', .001, .4)
        for i in range(n):
            a = x0 + i * w_; panel(P2([(a, 3.25), (a + w_, 3.25), (a + w_, 3.69), (a, 3.69)], .02).difference(P2([(a + .035, 3.285), (a + w_ - .035, 3.285), (a + w_ - .035, 3.655), (a + .035, 3.655)], .02)), S_(.004), .022, 'alu', .004, .4)
            for k in range(9): box((a + w_ / 2, W + .010, 3.308 + k * .041), (w_ - .07, .010, .014), 'alu', .003, (28, 0, 0), 1)
        for x in np.arange(XB + .55, 3.3, 1.30): box((x, W + .004, 2.10), (.055, .010, 2.22), 'coachgreen', .003); [lathe([(0, .006), (.008, .005), (.011, 0)], (x, W + .009, z), (0, 1, 0), 'coachgreen', 7, cap=False) for z in np.arange(1.05, 3.2, .12)]
        # the cream band, lines and names
        panel(P2([(XB + .01, 1.56), (XS - .003, 1.56), (XS - .003, 1.86), (XB + .01, 1.86)], .001), S_(.0105), .010, 'railmark', .002, .4)
        for z in (1.94, 3.18): panel(P2([(XB + .01, z), (3.55, z), (3.55, z + .025), (XB + .01, z + .025)], .001), S_(.0105), .010, 'railmark', .002, .4)
        text('ANSEL COAST LINE', .40, 'railmark', lambda u, v, s=s: (-2.45 - s * u, W + .012, 2.27 + v)); text('1126', .25, 'railmark', lambda u, v, s=s: (4.95 - s * u, W + .003, 2.35 + v))
        # steps and rails at the door, a rest for the elbow
        for q in (D[0] - .07, D[1] + .07): tube([(q, W, 1.60), (q, W + .07, 1.66), (q, W + .07, 3.05), (q, W, 3.12)], .015, 'alu', .04, 9)
        for z in (.42, .74, 1.06, 1.38): box((3.93, W - .02, z), (.50, .20, .03), 'steel', .006); 
        for q in (3.67, 4.19): box((q, W - .02, .90), (.02, .20, 1.02), 'steel', .004)
        box((4.85, W + .05, 2.765), (.95, .12, .05), 'vinyl', .02); tube([(XS - .10, W, 2.62), (XS - .10, W + .20, 2.95), (XS - .10, W + .20, 3.18)], .010, 'steel', .04, 7); box((XS - .09, W + .20, 3.20), (.03, .13, .24), 'steel', .012); box((XS - .107, W + .20, 3.20), (.004, .11, .21), 'mirror', .001)
        # sill, tanks and pipes under the floor
        box((-1.0, W - .09, .90), (12.6, .08, .26), 'steel', .01); box((.0, .95, .62), (3.2, .85, .56), 'steel', .10, seg=4); cyl((2.05, 1.1, .66), (3.1, 1.1, .66), .17, 'steel', 22, .04); tube([(1.6, W - .02, .72), (1.6, W + .04, .92), (1.6, W + .01, 1.02)], .05, 'markred', .04, 12)
        for x in (-1.2, 1.2): box((x, .95, .62), (.05, .90, .60), 'steel', .01)
        if s < 0:
            for o in [o for o in bpy.data.objects if o not in old]: o.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); o.data.flip_normals()
    box((-.9, 0, 1.0), (13.2, 2.7, .10), 'steel', .01); box((-2.1, 0, 2.45), (11.0, 2.60, 2.30), 'black', .01)          # what the round windows look into
    dome(XB - .04, XS - .235, W + .015, ZT - .01, .52, 'coachgreen', .12, .42, front=.20, crown=.04)
    # the front wall and its two windows
    O = poly([(-W, 1.2), (W, 1.2), (W, 2.72), (W - .02, 3.80), (-W + .02, 3.80), (-W, 2.72)], .02); P = [poly([(s * .06, 2.92), (s * 1.12, 2.86), (s * 1.10, 3.52), (s * .06, 3.60)], .07) for s in (1, -1)]
    for p in P: O = O.difference(p)
    panel(O, wall, .05, 'coachgreen', .006, .15)
    for p in P: pane(p, lambda off: (lambda y, z: wall(y, z, off)), w=.022, body='engine')
    for s in (1, -1): tube([(XS, s * W, 1.0), (XS, s * W, 2.72), (XS - .325, s * (W - .012), ZT)], .032, 'coachgreen', .1, 12)
    for s in (1, -1):
        with part(5 if s > 0 else 6): wiper(wall(s * .62, 3.42), wall(s * .56, 2.98), wall(s * .60, 3.62, .02))
    # nose
    A = np.linspace(-1, 1, 65); Z = [.98, 1.2, 1.5, 1.8, 2.0] + [2.0 + .92 * math.sin(e) ** .8 for e in np.linspace(.12, math.pi / 2, 20)]; n = len(A); add([nose(a, z) for z in Z for a in A], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(Z) - 1) for i in range(n - 1)], 'coachgreen')
    def band(z0, z1, a0, a1, m, off=.008, k=48):
        X = np.linspace(a0, a1, k + 1); V = [nose(a, z, o) for a in X for z, o in ((z0, 0), (z0, off), ((z0 + z1) / 2, off), (z1, off), (z1, 0))]; add(V, [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(k) for j in range(4)], m)
    band(1.56, 1.86, -1, 1, 'railmark'); band(1.94, 1.965, -1, 1, 'railmark')
    # the wings above the band meet in a point under the lamp
    for a0, a1 in ((-1, 0), (0, 1)):
        k = 40; q = np.linspace(a0, a1, k + 1); V = [nose(a, 1.99 + (1 - abs(a)) ** 2.2 * .24 * e, .007) for a in q for e in np.linspace(0, 1, 7)]; add(V, [(7 * i + j, 7 * i + 7 + j, 7 * i + 8 + j, 7 * i + 1 + j) for i in range(k) for j in range(6)], 'railmark')
    O = poly([(XS - .1, -W)] + [tuple(nose(a, 1.0))[:2] for a in A] + [(XS - .1, W)], .001); panel(O, lambda u, v: (u, -v, 1.0), .02, 'steel', .002, .4)
    c = nose(0, 2.50); cyl((c.x - .22, 0, 2.52), (c.x + .05, 0, 2.52), .205, 'coachgreen', 40, .02); lathe([(.205, 0), (.205, .03), (.17, .035), (.165, 0)], (c.x + .04, 0, 2.52), (1, 0, 0), 'alu', 40, cap=False); lamp((c.x + .045, 0, 2.52), .155, 'lens', .05)
    for s in (1, -1):
        b = nose(s * .50, 2.45); b.x += .05; b.y += s * .05; box((b.x - .04, b.y * .98, 2.50), (.12, .62, .24), 'coachgreen', .03, (0, 0, s * 42), 3); u = Vector((math.cos(rad_(42)), s * math.sin(rad_(42)), 0)); v_ = Vector((-u.y, u.x, 0)); c0 = Vector((b.x - .04, b.y * .98, 2.50)) + u * .062; box(c0, (.006, .54, .18), 'black', .002, (0, 0, s * 42)); text('1126', .15, 'railmark', lambda p, q, c0=c0, u=u, v_=v_: c0 + u * .0045 + v_ * p + Vector((0, 0, q)))
        c = nose(s * .30, 1.30); lathe([(0, .035), (.05, .03), (.07, .012), (.074, 0)], c, (1, s * .25, 0), 'lampred', 24, cap=False)
    for s in (1, -1): c = nose(s * .17, 2.52, .004); box(c, (.03, .15, .19), 'coachgreen', .012, (0, -22, s * 16), 3); box(c + Vector((.012, 0, .075)), (.03, .10, .02), 'steel', .005, (0, -22, s * 16))
    for z in (1.22, 1.52, 1.90, 2.26): p, q = nose(.60, z), nose(.76, z); m = lambda e, w: e + Vector((.06, .06, 0)) * w; tube([p, m(p, 1), m(q, 1), q], .012, 'alu', .02, 8)
    # on the roof: fans, exhausts, horns, a line to hold on to
    top = 4.27
    for x in (-6.5, -5.35, -4.2, -3.05): lathe([(.50, -.06), (.52, .03), (.52, .15), (.46, .17), (.44, .09), (0, .09)], (x, 0, top), (0, 0, 1), 'steel', 40, cap=False); [box((x, 0, top + .155), (.94, .018, .018), 'steel', .003, (0, 0, a)) for a in range(0, 180, 30)]; [tube([(x + r * math.cos(a), r * math.sin(a), top + .165) for a in np.linspace(0, 2 * math.pi, 33)], .006, 'steel', 0, 5) for r in (.16, .30)]
    box((-3.05, 0, top + .26), (1.22, 1.10, .20), 'coachgreen', .03, seg=3); [box((-3.05, s * .555, top + .26), (.9, .012, .10), 'black', .003) for s in (1, -1)]; [box((-3.05 + i * .15, 0, top + .365), (.05, .84, .012), 'black', .003) for i in range(-3, 4)]          # the hatch that keeps the engine warm in winter
    cyl((4.05, .55, top - .06), (4.05, .55, top + .05), .05, 'steel', 18, .01); cyl((4.05, .55, top + .05), (4.05, .55, top + .42), .008, 'steel', 8, .002, .004); cyl((3.95, 0, top - .04), (3.95, 0, top + .03), .11, 'steel', 24, .01); lathe([(.085, 0), (.085, .09), (.06, .13), (0, .145)], (3.95, 0, top + .03), (0, 0, 1), 'deadamber_', 26, cap=False)
    for x in (-1.3, .6): box((x, 0, top + .06), (.62, .36, .22), 'steel', .04, seg=3); box((x, 0, top + .172), (.50, .24, .01), 'black', .003)
    for y, L in ((.34, .42), (-.34, .34)): lathe([(.02, 0), (.024, L * .6), (.05, L * .85), (.095, L)], (4.7, y, top + .10), (1, 0, .04), 'alu', 20, cap=False); box((4.74, y, top - .03), (.10, .05, .28), 'steel', .01)
    for s in (1, -1): tube([(-7.2, s * .95, top - .10), (-7.2, s * .97, top + .0), (3.4, s * .97, top + .0), (3.4, s * .95, top - .10)], .012, 'steel', .04, 7)
    # the end that the cars hang on
    panel(poly([(-W, .98), (W, .98)] + [((W + .005) * math.copysign(abs(math.cos(a)) ** .42, math.cos(a)), ZT - .01 + .37 * math.sin(a) ** .5) for a in np.linspace(.02, math.pi - .02, 25)], .005), lambda u, v: (XB - .03, -u, v), .05, 'coachgreen', .01, .3); box((XB - .07, 0, 2.45), (.12, 1.05, 2.15), 'rubber', .03); box((XB - .135, 0, 2.45), (.02, .78, 1.85), 'black', .006); ladder(XB - .12, 1.12, 1.1, 3.7, along='y', wall=.10)
    box((-7.72, 0, .95), (.14, 2.7, .34), 'steel', .012); coupler(-7.85, -1); [tube([(XB, s * W, .98), (XB, s * W, ZT)], .032, 'coachgreen', 0, 12) for s in (1, -1)]
    cab(); plow()


rad_ = math.radians


def cab():
    """as much of the inside as can be seen from the snow"""
    box((4.56, 0, 2.02), (2.0, 2.80, .06), 'busfloor_', .005); box((3.52, 0, 2.95), (.05, 2.84, 1.9), 'desk', .01); box((4.25, 0, 3.93), (1.40, 2.7, .03), 'coachwall', .005); box((5.00, 0, 3.80), (.50, 2.60, .03), 'coachwall', .005, (0, 27, 0)); box((3.555, 0, 2.95), (.03, .62, 1.75), 'coachgreen', .01)
    for s in (1, -1): box((4.55, s * 1.40, 2.42), (2.0, .03, .72), 'desk', .006); seat(4.25, s * .86, 2.72, .5, .5, head=False, floor=2.05)
    box((5.05, -.88, 2.55), (.42, .85, 1.0), 'desk', .04, (0, -6, 0), 3); box((5.42, 0, 2.62), (.10, 2.6, .30), 'desk', .02); [lathe([(.075, 0), (.08, .012), (.07, .016), (.066, .006), (0, .006)], (4.795, -.62 - i * .19, 2.95), (-1, 0, .12), 'alu', 24, cap=False) for i in range(4)]
    for y, z in ((-.60, 2.72), (-.78, 2.72)): tube([(4.84, y, z), (4.68, y, z + .03), (4.66, y, z + .10)], .013, 'chrome', .02, 8); lathe([(0, .03), (.022, .02), (.026, 0), (.02, -.02), (0, -.026)], (4.66, y, z + .12), (0, 0, 1), 'markred', 14, cap=False)


def plow():
    """a wedge as wide as the train: it lifts the snow and throws it to both sides"""
    HW_, ZH = 1.55, 2.02; f = lambda t, u: Vector((9.95 - 1.75 * abs(t) ** 1.05 - .95 * (1 - math.exp(-2.4 * u)) - .10 * u + .30 * u ** 5 * abs(t), t * (HW_ + .10 * u * abs(t)), .07 + (ZH + .10 * abs(t)) * u)); nt, nu = 56, 26
    T_ = np.linspace(-1, 1, nt + 1); U = np.linspace(0, 1, nu + 1); V = [f(t, u) for t in T_ for u in U]; F = [(i * (nu + 1) + j, (i + 1) * (nu + 1) + j, (i + 1) * (nu + 1) + j + 1, i * (nu + 1) + j + 1) for i in range(nt) for j in range(nu)]
    add(V, F, 'plowred', fix=False); add([v - Vector((.035, 0, 0)) for v in V], [q[::-1] for q in F], 'plowred', fix=False)
    E = [f(t, 1) - Vector((.02, 0, 0)) for t in T_]; tube(E, .035, 'plowred', 0, 10); [tube([f(s, u) - Vector((.02, 0, 0)) for u in U], .03, 'plowred', 0, 10) for s in (1, -1)]; tube([f(0, u) + Vector((-.005, 0, 0)) for u in U], .030, 'plowred', 0, 10)
    for s in (1, -1):          # the steel edge that wears away, bolted on
        q = np.linspace(.0, 1, 21) * s; V = [f(t, u) + Vector((o, 0, 0)) for t in q for u, o in ((-.02, .0), (-.02, .022), (.09, .022), (.10, .0))]; add(V, [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) for i in range(20) for j in range(3)], 'bare')
        for t in np.linspace(.08, .94, 9): bolt(f(t * s, .045) + Vector((.02, 0, 0)), (1, s * .75, .2), .018, 'steel')
        for t in (.34, .68): tube([f(t * s, u) + Vector((.004, 0, 0)) for u in np.linspace(.12, .98, 20)], .012, 'plowred', 0, 6)
        P = [(7.15, .35), (f(s, .14).x - .03, .35)] + [(f(s, u).x - .03, f(s, u).z) for u in np.linspace(.2, .97, 12)] + [(7.15, 1.50)]; plate(P, 'y' if s > 0 else '-y', s * 1.50, .03, 'plowred', .01, .006)
        box((7.45, s * .55, .72), (2.2, .14, .24), 'steel', .015); [box((x, s * .55, .90), (.16, .12, .24), 'steel', .01) for x in (6.45, 7.3)]
    D = [(7.0, -1.46), (f(-1, .75).x - .04, -1.46)] + [(f(t, .75).x - .04, f(t, .75).y) for t in np.linspace(-.9, .9, 13)] + [(f(1, .75).x - .04, 1.46), (7.0, 1.46)]; O = poly(D, .005); panel(O, lambda u, v: (u, v, 1.55), .02, 'steel', .003, .3)


def boxcar():
    old = set(bpy.data.objects); grp('boxcar'); L = 13.4; w = 1.44; Z0, Z1 = 1.18, 3.78; frame(L, 'boxbrown', 1.38, 1.04); X = 6.25; d0, d1 = -1.20, 1.20
    for s in (1, -1):
        O = rect(-X, Z0, X, Z1, .01).difference(rect(d0, Z0 + .10, d1, Z1 - .28, .01)); f = lambda off=0, s=s: (lambda u, v: (-s * u, s * (w + off), v)); panel(O, f(), .04, 'boxbrown', .005, .5)
        for x in np.arange(-X + .06, X, .86):
            if abs(x) > 1.35: box((x, s * (w + .035), (Z0 + Z1) / 2), (.09, .07, Z1 - Z0 - .02), 'boxbrown', .010)
        for z in (Z0 + .05, Z1 - .06): box((0, s * (w + .035), z), (2 * X, .08, .12), 'boxbrown', .012)
        ox = 1.45 if s > 0 else 0; zc = (Z0 + Z1) / 2 - .09; box((ox, s * (w + .105), zc), (2.52, .05, Z1 - Z0 - .30), 'boxbrown', .012); [box((ox, s * (w + .137), Z0 + .30 + i * .47), (2.44, .03, .075), 'boxbrown', .010) for i in range(5)]; [box((ox + q, s * (w + .137), zc), (.08, .03, Z1 - Z0 - .34), 'boxbrown', .010) for q in (-1.2, 1.2)]
        box((1.0, s * (w + .12), Z1 - .20), (5.0, .09, .07), 'steel', .01); box((1.0, s * (w + .12), Z0 + .02), (5.0, .09, .06), 'steel', .01); tube([(ox - 1.02, s * (w + .15), 1.9), (ox - 1.02, s * (w + .20), 1.93), (ox - 1.02, s * (w + .20), 2.35), (ox - 1.02, s * (w + .15), 2.38)], .013, 'steel', .02, 8)
        for t, h, x, z in (('A C L', .28, -4.04, 2.95), ('40318', .25, -4.04, 2.55), ('CAPY 100000', .095, -4.04, 1.75), ('LT WT 46200', .095, -4.04, 1.60), ('ANSEL', .21, 4.56, 3.20), ('COAST', .21, 4.56, 2.92), ('LINE', .21, 4.56, 2.64)): text(t, h, 'railmark', lambda u, v, s=s, x=x, z=z: (x - s * u, s * (w + .0035), z + v))
        for q in (1, -1): ladder(q * 5.72, s * (w + .16), 1.0, 3.75, wall=.17) if q * s > 0 else None
        O2 = rect(-X + .05, Z0 + .1, X - .05, Z1 - .05, .01).difference(rect(d0, Z0 + .1, d1, Z1 - .28, .01)); panel(O2, lambda u, v, s=s: (s * u, s * (w - .062), v), .012, 'plankgrey', .002, .5); [box((x, s * (w - .078), 2.4), (.012, .006, 2.4), 'black', .001) for x in np.arange(-X + .2, X, .22) if abs(x) > 1.25]
    for q in (1, -1):
        for s in (1, -1): box((q * (X - .01), s * (w + .01), (Z0 + Z1) / 2), (.13, .13, Z1 - Z0), 'boxbrown', .015)
        panel(poly([(-w, Z0), (w, Z0), (w, Z1), (0, Z1 + .30), (-w, Z1)], .01), lambda u, v, q=q: (q * X, q * u, v), .04, 'boxbrown', .006, .4); [box((q * (X + .03), 0, Z0 + .3 + i * .50), (.06, 2 * w - .04, .09), 'boxbrown', .012) for i in range(5)]; box((q * (X - .06), 0, 2.45), (.02, 2 * w - .15, 2.4), 'plankgrey', .003)
        tube([(q * (X + .22), -.75 * q + .20 * math.cos(a), 3.35 + .20 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 33)], .016, 'steel', 0, 8) if q < 0 else None; [box((q * (X + .22), -.75 * q, 3.35), (.02, .40, .03), 'steel', .004, (a, 0, 0)) for a in (0, 60, 120)] if q < 0 else None; cyl((q * X, -.75 * q, 3.35), (q * (X + .23), -.75 * q, 3.35), .02, 'steel', 10) if q < 0 else None
    box((0, 0, Z0 + .06), (2 * X - .1, 2 * w - .12, .06), 'plankgrey', .004); 
    V = [(x, y, z) for x in (-X - .10, X + .10) for y, z in ((-w - .10, Z1 - .02), (-w - .10, Z1 + .02), (0, Z1 + .36), (w + .10, Z1 + .02), (w + .10, Z1 - .02))]; add(V, [(1, 6, 7, 2), (2, 7, 8, 3), (0, 5, 6, 1), (3, 8, 9, 4), (4, 9, 5, 0)], 'roofgrey', smooth=False); [add([(V[i][0] + (.004 if i > 4 else -.004), *V[i][1:]) for i in F], [(0, 1, 2, 3, 4)], 'roofgrey', smooth=False) for F in ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5))]          # the ends apart, or the slopes bend their shading
    for x in np.arange(-X + .1, X, .82):
        for s in (1, -1): tube([(x, s * .02, Z1 + .372), (x, s * (w + .09), Z1 + .032)], .018, 'roofgrey', 0, 6)
    for i, y in enumerate((-.19, 0, .19)): box((0, y, Z1 + .47), (2 * X + .3, .17, .03), 'plankgrey', .006)
    for x in np.arange(-6, 6.1, 1.5): box((x, 0, Z1 + .41), (.06, .56, .09), 'steel', .008)
    r = np.random.default_rng(8)          # a few things left in it
    for x, y, a in ((-4.8, .5, 4), (-3.7, .62, -6), (-4.3, -.6, 12)): box((x, y, Z0 + .45), (.9, .7, .70), 'woodraw', .012, (0, 0, a)); [box((x, y, Z0 + .15 + k * .30), (.93, .73, .07), 'woodraw', .006, (0, 0, a)) for k in range(3)]
    for i in range(7): cushion((3.4 + r.uniform(-1.2, 1.4), r.uniform(-.8, .8), Z0 + .22 + .20 * (i // 5)), (.85, .5, .28), (r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0, 180)), 'canvas', tufts=1)
    for o in bpy.data.objects:
        if o not in old: o.data.transform(Matrix.Translation((0, 10, 0)))


def snow_():
    for k, g, (x0, x1, w) in ((0, 'engine', (-7.5, 4.35, .95)), (1, 'boxcar', (-6.2, 6.2, 1.38))):
        top = onto(g); grp('snow_' + g)
        for i in range(3): a, b = x0 + (x1 - x0) * i / 3, x0 + (x1 - x0) * (i + 1) / 3; drift(rough(rect(a - .05, k * 10 - w, b + .05, k * 10 + w, .15), .16, 1.2, i + 7 * k), top, h=.12, seed=i + 5 * k + 2, edge=.25, step=.11)
        if g == 'engine': drift(rough(poly([(5.95, -.75), (6.7, -.62), (7.0, 0), (6.7, .62), (5.95, .75)], .15), .06, 1.5, 4), top, h=.07, seed=9, edge=.16, step=.05); drift(poly([(7.78, -.62), (8.25, -.34), (8.60, 0), (8.25, .34), (7.78, .62)], .05), lambda x, y: (x, y, 1.572), h=.10, seed=12, edge=.12, step=.05)
        z = {'engine': .78, 'boxcar': .90}[g]; icicles([((x0, k * 10 + s * (1.38 if k == 0 else 1.40), z), (x1 - x0 - 1.5, 0, 0), 12, 1.1) for s in (1, -1)] + ([((x0, 10 + s * 1.53, 3.76), (x1 - x0, 0, 0), 13, .8) for s in (1, -1)] if k else [])); [o.__setitem__('group', 'snow_' + g) for o in bpy.data.objects if o['group'] == 'snow']


if __name__ == '__main__':
    reset(); engine(); boxcar(); snow_(); bogie(); B = [o for o in bpy.data.objects if o['group'] == 'bogie']          # the bogies are only here for the pictures: they come from train.py
    for k, g in enumerate(('engine', 'boxcar')):
        for x in BOGIES[g]:
            for o in B: c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); c.data.transform(Matrix.Translation((x, 10 * k - 40, 0)))
    for o in B: bpy.data.objects.remove(o)
    finish('old_train')
