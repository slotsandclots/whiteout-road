"""A small cable ferry for two cars, and a length of cable. z 0 is the water, the deck is at .90, cars drive along x. The cable runs at y 2.90, z 1.60.
The winch hut with its drum is tools/buildings/winch_hut.py (its floor .99 above the water), the banks are the landscape's. A ramp is up at the far end (+x) and down at the near end (-x)."""
from car import *
import weather
weather.TABLE.update({'ferrygreen': ((.030, .075, .060), .50, 0, 0, 1.0, 1.0, 1.0, .4), 'deckplate': ((.075, .075, .078), .55, .4, 0, .4, 1.0, .9, .4), 'ferrywhite': ((.44, .44, .41), .5, 0, 0, .9, .9, .9, .3), 'yellow': ((.55, .30, .015), .5, 0, 0, .8, .7, .8, .2), 'cable': ((.10, .098, .095), .5, .8, 0, 0, .9, .6, .6), 'ringorange': ((.55, .09, .015), .6, 0, 0, 0, 0, .3, .3)})
SETS = {'FerryDeck': (['ferry'], 4096), 'FerryCable': (['cable'], 512)}; PARTS = {'SM_Ferry': ['FerryDeck'], 'SM_Ferry_Cable': ['FerryCable']}
WHEELSETS = (); WHEELS = {}; TRANS = 'SM_Ferry'; SNOW = {'snow': 'SM_Ferry'}; FOLDER = 'Ferry'; MOVE = {'SM_Ferry_Cable': (0, -14, -1.6)}
PAINT = (.03, .075, .06); LOW = 1.1; SEAMS = ((.8, .5), (2.0, .4)); SPRAY = (); LAMPS = []; CABIN = (0, -2.55, 2.5); FLAT = True; GLOW = [((-4.9, 2.2, 3.5), (1, .74, .42)), ((4.9, -2.2, 3.5), (1, .74, .42))]
VIEWS = {'crank': ((-4.2, -1.0, 2.9), (-1.2, 2.4, 1.9), 42), 'house': ((-3.2, 1.6, 2.7), (0, -2.6, 1.9), 40), 'q': ((-13, 7.5, 3.4), (0, 0, .9), 40), 'low': ((-10.5, -5.5, 1.9), (0, 0, 1.2), 34), 'side': ((0, 15, 2.2), (0, 0, 1.0), 40)}
L, W, D = 12.0, 4.6, .90


