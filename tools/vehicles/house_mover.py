"""A lorry that moves houses, and the long low trailer under the house: two steel beams on many small wheels. The house itself belongs to the buildings (tools/buildings/house_moved.py).
The lorry drives to +x with its origin between its axles, the trailer's origin is on the road under the middle of the house. The house stands with its underside at 1.05 m, at most 8.4 x 4.9 m.
Behind the lorry the trailer goes at x -7.6. The nose is the school bus's: the same maker."""
from car import *
import weather, school_bus as B
weather.TABLE.update({'beam': ((.30, .10, .012), .55, 0, 0, 1.0, 1.0, 1.0, .3), 'timber': ((.17, .105, .055), .88, 0, 0, 0, 0, .5, 1.6)})
B.X1 = 3.22; X1, FA, R = B.X1, B.FA, B.R; RA = (-.55, -1.75); TX = -7.6; TW = (TX - .9, TX - 1.75, TX - 2.6)
SETS = {'MoverTruck': (['body'], 4096), 'MoverTrailer': (['trailer'], 2048), 'MoverWheel': (['wheel'], 512), 'MoverSmall': (['twheel'], 512)}
PARTS = {'SM_Mover_Truck': ['MoverTruck', 'MoverWheel'], 'SM_Mover_Trailer': ['MoverTrailer', 'MoverSmall']}; WHEELSETS = ('MoverWheel', 'MoverSmall'); WHEELS = {'wheel': [(FA, 1.04), (RA[0], 1.04), (RA[1], 1.04)], 'twheel': [(x, 2.02) for x in TW]}
TRANS = 'SM_Mover_Truck'; SNOW = {'snow': 'SM_Mover_Truck'}; FOLDER = 'HouseMover'; MOVE = {'SM_Mover_Trailer': (-TX, 0, 0)}
PAINT = (.19, .022, .018); WEAR = .7; LOW = 1.7; SEAMS = ((1.62, .35), (1.0, .3), (2.52, .30)); SPRAY = ((3.45, 1.9, 1.3), (-1.2, 1.8, 1.3), (5.0, .9, 1.0))
LAMPS = [(5.12, .84, 1.12)]; CABIN = (2.4, 0, 2.5); FLAT = True; GLOW = [((2.55, 0, 3.02), (1, .36, .03))]
VIEWS = {'roof': ((5.4, 3.6, 4.2), (2.3, 0, 2.7), 45), 'q': ((12.5, 7.4, 1.9), (1.2, 0, 1.5), 46), 'all': ((13, 15, 3.4), (-3.4, 0, 1.2), 38), 'back': ((-18.5, 7.0, 2.2), (-7, 0, 1.0), 42), 'side': ((1.6, 13, 1.7), (1.6, 0, 1.5), 48)}


