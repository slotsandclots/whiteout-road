"""Snow that lies about in a storm. The wind blows towards +X, like in snow_trees.py; an origin is on the ground.
python3 snow_shapes.py, then look.py / bake.py like a vehicle.

SM_Drift_A, _B       wind-shaped drifts of 5 and 2.6 m: a long slope to the wind, a sharp crest, a steep side in the lee
SM_Drift_Tail        what a car keeps from the wind: origin at its lee side, 5.5 m long, 1.9 wide;  SM_Drift_TailS the same for a post or a bag, 1.7 m
SM_Bank_A, _B        a ploughed bank, 7.7 m, both ends alike so that one runs into the next. Origin at the edge of the road, the field on Unreal's +Y
SM_Plow_Edge         the low ridge a blade leaves beside its track, 7.7 m, both ends alike
SM_Cap_Roof_1 .. 3   snow on a roof, 2 x 2 m to be stretched, 5, 13 and 27 cm thick;  SM_Cap_Hood_1 .. 3 the same for a hood: origin at the foot of the windscreen
SM_Snow_Front        packed into the front of a car, 1.7 m wide, origin on the ground at the bumper;  SM_Snow_Arch in a wheel arch, origin at the hub, outside on Unreal's -Y
SM_Fence_Buried      5 m of field fence along X;  SM_Sign_Buried a warning sign, plastered;  SM_Marker_Buried a road marker
"""
from kit import *
import weather
weather.TABLE.update({'greywood': ((.135, .115, .095), .88, 0, 0, 0, 0, .55, 1.6), 'signyellow': ((.64, .36, .012), .42, 0, 0, .3, .12, .35, .1), 'wire': ((.16, .13, .11), .6, .6, 0, 0, .9, .4, .3), 'galv': ((.36, .37, .38), .5, .7, 0, .2, .45, .8, .3)})
FOLDER = 'SnowShapes'; WHEELS = {}; WHEELSETS = (); PAINT = (.64, .36, .012); SEAMS = (); SPRAY = (); LOW = .5; FLAT = True; LAMPS = []; GLOW = []; CABIN = (0, 0, -20); GAMESNOW = 4        # one picture of the game's own ground snow every 4 m
SETS = {'BuriedFence': (['fence'], 1024), 'BuriedSign': (['sign'], 1024), 'BuriedPost': (['post'], 512)}
PARTS = {'SM_Fence_Buried': ['BuriedFence'], 'SM_Sign_Buried': ['BuriedSign'], 'SM_Marker_Buried': ['BuriedPost']}; TRANS = 'SM_Sign_Buried'
SNOW = {'fencesnow': 'SM_Fence_Buried', 'signsnow': 'SM_Sign_Buried', 'postsnow': 'SM_Marker_Buried'}; T = 7.7


PLACE = {'SM_Drift_A': (0, 0), 'SM_Drift_B': (0, 4), 'SM_Drift_Tail': (6, 0), 'SM_Drift_TailS': (6, 4), 'SM_Cap_Roof_1': (0, 8), 'SM_Cap_Roof_2': (3, 8), 'SM_Cap_Roof_3': (6, 8), 'SM_Cap_Hood_1': (0, 11), 'SM_Cap_Hood_2': (3, 11), 'SM_Cap_Hood_3': (6, 11),
         'SM_Snow_Front': (9.5, 8), 'SM_Snow_Arch': (9.5, 11), 'SM_Bank_A': (0, -8), 'SM_Bank_B': (T, -8), 'SM_Plow_Edge': (0, -5.5), 'SM_Fence_Buried': (0, -14), 'SM_Sign_Buried': (6, -14), 'SM_Marker_Buried': (9, -14)}        # set out in rows to look at; MOVE brings each back to its own origin
MOVE = {k: (-x, -y, 0) for k, (x, y) in PLACE.items()}; SNOW.update({k.lower(): k for k in PLACE if 'Buried' not in k})


def at(name): GROUP[0] = name.lower(); return PLACE[name]


def field(o, x0, x1, y0, y1, step, f, low=-.05, place=None, m='snow'):
    """snow as a height over a flat piece; what is under the ground is left out"""
    nx, ny = max(2, round((x1 - x0) / step)), max(2, round((y1 - y0) / step)); V, H, F = [], [], []
    for i in range(nx + 1):
        for j in range(ny + 1): x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; h = max(low, f(x, y)); H.append(h); V.append(place(x, y, h) if place else (o[0] + x, o[1] + y, h))
    for i in range(nx):
        for j in range(ny):
            q = (i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1)
            if max(H[k] for k in q) > low: F.append(q)
    return add(V, F, m, fix=False)


