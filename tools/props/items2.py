"""More things for the events: traps, bags, tools, what a car needs in winter."""
from items import *


def puff(at, size, m, ex=.45, ez=.45, wrinkle=.03, seed=0, rot=(0, 0, 0), n=56, sag=0):
    """a stuffed bag: a rounded block with folds. ex: how square seen from above, ez: how square from the side (1 is round). sag: how far the top sinks"""
    q = lambda c, e: math.copysign(abs(c) ** e, c); V = []; k = n // 2; s = min(size)
    for j in range(k + 1):
        p = -math.pi / 2 + math.pi * j / k
        for i in range(n):
            a = T * i / n; v = Vector((q(cos(a), ex) * q(cos(p), ez) * size[0] / 2, q(sin(a), ex) * q(cos(p), ez) * size[1] / 2, q(sin(p), ez) * size[2] / 2)); d = v.normalized()
            f = noise3(v, 7 / s, seed) * .6 + (abs(noise3((v.x, v.y, v.z * 2.2), 13 / s, seed + 3)) - .25) * .8; v += d * s * wrinkle * f * 2; t = v.z / size[2] + .5; v.z -= sag * t * (1 - min(1, (v.x / size[0] * 2) ** 2)); V.append(v)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]; return move(add(V, F, m), at, rot)


def strap(P, w, m, up=(0, 0, 1), t=.18, bend=1.2): return sweep(smooth_path([Vector(p) for p in P], bend), [(-w / 2, -t), (w / 2, -t), (w / 2, t), (-w / 2, t)], m, up)


def onto(o):
    """gives a function: from a point inside, along a direction, to the skin of the thing and a little further"""
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    def f(p, d, up=.1): p = Vector(p); d = Vector(d).normalized(); h = t.ray_cast(p + d * 200, -d)[0]; return (h if h else p) + d * up
    return f


def wrapped(P, w, t, m):
    """a band w wide that follows points lying in a plane across Y"""
    V = [Vector((p.x, p.y + s * w / 2, p.z)) + Vector((p.x, 0, p.z - 13)).normalized() * h for p in P for s, h in ((-1, -.6), (-1, t), (1, t), (1, -.6))]
    return add(V, [(i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4) for i in range(len(P) - 1) for k in range(3)], m)


# ------------------------------------------------------------------ the catch "traps", and the soup of the built strangers
stuff('trapiron', (.062, .050, .042), .68, .75, spots=((.13, .042, .013), .75), dirt=.6, edge=((.26, .22, .19), .6, .38, 1), grain=('cast', 5, .5), var=.35)


@prop('SM_Bear_Trap', 1024, cam=(24, 34), ground='snow', tag='trap', fit=.92)
def bear_trap():
    """an old leg-hold trap, set: jaws flat and open, 78 cm long, with its chain and ring"""
    R = 17; s_ = [(-.55, -.35), (.55, -.35), (.55, .35), (-.55, .35)]
    for s in (1, -1):          # jaws lie open; teeth look up
        P = [(s * (R * sin(a)), -R * cos(a), 2.6 + 1.2 * sin(a)) for a in np.linspace(.05, math.pi - .05, 40)]; sweep(P, [(-.5, -.9), (.5, -.9), (.5, .9), (-.5, .9)], 'trapiron')
        for a in np.linspace(.32, math.pi - .32, 9): c = Vector((s * R * sin(a), -R * cos(a), 4.2 + 1.2 * sin(a))); cyl(c, c + Vector((-s * .7 * sin(a), .5 * cos(a), 3.1)), .62, 'trapiron', 4, .05, .06)
        # the leaf springs at both ends
        y = s * R; strap([(0, y - s * 1.0, 2.0), (0, y + s * 8, 1.1), (0, y + s * 19, 1.0), (0, y + s * 21.5, 3.0), (0, y + s * 19, 5.0), (0, y + s * 8, 4.3), (0, y - s * 1.0, 3.6)], 3.4, 'trapiron', (1, 0, 0) if False else (0, 0, 1), .28, 2.2); cyl((-2.4, y, 2.6), (2.4, y, 2.6), .75, 'trapiron', 14, .1); box((0, y, 1.0), (5.4, 3.4, .8), 'trapiron', .15); [box((x, y, 2.4), (.7, 2.6, 3.4), 'trapiron', .2) for x in (-2.7, 2.7)]
    box((0, 0, .55), (3.0, 2 * R + 6, .7), 'trapiron', .12); box((0, 0, .60), (2 * R - 2, 2.4, .6), 'trapiron', .12); lathe([(0, 0), (4.6, 0), (4.9, .15), (4.9, .45), (4.5, .5), (0, .7)], (0, 0, 2.7), (0, 0, 1), 'trapiron', 40, cap=False); cyl((0, 0, 1.0), (0, 0, 2.8), .8, 'trapiron', 12, .1); strap([(4.6, 0, 3.1), (9, 0, 3.7), (15.6, 0, 4.4)], 1.5, 'trapiron', t=.16)
    P = [(5 + 3.0 * i * cos(.18 * i), 39 + 2.4 * i ** .9, .9) for i in range(9)]
    for i, (a, b) in enumerate(zip(P, P[1:])): c = (Vector(a) + Vector(b)) / 2; d = (Vector(b) - Vector(a)).normalized(); e = Vector((-d.y, d.x, 0)) if i % 2 else Vector((0, 0, .62)); L_ = 2.2; tube([c + d * L_ * cos(t) + (e * 1.05 if i % 2 else e * 1.05) * sin(t) for t in np.linspace(0, T, 21)], .34, 'trapiron', 0, 8)
    c = Vector(P[-1]) + Vector((3.4, 1.6, -.4)); tube([c + Vector((3.4 * cos(t), 3.4 * sin(t), 0)) for t in np.linspace(0, T, 33)], .5, 'trapiron', 0, 10); strap([(0, 38, 1.0), (4.6, 39.6, .9)], 1.6, 'trapiron', t=.2)


