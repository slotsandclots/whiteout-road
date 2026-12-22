"""The ski lodge's snowcat: a wide tracked machine with a glass cab for four, a blade in front and a flat deck behind. No real maker's shape or badge.
Hips of the people in it: front .23, back -.60, height 1.48."""
from car import *
SETS = {'CatBody': (['body'], 2048), 'CatTrack': (['track'], 1024)}
WHEELSETS = (); WHEELS = {}
PARTS = {'SM_Cat_Body': ['CatBody', 'CatTrack']}; TRANS = 'SM_Cat_Trans'; SNOW = {'snow': 'SM_Cat_Snow'}
PAINT = (.42, .022, .016); WEAR = .8; DIRT = .6; LOW = 1.6
SEAMS = ((1.44, .30), (2.50, .20)); SPRAY = ()
LAMPS = [(2.20, .62, 1.46)]; CABIN = (.2, 0, 2.38); GLOW = [((-.95, 0, 2.86), (1, .36, .03))]; GROUND = 3.0
VIEWS = {'q': ((7.4, 5.2, 2.2), (.2, 0, 1.25), 46), 'back': ((-7.0, -5.0, 2.6), (-.2, 0, 1.2), 46), 'side': ((0, 11, 1.8), (0, 0, 1.3), 48), 'nose': ((5.4, 3.0, 2.2), (1.6, .3, 1.35), 42), 'inside': ((-1.05, -.05, 2.30), (1.2, 0, 1.75), 18), 'track': ((1.6, 4.6, 1.0), (.4, 1.2, .6), 40)}


def ys(x, z): return .95 - (z - 1.44) * .085 if z > 1.44 else .95 - (1.44 - z) * .03
def ws(y, z, off=0): return (1.45 - (z - 1.45) * .40 + .07 * (1 - (y / .9) ** 2) - .07 + off, y, z)
S_ = lambda off: side(ys, off)


