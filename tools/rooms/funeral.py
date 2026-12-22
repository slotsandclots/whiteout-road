"""The church of the Funeral opening, just after half of its roof came down. x -638 (street doors) to 652 (altar wall), y -330 (stove side)
to 330 (side door, fallen roof), z up; centimetres, the same numbers as the plain set in data/scenes.json.
python funeral.py look <picture,...> [full]   pictures into <work>/out
python export.py funeral                      models, surfaces and layout into <work>/export/funeral"""
import sys, math, random
import numpy as np
from kit import *
from intro_props import beam, tray, case
X0, X1, W, EAVE, RIDGE, PITCH = -638, 652, 330, 422, 646, 33.7
WIN, SILL, HEAD, HALF = (-420, -190, 40, 270), 104, 358, 39
FLOOR, DADO, DARK, PEW, OAK, IRON, BRASS, LIME = (.40, .33, .27), (.17, .115, .08), (.13, .085, .06), (.24, .145, .09), (.78, .56, .34), (.030, .030, .033), (1.0, .74, .36), (.66, .64, .60)
GLOW.update({'SnowLight': ((.55, .70, 1.0), .055), 'Flame': ((1.0, .55, .20), 26.0), 'Coals': ((1.0, .20, .025), 2.2)})

def frame(pos=(0, 0, 0), rot=(0, 0, 0)):
    """The game's own turn (pitch, yaw, roll), so that a rot from the scene can be used here as it is."""
    (cp, sp), (cy, sy), (cr, sr) = ((math.cos(math.radians(a)), math.sin(math.radians(a))) for a in rot)
    return Matrix(((cp * cy, sr * sp * cy - cr * sy, -(cr * sp * cy + sr * sy), pos[0]), (cp * sy, sr * sp * sy + cr * cy, cy * sr - cr * sp * sy, pos[1]), (sp, -sr * cp, cr * cp, pos[2]), (0, 0, 0, 1)))
def put(m, src, M=None, swap={}):
    """A finished model as part of another one. swap: {surface: (other surface, tint)}"""
    old = m.M; m.M = M if M is not None else Matrix.Identity(4); s = MODELS[src]; s.bm.faces.ensure_lookup_table(); by = {}
    for f in s.bm.faces: by.setdefault((f.material_index, f.smooth, tuple(round(c, 3) for c in f.loops[0][s.col][:3])), []).append(f)
    for (i, smooth, tint), fs in by.items():
        ids, V, F, U = {}, [], [], []
        for f in fs:
            for v in f.verts:
                if v not in ids: ids[v] = len(V); V.append(v.co[:])
            F.append([ids[v] for v in f.verts]); U.append([l[s.uv].uv[:] for l in f.loops])
        mat = s.mats[i]
        if mat in swap: mat, t = swap[mat]; tint = tuple(a * b for a, b in zip(tint, t))
        m.add(V, F, mat, tint, uv=U, smooth=smooth)
    m.M = old
def part(name, make, *a, **k):
    """Built once to be used inside other models, never placed itself."""
    if name not in MODELS: make(*a, **k)
    return name
def shade(c, r, s=.12): k = 1 + r.uniform(-s, s); return tuple(q * k for q in c)
def boards(m, x0, x1, y0, y1, z0, z1, wide, r, tint, mat='Pine', cut=(260, 480), gap=.35, axis=0, s=.16, ends=None):
    """Boards side by side between y0 and y1 that run along x (axis 0) or y (axis 1), butted at random. ends(y): its own start and stop."""
    n = max(1, round((y1 - y0) / wide)); w = (y1 - y0) / n
    for i in range(n):
        a, b = ends(y0 + w * (i + .5)) if ends else (x0, x1); p = a - (r.uniform(0, cut[0]) if not ends else 0)
        while p < b - 1:
            q = min(b, p + r.uniform(*cut)); q = b if b - q < 40 else q; u, v = max(a, p) + (.12 if p > a else 0), q - .12; p = q
            if v - u < 2: continue
            j = r.uniform(-.12, .12); A, B = (u, y0 + w * i + gap / 2, z0 + j), (v, y0 + w * (i + 1) - gap / 2, z1 + j)
            if axis: A, B = (A[1], A[0], A[2]), (B[1], B[0], B[2])
            m.box(A, B, mat, shade(tint, r, s), .35, 1, along=axis)

# ---------------------------------------------------------------- the building
def arch(c, y0, y1, m):
    """The two corners of a window opening above its pointed arch."""
    for s in (-1, 1):
        P = [(c + s * HALF, HEAD), (c, HEAD)] + [(c + s * x, z) for x, z in ARC[::-1]]; m.extrude(P, 1, y0, y1, 'Plaster', LIME)
ARC = [((HALF + 28) * math.cos(t) - 28, 290 + (HEAD - 291) * math.sin(t) / math.sin(math.acos(28 / (HALF + 28)))) for t in np.linspace(0, math.acos(28 / (HALF + 28)), 9)]
def shell():
    m = Model('Church_Shell'); r = np.random.default_rng(1)
    m.box((X0 - 4, -W - 4, -9), (X1 + 4, W + 4, -3.2), 'Plain', (.02, .017, .015), 0); boards(m, X0, X1, -W, W, -3, 0, 18.9, r, FLOOR, gap=.55)
    for s in (-1, 1):
        a, b = sorted((s * W, s * (W + 16))); hole = [(c - HALF, c + HALF) for c in WIN]; door = [(422, 518)] if s > 0 else []
        cuts = sorted([X0 - 16, X1 + 16] + [q for h in hole + door for q in h])
        for u, v in zip(cuts, cuts[1:]):
            mid = (u + v) / 2; zs = [(0, SILL), (HEAD, EAVE + 6)] if any(h[0] < mid < h[1] for h in hole) else [(218, EAVE + 6)] if any(h[0] < mid < h[1] for h in door) else [(0, EAVE + 6)]
            for z0, z1 in zs: m.box((u, a, z0), (v, b, z1), 'Plaster', LIME, 0, shift=(0, .15 * s))
        for c in WIN: arch(c, a + .02, b - .02, m)
        i = s * W; q = i - s * 2.2
        # boards to the height of the sills, a rail, a foot; plate and cornice under the roof
        for x in np.arange(X0, X1 - 5, 11.95):
            if s > 0 and 412 < x + 6 < 528: continue
            m.box((x + .25, q, 3), (x + 11.7, i + .4 * s, 97), 'Pine', shade(DADO, r, .14), .5, 1, along=2)
        for u, v in ((X0, X1),) if s < 0 else ((X0, 414), (526, X1)): m.box((u, i - s * 4.6, 96.5), (v, i + .3 * s, 101.5), 'Pine', DADO, 1.1, along=0); m.box((u, i - s * 3.8, 0), (v, i + .3 * s, 15), 'Pine', DADO, .8, along=0)
        m.box((X0, i - s * 9, EAVE - 11), (X1 if s < 0 else X1, i + s * 2, EAVE + 4), 'Pine', DARK, 1.2, along=0)
    for x, s in ((X0, 1), (X1, -1)):       # the end walls up to the ridge
        P = [(-W, 0), (W, 0), (W, EAVE + 4), (0, RIDGE - 2), (-W, EAVE + 4)]; a, b = sorted((x, x - s * 16)); m.add([(x, y, z) for y, z in P], [list(range(5))], 'Plaster', LIME, shift=(0, 0)); m.add([(x - s * 16, y, z) for y, z in P], [list(range(5))], 'Plaster', LIME, shift=(0, 0))
        for y in np.arange(-W + 2, W - 6, 11.95):
            if s > 0 and -98 < y + 6 < 98: continue
            m.box((x - .4 * s, y + .25, 3), (x + 2.2 * s, y + 11.7, 97), 'Pine', shade(DADO, r, .14), .5, 1, along=2)
        for u, v in ((-W, W),) if s < 0 else ((-W, -96), (96, W)): m.box((x - .3 * s, u, 96.5), (x + 4.6 * s, v, 101.5), 'Pine', DADO, 1.1, along=1); m.box((x - .3 * s, u, 0), (x + 3.8 * s, v, 15), 'Pine', DADO, .8, along=1)
    # street doors, shut, the snow has them from outside
    for y0, y1 in ((-84, -.4), (.4, 84)):
        for i in range(6): w = (y1 - y0) / 6; m.box((X0 - .3, y0 + w * i + .2, 1), (X0 + 4, y0 + w * (i + 1) - .2, 226), 'Pine', shade(DADO, r, .12), .5, 1, along=2)
        for z in (30, 118, 200): m.box((X0 + 3.6, y0 + 3, z), (X0 + 6.6, y1 - 3, z + 13), 'Pine', DARK, .8, along=1)
    m.box((X0 + 6, -70, 131), (X0 + 11, 70, 141), 'Pine', DARK, 1, along=1); [m.box((X0 + 3, y - 3, 126), (X0 + 13, y + 3, 145), 'Plain', IRON, .5) for y in (-52, 52)]
    for y0, y1, z0, z1 in ((-97, -84, 0, 240), (84, 97, 0, 240), (-97, 97, 227, 240)): m.box((X0 - 2, y0, z0), (X0 + 7, y1, z1), 'Pine', DADO, 1, along=2 if z1 - z0 > 20 else 1)
    # the step of the altar
    boards(m, 566, X1, -210, 210, 25, 28, 17.5, r, FLOOR); [m.box((563, -211 + 14.05 * i, 0), (566, -211 + 14.05 * (i + 1) - .3, 25), 'Pine', shade(DADO, r), .4, 1, along=2) for i in range(30)]; m.box((561, -213, 24.5), (568, 213, 28.4), 'Pine', DADO, 1, along=1)
    for y in (-210, 210): m.box((566, y - 1.5, 0), (X1, y + 1.5, 25), 'Pine', DADO, .5, along=0)
    m.box((548, -104, 0), (564, 104, 13.5), 'Pine', DADO, 1, along=1)
    return m

