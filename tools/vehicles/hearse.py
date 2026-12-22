"""The hearse: a long black formal wagon of the eighties, chains on the back wheels, frozen lilies along the glass. No real maker's shape or badge.
Hips of the people in it: front .02, back -.82, height .68. The back is empty: who lies there depends on the story."""
from car import *
SETS = {'HearseBody': (['body'], 2048), 'HearseWheel': (['wheel'], 512)}
WHEELSETS = ('HearseWheel',); WHEELS = {'wheel': [(1.86, .80), (-2.02, .80)]}
PARTS = {'SM_Hearse_Body': ['HearseBody', 'HearseWheel']}; TRANS = 'SM_Hearse_Trans'; SNOW = {'snow': 'SM_Hearse_Snow'}
PAINT = (.008, .008, .010); BAKEPAINT = (.06, .06, .06); WEAR = .12; DIRT = .30; LOW = .95
SEAMS = ((.30, .05),); SPRAY = ((1.42, 1.3, .62), (-2.4, .8, .62), (3.0, .7, .5))
LAMPS = [(2.93, .72, .66)]; CABIN = (.2, 0, 1.40); GLOW = []; GROUND = -4
VIEWS = {'q': ((6.6, 4.3, 1.25), (.0, 0, .80), 46), 'back': ((-6.8, -4.0, 1.5), (-.6, 0, .85), 46), 'side': ((-.1, 10, 1.2), (-.1, 0, .85), 50), 'nose': ((5.0, 2.4, 1.15), (2.0, .2, .72), 45), 'inside': ((-2.85, .1, 1.35), (1.0, 0, .85), 19), 'rear': ((-1.0, 3.6, 1.25), (-2.1, .5, .85), 38)}
HW, FA, RA, R = .985, 1.86, -2.02, .365
BZ = .93          # the line under the windows


def ys(x, z):
    y = HW - .035 * ((BZ - z) / .62) ** 2 - (.010 if .62 < z < .66 else 0) if z < BZ else HW - .02 - (z - BZ) * .28
    return y - (.06 * ((x - 1.6) / 1.2) ** 2 if x > 1.6 else .05 * ((-1.9 - x) / 1.25) ** 2 if x < -1.9 else 0)
hood_z = lambda x: .955 - .065 * ((x - 1.08) / 1.75) ** 1.5 if x > 1.08 else .955
def ws(y, z, off=0): return (1.05 - (z - .94) * 1.10 + .10 * (1 - (y / .92) ** 2) - .10 + off, y, z)
S_ = lambda off: side(ys, off)


