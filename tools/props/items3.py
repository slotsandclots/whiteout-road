"""More things that turn up in what people say and at stops: boots, mittens, firewood, tools, food, candles, a salesman's case. Centimetres, front to -X."""
from items2 import *

stuff('bootleather', (.115, .058, .022), .58, grain=('leather', 4, .4), edge=((.26, .16, .08), .8, .75, 0), scratch=.6, dirt=.9, var=.3); stuff('bootsole', (.018, .017, .016), .85, dirt=.9, grain=('cast', 5, .5)); stuff('bootlace', (.30, .22, .10), .9, grain=('weave', 12, .5), dirt=.5)
stuff('skatewhite', (.52, .51, .47), .45, grain=('leather', 4, .3), edge=((.30, .27, .22), .8, .7, 0), scratch=.8, dirt=.7, var=.15); stuff('sheepwool', (.50, .46, .37), .98, grain=('fur', 5, 1.2), dirt=.4)


def boot(sole='bootsole', skin='bootleather', lining='sheepwool', h=26, heel=2.8):
    """one boot, the toe to -X, standing on z 0"""
    f = lambda c, p: math.copysign(abs(c) ** p, c); n = 44
    S = [(heel, .8, 14.0, 4.7), (heel + 1.6, .7, 14.1, 4.9), (heel + 3.4, .9, 13.4, 4.8), (heel + 5.2, 2.3, 11.4, 4.5), (heel + 7.2, 4.6, 8.8, 4.3), (heel + 9.6, 6.2, 6.8, 4.3), (heel + 12.6, 6.7, 6.2, 4.5), (h * .78, 6.9, 6.2, 5.0), (h - .6, 7.0, 6.5, 5.4), (h, 7.0, 6.5, 5.4), (h + .1, 7.0, 6.0, 4.9), (h - 5, 7.0, 5.7, 4.6)]; V = []
    for z, cx, a, b in S:
        for i in range(n):
            t = T * i / n; x = cx + a * f(cos(t), .8); q = min(1, max(0, (x + 13) / 9)); y = b * f(sin(t), .75) * (.72 + .28 * q) * (1 - .16 * max(0, 1 - abs(x - 5) / 5) * (z < heel + 6)); V.append((x + .16 * noise3((x * .3, y * .3, z * .3), 1, 2), y + .16 * noise3((x * .3, y * .3, z * .3), 1, 5), z + (-.8 * max(0, (x - 7) / 6) if z > h - 2 else 0)))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(S) - 1) for i in range(n)]; k = 9 * n
    add(V, F[:k], skin, fix=False); add(V, F[k:] + [[(len(S) - 1) * n + i for i in range(n)]], lining, fix=False)
    O = [(x, y) for x, y in [((14.4 * f(cos(T * i / 40), .8) + .8), 5.1 * f(sin(T * i / 40), .75) * (.72 + .28 * min(1, max(0, (14.4 * f(cos(T * i / 40), .8) + 13.8) / 9)))) for i in range(40)]]
    P = poly(O, .3); extrude(P, 1.1, sole, .18, axis='z', at=heel - .35)
    if sole == 'bootsole':
        from shapely.geometry import box as B; extrude(P.intersection(B(6.2, -9, 20, 9)).buffer(-.1), heel - .8, sole, .15, axis='z', at=(heel - .8) / 2); extrude(P.intersection(B(-20, -9, 1.5, 9)).buffer(-.1), 1.2, sole, .15, axis='z', at=heel - 1.4)
    top = lambda z: next(((c0 + (c1 - c0) * (z - z0) / (z1 - z0)) - (a0 + (a1 - a0) * (z - z0) / (z1 - z0)) for (z0, c0, a0, _), (z1, c1, a1, _) in zip(S, S[1:]) if z0 <= z <= z1), 0)
    Z = np.linspace(heel + 5.2, h - 1.5, 8); extrude_ = [(top(z) - .10, z) for z in np.linspace(heel + 4.6, h - .4, 16)]
    sweep([Vector((x, 0, z)) for x, z in extrude_], [(-1.9, -.12), (1.9, -.12), (1.9, .12), (-1.9, .12)], skin, up=(0, 1, 0)) if False else None
    for i, z in enumerate(Z):
        x = top(z)
        for s in (1, -1): lathe([(.42, 0), (.42, .12), (.2, .16), (0, .1)], (x + .62, s * 1.9, z + .15), (-.85, s * .35, .4), 'brass', 12, cap=False)
        if i < len(Z) - 1: [tube([(x + .5, s * 1.9, z + .3), (top((z + Z[i + 1]) / 2) - .45, 0, (z + Z[i + 1]) / 2 + .2), (top(Z[i + 1]) + .5, -s * 1.9, Z[i + 1] + .2)], .17, 'bootlace', .3, 6) for s in (1, -1)]
    x = top(Z[-1]); [tube([(x - .2, 0, Z[-1] + .3), (x - 1.0, s * 1.5, Z[-1] + 1.3), (x - 1.0, s * 3.0, Z[-1] + .3), (x - .5, s * 1.4, Z[-1] + .1), (x - .4, 0, Z[-1] + .2)], .16, 'bootlace', .5, 6) for s in (1, -1)]; [tube([(x - .3, s * .2, Z[-1] + .2), (x - 1.0, s * 1.2, Z[-1] - 2.5), (x - .8 - (4 - 2) * .1, s * 1.6, Z[-1] - 5.0)], .16, 'bootlace', .6, 6) for s in (1, -1)]


