"""The other strange finds: flare gun, heater, jar of seawater, handcuffs, climbing rope, snow globe, photo album, weathervane, lost wallets, dock plank, the dry coat."""
from finds import *

stuff('flareorange', (.62, .115, .010), .42, edge=((.70, .34, .16), .5, .6, 0), dirt=.6, scratch=.6, grain=('cast', 14, .10), var=.12); stuff('flareblack', (.018, .018, .019), .48, edge=((.11, .11, .11), .5, .5, 0), dirt=.6, scratch=.5, grain=('cast', 14, .10)); stuff('shellred', (.34, .016, .012), .45, dirt=.5, grain=('brush_x', 6, .2)); stuff('flareprint', (.70, .66, .55), .6, scratch=.4)


@prop('SM_Flare_Gun', 1024, cam=(66, 24), tag='flare', fit=.86)
def flare_gun():
    """a plastic flare pistol with a thick short barrel, and its two shells. The muzzle looks to -X"""
    with made() as G:
        body = poly([(-9.5, 8.4), (3.8, 8.4), (6.2, 9.6), (8.2, 9.2), (8.4, 7.4), (6.4, 5.8), (8.8, -3.2), (8.6, -5.0), (4.6, -5.8), (3.6, -4.6), (1.6, 3.0), (.2, 4.4), (-9.5, 4.6)], .5); extrude(body, 2.9, 'flareorange', .45)
        cyl((-14.6, 0, 7.0), (1.0, 0, 7.0), 2.05, 'flareorange', 40, .25); lathe([(1.45, 0), (2.25, 0), (2.3, .25), (2.3, 1.7), (2.1, 1.9)], (-14.9, 0, 7.0), (1, 0, 0), 'flareorange', 40, cap=False); lathe([(1.5, .01), (1.45, 6), (0, 6.1)], (-14.9, 0, 7.0), (1, 0, 0), 'blackhole', 32, cap=False)
        for i in range(5): lathe([(2.05, 0), (2.18, .1), (2.18, .5), (2.05, .6)], (-10.8 + i * 1.3, 0, 7.0), (1, 0, 0), 'flareorange', 40, cap=False)
        g = poly([(-3.2, 4.8), (1.4, 4.8), (1.0, 1.0), (-.6, .2), (-2.4, .8), (-3.4, 2.4)], .8, [poly([(-2.6, 4.4), (.7, 4.4), (.4, 1.5), (-.6, .95), (-2.0, 1.4), (-2.7, 2.6)], .6)]); extrude(g, 1.3, 'flareorange', .2); extrude([(-.7, 4.9), (.3, 4.9), (.5, 3.2), (.1, 2.0), (-.5, 1.9), (-.2, 3.0)], .8, 'flareblack', .15, .2)
        extrude([(6.0, 9.4), (7.6, 10.9), (8.6, 10.8), (8.3, 9.0)], 1.0, 'flareblack', .15, .2); box((-13.8, 0, 9.4), (1.0, .5, .7), 'flareblack', .12)
        for s in (1, -1):
            for i in range(9): box((5.6 + .30 * i * .3, s * 1.45, 2.6 - i * .85), (3.0, .22, .36), 'flareblack', .1, (0, 14, 0))
            for x, z in ((-8.5, 5.3), (2.6, 7.4), (6.5, -3.9)): lathe([(0, .02), (.28, .02), (.42, .10), (.48, 0)], (x, s * 1.45, z), (0, s, 0), 'steelbit', 16, cap=False)
            text('SIGNAL 12 GA', .85, 'flareprint', lambda a, c, s=s: (-2.0 + s * a, -s * (math.sqrt(2.05 ** 2 - c * c) + .015), 7.0 + c))
    lay(G, rot=(90, 0, 0)); lay(G, (0, 0, 1.0), (4, 0, 0)); z = min(v.co.z for o in G for v in o.data.vertices); lay(G, (0, 0, -z))
    for (x, y), yaw in (((-7, -7.5), 24), ((-1.5, -9.5), 70)):
        with made() as S: lathe([(0, 0), (1.05, 0), (1.12, .08), (1.12, .28), (1.0, .32), (1.0, 1.6)], (0, 0, 0), (1, 0, 0), 'penmetal', 36, cap=False); lathe([(1.0, 1.6), (.99, 1.7), (.99, 6.6), (.85, 6.85), (0, 6.75)], (0, 0, 0), (1, 0, 0), 'shellred', 36, cap=False); lathe([(.32, -.01), (.30, .03), (0, .03)], (0, 0, 0), (1, 0, 0), 'steelbit', 16, cap=False)
        lay(S, (x, y, 1.1), (0, 0, yaw))


stuff('heatenamel', (.045, .062, .050), .42, .1, edge=((.27, .26, .24), .7, .4, .9), spots=((.11, .036, .013), .45), dirt=.7, scratch=.6, var=.2, radius=.13); stuff('heatsteel', (.34, .32, .29), .38, 1, spots=((.13, .05, .02), .45), dirt=.7, scratch=.5, var=.3); stuff('burntsteel', (.16, .10, .07), .5, 1, spots=((.04, .03, .035), .5), dirt=.7, var=.35); stuff('gaugeface', (.55, .53, .46), .5, dirt=.5)