def cab():
    grp('body')
    S = [(-1.15, 1.05), (1.20, 1.05), (1.45, 1.45), (1.035, 2.50), (-1.15, 2.50)]
    fd = P2([(-.13, 1.09), (1.13, 1.09), (1.33, 1.42), (1.33, 1.60), (.99, 2.45), (-.13, 2.45)], .05); fw = P2([(-.06, 1.50), (1.27, 1.50), (.94, 2.38), (-.06, 2.38)], .06)
    rd = P2([(-1.07, 1.09), (-.21, 1.09), (-.21, 2.45), (-1.07, 2.45)], .05); rw = P2([(-1.0, 1.50), (-.28, 1.50), (-.28, 2.38), (-1.0, 2.38)], .06)
    with both():
        panel(P2(S, .015).difference(fd.buffer(.006)).difference(rd.buffer(.006)), S_(0), .035, 'paint', .005, .10)
        for d, w in ((fd, fw), (rd, rw)): panel(d.difference(w), S_(.003), .04, 'paint', .006, .08); panel(d.buffer(.02).difference(d.buffer(-.02)), S_(-.040), .012, 'rubber', .003, .2); pane(w, S_, w=.018)
        handle(.02, ys(0, 1.34), 1.33, .13, 'plastic'); handle(-.92, ys(0, 1.34), 1.33, .13, 'plastic')
        for x in (-.17, 1.17): [cyl((x, ys(x, z) + .010, z - .04), (x, ys(x, z) + .010, z + .04), .012, 'steel', 10) for z in ((1.25, 2.2) if x < 0 else (1.20, 1.36))]
        tube([(1.44, .935, 1.46), (1.035, .848, 2.49)], .026, 'paint', n=12); tube([(-1.14, .938, 1.06), (-1.14, .938, 1.44), (-1.14, .848, 2.49)], .026, 'paint', .1, 12); tube([(1.20, .930, 1.06), (1.44, .935, 1.45)], .022, 'paint', n=10)
        # grab rail, mirror
        tube([(-.17, .93, 1.55), (-.17, 1.0, 1.58), (-.17, .95, 2.25), (-.17, .87, 2.28)], .012, 'chrome', .04, 10)
        tube([(1.18, .90, 2.12), (1.32, 1.18, 2.16), (1.30, 1.22, 2.10)], .010, 'steel', .04, 8); box((1.31, 1.23, 1.94), (.05, .17, .32), 'plastic', .018, (0, 0, -10), 3); box((1.283, 1.226, 1.94), (.004, .148, .29), 'mirror', .001, (0, 0, -10))
        panel(P2([(-1.08, 1.10), (1.10, 1.10), (1.33, 1.46), (-1.08, 1.46)], .03), S_(-.06), .012, 'vinyl', .004, .15); tube([(1.40, .89, 1.47), (1.01, .80, 2.46)], .028, 'plastic', n=8); tube([(-.17, .895, 1.46), (-.17, .815, 2.46)], .026, 'plastic', n=8)
        box((.30, .855, 1.60), (.42, .06, .05), 'vinyl', .016, seg=3)
    dome(-1.19, 1.10, .885, 2.485, .13, 'paint', .13, .40, front=.05, crown=.02)
    o = [(-.925, 1.45), (.925, 1.45), (.845, 2.50), (-.845, 2.50)]; op = poly([(-.865, 1.505), (.865, 1.505), (.79, 2.43), (-.79, 2.43)], .06); panel(poly(o, .01).difference(op), lambda y, z: ws(y, z), .035, 'paint', .005, .10); pane(op, lambda off: (lambda y, z: ws(y, z, off)), w=.018)
    nz = lambda y, z, off=0: (1.20 + (z - 1.05) * .625 + .07 * (1 - (y / .9) ** 2) - .07 + off, y, z); panel(poly([(-.93, 1.05), (.93, 1.05), (.94, 1.45), (-.94, 1.45)], .01), nz, .035, 'paint', .006, .10)
    g = rect(-.42, 1.13, .42, 1.36, .03); panel(g.difference(g.buffer(-.02)), lambda y, z: nz(y, z, .008), .02, 'plastic', .004, .1); panel(g.buffer(-.015), lambda y, z: nz(y, z, .002), .004, 'black', .001, .2)
    for i in range(6): sweep([nz(y, 1.155 + i * .036, .010) for y in np.linspace(-.405, .405, 9)], [(-.010, -.006), (.006, -.003), (.006, .003), (-.010, .006)], 'plastic')
    wiper(ws(.70, 1.60), ws(.02, 2.10), (1.475, .30, 1.47)); wiper(ws(-.10, 1.60), ws(-.72, 2.02), (1.475, -.40, 1.47)); text('3', .24, 'markwhite', lambda u, v: Vector(nz(.70 + u, 1.25 + v, .0009)))
    rwn = rect(-.70, 1.62, .70, 2.36, .06); panel(poly([(-.945, 1.05), (.945, 1.05), (.945, 1.44), (.855, 2.50), (-.855, 2.50), (-.945, 1.44)], .015).difference(rwn), lambda u, v: (-1.15, -u, v), .035, 'paint', .005, .12); pane(rwn, lambda off: (lambda u, v: (-1.15 - off, -u, v)), w=.018)
    # bars over the back window
    for y in (-.45, -.15, .15, .45): tube([(-1.18, y, 1.56), (-1.21, y, 1.62), (-1.21, y, 2.36), (-1.18, y, 2.42)], .009, 'steel', .03, 8)
    # lamps on the roof, beacon
    tube([(1.02, -.84, 2.56), (1.05, -.84, 2.70), (1.05, .84, 2.70), (1.02, .84, 2.56)], .017, 'steel', .06, 10)
    for y in (-.62, -.22, .22, .62): box((1.06, y, 2.775), (.03, .05, .06), 'steel', .005); lamp((1.115, y, 2.80), .078, 'lens', .07)
    for y in (-.55, .55): lamp((-1.23, y, 2.60), .062, 'reverse', .05, (-1, 0, 0)); box((-1.18, y, 2.56), (.05, .04, .06), 'steel', .005)
    cyl((-.95, 0, 2.62), (-.95, 0, 2.665), .075, 'plastic', 26); lathe([(.064, 0), (.066, .02), (.062, .075), (.048, .10), (0, .11)], (-.95, 0, 2.665), (0, 0, 1), 'amber', 26, cap=False); tube([(-1.05, .70, 2.58), (-1.12, .70, 3.45)], .004, 'steel', n=6)
    inside()


