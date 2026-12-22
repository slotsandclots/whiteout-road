"""The snowplow: an old county plow truck with a bonnet, a tipper body for sand, a spreader and a front blade. No real maker's shape or badge.

Groups (one mesh each): cab, chassis, wheel_f and wheel_r (made once, copied after baking), blade, trans (glass), snow.
The seats are where the game's people already sit: hips at 3.93, y -.67 / 0 / .67, z 2.07.
"""
from kit import *
RNG = np.random.default_rng(14)
WHEELS = {'wheel_f': [(5.40, 1.03)], 'wheel_r': [(-.33, 1.0), (-1.68, 1.0)]}        # left side; the right side is mirrored
HUB = .53
# texture sets: groups and size. Then the meshes the game loads and what goes into them
FOLDER = 'Plow'
SETS = {'PlowCab': (['cab'], 2048), 'PlowBody': (['chassis'], 2048), 'PlowBlade': (['blade'], 2048), 'PlowWheel': (['wheel_f', 'wheel_r'], 1024)}
WHEELSETS = ('PlowWheel',)
PARTS = {'SM_Plow_Truck': ['PlowCab', 'PlowBody', 'PlowWheel'], 'SM_Plow_Blade': ['PlowBlade']}
TRANS = 'SM_Plow_Trans'; SNOW = {'snow': 'SM_Plow_Snow', 'bladesnow': 'SM_Plow_BladeSnow'}


def grp(n): GROUP[0] = n


# ---------------------------------------------------------------- cab
def ysurf(z): return 1.10 - (.02 * ((2.2 - z) / .8) ** 2 if z < 2.2 else (z - 2.2) * .11)
def side(off=0): return lambda u, v: (-u, ysurf(v) + off, v)
def P2(pts, r=.03, holes=()): return poly([(-x, z) for x, z in pts], r, holes)
def wind(y, z, off=0): return (4.80 - (z - 2.2) * .463 + .05 * (1 - (y / 1.1) ** 2) + off, y, z)
def glazing(op, surf, m='glass', w=.02):
    """rubber round an opening and a pane in it"""
    panel(op.buffer(.012).difference(op.buffer(-w)), surf(.004), .02, 'rubber', .004, .1)
    grp('trans'); panel(op.buffer(-w + .006), surf(-.006), .006, m, .001, .15, back=False); grp('cab')


def cab():
    grp('cab')
    S = [(2.72, 1.35), (4.66, 1.35), (4.80, 1.62), (4.80, 2.2), (4.42, 3.03), (2.72, 3.03)]
    D = [(3.42, 1.42), (4.58, 1.42), (4.71, 1.66), (4.71, 2.2), (4.36, 2.955), (3.42, 2.955)]
    W = P2([(3.50, 2.27), (4.60, 2.27), (4.31, 2.89), (3.50, 2.89)], .05)
    Q = P2([(2.88, 2.32), (3.29, 2.32), (3.29, 2.86), (2.88, 2.86)], .05)
    dp = P2(D, .06)
    with both():
        panel(P2(S, .02).difference(dp.buffer(.007)).difference(Q), side(), .04, 'paint', .006, .09)
        panel(dp.difference(W), side(.004), .045, 'paint', .007, .07)
        panel(dp.buffer(.03).difference(dp.buffer(-.03)), side(-.045), .02, 'rubber', .003, .2)
        glazing(W, side); glazing(Q, side)
        # a pressed line under the window, hinges, handle
        sweep([(3.46, ysurf(2.08) + .004, 2.08), (4.68, ysurf(2.08) + .004, 2.08)], [(-.014, -.012), (.0, -.02), (.0, .02), (-.014, .012)][::-1], 'paint', bevel=.003)
        for z in (1.72, 2.12): cyl((4.725, ysurf(z) + .012, z - .06), (4.725, ysurf(z) + .012, z + .06), .013, 'steel', 12)
        box((3.52, ysurf(2.0) + .012, 1.985), (.13, .02, .07), 'steel', .006); tube([(3.47, ysurf(2) + .02, 2.0), (3.47, ysurf(2) + .05, 2.0), (3.57, ysurf(2) + .05, 2.0), (3.57, ysurf(2) + .02, 2.0)], .009, 'chrome', .015, 8)
        # grab rail behind the door
        tube([(3.35, 1.10, 1.75), (3.35, 1.17, 1.75), (3.35, 1.13, 2.75), (3.35, 1.05, 2.75)], .014, 'chrome', .04, 10)
        # west coast mirror on its frame
        for z in (2.32, 2.86): tube([(4.60, ysurf(z), z), (4.70, 1.34, z), (4.66, 1.40, z)], .010, 'steel', .04, 8)
        tube([(4.66, 1.40, 2.26), (4.66, 1.40, 2.92)], .012, 'steel')
        box((4.69, 1.40, 2.62), (.05, .19, .42), 'plastic', .018, (0, 0, -8), 3); box((4.662, 1.396, 2.62), (.004, .165, .39), 'mirror', .001, (0, 0, -8))
        box((4.68, 1.40, 2.30), (.045, .17, .15), 'plastic', .02, (0, 0, -8), 3)
        # inside of the door: card, armrest, crank
        panel(dp.buffer(-.05).difference(W.buffer(.045)), side(-.075), .012, 'vinyl', .004, .12)
        box((4.0, .985, 2.16), (.42, .075, .055), 'vinyl', .018, seg=3); box((3.62, .99, 2.02), (.10, .02, .03), 'chrome', .006)
        cyl((4.28, 1.02, 2.02), (4.28, .985, 2.02), .02, 'plastic'); tube([(4.28, .985, 2.02), (4.20, .975, 1.98), (4.20, .94, 1.98)], .007, 'chrome', .01, 8)
        # A pillar trim and sun visor
        tube([(4.755, 1.045, 2.2), (4.38, .955, 3.02)], .035, 'vinyl', n=8)
        box((4.30, .48, 2.965), (.20, .62, .018), 'vinyl', .008, (0, 14, 0))
        # corner posts close the back edge and the front edge
        tube([(2.735, 1.085, 1.36), (2.735, 1.09, 2.2), (2.735, .995, 3.05)], .022, 'paint', .1, 12)
        tube([(4.79, 1.085, 1.62), (4.79, 1.088, 2.2), (4.415, .998, 3.03)], .022, 'paint', .03, 12)
        # step tread and rubber mat under the door
        plate([(3.45, 1.02), (4.6, 1.02), (4.6, 1.12), (3.45, 1.12)], 'z', 1.352, .02, 'steel', .01)
    # front with the windscreen, cowl
    o = [(-1.10, 2.2), (1.10, 2.2), (1.012, 3.03), (-1.012, 3.03)]
    op = poly([(-.99, 2.285), (.99, 2.285), (.92, 2.935), (-.92, 2.935)], .07)
    panel(poly(o, .01).difference(op), lambda y, z: wind(y, z), .04, 'paint', .006, .09)
    glazing(op, lambda off: (lambda y, z: wind(y, z, off)))
    plate([(-1.09, 1.36), (1.09, 1.36), (1.09, 2.22), (-1.09, 2.22)], 'x', 4.80, .03, 'paint', .05)
    box((4.86, 0, 2.185), (.12, 1.75, .05), 'plastic', .015)          # wiper tray
    for y, s in ((.62, 1), (-.28, 1)):
        cyl((4.88, y, 2.19), (4.90, y, 2.24), .016, 'plastic')
        a, b = Vector(wind(y - .16, 2.62, .035)), Vector(wind(y - .30, 2.40, .03))
        tube([(4.90, y, 2.235), a], .007, 'plastic'); d = Vector(wind(y + .02, 2.86, .022)), Vector(wind(y - .34, 2.38, .022)); tube(d, .008, 'rubber')
    # back wall
    rw = rect(-.5, 2.32, .5, 2.82, .06)
    panel(rect(-1.09, 1.35, 1.09, 3.03, .02).difference(rw), lambda u, v: (2.72, -u, v), .04, 'paint', .006, .2)
    glazing(rw, lambda off: (lambda u, v: (2.72 - off, -u, v)))
    # roof: a flat dome with rounded edges
    V, F, n, k = [], [], 96, 9
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); sg = lambda a, e: math.copysign(abs(a) ** e, a)
        for j in range(k):
            f = math.pi / 2 * j / (k - 1); r = math.cos(f) ** .5 if j < k - 1 else 0
            y = 1.02 * sg(s, .16) * r; x = .875 * sg(c, .16) * r
            V.append((3.57 + x, y, 3.03 + .14 * math.sin(f) ** .75 + .012 * (1 - (y / 1.02) ** 2)))
    for i in range(n):
        for j in range(k - 1): F.append((i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1))
    add(V, F, 'paint')
    P = [V[i * k] for i in range(n)]; tube([Vector(p) + Vector((0, 0, .0)) for p in P + [P[0]]], .014, 'paint', 0.0001, 8)
    for y in (-.62, -.22, 0, .22, .62):
        z = 3.155 if abs(y) < .5 else 3.15
        box((4.25, y, z), (.12, .07, .035), 'plastic', .012); box((4.27, y, z + .02), (.09, .055, .03), 'amber', .013, seg=3)
    # outside visor over the screen
    V, F = [], []
    for i, y in enumerate(np.linspace(-.98, .98, 21)):
        c = .05 * (1 - (y / 1.1) ** 2)
        for x, z in ((4.40, 3.05), (4.52, 3.055), (4.64, 3.015), (4.70, 2.965), (4.695, 2.955), (4.63, 3.003), (4.52, 3.042), (4.40, 3.037)): V.append((x + c, y, z))
        if i: a = (i - 1) * 8; F += [(a + j, a + (j + 1) % 8, a + 8 + (j + 1) % 8, a + 8 + j) for j in range(8)]
    add(V, F + [tuple(range(8)), tuple(range(160, 168))], 'paint', bevel=0)
    # floor, headliner, back lining
    box((3.76, 0, 1.52), (2.04, 2.10, .06), 'plastic', .01); box((3.57, 0, 3.045), (1.62, 1.86, .03), 'liner', .012)
    plate([(-1.02, 1.55), (1.02, 1.55), (.94, 3.02), (-.94, 3.02)], 'x', 2.79, .02, 'liner', .02, holes=[rect(-.53, 2.29, .53, 2.85, .06)])
    with both(): panel(P2([(2.78, 1.56), (3.40, 1.56), (3.40, 3.0), (2.78, 3.0)], .02, [Q.buffer(.03)]), side(-.07), .012, 'liner', .003, .2)
    dash(); seats()