def window():
    """The sash of one window: two lights with pointed heads and a ring above them. Zero is the middle of the wall on the floor; the room is at +x here and it is turned into place."""
    m = Model('Church_Window'); T = (.62, .60, .54)
    loop = [(2, HALF, SILL)] + [(2, a, z) for a, z in ARC] + [(2, -a, z) for a, z in ARC[::-1][1:]] + [(2, -HALF, SILL)]
    m.tube(loop, 2.7, 'Pine', T, seg=8)
    m.tube([(2, 0, SILL), (2, 0, 312)], 1.7, 'Pine', T, seg=8)
    for s in (-1, 1): m.tube(curve([(2, s * 37, 262), (2, s * 34.5, 278), (2, s * 27.5, 291), (2, s * 18.5, 300)], 3), 1.3, 'Pine', T, seg=6); m.tube(curve([(2, 0, 262), (2, s * 2.5, 278), (2, s * 9.5, 291), (2, s * 18.5, 300)], 3), 1.3, 'Pine', T, seg=6)
    m.tube([(2, 11.5 * math.cos(t), 324 + 11.5 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]], 1.4, 'Pine', T, seg=6, closed=True)
    for z in (146, 188, 230): m.box((.9, -HALF, z - .8), (3.1, HALF, z + .8), 'Pine', T, .3, 1, along=1)
    for s in (-1, 1): m.box((1, s * 19.5 - .7, SILL), (3, s * 19.5 + .7, 262), 'Pine', T, .3, 1, along=2)
    P = [(HALF, SILL)] + ARC + [(-a, z) for a, z in ARC[::-1][1:]] + [(-HALF, SILL)]
    m.add([(.2, a, z) for a, z in P], [list(range(len(P)))], 'Frost', uv=[[((a + HALF) / (2 * HALF), (z - SILL) / (HEAD - SILL)) for a, z in P]]); m.add([(-6, a, z) for a, z in P], [list(range(len(P)))], 'SnowLight')
    # snow has packed against the glass from outside, blue and dim
    m.sheet(lambda u, v: (-1.2 - 3.5 * v, -HALF + 2 * HALF * u, SILL - 1 + (34 + 15 * math.sin(u * 5 + 1) + 5 * math.sin(u * 13)) * v), 16, 3, 'Snow', (.34, .42, .55))
    m.box((1, -HALF - 5, SILL - 4), (17, HALF + 5, SILL + .6), 'Pine', T, 1.1, along=1)
    return m

SLOPE = {-1: frame((0, -169, 533), (0, 0, -PITCH)), 1: frame((0, 169, 533), (0, 0, PITCH))}
def tear(y):        # where the roof that still stands begins; y along the slope from the ridge (-203) to the wall (203)
    return 128 + 40 * math.sin(y * .021 + 1) + 17 * math.sin(y * .083) + 9 * math.sin(y * .31)
def rafter(m, x, r, M, y0=-203, y1=205): m.M = M; m.box((x - 7, y0, -23), (x + 7, y1, -2.2), 'Pine', shade(DARK, r, .15), 1.1, along=1)
def roof():
    m = Model('Church_Roof'); r = np.random.default_rng(2)
    for s in (-1, 1):
        m.M = SLOPE[s]
        if s < 0: boards(m, X0 - 10, X1 + 10, -206, 206, -1.6, 1.4, 15.8, r, (.20, .14, .10), cut=(300, 460))
        else: boards(m, 0, 0, -206, 206, -1.6, 1.4, 15.8, r, (.20, .14, .10), cut=(300, 460), ends=lambda y: (tear(y) + r.uniform(-14, 12), X1 + 10))
        for x in (-600, -460, -320, -180, -40, 100, 240, 380, 520) if s < 0 else (240, 380, 520): rafter(m, x, r, SLOPE[s])
        for y in (-28, 100) if s < 0 else (28, -100): m.M = SLOPE[s]; m.box((X0 if s < 0 else 186, y - 8, -38), (X1, y + 8, -23.2), 'Pine', DARK, 1.2, along=0)
    m.M = Matrix.Identity(4); m.box((X0, -8, 620), (X1, 8, 647), 'Pine', DARK, 1.2, along=0)
    # shingles and snow on what still stands, seen where it is torn, against the sky
    m.M = SLOPE[1]; m.sheet(lambda u, v: ((tear(-206 + 412 * v) + 7) * (1 - u) + (X1 + 14) * u, -206 + 416 * v, 3.2), 3, 40, 'Shingle', size=(500, 412), smooth=False)
    def lip(u, v): y = -206 + 416 * v; a = tear(y) + 9 + 5 * math.sin(y * .17); h = 25 + 5 * math.sin(y * .05) + 2.5 * math.sin(y * .21); q = min(1, u * 7); return (a + (150 + 0 * u) * max(0, u - .02) * 1.0, y, 3.4 + h * (q ** .5))
    m.sheet(lip, 18, 60, 'Snow')
    # the torn edge: boards that end in splinters, rafters that broke off below the ridge and above the wall
    for k, (l, e, w) in enumerate(((150, 46, 14), (74, 30, 14), (52, 26, 14))): part('_stub%d' % k, beam, '_stub%d' % k, l, w, 20, (0, e), 60 + k, snow=False)
    for x, k, up in ((100, 0, 1), (-40, 1, 1), (-180, 2, 1), (-320, 1, 1), (-460, 2, 1), (-600, 0, 1), (100, 1, 0), (-40, 2, 0), (-180, 1, 0), (-320, 2, 0), (-460, 1, 0), (-600, 2, 0)):
        L_ = (150, 74, 52)[k]; g = Matrix.Translation((x, -204 + L_ / 2, -12.5)) if up else Matrix.Translation((x, 206 - L_ / 2, -12.5)) @ Matrix.Rotation(math.pi, 4, 'Z'); put(m, '_stub%d' % k, SLOPE[1] @ g, {'Wood': ('Pine', DARK)})
    m.M = SLOPE[1]
    for j in range(2):      # a few boards still nailed on below the ridge
        x = X0
        while x < 90: l = r.uniform(60, 190); (m.box((x, -204 + 15.8 * j, -1.6), (min(x + l, 118), -204 + 15.8 * (j + 1) - .4, 1.4), 'Pine', shade((.20, .14, .10), r), .4, 1, along=0) if r.random() < (.8, .4)[j] else 0); x += l + r.uniform(0, 30)
    m.M = Matrix.Identity(4)
    ph = r.uniform(0, 6, 3); m.sheet(lambda u, v: (X0 - 8 + (122 - X0) * u, W - 3 + 24 * v + 1.5 * math.sin(u * 60), EAVE + 3.4 + (13 + 5 * math.sin(u * 23 + ph[0]) + 3 * math.sin(u * 61 + ph[1])) * math.sin(math.pi * min(1, .04 + v)) ** .5), 90, 8, 'Snow')      # snow on the bare top of the wall
    m.sheet(lambda u, v: (X0 + (110 - X0) * u, -8 + 17 * v, 646.5 + (9 + 3 * math.sin(u * 37)) * math.sin(math.pi * v) ** .5), 80, 6, 'Snow')
    return m

def truss(m, x, r, whole=True):
    """Tie beam, two principal rafters below the purlins, a king post with its iron strap, two struts, pegs."""
    A = lambda a, b, w, h, t=DARK: bar(m, a, b, w, h, shade(t, r, .1))
    if whole: m.box((x - 8, -W - 4, 418), (x + 8, W + 4, 438), 'Pine', DARK, 1.4, along=1)
    for s in (-1, 1) if whole else (-1,):
        A((x, s * 300, 433), (x, s * 7, 616 - 2), 14, 17); A((x, s * 8, 462), (x, s * 142, 524), 11, 12); m.box((x - 9.2, s * 304 - 12, 417), (x + 9.2, s * 304 + 12, 439), 'Plain', IRON, .4)
    m.box((x - 7.5, -9, 436 if whole else 470), (x + 7.5, 9, 628), 'Pine', DARK, 1.2, along=2)
    if whole:
        for q in (-8.4, 8.4): m.box((x + q - .5, -4, 414), (x + q + .5, 4, 482), 'Plain', IRON, .2); [m.at((x + q + .4 * np.sign(q), 0, z), (0, 90 * np.sign(q), 0)) and m.lathe([[1.6, 0], [1.5, .8], [.1, 1.3]], 'Plain', IRON, seg=6) for z in (424, 446, 470)]; m.at()
        m.box((x - 9, -4.5, 413), (x + 9, 4.5, 418.3), 'Plain', IRON, .4)
