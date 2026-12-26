"""A school bus with a long nose, its door folded open and its lamps on inside. No real maker's shape or badge.
Driver's hips .  x 2.55, y .62, z 1.62. Bench rows from x 1.55 to -4.1 every .72. The door is on the right (-Y)."""
from car import *
import weather
weather.TABLE.update({'busblack': ((.012, .012, .013), .45, 0, 0, .8, .45, .9, .1), 'benchgreen': ((.030, .055, .042), .48, 0, 0, .15, 0, .2, .4), 'ceil': ((.42, .43, .40), .45, 0, 0, .1, .15, .15, .1), 'busfloor': ((.030, .030, .032), .8, 0, 0, 0, 0, .8, .5), 'stopred': ((.45, .010, .010), .4, 0, 0, .3, .2, .6, 0)})
SETS = {'BusBody': (['body'], 4096), 'BusInside': (['inside'], 2048), 'BusWheel': (['wheel'], 512)}
WHEELSETS = ('BusWheel',); WHEELS = {'wheel': [(3.95, 1.04), (-2.70, 1.04)]}
PARTS = {'SM_Bus_Body': ['BusBody', 'BusWheel'], 'SM_Bus_Inside': ['BusInside']}; TRANS = 'SM_Bus_Trans'; SNOW = {'snow': 'SM_Bus_Snow'}; FOLDER = 'SchoolBus'
PAINT = (.72, .330, .008); WEAR = .55; DIRT = 1.0; LOW = 1.7
SEAMS = ((1.62, .35), (1.18, .25), (2.52, .30), (.80, .12)); SPRAY = ((3.45, 1.9, 1.3), (-3.2, 1.7, 1.4), (5.0, .9, 1.0))
LAMPS = [(5.12, .84, 1.12)]; CABIN = (-1.2, 0, 2.62); GLOW = [((x, 0, 2.62), (1, .74, .42)) for x in (2.2, 1.0, -3.2)] + [((3.30, .8, 2.98), (1, .04, .02)), ((3.30, -.8, 2.98), (1, .04, .02))]
VIEWS = {'lamps': ((8.6, 2.6, 1.5), (4.6, .3, 1.15), 45), 'note': ((1.9, 1.0, 2.05), (2.98, .62, 1.62), 40), 'q': ((11.5, 6.6, 1.7), (1.0, .2, 1.55), 48), 'door': ((8.4, -6.8, 1.7), (1.4, -.4, 1.6), 46), 'back': ((-11.6, 5.4, 1.8), (-1.8, 0, 1.6), 46), 'side': ((-.2, 17, 1.7), (-.2, 0, 1.6), 50), 'inside': ((3.0, -.25, 2.35), (-3, 0, 1.75), 20), 'nose': ((7.6, 3.6, 1.8), (4.0, .3, 1.35), 42)}
HW = 1.20; X0, X1 = -4.95, 3.22; FL = 1.02; RF = 2.62; FA, RA, R = 3.95, -2.70, .48


def ys(x, z): return HW - (.035 * ((1.6 - z) / .9) ** 2 if z < 1.6 else .11 * max(0, (z - 1.75) / .9) ** 1.6)
S_ = lambda off: side(ys, off)
WINS = [(-4.72 + i * .725, -4.72 + i * .725 + .655) for i in range(10)]      # the last ends where the door begins