@prop('SM_Kerosene_Heater', 2048, cam=(24, 20), tag='heater', fit=.86)
def heater():
    """a small round kerosene camp heater, lit"""
    lathe([(0, .4), (14.6, .4), (15.4, .8), (15.6, 1.4), (15.2, 1.9), (13.4, 2.2), (12.6, 3.0), (12.6, 8.4), (12.0, 9.6), (10.4, 10.2), (8.2, 10.5), (8.0, 12.4), (0, 12.4)], (0, 0, 0), (0, 0, 1), 'heatenamel', 96, cap=False)
    V = lathe([(7.4, 12.3), (7.4, 14.2), (6.9, 14.5), (6.9, 25.4), (7.4, 25.6), (7.4, 26.4)], (0, 0, 0), (0, 0, 1), 'burntsteel', 72, cap=False)
    lathe([(5.0, 14.4), (5.6, 15), (5.6, 24.6), (5.0, 25)], (0, 0, 0), (0, 0, 1), 'glow', 48, cap=False)          # the hot sleeve seen between the bars
    for o in (V,):
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if 14.6 < f.calc_center_median().z < 25.3], context='FACES'); bm.to_mesh(o.data); bm.free()
    for i in range(40): a = i * T / 40; cyl((6.9 * cos(a), 6.9 * sin(a), 14.4), (6.9 * cos(a), 6.9 * sin(a), 25.5), .16, 'burntsteel', 6, .02)
    for z in (16.3, 18.1, 19.9, 21.7, 23.5): lathe([(6.8, -.13), (7.08, -.13), (7.08, .13), (6.8, .13), (6.8, -.13)], (0, 0, z), (0, 0, 1), 'burntsteel', 64, cap=False)
    lathe([(0, 27.6), (4, 27.5), (8.6, 26.6), (11.4, 26.0), (11.9, 26.1), (11.9, 26.6), (8.8, 27.3), (4, 28.2), (0, 28.3)], (0, 0, 0), (0, 0, 1), 'heatsteel', 72, cap=False)
    R = 14.4
    for z in (12.6, 17.2, 21.8, 26.4, 29.6): tube([(R * cos(a), R * sin(a), z) for a in np.linspace(0, T, 73)], .22, 'heatsteel', 0, 7)
    for i in range(16):
        a = (i + .5) * T / 16; c, s = cos(a), sin(a); top = [(R * c, R * s, 29.4), (R * c * .93, R * s * .93, 31.0), (5.0 * c, 5.0 * s, 31.2)]; tube([(12.6 * c, 12.6 * s, 9.0), (R * c, R * s, 10.8)] + top, .20, 'heatsteel', 1.2, 7)
    tube([(5.0 * cos(a), 5.0 * sin(a), 31.2) for a in np.linspace(0, T, 41)], .22, 'heatsteel', 0, 7)
    tube([(0, 14.8, 24), (0, 16.4, 28), (0, 15.4, 37), (0, 6, 41.5), (0, -6, 41.5), (0, -15.4, 37), (0, -16.4, 28), (0, -14.8, 24)], .32, 'heatsteel', 7, 9); cyl((0, -5.6, 41.45), (0, 5.6, 41.45), 1.15, 'turnedwood', 24, .3)
    # wick knob, fuel gauge and cap
    lathe([(1.2, 0), (1.2, .6), (2.0, .8), (2.0, 2.4), (1.7, 2.7), (0, 2.7)], (-12.4, 0, 6.0), (-1, 0, 0), 'flareblack', 28, cap=False); box((-15.2, 0, 6.6), (.12, .3, 1.0), 'flareprint', .03)
    a = rad(46); c = Vector((-11.2 * cos(a), 11.2 * sin(a), 9.9)); lathe([(2.3, 0), (2.3, 1.3), (2.0, 1.6), (0, 1.7)], c, (0, 0, 1), 'heatsteel', 36, cap=False)
    a = rad(-44); d = Vector((-cos(a), sin(a), 0)); c = d * 12.5 + Vector((0, 0, 5.8)); lathe([(1.7, 0), (1.7, .5), (1.4, .55), (1.4, .25), (0, .25)], c, d, 'heatsteel', 32, cap=False); lathe([(0, .30), (1.38, .30)], c, d, 'gaugeface', 32, cap=False); tube([c + d * .36, c + d * .36 + Vector((0, 0, .5)) + d.cross(Vector((0, 0, 1))) * -1.0], .06, 'waxred', 0, 5)
    text('NIGHTINGALE', .85, 'flareprint', lambda u, v: (-12.66 * cos(u / 12.6), -12.66 * sin(u / 12.6), 8.3 + v))


stuff('zinc', (.40, .39, .36), .42, 1, spots=((.16, .10, .05), .65), dirt=.7, scratch=.4, var=.3); stuff('silt', (.10, .085, .060), .95, var=.4, grain=('cast', 5, 1.2)); stuff('shellwhite', (.55, .50, .42), .5, dirt=.6, grain=('brush_x', 4, .3)); stuff('weed', (.030, .060, .018), .45, var=.4)


@prop('SM_Seawater_Jar', 1024, cam=(20, 14), tag='jar', fit=.9)
def jar():
    """seawater in a preserving jar, with what was in it when it was filled"""
    P = [(0, .55), (2.5, .5), (3.7, .15), (4.4, 0), (4.85, .35), (5.0, 1.2), (5.0, 11.8), (4.75, 13.2), (4.1, 14.2), (3.75, 14.7), (3.75, 16.5)]; lathe(P, (0, 0, 0), (0, 0, 1), 'glass', 72, cap=False)
    I = [(max(0, r - .32), z + .30) for r, z in P if z < 13.9]; lathe(I + [(I[-1][0] * .98, 14.0), (0, 14.0)], (0, 0, 0), (0, 0, 1), 'seawater', 56, cap=False)
    lathe([(3.9, 14.5), (4.12, 14.55), (4.12, 14.9), (4.0, 15.0), (4.0, 15.4), (4.12, 15.5), (4.12, 16.7), (3.9, 16.95), (3.5, 16.95), (3.3, 16.8), (0, 16.8)], (0, 0, 0), (0, 0, 1), 'zinc', 72, cap=False)
    for i in range(60): a = i * T / 60; box((4.13 * cos(a), 4.13 * sin(a), 16.1), (.12, .14, 1.1), 'zinc', .04, (0, 0, math.degrees(a)), 1)
    V = []; n = 40; m = 12
    for j in range(m + 1):
        for i in range(n): a = i * T / n; r = 4.45 * j / m; x, y = r * cos(a), r * sin(a); V.append((x, y, 1.55 + .45 * noise3((x * .4, y * .4, 0), 1) + .10 * x * .4 - (0 if j < m else .2)))
    add(V + [(4.4 * cos(i * T / n), 4.4 * sin(i * T / n), .75) for i in range(n)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m + 1) for i in range(n)], 'silt')
    # a whelk shell and a strand of weed
    V = []; F = []; k = 110; q = 12
    for i in range(k + 1):
        t = i / k; a = t * T * 4.2; g = math.exp(-2.6 * t); c = Vector((1.05 * g * cos(a), 1.05 * g * sin(a), 3.4 * (1 - g))); rr = .92 * g; u = Vector((cos(a), sin(a), 0)); V += [c + u * rr * cos(b) + Vector((0, 0, 1)) * rr * 1.25 * sin(b) for b in np.arange(q) * T / q]
    F = [(i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j) for i in range(k) for j in range(q)]; lay(add(V, F, 'shellwhite'), (-1.6, .8, 2.35), (62, 24, 40)); r = np.random.default_rng(4)
    for s in range(4):
        P = [(1.6 + .3 * s, -1.2 + s * .7, 1.6)]; 
        for i in range(9): P.append((np.clip(P[-1][0] + r.normal() * .55, -3, 3.2), np.clip(P[-1][1] + r.normal() * .55, -3, 3), P[-1][2] + r.uniform(.6, 1.2)))
        sweep(smooth_path(P, .6, 4), [(-.32, 0), (0, .05), (.32, 0), (0, -.05)], 'weed', up=(1, .2, .1))


stuff('cuffsteel', (.42, .42, .43), .24, 1, edge=((.62, .62, .62), .5, .18, 1), spots=((.12, .05, .02), .25), dirt=.7, scratch=.9, smudge=.5, var=.25)


