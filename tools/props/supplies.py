"""What the car carries and what you find on a walk: tins, water, fuel, medicine, parts, blankets. The brands are made up."""
from finds import *

stuff('tinplate', (.44, .44, .43), .30, 1, spots=((.13, .045, .014), .45), dirt=.6, scratch=.5, edge=((.60, .60, .60), .4, .25, 1))
for n_ in ('beans', 'soup', 'peach', 'fish', 'coffee'): stuff('lab_' + n_, (.5, .45, .35), .55, image='lab_' + n_, dirt=.55, scratch=.45, edge=((.62, .58, .50), .5, .9, 0), var=.14, smudge=.35)
LABELS = {
    'beans': ((112, 24, 20), (236, 214, 160), 'HOLLOW PINE', 'BAKED BEANS', 'in tomato sauce', (188, 92, 34)),
    'soup': ((226, 214, 184), (24, 62, 40), 'AUNT CORA’S', 'CHICKEN NOODLE', 'soup, just add heat', (206, 162, 60)),
    'peach': ((206, 128, 44), (64, 24, 16), 'SUNVALE', 'PEACH HALVES', 'in heavy syrup', (232, 176, 84)),
    'fish': ((22, 48, 74), (224, 216, 190), 'PORT ANSEL', 'SMOKED HERRING', 'packed on the coast', (150, 160, 160)),
    'coffee': ((38, 24, 18), (222, 190, 120), 'LONG NIGHT', 'GROUND COFFEE', 'one pound', (150, 40, 26))}


def label(k, w=1024, h=420):
    if 'lab_' + k in IMAGES: return
    bg, fg, brand, what, small, spot = LABELS[k]; im, p = paint('lab_' + k, w, h, bg)
    for x in (w * .5, 0, w):                    # the front, and half of it again round the back
        if x == w * .5:
            p.ellipse([x - 215, 60, x + 215, 372], fill=fg); p.ellipse([x - 203, 72, x + 203, 360], fill=bg); f = font('rye', 58)
            while p.textlength(brand, font=f) > 350: f = font('rye', f.size - 2)
            middle(p, (x, 130), brand, f, fg); f = font('oswald', 64)
            while p.textlength(what, font=f) > 372: f = font('oswald', f.size - 2)
            p.rectangle([x - 225, 172, x + 225, 262], fill=fg); middle(p, (x, 215), what, f, bg); middle(p, (x, 306), small, font('serif', 28), fg)
    p.ellipse([w * .5 - 330, 230, w * .5 - 236, 324], fill=spot); p.ellipse([w * .5 + 236, 230, w * .5 + 330, 324], fill=spot)
    p.rectangle([0, 0, w, 22], fill=fg); p.rectangle([0, h - 22, w, h], fill=fg); x = 40; p.text((x, 44), 'INGREDIENTS', font=font('sans', 20), fill=fg)
    for i, q in enumerate(('Water, salt, sugar,', 'corn starch, spices.', 'Store in a dry place.', 'Do not use if dented.')): p.text((x, 74 + i * 24), q, font=font('plain', 18), fill=fg)
    p.rectangle([x, 200, x + 130, 300], fill=(230, 226, 214)); r = np.random.default_rng(3); q = x + 8
    while q < x + 120: b = int(r.integers(2, 6)); p.rectangle([q, 206, q + b, 284], fill=(16, 16, 16)); q += b + int(r.integers(2, 6))
    p.text((w - 150, 60), 'NET WT 15 OZ', font=font('sans', 19), fill=fg); done('lab_' + k, im)