def shell():
    grp('body')
    S = [(-3.10, .30), (2.80, .30), (2.86, hood_z(2.84))] + [(x, hood_z(x)) for x in (2.4, 1.9, 1.5)] + [(1.06, .955), (.42, 1.525), (-3.00, 1.525), (-3.12, .95)]
    fd = P2([(-.42, .34), (1.02, .34), (1.05, .60), (1.04, .93), (.415, 1.475), (-.42, 1.475)], .04); fw = P2([(-.36, .965), (.93, .965), (.375, 1.435), (-.36, 1.435)], .035)
    rd = P2([(-1.36, .34), (-.49, .34), (-.49, 1.475), (-1.36, 1.475)], .04); rw = P2([(-1.30, .965), (-.55, .965), (-.55, 1.435), (-1.30, 1.435)], .035); lw = P2([(-2.62, .975), (-1.47, .975), (-1.47, 1.435), (-2.56, 1.435)], .06)
    fa, ra = disc(FA, R + .01, .425), P2([(-2.52, -.2), (-1.52, -.2), (-1.545, .30), (-1.66, .715), (-2.38, .715), (-2.495, .30)], .12)
    with both():
        panel(P2(S, .015).difference(fa).difference(ra).difference(fd.buffer(.0045)).difference(rd.buffer(.0045)).difference(lw), S_(0), .03, 'paint', .005, .09)
        for d, w in ((fd, fw), (rd, rw)): panel(d.difference(w), S_(.001), .035, 'paint', .005, .08); panel(d.buffer(.02).difference(d.buffer(-.02)), S_(-.036), .012, 'rubber', .003, .2); pane(w, S_, seal='chrome', w=.012)
        pane(lw, S_, seal='chrome', w=.012)
        for x, z1 in ((FA, 172), (RA, 0)):
            if z1: tube([(x + .427 * math.cos(a), ys(x + .427 * math.cos(a), R + .427 * math.sin(a)) + .002, R + .01 + .427 * math.sin(a)) for a in np.radians(np.linspace(-6, 186, 32))], .010, 'chrome', .0001, 8)
            else: tube([(-u, ys(-u, v) + .002, v) for u, v in sorted(ring(ra.exterior, .03).tolist(), key=lambda p: math.atan2(p[1] - .32, p[0] + RA)) if v > .325], .009, 'chrome', .0001, 8)
            arch(x, R + .01, .44, .50, .955)
        # bright lines: along the shoulder, the sill and a rubbing strip
        for a, b in ((-3.10, -1.368), (-1.352, -.497), (-.481, 1.03), (1.045, 2.82)):
            tube([(x, ys(x, .885) + .003, .885) for x in np.linspace(a, b, 7)], .0065, 'chrome', .0001, 8)
            if b < 1.04 and a > -1.4 or a > 2: tube([(x, ys(x, .36) + .003, .36) for x in np.linspace(a, b, 7)], .010, 'chrome', .0001, 8)
        [tube([(a, ys(a, .31) - .004, .305), (b, ys(b, .31) - .004, .305)], .012, 'steel', n=8) for a, b in ((-3.08, -2.47), (-1.57, 1.43), (2.30, 2.78))]
        for a, b in ((-3.0, -2.49), (-1.55, -1.37), (-1.35, -.50), (-.48, 1.02), (1.05, 1.42), (2.31, 2.80)): V = [(x, ys(x, .56) + o, z) for x in np.linspace(a, b, 5) for z, o in ((.535, .001), (.542, .012), (.578, .012), (.585, .001))]; add(V, [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) for i in range(4) for j in range(3)] + [(0, 1, 2, 3), (16, 19, 18, 17)], 'rubber')
        handle(-.29, ys(-.3, .82), .82); handle(-1.20, ys(-1.2, .82), .82)
        # mirror
        box((.93, .985, 1.0), (.09, .05, .05), 'paint', .012); box((.92, 1.075, 1.03), (.10, .17, .115), 'paint', .03, seg=3); box((.866, 1.075, 1.03), (.004, .145, .092), 'mirror', .001)
        # corners and the padded roof edge
        tube([(1.05, .935, .955), (.42, .795, 1.52)], .020, 'paint', n=12); tube([(-3.09, .915, .31), (-3.115, .925, .93), (-3.0, .755, 1.52)], .026, 'paint', .12, 12); tube([(-2.99, .795, 1.525), (.42, .800, 1.525)], .010, 'chrome', n=8)
        panel(P2([(-2.96, .95), (-2.64, .95), (-2.585, 1.51), (-2.94, 1.51)], .02), S_(.006), .01, 'vinylroof', .004, .06)
        # the S-shaped bars on the back pillar
        P = [(-2.71, 1.04), (-2.655, 1.09), (-2.70, 1.20), (-2.80, 1.27), (-2.85, 1.37), (-2.80, 1.42)]; tube([(x, ys(x, z) + .022, z) for x, z in P], .009, 'chrome', .05, 8)
        for x, z in (P[0], P[-1]): lathe([(.018, 0), (.018, .016), (.010, .026), (0, .028)], (x, ys(x, z) + .004, z), (0, 1, 0), 'chrome', 18, cap=False)
        # tall tail lamps in the corners
        box((-3.115, .855, .73), (.06, .12, .40), 'chrome', .015); box((-3.142, .855, .745), (.03, .092, .33), 'lampred', .012, seg=3); box((-3.142, .855, .555), (.03, .085, .06), 'reverse', .010, seg=3)
        chains()
    # vinyl roof
    dome(-3.02, .52, .80, 1.525, .125, 'vinylroof', .13, .42, front=.13, crown=.025)
    o = [(-.945, .94), (.945, .94), (.795, 1.53), (-.795, 1.53)]; op = poly([(-.885, .985), (.885, .985), (.745, 1.478), (-.745, 1.478)], .05)
    panel(poly(o, .01).difference(op), lambda y, z: ws(y, z), .03, 'paint', .005, .09); pane(op, lambda off: (lambda y, z: ws(y, z, off)), seal='chrome', w=.012)
    wiper(ws(.72, 1.005), ws(.12, 1.04), (1.10, .22, .965)); wiper(ws(-.02, 1.005), ws(-.60, 1.05), (1.10, -.48, .965)); box((1.09, 0, .945), (.10, 1.66, .025), 'plastic', .008)
    # bonnet with its two creases and a chrome spear
    hz = lambda x, y: hood_z(x) + .020 * (1 - (abs(y) / .9) ** 4) + .018 * max(0, 1 - ((abs(y) - .0) / .30) ** 6)
    E = [(x, ys(x, .86) - .022) for x in np.linspace(1.10, 2.80, 11)]; panel(poly(E + [(2.86, .55), (2.86, -.55)] + [(x, -y) for x, y in E[::-1]], .015), lambda x, y: (x, y, hz(x, y)), .03, 'paint', .008, .06)
    sweep([(x, 0, hz(x, 0) + .002) for x in np.linspace(1.14, 2.84, 12)], [(-.007, 0), (.007, 0), (.004, .008), (-.004, .008)], 'chrome')
    front(); back(); under(); inside()


