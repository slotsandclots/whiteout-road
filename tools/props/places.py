"""For the places where a run can end: the cabin in the forest the held apartment house in the city, and the old train."""
from base import *
from items3 import split_log, strap
from shapely import affinity
from shapely.geometry import Polygon, LineString
import numpy as np
sin, cos, rad, T = math.sin, math.cos, math.radians, 2 * math.pi

stuff('drumblue', (.018, .085, .22), .42, grain=('cast', 5, .10), edge=((.13, .24, .38), .7, .6, 0), scratch=.8, dirt=.8, dust=.35, var=.2, radius=.25)
stuff('drumsteel', (.050, .085, .060), .55, .15, edge=((.20, .15, .11), .9, .5, .8), spots=((.115, .040, .014), .85), scratch=.7, dirt=.8, var=.35, radius=.25)
stuff('drumice', (.20, .30, .34), .10, grain=('cast', 9, .12), var=.5, dirt=0, spots=((.62, .68, .72), .45)); stuff('drumin', (.030, .050, .075), .7, dirt=.9, var=.3); stuff('brass', (.42, .27, .085), .38, 1, dirt=.7, var=.3)
stuff('bedsheet', (.60, .585, .54), .92, grain=('weave', 3, .15), dirt=.45, var=.12, spots=((.44, .40, .32), .30)); stuff('sheetword', (.60, .585, .54), .92, grain=('weave', 3, .15), dirt=.45, var=.12, spots=((.44, .40, .32), .30), image='roofsheet')
stuff('barkz', (.150, .100, .068), .95, grain=('wood_z', 1.3, 3.2), dirt=.9, var=.6, spots=((.27, .27, .23), .4), edge=((.24, .17, .12), .8, .95, 0), radius=.3); stuff('blocktop', (.36, .25, .14), .88, image='rings', dirt=.6, grain=('cast', 4, .5), var=.25)
stuff('oldash', (.27, .165, .080), .55, grain=('wood_x', 2.2, .4), edge=((.38, .28, .17), .6, .6, 0), dirt=.7, scratch=.5); stuff('rawhide', (.36, .25, .12), .60, dirt=.7, grain=('leather', 4, .3)); stuff('harness', (.085, .040, .018), .58, grain=('leather', 5, .3), dirt=.6, scratch=.5)
stuff('sledwood', (.185, .125, .075), .78, grain=('wood_x', 2.2, .9), edge=((.34, .27, .19), .8, .8, 0), dirt=.7, scratch=.5, var=.35, radius=.18); stuff('sledwoodz', (.185, .125, .075), .78, grain=('wood_z', 2.2, .9), edge=((.34, .27, .19), .8, .8, 0), dirt=.7, scratch=.5, var=.35, radius=.18)
stuff('beech', (.34, .195, .090), .42, grain=('wood_x', 2.2, .3), edge=((.44, .31, .18), .5, .5, 0), dirt=.7, scratch=.6, smudge=.6); stuff('sawred', (.36, .030, .018), .40, .1, edge=((.32, .30, .28), .9, .35, 1), spots=((.10, .034, .013), .4), scratch=.8, dirt=.5, radius=.12)


def drum(m, inside, cut):
    """a 55 gallon drum with its top cut out. cut: how uneven the cut is"""
    R = 29.2; ring_ = lambda z, h=2.6: [(R, z - h), (R + .9, z - h * .55), (R + 1.2, z), (R + .9, z + h * .55), (R, z + h)]
    out = [(0, 1.2), (R - 2.4, 1.2), (R - 2.0, 0), (R - .6, 0), (R - .1, .8), (R, 2.4)] + [(R, z) for z in (12, 22)] + ring_(30) + [(R, 45)] + ring_(59) + [(R, 72), (R, 80)]
    n = 96; r = np.random.default_rng(3); a = np.arange(n) * T / n; top = 87 + cut * (np.sin(a * 3 + 1) * .5 + np.sin(a * 7) * .3 + np.sin(a * 17 + 2) * .25)
    lathe(out, (0, 0, 0), (0, 0, 1), m, n, cap=False); V = []
    c = [(cos(t), sin(t)) for t in a]
    for q, z in ((R, None), (R, 0), (R - .2, .28), (R - .5, .12), (R - .5, -1)): V += [(q * x, q * y, 80 if z is None else top[i] + z) for i, (x, y) in enumerate(c)]
    add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)], m)
    V = [((R - .5) * x, (R - .5) * y, top[i] - 1) for i, (x, y) in enumerate(c)] + [((R - .5) * x, (R - .5) * y, 60) for x, y in c]; add(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], inside)
    k = 16; V = [(0, 0, 69.6)]; F = []          # the ice, bulged and cracked by the frost
    for j in range(1, k + 1):
        q = (R - .5) * j / k
        for i, (x, y) in enumerate(c): V.append((q * x, q * y, 69.6 - 1.8 * (j / k) ** 3 + .30 * noise3((q * x * .12, q * y * .12, 0), 1, 4) + (.9 * (j == k))))
    F += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, k) for i in range(n)]; add(V, F, 'drumice')
    # the tap near the bottom, towards -X
    cyl((-R + .4, 0, 9), (-R - 1.0, 0, 9), 2.3, 'brass', 6, .15); cyl((-R - 1, 0, 9), (-R - 6.5, 0, 9), 1.05, 'brass', 18, .15); cyl((-R - 5.6, 0, 9.4), (-R - 5.6, 0, 4.6), 1.05, 'brass', 18, .15, .9); cyl((-R - 3.2, 0, 9), (-R - 3.2, 0, 12.6), .75, 'brass', 14, .1); box((-R - 3.2, 0, 12.9), (1.3, 5.6, .7), 'brass', .3)