def inside():
    box((.05, 0, 1.075), (2.36, 1.80, .05), 'steel', .008); box((-.0, 0, 1.105), (2.1, 1.70, .014), 'rubber', .004); box((-.05, 0, 2.475), (2.0, 1.58, .02), 'liner', .008)
    dashboard(.92, .86, 1.62, .46, 1.10); seat(.23, .46, 1.48, .50, .62, floor=1.11); seat(.23, -.46, 1.48, .50, .62, floor=1.11)
    for y in (.44, -.44): seat(-.60, y, 1.48, .66, .56, False, 7, floor=1.11)
    # joystick for the blade, thermos, radio handset, a trail map
    box((.30, 0, 1.36), (.50, .22, .50), 'plastic', .03); tube([(.42, .02, 1.60), (.40, .02, 1.72)], .012, 'steel'); lathe([(.012, 0), (.022, .02), (.026, .07), (.020, .11), (0, .12)], (.40, .02, 1.70), (-.1, 0, 1), 'rubber', 16)
    for i in range(6): box((.50, -.07 + (i % 3) * .05, 1.618 + 0 * i), (.022, .030, .016), 'lampred' if i == 1 else 'gaugeplate', .003, (0, 0, 0)) if i < 3 else box((.44, -.07 + (i % 3) * .05, 1.618), (.022, .030, .016), 'gaugeplate', .003)
    cyl((.18, -.04, 1.61), (.18, -.04, 1.82), .040, 'oxygen', 20, .008); cyl((.18, -.04, 1.82), (.18, -.04, 1.87), .036, 'chrome', 20, .008); box((1.08, -.45, 1.665), (.22, .34, .004), 'paper', .001, (0, 4, 10))