@prop('SM_Handcuffs', 1024, cam=(36, 50), tag='cuffs', fit=.88)
def cuffs():
    """one shut, one open"""
    def one(open_):
        with made() as L:
            for z in (.42, 1.02): extrude(Point(0, 0).buffer(3.55, quad_segs=24).difference(Point(0, 0).buffer(2.95, quad_segs=24)).intersection(sbox(-9, -9, 9, .6)).union(poly([(2.5, -1.4), (5.6, -1.2), (6.0, -.5), (6.0, 1.7), (5.2, 2.6), (3.1, 2.5), (2.6, .8)], .4).difference(Point(0, 0).buffer(2.95, quad_segs=24))), .28, 'cuffsteel', .07, axis='z', at=z)
            P = [(3.42 * cos(a), 3.42 * sin(a)) for a in np.linspace(rad(-6), rad(186), 50)]; N_ = []
            for i, a in enumerate(np.linspace(rad(186), rad(-6), 100)): q = 2.86 if (i % 2 or i > 58) else 2.98; N_.append((q * cos(a), q * sin(a)))
            with made() as J: extrude(Polygon(P + N_).buffer(0), .30, 'cuffsteel', .05, axis='z', at=.72)
            if open_: turn(J, (-3.2, 0, 0), (0, 0, 118))
            for x, y in ((-3.2, 0), (3.6, 1.7), (5.3, -.4)): lathe([(0, .10), (.22, .09), (.32, 0)], (x, y, 1.16), (0, 0, 1), 'cuffsteel', 18, cap=False)
            lathe([(.16, .012), (.34, .012), (.36, 0)], (4.5, 1.0, 1.16), (0, 0, 1), 'cuffsteel', 20, cap=False); lathe([(0, .014), (.17, .014)], (4.5, 1.0, 1.16), (0, 0, 1), 'blackhole', 16, cap=False); lathe([(.20, 0), (.28, .1), (.28, .7), (.2, .8)], (5.9, .4, .72), (1, 0, 0), 'cuffsteel', 18, cap=False)
        return L
    a = one(False); lay(a, (0, 0, 0), (0, 0, 0)); b = one(True); lay(b, (0, 0, 0), (0, 0, 180)); lay(b, (17.2, 2.2, 0), (0, 0, 14)); lay(a, (0, 0, 0), (0, 0, 6))
    for i, (x, y, r_) in enumerate(((7.2, .9, 0), (8.6, 1.1, 90), (10.0, 1.3, 0))): 
        with made() as L: tube([(1.15 * cos(t) * 1.0, .62 * sin(t), 0) for t in np.linspace(0, T, 25)], .20, 'cuffsteel', 0, 10)
        lay(L, rot=(r_, 0, 0)); lay(L, (x, y, .72), (0, 0, 8))
    lay([o for o in bpy.data.objects], (-8, 0, -.27))


stuff('climbrope', (.3, .1, .05), .82, image='kern', clip=False, dirt=.6, var=.15, grain=('knit', 4, .3)); stuff('ropeend', (.02, .02, .02), .5)


def kern():
    """the woven sheath of a climbing rope: orange with a blue and white tracer"""
    w = 256; y, x = np.mgrid[0:w, 0:w]; n = 8; a = ((x + y) / w * n) % 1; b = ((x - y) / w * n) % 1; over = (np.floor((x + y) / w * n) + np.floor((x - y) / w * n)) % 2 == 0; s = np.where(over, np.sin(a * np.pi), np.sin(b * np.pi)) ** .5; c = np.zeros((w, w, 3)); c[:] = (206, 88, 26); k = np.floor((x + y) / w * n) % n; c[(k == 2) & over] = (30, 52, 110); c[(k == 3) & over] = (214, 208, 190); k2 = np.floor((x - y) / w * n) % n; c[(k2 == 5) & ~over] = (30, 52, 110); c *= (.25 + .75 * s)[..., None]; im = np.dstack([c, np.full((w, w), 255)]).astype('uint8')
    from PIL import Image; done('kern', Image.fromarray(im))


@prop('SM_Climbing_Rope', 1024, cam=(34, 34), tag='rope', fit=.86)
def climbing_rope():
    """a coil with its end wound round the middle"""
    kern(); r = np.random.default_rng(6); P = []; turns = 13
    for i in range(turns * 30):
        k = i // 30; a = i * T / 30; s = (k % 4 - 1.5) * .95 + .30 * sin(a * .37 + k); lift = (k // 4) * .95 + .5 * abs(sin(a)) ** 6 * .6; q = 1 + .030 * ((k * 7) % 5 - 2) + .012 * sin(a * 2 + k); pinch = 1 - .55 * math.exp(-(sin(a) / .28) ** 2) * (1 if cos(a) < 0 else 0)
        P.append((23 * q * cos(a) + s * .3, 11.5 * q * sin(a) * (1 - .20 * math.exp(-((cos(a) + 1) / .35) ** 2)) + s * .8, .55 + lift + .12 * sin(a * 3 + k * 2)))
    rope(P, .52, 'climbrope', 0, 9, 1.0); W = []
    for i in range(150): a = i * T / 15; W.append((-13 + 9.6 * i / 150, 1.0 * (0) + 13.4 * cos(a) * .985, 2.0 + 3.0 * sin(a)))
    W += [(-3.0, 14.5, 1.0), (1.5, 17.0, .6), (8, 19.5, .55), (17, 18.5, .55), (24, 14, .55)]
    rope([(x, y, max(.5, z)) for x, y, z in W], .52, 'climbrope', 0, 9, 1.0); cyl((23.9, 14.1, .55), (26.2, 12.7, .55), .56, 'ropeend', 14, .1)


stuff('globebase', (.080, .032, .014), .34, grain=('wood_x', 2.4, .25), edge=((.22, .12, .06), .7, .5, 0), dirt=.6, scratch=.4); stuff('globeplate', (.46, .30, .10), .35, 1, dirt=.7, scratch=.5, image='globeplate')
for n_, c_ in (('hsred', (.28, .030, .020)), ('hswhite', (.62, .60, .54)), ('hsblue', (.05, .12, .20)), ('hsyellow', (.45, .28, .06)), ('hsroof', (.050, .045, .050)), ('hssnow', (.72, .75, .80)), ('hssea', (.015, .035, .050)), ('hswin', (.75, .42, .10))): stuff(n_, c_, .45 if n_ != 'hssea' else .12, dirt=.35, var=.1, reach=.3)