def bar(m, a, b, w, h, tint, mat='Pine'):
    """A straight timber from a to b (in a plane x = constant or level), w across, h high."""
    a, b = Vector(a), Vector(b); d = b - a; L_ = d.length; d.normalize(); side = Vector((0, 0, 1)).cross(d).normalized() if abs(d.z) < .99 else Vector((1, 0, 0)); up = d.cross(side); old = m.M
    m.M = Matrix(((side.x, d.x, up.x, (a.x + b.x) / 2), (side.y, d.y, up.y, (a.y + b.y) / 2), (side.z, d.z, up.z, (a.z + b.z) / 2), (0, 0, 0, 1))); m.box((-w / 2, -L_ / 2, -h / 2), (w / 2, L_ / 2, h / 2), mat, tint, .9, along=1); m.M = old
def trusses():
    m = Model('Church_Trusses'); r = np.random.default_rng(3)
    for x in (-390, 310, 590): truss(m, x, r)
    truss(m, -110, r, False); part('_tie', beam, '_tie', 356, 16, 20, (0, 52), 71, snow=False); put(m, '_tie', Matrix.Translation((-110, -W + 174, 428)), {'Wood': ('Pine', DARK)})      # this one's tie broke in the middle
    return m

def side_door():
    m = Model('Church_Door'); r = np.random.default_rng(4)      # zero is the hinge on the floor (424, 322); it is shut
    for i in range(6): w = 92 / 6; m.box((i * w + .2, -1.5, 1), ((i + 1) * w - .2, 1.6, 214), 'Pine', shade(DADO, r, .12), .5, 1, along=2)
    for z in (22, 104, 184): m.box((3, -4.2, z), (89, -1.3, z + 13), 'Pine', DARK, .9, along=0)
    for z in (28.5, 190.5): m.strip([(-3, -4.8, z, .4, 2.4), (24, -4.8, z, .4, 2.0), (56, -4.8, z, .4, 1.3), (60, -4.8, z, .4, 2.6), (64, -4.8, z, .4, .4)], 'Plain', IRON); [m.ball((x, -5.2, z), .8, 'Plain', IRON, seg=8, rings=5) for x in (6, 24, 44)]
    m.box((70, -5, 97), (86, -4, 121), 'Plain', IRON, .3); m.tube(curve([(78, -5, 101), (78, -9, 102.5), (78, -9.5, 109), (78, -9, 115.5), (78, -5, 117)], 3), .8, 'Plain', IRON); m.box((60, -6.4, 122), (90, -4.6, 125), 'Plain', IRON, .4)
    f = Model('Church_DoorFrame')
    for x0, x1, z0, z1 in ((410, 423, 0, 230), (517, 530, 0, 230), (410, 530, 217, 230)): f.box((x0, W - 6, z0), (x1, W + 17, z1), 'Pine', DADO, 1, along=2 if x1 - x0 < 20 else 0)
    f.box((420, W - 8, -1), (520, W + 17, 1.6), 'Pine', FLOOR, .6, along=0); f.box((404, W - 9, 230), (536, W + 1, 235), 'Pine', DADO, 1, along=0); f.box((422, W + 9, 0), (518, W + 12, 218), 'Plain', (.01, .012, .016), 0)
    f.sheet(lambda u, v: (426 + 88 * u, W - 30 + 34 * v, -1.2 + (1.2 + 3.4 * v * v + .8 * math.sin(u * 14)) * math.sin(math.pi * u) ** .4 * min(1, 3 * v)), 26, 8, 'Snow')     # it has blown in under the door
    return m

# ---------------------------------------------------------------- pews
def pew(name, seed, bad=0):
    """Zero is the middle on the floor, people look towards +x. 222 wide. bad: how much is broken off at the far end (+y)."""
    m = Model(name); r = np.random.default_rng(seed); a, b = -108, 108 - bad; T = lambda s=.1: shade(PEW, r, s)
    m.sheet(lambda u, v: ((-19 + 38 * u), a + (b - a) * v, 46.4 - 1.5 * math.sin(math.pi * min(1, u * 1.2)) ** 1.2 - .9 * max(0, u - .92) * 20), 10, 2, 'Pine', PEW, size=(38, 216)); m.box((-19, a, 42.5), (19.6, b, 44.6), 'Pine', T(), .9, along=1)
    for i in range(4): z0 = 48 + i * 12; q = lambda z: -17.6 - (z - 44) * .10; m.extrude([(q(z0) - 2.3, z0), (q(z0), z0), (q(z0 + 11.7), z0 + 11.7), (q(z0 + 11.7) - 2.3, z0 + 11.7)], 1, a, b, 'Pine', T(.16))
    m.extrude([(-29, 95), (-20.5, 95), (-19.6, 96.4), (-20, 99), (-22, 100.4), (-27, 100.2), (-29.6, 98.4)], 1, a - 1, b, 'Pine', T(), smooth=False)
    m.box((14, a, 8), (16.4, b, 42.6), 'Pine', T(), .6, along=1)
    # the shelf for books on the back, for those behind
    m.box((-36, a + 4, 66), (-23, b - 4, 67.6), 'Pine', T(), .5, along=1); m.box((-36.4, a + 4, 67), (-35, b - 4, 74), 'Pine', T(), .5, along=1)
    for y in range(int(a + 12), int(b - 12), 13):
        if r.random() < .55: h, w = r.uniform(17, 21), r.uniform(1.6, 3); d = r.uniform(11, 13); m.at((-29.5 + r.uniform(-1, 1), y, 67.7), (0, r.uniform(-9, 9), r.uniform(-5, 5))); c = [(.07, .012, .012), (.02, .022, .03), (.025, .04, .03)][r.integers(3)]; m.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), 'Plain', c, .3); m.box((-w / 2 + .35, -d / 2 + .5, .5), (w / 2 - .35, d / 2 + .06, h + .06), 'Plain', (.60, .54, .42), .1); m.at()
    # ends: an outline with a scroll at the arm
    E = [(-25, 0), (19, 0), (19, 6), (17, 12), (17, 40), (21, 50), (21.5, 58), (19, 63), (14.5, 64.5), (8, 62), (0, 62), (-8, 66), (-14, 76), (-17, 92), (-19, 103), (-24, 107), (-30, 105), (-31, 99), (-28, 80), (-26, 40)]
    for y0, y1 in ((-112, -107.5),) + (((107.5, 112),) if not bad else ()):
        m.extrude(E, 1, y0, y1, 'Pine', T(.05), along=2); o = y0 - .5 if y0 < 0 else y1 + .5; k = [(x * .72 - 2, z * .78 + 9) for x, z in E]; m.tube([(x, o, z) for x, z in k], .7, 'Pine', T(), seg=5, closed=True)
    if bad:     # broken off in long splinters
        for i in range(20): z = r.uniform(43, 99); x = -17.6 - (z - 44) * .10 - 1.2 if z > 48 else r.uniform(-17, 17); z = z if z > 48 else 43.6; l = r.uniform(6, 34); m.box((x - .8, b - 3, z - r.uniform(.6, 2.4)), (x + .8, b + l, z + .7), 'Pine', (.62, .46, .30), .2, 1, along=1)
    return m

# ---------------------------------------------------------------- what came down
SLABS = [(-577.16, 72, (4, 3, 9)), (-482.43, 88, (-7, -6, 14)), (-374.25, 78, (5, 8, 9)), (-262.41, 84, (-6, -4, 17)), (-162.17, 80, (8, 7, 14)), (-57.1, 66, (-5, -9, 17)), (42.92, 58, (2, 7, 5))]
def slab(k):
    """A piece of the roof: boards on two bits of rafter, shingles, snow. Its far end lies against the wall."""
    m = Model('Church_Slab%d' % k); r = np.random.default_rng(100 + k); y0, y1 = -165 + r.uniform(-6, 14), 100; ph = r.uniform(0, 6.3, 8); m.M = frame((0, 0, 0), SLABS[k][2])
    side = lambda y, s: s * (47 + 6 * math.sin(y * .045 + ph[0] + s) + 5 * math.sin(y * .13 + ph[1] * s)) + r.uniform(-7, 9) * s
    boards(m, 0, 0, y0, y1, -1.6, 1.4, 15.4, r, (.23, .165, .115), cut=(70, 190), ends=lambda y: (side(y, -1), side(y, 1)))
    for i, x in enumerate((-30, 34)):
        L_ = (y1 - y0) - (8, 34)[i]; n = '_r%d%d' % (k, i); beam(n, L_, 13, 17, (r.uniform(14, 40), 0), 200 + 2 * k + i, snow=False, tint=(1, .9, .8)); put(m, n, m.M @ Matrix.Translation((x, y1 - L_ / 2, -10.4)), {'Wood': ('Pine', DARK)})
    a, b = y0 + 16, y1 - 2; e = lambda y, s: s * (43 + 6 * math.sin(y * .045 + ph[0] + s) + 6 * math.sin(y * .11 + ph[2]))
    m.sheet(lambda u, v: (e(a + (b - a) * v, -1) * (1 - u) + e(a + (b - a) * v, 1) * u, a + (b - a) * v, 3.2 + 1.2 * math.sin(v * 41 + u * 5) * .3), 6, 26, 'Shingle', size=(90, b - a), smooth=False)
    for i in range(16): m2 = m.M; y = r.uniform(a, b); s = r.choice((-1, 1)); m.M = m2 @ Matrix.Translation((e(y, s) - s * 3, y, 4.2)) @ frame((0, 0, 0), (r.uniform(-14, 14), r.uniform(-40, 40), r.uniform(-14, 14))); m.box((-6, -15, -.5), (6, 15, .5), 'Shingle', bevel=.2, seg=1); m.M = m2
    def snow(u, v):
        y = a + 4 + (b - a - 4) * v; lo, hi = e(y, -1) + 3 + 5 * math.sin(y * .07 + ph[3]), e(y, 1) - 3 - 6 * math.sin(y * .06 + ph[4]); x = lo + (hi - lo) * u; edge = min(1, 5.5 * u, 5.5 * (1 - u), 9 * v, 14 * (1 - v)); lump = 11 + 4.5 * math.sin(x * .06 + ph[5]) * math.sin(y * .035 + ph[6]) + 2 * math.sin(y * .11 + x * .05 + ph[7]) + 1.1 * math.sin(x * .3 + y * .23) ; bare = max(0, math.sin(y * .028 + ph[2]) * math.sin(x * .05 + ph[5]) - .55) * 26
        return (x, y, 3.0 + max(-.6, (lump - bare)) * edge ** .55 - .6 * (edge < .02))
    m.sheet(snow, 26, 60, 'Snow'); return m

