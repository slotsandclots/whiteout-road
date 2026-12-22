"""An army tent, sagging under snow, its door tied back. The way in is on the side of +X. Loaded by the game like a vehicle, so scenes place it the same way."""
from car import *
SETS = {'TentCloth': (['cloth'], 2048), 'TentThings': (['things'], 1024)}
WHEELSETS = (); WHEELS = {}
PARTS = {'SM_Tent_Cloth': ['TentCloth'], 'SM_Tent_Things': ['TentThings']}; TRANS = 'SM_Tent_Trans'; SNOW = {'snow': 'SM_Tent_Snow'}
PAINT = (.10, .10, .06); SPRAY = (); SEAMS = ((1.70, .5), (2.7, .4)); LOW = .9
LAMPS = [(2.9, .0, -5)]; CABIN = (.3, 0, 2.05); GLOW = [((-1.7, -.55, .5), (1, .62, .28))]; GROUND = -9
VIEWS = {'q': ((8.0, 5.4, 1.9), (0, 0, 1.2), 42), 'back': ((-7.4, -5.6, 2.2), (0, 0, 1.2), 42), 'side': ((0, 10, 1.7), (0, 0, 1.3), 44), 'nose': ((5.4, 1.0, 1.6), (0, 0, 1.2), 34), 'inside': ((2.2, .1, 1.7), (-1.5, 0, 1.0), 19)}
LX, LY, EZ, RZ = 2.6, 2.2, 1.68, 2.72
POLES = (-2.55, 0, 2.55)


def cloth(f, nu, nv, m='canvas', g='cloth', thick=.006):
    """a sheet f(u, v) with u and v from 0 to 1, seen from both sides"""
    grp(g); P = [Vector(f(i / nu, j / nv)) for i in range(nu + 1) for j in range(nv + 1)]; k = nv + 1; F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(nu) for j in range(nv)]
    o = add(P, F, m, fix=False); N = [v.normal.copy() for v in o.data.vertices]; add([p - n * thick for p, n in zip(P, N)], [q[::-1] for q in F], m, fix=False)
    E = [i * k for i in range(nu + 1)] + [nu * k + j for j in range(1, k)] + [i * k + nv for i in range(nu - 1, -1, -1)] + [j for j in range(nv - 1, 0, -1)]; n = len(E); add([P[e] for e in E] + [P[e] - N[e] * thick for e in E], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], m)


def between(x):          # 0 at the poles, 1 half way
    a = [p for p in POLES if p <= x + 1e-6][-1:] or [POLES[0]]; b = [p for p in POLES if p > a[0] + 1e-6][:1] or [POLES[-1] + .01]; return math.sin(math.pi * min(1, max(0, (x - a[0]) / (b[0] - a[0]))))


def roof(s, x, t, off=0):
    """t from 0 at the ridge to 1 at the eaves (a little past them)"""
    q = between(x); y = LY * 1.05 * t; z = RZ - (RZ - EZ) * t; z -= .13 * q * (1 - .45 * t) + .10 * math.sin(math.pi * min(1, t)) * (.5 + .8 * q) + .035 * (1 - t) ** 6 * q
    z += .030 * noise3((x, s * y, 0), 1.1, 4) + .012 * math.sin((x * 2.1 + s * t * 2.6) * 2.4) * math.sin(math.pi * min(1, t)) * q + .006 * noise3((x * 3, s * y * .7, 1), 2.6, 6)
    return (x, s * y, z + off)


def wall_y(s, x, h):     # h from 0 at the ground to 1 at the eaves
    b = 1 - h; return s * (LY + .05 * math.sin(math.pi * h) * between(x) * -1.6 + b * .10 + .022 * math.sin(x * 9 + math.sin(x * 2.3) * 2) * (b * .9 + .15) + .014 * noise3((x * 2, 0, h), 1.8, 7))


def eave(s, x): return roof(s, x, 1 / 1.05)[2]


