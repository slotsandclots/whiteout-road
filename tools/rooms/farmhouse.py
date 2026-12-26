"""The kitchen of an old New England farmhouse. x 0 (the porch door) to 720 (the back door), y -290 to 290, z up; centimetres.
python farmhouse.py look <picture,...> [full] [bare]     python export_stop.py farmhouse
The door stands open. Somebody was baking: there is flour all over the table, on the floor, and in the shape of a hand on the door they went out by.
The range still glows and nobody is near it. Four places are laid at the end, five plates wait in a stack, there are six chairs, five names on the pegs and one label with none.
The functions that take a name are used by cottage.py too."""
import math, random
import numpy as np
from stopkit import *
from church_hall import chair as hall_chair
from farmhouse_signs import SPOT
kit.GLOW.clear(); kit.SIZE['Farmtop'] = 200
NAME, EVENTS, OUT = 'farmhouse', ['p_farmhouse_*'], (-14, -304, 734, 304)
L, W, H = 720, 290, 245
GLOWS = {'FarmFire': ((1.0, .22, .03), 3.0), 'FarmEmber': ((1.0, .10, .012), .9), 'FarmFlame': ((1.0, .62, .26), 26.0), 'FarmDial': ((1.0, .55, .16), 1.6)}
SAGE, CREAM, DARK, IRON, WHITE, BRASS, NICKEL = (.36, .40, .33), (.80, .77, .66), (.022, .021, .022), (.040, .038, .037), (.80, .79, .73), (1, .70, .32), (.86, .84, .78)
DOOR, WIN, BACK, STAIR = (102, 198), (-200, -60, 95, 195), (45, 135), (204, 280)       # y of the way in, the window, the back door, the door to the stairs
SX, SY = 470, 195       # the boxed stairs: from here to the corner
TX, TY, TT = 480, -128, 76      # the table

# ---------------------------------------------------------------- tools
def shade(m, n0, f):
    """Darkens or lightens what was added since face n0: f(x, y, z) for every corner. For wear, soot and damp."""
    m.bm.faces.ensure_lookup_table()
    for q in m.bm.faces[n0:]:
        for l in q.loops: k = f(*l.vert.co); c = l[m.col]; l[m.col] = (*(c[i] * (k[i] if np.ndim(k) else k) for i in range(3)), 1)
def framed(m, at, yaw, w, h, key, tilt=0, frame='Wood', edge=2.2, deep=1.6, mat='Farm', spot=None, tint=(1, 1, 1)):
    """A picture on a wall: at its middle, yaw the way it looks (0 is +x)."""
    old = m.M; m.at(at, (tilt, 0, yaw)); r = (spot or SPOT)[key]
    if frame:
        a, b = w / 2, h / 2
        for y0, y1, z0, z1 in ((-a - edge, a + edge, b - .3, b + edge), (-a - edge, a + edge, -b - edge, -b + .3), (-a - edge, -a + .3, -b, b), (a - .3, a + edge, -b, b)): m.box((.1, y0, z0), (deep, y1, z1), frame, tint, bevel=.45, along=1 if y1 - y0 > z1 - z0 else 2)
        m.box((.1, -a, -b), (.5, a, b), 'Plain', DARK, 0)
    d = .75 if frame else .3; m.card([(d, w / 2, -h / 2), (d, -w / 2, -h / 2), (d, -w / 2, h / 2), (d, w / 2, h / 2)], mat, r); m.M = old