@prop('SM_Snow_Globe', 1024, cam=(14, 14), tag='globe', fit=.9)
def globe():
    """Port Ansel under glass: the harbor, the houses, the lighthouse"""
    im, p = paint('globeplate', 512, 128, (190, 146, 70)); middle(p, (256, 66), 'PORT ANSEL', font('serif', 66), (34, 22, 12)); done('globeplate', im)
    lathe([(0, 0), (5.3, 0), (5.5, .25), (5.5, .8), (5.1, 1.1), (4.85, 1.7), (4.8, 2.6), (5.0, 3.0), (5.0, 3.5), (4.4, 3.8), (4.0, 4.0), (0, 4.0)], (0, 0, 0), (0, 0, 1), 'globebase', 96, cap=False)
    sheet(lambda s, t: (-4.93 * cos((s - .5) * .75), -4.93 * sin((s - .5) * .75), 1.45 + 1.15 * t), 'globeplate', 16)
    R = 5.0; C = 7.85; lathe([(R * sin(a), -R * cos(a)) for a in np.linspace(.80, math.pi, 40)], (0, 0, C), (0, 0, 1), 'glass', 80, cap=False)
    g = 4.35; f = lambda x, y: g + .55 * max(0, (x + .4) / 4) * 1.6 + .12 * noise3((x, y, 0), 1.1)        # the land climbs away from you; the sea is in front
    V = []; n = 60; k = 16
    for j in range(k + 1):
        for i in range(n): a = i * T / n; r = 3.75 * j / k; x, y = r * cos(a), r * sin(a); V.append((x, y, f(x, y) if x > -.9 + .4 * sin(y * 1.4) else g - .10))
    add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], 'hssnow'); lathe([(0, g - .02), (3.72, g - .02)], (0, 0, 0), (0, 0, 1), 'hssea', 60, cap=False); S = bpy.context.scene
    def house(x, y, w, d, h, m, yaw=0):
        with made() as L:
            box((0, 0, h / 2 - .1), (d, w, h + .2), m, .02); V = [(-d / 2 - .06, -w / 2 - .06, h), (d / 2 + .06, -w / 2 - .06, h), (d / 2 + .06, w / 2 + .06, h), (-d / 2 - .06, w / 2 + .06, h), (-d / 2 - .06, 0, h + w * .55), (d / 2 + .06, 0, h + w * .55)]; add(V, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], 'hsroof', False); lift = [(a * 1.03, b * 1.0, c + .07) for a, b, c in V[:4]]
            add([(-d / 2 - .07, -w / 2 - .02, h + .10), (d / 2 + .07, -w / 2 - .02, h + .10), (d / 2 + .07, 0, h + w * .55 + .10), (-d / 2 - .07, 0, h + w * .55 + .10), (-d / 2 - .07, w / 2 + .02, h + .10), (d / 2 + .07, w / 2 + .02, h + .10)], [(0, 1, 2, 3), (3, 2, 5, 4)], 'hssnow')
            for yy in (-w * .24, w * .24): box((-d / 2 - .01, yy, h * .55), (.04, w * .2, h * .3), 'hswin', .005)
        lay(L, (x, y, f(x, y)), (0, 0, yaw))
    for a in ((-.2, -1.9, .85, .9, .75, 'hsred', 8), (-.35, -.75, .8, .8, .9, 'hswhite', -5), (-.3, .35, .75, .8, .7, 'hsblue', 6), (.0, 1.35, .8, .8, .85, 'hsyellow', -10), (1.0, -1.3, .8, .9, .8, 'hswhite', 12), (1.0, -.15, .85, .8, .95, 'hsyellow', 0), (1.2, 1.0, .8, .8, .75, 'hsred', -8), (2.1, -.8, .7, .8, .7, 'hsblue', 5)): house(*a)
    x, y = 2.1, .45; house(x, y, .9, 1.3, .9, 'hswhite'); box((x - .85, y, f(x, y) + .9), (.5, .5, 1.9), 'hswhite', .02); lathe([(.36, 0), (0, 1.1)], (x - .85, y, f(x, y) + 1.85), (0, 0, 1), 'hsroof', 4, cap=False)
    x, y = -1.7, 2.1; lathe([(.75, -.3), (.6, .1), (.42, .2), (.30, 2.3), (.42, 2.35), (.42, 2.45)], (x, y, g), (0, 0, 1), 'hswhite', 24, cap=False); lathe([(.36, .75), (.37, 1.2)], (x, y, g), (0, 0, 1), 'hsred', 24, cap=False); lathe([(.24, 2.45), (.24, 2.8)], (x, y, g), (0, 0, 1), 'hswin', 16, cap=False); lathe([(.36, 2.8), (0, 3.15)], (x, y, g), (0, 0, 1), 'hsred', 16, cap=False)
    for yy in (-1.2, .3): box((-1.6, yy, g + .10), (1.7, .28, .08), 'crate_', .01); [cyl((-2.3 + q, yy + s * .12, g - .1), (-2.3 + q, yy + s * .12, g + .22), .04, 'crate_', 8, .005) for q in (0, .7, 1.4) for s in (1, -1)]
    for i in range(3): 
        with made() as L: V = [(-.5, 0, .12), (-.1, .16, .12), (.4, .14, .12), (.4, -.14, .12), (-.1, -.16, .12), (-.35, 0, -.05), (.35, 0, -.05)]; add(V, [(0, 1, 5), (1, 2, 6, 5), (2, 3, 6), (3, 4, 5, 6), (4, 0, 5), (0, 4, 3, 2, 1)], ('hsred', 'hsblue', 'hswhite')[i], False); box((.12, 0, .22), (.22, .18, .2), 'hswhite', .01)
        lay(L, (-2.5 + i * .35, -2.0 + i * 1.35, g + .04), (0, 0, 20 - i * 35))
    r = np.random.default_rng(5)
    for i in range(130): a, b, q = r.uniform(0, T), r.uniform(-.55, 1), R * .93 * r.uniform(.3, 1) ** .5; c = math.sqrt(1 - b * b); d = r.uniform(.03, .06); box((q * c * cos(a), q * c * sin(a), max(g + .1, C + q * b)), (d, d, d * .5), 'hssnow', .005, tuple(r.uniform(0, 90, 3)), 1)


stuff('crate_', (.14, .085, .045), .8, dirt=.4)
stuff('albumcover', (.060, .020, .016), .5, grain=('leather', 3.5, .35), edge=((.22, .12, .08), .8, .7, 0), dirt=.6, scratch=.4, radius=.16); stuff('blackpage', (.022, .021, .020), .92, image='album', dirt=.4, var=.2, grain=('paper', 7, .15), reach=.6); stuff('blackedge', (.030, .029, .027), .95, grain=('brush_x', 12, .7), dirt=.4); stuff('photo', (.5, .5, .5), .26, image='album', dirt=.25, var=.06, scratch=.35, edge=((.6, .58, .52), .4, .7, 0)); stuff('corner', (.045, .040, .035), .8)


