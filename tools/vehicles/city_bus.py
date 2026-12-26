"""A city bus that never finished its round: dark (its lamps are dull plastic, nothing glows), snowed in, its front door open. Twelve metres, flat nose, no real maker's shape or badge.
The body is painted in the game (the mask), so a row of them can have more than one colour. Doors on the right (-Y). Driver's hips x 4.95, y .66, z 1.60."""
from school_bus import *
import school_bus as sb
weather.TABLE.update({'deadamber': ((.30, .085, .008), .22, 0, 0, 0, 0, .9, .1), 'deadred': ((.17, .008, .006), .22, 0, 0, 0, 0, .9, .1), 'deadwhite': ((.30, .30, .29), .22, 0, 0, 0, 0, .9, .1), 'busband': ((.018, .050, .115), .42, 0, 0, .8, .75, 1.0, .12), 'signamber': ((.62, .30, .03), .6, 0, 0, 0, 0, .2, 0), 'seatblue': ((.030, .055, .12), .42, 0, 0, .2, 0, .25, .15), 'seatpad': ((.055, .060, .085), .9, 0, 0, 0, 0, .3, .9), 'poleyellow': ((.55, .36, .02), .35, 0, 0, .5, 0, .2, .05), 'litter': ((.42, .40, .35), .9, 0, 0, 0, 0, .3, .3)})
SETS = {'CityBusBody': (['body'], 4096), 'CityBusInside': (['inside'], 2048), 'CityBusWheel': (['wheel'], 512)}; WHEELSETS = ('CityBusWheel',); WHEELS = {'wheel': [(3.30, 1.10), (-3.10, 1.10)]}
PARTS = {'SM_City_Bus': ['CityBusBody'], 'SM_City_Bus_Wheel': ['CityBusWheel'], 'SM_City_Bus_Inside': ['CityBusInside']}; TRANS = 'SM_City_Bus_Trans'; SNOW = {'snow': 'SM_City_Bus_Snow'}; FOLDER = 'CityBus'
SOLO = {'CityBusWheel': .50}          # wheel: hub at x, side (1 left: as it is, -1 right: turned half round z), height in cm, see vehicle.json
MOVING = {1: ('SM_City_Bus_Door_Rear', (4.36, -1.23, 0), (0, 0, 1)), 2: ('SM_City_Bus_Door_Front', (5.40, -1.23, 0), (0, 0, 1)), 3: ('SM_City_Bus_Wiper_L', (6.10, .60, 1.17), (1, 0, .12)), 4: ('SM_City_Bus_Wiper_R', (6.10, -.60, 1.17), (1, 0, .12))}
PAINT = (.44, .43, .38); WEAR = .6; DIRT = 1.25; LOW = 1.5; SEAMS = ((1.46, .45), (1.04, .30), (2.62, .35), (.70, .12)); SPRAY = ((2.8, 1.9, 1.4), (-3.6, 1.8, 1.5), (5.6, .9, 1.0)); LAMPS = []; CABIN = (0, 0, 2.4); GLOW = []
VIEWS = {'q': ((13.6, 7.4, 1.7), (1.6, .2, 1.6), 44), 'door': ((11.2, -8.0, 1.7), (2.2, -.4, 1.6), 42), 'back': ((-13.6, 6.0, 1.8), (-2.2, 0, 1.6), 44), 'side': ((0, 18, 1.7), (0, 0, 1.6), 46), 'inside': ((4.0, -.10, 2.25), (-3, 0, 1.65), 20), 'nose': ((9.6, 3.0, 1.7), (5.6, .1, 1.7), 40), 'top': ((11, -9, 9), (0, 0, 2), 40)}
HW = 1.28; X0, X1 = -6.0, 5.95; FL = .92; RF = 2.78; FA, RA, R = 3.30, -3.10, .50; D1, D2 = (4.36, 5.40), (-1.02, .18)
def ys(x, z): return HW - (.045 * ((1.3 - z) / .9) ** 2 if z < 1.3 else .09 * max(0, (z - 1.45) / 1.3) ** 1.7)
S_ = lambda off: side(ys, off)
WINS = [(-5.55, -4.40), (-4.34, -3.19), (-3.13, -1.98), (-1.92, -1.08), (.24, 1.39), (1.45, 2.60), (2.66, 3.81)]