def shell():
    grp('body'); ra = disc(RA, R + .04, .62); D = (2.42, 3.10)
    for s in (1, -1):
        old = set(bpy.data.objects); W = [P2([(a, 1.74), (b, 1.74), (b, 2.42), (a, 2.42)], .05) for a, b in WINS]
        O = P2([(X0, .66), (X1, .66), (X1, RF), (X0, RF)], .02).difference(ra)
        if s > 0: W.append(P2([(2.50, 1.62), (3.10, 1.62), (3.10, 2.42), (2.50, 2.42)], .05))
        else: O = O.difference(P2([(D[0], .5), (D[1], .5), (D[1], 2.50), (D[0], 2.50)], .03))
        for w in W: O = O.difference(w)
        panel(O, S_(0), .035, 'paint', .006, .16)
        for w in W: pane(w, S_, w=.022); x0, _, x1, _ = w.bounds; panel(rect(x0 + .02, 2.06, x1 - .02, 2.10, .008), S_(.002), .018, 'alu', .004, .2)
        # black rub rails, lap seams, rivets
        for z, h in ((1.60, .055), (1.24, .055), (.84, .055)):
            for a, b in ((X0 + .01, D[0] - .02 if s < 0 else X1 - .02),) if z > 1.2 else ((X0 + .01, RA - .63), (RA + .63, D[0] - .02 if s < 0 else X1 - .02)):
                xs = np.linspace(a, b, 20); V = [(x, ys(x, z + dz) + o, z + dz) for x in xs for dz, o in ((-h, .002), (-h * .7, .022), (h * .7, .022), (h, .002))]; add(V, [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) for i in range(19) for j in range(3)], 'busblack')
        for i in range(12): x = X0 + .08 + i * .725; panel(rect(-x - .006, .70, -x + .006, 1.72, .002), S_(.0015), .003, 'steel', .001, .3) if abs(x - RA) > .63 and not (s < 0 and x > D[0]) else None
        for x in np.arange(X0 + .06, 3.15, .145): lathe([(0, .004), (.006, .003), (.008, 0)], (x, ys(x, 2.52) + .001, 2.52), (0, 1, 0), 'paint', 7, cap=False)
        tube([(RA + .625 * math.cos(a), ys(0, R + .04 + .6 * math.sin(a)) + .004, R + .04 + .625 * math.sin(a)) for a in np.radians(np.linspace(2, 178, 34))], .022, 'busblack', .0001, 8); arch(RA, R + .04, .63, .55, HW - .02)
        tube([(X0, ys(0, RF) - .008, RF), (X1, ys(0, RF) - .008, RF)], .022, 'paint', n=10); tube([(X0 + .005, ys(0, .7) - .01, .66), (X0 + .005, ys(0, 1.6), 1.6), (X0 + .005, ys(0, RF) - .01, RF)], .03, 'paint', .1, 12)
        for x in (X0 + .3, -.9, X1 - .25): box((x, ys(x, 2.56) + .008, 2.565), (.10, .03, .05), 'amber', .01)
        text('PINEGATE COUNTY SCHOOLS', .165, 'busblack', lambda u, v, s=s: (-1.0 - s * u, ys(0, 1.42 + v) + .0045, 1.42 + v)); text('19', .20, 'busblack', lambda u, v, s=s: (.72 - s * u, ys(0, 1.42 + v) + .0045, 1.42 + v)); text('19', .16, 'busblack', lambda u, v, s=s: (-4.6 - s * u, ys(0, 1.03 + v) + .0045, 1.03 + v))
        if s < 0:
            for o in [o for o in bpy.data.objects if o not in old]: o.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); o.data.flip_normals()
    dome(X0, X1 + .02, HW - .105, RF - .01, .34, 'paint', .10, .42, crown=.03); grp('inside'); dome(X0 + .05, X1 - .02, HW - .16, RF - .03, .28, 'ceil', .10, .42, crown=.03).data.flip_normals(); grp('body')
    for x in (-3.3, .9): box((x, 0, 3.0), (.62, .62, .07), 'paint', .03)          # hatches
    for x in np.arange(X0 + .73, X1 - .2, .725):          # roof bows
        tube([(x, (HW - .10) * math.cos(a) ** .42 if a < 1.56 else 0, RF + .012 + .352 * math.sin(a) ** .55) for a in np.linspace(0, 1.55, 14)] , .012, 'paint', 0, 6); tube([(x, -(HW - .10) * math.cos(a) ** .42, RF + .012 + .352 * math.sin(a) ** .55) for a in np.linspace(0, 1.55, 14)], .012, 'paint', 0, 6)
    front(); nose(); back(); under()