stuff('soup', (.22, .075, .018), .16, grain=('cast', 5, .5), var=.4, dirt=0); stuff('carrot', (.55, .17, .02), .35, dirt=.1); stuff('potato', (.50, .38, .16), .5, dirt=.1); stuff('potenamel', (.030, .050, .085), .22, edge=((.02, .017, .015), .6, .7, 0), spots=((.45, .48, .50), .28), dirt=.5, scratch=.3); stuff('ladle', (.42, .41, .39), .28, 1, dirt=.4, scratch=.7)


@prop('SM_Soup_Pot', 1024, cam=(30, 38), tag='pot', fit=.9)
def soup_pot():
    """a big speckled enamel pot of soup with a ladle in it"""
    R, H = 14.5, 19; lathe([(0, 0), (R - 1.2, 0), (R, 1.2), (R, H - .5), (R + .7, H), (R + .5, H + .4), (R - .4, H + .1), (R - .5, H - 1), (R - .5, 2)], (0, 0, 0), (0, 0, 1), 'potenamel', 96, cap=False); n, k = 90, 26; V = [(0, 0, 14.6)]
    for j in range(1, k + 1):
        r = (R - .5) * j / k
        for i in range(n): a = T * i / n; p = (r * cos(a), r * sin(a)); V.append((*p, 14.6 + .16 * noise3((*p, 0), .5, 2) + .12 * noise3((*p, 0), 1.3, 4) + .25 * max(0, j / k - .94) * 8))
    add(V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, k) for i in range(n)], 'soup'); r = np.random.default_rng(3)
    for i in range(26):
        a, q = r.uniform(0, T), (R - 2.2) * r.uniform(.1, 1) ** .5; c = (q * cos(a), q * sin(a), 14.55); t = tuple(r.uniform(-35, 35, 2)) + (r.uniform(0, 360),)
        if i % 2: move(lathe([(0, -.45), (1.15, -.45), (1.3, -.3), (1.3, .3), (1.15, .45), (0, .45)], (0, 0, 0), (0, 0, 1), 'carrot', 18, cap=False), c, t)
        else: box(c, (2.0, 1.7, 1.5), 'potato', .35, t, seg=3)
    for s in (1, -1): tube([(-3.4, s * (R - .1), 14.2), (-3.4, s * (R + 3.0), 14.8), (3.4, s * (R + 3.0), 14.8), (3.4, s * (R - .1), 14.2)], .55, 'potenamel', 1.6, 12); [lathe([(1.4, 0), (1.3, .3), (0, .4)], (x, s * (R - .05), 14.2), (0, s, 0), 'potenamel', 18, cap=False) for x in (-3.4, 3.4)]
    strap([(5, 3, 13.4), (9.6, 5.6, 19.4), (14, 8.4, 28), (19, 11.4, 37), (21, 12.6, 38), (22, 13.2, 36)], 1.7, 'ladle', t=.12, bend=2.5)


# ------------------------------------------------------------------ bags
def bagstuff(k, c): stuff('bag' + k, c, .82, grain=('weave', 6, .4), dirt=.6, var=.2, edge=(tuple(min(1, q * 1.9 + .03) for q in c), .5, .9, 0)); return 'bag' + k
for k_, c_ in (('red', (.26, .020, .022)), ('blue', (.022, .060, .17)), ('green', (.045, .11, .050)), ('purple', (.10, .030, .13)), ('grey', (.085, .088, .09)), ('canvas', (.16, .135, .080)), ('black', (.018, .018, .020))): bagstuff(k_, c_)
stuff('webbing', (.022, .022, .024), .8, grain=('weave', 9, .5), dirt=.4); stuff('zip', (.030, .030, .032), .5, .3, grain=('brush_x', 9, .8)); stuff('reflect', (.50, .51, .50), .3, .2, dirt=.4, scratch=.6); stuff('stickerstar', (.62, .42, .05), .4, dirt=.4, scratch=.5); stuff('nametape', (.62, .60, .54), .7, image='nametape', dirt=.4)