def cab():
    grp('body'); XB, HW, ZR = 1.72, 1.14, 2.62
    ys = lambda x, z: HW - .10 * max(0, (z - 1.75) / .9) ** 1.6; S_ = lambda off: side(ys, off)
    for s in (1, -1):
        old = set(bpy.data.objects); D = P2([(2.02, .98), (3.08, .98), (3.08, 1.70), (2.92, 2.44), (2.02, 2.44)], .06); W = P2([(2.10, 1.72), (2.99, 1.72), (2.86, 2.38), (2.10, 2.38)], .06)
        panel(P2([(XB, .80), (X1, .80), (X1, 1.7), (X1 - .08, ZR), (XB, ZR)], .03).difference(D.buffer(.006)), S_(0), .035, 'paint', .006, .12); panel(D.buffer(-.004).difference(W), S_(.004), .035, 'paint', .010, .12); pane(W, S_, w=.022)
        o = [(X1 - .02, .80), (X1 - .02, .97), (2.0, .97), (2.0, .80)]; handle(2.18, ys(0, 1.45) + .012, 1.45); box((2.55, HW + .03, .66), (.95, .26, .04), 'alu', .008); box((2.55, HW - .02, .74), (1.0, .10, .20), 'steel', .02); tube([(1.88, ys(0, 1.2) + .03, 1.2), (1.88, ys(0, 1.2) + .09, 1.25), (1.88, ys(0, 2.2) + .09, 2.2), (1.88, ys(0, 2.2) + .03, 2.25)], .013, 'chrome', .03, 8)
        text('GRANITE HILL', .15, 'markwhite', lambda u, v, s=s: (2.55 - s * u, ys(0, 1.30 + v) + .0062, 1.30 + v)); text('HOUSE MOVERS', .105, 'markwhite', lambda u, v, s=s: (2.55 - s * u, ys(0, 1.14 + v) + .0062, 1.14 + v))
        if s < 0:
            for o in [o for o in bpy.data.objects if o not in old]: o.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); o.data.flip_normals()
        tube([(X1 - .05, s * 1.12, 2.36), (X1 + .30, s * 1.40, 2.36), (X1 + .30, s * 1.40, 1.72), (X1 - .05, s * 1.14, 1.66)], .014, 'chrome', .06, 8); box((X1 + .30, s * 1.40, 2.06), (.05, .20, .42), 'chrome', .02, (0, 0, s * -12)); box((X1 + .27, s * 1.395, 2.06), (.006, .17, .37), 'mirror', .002, (0, 0, s * -12))
        cyl((XB - .22, s * .92, .95), (XB - .22, s * .92, 3.35), .065, 'chrome', 24, .004); cyl((XB - .22, s * .92, 1.3), (XB - .22, s * .92, 2.5), .10, 'bare', 24, .01); lathe([(0, .0), (.058, .002)], (XB - .22, s * .92, 3.352), (0, 0, 1), 'black', 18, cap=False)
    # back wall with a small window; roof; windscreen
    O = poly([(-1.13, .80), (1.13, .80), (1.12, 1.75), (1.03, ZR), (-1.03, ZR), (-1.12, 1.75)], .04); w = rect(-.55, 1.80, .55, 2.36, .06); f = lambda off=0: (lambda u, v: (XB - off, -u, v)); panel(O.difference(w), f(), .035, 'paint', .008, .2); pane(w, f, w=.02)
    dome(XB - .02, X1 + .06, HW - .10, ZR - .02, .30, 'paint', .14, .45, crown=.03); g = lambda y, z, off=0: (X1 + .02 - .10 * max(0, z - 1.62) + .06 * (1 - (y / 1.1) ** 2) + off, y, z); O = poly([(-1.12, 1.0), (1.12, 1.0), (1.12, 1.7), (1.03, 2.62), (.9, 2.72), (-.9, 2.72), (-1.03, 2.62), (-1.12, 1.7)], .05); P = [poly([(s * .03, 1.66), (s * 1.03, 1.66), (s * .95, 2.46), (s * .03, 2.46)], .06) for s in (1, -1)]
    for p in P: O = O.difference(p)
    panel(O, g, .04, 'paint', .008, .10)
    for p in P: pane(p, lambda off: (lambda y, z: g(y, z, off)), w=.02)
    for s in (1, -1): wiper(g(s * .85, 1.72), g(s * .20, 1.80), g(s * .45, 1.60, .04))
    for y in (-.75, -.38, 0, .38, .75): box((X1 - .14, y, 2.885), (.10, .09, .05), 'amber', .02, seg=3)
    box((2.55, 0, 2.95), (.30, 1.35, .05), 'steel', .01); [lathe([(.09, 0), (.09, .10), (.07, .14), (0, .15)], (2.55, y, 2.975), (0, 0, 1), 'amber', 24, cap=False) for y in (-.52, .52)]; box((2.55, 0, 3.10), (.05, 1.5 - .75, .20), 'amberpaint', .008) if False else None
    box((X1 + .06 - .10, 0, 2.70), (.02, .01, .01), 'paint', .001)
    # inside
    box((2.42, 0, 1.0), (1.38, 2.16, .05), 'rubber', .005); seat(2.30, .58, 1.66, .50, .62, floor=1.02); seat(2.30, -.50, 1.66, .72, .62, head=False, floor=1.02); dashboard(3.02, 1.05, 1.62, .58, 1.02, wx=2.90, deep=.18); tube([(2.62, .05, 1.02), (2.76, .10, 1.60)], .012, 'chrome'); lathe([(0, 0), (.026, .008), (.028, .03), (0, .05)], (2.76, .10, 1.59), (.2, .05, 1), 'plastic', 16, cap=False)