@prop('SM_Boots', 1024, cam=(28, 24), tag='boots', fit=.86)
def boots():
    """a pair of lined winter boots, left standing"""
    for y, r, x in ((-7, 6, 0), (7.5, -9, -2.5)):
        with made() as L: boot()
        lay(L, (x, y, 0), (0, 0, r))


@prop('SM_Ice_Skates', 1024, cam=(30, 20), tag='skates', fit=.86)
def ice_skates():
    """white figure skates tied together by their laces, one fallen over"""
    for k in range(2):
        with made() as L:
            boot('skatewhite', 'skatewhite', 'felt', 27, 5.2); extrude([(-13.4, 0.25), (-12.2, 0), (12.5, 0), (15.4, .5), (15.4, 1.5), (12.0, 1.9), (10.8, 4.6), (5.0, 4.6), (3.6, 2.2), (-3.8, 2.2), (-5.4, 4.6), (-10.4, 4.6), (-11.8, 2.1), (-13.6, 1.9)], .42, 'bladesteel', .05, .3); [extrude([(-13.6, .3 + i * .45), (-14.5, .45 + i * .45), (-13.6, .75 + i * .45)], .42, 'bladesteel', .04, .05) for i in range(3)]
            for x, w in ((8, 7), (-8, 6)): box((x, 0, 4.7), (w, 6.0, .25), 'bladesteel', .1)
        if k: lay(L, (0, 0, 5.2), (90, 0, 0)); lay(L, (3, 15, 0), (0, 0, 28)); z = min(v.co.z for o in L for v in o.data.vertices); lay(L, (0, 0, -z))
        else: lay(L, (0, -6, 0), (0, 0, -8))
    tube([(-.5, -6, 24), (-4, -1, 14), (-5.5, 4, 2.5), (-2, 9, 1.2), (3, 13, 4), (6, 16, 9)], .17, 'bootlace', 3, 6)


stuff('mittenred', (.30, .022, .020), .97, grain=('knit', 9, 1.4), dirt=.4, var=.15); stuff('mittencuff', (.55, .52, .44), .97, grain=('knit', 9, 1.4), dirt=.5, var=.1)


@prop('SM_Mittens', 512, cam=(30, 42), ground='snow', tag='mittens', fit=.9)
def mittens():
    """a child's red mittens on a string"""
    def one():
        puff((-3.4, 0, 1.25), (11.5, 7.0, 2.5), 'mittenred', .75, .8, .02, 2, n=36); puff((-1.6, 3.7, 1.15), (6.2, 2.7, 2.1), 'mittenred', .85, .85, .02, 4, (0, 0, -38), n=24); puff((4.2, 0, 1.25), (5.2, 6.2, 2.4), 'mittencuff', .35, .7, .015, 6, n=36)
        [tube([(2.2 + i * 1.0, 3.1 * cos(a), 1.25 + 1.22 * sin(a)) for a in np.linspace(0, T, 25)], .13, 'mittencuff', 0, 5) for i in range(5)] if False else None
    with made() as A: one()
    lay(A, (-2, -7, 0), (0, 0, 20))
    with made() as B: one()
    [o.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))) or o.data.flip_normals() for o in B]; lay(B, (1.5, 7, 0), (0, 0, -34))
    tube([(4.4, -4.6, 1.4), (9, -3.5, .4), (12, 1, .3), (8.5, 3.2, .4), (10.5, 6.5, .3), (7.5, 4.6, 1.0), (5.4, 4.4, 1.4)], .22, 'mittencuff', 2, 7)


stuff('cord', (.35, .26, .15), .95, grain=('weave', 9, .6), dirt=.5); stuff('bark', (.085, .055, .035), .95, grain=('wood_x', 2.2, 2.2), dirt=.7, var=.5, spots=((.22, .24, .20), .3)); stuff('split', (.42, .27, .13), .85, grain=('wood_x', 3, 1.2), dirt=.4, var=.3); stuff('logend', (.40, .27, .14), .9, grain=('cast', 3, .5), dirt=.4, var=.3)


def split_log(r, y, z, R, L_, a0, wide, x0=0):
    """a log or a split piece of one, lying along X. wide: how much of the round is left"""
    n = 9; A = [a0 + wide * i / n for i in range(n + 1)]; k = 12; prof = [(R * cos(a), R * sin(a)) for a in A] + ([(0, 0)] if wide < T * .95 else []); m = len(prof); cx = np.mean([p[0] for p in prof]); cz = np.mean([p[1] for p in prof]); V = []; sd = int(r.integers(99))
    for j in range(k + 1):
        x = -L_ / 2 + L_ * j / k
        for i, (a, b) in enumerate(prof): q = .22 * R * .3 * noise3((x * .08, i * 1.3, sd), 1, sd); V.append((x0 + x + .3 * noise3((i, sd, j == 0), 1, 1) * (j in (0, k)), y + a - cx + q, z + b - cz + q))
    F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(k) for i in range(m)]; add(V, [f for f in F if f[0] % m < n], 'bark', smooth=False); add(V, [f for f in F if f[0] % m >= n], 'split', smooth=False); add(V, [list(range(m))[::-1], [k * m + i for i in range(m)]], 'logend', smooth=False, fix=False)