def tin(k, r=3.75, h=11.0, dent=0, seed=1, ring=True):
    """a tin standing at the origin, its label to -X; returns its parts"""
    label(k)
    with made() as L:
        n = 72; out = lambda t: r - .06 - (.03 if .1 < t < .9 else 0); prof = [(0, .22), (r * .80, .22), (r * .86, .10), (r - .16, .10), (r - .13, 0), (r + .02, 0), (r + .06, .10), (r + .05, .26), (r - .06, .34)] + [(out(t), .34 + (h - .68) * t) for t in np.linspace(.02, .98, 16)] + [(r - .06, h - .34), (r + .05, h - .26), (r + .06, h - .10), (r + .02, h), (r - .13, h), (r - .16, h - .22), (r * .86, h - .22), (r * .82, h - .32), (r * .55, h - .32), (r * .53, h - .28), (0, h - .28)]
        lathe(prof, (0, 0, 0), (0, 0, 1), 'tinplate', n, cap=False); wrap(r - .035, .55, h - .55, 'lab_' + k, n=n).data; o = L_last(); 
        if ring: tube([(.95 * cos(a) - r * .42, .62 * sin(a), h - .16) for a in np.linspace(0, T, 21)], .10, 'tinplate', 0, 6); box((-r * .72, 0, h - .18), (.9, .75, .10), 'tinplate', .04); lathe([(.22, 0), (.20, .10), (0, .13)], (-r * .74, 0, h - .16), (0, 0, 1), 'tinplate', 14, cap=False)
    if dent:
        R = np.random.default_rng(seed); D = [(R.uniform(0, T), R.uniform(.2, .8) * h, R.uniform(1.0, 2.0), R.uniform(.12, .40) * dent) for _ in range(3)]
        for o in L:
            for v in o.data.vertices:
                c = v.co; q = math.hypot(c.x, c.y)
                if q < r * .9: continue
                for a, z, w, d in D: e = math.exp(-(((math.atan2(c.y, c.x) - a + math.pi) % T - math.pi) * r / w) ** 2 - ((c.z - z) / w) ** 2); f = 1 - d * e / q; c.x *= f; c.y *= f
    return L


def L_last(): return None


for k_ in ('beans', 'soup', 'peach'):
    def f_(k=k_):
        tin(k, dent=1, seed=len(k))
    prop('SM_Tin_' + k_.capitalize(), 512, cam=(16, 18), tag='food', fit=.9)(f_)


@prop('SM_Tin_Fish', 512, cam=(24, 30), tag='food', fit=.9)
def fish():
    label('fish'); w, h = 10.4, 6.2; S = rect(-w / 2, -h / 2, w / 2, h / 2, 1.5); panel(S, lambda u, v: (-v, u, 2.3), 1.15, 'tinplate', .18, .6, back=False); q = affinity.scale(S, 1, -1, origin=(0, 0)); panel(q, lambda u, v: (v, u, 0), 1.15, 'tinplate', .18, .6, back=False)
    top = rect(-w / 2 + .55, -h / 2 + .55, w / 2 - .55, h / 2 - .55, 1.1); o = panel(top, lambda u, v: (-v, u, 2.33), .03, 'lab_fish', .01, .8, back=False); u = o.data.uv_layers.new(name='L').data
    for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; u[l.index].uv = (.5 - c.y / 21, .5 + c.x / 6.0)
    c = ring(S.buffer(-.12).exterior, .5); tube([(-b, a, 2.33) for a, b in list(c) + [c[0]]], .12, 'tinplate', 0, 8)


@prop('SM_Tin_Coffee', 1024, cam=(16, 20), tag='food', fit=.9)
def coffee(): tin('coffee', 6.4, 14.0, .8, 4, ring=False); lathe([(0, 13.95), (6.45, 13.95), (6.62, 13.85), (6.66, 12.9), (6.55, 12.85), (6.5, 13.0)], (0, 0, 0), (0, 0, 1), 'capeplastic', 72, cap=False)


@prop('SM_Food_Pile', 2048, cam=(20, 22), ground='snow', tag='food', fit=.85)
def food_pile():
    """what one find of food looks like on a walk"""
    for k, at, yaw, d, s in (('beans', (0, 0), 14, .6, 2), ('soup', (1.5, 8.4), -24, 1, 5), ('peach', (7.6, 3.5), 40, .6, 7), ('beans', (8.2, 11.6), 95, .5, 9)): lay(tin(k, dent=d, seed=s), (*at, 0), (0, 0, yaw))
    lay(tin('soup', dent=1, seed=11), (3.6, 4.4, 11.0), (0, 0, 8)); L = tin('peach', dent=1, seed=13); lay(L, (0, 0, -5.5)); lay(L, (-9.5, 4.5, 3.78), (0, 90, 62))