def figure(p, x, y, h, col, lean=0):
    """somebody standing far away in heavy clothes, seen from behind or against the light"""
    w = h * .16; p.polygon([(x - w * .8 + lean, y - h * .80), (x + w * .8 + lean, y - h * .80), (x + w * 1.15, y - h * .25), (x + w * .9, y), (x + w * .1, y), (x, y - h * .2), (x - w * .1, y), (x - w * .9, y), (x - w * 1.15, y - h * .25)], fill=col); p.ellipse([x - w * .5 + lean, y - h, x + w * .5 + lean, y - h * .80], fill=col)


def album_pictures():
    """the last two pages: photographs of people standing in the snow. They get closer to the sea from one to the next. No real person"""
    from PIL import Image, ImageDraw, ImageFilter
    im, p = paint('album', 2048, 1400, (44, 42, 40)); r = np.random.default_rng(8); spots = [(90, 120, 400, 300, -3), (540, 170, 380, 290, 2.5), (250, 640, 500, 380, -1.5), (1130, 110, 430, 320, 2), (1590, 170, 370, 290, -2.5), (1240, 610, 600, 450, 1)]; notes = ['by the bus', 'the first night', 'still there when we looked back', 'walking', 'the ice', 'all of them']
    def shot(k, w, h):
        a = Image.new('RGB', (w * 2, h * 2)); q = ImageDraw.Draw(a); W, H = w * 2, h * 2; hz = int(H * (.42, .5, .45, .40, .36, .42)[k])
        for y in range(H): t = min(1, y / hz); v = 150 + 50 * t if y < hz else 205 - 40 * (y - hz) / (H - hz); q.line([(0, y), (W, y)], fill=(int(v), int(v * .97), int(v * .90)))
        if k in (4, 5): q.rectangle([0, hz - 4, W, hz + 26], fill=(70, 72, 72))
        if k < 3:
            for i in range(26): x = r.uniform(0, W); t = r.uniform(.2, .55) * H * (.6 if k else .8); q.polygon([(x, hz - t), (x - t * .2, hz + 10), (x + t * .2, hz + 10)], fill=(92, 92, 88))
        if k == 0: q.rectangle([W * .5, hz - 90, W * .98, hz + 60], fill=(96, 84, 62)); [q.rectangle([W * .53 + i * 62, hz - 70, W * .53 + i * 62 + 44, hz - 28], fill=(50, 48, 46)) for i in range(5)]; figure(q, W * .28, H * .86, H * .46, (38, 36, 34)); figure(q, W * .40, H * .82, H * .42, (52, 48, 44), 5)
        if k == 1: q.ellipse([W * .42, H * .62, W * .62, H * .78], fill=(236, 214, 160)); figure(q, W * .28, H * .88, H * .52, (32, 30, 30), 8); figure(q, W * .74, H * .86, H * .50, (32, 30, 30), -8)
        if k == 2: figure(q, W * .5, H * .80, H * .30, (42, 40, 38))
        if k == 3: [figure(q, W * (.2 + .13 * i), H * (.88 - .05 * i), H * (.40 - .045 * i), (44, 42, 40), -6) for i in range(5)]
        if k == 4: [figure(q, W * (.3 + .1 * i), hz + 60 - 6 * i, H * .16, (44, 44, 44)) for i in range(5)]
        if k == 5: [figure(q, W * (.06 + .055 * i + .01 * sin(i * 5)), hz + 40 + 16 * sin(i * 3) + (i % 3) * 14, H * (.20 + .02 * (i % 3)), (36, 36, 36)) for i in range(17)]; figure(q, W * .5, H * .97, H * .46, (24, 24, 24))
        n = np.asarray(a.filter(ImageFilter.GaussianBlur(3.2)).resize((w, h))).astype(float); y, x = np.mgrid[0:h, 0:w]; vg = 1 - .55 * (((x / w - .5) ** 2 + (y / h - .5) ** 2) * 2); n = n * vg[..., None] + r.normal(0, 7, (h, w, 1)); n = n * (1.0, .93, .78) + (14, 10, 4); b = Image.new('RGB', (w + 28, h + 28), (214, 206, 182)); b.paste(Image.fromarray(np.clip(n, 0, 255).astype('uint8')), (14, 14)); return b
    for k, (x, y, w, h, a) in enumerate(spots):
        b = shot(k, w, h).convert('RGBA').rotate(a, expand=True, resample=Image.BICUBIC); im.alpha_composite(b, (x, y)); p.text((x + 30, y + h + 52), notes[k], font=font('caveat', 54), fill=(196, 190, 170))
    done('album', im)


@prop('SM_Photo_Album', 2048, cam=(10, 50), tag='album', fit=.92)
def album():
    """open at the last page"""
    album_pictures(); openbook(26, 30, 3.4, .94, 'blackpage', 'albumcover', 'blackedge', .5, .5)
    for i in (-1, 1): tube([(i * 7.5 - 2.2, 0, 2.6), (i * 7.5 - 1.6, 0, 2.95), (i * 7.5 + 1.6, 0, 2.95), (i * 7.5 + 2.2, 0, 2.6)], .22, 'ribbon', .4, 8)


stuff('vanebrass', (.40, .24, .075), .36, 1, edge=((.68, .45, .20), .7, .22, 1), spots=((.055, .135, .095), .75), dirt=.8, scratch=.5, var=.35, smudge=.5, radius=.09)