def shell():
    grp('body')
    for s in (1, -1):
        old = set(bpy.data.objects); wins = WINS if s < 0 else WINS[:3] + [(-1.92, -.77), (-.71, .44), (.50, 1.45), (1.51, 2.60), (2.66, 3.81)]; W = [P2([(a, 1.46), (b, 1.46), (b, 2.46), (a, 2.46)], .09) for a, b in wins]
        O = P2([(X0, .40), (X1, .40), (X1, RF), (X0, RF)], .02).difference(disc(FA, R + .04, .64)).difference(disc(RA, R + .04, .64))
        if s > 0: W.append(P2([(4.05, 1.36), (5.55, 1.36), (5.50, 2.46), (4.05, 2.46)], .09))
        else:
            for a, b in (D1, D2): O = O.difference(P2([(a, .38), (b, .38), (b, 2.56), (a, 2.56)], .04))
        for w in W: O = O.difference(w)
        panel(O, S_(0), .035, 'paint', .006, .16)
        for w in W: pane(w, S_, w=.030); x0, _, x1, _ = w.bounds; panel(rect(x0 + .03, 2.13, x1 - .03, 2.165, .008), S_(.002), .018, 'black', .004, .2)
        def strip(z0, z1, m, off, t):
            cut = [(X0 + .01, X1 - .01)] if s > 0 else [(X0 + .01, D2[0] - .02), (D2[1] + .02, D1[0] - .02), (D1[1] + .02, X1 - .01)]
            q = P2([(X0 + .01, z0), (X1 - .01, z0), (X1 - .01, z1), (X0 + .01, z1)], .001).difference(disc(FA, R + .04, .66)).difference(disc(RA, R + .04, .66))
            for a, b in cut: panel(q.intersection(P2([(a, 0), (b, 0), (b, 3), (a, 3)], .001)), S_(off), t, m, .002, .2)
        strip(1.06, 1.32, 'busband', .003, .003); strip(1.375, 1.395, 'busband', .003, .003); strip(1.015, 1.045, 'alu', .012, .012); strip(.70, .73, 'alu', .012, .012); strip(.42, .46, 'rubber', .016, .016)
        for x in np.arange(X0 + 1.0, X1, 1.21):
            if all(abs(x - a) > .72 for a in (FA, RA)) and not (s < 0 and (D1[0] - .1 < x < D1[1] + .1 or D2[0] - .1 < x < D2[1] + .1)): panel(rect(-x - .005, .47, -x + .005, 1.00, .002), S_(.0015), .003, 'steel', .001, .3)
        for a, b, z0, z1 in ((-5.75, -4.55, .52, .98), (1.0, 1.8, .50, .68)): panel(P2([(a, z0), (b, z0), (b, z1), (a, z1)], .03).difference(P2([(a + .012, z0 + .012), (b - .012, z0 + .012), (b - .012, z1 - .012), (a + .012, z1 - .012)], .03)), S_(.002), .004, 'black', .001, .2)
        for i in range(7): panel(rect(5.0 - .38, .58 + i * .05, 5.0 + .38, .60 + i * .05, .006), S_(.006), .010, 'black', .003, .2)
        for x in (FA, RA): tube([(x + .65 * math.cos(a), ys(0, R + .04 + .6 * math.sin(a)) + .006, R + .04 + .65 * math.sin(a)) for a in np.radians(np.linspace(-8, 188, 36))], .024, 'rubber', .0001, 8); arch(x, R + .04, .65, .60, HW - .02)
        tube([(X0, ys(0, RF) - .008, RF), (X1, ys(0, RF) - .008, RF)], .022, 'paint', n=10); tube([(X0 + .005, ys(0, .45) - .01, .42), (X0 + .005, ys(0, 1.4), 1.4), (X0 + .005, ys(0, RF) - .01, RF)], .035, 'paint', .1, 12)
        for x in (X0 + .3, -1.6, 2.0, X1 - .3): box((x, ys(x, 2.68) + .006, 2.68), (.11, .03, .045), 'deadamber' if x > 0 else 'deadred', .01)
        text('CARROW TRANSIT', .17, 'white', lambda u, v, s=s: (-2.1 - s * u, ys(0, 1.19 + v) + .0075, 1.19 + v)); text('2207', .13, 'busband', lambda u, v, s=s: ((4.52 if s > 0 else 2.05) - s * u, ys(0, .86 + v) + .004, .86 + v))
        if s < 0:
            for o in [o for o in bpy.data.objects if o not in old]: o.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); o.data.flip_normals()
    dome(X0 - .01, X1 + .02, HW - .085, RF - .01, .24, 'paint', .09, .40, crown=.05); grp('inside'); dome(X0 + .05, X1 - .04, HW - .15, RF - .05, .18, 'ceil', .09, .42, crown=.04).data.flip_normals(); grp('body')
    for x in (-3.6, 1.6): box((x, 0, 3.05), (.72, .72, .07), 'paint', .03)
    box((-1.1, 0, 3.10), (1.9, 1.5, .20), 'paint', .07, seg=4); [box((-1.75 + i * .16, 0, 3.202), (.07, 1.1, .012), 'black', .004) for i in range(9)]
    front(); back(); under()