def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def grain(x, y, s=0): return .020 * noise3((x * .8, y * 3.2, s), 1.6, 5) + .010 * noise3((x * 1.2, y * 4, s), 4.5, 6)        # the wind combs it along X
def ringed(x, y, s, seed): a = 2 * math.pi * x / T; r = T / (2 * math.pi); return noise3((math.cos(a) * r, math.sin(a) * r, y), s, seed)        # noise that comes back to itself after 7.7 m


def dune(L, W, H, seed, crest=.68):
    def f(x, y):
        v = 2 * y / W; bend = .20 * L * v * v; xx = (x + bend * .9) / L + .5 + .06 * noise3((x, y, seed), .9, seed); e = max(0, 1 - v * v * (1 + .4 * noise3((x, 0, seed), .8, seed + 1)))
        up = ss(0, crest, xx) ** 1.15; down = min(1, max(0, 1 - (xx - crest) / .15))
        return H * up * down * e ** .8 * (1 + .18 * noise3((x, y, seed), 1.1, seed + 2)) + grain(x, y, seed) * min(1, e * 2) - .03
    return f


def tail(L, W, H, seed):
    """two ridges that start at the corners and close behind it"""
    def f(x, y):
        t = min(1, x / L); w = W * .5 * (1.06 - .62 * t); v = y / w; ridge = math.exp(-((abs(v) - .62 * (1 - t) ** 1.3) / .56) ** 2); hollow = 1 - .40 * math.exp(-(t / .16) ** 2) * math.exp(-(v / .55) ** 2)
        return H * (1 - t) ** 1.25 * ss(-.03, .05, t) * ridge * hollow * (1 - ss(.8, 1.5, abs(v))) * (1 + .22 * noise3((x, y, seed), 1.4 / max(.4, W * .6), seed)) + grain(x, y, seed) * (1 - ss(.7, 1.2, abs(v))) * (1 - ss(.8, 1, t)) - .025
    return f


def clods(o, n, seed, y0, y1, h, big=.16):
    """broken lumps, pushed there by a blade"""
    import wreck_bits as wb; R = np.random.default_rng(seed)
    for i in range(n):
        x, y = R.uniform(-T / 2 + .25, T / 2 - .25), R.uniform(y0, y1); s = big * R.uniform(.22, 1) ** 1.6; wb.lump((o[0] + x, o[1] + y, max(0, h(x, y)) - s * .32), (s, s * R.uniform(.7, 1), s * .8), seed * 90 + i, 'snow', 2 if s < .10 else 3, 9)


def bank(o, seed, H, n):
    def f(x, y):
        v = -y / 2.6; l = 1 + .30 * ringed(x, y, .55, seed) + .20 * ringed(x, y * 1.3, 1.5, seed + 1); foot = .10 * ringed(x, 0, .9, seed + 2)
        rough_ = (.055 * ringed(x, y, 3.2, seed + 3) + .035 * ringed(x, y, 7, seed + 4)) * (1 - ss(.30, .55, v)); return H * l * ss(foot * .4, .27 + foot, v) ** .85 * (1 - ss(.40, 1, v)) + rough_ * ss(0, .1, v) + .014 * ringed(x, y * 3, 1.8, 9) * ss(.05, .3, v) * (1 - ss(.85, 1, v)) - .03 - .05 * (v < .012 or v > .995)
    field(o, -T / 2, T / 2, -2.6, 0, .07, f); clods(o, n, seed, -.62, .10, f, .20)


def edge(o):
    f = lambda x, y: .20 * (1 + .5 * ringed(x, y, 1.2, 31)) * math.exp(-((y + .28 + .06 * ringed(x, 0, .8, 32)) / .17) ** 2) + .05 * ringed(x, y, 5, 33) * math.exp(-((y + .28) / .22) ** 2) - .028
    field(o, -T / 2, T / 2, -.75, .2, .06, f); clods(o, 46, 4, -.5, .02, f, .11)