def backpack(m, m2, name, star=False, seed=0):
    """a child's school bag, 38 cm high, standing; its front to -X. The straps are behind"""
    im, p = paint('nametape', 256, 80, (240, 236, 222)); middle(p, (128, 38), name, font('caveat', 60), (30, 40, 110)); done('nametape', im)
    puff((0, 0, 19), (15, 28, 38), m, .42, .36, .018, seed, sag=.8); puff((-7.2, 0, 11.5), (8.5, 22, 17), m2, .40, .38, .022, seed + 5); box((-10.9, 0, 17.0), (.6, 19, .9), 'zip', .2); box((-11.3, 0, 9.2), (.7, 16.5, 1.3), 'reflect', .25, seg=3)
    P = [(-4.6, -14.0, 9), (-4.6, -14.2, 25), (-4.4, -12, 34.5), (-4.2, 0, 37.6), (-4.4, 12, 34.5), (-4.6, 14.2, 25), (-4.6, 14.0, 9)]; strap(P, 1.0, 'zip', (1, 0, 0), .25, 6); tube([(-4.4, 5, 36.9), (-6.0, 5.6, 35.6), (-6.5, 5.8, 33.6)], .22, 'webbing', .5, 7)
    strap([(5.5, -2.8, 37.0), (4.6, -2.4, 41.0), (4.6, 2.4, 41.0), (5.5, 2.8, 37.0)], 2.0, 'webbing', (1, 0, 0), .25, 1.6)
    for s in (1, -1): strap([(5.0, s * 5.0, 36.0), (9.4, s * 6.6, 33.0), (11.0, s * 8.0, 22), (9.6, s * 9.4, 11), (6.6, s * 11.6, 3.4)], 4.6, m2, (1, 0, 0), .55, 4); strap([(10.0, s * 9.2, 12.2), (11.6, s * 9.4, 6), (13.5, s * 9.8, .6)], 2.0, 'webbing', (1, 0, 0), .12, 1)
    sheet(lambda s, t: (-11.75, 4.2 - 8.4 * s, 11.6 + 2.6 * t), 'nametape')
    if star: extrude([((2.4 if i % 2 == 0 else 1.05) * sin(i * math.pi / 5), 28 + (2.4 if i % 2 == 0 else 1.05) * cos(i * math.pi / 5)) for i in range(10)], .3, 'stickerstar', .08, .1, 'x', -7.55)


@prop('SM_Backpack_Red', 1024, cam=(28, 16), tag='backpack', fit=.9)
def backpack_red(): backpack('bagred', 'bagblack', 'Maddie', False, 1)


@prop('SM_Backpack_Blue', 1024, cam=(28, 16), tag='backpack', fit=.9)
def backpack_blue(): backpack('bagblue', 'baggrey', 'Owen', True, 11)


@prop('SM_Backpack_Purple', 1024, cam=(28, 16), tag='backpack', fit=.9)
def backpack_purple(): backpack('bagpurple', 'bagpurple', 'June B.', True, 21)


@prop('SM_Duffel_Bag', 1024, cam=(24, 24), tag='bag', fit=.9)
def duffel():
    """an army-coloured travel bag, half full"""
    B = puff((0, 0, 14), (30, 62, 28), 'bagcanvas', .62, .60, .024, 4, sag=3.2); on = onto(B); strap([on((0, y, 14), (0, 0, 1), .1) for y in np.linspace(-26, 26, 14)], 1.4, 'zip', t=.2)
    for y in (-15, 15): wrapped([on((0, y, 13), (sin(a), 0, cos(a)), .10) for a in np.linspace(-2.2, 2.2, 30)], 3.0, .55, 'webbing')
    for s in (1, -1): a = on((0, -15, 13), (s * .62, 0, .8), .1); b = on((0, 15, 13), (s * .62, 0, .8), .1); strap([a, a + Vector((s * 3.4, 2, 2.6)), (a + b) / 2 + Vector((s * 6.4, 0, .5)), b + Vector((s * 3.4, -2, 2.6)), b], 2.6, 'webbing', (0, 0, 1), .22, 5)
    for s in (1, -1): lathe([(9.2, -3.0), (9.5, -.2), (9.1, .4), (0, .7)], (0, s * 30.9, 13), (0, s, 0), 'webbing', 40, cap=False)


stuff('caseleather', (.105, .046, .018), .46, grain=('leather', 3, .35), edge=((.26, .15, .08), .8, .7, 0), scratch=.7, dirt=.6, var=.25); stuff('casetrim', (.055, .024, .010), .5, grain=('leather', 4, .3), dirt=.5, edge=((.2, .11, .06), .7, .7, 0)); stuff('caselabel', (.5, .42, .26), .75, image='caselabel', dirt=.6, scratch=.4)


