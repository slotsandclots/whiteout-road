"""An open wooden motorboat, 5.2 m, and the trailer it stands on. Two meshes: the boat alone also stands on trestles in the boat shed.
The boat's origin is under its middle at the keel, the trailer's on the road under its axle. The boat sits on the trailer at BOAT_ON. The bow looks to +x, where the drawbar is."""
from car import *
import weather
weather.TABLE.update({'hullwhite': ((.50, .50, .46), .48, 0, 0, .9, .35, .9, .5), 'hullred': ((.21, .022, .016), .55, 0, 0, .9, .4, .9, .5), 'hullblue': ((.030, .085, .13), .42, 0, 0, .9, .3, .7, .3), 'thwart': ((.16, .075, .030), .5, 0, 0, .5, 0, .3, 1.0), 'boatin': ((.20, .23, .22), .6, 0, 0, .5, .1, .6, .8), 'motorgrey': ((.10, .11, .115), .35, 0, 0, .6, .3, .4, .1), 'motorband': ((.42, .06, .02), .35, 0, 0, .4, .2, .3, .1), 'galv': ((.30, .31, .32), .48, .8, 0, .1, .8, 1.0, .3)})
SETS = {'BoatHull': (['boat'], 2048), 'BoatTrailer': (['trailer'], 2048), 'BoatWheel': (['wheel'], 512)}
PARTS = {'SM_Boat': ['BoatHull'], 'SM_Boat_Trailer': ['BoatTrailer', 'BoatWheel']}; WHEELSETS = ('BoatWheel',); WHEELS = {'wheel': [(0, 1.06)]}; TRANS = 'SM_Boat_Trailer'; FOLDER = 'Boat'; SNOW = {'snow': 'SM_Boat'}
PAINT = (.03, .085, .13); LOW = .7; SEAMS = ((.9, .3), (.6, .2)); SPRAY = (); WEAR = .8; LAMPS = []; CABIN = (0, 0, -5); GLOW = []; FLAT = True
BOAT_ON = (.35, 0, .62); MOVE = {'SM_Boat': (-BOAT_ON[0], 0, -BOAT_ON[2])}
VIEWS = {'bow': ((5.6, 2.3, 2.1), (3.1, 0, 1.0), 48), 'q': ((7.2, 4.6, 1.9), (.3, 0, .85), 42), 'stern': ((-6.4, 3.6, 2.0), (0, 0, .85), 42), 'in': ((-3.4, 1.9, 2.9), (.4, 0, .9), 34), 'side': ((.2, 10, 1.3), (.4, 0, .8), 46)}
L = 5.2


def hull(t, s, off=0):
    """t: 0 at the stern to 1 at the bow; s: -1 to 1 from gunwale to gunwale, 0 at the keel"""
    x = -L / 2 + L * t; b = .86 * (1 - max(0, (t - .42) / .58) ** 2.5) * (1 - .10 * (1 - t) ** 2); k = .26 * max(0, (t - .62) / .38) ** 2.4 * 1.3; sh = .70 + .22 * max(0, t - .3) ** 1.7
    a = abs(s); n = 5; st = (a * n) % 1 if a < .999 else 1; lap = .013 * (1 - st) if off == 0 else 0; f = math.sin(a * math.pi / 2 * .96) ** (1.0 - .25 * (1 - t)); g = (1 - math.cos(a * math.pi / 2)) ** 1.05
    x += .30 * g * max(0, t - .72) / .28 * 1.0; y = b * f + (lap - off) * (.3 + .7 * a); z = k + (sh - k) * (.16 * a + .84 * g) - lap * .8 * (1 - a) + off * (1 - .6 * a); return (x, math.copysign(max(0, y), s), z)