def front():
    # the wall with the windscreen
    f = lambda y, z, off=0: (X1 + .02 - .10 * max(0, z - 1.62) + .06 * (1 - (y / 1.1) ** 2) + off, y, z); O = poly([(-1.17, 1.0), (1.17, 1.0), (1.16, 1.7), (1.06, 2.62), (.9, 2.80), (-.9, 2.80), (-1.06, 2.62), (-1.16, 1.7)], .05); P = [poly([(s * .03, 1.66), (s * 1.07, 1.66), (s * .99, 2.46), (s * .03, 2.46)], .06) for s in (1, -1)]
    for p in P: O = O.difference(p)
    panel(O, f, .04, 'paint', .008, .10)
    for p in P: pane(p, lambda off: (lambda y, z: f(y, z, off)), w=.02)
    for s in (1, -1): wiper(f(s * .85, 1.72), f(s * .20, 1.80), f(s * .45, 1.60, .04))
    box((X1 + .04, 0, 2.78), (.10, 1.10, .20), 'paint', .03); box((X1 + .094, 0, 2.78), (.01, 1.02, .16), 'busblack', .004); text('SCHOOL BUS', .15, 'amberpaint', lambda u, v: (X1 + .101, u, 2.78 + v))
    for s in (1, -1):
        for y, m in ((.92, 'lampred'), (.70, 'amber')): lamp((X1 + .05, s * y, 2.77), .075, m, .05)
    for s in (1, -1):           # mirrors on long arms
        tube([(X1 - .05, s * 1.14, 2.36), (X1 + .42, s * 1.42, 2.36), (X1 + .42, s * 1.42, 1.72), (X1 - .05, s * 1.16, 1.66)], .014, 'busblack', .06, 8); box((X1 + .42, s * 1.42, 2.12), (.05, .20, .32), 'busblack', .02, (0, 0, s * -12)); box((X1 + .39, s * 1.415, 2.12), (.006, .17, .28), 'mirror', .002, (0, 0, s * -12)); box((X1 + .42, s * 1.42, 1.83), (.05, .20, .17), 'busblack', .02, (0, 0, s * -12))
        tube([(4.74, s * .92, 1.25), (4.92, s * .95, 1.70), (4.98, s * .98, 1.95)], .010, 'busblack', .08, 7); o = lathe([(0, .06), (.08, .045), (.115, 0)], (4.96, s * .98, 2.0), (-1, s * .2, 0), 'mirror', 24, cap=False)