def surround(x, y, z, w, h, t, d):
    """a chrome frame of four bars, w wide and h high outside, t thick and d deep"""
    for q in (1, -1): box((x, y, z + q * (h - t) / 2), (d, w, t), 'chrome', t * .3); box((x, y + q * (w - t) / 2, z), (d - .002, t, h - t), 'chrome', t * .3)


def front():
    X = 2.86; box((X - .05, 0, .66), (.06, 1.80, .42), 'black', .01)
    panel(poly([(-.925, .795), (.925, .795), (.915, .895), (-.915, .895)], .01), lambda y, z: (X + .002 - .05 * (y / .92) ** 4, y, z), .04, 'paint', .008, .08); box((X - .03, 0, .57), (.05, 1.80, .06), 'chrome', .01)
    # upright grille with its frame standing proud
    g = poly([(-.36, .46), (.36, .46), (.36, .90), (-.36, .90)], .02); panel(g.difference(g.buffer(-.030)), lambda y, z: (X + .075, y, z), .14, 'chrome', .008, .1); box((X - .0, 0, .68), (.01, .66, .40), 'black', .002)
    for i in range(23): box((X + .045, -.319 + i * .029, .68), (.040, .0085, .39), 'chrome', .003, seg=1)
    for z in (.575, .68, .785): box((X + .042, 0, z), (.03, .66, .008), 'chrome', .002, seg=1)
    tube([(X + .02, 0, .925), (X + .03, 0, .965)], .006, 'chrome'); lathe([(.030, 0), (.034, .004), (.034, .010), (.030, .013), (.026, .010), (.026, .004), (.030, 0)], (X + .024, 0, .995), (1, 0, 0), 'chrome', 28, cap=False)
    for s in (1, -1):
        surround(X + .010, s * .645, .69, .50, .23, .020, .050); box((X + .005, s * .645, .69), (.02, .46, .19), 'black', .006)
        for y in (.53, .745): surround(X + .047, s * y, .69, .196, .136, .013, .050); headlight(rect(s * y - .086, .634, s * y + .086, .746, .014), lambda off: (lambda a, b: (X + .068 + off, a, b)), n=16)
        box((2.805, s * (ys(2.80, .69) - .005), .69), (.13, .03, .20), 'chrome', .01, (0, 0, s * -6)); box((2.805, s * (ys(2.80, .69) + .010), .69), (.105, .02, .165), 'amber', .008, (0, 0, s * -6), 3)
        box((X + .115, s * .55, .42), (.04, .26, .07), 'chrome', .01); box((X + .135, s * .55, .42), (.012, .23, .045), 'amber', .008, seg=3); box((X + .15, s * .27, .455), (.07, .07, .16), 'rubber', .018, seg=3)
    bumper(1, X + .08, .44); box((X + .150, 0, .38), (.01, .31, .15), 'signplate', .003); text('REST 01', .062, 'markdark', lambda u, v: (X + .1562, u, .38 + v))
    panel(rect(-.90, .24, .90, .37, .03), lambda y, z: (X - .02 - .08 * (y / .9) ** 2, y, z), .02, 'plastic', .005, .2)