def paper(m, face, at, lo, hi, z0, z1, holes, pick, cell=64):
    """Wallpaper in pieces of 64 cm. face 'x' or 'y', at: where the wall is, s: the way it looks; holes (u0, u1, z0, z1); pick(u, z) gives the state 0 to 3."""
    ax, s = face; cu = sorted({lo, hi, *[lo + i * cell for i in range(1, 99) if lo + i * cell < hi], *[q for h in holes for q in h[:2] if lo < q < hi]}); cz = sorted({z0, z1, *[z0 + i * cell for i in range(1, 9) if z0 + i * cell < z1], *[q for h in holes for q in h[2:] if z0 < q < z1]})
    for a, b in zip(cu, cu[1:]):
        for c, d in zip(cz, cz[1:]):
            u, z = (a + b) / 2, (c + d) / 2
            if any(h[0] < u < h[1] and h[2] < z < h[3] for h in holes): continue
            i, j = int((u - lo) // cell), int((z - z0) // cell); k = pick(lo + (i + .5) * cell, z0 + (j + .5) * cell); r = SPOT['wall%d' % k]; U = lambda q: r[0] + (r[2] - r[0]) * (q - lo - i * cell) / cell; V = lambda q: r[1] + (r[3] - r[1]) * (q - z0 - j * cell) / cell
            right = (s < 0) if ax == 'x' else (s > 0)       # whether u grows to the reader's right
            e, f = (a, b) if right else (b, a); P_ = (lambda q, t: (at, q, t)) if ax == 'x' else (lambda q, t: (q, at, t)); fl = (lambda q: U(q)) if right else (lambda q: r[0] + r[2] - U(q))
            m.add([P_(e, c), P_(f, c), P_(f, d), P_(e, d)], [[0, 1, 2, 3]], 'Farm', uv=[[(fl(e), V(c)), (fl(f), V(c)), (fl(f), V(d)), (fl(e), V(d))]])
def puddle(m, x, y, a, b, seed=1, z=.18, floor=None):
    """Water on boards: the same boards, darker, under a skin that shines."""
    r = random.Random(seed); k = [r.uniform(0, 6.3) for _ in range(4)]; n = 26; o = [(x + a * math.cos(t) * (1 + .16 * math.sin(3 * t + k[0]) + .12 * math.sin(5 * t + k[1]) + .05 * math.sin(9 * t + k[2])), y + b * math.sin(t) * (1 + .16 * math.sin(3 * t + k[0]) + .12 * math.sin(4 * t + k[3]))) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    m.add([(p, q, z) for p, q in o], [list(range(n))], 'Planks', (.34, .33, .33), shift=floor or (0, W / 160 % 1)); m.add([(x + (p - x) * .96, y + (q - y) * .96, z + .12) for p, q in o], [list(range(n))], 'Glass')
def cloth(m, f, nu, nv, mat, tint, size, thick=.35):
    """A sheet with two sides, so that its edge has some body."""
    m.sheet(f, nu, nv, mat, tint, size=size)
    E = [f(i / nu, 0) for i in range(nu)] + [f(1, j / nv) for j in range(nv)] + [f(1 - i / nu, 1) for i in range(nu)] + [f(0, 1 - j / nv) for j in range(nv)]; m.tube(E, thick, mat, tuple(q * .9 for q in tint), seg=5, closed=True)

# ---------------------------------------------------------------- the building
def shell():
    m = Model('Farm_Shell'); n0 = 0
    m.sheet(lambda u, v: (-14 + u * (L + 14), -W + v * 2 * W, 0), 46, 36, 'Planks', (.86, .84, .80), size=(L + 14, 2 * W), smooth=False)
    def worn(x, y, z):      # a pale way from door to door, dark along the walls and under the sink
        d = min(abs(y - 150 + min(1, max(0, x - 40) / 300) * 60) / 55, math.hypot(x - 600, (y + 170)) / 110, math.hypot(x - 90, y + 130) / 80); e = min(x + 14, L - x, y + W, W - y); return (.72 + .50 * math.exp(-d * d)) * (.45 + .55 * min(1, max(0, e) / 60)) * (1 + .05 * math.sin(x * .21) * math.sin(y * .33))
    shade(m, n0, worn)
    n0 = len(m.bm.faces); ST = (.52, .46, .38)      # boards between the beams, brown with smoke, blackest over the range
    m.sheet(lambda u, v: (u * L, -W + v * (W + SY), H + 1), 24, 16, 'Planks', ST, size=(L, W + SY), smooth=False); m.sheet(lambda u, v: (u * SX, SY + v * (W - SY), H + 1), 12, 3, 'Planks', ST, size=(SX, W - SY), smooth=False); m.sheet(lambda u, v: (SX + u * 88, SY + v * (W - SY), H + 1), 3, 3, 'Planks', ST, size=(88, W - SY), smooth=False)
    shade(m, n0, lambda x, y, z: 1 - .62 * math.exp(-(((x - 660) / 130) ** 2 + ((y + 175) / 120) ** 2)))
    n0 = len(m.bm.faces); B = (.80, .72, .66); m.box((0, -34, 219), (L, -10, H + 3), 'Wood', B, bevel=1.6, along=0)
    for i, x in enumerate((62, 152, 242, 332, 422, 512, 602, 690)): m.box((x - 6, -W, 231 + .4 * (i % 3)), (x + 6, W if x < 440 else SY, H + 3), 'Wood', B, bevel=1.1, along=1)
    shade(m, n0, lambda x, y, z: 1 - .5 * math.exp(-(((x - 660) / 130) ** 2 + ((y + 175) / 120) ** 2)))
    # walls: matchboard to the rail, wallpaper above
    fr, ba, st = [(*DOOR, 0, 206), WIN], [(*BACK, 0, 206)], [(*STAIR, 0, 198)]
    wall(m, 0, -14, 0, -W, W, H + 4, fr, 'Plaster'); wall(m, 0, L, L + 14, -W, W, H + 4, ba, 'Plaster')
    for a, b in ((-W - 14, -W), (W, W + 14)): wall(m, 1, a, b, 0, L, H + 4, [], 'Plaster')
    n0 = len(m.bm.faces); RAIL = 95
    band = lambda ax, a, b, lo, hi, holes: wall(m, ax, a, b, lo, hi, RAIL, holes, 'Bead', SAGE)
    cas = lambda h: (h[0] - 9, h[1] + 9, h[2], h[3] + 9)       # room for the casing
    band(0, 0, 1.8, -W, W, [cas(q) for q in fr]); band(0, L - 1.8, L, -W, SY, [cas(q) for q in ba]); band(1, -W, -W + 1.8, 0, L, []); band(1, W - 1.8, W, 0, SX, [])
    def grime(x, y, z): return .48 + .52 * min(1, max(0, z) / 34) if z < 40 else 1 - .16 * max(0, (z - 60) / 35)
    shade(m, n0, grime)
    TR = (.40, .42, .35)
    def run_(face, a, lo, hi):      # skirting, rail and picture rail
        s = -1 if a > 0 else 1
        for d, z0, z1, bv in ((3.4, 0, 15, .8), (4.6, RAIL, RAIL + 4.5, 1.2), (3, H - 9, H - 4.5, .8)):
            m.box((a, lo, z0) if face == 'x' else (lo, a, z0), (a + s * d, hi, z1) if face == 'x' else (hi, a + s * d, z1), 'Paint', TR, bevel=bv, along=1 if face == 'x' else 0, shift=(.2, .2))
    for lo, hi in ((-W, WIN[0] - 9), (WIN[1] + 9, DOOR[0] - 9), (DOOR[1] + 9, W)): run_('x', 0, lo, hi)
    m.box((0, WIN[0] - 9, 0), (3.4, WIN[1] + 9, 15), 'Paint', TR, bevel=.8)
    for lo, hi in ((-W, BACK[0] - 9), (BACK[1] + 9, SY)): run_('x', L, lo, hi)
    run_('y', -W, 0, L); run_('y', W, 0, SX)
    z0, z1 = RAIL + 4.5, H + 1; soot = lambda y, z: 2 if -262 < y < -90 and z > 160 else 1 if -300 < y < -60 else 0
    paper(m, ('x', 1), .3, -W, W, z0, z1, [cas(q) for q in fr], lambda u, z: 1 if 170 < u < 260 or (-60 < u < 100 and z < 170) else 2 if u < -40 and z > 200 else 0)
    paper(m, ('x', -1), L - .3, -W, SY, z0, z1, [cas(q) for q in ba], soot)
    paper(m, ('y', 1), -W + .3, 0, L, z0, z1, [], lambda u, z: 3 if 190 < u < 250 and z < 170 else 2 if u < 130 and z > 150 else 1 if 250 < u < 520 and z < 170 or u > 560 else 0)
    paper(m, ('y', -1), W - .3, 0, SX, z0, z1, [], lambda u, z: 1 if u < 330 and z < 170 else 2 if 320 < u < 390 and z > 160 else 0)
    # the box of the stairs: boards from floor to ceiling, painted long ago
    n0 = len(m.bm.faces); wall(m, 0, SX, SX + 5, SY, W, H + 2, st, 'Bead', SAGE); wall(m, 1, SY, SY + 5, SX, L, H + 2, [], 'Bead', SAGE); shade(m, n0, lambda x, y, z: (.55 + .45 * min(1, max(0, z) / 30)) * (1 - .25 * math.exp(-((z - 110) / 30) ** 2) * (abs(x - SX) < 6)))
    m.box((SX - 1.5, SY - 1.5, 0), (SX + 6, SY + 6, H), 'Paint', TR, bevel=.8, along=2); m.box((SX + 6, SY - 3, 0), (L, SY, 15), 'Paint', TR, bevel=.8, along=0); m.box((SX + 6, SY - 2.4, H - 9), (L, SY, H - 4.5), 'Paint', TR, bevel=.8, along=0)
    casing(m, 'x', SX, -1, *STAIR, 0, 198, 5, 7, TR); casing(m, 'x', 0, 1, *DOOR, 0, 206, 14, 9, TR); casing(m, 'x', L, -1, *BACK, 0, 206, 14, 9, TR)
    # up into the dark: twelve steps, walls, and nothing to be seen at the top
    n0 = len(m.bm.faces)
    for i in range(12): x = SX + 9 + 20 * i; z = 20 * (i + 1); m.box((x + 1.5, SY + 5, z - 20), (x + 4, W - 1, z - 2.6), 'Paint', TR, bevel=0); m.box((x - 1.6, SY + 5, z - 3), (x + 22, W - 1, z), 'Wood', (1.3, 1.25, 1.2), bevel=1, along=1)
    shade(m, n0, lambda x, y, z: (1.15 if abs(y - 242) < 20 else .75))
    for a, b in ((SY + .5, SY + 5), (W, W + 14)): m.box((SX + 5 if a < 250 else SX, a, H if a > 250 else H), (L + 120, b, 500), 'Plaster', (.5, .5, .5), 0)
    m.box((L + 110, SY, 238), (L + 120, W, 500), 'Plaster', (.4, .4, .4), 0); m.box((L - 1, SY, 236), (L + 112, W, 240), 'Planks', (.5, .5, .5), 0); m.box((SX, SY, 498), (L + 120, W, 502), 'Plaster', (.3, .3, .3), 0); m.box((SX + 84, SY, H + 1), (SX + 89, W, 500), 'Plaster', (.4, .4, .4), 0)
    m.tube([(SX + 40, W - 6, 118), (L + 6, W - 6, 344)], 2.1, 'Wood', seg=8); [m.tube([(x, W - 1, 78 + x - SX - 5), (x, W - 6, 80 + x - SX - 5)], .8, 'Plain', DARK, seg=6) for x in (SX + 60, SX + 190)]
    return m
def casing(m, ax, at, s, lo, hi, z0, z1, deep, wide, tint, sill=False):
    """Boards round a hole: on the wall, and lining it. s: the side of the room."""
    def b(a0, u0, c0, a1, u1, c1, al): m.box((a0, u0, c0) if ax == 'x' else (u0, a0, c0), (a1, u1, c1) if ax == 'x' else (u1, a1, c1), 'Paint', tint, bevel=.8, along=al)
    o = at + s * 3; h = 1 if ax == 'x' else 0; b(at, lo - wide, z0, o, lo + .6, z1 + wide, 2); b(at, hi - .6, z0, o, hi + wide, z1 + wide, 2); b(at, lo - wide - 1, z1 - .6, o + s * .7, hi + wide + 1, z1 + wide, h)
    q = at - s * deep; b(at, lo - .8, z0, q, lo + 1.6, z1, 2); b(at, hi - 1.6, z0, q, hi + .8, z1, 2); b(at, lo, z1 - 1.6, q, hi, z1 + .8, h)

def leaf(name, w, h, tint, panels, glass=None, lock=1, mat='Paint', room=1):
    """A panelled door. Zero is the hinge, it reaches to +y; room: the side (of x) with the hinges and the lock. panels: (y0, y1, z0, z1) in shares of what lies inside the frame."""
    m = Model(name); g = 11; n0 = 0; ys = sorted({round(p[k], 3) for p in panels for k in (0, 1)}); iy, iz = w - 2 * g, h - g - 21; Y = lambda q: g + iy * q; Z = lambda q: 21 + iz * q
    for y0, y1, z0, z1 in ((0, g, 0, h), (w - g, w, 0, h), (g, w - g, 0, 21), (g, w - g, h - g, h)): m.box((-2.2, y0, z0), (2.2, y1, z1), mat, tint, bevel=.6, along=1 if y1 - y0 > 20 else 2, shift=None)
    m.box((-.7, g - 1, 20), (.7, w - g + 1, Z(glass) if glass else h - g + 1), mat, tuple(q * .92 for q in tint), 0, shift=(.2, .2))
    cuts = {}       # rails and stiles between the panels
    for a, b, c, d in panels:
        y0, y1, z0, z1 = Y(a) + (3.5 if a > 0 else 0), Y(b) - (3.5 if b < 1 else 0), Z(c) + (5 if c > 0 else 0), Z(d) - (5 if d < 1 else 0)
        if a > 0: m.box((-2.1, Y(a) - 3.6, Z(c)), (2.1, Y(a) + 3.6, Z(d)), mat, tint, bevel=.5, along=2, shift=None)
        if c > 0 and (round(c, 3)) not in cuts: cuts[round(c, 3)] = 1; m.box((-2.15, g - .5, Z(c) - 5.2), (2.15, w - g + .5, Z(c) + 5.2), mat, tint, bevel=.5, along=1, shift=None)
        for s in (-1, 1): m.add([(s * .75, y0 + 2, z0 + 2), (s * .75, y1 - 2, z0 + 2), (s * .75, y1 - 2, z1 - 2), (s * .75, y0 + 2, z1 - 2), (s * 1.7, y0 + 6, z0 + 6), (s * 1.7, y1 - 6, z0 + 6), (s * 1.7, y1 - 6, z1 - 6), (s * 1.7, y0 + 6, z1 - 6)], [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], mat, tint, along=2, shift=(.2, .2))
    if glass:
        z0 = Z(glass); m.box((-2.15, g - .5, z0 - 6), (2.15, w - g + .5, z0 + 4), mat, tint, bevel=.5, along=1, shift=(.2, .2)); z0 += 4; z1 = h - g
        m.box((-1.4, w / 2 - 1.3, z0), (1.4, w / 2 + 1.3, z1), mat, tint, bevel=.4, along=2, shift=(.2, .2)); m.box((-1.4, g, (z0 + z1) / 2 - 1.3), (1.4, w - g, (z0 + z1) / 2 + 1.3), mat, tint, bevel=.4, along=1, shift=(.2, .2)); m.box((-.2, g - 1, z0 - 1), (.2, w - g + 1, z1 + 1), 'Glass', bevel=0)
        for a, b in ((g, w / 2 - 1.3), (w / 2 + 1.3, w - g)):
            for c, d in ((z0, (z0 + z1) / 2 - 1.3), ((z0 + z1) / 2 + 1.3, z1)): x = -.4 * room; m.card([(x, b, c), (x, a, c), (x, a, d), (x, b, d)] if room > 0 else [(x, a, c), (x, b, c), (x, b, d), (x, a, d)], 'Frost')
    shade(m, 0, lambda x, y, z: (.62 + .38 * min(1, z / 26)) * (1 - .42 * math.exp(-(((y - w + 8) / 13) ** 2 + ((z - 100) / 24) ** 2))))      # kicked below, dark with hands at the lock
    s = room
    for z in (24, h - 26): m.box((s * 2, -1.2, z - 5), (s * 2.7, 4.5, z + 5), 'Steel', (.32, .30, .28), .25); m.tube([(s * 2.6, -.8, z - 5.4), (s * 2.6, -.8, z + 5.4)], .75, 'Steel', (.32, .30, .28), seg=8)
    if lock:
        m.box((s * 2, w - 13, 94), (s * 4.4, w - .5, 106), 'Plain', (.05, .047, .045), .6)
        for q in (1, -1): x = s * q; m.at((x * (4.2 if q > 0 else 2.0), w - 7, 101), (0, 90 * x, 0)); m.lathe([[1.4, 0], [1.1, 2.4], [2.6, 3.4], [3, 5], [2.4, 6.6], [.2, 7.1]], 'Plain', (.55, .52, .44), seg=16); m.at()
        m.box((s * 4.4, w - 5.4, 95.4), (s * 4.7, w - 3.6, 98), 'Plain', BRASS, .1)
    return m
def thumb(m, y, z, s=1, tint=(.05, .047, .045)):
    """An iron latch with a grip, on the side s of a door."""
    m.box((s * 2.1, y - 1.6, z - 11), (s * 2.6, y + 1.6, z + 9), 'Plain', tint, .2); m.tube(curve([(s * 2.6, y, z - 9), (s * 5.4, y, z - 6), (s * 5.6, y, z), (s * 2.6, y, z + 4)], 4), .65, 'Plain', tint, seg=7); m.box((s * 2.3, y - 1, z + 6), (s * 3.2, y + 15, z + 7.8), 'Plain', tint, .2)

def doors():
    P4 = [(0, .5, 0, .40), (.5, 1, 0, .40), (0, .5, .40, 1), (.5, 1, .40, 1)]
    m = leaf('Farm_Door', 92, 203, (.30, .13, .10), P4)
    m.box((2, 80, 150), (3.4, 91, 153), 'Steel', (.4, .38, .35), .3); m.tube([(3.4, 76, 151.5), (3.4, 90, 151.5)], .8, 'Steel', (.5, .48, .45), seg=7)
    m = leaf('Farm_BackDoor', 87, 203, (.40, .42, .35), [(0, .5, 0, .42), (.5, 1, 0, .42)], glass=.42, room=-1)
    for z in (58, 128, 182): m.box((-3.0, 74, z - 1.7), (-2, 86, z + 1.7), 'Steel', (.4, .38, .35), .2); m.tube([(-3.8, 68, z), (-3.8, 80, z)], .75, 'Steel', (.55, .52, .48), seg=7); m.tube([(-3.8, 70, z), (-6, 70, z)], .55, 'Steel', (.55, .52, .48), seg=6)      # three bolts, all of them drawn back
    m = Model('Farm_StairDoor')     # planks and two battens, a latch
    for i in range(5): m.box((-1.2, .2 + 14.6 * i, 0), (1.2, 14.6 * i + 14.3, 193 + .3 * (i % 2)), 'Paint', (.38, .41, .34), bevel=.5, along=2)
    for z in (26, 158): m.box((-3.4, 3, z), (-1.1, 70, z + 11), 'Paint', (.38, .41, .34), bevel=.6, along=1, shift=(.2, .2)); m.box((1.1, -.5, z + 4), (1.7, 30, z + 7), 'Plain', IRON, .2)
    shade(m, 0, lambda x, y, z: (.6 + .4 * min(1, z / 26)) * (1 - .4 * math.exp(-(((y - 66) / 12) ** 2 + ((z - 100) / 22) ** 2)))); thumb(m, 65, 100, 1)

def window():
    """Two sashes, each of six panes, the lower one lifted a finger's breadth once and painted shut there."""
    m = Model('Farm_Window'); a, b, c, d = WIN; TR = (.62, .60, .52); casing(m, 'x', 0, 1, a, b, c, d, 14, 9, (.40, .42, .35)); m.box((-3, a - 12, c - 3), (11, b + 12, c + .4), 'Paint', (.40, .42, .35), bevel=1, along=1, shift=(.2, .2)); m.box((-14, a, c - 4), (-2, b, c - .4), 'Paint', TR, bevel=.6, along=1)
    g, f = Model('Farm_Glass'), Model('Farm_Frost'); mid = 147
    for x, z0, z1 in ((-6.5, c, mid + 2), (-10.6, mid - 2, d)):
        for y0, y1, e0, e1 in ((a, a + 5, z0, z1), (b - 5, b, z0, z1), (a, b, z0, z0 + (6 if x > -8 else 4)), (a, b, z1 - 4, z1)): m.box((x - 1.8, y0, e0), (x + 1.8, y1, e1), 'Paint', TR, bevel=.5, along=1 if y1 - y0 > 20 else 2, shift=(.2, .2))
        ys = [a + 5 + i * (b - a - 10) / 3 for i in range(4)]; zz = [z0 + (6 if x > -8 else 4), (z0 + z1) / 2 + .5, z1 - 4]
        for y in ys[1:3]: m.box((x - 1.2, y - 1.1, z0), (x + 1.2, y + 1.1, z1), 'Paint', TR, bevel=.4, along=2, shift=(.2, .2))
        m.box((x - 1.2, a, zz[1] - 1.1), (x + 1.2, b, zz[1] + 1.1), 'Paint', TR, bevel=.4, along=1, shift=(.2, .2)); g.box((x - .15, a + 4, z0 + 3), (x + .15, b - 4, z1 - 3), 'Glass', bevel=0)
        for i in range(3):
            for j in range(2): y0, y1, e0, e1 = ys[i] + (1.1 if i else 0), ys[i + 1] - (1.1 if i < 2 else 0), zz[j] + (1.1 if j else 0), zz[j + 1] - (0 if j else 1.1); f.card([(x + .4, y1, e0), (x + .4, y0, e0), (x + .4, y0, e1), (x + .4, y1, e1)], 'Frost')
    s = Model('Farm_SillSnow'); s.sheet(lambda u, v: (-15 - 10 * v, a + (b - a) * u, c - 2 + (10 + 6 * math.sin(4 * u + 1)) * min(1, 9 * u, 9 * (1 - u)) * (1 - .8 * v)), 20, 5, 'Snow', size=(140, 10)); s.box((-26, a - 6, c - 8), (-14, b + 6, c - 3), 'Paint', TR, bevel=.6)
    # the porch, as far as it can be seen: two posts, a rail, snow up to it
    for y in (-215, 20): s.box((-190, y - 6, -20), (-178, y + 6, 250), 'Paint', (.45, .45, .42), bevel=1, along=2)
    s.box((-188, -300, 82), (-180, 300, 88), 'Paint', (.45, .45, .42), bevel=1, along=1); s.sheet(lambda u, v: (-187 + 12 * (v - .5), -300 + 600 * u, 88 + 7 * math.sin(math.pi * v) ** .6 * (1 + .2 * math.sin(19 * u))), 30, 5, 'Snow', size=(600, 14)); s.box((-190, -320, -8), (-14, 320, -2), 'Planks', (.5, .5, .5), 0); s.box((-210, -320, 244), (-14, 320, 250), 'Planks', (.3, .3, .3), 0)
    s.sheet(lambda u, v: (-190 + 176 * u, -300 + 600 * v, -2 + 14 * (1 - u) ** 2 * (1 + .3 * math.sin(11 * v)) + .6 * math.sin(17 * u + 23 * v)), 12, 30, 'Snow', size=(176, 600))
    # curtains: two thin halves on a wire, pulled as far apart as they go
    k = Model('Farm_Curtain'); T = (.46, .42, .34); k.tube([(7, a - 16, 199), (6.4, (a + b) / 2, 198.2), (7, b + 16, 199)], .4, 'Steel', (.6, .55, .45), seg=6)
    for y0, y1, s_ in ((a - 14, a + 17, 1), (b + 14, b - 13, -1)):
        def cu(u, v, y0=y0, y1=y1, s_=s_): tie = math.exp(-((v - .62) / .16) ** 2); w = 1 - .42 * tie; o = 1.8 * math.sin(u * 34 + .8 * math.sin(v * 5)) * (1 - .3 * tie) + .7 * math.sin(u * 71 + 2); return (7 + o * (.75 + .3 * v), y0 + (y1 - y0) * u * w + .8 * math.sin(v * 9 + u * 6), 200 - (99 + 1.5 * math.sin(u * 8)) * v + 1.4 * abs(math.sin(u * 34)) * (v < .02))
        cloth(k, cu, 60, 16, 'Canvas', T, (60, 100), .25); k.tube([cu(u, .62) for u in np.linspace(0, 1, 40)], .9, 'Canvas', (.30, .12, .10), seg=6)

# ---------------------------------------------------------------- the range
def cooker():
    """The black range with its closet and pipe. Zero is the wall behind its middle; it looks to -x and is 118 wide."""
    m = Model('Farm_Range'); I, I2, G = IRON, (.055, .052, .050), 'Plain'; y0, y1 = -59, 59; box = m.box
    m.box((-82, -72, 0), (0, 72, 2.4), 'Brick', (.42, .24, .18), .5)      # it stands on a slab of bricks
    for x in (-66, -8):
        for y in (-53, 53): m.tube(curve([(x, y, 15), (x * 1.03, y * 1.05, 10), (x * 1.02, y * 1.03, 5), (x * 1.06, y * 1.08, 2.4)], 3), curve([4, 3, 2.2, 3.4], 3), G, I, seg=8)
    box((-68, y0, 14), (-6, y1, 72), G, I, 1.6); box((-71, y0 - 2, 72), (-4, y1 + 2, 77), G, I2, 1.6, seg=3); box((-70, y0 - 1, 14), (-6, y1 + 1, 18), G, I2, 1)
    m.tube([(-73, y0 - 1, 70), (-77, y0 - 1, 71), (-77, y1 + 1, 71), (-73, y1 + 1, 70)], 1.1, 'Chrome', NICKEL, seg=8)      # the rail before it
    for i, x in enumerate((-52, -25)):      # six lids, one of them not quite in its hole
        for j, y in enumerate((-40, -13, 14)):
            m.at((x, y + 1, 77), (1.5 if (i, j) == (0, 0) else 0, 0, 37 * i + 60 * j)); m.lathe([[11.4, -.2], [11.4, .3], [10.4, .5], [10.2, .25], [9.8, .55], [3, .65], [2.6, .3], [.1, .3]], G, I2, seg=28, cap=False); m.box((3.6, -.9, .5), (7.2, .9, 1.0), G, DARK, .1); m.at()
    box((-62, 30, 76), (-10, 57, 84), G, I2, 1.4); box((-60, 32, 84), (-12, 55, 85.4), 'Chrome', NICKEL, .5)      # the water tank on its right
    # fire door on the left (towards -y), shut: three small panes of mica gone brown, a mound of embers behind them; the ash door below it; the oven
    box((-68.9, -52, 47), (-68.1, -29, 65), G, (.012, .010, .010), 0); r = random.Random(3)
    for y0_, y1_, z0_, z1_ in ((-57, -50, 44, 69), (-31, -24, 44, 69), (-51, -30, 44, 51), (-51, -30, 62.5, 69)): box((-74, y0_, z0_), (-68, y1_, z1_), G, I2, .9)
    for y in (-44, -37): box((-74.2, y - .9, 50), (-72.4, y + .9, 63.5), G, I2, .5)
    m.tube([(-74.2, -50.6, 50.6), (-74.2, -30.4, 50.6), (-74.2, -30.4, 62.9), (-74.2, -50.6, 62.9)], .55, 'Chrome', NICKEL, seg=6, closed=True)
    for i in range(46):
        y = r.uniform(-49.5, -31.5); h = 51 + 5.4 * math.exp(-((y + 42) / 6) ** 2) * r.random(); q = r.uniform(.7, 1.5); m.at((-70.4 + r.uniform(-.6, .8), y, h), (r.uniform(-50, 50), r.uniform(-20, 20), r.uniform(-30, 30))); m.box((-.8, -q, -.6 * q), (.8, q, .6 * q), r.choice(('FarmEmber', 'FarmEmber', 'FarmEmber', 'FarmFire', G, G, G)), (.03, .022, .02), bevel=.25, seg=1)
    m.at()
    m.add([(-72.6, y, z) for y, z in ((-50.4, 50.6), (-30.6, 50.6), (-30.6, 62.8), (-50.4, 62.8))], [[0, 1, 2, 3]], 'Glass')
    for z in (49, 64): m.tube([(-73.6, -57.6, z - 2.4), (-73.6, -57.6, z + 2.4)], .9, 'Chrome', NICKEL, seg=7)
    m.tube(curve([(-74, -27, 56), (-77, -27, 56.4), (-78, -27, 54), (-77.4, -27, 49)], 3), .7, 'Chrome', NICKEL, seg=7); m.ball((-77.4, -27, 48.4), 1.1, 'Chrome', NICKEL, seg=8, rings=6)
    box((-70, -57, 20), (-68, -24, 41), G, I2, .6); [box((-70.5, -52 + 5 * i, 27), (-69.6, -49.6 + 5 * i, 35), G, (.010, .009, .009), .1) for i in range(5)]; box((-70.7, -43.4, 27.4), (-70.4, -42.2, 29.4), 'FarmEmber', bevel=0); box((-71.6, -53, 35.6), (-69.8, -28, 37.4), G, I, .4)      # the damper stands a finger open
    m.ball((-72, -40, 23.5), 1.5, 'Chrome', NICKEL, seg=10, rings=7)
    box((-70.6, -21, 22), (-68, 34, 68), G, I2, 1); box((-71.6, -16, 27), (-70, 29, 63), G, I, .8); box((-72.3, -9, 32), (-71, 22, 46), 'Chrome', NICKEL, .5); m.tube([(-70.5, 26, 57), (-75, 26, 57), (-75.6, 18, 57), (-75, 10, 57), (-70.5, 10, 57)], .9, 'Chrome', NICKEL, seg=8)
    m.at((-71.4, 6.5, 54.5), (0, -90, 0)); m.lathe([[4.6, 0], [4.8, .7], [4.2, 1]], 'Chrome', NICKEL, seg=20); m.lathe([[4, 1.02], [.1, 1.04]], G, WHITE, seg=20, cap=False); m.tube([(0, 0, 1.3), (2.4, 2.4, 1.3)], .25, G, (.4, .03, .02), seg=5); m.at()
    for z in (24, 65): m.tube([(-70.8, -21, z - 3), (-70.8, -21, z + 3)], .9, 'Chrome', NICKEL, seg=7)
    # back plate and the warming closet
    box((-9, y0, 77), (-4, y1, 134), G, I, .8); [m.tube(curve([(-8, s * 50, 100), (-15, s * 50, 112), (-27, s * 50, 122), (-34, s * 50, 131)], 5), [2, 1.8, 1.6, 1.5, 1.5, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.6], 'Chrome', NICKEL, seg=7) for s in (-1, 1)]
    box((-36, y0 - 1, 131), (-4, y1 + 1, 134.5), G, I2, 1); m.extrude([(-6, 134), (-34, 134), (-34.5, 138), (-31, 149), (-24, 155.5), (-6, 157)], 1, y0 + 2, y1 - 2, G, I2, cuts=1); box((-38, y0 - 2, 155.6), (-3, y1 + 2, 158), G, I2, .8); m.tube([(-36.5, y0, 135.6), (-36.5, y1, 135.6)], .8, 'Chrome', NICKEL, seg=7); m.ball((-34.6, 0, 145), 1.6, 'Chrome', NICKEL, seg=10, rings=7)
    # pipe: up, an elbow, into the chimney; the joints are gone brown
    P_ = (.060, .056, .053); m.tube([(-20, -20, 78), (-20, -20, 131)], 8, G, P_, seg=18); m.tube([(-20, -20, 157), (-20, -20, 196), (-18.5, -20, 205), (-13, -20, 211), (0, -20, 212)], 8, G, P_, seg=18); [m.tube([(-20, -20, z), (-20, -20, z + 2.2)], 8.6, G, (.10, .07, .05), seg=18) for z in (157.5, 178, 195)]; m.at((-1.2, -20, 212), (0, -90, 0)); m.lathe([[14, 0], [14, .8], [9, 1.6]], 'Steel', (.5, .42, .34), seg=28); m.at(); m.tube([(-20, -29, 170), (-20, -33, 170), (-20, -33, 173)], .4, 'Steel', (.4, .4, .4), seg=5)
    shade(m, 0, lambda x, y, z: (1.0, .95, .90) if z > 60 else (1.15, 1.05, .95))
    # what stands on it. The kettle is hot, the big pot is full of nothing but water
    m.at((-26, -39, 77.6), (0, 0, 205)); kettle(m); m.at((-27, 15, 77.6)); m.lathe([[14, 0], [15, .8], [15.4, 20], [16, 21], [15.2, 21.4], [14.6, 20], [14.2, 2]], 'Enamel', (.13, .19, .30), seg=30, cap=False); m.lathe([[14.8, 17.5], [.1, 17.5]], 'Glass', seg=24, cap=False); m.lathe([[14.4, 16.8], [.1, 16.8]], G, (.02, .022, .025), seg=24, cap=False)
    for s in (-1, 1): m.tube(curve([(0, s * 15.4, 17), (0, s * 19, 18), (0, s * 19, 14), (0, s * 15.3, 13)], 3), .7, 'Enamel', (.13, .19, .30), seg=6)
    m.tube([(5, -4, 6), (13, -12, 24), (17, -15.5, 31)], [.7, .6, .8], 'Wood', (1.7, 1.5, 1.2), seg=7)
    m.at((-52, -12, 77.6), (0, 0, 160)); m.lathe([[10, 0], [11.4, .6], [13, 4.4], [12.6, 4.6], [11, 1.2], [.1, 1]], G, I, seg=28, cap=False); m.strip(curve([(12, 0, 3.6, 1.6, .5), (18, 0, 4.6, 1.0, .5), (26, 0, 5.4, 1.3, .55), (30, 0, 5.4, 1.4, .4)], 3), G, I); m.at()
    cloth(m, lambda u, v: (-77 + (1.6 if v < .5 else -1.6) * min(1, abs(v - .5) * 9) + .6 * math.sin(9 * u + 5 * v), 36 + 19 * u, 72.4 - (30 if v < .5 else 38) * abs(2 * v - 1) + 1.1 * math.sin(6 * u)), 8, 22, 'Canvas', (.55, .50, .42), (19, 68), .25)      # a dish towel over the rail
    m.at((-22, 38, 158)); m.lathe([[5, 0], [5.4, .4], [5.4, 11], [5.6, 11.4], [5.6, 13], [.1, 13.4]], 'Enamel', (.45, .12, .08), seg=20, cap=False); m.at((-20, 22, 158)); m.lathe([[4.2, 0], [4.4, .3], [4.4, 8.6], [4.6, 9], [4.6, 10.4], [.1, 10.8]], 'Enamel', (.45, .12, .08), seg=20, cap=False); m.at((-24, 2, 158), (0, 0, 20)); m.box((-4, -7, 0), (4, 7, 5), 'Plain', (.10, .15, .22), .3); m.at()
    return m
def kettle(m, tint=(.055, .052, .050), mat='Plain'):
    m.lathe([[10, 0], [11.6, .8], [12.4, 5], [11.6, 10], [8, 14], [5.4, 15.2]], mat, tint, seg=26); m.lathe([[5.6, 15.2], [5, 16.2], [1.4, 17], [1, 18], [1.8, 19.4], [.2, 20.2]], mat, tint, seg=18, cap=False); m.tube(curve([(9, 0, 6), (15, 0, 9), (18, 0, 14), (21, 0, 15.4)], 4), curve([2.6, 2, 1.4, 1.2], 4), mat, tint, seg=9); m.tube(curve([(6, 0, 13.6), (5.4, 0, 21), (0, 0, 25), (-6.4, 0, 21), (-7, 0, 13.4)], 5), .55, 'Steel', (.4, .38, .36), seg=6); m.tube([(3.6, 0, 23.6), (0, 0, 25), (-3.8, 0, 23.8)], 1.2, 'Wood', seg=8)

def split(m, at, rot, l, r, seed):
    """A quarter of a log: bark outside, pale wood inside."""
    q = random.Random(seed); n = 6; A = [math.radians(-48 + 96 * i / n) for i in range(n + 1)]; O = [(r * math.cos(a) * (1 + .05 * q.uniform(-1, 1)), r * math.sin(a)) for a in A]; m.at(at, rot); old = m.M
    V = [(x, y, z) for x in (-l / 2, l / 2) for y, z in [(-.2, 0), *O]]; k = n + 2; m.add(V, [[1 + i, 2 + i, k + 2 + i, k + 1 + i] for i in range(n)], 'Shingle', (.62, .50, .42), smooth=True, along=0); m.add(V, [[0, 1, k + 1, k], [0, k, k + k - 1, k - 1]], 'Pine', (1.0, .84, .66), along=0); m.add(V, [list(range(k)), list(range(k, 2 * k))], 'Pine', (.92, .74, .55)); m.at()
def woodbox():
    m = Model('Farm_WoodBox'); T = (.52, .46, .40); [m.box(a, b, 'Pine', T, .5, along=k) for a, b, k in (((-26, -36, 2), (26, -33.6, 44), 0), ((-26, 33.6, 2), (26, 36, 44), 0), ((23.6, -34, 2), (26, 34, 60), 1), ((-26, -34, 2), (-23.6, 34, 34), 1), ((-25, -35, 1), (25, 35, 3), 1))]; r = random.Random(5)
    for j in range(4):
        for i in range(5): split(m, (-17 + 8.6 * i + r.uniform(-1, 1) + (j % 2) * 3, r.uniform(-4, 4), 9 + 9.6 * j + r.uniform(-1, 1)), (r.uniform(-4, 4) + 90 * (r.random() < .5), 0, 90 + r.uniform(-7, 7)), r.uniform(48, 60), r.uniform(8, 10), i + 9 * j) if not (j == 3 and i in (0, 4)) else None
    m.tube([(-29, 18, 1), (-27.5, 16, 40), (-26.8, 15.4, 74)], [.7, .6, .7], 'Plain', IRON, seg=6); m.tube([(-29, 18, 1), (-32, 15, 2)], .6, 'Plain', IRON, seg=6); m.ball((-26.7, 15.2, 76), 1.7, 'Chrome', NICKEL, seg=8, rings=6)
    for i in range(24): m.at((r.uniform(-44, 34), r.uniform(-44, 44), .3), (0, r.uniform(-6, 6), r.uniform(0, 180))); m.box((-r.uniform(1, 3), -.5, 0), (r.uniform(1, 3), .5, .5), 'Pine', (.8, .62, .45), 0)
    m.at()

# ---------------------------------------------------------------- table and chairs
def table():
    """Scrubbed until the grain stands up. Zero is its middle on the floor, 200 along y, 84 across."""
    m = Model('Farm_Table'); r = random.Random(2)
    for i in range(5): m.box((-42 + 16.8 * i + .12, -92, TT - 3.2), (-25.2 + 16.8 * i - .12, 92, TT + .12 * (i % 2)), 'Pine', tuple(q * (.94, 1.04, .98, 1.06, .92)[i] for q in (.78, .70, .58)), bevel=.35, along=1)
    for s in (-1, 1): m.box((-42.3, s * 92, TT - 3.3), (42.3, s * 100, TT + .1), 'Pine', (.74, .66, .54), bevel=.7, along=0)
    n0 = len(m.bm.faces); G = (.20, .22, .20)
    for x in (-34, 34):
        for y in (-84, 84): m.box((x - 4, y - 4, 56), (x + 4, y + 4, TT - 3), 'Wood', G and (1.1, 1, .95), .6, along=2); m.at((x, y, 0)); m.lathe([[2.4, 0], [2.9, 1.5], [2.2, 4], [3.3, 20], [4.0, 38], [3.4, 47], [2.6, 49], [4.2, 52], [4.2, 54], [3.4, 56.5]], 'Wood', (1.1, 1, .95), seg=16); m.at()
    for x in (-36, 36): m.box((x - 1.2, -82, 60), (x + 1.2, 82, TT - 3), 'Wood', (1.1, 1, .95), .4, along=1)
    for y in (-86, 86): m.box((-32, y - 1.2, 60), (32, y + 1.2, TT - 3), 'Wood', (1.1, 1, .95), .4, along=0)
    m.box((-38.2, -20, 61), (-36.6, 24, 71.5), 'Wood', (1.2, 1.1, 1), .5, along=1); m.at((-38, 2, 66), (0, -90, 0)); m.lathe([[.9, 0], [.8, 1.4], [1.8, 2.4], [1.7, 3.4], [.1, 3.8]], 'Wood', (.8, .7, .6), seg=12); m.at(); return m

def chairs():
    """Six, no two of them bought together. Zero on the floor, whoever sits looks to +x."""
    T = 'Wood'
    m = Model('Farm_ChairLadder'); c = (1.5, 1.25, 1.0)       # ladder back, a seat of rush
    for s in (-1, 1): m.tube([(-19, s * 18, 0), (-19, s * 18, 45), (-20.5, s * 18, 75), (-24, s * 18, 106)], [1.7, 2, 1.9, 1.4], T, c, seg=9); m.ball((-24.2, s * 18, 108), (1.9, 1.9, 2.4), T, c, seg=9, rings=7); m.tube([(19, s * 21, 0), (19, s * 21, 47)], [1.6, 2], T, c, seg=9); [m.tube([(19, s * 21, z), (-19, s * 18, z)], 1.1, T, c, seg=7) for z in (12, 27)]
    [m.tube([(19, -21, z), (19, 21, z)], 1.1, T, c, seg=7) for z in (16, 31)]; m.tube([(-19, -18, 20), (-19, 18, 20)], 1.1, T, c, seg=7)
    for z, h in ((57, 7), (74, 8), (91, 9)): 
        for d in (0, -1.0): m.sheet(lambda u, v, z=z, h=h, d=d: (-19.4 - 4.2 * ((z - 45) / 60) ** 2 - 2.0 * math.sin(math.pi * u) + d, -18 + 36 * u, z + h * v * (1 - .3 * abs(2 * u - 1) ** 2)), 10, 2, T, c, size=(36, 8))
    def rush(u, v): x, y = -19 + 38 * u, (-18 - 3 * u) * (1 - 2 * v); a, b = abs(2 * u - 1), abs(2 * v - 1); k = max(a, b); return (x, y, 46.4 - 1.8 * (1 - k) + .35 * math.sin(k * 60) + .5 * (1 - abs(a - b)) ** 8)
    m.sheet(rush, 26, 26, 'Canvas', (.55, .42, .22), size=(38, 40)); m.sheet(lambda u, v: (lambda p: (p[0], p[1], 43.6))(rush(u, v)), 4, 4, 'Canvas', (.4, .3, .16), size=(38, 40)); [m.tube([(-19, s * 18.4, 45), (19, s * 21.4, 45)], 1.8, 'Canvas', (.5, .38, .2), seg=8) for s in (-1, 1)]; m.tube([(19.6, -21, 45), (19.6, 21, 45)], 1.8, 'Canvas', (.5, .38, .2), seg=8); m.tube([(-19.4, -18, 45), (-19.4, 18, 45)], 1.8, 'Canvas', (.5, .38, .2), seg=8)
    m = Model('Farm_ChairHoop'); c = (.10, .13, .11); p = 'Plain'         # a hoop back with rods, painted green long ago
    def seat(u, v): a = 2 * math.pi * u; q = 1.0; r = v; x = 21 * r * math.cos(a) * (1 - .05 * math.cos(a)); y = 21.5 * r * math.sin(a) * (1 + .06 * math.cos(a)); return (x, y, 45 - 1.6 * (1 - r ** 2) * (1 - .5 * math.exp(-(y / 4) ** 2) * (x > 0)) - 1.0 * max(0, r - .92) / .08)
    m.sheet(seat, 30, 7, p, c, size=(60, 20)); m.sheet(lambda u, v: (lambda q: (q[0] * (1 - .16 * v), q[1] * (1 - .16 * v), q[2] - 3.4 * v))(seat(u, 1)), 30, 3, p, c, size=(130, 4)); m.sheet(lambda u, v: (17.6 * v * math.cos(6.2832 * u), 18 * v * math.sin(6.2832 * u), 40.7), 16, 1, p, c)
    for x, y in ((12, 12), (12, -12), (-12, 11), (-12, -11)): m.tube([(x, y, 41.5), (x * 1.35, y * 1.35, 24), (x * 1.72, y * 1.68, 0)], [1.5, 2.0, 1.1], p, c, seg=9)
    [m.tube([(15.6, s * 15.6, 22), (-15.6, s * 14.6, 22)], [1.0, 1.0], p, c, seg=7) for s in (-1, 1)]; m.tube([(0, -15, 22), (0, 15, 22)], 1, p, c, seg=7); H_ = [(-15 - 9 * (z - 44) / 50, y, z) for y, z in [(18.5 * math.cos(a) * (1.0), 44 + 52 * math.sin(a) ** .8) for a in np.linspace(.02, math.pi - .02, 26)]]; m.tube(H_, 1.25, p, c, seg=8)
    for i in range(7): y = -13.5 + 4.5 * i; z = 44 + 52 * (1 - (y / 18.5) ** 2) ** .4; m.tube([(-14.5, y * .8, 44), (-15 - 9 * (z - 44) / 50, y, z)], [.75, .55], p, c, seg=6)
    shade(m, 0, lambda x, y, z: 2.4 if (z > 88 or (44 < z < 46 and x > 14)) else 1)      # rubbed pale on top and at the front edge
    m = Model('Farm_ChairTube'); q = 'Chrome'          # chromed pipe and red plastic, from the fifties
    for s in (-1, 1): m.tube(curve([(-24, s * 17, 86), (-21, s * 19, 66), (-18.5, s * 20, 46), (-18, s * 20, 41), (-14, s * 20, 39), (12, s * 20, 40), (17, s * 20, 39), (18, s * 20, 35), (20, s * 20.5, 0)], 4), 1.2, q, NICKEL, seg=9); m.tube([(-12, s * 20, 38.6), (-21, s * 21, 0)], 1.2, q, NICKEL, seg=9)
    m.tube([(17, -20, 38), (17, 20, 38)], 1, q, NICKEL, seg=7); m.tube([(-14, -20, 38), (-14, 20, 38)], 1, q, NICKEL, seg=7)
    def pad(cx, cz, a, b, h, up): return lambda u, v: (lambda t, r: cx(a * r * abs(math.cos(t)) ** .5 * np.sign(math.cos(t)), b * r * abs(math.sin(t)) ** .5 * np.sign(math.sin(t)), h * (1 - r ** 6) ** .5 * up))(6.2832 * u, v)
    for up in (1, -.4): m.sheet(pad(lambda x, y, z: (x + .5, y, 43 + z), 0, 20.5, 20, 4, up), 32, 8, 'Vinyl', size=(60, 24)); m.sheet(pad(lambda x, y, z: (-21.6 + z * .8 - .14 * (x) - 1.8 * (1 - (y / 19) ** 2), y, 76 + x), 0, 11, 19, 2.8, up), 32, 8, 'Vinyl', size=(60, 20))
    m.strip([(6, -7, 46.7, 5, .15), (11, -6, 46.4, 5, .15), (15, -5, 45.8, 4.6, .15)], 'Plain', (.30, .30, .31)) # a tear closed with tape
    m = Model('Farm_ChairSlat'); c = (.24, .30, .36)          # a plain kitchen chair, blue over white
    m.box((-20, -20, 42.5), (20, 20, 45.4), 'Pine', c, 1.1, along=0)
    for s in (-1, 1): m.box((15, s * 16 - 1.8, 0), (18.4, s * 16 + 1.8, 43), 'Pine', c, .5, along=2); m.extrude([(-20, 0), (-16.6, 0), (-16.4, 46), (-21, 92), (-24, 92), (-20, 46)], 1, s * 16 - 1.7, s * 16 + 1.7, 'Pine', c); m.box((-18, s * 16 - 1, 17), (16, s * 16 + 1, 21), 'Pine', c, .4, along=0)
    m.box((15.6, -16, 27), (17.6, 16, 31), 'Pine', c, .4, along=1); [m.at((-18.7 - 4.2 * (z - 46) / 46, 0, z), (0, -5, 0)) and m.box((-1, -16, 0), (1, 16, h), 'Pine', c, .4, along=1) for z, h in ((55, 5), (66, 5), (79, 11))]; m.at(); shade(m, 0, lambda x, y, z: (2.0, 1.75, 1.55) if (z > 90 or (z > 44 and x > 17) or z < 3) else 1)
    m = Model('Farm_ChairBent'); c = (.95, .75, .62)      # steamed beech
    m.at((0, 0, 0)); m.lathe([[19.4, 42.6], [20.4, 43.4], [20.4, 45.6], [19.4, 46.2]], T, c, seg=30, cap=False); m.sheet(lambda u, v: (19.6 * v * math.cos(6.2832 * u), 19.6 * v * math.sin(6.2832 * u), 45.7 - 1.1 * (1 - v * v)), 26, 5, T, tuple(1.3 * w for w in c), size=(60, 20)); m.sheet(lambda u, v: (19.4 * v * math.cos(6.2832 * u), 19.4 * v * math.sin(6.2832 * u), 42.7), 20, 1, T, c)
    [m.tube([(x * .72, y * .72, 43), (x * .9, y * .9, 22), (x, y, 0)], [1.7, 1.5, 1.1], T, c, seg=8) for x, y in ((18, 17), (18, -17), (-20, 14), (-20, -14))]; m.tube([(15 * math.cos(t), 15 * math.sin(t), 24) for t in np.linspace(0, 6.2832, 25)[:-1]], 1.0, T, c, seg=7, closed=True)
    m.tube([(-14 - 9 * ((z - 44) / 46) ** 1.2, y, z) for y, z in [(18 * math.cos(a) * (1 - .15 * math.sin(a)), 44 + 46 * math.sin(a) ** .7) for a in np.linspace(.01, math.pi - .01, 24)]], 1.5, T, c, seg=9); m.tube([(-14 - 9 * (max(0, z - 44) / 46) ** 1.2, y, z) for y, z in [(10.5 * math.cos(a) * (1 - .1 * math.sin(a)), 44 + 33 * math.sin(a) ** .7) for a in np.linspace(.01, math.pi - .01, 20)]], 1.1, T, c, seg=8)
    hall_chair(); m = MODELS.pop('Hall_Chair'); m.name = 'Farm_ChairPlain'; MODELS[m.name] = m

def plate(m, r=12, tint=WHITE, line=(.05, .08, .20), seg=26): m.lathe([[r * .52, 0], [r * .58, .35], [r * .84, 1.5], [r, 2.2], [r, 2.5], [r * .84, 2.0], [r * .6, .95], [.1, .8]], 'Plain', tint, seg=seg, cap=False); m.lathe([[r * .90, 2.24], [r * .97, 2.5]], 'Plain', line, seg=seg, cap=False)
def flour():
    """Zero is the middle of the table top. The powder itself is painted (Farmtop: the same boards, with flour on them, thick by the dough and nothing at the far end; farmhouse_signs.py), here it is laid
    over the top as one skin that rises where it lies deep. A hand has swept a path through it, four fingers have dragged to the edge on the side of the door, a ring shows where the bowl stood."""
    m = Model('Farm_Flour'); r = random.Random(9); T = (.90, .87, .80); nx, ny = 46, 110; DEEP = np.load(TEX + 'Farmtop_deep.npy')
    def top(u, v):
        x, y = -42.25 + 84.5 * u, -99.9 + 199.8 * v; j, i = min(255, int(u * 256)), min(255, int(v * 256)); rim = min(u * nx, (1 - u) * nx, v * ny, (1 - v) * ny) < .5; return (x, y, -.12 if rim else .27 + 1.0 * float(DEEP[j, i]))
    V = [top(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]; UV = lambda i, j: (.002 + .996 * j / ny, 1 - .002 - .996 * i / nx)
    m.add(V, [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(ny) for i in range(nx)], 'Farmtop', uv=[[UV(i, j), UV(i + 1, j), UV(i + 1, j + 1), UV(i, j + 1)] for j in range(ny) for i in range(nx)], smooth=True)
    def crumbs(n, x, y, sx, sy, z, big):
        for _ in range(n): p, q, s = r.gauss(x, sx), r.gauss(y, sy), r.uniform(.12, big); m.add([(p - s, q, z), (p, q - s * .8, z), (p + s, q + s * .2, z), (p, q + s, z), (p, q, z + s * .4)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'Snow', T) if z < 0 or (abs(p) < 41 and abs(q) < 99) else None
    crumbs(110, 4, -56, 17, 24, .5, .3)
    for x, y, a_, b_ in ((-59, -62, 9, 19), (-54, -18, 5, 9), (52, -76, 5, 13)): crumbs(260, x, y, a_, b_, -TT + .2, .42); crumbs(200, x + 1, y + 3, a_ * .45, b_ * .45, -TT + .22, .8)      # and on the floor under the edge
    # the pin, left where it rolled; the dough, cut and drying; the bag, tipped over
    m.at((-7, -36, 3.4), (0, 90, -28)); m.lathe([[.4, -21.5], [1.5, -20.6], [1.7, -17], [1.0, -13.4], [2.7, -13], [2.9, -12], [2.9, 12], [2.7, 13], [1.0, 13.4], [1.7, 17], [1.5, 20.6], [.4, 21.5]], 'Pine', (.78, .60, .42), seg=20)
    D = (.74, .60, .39); fl = (.90, .84, .72); ph = [r.uniform(0, 6.3) for _ in range(9)]; cuts = ((-5, -8), (4, -11), (-2, 1), (7, -2))
    def dough(u, v):      # rolled out thin: a ragged edge, waves from the pin, dried and lifted on one side
        a = 6.2832 * u; q = 1 + .06 * math.sin(2 * a + 1) + .035 * math.sin(5 * a + ph[0]) + .02 * math.sin(11 * a + ph[1]); x, y = 17 * v * math.cos(a) * q, 21 * v * math.sin(a) * q; z = 1.15 + .16 * math.sin(.55 * (x * .87 + y * .5) + ph[2]) + .22 * math.sin(.21 * x - .3 * y + ph[3]) + .9 * max(0, v - .8) * 5 * max(0, math.cos(a - 2.4)) ** 3
        for c, d in cuts: k = math.hypot(x - c, y - d); z -= .55 * math.exp(-((k - 3.5) / .42) ** 2)
        return (x, y, z if v < .985 else -.05)
    m.at((6, -64, .75)); n0 = len(m.bm.faces); m.sheet(dough, 64, 30, 'Plain', D, size=(40, 40)); shade(m, n0, lambda x, y, z: (lambda k: tuple(1 + (f / d - 1) * k for f, d in zip(fl, D)))(max(0, min(1, .5 + .55 * math.sin(x * .31 + y * .17 + ph[4]) * math.sin(y * .37 + ph[5]) + .3 * math.sin(x * 1.1 - y * .9)))) if z > .5 else .8)
    m.at((17, -36, .5)); n0 = len(m.bm.faces)       # the piece that was still to be rolled: folded over once, two thumbs pushed into it, its skin cracked
    def lump(u, v):
        a, t = 6.2832 * u, math.pi * v; c, s = math.cos(a), math.sin(a); q = math.sin(t); x, y, z = 8.8 * q * c, 7.8 * q * s, 4.2 - 4.9 * math.cos(t); k = 1 + .05 * math.sin(2 * a + ph[6]) + .035 * math.sin(3 * a + 4 * t) + .015 * math.sin(9 * a + 7 * t); x, y = x * k, y * k
        z -= 1.5 * math.exp(-((y - 1.2 - .12 * x) / .8) ** 2) * (z > 5) + 1.7 * math.exp(-((x - 2.6) ** 2 + (y + 3.2) ** 2) / 2.4) * (z > 5) + 1.5 * math.exp(-((x + 1.6) ** 2 + (y + 3.6) ** 2) / 2.2) * (z > 5); return (x, y, max(-.3, z))
    m.sheet(lump, 44, 26, 'Plain', D, size=(40, 24)); shade(m, n0, lambda x, y, z: (.62, .54, .46) if z < .6 else tuple((1 + (f / d - 1) * max(0, min(1, .35 + .6 * math.sin((x - 17) * .5 + ph[7]) * math.sin(y * .6 + ph[8])))) * (1 - .22 * math.exp(-((y + 36 - 1.2 - .12 * (x - 17)) / .7) ** 2)) for f, d in zip(fl, D)))
    m.at((25, -80, 6.7), (0, 0, 118)); u0, v0, u1, v1 = SPOT['flourbag']; nu, nv = 40, 16
    def bag(u, v): t = 6.2832 * u; k = 1 - .16 * v; w = .5 * math.sin(7 * v + 2 * t) + .28 * math.sin(17 * v - 5 * t) + .2 * math.sin(31 * v + 3 * t); return (-13 + 27 * v + (.5 * math.sin(3 * t) + .4 * math.sin(8 * t)) * v, 9.4 * k * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)) + w, 6.4 * k * math.copysign(abs(math.sin(t)) ** .6, math.sin(t)) * (1 - .10 * math.sin(3 * v + 1)) + w)
    m.add([bag(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)], [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv) for i in range(nu)], 'Farm', uv=[[(u1 + (u0 - u1) * (i + p) / nu, v0 + (v1 - v0) * (j + q) / nv) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(nv) for i in range(nu)], smooth=True)      # paper, printed on both sides
    m.sheet(lambda u, v: tuple(np.multiply(bag(u, 0), (1, v, v))), 28, 3, 'Plain', (.55, .47, .34), size=(50, 10)); m.sheet(lambda u, v: tuple(np.multiply(bag(u, .7), (1, .96 * v, .9 * v)) - np.array((0, 0, 2.2 * (1 - v)))), 28, 4, 'Snow', T, size=(20, 20)); m.at()
def modern():
    """What says that it is this year, and has no power: a school bag under the coats, a charger with nothing on it, a smoke alarm somebody took the battery out of."""
    m = Model('Farm_Backpack'); C, C2 = (.05, .17, .19), (.035, .04, .045); ph = (1., 2.2, 4.1)
    def sack(w, d, h, x0, z0): return lambda u, v: (lambda a, k: (x0 + d * k * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)) + 2.2 * v * v, w * k * math.copysign(abs(math.sin(a)) ** .55, math.sin(a)) + 1.2 * v + .5 * math.sin(9 * v + 2 * a), z0 + h * v + .5 * math.sin(3 * a + ph[0]) * v - (2.2 * math.cos(a) * v * v)))(6.2832 * u, max(.02, min(1, 14 * v + .75) * (1 - max(0, v - .62) ** 2 * 5.2) ** .5 * (1 + .04 * math.sin(11 * v + ph[1]))))
    m.sheet(sack(14.5, 8, 41, 0, .1), 40, 26, 'Wool', C, size=(80, 42)); m.sheet(sack(11, 3.6, 21, -8.4, 2.5), 32, 16, 'Wool', C2, size=(50, 21))
    m.tube([sack(14.7, 8.2, 41, 0, .1)(.5 + .5 * t, .66 + .10 * math.sin(math.pi * t)) for t in np.linspace(-.52, .52, 25)], .35, 'Plain', C2, seg=5); m.tube([sack(11.2, 3.8, 21, -8.4, 2.5)(.5 + .5 * t, .70) for t in np.linspace(-.5, .5, 17)], .3, 'Plain', (.30, .30, .30), seg=5)
    m.tube(curve([(5, -3.4, 38), (4, -2.6, 43.5), (4, 2.6, 43.5), (5, 4.6, 38)], 4), .7, 'Wool', C2, seg=6); [m.strip([(6 + 4 * math.sin(math.pi * t), s * (7 + 2.5 * t), 36 - 33 * t, 2.1, .4) for t in np.linspace(0, 1, 9)], 'Wool', C2, seg=6) for s in (-1, 1)]
    m.tube([(-12.2, 6, 17), (-12.8, 6.3, 14.5)], .12, 'Steel', (.5, .5, .5), seg=4); m.ball((-13.2, 6.4, 12.6), (1.2, 1.7, 1.9), 'Plain', (.55, .42, .06), seg=10, rings=8)      # somebody's keyring, a yellow duck
    m = Model('Farm_Charger'); W_ = (.62, .62, .60)      # looks to +y, on the wall
    m.box((-3.6, 0, -5.8), (3.6, .6, 5.8), 'Plain', W_, .4); [m.box((s * 1.1 - .15, .55, z - .7), (s * 1.1 + .15, .72, z + .7), 'Plain', DARK, 0) for s in (-1, 1) for z in (2.6, )]; m.box((-1.4, .6, -4.2), (1.4, 3.4, -1.2), 'Plain', (.75, .75, .73), .5); m.tube(curve([(0, 3.4, -2.8), (0, 5, -3.2), (-1.5, 6, -9), (-6, 4, -14), (-11, 4, -6), (-12, 6, 20), (-11.6, 14, 45), (-12, 23, 52.7), (-19, 30, 51.9), (-27, 27, 51.8), (-26, 21, 51.8), (-21, 20, 51.9)], 5), .17, 'Plain', (.75, .75, .73), seg=5); m.box((-21.6, 19.5, 51.7), (-19.2, 20.5, 52.3), 'Plain', (.75, .75, .73), .2)
    m = Model('Farm_Alarm'); m.lathe([[6.6, 0], [6.6, -1.2], [5.8, -3], [5, -3.6], [.1, -3.6]], 'Plain', (.52, .50, .42), seg=28, cap=False); m.box((-2.6, -1.6, -3.75), (2.6, 1.6, -3.5), 'Plain', DARK, 0); m.at((2.7, 0, -3.7), (0, 70, 0)); m.box((0, -1.6, -.15), (5.2, 1.6, .15), 'Plain', (.52, .50, .42), .1); m.at()