def frame():
    grp('body')
    box((-.05, 0, .66), (4.4, 1.12, .44), 'steel', .03); box((1.75, 0, .95), (1.15, 1.26, .06), 'steel', .012)
    for i in range(14): box((1.27 + i * .075, 0, .988), (.02, 1.18, .012), 'steel', .003, seg=1)
    with both():
        # lamps on the front deck
        tube([(2.12, .62, .98), (2.12, .62, 1.34)], .020, 'steel'); box((2.14, .62, 1.46), (.12, .26, .19), 'plastic', .028, seg=3); box((2.180, .62, 1.46), (.01, .225, .155), 'chrome', .004); headlight(rect(.62 - .103, 1.422, .62 + .103, 1.526, .012), lambda off: (lambda a, b: (2.222 + off, a, b)), deep=.03, n=14); [tube([(2.215, .50, z), (2.245, .52, z), (2.245, .72, z), (2.215, .74, z)], .004, 'steel', .02, 6) for z in (1.44, 1.475, 1.51)]; tube([(2.12, .60, 1.38), (2.06, .60, 1.25), (2.10, .60, .99)], .006, 'rubber', .08, 6); tube([(2.12, .62, 1.30), (1.90, .62, .99)], .012, 'steel'); box((2.214, .62, 1.40), (.016, .205, .028), 'amber', .008)
        # steps over the track
        box((.45, 1.16, 1.035), (.60, .40, .03), 'alu', .006); [box((.20 + i * .055, 1.16, 1.054), (.012, .37, .008), 'alu', .002, seg=1) for i in range(10)]; box((.45, .98, .99), (.50, .06, .10), 'steel', .008)
        box((-.62, 1.16, 1.035), (.60, .40, .03), 'alu', .006); [box((-.87 + i * .055, 1.16, 1.054), (.012, .37, .008), 'alu', .002, seg=1) for i in range(10)]; box((-.62, .98, .99), (.50, .06, .10), 'steel', .008)
        # blade arms and rams
        tube([(1.95, .46, .62), (2.35, .52, .58), (2.62, .52, .52)], .050, 'hitch', .1, 12); cyl((2.10, .30, .92), (2.42, .30, .82), .045, 'hitch', 18); cyl((2.40, .30, .827), (2.70, .30, .732), .023, 'chrome', 14); box((2.71, .355, .735), (.10, .022, .10), 'hitch', .008); box((2.71, .245, .735), (.10, .022, .10), 'hitch', .008); cyl((2.695, .22, .735), (2.695, .38, .735), .018, 'bare', 14); lathe([(.036, -.022), (.040, 0), (.036, .022)], (2.695, .30, .735), (0, 1, 0), 'hitch', 18); box((2.09, .30, .93), (.10, .14, .12), 'hitch', .01)
        # deck behind: engine housing sides with slots
        panel(P2([(-2.32, .98), (-1.22, .98), (-1.22, 1.52), (-2.32, 1.40)], .03), lambda u, v: (-u, .68, v), .02, 'paint', .006, .2)
        for i in range(9): box((-2.10 + i * .075, .683, 1.22), (.040, .012, .22), 'black', .005); box((-2.092 + i * .075, .690, 1.22), (.044, .005, .24), 'paint', .002, (0, 0, 22))
        box((-2.40, .52, 1.14), (.06, .20, .11), 'plastic', .012); box((-2.43, .575, 1.14), (.02, .08, .085), 'lampred', .008, seg=3); box((-2.43, .475, 1.14), (.02, .08, .085), 'amber', .008, seg=3)
        tube([(-1.32, .62, 1.50), (-1.32, .62, 1.98), (-2.24, .62, 1.98), (-2.24, .62, 1.40)], .017, 'steel', .07, 10); tube([(-1.32, .62, 1.74), (-2.24, .62, 1.74)], .011, 'steel', n=8)
    panel(rect(-2.32, -.68, -1.20, .68, .03), lambda x, y: (x, y, 1.52 + (x + 1.22) * .109), .025, 'paint', .008, .15); plate([(-.68, .98), (.68, .98), (.68, 1.40), (-.68, 1.40)], '-x', -2.33, .02, 'paint', .02)
    tube([(-2.24, -.62, 1.98), (-2.24, .62, 1.98)], .017, 'steel', n=10); box((-2.44, 0, .72), (.18, .36, .10), 'hitch', .012); cyl((-2.50, 0, .60), (-2.50, 0, .84), .022, 'bare')
    tube([(-1.42, -.55, 1.50), (-1.42, -.55, 2.60), (-1.52, -.55, 2.72)], .042, 'chrome', .08, 16); lathe([(.062, 0), (.066, .01), (.066, .62), (.062, .63)], (-1.42, -.55, 1.72), (0, 0, 1), 'alu', 22, cap=False)
    # load on the deck: a fuel can, a coil of rope, two shovels, poles with flags
    box((-1.62, .42, 1.665), (.36, .20, .36), 'tapered', .03, seg=3); tube([(-1.74, .42, 1.85), (-1.74, .42, 1.90), (-1.54, .42, 1.90), (-1.54, .42, 1.85)], .012, 'tapered', .03, 8); cyl((-1.48, .42, 1.85), (-1.48, .42, 1.89), .026, 'plastic', 16)
    for k in range(5): r = .135 - (k % 2) * .012; P = [(-1.72 + r * math.cos(a), -.08 + r * math.sin(a), 1.49 + k * .022) for a in np.linspace(0, 2 * math.pi, 33)]; tube(P, .012, 'rope', .0001, 7)
    for y, r in ((-.28, 4), (-.36, -3)): tube([(-2.28, y, 1.44), (-1.36, y + .01 * r, 1.545)], .014, 'woodraw', n=8); panel(rect(-2.62, y - .11, -2.27, y + .11, .04), lambda a, b, y=y: (a, b, 1.435 + .35 * (b - y) ** 2 * 8 + (a + 2.27) * .1), .004, 'bare', .001, .05)
    for i, y in enumerate((.60, .64, .68)): tube([(-2.28, y, 1.44), (-2.36 - .03 * i, y + .02, 2.95 + .07 * i)], .008, 'amberpaint', n=8); V = [Vector((-2.36 - .03 * i - q * .030, y + .02 + .010 * math.sin(q * 1.3 + i), 2.90 + .07 * i - r * .04 - .002 * q * q)) for q in range(7) for r in range(5)]; Q = [(q * 5 + r, q * 5 + r + 1, q * 5 + r + 6, q * 5 + r + 5) for q in range(6) for r in range(4)]; add(V, Q, 'flag', fix=False); add([v + Vector((0, .002, 0)) for v in V], [q[::-1] for q in Q], 'flag', fix=False)