def bumper(s, x, z):
    P = smooth_path([(x - s * .52, -.88, z), (x - s * .40, -.975, z), (x - s * .10, -.975, z), (x, -.80, z), (x + s * .03, 0, z), (x, .80, z), (x - s * .10, .975, z), (x - s * .40, .975, z), (x - s * .52, .88, z)], .16)
    P = P if s > 0 else P[::-1]; sweep(P, [(-.04, -.085), (.018, -.085), (.034, -.05), (.036, 0), (.034, .05), (.018, .085), (-.04, .085)], 'chrome'); sweep([p + Vector((s * .036, 0, 0)) for p in P[8:-8]], [(-.004, -.014), (.008, -.010), (.008, .010), (-.004, .014)], 'rubber')


def back():
    X = -3.105; lean = lambda u, v, off=0: (X - .012 * (1 - (u / .9) ** 2) - off + (max(0, v - .93) * .20), -u, v)
    D = poly([(-.76, .50), (.76, .50), (.76, .95), (.635, 1.485), (-.635, 1.485), (-.76, .95)], .04); W = poly([(-.645, 1.0), (.645, 1.0), (.545, 1.425), (-.545, 1.425)], .05)
    O = poly([(-.93, .30), (.93, .30), (.935, .95), (.775, 1.525), (-.775, 1.525), (-.935, .95)], .02); panel(O.difference(D.buffer(.005)), lambda u, v: lean(u, v), .035, 'paint', .005, .09); panel(D.difference(W), lambda u, v: lean(u, v, .006), .035, 'paint', .006, .08); pane(W, lambda off: (lambda u, v: lean(u, v, .006 + off)), seal='chrome', w=.012)
    for z in (.62, .86): cyl((X - .02, .775, z - .04), (X - .02, .775, z + .04), .011, 'chrome', 10)
    box((X - .03, -.62, .80), (.025, .16, .045), 'chrome', .008); box((X - .022, 0, .70), (.012, .34, .16), 'signplate', .003); text('REST 01', .065, 'markdark', lambda u, v: (X - .0285, -u, .70 + v)); sweep([(X - .016, .74, .885), (X - .022, 0, .885), (X - .016, -.74, .885)], [(-.006, -.008), (.008, -.006), (.008, .006), (-.006, .008)][::-1], 'chrome')
    bumper(-1, X - .10, .43)


def under():
    box((-.2, 0, .27), (5.4, 1.5, .06), 'steel', .01); cyl((-2.3, -.35, .24), (-2.75, -.35, .24), .085, 'steel', 20); tube([(.8, -.3, .22), (-2.3, -.35, .22)], .026, 'steel'); tube([(-2.75, -.35, .23), (-3.18, -.40, .24)], .024, 'steel')
    for x in (FA, RA): cyl((x, -.75, R), (x, .75, R), .04, 'steel', 14)
    box((1.12, 0, .62), (.03, 1.80, .60), 'plastic', .005)
    # the well under the back floor
    box((-2.25, 0, .47), (1.70, .98, .34), 'steel', .01)