def nose():
    """hood, fenders, grille"""
    def sec(x):          # half width and top of the hood
        t = (x - X1) / 1.75; return .80 - .10 * t ** 2, 1.66 - .16 * t - .10 * max(0, t - .72) ** 1.5 * 6
    V = []; n = 26; X = np.linspace(X1 - .04, 4.95, 24)
    for x in X:
        w, h = sec(x)
        for i in range(n): a = math.pi * i / (n - 1); q = lambda c: math.copysign(abs(c) ** .30, c); V.append((x, w * q(math.cos(a)), 1.02 + (h - 1.02) * abs(math.sin(a)) ** .30))
    add(V, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(X) - 1) for j in range(n - 1)], 'paint')
    w, h = sec(4.95); face = poly([(-w, .72), (w, .72), (w, h - .06), (w - .08, h), (-w + .08, h), (-w, h - .06)], .03); g = rect(-.56, .98, .56, 1.44, .05); panel(face.difference(g), lambda y, z: (4.955, y, z), .04, 'paint', .012, .1); box((4.90, 0, 1.2), (.03, 1.2, .5), 'black', .005)
    for i in range(9): box((4.945, 0, 1.02 + i * .048), (.03, 1.12, .018), 'busblack', .005)
    panel(g.buffer(.015).difference(g.buffer(-.02)), lambda y, z: (4.968, y, z), .03, 'chrome', .006, .15); text('NORTHWAY', .07, 'chrome', lambda u, v: (4.962, u, 1.50 + v * .8)) if False else None
    for s in (1, -1):
        # a fender that wraps the wheel, and its lamp
        V = []; m = 30; k = 12; prof = [(.0, .56), (.0, .60), (.02, .63), (.10, .665), (.24, .675), (.36, .665), (.42, .63), (.435, .58), (.43, .53)]
        for i in range(m + 1):
            a = math.radians(-8 + 196 * i / m)
            for dy, r in prof: V.append((FA + r * math.cos(a) * (1.0 if math.cos(a) < 0 else 1.06), s * (.755 + dy), R + .02 + r * math.sin(a) * 1.02))
        q = len(prof); add(V, [(i * q + j, (i + 1) * q + j, (i + 1) * q + j + 1, i * q + j + 1) for i in range(m) for j in range(q - 1)], 'paint'); arch(FA, R + .02, .60, .50, 1.17) if s > 0 else [o.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))) or o.data.flip_normals() for o in [arch(FA, R + .02, .60, .50, 1.17)]]
        box((4.72, s * .93, 1.10), (.28, .42, .34), 'paint', .03, seg=3); h_ = rect(s * .93 - .16, .98, s * .93 + .16, 1.22, .04); panel(rect(s * .93 - .21, .93, s * .93 + .21, 1.27, .06).difference(h_), lambda y, z: (4.93, y, z), .08, 'paint', .014, .1); panel(h_.buffer(.02).difference(h_.buffer(-.012)), lambda y, z: (4.945, y, z), .03, 'chrome', .006, .1); headlight(h_.buffer(-.01), lambda off: (lambda y, z: (4.944 + off, y, z))); box((4.78, s * 1.145, 1.12), (.14, .02, .07), 'amber', .008)
        box((3.36, s * 1.0, 1.05), (.30, .42, .60), 'paint', .05, seg=3); box((3.42, s * 1.02, .56), (.34, .42, .05), 'alu', .008)          # cowl and step
        for z in (1.18, 1.38): box((4.55, s * (sec(4.55)[0] + .002), z), (.05, .02, .09), 'rubber', .006)
        for i in range(6): box((3.75 + i * .07, s * (sec(3.9)[0] + .001), 1.32), (.022, .014, .20), 'black', .004)
    P = [(4.70, -1.20, .62), (5.00, -1.15, .62), (5.12, -.85, .62), (5.14, 0, .62), (5.12, .85, .62), (5.00, 1.15, .62), (4.70, 1.20, .62)]; sweep(smooth_path(P, .15), [(-.02, -.14), (.02, -.14), (.03, -.10), (.03, .10), (.02, .14), (-.02, .14)], 'busblack')
    box((5.178, 0, .62), (.008, .32, .15), 'signplate', .003); text('SCH 019', .07, 'markdark', lambda u, v: (5.183, u, .62 + v))


def back():
    O = poly([(-1.17, .66), (1.17, .66), (1.18, 1.6), (1.08, 2.62), (.9, 2.88), (-.9, 2.88), (-1.08, 2.62), (-1.18, 1.6)], .06); d = rect(-.42, .92, .42, 2.42, .05); w1 = rect(-.34, 1.74, .34, 2.34, .05); w2 = rect(-.34, 1.10, .34, 1.52, .05); sw = [rect(s * .80 - .26, 1.74, s * .80 + .26, 2.36, .06) for s in (1, -1)]; f = lambda off=0: (lambda u, v: (X0 - .005 - off, -u, v))
    for w in sw: O = O.difference(w)
    panel(O.difference(d.buffer(.008)), f(), .04, 'paint', .008, .15); panel(d.difference(w1).difference(w2), f(.006), .04, 'paint', .007, .15)
    for w in sw + [w1, w2]: pane(w, lambda off: f(off + .004), w=.02)
    box((X0 - .05, .30, 1.62), (.05, .20, .04), 'busblack', .01); text('EMERGENCY DOOR', .052, 'stopred', lambda u, v: (X0 - .0125, .09 - u, 1.62 + v)); text('SCHOOL BUS', .16, 'busblack', lambda u, v: (X0 - .0125, -u, 2.60 + v)); text('STOP WHEN LIGHTS FLASH', .072, 'busblack', lambda u, v: (X0 - .0125, -u, .80 + v))
    for s in (1, -1):
        for y, m in ((.95, 'lampred'), (.72, 'amber')):
            lathe([(0, .045), (.055, .040), (.078, .02), (.082, 0)], (X0 - .008, s * y * .98, 2.76), (-1, 0, 0), m, 26, cap=False)
        for z, m, r in ((1.28, 'lampred', .085), (1.06, 'amber', .07), (.88, 'reverse', .055)): lathe([(0, .035), (r * .7, .032), (r, .016), (r + .004, 0)], (X0 - .008, s * 1.0, z), (-1, 0, 0), m, 28, cap=False); lathe([(r + .004, .012), (r + .018, .010), (r + .02, 0)], (X0 - .008, s * 1.0, z), (-1, 0, 0), 'chrome', 28, cap=False)
        cyl((X0 - .03, s * .44, 1.2), (X0 - .03, s * .44, 1.34), .016, 'steel', 10) if s > 0 else None
    box((X0 - .16, 0, .58), (.18, 2.36, .22), 'busblack', .03, seg=3)