def dash():
    prof = [(4.79, 2.20), (4.60, 2.235), (4.52, 2.215), (4.485, 2.16), (4.50, 1.98), (4.56, 1.90), (4.79, 1.86)]
    V = [(x, y, z) for y in (-1.03, 1.03) for x, z in prof]; k = len(prof)
    add(V, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)] + [tuple(range(k)), tuple(range(k, 2 * k))], 'plastic', bevel=.012, seg=3, angle=20)
    # hooded cluster in front of the driver
    box((4.53, .67, 2.225), (.16, .52, .10), 'plastic', .03, (0, -8, 0), 3); box((4.462, .67, 2.20), (.02, .46, .13), 'gaugeplate', .01, (0, -8, 0))
    for y, z, r in ((.76, 2.205, .048), (.58, 2.205, .048), (.88, 2.225, .024), (.88, 2.17, .024), (.67, 2.235, .022), (.46, 2.225, .024), (.46, 2.17, .024)):
        lathe([(r, 0), (r + .006, .002), (r + .006, .012), (r, .012), (r - .002, .004), (0, .004)], (4.452, y, z), (-1, 0, .14), 'chrome', 24, cap=False)
        lathe([(0, .0055), (r - .003, .0055)], (4.452, y, z), (-1, 0, .14), 'gauge', 24, cap=False)
        a = 2.2 - r * 10; tube([(4.445, y, z), (4.445, y + math.cos(a) * r * .75, z + math.sin(a) * r * .75)], .0014, 'needle', n=4)
    # heater, radio, switches, CB set
    box((4.478, .12, 2.10), (.02, .34, .17), 'gaugeplate', .006, (0, 6, 0))
    box((4.468, .12, 2.14), (.02, .19, .055), 'plastic', .004, (0, 6, 0)); box((4.457, .12, 2.145), (.004, .10, .022), 'screen', .001, (0, 6, 0))
    for y in (.035, .205): cyl((4.46, y, 2.14), (4.445, y, 2.142), .011, 'chrome', 14)
    for i in range(7): box((4.462, -.01 + i * .043, 2.055), (.018, .018, .032), 'plastic', .003, (0, 6, 0)); 
    for i in (1, 4): box((4.453, -.01 + i * .043, 2.066), (.004, .010, .006), 'lampred' if i == 1 else 'amber', .001)
    for y in (-.45, -.86, .97):
        box((4.487, y, 2.13), (.012, .15, .075), 'gaugeplate', .004, (0, 6, 0))
        for i in range(4): box((4.48, y, 2.105 + i * .017), (.008, .135, .004), 'plastic', .001, (0, 25, 0))
    box((4.60, -.05, 2.275), (.16, .19, .055), 'plastic', .008); box((4.518, -.02, 2.278), (.004, .07, .025), 'screen', .001)
    tube([(4.515, -.10, 2.265), (4.46, -.13, 2.18), (4.44, -.16, 1.95), (4.47, -.22, 1.92), (4.475, -.28, 2.04)], .005, 'rubber', .06, 8); box((4.47, -.28, 2.08), (.03, .055, .085), 'plastic', .01, seg=3)
    # clipboard and gloves on the dash
    box((4.65, -.62, 2.238), (.16, .23, .006), 'gaugeplate', .002, (0, 10, 12)); box((4.65, -.62, 2.243), (.145, .21, .004), 'paper', .001, (0, 10, 12))
    # wheel, column, pedals, stalks
    c = Vector((4.36, .67, 2.33)); ax = Vector((-.80, 0, .60)).normalized(); u, v, d = basis(ax); R = .225; n = 48
    tube([c + (u * math.cos(a) + v * math.sin(a)) * R for a in np.arange(n + 1) * 2 * math.pi / n], .0145, 'plastic', .0001, 10)
    for a in (0, math.pi, -math.pi / 2):
        for w in (-.10, .10): tube([c - ax * .035 + (u * math.cos(a + w) + v * math.sin(a + w)) * .05, c + (u * math.cos(a + w * .25) + v * math.sin(a + w * .25)) * (R - .004)], .008, 'steel', n=8)
    cyl(c - ax * .06, c - ax * .012, .062, 'plastic', 28, .014); cyl(c - ax * .30, c - ax * .05, .038, 'plastic', 20)
    tube([c - ax * .12, c - ax * .10 + Vector((0, .20, .02))], .007, 'plastic', n=8)
    for y in (.52, .66, .80): box((4.66, y, 1.70), (.02, .07, .10), 'rubber', .004, (0, -35, 0)); tube([(4.67, y, 1.71), (4.74, y, 1.90)], .009, 'steel', n=8)
    # gear lever and the levers for the blade
    lathe([(.11, 0), (.09, .03), (.05, .10), (.02, .14)], (4.42, .33, 1.55), (0, 0, 1), 'rubber', 20); tube([(4.42, .33, 1.62), (4.38, .33, 2.0), (4.28, .33, 2.20)], .011, 'chrome', .1, 10)
    lathe([(0, -.03), (.02, -.026), (.03, 0), (.024, .026), (0, .034)], (4.275, .33, 2.215), (-.4, 0, 1), 'plastic', 16)
    box((4.33, -.34, 1.86), (.16, .16, .10), 'plastic', .012); box((4.33, -.34, 1.68), (.08, .08, .28), 'steel', .01)
    for i in range(3): tube([(4.31 + i * .02, -.385 + i * .045, 1.90), (4.27 + i * .015, -.385 + i * .045, 2.03)], .006, 'chrome', n=8); lathe([(0, -.018), (.014, -.01), (.016, .008), (0, .02)], (4.268 + i * .015, -.385 + i * .045, 2.04), (0, 0, 1), 'plastic', 12)