def chains():
    """snow chains on the back wheel: a ladder of links over the tread, held by a ring on the side"""
    x, y = WHEELS['wheel'][1]; h = .108; r0 = R + .008
    def link(a, b, up, w=.0085, m='bare'):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length * .68; t = d.normalized(); u = up.normalized(); c = (a + b) / 2; tube([c + t * (L * math.sin(q)) + u * (w * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 11)], .0034, m, .0001, 5)
    ring_ = lambda s, r: [Vector((x + r * math.cos(a), y + s * (h + .006), R + r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 53)]
    for s in (1,):
        P = ring_(s, R - .075)
        for i in range(52): t = (P[i + 1] - P[i]).normalized(); n = Vector((0, 1, 0)); link(P[i], P[i + 1], n if i % 2 else n.cross(t))
    for k in range(13):
        a = 2 * math.pi * k / 13 + .1; o = Vector((math.cos(a), 0, math.sin(a))); c = Vector((x, y, R)); tan = Vector((-math.sin(a), 0, math.cos(a)))
        Q = [c + o * (R - .075) + Vector((0, h + .008, 0)), c + o * (R - .035) + Vector((0, h + .008, 0)), c + o * (R - .004) + Vector((0, h - .008, 0))] + [c + o * (r0 + .002) + Vector((0, q, 0)) + tan * .010 * math.sin(q * 40) for q in np.linspace(h - .035, -h + .035, 6)] + [c + o * (R - .004) + Vector((0, -h + .008, 0)), c + o * (R - .05) + Vector((0, -h - .006, 0))]
        for i in range(len(Q) - 1): t = (Q[i + 1] - Q[i]).normalized(); link(Q[i], Q[i + 1], tan if i % 2 else t.cross(tan), .010)


def inside():
    dashboard(.62, .86, .93, .40, .34, wood=True, wx=.47); seat(.02, .40, .68, .60, .52, rake=16, m='velvet', floor=.34); seat(.02, -.40, .68, .60, .52, rake=16, m='velvet', floor=.34)
    cushion((.03, 0, .575), (.48, .20, .10), (0, -5, 0), 'velvet', tufts=2)
    cushion((-.78, 0, .535), (.52, 1.46, .16), (0, -5, 0), 'velvet', tufts=3); cushion((-1.06, 0, .86), (.56, 1.42, .13), (0, 74, 0), 'velvet', tufts=4)
    box((-.2, 0, .325), (2.6, 1.72, .03), 'carpet', .008)
    # the back: carpeted floor, rollers and rails, pegs, a low wall in front of it
    box((-2.18, 0, .635), (1.78, 1.50, .05), 'wood', .008); tube([(-1.26, -.70, 1.10), (-1.26, .70, 1.10)], .012, 'chrome')
    for y in (-.36, .36): box((-2.18, y, .667), (1.66, .035, .014), 'chrome', .004)
    for y in (-.12, .12): box((-2.18, y, .667), (1.66, .030, .012), 'chrome', .004)
    for x in (-1.5, -1.9, -2.3, -2.7, -3.0): cyl((x, -.24, .675), (x, .24, .675), .017, 'rubber', 14)
    for x, y in ((-1.36, .28), (-1.36, -.28)): cyl((x, y, .66), (x, y, .77), .017, 'chrome', 14); cyl((x, y, .76), (x, y, .79), .034, 'rubber', 16)
    with both():
        panel(P2([(-3.02, .64), (-1.42, .64), (-1.42, .95), (-3.02, .95)], .02, [disc(RA, R + .01, .45)]), S_(-.06), .012, 'velvet', .004, .15); panel(P2([(-1.34, .36), (.98, .36), (.98, .93), (-1.34, .93)], .03), S_(-.055), .012, 'velvet', .004, .15)
        # gathered curtains drawn back at both ends of the long window
        for a, b in ((-2.62, -2.36), (-1.66, -1.45)):
            V, F = [], []; n, m = 40, 9
            for i in range(n + 1):
                for j in range(m): t = j / (m - 1); z = .965 + .49 * t; q = 1 - .35 * math.sin(math.pi * min(1, t * 1.6)) if t < .62 else 1; x = (a + b) / 2 + ((a - (a + b) / 2) + (b - a) * i / n) * q; V.append((x, ys(x, z) - .040 + .010 * math.sin(i * 1.55) * (.6 + .4 * t), z))
            F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(m - 1)]; o = add(V, F, 'curtain', fix=False); d = o.data.copy(); d.flip_normals(); q = bpy.data.objects.new('p', d); q['group'] = 'body'; bpy.context.collection.objects.link(q)
        lilies()
    box((-1.3, 0, 1.548), (3.3, 1.46, .012), 'liner', .004); box((-1.9, 0, 1.532), (.22, .10, .02), 'reverse', .008)
    box((.40, 0, 1.44), (.02, .22, .06), 'plastic', .008); box((.388, 0, 1.44), (.004, .20, .048), 'mirror', .001)