def under():
    box((-1.0, 0, .92), (7.9, 2.28, .12), 'steel', .02)
    for s in (1, -1): box((0, s * .42, .74), (9.4, .09, .24), 'steel', .01); box((-.9, s * 1.02, .73), (1.5, .28, .34), 'steel', .03)
    for x in (FA, RA): cyl((x, -1.0, R), (x, 1.0, R), .07, 'steel', 14); lathe([(0, -.2), (.16, -.12), (.18, 0), (.16, .12), (0, .2)], (x, 0, R), (0, 1, 0), 'steel', 20, cap=False)
    box((4.1, 0, .95), (1.5, .8, .5), 'steel', .05); tube([(3.0, .3, .55), (-1.6, .3, .52), (-3.6, .55, .55), (-5.12, .55, .48)], .045, 'steel', .1, 10)
    # stop arm, folded out on the driver's side
    tube([(2.15, HW, 1.47), (2.15, HW + .32, 1.47)], .02, 'steel'); o8 = Polygon([(.23 * math.cos(math.pi / 8 + i * math.pi / 4), .23 * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)])
    for s in (1, -1): panel(o8, lambda u, v, s=s: (2.15 + s * .012, HW + .52 + s * u, 1.47 + v), .012, 'stopred', .003, .2); panel(o8.buffer(-.008).difference(o8.buffer(-.022)), lambda u, v, s=s: (2.15 + s * .0128, HW + .52 + s * u, 1.47 + v), .002, 'white', .0005, .2); text('STOP', .15, 'white', lambda u, v, s=s: (2.15 + s * .0134, HW + .52 + s * u, 1.47 + v))


def door():
    """two folded leaves standing open, and the steps"""
    grp('body')
    for x, a in ((2.46, 14), (3.07, -14)):
        for k_ in (0, 1):
            old = set(bpy.data.objects); d = rect(-.16, .62, .16, 2.44, .03); w = [rect(-.115, 1.36, .115, 2.36, .04), rect(-.115, .74, .115, 1.22, .04)]; panel(d.difference(w[0]).difference(w[1]), lambda u, v: (-u, 0, v), .03, 'paint', .006, .2); [pane(q, lambda off: (lambda u, v: (-u, off, v)), w=.012) for q in w]
            for o in [o for o in bpy.data.objects if o not in old]: o.data.transform(Matrix.Translation((x + (.04 if x < 2.8 else -.04) * k_, -HW - .02 - .10 * 0, 0)) @ Matrix.Rotation(math.radians(90 + a * (1 if k_ else -1)), 4, 'Z') @ Matrix.Translation((-.16, 0, 0)))
    grp('inside')
    for i, z in enumerate((.42, .72, 1.0)): box((2.76, -1.02 + i * .24, z), (.64, .30, .05), 'busfloor', .01); box((2.76, -1.02 + i * .24 + .15, z + .13), (.64, .02, .26), 'steel', .005); box((2.76, -1.165 + i * .24, z + .026), (.62, .02, .012), 'markwhite', .003)
    for x in (2.43, 3.09): box((x, -.75, .72), (.02, .80, .64), 'steel', .004)
    tube([(2.47, -1.05, 1.0), (2.47, -1.0, 1.95), (2.47, -.55, 2.0), (2.47, -.45, 1.1)], .016, 'chrome', .1, 9)