def track():
    grp('track'); x1, x0, zc, r = 1.88, -1.92, .50, .415; L1 = x1 - x0; per = 2 * L1 + 2 * math.pi * r
    def at(s):
        """point and outward direction, going round the track"""
        s %= per
        if s < L1: return Vector((x1 - s, 0, zc - r)), Vector((0, 0, -1))
        s -= L1
        if s < math.pi * r: a = -math.pi / 2 - s / r; return Vector((x0 + r * math.cos(a), 0, zc + r * math.sin(a))), Vector((math.cos(a), 0, math.sin(a)))
        s -= math.pi * r
        if s < L1: t = s / L1; return Vector((x0 + s, 0, zc + r - .035 * math.sin(math.pi * t) ** .8 * (1 + .3 * math.sin(t * 15)))), Vector((0, 0, 1))
        s -= L1; a = math.pi / 2 - s / r; return Vector((x1 + r * math.cos(a), 0, zc + r * math.sin(a))), Vector((math.cos(a), 0, math.sin(a)))
    with both():
        for y in (.80, 1.17, 1.54):             # three belts
            V, F = [], []; n = 150
            for i in range(n):
                p, d = at(per * i / n)
                for w, h in ((-.085, 0), (.085, 0), (.085, .016), (-.085, .016)): V.append(p + d * h + Vector((0, y + w, 0)))
            for i in range(n):
                for j in range(4): F.append((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) % n * 4 + (j + 1) % 4, (i + 1) % n * 4 + j))
            add(V, F, 'rubber', smooth=False)
        n = 58
        for i in range(n):                       # bars across, with a raised edge that bites
            p, d = at(per * (i + .5) / n); t = Vector((-d.z, 0, d.x)); V = []
            sec = [(-.032, .016), (.032, .016), (.030, .026), (.007, .034), (.005, .082), (-.005, .082), (-.007, .034), (-.030, .026)]
            for y in (.70, 1.64): V += [p + t * a + d * b + Vector((0, y, 0)) for a, b in sec]
            m = len(sec); add(V, [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)] + [tuple(range(m)), tuple(range(m, 2 * m))], 'alu', bevel=.002, seg=1)
            for y in (.80, 1.17, 1.54):
                for q in (-.045, .045): c = p + d * .016 + Vector((0, y + q, 0)); bolt(c + t * .020 + d * .010, d, .009, 'bare')
                V = [p + t * a + d * -h + Vector((0, y + s * w, 0)) for s in (-1, 1) for a, h, w in ((-.02, 0, .10), (.02, 0, .10), (0, .06, .092))]; add(V, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'steel', bevel=.002, seg=1) if i % 2 else None
        # wheels that run on the belts
        for x, z, R in [(q, zc - r + .30, .295) for q in (-1.22, -.46, .30, 1.06)] + [(x1, zc, r - .03)]:
            for y in (.985, 1.355):
                w = .075; lathe([(.62 * R, -w), (.9 * R, -w), (R - .01, -w * .9), (R, -w * .6), (R, w * .6), (R - .01, w * .9), (.9 * R, w), (.62 * R, w)], (x, y, z), (0, 1, 0), 'rubber', 40, cap=False)
                sh = Point(0, 0).buffer(.64 * R, quad_segs=10)
                for a in np.arange(5) * 2 * math.pi / 5: sh = sh.difference(Point(.42 * R * math.cos(a), .42 * R * math.sin(a)).buffer(.10 * R, quad_segs=5))
                panel(sh, lambda u, v: (x - u, y + .02 + .05 * (1 - math.hypot(u, v) / R), z + v), .012, 'rim', .002, .04); cyl((x, y, z), (x, y + .10, z), .05, 'steel', 18)
            cyl((x, .55, z), (x, 1.42, z), .035, 'steel', 14)
        for y in (.985, 1.355):                  # toothed wheel that drives the track
            n2 = 13; T = []
            for i in range(n2 * 4): a = 2 * math.pi * i / (n2 * 4); q = (r - .012, r - .012, r - .075, r - .075)[i % 4]; T.append((q * math.cos(a), q * math.sin(a)))
            sh = poly(T, .004)
            for a in np.arange(6) * math.pi / 3: sh = sh.difference(Point(.21 * math.cos(a), .21 * math.sin(a)).buffer(.055, quad_segs=6))
            panel(sh, lambda u, v: (x0 - u, y + .02, zc + v), .04, 'hitch', .004, .06); cyl((x0, y - .03, zc), (x0, y + .06, zc), .09, 'steel', 24)
            [bolt((x0 + .065 * math.cos(a), y + .06, zc + .065 * math.sin(a)), (0, 1, 0), .010, 'bare') for a in np.arange(6) * math.pi / 3]
        cyl((x0, .50, zc), (x0, 1.40, zc), .06, 'steel', 16); box((-.05, .64, .50), (3.7, .07, .16), 'steel', .01)