def cushion(c, s, rot=(0, 0, 0), m='vinyl', puff=.022, tufts=4):
    """an upholstered block: soft top with seams across"""
    x, y, z = s; n1, n2 = 18, 18; V, F = [], []
    for i in range(n1 + 1):
        for j in range(n2 + 1):
            a, b = i / n1 * 2 - 1, j / n2 * 2 - 1
            e = ((1 - abs(a) ** 6) * (1 - abs(b) ** 6)) ** .4 if abs(a) < 1 and abs(b) < 1 else 0
            seam = abs(math.sin((i / n1) * math.pi * tufts)) ** .35
            V.append((a * x / 2, b * y / 2, z / 2 - .03 + (.03 + puff * seam) * e))
    k = n2 + 1
    for i in range(n1):
        for j in range(n2): F.append((i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1))
    rim = [i * k for i in range(n1 + 1)] + [n1 * k + j for j in range(1, k)] + [i * k + n2 for i in range(n1 - 1, -1, -1)] + [j for j in range(n2 - 1, 0, -1)]
    b0 = len(V); V += [(V[i][0] * .97, V[i][1] * .97, -z / 2) for i in rim]; q = len(rim)
    F += [(rim[(i + 1) % q], rim[i], b0 + i, b0 + (i + 1) % q) for i in range(q)] + [tuple(range(b0, b0 + q))]
    return move(add(V, F, m, bevel=.022, seg=3, angle=50), c, rot)


def seats():
    for y, w in ((.67, .52), (0, .44), (-.67, .52)):
        cushion((3.95, y, 1.915), (.50, w, .15), (0, -4, 0)); box((3.93, y, 1.70), (.42, w * .8, .30), 'plastic', .02)
        if y == 0: continue          # no back in the middle: whoever sits on the bunk has their knees there, and the camera looks through
        cushion((3.655, y, 2.33), (.68, w, .13), (0, 81, 0), tufts=5); box((3.60, y, 2.31), (.03, w * .86, .56), 'plastic', .014, (0, -9, 0), 3)
        cushion((3.60, y, 2.77), (.17, w * .55, .10), (0, 84, 0), tufts=1)
        for s in (-.07, .07): tube([(3.60, y + s, 2.60), (3.585, y + s, 2.75)], .007, 'chrome', n=8)
    for y in (.95, -.95): tube([(3.52, y, 2.78), (3.60, y * .93, 2.40), (3.76, y * .97, 1.92)], .012, 'rubber', .1, 6)
    # bunk: a mattress with a blanket thrown over it
    box((3.10, 0, 1.70), (.62, 1.96, .30), 'plastic', .02); cushion((3.10, 0, 1.90), (.62, 1.96, .13), m='vinyl', tufts=1)
    drift(rect(2.80, -.92, 3.43, .35, .05), lambda x, y: (x, y, 1.965), 'blanket', .035, .03, .03, 5, .9)
    cushion((3.08, .72, 2.02), (.36, .46, .11), (0, -6, 8), 'pillow', .03, 1)


# ---------------------------------------------------------------- bonnet and front end
def nose():
    grp('cab')
    xs = [4.80, 5.0, 5.3, 5.6, 5.9, 6.04, 6.09, 6.115, 6.125]; V, F = [], []; m = 41
    for i, x in enumerate(xs):
        t = (x - 4.8) / 1.32; w = .80 - .15 * t; top = 2.175 - .17 * t - .03 * t * t; e = max(0, x - 6.04) / .085; w -= .02 * e ** 2.2; top -= .022 * e ** 2.2
        for j in range(m):
            a = math.pi * j / (m - 1); c, s = math.cos(a), math.sin(a)
            y = w * math.copysign(abs(c) ** .30, c); z = 1.28 + (top - 1.28) * s ** .34
            # raised middle of the bonnet
            r = max(0, 1 - (abs(y) / (w * .62)) ** 8) if s > .5 else 0
            V.append((x, y, z + .028 * min(1, r * 1.6) * (1 - e)))
    for i in range(len(xs) - 1):
        for j in range(m - 1): F.append((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1))
    o = add(V, F, 'paint'); s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1
    # grille: shell, mesh and bars
    P = [(-.60, .92), (.60, .92), (.60, 1.90), (-.60, 1.90)]
    plate(P, 'x', 6.155, .07, 'chrome', .09, .012, holes=[rect(-.525, .99, .525, 1.83, .05)])
    box((6.05, 0, 1.40), (.02, 1.12, .90), 'black', .002); box((5.6, 0, 1.12), (.9, 1.16, .36), 'steel', .02)
    for i in range(15): box((6.115, 0, 1.03 + i * .054), (.035, 1.06, .013), 'chrome', .004, (0, 25, 0))
    for y in (-.26, 0, .26): box((6.12, y, 1.41), (.02, .014, .85), 'chrome', .003)
    with both():
        # louvres and the rubber catch on the side of the bonnet
        for i in range(8):
            x, y = 5.02 + i * .066, .782 - i * .0074; box((x, y - .001, 1.72), (.034, .014, .30), 'black', .006); box((x + .010, y + .007, 1.72), (.040, .005, .32), 'paint', .002, (0, 0, 24))
            for z in (1.565, 1.875): box((x + .008, y + .004, z), (.046, .020, .012), 'paint', .004)
        box((5.72, .725, 1.40), (.05, .05, .15), 'rubber', .012); box((5.72, .745, 1.47), (.07, .03, .04), 'steel', .006)
        fender(); lights()


def fender():
    cx, cz, a, b, n = 5.40, HUB, .755, .76, 2.7; V, F = [], []
    sec = [(.62, 0), (1.12, 0), (1.18, -.006), (1.215, -.025), (1.235, -.06), (1.24, -.135), (1.228, -.135), (1.222, -.062), (1.205, -.036), (1.17, -.022), (.62, -.018)]; k = len(sec); T = np.radians(np.linspace(-4, 184, 49))
    P = [Vector((cx + a * math.copysign(abs(math.cos(t)) ** (2 / n), math.cos(t)), 0, cz + b * math.copysign(abs(math.sin(t)) ** (2 / n), math.sin(t)))) for t in T]
    for i, p in enumerate(P):
        t = (P[min(i + 1, 48)] - P[max(i - 1, 0)]).normalized(); N = Vector((t.z, 0, -t.x))
        V += [p + N * h + Vector((0, y, 0)) for y, h in sec]
        if i: q = (i - 1) * k; F += [(q + j, q + (j + 1) % k, q + k + (j + 1) % k, q + k + j) for j in range(k)]
    add(V, F + [tuple(range(k)), tuple(range(48 * k, 49 * k))], 'paint')
    # inner wall, splash guard
    plate([(4.66, .75), (6.10, .75), (6.10, 1.30), (4.66, 1.30)], 'y', .66, .015, 'steel', .05)
    plate([(.72, .28), (1.22, .28), (1.22, .95), (.72, .95)], '-x', 4.615, .012, 'rubber', .02)
    for z in (.88,): [bolt((4.61, y, z), (-1, 0, 0), .011) for y in (.80, .97, 1.14)]


def lamp(c, r, m='lens', d=.07, ax=(1, 0, 0), shell='plastic'):
    a = Vector(ax).normalized(); c = Vector(c)
    lathe([(0, -d), (r * .55, -d), (r * .9, -d * .55), (r * 1.08, -.012), (r * 1.08, .008), (r * .98, .010), (r * .96, 0)], c, a, shell, 28, cap=False)
    lathe([(r * .97, 0)] + [(r * (.97 - .97 * i / 14), .014 * math.sin(1.4 * i / 14) + (.0022 if i % 2 else 0)) for i in range(1, 14)] + [(0, .015)], c, a, m, 28, cap=False)