def front():
    f = lambda y, z, off=0: (X1 + .02 + .13 * (1 - (abs(y) / 1.25) ** 2.6) - .12 * max(0, z - 1.25) + off, y, z)
    O = poly([(-1.235, .42), (1.235, .42), (1.265, 1.2), (1.20, 2.62), (1.08, 2.93), (-1.08, 2.93), (-1.20, 2.62), (-1.265, 1.2)], .06); P = [poly([(s * .025, 1.22), (s * 1.16, 1.22), (s * 1.10, 2.36), (s * .025, 2.36)], .09) for s in (1, -1)]; G = poly([(-1.02, 2.47), (1.02, 2.47), (1.00, 2.80), (-1.00, 2.80)], .05)
    for p in P + [G]: O = O.difference(p)
    panel(O, f, .04, 'paint', .008, .10); at_ = lambda off: (lambda y, z: f(y, z, off))
    for p in P + [G]: pane(p, at_, w=.026)
    box((X1 - .01, 0, 2.64), (.02, 2.0, .32), 'black', .004, (0, -7, 0))          # empty: the board with the words is a print of its own (tools/print), 190 x 30 cm, just in front of this at x 5.965, z 2.64, leaning back 7 degrees
    panel(poly([(-1.23, .98), (1.23, .98), (1.235, 1.13), (-1.235, 1.13)], .01), at_(.003), .003, 'busband', .001, .1); text('2207', .10, 'white', lambda u, v: Vector(f(.86 + u, 1.055 + v, .0045)))
    for s in (1, -1):
        with part(3 if s > 0 else 4): wiper(f(s * .98, 1.34), f(s * .22, 1.62), f(s * .60, 1.17, .03))
        panel(rect(min(s * .60, s * 1.14), .68, max(s * .60, s * 1.14), .90, .05), at_(.004), .012, 'black', .004, .1)
        for y in (.75, .985): c = Vector(f(s * y, .79, .016)); lathe([(.098, -.01), (.098, .012), (.088, .014), (.084, .002)], c, (1, 0, 0), 'chrome', 30, cap=False); lathe([(0, .012), (.05, .009), (.086, 0)], c, (1, 0, 0), 'headglass', 30, cap=False); lathe([(0, -.05), (.05, -.035), (.085, .0)], c, (1, 0, 0), 'mirror', 26, cap=False)
        box(Vector(f(s * 1.05, .965, .006)), (.02, .15, .05), 'deadamber', .008)
        tube([f(s * 1.15, 2.50, -.02), (X1 + .30, s * 1.42, 2.55), (X1 + .30, s * 1.46, 2.15)], .016, 'busblack', .08, 8); box((X1 + .30, s * 1.46, 1.98), (.06, .24, .42), 'busblack', .03, (0, 0, s * -10), 3); box((X1 + .267, s * 1.455, 2.02), (.006, .20, .28), 'mirror', .002, (0, 0, s * -10)); box((X1 + .267, s * 1.455, 1.83), (.006, .19, .08), 'mirror', .002, (0, 0, s * -10))
    BP = smooth_path([(5.55, -1.30, .50), (6.02, -1.27, .50), (6.18, -.9, .50), (6.22, 0, .50), (6.18, .9, .50), (6.02, 1.27, .50), (5.55, 1.30, .50)], .15); sweep(BP, [(-.03, -.13), (.03, -.13), (.05, -.08), (.05, .08), (.03, .13), (-.03, .13)], 'busblack'); box((6.275, 0, .50), (.008, .32, .15), 'signplate', .003); text('CT 2207', .07, 'markdark', lambda u, v: (6.280, u, .50 + v))
    # a rack for bicycles, folded up
    tube([(6.24, -.62, .72), (6.30, -.62, 1.06), (6.30, .62, 1.06), (6.24, .62, .72)], .016, 'alu', .05, 8); [tube([(6.25, y, .74), (6.31, y, 1.05)], .012, 'alu', n=7) for y in (-.30, 0, .30)]; tube([(6.22, -.62, .74), (6.22, .62, .74)], .016, 'alu', n=8); [box((6.14, y, .74), (.20, .05, .04), 'steel', .008) for y in (-.45, .45)]