@prop('SM_Firewood', 1024, cam=(38, 24), ground='snow', tag='firewood', fit=.88)
def firewood():
    """a bundle of split logs tied with twine"""
    r = np.random.default_rng(11)
    for y, z, R, a0, w in ((-11, 4.2, 8.5, .3, 2.2), (-2, 4.0, 8.2, 3.6, 2.4), (8, 4.4, 8.8, .5, 2.1), (-8, 10.6, 8.4, 3.4, 2.2), (2.5, 11, 8.0, .4, 2.5), (11.5, 9.8, 7.2, 1.8, 2.0), (-3.5, 17, 8.4, .6, 2.1), (6, 16.8, 7.8, 3.5, 2.3)): split_log(r, y, z, R, r.uniform(36, 41), a0, w)
    from shapely.geometry import MultiPoint
    for x in (-9.5, 9.5):
        H = MultiPoint([(v.co.y, v.co.z) for o in bpy.data.objects if o.data.materials[0].name != 'cord' for v in o.data.vertices if abs(v.co.x - x) < 3]).convex_hull.buffer(.25); P = [(y, max(.3, z)) for y, z in ring(H.exterior, 1.0)]
        for d in (-.35, .35): tube([(x + d + .12 * sin(i), a, b) for i, (a, b) in enumerate(P + P[:1])], .30, 'cord', 0, 6)
        y, z = max(P, key=lambda p: p[1]); [tube([(x, y, z + .2), (x + s * 2.2, y + 1.6, z + 1.6), (x + s * 3.6, y + .4, z + .4)], .26, 'cord', .8, 6) for s in (1, -1)]
    O = list(bpy.data.objects); lay(O, (0, 0, -min(v.co.z for o in O for v in o.data.vertices)))


stuff('breadcrust', (.30, .135, .042), .72, grain=('cast', 3, .8), var=.45, dirt=.2, edge=((.44, .27, .11), .5, .85, 0), radius=.4); stuff('crumb', (.62, .50, .32), .95, grain=('cast', 9, 1.6), dirt=.2, var=.1); stuff('board', (.27, .15, .065), .6, grain=('wood_y', 1.4, .7), scratch=1, dirt=.4, var=.25)


@prop('SM_Bread', 1024, cam=(40, 30), tag='bread', fit=.88)
def bread():
    """half a loaf on its board, two slices cut"""
    extrude(rect(-11, -19, 11, 19, 2.0), 1.8, 'board', .35, axis='z', at=.9)
    def slab(y, w, seed, both=True):
        n = 40; k = max(2, int(w / 1.2)); f = lambda c, p: math.copysign(abs(c) ** p, c); pr = [(6.0 * f(cos(T * i / n), .75) * (1 + .10 * max(0, sin(T * i / n))), max(0, 5.0 + 5.2 * f(sin(T * i / n), .7))) for i in range(n)]; V = [(a * (1 + .025 * noise3((a * .3, b * .3, j * .5), 1, seed)), y + w * j / k, b * (1 + .03 * noise3((a * .2, b * .2, j * .4), 1, seed + 3))) for j in range(k + 1) for a, b in pr]
        o = [add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], 'breadcrust')]; o.append(add(V, [list(range(n)), [k * n + i for i in range(n)]], 'crumb')); return o
    a = slab(0, 13, 1); lay(a, (0, 1.8, 1.8)); puff((0, 14.4, 6.8), (12.2, 7.4, 10.4), 'breadcrust', .8, .7, .012, 3, n=40)
    for y in (4, 8, 12): lathe([(0, -.1), (.5, 0), (.2, .3), (0, .3)], (0, y, 12.0), (0, 0, 1), 'crumb', 8, cap=False) if False else None
    s = slab(0, 1.4, 5); lay(s, (0, 0, 0), (78, 0, 0)); lay(s, (.5, -2.5, 2.9)); z = min(v.co.z for o in s for v in o.data.vertices); lay(s, (0, 0, 1.82 - z)); s = slab(0, 1.3, 8); lay(s, (0, 0, 0), (89, 0, 0)); z = min(v.co.z for o in s for v in o.data.vertices); lay(s, (-1.0, -7.4, 1.82 - z), (0, 0, 9))
    r = np.random.default_rng(3); [lathe([(0, 0), (.2, .1), (.15, .3), (0, .35)], (r.uniform(-8, 8), r.uniform(-16, 0), 1.8), (r.uniform(-.4, .4), r.uniform(-.4, .4), 1), 'crumb', 6, cap=False) for i in range(26)]