def lights():
    # headlamps set in the front of the wing, turn lamp above
    box((6.15, .93, .93), (.06, .40, .22), 'chrome', .025, seg=3); box((6.178, .93, .93), (.02, .35, .17), 'black', .012)
    lamp((6.19, 1.02, .93), .074, 'lens', .04); lamp((6.19, .845, .93), .074, 'lens', .04)
    box((5.72, 1.13, 1.292), (.15, .07, .05), 'plastic', .015, (0, 4, 0)); box((5.735, 1.13, 1.317), (.11, .055, .045), 'amber', .016, (0, 4, 0), 3)
    # lamps above the blade, on posts from the wing
    tube([(5.90, .80, 1.27), (5.92, .84, 1.50), (6.02, .84, 1.80)], .016, 'steel', .08); tube([(5.70, .76, 1.27), (5.98, .84, 1.72)], .010, 'steel'); box((6.02, .84, 1.815), (.05, .06, .03), 'steel', .006)
    box((6.03, .84, 1.93), (.13, .27, .19), 'plastic', .03, seg=3); box((6.10, .84, 1.93), (.02, .235, .155), 'chrome', .012); box((6.108, .84, 1.945), (.018, .215, .105), 'lens', .012, seg=3); box((6.108, .84, 1.872), (.016, .215, .028), 'amber', .008)
    tube([(5.97, .84, 1.90), (5.90, .82, 1.75), (5.80, .74, 1.60)], .007, 'rubber', .05, 8)
    # guide rods on the bumper corners
    tube([(6.27, 1.10, .80), (6.27, 1.12, 1.75)], .007, 'steel', n=8); lathe([(0, -.03), (.02, -.022), (.03, 0), (.02, .022), (0, .03)], (6.27, 1.12, 1.77), (0, 0, 1), 'amberpaint', 14)
    # horns on the roof
    lathe([(.012, 0), (.014, .10), (.02, .26), (.035, .33), (.055, .36), (.052, .36), (.03, .32), (0, .30)], (3.75, .42, 3.235), (1, 0, 0), 'chrome', 20); box((3.80, .42, 3.195), (.04, .04, .06), 'steel', .005)


# ---------------------------------------------------------------- frame, axles, tipper body
def chassis():
    grp('chassis')
    with both():
        C = [(-.045, -.13), (.045, -.13), (.045, -.12), (-.034, -.12), (-.034, .12), (.045, .12), (.045, .13), (-.045, .13)]
        V = [(x, .43 - a, .98 + b) for x in (-2.95, 6.15) for a, b in C]; k = 8
        add(V, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)] + [tuple(range(k)), tuple(range(k, 16))], 'steel', bevel=.004, seg=1)
        # springs
        for i in range(6): L = .75 - i * .09; tube([(5.40 - L, .43, .80 - i * .016 + .0), (5.40, .43, .70 - i * .016), (5.40 + L, .43, .80 - i * .016)], .011, 'steel', .5, 6)
        for i in range(7): L = .74 - i * .07; box((-1.0, .50, .86 - i * .021), (2 * L, .085, .018), 'steel', .004, seg=1)
        box((-1.0, .50, .72), (.30, .14, .20), 'steel', .03); 
        for x in (-.33, -1.68): box((x, .50, .69), (.22, .12, .10), 'steel', .02)
        # tank with straps, steps, battery box
        cyl((2.78, .86, .97), (3.98, .86, .97), .31, 'alu', 40, .03)
        for x in (3.0, 3.76): lathe([(.314, 0), (.320, .004), (.320, .046), (.314, .05)], (x, .86, .97), (1, 0, 0), 'steel', 40, cap=False)
        cyl((3.2, 1.03, 1.215), (3.2, 1.075, 1.28), .055, 'chrome', 20)
        for z, y in ((.58, 1.10), (.93, 1.08)):
            box((4.30, y, z), (.50, .22, .035), 'alu', .008)
            for i in range(9): box((4.09 + i * .053, y, z + .020), (.012, .19, .008), 'alu', .002, seg=1)
        for x in (4.07, 4.53): box((x, 1.0, .96), (.025, .06, .80), 'steel', .006)
        box((4.30, .74, .92), (.46, .46, .42), 'steel', .02)
        # axles
        for x in (-.33, -1.68): cyl((x, .05, HUB), (x, .80, HUB), .085, 'steel', 20)
        cyl((5.40, 0, HUB - .02), (5.40, .86, HUB), .055, 'steel', 16)
        body_side()
    for x in (-.33, -1.68):
        lathe([(0, -.24), (.09, -.22), (.17, -.13), (.20, 0), (.17, .12), (.10, .20), (.06, .24), (0, .24)], (x, 0, HUB), (1, 0, 0), 'steel', 24)
    cyl((3.6, 0, .85), (-.05, 0, .66), .055, 'steel', 16); cyl((4.7, 0, .98), (3.6, 0, .92), .20, 'steel', 24, .05)
    for x in (2.55, 1.0, -.95, -2.9, 5.0): box((x, 0, .98), (.09, .84, .20), 'steel', .01)
    for i, x in enumerate((1.3, 2.0)): cyl((x, .62, .93), (x + .58, .62, .93), .12, 'steel', 24, .03); cyl((x, -.64, .93), (x + .58, -.64, .93), .12, 'steel', 24, .03)
    # bumper
    box((6.27, 0, .60), (.09, 2.36, .30), 'steel', .015); box((6.33, 0, .60), (.03, 2.36, .06), 'steel', .01)
    # exhaust behind the cab on the right
    tube([(2.62, -.70, .85), (2.58, -1.06, .85), (2.58, -1.09, 1.5), (2.58, -1.09, 3.50), (2.50, -1.09, 3.66)], .062, 'chrome', .10, 18)
    lathe([(.095, 0), (.10, .02), (.10, 1.22), (.095, 1.24)], (2.58, -1.09, 1.62), (0, 0, 1), 'alu', 24, cap=False)
    for z in (1.7, 2.2, 2.75): lathe([(.102, 0), (.106, .005), (.106, .03), (.102, .035)], (2.58, -1.09, z), (0, 0, 1), 'steel', 24, cap=False)
    body(); spreader(); hitch()


def body_side():
    """one side of the tipper body"""
    b = 1.20; x0, x1 = -2.95, 2.42
    panel(P2([(x0, 1.22), (x1, 1.22), (x1, 2.27), (x0, 2.27)], .01), lambda u, v: (-u, b + .012 * noise3((-u, 0, v), 1.6, 3) * 1.0, v), .012, 'paint', .003, .10)
    for x in np.linspace(x0 + .05, x1 - .05, 10): box((x, b + .035, 1.74), (.085, .075, .98), 'paint', .012, taper=(.8, 1))
    box(((x0 + x1) / 2, b + .035, 2.30), (x1 - x0 + .02, .13, .10), 'paint', .014); box(((x0 + x1) / 2, b + .03, 1.20), (x1 - x0 + .02, .11, .11), 'paint', .014)
    box(((x0 + x1) / 2, .55, 1.14), (x1 - x0, .09, .10), 'steel', .01)
    # red and white tape along the bottom rail
    for i in range(12): box((x0 + .25 + i * .44, b + .0865, 1.20), (.20, .002, .045), 'tapered' if i % 2 else 'white', .0005, seg=1)
    # side markers, tarp hooks, ladder rungs at the front corner
    for x in (x0 + .33, .0, x1 - .33): box((x, b + .10, 2.30), (.09, .02, .035), 'amber' if x > -2 else 'lampred', .006)
    for i in range(3): tube([(2.02, b + .06, 1.36 + i * .28), (2.02, b + .15, 1.36 + i * .28), (2.30, b + .15, 1.36 + i * .28), (2.30, b + .06, 1.36 + i * .28)], .011, 'steel', .025, 8)
    plate([(.66, .22), (1.27, .22), (1.27, .86), (.66, .86)], '-x', -2.40, .012, 'rubber', .02)
    box((-2.385, .97, 1.0), (.03, .05, .26), 'steel', .004)