def ferry():
    grp('ferry'); P = [(-L / 2, D - .06), (L / 2, D - .06), (L / 2, D - .40), (L / 2 - 1.5, -.55), (-L / 2 + 1.5, -.55), (-L / 2, D - .40)]
    for s in (1, -1): plate(P, 'y' if s > 0 else '-y', s * W / 2, .05, 'ferrygreen', .02, .01); box((0, s * (W / 2 + .05), D - .16), (L - .1, .12, .16), 'ferrywhite', .02); [box((x, s * (W / 2 + .02), .28), (.06, .05, .95), 'ferrygreen', .008) for x in np.arange(-4.4, 4.5, 1.1)]
    V = [(x, s * (W / 2 - .02), z) for x, z in P for s in (1, -1)]; n = len(P); add(V, [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(1, n)], 'ferrygreen')
    for i in range(8): box((-L / 2 + .75 + i * 1.5, 0, D - .03), (1.49, W - .02, .06), 'deckplate', .006)
    r = np.random.default_rng(1); V, F = [], []          # raised pattern of the plates, only where wheels run
    for i in range(170):
        for j in range(26):
            for q in (1, -1):
                a = math.radians(45 if (i + j) % 2 else -45); x, y = -L / 2 + .06 + i * .0705, q * (.45 + j * .060); b = len(V); c, s = math.cos(a), math.sin(a)
                for u, v, z in ((-.022, 0, 0), (0, -.007, 0), (.022, 0, 0), (0, .007, 0), (0, 0, .006)): V.append((x + u * c - v * s, y + u * s + v * c, D + z))
                F += [(b, b + 1, b + 4), (b + 1, b + 2, b + 4), (b + 2, b + 3, b + 4), (b + 3, b, b + 4)]
    add(V, F, 'deckplate', smooth=False)
    for s in (1, -1): box((0, s * 1.98, D + .07), (L - .5, .14, .14), 'yellow', .02); box((0, s * .26, D + .004), (L - .3, .10, .006), 'markwhite', .002) if s > 0 else None
    # railings: posts, three rails, a wire mesh of bars
    for s in (1, -1):
        y = s * (W / 2 - .10)
        for z in (.45, .80, 1.12):        # open where the wheelhouse has its door
            for a, b in ([(-L / 2 + .15, L / 2 - .15)] if s > 0 else [(-L / 2 + .15, -.74), (0, L / 2 - .15)]): tube([(a, y, D + z), (b, y, D + z)], .024 if z > 1 else .016, 'ferrywhite', n=9)
        if s < 0: box((-.74, y, D + .56), (.06, .06, 1.12), 'ferrywhite', .008)
        for x in np.linspace(-L / 2 + .15, L / 2 - .15, 11): box((x, y, D + .56), (.06, .06, 1.12), 'ferrywhite', .008); box((x, y, D + .01), (.14, .14, .02), 'ferrywhite', .004)
        tyre = [box, None]
        for x in (-4.6, -1.6, 1.6, 4.6): lathe([(.17, -.07), (.28, -.09), (.31, -.05), (.31, .05), (.28, .09), (.17, .07), (.16, 0), (.17, -.07)], (x, s * (W / 2 + .20), .46), (0, 1, 0), 'rubber', 36, cap=False); tube([(x - .05, s * (W / 2 + .12), .60), (x, s * (W / 2 + .05), D + .02)], .012, 'rope'); tube([(x + .05, s * (W / 2 + .12), .60), (x, s * (W / 2 + .05), D + .02)], .012, 'rope')
    # ramps: down at -x, up at +x
    def ramp(q, a):
        old = set(bpy.data.objects); box((1.2, 0, -.03), (2.4, W - .9, .06), 'deckplate', .008); [box((1.2, y, -.10), (2.35, .07, .10), 'steel', .01) for y in np.linspace(-1.7, 1.7, 6)]; [box((.3 + i * .3, 0, .012), (.04, W - 1.1, .025), 'steel', .005) for i in range(7)]; box((2.38, 0, -.02), (.12, W - .9, .03), 'yellow', .006); [cyl((0, y - .12, -.04), (0, y + .12, -.04), .045, 'steel', 14) for y in (-1.6, -.5, .5, 1.6)]
        M = Matrix.Translation((q * L / 2, 0, D)) @ Matrix.Scale(q, 4, (1, 0, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Y'); tip = M @ Vector((2.2, 0, 0))
        for o in bpy.data.objects:
            if o not in old:
                o.data.transform(M)
                if q < 0: o.data.flip_normals()
        for s in (1, -1):
            top = Vector((q * (L / 2 - .55), s * 1.95, D + 2.1)); box((top.x, top.y, D + 1.05), (.12, .12, 2.1), 'yellow', .01); tube([top, (tip.x, s * 1.75, tip.z + .03)], .012, 'bare', n=6); cyl(top + Vector((0, -.09, 0)), top + Vector((0, .09, 0)), .09, 'steel', 20, .01)
        box((q * (L / 2 - .55), 0, D + 2.1), (.10, 3.9, .12), 'yellow', .01)
    ramp(-1, 12); ramp(1, -62)
    # wheelhouse on the side, over the edge
    y0 = -W / 2 - .28; box((0, y0 - .38, D - .04), (1.6, 1.24, .08), 'steel', .01); [tube([(x, y0 - .8, D - .06), (x, -W / 2, .10)], .035, 'steel') for x in (-.6, .6)]
    for s in (1, -1):
        for x in (-.75, .75): box((x, y0 - .38 + s * .52, D + 1.12), (.09, .09, 2.24), 'ferrywhite', .01)
        o = rect(-.72, D, .72, D + 2.2, .01); w = rect(-.60, D + 1.05, .60, D + 1.85, .05); f = lambda off, s=s: (lambda u, v: (-s * u, y0 - .38 + s * (.54 + off), v))
        if s > 0: w = rect(-.58, D + 1.05, .02, D + 1.85, .05); dr = rect(.12, D + .06, .68, D + 2.0, .04); o = o.difference(dr); dw = rect(.20, D + 1.05, .60, D + 1.85, .05); panel(dr.buffer(-.006).difference(dw), f(-.012), .03, 'ferrygreen', .006, .3); pane(dw, lambda off, f=f: f(off - .012), w=.018, body='ferry'); handle(-.17, y0 - .38 + .55, D + 1.0, .10, 'bare')
        panel(o.difference(w), f(0), .03, 'ferrywhite', .005, .3); pane(w, f, w=.018, body='ferry'); w2 = rect(-.40, D + 1.05, .40, D + 1.85, .05); g = lambda off, s=s: (lambda u, v: (s * (.77 + off), y0 - .38 + s * u, v)); panel(rect(-.50, D, .50, D + 2.2, .01).difference(w2), g(0), .03, 'ferrywhite', .005, .3); pane(w2, g, w=.018, body='ferry')
    box((0, y0 - .38, D + 2.28), (1.85, 1.36, .10), 'ferrygreen', .03, seg=3); box((0, y0 - .38, D + .02), (1.4, 1.0, .03), 'woodraw', .004); box((.42, y0 - .72, D + .55), (.40, .30, 1.0), 'ferrygreen', .02); [tube([(.32 + i * .10, y0 - .70, D + 1.05), (.32 + i * .10, y0 - .66 + .04 * i, D + 1.28)], .010, 'chrome') for i in range(3)]; [lathe([(0, .03), (.02, .02), (.022, 0)], (.32 + i * .10, y0 - .66 + .04 * i, D + 1.27), (0, 0, 1), 'markred' if i else 'plastic', 14, cap=False) for i in range(3)]; seat(-.35, y0 - .40, D + .62, .42, .40, head=False, floor=D + .03)
    grp('trans'); lathe([(0, -.05), (.05, -.04), (.07, 0), (.06, .03)], (0, y0 - .38, D + 2.18), (0, 0, 1), 'lamplit', 18, cap=False); grp('ferry')
    # lamp posts
    for x, s in ((-4.9, 1), (4.9, -1)): y = s * (W / 2 - .10); tube([(x, y, D + 1.1), (x, y, D + 2.75), (x, y - s * .30, D + 2.95), (x, y - s * .42, D + 2.88)], .03, 'ferrywhite', .15, 10); lathe([(.03, .10), (.06, .08), (.15, 0), (.14, -.005)], (x, y - s * .44, D + 2.78), (0, 0, 1), 'ferrygreen', 28, cap=False); grp('trans'); lathe([(0, -.05), (.05, -.03), (.06, .02)], (x, y - s * .44, D + 2.79), (0, 0, 1), 'lamplit', 16, cap=False); grp('ferry')
    # rollers that hold the cable, on the +y side
    for x in (-L / 2 + .5, 0, L / 2 - .5):
        box((x, W / 2 + .30, 1.30), (.30, .70, .08), 'steel', .01); box((x, W / 2 + .49, 1.45), (.26, .05, .50), 'steel', .01); tube([(x, W / 2 + .55, 1.28), (x, W / 2 + .04, .55)], .03, 'steel')
        for z in (1.60 - .075, 1.60 + .075): lathe([(.055, -.06), (.055, -.045), (.035, -.02), (.035, .02), (.055, .045), (.055, .06)], (x, W / 2 + .60 - 0, z), (0, 1, 0), 'bare', 22) if False else lathe([(.07, -.05), (.07, -.04), (.055, -.015), (.055, .015), (.07, .04), (.07, .05)], (x, 2.90, z), (0, 1, 0), 'bare', 24)
    # the crank on the rail: a drum that takes up the cable, turned by hand
    X = -1.45; Y = W / 2 - .02; Z = D + 1.32
    for a in (-.32, .32): plate([(Y - .16, D + .1), (Y + .16, D + .1), (Y + .07, Z + .09), (Y - .07, Z + .09)], 'x', X + a, .02, 'ferrygreen', .02, .003)
    cyl((X - .52, Y, Z), (X + .40, Y, Z), .024, 'bare', 16); cyl((X - .29, Y, Z), (X + .29, Y, Z), .085, 'steel', 28, .004); [lathe([(.085, -.008), (.19, -.008), (.19, .008), (.085, .008)], (X + q, Y, Z), (1, 0, 0), 'steel', 36) for q in (-.27, .27)]
    tube([(X - .24 + .48 * i / 150, Y + .103 * math.cos(i * .42), Z + .103 * math.sin(i * .42)) for i in range(151)], .017, 'cable', 0, 7); tube([(X + .1, Y + .10, Z), (X + .1, 2.80, 1.66), (X + .4, 2.90, 1.62)], .017, 'cable', .05, 7)
    lathe([(.03, -.012), (.21, -.012), (.215, 0), (.21, .012), (.03, .012)], (X + .36, Y, Z), (1, 0, 0), 'yellow', 40); [box((X + .36, Y + .22 * math.cos(a), Z + .22 * math.sin(a)), (.02, .022, .018), 'yellow', .002, (math.degrees(a), 0, 0)) for a in np.arange(26) * 2 * math.pi / 26]
    box((X - .50, Y - .13, Z - .13), (.022, .40, .045), 'yellow', .005, (45, 0, 0)); cyl((X - .50, Y - .26, Z - .26), (X - .74, Y - .26, Z - .26), .02, 'woodraw', 16, .004)
    # sign, life ring, bell
    y = W / 2 - .10; box((1.2, y - .04, D + 1.42), (1.15, .03, .52), 'ferrywhite', .008)
    for s in (1, -1): text('TWO CARS', .15, 'markdark', lambda u, v, s=s: (1.2 - s * u, y - .04 + s * .0162, D + 1.53 + v)); text('STAY IN YOUR CAR', .10, 'markred', lambda u, v, s=s: (1.2 - s * u, y - .04 + s * .0162, D + 1.32 + v))
    [box((x, y - .02, D + 1.2), (.04, .04, .3), 'steel', .005) for x in (.75, 1.65)]; q = [(.26 + .055 * math.cos(a), .055 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)]; lathe(q, (-2.6, y - .10, D + .75), (0, 1, 0), 'ringorange', 48, cap=False)
    for i in range(4): a = i * math.pi / 2 + .78; c = Vector((-2.6 + .26 * math.cos(a), y - .10, D + .75 + .26 * math.sin(a))); t = Vector((-math.sin(a), 0, math.cos(a))); lathe([(.060, -.035), (.060, .035)], c, t, 'ferrywhite', 18, cap=False)
    lathe([(0, .12), (.03, .12), (.05, .09), (.065, .03), (.09, 0), (.085, -.004), (.05, .03)], (.72, y0 + .30, D + 1.75), (0, 0, 1), 'bare', 28, cap=False); tube([(.75, y0 + .16, D + 1.9), (.72, y0 + .30, D + 1.9)], .012, 'steel')
    tube([(-L / 2 + .15, -1.9, D + .9), (-L / 2 + .12, 0, D + .74), (-L / 2 + .15, 1.9, D + .9)], .016, 'yellow', 1.0, 8)


def cable():
    """30 m of it, to be laid end to end: a mesh of its own, because it stays where it is while the ferry moves"""
    grp('cable'); n = 6; q = [(math.cos(a) * (.018 + .002 * math.cos(6 * a)), math.sin(a) * (.018 + .002 * math.cos(6 * a))) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]; k = 160; V = []
    for i in range(k + 1): x = -15 + 30 * i / k; t = x * 9; V += [(x, 14 + a * math.cos(t) - b * math.sin(t), 1.60 + a * math.sin(t) + b * math.cos(t)) for a, b in q]
    m = len(q); add(V, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(k) for j in range(m)], 'cable')


def snow():
    top = onto('ferry'); grp('snow'); y0 = -W / 2 - .66
    drift(rough(rect(-.85, y0 - .60, .85, y0 + .60, .08), .06, 2, 1), lambda x, y: (x, y, D + 2.33), h=.14, seed=1, edge=.16, step=.05)
    for s in (1, -1): drift(rough(rect(-5.6, s * 1.62 - .30, 5.6, s * 1.62 + .30, .2), .16, 1.4, 2 + s), lambda x, y: (x, y, D + .004), h=.13, seed=3 + s, edge=.22, step=.07); icicles([((-5.5, s * (W / 2 + .10), D - .24), (11, 0, 0), 26, 1.1)], seed=4 + s)
    drift(rough(rect(-4.6, -.42, 4.8, .42, .2), .22, 1.2, 7), lambda x, y: (x, y, D + .004), h=.07, seed=8, edge=.22, step=.07)


if __name__ == '__main__': reset(); ferry(); cable(); snow(); finish('ferry')