stuff('petcap', (.03, .12, .36), .45, dirt=.4, grain=('cast', 12, .05)); stuff('lab_water', (.5, .6, .65), .35, image='lab_water', dirt=.3, scratch=.4, smudge=.4, var=.08); stuff('hdpe', (.56, .58, .56), .40, dirt=.35, scratch=.5, wax=.3, var=.08); stuff('lab_jug', (.5, .5, .5), .5, image='lab_water', dirt=.5, scratch=.4)


def water_label():
    if 'lab_water' in IMAGES: return
    im, p = paint('lab_water', 1024, 300, (206, 222, 226))
    for i in range(1024): h = 70 * abs(sin(i / 60)) + 42 * abs(sin(i / 23 + 1)); p.line([(i, 300), (i, 270 - h * .8)], fill=(34, 74, 112))
    p.rectangle([0, 0, 1024, 16], fill=(34, 74, 112)); middle(p, (512, 86), 'NORTH LAKE', font('oswald', 92), (20, 46, 84)); middle(p, (512, 158), 'natural spring water', font('serif', 34), (20, 46, 84)); done('lab_water', im)


def bottle(full=.93):
    """a litre and a half in thin plastic, a little frozen"""
    water_label(); P = [(0, .7), (1.6, .5), (2.6, .12), (3.3, 0), (3.85, .25), (4.1, .9), (4.12, 3.0), (3.95, 3.4), (4.12, 3.8), (4.12, 5.2), (3.95, 5.6), (4.1, 6.0), (4.0, 6.5), (4.0, 14.2), (4.1, 14.8), (3.95, 15.2), (4.1, 15.7), (4.05, 17.5), (3.6, 19.8), (2.7, 22.0), (1.75, 23.6), (1.45, 24.3), (1.42, 25.6)]
    with made() as L:
        o = lathe(P, (0, 0, 0), (0, 0, 1), 'glass', 48, cap=False)
        for v in o.data.vertices: q = .10 * noise3((v.co.x * .5, v.co.y * .5, v.co.z * .3), 1); v.co.x *= 1 + q * .35; v.co.y *= 1 + q * .35
        top = 25.0 * full; I = [(max(0, r - .16), z + .12) for r, z in P if z < top - .3]; Q = [q for q in P if q[1] >= 17.5]; r = float(np.interp(top, [z for _, z in Q], [r for r, _ in Q])) - .16 if top > 17.5 else I[-1][0]; lathe(I + [(r, top), (0, top)], (0, 0, 0), (0, 0, 1), 'water', 40, cap=False)
        wrap(4.10, 7.2, 13.6, 'lab_water', n=56); n = 48
        lathe([(1.75, 24.55), (1.75, 24.8), (1.5, 24.85)], (0, 0, 0), (0, 0, 1), 'petcap', 32, cap=False); V = []; H = [(24.95, 1), (26.2, 1), (26.45, .92), (26.5, .6)]
        for z, q in H:
            for i in range(n * 2): a = i * T / n / 2; V.append((1.62 * q * (1 if i % 2 else .965) * cos(a), 1.62 * q * (1 if i % 2 else .965) * sin(a), z))
        m = n * 2; add(V, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(3) for i in range(m)] + [[3 * m + i for i in range(m)]], 'petcap')
    return L


@prop('SM_Water_Bottle', 512, cam=(16, 14), tag='water', fit=.9)
def water(): bottle()


@prop('SM_Water_Pile', 1024, cam=(22, 20), ground='snow', tag='water', fit=.85)
def water_pile():
    lay(bottle(), (0, 0, 0), (0, 0, 15)); lay(bottle(.7), (3.5, 9.2, 0), (0, 0, -30)); L = bottle(.9); lay(L, (0, 0, -13)); lay(L, (-8.5, 5.5, 4.05), (90, 0, 25))