@prop('SM_Rain_Barrel', 1024, cam=(28, 30), ground='snow', tag='rain_barrel', fit=.88)
def rain_barrel(): drum('drumblue', 'drumin', .5)


@prop('SM_Rain_Barrel_Steel', 1024, cam=(-32, 30), ground='snow', tag='rain_barrel_b', fit=.88)
def rain_barrel_steel(): drum('drumsteel', 'drumin', 1.3)


def words_on_sheet():
    """WE ARE STILL HERE, with a wide brush and too much paint"""
    w, h = 2048, 1536; im, p = paint('roofsheet', w, h); r = np.random.default_rng(21); red = (112, 16, 12)
    G = {'W': [[(0, 0), (.22, 1), (.5, .35), (.78, 1), (1, 0)]], 'E': [[(.95, 0), (.05, 0), (.05, 1), (1, 1)], [(.05, .48), (.8, .48)]], 'A': [[(0, 1), (.5, 0), (1, 1)], [(.2, .66), (.8, .66)]], 'R': [[(.05, 1), (.05, 0), (.7, .02), (.92, .22), (.7, .46), (.05, .5)], [(.42, .5), (.98, 1)]],
         'S': [[(.95, .12), (.6, 0), (.15, .08), (.08, .3), (.5, .48), (.92, .66), (.85, .92), (.4, 1), (.02, .88)]], 'T': [[(0, 0), (1, .02)], [(.5, 0), (.5, 1)]], 'I': [[(.5, 0), (.5, 1)]], 'L': [[(.08, 0), (.08, 1), (.95, .98)]], 'H': [[(.05, 0), (.05, 1)], [(.95, 0), (.95, 1)], [(.05, .5), (.95, .48)]]}
    def stroke(P, wd):
        L = []
        for a, b in zip(P, P[1:]): n = max(2, int(math.dist(a, b) / 5)); L += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        for x, y in L:
            for k in range(9): d = (k - 4) / 4 * wd; q = wd * .22; j = r.uniform(-4, 4); p.ellipse((x + d * .75 + j - q, y + d * .55 + j - q, x + d * .75 + j + q, y + d * .55 + j + q), fill=(*red, 255))
        for _ in range(2):          # runs
            x, y = L[int(r.integers(len(L)))]; e = r.uniform(40, 190)
            for t in np.linspace(0, 1, 30): q = 7 * (1 - .45 * t); p.ellipse((x - q, y + e * t - q, x + q, y + e * t + q), fill=(*red, 255))
            p.ellipse((x - 8, y + e - 9, x + 8, y + e + 10), fill=(*red, 255))
    def line(s, x0, y0, cw, ch, gap, wd):
        x = x0
        for c in s:
            if c == ' ': x += cw * .7; continue
            k = cw * (.35 if c == 'I' else 1.2 if c == 'W' else 1); dy = r.uniform(-16, 16)
            for S in G[c]: stroke([(x + a * k + r.uniform(-6, 6), y0 + dy + b * ch + r.uniform(-6, 6)) for a, b in S], wd)
            x += k + gap
        return x
    line('WE ARE', 270, 190, 210, 330, 78, 30); line('STILL', 390, 630, 220, 320, 90, 30); line('HERE', 360, 1060, 250, 330, 92, 32)
    q = np.asarray(im).copy(); y, x = np.mgrid[0:h, 0:w]; n = np.random.default_rng(1).random((h // 6 + 1, w // 40 + 1)).repeat(6, 0).repeat(40, 1)[:h, :w]; q[..., 3] = (q[..., 3] * (.88 + .12 * n)).astype('uint8')          # thin where the brush ran dry
    from PIL import Image
    done('roofsheet', Image.fromarray(q))


@prop('SM_Roof_Sheet', 2048, cam=(16, 10), ground='snow', tag='roof_sheet', fit=.90)
def roof_sheet():
    """a bed sheet, 240 x 180 cm, tied at its top corners and its middle, its foot weighed down by a sewn-in broomstick. Reads from -X; the ties are at the top, y 122 and -122"""
    words_on_sheet(); W, H = 240, 180; Z = 196
    def f(s, t):
        y = 120 - W * s; d = 1 - t; sag = 5.5 * (1 - abs(cos(2 * math.pi * s)) ** .7) * (1 - d); e = min(1, d * 5 + .12); hold = 1 - max(0, (d - .72) / .28)
        x = (3.6 * sin(s * 19 + 1.4 * d) + 2.2 * sin(s * 41 + 2 - 2.5 * d) * (1 - .5 * d) + 3.0 * noise3((s * 3, d * 2, 1), 1, 5)) * e * hold - 7 * sin(math.pi * d) * (.6 + .4 * sin(3 * s + .6))
        for c in (0, .5, 1):          # creases that run out from the ties
            u, v = (s - c) * W, d * H; q = math.hypot(u, v) + 1; x += 1.7 * sin(math.atan2(v, u) * 11) * math.exp(-q / 34) * min(1, q / 8)
        return (x, y * (1 - .012 * sin(math.pi * d)), Z - H * d - sag)
    nu, nv = 110, 72; sheet(f, 'sheetword', nu, nv); back = sheet(lambda s, t: (f(1 - s, t)[0] + .22, *f(1 - s, t)[1:]), 'bedsheet', nu, nv)
    P = [f(s, 1) for s in np.linspace(0, 1, 60)]; tube([(x + .1, y, z) for x, y, z in P], .42, 'bedsheet', 0, 7); P = [f(s, 0) for s in np.linspace(0, 1, 40)]; m = np.mean([q[0] for q in P])
    for s in (0, 1): tube([(f(s, t)[0] + .1, *f(s, t)[1:]) for t in np.linspace(0, 1, 50)], .30, 'bedsheet', 0, 6)
    tube([(m + .1, y, P[0][2]) for y in (-129, 129)], 1.45, 'turnedwood', 0, 14); tube([(x + .1, y, z) for x, y, z in P], 1.75, 'bedsheet', 0, 12)
    for s, sy in ((0, 1), (.5, 0), (1, -1)):
        c = Vector(f(s, 1)) + Vector((0, -sy * 1.2, -.3)); tube([c + Vector((1.5 * cos(a), .9 * sin(a) + .3 * sin(3 * a), 1.3 * sin(a) + .2)) for a in np.linspace(0, T * .97, 22)], .5, 'cord', 0, 8); tube([c + Vector((0, 0, 1.0)), c + Vector((.4, sy * 2.2, 5)), c + Vector((.2, sy * 4.0, 11.5))], .45, 'cord', 1, 8)
        tube([c + Vector((-1.2, .5, 0)), c + Vector((-2.4, 1.3, -3)), c + Vector((-2.0, 1.0, -7))], .42, 'cord', 1, 7)
    tube([(.2, -140, 203.5), (.2, -124, 202.0), (.2, 0, 201.4), (.2, 124, 202.0), (.2, 140, 203.5)], .55, 'cord', 6, 9)


@prop('SM_Wood_Sled', 2048, cam=(38, 24), ground='snow', tag='wood_sled', fit=.88)
def wood_sled():
    """a home-made hauling sled, 150 x 60 cm, loaded with split logs. It is pulled towards -X"""
    r = np.random.default_rng(5); H = 24
    for s in (1, -1):
        y = s * 25; P = smooth_path([(74, y, 3.2), (-48, y, 3.2), (-66, y, 8), (-76, y, 20), (-77, y, 27)], 16, 10); sweep(P, [(-1.7, -3.0), (1.7, -3.0), (1.7, 3.0), (-1.7, 3.0)], 'sledwood', bevel=.35); sweep([p + Vector((0, 0, -3.05)) if p.x > -48 else p + (Vector((-.9, 0, -2.9)) if p.x > -60 else Vector((-3.05, 0, -.8))) for p in P[:-3]], [(-1.3, -.15), (1.3, -.15), (1.3, .15), (-1.3, .15)], 'trapiron')
        for x in (-44, 6, 56): box((x, y, 14), (6.5, 3.2, 17), 'sledwoodz', .35); box((x, y - s * 1.9, 9), (4.5, .5, 9), 'trapiron', .12); [bolt((x, y + s * 1.6, z), (0, s, 0), .8, 'trapiron') for z in (8, 18)]
        for x in (-44, 56): cyl((x, s * 28.4, 15), (x, s * 29.6, 62), 1.9, 'sledwoodz', 14, .3, 1.6); tube([(x + 2.4 * cos(a), s * 28.5 + 2.6 * sin(a), 20.5 + .5 * a / T) for a in np.linspace(0, 3 * T, 60)], .32, 'cord', 0, 6)
    for x in (-44, 6, 56): box((x, 0, 22.4 - .2), (7, 60, 3.4), 'sledwood', .4)
    for i, y in enumerate(np.linspace(-25.5, 25.5, 6)): box((2 + r.uniform(-2, 2), y, H + .9), (134, 8.6, 1.9), 'sledwood', .3, (0, 0, r.uniform(-.5, .5)))
    tube([(-76.5, -27.5, 25), (-76.5, 27.5, 25)], 1.6, 'sledwoodz', 0, 14)
    # three layers, two logs long; each lies in the dips of the one below
    z = H + 1.9; rows = [(-20.5, -10.2, 0, 10.4, 20.6), (-21, -10.8, -.2, 10.6, 21.2), (-15.5, -5, 5.6, 16), (-10, .6, 11)]
    for k, row in enumerate(rows):
        for x0 in (-22.5, 27):
            for y in row:
                w = r.uniform(2.0, 2.7) if r.random() < .8 else T; R = r.uniform(8.6, 9.8) if w < 4 else r.uniform(4.9, 5.4)
                with made() as L: split_log(r, y + r.uniform(-.5, .5), 0, R, r.uniform(42, 47), r.uniform(0, T), w, x0 + r.uniform(-2, 2))
                lay(L, (0, 0, z + k * 8.6 + .1 - min(v.co.z for o in L for v in o.data.vertices)))
    from shapely.geometry import MultiPoint
    for x in (-24, 29):          # tied down
        H_ = MultiPoint([(v.co.y, v.co.z) for o in bpy.data.objects if o.data.materials[0].name in ('bark', 'split') for v in o.data.vertices if abs(v.co.x - x) < 5]).convex_hull.union(rect(-26, 19, 26, 30, 1)).convex_hull.buffer(.45)
        tube([(x + .5 * sin(i * .7), a, b) for i, (a, b) in enumerate([*ring(H_.exterior, 2.0), ring(H_.exterior, 2.0)[0]])], .55, 'cord', 0, 8)
    tube([(-77, 22, 26), (-84, 20, 12), (-96, 14, 1.0), (-116, 9, .7), (-126, 0, .7), (-114, -9, .7), (-97, -15, .9), (-84, -20, 12), (-77, -22, 26)], .75, 'cord', 7, 10)
    for s in (1, -1): tube([(-76.5 + 2.2 * cos(a), s * 22 + .5 * a / T - .7, 25 + 2.2 * sin(a)) for a in np.linspace(0, 3 * T, 54)], .6, 'cord', 0, 7)


@prop('SM_Chopping_Block', 1024, cam=(30, 34), ground='snow', tag='chopping_block', fit=.86)
def chopping_block():
    """a round of spruce with the marks of an axe in it"""
    from PIL import Image
    n = 1024; y, x = np.mgrid[0:n, 0:n] / (n / 2) - 1; a = np.arctan2(y, x); q = np.hypot(x + .06, y - .04) * (1 + .03 * np.sin(3 * a) + .02 * np.sin(7 * a + 1)); g = .5 + .5 * np.sin(q * 150 + 6 * np.sin(q * 9)); dark = 1 - .32 * g ** 3 - .25 * np.clip((q - .80) / .15, 0, 1)
    c = np.array([176, 140, 100])[None, None] * dark[..., None]; r = np.random.default_rng(6)
    for t in (.4, 1.7, 2.6, 3.9, 5.1): d = np.abs(np.angle(np.exp(1j * (a - t - .05 * np.sin(q * 20))))) * q; c *= (1 - .75 * np.clip(1 - d / (.012 * (.3 + q)), 0, 1) * (q > .15))[..., None]
    IM = Image.fromarray(np.dstack([np.clip(c, 0, 255), np.full((n, n), 255)]).astype('uint8')); done('rings', IM)
    Rf = lambda t, z: 22.5 * (1 + .035 * sin(2 * t + .7) + .025 * sin(5 * t)) + .55 * noise3((cos(t) * 9, sin(t) * 9, z * .05), 1, 2) + .9 * abs(noise3((cos(t) * 17, sin(t) * 17, z * .07), 1, 7)) + 2.6 * max(0, 1 - z / 14) ** 2 * (.7 + .3 * sin(4 * t)); Z = np.linspace(0, 47, 26); m = 150
    cuts = [(r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(-.5, .5) + (1.3 if i % 4 == 0 else 0), r.uniform(4, 6.5), r.uniform(.8, 2.2)) for i in range(13)]
    def top(px, py):
        h = 47 + .035 * px + .25 * noise3((px * .1, py * .1, 0), 1, 3)
        for cx, cy, b, L, dp in cuts: u = (px - cx) * cos(b) + (py - cy) * sin(b); v = -(px - cx) * sin(b) + (py - cy) * cos(b); h -= dp * max(0, 1 - abs(v) / .55) * max(0, 1 - (u / L) ** 4)
        return h
    V = [(Rf(t, z) * cos(t), Rf(t, z) * sin(t), z if z < 47 else top(Rf(t, 47) * cos(t), Rf(t, 47) * sin(t)) - .5) for z in Z for t in np.arange(m) * T / m]; add(V, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(25) for i in range(m)], 'barkz')
    k = 44; V, Q = [], []
    for j in range(k + 1):
        for i in range(m): t = i * T / m; e = j / k; R = Rf(t, 47) * e; px, py = R * cos(t), R * sin(t); V.append((px, py, top(px, py) - .5 * (e > .97))); Q.append((.5 + .49 * e * cos(t), .5 + .49 * e * sin(t)))
    skin(V, [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m) for j in range(k) for i in range(m)], Q, 'blocktop')
    for i in range(9): a = r.uniform(0, T); d = r.uniform(27, 40); L = r.uniform(3, 8); box((d * cos(a), d * sin(a), .7), (L, r.uniform(1.2, 3), r.uniform(.5, 1.2)), 'split', .1, (r.uniform(-12, 12), r.uniform(-8, 8), r.uniform(0, 180)))