RAFTERS = [(-520, 150, (0, 12, 13), 0), (-318, 158, (0, -17, 15), 0), (-236, 196, (0, 12, 17), 1), (-84, 214, (0, -14, 20), 0), (-8, 238, (0, 4, 12), 1), (-120, 214, (0, 9, 15), 1)]
def plane(x, y):    # how high the pieces of roof lie at a place
    return max(z - (y - 228) * math.tan(math.radians(t[2])) for c, z, t in SLABS if abs(c - x) < 62)
def wreckage():
    m = Model('Church_Wreckage'); r = np.random.default_rng(7); sw = {'Wood': ('Pine', (.20, .135, .095))}
    part('_long', beam, '_long', 330, 16, 22, (30, 0), 11); part('_long2', beam, '_long2', 262, 16, 20, (28, 0), 21); part('_half', beam, '_half', 164, 14, 19, (24, 0), 12); part('_stubby', beam, '_stubby', 124, 14, 19, (0, 22), 13)
    for x, y, rot, k in RAFTERS: put(m, ('_long', '_long2')[k], frame((x, min(y, W - 8 - (165, 131)[k] * math.cos(math.radians(rot[2]))), plane(x, y) + 27), rot), sw)
    put(m, '_half', frame((94, 112, 57), (0, -6, -17)), sw); put(m, '_stubby', frame((106, -14, 20), (6, -10, -10)), sw)
    for i, (l, w, e) in enumerate(((138, 14, (24, 14)), (96, 13, (12, 26)), (64, 15, (20, 8)), (112, 11, (30, 5)))): part('_plank%d' % i, beam, '_plank%d' % i, l, w, 2.6, e, 80 + i, snow=i < 2)
    P = {'Wood': ('Pine', (.27, .19, .135))}
    # boards of the roof between the pews and in the aisle, clear of everybody's feet
    for x, y, yaw, k, z, t in ((18, 150, 112, 0, 13, 5), (60, 92, 23, 1, 6, -3), (58, 180, 18, 2, 17, 6), (104, 146, 100, 3, 8, 4), (38, 70, 66, 1, 9, 5), (120, 196, 40, 0, 8, -4), (-14, 40, 20, 2, 4, 0), (-96, 48, 82, 3, 5, 3), (-250, 30, 12, 0, 5, 2), (-330, -14, 74, 1, 4, 3), (-420, 36, 30, 3, 5, -2), (-540, 20, 96, 0, 5, 2), (150, 170, 150, 1, 5, 3), (166, 236, 20, 0, 6, 4), (196, 292, 75, 2, 6, 5), (-206, -40, 50, 2, 3, 2), (132, 262, 120, 3, 12, 8), (20, -44, 8, 1, 3, 1), (236, 250, 100, 1, 4, 2)): put(m, '_plank%d' % k, frame((x, y, z + 1), (t, yaw - 90, r.uniform(-4, 4))), P)
    free = lambda x, y: all(math.hypot(x - a, y - b) > c for a, b, c in ((248, -22, 78), (196, -52, 42), (256, 98, 34), (150, 90, 30), (282, -136, 34), (424, 62, 34), (-146, -14, 24)))
    for i in range(130):     # shingles and crumbs
        x = r.uniform(-600, 300); y = np.clip(r.normal(90, 90), -70, 318)
        if x > 120: y = max(y, r.uniform(60, 300))
        if not free(x, y): continue
        m.M = frame((x, y, 2.6), (r.uniform(-9, 9), r.uniform(0, 360), r.uniform(-9, 9))); w, l = r.uniform(5, 8), r.uniform(9, 20)
        if r.random() < .6: m.box((-w, -l, -.5), (w, l, .6), 'Shingle', shade((1, 1, 1), r, .25), .2, 1)
        else: m.box((-1.2, -l, -.8), (1.2, l, .8), 'Pine', (.55, .41, .27), .3, 1, along=1)
    m.M = Matrix.Identity(4); return m

BLOBS = [(-225, 82, 104, 91, 20), (-274, 166, 78, 93, 19), (-94, 84, 98, 98, 15), (-252, 124, 108, 117, 26), (80, 114, 99, 71, 33), (51, 77, 131, 80, 20), (-554, 84, 148, 120, 27), (-544, 151, 136, 98, 20), (-206, 187, 91, 117, 37), (-451, 143, 92, 116, 27), (-94, 240, 93, 75, 32), (-95, 106, 103, 74, 25), (96, 206, 143, 117, 34), (-280, 213, 133, 95, 23), (-313, 248, 71, 102, 37), (-25, 286, 112, 107, 24), (-494, 158, 144, 101, 28), (-143, 104, 126, 84, 20),
         (-150, 26, 94, 58, 7), (-106, 9, 115, 69, 9), (-62, -7, 136, 66, 6), (-18, -15, 123, 80, 5), (26, -1, 123, 70, 7), (70, 7, 122, 64, 5.5), (114, -44, 133, 81, 6), (158, 37, 134, 56, 8), (202, -10, 99, 60, 6), (246, -41, 83, 55, 5.5), (290, -32, 87, 83, 6), (-360, 20, 120, 70, 7), (-260, 10, 120, 60, 6), (-470, 30, 140, 70, 8), (160, 240, 120, 130, 22), (150, 300, 150, 80, 30)]
def drift():
    """The snow that came in, one skin: deep under the hole, thin in the aisle, and it runs out to nothing."""
    m = Model('Church_Drift'); r = np.random.default_rng(9); d = 6.0; xs, ys = np.arange(X0, 372, d), np.arange(-126, W + 1, d); X, Y = np.meshgrid(xs, ys, indexing='ij'); H = np.zeros_like(X)
    f = lambda s, c: sum(a * np.sin(X * b * c + p) * np.sin(Y * e * c + q) for a, b, e, p, q in ((1, .031, .043, s, 2 * s), (.6, .083, .071, 3 * s, s), (.45, .17, .21, s, 5 * s), (.3, .41, .37, 2, s)))
    for x, y, a, b, h in BLOBS: H = np.maximum(H, .75 * h * np.clip(1 - ((X - x) / (.66 * a)) ** 2 - ((Y - y) / (.66 * b)) ** 2, -1, 1)) + 0
    K = np.exp(-(np.arange(-3, 4) / 1.5) ** 2); K /= K.sum(); H = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3, mode='edge'), K, 'valid'), 0, H); H = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3, mode='edge'), K, 'valid'), 1, H)
    H = H * (1 + .16 * f(1.3, 1)) + .9 * f(2.1, 1) - 1.5
    for x, y in ((196, -52), (256, 98), (150, 90), (-146, -14)): H -= (np.maximum(0, H) * .75) * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / 26 ** 2)
    H -= np.maximum(0, H) * .8 * np.exp(-((X - 236) / 70) ** 2 - ((Y + 22) / 26) ** 2)      # where he lies
    steps = np.zeros_like(X)
    for k in range(34):     # feet in the aisle
        x = -420 + k * 19 + r.uniform(-4, 4); y = -8 + 14 * (k % 2 * 2 - 1) + 8 * math.sin(k * .5); a = r.uniform(-.3, .3); u, v = (X - x) * math.cos(a) + (Y - y) * math.sin(a), -(X - x) * math.sin(a) + (Y - y) * math.cos(a); steps = np.maximum(steps, np.exp(-(u / 13) ** 4 - (v / 5.5) ** 4))
    H = H - np.minimum(np.maximum(H, 0) * .8, 5) * steps; H[H < -1.2] = -1.2; idx = lambda i, j: i * len(ys) + j
    F = [[idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)] for i in range(len(xs) - 1) for j in range(len(ys) - 1) if H[i:i + 2, j:j + 2].max() > -.6]
    used = sorted({q for f_ in F for q in f_}); at = {q: k for k, q in enumerate(used)}; V = np.stack([X, Y, H], -1).reshape(-1, 3)
    m.add([tuple(V[q]) for q in used], [[at[q] for q in f_] for f_ in F], 'Snow', smooth=True, shift=(0, 0)); return m