def boat():
    grp('boat'); nt = 70; S = []
    for i in range(6): S += [i / 5] if i == 5 else [i / 5 + 1e-4, i / 5 + .07, i / 5 + .14, i / 5 + .1999]
    S = [-s for s in S[::-1]] + S; ns = len(S)
    for off, m0 in ((0, None), (.022, 'boatin')):
        V = [hull(i / nt, s, off) for i in range(nt + 1) for s in S]; F = [(i * ns + j, i * ns + j + 1, (i + 1) * ns + j + 1, (i + 1) * ns + j) for i in range(nt) for j in range(ns - 1)]
        if m0: F = [f[::-1] for f in F]; o = add(V, F, m0, fix=False)
        else:
            for m, lo, hi in (('hullred', 0, .40), ('hullwhite', .40, .80), ('hullblue', .80, 1.01)): add(V, [f[::-1] for f in F if lo <= abs((S[f[0] % ns] + S[f[1] % ns]) / 2) < hi], m, fix=False)
    for o in bpy.data.objects:          # outside looks out, inside looks in
        if o.data.materials[0].name in ('hullred', 'hullwhite', 'hullblue', 'boatin'):
            p = max(o.data.polygons, key=lambda p: abs(p.center.y)); want = 1 if o.data.materials[0].name != 'boatin' else -1
            if p.normal.y * p.center.y * want < 0: o.data.flip_normals()
    q = [hull(0, s) for s in np.linspace(-1, 1, 41)]; p = poly([(y, z) for _, y, z in q], .004); [panel(p if s > 0 else __import__('shapely').affinity.scale(p, -1, 1, origin=(0, 0)), lambda u, v, s=s: (-L / 2 + (.045 if s > 0 else 0), s * u, v), .02, 'boatin' if s > 0 else 'hullblue', .004, .1) for s in (1, -1)]
    for s in (1, -1):
        P = [Vector(hull(t, s)) + Vector((0, 0, .012)) for t in np.linspace(0, 1, 40)]; sweep(P, [(-.030, -.02), (.030, -.02), (.030, .02), (-.030, .02)], 'thwart'); sweep([p + Vector((0, s * .022, -.055)) for p in P], [(-.012, -.02), (.012, -.02), (.012, .02), (-.012, .02)], 'thwart')
        text('MARTHA ANN', .13, 'markdark', lambda u, v, s=s: (lambda t: (Vector(hull(t, s * (.70 + v * .85))) + Vector((0, s * .0085, 0)))[:])(.76 - s * u / L), .001)
        for x in (.32,): t = .60; c = Vector(hull(t, s)); cyl(c, c + Vector((0, 0, .07)), .022, 'galv', 12); tube([c + Vector((-.045, 0, .13)), c + Vector((-.03, 0, .075)), c + Vector((.03, 0, .075)), c + Vector((.045, 0, .13))], .010, 'galv', .02, 8)
    [text(q, .11, 'white', lambda u, v, y=y: (-L / 2 - .0225, y - u, .50 + v)) for q, y in (('PORT', .43), ('ANSEL', -.43))]; sweep([Vector(hull(t, 0)) + Vector((0, 0, -.02)) for t in np.linspace(0, .97, 40)] + [Vector(hull(1, s)) + Vector((.012, 0, 0)) for s in np.linspace(.05, 1, 12)], [(-.022, -.035), (.022, -.035), (.022, .035), (-.022, .035)], 'hullred', up=(0, 1, 0))
    for t in np.arange(.06, .95, .058):          # ribs
        P = [hull(t, s, .030) for s in np.linspace(-.97, .97, 25)]; sweep(P, [(-.016, -.010), (.016, -.010), (.016, .010), (-.016, .010)], 'boatin', up=(1, 0, 0))
    for t, w, z in ((.10, .34, .44), (.40, .24, .43), (.66, .24, .47)): y = abs(hull(t, .74, .03)[1]) - .005; x = -L / 2 + L * t; box((x, 0, z), (w, 2 * y, .034), 'thwart', .008)
    for i in range(7): y = -.36 + i * .12; box((-.35, y, .155 + .02 * abs(i - 3) ** 1.3 * .35), (3.4, .105, .018), 'thwart', .004)
    # oars, a coil of rope, an anchor, a bailing can
    for s in (1, -1): a, b = Vector((-1.75, s * .34, .50)), Vector((.95, s * .24, .53)); cyl(a, b, .022, 'thwart', 14, .004); d = (b - a).normalized(); plate([(-.0, -.06), (.50, -.075), (.55, -.05), (.55, .05), (.50, .075), (0, .06)], 'y', 0, .012, 'thwart', .02, .004) and None if False else box(b + d * .22, (.52, .13, .014), 'thwart', .006, (0, 0, 0))
    r = np.random.default_rng(4)
    for i in range(9): q = .15 + .012 * (i % 3); tube([(1.62 + q * math.cos(a), .02 + q * math.sin(a), .34 + .022 * i + .006 * math.sin(a * 3 + i)) for a in np.linspace(0, 2 * math.pi, 33)], .012, 'rope', 0, 7)
    # outboard motor, tipped up
    old = set(bpy.data.objects); box((-.10, 0, .36), (.34, .27, .30), 'motorgrey', .07, seg=5); box((-.10, 0, .28), (.345, .275, .035), 'motorband', .015); text('NORTHWAY 15', .05, 'white', lambda u, v: (-.10 - u, .1365, .40 + v)); text('NORTHWAY 15', .05, 'white', lambda u, v: (-.10 + u, -.1365, .40 + v)); box((-.09, 0, -.12), (.15, .09, .62), 'motorgrey', .03, seg=3); box((-.15, 0, -.40), (.34, .20, .018), 'motorgrey', .006); box((-.09, 0, -.55), (.17, .035, .30), 'motorgrey', .012)
    lathe([(0, -.20), (.035, -.16), (.052, -.06), (.052, .08), (.03, .14), (0, .15)], (-.13, 0, -.56), (1, 0, 0), 'motorgrey', 24, cap=False); [move(plate([(-.03, .03), (-.055, .11), (-.02, .145), (.04, .13), (.045, .06), (.02, .03)], 'x', 0, .006, 'galv', .01, .002), (-.29, 0, -.56), (0, 0, 0)) for a in range(1)]
    for a in (0, 120, 240): o = box((0, 0, .085), (.010, .085, .11), 'galv', .004, (0, 0, 24)); o.data.transform(Matrix.Translation((-.29, 0, -.56)) @ Matrix.Rotation(math.radians(a), 4, 'X'))
    box((.10, 0, .02), (.12, .20, .28), 'motorgrey', .02); tube([(.05, .02, .30), (.25, .05, .33), (.52, .08, .36)], .018, 'plastic', .05, 10); cyl((.42, .066, .348), (.55, .084, .364), .024, 'rubber', 14, .006)
    M = Matrix.Translation((-L / 2 - .06, 0, .66)) @ Matrix.Rotation(math.radians(38), 4, 'Y')
    for o in bpy.data.objects:
        if o not in old: o.data.transform(M)
    for o in bpy.data.objects:
        if o['group'] == 'boat': o.data.transform(Matrix.Translation(BOAT_ON))