def chassis():
    grp('body')
    for s in (1, -1): box((1.25, s * .42, .80), (7.3, .08, .26), 'steel', .01); box((1.25, s * .47, .92), (7.3, .10, .015), 'steel', .003); box((1.25, s * .47, .68), (7.3, .10, .015), 'steel', .003)
    for x in (FA, *RA): cyl((x, -1.0, R), (x, 1.0, R), .07, 'steel', 14); lathe([(0, -.2), (.16, -.12), (.18, 0), (.16, .12), (0, .2)], (x, 0, R), (0, 1, 0), 'steel', 20, cap=False)
    for x in RA:
        for s in (1, -1): lathe([(.30, -.12), (.44, -.13), (.475, -.10), (.48, 0), (.475, .10), (.44, .13), (.30, .12)], (x, s * .72, R), (0, 1, 0), 'rubber', 44, cap=False); lathe([(.30, -.11), (.26, 0), (.30, .11)], (x, s * .72, R), (0, 1, 0), 'rim', 36, cap=False)
    for s in (1, -1):
        cyl((.35, s * .86, .72), (1.45, s * .86, .72), .27, 'alu', 40, .03); [tube([(x, s * .86 + .277 * math.cos(a), .72 + .277 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 41)], .010, 'steel', 0, 6) for x in (.55, 1.25)]; lathe([(.05, 0), (.05, .03), (0, .035)], (1.2, s * .95, .98), (0, s * .35, 1), 'chrome', 18, cap=False)
        for x in RA: V = []; n = 16; [V.extend([(x + .56 * math.cos(a), s * y, R + .02 + .56 * math.sin(a)) for y in (.60, 1.20)]) for a in np.radians(np.linspace(35, 145, n + 1))]; add(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], 'black', fix=False).modifiers.new('s', 'SOLIDIFY').thickness = .012
        box((-2.36, s * .95, .52), (.015, .46, .52), 'rubber', .003); box((-2.38, s * .80, .84), (.05, .34, .12), 'steel', .01); [lamp((-2.41, s * (.80 + d), .84), .042, m, .02) if False else box((-2.408, s * (.80 + d), .84), (.012, .10, .08), m, .003) for d, m in ((.10, 'markred'), (-.06, 'amberpaint'))]
    box((-1.15, 0, .96), (1.5, 1.0, .05), 'steel', .01); lathe([(0, .06), (.46, .06), (.48, .04), (.48, 0)], (-1.15, 0, .98), (0, 0, 1), 'hitch', 44, cap=False); box((1.0, 0, 1.0), (.95, 1.7, .05), 'alu', .006)          # turntable, deck plate behind the cab
    box((4.1, 0, .95), (1.5, .8, .5), 'steel', .05); [tube([(1.45, y, 1.55), (1.2, y * 1.2, 1.15), (.4, y * 1.3, 1.10), (-.5, y, 1.34), (-1.0, e, 1.42), (-1.25, e, 1.31)], .018, m, .2, 8) for y, m, e in ((-.14, 'markred', -.30), (0, 'plastic', .27), (.14, 'oxygen', .33))]
    box((1.42, 0, 1.45), (.10, .70, 1.0), 'steel', .02)          # board with tools and chain
    for i in range(7): tube([(1.35, -.30 + i * .09, 1.88), (1.33, -.30 + i * .09, 1.35 - .05 * (i % 3)), (1.35, -.26 + i * .09, 1.88)], .010, 'bare', .02, 6)


def ibeam(a, b, h, w, m, t=.018):
    a, b = Vector(a), Vector(b); d = b - a; k = d.length; P = []
    for c, s in (((0, 0, h / 2 - t / 2), (k, w, t)), ((0, 0, -h / 2 + t / 2), (k, w, t)), ((0, 0, 0), (k, t, h - 2 * t))): o = box(c, s, m, .004); o.data.transform(Matrix.Translation((a + b) / 2) @ Vector((1, 0, 0)).rotation_difference(d.normalized()).to_matrix().to_4x4()); P.append(o)
    return P