# ---------------------------------------------------------------- the furniture
def coffin():
    m = Model('Church_Coffin'); r = np.random.default_rng(12); O = (.62, .43, .26)
    def ring(k): return [(-98, -21 * k), (28, -31 * k), (98, -23 * k), (98, 23 * k), (28, 31 * k), (-98, 21 * k)]       # his feet to the aisle; widest at the shoulders
    grow = lambda P, d: [(x + d * np.sign(x) * (abs(x) > 90), y + d * np.sign(y)) for x, y in P]
    B = ring(1); lay = [(grow(B, -2), 60), (grow(B, 1.4), 60), (grow(B, 1.4), 64), (B, 65.2), (B, 88), (grow(B, 1.6), 89), (grow(B, 1.6), 91.4), (grow(B, -.5), 91.6), (grow(B, 2.2), 91.9), (grow(B, 2.2), 94), (grow(B, -3), 95.2), (grow(B, -8), 98.4), (grow(B, -10), 98.7)]
    V = [(x, y, z) for P, z in lay for x, y in P]; F = [[k * 6 + i, k * 6 + (i + 1) % 6, k * 6 + 6 + (i + 1) % 6, k * 6 + 6 + i] for k in range(len(lay) - 1) for i in range(6)]; m.add(V, F, 'Pine', O, along=0); m.add(V[-6:], [list(range(6))], 'Pine', O, along=0); m.add(V[:6], [list(range(6))[::-1]], 'Pine', O)
    for x in (-68, 0, 66):       # drop handles
        for s in (-1, 1):
            y = s * (21 + 10 * (x + 98) / 126 if x < 28 else 31 - 8 * (x - 28) / 70); a = math.degrees(math.atan2(10 * s, 126)) if x < 28 else -math.degrees(math.atan2(8 * s, 70)); m.at((x, y, 77), (0, 0, a))
            for q in (-8, 8): m.ball((q, s * .6, 1), (2.6, 1, 3.4), 'Steel', BRASS, seg=10, rings=6); m.ball((q, s * 2, 1), .9, 'Steel', BRASS, seg=8, rings=5)
            m.tube(curve([(-8, s * 2, 1), (-7.4, s * 3, -3), (-4, s * 3.2, -4.6), (4, s * 3.2, -4.6), (7.4, s * 3, -3), (8, s * 2, 1)], 3), .75, 'Steel', BRASS, seg=7)
    m.at()
    for x, y in ((-80, -15), (-80, 15), (24, -23), (24, 23), (84, -16), (84, 16)): m.at((x, y, 96.5)); m.lathe([[2.2, .4], [2.2, 1.6], [1.8, 2.3], [1.0, 2.7], [1.0, 3.0], [1.3, 3.5], [1.0, 4.1], [.1, 4.3]], 'Steel', BRASS, seg=16)
    m.at((-22, 0, 98.7)); m.box((-11, -7, 0), (11, 7, .4), 'Steel', BRASS, .1); [m.box((-8 + i % 2, -5 + 3 * i, .4), (8 - 2 * i, -4.4 + 3 * i, .5), 'Plain', (.05, .035, .015), 0) for i in range(4)]; m.at()
    t = Model('Church_Trestle'); k = (.30, .20, .13)
    t.box((-3.6, -34, 53.5), (3.6, 34, 59.6), 'Pine', k, .9, along=1)
    for s in (-1, 1):
        for q in (-1, 1): bar(t, (q * 2.5, s * 23, 55), (q * 13, s * 28, .8), 5, 4, k)
        bar(t, (-10, s * 26.6, 17), (10, s * 26.6, 17), 2.2, 5, k)
    t.box((-1.6, -26, 15), (1.6, 26, 19.5), 'Pine', k, .5, along=1); return m
def rose(m, at, r, size, tint):
    n = 5
    for ring_, (rad, open_, h) in enumerate(((.42, .15, 1.0), (.8, .5, .85), (1.15, .95, .6))):
        for i in range(n): a = 2 * math.pi * (i + .5 * ring_) / n + r.uniform(-.2, .2); t = tuple(min(1, c * (.7 + .22 * ring_)) for c in tint); m.sheet(lambda u, v, a=a, rad=rad, open_=open_, h=h: (at[0] + size * (rad * (.35 + .65 * v ** (1 - .4 * open_)) + .18 * open_ * v ** 4) * math.cos(a + (u - .5) * 1.75), at[1] + size * (rad * (.35 + .65 * v ** (1 - .4 * open_)) + .18 * open_ * v ** 4) * math.sin(a + (u - .5) * 1.75), at[2] + 1.5 * size * (h * v * (1 - .25 * (2 * u - 1) ** 2) - .12 * open_ * v ** 5)), 5, 3, 'Wool', t)
def flowers():
    m = Model('Church_Flowers'); r = np.random.default_rng(6); red, white = (.26, .012, .022), (.80, .77, .68)
    for i in range(110):      # leaves and fern
        x, y = r.normal(0, 13), r.normal(0, 6.5); a = math.atan2(y, x) + r.uniform(-.7, .7); l = r.uniform(6, 12); w = r.uniform(1.0, 2.0); z = r.uniform(.4, 3.4); c, s = math.cos(a), math.sin(a)
        m.sheet(lambda u, v: (x + c * l * v - s * w * (u - .5) * 2 * math.sin(math.pi * min(.97, v * .95 + .03)), y + s * l * v + c * w * (u - .5) * 2 * math.sin(math.pi * min(.97, v * .95 + .03)), z + 2.2 * math.sin(math.pi * v * .9) + 1.2 * abs(u - .5) - 1.6 * v), 2, 5, 'Wool', shade((.030, .066, .026), r, .35))
    for i in range(17): a = i * 2.4; d = (i / 17) ** .6; rose(m, (15 * d * math.cos(a) * 1.25, 8.5 * d * math.sin(a), 4.6 - 2.6 * d + r.uniform(-.3, .4)), r, r.uniform(2.7, 3.5), red if i % 3 else white)
    for s in (-1, 1): m.sheet(lambda u, v, s=s: (-15 - 26 * v, s * (3 + 8 * v) + (u - .5) * 6, 1.6 + 1.3 * math.sin(v * 9 + s) * (1 - v) - .9 * v), 3, 20, 'Plain', (.05, .02, .09))
    return m