def body():
    b = 1.20; x0, x1 = -2.95, 2.42
    box(((x0 + x1) / 2, 0, 1.20), (x1 - x0, 2 * b, .05), 'steel', .005)
    for x in np.linspace(x0 + .2, x1 - .2, 11): box((x, 0, 1.12), (.06, 2.36, .10), 'steel', .008)
    # front wall and the shield over the cab
    plate([(-b, 1.2), (b, 1.2), (b, 2.36), (1.0, 3.34), (-1.0, 3.34), (-b, 2.36)], 'x', x1 + .012, .012, 'paint', .01)
    for y in (-.75, -.25, .25, .75): box((x1 + .035, y, 2.27), (.05, .08, 2.1), 'paint', .01)
    sh = rect(x1 - .02, -1.0, 4.18, 1.0, .06); zz = lambda x, y: (x, y, 3.36 + .02 * (x - x1) + .006 * noise3((x, y, 0), 2.1, 4))
    panel(sh, zz, .012, 'paint', .003, .12)
    for x in (2.75, 3.4, 4.0): box((x, 0, 3.325 + .02 * (x - x1)), (.07, 1.96, .045), 'paint', .008)
    with both():
        box((3.29, .985, 3.36), (1.78, .05, .09), 'paint', .01)
        V = [(x1, .985, 2.98), (x1, .985, 3.32), (3.1, .985, 3.33)]; add([(x, y, z) for y in (.98, .992) for x, _, z in V], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'paint')
        # beacons
        cyl((4.02, .72, 3.39), (4.02, .72, 3.425), .085, 'plastic', 28); lathe([(.075, 0), (.077, .02), (.072, .09), (.055, .118), (0, .13)], (4.02, .72, 3.425), (0, 0, 1), 'amber', 28, cap=False)
    box((4.21, 0, 3.395), (.03, 2.02, .10), 'paint', .01)
    box((4.02, 0, 3.42), (.18, .78, .035), 'plastic', .01); box((4.02, 0, 3.465), (.16, .74, .062), 'amber', .02, seg=3)
    for y in (-.2, .2): box((4.02, y, 3.465), (.165, .012, .066), 'plastic', .003)
    # sand under the snow
    drift(rect(x0 + .02, -b + .01, x1 - .01, b - .01, .02), lambda x, y: (x, y, 1.95), 'salt', .30, .11, .9, 2, .25)
    # tailgate
    plate([(-b + .01, 1.24), (b - .01, 1.24), (b - .01, 2.26), (-b + .01, 2.26)], '-x', x0 - .03, .012, 'paint', .01)
    for y in (-1.13, -.57, 0, .57, 1.13): box((x0 - .06, y, 1.75), (.06, .08, 1.0), 'paint', .01)
    for z in (1.27, 1.75, 2.24): box((x0 - .058, 0, z), (.055, 2.34, .08), 'paint', .01)
    with both():
        box((x0 - .02, b + .02, 2.34), (.10, .05, .16), 'steel', .012); cyl((x0 - .02, b - .05, 2.36), (x0 - .02, b + .08, 2.36), .022, 'steel')
        box((x0 - .05, 1.10, 1.02), (.10, .30, .16), 'steel', .012)
        lamp((x0 - .105, 1.17, 1.03), .055, 'lampred', .03, (-1, 0, 0)); lamp((x0 - .105, 1.03, 1.03), .055, 'reverse', .03, (-1, 0, 0))
        # posts with rear beacons
        box((x0 + .02, b - .02, 2.58), (.05, .05, .52), 'paint', .006); cyl((x0 + .02, b - .02, 2.84), (x0 + .02, b - .02, 2.87), .06, 'plastic', 24); lathe([(.052, 0), (.052, .06), (.038, .085), (0, .095)], (x0 + .02, b - .02, 2.87), (0, 0, 1), 'amber', 24, cap=False)
    box((x0 - .09, 0, 1.52), (.006, .98, .26), 'signplate', .003); text('KEEP BACK', .115, 'markdark', lambda u, v: (x0 - .0936, -u, 1.575 + v)); text('100 FT', .10, 'markdark', lambda u, v: (x0 - .0936, -u, 1.46 + v))


def spreader():
    x = -2.97
    T4 = [(0, -.42), (0, .42), (-.34, .42), (-.34, -.42)]; B4 = [(-.10, -.20), (-.10, .20), (-.32, .20), (-.32, -.20)]; k = .012      # four sloping walls, open on top
    for i in range(4):
        j = (i + 1) % 4; q = [(*T4[i], 1.17), (*T4[j], 1.17), (*B4[j], .72), (*B4[i], .72)]; n = (Vector(q[1]) - Vector(q[0])).cross(Vector(q[3]) - Vector(q[0])).normalized() * k
        add([(x + p[0] + o * n.x, p[1] + o * n.y, p[2] + o * n.z) for o in (0, 1) for p in q], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'steel', bevel=.003)
    box((x - .17, .425, 1.17), (.36, .03, .03), 'steel', .005); box((x - .17, -.425, 1.17), (.36, .03, .03), 'steel', .005); box((x - .345, 0, 1.17), (.03, .87, .03), 'steel', .005)
    box((x - .21, 0, .735), (.26, .44, .03), 'steel', .005); drift(rect(x - .32, -.40, x - .02, .40, .02), lambda a, b: (a, b, 1.05), 'salt', .06, .06, .05, 8, .5)
    # the trough the sand comes along, and the plates that carry it all off the frame
    box((x + .16, 0, 1.075), (.42, .62, .11), 'steel', .01); cyl((x + .36, 0, 1.075), (x - .10, 0, 1.075), .035, 'bare')
    with both():
        plate([(x + .30, .88), (x + .30, 1.10), (x - .30, 1.16), (x - .30, 1.02), (x - .02, .88)], 'y', .445, .014, 'steel', .02); [bolt((x + .22 - i * .10, .445, .98), (0, 1, 0), .014) for i in range(3)]
        box((x - .06, .60, 1.01), (.10, 1.20, .07), 'steel', .008)          # crossbar with the lamps
        box((x - .02, .98, 1.105), (.05, .05, .13), 'steel', .006); box((x + .06, .50, 1.01), (.20, .09, .12), 'steel', .008)
        tube([(-2.385, .43, .875), (-2.385, 1.27, .875)], .017, 'steel'); box((-2.392, .965, .855), (.03, .60, .05), 'steel', .005)
        for y in (.75, .96, 1.18): bolt((-2.408, y, .855), (-1, 0, 0), .011, 'bare')
    cyl((x - .22, 0, .72), (x - .22, 0, .50), .05, 'steel'); cyl((x - .22, 0, .485), (x - .22, 0, .497), .27, 'bare', 40, .003)
    for i in range(6): a = i * math.pi / 3; box((x - .22 + math.cos(a) * .16, math.sin(a) * .16, .52), (.20, .008, .045), 'bare', .002, (0, 0, math.degrees(a)))
    cyl((x - .16, -.42, 1.02), (x - .16, -.60, 1.02), .07, 'steel'); tube([(x - .16, -.60, 1.02), (x - .10, -.74, .98), (x + .2, -.80, 1.05)], .014, 'rubber', .08)