def hands():
    """White fingers on the door they left by: one on its edge, one on the leaf. Zero is the hinge, as the door's own."""
    m = Model('Farm_Hands'); r = random.Random(3); T = (.90, .87, .80)
    def dab(x, y, z, w, h, t):
        n = 14; c, s = math.cos(t), math.sin(t); P_ = [(w * math.cos(q) * r.uniform(.86, 1.08), h * math.sin(q) * r.uniform(.9, 1.05)) for q in np.linspace(0, 6.2832, n + 1)[:-1]]; m.add([(x, y + p * c - q * s, z + p * s + q * c) for p, q in P_], [list(range(n))], 'Snow', T, shift=(0, 0))
    def hand(x, y, z, t, s):
        c, k = math.cos(t), math.sin(t); at = lambda p, q: (y + s * p * c - q * k, z + s * p * k + q * c); dab(x, *at(1.8, -3.2), 2.2, 2.9, t); dab(x, *at(-1.9, -2.9), 1.7, 2.6, t)
        for i, (p, l) in enumerate(((-3.6, 6.0), (-1.2, 7.6), (1.2, 7.9), (3.5, 6.8))): [dab(x, *at(p + .12 * p * o, l * .42 + 2.7 * o), .82, 1.15, t) for o in range(3)]
        [dab(x, *at(5.4 + .9 * o, -2.6 + 2.1 * o), .9, 1.2, t - .5 * s) for o in range(2)]
    hand(1.86, 66, 116, .22, 1); hand(1.86, 64.5, 140, -.1, -1); [dab(2.36, 86 + .6 * math.sin(i), 128 - 3.4 * i, 1.0, 1.9, .2) for i in range(5)]; return m