def back():
    f = lambda off=0: (lambda u, v: (X0 - .005 - off - .04 * (1 - (u / 1.3) ** 2), -u, v)); O = poly([(-1.23, .42), (1.23, .42), (1.265, 1.3), (1.19, 2.62), (1.06, 2.92), (-1.06, 2.92), (-1.19, 2.62), (-1.265, 1.3)], .06); w = rect(-.92, 1.72, .92, 2.42, .09); panel(O.difference(w), f(), .04, 'paint', .008, .15); pane(w, lambda off: f(off + .004), w=.03)
    d = rect(-1.0, .62, 1.0, 1.52, .04); panel(d.difference(d.buffer(-.012)), f(.002), .004, 'black', .001, .2)
    for i in range(13): panel(rect(-.72, .74 + i * .042, .72, .755 + i * .042, .004), f(.012), .014, 'busblack', .003, .3)
    for s in (1, -1):
        for z, m, r in ((1.50, 'deadred', .075), (1.31, 'deadamber', .075), (1.12, 'deadwhite', .062)): lathe([(0, .030), (r * .7, .027), (r, .012), (r + .004, 0)], (X0 - .012, s * 1.10, z), (-1, 0, 0), m, 28, cap=False); lathe([(r + .004, .012), (r + .016, .010), (r + .018, 0)], (X0 - .012, s * 1.10, z), (-1, 0, 0), 'chrome', 28, cap=False)
    text('2207', .16, 'busband', lambda u, v: Vector(f(.004)(-.0 + u, 1.60 + v))); text('YIELD TO BUS', .075, 'markdark', lambda u, v: Vector(f(.004)(.55 + u, 2.55 + v))); box((X0 - .17, 0, .50), (.20, 2.44, .24), 'busblack', .04, seg=3); cyl((X0 - .02, -.8, .36), (X0 - .24, -.8, .36), .05, 'steel', 16)


def under():
    box((0, .35, .80), (11.6, 1.66, .10), 'steel', .02); [box(((a + b) / 2, -.83, .80), (b - a, .70, .10), 'steel', .02) for a, b in ((-5.8, D2[0]), (D2[1], D1[0]), (D1[1], 5.8))]          # open over the steps
    for s in (1, -1): box((0, s * .45, .62), (11.2, .09, .24), 'steel', .01); box((1.05, s * .95, .56), (1.6, .40, .34), 'steel', .03)
    for x in (FA, RA): cyl((x, -1.05, R), (x, 1.05, R), .07, 'steel', 14); lathe([(0, -.2), (.16, -.12), (.18, 0), (.16, .12), (0, .2)], (x, 0, R), (0, 1, 0), 'steel', 20, cap=False)
    box((-5.0, 0, .62), (1.7, 1.7, .5), 'steel', .05); tube([(-4.2, -.3, .40), (-5.4, -.8, .36), (-6.1, -.8, .36)], .045, 'steel', .1, 10)


