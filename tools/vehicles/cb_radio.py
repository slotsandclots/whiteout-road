"""The bus's two-way radio and its microphone, seen from a hand's breadth away. No real maker's set or name.

Modelled eight times too big, because the wear in weather.py is made for things the size of a truck; bake.py brings it back with SCALE. Lengths below are real centimetres.
Groups: radio (front to -X, the origin in the middle under the bracket), handset (the origin at the upper end of the cord, hanging down), and the snow on each.
"""
from kit import *
from shapely import affinity
import weather
weather.TABLE.update({
    'case':    ((.040, .041, .042), .50, 0, 0, 1.0, .55, .35, .9), 'face':  ((.016, .016, .017), .42, 0, 0, .7, 0, .30, .35), 'bezel': ((.46, .46, .45), .30, .9, 0, .2, .35, .45, .10),
    'knob':    ((.020, .020, .021), .48, 0, 0, .3, 0, .35, .3), 'capalu': ((.50, .50, .49), .30, .95, 0, 0, .1, .4, .1), 'window': ((.006, .008, .007), .10, 0, 0, 0, 0, .12, 0),
    'digit':   ((.030, .012, .009), .25, 0, 0, 0, 0, 0, 0), 'letters': ((.42, .41, .37), .55, 0, 0, .9, 0, .35, 0), 'dial': ((.48, .44, .32), .6, 0, 0, 0, 0, .25, .1),
    'mic':     ((.024, .024, .026), .46, 0, 0, .22, 0, .40, .5), 'cord': ((.013, .013, .014), .55, 0, 0, 0, 0, .35, .3), 'label': ((.12, .010, .012), .35, 0, 0, .3, 0, .35, .1), 'ink': ((.03, .03, .06), .7, 0, 0, 0, 0, .1, 0), 'hole': ((.003, .003, .003), .95, 0, 0, 0, 0, 0, 0)})
SCALE = .125; FOLDER = 'CbRadio'; WHEELS = {}; WHEELSETS = (); PAINT = (.04, .041, .042); SEAMS = (); SPRAY = (); LOW = .35; CHIP = (.26, .26, .25); SCRATCH = .8
SETS = {'CbRadio': (['radio'], 1024), 'CbHandset': (['handset'], 1024)}
PARTS = {'SM_Cb_Radio': ['CbRadio'], 'SM_Cb_Handset': ['CbHandset']}; TRANS = 'SM_Cb_Radio'; SNOW = {'radiosnow': 'SM_Cb_Radio', 'handsnow': 'SM_Cb_Handset'}
k = .08                                 # one real centimetre
F = -8.0                                # the face of the set
Z0, Z1 = 1.1, 6.6                       # the case, above its bracket
VIEWS = {'q': ((-2.3, 1.15, 1.05), (-.30, .02, .26), 50), 'front': ((-2.6, 0, .42), (0, 0, .28), 50), 'close': ((-1.45, -.55, .55), (-.62, -.10, .30), 50), 'back': ((2.2, -1.3, 1.2), (0, 0, .25), 48),
         'mic': ((-3.0, 5.0, -2.9), (0, 4, -3.0), 60), 'cord': ((-6.8, 6.4, -1.6), (0, 4, -1.7), 55), 'micback': ((3.0, 2.6, -2.5), (0, 4, -2.8), 60)}
MOVE = {'SM_Cb_Handset': (0, -4.0, 0)}; LAMPS = []; GLOW = []; CABIN = (-.9, .1, .9)


def grp(n): GROUP[0] = n
def sc(g, x=k): return affinity.scale(g, x, k, origin=(0, 0))
def C(*p): return tuple(a * k for a in p)
def b(c, s, m, r=.1, rot=(0, 0, 0), seg=3): return box(C(*c), C(*s), m, r * k, rot, seg)
def front(x, off=0): return lambda u, v: C(x - off, -u, v)          # u to the right as you look at the set
def turn(prof, y, z, m, n=40, x=F): return lathe([(r * k, h * k) for r, h in prof], C(x, -y, z), (-1, 0, 0), m, n, cap=False)
def word(s, size, u, v, m='letters', x=F): return text(s, size * k, m, lambda a, c: (x * k - .0016, -u * k - a, v * k + c))