@prop('SM_Bow_Saw', 1024, cam=(70, 36), ground='wood', tag='bow_saw', fit=.86)
def bow_saw():
    """lying flat, 76 cm, teeth to -Y, the grip at +X"""
    P = smooth_path([(-37, -1, 1.2), (-37.5, 5, 1.2), (-31, 19, 1.2), (-12, 24.5, 1.2), (14, 24.5, 1.2), (31, 22, 1.2), (37.5, 12, 1.2), (37, -1, 1.2)], 9, 12); tube(P, 1.15, 'sawred', 0, 16)
    n = 74; X = np.linspace(-36.5, 36.5, n * 2 + 1); V = []          # one tooth is a centimetre, every sixth is a gap
    for z in (1.12, 1.28): V += [(x, -.4, z) for x in X] + [(x, -2.7 - (1.0 if i % 2 and i % 12 != 1 else 0), z) for i, x in enumerate(X)]
    k = len(X); F = [(k + i, k + i + 1, i + 1, i) for i in range(k - 1)]; F = [f[::-1] for f in F] + [tuple(v + 2 * k for v in f) for f in F] + [(k + i, 3 * k + i, 3 * k + i + 1, k + i + 1) for i in range(k - 1)] + [(i, i + 1, 2 * k + i + 1, 2 * k + i) for i in range(k - 1)]; add(V, F, 'bladesteel', smooth=False)
    for x in (-37, 37): box((x, -1.2, 1.2), (2.2, 4.4, 1.5), 'steelbit', .25); cyl((x, -1.6, .2), (x, -1.6, 2.6), .7, 'steelbit', 6, .1)
    p = [(33.0, 21.5, 1.2), (36.2, 17, 1.2), (38.0, 11, 1.2), (37.6, 6, 1.2)]; tube(p, 1.6, 'vinylgrip', 3, 16)