def hitch():
    """what stays on the truck: tower, lift arm and ram"""
    with both():
        box((6.40, .34, .86), (.09, .09, .86), 'hitch', .008); box((6.40, .34, .50), (.18, .05, .26), 'hitch', .012); cyl((6.44, .28, .45), (6.44, .40, .45), .024, 'bare')
        tube([(6.36, .34, 1.22), (5.95, .42, 1.02)], .024, 'hitch'); box((6.62, .16, 1.33), (.50, .045, .09), 'hitch', .008, (0, -9, 0))
    for z in (.68, 1.26): box((6.40, 0, z), (.08, .68, .08), 'hitch', .008)
    cyl((6.40, -.22, 1.30), (6.40, .22, 1.30), .028, 'bare'); cyl((6.84, -.18, 1.365), (6.84, .18, 1.365), .024, 'bare')
    cyl((6.45, 0, .72), (6.56, 0, 1.08), .045, 'hitch', 20); cyl((6.56, 0, 1.08), (6.66, 0, 1.33), .024, 'chrome', 16); box((6.66, 0, 1.335), (.07, .10, .08), 'hitch', .01)
    for y in (.08, -.08): tube([(6.36, y, 1.0), (6.28, y * 2, 1.10), (6.20, y * 3, .86)], .012, 'rubber', .08, 8)


# ---------------------------------------------------------------- blade
def blade():
    grp('blade'); old = set(bpy.data.objects)
    C = np.array([(.115, .02), (.03, .14), (-.05, .30), (-.095, .48), (-.10, .66), (-.06, .83), (.02, .97), (.12, 1.07), (.17, 1.10)])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    from scipy.interpolate import CubicSpline
    f = CubicSpline(s, C); L = s[-1]; H = 1.80
    def su(y, v, off=0):
        d = .012 * noise3((0, y, v), 2.2, 9) + .010 * noise3((0, y, v), 5, 2) * (v < .5)
        p = f(v); t = f(v, 1); n = np.array([t[1], -t[0]]) / np.hypot(*t)
        q = p + n * (off + d); return (q[0], y, q[1])
    panel(rect(-H, .05, H, L, .01), su, .009, 'bladepaint', .003, .05)
    # cutting edge with its bolts, wear shoes
    panel(rect(-H - .01, -.0, H + .01, .17, .008), lambda y, v: (.131 - v * .66 + .001, y, .004 + v * .75), .018, 'bare', .004, .2)
    for y in np.linspace(-H + .1, H - .1, 13): bolt((.066, y, .083), (.75, 0, .66), .017, 'bare')
    for y in (-1.45, 1.45): box((-.16, y, .035), (.22, .13, .05), 'bare', .02, seg=3); box((-.13, y, .20), (.05, .05, .32), 'hitch', .006)
    # rubber flap along the top
    panel(rect(-H + .02, 0, H - .02, .24, .012), lambda y, v: (.175 + v * .86 - .18 * v * v, y, 1.085 + v * .42 - .35 * v * v + .008 * math.sin(y * 5)), .010, 'rubber', .003, .1)
    sweep([(.185, -H + .02, 1.112), (.185, H - .02, 1.112)], [(-.03, -.004), (.03, -.004), (.03, .004), (-.03, .004)], 'steel'); [bolt((.18, y, 1.116), (-.4, 0, 1), .013, 'steel') for y in np.linspace(-H + .1, H - .1, 13)]
    # ribs and rails behind
    pr = [f(v) for v in np.linspace(.05, L - .03, 14)]
    for y in np.linspace(-H + .012, H - .012, 9):
        V = [(p[0] - .008, p[1]) for p in pr] + [(min(p[0] - .03, -.02 - .15 * math.sin(math.pi * (i + 1) / 15) ** .6), p[1]) for i, p in reversed(list(enumerate(pr)))]
        n = len(V); add([(x, y + d, z) for d in (-.007, .007) for x, z in V], [tuple(range(n)), tuple(range(n, 2 * n))] + [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], 'bladepaint', smooth=False)
    for z, x in ((.26, -.15), (.62, -.19), (.95, -.11)): box((x, 0, z), (.08, 2 * H - .02, .08), 'bladepaint', .008)
    with both():
        # flags to see the corners by
        tube([(-.06, H - .04, .90), (-.06, H - .02, 1.95)], .011, 'steel', n=8)
        V, F = [], []
        for i in range(9):
            for j in range(6): V.append((-.06 - i * .034, H - .02 + .018 * math.sin(i * 1.1 + j * .4) * i / 5, 1.93 - j * .042 - .0035 * i * i * .5))
        for i in range(8):
            for j in range(5): q = i * 6 + j; F += [(q, q + 1, q + 7, q + 6)]
        o = add(V, F, 'flag', fix=False); d = o.copy(); d.data = o.data.copy(); d.data.flip_normals(); d.data.transform(Matrix.Translation((0, .002, 0))); bpy.context.collection.objects.link(d)
        # trip springs
        P = [(-.20 - .10 * t / 60 + .035 * math.cos(t * .9), .62 + .035 * math.sin(t * .9), .60 - .30 * t / 60) for t in range(61)]; tube(P, .007, 'hitch', .0001, 6); cyl((-.19, .62, .62), (-.31, .62, .27), .012, 'bare')
    P0 = Vector((6.98, 0, 0)); yaw = 12
    for o in [o for o in bpy.data.objects if o not in old]: move(o, P0, (0, 0, yaw))
    M = Matrix.Translation(P0) @ Euler((0, 0, math.radians(yaw))).to_matrix().to_4x4()
    # push frame: straight with the truck, the blade turns on it
    piv = Vector((6.76, 0, .33))
    with both():
        cyl((6.44, .33, .45), piv + Vector((0, .07, .04)), .036, 'hitch', 16); box((6.44, .34, .45), (.09, .035, .10), 'hitch', .01)
    box((6.58, 0, .40), (.07, .60, .07), 'hitch', .008); cyl(piv - Vector((0, 0, .08)), piv + Vector((0, 0, .11)), .055, 'hitch', 24); box(piv + Vector((.03, 0, 0)), (.14, .26, .10), 'hitch', .01, (0, 0, yaw))
    for sy in (1, -1):
        a = Vector((6.46, sy * .52, .47)); b = M @ Vector((-.19, sy * .92, .40)); d = b - a
        cyl(a, a + d * .62, .036, 'hitch', 18); cyl(a + d * .60, b, .019, 'chrome', 14); cyl(b - Vector((0, 0, .05)), b + Vector((0, 0, .05)), .022, 'bare'); cyl(a - Vector((0, 0, .05)), a + Vector((0, 0, .05)), .024, 'bare'); box((6.45, sy * .46, .45), (.10, .16, .06), 'hitch', .008)
    # lift chain
    a, b = Vector((6.84, 0, 1.36)), Vector((6.70, 0, .42)); n = 17; d = (b - a) / n
    for i in range(n):
        c = a + d * (i + .5); u = Vector((0, 1, 0)) if i % 2 else Vector((1, 0, .1)); w = d.normalized(); e = d.length * .72
        L = [c + w * (e * .55 * math.sin(t)) * 1.25 + u * (.017 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 13)]; tube(L, .0058, 'bare', .0001, 5)