@prop('SM_Suitcase', 1024, cam=(26, 18), tag='case', fit=.9)
def suitcase():
    """an old leather suitcase, standing; its flat side to -X"""
    im, p = paint('caselabel', 420, 260, (216, 200, 160)); p.rectangle((10, 10, 410, 250), outline=(120, 40, 30), width=6); middle(p, (210, 70), 'HARBOR HOTEL', font('oswald', 50), (110, 34, 26)); middle(p, (210, 140), 'Port Ansel', font('caveat', 60), (40, 60, 90)); middle(p, (210, 205), 'ROOM 12', font('oswald', 36), (110, 34, 26)); done('caselabel', im)
    W, H, D = 64, 42, 18; o = rect(-W / 2, 1, W / 2, H, 3.5); extrude(o, D, 'caseleather', 1.6, 0, 'x', 0)
    ringed = o.buffer(.25); hoop = lambda x, w, m, b: extrude(ringed.buffer(b).difference(o.buffer(-1.2)), w, m, .15, 0, 'x', x); hoop(0, 1.0, 'casetrim', .12); [hoop(s * 1.1, .8, 'brass', .02) for s in (1, -1)]
    for s in (1, -1):
        for y in (1, -1):
            for z in (1, -1): box((s * (D / 2 - 1.5), y * (W / 2 - 3.2), 21.5 + z * 17.3), (4.0, 7.4, 7.4), 'casetrim', 1.6, seg=4); [bolt((s * (D / 2 + .5), y * (W / 2 - 3.2 + a), 21.5 + z * (17.3 + b)), (s, 0, 0), .4, 'brass') for a, b in ((2, 2), (-2, 2), (2, -2), (-2, -2))]
    for y in (-19, 19): box((0, y, H + .35), (4.6, 3.6, .9), 'brass', .2); box((-2.0, y, H + 1.0), (1.4, 2.0, .6), 'brass', .15); strap([(-9.25, y, 2), (-9.35, y, 20), (-9.35, y, 38), (-8.4, y, H + .2), (0, y, H + .28)], 3.0, 'casetrim', (1, 0, 0), .2, 1.4)
    strap([(0, -9, H + .4), (0, -8.4, H + 3.2), (0, 0, H + 4.2), (0, 8.4, H + 3.2), (0, 9, H + .4)], 2.4, 'casetrim', (1, 0, 0) if False else (0, 0, 1), .55, 1.8); [tube([(-1.8, y, H + .4), (-1.8, y, H + 1.7), (1.8, y, H + 1.7), (1.8, y, H + .4)], .28, 'brass', .4, 8) for y in (-9, 9)]
    turn([sheet(lambda s, t: (-9.10, 11 - 14 * s, 14 + 8.7 * t), 'caselabel')], (-9, 4, 18), (6, 0, 0))


# ------------------------------------------------------------------ for the car
stuff('toolred', (.28, .018, .013), .4, .1, edge=((.30, .29, .27), .85, .35, 1), scratch=.9, spots=((.11, .035, .012), .45), dirt=.6, var=.2); stuff('batteryblack', (.018, .018, .019), .55, dirt=.5, dust=.4, scratch=.5); stuff('batlabel', (.5, .4, .1), .45, image='batlabel', dirt=.6, scratch=.7); stuff('lead', (.26, .26, .27), .5, .9, spots=((.38, .46, .42), .4), dirt=.3); stuff('chain', (.30, .30, .30), .38, 1, spots=((.14, .05, .018), .6), dirt=.5)


@prop('SM_Toolbox', 1024, cam=(26, 22), tag='tools', fit=.9)
def toolbox():
    """a steel toolbox, shut, its long side to -X"""
    W, D, H = 48, 21, 15; box((0, 0, H / 2), (D, W, H), 'toolred', .5, seg=3); extrude([(-D / 2 - .25, H - .2), (D / 2 + .25, H - .2), (D / 2 + .25, H + 2), (D / 2 - 4, H + 6.5), (-D / 2 + 4, H + 6.5), (-D / 2 - .25, H + 2)], W + .5, 'toolred', .3, .6, 'y', 0); box((0, 0, H - .1), (D + .9, W + .9, .5), 'greasy', .1)
    for y in (-14, 14): box((-D / 2 - .7, y, H - .6), (.7, 3.4, 5.4), 'latch' if 'latch' in STUFF else 'zinc', .25); tube([(-D / 2 - 1.1, y - 1.2, H - 3.4), (-D / 2 - 1.5, y - 1.2, H + 1.4), (-D / 2 - 1.5, y + 1.2, H + 1.4), (-D / 2 - 1.1, y + 1.2, H - 3.4)], .18, 'zinc', .4, 7)
    [box((0, y, H + 6.8), (3.4, 2.4, .8), 'zinc', .2) for y in (-8.5, 8.5)]; tube([(0, -8.5, H + 7), (0, -7.6, H + 10.6), (0, 7.6, H + 10.6), (0, 8.5, H + 7)], .45, 'zinc', 1.6, 10); lathe([(.9, -5.4), (1.25, -5), (1.25, 5), (.9, 5.4)], (0, 0, H + 10.6), (0, 1, 0), 'rubberblack', 24)
    text('NORTHWAY', 3.2, 'printed', lambda u, v: (-D / 2 - .03, -u, 6.6 + v), .04); [box((s * D * .33, y, .1), (3, 3, .6), 'rubberblack', .2) for s in (1, -1) for y in (-20, 20)]