stuff('vinylgrip', (.018, .018, .019), .65, grain=('cast', 5, .4), dirt=.5, scratch=.4, smudge=.5)


@prop('SM_Claw_Hammer', 1024, cam=(66, 34), ground='wood', tag='hammer', fit=.86)
def claw_hammer():
    """lying on its side, 33 cm, its head to -X, the face to -Y"""
    H = [(-1.3, 0), (1.3, 0)]; n = 20; V = []; X = np.linspace(-13.5, 18, 26)
    for x in X:
        w = np.interp(x, [-13.5, -9, -2, 6, 13, 17, 18], [1.05, 1.1, .95, 1.35, 1.5, 1.6, 1.2]); h = np.interp(x, [-13.5, -9, -2, 6, 13, 17, 18], [.75, .8, .7, .95, 1.05, 1.1, .8]); V += [(x, w * cos(a), 1.55 + h * sin(a)) for a in np.arange(n) * T / n]
    add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::-1] for j in range(25) for i in range(n)] + [list(range(n)), [25 * n + i for i in range(n)][::-1]], 'oldash')
    box((-13, 0, 1.55), (2.7, 3.4, 2.6), 'bladesteel', .4, seg=3); lathe([(0, 0), (1.25, 0), (1.42, .18), (1.42, 1.5), (1.05, 2.1), (.95, 3.2), (1.15, 4.2)], (-13, -5.6, 1.55), (0, 1, 0), 'bladesteel', 32, cap=False)
    for s in (1, -1):          # the claw
        C = smooth_path([(-13.0, 1.2, 1.55 + s * .35), (-13.0, 3.6, 1.55 + s * .55), (-12.2, 5.9, 1.55 + s * .78), (-10.4, 8.0, 1.55 + s * .95)], 1.5, 8); m = len(C); V = []
        for i, c in enumerate(C): e = i / (m - 1); t = 1.0 * (1 - e) + .12; d = .62 * (1 - .15 * e); u = Vector((cos(.95 * e), -sin(.95 * e), 0)); V += [c + u * a + Vector((0, 0, b)) for a, b in ((-t, -d), (t, -d), (t, d), (-t, d))]
        add(V, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(m - 1) for j in range(4)] + [(3, 2, 1, 0), tuple((m - 1) * 4 + j for j in range(4))], 'bladesteel', bevel=.10)