def stove():
    m = Model('Church_Stove'); I = 'Plain'
    m.box((-46, -44, 0), (46, 46, .9), 'Steel', (.25, .25, .25), .3)
    for a in (45, 135, 225, 315): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); m.tube(curve([(20 * c, 20 * s, 17), (29 * c, 29 * s, 14), (27 * c, 27 * s, 6), (33 * c, 33 * s, 1.6)], 3), curve([3.2, 3, 2, 2.6], 3), I, IRON, seg=8)
    m.lathe([[24, 14], [29, 16], [29, 19], [25, 21], [25, 30], [28, 33], [28, 35], [25.4, 37], [27.4, 48], [29.5, 60], [28.4, 72], [24.5, 82], [24.5, 84], [30, 86], [32, 88], [32, 90.5], [28, 92], [20, 93.5], [9, 95], [8.4, 97], [8.4, 99]], I, IRON, seg=36)
    m.lathe([[7.4, 95], [7.4, 160], [8, 160.2], [8, 162.6], [7.4, 163], [7.4, 262], [8, 262.2], [8, 264.6], [7.4, 265], [7.4, 520]], I, (.05, .05, .054), seg=20, cap=False); m.lathe([[16, 484], [16, 485], [8, 496]], 'Steel', (.3, .3, .3), seg=20, cap=False)
    m.at((0, 0, 0), (0, 0, 156)); z0, z1 = 45, 71       # its door looks to the wounded, the coals show through the mica
    m.sheet(lambda u, v: (30.4 * math.cos((u - .5) * .92), 30.4 * math.sin((u - .5) * .92), z0 + (z1 - z0) * v), 8, 1, 'Coals')
    q = np.random.default_rng(14)
    for i in range(26): a = q.uniform(-.46, .46); m.ball((29.6 * math.cos(a), 29.6 * math.sin(a), z0 + 1 + 11 * q.random() ** 1.6), tuple(q.uniform(1.6, 3.4, 3)), I, (.03, .012, .008), seg=6, rings=5)      # coals before the glow
    for z in (z0 - 2, z1 + 1): m.tube([(31 * math.cos(t), 31 * math.sin(t), z) for t in np.linspace(-.54, .54, 9)], 1.9, I, IRON, seg=8)
    for t in (-.54, -.18, .18, .54): m.tube([(31.3 * math.cos(t), 31.3 * math.sin(t), z0 - 3), (31.3 * math.cos(t), 31.3 * math.sin(t), z1 + 2)], 1.5 if abs(t) > .5 else .8, I, IRON, seg=8)
    m.tube([(31.3 * math.cos(t), 31.3 * math.sin(t), 58) for t in np.linspace(-.54, .54, 9)], .8, I, IRON, seg=6); m.tube(curve([(26, 15.5, 62), (33, 19, 62), (36, 20.5, 58), (35, 20, 53)], 3), .8, 'Steel', seg=8)
    m.box((26, -8, 23), (28.6, 8, 29), I, IRON, .8); m.at()
    s = Model('Church_Scuttle'); s.lathe([[12, 0], [13, 1], [16.5, 27], [17, 30], [16.4, 30.6], [15.6, 28], [12.4, 3], [.1, 2.4]], I, (.055, .055, .06), seg=24, cap=False); r = np.random.default_rng(8)
    for i in range(30): a = r.uniform(0, 6.28); d = 13 * r.uniform(0, 1) ** .5; s.ball((d * math.cos(a), d * math.sin(a), 24 + r.uniform(0, 5) + 3 * (1 - d / 13)), tuple(r.uniform(2.4, 4.4, 3)), I, (.012, .012, .013), seg=5, rings=4)
    s.tube([(16.4 * math.cos(t), 2, 30 + 15 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], .6, I, IRON, seg=6); s.tube([(-7, 0, 22), (4, -3, 40), (13, -6, 58)], .9, 'Pine', (.3, .2, .12)) 
    w = Model('Church_Logs')      # split wood beside it
    for i in range(13): y = (i % 5 - 2) * 13 + 6.5 * (i // 5); z = 6 + 10.5 * (i // 5); a = r.uniform(0, 6); q = [(y + r.uniform(5, 7) * math.cos(a + t), z + r.uniform(5, 6.4) * math.sin(a + t)) for t in (0, 1.4, 2.6, 4.1, 5.2)]; x = r.uniform(-2, 2); w.extrude(q, 0, -20 + x, 20 + x, 'Pine', (.16, .115, .08)); w.add([(20.1 + x, *p) for p in q], [list(range(5))], 'Pine', (.75, .58, .40)); w.add([(-20.1 + x, *p) for p in q], [list(range(5))], 'Pine', (.75, .58, .40))
    return m
def candle(m, x, y, z, h, lit=True):
    m.at((x, y, z)); m.lathe([[1.9, 0], [1.9, h - .6], [1.5, h], [.3, h - .7]], 'Plain', (.74, .68, .52), seg=14, cap=False); m.tube([(0, 0, h - 1), (.2, 0, h + 1.6)], .14, 'Plain', (.02, .02, .02), seg=5)
    for i in range(3): a = i * 2.2 + x; m.tube([(1.8 * math.cos(a), 1.8 * math.sin(a), h - .4), (2.0 * math.cos(a), 2.0 * math.sin(a), h - 3 - 2 * i), (1.9 * math.cos(a), 1.9 * math.sin(a), h - 4.5 - 2.5 * i)], [.3, .45, .3], 'Plain', (.74, .68, .52), seg=6)
    if lit: m.lathe([[.1, h + .8], [.62, h + 1.7], [.72, h + 2.5], [.4, h + 4.2], [.02, h + 6]], 'Flame', seg=10, cap=False)
    m.at()
def altar():
    m = Model('Church_Altar'); r = np.random.default_rng(13); a, b = 620, 651
    [m.box((a, -72 + 12 * i + .2, 34), (a + 3, -60 + 12 * i - .2, 126), 'Pine', shade(DADO, r, .1), .7, 1, along=2) for i in range(12)]
    m.box((a - 3, -76, 28), (b, 76, 36), 'Pine', DARK, 1, along=1); m.box((a - 3, -76, 124), (b, 76, 128), 'Pine', DARK, 1, along=1); m.box((a - 7, -81, 130.6), (b, 81, 135.6), 'Pine', DARK, 1.4, along=1); m.box((a - 4.4, -78, 127.8), (b, 78, 131), 'Pine', DARK, 1, along=1)
    for s in (-1, 1): m.box((a + 1, s * 72 - 2, 34), (b, s * 72 + 2, 126), 'Pine', DADO, .8, along=2)
    def cloth(u, v):     # a linen cloth over the top, down in front with soft folds
        y = -62 + 124 * u; e = 24 * min(1, v / .5); d = max(0, v - .5) / .5 * 34; f = 1.1 * math.sin(y * .23) + .7 * math.sin(y * .41 + 2); return (b - 2 - e * 1.42 - (1.2 + f * d / 34) * (v > .5) * min(1, d / 5), y, 136.3 - d - .6 * (v > .5))
    m.sheet(cloth, 80, 22, 'Plain', (.66, .64, .58)); m.sheet(lambda u, v: tuple(np.array(cloth(u, .93 + .07 * v)) + (-.35, 0, 0)), 80, 2, 'Wool', (.10, .03, .16))
    # the cross on the wall
    m.box((645, -4.2, 150), (650.6, 4.2, 262), 'Pine', OAK, .9, along=2); m.box((645, -30, 219), (650.6, 30, 227.4), 'Pine', OAK, .9, along=1)
    for y in (-60, 60): m.at((632, y, 136.4)); m.lathe([[6, 0], [6.2, .8], [3, 2], [1.4, 4], [2, 7], [1.2, 9], [1.4, 13], [4.2, 14.6], [4.4, 15.6], [2.2, 15.8]], 'Steel', BRASS, seg=18); m.at(); candle(m, 632, y, 152, 17)
    m.at((634, 0, 136.6), (0, 0, 4)); m.box((-8, -12, 0), (8, 12, 3.4), 'Plain', (.022, .018, .018), .6); m.box((-7.4, -11.4, .6), (7.7, 11.4, 2.9), 'Plain', (.62, .55, .42), .2); m.at(); return m
def stand():
    m = Model('Church_CandleStand'); m.lathe([[1.4, 6], [1.5, 60], [2.4, 62], [2.4, 64], [1.4, 66], [1.3, 118], [2.6, 121], [6.8, 122.4], [7, 123.6], [2.4, 123.6]], 'Plain', IRON, seg=14)
    for a in (90, 210, 330): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); m.tube(curve([(1 * c, 1 * s, 10), (9 * c, 9 * s, 9), (15 * c, 15 * s, 4), (19 * c, 19 * s, 1.1)], 3), 1.1, 'Plain', IRON, seg=8)
    candle(m, 0, 0, 123.6, 24, False); return m
def organ():
    """A small pump organ against the wall. It looks to +y."""
    m = Model('Church_Organ'); T = (.20, .115, .065); m.box((-62, -26, 0), (62, 14, 78), 'Pine', T, 1.2, along=0); m.box((-66, -28, 78), (66, 26, 84), 'Pine', T, 1.4, along=0); m.box((-62, -27, 84), (62, -4, 124), 'Pine', T, 1.2, along=0); m.box((-68, -29, 124), (68, 0, 129), 'Pine', T, 1.6, along=0)
    for s in (-1, 1): m.box((s * 61 - 4, 10, 0), (s * 61 + 4, 25, 80), 'Pine', T, 1.4, along=2); m.box((s * 58 - 6, 6, 84), (s * 58 + 6, 27, 92), 'Pine', T, 1.4, along=1)
    m.box((-50, 7, 84.2), (50, 25, 86.4), 'Plain', (.70, .66, .54), .2); [m.box((-50 + 2.86 * i - .08, 7, 86), (-50 + 2.86 * i + .08, 25.1, 86.6), 'Plain', (.03, .03, .03), 0) for i in range(1, 35)]
    for i in range(35):
        if i % 7 in (0, 1, 3, 4, 5): m.box((-50 + 2.86 * (i + 1) - .8, 7, 86.3), (-50 + 2.86 * (i + 1) + .8, 18, 87.8), 'Plain', (.02, .018, .018), .2, 1)
    for i in range(10): m.at((-36 + 8 * i, -3.6, 93), (-90, 0, 0)); m.lathe([[1.6, 0], [1.4, 2], [2.1, 3], [1.9, 3.8]], 'Plain', (.62, .58, .48), seg=12)
    m.at((0, -3, 98), (14, 0, 0)); m.box((-24, 0, 0), (24, 1.4, 22), 'Pine', T, .5, along=0); [m.box((x, 1.5, 1.6), (x + 17, 2, 21), 'Plain', (.60, .56, .46), .1) for x in (-17.6, .6)]; m.at()
    for x in (-15, 15): m.at((x, 16, 9), (24, 0, 0)); m.box((-9, -14, -1), (9, 14, 1), 'Plain', (.07, .03, .025), .5); m.at()
    for i in range(4): m.box((-46 + 23.5 * i, 13.6, 30), (-46 + 23.5 * i + 21, 15, 70), 'Pine', tuple(c * .8 for c in T), .6, along=2)
    s = Model('Church_Stool'); s.lathe([[1.6, 20], [1.6, 44]], 'Pine', T, seg=10); s.lathe([[16, 44], [17, 45], [17, 47.4], [15, 49], [.1, 49.4]], 'Pine', T, seg=26, cap=False)
    for a in (30, 150, 270): c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); s.tube(curve([(1 * c, 1 * q, 26), (8 * c, 8 * q, 21), (13 * c, 13 * q, 8), (18 * c, 18 * q, 1.4)], 3), 1.8, 'Pine', T, seg=8)
    return m