def doors():
    """the front door stands folded open, the middle one is shut"""
    def leaf(w, z0=.42, z1=2.52):
        d = rect(-w / 2, z0, w / 2, z1, .04); q = rect(-w / 2 + .055, z0 + .16, w / 2 - .055, z1 - .10, .06); panel(d.difference(q), lambda u, v: (-u, 0, v), .03, 'busblack', .006, .2); pane(q, lambda off: (lambda u, v: (-u, off, v)), w=.012); box((w / 2 - .09, .022, 1.45), (.02, .02, .8), 'alu', .006)
    grp('body')
    for x, a, k_ in ((D1[0] + .03, 84, 0), (D1[1] - .03, -84, 1)):
        old = set(bpy.data.objects)
        with part(k_ + 1): leaf(.50)
        for o in [o for o in bpy.data.objects if o not in old]: o.data.transform(Matrix.Translation((x, -HW + .05 - .20, 0)) @ Matrix.Rotation(math.radians(180 + a), 4, 'Z'))
    for k in (0, 1):
        old = set(bpy.data.objects); leaf(.585)
        for o in [o for o in bpy.data.objects if o not in old]: o.data.transform(Matrix.Translation((D2[0] + .30 + k * .60, -HW + .055, 0)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((0, 0, 0)))
    grp('inside')
    for x0, x1 in (D1, D2):
        c, l = (x0 + x1) / 2, x1 - x0 - .04; box((c, -.58, FL - .02), (l + .04, .20, .05), 'busfloor', .004)
        for i, z in enumerate((.40, .66)): box((c, -1.08 + i * .26, z), (l, .30, .05), 'busfloor', .01); box((c, -1.08 + i * .26 + .15, z + .13), (l, .02, .26), 'steel', .005); box((c, -1.225 + i * .26, z + .026), (l - .02, .02, .012), 'poleyellow', .003)
        for x in (x0 + .01, x1 - .01): box((x, -.92, .66), (.02, .66, .56), 'steel', .004)


def inside():
    grp('inside'); box((0, .36, FL - .02), (11.8, 1.72, .05), 'busfloor', .004)
    for a, b in ((X0 + .1, D2[0]), (D2[1], D1[0]), (D1[1], X1 - .05)): box(((a + b) / 2, -.86, FL - .02), (b - a, .76, .05), 'busfloor', .004)
    for x in np.arange(-5.2, 4.4, .0625 * 8): box((x, .0, FL + .007), (.012, .62, .006), 'rubber', .002, seg=1)
    for s in (1, -1):
        for a, b in ([(X0 + .05, D2[0] - .02), (D2[1] + .02, D1[0] - .02)] if s < 0 else [(X0 + .05, X1 - .1)]):
            o = panel(P2([(a, FL), (b, FL), (b, 1.42), (a, 1.42)], .01), S_(-.05), .01, 'ceil', .003, .3)
            if s < 0: o.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); o.data.flip_normals()
        o = panel(P2([(X0 + .05, 2.50), (X1 - .12, 2.50), (X1 - .12, 2.80), (X0 + .05, 2.80)], .01), S_(-.05), .01, 'ceil', .003, .3)
        if s < 0: o.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); o.data.flip_normals()
        tube([(-5.6, s * .52, 2.62), (4.2, s * .52, 2.62)], .016, 'poleyellow', n=9)
    def pair(x, s, back=True):
        for k in (0, 1):
            y = s * (.60 + k * .46); box((x, y, FL + .43), (.44, .43, .035), 'seatblue', .016, (0, -4, 0), 3); cushion((x + .01, y, FL + .46), (.38, .37, .04), (0, -4, 0), 'seatpad', tufts=1); box((x - .235, y, FL + .74), (.035, .43, .60), 'seatblue', .016, (0, -9, 0), 3); cushion((x - .21, y, FL + .74), (.46, .36, .035), (0, 81, 0), 'seatpad', tufts=1)
        tube([(x - .27, s * .40, FL + .85), (x - .31, s * .40, FL + 1.08), (x - .31, s * 1.05, FL + 1.08)], .014, 'poleyellow', .03, 8); tube([(x + .10, s * .52, FL + .40), (x + .10, s * .52, FL)], .02, 'steel', n=8); tube([(x - .15, s * .90, FL + .40), (x - .15, s * 1.0, FL + .10)], .02, 'steel', n=8)
    for x in (-1.55, -2.32, -4.1, -4.87): pair(x, -1)
    for x in (2.55, 1.78, 1.01, .24, -.53, -1.30, -2.07, -4.1, -4.87): pair(x, 1)
    for x in (2.2, 1.4): pair(x, -1)
    for s in (1, -1): [box((x, s * .90, FL + .22), (1.42, .64, .44), 'steel', .05, seg=3) for x in (FA, RA)]          # over the wheels
    box((-5.55, 0, FL + .24), (.55, 2.3, .46), 'steel', .03); [box((-5.58, y, FL + .50), (.46, .43, .05), 'seatblue', .016, (0, -4, 0), 3) for y in np.linspace(-.92, .92, 5)]; [box((-5.84, y, FL + .82), (.04, .43, .60), 'seatblue', .016, (0, -9, 0), 3) for y in np.linspace(-.92, .92, 5)]
    for x in (3.9, .85, -.42, -1.15, -3.1): tube([(x, .52 if x in (3.9, -3.1) else -.52, FL), (x, .52 if x in (3.9, -3.1) else -.52, 2.76)], .017, 'poleyellow', n=10)
    for x in np.arange(-4.8, 3.4, 1.2):          # hand loops
        for s in (1, -1): tube([(x, s * .52, 2.61), (x + .02, s * .52, 2.42)], .010, 'rubber', n=5); tube([(x + .02 + .065 * math.sin(a), s * .52, 2.35 - .065 * math.cos(a) + .0) for a in np.linspace(0, 2 * math.pi, 17)], .009, 'white', 0, 6)
    for x in np.arange(-4.6, 4.2, 1.8): [box((x, s * .30, 2.905), (1.3, .13, .03), 'white', .01) for s in (1, -1)]
    # the driver's place, the fare box, somebody's things
    seat(4.95, .66, 1.60, .50, .66, floor=FL); dashboard(5.45, 1.12, 1.52, .66, FL, wx=5.38, deep=.38); box((4.42, .78, 1.42), (.03, .86, 1.0), 'steel', .01); box((5.18, -.10, 1.28), (.30, .24, .72), 'steel', .03); box((5.18, -.10, 1.70), (.24, .20, .14), 'alu', .02); tube([(4.45, -.30, FL), (4.45, -.30, 2.70)], .017, 'poleyellow', n=10)
    r = np.random.default_rng(3); [box((r.uniform(-4.5, 4.2), r.uniform(-.32, .32), FL + .012), (r.uniform(.12, .28), r.uniform(.10, .2), .003), 'litter', .001, (r.uniform(-3, 3), r.uniform(-3, 3), r.uniform(0, 180))) for i in range(16)]
    cushion((-1.28, .62, FL + .58), (.34, .30, .24), (0, 0, 20), 'blanket', tufts=1); lathe([(0, 0), (.032, 0), (.040, .10), (.042, .105), (.0, .11)], (1.05, .98, FL + .49), (0, 0, 1), 'white', 20, cap=False)