@prop('SM_Water_Jug', 1024, cam=(30, 18), tag='water', fit=.9)
def jug():
    """a gallon jug with a handle"""
    water_label(); n = 56; V = []; R = [(0, .3, 4), (.1, 5.6, 5), (.7, 7.0, 5), (1.6, 7.4, 5), (4, 7.4, 5), (4.5, 7.2, 5), (5, 7.4, 5), (13, 7.4, 5), (13.5, 7.2, 5), (14, 7.4, 5), (16.0, 7.2, 4.4), (18.5, 6.0, 3.4), (21, 4.1, 2.6), (22.8, 2.4, 2.1), (23.4, 1.9, 2), (24.6, 1.85, 2)]
    for z, r, e in R:
        for i in range(n): a = i * T / n; f = lambda q: math.copysign(abs(q) ** (2 / e), q); V.append((r * f(cos(a)), r * f(sin(a)), z))
    add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(R) - 1) for i in range(n)] + [list(range(n))[::-1]], 'hdpe'); tube([(4.2, 0, 15.5), (8.3, 0, 16.2), (8.0, 0, 21.0), (3.0, 0, 22.2), (1.5, 0, 22.3)], 1.0, 'hdpe', 2.6, 14)
    lathe([(2.35, 23.6), (2.35, 25.2), (2.15, 25.45), (0, 25.5)], (0, 0, 0), (0, 0, 1), 'petcap', 40, cap=False); sheet(lambda s, t: (-7.44, 5.2 - 10.4 * s, 6.2 + 5.6 * t), 'lab_jug', 1, 1, (.2, .8))


stuff('canred', (.32, .020, .014), .46, edge=((.24, .23, .22), .75, .4, .9), spots=((.10, .032, .012), .5), dirt=.65, scratch=.8, var=.22, radius=.14, grain=('cast', 5, .06)); stuff('stencil', (.55, .50, .40), .7, dirt=.3, scratch=.4); stuff('strapsteel', (.08, .08, .08), .5, .7, spots=((.11, .036, .013), .55), dirt=.5)
stuff('canolive', (.060, .066, .032), .55, edge=((.22, .21, .19), .7, .45, .8), spots=((.10, .032, .012), .55), dirt=.7, scratch=.6, var=.2, radius=.14)


def jerry(m='canred', word='GASOLINE'):
    """a pressed steel can, long along x, 34 x 15 x 44"""
    with made() as L:
        W, H, D = 33.0, 40.5, 14.6; S = poly([(-W / 2, 0), (W / 2, 0), (W / 2, H - 4), (W / 2 - 4, H), (-W / 2 + 6.5, H), (-W / 2, H - 6.5)], 2.2)
        def sink(u, v):
            x, z = u / (W / 2 - 5.2), (v - H * .47) / (H * .36); e = max(abs(x), abs(z)); q = min(abs(x - z), abs(x + z)); f = lambda t: t * t * (3 - 2 * t); edge = min(1, max(0, (1 - e) / .12)); return -.75 * f(max(0, 1 - q / .22)) * f(edge) - .28 * f(edge)
        for s in (1, -1): panel(affinity.scale(S, s, 1, origin=(0, 0)), lambda u, v, s=s: (s * u, -s * (D / 2 + sink(s * u, v)), v), D / 2 + .02, m, 1.3, 1.0, back=False)
        c = ring(S.buffer(.12).exterior, 1.4); tube([(a, 0, b) for a, b in list(c) + [c[0], c[1]]], .24, m, 0, 6)
        for y in (-3.6, 0, 3.6): tube([(-5.5, y, H - .4), (-4.0, y, H + 3.6), (9.5, y, H + 3.6), (11.0, y, H - .4)], .75, m, 1.8, 12)
        a = Vector((-W / 2 + 3.6, 0, H - 2.6)); d = Vector((-.62, 0, .78)); lathe([(2.9, 0), (2.9, 1.5), (2.4, 1.6), (2.4, 2.4), (2.75, 2.5), (2.75, 3.6), (2.5, 3.9), (0, 4.0)], a, d, 'strapsteel', 36, cap=False); q = a + d * 4.1
        for y in (1.2, -1.2): tube([a + Vector((2.6, y * 1.6, 1.0)), q + Vector((1.2, y, .5)), q + Vector((-1.2, y, -.4))], .28, 'strapsteel', .8, 8)
        box(q + Vector((-.3, 0, .1)), (3.0, 2.2, .5), 'strapsteel', .15, (0, -38, 0))
        for s in (1, -1): text(word, 3.6, 'stencil', lambda u, v, s=s: (s * u, -s * (D / 2 + sink(s * u, H * .87 + v) + .015), H * .87 + v))
    return L