@prop('SM_Soup_Bowl', 512, cam=(26, 36), tag='bowl', fit=.9)
def soup_bowl():
    """a bowl of soup going cold, a spoon in it"""
    lathe([(0, .5), (3.3, .4), (3.6, 0), (3.9, .1), (4.0, .7), (5.6, 2.0), (7.0, 4.2), (7.6, 6.2), (7.7, 6.5), (7.5, 6.55), (7.2, 6.1), (6.5, 4.3), (5.2, 2.4), (3.6, 1.3), (0, 1.2)], (0, 0, 0), (0, 0, 1), 'enamelwhite', 72, cap=False); lathe([(7.55, 6.1), (7.75, 6.4), (7.68, 6.62), (7.42, 6.6)], (0, 0, 0), (0, 0, 1), 'hand', 72, cap=False); lathe([(6.95, 5.2), (6.6, 5.12), (0, 5.1)], (0, 0, 0), (0, 0, 1), 'soup', 48, cap=False)
    r = np.random.default_rng(6)
    for i in range(12): a = r.uniform(0, T); q = r.uniform(.5, 5.6); (lathe([(0, .35), (.65, .3), (.75, 0)], (q * cos(a), q * sin(a), 5.05), (r.uniform(-.3, .3), r.uniform(-.3, .3), 1), 'carrot', 14, cap=False) if i % 2 else box((q * cos(a), q * sin(a), 5.1), (1.1, 1.0, .8), 'potato', .2, (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 90))))
    sweep(smooth_path([(2.4, 1.0, 3.6), (4.8, 2.2, 5.0), (8.4, 3.8, 8.0), (13.2, 6.0, 10.4)], 2, 6), [(-.42, -.10), (.42, -.10), (.42, .10), (-.42, .10)], 'penmetal', bevel=.05); puff((1.6, .7, 3.5), (4.6, 3.0, .9), 'penmetal', 1, 1, 0, 0, (0, -14, 24), n=24)


stuff('knifesteel', (.52, .52, .50), .24, 1, scratch=1, grain=('brush_x', 9, .2), dirt=.4, spots=((.14, .07, .03), .15))


@prop('SM_Kitchen_Knife', 512, cam=(34, 44), tag='knife', fit=.9)
def kitchen_knife():
    """a cook's knife, lying"""
    from shapely import affinity
    P = poly([(-21, 1.75), (-19, .6), (-14, -1.0), (-7, -1.9), (0, -2.1), (0, 2.0), (-12, 2.0)], .15)
    for s in (1, -1): q = affinity.scale(P, 1, s, origin=(0, 0)); panel(q, lambda u, v, s=s: (u, s * v, .55 + s * max(.006, .13 * min(1, (s * v + 2.4) / 3.2) ** .8 * min(1, (u + 22) / 8 + .25))), .02, 'knifesteel', .004, .8, back=False)
    box((.3, .2, .55), (1.0, 3.0, .9), 'knifesteel', .2); extrude([(.6, -1.2), (3, -1.0), (7, -.75), (11, -1.05), (12.6, -1.5), (13.0, -.4), (12.4, 1.25), (6, 1.35), (.6, 1.45)], 1.7, 'turnedwood', .55, .5, axis='z', at=.85); box((6.5, .2, .85), (12, 1.6, .22), 'knifesteel', .05) if False else None
    for x in (2.4, 6.4, 10.4): [lathe([(.36, 0), (.33, .05), (0, .06)], (x, .15, .85 + s * .85), (0, 0, s), 'brass', 16, cap=False) for s in (1, -1)]
    O = list(bpy.data.objects); lay(O, (0, 0, -min(v.co.z for o in O for v in o.data.vertices)))


stuff('jackred', (.26, .030, .018), .45, edge=((.30, .29, .27), .9, .4, 1), scratch=.8, dirt=.8, spots=((.12, .042, .014), .5), var=.25)


@prop('SM_Car_Jack', 1024, cam=(34, 22), ground='snow', tag='jack', fit=.88)
def car_jack():
    """a scissor jack, half raised, its crank in place"""
    zb, zt, zm, xm = 2.2, 21.0, 11.6, 15.0; extrude(rect(-9, -5, 9, 5, 1.0), .5, 'jackred', .1, axis='z', at=.25); [extrude([(-5.5, .4), (5.5, .4), (3.4, 3.6), (-3.4, 3.6)], .35, 'jackred', .08, .6, at=y) for y in (-2.6, 2.6)]; [extrude([(-4.0, zt + 1.4), (4.0, zt + 1.4), (3.2, zt - 1.4), (-3.2, zt - 1.4)], .35, 'jackred', .08, .6, at=y) for y in (-2.6, 2.6)]; box((0, 0, zt + 1.5), (8.4, 6.2, .45), 'jackred', .15); [box((x, 0, zt + 2.1), (.6, 5.6, 1.0), 'jackred', .15) for x in (-3.4, 3.4)]
    for s in (1, -1):
        for z in (zb, zt):
            a = Vector((s * 1.7, 0, z)); b = Vector((s * xm, 0, zm)); d = b - a; an = math.degrees(math.atan2(d.z, d.x))
            for y in (-1.9, 1.9): o = box((0, y, 0), (d.length + 2.2, .32, 2.4), 'jackred', .12); move(o, (a + b) / 2, (0, -an, 0))
            o = box((0, 0, (1.05 if z > zm else -1.05) * (1 if s > 0 else 1)), (d.length - 3.5, 3.9, .3), 'jackred', .1); move(o, (a + b) / 2, (0, -an if s > 0 else 180 - an, 0)) if s > 0 else move(o, (a + b) / 2, (0, -(an - 180), 0)); [lathe([(.75, 0), (.7, .3), (0, .34)], (a.x, q * 2.75, a.z), (0, q, 0), 'steelbit', 16, cap=False) for q in (1, -1)]
        cyl((s * xm, -2.7, zm), (s * xm, 2.7, zm), 1.15, 'steelbit', 24, .15)
    n = 260; tube([(-xm - 1 + (2 * xm + 4) * i / n, .82 * cos(i * .9), zm + .82 * sin(i * .9)) for i in range(n + 1)], .13, 'greasy', 0, 5); cyl((-xm - 2, 0, zm), (xm + 4, 0, zm), .78, 'greasy', 20, .1); lathe([(.4, 0), (1.3, .1), (1.3, .5), (.4, .6)], (xm + 4, 0, zm), (1, 0, 0), 'steelbit', 20)
    tube([(xm + 3.4, 0, zm), (xm + 17, 0, zm), (xm + 17, -9.5, zm - 5.5), (xm + 30, -9.5, zm - 5.5)], .6, 'steelbit', 1.2, 12); O = list(bpy.data.objects); lay(O, (-6, 0, 0))