def knob(u, v, r, h, turned, ribs=30, skirt=True):
    """a ribbed knob with a metal cap and a line that shows where it points"""
    if skirt: turn([(0, 0), (r * 1.28, 0), (r * 1.28, .10), (r * 1.15, .22), (0, .22)], u, v, 'knob')
    n = ribs * 4; P = [(1.0, .20), (.98, h * .55), (.93, h - .10), (.87, h), (.80, h)]; V = []; Q = []
    for i in range(n):
        a = 2 * math.pi * i / n; g = (1, 1, .93, .93)[i % 4]
        for j, (q, e) in enumerate(P): w = r * q * (g if j < 3 else 1); V.append(C(F - e, -(u + w * math.sin(a)), v + w * math.cos(a)))
    m = len(P); Q = [(i * m + j, i * m + j + 1, (i + 1) % n * m + j + 1, (i + 1) % n * m + j) for i in range(n) for j in range(m - 1)]; add(V, Q, 'knob')
    turn([(r * .82, h - .03), (r * .80, h + .03), (r * .72, h + .05), (r * .30, h + .02), (0, h + .015)], u, v, 'capalu')
    a = math.radians(turned); c = Vector(C(F - h - .045, -(u + r * .50 * math.sin(a)), v + r * .50 * math.cos(a))); box(c, C(.05, r * .10, r * .52), 'digit' if r < .8 else 'face', .002, (turned, 0, 0))


def screw(at, axis, r=.26, slot=30):
    a = Vector(axis); lathe([(0, .10 * k), (r * .55 * k, .10 * k), (r * .9 * k, .06 * k), (r * k, 0)], C(*at), axis, 'bezel', 20, cap=False)
    u, v, d = basis(a); c = Vector(C(*at)) + d * .098 * k; t = math.radians(slot)
    for q in (0, math.pi / 2):
        w = u * math.cos(t + q) + v * math.sin(t + q); s = d.cross(w); e = r * .52 * k; h = .035 * k; add([c + w * e + s * h, c - w * e + s * h, c - w * e - s * h, c + w * e - s * h], [(0, 1, 2, 3)], 'hole'); 