def digits(m, text, at, size, side):
    """Real numbers, cut from card. side: -1 on the wall of y -330 (read towards -y), 1 on the other one."""
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.font = bpy.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', check_existing=True); c.size = size / .66; c.align_x = 'CENTER'; c.resolution_u = 3; o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = o.to_mesh()
    m.add([(at[0] - v.co.x * side, at[1], at[2] + v.co.y) for v in me.vertices], [list(p.vertices) for p in me.polygons], 'Plain', (.80, .77, .68)); bpy.data.objects.remove(o)
def hymns():
    m = Model('Church_HymnBoards')
    for x, side, rows in ((384, 1, ('193', '27', '401')), (566, -1, ('193', '27', '401'))):
        y = side * (W - .2); q = y - side * 3; m.box((x - 21, y, 148), (x + 21, q, 214), 'Pine', DARK, .9, along=2); m.extrude([(x - 24, 213.5), (x + 24, 213.5), (x, 226)], 1, y, q - side * 1.4, 'Pine', DADO); digits(m, 'HYMNS', (x, q - side * .25, 203), 5, side)
        for i, t in enumerate(rows): z = 186 - 16.5 * i; m.box((x - 17, q, z - 2.4), (x + 17, q - side * 1.2, z - .8), 'Pine', DADO, .2, 1, along=0); digits(m, t, (x, q - side * .3, z), 11, side)
    return m
def rope():
    """It hangs from its own zero, 432 long: three strands, a woollen grip, a knot and a frayed end."""
    m = Model('Church_Rope'); H = (.50, .41, .27)
    for k in range(3): m.tube([(.78 * math.cos(2 * math.pi * k / 3 + z * .55), .78 * math.sin(2 * math.pi * k / 3 + z * .55), -z) for z in np.arange(0, 424, 3.0)], .82, 'Wool', H, seg=5)
    r = np.random.default_rng(3)
    for i in range(11): z = -318 - 6.4 * i; c = (.36, .022, .022) if i % 4 < 2 else (.72, .69, .62); m.lathe([[2.1, z - 6.6], [2.9, z - 5.4], [3.1, z - 3.2], [2.9, z - 1], [2.1, z]], 'Wool', c, seg=14, cap=False)
    m.ball((0, 0, -424), (2.9, 2.9, 3.4), 'Wool', H, seg=12, rings=8); [m.tube([(math.cos(a) * .9, math.sin(a) * .9, -426), (math.cos(a) * 1.7, math.sin(a) * 1.7, -431), (math.cos(a) * r.uniform(1, 2.6), math.sin(a) * r.uniform(1, 2.6), -436)], [.4, .3, .15], 'Wool', H, seg=4) for a in np.linspace(0, 6.28, 10)[:-1]]
    c = Model('Church_RopeGuide'); c.box((-13, -13, 0), (13, 13, 3), 'Pine', DARK, .8); return m