def blade():
    grp('body'); old = set(bpy.data.objects); from scipy.interpolate import CubicSpline
    C = np.array([(.12, .02), (.03, .16), (-.03, .34), (-.03, .52), (.03, .68), (.10, .78)]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; f = CubicSpline(s, C); L = s[-1]; H = 1.78
    def su(y, v): p = f(v); return (p[0] + .20 * max(0, abs(y) - 1.28) ** 1.3 + .008 * noise3((0, y, v), 2.4, 9), y, p[1])
    panel(rect(-H, .03, H, L, .03), su, .010, 'bladepaint', .003, .06)
    for i in range(int(2 * H / .12)): y = -H + .07 + i * .12; panel(rect(y - .036, -.05, y + .036, .085, .015), su, .022, 'bare', .003, .06)
    for y in np.linspace(-1.70, 1.70, 9): V = [(su(y, v)[0] - .008, v2) for v, v2 in [(q, f(q)[1]) for q in np.linspace(.05, L - .02, 9)]]; V += [(x - .10 * math.sin(math.pi * (i + .5) / 9) ** .5, z) for i, (x, z) in reversed(list(enumerate(V)))]; n = len(V); add([(x, y + d, z) for d in (-.006, .006) for x, z in V], [tuple(range(n)), tuple(range(n, 2 * n))] + [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], 'bladepaint', smooth=False)
    for z in (.26, .60): box((-.10, 0, z), (.08, 2.6, .08), 'bladepaint', .008)
    box((-.20, 0, .50), (.14, 1.30, .44), 'hitch', .015)
    with both(): tube([(.10, 1.72, .74), (.10, 1.74, 1.35)], .009, 'amberpaint', n=8)
    for o in [o for o in bpy.data.objects if o not in old]: move(o, (2.86, 0, .06))


def snow():
    top = onto('body'); grp('snow')
    drift(rough(rect(-.80, -.80, .94, .80, .14), .10, 2, 3), top, h=.11, seed=1, edge=.15, step=.05); drift(rect(1.30, -.58, 2.02, .58, .08), lambda x, y: (x, y, .985), h=.10, seed=2, edge=.12); drift(rect(1.41, -.84, 1.49, .84, .02), lambda x, y: (x, y, 1.475), h=.045, seed=3, edge=.04)
    drift(poly([(-2.28, -.66), (-1.98, -.70), (-1.5, -.30), (-1.92, .22), (-1.95, .70), (-2.28, .70)], .08), lambda x, y: (x, y, 1.52 + (x + 1.22) * .109), h=.09, seed=4, edge=.10)
    # packed on top of the tracks, falling between the bars, and rolled up in front of the blade
    with both():
        drift(rough(rect(-1.85, .72, -.90, 1.62, .06), .12, 3, 5), lambda x, y: (x, y, .912), h=.052, seed=5, edge=.12, lump=.45); drift(rough(rect(.75, .72, 1.80, 1.62, .06), .12, 3, 6), lambda x, y: (x, y, .925), h=.052, seed=6, edge=.12, lump=.45)
    V, F, n, k = [], [], 220, 26
    for i in range(n + 1):
        y = -1.74 + 3.48 * i / n; e = min(1, (1.76 - abs(y)) / .30) ** .6; g = (.42 + .06 * noise3((0, y, 0), 1.3, 1)) * e
        for j in range(k):
            t = j / (k - 1); x = 2.86 + t * (g * 1.25 + .10); z = .9 * g * max(0, math.sin(math.pi * min(1, t * .92 + .10))) ** (1.15 if t > .5 else .7); p = (x, y, z); cr = lambda s, q: (.5 - abs(noise3(p, s, q))) * 2 - .6; d = min(1, g * 3) * (.045 * cr(4.5, 5) + .026 * cr(11, 6) + .012 * cr(26, 7)) * min(1, (1 - t) * 6) * min(1, t * 8); V.append((x + d * .7, y, max(-.02, z + d)))
    add(V, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(k - 1)], 'snow', fix=False)
    for i in range(60): y = RNG.uniform(-1.8, 1.8); r = min(.09, .014 + RNG.exponential(.02)); clod((3.45 + RNG.uniform(0, .35), y, r * .45), r, i)
    icicles([((-1.1, s * .90, 2.50), (2.1, 0, 0), 5, .6) for s in (1, -1)] + [((.2, s * 1.355, 1.02), (.55, 0, 0), 3, .6) for s in (1, -1)] + [((-2.36, -.75, 1.38), (0, 1.5, 0), 5, .8)])


if __name__ == '__main__':
    reset(); cab(); frame(); track(); blade(); snow(); finish('snowcat')