def radio():
    grp('radio'); zc = (Z0 + Z1) / 2; H = Z1 - Z0
    # the case: two bent sheets, the upper one over the lower
    b((.35, 0, zc), (15.3, 18.4, H - .25), 'case', .28); b((.55, 0, Z1 - 1.55), (14.7, 18.66, 3.2), 'case', .30)
    # vents in the lid, sunk between raised lips
    for i in range(11):
        for s in (1, -1): x = -3.6 + i * .95; y = s * 4.3; b((x, y, Z1 + .045), (.26, 6.2, .05), 'hole', .02); b((x - .20, y, Z1 + .06), (.12, 6.5, .12), 'case', .05)
    # front: metal frame, dark plate, a brushed strip with the lettering
    A = rect(-9.5, Z0 - .12, 9.5, Z1 + .12, .45); I = rect(-9.05, Z0 + .33, 9.05, Z1 - .33, .25); f = lambda x: (lambda u, v: (x * k, -u, v))
    panel(sc(A.difference(I)), f(F - .30), .9 * k, 'bezel', .12 * k, .05); panel(sc(I.buffer(.03)), f(F), .3 * k, 'face', .01 * k, .06)
    # microphone socket with its nut and plug
    turn([(0, .02), (.95, .02), (.95, .16), (.80, .28), (.80, .55), (.72, .62), (.66, .62)], -7.75, 2.75, 'bezel'); turn([(0, .60), (.66, .60)], -7.75, 2.75, 'hole')
    turn([(.70, .50), (.76, .56), (.76, 1.5), (.70, 1.6), (.55, 1.65), (.50, 2.3), (.42, 2.4), (.22, 2.4)], -7.75, 2.75, 'bezel')
    for i in range(16): a = 2 * math.pi * i / 16; b((F - 1.05, 7.75 + .77 * math.sin(a), 2.75 + .77 * math.cos(a)), (.8, .10, .07), 'bezel', .03, (math.degrees(a) * -1, 0, 0), 1)
    tube([C(F - 2.3, 7.75, 2.75), C(F - 3.2, 7.75, 2.7), C(F - 4.0, 7.9, 1.8), C(F - 3.9, 8.3, .55), C(F - 2.6, 9.2, .22), C(F - .5, 10.2, .20)], .20 * k, 'cord', .9 * k, 12)
    word('MIC', .42, -7.75, 4.15); word('VOL', .42, -4.95, 1.72); word('SQ', .42, -2.35, 1.72)
    knob(-4.95, 2.95, .72, 1.15, -60); knob(-2.35, 2.95, .72, 1.15, 25)
    for u in (-4.95, -2.35):
        for d in range(-140, 141, 35): a = math.radians(d); b((F - .012, -(u + 1.09 * math.sin(a)), 2.95 + 1.09 * math.cos(a)), (.03, .055, .20), 'letters', .004, (d, 0, 0), 1)
    # signal meter: a pale scale behind a window
    b((F - .05, 5.2, 5.05), (.35, 4.3, 1.75), 'bezel', .10); b((F - .20, 5.2, 5.05), (.12, 3.9, 1.38), 'dial', .04)
    for i in range(9): a = math.radians(-44 + i * 11); b((F - .268, 5.2 - 2.1 * math.sin(a), 3.62 + 2.0 * math.cos(a)), (.01, .05, .26 if i % 2 == 0 else .16), 'ink', .001, (math.degrees(a), 0, 0), 1)
    b((F - .27, 5.2 + .62, 5.02), (.012, .045, 1.35), 'digit', .001, (-24, 0, 0), 1); word('S', .30, -6.7, 4.68, 'ink', F - .265); word('9', .30, -4.6, 4.62, 'ink', F - .265)
    # channel window: dark, the two figures only just there
    b((F - .10, .15, 4.95), (.45, 3.5, 2.0), 'bezel', .12); b((F - .27, .15, 4.95), (.16, 3.0, 1.55), 'window', .05); word('CHANNEL', .34, -.15, 3.62)
    seg = {'1': 'bc', '9': 'abcdfg'}; S_ = {'a': (0, .46, 1), 'g': (0, 0, 1), 'd': (0, -.46, 1), 'f': (-.27, .23, 0), 'b': (.27, .23, 0), 'e': (-.27, -.23, 0), 'c': (.27, -.23, 0)}
    for ch, cx in (('1', -.62), ('9', .38)):
        for q in seg[ch]: x, z, flat = S_[q]; b((F - .352, -(cx + x + z * .10), 4.95 + z), (.006, *((.40, .09) if flat else (.09, .38))), 'digit', .001, seg=1)
    # the lamp: a small round lens in a ring
    turn([(0, .02), (.44, .02), (.44, .20), (.38, .28), (.31, .28), (.31, .10)], 2.75, 5.30, 'bezel', 36); turn([(.31, .12), (.30, .30), (.22, .42), (.10, .475), (0, .485)], 2.75, 5.30, 'lamp', 36); word('TX', .34, 2.75, 4.42)
    # two toggle switches, one up and one down
    for u, up, w in ((.55, 1, 'PA'), (2.75, -1, 'NB')):
        turn([(0, .02), (.40, .02), (.40, .14), (.30, .20), (.26, .42), (.16, .44)], u, 2.75, 'bezel', 6); cyl(C(F - .3, -u, 2.75), C(F - 1.25, -u, 2.75 + up * .52), .115 * k, 'bezel', 16, .05 * k, .165 * k); word(w, .36, u, 1.72)
    # the big channel switch
    knob(6.55, 3.55, 1.55, 1.45, 48, 24)
    for d in range(-150, 151, 15): a = math.radians(d); b((F - .012, -(6.55 + 2.12 * math.sin(a)), 3.55 + 2.12 * math.cos(a)), (.03, .05, .24 if d % 45 == 0 else .13), 'letters', .004, (d, 0, 0), 1)
    # a stamped label that has come up at one end
    strip = sc(poly([(-3.6, 6.12), (2.9, 6.20), (2.95, 6.72), (-3.62, 6.64)], .01)); panel(strip, lambda u, v: C(F - .315 - .05 * max(0, u / k - 1.6) ** 2, -u / k, v / k), .02 * k, 'label', .004 * k, .02); text('ROAD CREW 19', .40 * k, 'letters', lambda a, c: C(F - .335 - .05 * max(0, a / k - .5 - 1.6) ** 2, -(a / k - .5), 6.42 + c / k))
    # bracket: a bent strap with a big screw on each side
    b((1.0, 0, .12), (5.4, 19.9, .24), 'case', .06)
    for s in (1, -1):
        ear = [(-1.7, .1), (3.7, .1), (3.0, 3.0), (2.0, 4.45), (.0, 4.45), (-1.0, 3.0)]; panel(sc(poly(ear, .3), -s * k), lambda u, v, s=s: (-s * u, s * 9.98 * k, v), .24 * k, 'case', .05 * k, .05)
        n = 60; c = (1.0, s * 9.98, 3.55); cyl(C(*c), C(1.0, s * 10.25, 3.55), .62 * k, 'bezel', 28, .05 * k); V = []
        R = [(.80, .25), (.86, .33), (.86, .95), (.78, 1.05), (.0, 1.05)]
        for i in range(n):
            a = 2 * math.pi * i / n; g = 1 if i % 4 < 2 else .90
            for r, h in R: V.append(C(1.0 + r * (g if .5 < r else 1) * math.cos(a), s * (9.98 + h), 3.55 + r * (g if .5 < r else 1) * math.sin(a)))
        m = len(R); add(V, [(i * m + j, i * m + j + 1, (i + 1) % n * m + j + 1, (i + 1) % n * m + j) for i in range(n) for j in range(m - 1)], 'knob')
        for x in (-5.8, 6.6): screw((x, s * 9.33, Z1 - 1.0), (0, s, 0), .30, 20 + 50 * x)
    for x, y in ((-.8, -7.5), (2.8, -7.5), (-.8, 7.5), (2.8, 7.5)): screw((x, y, .24), (0, 0, 1), .30, 40 * x)
    # behind: cooling fins, aerial socket, the leads
    for i in range(12): b((8.35, -5.8 + i * .62, zc + .1), (.9, .16, 4.2), 'case', .04)
    lathe([(.0, 0), (.62 * k, 0), (.62 * k, .8 * k), (.5 * k, .85 * k), (.5 * k, 1.5 * k), (0, 1.5 * k)], C(8.0, 6.6, zc + .8), (1, 0, 0), 'bezel', 24, cap=False)
    tube([C(9.3, 6.6, zc + .8), C(10.6, 6.6, zc + .7), C(11.2, 6.2, 1.2), C(11.4, 4.0, .3)], .26 * k, 'cord', 1.2 * k, 12); tube([C(7.9, 4.4, 2.2), C(9.4, 4.4, 2.1), C(10.2, 3.6, .6), C(10.4, 1.5, .22)], .17 * k, 'cord', .8 * k, 10)