@prop('SM_Car_Battery', 1024, cam=(26, 26), tag='battery', fit=.9)
def battery():
    im, p = paint('batlabel', 640, 330, (28, 30, 34)); p.rectangle((0, 0, 640, 120), fill=(196, 146, 24)); middle(p, (320, 60), 'POLAR START', font('oswald', 86), (22, 22, 24)); middle(p, (320, 175), '12V   70Ah   680A', font('sans', 46), (220, 220, 214)); middle(p, (320, 235), 'DANGER: ACID. KEEP UPRIGHT.', font('sans', 28), (220, 180, 40)); middle(p, (320, 285), 'Do not tip. Do not charge when frozen.', font('plain', 24), (200, 200, 196)); done('batlabel', im)
    W, D, H = 26, 17.5, 17; box((0, 0, H / 2), (D, W, H), 'batteryblack', .5, seg=3); box((0, 0, H + .6), (D + .5, W + .5, 2.2), 'batteryblack', .5, seg=3); box((2, 0, H + 1.9), (7, W - 2, .9), 'batteryblack', .3); [box((s * (D / 2), 0, .8), (1.6, W, 1.6), 'batteryblack', .3) for s in (1, -1)]
    for i in range(6): lathe([(1.35, 0), (1.35, .5), (1.1, .7), (0, .7)], (2, -10 + i * 4, H + 2.2), (0, 0, 1), 'canred' if False else 'batteryblack', 24, cap=False); box((2, -10 + i * 4, H + 2.95), (1.7, .3, .2), 'zinc', .05)
    for y, m in ((-9.4, 'waxred'), (9.4, 'batteryblack')): lathe([(1.6, 0), (1.5, .4), (0, .4)], (-5.2, y, H + 1.7), (0, 0, 1), m, 28, cap=False); lathe([(.95, 0), (.85, 1.8), (.7, 2.0), (0, 2.0)], (-5.2, y, H + 1.9), (0, 0, 1), 'lead', 24, cap=False); text('+' if y < 0 else '-', 2.6, 'printed', lambda u, v, y=y: (-5.2 - 0 * u + v - .0 + 3.4 - 6.4, y * .62 - u, H + 1.74), .04)
    sheet(lambda s, t: (-D / 2 - .06, W / 2 - 1.5 - (W - 3) * s, 2.6 + 11.6 * t), 'batlabel'); strap([(3.6, -W / 2 - .2, H + .6), (3.6, -W / 2 + .4, H + 6), (3.6, 0, H + 8.4), (3.6, W / 2 - .4, H + 6), (3.6, W / 2 + .2, H + .6)], 2.2, 'webbing', (0, 0, 1), .16, 3)


@prop('SM_Snow_Chains', 1024, cam=(24, 34), ground='snow', tag='chains', fit=.9)
def snow_chains():
    """a pair of tire chains, dropped in a heap"""
    r = np.random.default_rng(8)
    def link(c, d, k, L_=1.9, w=1.0, m='chain'):
        d = d.normalized(); e = d.cross(Vector((0, 0, 1))).normalized() if k % 2 else (d.cross(Vector((0, 0, 1))).normalized() * .35 + Vector((0, 0, .94))); tube([c + d * L_ * cos(t) + e * w * sin(t) for t in np.linspace(0, T, 15)], .30, m, 0, 6)
    def run(P, L_=1.9):
        P = [Vector(p) for p in P]; q = smooth_path(P, 5); S = [0]
        for a, b in zip(q, q[1:]): S.append(S[-1] + (b - a).length)
        n = int(S[-1] / (L_ * 1.45)); at = lambda s: next((q[i] + (q[i + 1] - q[i]) * ((s - S[i]) / max(1e-6, S[i + 1] - S[i])) for i in range(len(q) - 1) if S[i + 1] >= s), q[-1])
        for i in range(n): a, b = at(S[-1] * i / n), at(S[-1] * (i + 1) / n); link((a + b) / 2, b - a, i, L_)
    for k in range(5): a0 = r.uniform(0, T); R = 15 - k * 1.3; run([(R * cos(a0 + t) * (1 + .12 * sin(3 * t + k)) + r.uniform(-1, 1), R * 1.25 * sin(a0 + t) * (1 + .1 * cos(2 * t + k)) + r.uniform(-1, 1), .9 + 1.5 * k + .8 * sin(2 * t + k)) for t in np.linspace(0, T * .96, 16)])
    for i in range(9): a = i * T / 9 + .2; b = a + r.uniform(1.6, 2.8); run([(13 * cos(a), 16 * sin(a), 3.5), (5 * cos((a + b) / 2), 6 * sin((a + b) / 2), 7.0 + r.uniform(-1, 1.6)), (13 * cos(b), 16 * sin(b), 4.6)])
    tube([(18, 6, 1), (22, 11, 1.2), (20, 18, 1), (12, 20, 1.2)], .5, 'waxred', 4, 8)


stuff('genyellow', (.55, .30, .015), .4, .05, edge=((.28, .26, .23), .7, .4, .8), scratch=.7, dirt=.65, var=.15); stuff('genlabel', (.05, .05, .05), .4, image='genlabel', dirt=.4, scratch=.4); stuff('motor', (.20, .20, .20), .55, .85, grain=('cast', 7, .4), dirt=.8, spots=((.10, .04, .015), .4))