@prop('SM_Hand_Plane', 1024, cam=(34, 30), ground='wood', tag='hand_plane', fit=.86)
def hand_plane():
    """a wooden jack plane, 38 cm, its nose to -X"""
    body = Polygon([(-19, 0), (19, 0), (19, 6.0), (18.4, 6.6), (3.2, 6.6), (-3.2, 1.0), (-4.2, 1.0), (-7.5, 6.6), (-18.4, 6.6), (-19, 6.0)]); full = Polygon([(-19, 0), (19, 0), (19, 6.0), (18.4, 6.6), (-18.4, 6.6), (-19, 6.0)])
    extrude(body, 5.0, 'beech', .12); [extrude(full, 1.0, 'beech', .22, at=s * 3.0) for s in (1, -1)]
    a = 42; [box((x, 0, 6.2 + z), (13.5, w, t), m, .06, (0, -a, 0)) for x, z, w, t, m in ((1.9, .8, 4.8, .35, 'bladesteel'), (1.0, 1.2, 4.6, .22, 'steelbit'))]
    box((-.6, 0, 5.8), (9.0, 4.7, 1.3), 'turnedwood', .3, (0, -a - 5, 0)); cyl((-1.3, -2.6, 5.3), (-1.3, 2.6, 5.3), .45, 'steelbit', 12, .05)
    extrude([(9.2, 6.4), (15.6, 6.4), (14.9, 8.4), (15.2, 11.2), (17.0, 14.0), (14.8, 15.2), (12.2, 14.2), (10.8, 11.2), (10.6, 8.6)], 2.4, 'turnedwood', .7, .8); lathe([(1.3, 0), (1.1, .8), (1.6, 2.0), (1.75, 2.9), (1.2, 3.7), (0, 3.95)], (-13, 0, 6.5), (0, 0, 1), 'turnedwood', 28, cap=False)