# ---------------------------------------------------------------- wheels
def wheel(name):
    grp(name); x, y = WHEELS[name][0]; dual = name == 'wheel_r'; R = HUB
    for k in ((-.155, .155) if dual else (0,)):
        w = .135; c = (x, y + k, R)
        T = [(.295, -w * .78), (.33, -w * .93), (.40, -w), (.46, -w * .97), (.495, -w * .90), (.512, -w * .80)]
        crown = []
        for a in (-.52, -.18, .18, .52): crown += [(.520, (a - .115) * w), (.504, (a - .10) * w), (.504, (a + .10) * w), (.520, (a + .115) * w)]
        T = T + [(.518, -w * .76)] + crown + [(.518, w * .76)] + [(r, -h) for r, h in T[::-1]]
        lathe(T, c, (0, 1, 0), 'rubber', 72, cap=False)
        # shoulder blocks
        n = 44; V, F = [], []
        for s in (-1, 1):
            for i in range(n):
                a0 = 2 * math.pi * (i + (0 if s < 0 else .5)) / n; a1 = a0 + 2 * math.pi / n * .62; b = len(V)
                for a in (a0, a1):
                    for r, h in ((.50, .93), (.529, .86), (.531, .60), (.505, .58)): V.append((x + math.cos(a) * r, y + k + s * h * w, R + math.sin(a) * r))
                F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7)]
        add(V, F, 'rubber', smooth=False)
        lathe([(.286, -w * .80), (.300, -w * .84), (.302, -w * .78), (.29, -w * .6), (.275, -w * .3), (.275, w * .3), (.29, w * .6), (.302, w * .78), (.300, w * .84), (.286, w * .80), (.27, w * .55)], c, (0, 1, 0), 'rim', 48, cap=False)
    # disc with hand holes: deep on a front wheel's outside turned out, deep in on the double wheels
    yo = y + (.155 if dual else 0); dep = (lambda r: .085 if r < .16 else .085 - (r - .16) * 1.05) if not dual else (lambda r: -.075 if r < .16 else -.075 + (r - .16) * .75)
    ho = [Point(.215 * math.cos(a), .215 * math.sin(a)).buffer(.030, quad_segs=6) for a in np.arange(10) * math.pi / 5]
    sh = Point(0, 0).buffer(.282, quad_segs=14)
    for h in ho: sh = sh.difference(h)
    panel(sh, lambda u, v: (x - u, yo + dep(math.hypot(u, v)), R + v), .012, 'rim', .003, .03)
    h0 = yo + dep(0)
    for i in range(10): a = (i + .5) * math.pi / 5; bolt((x + .135 * math.cos(a), h0, R + .135 * math.sin(a)), (0, 1, 0), .019, 'bare'); cyl((x + .135 * math.cos(a), h0, R + .135 * math.sin(a)), (x + .135 * math.cos(a), h0 + .035, R + .135 * math.sin(a)), .009, 'bare', 8)
    for k in ((.155,) if dual else (0,)):         # outside wall: ribs, letters, packed snow
        w = .135; yy = lambda r: y + k + w * (.93 + .07 * math.sin(math.pi * min(1, max(0, (r - .33) / .14)))) + .0012
        for r in (.345, .352, .359, .474, .481): lathe([(r - .002, 0), (r, .0032), (r + .002, 0)], (x, yy(r) - .002, R), (0, 1, 0), 'rubber', 72, cap=False)
        for word, a0, size in (('NORTHWAY', math.pi / 2, .062), ('NORTHWAY', -math.pi / 2, .062), ('11R22.5', 0.0, .036), ('ALL STEEL', math.pi, .036)):
            for h, m in ((.0004, 'rubber'), (.0042, 'tyreletter')): text(word, size, m, lambda u, v: (x - math.cos(a0 - u / .415) * (.415 + v), yy(.415 + v) + h, R + math.sin(a0 - u / .415) * (.415 + v)))
    for k in ((-.155, .155) if dual else (0,)):
        V, F, n, q = [], [], 220, 13
        for i in range(n):
            a = 2 * math.pi * i / n
            for j in range(q): t = -.92 + 1.84 * j / (q - 1); p = (x + math.cos(a) * .5, y + k + t * .135, R + math.sin(a) * .5); r = .5165 - .030 * abs(t) ** 6 + .010 * min(.35, noise3(p, 7, 3) + .4 * noise3(p, 25, 4)) - .001; V.append((x + math.cos(a) * r, p[1], R + math.sin(a) * r))
        for i in range(n):
            for j in range(q - 1): F.append((i * q + j, i * q + j + 1, (i + 1) % n * q + j + 1, (i + 1) % n * q + j))
        add(V, F, 'packsnow')
    V, F, n, q = [], [], 90, 7
    for i in range(n + 1):          # snow caught in the bottom of the rim
        a = -math.pi / 2 + (i / n - .5) * 4.4; f = max(0, 1 - abs(i / n - .5) * 2) ** .5
        for j in range(q):
            t = j / (q - 1); p = (math.cos(a), math.sin(a), t); d = f * (.055 + .035 * noise3(p, 3, 5) + .02 * noise3(p, 9, 6)); r = .284 - d * math.sin(math.pi * min(1, t * 1.05)) ** .7 if 0 < j < q - 1 else .284
            V.append((x + math.cos(a) * r, y + (.155 if dual else 0) + (-.035 if dual else .03) + t * (.125 if dual else .06), R + math.sin(a) * r))
    add(V, [(i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j) for i in range(n) for j in range(q - 1)], 'packsnow')
    if dual: lathe([(.105, 0), (.10, .11), (.092, .13), (0, .132)], (x, h0, R), (0, 1, 0), 'steel', 28, cap=False); [bolt((x + .072 * math.cos(a), h0 + .131, R + .072 * math.sin(a)), (0, 1, 0), .010, 'steel') for a in np.arange(8) * math.pi / 4]
    else: lathe([(.095, 0), (.09, .03), (.075, .055), (.045, .066), (0, .068)], (x, h0, R), (0, 1, 0), 'chrome', 28, cap=False)
    cyl((x, y - .13, R), (x, y - .02, R), .20, 'steel', 28, .01)


# ---------------------------------------------------------------- numbers and snow
def marks():
    grp('cab')
    for s in (1, -1):
        f = lambda u, v: (4.12 - s * u, s * (ysurf(1.82 + v) + .0052), 1.82 + v)
        text('14', .24, 'markwhite', f)


def snow():
    grp('snow'); b = 1.20
    drift(rect(2.44, -.97, 3.86, .97, .10), lambda x, y: (x, y, 3.363 + .02 * (x - 2.42)), h=.12, seed=1, edge=.12, step=.045)
    drift(rect(-2.90, -1.15, 2.38, 1.15, .10), lambda x, y: (x, y, 2.05 + .20 * (1 - (y / 1.2) ** 2)), h=.16, seed=2, edge=.35, step=.075, lump=.7)
    def hood(x, y):
        t = (x - 4.8) / 1.32; w = .80 - .15 * t; top = 2.175 - .17 * t - .03 * t * t; q = min(1, abs(y) / w); s = max(0, 1 - q ** (2 / .30)) ** .5
        return (x, y, 1.28 + (top - 1.28) * s ** .34 + .028 * min(1, 1.6 * max(0, 1 - (q / .62) ** 8)))
    drift(poly([(4.93, -.62), (5.55, -.60), (5.75, -.35), (5.50, .10), (5.82, .42), (5.60, .58), (4.93, .64)], .10), hood, h=.055, seed=3, edge=.10)
    with both():
        drift(rect(5.05, .82, 5.80, 1.14, .08), lambda x, y: (x, y, HUB + .76 * max(.01, 1 - abs((x - 5.40) / .755) ** 2.7) ** (1 / 2.7)), h=.05, seed=4, edge=.07)
        drift(rect(-2.93, b - .005, 2.40, b + .085, .03), lambda x, y: (x, y, 2.35), h=.030, seed=5, edge=.035, step=.045, lump=1.1)
        drift(rect(4.08, 1.02, 4.52, 1.18, .04), lambda x, y: (x, y, .952), h=.035, seed=6, edge=.05); drift(rect(4.08, 1.02, 4.52, 1.20, .04), lambda x, y: (x, y, .602), h=.05, seed=7, edge=.05)
        drift(rect(3.0, .72, 3.9, 1.0, .06), lambda x, y: (x, y, .97 + math.sqrt(max(.01, .31 ** 2 - (y - .86) ** 2))), h=.03, seed=8, edge=.06)
    drift(rect(6.23, -1.15, 6.31, 1.15, .02), lambda x, y: (x, y, .75), h=.04, seed=9, edge=.04)
    drift(poly([(4.83, -.95), (4.93, -.93), (4.93, .93), (4.83, .95)], .02), lambda x, y: (x, y, 2.21), h=.045, seed=10, edge=.05)