@prop('SM_Weathervane', 2048, cam=(72, 10), tag='vane', fit=.88)
def vane():
    """a brass whale over an arrow and the four letters, broken off a roof with its rod"""
    lathe([(0, 0), (7.5, 0), (7.8, .3), (7.6, .9), (2.6, 1.6), (1.4, 2.6), (1.1, 4.5), (.8, 5), (.8, 34), (0, 34)], (0, 0, 0), (0, 0, 1), 'vanebrass', 40, cap=False)
    for z, r in ((12, 2.0), (27, 1.7)): lathe([(r * sin(a), -r * cos(a)) for a in np.linspace(0, math.pi, 20)], (0, 0, z), (0, 0, 1), 'vanebrass', 36, cap=False)
    for i, ch in enumerate('NESW'):
        with made() as L:
            cyl((0, 0, 0), (11.5, 0, 0), .34, 'vanebrass', 12, .05); c = bpy.data.curves.new('t', 'FONT'); c.body = ch; c.size = 6.4; c.extrude = .22; c.bevel_depth = .05; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.font = bpy.data.fonts.load(FONT['serif']); o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
            q = add([(13.6 + (v.co.x if i < 2 else -v.co.x), -v.co.z if i < 2 else v.co.z, v.co.y) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], 'vanebrass')
        lay(L, (0, 0, 17.5), (0, 0, -90 * i + 24))
    with made() as L:
        cyl((-23, 0, 0), (22, 0, 0), .42, 'vanebrass', 14, .1); extrude([(-29.5, 0), (-22.2, 3.4), (-23.4, 0), (-22.2, -3.4)], .5, 'vanebrass', .12, .15); extrude([(16, .4), (24, 3.8), (25.5, 3.6), (22.6, 0), (25.5, -3.6), (24, -3.8), (16, -.4)], .4, 'vanebrass', .1, .2)
        # the whale: its body swells, the flukes stand up
        W = [(-17.5, 5.0), (-17.2, 8.2), (-15.6, 10.4), (-12.0, 11.6), (-6, 11.8), (0, 10.8), (5.5, 8.8), (10, 7.0), (13.0, 7.4), (14.6, 9.6), (13.6, 13.0), (15.6, 12.6), (17.4, 10.2), (20.6, 9.4), (21.2, 8.2), (17.6, 6.6), (14.6, 4.4), (10.4, 3.0), (4.0, 2.2), (-4, 2.0), (-12, 2.4), (-15.8, 3.4)]
        S = poly(W, .5); 
        for s in (1, -1):
            f = lambda u, v, s=s: (s * u, -s * (.25 + 1.5 * min(1, max(0, S.exterior.distance(Point(s * u, v)) / 4.0)) ** .55 * (1 if s * u < 9 else .3)), v); panel(affinity.scale(S, s, 1, origin=(0, 0)), f, .27, 'vanebrass', .10, .7, back=False)
            lathe([(0, .10), (.34, .08), (.42, 0)], (-13.6, -s * 1.78, 6.6), (0, -s, 0), 'blackhole', 14, cap=False); tube([(-17.0, -s * .9, 5.6), (-13.8, -s * 1.86, 5.2), (-11.2, -s * 1.9, 5.7)], .10, 'blackhole', .8, 6)
            fin = extrude([(-9.5, 4.2), (-6.0, 4.0), (-3.6, -.6), (-6.4, .2)], .3, 'vanebrass', .08, .3); turn(fin, (-8, 0, 4.2), (s * 26, 0, 0)); lay(fin, (0, -s * 1.5, 0))
        cyl((-6, 0, .3), (-6, 0, 2.6), .4, 'vanebrass', 12, .05); cyl((6, 0, .3), (6, 0, 3.0), .4, 'vanebrass', 12, .05); lathe([(1.2, -1.6), (1.4, -1.4), (1.4, 1.2), (1.1, 1.5), (0, 1.6)], (0, 0, 0), (0, 0, 1), 'vanebrass', 28, cap=False)
    lay(L, (0, 0, 34.5), (0, 0, 0))


for n_, c_ in (('wbrown', (.085, .034, .014)), ('wblack', (.016, .015, .015)), ('wtan', (.23, .115, .045)), ('wred', (.17, .018, .020)), ('wgreen', (.030, .055, .035))): stuff(n_, c_, .48, grain=('leather', 4, .16), edge=((.26, .15, .08), .32, .7, 0), dirt=.5, scratch=.4, radius=.05, reach=.5)
stuff('money', (.30, .34, .24), .85, dirt=.6, grain=('brush_x', 9, .2)); stuff('idcard', (.55, .55, .52), .32, image='ids', dirt=.35, scratch=.4, var=.06); stuff('lostword', (.03, .03, .035), .8)


@prop('SM_Lost_Wallets', 2048, cam=(26, 42), tag='wallets', fit=.88)
def wallets():
    """a cardboard box of wallets nobody came back for; three licences show a name"""
    from PIL import ImageFilter
    im, p = paint('ids', 1024, 1024, (206, 208, 200))
    for i, (nm, tint) in enumerate((('HALLORAN, RUTH', (150, 176, 190)), ('OKAFOR, JAMES', (188, 170, 140)), ('PIKE, DOROTHY', (160, 184, 156)))):
        y = i * 330; p.rectangle([0, y, 1024, y + 320], fill=tint); p.rectangle([0, y, 1024, y + 56], fill=(40, 60, 96)); p.text((24, y + 8), 'DRIVER LICENSE', font=font('sans', 38), fill=(226, 226, 216)); p.rectangle([30, y + 78, 250, y + 300], fill=(190, 194, 196)); p.ellipse([95, y + 105, 185, y + 210], fill=(112, 96, 86)); p.pieslice([55, y + 205, 225, y + 400], 180, 360, fill=(60, 62, 70)); p.rectangle([30, y + 301, 250, y + 320], fill=tint)
        p.text((285, y + 80), nm, font=font('sans', 60), fill=(24, 24, 30)); [p.text((285, y + 160 + j * 46), s, font=font('plain', 34), fill=(50, 50, 56)) for j, s in enumerate(('DOB  03-14-19%d' % (52 + i * 11), 'PINEGATE' if i else 'PORT ANSEL', 'EXP  07-29'))]
    done('ids', im); X, Y, H = 30, 40, 13; t = .4
    for s in (1, -1): box((s * X / 2, 0, H / 2), (t, Y, H), 'cardboard', .12); box((0, s * Y / 2, H / 2), (X, t, H), 'cardboard', .12)
    box((0, 0, .2), (X, Y, .4), 'cardboard', .1)
    for s in (1, -1): f = box((0, 0, 5.5), (X - .6, .35, 11), 'cardboard', .1); lay(f, (0, s * (Y / 2 + .1), H - .1), (s * -128, 0, 0)); f = box((0, 0, 5.5), (.35, Y - .6, 11), 'cardboard', .1); lay(f, (s * (X / 2 + .1), 0, H - .1), (0, 118, 0)) if s > 0 else bpy.data.objects.remove(f)          # the front flap is torn off, so the words show
    text('LOST AND FOUND', 4.1, 'lostword', lambda a, c: (-X / 2 - .22, -a, 4.7 + c)); r = np.random.default_rng(12); K = ['wbrown', 'wblack', 'wtan', 'wred', 'wbrown', 'wblack', 'wgreen']
    def wallet(m, at, rot, card=None, gap=9):
        w, h = 11.0, 9.0
        with made() as L:
            for s in (1, -1): o = box((0, 0, 0), (w, h, .55), m, .18, seg=2); lay(o, (0, h / 2, 0)); lay(o, (0, 0, s * .36), (s * gap / 2, 0, 0))
            cyl((-w / 2 + .1, .1, 0), (w / 2 - .1, .1, 0), .55, m, 14, .1); box((.2, h * .55, 0), (w - 1.6, h * .8, .22), 'money', .05)
            for i in range(3): box((-.3 + i * .3, h * .52 + i * .35, .28 + i * .08), (8.4, 5.6, .09), 'hswhite' if i else 'hsblue', .03)
            if card is not None: box((0, h * 1.10, 0), (8.6, 5.4, .10), 'hswhite', .03); [sheet(lambda s, t, q=q: (q * (-4.2 + 8.4 * s), h * 1.10 - 2.6 + 5.2 * t, q * .058), 'idcard', v=(1 - (card * 330 + 320) / 1024, 1 - card * 330 / 1024)) for q in (-1, 1)]
        lay(L, (0, -h / 2, 0)); lay(L, at, rot)
    for i in range(22): wallet(K[i % 7], (r.uniform(-8.5, 8.5), r.uniform(-14, 14), 3.5 + i * .22), (r.uniform(-24, 24), r.uniform(-22, 22), r.uniform(0, 360)), None, r.uniform(5, 22))
    wallet('wtan', (-6.5, 9.5, 10.6), (38, 0, -88), 0, 12); wallet('wblack', (-5.0, -3.2, 10.8), (34, 4, -97), 1, 12); wallet('wred', (3.0, -11.5, 11.2), (32, 0, -80), 2, 12); wallet('wbrown', (5.8, 6.0, 10.6), (-12, 14, 30), None, 14)