@prop('SM_Generator', 2048, cam=(32, 20), ground='snow', tag='generator', fit=.92)
def generator():
    """a portable generator in its tube frame, 60 cm long; the panel looks to -X"""
    im, p = paint('genlabel', 700, 420, (20, 21, 23)); middle(p, (350, 60), 'NORTHWAY 2500', font('oswald', 66), (226, 160, 24)); middle(p, (350, 372), 'NEVER RUN INDOORS: THE GAS CANNOT BE SMELLED', font('sans', 25), (226, 60, 40)); [p.rounded_rectangle((x, 130, x + 150, 290), 12, outline=(120, 120, 122), width=4) for x in (300, 490)]; done('genlabel', im)
    X, Y, H = 22, 30, 46
    for s in (1, -1): P = [(-X, s * Y, 3), (-X, s * Y, H), (X, s * Y, H), (X, s * Y, 3)]; tube(P, 1.35, 'rubberblack', 6, 14); tube([(-X, s * Y, 4), (X, s * Y, 4)], 1.35, 'rubberblack', 0, 14); [lathe([(2.2, 0), (2.4, .6), (1.8, 2.6), (0, 2.6)], (x, s * Y, 0), (0, 0, 1), 'rubberblack', 18, cap=False) for x in (-X, X)]
    [tube([(x, -Y, z), (x, Y, z)], 1.25, 'rubberblack', 0, 12) for x, z in ((-X, 4), (X, 4), (-X + 5, H), (X - 5, H))]; [box((0, y, 5.4), (40, 5, 1.0), 'rubberblack', .2) for y in (-14, 14)]
    box((0, 0, 40), (36, 50, 10.5), 'genyellow', 3.4, seg=6); box((0, 0, 39.5), (37.4, 51.4, .8), 'genyellow', .3); lathe([(3.4, 0), (3.6, .4), (3.6, 2.2), (3.0, 2.8), (0, 2.9)], (3, 12, 45), (0, 0, 1), 'rubberblack', 36, cap=False); lathe([(1.8, 0), (1.8, .4), (1.6, .5)], (4, -10, 45), (0, 0, 1), 'zinc', 28); box((4, -10, 45.55), (.3, 2.4, .1), 'waxred', .02)
    box((-15.5, 6, 21), (7, 34, 23), 'rubberblack', 1.0, seg=3); sheet(lambda s, t: (-19.1, 21.5 - 31 * s, 11.6 + 18.6 * t), 'genlabel')
    for y in (5.0, -3.4):
        with made() as S: box((-19.5, y, 20.6), (1.2, 7.2, 7.4), 'batteryblack', .3); [box((-20.15, y + a, 21.6), (.1, .5, 1.7), 'blackhole', .02) for a in (-1.2, 1.2)]; lathe([(.45, 0), (0, .05)], (-20.1, y, 18.9), (-1, 0, 0), 'blackhole', 10, cap=False)
    box((-19.6, 14.4, 21.4), (1.0, 3.2, 5.0), 'waxred', .3); lathe([(1.0, 0), (1.0, 1.4), (.7, 1.6), (0, 1.6)], (-19, 14.4, 14.4), (-1, 0, 0), 'zinc', 20, cap=False)
    lathe([(10.8, -9), (11.4, -8.4), (11.4, 8.4), (10.8, 9)], (3, 6, 18.5), (0, 1, 0), 'motor', 48); [lathe([(11.4, 0), (11.9, .1), (11.9, .5), (11.4, .6)], (3, 6 + d, 18.5), (0, 1, 0), 'motor', 48, cap=False) for d in np.arange(-7, 7.5, 1.6)]; box((3, -14, 18), (22, 18, 22), 'motor', 2, seg=4); [box((3, -14, 24 + i * 1.3), (25, 21, .45), 'motor', .1) for i in range(6)]
    lathe([(9.6, 0), (10.2, .6), (10.2, 4.4), (9.4, 5.6), (0, 5.8)], (3, -23.4, 18), (0, -1, 0), 'genyellow', 48, cap=False); [box((3 + 6.2 * cos(a), -29.3, 18 + 6.2 * sin(a)), (.8, .1, 4.4), 'blackhole', .02, (0, -math.degrees(a) + 90, 0)) for a in np.arange(12) * T / 12]; lathe([(3.4, 0), (3.2, .9), (0, 1.0)], (3, -29.2, 18), (0, -1, 0), 'rubberblack', 28, cap=False); box((3, -30.6, 26.4), (6.4, 1.8, 1.8), 'rubberblack', .6, seg=3)
    box((19, 6, 26), (7, 25, 12), 'burntsteel', 1.6, seg=4); [box((22.6, 6 - 8 + i * 2, 26), (.2, .8, 8), 'blackhole', .05) for i in range(9)]; cyl((19, 18, 26), (19, 23, 26), 1.3, 'burntsteel', 18, .1); lathe([(0, 0), (1.0, .02)], (19, 23.05, 26), (0, 1, 0), 'blackhole', 16, cap=False); box((-9, -23, 14), (9, 5, 10), 'rubberblack', .8, seg=3)


stuff('lensdark', (.030, .022, .045), .06, dirt=.05, var=0)