@prop('SM_Fuel_Can', 1024, cam=(64, 16), ground='snow', tag='fuel', fit=.88)
def fuel(): jerry()


@prop('SM_Fuel_Can_Olive', 1024, cam=(64, 16), ground='snow', tag='fuel', fit=.88)
def fuel2(): jerry('canolive', 'FUEL')


stuff('medgreen', (.018, .13, .055), .42, dirt=.35, scratch=.7, var=.12); stuff('medred', (.30, .018, .016), .42, edge=((.42, .20, .17), .6, .6, 0), dirt=.55, scratch=.7, grain=('cast', 9, .10), var=.12); stuff('medwhite', (.62, .61, .57), .5, dirt=.45, scratch=.5, var=.1); stuff('latch', (.05, .05, .05), .45, scratch=.4); stuff('carton', (.60, .60, .56), .72, image='lab_med', dirt=.4, scratch=.2, grain=('paper', 10, .06), var=.06, edge=((.36, .33, .28), .6, .9, 0))


@prop('SM_Med_Case', 1024, cam=(28, 30), ground='snow', tag='med', fit=.88)
def med_case():
    """a hard first aid case, lying flat, its handle to -X"""
    for z0, z1 in ((0, 8.4), (8.7, 12.4)):
        h = z1 - z0; box((0, 0, z0 + h / 2), (24, 33, h), 'medred', 1.5, seg=4); box((0, 0, z0 + (h - .5 if z0 == 0 else .5)), (24.7, 33.7, .9), 'medred', .3)
    for x in (-7, 0, 7): box((x, 0, 12.45), (3.6, 27, .5), 'medred', .2) if x else None
    lathe([(0, .35), (6.3, .35), (6.6, .2), (6.7, 0)], (0, 0, 12.35), (0, 0, 1), 'medwhite', 64, cap=False); 
    k = 1.35; panel(Polygon([(-k, -4.4), (k, -4.4), (k, -k), (4.4, -k), (4.4, k), (k, k), (k, 4.4), (-k, 4.4), (-k, k), (-4.4, k), (-4.4, -k), (-k, -k)]), lambda u, v: (u, v, 12.85), .2, 'medgreen', .06, 2, back=False)
    for y in (-10.5, 10.5): box((-12.6, y, 8.6), (.9, 3.4, 4.2), 'latch', .3); box((-13.0, y, 9.3), (.6, 2.6, 1.6), 'latch', .2)
    tube([(-12.3, -5.4, 6.6), (-15.6, -5.0, 6.6), (-15.6, 5.0, 6.6), (-12.3, 5.4, 6.6)], .85, 'latch', 1.6, 14)
    for y in (-12, 12): cyl((12.5, y - 2, 8.55), (12.5, y + 2, 8.55), .45, 'latch', 14)


@prop('SM_Med_Box', 512, cam=(28, 26), tag='med', fit=.9)
def med_box():
    """a carton of tablets and a brown bottle on it: one unit of medicine on the car"""
    im, p = paint('lab_med', 512, 512, (224, 224, 214)); p.rectangle([0, 0, 512, 110], fill=(160, 24, 22)); p.rectangle([0, 380, 512, 400], fill=(160, 24, 22)); middle(p, (256, 56), 'AMOVEX 500', font('sans', 66), (236, 232, 220)); middle(p, (256, 180), 'amoxicillin', font('serif', 54), (40, 40, 44)); middle(p, (256, 250), '500 mg   24 capsules', font('plain', 38), (40, 40, 44)); middle(p, (256, 320), 'Rx only', font('sans', 34), (160, 24, 22)); middle(p, (256, 450), 'KEEP DRY', font('sans', 40), (40, 40, 44)); done('lab_med', im)
    x, y, z = 4.6, 6.4, 5.2; box((0, 0, z / 2), (2 * x, 2 * y, z), 'carton', .10)
    sheet(lambda s, t: (-x + 2 * x * t, y - 2 * y * s, z + .02), 'carton'); sheet(lambda s, t: (-x - .02, y - 2 * y * s, z * t), 'carton', v=(.35, 1)); sheet(lambda s, t: (-x + 2 * x * s, -y - .02, z * t), 'carton', v=(.35, 1)); sheet(lambda s, t: (x - 2 * x * s, y + .02, z * t), 'carton', v=(.35, 1))