def cap(o, h, seed, x0=-1, x1=1, y=1, shape=None):
    """snow on a car: straight up at the rim, round on top, more of it broken away the thinner it is"""
    e = .05 + h * .75
    def f(u, v):
        n = noise3((u, v, seed), 2.2, seed) + .5 * noise3((u, v, seed), 6, seed + 1); d = min(u - x0, x1 - u, y - abs(v)) ; c = math.hypot(max(0, .36 - min(u - x0, x1 - u)), max(0, .36 - (y - abs(v)))); d = min(d, .36 - c) - (.06 + .075 * n) - .02
        if d <= 0: return d
        q = math.sqrt(max(0, 1 - (1 - min(1, d / e)) ** 2)); return h * q * (1 + .16 * noise3((u, v, seed), 1.1, seed + 2) + .10 * n * .4) * (shape(u, v) if shape else 1) + .5 * grain(u, v, seed)
    field(o, x0, x1, -y, y, .035, f, -.05)


def pressed(o):
    """packed into the front: thick low down, open patches where the lamps kept it warm"""
    def f(y, z):
        lamp = min(math.hypot((abs(y) - .62) / .19, (z - .66) / .13), 3); n = noise3((y, z, 0), 2.6, 41) + .5 * noise3((y, z, 0), 7, 42); d = min((.80 - abs(y)) * .8, .80 - z + .16 * n) - .07 * n - .02; d = min(d, (lamp - 1) * .15)
        apron = .30 * (1 - ss(0, .22, z)) ** 2 * ss(0, .4, .95 - abs(y))
        if d <= 0: return max(d * 1.8, apron * 1.2 - .10)
        return (.045 + .10 * (1 - ss(.0, .62, z)) + .05 * max(0, n)) * math.sqrt(max(0, 1 - (1 - min(1, d / .14)) ** 2)) * 1.25 + .30 * (1 - ss(0, .22, z)) ** 2 * ss(0, .4, .95 - abs(y))
    field(o, -.95, .95, -.04, 1.0, .03, f, -.20, lambda y, z, h: (o[0] + h, o[1] + y, z))


def arch(o):
    """a crust round the inside of a wheel arch, hanging lower behind the wheel"""
    n, k = 60, 9; V, F = [], []
    for i in range(n + 1):
        a = math.radians(-14 + 208 * i / n); t = i / n; th = (.045 + .05 * t + .035 * noise3((t * 9, 0, 0), 1, 51) + .02 * noise3((t * 9, 0, 0), 3, 52)) * math.sin(math.pi * min(1, max(0, t))) ** .35
        for j in range(k): b = math.pi * j / (k - 1); r = .415 - th * math.sin(b) * (1 + .3 * noise3((t * 14, j, 0), .8, 53)); V.append((o[0] + math.cos(a) * r, o[1] + .11 * math.cos(b), math.sin(a) * r))
    F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(k - 1)]; add(V, F, 'snow')


def on_top(p, q, w, h, seed):
    """a ridge of snow along a rail or a post top"""
    p, q = Vector(p), Vector(q); d = (q - p); L = d.length; d.normalize(); s = d.cross(Vector((0, 0, 1))).normalized(); n = max(4, int(L / .05)); V = []; k = 7
    for i in range(n + 1):
        t = i / n; a = h * max(0, .55 + .9 * noise3((t * L * 2, seed, 0), 1.2, seed)) * min(1, t * L / .06, (1 - t) * L / .06) ** .5; c = p + d * L * t
        for j in range(k): b = math.pi * j / (k - 1); V.append(c + s * w * math.cos(b) * (1.08 if a > .01 else .8) + Vector((0, 0, a * math.sin(b) ** .7 - .006)))
    add(V, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(k - 1)], 'snow')