def things():
    """Small things for the table, the sink and the shelves."""
    for n, t, li in (('A', WHITE, (.05, .08, .20)), ('B', (.62, .60, .50), (.20, .10, .05)), ('C', (.50, .56, .52), (.42, .44, .40))): m = Model('Farm_Plate' + n); plate(m, (12, 12.6, 11.2)[ord(n) - 65], t, li)
    m = Model('Farm_Tin'); m.lathe([[11, 0], [11.4, .3], [13.4, 1.9], [13.6, 2.2], [13.2, 2.1], [11, .7], [.1, .6]], 'Enamel', (.92, .90, .84), seg=26, cap=False); m.lathe([[13.3, 1.95], [13.75, 2.35], [13.5, 2.1]], 'Plain', (.02, .03, .10), seg=26, cap=False)      # an enamel plate, for when the china runs out
    m = Model('Farm_Fork'); m.strip(curve([(-9.4, 0, .5, .75, .16), (-7, 0, .75, .7, .16), (-3, 0, .9, .42, .17), (1.6, 0, .55, .3, .19), (3.4, 0, .3, .75, .16), (4.6, 0, .25, 1.12, .13), (5.7, 0, .35, 1.16, .11)], 2), 'Chrome', seg=6); [m.strip([(5.3, y, .33, .21, .1), (8.6, y, .7, .17, .08), (9.6, y, .98, .07, .05)], 'Chrome', seg=5) for y in (-.93, -.31, .31, .93)]
    m = Model('Farm_Knife'); m.strip([(-10, 0, .5, .7, .45), (-9, 0, .5, 1.0, .5), (0, 0, .5, .8, .5)], 'Wood', (.5, .45, .4), seg=6); m.strip([(0, 0, .45, .8, .12), (7, .1, .4, .95, .1), (10, .3, .4, .5, .08)], 'Chrome', seg=6)
    m = Model('Farm_Spoon'); m.strip([(-9, 0, .5, .7, .15), (-3, 0, .8, .35, .16), (3, 0, .6, .35, .16), (5, 0, .3, 1.3, .12), (7, 0, .2, 1.9, .12), (9, 0, .5, 1.4, .1), (10, 0, .8, .3, .08)], 'Chrome', seg=6)
    m = Model('Farm_Cup'); m.lathe([[2.6, 0], [3.0, .4], [4.1, 3], [4.4, 7.6], [4.2, 7.8], [4.0, 7.4], [3.7, 3], [.1, 1.2]], 'Enamel', (.92, .90, .84), seg=20, cap=False); m.tube(curve([(4.1, 0, 6.4), (6.4, 0, 6.6), (6.4, 0, 3.4), (4.0, 0, 2.6)], 4), .45, 'Enamel', (.02, .03, .10), seg=6); m.lathe([[4.2, 7.5], [4.55, 7.75], [4.3, 7.95]], 'Plain', (.02, .03, .10), seg=20, cap=False)
    m = Model('Farm_Glass1'); m.lathe([[2.7, 0], [2.8, .5], [3.5, 11.4], [3.3, 11.4], [2.6, 1.2], [.1, 1]], 'Glass', seg=16, cap=False)
    m = Model('Farm_Loaf'); 
    def loaf(u, v): a = 2 * math.pi * u; t = math.pi * (.02 + .96 * v); r = math.sin(t) ** .5; k = .5 * abs(math.sin(4 * t)) ** 6; return (7.6 * r * math.cos(a) * (1 + .04 * math.sin(3 * a + 4 * v)), -15 * math.cos(t), max(.1, 5.6 + (6.6 - k * (math.sin(a) > .5)) * r * math.sin(a)))
    m.sheet(loaf, 22, 18, 'Snow', (.42, .22, .09), size=(40, 30)); shade(m, 0, lambda x, y, z: 1.25 if z < 8 else .75); m.at((0, 0, 0)); m.box((-13, -22, -2), (13, 24, 0), 'Pine', (.7, .55, .4), .6, along=1); [m.at((3 - 4 * i, 18 + 2.6 * i, .2), (70 - 30 * i, 0, 8 * i)) and m.box((-6.4, 0, 0), (6.4, 1.2, 9), 'Snow', (.66, .55, .38), .5) for i in range(2)]; m.at()
    m = Model('Farm_Jug'); t = (.42, .36, .27); m.lathe([[6, 0], [7, .6], [8.6, 7], [7.6, 14], [5, 19], [5.4, 22], [5, 22.2], [4.4, 19]], 'Plain', t, seg=24, cap=False); m.lathe([[8.55, 6], [8.62, 8.4]], 'Plain', (.05, .08, .18), seg=24, cap=False); m.lathe([[4.6, 18.6], [.1, 18.6]], 'Plain', DARK, seg=20, cap=False); m.tube(curve([(5, 0, 20.4), (10.6, 0, 19), (11, 0, 12), (8.2, 0, 7.6)], 4), .9, 'Plain', t, seg=8); m.tube([(-4.8, 0, 21.2), (-6.6, 0, 22.3)], [2.0, 1.1], 'Plain', t, seg=8)
    m = Model('Farm_Salt'); m.lathe([[2.2, 0], [2.4, .4], [1.9, 6]], 'Glass', seg=12, cap=False); m.lathe([[2, .5], [1.8, 4.2], [.1, 4.4]], 'Plain', (.9, .9, .88), seg=12, cap=False); m.lathe([[2.1, 5.8], [2.1, 7], [1.3, 8], [.1, 8.3]], 'Chrome', seg=12, cap=False)
    m = Model('Farm_Note'); k = 6; g = lambda u, v: (-7.5 + 15 * v, 10 - 20 * u, .3 + 1.6 * abs(v - .5) ** 1.5 + .7 * u * u); u0, v0, u1, v1 = SPOT['note']      # it is read looking to -x... from the side of the door it stands on its head
    m.add([g(a / k, 1 - b / 4) for b in range(5) for a in range(k + 1)], [[b * (k + 1) + a, b * (k + 1) + a + 1, (b + 1) * (k + 1) + a + 1, (b + 1) * (k + 1) + a] for b in range(4) for a in range(k)], 'Farm', uv=[[(u0 + (u1 - u0) * (a + p) / k, v0 + (v1 - v0) * (b + q) / 4) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))] for b in range(4) for a in range(k)], smooth=True)