@prop('SM_Padlock_Chain', 1024, cam=(30, 40), tag='padlock', fit=.9)
def padlock_chain():
    """a chain in a heap, its padlock still shut"""
    def link(c, d, k):
        d = d.normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); w = u if k % 2 else (u * .4 + Vector((0, 0, .9))).normalized(); tube([c + d * 1.75 * math.copysign(abs(cos(t)) ** .75, cos(t)) + w * 1.0 * sin(t) for t in np.linspace(0, T, 19)], .33, 'cuffsteel', 0, 7)
    P = [Vector(((11 - i * .055) * cos(i * .21) * (1 + .15 * sin(i * .37)), (13 - i * .06) * sin(i * .21) * (1 + .12 * cos(i * .29)), .9 + .018 * i + .5 * sin(i * .5) ** 2)) for i in range(110)] + [Vector((-13 - i * .2, -6 + i * 2.2, .9)) for i in range(5)]
    q = smooth_path(P, 1); S = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(q, q[1:])])]); X = np.array([tuple(p) for p in q]); at = lambda s: Vector([np.interp(s, S, X[:, i]) for i in range(3)]); n = int(S[-1] / 2.62)
    for i in range(n): a, b = at(S[-1] * i / n), at(S[-1] * (i + 1) / n); link((a + b) / 2, b - a, i)
    with made() as L:
        extrude(rect(-2.6, -4.6, 2.6, .6, .7), 2.2, 'brass', .35, axis='y'); tube([(-1.65, 0, 0), (-1.65, 0, 3.0), (-1.2, 0, 4.4), (0, 0, 5.0), (1.2, 0, 4.4), (1.65, 0, 3.0), (1.65, 0, 0)], .48, 'steelbit', 1.0, 12); lathe([(0, .1), (.55, .1), (.62, 0)], (0, 0, -4.6), (0, 0, -1), 'steelbit', 20, cap=False); box((0, 0, -4.72), (.16, .7, .05), 'blackhole', .01); [box((0, 0, z), (5.25, 2.25, .08), 'steelbit', .01) for z in (-1.2, -2.2, -3.2)]
    lay(L, (0, 0, 0), (90, 0, 0)); lay(L, (-18, 4, 1.15), (0, 0, 62))


@prop('SM_Bucket', 1024, cam=(40, 24), ground='snow', tag='bucket', fit=.88)
def bucket():
    """a zinc bucket, a skin of ice on the water"""
    lathe([(0, 1.0), (10.2, 1.0), (10.4, 0), (10.9, 0), (11.0, 1.2), (11.9, 8), (12.0, 8.4), (12.3, 8.7), (12.15, 9.1), (13.6, 19), (13.9, 19.5), (13.8, 20), (14.8, 27), (15.2, 27.2), (15.35, 27.7), (15.1, 28.1), (14.7, 28.0), (14.5, 27.2), (11.6, 8), (10.7, 1.6), (0, 1.5)], (0, 0, 0), (0, 0, 1), 'zinc', 96, cap=False); lathe([(14.0, 24.1), (13.4, 24.0), (0, 24.05)], (0, 0, 0), (0, 0, 1), 'water', 56, cap=False)
    for s in (1, -1): extrude(poly([(-2.0, 22.8), (2.0, 22.8), (1.7, 26.4), (0, 27.4), (-1.7, 26.4)], .6), .3, 'zinc', .08, axis='y', at=s * 14.75); [lathe([(.35, 0), (.25, .2), (0, .25)], (x, s * 14.9, 23.6), (0, s, 0), 'zinc', 10, cap=False) for x in (-1.2, 1.2)]; tube([(0, s * 15.0 + .9 * sin(a) * 0, 25.6)] * 2 + [(0, s * 15.3, 25.6)], .3, 'zinc', 0, 6) if False else None
    a = rad(74); P = [(16.2 * cos(t) * 0 + 15.6 * sin(t) * cos(a), 15.4 * cos(t), 25.6 + 15.6 * sin(t) * sin(a) * .95) for t in np.linspace(0, math.pi, 41)]; tube(P, .30, 'zinc', 0, 8); m = P[20]; cyl((m[0], -4.6, m[2]), (m[0], 4.6, m[2]), 1.15, 'turnedwood', 24, .25)