Y0 = -MOVE['SM_Cb_Handset'][1]        # the handset is modelled beside the set and moved to its own origin when it is exported


def loft(rows, m, n=48, e=2.6, c=(0, 0)):
    """rounded boxes stacked along z: rows of (z, half width in y, half depth in x, shift in x)"""
    V = []; f = lambda a: math.copysign(abs(a) ** (2 / e), a)
    for z, w, d, q in rows:
        for i in range(n): a = 2 * math.pi * i / n; V.append(C(c[0] + q + d * f(math.cos(a)), c[1] + w * f(math.sin(a)), z))
    r = len(rows); return add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(r - 1) for i in range(n)] + [list(range(n)), [(r - 1) * n + i for i in range(n)]], m)


def handset():
    grp('handset'); old = set(bpy.data.objects)
    # the cord: stretched out at the top by its own weight, tight at the bottom
    P = [Vector(C(0, 0, 0)), Vector(C(0, 0, -1.4))]; turns = 58; per = 16; L = 30.0; N_ = turns * per
    for i in range(N_ + 1):
        t = i / N_; z = -1.8 - L * (t + .16 * math.sin(math.pi * t) * (1 - t)); a = 2 * math.pi * turns * t; r = .62 * min(1, i / per, (N_ - i) / per); P.append(Vector(C(r * math.cos(a), r * math.sin(a), z)))
    P += [Vector(C(0, 0, -32.3)), Vector(C(0, 0, -34.2))]; tube(P, .165 * k, 'cord', 0, 7)
    # sleeve where it goes into the shell
    top = -34.4; lathe([(.18 * k, 1.6 * k), (.30 * k, 1.55 * k)] + [q for i in range(6) for q in ((.36 * k + i * .02 * k, (1.35 - i * .24) * k), (.36 * k + i * .02 * k, (1.25 - i * .24) * k), (.27 * k + i * .02 * k, (1.23 - i * .24) * k), (.27 * k + i * .02 * k, (1.13 - i * .24) * k))] + [(.62 * k, -.2 * k)], C(0, 0, top), (0, 0, 1), 'cord', 24, cap=False)
    # the shell: a back half and a front half with a groove between, wide at the grille
    H = [(0, 1.1), (.12, 1.55), (.45, 1.95), (1.3, 2.28), (2.6, 2.42), (4.2, 2.62), (6.0, 2.95), (7.6, 3.08), (8.7, 2.95), (9.25, 2.55), (9.5, 1.95), (9.58, 1.4)]
    d = lambda h: 1.02 + .28 * min(1, h / 6) - .55 * max(0, .5 - h) - .6 * max(0, h - 9.0)
    from scipy.interpolate import PchipInterpolator; W = PchipInterpolator(*zip(*H)); hs = np.concatenate([.45 * np.linspace(0, 1, 9) ** 1.8, np.linspace(.6, 8.6, 26), 9.58 - .85 * np.linspace(1, 0, 13) ** 1.8]); loft([(top - h, float(W(h)), d(h), 0) for h in hs], 'mic', 96, 2.9)
    seam = [C(0, s * (float(W(h)) + .005), top - h) for s, r in ((1, 1), (-1, -1)) for h in np.linspace(.15, 9.5, 40)[::r]]; tube(seam, .045 * k, 'hole', 0, 5)
    fx = lambda h: -d(h) - .005
    # grille: a sunken oval with bars across
    G = [(top - 7.25 + 1.72 * math.sin(a), 2.15 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 41)[:-1]]; x = fx(7.2)
    ov = Polygon([(-y * k, z * k) for z, y in G]); f = lambda q: (lambda u, v: (q * k, -u, v))
    panel(ov.buffer(.22 * k).difference(ov), f(x - .13), .35 * k, 'mic', .06 * k, .03); panel(ov.buffer(.02), f(x - .015), .02 * k, 'hole', .001, .05, back=False)
    for i in range(9):
        z = top - 7.25 - 1.40 + i * .35; w = 2.15 * math.sqrt(max(0, 1 - ((z - top + 7.25) / 1.72) ** 2)); b((x - .08, 0, z), (.18, 2 * w, .15), 'mic', .05)
    # a plate with the maker's place left blank, two screws
    b((fx(3.4) - .02, 0, top - 3.3), (.10, 2.6, .85), 'capalu', .03); text('PUSH TO TALK', .27 * k, 'ink', lambda a, c: C(fx(3.4) - .082, -a / k, top - 3.3 + c / k))
    for s in (1, -1): screw((fx(1.2) + .02, s * 1.25, top - 1.35), (-1, 0, 0), .2, 25 * s)
    # push button on the side, ribbed, a little pressed in at one end
    B = loft([(-1.75, .22, .42, 0), (-1.62, .36, .55, 0), (1.62, .36, .55, 0), (1.75, .22, .42, 0)], 'knob', 32, 4); B.data.transform(Matrix.Translation(C(0, 2.72, top - 4.7)) @ Euler((math.radians(5), 0, 0)).to_matrix().to_4x4())
    for i in range(8): b((0, 3.07 + (i - 3.5) * -.034, top - 4.7 - 1.15 + i * .33), (.86, .12, .13), 'knob', .04)
    # the stud it hangs by, on the back
    lathe([(0, .75 * k), (.55 * k, .75 * k), (.62 * k, .66 * k), (.60 * k, .55 * k), (.34 * k, .48 * k), (.34 * k, .10 * k), (.75 * k, .05 * k), (.8 * k, 0)], C(d(3.6), 0, top - 3.6), (1, 0, 0), 'bezel', 28, cap=False)
    for y, h in ((1.5, 1.6), (-1.5, 1.6), (2.0, 8.1), (-2.0, 8.1)): screw((d(h) - .06, y, top - h), (1, 0, 0), .24, 33 * y)
    grp('handsnow')
    for i, (y, w, s) in enumerate(((.95, .75, 3), (-1.05, .62, 5))): drift(rough(Point(0, y * k).buffer(w * k), .02, 9, s), lambda u, v: (u, v, (top - .28 - .30 * (abs(v) / k - .5) ** 2 * .8) * k), h=.16 * k, step=.012, edge=.03, seed=s, lump=.8, soft=True)
    drift(sbox(-.42 * k, 2.75 * k, .42 * k, 3.05 * k).buffer(.03 * k), lambda u, v: (u, v, (top - 2.98) * k), h=.12 * k, step=.008, edge=.014, seed=8)
    for o in bpy.data.objects:
        if o not in old: o.data.transform(Matrix.Translation((0, Y0, 0)))