def canvas():
    for s in (1, -1):
        cloth((lambda s: lambda u, v: roof(s, (LX + .10) * (2 * u - 1) * s, v))(s), 120, 44)
        cloth((lambda s: lambda u, v: (LX * (1 - 2 * u) * s, wall_y(s, LX * (1 - 2 * u) * s, v), eave(s, max(-LX, min(LX, LX * (1 - 2 * u) * s))) * v - .02))(s), 120, 26)
        # flap hanging over the eaves
        cloth((lambda s: lambda u, v: (lambda x: Vector(roof(s, x, 1.0)) + Vector((0, s * (.012 + .012 * math.sin(x * 11)) * v, -.15 * v - .010 * math.sin(x * 8) * v)))((LX + .10) * (1 - 2 * u) * s))(s), 110, 4)
        # mud cloth along the ground
        cloth((lambda s: lambda u, v: (LX * (1 - 2 * u) * s, s * (LY + .10 + .32 * (1 - v) + .02 * noise3((u * 9, v, 0), 2, 1)), .012 + .03 * v + .015 * noise3((u * 12, v * 2, 0), 2, 2)))(s), 60, 5)
    def end(X, s, door):
        """gable wall. s: which way it looks; door: half width of the opening"""
        def top(y): return roof(1 if y >= 0 else -1, X, min(1, abs(y) / (LY * 1.05)))[2] - .012
        def f(y, v):
            z = -.02 + (top(y) + .02) * v; w = .022 * math.sin(y * 8.5 + 1.3 * math.sin(y * 2)) * (1 - v * .7) + .014 * noise3((y, 0, z), 1.7, 8); return (X + s * (w + .05 * (1 - v) + .04 * math.sin(math.pi * v)), y * ((1 + (abs(wall_y(1, X * .98, min(1, z / EZ))) + .035 - LY) / LY) if abs(y) > door else 1), z)
        if not door: cloth(lambda u, v: f(LY * (2 * u - 1) * s, v), 90, 34); return
        for q in (1, -1): cloth((lambda q: lambda u, v: f((q * (door + (LY - door) * u) if q * s > 0 else q * (LY - (LY - door) * u)), v))(q), 34, 34)
        cloth(lambda u, v: (lambda y: (f(y, 1)[0] + s * .004, y, (top(y) - 1.98 - .03 * math.cos(y * 4)) * v + 1.98 + .03 * math.cos(y * 4)))(door * (2 * u - 1) * s), 24, 12)
        # the door cloths, gathered and tied to both sides
        for q in (1, -1):
            def g(u, v, q=q):
                z = 1.99 * v; tie = math.exp(-((z - 1.15) / .33) ** 2); half = .27 * (1 - .74 * tie) * (.85 + .3 * (z < 1.1)); y = q * (door + .06) + (u - .5) * 2 * half * s * 1.0; a = math.sin(u * math.pi * 7 + z * .6); return (X + s * (.07 + .05 * tie + (.055 - .02 * tie) * a + .02 * noise3((u * 3, z, q), 2, 3)), y, z + .008)
            cloth(g, 46, 40); grp('cloth'); tube([(X + s * (.12 + .075 * math.sin(t)), q * (door + .06) + .085 * math.cos(t), 1.15 + .008 * math.sin(3 * t)) for t in np.linspace(0, 2 * math.pi, 15)], .008, 'rope', .0001, 6)
    end(LX, 1, .62); end(-LX, -1, 0)
    # corners: a strip laced round where two walls meet
    for X, s in ((LX, 1), (-LX, -1)):
        for q in (1, -1):
            def c(u, v, X=X, s=s, q=q):
                h = max(0, v); z = -.02 + (eave(q, X) + .0) * v; a = Vector((X - s * .16, wall_y(q, X - s * .16, h) + q * .012, z)); b = Vector((X + s * (.115 + .05 * (1 - v)), q * (abs(wall_y(1, X * .98, h)) + .075), z)); e = Vector((X + s * (.055 + .05 * (1 - v) + .04 * math.sin(math.pi * v) + .022), q * (LY - .20), z)); return a * (1 - u) ** 2 + b * 2 * u * (1 - u) * 1 + e * u * u
            cloth(c if s * q < 0 else (lambda u, v, c=c: c(1 - u, v)), 10, 26); grp('cloth')
    # a strip sewn over the tops of the door cloths
    def head(u, v): y = (2 * u - 1) * 1.02; return (LX + .035 + .155 * math.sin((1 - v) * 1.45) ** .8 + .010 * math.sin(y * 16) * (1 - v), y, 1.84 + .24 * v + .012 * math.cos(y * 7))
    cloth(head, 60, 8); grp('cloth'); [bolt((LX + .05, y, 2.065), (1, 0, .3), .012, 'bare') for y in np.linspace(-.95, .95, 9)]
    # ridge seam and patches
    grp('cloth')
    for x, t, s, w, h in ((-1.3, .45, 1, .24, .18), (1.7, .7, -1, .20, .26)): panel(rect(x - w / 2, t - h / 4, x + w / 2, t + h / 4, .01), (lambda s: lambda u, v: roof(s, u, -v if 0 else v, .010))(s) if s < 0 else (lambda u, v: roof(1, -u if 0 else u, v, .010)), .003, 'canvas', .001, .05)