def snowshoe():
    out = smooth_path([(-52, 0, 0), (-49, 9, 0), (-32, 15.5, 0), (-6, 15, 0), (18, 8, 0), (34, 2.2, 0), (52, 1.3, 0)], 14, 12); up = lambda p: Vector((p.x, p.y, 1.1 + (max(0, -p.x - 28) / 24) ** 2 * 7)); A = [up(p) for p in out]; B = [Vector((p.x, -p.y, p.z)) for p in A]
    for P in (A, B): sweep(P, [(-.75, -.95), (.75, -.95), (.75, .95), (-.75, .95)], 'oldash', bevel=.25)
    inside = Polygon([(p.x, p.y) for p in A] + [(p.x, p.y) for p in B[::-1]]).buffer(-.3); z = lambda x: 1.1 + (max(0, -x - 28) / 24) ** 2 * 7
    for x in (-28, 14): w = inside.intersection(LineString([(x, -40), (x, 40)])).length; box((x, 0, 1.2), (2.6, w, 1.3), 'oldash', .25)
    hole = rect(-26, -5.5, -17, 5.5, 2)
    for lay_, (dx, dy) in enumerate(((1, .62), (1, -.62), (0, 1))):
        for c in np.arange(-90, 90, 3.4 if dx else 4.2):
            l = LineString([(c - 60 * dx, -60 * dy), (c + 60 * dx, 60 * dy)]).intersection(inside).difference(hole)
            for g in getattr(l, 'geoms', [l]):
                if g.length > 1.5: (x0, y0), (x1, y1) = g.coords[0], g.coords[-1]; k = max(1, int(g.length / 5)); tube([(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k, z(x0 + (x1 - x0) * i / k) + .10 * (lay_ - 1)) for i in range(k + 1)], .16, 'rawhide', 0, 4)
    tube([(p.x, p.y, 1.15) for p in [Vector((x, y, 0)) for x, y in ring(hole.exterior, 1.5)]] + [(ring(hole.exterior, 1.5)[0][0], ring(hole.exterior, 1.5)[0][1], 1.15)], .30, 'rawhide', 0, 6)
    strap([(-15, -7.5, 1.4), (-15.3, -6.6, 4.5), (-15.6, -3.2, 8.0), (-15.6, 0, 8.8), (-15.6, 3.2, 8.0), (-15.3, 6.6, 4.5), (-15, 7.5, 1.4)], 4.2, 'harness', (1, 0, 0), .35, 2); strap([(-14, 6.8, 3.4), (-4, 7.6, 4.6), (7, 5.0, 6.4), (10.5, 0, 6.8), (7, -5.0, 6.4), (-4, -7.6, 4.6), (-14, -6.8, 3.4)], 2.0, 'harness', (0, 0, 1), .3, 3); box((-1, 8.0, 5.0), (3.0, .5, 2.8), 'steelbit', .12)


@prop('SM_Snowshoes', 2048, cam=(62, 38), ground='snow', tag='snowshoes', fit=.88)
def snowshoes():
    """a pair, laid crosswise, tips to -X"""
    with made() as A: snowshoe()
    lay(A, (0, -13, 0), (0, 0, 6))
    with made() as B: snowshoe()
    lay(B, (4, 13, 0), (0, 0, -7))


# the train
stuff('drumred', (.15, .024, .014), .52, .1, edge=((.20, .16, .13), .9, .45, .8), spots=((.115, .040, .014), .75), scratch=.8, dirt=.8, var=.3, radius=.25); stuff('stencil', (.50, .47, .38), .75, var=.35, scratch=.6, dirt=.5); stuff('pumpgrey', (.10, .115, .12), .5, .2, edge=((.32, .31, .29), .9, .4, 1), spots=((.12, .042, .015), .4), scratch=.6, dirt=.8, radius=.1)
stuff('hoseblack', (.018, .017, .017), .78, dirt=.8, grain=('cast', 5, .4), scratch=.3); stuff('nickel', (.36, .34, .30), .34, 1, spots=((.16, .10, .05), .45), dirt=.7, scratch=.6, var=.3); stuff('forged', (.075, .060, .050), .60, .8, spots=((.15, .052, .016), .75), dirt=.7, edge=((.36, .32, .29), .8, .32, 1), grain=('cast', 4, .6), var=.35, radius=.12)


def closed_drum(m='drumred'):
    """a 55 gallon drum, shut: 88 cm high, 58 across. Its filler hole is at x -15, y 0, z 87"""
    R = 29.2; bead = lambda z, h=2.6: [(R, z - h), (R + .9, z - h * .55), (R + 1.2, z), (R + .9, z + h * .55), (R, z + h)]
    lathe([(0, 1.2), (R - 2.4, 1.2), (R - 2.0, 0), (R - .6, 0), (R - .1, .8), (R, 2.4), (R, 14)] + bead(30) + [(R, 45)] + bead(59) + [(R, 74), (R, 85.6), (R + .35, 86.4), (R + .35, 87.8), (R - .2, 88.2), (R - 1.0, 88.0), (R - 1.3, 86.4), (R - 2.6, 86.0), (R - 9, 86.3), (0, 86.6)], (0, 0, 0), (0, 0, 1), m, 96, cap=False)
    lathe([(3.4, -.3), (3.4, .8), (3.0, 1.1), (2.6, 1.1)], (-15, 0, 86.3), (0, 0, 1), 'steelbit', 28, cap=False); lathe([(2.2, -.3), (2.2, .9), (1.9, 1.2), (0, 1.2)], (17, 0, 86.3), (0, 0, 1), 'steelbit', 24, cap=False); box((17, 0, 87.6), (2.6, .6, .5), 'steelbit', .15)
    on = lambda u, z: ((R + .05) * cos(math.pi + u / R), (R + .05) * sin(math.pi + u / R), z)
    text('DIESEL', 8.6, 'stencil', lambda u, v: on(u, 44.5 + v), .03); text('A C L   ENGINE SHED', 2.9, 'stencil', lambda u, v: on(u, 36.8 + v), .03); text('NO FLAMES', 3.6, 'stencil', lambda u, v: on(u, 67 + v), .03)