def oil(name, flame, tint=BRASS):
    """A lamp with a chimney, 46 high."""
    m = Model(name); m.lathe([[7.4, 0], [7.6, .6], [6.6, 1.6], [2.4, 3.6], [1.7, 6], [2.6, 8.4], [6.6, 10.6], [8, 14], [7.2, 17.4], [3.4, 19.6], [2.6, 20.4]], 'Steel', tint, seg=28); m.lathe([[2.8, 20.2], [4.3, 21], [4.3, 22.6], [3.4, 23.4], [2.2, 24.6]], 'Steel', tint, seg=20); m.tube([(4, 0, 21.8), (8, 0, 21.8)], .35, 'Steel', tint, seg=6); m.at((8.3, 0, 21.8), (0, 90, 0)); m.lathe([[1.5, -.3], [1.5, .3]], 'Steel', tint, seg=12); m.at()
    m.lathe([[3.7, 22.8], [3.9, 24], [5.6, 28], [5.0, 32], [3.5, 37], [3.2, 46]], 'Glass', seg=32, cap=False); m.tube([(3.2 * math.cos(t), 3.2 * math.sin(t), 46) for t in np.linspace(0, 6.2832, 33)[:-1]], .16, 'Chrome', (.30, .32, .31), seg=5, closed=True); m.lathe([[.35, 24.5], [.72, 25.3], [.62, 26.1], [.28, 27.0], [.04, 27.6]], flame, seg=12, cap=False)      # one small flame; of the glass one sees the rim; return m
def lantern(name, flame, tint=(.10, .16, .14)):
    """A barn lantern, 34 to the ring. Zero is under its tank."""
    m = Model(name); m.lathe([[7.8, 0], [8.4, .8], [8.4, 4.4], [6.8, 6], [4.2, 6.6], [4.2, 9]], 'Enamel', tint, seg=26); m.lathe([[4.8, 8.6], [4.9, 9.6], [6.8, 13.4], [6.6, 17.4], [4.6, 21], [4.4, 22]], 'Glass', seg=24, cap=False); m.lathe([[1.1, 9.6], [1.9, 11.2], [1.6, 13.4], [.7, 16], [.05, 17.4]], flame, seg=12, cap=False); m.lathe([[5.2, 21.6], [5.6, 22.4], [4, 24.4], [4, 27], [5.4, 27.6], [4.6, 29.4], [.2, 30.2]], 'Enamel', tint, seg=22)
    for s in (-1, 1): m.tube(curve([(0, s * 7.6, 3), (0, s * 10, 8), (0, s * 9.8, 17), (0, s * 7.6, 24), (0, s * 3.6, 26)], 4), .8, 'Enamel', tint, seg=7)
    [m.tube([(7.4 * math.cos(t), 7.4 * math.sin(t), z) for t in np.linspace(0, 6.2832, 21)[:-1]], .22, 'Steel', (.5, .48, .44), seg=5, closed=True) for z in (12, 17)]; m.tube(curve([(0, -9.6, 21), (0, -11, 28), (0, -5, 34.5), (0, 0, 36), (0, 5, 34.5), (0, 11, 28), (0, 9.6, 21)], 4), .28, 'Steel', (.5, .48, .44), seg=5); return m

# ---------------------------------------------------------------- dresser, sink, walls
def dresser():
    """Against the wall at -y: zero is the middle of its back on the floor, it looks to +y, 150 wide. Some of its plates are gone; they are on the table."""
    m = Model('Farm_Dresser'); C, C2 = (.30, .33, .28), (.27, .20, .15); w = 75
    m.box((-w, 0, 8), (w, 2, 88), 'Pine', C, 0); [m.box((s * w, 0, 0), (s * (w - 3), 44, 88), 'Pine', C, .6, along=2) for s in (-1, 1)]; m.box((-w + 3, 2, 8), (w - 3, 43, 11), 'Pine', C, .4, along=0); m.box((-w - 3, 0, 88), (w + 3, 48, 91.4), 'Pine', (.62, .50, .38), .9, along=0); m.box((-w + 2, 38, 0), (w - 2, 41, 9), 'Pine', C, .5, along=0)
    for x0, x1 in ((-72, -25.5), (-23, 23), (25.5, 72)): 
        m.box((x0, 42.6, 71), (x1, 45, 86), 'Pine', C, .8, along=0); m.box((x0, 42.4, 12), (x1, 44.4, 68.5), 'Pine', C, .6, along=2); g = .8; xm = (x0 + x1) / 2
        for a, b, c, d in ((x0, x0 + 7, 12, 68.5), (x1 - 7, x1, 12, 68.5), (x0, x1, 12, 20), (x0, x1, 60, 68.5)): m.box((a, 44, c), (b, 45.4, d), 'Pine', C, .4, along=0 if b - a > 20 else 2)
        for x, z in ((xm, 78.5), (x1 - 3.5, 42)): m.at((x, 45, z), (-90, 0, 0)); m.lathe([[.9, 0], [.8, 1.2], [1.8, 2.4], [1.6, 3.4], [.1, 3.8]], 'Plain', (.55, .52, .44), seg=12); m.at()
    m.box((-w + 2, 0, 91), (w - 2, 1.6, 206), 'Pine', C2, 0, along=0); [m.extrude([(0, 91), (17, 91), (17, 96), (22, 104), (22, 203), (0, 203)], 0, s * w, s * (w - 2.4), 'Pine', C) for s in (-1, 1)]; m.box((-w - 3, 0, 203), (w + 3, 26, 207), 'Pine', C, .9, along=0); m.extrude([(22, 196), (24, 203), (0, 203), (0, 196)], 0, -w, w, 'Pine', C)
    SH = (124, 152, 179); r = random.Random(7)
    for z in SH: m.box((-w + 2, 1, z - 2), (w - 2, 21, z), 'Pine', C, .5, along=0); m.box((-w + 2, 11, z), (w - 2, 12, z + .8), 'Pine', C, .2, along=0)
    for k, (z, R_, n) in enumerate(((124, 12, 5), (152, 11, 6), (179, 9.4, 6))):      # they stand on edge, and lean; there are gaps
        for i in range(n):
            x = -w + 16 + i * (2 * w - 32) / (n - 1)
            if (k, i) in ((0, 1), (0, 2), (0, 4), (1, 3), (1, 4), (2, 2), (2, 5)): continue
            m.at((x, 9.6 + r.uniform(-.5, .5), z + R_ + .2), (-78 + r.uniform(-2, 2), 0, r.uniform(-4, 4))); plate(m, R_, (WHITE, (.62, .60, .50), WHITE)[(i + k) % 3], ((.05, .08, .20), (.20, .10, .05), (.05, .08, .20))[(i + k) % 3], 22); m.at()
    for i in range(6):      # cups on hooks under the lowest shelf
        x = -60 + 24 * i; m.tube([(x, 17, 122), (x, 17, 120), (x + 1.2, 17, 119.2), (x + 1.8, 17, 120.4)], .22, 'Steel', BRASS, seg=5)
        if i in (0, 1, 4): m.at((x + .8, 17, 113.2), (0, 82, 20 * i)); m.lathe([[2.4, 0], [2.8, .4], [3.9, 3], [4.1, 6.6], [3.9, 6.7], [3.5, 3], [.1, 1]], 'Plain', WHITE, seg=16, cap=False); m.tube(curve([(-3.8, 0, 5.6), (-5.8, 0, 5.4), (-5.6, 0, 3), (-3.4, 0, 2)], 3), .42, 'Plain', WHITE, seg=6); m.at()
    # on the board: a tureen, tins, the almanac on its string, bills on a spike
    m.at((-44, 22, 91.4)); m.lathe([[7, 0], [7.4, 1], [5.4, 2.4], [12, 7], [14, 13], [13.4, 15], [12, 16], [8, 19.6], [2, 21.4], [1.4, 23], [2.2, 24.4], [.2, 25.2]], 'Plain', WHITE, seg=30, cap=False); [m.tube(curve([(s * 13, 0, 12.6), (s * 17, 0, 13), (s * 16.4, 0, 9), (s * 13, 0, 8.6)], 3), .8, 'Plain', WHITE, seg=6) for s in (-1, 1)]; m.at()
    for x, k, h, rr in ((56, 'tin0', 14, 6.2), (69, 'tin1', 11, 5)): m.at((x, 14, 91.4), (0, 0, 20)); tin(m, rr, h, k); m.at()
    m.at((58, 34, 91.4)); m.lathe([[3.6, 0], [3.6, .8], [1, 1.2]], 'Wood', seg=14); m.tube([(0, 0, 1), (0, 0, 15)], [.2, .1], 'Steel', seg=5); [m.at((58, 34, 92.6 + 1.1 * i), (0, 0, 50 * i)) and m.box((-4, -6, 0), (5, 6, .5), 'Plain', (.62, .57, .46), 0) for i in range(6)]; m.at()
    m.at((-12, 21, 91.4), (0, 0, 0)); [m.box((-7 + i * .3, -9 + .4 * i, 3.4 * i), (7 - .5 * i, 9 - .3 * i, 3.4 * i + 3), 'Plain', ((.16, .05, .04), (.06, .09, .07), (.12, .09, .05))[i], .3) for i in range(3)]; m.at(); return m
def tin(m, r, h, key, spot=None, mat='Farm', turn=1.6, seg=22, tint=(.35, .33, .30)):
    """A tin with its label round the front (+y)."""
    m.lathe([[r - .3, 0], [r, .3], [r, h - .5], [r + .2, h - .4], [r + .2, h + 1.2], [r - .4, h + 1.6], [.1, h + 1.6]], 'Enamel', tint, seg=seg, cap=False); u0, v0, u1, v1 = (spot or SPOT)[key]; n = 9; A = [math.pi / 2 - turn + 2 * turn * i / n for i in range(n + 1)]
    m.add([((r + .08) * math.cos(a), (r + .08) * math.sin(a), z) for a in A for z in (h * .12, h * .90)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], mat, uv=[[(u1 + (u0 - u1) * i / n, v0), (u1 + (u0 - u1) * (i + 1) / n, v0), (u1 + (u0 - u1) * (i + 1) / n, v1), (u1 + (u0 - u1) * i / n, v1)] for i in range(n)], smooth=True)