def frame():
    grp('things')
    for x in POLES:
        a = roof(1, x, 0)[2] - .05; tube([(x - .02 * np.sign(x), 0 if x < 2 else 0, a - .0), (x - .02 * np.sign(x), .0, a - .30)], .024, 'steel') if x > 2 else tube([(x - .04 * np.sign(x), 0, 0), (x - .04 * np.sign(x), 0, a)], .026, 'steel')
        for s in (1, -1): e = roof(s, x, .97); tube([(x - .04 * np.sign(x), 0, a - .02), (x - .04 * np.sign(x), e[1] - s * .05, e[2] - .05), (x - .04 * np.sign(x), s * (LY - .08), 0)], .020, 'steel', .08, 10)
    P = [Vector(roof(1, x, 0)) - Vector((0, 0, .035)) for x in np.linspace(-LX, LX, 25)]; tube(P, .018, 'steel', .0001, 8)
    # guy ropes with wooden runners, pegs
    for s in (1, -1):
        for x in (-2.55, -1.28, 0, 1.28, 2.55):
            a = Vector(roof(s, x, 1.0)); b = Vector((x * 1.06, s * 3.55, .03)); c = (a + b) / 2 - Vector((0, 0, .05)); tube([a, c, b], .006, 'rope', .6, 6); d = a + (b - a) * .68 - Vector((0, 0, .035)); box(d, (.022, .10, .035), 'woodraw', .006, (math.degrees(math.atan2(b.z - a.z, abs(b.y - a.y))) * s, 0, 0)); tube([b + Vector((0, -s * .03, .10)), b + Vector((0, s * .05, -.15))], .014, 'steel', n=8)
    for x, s in ((LX, 1), (-LX, -1)):
        for y in (.95, -.95): a = Vector(roof(1 if y > 0 else -1, x, abs(y) / LY)); b = Vector((x + s * 1.65, y * 1.5, .03)); tube([a, (a + b) / 2 - Vector((0, 0, .06)), b], .006, 'rope', .6, 6); tube([b + Vector((-s * .03, 0, .10)), b + Vector((s * .05, 0, -.15))], .014, 'steel', n=8)


def cot(x, y, blanket=True, seed=1):
    for q in (-.33, .33): tube([(x - .95, y + q, .42), (x + .95, y + q, .42)], .017, 'woodraw', n=8)
    for d in (-.72, 0, .72):
        for a in (1, -1): tube([(x + d, y - .33 * a, 0), (x + d, y + .33 * a, .41)], .013, 'woodraw', n=8)
    V = [(x - .93 + 1.86 * i / 16, y - .33 + .66 * j / 8, .425 - .035 * math.sin(math.pi * j / 8)) for i in range(17) for j in range(9)]; F = [(i * 9 + j, (i + 1) * 9 + j, (i + 1) * 9 + j + 1, i * 9 + j + 1) for i in range(16) for j in range(8)]; o = add(V, F, 'canvas', fix=False); d = o.data.copy(); d.flip_normals(); q = bpy.data.objects.new('p', d); q['group'] = 'things'; bpy.context.collection.objects.link(q)
    if blanket: drift(rect(x - .60, y - .36, x + .92, y + .36, .06), lambda a, b: (a, b, .40), 'blanket', .085, .035, .05, seed, 1.0); cushion((x - .74, y, .47), (.30, .46, .10), (0, 5, 4), 'pillow', .03, 1)