def trailer():
    grp('trailer'); z = 1.05 - .19; x0, x1 = TX - 4.5, TX + 4.4
    for s in (1, -1):
        ibeam((x0, s * 1.5, z), (x1, s * 1.5, z), .38, .20, 'beam'); [box((x, s * 1.5, z), (.014, .18, .34), 'beam', .003) for x in np.arange(x0 + .4, x1, 1.05)]
        ibeam((x1 - .15, s * 1.5, z + .02), (-1.75, s * .34, 1.24), .26, .16, 'beam'); text('GRANITE HILL  7', .20, 'markwhite', lambda u, v, s=s: (TX + 2.2 - s * u, s * 1.5105, z + v)); box((-1.35, s * .30, 1.22), (.95, .12, .20), 'beam', .01)
        tube([(x1 - .2, s * 1.3, z + .1), (-2.6, s * .50, 1.30), (-1.0, s * .2, 1.42), (.6, s * .16, 1.36), (1.38, s * .16, 1.30)], .016, 'plastic' if s > 0 else 'markred', .3, 7)
    for x in (x0 + .25, TX - 3.3, TX - 1.2, TX + .9, TX + 2.7, x1 - .25): ibeam((x, -1.9 if abs(x - TX) < 4 else -1.6, z - .02), (x, 1.9 if abs(x - TX) < 4 else 1.6, z - .02), .22, .14, 'beam') if not any(abs(x - t) < .5 for t in TW) else None
    box((-1.2, 0, 1.13), (1.3, .72, .06), 'steel', .01); cyl((-1.15, 0, .95), (-1.15, 0, 1.12), .045, 'steel', 14)
    for x in TW:          # small wheels in pairs under rocking arms
        cyl((x, -2.0, .40), (x, 2.0, .40), .05, 'steel', 14)
        for s in (1, -1): lathe([(.24, -.10), (.36, -.115), (.395, -.09), (.40, 0), (.395, .09), (.36, .115), (.24, .10)], (x, s * 1.02, .40), (0, 1, 0), 'rubber', 40, cap=False); lathe([(.24, -.09), (.20, 0), (.24, .09)], (x, s * 1.02, .40), (0, 1, 0), 'rim', 32, cap=False)
    for s in (1, -1): box(((TW[0] + TW[2]) / 2, s * 1.5, .52), (2.5, .16, .20), 'steel', .02); [box((x, s * 1.5, .60), (.22, .24, .20), 'steel', .02) for x in TW]
    r = np.random.default_rng(6)
    for x in (TX - 3.9, TX - 1.35 + .7, TX + .2, TX + 1.8, TX + 3.6): box((x, 0, .995), (.20, 4.3 + r.uniform(-.2, .2), .10), 'timber', .008, (0, 0, r.uniform(-1.2, 1.2)))          # sleepers across, the house rests on them
    ibeam((x0 - .02, -1.7, .82), (x0 - .02, 1.7, .82), .16, .12, 'beam'); P = rect(-1.35, .92, 1.35, 1.20, .01) if False else None; box((x0 - .10, 0, .60), (.03, 2.5, .30), 'amberpaint', .006); text('OVERSIZE LOAD', .25, 'markdark', lambda u, v: (x0 - .1165, -u, .60 + v))
    for s in (1, -1): box((x0 - .10, s * 1.5, .82), (.03, .30, .12), 'markred', .004); tube([(x0, s * 1.68, .85), (x0, s * 1.95, .95), (x0, s * 1.95, 1.55)], .012, 'steel', .05, 7); box((x0, s * 2.02, 1.42), (.006, .30, .28), 'flag', .001, (6, 0, 0))


def snow():
    top = onto('body'); grp('snow'); drift(rough(rect(1.80, -.92, 3.02, .92, .15), .07, 1.8, 1).difference(Point(2.55, -.52).buffer(.17)).difference(Point(2.55, .52).buffer(.17)), top, h=.13, seed=1, edge=.2, step=.05); drift(poly([(3.62, -.60), (3.95, -.58), (4.2, -.1), (4.0, .3), (4.35, .52), (3.62, .60)], .08), top, h=.07, seed=2, edge=.12, step=.04)
    for s in (1, -1): drift(rect(3.60, s * .98 - .13, 4.45, s * .98 + .13, .08), top, h=.05, seed=3, edge=.07, step=.04)
    drift(rough(rect(.60, -.80, 1.36, .80, .1), .08, 2, 5), lambda x, y: (x, y, 1.026), h=.10, seed=5, edge=.12, step=.05); icicles([((5.13, -1.0, .49), (0, 2.0, 0), 6, .8), ((2.1, 1.16, .62), (.9, 0, 0), 4, .8), ((2.1, -1.16, .62), (.9, 0, 0), 4, .8)])


if __name__ == '__main__': reset(); cab(); B.nose(); chassis(); trailer(); wheel('wheel', FA, 1.04, R, .27); wheel('twheel', TW[0], 2.02, .40, .22); snow(); finish('house_mover')