def radio(name, dial, atlas='Farm', spot=None):
    """A table radio, 36 wide, looks to +x. Its dial is lit; its cord ends in a plug that is in nothing."""
    m = Model(name); w = 18; prof = [(-w, 0), (w, 0), (w, 14)] + [(w - 6 + 6 * math.cos(t), 14 + 7 * math.sin(t)) for t in np.linspace(.2, math.pi / 2, 6)] + [(-w + 6 + 6 * math.cos(t), 14 + 7 * math.sin(t)) for t in np.linspace(math.pi / 2, math.pi - .2, 6)] + [(-w, 14)]
    m.extrude(prof, 0, -16, 2, 'Wood', (1.3, 1.1, 1)); [m.tube([(x, *p) for p in prof], .6, 'Wood', (.8, .7, .6), closed=True, seg=6) for x in (2, -16)]
    m.sheet(lambda u, v: (2.3 + .25 * math.sin(u * 40) * math.sin(v * 40), -15 + 16 * u, 4 + 13 * v), 24, 20, 'Canvas', (.30, .24, .15), size=(16, 13)); [m.box((2, -15.5 + 5.3 * i, 3.6), (3.2, -14.6 + 5.3 * i, 17.4), 'Wood', (1, .8, .7), .3) for i in range(4)]
    m.box((1.8, 2.6, 9.6), (3.2, 16.4, 17.6), 'Steel', BRASS, .5); m.box((3.0, 3.6, 10.4), (3.5, 15.4, 16.8), dial, bevel=0); m.card([(3.6, 15.0, 10.8), (3.6, 4.0, 10.8), (3.6, 4.0, 16.4), (3.6, 15.0, 16.4)], atlas, (spot or SPOT)['dial']) if atlas else None
    for y in (5.4, 13.6): m.at((2.4, y, 5.4), (0, 90, 0)); m.lathe([[2, 0], [1.9, 1.6], [1.6, 2.2], [.1, 2.3]], 'Plain', (.10, .055, .035), seg=14); m.at()
    return m
def cord(m, pts, plug=True, r=.32):
    P_ = curve(pts, 6); m.tube(P_, r, 'Plain', (.05, .035, .03), seg=6)
    if plug: a, b = Vector(P_[-1]), Vector(P_[-2]); d = (a - b).normalized(); m.tube([a, a + d * 1.4, a + d * 3], [.9, 1.3, 1.1], 'Plain', (.05, .035, .03), seg=8); s = d.orthogonal().normalized(); [m.tube([a + d * 3 + s * k * .6, a + d * 5 + s * k * .6], .18, 'Steel', BRASS, seg=4) for k in (-1, 1)]

def sink():
    """Before the window. A deep enamel trough on a cupboard with a curtain; boards to drain on; the tap has a drop of ice on it."""
    m = Model('Farm_Sink'); C = (.40, .42, .35); a, b, s0, s1 = -218, -44, -168, -92; Z = 88
    for y in (a + 2, s0 - 3, s1 + 3, b - 2): m.box((4, y - 2, 0), (54, y + 2, Z - 6), 'Bead', C, .5, along=2, shift=(.2, .2))
    for y0, y1 in ((a, s0 - 1), (s1 + 1, b)):
        m.box((3, y0, 6), (55, y1, 9), 'Pine', C, .3); m.box((53, y0 + 1, 10), (55.4, y1 - 1, Z - 10), 'Bead', C, .6, along=2, shift=(.02, .3)); q = y1 - 6 if y0 < -200 else y0 + 6; m.at((55.4, q, 52), (0, 90, 0)); m.lathe([[.9, 0], [.8, 1.2], [1.7, 2.2], [1.5, 3.2], [.1, 3.6]], 'Plain', (.55, .52, .44), seg=12); m.at()
        s_ = 1 if y0 < -200 else -1; m.box((2.5, y0 - 1, Z - 6), (58, y1 + .5, Z - 1.6), 'Pine', (.66, .56, .44), .8, along=1); [m.box((8 + 7 * i, y0 + 4, Z - 1.7), (10.4 + 7 * i, y1 - 2, Z - .9), 'Pine', (.60, .50, .38), .35, along=1) for i in range(7)]
    m.box((3, s0, 6), (52, s1, 8), 'Pine', C, .3); E = (.95, .95, .92)
    for x0, y0, x1, y1 in ((4, s0 - 1, 9, s1 + 1), (55, s0 - 1, 61, s1 + 1), (4, s0 - 1, 61, s0 + 4), (4, s1 - 4, 61, s1 + 1)): m.box((x0, y0, 62 if x0 > 50 or y1 - y0 < 9 else 62), (x1, y1, Z + 2), 'Enamel', E, 1.8, seg=3)
    m.box((5, s0, 62), (60, s1, 65), 'Enamel', E, 1); m.at((32, -130, 65)); m.lathe([[3.6, .1], [3.4, .5], [2.8, .2], [.1, .1]], 'Steel', (.4, .38, .35), seg=16, cap=False); m.at()
    m.sheet(lambda u, v: (56.5 + 1.4 * math.sin(u * 52 + math.sin(v * 5)) * (.6 + .6 * v) + 1.0 * v, s0 + 1 + (s1 - s0 - 2) * u, 61 - 56 * v + 1.0 * math.sin(u * 26)), 90, 8, 'Canvas', (.34, .16, .13), size=(110, 56)); m.tube([(57, s0, 60.4), (57, s1, 60.4)], .4, 'Steel', (.5, .5, .5), seg=5)
    B = (.8, .58, .30); m.tube([(7, -130, Z), (7, -130, 104)], 1.5, 'Steel', B, seg=10); m.tube(curve([(7, -130, 102), (8, -130, 112), (16, -130, 117), (25, -130, 113), (26.5, -130, 106)], 4), 1.1, 'Steel', B, seg=9); [(m.tube([(7, -130 + s * 9, Z), (7, -130 + s * 9, 97), (7, -130, 99)], 1.1, 'Steel', B, seg=8), m.at((7, -130 + s * 9, 98)), [m.tube([(0, 0, 1), (3.2 * math.cos(t + s), 3.2 * math.sin(t + s), 1.4)], .7, 'Steel', B, seg=6) for t in (0, 1.571, 3.142, 4.712)], m.at()) for s in (-1, 1)]
    m.tube([(26.5, -130, 105.4), (26.7, -130.2, 101), (26.6, -130, 93), (26.5, -130, 84)], [1.0, .9, .55, .05], 'Glass', seg=8)
    # dishes for two, washed; soap; a jar with a sprig; a bucket under the sink's right side
    r = random.Random(3); 
    for i in range(3): m.at((26 + 6 * i, -72, Z + 10), (0, 74, 0)); plate(m, 11.4, WHITE, seg=22)
    m.at(); [m.tube([(18 + 6 * i, -86, Z), (18 + 6 * i, -86, Z + 9), (18 + 6 * i, -58, Z + 9), (18 + 6 * i, -58, Z)], .3, 'Steel', (.6, .6, .6), seg=5) for i in range(6)]; [m.tube([(14, y, Z + .6), (52, y, Z + .6)], .35, 'Steel', (.6, .6, .6), seg=5) for y in (-86, -58)]
    m.at((46, -182, Z - .6), (0, 0, 20)); m.box((-5, -3.6, 0), (5, 3.6, .9), 'Plain', WHITE, .4); m.box((-3.4, -2.2, .8), (3.4, 2.2, 2.6), 'Plain', (.55, .42, .22), .8); m.at((20, -198, Z - .6)); m.lathe([[14, 0], [15, .5], [18, 10], [18.8, 10.6], [18, 10.8], [14, 1.4], [.1, 1.2]], 'Enamel', (.85, .84, .78), seg=30, cap=False); m.lathe([[17, 7], [.1, 7]], 'Glass', seg=24, cap=False)
    for y, h in ((-190, 11), (-178, 14), (-76, 9)): m.at((4.4, y, 95.4)); m.lathe([[3.4, 0], [3.7, .5], [3.7, h - 2], [2.8, h - .8], [2.8, h], [2.6, h], [3.4, h - 2.4], [3.3, .8], [.1, .7]], 'Glass', seg=16, cap=False)
    m.at((4.4, -178, 95.4)); [m.tube(curve([(0, 0, 1), (.6 * math.cos(t), .8 * math.sin(t), 12), (2.6 * math.cos(t), 4 * math.sin(t), 22), (4 * math.cos(t), 7 * math.sin(t), 27)], 3), .2, 'Plain', (.16, .11, .05), seg=4) for t in (0, 1.4, 2.9, 4.3, 5.4)]; m.at(); return m

def boot(m, s=1., tint=(.09, .055, .03), high=24, laces=True, mat='Vinyl', sole=(.03, .028, .026)):
    """Points to +x; s: 1 is a grown man's. Tall enough to be empty: it looks into itself."""
    O = lambda k, t: (k * (14.5 * math.cos(t) + (1.0 if math.cos(t) > 0 else 0)) * s, k * s * (5.0 + .7 * math.cos(t - .5)) * math.sin(t) * (1 - .10 * math.exp(-((math.cos(t) + .15) / .35) ** 2)), 0); n = 20; T_ = [2 * math.pi * i / n for i in range(n)]
    m.extrude([O(1.0, t)[:2] for t in T_], 2, 0, 2.2 * s, 'Plain', sole, smooth=False); 
    R_ = [(0, 14, 4.9, 2.2, 0), (-.2, 14.1, 5.0, 5, 0), (-1.2, 13, 4.9, 7.6, -.05), (-4, 9.8, 4.7, 10.4, -.12), (-6.4, 7.4, 4.5, 13.4, -.10), (-7.2, 6.4, 4.5, 17, 0), (-7.6, 6.4, 4.9, 20, 0), (-7.8, 6.9, 5.5, high, .04), (-7.8, 6.3, 4.9, high - .4, .04), (-7.6, 5.8, 4.2, high - 7, 0)]
    if high <= 17: R_ = R_[:5] + [(-7, 6.3, 4.6, high, .03), (-7, 5.7, 4.0, high - .4, .03), (-6.8, 5.4, 3.8, high - 5, 0)]
    def f(u, v): t = v * (len(R_) - 1); i = min(len(R_) - 2, int(t)); q = t - i; c, l, w, z, sl = [R_[i][k] + (R_[i + 1][k] - R_[i][k]) * q for k in range(5)]; a = 2 * math.pi * u; x = c + l * math.cos(a) * 1.0; return (x * s, w * math.sin(a) * s * (1 - .12 * max(0, math.cos(a)) ** 3), (z + sl * l * math.cos(a) * 1.6 + .25 * math.sin(5 * a + z)) * s)
    m.sheet(f, n, 3 * (len(R_) - 1), mat, tint, size=(60, 40)); c = f(0, 1); m.add([f(i / n, 1) for i in range(n)], [list(range(n))], 'Plain', DARK)
    if laces: [m.tube([((x) * s, -2.0 * s, z * s), ((x + .5) * s, 0, (z + .5) * s), (x * s, 2.0 * s, (z + .3) * s)], .28, 'Wool', (.30, .24, .15), seg=5) for x, z in ((6.5, 8.4), (4.4, 9.9), (2.2, 11.6), (.8, 14), (-.5, 17))[:5 if high > 18 else 3]]
def boots():
    """Four pairs in a row, the row is kept straight. Before the last peg the paper is only wet."""
    for n, s, t, h, l, mt in (('A', 1.06, (.52, .40, .24), 27, True, 'Wool'), ('B', .92, (.10, .11, .10), 32, False, 'Plain'), ('C', .84, (.26, .10, .06), 20, True, 'Wool'), ('D', .62, (.34, .05, .04), 21, False, 'Plain')):
        m = Model('Farm_Boots' + n)
        for k in (-1, 1): m.at((0, k * 6.6 * s, 0), (0, 0, k * 4)); boot(m, s, t, h, l, mt)
        m.at()
def pegs():
    """The rail beside the door, on the wall at +y: names over six pegs, the sixth label is new and has none."""
    m = Model('Farm_Pegs'); m.box((-112, -2.6, -6), (112, 0, 7), 'Paint', (.40, .42, .35), .8, along=0, shift=(.2, .2)); m.box((-116, -23, 21), (116, 0, 23.4), 'Paint', (.40, .42, .35), .8, along=0, shift=(.2, .2)); [m.extrude([(0, 7), (0, 21), (-20, 21), (-17, 17), (-5, 9)], 0, x - 1.2, x + 1.2, 'Paint', (.40, .42, .35)) for x in (-106, 0.5, 106)]
    for i in range(6): x = 95 - 38 * i; m.tube([(x, -2, -1), (x, -7, 0), (x, -10, 2.4)], [1.1, .9, 1.0], 'Wood', (1.3, 1.1, 1), seg=8); m.ball((x, -10.4, 2.8), 1.6, 'Wood', (1.3, 1.1, 1), seg=9, rings=7); framed(m, (x, -2.7, 4.6), -90, 11, 3.6, 'peg%d' % i, (1, -2, 1, 0, -1, 0)[i], None)
    m.at((40, -12, 23.4)); 
    for i, (x, t) in enumerate(((-66, (.10, .09, .07)), (52, (.06, .08, .13)))): m.at((x, -12, 23.4), (0, 0, 40)); m.lathe([[10.2, 0], [10.9, 1.6], [10.6, 5], [9.8, 7], [8.0, 10.5], [4.6, 13], [.1, 13.6]], 'Knit', t, seg=22, cap=False)
    m.at((-20, -12, 23.4), (0, 0, 10)); m.box((-15, -9, 0), (15, 9, 13), 'Carton', bevel=.4); m.at((10, -12, 23.4), (0, 0, -14)); m.lathe([[9, 0], [9.2, 9], [8.6, 10], [.1, 10.2]], 'Wool', (.16, .12, .08), seg=20, cap=False); m.at(); return m