def lilies():
    """funeral flowers along the glass, stiff with frost"""
    rng = np.random.default_rng(8)
    for i in range(17):
        x = -2.56 + i * .067 + rng.normal(0, .015); y = .685 + rng.normal(0, .02); z0 = .665; top = Vector((x + rng.normal(0, .06), y + rng.uniform(-.02, .05), rng.uniform(1.00, 1.22))); tube([(x, y, z0), ((x + top.x) / 2, y - .02, (z0 + top.z) / 2), top], .0035, 'leaf', .08, 5)
        d = Vector((rng.normal(0, .6), rng.uniform(-.4, 1.0), rng.uniform(-.5, .6))).normalized(); u, v, d = basis(d)
        if i % 4 == 3:           # still a bud
            lathe([(0, 0), (.008, .01), (.014, .045), (.011, .085), (0, .11)], top, d, 'lily', 10); continue
        for k in range(5): a = k * 1.257; e = top + d * .075 + (u * math.cos(a) + v * math.sin(a)) * .018; tube([top, e], .0012, 'leaf', n=4); lathe([(0, -.006), (.0035, 0), (0, .006)], e, u, 'amberpaint', 6)
        for k in range(6):          # six petals, bent back at the tips
            a = k * math.pi / 3; o = u * math.cos(a) + v * math.sin(a); s = d.cross(o); V = []
            for t, w, out, up in ((0, .004, .005, 0), (.25, .017, .015, .040), (.55, .026, .040, .078), (.8, .018, .078, .092), (1, .001, .108, .072)): V += [top + o * out + d * up - s * w, top + o * (out + .004) + d * (up - .007), top + o * out + d * up + s * w]
            F = [(j * 3 + q, j * 3 + q + 1, j * 3 + q + 4, j * 3 + q + 3) for j in range(4) for q in range(2)]; q = add(V, F, 'lily', fix=False); e = q.data.copy(); e.flip_normals(); b = bpy.data.objects.new('p', e); b['group'] = 'body'; bpy.context.collection.objects.link(b)
        for k in range(2):
            c = Vector((x, y, rng.uniform(.70, .90))); o = Vector((rng.normal(), rng.normal() * .4, rng.uniform(.2, .8))).normalized(); s = o.cross(Vector((0, 0, 1))).normalized(); V = [c, c + o * .06 + s * .012, c + o * .13, c + o * .06 - s * .012]; add(V + V, [(0, 1, 2, 3), (7, 6, 5, 4)], 'leaf', fix=False)


def snow():
    top = onto('body'); grp('snow')
    drift(rough(rect(-2.95, -.74, .28, .74, .14), .10, 2, 2), top, h=.10, seed=1, edge=.16, step=.05)
    drift(poly([(1.16, -.84), (1.75, -.80), (1.98, -.45), (1.70, -.05), (2.05, .35), (1.80, .78), (1.16, .84)], .12), top, h=.055, seed=2, edge=.10)
    drift(rect(1.05, -.84, 1.17, .84, .03), lambda x, y: (x, y, .965), h=.045, seed=3, edge=.05)
    drift(poly([(-3.235, -.86), (-3.14, -.90), (-3.14, .90), (-3.235, .86)], .02), lambda x, y: (x, y, .512), h=.05, seed=4, edge=.045, step=.03)
    with both(): drift(rect(2.0, .76, 2.6, .90, .05), top, h=.035, seed=5, edge=.05)
    icicles([((2.90, -.75, .355), (0, 1.5, 0), 5, .6), ((-3.22, -.8, .345), (0, 1.6, 0), 5, .6)] + [((-1.5, s * .945, .30), (2.8, 0, 0), 5, .6) for s in (1, -1)])


if __name__ == '__main__':
    reset(); shell(); x, y = WHEELS['wheel'][0]; wheel('wheel', x, y, R, .215, 'chrome', .215); snow(); finish('hearse')