stuff('dockwood', (.026, .024, .022), .24, grain=('wood_x', 1.0, 1.7), dirt=.5, var=.35, edge=((.085, .080, .070), .7, .5, 0), smudge=.45, spots=((.030, .045, .022), .4), radius=.25); stuff('barnacle', (.42, .40, .34), .85, dirt=.8, grain=('cast', 9, .5), reach=.6)


@prop('SM_Dock_Plank', 2048, cam=(52, 28), ground='snow', tag='plank', fit=.80)
def plank():
    """a black wet board from the old dock, long enough to lie across a hood. It runs along y"""
    L, W, H = 122, 19, 5; r = np.random.default_rng(9); n, k = 160, 44; V = []
    for j in range(n + 1):
        y = -L / 2 + L * j / n
        for i in range(k):
            a = i * T / k; f = lambda q: math.copysign(abs(q) ** .24, q); x, z = W / 2 * f(cos(a)), H / 2 * f(sin(a)); w = .30 * noise3((x * .3, y * .05, z * .4), 1, 3) + .16 * noise3((x * 1.6, y * .06, z), 1, 7); q = 1 - .10 * max(0, noise3((y * .10, math.copysign(1, x) * 4, 0), 1, 2)) * abs(cos(a)) ** 4; en = 0
            if j < 4 or j > n - 4: en = (1.8 * noise3((x * .8, z * .9, j > 9), 1, 5) + .9 * noise3((x * 2.6, z * 2, j > 9), 1, 6)) * (1 if j < 4 else -1)
            V.append((x * q + w * cos(a), y + en, H / 2 + z + w * .8 * sin(a) + .4 * sin(y * .03)))
    o = add(V, [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n) for i in range(k)] + [list(range(k))[::-1], [n * k + i for i in range(k)]], 'dockwood'); o.data.materials[0] = mat('dockwoody')
    for x, y in ((-5, -50), (5.2, -49), (-5.4, 3), (4.8, 4), (5, 52)): lathe([(0, .55), (.8, .45), (1.05, .1), (1.05, -.6)], (x, y, H + .05 + .4 * sin(y * .03)), (.1, .05, 1), 'rustpipe_', 14, cap=False)
    cl = [(-3, 30, 6), (4, 38, 5), (-6, 45, 4), (0, -28, 3.2), (6.4, 22, 3)]
    for i in range(130):
        cx, cy, s = cl[int(r.choice(5, p=(.32, .28, .2, .1, .1)))]; x, y = cx + r.normal() * s * .5, cy + r.normal() * s; q = r.uniform(.28, .95)
        if abs(x) > W / 2 - .5: continue
        z = H + .4 * sin(y * .03) - .12; m = 14; V = []
        for rr, zz in ((1, 0), (.86, .35), (.62, .85), (.50, .95), (.40, .80), (.30, .35)):
            for j in range(m): a = j * T / m; e = 1 + .13 * sin(a * 6 + i) + .08 * noise3((i, j * .7, 0), 1); V.append((x + q * rr * e * cos(a), y + q * rr * e * sin(a), z + q * zz))
        add(V, [(a * m + j, a * m + (j + 1) % m, (a + 1) * m + (j + 1) % m, (a + 1) * m + j) for a in range(5) for j in range(m)] + [[5 * m + j for j in range(m)]], 'barnacle')
    for s in range(7):
        y0 = 24 + s * 4.5; P = [(-4 + r.normal() * 3, y0, H + .1)]
        for i in range(8): P.append((P[-1][0] + r.uniform(.4, 1.7), P[-1][1] + r.normal() * .8, H + .12 + .3 * abs(sin(i)) if P[-1][0] < 8.6 else P[-1][2] - 1.3))
        sweep(smooth_path(P, .6, 4), [(-.35, 0), (0, .07), (.35, 0), (0, -.07)], 'weed')


STUFF['dockwoody'] = dict(STUFF['dockwood'], grain=('wood_y', 1.0, 1.7)); stuff('rustpipe_', (.12, .040, .016), .85, .2, dirt=.5, grain=('cast', 5, .6), spots=((.04, .016, .008), .5))
stuff('drycoat', (.026, .031, .048), .93, grain=('weave', 3.0, .7), dirt=.65, var=.2, edge=((.075, .080, .095), .5, .95, 0), reach=2.6, radius=.3); stuff('coatlining', (.13, .032, .028), .55, grain=('weave', 6, .2), dirt=.5, reach=2.0); stuff('hornbutton', (.055, .030, .015), .3, dirt=.4)