def things():
    grp('things'); cot(-1.35, 1.55, True, 3); cot(-1.35, -1.55, True, 6); cot(.85, -1.55, False)
    # folding table with papers, a field radio, a lamp, mugs
    x, y = -.05, 1.45; box((x + .75, y, .74), (1.25, .62, .03), 'woodraw', .006)
    for d in (.22, 1.28):
        for a in (1, -1): tube([(x + d, y - .26 * a, 0), (x + d, y + .26 * a, .73)], .014, 'steel', n=8)
    box((x + .42, y + .08, .87), (.34, .26, .22), 'oxygen', .015); box((x + .42, y - .055, .88), (.29, .012, .16), 'gaugeplate', .004); [cyl((x + .32 + i * .068, y - .06, .84), (x + .32 + i * .068, y - .085, .84), .015, 'plastic', 14) for i in range(4)]; box((x + .42, y - .064, .915), (.12, .006, .035), 'gauge', .002); tube([(x + .30, y + .14, .97), (x + .28, y + .14, 1.62)], .004, 'steel', n=6)
    tube([(x + .57, y - .05, .80), (x + .66, y - .18, .77), (x + .74, y - .16, .775)], .005, 'rubber', .04, 6); box((x + .80, y - .14, .785), (.17, .05, .045), 'plastic', .016, (0, 0, 20), 3)
    for a, b, r in ((.98, -.05, 12), (1.12, .08, -20), (.92, .12, 3)): box((x + a, y + b, .757 + .001 * r / 20), (.21, .29, .002), 'paper', .0005, (0, 0, r))
    for a, b in ((1.27, -.18), (1.18, .20)): lathe([(.036, .0), (.038, .09), (.035, .09), (.033, .006), (0, .006)], (x + a, y + b, .756), (0, 0, 1), 'alu', 20)
    # crates and jerry cans by the door, a kit bag
    for a, b, c, r in ((1.95, 1.70, .20, 6), (1.98, 1.66, .56, -8)):
        box((a, b, c), (.72, .42, .34), 'canvas', .008, (0, 0, r))
        for q in (-.30, .30): box((a + q, b, c), (.05, .445, .355), 'woodraw', .004, (0, 0, r))
    for a, b in ((2.12, -1.55), (2.10, -1.80)): box((a, b, .24), (.34, .17, .44), 'oxygen', .03, seg=3); tube([(a - .10, b, .46), (a - .10, b, .51), (a + .08, b, .51), (a + .08, b, .46)], .011, 'oxygen', .03, 8)
    lathe([(0, 0), (.13, .01), (.17, .06), (.18, .4), (.16, .62), (.07, .70), (.05, .74), (.08, .80), (0, .79)], (1.35, -.95, .0), (.12, .05, 1), 'canvas', 22)
    # iron stove with a pipe that goes out through the back
    sx = -2.05; SY = -.55; lathe([(0, .16), (.19, .16), (.21, .19), (.21, .62), (.19, .66), (.05, .70), (0, .70)], (sx, SY, 0), (0, 0, 1), 'steel', 30); [tube([(sx + .15 * math.cos(a), SY + .15 * math.sin(a), .18), (sx + .20 * math.cos(a), SY + .20 * math.sin(a), 0)], .014, 'steel', n=8) for a in (.8, 2.4, 3.9, 5.5)]
    box((sx + .205, SY, .36), (.03, .17, .17), 'steel', .01); [box((sx + .222, SY, .32 + i * .035), (.006, .11, .014), 'amber', .002) for i in range(3)]; tube([(sx, SY, .69), (sx, SY, 1.55), (-3.0, SY, 1.75), (-3.0, SY, 2.75)], .055, 'steel', .12, 16); lathe([(.0, .10), (.10, .03), (.10, .02), (0, .06)], (-3.0, SY, 2.76), (0, 0, 1), 'steel', 20); lathe([(.055, 0), (.13, 0), (.13, .012), (.055, .012)], (-2.68, SY, 1.688), (-1, 0, .2), 'alu', 24, cap=False)
    # lantern under the ridge, over the middle
    z = 2.02; tube([(.3, 0, 2.50), (.3, 0, z + .16)], .003, 'steel', n=5); tube([(.3 + .06 * math.cos(a), .06 * math.sin(a), z + .06 + .10 * math.sin(max(0, math.pi * 1))) for a in np.linspace(0, 6.28, 12)], .003, 'steel', .0001, 5); lathe([(0, .12), (.05, .10), (.062, .06), (.03, .05)], (.3, 0, z), (0, 0, 1), 'steel', 22); lathe([(.030, .05), (.045, .0), (.036, -.07), (.03, -.08)], (.3, 0, z), (0, 0, 1), 'lens', 22, cap=False); lathe([(.03, -.08), (.062, -.085), (.066, -.14), (.05, -.16), (0, -.16)], (.3, 0, z), (0, 0, 1), 'steel', 22)
    for k in range(4): a = k * math.pi / 2; tube([(.3 + .056 * math.cos(a), .056 * math.sin(a), z + .06), (.3 + .060 * math.cos(a), .060 * math.sin(a), z - .09)], .0025, 'steel', n=5)
    # floor: duckboards over tarpaulin
    box((0, 0, .008), (5.1, 4.3, .012), 'rubber', .003)
    for i in range(24): box((-1.45 + i * .165, 0, .045), (.12, .92, .022), 'woodraw', .004, (0, 0, RNG.uniform(-1, 1)), 1)
    for q in (-.36, .36): box((.45, q, .024), (3.9, .06, .024), 'woodraw', .003)