def inside():
    grp('inside'); box((-1.27, 0, FL - .02), (7.36, 2.22, .05), 'busfloor', .004); box((2.8, .42, FL - .02), (.82, 1.42, .05), 'busfloor', .004)
    for i in range(7): box((-1.1, -.15 + i * .05, FL + .008), (7.0, .02, .008), 'rubber', .002, seg=1)
    for s in (1, -1):
        a = P2([(X0 + .05, FL), (2.38 if s < 0 else 3.15, FL), (2.38 if s < 0 else 3.15, 1.70), (X0 + .05, 1.70)], .01); o = panel(a, S_(-.05), .01, 'ceil', .003, .3); o2 = panel(P2([(X0 + .05, 2.44), (X1 - .06, 2.44), (X1 - .06, 2.64), (X0 + .05, 2.64)], .01), S_(-.05), .01, 'ceil', .003, .3)
        if s < 0:
            for q in (o, o2): q.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); q.data.flip_normals()
    for r in range(9):
        x = 1.55 - r * .725
        for s in (1, -1):
            y = s * .70; cushion((x + .02, y, FL + .42), (.40, .84, .12), (0, -4, 0), 'benchgreen', tufts=1); cushion((x - .22, y, FL + .78), (.62, .84, .08), (0, 80, 0), 'benchgreen', tufts=1); box((x - .27, y, FL + .74), (.02, .80, .58), 'benchgreen', .01, (0, -10, 0))
            for q in (.30, ): tube([(x + .16, s * q, FL), (x + .16, s * q, FL + .36), (x - .18, s * q, FL + .36), (x - .18, s * q, FL)], .014, 'steel', .03, 8)
    seat(2.55, .62, 1.62, .50, .66, floor=FL); dashboard(3.02, 1.08, 1.62, .62, FL, wx=2.98, deep=.18); note(); box((2.62, -.12, 1.12), (.32, .26, .24), 'plastic', .03); tube([(2.50, -.30, FL), (2.95, -.36, 1.72)], .012, 'chrome'); box((2.38, .70, 1.45), (.03, .90, .85), 'vinyl', .01)
    box((X1 - .20, 0, 2.55), (.02, .80, .16), 'mirror', .01, (0, 12, 0)); grp('trans')
    for x in (2.1, .65, -.8, -2.25, -3.7): grp('trans'); box((x, 0, 2.865), (.30, .16, .03), 'lamplit', .01)
    grp('body')


def note():
    """a sheet of paper stuck to the steering wheel"""
    c = Vector((2.98, .62, 1.655)); n = Vector((-.894, 0, .447)); up = Vector((.447, 0, .894)); f = lambda h: (lambda u, v: c + n * h + Vector((0, -u, 0)) + up * v)
    panel(rect(-.075, -.10, .075, .10, .003), f(.020), .001, 'white', .0004, .05)
    for i, l in enumerate(('All the kids are safe.', "They're in my truck.", 'I left the engine on,', "in case you're cold.")): text(l, .0135, 'markdark', lambda u, v, i=i: f(.0206)(u, .055 - i * .030 + v), .0002)


def snow():
    top = onto('body'); grp('snow'); drift(rough(rect(X0 + .10, -.92, X1 - .12, .92, .2), .14, 1.6, 1), top, h=.17, seed=1, edge=.22, step=.07); drift(poly([(3.62, -.60), (3.95, -.58), (4.2, -.1), (4.0, .3), (4.35, .52), (3.62, .60)], .08), top, h=.07, seed=2, edge=.12, step=.04)
    for s in (1, -1): drift(rect(3.55, s * .98 - .13, 4.45, s * .98 + .13, .08), top, h=.05, seed=3, edge=.07, step=.04)
    drift(rect(X0 - .245, -1.1, X0 - .07, 1.1, .04), lambda x, y: (x, y, .692), h=.05, seed=5, edge=.06, step=.04)
    icicles([((-4.6, s * 1.195, .66), (1.2, 0, 0), 4, .9) for s in (1, -1)] + [((-1.9, s * 1.195, .66), (3.6, 0, 0), 5, .8) for s in (1, -1)] + [((5.13, -1.0, .49), (0, 2.0, 0), 6, .8), ((X0 - .2, -1.1, .48), (0, 2.2, 0), 7, .9), ((-4.5, 1.10, 2.61), (7, 0, 0), 6, .5), ((-4.5, -1.10, 2.61), (7, 0, 0), 6, .5)])


if __name__ == '__main__':
    reset(); shell(); door(); inside(); wheel('wheel', FA, 1.04, R, .27); snow(); finish('school_bus')