def icicles():
    """ice hanging in clusters where water ran off: thick wavy roots grown together, bent by the wind of driving"""
    grp('snow'); L = []
    def row(p, d, n, k):
        """clusters along the line p + d * t"""
        for t in RNG.uniform(.02, .98, n):
            top = min(.32, .06 + RNG.exponential(.09)) * k; m = RNG.integers(2, 7)
            for q in range(m): e = RNG.normal(0, .035); L.append((Vector(p) + Vector(d) * t + Vector(d).normalized() * e, top * max(.18, 1 - abs(e) * 14) * RNG.uniform(.6, 1.1)))
    for s in (1, -1):
        row((-2.9, s * 1.262, 1.150), (5.25, 0, 0), 9, 1); row((2.6, s * 1.012, 3.318), (1.5, 0, 0), 4, .7); row((6.27, s * .15, .452), (0, s * 1.0, 0), 3, .8); row((4.08, s * 1.19, .565), (.44, 0, 0), 2, .5); row((4.08, s * 1.17, .915), (.44, 0, 0), 2, .5)
    row((4.222, -.98, 3.35), (0, 1.96, 0), 6, .8); row((-3.02, -1.1, 1.23), (0, 2.2, 0), 5, 1)
    for p, h in L:
        r = .006 + h * .040; V, F = [], []; n, k = 10, 9; bx, by = RNG.normal(-.10, .05), RNG.normal(0, .05); ph = RNG.uniform(0, 6)
        for j in range(k):
            t = j / (k - 1); c = p + Vector((bx * h * t * t, by * h * t * t, .008 - t * h)); q = r * (1.9 * math.exp(-t * 9) + (1 - t) ** .8) * (1 + .14 * math.sin(t * 24 + ph)) if j < k - 1 else .0006
            for i in range(n): a = 2 * math.pi * i / n; V.append(c + Vector((math.cos(a) * q, math.sin(a) * q * (1 + .15 * math.sin(ph + a * 2)), 0)))
        add(V, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k - 1) for i in range(n)] + [tuple(range((k - 1) * n, k * n))], 'ice')


def clod(c, r, seed):
    """a broken lump: a ball cut flat by a few planes"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r); R = np.random.default_rng(seed)
    P = [(Vector(R.normal(size=3)).normalized(), R.uniform(.45, .85) * r) for _ in range(9)]
    for v in bm.verts:
        for n, d in P:
            e = v.co.dot(n) - d
            if e > 0: v.co -= n * e * .93
        v.co *= 1 + .10 * noise3(v.co, 30, seed) + .06 * noise3(v.co, 80, seed)
    o = [tuple(v.co + Vector(c)) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); add(*o, 'snow')


def bladesnow():
    """what the blade pushes: broken crust and powder rolling along it and off its trailing end, and snow stuck to the steel"""
    grp('bladesnow'); old = set(bpy.data.objects); V, F = [], []; n, k = 300, 34; y0, y1 = -1.80, 2.50
    foot = lambda y: -.05 if y < 1.8 else -.05 - (y - 1.8) * .55           # past the end it trails back beside the truck
    def size(y): g = (y - y0) / 3.6; return (.20 + .42 * min(1, g)) * min(1, (y - y0 + .02) / .3) ** .6 * (1 if y < 1.7 else max(0, 1 - (y - 1.7) / .85) ** .7)
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n; g = size(y); w = g * (1.15 + .35 * noise3((0, y, 0), 1.7, 1)); h = g * (.72 + .30 * noise3((0, y, 3), 1.9, 2))
        for j in range(k):
            t = j / (k - 1); x = foot(y) + t * (w + .12) - (0 if y < 1.8 else w * .3 * (1 - t)); z = h * max(0, math.sin(math.pi * min(1, (t * .92 + (.10 if y < 1.8 else .02))))) ** (1.15 if t > .5 else .7)
            p = (x, y, z); cr = lambda s, q: (.5 - abs(noise3(p, s, q))) * 2 - .6          # ridged: sharp crests, crumbly between them
            d = min(1, g * 3) * (.050 * cr(4.5, 5) + .028 * cr(11, 6) + .012 * cr(26, 7)) * (min(1, (1 - t) * 6)) * (min(1, t * 8) if y < 1.8 else 1)
            V.append((x + d * .7, y, max(-.02, z + d)))
    add(V, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(k - 1)], 'snow', fix=False)
    for i in range(130):
        y = float(np.clip(y0 + 4.2 * RNG.beta(2.2, 1.3), y0 + .05, y1)); g = size(y); r = min(.115, .014 + RNG.exponential(.022) + (.04 if i < 14 else 0)); on = RNG.random() < .55 and y < 1.7; t = RNG.uniform(.25, .85) if on else RNG.uniform(.95, 1.7)
        clod((foot(y) + t * (g * 1.15 + .12), y, g * .72 * math.sin(math.pi * min(1, t * .92 + .1)) if on else r * .45), r, i)
    # stuck to the curve: thin torn sheets, more towards the trailing end
    from scipy.interpolate import CubicSpline
    C = np.array([(.115, .02), (.03, .14), (-.05, .30), (-.095, .48), (-.10, .66), (-.06, .83), (.02, .97), (.12, 1.07), (.17, 1.10)]); f = CubicSpline(np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))], C)
    nu, nv = 260, 70; H = {}; V = []; F = []
    for i in range(nu):
        for j in range(nv):
            y, v = -1.78 + 3.56 * i / (nu - 1), .15 + 1.08 * j / (nv - 1); p = f(v); t = f(v, 1); m = np.array([t[1], -t[0]]) / np.hypot(*t)
            q = noise3((0, y * .55, v), 3.2, 11) + .55 * noise3((0, y * .6, v), 8, 12) + .3 * noise3((0, y, v), 22, 13) + .16 * (y / 1.8) - .30 * (v - .5) - .10
            H[i, j] = q; o = .012 + min(.030, max(-.022, q * .12)); V.append((p[0] + m[0] * o, y, p[1] + m[1] * o))
    h = [H[i, j] + .03 for i in range(nu) for j in range(nv)]; cut = {}          # torn edge: triangles are cut where the thickness runs out
    def mid(a, b):
        e = (min(a, b), max(a, b))
        if e not in cut: q = h[a] / (h[a] - h[b]); p = [V[a][c] + (V[b][c] - V[a][c]) * q for c in range(3)]; cut[e] = len(V); V.append((p[0] - .010, p[1], p[2]))
        return cut[e]
    for i in range(nu - 1):
        for j in range(nv - 1):
            a, b, c, d = i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1
            for t in ((a, b, c), (a, c, d)):
                P = []
                for u, w in zip(t, t[1:] + t[:1]):
                    if h[u] > 0: P.append(u)
                    if (h[u] > 0) != (h[w] > 0): P.append(mid(u, w))
                if len(P) > 2: F.append(tuple(P))
    o = add(V, F, 'snow', fix=False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=.02, verts=bm.verts, edges=bm.edges); bm.to_mesh(o.data); bm.free()
    for z, x, w in ((.665, -.19, .035), (.995, -.11, .035)): drift(rect(x - w, -1.74, x + w, 1.74, .02), lambda a, b, z=z: (a, b, z), h=.045, seed=int(z * 10), edge=.035, step=.04, lump=1)
    for o in [o for o in bpy.data.objects if o not in old]: move(o, (6.98, 0, 0), (0, 0, 12))


def build():
    reset(); cab(); nose(); chassis(); blade(); wheel('wheel_f'); wheel('wheel_r'); marks(); snow(); icicles(); bladesnow()
    dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for o in list(bpy.data.objects):
        if o.modifiers: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
        out.setdefault(o['group'], []).append(o)
    for g, L in out.items():
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join()
        L[0].name = g; L[0].data.name = g; out[g] = L[0]
    return out


if __name__ == '__main__':
    out = build()
    for g, o in out.items():
        print(g, sum(len(p.vertices) - 2 for p in o.data.polygons), 'tris', [tuple(round(c, 2) for c in b) for b in (o.bound_box[0], o.bound_box[6])])
    bpy.ops.wm.save_as_mainfile(filepath=WORK + 'snowplow.blend')