stuff('cardboard', (.30, .19, .095), .88, dirt=.6, grain=('brush_z', 6, .25), edge=((.40, .29, .17), .8, .95, 0), var=.22, spots=((.14, .085, .045), .35), radius=.15); stuff('greasy', (.10, .095, .09), .45, .9, spots=((.12, .042, .015), .6), dirt=.9, edge=((.40, .39, .37), .5, .3, 1)); stuff('rustpipe', (.14, .055, .024), .85, .2, spots=((.05, .018, .008), .6), dirt=.5, grain=('cast', 4, .6)); stuff('copper', (.50, .20, .09), .35, 1, spots=((.07, .16, .12), .3), dirt=.6); stuff('hose', (.018, .018, .019), .7, dirt=.6, dust=.3)


def gear(r, t, n, m, at, rot, hole=.3):
    P = []
    for i in range(n):
        for q, w in ((-.32, .88), (-.18, 1), (.18, 1), (.32, .88)): a = (i + q) * T / n; P.append((r * w * cos(a), r * w * sin(a)))
    g = Polygon(P).difference(Point(0, 0).buffer(r * hole)); 
    for i in range(5): a = i * T / 5; g = g.difference(Point(r * .60 * cos(a), r * .60 * sin(a)).buffer(r * .13))
    with made() as L: extrude(g, t, m, .08, axis='z'); lathe([(r * hole, t * .9), (r * (hole + .14), t * .9), (r * (hole + .16), 0)], (0, 0, 0), (0, 0, 1), m, 28, cap=False)
    lay(L, at, rot)


def coil(r, h, turns, wire, m, at, rot):
    with made() as L: tube([(r * cos(a), r * sin(a), h * a / (T * turns)) for a in np.linspace(0, T * turns, int(turns * 20))], wire, m, 0, 8)
    lay(L, at, rot)


@prop('SM_Scrap_Box', 1024, cam=(30, 34), tag='scrap', fit=.88)
def scrap_box():
    """a parts box: the size of one unit on the roof, 24 x 20 x 12"""
    X, Y, H = 23, 19, 9.5; t = .35
    for s in (1, -1): box((s * X / 2, 0, H / 2), (t, Y, H), 'cardboard', .1); box((0, s * Y / 2, H / 2), (X, t, H), 'cardboard', .1)
    box((0, 0, .2), (X, Y, .4), 'cardboard', .1); text('PARTS', 4.2, 'latch', lambda a, c: (-X / 2 - .19, -a, 4.6 + c))
    gear(5.6, 1.4, 20, 'greasy', (-3.5, 3.2, 8.2), (14, -20, 0)); gear(3.2, 1.1, 13, 'greasy', (5.5, -4.6, 9.6), (-25, 12, 0)); coil(2.0, 9, 7, .32, 'greasy', (1.0, -7.0, 7.2), (0, 72, 20)); lathe([(0, 0), (2.7, 0), (2.8, .2), (2.8, 7.5), (2.5, 8), (1.2, 8.2), (1.2, 9.3), (0, 9.4)], (4.2, 3.4, 6.2), (.25, .7, .55), 'greasy', 32, cap=False)
    tube([(-9, -7, 7), (-4, -3, 10.5), (2, -.5, 11.0), (8, 5, 9.5), (9.5, 7.5, 6)], .75, 'hose', 3, 12); tube([(9, -8, 6.5), (6, 0, 9.0), (0, 7, 9.6), (-7, 7.5, 7)], .32, 'copper', 3, 10)
    r = np.random.default_rng(3)
    for i in range(26): p = (r.uniform(-9.5, 9.5), r.uniform(-7.5, 7.5), r.uniform(5.2, 6.8)); d = Vector(r.normal(size=3)); d.z *= .3; bolt(p, d, r.uniform(.5, .9), 'greasy'); cyl(p, Vector(p) + d.normalized() * -3, .28, 'greasy', 8, .03)
    box((0, 0, 4.6), (X - 1, Y - 1, 1), 'hose', .2)