def lamps_dead():
    m = Model('Church_Lamp'); R0 = [(17 * math.cos(t), 17 * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]      # an oil lamp on a chain, out; zero is its ring
    m.tube(R0, .9, 'Plain', IRON, closed=True, seg=6); [m.tube([(17 * math.cos(t), 17 * math.sin(t), 0), (8 * math.cos(t), 8 * math.sin(t), 26), (0, 0, 44)], .5, 'Plain', IRON, seg=5) for t in (.3, 2.4, 4.5)]
    m.lathe([[2, -15], [5, -14], [8, -9], [8, -6], [4, -2], [3, 0]], 'Steel', BRASS, seg=20); m.lathe([[3, 0], [4.6, 4], [4, 10], [2.6, 18], [2.6, 21]], 'Glass', seg=14, cap=False); m.lathe([[17, 14], [17.4, 14.4], [9, 25], [3.4, 29]], 'Enamel', (.55, .57, .52), seg=28, cap=False)
    [m.tube([(3 * math.cos(t), 3 * math.sin(t), -3), (17 * math.cos(t), 17 * math.sin(t), 0)], .5, 'Plain', IRON, seg=5) for t in (1.3, 3.4, 5.5)]
    for i in range(27): z = 44 + i * 7.4; a = i % 2 * math.pi / 2; m.tube([(1.3 * math.cos(t) * math.cos(a), 1.3 * math.cos(t) * math.sin(a), z + 4.4 + 4.8 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], .36, 'Plain', IRON, closed=True, seg=4)
    s = Model('Church_Sconce'); s.box((-4, 0, -9), (4, 1.4, 9), 'Steel', BRASS, .4); s.tube(curve([(0, 1, -2), (0, 7, -5), (0, 12, -3), (0, 13, 1)], 3), .7, 'Steel', BRASS, seg=6); s.at((0, 13, 1)); s.lathe([[1.6, 0], [4, 2], [4.2, 5], [2, 7]], 'Steel', BRASS, seg=16); s.lathe([[2, 7], [3.4, 11], [2.8, 16], [2, 24]], 'Glass', seg=12, cap=False); return m
def lantern():
    """The one at the side door. Zero is its flame's foot."""
    m = Model('Church_Lantern'); m.lathe([[7, -12], [7.4, -11], [7.4, -5], [5, -4], [5, -2.6]], 'Steel', (.35, .34, .32), seg=22); m.lathe([[4.2, -3], [5.7, 1], [5.9, 5], [4.6, 11.4]], 'Glass', seg=16, cap=False); m.lathe([[4.8, 11], [6, 11.6], [6, 13], [3.6, 16], [3.6, 18.4], [4.6, 19], [2, 21]], 'Steel', (.35, .34, .32), seg=20)
    m.lathe([[.1, -1], [1.5, .4], [1.7, 2.4], [1, 5], [.05, 7.4]], 'Flame', seg=10, cap=False)
    for s in (-1, 1): m.tube(curve([(s * 6.6, 0, -8), (s * 8.6, 0, -2), (s * 8.6, 0, 9), (s * 5.4, 0, 17)], 3), .6, 'Steel', (.4, .4, .38), seg=6)
    m.tube(curve([(-6, 0, 14), (-6, 0, 22), (0, 0, 29), (6, 0, 22), (6, 0, 14)], 4), .3, 'Steel', seg=5); m.tube(curve([(0, 21, 17), (0, 14, 26), (0, 4, 30), (0, 0, 28.6), (0, -1.6, 30.4)], 3), .8, 'Plain', IRON, seg=6); m.box((-2.5, 19.5, 8), (2.5, 20.8, 24), 'Plain', IRON, .3); return m
def worn_things():
    """What the held poses of the intro need: the stole round his leg, Emil's collar, the sandwiches that fell."""
    m = Model('Church_Stole'); V = (.13, .018, .22); G_ = (.50, .37, .12)
    m.M = frame((234.44, -39, 32.92), (-39.55, -152.12, 0)); m.lathe([[9.6, -6], [10.6, -5], [11, -1.6], [10.3, 0], [11.1, 1.6], [10.8, 5], [9.7, 6]], 'Wool', V, seg=24, cap=False)
    for at, rot, l in (((202.25, -27.7, 44.5), (0, 96.9, -21.24), 30.4), ((218.05, -40.05, 44.5), (0, -172.9, -21.23), 30.4)): m.M = frame(at, rot); m.sheet(lambda u, v: ((u - .5) * (4 + 4 * abs(v - .5)), (v - .5) * l, 1.1 * math.sin(v * 8) + .8 * math.sin(u * 7)), 5, 14, 'Wool', V); m.sheet(lambda u, v: ((u - .5) * 5.6, l * (.36 + .05 * v), .3 + 1.1 * math.sin((.86 + .05 * v) * 8)), 3, 2, 'Plain', G_)
    m.M = frame((216.3, -26, 39)); m.ball((0, 0, 0), (3.6, 3.3, 2.6), 'Wool', V, seg=12, rings=8)
    m.M = frame((186.47, -64.28, 102.54), (-3.67, -134.25, 0)); m.lathe([[6.5, -1.9], [6.8, -1.5], [6.6, 1.6], [6.3, 1.9]], 'Plain', (.86, .86, .82), seg=28, cap=False)
    s = Model('Church_Sandwich'); crumb, crust = (.70, .58, .40), (.34, .17, .07)
    for z, h, t, g in ((0, 1.4, crumb, 0), (1.4, .5, (.28, .38, .12), .5), (1.9, .8, (.50, .20, .17), .2), (2.7, 1.4, crumb, 0)): s.box((-4.5 - g, -4.5 - g, z), (4.5 + g, 4.5 + g, z + h), 'Wool' if h > 1 else 'Plain', t, .3)
    s.tube([(-4.5, -4.5, .7), (4.5, -4.5, .7), (4.5, 4.5, .7)], .72, 'Wool', crust, seg=5); s.tube([(-4.5, -4.5, 3.4), (4.5, -4.5, 3.4), (4.5, 4.5, 3.4)], .72, 'Wool', crust, seg=5); return m

def build():
    shell(); window(); roof(); trusses(); side_door(); pew('Church_PewA', 1); pew('Church_PewB', 2); pew('Church_PewBroken', 3, 44); [slab(k) for k in range(7)]; wreckage(); drift(); coffin(); flowers(); stove(); altar(); stand(); organ(); hymns(); rope(); lamps_dead(); lantern(); worn_things(); tray(); case()
    for n in ('Tray', 'Case'): MODELS['Church_' + n] = MODELS.pop(n)
    for n in ('Shell', 'Roof', 'Trusses', 'DoorFrame', 'Wreckage', 'Drift', 'Altar', 'HymnBoards'): place('Church_' + n)
    for x in WIN: place('Church_Window', (x, W + 7, 0), -90); place('Church_Window', (x, -W - 7, 0), 90)
    place('Church_Door', (424, 324, 0), 0, 'side_door')
    for k, (x, z, _) in enumerate(SLABS): place('Church_Slab%d' % k, (x, 228, z), 0, 'slab%d' % k)
    for i in range(7):
        x = -560 + 100 * i; place('Church_Pew' + 'AB'[i % 2], (x, -186, 0), (0, 0, 0, 1, 0, 0, 4)[i])
        roll = (6, 9, 8, 10, 8, 10, 11)[i]        # on the other side the roof has pressed their far ends down
        place('Church_PewBroken', (x + (0, 3, -2, 4, 0, 0, 4)[i], 186, -math.sin(math.radians(roll)) * 111), 0, rot=[(0, 3, 0, -4, 0, 0, -7)[i], (0, -2, 3, 0, 0, 0, 5)[i], roll])
    place('Church_Coffin', (420, -10, 0), 0, 'coffin'); place('Church_Trestle', (360, -10, 0)); place('Church_Trestle', (480, -10, 0)); place('Church_Flowers', (470, -10, 98.4), 0, 'flowers')
    place('Church_Stove', (436, -238, 0)); place('Church_Scuttle', (492, -290, 0), 30); place('Church_Logs', (376, -296, 0), 0)
    place('Church_CandleStand', (596, -168, 28)); place('Church_CandleStand', (606, 192, 28), 50); place('Church_Organ', (588, -300, 0)); place('Church_Stool', (588, -248, 0), 20)
    place('Church_Rope', (598, 150, 600), 0, 'rope'); place('Church_RopeGuide', (598, 150, 536), rot=[0, 0, PITCH])
    place('Church_Lamp', (-210, 0, 392)); place('Church_Lamp', (230, 0, 392), 40); [place('Church_Sconce', (x, -W + .2, 206)) for x in (-305, -75, 155, 350)]; [place('Church_Sconce', (x, W - .2, 206), 180) for x in (-305, -75, 155)]
    place('Church_Lantern', (556, 309, 156), 0, 'door_lantern'); place('Church_Stole', id='stole'); place('Church_Case', (307.6, -124.6, 104), 24, 'case'); place('Church_Tray', (218.5, 83.8, 101.5), id='tray', rot=[-9, 205, 0])
    for i, (x, y, p, w) in enumerate(((198.2, 109.6, -4, 0), (209.9, 112.1, 4, 50), (227.7, 115.1, -4, 100), (222.9, 96, -5, 150), (171.5, 107.3, -3, 200), (176.6, 99.4, -3, 250))): place('Church_Sandwich', (x, y, 1.1), rot=[p, w, 4])

# ---------------------------------------------------------------- light
G = lambda at, cd, radius, color, haze=0.2, shadow=False, **k: {'at': at, 'cd': cd, 'radius': radius, 'color': color, 'haze': haze, 'shadow': shadow, **k}
FIRE, CANDLE, MOON = [1, .48, .17], [1, .62, .29], [.62, .75, 1]
GAME_LIGHTS = [G([400, -222, 62], 9, 900, FIRE, .6, True), G([398, -286, 86], 105, 1500, FIRE, .7, True, to=[270, 20, 66], cone=52),       # the stove, and what it throws on the wounded man
    G([-190, 430, 1150], 760, 2600, MOON, .6, True, to=[150, -20, 0], cone=28), G([-330, 330, 1100], 420, 2400, MOON, .5, True, to=[-60, 60, 0], cone=30),      # snow light through the hole
    G([60, 120, 470], 7, 1500, [.5, .66, 1], 0),
    G([553, 296, 160], 5, 700, CANDLE, .5, True), G([505, 236, 172], 2.6, 190, CANDLE, 0), G([586, 176, 190], 1.6, 150, CANDLE, 0),      # the lantern; June's face; the rope
    G([612, -60, 176], 1.6, 420, CANDLE, .3), G([612, 60, 176], 1.6, 420, CANDLE, .3, True),      # two candles on the altar
    G([318, 6, 196], 3.2, 330, [1, .66, .38], 0)]       # soft, for the faces round the man on the floor
STAGE, ACTED = {}, set()

# ---------------------------------------------------------------- pictures
def people():
    """Grey bars in the poses of the scene, so that size and hiding can be judged."""
    here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(here, '..', 'scenes')]; import make_rooms as mr
    mv = {}; [mv.update({k: v for k, v in mr.load(f).items() if isinstance(v, dict) and 'tracks' in v}) for f in ('moves.json', 'moves_scenes.json', 'moves_funeral.json')]
    s = mr.load('scenes.json')['scenes']['funeral']; m = Model('People'); idle = 'june_glance'
    for i, p in enumerate(s['spots'] + s.get('crowd', []) + [{'at': s['player'], 'yaw': 0}]):
        v = mv.get(p.get('move'), mv[idle]); b = mr.moves.pose(v['tracks'], min(p.get('moveAt', 0), v['length'] - .01)); q = {k: mr.world(p, list(w)[:3]) for k, w in b.items() if k != 'over' and hasattr(w, '__len__') and len(w) == 3}; c = [(.20, .22, .28), (.05, .05, .055), (.03, .03, .035), (.32, .12, .12), (.12, .10, .08), (.26, .12, .25), (.1, .14, .1), (.08, .08, .1), (.07, .07, .08), (.18, .17, .15), (.15, .2, .3)][i % 11]
        for a, d, r in (('hips', 'neck', 17), ('hpL', 'knL', 8.5), ('knL', 'ftL', 6), ('hpR', 'knR', 8.5), ('knR', 'ftR', 6), ('shL', 'elL', 5.5), ('elL', 'haL', 4.2), ('shR', 'elR', 5.5), ('elR', 'haR', 4.2), ('neck', 'head', 6)):
            if a in q and d in q: m.tube([q[a], q[d]], r, 'Wool', c, seg=12); [m.ball(q[k], r, 'Wool', c, seg=12, rings=8) for k in (a, d)]
        m.ball(q['head'], (9, 9, 11.5), 'Plain', (.45, .28, .2))
    place('People')
def outside():
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .018, .036, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0; lamp((-30, 20, 250), 9, (.45, .6, 1), 200)
def lamps():
    for l in GAME_LIGHTS: lamp(l['at'], l['cd'] * 2.4 * (.55 if l['cd'] > 200 else 1), l['color'], 30 if l['cd'] > 200 else 8, **({'to': l['to'], 'cone': 2 * l['cone']} if 'to' in l else {}))
SHOTS = {'cam0': ((-66, -18, 98), (330, 24, 72), 70, .5), 'cam1': ((40, 74, 138), (240, -50, 100), 56, .5), 'cam2': ((10, 40, 150), (360, -20, 146), 58, .5), 'cam3': ((560, -120, 172), (120, 40, 140), 62, .5),
         'hole': ((300, -230, 120), (-140, 160, 360), 80, .7), 'back': ((-600, -40, 170), (300, 0, 160), 74, .7), 'june': ((630, 78, 157), (492, 248, 153), 48, .3), 'west': ((330, -60, 150), (-600, 60, 230), 74, .7),
         'near_coffin': ((420, -90, 128), (462, -10, 96), 50, .4), 'near_wreck': ((70, 0, 70), (100, 60, 44), 60, .5), 'near_stove': ((372, -190, 90), (436, -240, 62), 56, 0), 'near_pew': ((-20, -110, 100), (20, -160, 74), 60, .6), 'near_altar': ((565, -20, 165), (640, -50, 145), 56, .3), 'near_slab': ((-10, 30, 120), (-60, 130, 86), 64, .5)}
if __name__ == '__main__' and sys.argv[1:2] == ['look']:
    bpy.ops.wm.read_factory_settings(use_empty=True); build(); people(); outside(); T_ = assemble()
    for o in list(bpy.data.objects):
        p = next((q for q in PLACED if q.get('rot') and MODELS[q['model']] and o.data.name.startswith('SM_' + q['model']) and abs(o.location.x * 100 - q['at'][0]) < .02 and abs(o.location.y * 100 + q['at'][1]) < .02), None)
        if p: o.matrix_world = Matrix.Translation(o.location) @ (Matrix.Diagonal((1, -1, 1, 1)) @ frame((0, 0, 0), p['rot']) @ Matrix.Diagonal((1, -1, 1, 1)))
    count = {}
    for q in PLACED: count[q['model']] = count.get(q['model'], 0) + 1
    lamps(); print('models', sum(T_.values()), 'on screen', sum(T_[k] * n for k, n in count.items()), sorted(T_.items(), key=lambda q: -q[1])[:14]); os.makedirs(WORK + 'out', exist_ok=True); full = 'full' in sys.argv
    for n in sys.argv[2].split(','): e, l, f, x = SHOTS[n]; shot(WORK + 'out/church_%s.jpg' % n, e, l, f, (1600, 900) if full else (960, 540), 40 if full else 26, x)