@prop('SM_Fuel_Drum', 1024, cam=(24, 24), ground='snow', tag='fuel_drum', fit=.88)
def fuel_drum():
    closed_drum(); lathe([(2.7, -.2), (2.7, 1.3), (2.3, 1.7), (0, 1.7)], (-15, 0, 86.3), (0, 0, 1), 'steelbit', 24, cap=False); box((-15, 0, 88.1), (3.2, .6, .5), 'steelbit', .15)


def rotary_pump(low, crank=-38):
    """a pump that is cranked by hand, z 0 where it is screwed into a drum; low: how far its pipe reaches down. The spout looks to -X, the crank to -Y"""
    cyl((0, 0, -low), (0, 0, 7), 1.6, 'nickel', 24, .15); lathe([(2.0, -1.2), (3.6, -1.0), (3.9, 0), (3.9, 1.8), (3.4, 2.3), (1.8, 2.6)], (0, 0, .4), (0, 0, 1), 'pumpgrey', 6, cap=False); lathe([(2.6, 0), (2.6, 1.0), (1.7, 1.2)], (0, 0, 6.2), (0, 0, 1), 'pumpgrey', 28, cap=False)
    lathe([(0, -3.6), (2.0, -3.6), (2.3, -3.1), (6.6, -3.0), (7.6, -2.4), (7.6, 2.4), (6.6, 3.0), (0, 3.0)], (0, 0, 14.2), (0, -1, 0), 'pumpgrey', 64, cap=False)
    for i in range(6): a = i * T / 6 + .3; [cyl((6.2 * cos(a), s * 2.9, 14.2 + 6.2 * sin(a)), (6.2 * cos(a), s * 3.5, 14.2 + 6.2 * sin(a)), .62, 'steelbit', 6, .06) for s in (1, -1)]
    cyl((0, -3, 14.2), (0, -6.4, 14.2), 1.0, 'nickel', 18, .1); A = rad(crank); e = Vector((17 * cos(A), -6.0, 14.2 + 17 * sin(A))); sweep([Vector((0, -6.0, 14.2)), e], [(-.35, -1.1), (.35, -1.1), (.35, 1.1), (-.35, 1.1)], 'pumpgrey', up=(0, 1, 0), bevel=.12); lathe([(0, -.5), (1.6, -.5), (1.6, .5), (0, .5)], (0, -6.0, 14.2), (0, 1, 0), 'pumpgrey', 24, cap=False); cyl(e, e + Vector((0, -1.6, 0)), .55, 'nickel', 14, .05); lathe([(0, 0), (1.2, .1), (1.5, 1.2), (1.35, 4.5), (1.5, 8.0), (1.1, 8.8), (0, 9.0)], e + Vector((0, -1.4, 0)), (0, -1, 0), 'turnedwood', 24, cap=False)
    P = [(-4, 0, 17.8), (-12.5, 0, 18.4), (-15.6, 0, 15.2), (-15.9, 0, 9.0)]; tube(P, 1.55, 'nickel', 4, 20); lathe([(1.9, 0), (2.4, .2), (2.4, 2.2), (1.9, 2.4)], (-6.2, 0, 17.95), (-1, 0, .06), 'pumpgrey', 6, cap=False)


@prop('SM_Hand_Pump', 1024, cam=(40, 30), ground='wood', tag='hand_pump', fit=.88)
def hand_pump():
    """the pump by itself, lying down with a length of hose"""
    with made() as A: rotary_pump(48, 150)
    lay(A, (0, 0, 0), (0, 84.5, 0)); z = min(v.co.z for o in A for v in o.data.vertices); lay(A, (0, 0, .02 - z))
    P = [(-14 + 26 * cos(t) * (1 - .02 * t), 34 + 17 * sin(t) * (1 - .02 * t), 1.5 + .42 * t) for t in np.linspace(0, 2.3 * T, 90)]; tube(P, 1.35, 'hoseblack', 0, 14); a, b = Vector(P[-1]), Vector(P[-2]); d = (a - b).normalized(); cyl(a - d * 1, a + d * 5, 1.6, 'brass', 20, .15); a, b = Vector(P[0]), Vector(P[1]); d = (a - b).normalized(); cyl(a - d * 1, a + d * 5, 1.6, 'brass', 20, .15)