def trailer():
    grp('trailer'); z = .46; P = [(-2.0, .62, z), (.6, .62, z), (2.2, .06, z), (3.9, .06, z)]
    for s in (1, -1): sweep(smooth_path([Vector((x, s * y, h)) for x, y, h in P], .12), [(-.025, -.045), (.025, -.045), (.025, .045), (-.025, .045)], 'galv')
    for x in (-1.95, -.5, .75): y = .62 if x < .6 else .57; box((x, 0, z - .01), (.07, 2 * y, .07), 'galv', .006)
    cyl((0, -.95, .33), (0, .95, .33), .035, 'steel', 16); [box((0, s * .62, z - .08), (.62, .06, .045), 'steel', .012) for s in (1, -1)]
    for s in (1, -1):
        V = []; n = 22
        for i in range(n + 1):
            a = math.radians(8 + 164 * i / n)
            for dy, r in ((-.12, .40), (-.12, .42), (.10, .42), (.12, .40)): V.append((r * math.cos(a), s * (1.06 + dy), .33 + r * math.sin(a)))
        add(V, [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for i in range(n) for j in range(3)], 'galv'); box((-.0, s * .80, .72), (.05, .40, .02), 'galv', .004) if False else tube([(0, s * .62, z), (0, s * .80, .60), (0, s * .95, .735)], .018, 'galv', .05, 8)
        # bunks that carry the hull, with carpet
        for x in (-1.6, .55): box((x, s * .40, .60), (.05, .05, .26), 'galv', .006)
        o = box((0, 0, 0), (2.7, .11, .06), 'carpet', .012); move(o, (-.5, s * .42, .735), (s * 24, 0, 0))
        box((-2.06, s * .62, .46), (.035, .20, .13), 'steel', .01); lamp((-2.08, s * .67, .46), .042, 'lampred', .02, (-1, 0, 0)) if False else box((-2.083, s * .62, .475), (.012, .17, .07), 'markred', .004); box((-2.083, s * .62, .415), (.012, .17, .03), 'amberpaint', .003)
    box((-2.09, 0, .46), (.012, .34, .13), 'signplate', .003); text('BT 0417', .07, 'markdark', lambda u, v: (-2.0965, -u, .46 + v))
    # drawbar, coupling, prop stand, winch
    lathe([(0, 0), (.045, .01), (.05, .05), (.045, .09), (0, .10)], (3.98, 0, .42), (0, 0, 1), 'steel', 24, cap=False); box((3.86, 0, .49), (.30, .09, .07), 'steel', .015); tube([(3.80, 0, .54), (3.95, 0, .60), (4.02, 0, .58)], .012, 'galv', .04, 8); tube([(3.45, .13, .92), (3.45, .13, .16)], .026, 'galv'); lathe([(.045, -.03), (.10, -.03), (.11, 0), (.10, .03), (.045, .03)], (3.45, .13, .11), (0, 1, 0), 'rubber', 28); tube([(3.45, .13, .92), (3.55, .13, .95), (3.55, .13, 1.02)], .010, 'galv', .02, 7); box((3.45, .09, .48), (.08, .12, .10), 'steel', .01)
    box((3.40, 0, .84), (.07, .07, .74), 'galv', .006); box((3.31, 0, 1.17), (.13, .16, .06), 'markred', .01); cyl((3.33, -.10, 1.25), (3.33, .10, 1.25), .055, 'galv', 20, .006); tube([(3.33, -.11, 1.25), (3.33, -.17, 1.25), (3.43, -.17, 1.10), (3.43, -.27, 1.10)], .011, 'galv', .02, 8); box((3.22, 0, 1.03), (.10, .16, .09), 'rubber', .02, (0, 28, 0)); box((3.31, 0, 1.03), (.14, .06, .05), 'galv', .006); tube([(3.30, 0, 1.29), (3.05, 0, 1.12)], .012, 'markorange', 0, 6)
    [tube([(x, s * .62, z), (x + .02, s * .84, 1.02), (x + .04, s * .88, BOAT_ON[2] + .72), (x + .04, 0, BOAT_ON[2] + .80)], .006, 'markorange', .02, 6) for x in (-1.3,) for s in (1, -1)]
    tube([(3.9, .05, .42), (4.1, .10, .20), (4.22, .02, .03), (4.35, -.14, .025)], .012, 'galv', .08, 6)