def snow():
    top = onto('body'); grp('snow'); E = [(-5.8, -2.15), (0.0, 5.75)]
    for i, (a, b) in enumerate(E): drift(rough(rect(a, -1.02, b, 1.02, .2), .12, 1.6, 1 + i), top, h=.24, seed=1 + i, edge=.24, step=.08)
    drift(rough(rect(-2.0, -.70, -.2, .70, .12), .08, 1.6, 6), lambda x, y: (x, y, 3.205), h=.15, seed=4, edge=.2, step=.07)
    drift(rect(X0 - .265, -1.15, X0 - .07, 1.15, .04), lambda x, y: (x, y, .622), h=.10, seed=5, edge=.07, step=.04); drift(rect(6.10, -.85, 6.26, .85, .05), lambda x, y: (x, y, .632), h=.07, seed=6, edge=.06, step=.03)
    # blown in at the open door and banked up along the side
    drift(poly([(4.42, -1.20), (5.34, -1.20), (5.30, -.60), (4.95, -.30), (4.50, -.55)], .10), lambda x, y: (x, y, (.425 if y < -.93 else .685 if y < -.67 else .925)), h=.10, seed=8, edge=.15, step=.05)
    icicles([((-5.8, s * 1.255, .41), (2.0, 0, 0), 5, 1.0) for s in (1, -1)] + [((-2.3, s * 1.255, .41), (4.8, 0, 0), 8, .9) for s in (1, -1)] + [((6.2, -1.0, .37), (0, 2.0, 0), 7, .8), ((X0 - .24, -1.1, .38), (0, 2.2, 0), 7, .9), ((-5.6, 1.175, 2.77), (11, 0, 0), 14, .9), ((-5.6, -1.175, 2.77), (11, 0, 0), 14, .9), ((5.92, -1.0, 2.86), (0, 2.0, 0), 6, .7)])


if __name__ == '__main__':
    reset(); shell(); doors(); inside(); wheel('wheel', FA, 1.10, R, .28); snow(); finish('city_bus')