def grain(c, r, seed):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r); s = (1 + .5 * noise3((seed, 0, 0), 1.7), 1, .7)
    o = [tuple(Vector((v.co.x * s[0], v.co.y, v.co.z * s[2])) * (1 + .5 * noise3((v.co.x / r, v.co.y / r, seed), 1.3)) + c) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return o


def snow():
    """blown in through the broken windscreen: a dusting with holes in it, thicker in the corners"""
    grp('radiosnow'); lid = lambda u, v: (u, v, (Z1 + .06) * k)
    for x, y, r, s, h in ((-5.6, 5.2, 2.6, 1, .30), (-6.2, 1.0, 1.5, 2, .20), (1.0, -5.6, 3.1, 3, .34), (5.0, 1.5, 2.4, 4, .30), (-5.9, -5.8, 1.9, 6, .22), (5.8, 7.0, 1.6, 7, .26)):
        g = rough(Point(x * k, y * k).buffer(r * k), .15, 9, s).intersection(sbox(-7.8 * k, -9.2 * k, 7.8 * k, 9.2 * k)); drift(g, lid, h=h * k * .7, step=.016, edge=.09, seed=s, lump=1.2, soft=True)
    R = np.random.default_rng(4)
    for i in range(170):        # loose grains, thicker round the heaps
        c = ((-5.6, 5.2), (1, -5.6), (5, 1.5), (-5.9, -5.8), (-6.2, 1))[i % 5]; x, y = c[0] + R.normal() * 2.4, c[1] + R.normal() * 2.9
        if abs(x) < 7.4 and abs(y) < 8.9: q = R.uniform(.05, .13) * k; add(*grain(Vector(C(x, y, Z1 + .02)) + Vector((0, 0, q * .3)), q, i), 'snow')
    for i in range(46):         # and stuck to the front
        u, z = R.uniform(-8.8, 8.8), R.uniform(Z0 + .5, Z1 - .5); q = R.uniform(.03, .075) * k; add(*grain(Vector(C(F, -u, z)), q, i), 'snow')
    drift(rough(sbox(-1.5 * k, -9.3 * k, 3.4 * k, -9.0 * k).buffer(.2 * k), .01, 9, 3), lambda u, v: (u, v, .26 * k), h=.3 * k, step=.02, edge=.03, seed=2)
    for u, z, r, h in ((-4.95, 2.95 + .70, .4, .8), (6.55, 3.55 + 1.50, .75, 1.0)):          # on the knobs
        drift(sbox((F - h) * k, (-u - r * .8) * k, (F - .25) * k, (-u + r * .8) * k).buffer(.02 * k), lambda a, c, u=u, z=z, r=r: (a, c, (z + .02 - .5 * ((c / k + u) / (r * 1.5)) ** 2 * r) * k), h=.13 * k, step=.012, edge=.025, seed=int(z * 9), lump=.7)
    for y0, y1, s in ((-8.6, -4.2, 1), (3.6, 8.9, 2)): drift(rough(sbox((F - .28) * k, y0 * k, (F + .3) * k, y1 * k), .008, 12, s), lambda u, v: (u, v, (Z1 + .13) * k), h=.18 * k, step=.014, edge=.025, seed=s, lump=.8)


if __name__ == '__main__':
    from car import finish
    reset(); radio(); handset(); snow(); finish('cb_radio')