@prop('SM_Binoculars', 1024, cam=(38, 30), tag='binoculars', fit=.92)
def binoculars():
    """old field glasses lying on their back, the big ends to -X"""
    for s in (1, -1):
        y = s * 3.6; lathe([(0, .5), (2.35, .3), (2.45, 0), (2.75, 0), (2.8, .6), (2.8, 3.2), (2.6, 3.6), (2.5, 8.4), (2.9, 9.0), (2.9, 11.2), (0, 11.3)], (-8.2, y, 3.0), (1, 0, 0), 'rubberblack', 48, cap=False); lathe([(0, -.25), (1.6, -.1), (2.36, .22)], (-8.05, y, 3.0), (1, 0, 0), 'lensdark', 40, cap=False)
        box((3.2, y * .82, 3.0), (3.6, 4.6, 5.2), 'capeplastic', 1.0, seg=4); lathe([(1.7, 0), (1.75, 1.4), (1.5, 1.6), (1.5, 2.8), (2.0, 3.2), (2.05, 5.0), (1.8, 5.2), (1.35, 5.0), (1.3, 4.7), (0, 4.6)], (4.9, s * 3.1, 3.0), (1, 0, 0), 'rubberblack', 40, cap=False); lathe([(0, 0), (1.3, .02)], (9.65, s * 3.1, 3.0), (1, 0, 0), 'lensdark', 28, cap=False); lathe([(2.82, 0), (2.9, .1), (2.9, .4), (2.82, .5)], (-6.8, y, 3.0), (1, 0, 0), 'brass', 48, cap=False)
        tube([(4.6, s * 5.0, 4.4), (6.2, s * 6.8, 2.2), (6.0, s * 9.0, .4), (0, s * 11.5, .35), (-7, s * 11 + 1.5, .35), (-12, s * 5, .35), (-13.4, 0, .35)], .30, 'strapleather', 3, 8)
    cyl((-1.2, 0, 3.0), (6.6, 0, 3.0), .8, 'capeplastic', 24, .1); lathe([(1.25, 0), (1.35, .15), (1.35, 1.5), (1.25, 1.65)], (3.4, 0, 3.4), (1, 0, 0), 'rubberblack', 28); box((-1.6, 0, 3.0), (1.8, 4.0, .9), 'capeplastic', .3); box((5.6, 0, 3.0), (1.0, 5.4, .9), 'capeplastic', .3)


stuff('flarepaper', (.45, .025, .015), .7, image='flarepaper', dirt=.5, scratch=.3); stuff('flarecap', (.55, .42, .22), .75, dirt=.5)


@prop('SM_Road_Flares', 1024, cam=(30, 28), tag='flares', fit=.9)
def road_flares():
    """three red road flares held by a rubber band, 26 cm"""
    im, p = paint('flarepaper', 900, 300, (176, 30, 22)); [middle(p, (450, y), 'ROAD FLARE', font('oswald', 78), (238, 226, 200)) for y in (60,)]; middle(p, (450, 135), '30 MINUTES', font('oswald', 46), (238, 226, 200)); middle(p, (450, 195), 'STRIKE AWAY FROM FACE AND BODY', font('sans', 27), (238, 226, 200)); done('flarepaper', im)
    def one(at, rot, burnt=False):
        with made() as L: sheet(lambda s, t: (1.15 * cos(T * t), -8.5 + 21 * s, 1.15 * sin(T * t)), 'flarepaper', 1, 28); lathe([(0, 0), (1.15, 0)], (0, 12.5, 0), (0, 1, 0), 'greasy', 28, cap=False); lathe([(1.22, 0), (1.25, 3.8), (1.1, 4.1), (0, 4.1)], (0, -8.6, 0), (0, -1, 0), 'flarecap', 28, cap=False); lathe([(1.0, 0), (.9, .3), (0, .3)], (0, -12.7, 0), (0, -1, 0), 'lampred_', 24, cap=False)
        lay(L, at, rot)
    one((-1.2, 0, 1.16), (0, 20, 0)); one((1.15, .5, 1.16), (0, 200, 0)); one((0, -.4, 3.12), (0, 60, 0)); C = [Point(-1.2, 1.16), Point(1.15, 1.16), Point(0, 3.12)]
    H = list(__import__('shapely').MultiPoint(C).convex_hull.buffer(1.2, 10).exterior.coords)[:-1]; n = len(H); c = Vector((0, 0, 1.8))
    add([Vector((x, y, z)) + (Vector((x, 0, z)) - c).normalized() * h for x, z in H for y, h in ((2.6, -.02), (2.6, .09), (3.4, .09), (3.4, -.02))], [(i * 4 + k, i * 4 + k + 1, (i + 1) % n * 4 + k + 1, (i + 1) % n * 4 + k) for i in range(n) for k in range(3)], 'rubberblack')


# ------------------------------------------------------------------ medicine and fire
stuff('pillbottle', (.42, .13, .012), .22, dirt=.2, scratch=.3); stuff('pilllabel', (.6, .6, .57), .6, image='pilllabel', dirt=.4, scratch=.4); stuff('pillcap', (.62, .62, .60), .45, grain=('brush_z', 9, .3), dirt=.4)


@prop('SM_Pill_Bottle', 512, cam=(14, 16), tag='pills', fit=.9)
def pill_bottle():
    """a brown medicine bottle with a chemist's label, half torn, so nobody's name can be read"""
    im, p = paint('pilllabel', 520, 330, (226, 224, 214)); p.rectangle((0, 0, 520, 70), fill=(36, 74, 116)); middle(p, (260, 35), 'PORT ANSEL DRUG', font('sans', 42), (235, 235, 230)); [p.text((20, y), s, font=font('mono', 30), fill=(30, 30, 34)) for y, s in ((88, 'TAKE ONE AT NIGHT'), (128, 'DO NOT WAKE'), (168, 'QTY 30   REFILL 0'))]; p.polygon([(300, 330), (330, 236), (400, 250), (450, 215), (520, 230), (520, 330)], fill=(150, 60, 14)); p.text((20, 230), 'NAME', font=font('mono', 26), fill=(30, 30, 34)); done('pilllabel', im)
    lathe([(0, 0), (1.7, 0), (1.9, .2), (1.9, 6.0), (1.7, 6.4), (1.55, 6.5), (1.55, 7)], (0, 0, 0), (0, 0, 1), 'pillbottle', 48, cap=False); wrap(1.92, 1.0, 5.2, 'pilllabel', a0=-150, a1=150); lathe([(1.95, 6.7), (2.05, 6.9), (2.05, 8.4), (1.9, 8.6), (0, 8.6)], (0, 0, 0), (0, 0, 1), 'pillcap', 48, cap=False); [box((2.05 * cos(a), 2.05 * sin(a), 7.6), (.12, .10, 1.2), 'pillcap', .03, (0, 0, math.degrees(a))) for a in np.arange(30) * T / 30]