@prop('SM_Dry_Coat', 2048, cam=(30, 40), ground='snow', tag='coat', fit=.84)
def coat():
    """a long dark wool coat dropped in the snow: cut like a real one, sewn, and let fall. Not a flake on it"""
    # pattern: outline seen from the front, u across, v up. Front and back are sewn along the sides; the sleeves lie out
    half = [(0, 108), (8, 110), (11, 111), (24, 106), (44, 74), (60, 46), (52, 40), (36, 60), (27, 76), (27, 50), (31, 20), (35, -14), (0, -14)]; O = Polygon(half + [(-a, b) for a, b in half[::-1]]).buffer(-1.2).buffer(2.4).buffer(-1.2); st = 1.55; R = ring(O.exterior, st); core = prep(O.buffer(-st * .55)); pts = [tuple(p) for p in R]; nb = len(pts); ed = [(i, (i + 1) % nb) for i in range(nb)]
    x0, y0, x1, y1 = O.bounds; opening = [(0, v) for v in np.arange(-14, 108, st)]
    for j, y in enumerate(np.arange(y0 + st / 2, y1, st * .87)):
        for x in np.arange(x0 + (j % 2) * st / 2, x1, st):
            if core.contains(Point(x, y)): pts.append((x, y))
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts], ed, [], 0, 1e-6); P = np.array([(a.x, a.y) for a in v]); full = prep(O); f = [t for t in f if full.contains(Point(P[list(t)].mean(0)))]; dist = np.array([O.exterior.distance(Point(*p)) for p in P]); n = len(P)
    puff = 3.2 * np.sqrt(np.clip(dist / 9, 0, 1)); neck = (P[:, 1] > 106.5) & (abs(P[:, 0]) < 10.5); hem = P[:, 1] < -13.2; cuff = (P[:, 0].__abs__() > 50.5) & (P[:, 1] < 47.5) & (dist < .1) & (P[:, 0].__abs__() * .74 - P[:, 1] * .0 > 37)
    seam = (dist < .05) & ~neck & ~hem & ~cuff; idx = np.where(seam, np.arange(n), np.arange(n) + n); L0 = 14
    # the front is open: cut along the middle, one side folded back a little
    V = [(p[0], p[1], L0 - q) for p, q in zip(P, puff)] + [(p[0], p[1], L0 + q) for p, q in zip(P, puff)]; F = [tuple(t)[::-1] for t in f]; right = {}
    for t in f:
        c = P[list(t)].mean(0); g = [idx[i] for i in t]
        if c[0] > 0:
            for a, i in enumerate(t):
                if abs(P[i][0]) < st * .55:
                    if i not in right: right[i] = len(V); V.append((P[i][0] + .4, P[i][1], L0 + puff[i] + .8))
                    g[a] = right[i]
        F.append(tuple(g))
    V = np.array(V); th = rad(-16); V[:, 0], V[:, 1] = V[:, 0] * cos(th) - (V[:, 1] - 45) * sin(th), V[:, 0] * sin(th) + (V[:, 1] - 45) * cos(th); r = np.random.default_rng(3)
    V[:, 2] += 9 * np.sin(V[:, 0] * .085 + 1) * np.cos(V[:, 1] * .05) + 5 * np.sin(V[:, 1] * .11 + V[:, 0] * .04)        # it was in the air: it lands in folds
    s = .86 + .10 * np.sin(V[:, 1] * .06); V[:, 0] *= s; V[:, 1] *= .84
    k = .01; me = bpy.data.meshes.new('coat'); me.from_pydata([tuple(a * k) for a in V], [], F); o = bpy.data.objects.new('coat', me); bpy.context.collection.objects.link(o); me.materials.append(mat('drycoat')); bm = bmesh.new(); bm.from_mesh(me); loose = [q for q in bm.verts if not q.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS'); bm.to_mesh(me); bm.free()
    c = o.modifiers.new('c', 'CLOTH'); q = c.settings; q.quality = 9; q.mass = .45; q.tension_stiffness = 28; q.compression_stiffness = 22; q.shear_stiffness = 14; q.bending_stiffness = 1.6; q.air_damping = 1.5; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .005; c.collision_settings.distance_min = .004; c.collision_settings.collision_quality = 4; c.point_cache.frame_start = 1; c.point_cache.frame_end = 70
    m = 60; G = []
    for i in range(m):
        for j in range(m): x, y = -1.3 + 2.6 * i / (m - 1), -1.3 + 2.6 * j / (m - 1); G.append((x, y, .035 * noise3((x, y, 0), 2.3, 3) + .02 * noise3((x, y, 0), 6, 4)))
    gm = bpy.data.meshes.new('g'); gm.from_pydata(G, [], [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(m - 1) for j in range(m - 1)]); go = bpy.data.objects.new('g', gm); bpy.context.collection.objects.link(go); go.modifiers.new('x', 'COLLISION'); go.collision.thickness_outer = .004; go.collision.cloth_friction = 25
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = 70
    for i in range(1, 71): sc.frame_set(i)
    me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me2; bpy.data.objects.remove(go); W = np.array([a.co for a in me2.vertices]) / k; W[:, 2] -= np.percentile(W[:, 2], 4)
    me2.vertices.foreach_set('co', W.ravel().astype('f')); me2.update(); o['group'] = GROUP[0]; so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .55; so.offset = -1; so.material_offset = 1; me2.materials.append(mat('coatlining')); su = o.modifiers.new('u', 'SUBSURF'); su.levels = 1; su.render_levels = 1; de = o.modifiers.new('d', 'DECIMATE'); de.ratio = .22
    # collar and buttons go where the cloth came to rest
    def at(u, vv):        # a point of the front, by its place on the pattern
        i = int(np.argmin((P[:, 0] - u) ** 2 + (P[:, 1] - vv) ** 2)); return i
    keep = {}; kd = __import__('mathutils').kdtree.KDTree(len(V)); 
    order = np.arange(len(V)); used = np.zeros(len(V), bool); used[np.unique(np.concatenate([np.array(t) for t in F]))] = True; new = np.cumsum(used) - 1
    nr = [Vector(a.normal) for a in me2.vertices]
    for layer in (0, n):          # a collar, turned down, along the neck of the back and of the front
        us = np.linspace(-11.5, 11.5, 26) if layer == 0 else np.concatenate([np.linspace(-11.5, -1.5, 12)]); C = []
        for u in us:
            i = int(np.argmin((P[:, 0] - u) ** 2 + (P[:, 1] - 111) ** 2)); j = int(np.argmin((P[:, 0] - u * .9) ** 2 + (P[:, 1] - 99) ** 2)); a_, b_ = Vector(W[new[idx[i] if layer else i]]), Vector(W[new[idx[j] if layer else j]]); d = (a_ - b_).normalized(); q_ = Vector((0, 0, 1)); w_ = 1 - .35 * abs(u / 11.5) ** 4; C += [a_ - d * .8 + q_ * .5, a_ + d * 2.6 * w_ + q_ * 1.6, a_ + d * 2.2 * w_ + q_ * 2.7, a_ - d * 4.6 * w_ + q_ * 2.0]
        c_ = add(C, [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(len(us) - 1) for j in range(3)], 'drycoat', fix=False); t_ = c_.modifiers.new('s', 'SOLIDIFY'); t_.thickness = .5; t_ = c_.modifiers.new('u', 'SUBSURF'); t_.levels = 1; t_.render_levels = 1
    for vv in (92, 74, 56, 38):
        i = new[idx[at(-3.2, vv)]]; p_ = Vector(W[i]); d = nr[i]; d = d if d.z > 0 else -d; lathe([(0, .28), (.8, .25), (1.15, .42), (1.35, .30), (1.4, 0)], p_ + d * .25, d, 'hornbutton', 24, cap=False)


stuff('strapleather_', (.10, .040, .016), .55)