stuff('barblue', (.020, .075, .16), .42, edge=((.28, .27, .25), 1.0, .4, 1), scratch=.9, dirt=.7, spots=((.12, .042, .014), .35), var=.2)


@prop('SM_Crowbar', 1024, cam=(66, 40), ground='snow', tag='crowbar', fit=.88)
def crowbar():
    """a crowbar, 60 cm, worn at both ends"""
    n = 8; P = [(-24, -7.0), (-27, -6.6), (-29.4, -4.2), (-29.6, -1.2), (-27.2, .6), (-23, .4), (20, 0), (25, .7), (29, 2.2)]; Q = smooth_path([Vector((x, y, 1.0)) for x, y in P], 2.5, 6); L_ = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(Q, Q[1:])])]); V = []; X = []
    for i, p in enumerate(Q):
        t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); s = t.cross(Vector((0, 0, 1))); e = min(L_[i], L_[-1] - L_[i]); f = min(1, .22 + e / 7.5); w = 1 + .55 * max(0, 1 - e / 7)
        for k in range(n): a = T * (k + .5) / n; V.append(p + s * cos(a) * .95 * f + Vector((0, 0, 1)) * sin(a) * .95 * w)
    m = len(Q); F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)]; add(V, [f for f in F if 5 < L_[f[0] // n] < L_[-1] - 6], 'barblue'); add(V, [f for f in F if not 5 < L_[f[0] // n] < L_[-1] - 6] + [list(range(n))[::-1], [(m - 1) * n + k for k in range(n)]], 'steelbit'); O = list(bpy.data.objects); lay(O, (0, 0, -min(v.co.z for o in O for v in o.data.vertices)))


@prop('SM_Candles', 1024, cam=(28, 22), tag='candles', fit=.88)
def candles():
    """five candle ends burning on an old plate"""
    lathe([(0, .5), (6.5, .4), (7, 0), (7.4, .1), (8.2, .8), (12.2, 1.6), (12.6, 1.9), (12.4, 2.1), (8.0, 1.3), (0, 1.0)], (0, 0, 0), (0, 0, 1), 'enamelwhite', 80, cap=False); r = np.random.default_rng(4)
    for i, (x, y, R, h) in enumerate(((-3.6, -3.4, 1.5, 9.5), (.6, -.4, 2.1, 6.0), (4.2, -4.2, 1.1, 12.5), (-2.6, 4.2, 1.2, 4.0), (4.0, 4.0, 1.6, 8.0))):
        n = 40; k = 22; V = []
        for j in range(k + 1):
            t = j / k
            for q in range(n): a = T * q / n; drip = .20 * max(0, noise3((3 * cos(a), 3 * sin(a), i * 7), 1, i)) * (1.2 - .3 * t) * 2; V.append((x + (R + drip + .9 * max(0, 1 - t * h / .8) ** 2) * cos(a), y + (R + drip + .9 * max(0, 1 - t * h / .8) ** 2) * sin(a), 1.0 + h * t + .25 * noise3((cos(a) * 2, sin(a) * 2, i), 1, 9) * t))
        add(V, [(j * n + q, j * n + (q + 1) % n, (j + 1) * n + (q + 1) % n, (j + 1) * n + q) for j in range(k) for q in range(n)], 'wax'); lathe([(R + .1, h + .9), (R * .8, h + .75), (R * .4, h + .5), (0, h + .45)], (x, y, 0), (0, 0, 1), 'waxwet', 32, cap=False); tube([(x, y, h + 1.2), (x + .1, y, h + 1.9), (x + .3, y + .1, h + 2.3)], .09, 'wick', .1, 6); lathe([(0, 0), (.26, .25), (.36, .7), (.26, 1.4), (.10, 2.2), (0, 2.7)], (x + .2, y, h + 2.0), (0, 0, 1), 'flame', 14, cap=False)
    [lathe([(0, 0), (.28, .1), (.18, 1.6), (0, 1.7)], (9.6 * cos(a), 9.6 * sin(a), 1.75), (cos(a) * 1.0 + .5 * sin(a), sin(a) - .5 * cos(a), .14), 'matchstick', 6, cap=False) for a in (2.0, 2.3, 5.2)]


stuff('brushwood', (.36, .20, .085), .5, grain=('wood_y', 2, .5), dirt=.3, var=.2); stuff('bristle', (.10, .075, .05), .95, grain=('brush_z', 9, 2.0), dirt=.3); stuff('bristlepale', (.44, .36, .24), .95, grain=('brush_z', 9, 2.0), dirt=.3); stuff('velvet', (.16, .018, .022), .97, grain=('fur', 8, .7), dirt=.3)


@prop('SM_Sample_Case', 1024, cam=(42, 34), tag='samplecase', fit=.86)
def sample_case():
    """a salesman's case, open: brushes in rows on red velvet, every one unused"""
    W, D, H = 46, 31, 9; box((0, 0, .3), (D, W, .6), 'caseleather', .25)
    for s in (1, -1): box((0, s * (W / 2 - .35), H / 2), (D, .7, H), 'caseleather', .25); box((s * (D / 2 - .35), 0, H / 2), (.7, W, H), 'caseleather', .25)
    box((0, 0, 3.4), (D - 1.4, W - 1.4, .5), 'velvet', .1)
    with made() as L:
        box((-D / 2, 0, .3), (D, W, .6), 'caseleather', .25); [box((-D / 2, s * (W / 2 - .35), 2.0), (D, .7, 4.0), 'caseleather', .25) for s in (1, -1)]; [box((x, 0, 2.0), (.7, W, 4.0), 'caseleather', .25) for x in (-.35, -D + .35)]; box((-D / 2, 0, .75), (D - 1.4, W - 1.4, .3), 'velvet', .1)
        for i in range(6): y = -17.5 + i * 7; extrude(rect(-24, y - .9, -7, y + .9, .8), .9, 'brushwood', .3, axis='z', at=1.6); box((-22.5 + 2.2, y, 2.8), (6.4, 1.9, 1.7), 'bristle' if i % 2 else 'bristlepale', .2)
        for x in (-10.5, -20.5): box((x, 0, 2.2), (1.4, W - 1.6, .16), 'strapleather', .05)
    M = Matrix.Translation((D / 2, 0, H + .1)) @ Matrix.Rotation(rad(112), 4, 'Y')
    lay(L, (0, 0, -.3), (180, 0, 0)); [o.data.transform(M) for o in L]        # the inside looks at whoever opened it
    for i in range(4): y = -16.5 + i * 11; extrude(poly([(-10, y - 2.6), (6, y - 2.6), (10, y - 1.2), (10, y + 1.2), (6, y + 2.6), (-10, y + 2.6)], 1.0), 1.6, 'brushwood', .5, axis='z', at=6.6); box((-2, y, 4.8), (15, 4.4, 2.4), 'bristle' if i % 2 else 'bristlepale', .3)
    for y in (-13, 13): box((-D / 2 - .2, y, H - 1.6), (.5, 3.0, 2.6), 'brass', .15); box((D / 2 + .1, y, H), (1.0, 3.4, 1.4), 'brass', .15)
    tube([(-D / 2 - .1, -5.5, H - 3.4), (-D / 2 - 2.8, -5.0, H - 3.8), (-D / 2 - 2.8, 5.0, H - 3.8), (-D / 2 - .1, 5.5, H - 3.4)], .75, 'casetrim', 1.2, 12); [lathe([(1.0, 0), (.9, .3), (0, .35)], (-D / 2, y, H - 3.4), (-1, 0, 0), 'brass', 16, cap=False) for y in (-5.5, 5.5)]
    for x in (-D / 2 + 1.2, D / 2 - 1.2):
        for y in (-W / 2 + 1.2, W / 2 - 1.2): box((x + math.copysign(.35, x) - 0, y + math.copysign(.35, y), 1.3), (2.6, 2.6, 2.8), 'casetrim', .4)


stuff('gauze', (.60, .59, .54), .97, grain=('weave', 14, .9), dirt=.35, var=.06); stuff('plaster', (.50, .33, .21), .85, grain=('weave', 16, .4), dirt=.3)


@prop('SM_Bandages', 512, cam=(24, 32), tag='bandages', fit=.9)
def bandages():
    """rolls of gauze, one half used, and a reel of sticking plaster"""
    def roll(R, w, m='gauze', tail=0):
        n = 220; q = .13; P = [((.6 + (R - .6) * i / n) * cos(i * T * (R - .6) / q / 8 / n), (.6 + (R - .6) * i / n) * sin(i * T * (R - .6) / q / 8 / n)) for i in range(n + 1)]; V = [(x, s * w / 2, z) for x, z in P for s in (1, -1)]; add(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m, fix=False).modifiers.new('s', 'SOLIDIFY').thickness = .16
        lathe([(.7, w / 2 - .06), (R - .1, w / 2 - .06)], (0, 0, 0), (0, 1, 0), m, 40, cap=False); lathe([(.7, w / 2 - .06), (R - .1, w / 2 - .06)], (0, 0, 0), (0, -1, 0), m, 40, cap=False); lathe([(R, -w / 2), (R, w / 2)], (0, 0, 0), (0, 1, 0), m, 48, cap=False)
    with made() as A: roll(2.9, 7.0)
    lay(A, (0, 0, 2.95)); lay(A, (-1, -5.5, 0), (0, 0, 14)); V = []; n = 24          # the loose end runs out over the table
    for i in range(n + 1): t = i / n; V += [(-1.0 - 11 * t, s * 3.5, .12 + .5 * math.exp(-t * 14) + .35 * max(0, sin(t * 9)) * (1 - t)) for s in (1, -1)]
    o = add(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], 'gauze', fix=False); o.modifiers.new('s', 'SOLIDIFY').thickness = .12; move(o, (-1, -5.5, 0), (0, 0, 14))
    with made() as B: roll(2.6, 7.0)
    lay(B, (0, 0, 0), (90, 0, 0)); lay(B, (3.0, 4.2, 3.5))
    with made() as C: lathe([(1.3, -1.25), (2.1, -1.25), (2.1, 1.25), (1.3, 1.25), (1.3, -1.25)], (0, 0, 0), (0, 1, 0), 'plaster', 48, cap=False); lathe([(1.2, -1.35), (1.32, -1.35), (1.32, 1.35), (1.2, 1.35), (1.2, -1.35)], (0, 0, 0), (0, 1, 0), 'reelwhite', 40, cap=False)
    lay(C, (0, 0, 0), (90, 0, 0)); lay(C, (-4.5, 5.4, 1.36))


stuff('collarred', (.22, .024, .018), .6, grain=('leather', 5, .3), edge=((.34, .16, .09), .9, .7, 0), dirt=.8, scratch=.5)


@prop('SM_Dog_Collar', 1024, cam=(26, 38), ground='snow', tag='collar', fit=.9)
def dog_collar():
    """a dog's collar with its tag, the leash still clipped on"""
    R = 6.2; P = [((R + .2 * sin(3 * a)) * cos(a), (R * .86) * sin(a), 1.2) for a in np.linspace(.12, T - .12, 48)]; sweep(P, [(-.16, -1.15), (.16, -1.15), (.16, 1.15), (-.16, 1.15)], 'collarred', bevel=.05); extrude([(-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)], .28, 'brass', .1, .4, axis='x', at=R + .35, holes=[poly([(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)], .3)]) if False else [tube([(R + .5, 1.6 * cos(a), 1.2 + 1.6 * sin(a)) for a in np.linspace(rad(45), T + rad(45), 5)], .17, 'brass', .3, 8), cyl((R + .6, 0, 1.2), (R + .2, 2.0, 1.2), .12, 'brass', 8, .03), box((R - .1, -1.9, 1.2), (.5, .5, 2.7), 'collarred', .1)]
    for i in range(5): lathe([(.17, 0), (.17, .05), (0, .02)], (R * cos(.45 + i * .16) + .16, R * .86 * sin(.45 + i * .16), 1.2), (cos(.45 + i * .16), sin(.45 + i * .16), 0), 'blackhole', 10, cap=False)
    x = -R - .3; tube([(x + .75 * cos(a) - .4, .75 * sin(a), 1.0) for a in np.linspace(0, T, 21)], .14, 'penmetal', 0, 7); extrude([(x - 3.5, -.9), (x - 1.0, -.9), (x - 1.0, .9), (x - 3.5, .9)], .14, 'brass', .04, .85, axis='z', at=.45); text('BISCUIT', .42, 'blackhole', lambda u, v: (x - 2.25 - v, -u, .525))
    a0 = Vector((x - .9, .5, 1.1)); tube([a0, a0 + Vector((-.9, 1.4, .1)), a0 + Vector((-1.6, 2.8, .1))], .22, 'penmetal', .4, 8); c = a0 + Vector((-1.6, 2.8, .1)); q = [c, c + Vector((-1.6, 3.4, 0))] + [Vector((-9 + (10.5 - k * .32) * cos(2.9 - k * .5) + 6, 13 + (7.5 - k * .22) * sin(2.9 - k * .5), .75 + .085 * k)) for k in range(24)]; sweep(smooth_path(q, 1.5, 5), [(-.75, -.13), (.75, -.13), (.75, .13), (-.75, .13)], 'collarred')


@prop('SM_Chocolate', 512, cam=(26, 40), tag='chocolate', fit=.9)
def chocolate():
    """a bar of chocolate, opened, two rows gone"""
    im, p = paint('chocwrap', 1024, 480, (128, 22, 26)); p.rectangle((0, 0, 1024, 46), fill=(214, 176, 92)); p.rectangle((0, 434, 1024, 480), fill=(214, 176, 92)); middle(p, (512, 200), "FERRYMAN'S", font('rye', 130), (240, 222, 178)); middle(p, (512, 330), 'dark milk chocolate', font('caveat', 84), (240, 222, 178)); done('chocwrap', im)
    box((3.6, 0, .55), (9.8, 7.4, .9), 'chocwrap_', .15); sheet(lambda s, t: (-1.3 + 9.8 * (1 - t), 3.7 - 7.4 * (1 - s), 1.012), 'chocwrap', 1, 1) if False else skin([(-1.25, 3.65, 1.012), (-1.25, -3.65, 1.012), (8.45, -3.65, 1.012), (8.45, 3.65, 1.012)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], 'chocwrap')
    for i in range(2):
        for j in range(4): x = -2.6 - i * 2.0 - .2; y = -2.7 + j * 1.8; box((x, y, .62), (1.9, 1.72, .75), 'choc', .22, taper=None) if not (i == 1 and j > 1) else None
    box((-2.8 if False else -2.6, 0, .32), (2.4, 7.0, .3), 'choc', .06); V = []; n = 40; k = 6; r = np.random.default_rng(2)
    for i in range(n + 1):
        for j in range(k + 1): y = -3.9 + 7.8 * i / n; q = j / k; V.append((-1.4 - 2.6 * q + .35 * noise3((y, q * 3, 1), 1, 3), y, .15 + .10 * noise3((y * 1.6, q * 4, 5), 1, 4) + (.5 * max(0, abs(y) - 3.4))))
    add(V, [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(n) for j in range(k)], 'foil', smooth=False, fix=False).modifiers.new('s', 'SOLIDIFY').thickness = .02


stuff('chocwrap', (.3, .1, .1), .45, image='chocwrap', dirt=.3, scratch=.4); stuff('chocwrap_', (.215, .010, .012), .45, dirt=.3, scratch=.3); stuff('choc', (.052, .022, .009), .38, dirt=.1, var=.15); stuff('foil', (.70, .69, .66), .22, 1, scratch=.8, dirt=.1)