@prop('SM_Scrap_Pile', 1024, cam=(25, 26), ground='snow', tag='scrap', fit=.84)
def scrap_pile():
    """parts lying in a heap on a walk"""
    lay_ = [((-26, 6, 2.2), (30, -6, 3.4), 2.1), ((-20, -10, 1.7), (24, 12, 5.5), 1.5)]
    for a, b, r in lay_: a, b = Vector(a), Vector(b); d = b - a; lathe([(r * .82, 0), (r, 0), (r, d.length), (r * .82, d.length), (r * .82, .0)], a, d, 'rustpipe', 28, cap=False)
    for e, r in ((Vector((-26, 6, 2.2)), 2.1),): lathe([(r * 1.32, 0), (r * 1.35, .3), (r * 1.35, 3.6), (r * 1.3, 3.9), (r, 3.9), (r, 0), (r * 1.32, 0)], e, (56, -12, 1.2), 'rustpipe', 8, cap=False)
    gear(9.5, 2.2, 28, 'greasy', (10, 13, 1.7), (3, 5, 20)); gear(6, 1.8, 18, 'greasy', (3, 12, 6.0), (32, -14, 0))
    with made() as L:            # an alternator
        lathe([(0, 0), (4.2, 0), (6.2, .6), (6.6, 1.6), (6.6, 4.2), (6.2, 4.4), (6.2, 7.0), (6.6, 7.2), (6.6, 9.4), (6.0, 10.6), (3, 11.2), (1.1, 11.3), (1.1, 12.2), (3.6, 12.3), (3.1, 13.0), (3.1, 13.6), (3.6, 14.3), (.9, 14.4), (.9, 15.4), (0, 15.4)], (0, 0, 0), (0, 0, 1), 'greasy', 48, cap=False)
        for i in range(12): a = i * T / 12; box((5.2 * cos(a), 5.2 * sin(a), 10.7), (2.0, .7, 1.2), 'hose', .15, (0, 0, math.degrees(a)))
        for a in (.4, 3.5): box((8.2 * cos(a), 8.2 * sin(a), 3), (5, 2.2, 2.0), 'greasy', .5, (0, 0, math.degrees(a)))
        coil(3.4, 2.2, 5, .22, 'copper', (0, 0, 4.7), (0, 0, 0))
    lay(L, (-6, -14, 7.4), (0, 74, -38)); lay(L, (0, 0, -min(v.co.z for o in L for v in o.data.vertices))); coil(2.8, 17, 9, .55, 'greasy', (-14, 13, 3.2), (0, 88, 60)); tube([(14, -13, .9), (22, -14, .9), (26, -6, 1.0), (20, -2, 1.6), (12, -6, 1.0), (13, -14, 2.2), (24, -12, 2.6)], .9, 'hose', 5, 12)
    for o in bpy.data.objects:        # nothing under the ground
        z = min(v.co.z for v in o.data.vertices)
        if z < 0 and o not in L: lay(o, (0, 0, -z))


stuff('crate', (.23, .135, .060), .82, grain=('wood_x', 1.6, .8), dirt=.7, edge=((.38, .27, .16), .7, .9, 0), var=.28, radius=.18); stuff('cratey', (.22, .125, .055), .82, grain=('wood_y', 1.6, .8), dirt=.7, edge=((.38, .27, .16), .7, .9, 0), var=.28, radius=.18); stuff('straw', (.36, .27, .12), .95, dirt=.8, grain=('wood_x', 5, 1.2)); stuff('burn', (.035, .020, .012), .9)