@prop('SM_Fuel_Drum_Pump', 2048, cam=(30, 20), ground='snow', tag='fuel_drum_pump', fit=.88)
def fuel_drum_pump():
    """the pump screwed into a drum, its hose hanging down and ending on the ground at -X"""
    closed_drum()
    with made() as A: rotary_pump(4)
    lay(A, (-15, 0, 87.0)); P = [(-30.9, 0, 97.5), (-31.5, 0, 90), (-35, 3, 70), (-37, 8, 40), (-37, 13, 14), (-40, 18, 3.2), (-52, 24, 1.5), (-66, 20, 1.5), (-70, 6, 1.5), (-60, -4, 1.5), (-52, -2, 1.5)]; Q = smooth_path([Vector(p) for p in P], 9, 9); tube(Q, 1.35, 'hoseblack', 0, 14); lathe([(1.75, 0), (1.95, .3), (1.95, 1.3), (1.75, 1.6)], (-30.9, 0, 95.2), (0, 0, 1), 'steelbit', 24, cap=False); a, b = Q[-1], Q[-2]; d = (a - b).normalized(); cyl(a - d, a + d * 6, 1.5, 'brass', 20, .15)


@prop('SM_Coupling_Pin', 1024, cam=(58, 34), ground='wood', tag='coupling_pin', fit=.88)
def coupling_pin():
    """a forged pin as long as a forearm, 38 cm: it holds two cars together. Its head to -X, a bit of chain on it"""
    lathe([(0, 0), (1.1, .1), (1.7, .9), (2.35, 3.2), (2.45, 5), (2.45, 27), (2.6, 28), (4.2, 28.4), (4.5, 29.0), (4.5, 31.2), (4.1, 31.8), (2.4, 32.1), (2.1, 32.6), (0, 32.8)], (19, 0, 2.5), (-1, 0, 0), 'forged', 56, cap=False)
    tube([(-13.4, 2.0, 2.5), (-17.4, 2.0, 2.6), (-19.6, 0, 2.7), (-17.4, -2.0, 2.6), (-13.4, -2.0, 2.5)], .80, 'forged', 2.0, 14)
    C = [(-19.6 - 2.9 * i + .5 * i, 1.2 * i * (1 + .22 * i), max(.75, 2.6 - 1.1 * i)) for i in range(9)]
    for i, (a, b) in enumerate(zip(C, C[1:])): c = (Vector(a) + Vector(b)) / 2; d = (Vector(b) - Vector(a)).normalized(); e = Vector((-d.y, d.x, 0)) if i % 2 else (Vector((0, 0, 1)) - d * d.z).normalized() * .8; tube([c + d * 2.35 * cos(t) + e * 1.25 * sin(t) for t in np.linspace(0, T, 25)], .42, 'forged', 0, 9)
    z = min(v.co.z for o in bpy.data.objects for v in o.data.vertices); lay(list(bpy.data.objects), (0, 0, -z))


@prop('SM_Conductor_Lantern', 1024, cam=(24, 12), ground='wood', tag='conductor_lantern', fit=.88)
def conductor_lantern():
    """a railwayman's lantern, burning: wire cage, short globe, a hoop big enough to hang on an arm"""
    lathe([(0, 0), (6.6, 0), (7.1, .3), (7.1, .9), (6.7, 1.2), (6.6, 5.0), (6.0, 5.8), (4.7, 6.2), (4.7, 6.9), (0, 6.9)], (0, 0, 0), (0, 0, 1), 'nickel', 64, cap=False); lathe([(4.2, 6.9), (4.7, 7.6), (5.2, 9.6), (5.1, 12.4), (4.4, 15.0), (3.9, 15.9)], (0, 0, 0), (0, 0, 1), 'glass', 64, cap=False)
    lathe([(4.0, 15.6), (5.6, 15.8), (5.8, 16.5), (5.0, 17.1), (4.3, 17.6), (4.1, 20.0), (5.0, 20.4), (4.9, 21.0), (3.6, 22.2), (1.2, 22.9), (0, 23.0)], (0, 0, 0), (0, 0, 1), 'nickel', 64, cap=False)
    for i in range(14): a = i * T / 14; box((4.24 * cos(a), 4.24 * sin(a), 18.9), (.16, .75, 1.0), 'blackhole', .05, (0, 0, math.degrees(a)))
    for i in range(6): a = i * T / 6 + .26; tube([(6.7 * cos(a), 6.7 * sin(a), 1.4), (6.9 * cos(a), 6.9 * sin(a), 7), (6.7 * cos(a), 6.7 * sin(a), 13), (5.6 * cos(a), 5.6 * sin(a), 16.3)], .20, 'steelbit', 3, 7)
    for z, r in ((7.6, 6.92), (11.6, 6.80)): tube([(r * cos(a), r * sin(a), z) for a in np.linspace(0, T, 49)], .20, 'steelbit', 0, 7)
    tube([(0, 5.9, 16.4), (0, 9.4, 21.5), (0, 9.6, 30), (0, 6.5, 36.0), (0, 0, 38.2), (0, -6.5, 36.0), (0, -9.6, 30), (0, -9.4, 21.5), (0, -5.9, 16.4)], .24, 'steelbit', 6, 9); text('A C L', 1.5, 'blackhole', lambda u, v: (-6.66 * cos(u / 6.6), -6.66 * sin(u / 6.6) , 3.1 + v), .01)
    box((0, 0, 7.4), (.35, 1.5, .9), 'wick', .05); lathe([(0, 0), (.5, .3), (.7, 1.1), (.5, 2.2), (.18, 3.3), (0, 3.8)], (0, 0, 7.7), (0, 0, 1), 'flame', 16, cap=False)