stuff('matchbox', (.5, .4, .2), .75, image='matchbox', dirt=.5, scratch=.5); stuff('matchstick', (.42, .30, .15), .8, dirt=.2); stuff('striker', (.045, .022, .016), .95, grain=('cast', 30, .4))


@prop('SM_Matches', 512, cam=(30, 38), tag='matches', fit=.9)
def matches():
    """a matchbox pushed half open, three left"""
    im, p = paint('matchbox', 540, 350, (190, 44, 26)); p.ellipse((170, 30, 370, 230), fill=(230, 196, 110)); p.polygon([(270, 60), (225, 170), (315, 170)], fill=(190, 44, 26)); p.rectangle((250, 170, 290, 215), fill=(190, 44, 26)); middle(p, (270, 285), 'LIGHTHOUSE', font('oswald', 70), (240, 224, 180)); done('matchbox', im)
    L_, W, H = 5.3, 3.5, 1.35; extrude(rect(-W / 2, 0, W / 2, H, .05).difference(rect(-W / 2 + .06, .06, W / 2 - .06, H - .06, .02)), L_, 'cardboard', .02, 0, 'x', 0); sheet(lambda s, t: (W * .5 * 0 - L_ / 2 + L_ * t, W / 2 - W * s, H + .012) if False else (-L_ / 2 + L_ * t * 1.0, W / 2 - W * s, H + .012), 'matchbox', u=(0, 1)); [box((0, s * (W / 2 + .012), H / 2), (L_, .02, H - .3), 'striker', .005) for s in (1, -1)]
    x = -2.4; box((x, 0, .12), (L_ - .1, W - .2, .06), 'cardboard', .01); [box((x, s * (W / 2 - .14), .62), (L_ - .1, .06, 1.0), 'cardboard', .01) for s in (1, -1)]; [box((x + s * (L_ / 2 - .08), 0, .62), (.06, W - .2, 1.0), 'cardboard', .01) for s in (1, -1)]
    for i, (y, a) in enumerate(((-.7, 3), (0, -2), (.6, 7))): c = Vector((-2.5, y, .28)); d = Vector((cos(math.radians(a)), sin(math.radians(a)), 0)); f = [box((0, 0, 0), (4.3, .2, .2), 'matchstick', .02)]; lay(f, c, (0, 0, a)); lathe([(0, 0), (.17, .1), (.19, .35), (0, .6)], c - d * 1.85, -d, 'waxred', 12, cap=False)


stuff('jumpred', (.32, .020, .015), .45, dirt=.4, scratch=.3); stuff('jumpblack', (.020, .020, .021), .45, dirt=.4)


@prop('SM_Jumper_Cables', 1024, cam=(22, 38), tag='cables', fit=.9)
def jumper():
    """starting cables in a coil, a clamp on each end"""
    def clamp(at, rot, m):
        with made() as L:
            for s in (1, -1): strap([(-7, s * .35, 0), (-3, s * 1.1, 0), (1, s * .9, 0), (8.5, s * 2.1, 0)], 1.5, 'zinc' if False else 'copper', (0, 0, 1), .14, 2); strap([(1, s * 1.1, 0), (8.8, s * 2.35, 0)], 1.7, m, (0, 0, 1), .3, .5); [cyl((-6.6 + i * .8, s * .3, 0), (-6.6 + i * .8, -s * .06, 0), .3, 'copper', 4, .02, .05) for i in range(5)]
            cyl((1, 0, -1.0), (1, 0, 1.0), .9, 'zinc', 16, .1)
        lay(L, at, rot)
    r = np.random.default_rng(2)
    for q, m in ((0, 'jumpred'), (1, 'jumpblack')):
        P = [(16 * cos(t) * (1 - .015 * t) + .8 * q, 13 * sin(t) * (1 - .015 * t) + .5 * q, .55 + .28 * t * .9 + .5 * q + .25 * sin(3 * t)) for t in np.linspace(q * .4, T * 3.2, 80)]; a = Vector(P[0]); b = Vector(P[-1]); s = 1 if q else -1; tube([a + Vector((6 + 3 * q, -13 + 6 * q, 0)), a + Vector((3, -6, 0))] + P + [b + Vector((-7, 5 * s, -1)), b + Vector((-16, 9 * s, -4.4))], .5, m, .5, 8)
        clamp(tuple(a + Vector((8.6 + 3 * q, -20 + 6 * q, .6))), (0, 0, 100 + 14 * q), m); e = b + Vector((-24, 11 * s, 0)); clamp((e.x, e.y, 1.0), (0, 0, 12 * -s), m)