@prop('SM_Crate', 1024, cam=(35, 30), ground='snow', tag='item', fit=.86)
def crate():
    """a slatted box, its lid gone: something useful is in it"""
    X, Y, H = 44, 32, 24
    for s in (1, -1):
        for i in range(3): box((0, s * (Y / 2), 4.2 + i * 7.9), (X, 1.4, 7.1), 'crate', .22); box((s * (X / 2 + .7), 0, 4.2 + i * 7.9), (1.4, Y + 1.2, 7.1), 'cratey', .22)
        for q in (1, -1): box((s * (X / 2 - 1.3), q * (Y / 2 - 1.8), H / 2), (2.4, 2.4, H), 'crate', .2)
        for i in range(3):
            for q in (-1, 1): lathe([(0, .08), (.28, .05), (.36, 0)], (s * (X / 2 + 1.4), q * (Y / 2 - 1.8), 4.2 + i * 7.9), (s, 0, 0), 'rustpipe', 12, cap=False)
    for i in range(5): box((0, -12.8 + i * 6.4, .6), (X, 5.9, 1.2), 'crate', .2)
    text('PORT ANSEL', 4.0, 'burn', lambda a, c: (-X / 2 - 1.42, -a, 10.9 + c * .62)); r = np.random.default_rng(7)
    for i in range(420):
        x, y, a = r.uniform(-19, 19), r.uniform(-13, 13), r.uniform(0, T); L_ = r.uniform(4, 10); z = 12 + 2.6 * noise3((x * .12, y * .12, 0), 1) + r.uniform(0, 2.4); x1, y1 = np.clip(x + L_ * cos(a), -20.5, 20.5), np.clip(y + L_ * sin(a), -14.5, 14.5); tube([(x, y, z), ((x + x1) / 2, (y + y1) / 2, z + r.uniform(.2, 2.0)), (x1, y1, z + r.uniform(-1, .6))], .13, 'straw', 0, 3)
    box((0, 0, 11), (X - 3, Y - 3, 1.5), 'straw', .3)


for n_, c_ in (('woolred', (.17, .022, .018)), ('woolgrey', (.13, .13, .125)), ('woolcream', (.42, .37, .27)), ('woolblue', (.030, .050, .095))): stuff(n_, c_, .96, grain=('weave', 3.2, .9), dirt=.55, var=.2, reach=1.6)


def folded(w, d, layers, t, m, stripe, z0, seed):
    """a blanket folded over and over: the round folds to -X"""
    for i in range(layers):
        z = z0 + i * t; n, k = 40, 22; V = []; sec = 14
        for j in range(n + 1):
            y = -w / 2 + w * j / n; e = min(1, .93 + .07 * math.sqrt(max(0, 1 - (abs(2 * j / n - 1)) ** 10)))
            for q in range(k):
                a = q * T / k; f = lambda g, p: math.copysign(abs(g) ** p, g); x = d / 2 * f(cos(a), .22) * e + .35 * noise3((y * .13, i * 3, 0), 1, seed); h = t / 2 * f(sin(a), .75) * 1.03; V.append((x, y, z + t / 2 + h + .28 * noise3((x * .10, y * .10, i * .4), 1, seed) * (i + 1) / layers))
        cols = lambda j: stripe if stripe and (abs(j - 6) < 1.6 or abs(j - 34) < 1.6) else m; F = {}
        for j in range(n):
            for q in range(k): F.setdefault(cols(j + .5), []).append((j * k + q, j * k + (q + 1) % k, (j + 1) * k + (q + 1) % k, (j + 1) * k + q))
        for mm, ff in F.items(): add(V, ff, mm)
        add(V, [list(range(k))[::-1], [n * k + q for q in range(k)]], m)


@prop('SM_Blankets', 1024, cam=(24, 24), tag='blankets', fit=.86)
def blankets():
    """three wool blankets, folded, a strap round them"""
    folded(42, 30, 3, 2.2, 'woolgrey', 'woolred', 0, 1); folded(40, 29, 3, 2.2, 'woolcream', 'woolblue', 6.5, 4); folded(41, 28, 3, 2.0, 'woolred', None, 13.0, 8)
    P = smooth_path([(0, 0, -.05), (15.6, 0, -.05), (15.6, 0, 19.35), (-15.7, 0, 19.35), (-15.7, 0, -.05), (0, 0, -.05)], 1.6, 6)
    for y in (-11, 11): sweep([p + Vector((0, y, 0)) for p in P], [(-.14, -1.2), (.14, -1.2), (.14, 1.2), (-.14, 1.2)], 'strapleather', up=(0, 1, 0), bevel=.05); box((-4, y, 19.6), (3.6, 3.2, .4), 'penmetal', .12)


stuff('strapleather', (.10, .040, .016), .55, grain=('leather', 5, .25), edge=((.24, .12, .06), .8, .7, 0), dirt=.6, scratch=.4)