def coat(name, mat, tint, long, seed, hanger=True, lining=(.09, .07, .055), sleeve=56, slim=1.):
    """Zero is the peg on the wall side; it hangs open and one sees its lining. A closed shell with an inside, two sleeves, a turned collar."""
    m = Model(name); ph = np.random.default_rng(seed).uniform(0, 6.3, 14); yc = -11.5; dark = tuple(q * .7 for q in tint)
    Q = [(0, 5.6, 4.4, -5.4), (.045, 10, 5.0, -7.2), (.09, 14.2, 5.6, -9.4), (.14, 16.0, 6.6, -14), (.28, 15.6, 7.8, None), (.5, 15.2, 8.0, None), (1, 17.6, 9.2, None)] if hanger else [(0, 3.4, 3.4, -1.5), (.05, 6.6, 5.0, -5), (.10, 9.8, 6.4, -10), (.17, 12.6, 7.8, -18), (.32, 14.0, 8.4, None), (.6, 14.6, 8.8, None), (1, 16.4, 9.6, None)]
    iz = max(i for i, q in enumerate(Q) if q[3] is not None); zz = lambda q: q[3] if q[3] is not None else Q[iz][3] - (long + Q[iz][3]) * (q[0] - Q[iz][0]) / (1 - Q[iz][0])
    def at(v): i = next((i for i in range(len(Q) - 1) if v <= Q[i + 1][0]), len(Q) - 2); f = (v - Q[i][0]) / (Q[i + 1][0] - Q[i][0]); return [slim * (Q[i][j] + (Q[i + 1][j] - Q[i][j]) * f) for j in (1, 2)] + [zz(Q[i]) + (zz(Q[i + 1]) - zz(Q[i])) * f]
    pl = lambda r: 1 - 1.9 * abs(math.sin(r)) ** .75
    def ring(u, v, off=0):
        w, d, z = at(v); gap = 1.2 + 3.6 * min(1, 2.2 * v) * (.75 + .35 * math.sin(3 * v + ph[0])); g = math.asin(min(.9, gap / w)); a = g + (2 * math.pi - 2 * g) * u; k = min(1, max(0, (v - .10) / .5)) * min(1, 6 * u + .25, 6 * (1 - u) + .25)
        o = k * (1.5 * pl(3.5 * a + ph[1] + .7 * v) * (.35 + .9 * v) + .8 * pl(6.5 * a + ph[2] - 1.1 * v) * (.3 + .7 * v)) + .35 * k * math.sin(17 * v + 2 * math.sin(2 * a + ph[3])) + off
        ca, sa = math.cos(a), math.sin(a); return ((w + .7 * o) * abs(sa) ** .86 * (1 if sa > 0 else -1) + 1.0 * math.sin(2.2 * v + ph[4]) * v, min(-.9 + .3 * off, yc - (d + o) * abs(ca) ** .9 * (1 if ca > 0 else -1)), z - 2.8 * abs(sa) ** 4 * min(1, 9 * v) * (1 - .6 * v) + 1.3 * math.sin(2 * a + ph[5]) * v ** 5 - (1.2 * v ** 5 if off else 0) * -1)
    nu, nv = 56, 24; n = nu + 1; V = [ring(i / nu, j / nv) for j in range(nv + 1) for i in range(n)] + [ring(i / nu, j / nv, -.8) for j in range(nv + 1) for i in range(n)]; o = n * (nv + 1); F = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(nv) for i in range(nu)]; k = len(F); F += [[q + o for q in f[::-1]] for f in F]
    F += [[i + 1, i, o + i, o + i + 1] for i in range(nu)] + [[nv * n + i, nv * n + i + 1, o + nv * n + i + 1, o + nv * n + i] for i in range(nu)] + [[j * n, (j + 1) * n, o + (j + 1) * n, o + j * n] for j in range(nv)] + [[(j + 1) * n - 1 + n, (j + 1) * n - 1, o + (j + 1) * n - 1, o + (j + 1) * n - 1 + n] for j in range(nv)]
    s_ = SIZE.get(mat, 100); uv = lambda q: ((q % n) / nu * 96 / s_, (q % o) // n / nv * long / s_); made = m.add(V, F, mat, tint, uv=[[uv(q) for q in f] for f in F], smooth=True)
    for f in made[k:2 * k]:
        for l in f.loops: l[m.col] = (*lining, 1)
    # sleeves: from the end of the shoulder down and a little forward, empty, creased at the elbow
    w0 = at(.12)
    for s in (-1, 1):
        q = ph[7 + (s > 0)]; C = curve([(s * (w0[0] - 3.4), yc - .4, w0[2] + .6), (s * (w0[0] + .4), yc - 2, w0[2] - 6), (s * (w0[0] + 1.0), yc - 4.6, w0[2] - 20), (s * (w0[0] + .2 + .8 * math.sin(q)), yc - 7.2, w0[2] - 34), (s * (w0[0] - 1.4), yc - 8.6 - .8 * math.cos(q), w0[2] - sleeve)], 5); N = len(C) - 1; el = .55
        def sl(u, v, s=s, q=q, C=C, N=N): i = min(N - 1, int(v * N)); f = v * N - i; c = [C[i][k] + (C[i + 1][k] - C[i][k]) * f for k in range(3)]; a = 6.2832 * u; r = (5.6 - 1.3 * v) * (.62 + .38 * min(1, 5 * v)); cr = .55 * math.exp(-((v - el) / .16) ** 2) * math.sin(38 * v + 1.6 * math.sin(a + q)) + .45 * pl(1.5 * a + q + 2.2 * v) + .25 * math.sin(3 * a + 7 * v + q); return (c[0] + (.86 * r + cr) * math.sin(a), min(-1, c[1] - (.92 * r + cr) * math.cos(a)), c[2] + .5 * math.sin(a + q) * v)
        m.sheet(sl, 18, 30, mat, tint, size=(34, sleeve)); m.sheet(lambda u, v, sl=sl: (lambda p, c: tuple(c[k] + (p[k] - c[k]) * (1.07 if v < .97 else .86) - (0 if k < 2 else .2) for k in range(3)))(sl(u, .90 + .10 * v), np.mean([sl(i / 8, .90 + .10 * v) for i in range(8)], 0)), 18, 4, mat, dark, size=(34, 6)); m.add([(lambda p, c: tuple(c[k] + (p[k] - c[k]) * .9 + (.7 if k == 2 else 0) for k in range(3)))(sl(i / 12, 1), np.mean([sl(i / 8, 1) for i in range(8)], 0)) for i in range(12)], [list(range(12))], 'Plain', DARK)
    # collar behind the neck, turned down, and the lapels that go on from it
    def col(u, v): p = ring(.02 + .96 * u, .012); e = 1 - abs(2 * u - 1) ** 6; h = 4.6 * e + .6; return (p[0] * (1.02 + .22 * v), yc + (p[1] - yc) * (1.0 + .40 * v) - .4 * v, p[2] + (h * math.sin(math.pi * min(1, v * 1.15) * .62) - 5.6 * max(0, v - .45) / .55 * (.6 + .4 * e)))
    m.sheet(lambda u, v: (lambda p: (p[0], min(-.7, p[1]), p[2]))(col(u, v)), 26, 7, mat, dark, size=(44, 9))
    for s in (0, 1):
        def lap(u, v, s=s): t = .015 + .36 * v; e = ring(s, t); g = ring(abs(s - (.02 + .115 * math.sin(math.pi * min(1, .28 + .72 * v)) ** .8)), t); f = u; return (e[0] + (g[0] - e[0]) * f, min(e[1], g[1]) - .7 - .9 * math.sin(math.pi * f) + .25 * math.sin(7 * v + ph[9]), e[2] + (g[2] - e[2]) * f)
        m.sheet(lap, 5, 12, mat, tuple(q * .86 for q in tint), size=(9, 36)); P_ = [lap(1, v) for v in np.linspace(0, 1, 13)]; m.tube(P_, .34, mat, dark, seg=5)
        m.tube([(lambda p: (p[0], p[1] - .2, p[2]))(ring(s, v)) for v in np.linspace(.30, 1, 18)], .42, mat, dark, seg=5)
    for i in range(3 if long < 95 else 4): v = .42 + .13 * i; p = ring(.035, v); m.at((p[0], p[1] - .5, p[2]), (90, 0, 0)); m.lathe([[1.25, 0], [1.25, .4], [.9, .55], [.1, .4]], 'Plain', (.035, .025, .018), seg=10); m.at()
    for s in (.15, .85): P_ = [ring(s + k * .012, .60 + .055 * j) for j in (0, 1) for k in range(-4, 5)]; m.add([(x, y - .75, z) for x, y, z in P_], [[i, i + 1, i + 10, i + 9] for i in range(8)], mat, dark, smooth=True); m.tube([(x, y - .7, z) for x, y, z in (P_[:9] + P_[9:][::-1])], .35, mat, dark, seg=5, closed=True)
    if hanger: m.tube(curve([(-14.4, yc, -11.6), (-8, yc, -8.6), (0, yc, -5.4), (8, yc, -8.6), (14.4, yc, -11.6)], 5), 1.0, 'Wood', (1.7, 1.4, 1.1), seg=8); m.tube(curve([(0, yc, -5.4), (0, yc, -1.6), (1.9, yc + .6, .2), (1.4, yc + 1.6, 3.0), (-.6, yc + 2.2, 3.4), (-1.7, yc + 2.4, 2.2)], 4), .22, 'Steel', (.6, .58, .55), seg=6)
    else: m.tube(curve([(-2, -8.2, -1.6), (-1.2, -7.6, 1.4), (0, -7.2, 2.4), (1.2, -7.6, 1.4), (2, -8.2, -1.6)], 3), .3, mat, dark, seg=5)
    return m
def coats():
    """Four of them for five names: a long black one for church, the barn coat, the green one, a short blue one that hangs by its loop."""
    coat('Farm_CoatA', 'Wool', (.075, .076, .085), 106, 61, lining=(.13, .07, .06)); coat('Farm_CoatD', 'Canvas', (.36, .24, .13), 88, 64, lining=(.17, .12, .08), sleeve=54); coat('Farm_CoatC', 'Wool', (.085, .105, .060), 94, 73, False, sleeve=55); coat('Farm_CoatE', 'Wool', (.075, .105, .165), 74, 65, sleeve=48, slim=.88, lining=(.20, .18, .14))

def hatch():
    """The way down to the cellar: boards in a frame, let into the floor, an iron ring in its hollow. Zero is its middle, 86 x 86; hinged on the side of +x."""
    m = Model('Farm_Hatch'); a = 43; m.box((-a - 5, -a - 5, -.5), (a + 5, a + 5, .15), 'Plain', DARK, 0)
    for x0, y0, x1, y1 in ((-a - 5, -a - 5, a + 5, -a - .8), (-a - 5, a + .8, a + 5, a + 5), (-a - 5, -a - 5, -a - .8, a + 5), (a + .8, -a - 5, a + 5, a + 5)): m.box((x0, y0, -.6), (x1, y1, .8), 'Wood', (1.2, 1.1, 1), .4, along=0 if x1 - x0 > 20 else 1)
    r = random.Random(4)
    for i in range(6): m.box((-a, -a + 14.33 * i + .3, -.5), (a, -a + 14.33 * i + 14.0, .9 + .12 * (i % 3)), 'Pine', tuple(q * r.uniform(.85, 1.1) for q in (.42, .33, .25)), .4, along=0)
    for y in (-26, 26): m.box((-20, y - 2, .8), (a + 6, y + 2, 1.7), 'Plain', IRON, .25); m.tube([(a + 1.2, y - 4, 1.5), (a + 1.2, y + 4, 1.5)], 1.0, 'Plain', IRON, seg=7); [m.ball((x, y, 1.7), (.9, .9, .4), 'Plain', (.07, .065, .06), seg=7, rings=5) for x in (-16, 0, 18, 34)]
    m.box((-34, -7, .8), (-20, 7, 1.35), 'Plain', IRON, .2); m.tube([(-27 + 5.2 * math.cos(t), 5.2 * math.sin(t), 1.9 + .5 * math.cos(t)) for t in np.linspace(0, 6.2832, 23)[:-1]], .7, 'Steel', (.35, .33, .31), seg=7, closed=True); m.tube([(-22.6, -2, 1.3), (-22, -1, 2.8), (-22, 1, 2.8), (-22.6, 2, 1.3)], .6, 'Plain', IRON, seg=6); return m

def dried():
    """What hangs from the beams: apple rings on strings, herbs head down, a braid of onions."""
    m = Model('Farm_Apples'); r = random.Random(1); ends = ((-88, 0), (0, -3), (88, 0)); st = (.42, .34, .22)      # along y, zero is the beam's underside
    for a, b, sag in ((-88, -2, 17), (2, 88, 21)):
        C = [(0, a + (b - a) * t, -1 - sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 26)]; m.tube(C, .16, 'Wool', st, seg=4)
        for i in range(1, 25):
            if r.random() < .12: continue
            x, y, z = C[i]; m.at((x, y + r.uniform(-.8, .8), z - 1.3), (90 + r.uniform(-24, 24), r.uniform(-30, 30), r.uniform(-28, 28))); q = r.uniform(2.6, 3.7); m.tube([(q * math.cos(t) * (1 + .1 * math.sin(3 * t + i)), q * math.sin(t), .35 * math.sin(2 * t + i)) for t in np.linspace(0, 6.2832, 11)[:-1]], [r.uniform(.6, 1.0) for _ in range(10)], 'Snow', r.choice(((.50, .30, .13), (.42, .22, .09), (.56, .37, .18))), seg=6, closed=True)
        m.at()
    [m.tube([(0, y, -1.6), (0, y, 1)], .25, 'Steel', (.4, .4, .4), seg=5) for y in (-88, 0, 88)]
    for n, c, sd in (('A', (.13, .13, .06), 2), ('B', (.19, .13, .09), 5)):
        m = Model('Farm_Herbs' + n); r = random.Random(sd); m.tube([(0, 0, 0), (.3, 0, -9)], .2, 'Wool', st, seg=4); m.tube([(0, 0, -8), (0, 0, -11)], [1.7, 1.9], 'Wool', st, seg=8)
        for i in range(34):
            t = r.uniform(0, 6.28); q = r.uniform(2, 9) * r.random() ** .3; l = r.uniform(20, 34); e = (q * math.cos(t), q * math.sin(t), -9 - l); m.tube([(q * .12 * math.cos(t), q * .12 * math.sin(t), -5), (e[0] * .45, e[1] * .45, -9 - l * .45), e], [.22, .18, .1], 'Plain', c, seg=3)
            for j in range(5): f = .4 + .14 * j; a = r.uniform(0, 6.28); p = (e[0] * f, e[1] * f, -9 - l * f); b = (p[0] + 2.4 * math.cos(a), p[1] + 2.4 * math.sin(a), p[2] - 2.6); s = (-math.sin(a) * 1.0, math.cos(a) * 1.0); m.add([p, ((p[0] + b[0]) / 2 + s[0], (p[1] + b[1]) / 2 + s[1], (p[2] + b[2]) / 2 + .4), b, ((p[0] + b[0]) / 2 - s[0], (p[1] + b[1]) / 2 - s[1], (p[2] + b[2]) / 2)], [[0, 1, 2, 3]], 'Wool', tuple(k * r.uniform(.7, 1.3) for k in c))
    m = Model('Farm_Onions'); r = random.Random(8); m.tube([(0, 0, 0), (.6, .3, -20), (0, 0, -46)], [.6, 1.3, .8], 'Canvas', (.5, .38, .2), seg=6)
    for i in range(13): t = i * 2.2; z = -9 - 3 * i; q = r.uniform(2.6, 3.7); m.ball((3.4 * math.cos(t), 3.4 * math.sin(t), z), (q, q, q * .9), 'Plain', r.choice(((.42, .22, .08), (.36, .15, .06), (.48, .30, .14))), seg=11, rings=8); m.tube([(3 * math.cos(t), 3 * math.sin(t), z + q * .7), (.6, 0, z + 6)], [.8, .3], 'Canvas', (.5, .38, .2), seg=5)

def wallthings():
    """Clock, calendar, sampler, photographs, the marks of how tall they were."""
    m = Model('Farm_Clock')         # looks to +x; stands on its shelf with a pendulum that hangs still
    m.box((.2, -15, -30), (11, 15, 14), 'Wood', (1.2, 1, .9), .9, along=2); m.extrude([(-17, 14), (17, 14), (0, 28)], 0, 0, 12, 'Wood', (1.2, 1, .9)); m.box((0, -17.4, -33), (14, 17.4, -30), 'Wood', (1.2, 1, .9), .8, along=1); [m.tube([(11.6, s * 13.6, -29), (11.6, s * 13.6, 13)], 1.3, 'Wood', (1, .85, .75), seg=9) for s in (-1, 1)]
    m.at((11.2, 0, 0), (0, 0, 0)); k = 26; u0, v0, u1, v1 = SPOT['clock']; q = 11; V = [(.3, -q * math.cos(2 * math.pi * i / k), q * math.sin(2 * math.pi * i / k)) for i in range(k)]; m.add(V, [list(range(k))], 'Farm', uv=[[((u0 + u1) / 2 + (u1 - u0) / 2 * .97 * math.cos(2 * math.pi * i / k), (v0 + v1) / 2 + (v1 - v0) / 2 * .97 * math.sin(2 * math.pi * i / k)) for i in range(k)]]); m.tube([(.4, *p[1:]) for p in V], .7, 'Steel', BRASS, seg=6, closed=True)
    for a, l, w in ((100, 5.6, .5), (0, 8.6, .35)): a = math.radians(a); m.tube([(.8, math.sin(a) * 1.5, -math.cos(a) * 1.5), (.8, -math.sin(a) * l, math.cos(a) * l)], w, 'Plain', DARK, seg=5)
    m.box((0, -9.5, -27), (.3, 9.5, -14), 'Plain', DARK, 0); m.tube([(.8, 0, -13), (.8, 0, -21)], .25, 'Steel', BRASS, seg=5); m.at((12, 0, -22.4), (0, 90, 0)); m.lathe([[2.6, -.3], [2.6, .3], [.1, .5]], 'Steel', BRASS, seg=16); m.at()
    m = Model('Farm_Pictures')
    for i, (x, z, w, h, k, t) in enumerate(((506, 158, 25, 31, 'photo1', 1), (540, 172, 25, 31, 'photo2', -1.5), (541, 132, 21, 26, 'photo5', 1), (578, 186, 25, 31, 'photo0', 0), (577, 146, 23, 29, None, -3), (616, 196, 21, 26, 'photo4', 2), (618, 160, 27, 34, 'photo3', -1), (662, 178, 25, 31, 'photo6', 1.5))):
        if k: framed(m, (x, SY - .4, z), -90, w, h, k, t, ('Wood', 'Pine', 'Wood')[i % 3], (2.4, 1.8, 3)[i % 3], tint=((1, 1, 1), (.4, .3, .2), (.5, .45, .4))[i % 3])
        else: m.at((x, SY - .4, z), (t, 0, -90)); m.box((.2, -w / 2 - 2, -h / 2 - 2), (1.8, w / 2 + 2, h / 2 + 2), 'Pine', (.55, .42, .30), .4, along=2); m.card([(1.95, w / 2, -h / 2), (1.95, -w / 2, -h / 2), (1.95, -w / 2, h / 2), (1.95, w / 2, h / 2)], 'Farm', SPOT['back']); m.tube([(2.1, -w / 2, h / 2 - 5), (2.6, 0, h / 2 - 7), (2.1, w / 2, h / 2 - 5)], .12, 'Steel', seg=4); m.at()      # this one looks at the wall
        if k: m.tube([(x - 5, SY - .8, z + h / 2 + 1), (x, SY - .6, z + h / 2 + 7), (x + 5, SY - .8, z + h / 2 + 1)], .1, 'Steel', (.4, .4, .4), seg=4); m.ball((x, SY - .8, z + h / 2 + 7), .5, 'Steel', BRASS, seg=6, rings=5)
    framed(m, (L - .4, -8, 128), 180, 27, 38, 'calendar', 1.5, None); m.ball((L - .8, -8, 146), .6, 'Steel', BRASS, seg=6, rings=5); framed(m, (.4, 32, 172), 0, 50, 37, 'sampler', -1, 'Wood', 2.6)
    framed(m, (SX - 3.4, SY + 4.6, 118), 180, 6.4, 108, 'marks', 0, None)        # on the post of the stair door
    return m
def dead():
    """The lamp over the table: enamel shade, a bulb that is dark, a cord across the ceiling to a white knob."""
    m = Model('Farm_LampDead'); m.tube([(0, 0, 14), (0, 0, 62)], .35, 'Plain', DARK, seg=6); m.lathe([[17, 0], [17.4, .3], [16.4, 3], [10, 7], [4, 9], [3, 14], [1, 15]], 'Enamel', (.12, .17, .14), seg=32, cap=False); m.lathe([[16.7, .3], [15.8, 2.8], [9.6, 6.4], [.1, 8]], 'Enamel', WHITE, seg=32, cap=False); m.ball((0, 0, 2.4), (3, 3, 3.8), 'Plain', (.30, .28, .23), seg=14, rings=10); m.lathe([[3, 60], [3.4, 61], [3.4, 64]], 'Plain', WHITE, seg=16); return m
def floorthings():
    m = Model('Farm_Rug'); k = 40; u0, v0, u1, v1 = SPOT['mat']        # braided rags, before the door
    f = lambda t, r_: (50 * r_ * math.cos(t), 62 * r_ * math.sin(t), .5 + .9 * abs(math.sin(r_ * 31)) + .5 * math.sin(3 * t) * r_ ** 4); V = [f(2 * math.pi * i / k, j / 20) for j in range(1, 21) for i in range(k)]; F = [[(j) * k + i, (j) * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for j in range(19) for i in range(k)]
    U = lambda i, j: ((u0 + u1) / 2 + (u1 - u0) / 2 * .97 * (j + 1) / 20 * math.cos(2 * math.pi * i / k), (v0 + v1) / 2 + (v1 - v0) / 2 * .97 * (j + 1) / 20 * math.sin(2 * math.pi * i / k)); m.add(V, F, 'Farm', uv=[[U(i, j), U(i + 1, j), U(i + 1, j + 1), U(i, j + 1)] for j in range(19) for i in range(k)], smooth=True); m.add([f(2 * math.pi * i / k, 1 / 20) for i in range(k)], [list(range(k))], 'Farm', uv=[[U(i, 0) for i in range(k)]]); m.tube([(50.4 * math.cos(t), 62.4 * math.sin(t), .6) for t in np.linspace(0, 6.2832, 41)[:-1]], .8, 'Wool', (.10, .06, .05), seg=6, closed=True)
    m = Model('Farm_Mat'); a, b, R_ = 58, 52, 1.6       # a woven mat over the hatch; one corner has been turned back, and lies in a round fold. Its back is plain jute
    low = lambda x, y: .9 + .25 * math.sin(x * .5) * math.sin(y * .43) + (2.0 if abs(x + 27) < 46 and abs(y + 10) < 46 else 2.0 * math.exp(-min(abs(abs(x + 27) - 46), 30) / 5)); back = lambda x, y: -(x + y + 62) / 1.4142      # how far behind the line of the fold
    def mat(x, y):
        d = back(x, y)
        if d <= 0: return (x, y, low(x, y))
        t = min(d / R_, math.pi); q = d + R_ * math.sin(t) - max(0, d - math.pi * R_); x, y = x + q / 1.4142, y + q / 1.4142; return (x, y, low(x, y) + R_ * (1 - math.cos(t)) + (.10 * math.sin(d * .5) + .035 * d) * (d > math.pi * R_))
    P_ = [[(-a + 2 * i, -b + 2 * j) for i in range(a + 1)] for j in range(b + 1)]; ST = lambda y: (.13, .06, .05) if int((y + 60) // 7) % 3 else (.195, .204, .15)
    for j in range(b):
        F = {}
        for i in range(a):
            p = (P_[j][i], P_[j][i + 1], P_[j + 1][i + 1], P_[j + 1][i])
            for t in ((0, 1, 3), (1, 2, 3)): c = [p[k] for k in t]; F.setdefault(sum(back(*q) for q in c) / 3 > 1.0, []).append(c)      # cut along the fold, so that it runs straight
        for under, T in F.items(): m.add([mat(*q) for c in T for q in c], [[3 * k, 3 * k + 1, 3 * k + 2] for k in range(len(T))], 'Wool', (.17, .135, .085) if under else ST(P_[j][0][1] + 1), uv=[[(q[0] / 30, q[1] / 30) for q in c] for c in T], smooth=True)
    bmesh.ops.remove_doubles(m.bm, verts=m.bm.verts[:], dist=.01); L_ = [(-a + 2 * i, -b) for i in range(a)] + [(a, -b + 2 * j) for j in range(b)] + [(a - 2 * i, b) for i in range(a)] + [(-a, b - 2 * j) for j in range(b)]; m.tube([mat(*q) for q in L_], .62, 'Wool', (.07, .035, .03), seg=5, closed=True)
    m = Model('Farm_Blown'); r = np.random.default_rng(4); ph = r.uniform(0, 6.3, 6); y0, y1 = DOOR
    def bl(u, v): y = y0 - 6 * u + (y1 - y0 + 12 * u) * v; e = min(1, 7 * v, 7 * (1 - v)) ** .6; reach = 128 + 30 * math.sin(4 * v + ph[0]) + 15 * math.sin(11 * v + ph[1]); way = math.exp(-((v - .62 - .03 * math.sin(14 * u)) / .13) ** 2); return (-13 + reach * u, y, (7.5 * (1 - u) ** 1.6 * (1 + .4 * math.sin(6 * v + ph[2])) * (1 - .72 * way) + 7 * math.exp(-((v - .06) / .12) ** 2) * (1 - u) * (u > .05) + (.9 * math.sin(9 * u + 14 * v) + .5 * math.sin(31 * u + 5 * v) * math.sin(23 * v)) * (1 - u) ** .6) * e + .35 - 1.5 * u ** 4)
    m.sheet(bl, 34, 32, 'Snow', size=(130, 100))
    for _ in range(80): x, y = 60 + abs(r.normal(0, 80)), r.normal(150, 40); q = r.uniform(.4, 1.5); m.ball((x, min(y, 270), .1 if x > 90 else 1), (q * 1.6, q * 1.3, q * .4), 'Snow', seg=6, rings=4)
    m = Model('Farm_Wet'); [puddle(m, *q, seed=i) for i, q in enumerate(((118, 128, 26, 15), (150, 176, 15, 10), (182, 118, 12, 9), (214, 268, 17, 9), (84, 224, 9, 7)))]
    m = Model('Farm_BootPaper')        # the paper the boots stand on
    for i, (x, t) in enumerate(((112, 2), (172, -3), (232, 1), (50, -2))):
        m.at((x, 268, .15 + .1 * i), (0, 0, t)); framed_ = SPOT['news']; m.card([(-29, 19, 0), (-29, -19, 0), (29, -19, 0), (29, 19, 0)], 'Farm', framed_)
    m.at(); return m

# ---------------------------------------------------------------- where everything stands
PLACES = [(-24, -66, 180, 'PlateA'), (-24, -18, 180, 'PlateB'), (-24, 34, 180, 'PlateA'), (24, -62, 0, 'PlateC'), (24, -12, 0, 'PlateA'), (24, 38, 0, 'PlateB'), (2, -84, -90, 'PlateB'), (0, 82, 90, 'PlateA'), (-26, 76, 180, 'Tin')]     # x, y from the middle, which way its eater sits
def fewer(swap):
    """Small things wear a surface the room has anyway: every surface is 1 to 4 MB in the game."""
    for m in MODELS.values():
        for a, b in swap.items():
            if a not in m.mats: continue
            i, k = m.mats.index(a), SIZE[a] / SIZE[b]
            for f in m.bm.faces:
                if f.material_index == i:
                    for l in f.loops: l[m.uv].uv *= k
            if b in m.mats:
                j = m.mats.index(b)
                for f in m.bm.faces: f.material_index = j if f.material_index == i else f.material_index
                m.mats.pop(i)
                for f in m.bm.faces: f.material_index -= f.material_index > i
            else: m.mats[i] = b
def build():
    shell(); doors(); window(); cooker(); woodbox(); table(); chairs(); things(); oil('Farm_Oil', 'FarmFlame'); lantern('Farm_Lantern', 'Glass'); dresser(); sink(); boots(); pegs(); hatch(); dried(); wallthings(); dead(); floorthings()
    coats()
    r = radio('Farm_Radio', 'FarmDial'); cord(r, [(-16, 8, 3), (-19, 12, 3), (-19.5, 19, 1), (-15, 24, .5), (-2, 27, .4), (8, 27, .2), (14, 28, -8), (13, 29, -22)])
    flour(); hands(); modern()
    fewer({'Vinyl': 'Plain', 'Enamel': 'Plain', 'Knit': 'Wool', 'Canvas': 'Wool', 'Shingle': 'Wood', 'Carton': 'Pine', 'Brick': 'Paint', 'Plaster': 'Paint'})
    for n in ('Shell', 'Window', 'Glass', 'Frost', 'SillSnow', 'Curtain', 'Sink', 'Pictures', 'Blown', 'Wet', 'BootPaper'): place('Farm_' + n)
    place('Farm_Door', (-6.5, DOOR[0] + 2, 1), -76, 'front_door'); place('Farm_Hands', (-6.5, DOOR[0] + 2, 1), -76, 'flour_hands'); place('Farm_Flour', (TX, TY, TT), 0, 'flour'); place('Farm_Mat', (283, -118, 0), 0, 'mat'); place('Farm_BackDoor', (L + 6.5, BACK[0] + 1.6, 1), 0, 'back_door'); place('Farm_StairDoor', (SX - 4.6, STAIR[1] - 1, 1), 93, 'stair_door')
    place('Farm_Range', (L - 4, -176, 0), 0, 'range'); place('Farm_WoodBox', (686, -76, 0), 0); place('Farm_Table', (TX, TY, 0), 0, 'table'); place('Farm_Dresser', (345, -W + 4, 0), 0, 'dresser'); place('Farm_Radio', (366, -W + 23, 91.4), 84, 'radio')
    ch = [('Ladder', -62, -44, 4), ('Hoop', -70, 20, -14), ('Slat', 64, -40, 176), ('Bent', 60, 24, 187), ('Tube', 4, -122, 92), ('Plain', 12, 124, 252)]
    for i, (n, x, y, a) in enumerate(ch): place('Farm_Chair' + n, (TX + x, TY + y, 0), a, 'chair%d' % (i + 1))
    q = random.Random(6)
    for i, (n, z) in enumerate((('PlateB', 0), ('PlateA', 1.7), ('PlateA', 3.4), ('PlateC', 5.1), ('PlateB', 6.8))): place('Farm_' + n, (TX + 27 + .5 * (i % 2), TY + 10 - .4 * i, TT + 1.3 + z), 50 * i, 'stack%d' % (i + 1))
    for i, (x, y, a, n) in enumerate(PLACES):       # a = 180: the eater sits on the side of -x
        if i not in (2, 5, 7, 8): continue        # the others are still in the stack
        t = math.radians(a); c, s = math.cos(t), math.sin(t); at = lambda f, g: (TX + x + c * f - s * g, TY + y + s * f + c * g, TT + .15); j = q.uniform(-4, 4)      # f towards the eater, g to his... the fork lies on his left
        place('Farm_' + n, at(0, 0), q.uniform(0, 360), 'plate%d' % (i + 1)); place('Farm_Fork', at(0, 14.6), a + 180 + j); place('Farm_Knife' if i != 8 else 'Farm_Spoon', at(0, -15), a + 180 - j)
        if i not in (2, 5): place('Farm_' + ('Cup' if i % 3 else 'Glass1'), at(-14 if i < 6 else -10, -13 if i < 6 else -16), q.uniform(0, 360))
    place('Farm_Oil', (TX - 4, TY - 2, TT + .15), 40, 'table_lamp'); place('Farm_Jug', (TX + 3, TY + 24, TT + .15), 200); place('Farm_Salt', (TX - 8, TY - 18, TT + .15)); place('Farm_Note', (TX + 1, TY + 50, TT + .15), 172, 'note')
    place('Farm_Lantern', (242, 150, 191), 0, 'lantern'); place('Farm_LampDead', (TX + 32, TY + 40, 169), 0, 'lamp_dead')
    place('Farm_Pegs', (156, W - 1.8, 170))
    for i, (n, x, a) in enumerate((('A', 95, 3), ('D', 57, -4), ('C', 19, 2), ('E', -19, -3))): place('Farm_Coat' + n, (156 + x, W - 2, 172), a, 'coat%d' % (i + 1))
    for n, x, a in (('A', 251, -91), ('B', 213, -89), ('C', 175, -88), ('D', 138, -92)): place('Farm_Boots' + n, (x, 268, .4), a, 'boots' + n)
    place('Farm_Hatch', (258, -128, 0), 0, 'hatch'); place('Farm_Rug', (164, 158, 0), 0)
    place('Farm_Apples', (602, -168, 230.6)); place('Farm_Apples', (422, -200, 230.6), 180)
    for i, (n, x, y) in enumerate((('HerbsA', 332, -240), ('HerbsB', 332, -214), ('HerbsA', 332, -186), ('Onions', 602, -52), ('HerbsB', 512, -230), ('HerbsA', 602, -276))): place('Farm_' + n, (x, y, 231), 70 * i)
    place('Farm_Backpack', (292, W - 13, .2), 78, 'school_bag'); place('Farm_Charger', (437, -W + .2, 40), 0); place('Farm_Alarm', (380, 88, H - .2), 30)
    place('Farm_Clock', (L - .4, -8, 180), 180, 'clock')

WARM, FIRE, COLD = (1, .70, .40), (1, .42, .14), (.42, .58, 1)
GAME_LIGHTS = [light((476, -126, 129), 16, 620, WARM, .4, True, flicker=.12), light((580, -214, 40), 8, 520, FIRE, .5, True, flicker=.35), light((-210, 168, 232), 170, 950, COLD, .7, True, to=[210, 138, 10], cone=32),
               light((300, 60, 176), 6, 380, (.94, .92, .92), .1), light((170, 90, 206), 7, 400, (.80, .87, 1), .1), light((600, 80, 186), 4.6, 360, (.52, .67, 1), .1), light((430, 185, 160), 3, 260, (.60, .73, 1), .1), light((44, -130, 150), 7, 460, COLD, .4), light((374, -262, 106), .5, 120, (1, .55, .2), .1)]
STAGE = {'on': True, 'origin': [0, 680000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0},
         'player': [213, 116], 'spots': [{'at': [163, 17]}, {'at': [216, 220]}, {'at': [84, 58]}, {'at': [112, -52]}, {'at': [124, 219]}, {'at': [290, 40]}, {'at': [296, 200]}, {'at': [190, -52]}],
         'shots': [{'from': [30, -262, 150], 'look': [500, 82, 134], 'fov': 68}, {'from': [360, 30, 142], 'look': [600, -170, 102], 'fov': 56}, {'from': [416, 14, 150], 'look': [140, 100, 150], 'fov': 64}, {'from': [598, -262, 156], 'look': [270, 26, 122], 'fov': 64}],
         'trees': {'seed': 11, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1204, 1634, 1204]], 'clear': []}, 'dry': [[-200, -304, -20, 850, 304, 520]], 'sound': {'wind': .35}}
EXTRA = [((425, 95), 180, None)]
SHOTS = {'near_flour': ((395, -205, 132), (478, -168, 74), 58, .3), 'near_hands': ((66, 34, 142), (58, 116, 118), 52, .8), 'near_mat': ((190, -40, 130), (270, -120, 0), 58, .7), 'near_range': ((560, -110, 130), (680, -190, 92), 62, .3), 'near_table': ((400, -60, 128), (490, -130, 76), 62, .2), 'near_dresser': ((350, -140, 142), (346, -285, 128), 62, .5), 'near_sink': ((150, -100, 142), (10, -130, 104), 60, .8), 'near_coats': ((120, 110, 152), (200, 282, 142), 62, .6), 'near_door': ((250, 90, 140), (0, 150, 105), 60, .6),
         'near_stair': ((330, 160, 140), (480, 240, 120), 56, .8), 'near_photos': ((580, 60, 160), (582, 195, 160), 62, .7), 'near_back': ((560, 60, 140), (720, 60, 130), 62, .7), 'near_hatch': ((190, -60, 120), (262, -130, 0), 56, .7), 'ceil': ((200, 0, 120), (560, -120, 245), 66, .7), 'near_radio': ((360, -205, 118), (366, -270, 100), 50, .2), 'near_fire': ((590, -190, 95), (650, -217, 56), 50, .2), 'near_boots': ((180, 180, 80), (185, 270, 10), 60, .7)}
run(globals())