def snow():
    grp('snow')
    for s in (1, -1):
        for t0, t1, a, b, h, sd in ((.02, .93, -2.55, -.15, .15, 1), (.30, .99, .10, 2.5, .13, 2)):
            sh = poly([(a, s * t0 * LY), (b, s * t0 * LY), (b, s * t1 * LY), (a, s * t1 * LY)], .10); drift(rough(sh, .22, 1.5, sd), lambda x, y, s=s: roof(s, x, abs(y) / (LY * 1.05)), h=h, seed=sd + (s > 0) * 4, edge=.34, step=.05, lump=.6, soft=True)
        # slid off and blown up against the walls, round the corners as well
        def bank(x, y):
            d = math.hypot(max(0, abs(x) - LX - .10), max(0, abs(y) - LY - .07)); w = .46 + .09 * math.sin(x * 1.7 + s * 2) + .07 * math.sin(y * 2.1); door = 1 if x < 2.6 else min(1, max(0, (abs(y) - .95) / .75)); return (x, y, max(-.05, w * max(0, 1 - d / .90) ** 1.7 * door - .035))
        drift(poly([(2.74, s * .92), (2.74, s * 2.30), (-2.72, s * 2.30), (-2.72, -s * .02), (-3.70, -s * .02), (-3.65, s * 3.05), (-3.3, s * 3.25), (3.3, s * 3.25), (3.68, s * 3.0), (3.65, s * .92)], .04), bank, h=.045, seed=9 + s, edge=.05, step=.065, lump=.9)
    icicles([((x, roof(s, x, 1)[1] + s * .012, roof(s, x + .11, 1)[2] - .150), (.22, 0, 0), 1, .7) for s in (1, -1) for x in (-2.4, -1.8, -1.35, -.9, -.2, .5, 1.1, 1.5, 2.2)])


if __name__ == '__main__':
    reset(); canvas(); frame(); things(); snow(); grp('trans')
    finish('tent')