def stick(a, b, w, t, m, seed):
    """a weathered board or post, never quite straight"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); P = []
    for i in range(9): u = i / 8; P.append(a.lerp(b, u) + Vector([noise3((u * 2, seed, c), 1.3, seed) * .018 for c in range(3)]))
    return sweep(P, [(-w, -t), (w, -t), (w, t), (-w, t)], m, up=tuple(s) if abs(d.z) > .9 else (0, 0, 1), smooth=False, bevel=.006)


def fence(o):
    X, Y = o; GROUP[0] = 'fence'; R = np.random.default_rng(6); tops = []
    for i, x in enumerate((-2.35, -.75, .85, 2.4)): l = (R.uniform(-.10, .14), R.uniform(-.07, .07)); h = (.98, .90, 1.02, .74)[i]; stick((X + x, Y, -.3), (X + x + l[0], Y + l[1], h), .055, .055, 'greywood', i); tops.append(Vector((X + x + l[0], Y + l[1], h)))
    def rail(i, j, za, zb, s): a, b = tops[i], tops[j]; stick((a.x - .10, a.y - .075, za), (b.x + .10, b.y - .075, zb), .016, .065, 'greywood', s); return (a.x - .08, a.y - .075, za + .065), (b.x + .08, b.y - .075, zb + .065)
    rails = [rail(0, 1, .82, .76, 11), rail(1, 2, .76, .84, 12), rail(0, 1, .46, .42, 13), rail(1, 2, .42, .45, 14)]; a, b = tops[2], tops[3]; stick((a.x - .1, a.y - .075, .84), (b.x - .15, b.y - .05, .12), .016, .065, 'greywood', 15); rails.append(((a.x, a.y - .075, .85), (b.x - .5, b.y - .06, .34)))        # one has come off
    GROUP[0] = 'fencesnow'
    for i, (p, q) in enumerate(rails): on_top(p, q, .022, .055, i + 1)
    for i, t in enumerate(tops): on_top(t - Vector((.058, 0, 0)), t + Vector((.058, 0, 0)), .06, .07, 20 + i); field((0, 0), -.055, .055, 0, t.z, .03, lambda y, z, i=i: .045 * (.5 + noise3((y * 3, z * 2, i), 1.6, 61)) * (1 - .4 * z), .002, lambda y, z, h, t=t: (t.x - .057 - h - (t.x - X - (-2.35, -.75, .85, 2.4)[i]) * (1 - z / t.z), t.y + y, z))
    def f(x, y):
        v = y / .95; e = max(0, 1 - v * v); post = max(math.exp(-(((x - (t.x - X) - .25) / .42) ** 2 + (y / .3) ** 2)) for t in tops); return (.22 + .16 * noise3((x, 0, 0), .7, 62) + .06 * noise3((x, y, 0), 2, 63)) * e * ss(2.75, 2.2, abs(x)) + .13 * post + grain(x, y) * e - .03
    field(o, -2.75, 2.75, -.95, .95, .07, f)


def leaning(o, a, b): R = Matrix.Rotation(a, 4, 'Y') @ Matrix.Rotation(b, 4, 'X'); return lambda x, y, z: tuple(Vector((o[0], o[1], 0)) + R @ Vector((x, y, z)))


def sign(o):
    """slippery road, half buried: the plate looks at whoever drives with the wind behind them"""
    GROUP[0] = 'sign'; P = leaning(o, math.radians(5), math.radians(-6)); old = set(bpy.data.objects); s = .43; c = 1.02
    box((.03, 0, .5), (.045, .045, 1.75), 'galv', .004); plate([(0, -s), (s, 0), (0, s), (-s, 0)], '-x', 0, .004, 'signyellow', .05, .0015)
    plate([(0, -s + .026), (s - .026, 0), (0, s - .026), (-s + .026, 0)], '-x', -.0006, .0008, 'markdark', .04, .0002); plate([(0, -s + .040), (s - .040, 0), (0, s - .040), (-s + .040, 0)], '-x', -.0012, .0008, 'signyellow', .034, .0002)
    for d in (1, -1):        # the wavy tracks
        q = [(d * .085 + .050 * math.sin(v * 21), v) for v in np.linspace(-.21, .0, 24)]; plate([(u - .012, v) for u, v in q] + [(u + .012, v) for u, v in q[::-1]], '-x', -.0020, .0008, 'markdark', .002, .0002)
    plate([(-.125, .02), (.125, .02), (.125, .105), (.090, .115), (.062, .185), (-.062, .185), (-.090, .115), (-.125, .105)], '-x', -.0020, .0008, 'markdark', .012, .0002, holes=[Polygon([(-.050, .118), (.050, .118), (.036, .165), (-.036, .165)])])
    new = [q for q in bpy.data.objects if q not in old]
    for q in new:
        if q.data.vertices and min(v.co.x for v in q.data.vertices) < .004 and len(new) and q is not new[0]: q.data.transform(Matrix.Translation((0, 0, c)))
        for v in q.data.vertices: v.co = P(*v.co)
    for z in (c - .2, c + .2): bolt(P(-.003, 0, z), (-1, 0, 0), .011, 'galv')
    GROUP[0] = 'signsnow'
    def stuck(y, z):
        d = (s - abs(y) - abs(z)) * .7; n = noise3((y, z, 3), 3.2, 71) + .5 * noise3((y, z, 3), 8, 72); g = d - .01; g = min(g, .10 * (n + .10 + 1.1 * (-z - .10) + .9 * y))
        return g * .5 if g <= 0 else .050 * math.sqrt(max(0, 1 - (1 - min(1, g / .06)) ** 2)) * (1 + .5 * n)
    k = math.sqrt(.5); q = s * k - .004; dia = lambda a, b: ((a - b) * k, (a + b) * k)        # laid out along the edges of the plate
    field(o, -q, q, -q, q, .015, lambda a, b: stuck(*dia(a, b)), -.004, lambda a, b, h: P(-.001 - h, dia(a, b)[0], c + dia(a, b)[1]))
    for a, b in (((0, 0, s), (0, s, 0)), ((0, 0, s), (0, -s, 0))): on_top(P(.0, a[1] * .97, c + a[2] * .97), P(.0, b[1] * .55 + a[1] * .45, c + b[2] * .55 + a[2] * .45), .016, .045, 7)
    field(o, -1.0, 1.7, -.75, .75, .05, lambda x, y: .34 * math.exp(-((x - .02) / (.38 if x < .02 else .75)) ** 2 - (y / .33) ** 2) * (1 + .3 * noise3((x, y, 0), 2.2, 73)) + grain(x, y) * ss(.75, .4, abs(y)) - .025)


def marker(o):
    GROUP[0] = 'post'; P = leaning(o, math.radians(7), math.radians(4)); old = set(bpy.data.objects)
    box((0, 0, .35), (.030, .095, 1.25), 'markwhite', .008); box((0, 0, .80), (.0312, .0962, .20), 'markdark', .008); box((-.0165, 0, .80), (.004, .050, .115), 'amberpaint', .002); box((0, 0, .982), (.031, .096, .02), 'markdark', .006)
    for q in [q for q in bpy.data.objects if q not in old]:
        for v in q.data.vertices: v.co = P(*v.co)
    GROUP[0] = 'postsnow'; on_top(P(-.014, 0, .99), P(.02, 0, .99), .05, .06, 9)
    field(o, -.045, .045, .0, .97, .015, lambda y, z: .035 * (noise3((y, z, 0), 4, 81) + .30 + .6 * (.45 - z)), .001, lambda y, z, h: P(-.014 - h, y, z)); field(o, -.7, 1.3, -.5, .5, .05, lambda x, y: .22 * math.exp(-((x - .02) / (.28 if x < .02 else .6)) ** 2 - (y / .24) ** 2) + grain(x, y) * ss(.5, .25, abs(y)) - .025)


def build():
    o = at('SM_Drift_A'); field(o, -2.9, 2.6, -1.5, 1.5, .07, dune(5.0, 2.7, .62, 1)); o = at('SM_Drift_B'); field(o, -1.7, 1.5, -.9, .9, .05, dune(2.6, 1.6, .34, 2))
    o = at('SM_Drift_Tail'); field(o, -.15, 5.6, -1.5, 1.5, .07, tail(5.5, 1.9, .62, 3)); o = at('SM_Drift_TailS'); field(o, -.06, 1.75, -.42, .42, .035, tail(1.7, .46, .24, 4))
    for i, h in enumerate((.055, .13, .27)): cap(at('SM_Cap_Roof_%d' % (i + 1)), h, 5 + i); cap(at('SM_Cap_Hood_%d' % (i + 1)), h, 8 + i, 0, 1.3, .75, lambda u, v: (.80 - .25 * u) + (.9 + .10 / max(.05, h)) * math.exp(-u / .16) * .5)
    pressed(at('SM_Snow_Front')); arch(at('SM_Snow_Arch')); bank(at('SM_Bank_A'), 21, .62, 60); bank(at('SM_Bank_B'), 24, .50, 45); edge(at('SM_Plow_Edge'))
    fence(PLACE['SM_Fence_Buried']); sign(PLACE['SM_Sign_Buried']); marker(PLACE['SM_Marker_Buried'])


VIEWS = {'all': ((-9, 2, 9), (4, 0, 0), 24), 'drift': ((-3.6, -3.6, 1.7), (.3, .4, .1), 30), 'tail': ((13, -4.0, 2.0), (8, .4, .1), 34), 'bank': ((-3.6, -5.6, 1.6), (3.5, -8.6, .1), 28), 'caps': ((-3.0, 4.4, 2.6), (3.4, 9.6, 0), 26), 'fence': ((-3.6, -10.8, 1.5), (.3, -14, .4), 32), 'sign': ((3.6, -13.2, 1.3), (6, -14, .75), 40), 'post': ((7.2, -13.1, 1.1), (9.1, -14, .45), 40), 'front': ((12.2, 9.9, 1.2), (9.5, 9.0, .3), 32)}
if __name__ == '__main__':
    from car import finish
    reset(); build(); finish('snow_shapes')