def snow():
    top = onto('boat'); grp('snow'); x, z = BOAT_ON[0], BOAT_ON[2]
    def inside(u, v): return (u, v, z + .17 + .10 * abs(v) ** 2)
    def width(t):        # how far the hull is from the middle where the snow meets it
        for a in np.linspace(.02, .9, 60):
            q = hull(t, a, .03)
            if q[2] >= .16 + .10 * q[1] ** 2: return x + q[0], abs(q[1]) - .05
    P = [q for q in map(width, np.linspace(.07, .92, 28)) if q and q[1] > .06]; drift(rough(Polygon(P + [(a, -b) for a, b in P[::-1]]), .04, 2.2, 3), inside, h=.13, seed=4, edge=.16, step=.055)
    for t, w in ((.10, .30), (.40, .20), (.66, .20)): u = x - L / 2 + L * t; h = {.10: .44, .40: .43, .66: .47}[t]; drift(rough(rect(u - w / 2, -.52, u + w / 2, .52, .04), .05, 4, int(t * 10)), lambda a, b, h=h: (a, b, z + h + .018), h=.07, seed=int(t * 50), edge=.08, step=.035)
    drift(rough(rect(x + 1.75, -.12, x + 2.3, .12, .05), .03, 4, 9), lambda a, b: (a, b, z + .56), h=.10, seed=8, edge=.10, step=.03)


if __name__ == '__main__': reset(); boat(); trailer(); wheel('wheel', 0, 1.06, .33, .19); snow(); finish('boat')
