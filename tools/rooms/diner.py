"""The Lamplight Diner. x 0 (front door end) to 1100 (passage to the toilets), y 0 (windows) to 620 (kitchen wall), z up; centimetres.
python diner.py look <picture,...>   pictures into <work>/out
python diner.py export               models, surfaces and layout into <work>/export/diner"""
import sys, math, random
from kit import *
from signs import SPOT
import numpy as np
L, W, T = 1100, 620, 14
RED, CREAM, GREEN, DARK, WHITE = (0.20, 0.016, 0.013), (1, 0.96, 0.86), (0.13, 0.24, 0.20), (0.022, 0.021, 0.022), (0.86, 0.84, 0.78)
TABLES = [300, 470, 640, 810, 980]; STOOLS = [330 + 62 * i for i in range(8)]
WIN = [(x - 69, x + 69) for x in TABLES]; SILL, HEAD = 84, 204
HOOKS = [-95 + 38 * i for i in range(6)]
GLOW.update({'Bulb': ((1.0, 0.62, 0.30), 60.0), 'Opal': ((1.0, 0.70, 0.42), 2.6), 'NeonRed': ((1.0, 0.07, 0.03), 14.0), 'NeonAmber': ((1.0, 0.42, 0.10), 10.0), 'Tube': ((0.72, 0.92, 0.80), 6.0), 'JukeGlow': ((1.0, 0.33, 0.07), 3.0)})
arch = lambda y, up=0.0: 226 + up + 64 * math.sqrt(max(0, 1 - abs((y - W / 2) / (W / 2 + up * 0.7)) ** 2.4))

def wall(m, axis, a, b, lo, hi, top, holes, mat, tint=(1, 1, 1), bottom=0, bands=None, **k):
    """A wall between a and b (its thickness) that runs from lo to hi, with holes [u0, u1, z0, z1]. bands: [(z0, z1, mat, tint)] instead of one surface."""
    cuts = sorted({lo, hi, *[h[0] for h in holes], *[h[1] for h in holes], *([lo + i * (hi - lo) / 24 for i in range(25)] if callable(top) else [])})
    for u0, u1 in zip(cuts, cuts[1:]):
        t = top((u0 + u1) / 2) if callable(top) else top; mid = (u0 + u1) / 2; zs = [(bottom, t)]
        for h in holes:
            if h[0] < mid < h[1]: zs = [q for z0, z1 in zs for q in ((z0, min(z1, h[2])), (max(z0, h[3]), z1)) if q[1] - q[0] > 0.01]
        for z0, z1 in zs:
            for b0, b1, ma, ti in bands or [(bottom, 999, mat, tint)]:
                q0, q1 = max(z0, b0), min(z1, b1)
                if q1 - q0 > 0.01: m.box((a, u0, q0) if axis == 0 else (u0, a, q0), (b, u1, q1) if axis == 0 else (u1, b, q1), ma, ti, bevel=0, shift=(0, 0), **k)

def shell():
    m = Model('Diner_Shell')
    m.sheet(lambda u, v: (u * L, v * W, 0), 22, 12, 'Floor', size=(L, W), smooth=False)
    m.sheet(lambda u, v: (L + u * 330, 236 + v * 118, 0), 6, 3, 'Floor', size=(330, 118), smooth=False)
    # the ceiling: painted metal sheets between steel ribs
    ys = [W / 2 - W / 2 * math.cos(math.pi * i / 28) for i in range(29)]
    for i in range(11): m.sheet(lambda u, v, i=i: ((i + u) * 100, ys[int(round(v * 28))], arch(ys[int(round(v * 28))])), 1, 28, 'Enamel', CREAM, size=(100, 700))
    for i in range(1, 11): m.tube([(i * 100, y, arch(y) - 0.4) for y in ys[1:-1]], 1.5, 'Chrome', seg=6)
    # window wall
    holes = [(a, b, SILL, HEAD) for a, b in WIN] + [(90, 185, 0, 212)]
    wall(m, 1, -T, 0, 0, L, 232, holes, 'Enamel', bands=[(0, SILL, 'Enamel', RED), (SILL, 999, 'Enamel', CREAM)])
    for a, b in ((0, 88), (187, L)):    # ribbed steel below the windows
        n = int((b - a) / 5); pr = [(a + (b - a) * i / (n * 4), 0.6 + 1.0 * abs(math.sin(math.pi * i / 4))) for i in range(n * 4 + 1)]; m.extrude(pr, 2, 12, SILL - 7, 'Steel', smooth=False, closed=False, along=2)
    m.box((0, 0, 0), (88, 2.4, 12), 'Plain', DARK, 0.4); m.box((187, 0, 0), (L, 2.4, 12), 'Plain', DARK, 0.4)
    m.box((187, -2, SILL - 6), (L, 13, SILL - 1), 'Wood', bevel=1.2, along=0)          # sill board
    for a, b in WIN:        # steel frames, one tall pane and two that slide above it
        for x0, x1, z0, z1 in ((a, a + 4, SILL, HEAD), (b - 4, b, SILL, HEAD), (a, b, SILL - 1, SILL + 3), (a, b, HEAD - 4, HEAD), (a, b, 166, 169), ((a + b) / 2 - 1.5, (a + b) / 2 + 1.5, 166, HEAD)): m.box((x0, -9, z0), (x1, -3, z1), 'Steel', bevel=0.5, along=0 if x1 - x0 > 10 else 2)
        for x0, x1, z0, z1 in ((a - 4, a + 1, SILL - 2, HEAD + 5), (b - 1, b + 4, SILL - 2, HEAD + 5), (a - 4, b + 4, HEAD, HEAD + 5)): m.box((x0, -1, z0), (x1, 1.8, z1), 'Wood', bevel=0.5, along=0 if x1 - x0 > 10 else 2)
        m.tube([(a - 2, 5, 150), (b + 2, 5, 150)], 0.8, 'Chrome')
    m.box((0, 0, 214), (L, 3, 219), 'Steel', bevel=0.8, along=0); m.box((0, W - 3, 214), (L, W, 219), 'Steel', bevel=0.8, along=0)
    # kitchen wall: tiles, pressed steel behind the counter, a hatch and a swing door
    holes = [(480, 700, 112, 178), (940, 1030, 0, 207)]
    wall(m, 1, W, W + T, 0, L, 232, holes, 'Tile', bands=[(0, 118, 'Tile', (0.80, 0.86, 0.80)), (118, 999, 'Enamel', CREAM)])
    for x0, x1, z0, z1 in ((290, 480, 92, 178), (700, 890, 92, 178), (290, 890, 178, 214)): m.box((x0, W - 1.6, z0), (x1, W + 0.5, z1), 'Quilt', bevel=0, shift=(0, 0))
    m.box((480, W - 1.6, 92), (700, W + 0.5, 110), 'Quilt', bevel=0, shift=(0, 0))
    for x0, x1, z0, z1 in ((474, 481, 106, 184), (699, 706, 106, 184), (474, 706, 177, 184)): m.box((x0, W - 3.5, z0), (x1, W + T + 2, z1), 'Steel', bevel=0.8)
    m.box((470, W - 24, 106), (710, W + T + 14, 111), 'Steel', bevel=1.2, along=0)
    for x0, x1, z0, z1 in ((933, 940, 0, 214), (1030, 1037, 0, 214), (933, 1037, 207, 214)): m.box((x0, W - 2.5, z0), (x1, W + T + 2, z1), 'Wood', bevel=0.8, along=0 if x1 - x0 > 10 else 2)
    m.box((0, W - 2.6, 114), (933, W, 119), 'Wood', bevel=0.8, along=0) if False else [m.box((a, W - 2.6, 115), (b, W, 119.5), 'Wood', bevel=0.8, along=0) for a, b in ((0, 290), (890, 933), (1037, L))]
    # the two ends, wood to shoulder height
    band = [(0, 118, 'Wood', (0.9, 0.9, 0.9)), (118, 999, 'Enamel', CREAM)]
    wall(m, 0, -T, 0, 0, W, lambda y: arch(y) + 6, [], 'Wood', bands=band, along=2); wall(m, 0, L, L + T, 0, W, lambda y: arch(y) + 6, [(250, 340, 0, 207)], 'Wood', bands=band, along=2)
    for x, s in ((0, 1), (L, -1)):
        for y in range(20, W, 40):
            if x == L and 243 < y < 347: continue
            m.box((x, y - 0.7, 14), (x + s * 0.9, y + 0.7, 114), 'Wood', (0.6, 0.6, 0.6), 0.3, along=2)
        for a, b in (((0, W),) if x == 0 else ((0, 243), (347, W))): m.box((x, a, 114), (x + s * 3, b, 119.5), 'Wood', bevel=1, along=1); m.box((x, a, 0), (x + s * 2, b, 13), 'Plain', DARK, 0.4)
    for y0, y1, z0, z1 in ((243, 250.6, 0, 214), (339.4, 347, 0, 214), (243, 347, 206.4, 214)): m.box((L - 2.5, y0, z0), (L + T + 2, y1, z1), 'Wood', bevel=0.8, along=1 if y1 - y0 > 10 else 2)
    # passage
    m.box((L + T, 236, 0), (L + 340, 250, 240), 'Enamel', (0.62, 0.62, 0.56), 0); m.box((L + T, 340, 0), (L + 340, 354, 240), 'Enamel', (0.62, 0.62, 0.56), 0); m.box((L + T, 236, 236), (L + 340, 354, 246), 'Enamel', (0.5, 0.5, 0.45), 0); m.box((L + 330, 236, 0), (L + 340, 354, 240), 'Enamel', (0.62, 0.62, 0.56), 0)
    m.box((L + 326, 258, 0), (L + 331, 332, 203), 'Wood', bevel=0.8, along=2); m.ball((L + 322, 322, 98), 3, 'Chrome'); m.box((L + 324.5, 283, 150), (L + 327, 307, 162), 'Plain', (0.75, 0.70, 0.55), 0.3)
    for a in (120, 230): m.box((L + a, 250, 0), (L + a + 72, 252.5, 203), 'Wood', bevel=0.6, along=2)
    m.card([(L - 1, 233, 184), (L - 1, 357, 184), (L - 1, 357, 184), (L - 1, 233, 184)], 'Sign', SPOT['toilets']) if False else None
    return m

def facade():
    """What is seen from the snow: steel, two red bands, the rounded roof with snow on it, the name on top."""
    m = Model('Diner_Facade'); o = -T
    holes = [(a, b, SILL, HEAD) for a, b in WIN] + [(90, 185, 0, 212)]
    def flute(x0, x1, z0, z1):
        n = max(2, int((z1 - z0) / 6)); pr = [(o - 0.6 - 1.8 * abs(math.sin(math.pi * i / 4)), z0 + (z1 - z0) * i / (n * 4)) for i in range(n * 4 + 1)]; m.extrude(pr, 0, x0, x1, 'Steel', closed=False, smooth=False)
    for a, b in ((-T, 84), (191, L + T)): flute(a, b, -40, 46); m.box((a, o - 2, 46), (b, o, 78), 'Enamel', RED, 0.5); m.box((a, o - 4, 44), (b, o, 47), 'Chrome', bevel=0.8); m.box((a, o - 5, 77), (b, o, 82), 'Chrome', bevel=1)
    edge = [-T, 84, 191] + [q for w in WIN for q in w] + [L + T]
    for a, b in ((-T, 84), (191, WIN[0][0]), *[(WIN[i][1], WIN[i + 1][0]) for i in range(4)], (WIN[4][1], L + T)): flute(a, b, 82, 214)
    for a, b in WIN: m.box((a - 3, o - 6, SILL - 4), (b + 3, o + 2, SILL), 'Chrome', bevel=1); m.box((a - 3, o - 3, HEAD), (b + 3, o + 1, HEAD + 4), 'Chrome', bevel=0.8); flute(a, b, HEAD + 4, 214)
    m.box((84, o - 3, 212), (191, o + 1, 216), 'Chrome', bevel=0.8); m.box((84, o - 3, -4), (90, o + 1, 214), 'Chrome', bevel=0.8); m.box((185, o - 3, -4), (191, o + 1, 214), 'Chrome', bevel=0.8)
    m.box((-T - 3, o - 4, 214), (L + T + 3, o, 240), 'Enamel', RED, 1); m.box((-T - 5, o - 7, 239), (L + T + 5, o, 243), 'Chrome', bevel=1.2)
    ys = [o - 6 + (W + 2 * T + 12) * (0.5 - 0.5 * math.cos(math.pi * i / 20)) for i in range(21)]
    m.sheet(lambda u, v: (-T - 5 + u * (L + 2 * T + 10), ys[int(round(v * 20))], arch(ys[int(round(v * 20))], 16)), 8, 20, 'Enamel', (0.5, 0.5, 0.48), size=(L, 700))
    rng = np.random.default_rng(3); bump = rng.uniform(-1, 1, (60, 12))
    def drift(u, v):        # the snow on the roof hangs over the front a little
        x = -T - 12 + u * (L + 2 * T + 24); y = o - 12 + v * (W + 2 * T + 20); i = min(59, int(u * 59)); lump = 4 * math.sin(x * 0.021) + 3 * math.sin(x * 0.053 + 2) + 1.2 * bump[i, min(11, int(v * 11))]
        e = min(1, 9 * v, 9 * (1 - v)); return (x, y - (3 + 2 * math.sin(x * 0.07)) * (v < 0.03), arch(min(W, max(0, y)), 17) + (24 + lump) * e ** 0.5 - (7 + 3 * math.sin(x * 0.043) + 2 * math.sin(x * 0.11)) * (v < 0.03))
    m.sheet(drift, 120, 24, 'Snow', size=(L, 700))
    for x in (-T, L + T): m.add([(x, -T, -40), (x, W + T, -40), *[(x, y, arch(y, 16)) for y in ys[::-1]]], [list(range(len(ys) + 2))], 'Enamel', (0.42, 0.42, 0.40))
    # the way in: a slab, two rails, and the snow that has blown against the wall
    m.box((66, o - 120, -6), (209, o, -1.2), 'Plain', (0.20, 0.20, 0.19), 1.5)
    for x in (74, 201): m.tube([(x, o - 104, -10), (x, o - 104, 78), (x, o - 96, 86), (x, o - 10, 86), (x, o, 86)], 2, 'Chrome')
    def bank(u, v, a=0, b=0):
        x = a + (b - a) * u; e = min(1, 9 * u, 9 * (1 - u)) ** 0.5; h = (20 + 9 * math.sin(x * 0.013) + 5 * math.sin(x * 0.041 + 1)) * e; return (x, o - 3 - 95 * v * (0.8 + 0.2 * math.sin(x * 0.02)), -6 + h * (1 - v) ** 1.7 + 1.2 * math.sin(x * 0.11 + v * 9) * (1 - v) - 26 * v ** 3)
    for a_, b_ in ((-T - 40, 70), (205, L + T + 60)): m.sheet(lambda u, v, a=a_, b=b_: bank(u, v, a, b), int((b_ - a_) / 12), 10, 'Snow', size=(b_ - a_, 110))
    # a frame on the roof for the name
    for x in range(250, 960, 100): m.tube([(x, -4, 236), (x, -4, 336)], 2, 'Plain', (0.03, 0.03, 0.03)); m.tube([(x, 60, 304), (x, -4, 326)], 1.5, 'Plain', (0.03, 0.03, 0.03))
    for z in (268, 328): m.tube([(235, -4, z), (965, -4, z)], 1.6, 'Plain', (0.03, 0.03, 0.03))
    return m

def letters(name, text, size, deep, mat, tint, tube=None, font='liberation/LiberationSans-Bold.ttf', r=0.9, gap=1.06):
    """Real letters: a face with an edge, and glowing tube along its outline. They read from the side where y is smaller."""
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.font = bpy.data.fonts.load('/usr/share/fonts/truetype/' + font); c.size = 1; c.align_x = 'CENTER'; c.resolution_u = 4; c.space_character = gap
    o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = o.to_mesh(); m = Model(name); k = size / 0.72
    # seen from the street the reader looks towards +y, and x runs from right to left... in the game's left-handed room x runs to the reader's right when he looks towards +y turned round, so it is mirrored here
    V = [(-v.co.x * k * MIRROR, 0, v.co.y * k) for v in me.vertices]; F = [list(p.vertices) for p in me.polygons]
    if mat: m.add(V, F, mat, tint)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); e = [x for x in bm.edges if len(x.link_faces) == 1]; nxt = {}
    for x in e: a, b = x.verts; nxt.setdefault(a, []).append(b); nxt.setdefault(b, []).append(a)
    seen = set()
    for v in list(nxt):
        if v in seen: continue
        ring = [v]; seen.add(v)
        while True:
            n = next((q for q in nxt[ring[-1]] if q not in seen), None)
            if n is None: break
            ring.append(n); seen.add(n)
        pts = [(-q.co.x * k * MIRROR, 0, q.co.y * k) for q in ring]
        if len(pts) < 3: continue
        if mat: n = len(pts); m.add(pts + [(p[0], deep, p[2]) for p in pts], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'Chrome')
        if tube: m.tube([(p[0], -1.6, p[2]) for p in pts], r, tube, closed=True, seg=6)
    bm.free(); bpy.data.objects.remove(o); return m
MIRROR = 1

def door():
    """Zero is the hinge; it opens to the outside. 93 wide."""
    m = Model('Diner_Door')
    for x0, x1, z0, z1 in ((0, 9, 1, 208), (84, 93, 1, 208), (0, 93, 1, 24), (0, 93, 199, 208), (0, 93, 92, 100)): m.box((x0, -2.5, z0), (x1, 2.5, z1), 'Steel', bevel=0.7, along=0 if x1 - x0 > 10 else 2)
    m.box((9, -0.3, 24), (84, 0.3, 92), 'Glass', bevel=0); m.box((9, -0.3, 100), (84, 0.3, 199), 'Glass', bevel=0)
    for y in (-5.5, 5.5): m.tube([(12, y * 0.4, 97), (12, y, 97), (80, y, 97), (80, y * 0.4, 97)], 1.3, 'Chrome')
    a = 'open'; m.box((24, 1.5, 128), (70, 2.6, 150), 'Plain', DARK, 0.2)
    m.card([(70, 1.2, 128), (24, 1.2, 128), (24, 1.2, 150), (70, 1.2, 150)], 'Sign', SPOT['open'])
    m.card([(24, 2.8, 128), (70, 2.8, 128), (70, 2.8, 150), (24, 2.8, 150)], 'Sign', SPOT['please'])
    return m

def bench():
    """One seat of a booth. Zero is the middle of its table on the floor; it stands on the side of larger x and faces the table."""
    m = Model('Diner_Bench'); y0, y1 = -56, 56
    m.box((42, y0 + 4, 0), (76, y1 - 4, 32), 'Wood', bevel=0.8, along=1); m.box((40, y0 + 3, 0), (78, y1 - 3, 8), 'Plain', DARK, 0.5)
    def seat(u, v):     # rolled front edge, five soft cushions side by side, a dip where people sit
        s = v * 2.0; y = y0 + (y1 - y0) * u; q = abs(math.sin(math.pi * u * 5)) ** 0.45; end = min(1, 14 * u, 14 * (1 - u)) ** 0.5; sag = 1.6 * math.exp(-((u - 0.3) / 0.13) ** 2) + 1.3 * math.exp(-((u - 0.72) / 0.13) ** 2)
        P = [(37, 32), (33.5, 35), (32, 39.5), (33.5, 44), (38, 46.8), (46, 47), (56, 46), (66, 45.5), (72, 45)]; t = v * 8; i = min(7, int(t)); f = t - i; x = P[i][0] + (P[i + 1][0] - P[i][0]) * f; z = P[i][1] + (P[i + 1][1] - P[i][1]) * f
        k = -1.8 * (1 - q) - 2.0 * (1 - end); return (x - k * (1 if t < 4 else 0.0), y, z + k * (1 if t > 3 else 0.3) - sag * (t > 4))
    m.sheet(seat, 60, 24, 'Vinyl', size=(112, 62))
    for y in (y0, y1): m.add([(37, y, 32), (33.5, y, 35), (32.6, y, 39.5), (34, y, 43), (38, y, 45), (46, y, 45), (72, y, 44), (72, y, 32)], [list(range(8))], 'Vinyl')
    def back(u, v):     # upright channels, a roll on top
        y = y0 + (y1 - y0) * u; q = abs(math.sin(math.pi * u * 9)) ** 0.5; end = min(1, 16 * u, 16 * (1 - u)) ** 0.5
        P = [(71, 42), (71.5, 60), (74, 80), (75.5, 92), (75, 98), (75.5, 103), (78.5, 106.8), (82.5, 107.6), (85, 106)]; t = v * 8; i = min(7, int(t)); f = t - i; x = P[i][0] + (P[i + 1][0] - P[i][0]) * f; z = P[i][1] + (P[i + 1][1] - P[i][1]) * f; k = (1 - q) * 2.4 * (t < 3.6) + 1.6 * (1 - end)
        return (x + k, y, z - (1 - end) * 1.5 * (t > 4))
    m.sheet(back, 108, 32, 'Vinyl', size=(112, 72))
    prof = [(71, 32), (85, 32), (85, 106.5), (80, 107), (75, 103), (75.5, 92), (74, 80), (71.5, 60)]
    for y in (y0, y1):
        m.add([(x, y, z) for x, z in prof], [list(range(8))], 'Wood', along=1); s = 1 if y > 0 else -1
        m.tube([(71, y, 32), (72, y, 60), (74.5, y, 80), (76, y, 92), (75.3, y, 100), (77.5, y, 105.8), (82, y, 108), (85, y, 107)], 0.9, 'Chrome'); m.tube([(36, y, 32), (32.6, y, 36), (32.4, y, 41), (35, y, 45), (40, y, 47)], 0.9, 'Chrome')
    m.box((40, y0, 30), (85, y1, 33), 'Chrome', bevel=0.8, along=1)
    return m

def rim(m, x0, x1, y0, y1, z, h=4.2, r=6, n=6):
    """A table top with round corners and a ribbed metal edge."""
    P = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)): P += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cy + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    m.extrude(P, 2, z - h + 0.3, z, 'Formica'); c = ((x0 + x1) / 2, (y0 + y1) / 2)
    out = lambda p, d: (p[0] + d * (p[0] - c[0]) / max(1, abs(p[0] - c[0])) * (abs(abs(p[0] - c[0]) - (x1 - x0) / 2) < r), p[1] + d * (p[1] - c[1]) / max(1, abs(p[1] - c[1])) * (abs(abs(p[1] - c[1]) - (y1 - y0) / 2) < r))
    for k, d in ((0.15, 0.7), (0.38, 0.9), (0.61, 0.9), (0.86, 0.7)): m.tube([(*out(p, 0.0), z - h * k) for p in P], d, 'Chrome', closed=True, seg=6)

def table():
    m = Model('Diner_Table'); rim(m, -33, 33, -56, 52, 75)
    m.lathe([[24, 0], [24, 1.2], [20, 2.6], [6, 5], [4, 8], [4, 66], [7, 69], [16, 70.8]], 'Chrome', seg=28); return m

def stool():
    m = Model('Diner_Stool')
    m.lathe([[20, 0], [20, 1.5], [17, 3.5], [7, 6], [4.4, 10], [4.4, 60], [6, 63], [14, 65]], 'Chrome', seg=28); a = [(18 * math.cos(t), 18 * math.sin(t), 26) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    m.tube(a, 1.1, 'Chrome', closed=True); [m.tube([(4 * math.cos(t), 4 * math.sin(t), 26), (18 * math.cos(t), 18 * math.sin(t), 26)], 0.8, 'Chrome') for t in (0.4, 2.5, 4.6)]
    m.lathe([[17.6, 65], [18.6, 65.4], [19, 67], [18.6, 67.6], [19, 68.2], [19, 69.6], [18.4, 70.2]], 'Chrome', seg=36)
    m.lathe([[18.2, 69.8], [19.2, 71], [19.4, 73], [18.6, 75], [16, 76.3], [10, 76.6], [4, 76.2], [0.6, 75.4]], 'Vinyl', seg=36, tile=2); m.lathe([[1.6, 75.2], [1.4, 76], [0.2, 76.3]], 'Vinyl', (0.7, 0.7, 0.7), seg=10); return m

def counter():
    m = Model('Diner_Counter'); x0, x1 = 290, 880
    m.box((x0 + 4, 388, 12), (x1 - 4, 424, 86), 'Enamel', RED, 0.5); m.box((x0 + 8, 394, 0), (x1 - 8, 418, 12), 'Plain', DARK, 0.3)
    n = 118; pr = [(x0 + 4 + (x1 - x0 - 8) * i / (n * 4), 387.6 - 1.1 * abs(math.sin(math.pi * i / 4))) for i in range(n * 4 + 1)]; m.extrude(pr, 2, 28, 72, 'Steel', closed=False)
    for z in (27, 72): m.box((x0 + 2, 385, z), (x1 - 2, 389, z + 3), 'Chrome', bevel=1, along=0)
    for x in (x0 + 3, x1 - 3): m.box((x - 1.5, 386, 12), (x + 1.5, 426, 87), 'Steel', bevel=0.5)
    rim(m, x0, x1, 375, 435, 92, 5, 10, 8); m.tube([(x0 + 10, 372, 20), (x1 - 10, 372, 20)], 2.2, 'Chrome', seg=12)
    for x in range(x0 + 20, x1, 92): m.tube([(x, 372, 20), (x, 388, 16)], 1.2, 'Chrome')
    m.box((x0 + 6, 424, 40), (x1 - 6, 433, 42), 'Steel', bevel=0.4); m.box((x0 + 6, 424, 66), (x1 - 6, 433, 68), 'Steel', bevel=0.4)
    return m

def backbar():
    m = Model('Diner_BackBar'); x0, x1 = 294, 886
    m.box((x0, 556, 10), (x1, 618, 84), 'Steel', bevel=0.8); m.box((x0 + 4, 562, 0), (x1 - 4, 616, 10), 'Plain', DARK, 0.2); m.box((x0 - 3, 550, 84), (x1 + 3, 619, 89), 'Steel', bevel=1.4, along=0)
    for i in range(8):
        a = x0 + 4 + i * 73; m.box((a, 553.6, 14), (a + 69, 557, 80), 'Steel', (0.92, 0.92, 0.92), 1.2, along=0 if i % 3 else 2); m.tube([(a + 8, 553.6, 71), (a + 8, 550, 71), (a + 61, 550, 71), (a + 61, 553.6, 71)], 0.7, 'Chrome')
    # shelf with glasses, either side of the hatch
    for a, b in ((300, 470), (712, 884)):
        m.box((a, 596, 140), (b, 618, 142), 'Steel', bevel=0.5, along=0); [m.box((x, 598, 128), (x + 2, 618, 140), 'Steel', bevel=0.3) for x in (a + 12, b - 14)]
        random.seed(a)
        for i in range(int((b - a - 14) / 8.4)):
            for q in (0, 1):
                x, y = a + 10 + i * 8.4, 602 + q * 8.4
                m.at((x, y, 142))
                if i % 9 < 5: m.lathe([[2.6, 0], [2.7, 0.8], [3.5, 11.5], [3.3, 11.5], [2.5, 1.2], [0.1, 1.0]], 'Glass', seg=12, cap=False)
                else: cup(m, WHITE)
                m.at()
    return m
def cup(m, tint=WHITE): m.lathe([[2.6, 0], [3.0, 0.4], [3.9, 3], [4.2, 9], [4.05, 9.3], [3.8, 9], [3.5, 3], [0.1, 1.2]], 'Plain', tint, seg=28, cap=False); m.tube(curve([(3.8, 0, 7.4), (5.9, 0, 7.7), (7.0, 0, 6.0), (6.2, 0, 3.8), (3.6, 0, 2.6)], 4), 0.55, 'Plain', tint, seg=8)

def things():
    """Everything small enough to be picked up."""
    m = Model('Diner_Mug'); cup(m); m.add([(3.8 * math.cos(math.pi * i / 14), 3.8 * math.sin(math.pi * i / 14), 7.4) for i in range(28)], [list(range(28))], 'Plain', (0.035, 0.014, 0.006))
    m = Model('Diner_Plate'); m.lathe([[5, 0], [6, 0.3], [9.4, 1.5], [10.6, 2.1], [10.6, 2.4], [9.2, 2.0], [6.2, 0.9], [0.1, 0.8]], 'Plain', WHITE, seg=36, cap=False); m.lathe([[9.9, 2.23], [10.3, 2.37]], 'Plain', (0.28, 0.02, 0.016), seg=36, cap=False)
    m = Model('Diner_Pie'); pie(m)
    m = Model('Diner_Fork'); m.strip(curve([(-9.4, 0, 0.5, 0.75, 0.16), (-7, 0, 0.75, 0.7, 0.16), (-3, 0, 0.9, 0.42, 0.17), (1.6, 0, 0.55, 0.3, 0.19), (3.4, 0, 0.3, 0.75, 0.16), (4.6, 0, 0.25, 1.12, 0.13), (5.7, 0, 0.35, 1.16, 0.11)], 3), 'Chrome')
    for y in (-0.93, -0.31, 0.31, 0.93): m.strip([(5.3, y, 0.33, 0.21, 0.1), (7, y, 0.42, 0.2, 0.09), (8.6, y, 0.7, 0.17, 0.08), (9.6, y, 0.98, 0.07, 0.05)], 'Chrome', seg=6)
    m = Model('Diner_Napkins'); m.box((-6, -4.5, 0), (6, 4.5, 14), 'Chrome', bevel=1.2, seg=3); [m.box((-4.2, s * 4.4, 2.5), (4.2, s * 4.75, 11.5), 'Plain', (0.9, 0.9, 0.87), 0.1) for s in (-1, 1)]
    m = Model('Diner_Sugar'); m.lathe([[3.6, 0], [3.8, 0.6], [3.8, 10], [3.2, 12]], 'Glass', seg=16, cap=False); m.lathe([[3.4, 0.6], [3.4, 8.2], [0.1, 8.8]], 'Plain', (0.9, 0.88, 0.84), seg=16, cap=False); m.lathe([[3.4, 11.8], [3.4, 13], [2, 14.4], [0.8, 14.8], [0.7, 17], [0.4, 17]], 'Chrome', seg=16)
    for n, t in (('Salt', (0.9, 0.9, 0.88)), ('Pepper', (0.05, 0.045, 0.04))): m = Model('Diner_' + n); m.lathe([[2, 0], [2.1, 0.4], [1.7, 6]], 'Glass', seg=12, cap=False); m.lathe([[1.7, 0.4], [1.5, 4.4], [0.1, 4.6]], 'Plain', t, seg=12, cap=False); m.lathe([[1.9, 5.8], [1.9, 7], [1.2, 8], [0.1, 8.2]], 'Chrome', seg=12)
    m = Model('Diner_Ketchup'); red = (0.24, 0.014, 0.008); m.lathe([[2.9, 0], [3.1, 0.5], [3.1, 8], [2.7, 11], [1.5, 15], [1.4, 17.4]], 'Plain', red, seg=16); m.lathe([[1.7, 17.2], [1.7, 19.6], [1.4, 20]], 'Plain', WHITE, seg=14)
    u0, v0, u1, v1 = SPOT['pack']; n = 7; m.add([(-3.16 * math.sin((i / n - 0.5) * 2.2), -3.16 * math.cos((i / n - 0.5) * 2.2), z) for i in range(n + 1) for z in (1.6, 7.6)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], 'Sign', uv=[[(u0 + (u1 - u0) * i / n, v0), (u0 + (u1 - u0) * (i + 1) / n, v0), (u0 + (u1 - u0) * (i + 1) / n, v1), (u0 + (u1 - u0) * i / n, v1)] for i in range(n)])
    m = Model('Diner_Menu'); m.box((-0.25, -10, 0), (0.25, 10, 28), 'Plain', (0.12, 0.012, 0.01), 0.1); [m.card([(s * 0.3, s * 10, 0.2), (s * 0.3, -s * 10, 0.2), (s * 0.3, -s * 10, 27.8), (s * 0.3, s * 10, 27.8)], 'Sign', SPOT['cover']) for s in (1, -1)]
    m = Model('Diner_Coffee'); pot(m)
    m = Model('Diner_Bell'); m.lathe([[4, 0], [4.2, 0.5], [4, 1.2], [3.9, 1.6]], 'Plain', DARK, seg=20); m.lathe([[3.8, 1.8], [3.7, 3], [2.8, 4.6], [1, 5.3], [0.5, 5.4], [0.5, 6.2], [0.9, 6.4], [0.8, 6.9], [0.1, 7]], 'Chrome', seg=24, cap=False)
    m = Model('Diner_Check'); m.box((-4.4, -8, 0), (4.4, 8, 0.12), 'Plain', (0.8, 0.86, 0.76), 0); m.card([(4.4, -8, 0.16), (-4.4, -8, 0.16), (-4.4, 8, 0.16), (4.4, 8, 0.16)][::1], 'Sign', SPOT['check'])
    m = Model('Diner_Pad'); m.box((-4.6, -7.5, 0), (4.6, 7.5, 1.4), 'Plain', (0.80, 0.86, 0.76), 0.15); m.box((-4.8, 5.8, -0.1), (4.8, 7.8, 1.6), 'Plain', (0.10, 0.03, 0.02), 0.2); m.tube([(1, -6, 1.8), (3.4, 5, 1.8)], 0.36, 'Plain', (0.6, 0.35, 0.03), seg=6)
    m = Model('Diner_Box'); w = (0.80, 0.79, 0.74); a, b, h = 9, 10.4, 5
    m.add([(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0), (-b, -b, h), (b, -b, h), (b, b, h), (-b, b, h)], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [0, 3, 2, 1]], 'Plain', w); m.add([(-b - .3, -b - .3, h), (b + .3, -b - .3, h), (b + .3, b + .3, h), (-b - .3, b + .3, h), (-b + 1, -b + 1, h + 1.6), (b - 1, -b + 1, h + 1.6), (b - 1, b - 1, h + 1.6), (-b + 1, b - 1, h + 1.6)], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'Plain', w); q = b - 1; m.card([(q, -q, h + 1.62), (-q, -q, h + 1.62), (-q, q, h + 1.62), (q, q, h + 1.62)], 'Sign', SPOT['box'])
    m = Model('Diner_GasCan'); r = (0.32, 0.022, 0.014); m.box((-12, -8, 0), (12, 8, 27), 'Enamel', r, 2.4, seg=3); [m.tube([(x, -8.1, 4), (x, -8.4, 5), (x, -8.4, 22), (x, -8.1, 23)], 0.7, 'Enamel', r) for x in (-6, 0, 6)]; m.tube([(-7, 0, 27), (-7, 0, 32), (6, 0, 32), (6, 0, 27)], 1.1, 'Plain', DARK); m.lathe([[2.4, 0], [2.4, 2], [1.9, 2.2]], 'Plain', DARK) if False else None; m.tube([(9, 0, 26), (10, 0, 30), (17, 0, 40)], [2.2, 1.6, 1.1], 'Plain', (0.55, 0.42, 0.03))
def pie(m):
    """A cherry slice: a bottom, a filling that has sunk and run a little, a lattice of crust and the rim."""
    a = math.radians(48); n = 10; CR = (0.50, 0.30, 0.135); FI = (0.16, 0.008, 0.010); O = -6.2; rnd = random.Random(5)
    ring = lambda r, i, z: (O + r * math.cos(a * (i / n - 0.5)), r * math.sin(a * (i / n - 0.5)), z)
    m.add([(O, 0, 0.9), (O, 0, 1.5)] + [ring(11, i, z) for i in range(n + 1) for z in (0.9, 1.6 if i % 2 else 1.4)], [[1, 3 + 2 * i, 5 + 2 * i] for i in range(n)] + [[2 + 2 * i, 4 + 2 * i, 5 + 2 * i, 3 + 2 * i] for i in range(n)] + [[0, 2, 3, 1], [0, 1, 3 + 2 * n, 2 + 2 * n]], 'Snow', CR)
    def body(u, v):       # u along the cut and round, v up and over to the middle
        i = u * n; r = 10.5; e = 0.22 * math.sin(u * 40 + v * 9) + 0.15 * math.sin(u * 23); p = ring(r + e, i, 0); q = min(1, v / 0.55); w = max(0, (v - 0.55) / 0.45); k = 1 - 0.96 * w; return (O + 0.5 + (p[0] - O - 0.5) * k, p[1] * k, 1.4 + 2.1 * q + 0.18 * math.sin(u * 31 + w * 14) * w)
    m.sheet(body, 20, 10, 'Plain', FI)
    for s in (-1, 1):     # the two cut faces, cherries showing
        g = lambda u, v, s=s: (O + 0.35 + 10.2 * u * math.cos(a / 2) + 0.0, s * (10.2 * u * math.sin(a / 2) + 0.02 + 0.16 * math.sin(u * 19 + s) * math.sin(v * 7 + 1)), 1.35 + 2.2 * v)
        m.sheet(g if s < 0 else (lambda u, v: g(1 - u, v)), 16, 5, 'Plain', FI)
        for _ in range(7): u = rnd.uniform(0.2, 0.95); m.ball((O + 0.35 + 10.2 * u * math.cos(a / 2), s * (10.2 * u * math.sin(a / 2) - 0.28), rnd.uniform(1.9, 3.1)), rnd.uniform(0.5, 0.75), 'Plain', (0.24, 0.012, 0.012), seg=8, rings=6)
    for k in (0.36, 0.60, 0.84): y = 10.6 * k * math.sin(a / 2); x = O + 10.6 * k; m.tube(curve([(x - 0.5, -y - 0.12, 3.3), (x, -y * 0.5, 3.95), (x + 0.15, 0, 3.8), (x, y * 0.5, 4.0), (x - 0.5, y + 0.12, 3.3)], 3), curve([0.40, 0.46, 0.42, 0.46, 0.40], 3), 'Snow', CR, seg=8)
    m.tube(curve([(O + 2.6, 0.2, 3.5), (O + 6, -0.3, 4.15), (O + 10.4, 0.1, 3.9)], 4), 0.42, 'Snow', CR, seg=8)
    m.tube([(*ring(10.9, i / 2, 0)[:2], 3.5 + 0.2 * math.sin(i * 1.9)) for i in range(2 * n + 1)], [0.72 + 0.1 * math.sin(i * 1.7) for i in range(2 * n + 1)], 'Snow', (0.42, 0.235, 0.095), seg=9)
    m.add([ring(10.7, i, z) for i in range(n + 1) for z in (1.2, 3.4)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], 'Snow', (0.46, 0.265, 0.115), smooth=True)
def pot(m):
    m.lathe([[6.4, 0], [7.6, 1.2], [8, 4], [7.4, 8], [5.6, 12], [5.0, 14]], 'Glass', seg=24, cap=False); m.lathe([[6.2, 0.6], [7.4, 1.6], [7.7, 4], [7.2, 7.4], [0.1, 7.4]], 'Plain', (0.02, 0.008, 0.004), seg=24, cap=False); m.lathe([[5.1, 13.8], [5.5, 14.2], [5.5, 15.6], [4, 16.2], [0.1, 16.4]], 'Plain', (0.30, 0.09, 0.02), seg=24, cap=False); m.lathe([[7.6, 7.2], [7.8, 7.6], [7.4, 8.4]], 'Chrome', seg=24, cap=False); m.tube(curve([(5.2, 0, 14.6), (11, 0, 14.8), (12.6, 0, 12.6), (12.2, 0, 7), (11, 0, 4.4), (8, 0, 7.6)], 4), curve([0.9, 1.2, 1.3, 1.2, 1.0, 0.8], 4), 'Plain', DARK, seg=10)

def fittings():
    m = Model('Diner_Pendant'); m.tube([(0, 0, 17), (0, 0, 130)], 0.45, 'Plain', DARK, seg=6); m.lathe([[15, 0], [15.4, 0.3], [14.6, 3], [11, 9], [6, 13], [3.4, 15], [3, 19], [2, 20]], 'Enamel', GREEN, seg=32, cap=False); m.lathe([[14.7, 0.2], [14, 3], [10.4, 8.6], [5.6, 12.4], [0.1, 13]], 'Enamel', WHITE, seg=32, cap=False); m.lathe([[14.9, -0.2], [15.6, 0.1], [15.2, 0.8]], 'Chrome', seg=32, cap=False); m.ball((0, 0, 6.5), 3.6, 'Bulb'); m.lathe([[1.6, 9], [1.8, 13]], 'Chrome', seg=10)
    m = Model('Diner_Globe'); m.lathe([[1, 52], [6, 51], [6.5, 49]], 'Chrome', seg=20) if False else None; m.tube([(0, 0, 14), (0, 0, 78)], 0.9, 'Chrome'); m.lathe([[4, 12], [5.4, 13], [5.4, 15], [2, 17], [1, 19]], 'Chrome', seg=20); m.ball((0, 0, 0), (13, 13, 12.6), 'Opal', seg=28, rings=16)
    m = Model('Diner_GlobeDead'); m.tube([(0, 0, 14), (0, 0, 78)], 0.9, 'Chrome'); m.lathe([[4, 12], [5.4, 13], [5.4, 15], [2, 17], [1, 19]], 'Chrome', seg=20); m.ball((0, 0, 0), (13, 13, 12.6), 'Plain', (0.50, 0.46, 0.38), seg=28, rings=16)      # nobody has changed this bulb
    m = Model('Diner_SwingDoor'); m.box((0, -2, 1), (88, 2, 205), 'Enamel', (0.55, 0.62, 0.55), 0.6) if False else None
    for x0, x1, z0, z1 in ((0, 88, 1, 138), (0, 28, 138, 176), (60, 88, 138, 176), (0, 88, 176, 205)): m.box((x0, -2, z0), (x1, 2, z1), 'Enamel', (0.45, 0.56, 0.48), 0.2)
    m.box((28, -0.3, 138), (60, 0.3, 176), 'Glass', bevel=0); [m.box(a, b, 'Chrome', bevel=0.6) for a, b in (((26, -2.8, 136), (62, 2.8, 139)), ((26, -2.8, 175), (62, 2.8, 178)), ((26, -2.8, 136), (29, 2.8, 178)), ((59, -2.8, 136), (62, 2.8, 178)))]; [m.box((4, s * 2, 4), (84, s * 2.5, 34), 'Steel', bevel=0.2) for s in (-1, 1)]; [m.box((64, s * 2, 98), (82, s * 2.6, 122), 'Steel', bevel=0.2) for s in (-1, 1)]
    m = Model('Diner_Register'); b = (0.20, 0.13, 0.05); m.box((-24, -20, 0), (24, 20, 13), 'Wood', bevel=1.4, along=0); m.box((-22, -21, 2), (22, -19, 11), 'Wood', (0.8, 0.8, 0.8), 0.6); m.extrude([(-19, 13), (18, 13), (18, 42), (6, 44), (-4, 36), (-19, 20)], 0, -21, 21, 'Steel', (0.72, 0.56, 0.34)); u = SPOT['keys']
    m.card([(20, -18.4, 21.2), (-20, -18.4, 21.2), (-20, -4.2, 36.4), (20, -4.2, 36.4)], 'Sign', u); m.box((-17, 4, 43), (17, 14, 56), 'Steel', (0.72, 0.56, 0.34), 2.4, seg=3); m.box((-14, 3.4, 46), (14, 14.6, 53), 'Glass', bevel=0.4); [m.card([(x + 4, 5 if s < 0 else 13, 46.4), (x - 4, 5 if s < 0 else 13, 46.4), (x - 4, 5 if s < 0 else 13, 52.6), (x + 4, 5 if s < 0 else 13, 52.6)][::1], 'Sign', (0.01, 0.30, 0.02, 0.31)) for x in (-8, 0, 8) for s in (-1, 1)]; m.tube([(21, 0, 30), (28, 0, 30), (28, 0, 44)], 1, 'Chrome'); m.ball((28, 0, 45), 2.4, 'Wood')
    m = Model('Diner_Brewer'); m.box((-22, -20, 0), (22, 20, 5), 'Steel', bevel=1); m.box((-22, 4, 5), (22, 20, 48), 'Steel', bevel=1); m.box((-22, -20, 36), (22, 20, 50), 'Steel', bevel=1.4); [m.lathe([[7.6, 0], [7.8, 1]], 'Plain', DARK) if False else None]; [m.at((x, -8, 0)) and (m.lathe([[8, 5], [8, 5.8]], 'Plain', DARK, seg=24), m.lathe([[4, 24], [8, 34], [8.4, 36]], 'Chrome', seg=24)) for x in (-11, 11)]; m.at(); m.box((-19, -20.6, 41), (-12, -19.8, 45), 'JukeGlow', bevel=0.3); m.box((-4, -20.6, 40), (16, -19.8, 47), 'Plain', DARK, 0.3); m.at((-11, -8, 5.8), (0, 0, -90)); pot(m); m.at()
    m = Model('Diner_PieCase'); m.box((-30, -20, 0), (30, 20, 5), 'Steel', bevel=1); m.box((-30, -20, 52), (30, 20, 55), 'Steel', bevel=1); [m.box((x - 0.8, y - 0.8, 5), (x + 0.8, y + 0.8, 52), 'Chrome', bevel=0.3) for x in (-29, 29) for y in (-19, 19)]; [m.box((-29, -19, z), (29, 19, z + 0.6), 'Glass', bevel=0) for z in (20, 36)]; m.box((-29, -19.4, 5), (29, -19, 52), 'Glass', bevel=0); [m.box((x, -19, 5), (x + 0.4, 19, 52), 'Glass', bevel=0) for x in (-29.4, 29)]
    for k, z in enumerate((5.2, 20.8, 36.8)):
        for j, x in enumerate((-14.5, 14.5)): m.at((x, 0, z)); m.lathe([[9, 0], [11.6, 3], [12, 3.2]], 'Chrome', seg=28); c = [(0.34, 0.16, 0.05), (0.13, 0.012, 0.012), (0.55, 0.40, 0.16)][(j + k) % 3]; m.lathe([[11.8, 2.6], [11.6, 4.2], [10.4, 4.4], [6, 5.0 if (j + k) % 3 else 6.0], [0.1, 5.2 if (j + k) % 3 else 6.6]], 'Plain', c, seg=28, cap=False); m.tube([(11.3 * math.cos(t), 11.3 * math.sin(t), 4.2 + 0.35 * (i % 2)) for i, t in enumerate(np.linspace(0, 2 * math.pi, 37)[:-1])], 0.9, 'Plain', (0.36, 0.16, 0.05), closed=True, seg=6)
    m.at()
    m = Model('Diner_Wheel'); m.tube([(0, 0, 8), (0, 0, 26)], 0.7, 'Chrome'); ring = lambda r, z: [(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 29)[:-1]]; m.tube(ring(15, 8), 0.6, 'Chrome', closed=True); [m.tube([(0, 0, 8), (15 * math.cos(t), 15 * math.sin(t), 8)], 0.5, 'Chrome') for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
    for i, k in ((0, 'slip1'), (2, 'slip2'), (5, 'slip3'), (7, 'slip2'), (9, 'slip1')):
        t = i * 2 * math.pi / 11; c, s = math.cos(t), math.sin(t); P_ = lambda a, z: (15.4 * c - a * s, 15.4 * s + a * c, z); m.card([P_(4, -9), P_(-4, -9), P_(-4, 8), P_(4, 8)], 'Sign', SPOT[k]); B = [(x - 0.08 * c, y - 0.08 * s, z) for x, y, z in (P_(-4, -9), P_(4, -9), P_(4, 8), P_(-4, 8))]; m.add(B, [[0, 1, 2, 3]], 'Plain', (0.74, 0.70, 0.52))      # written on towards the room, bare behind
    m = Model('Diner_Clock'); m.at((0, 0, 0), (90, 0, 0)); m.lathe([[18.6, 0], [20, 1], [20, 4], [18.4, 6], [17.6, 5]], 'Chrome', seg=40); k = 24; u0, v0, u1, v1 = SPOT['clock']; r = 18; V = [(-r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k), 5.1) for i in range(k)]; m.add(V, [list(range(k))], 'Sign', uv=[[((u0 + u1) / 2 + (u1 - u0) / 2 * math.cos(2 * math.pi * i / k), (v0 + v1) / 2 + (v1 - v0) / 2 * math.sin(2 * math.pi * i / k)) for i in range(k)]])
    for a, l, w in ((-55, 9.5, 0.7), (60, 14.5, 0.5)): a = math.radians(a); d = (-math.sin(a), math.cos(a)); m.tube([(-d[0] * 2, -d[1] * 2, 5.6), (d[0] * l, d[1] * l, 5.6)], w, 'Plain', DARK, seg=6)

def jukebox():
    m = Model('Diner_Jukebox'); w = 40; prof = [(-w, 0), (w, 0), (w, 108)] + [(w * math.cos(t), 108 + 42 * math.sin(t)) for t in np.linspace(0.12, math.pi - 0.12, 17)] + [(-w, 108)]
    m.extrude(prof, 0, 0, 52, 'Wood', smooth=False); inner = lambda k, x: [(x, p[0] * k, 60 + (p[1] - 60) * k) for p in prof[2:]]
    m.tube(inner(0.93, 53), 3.4, 'JukeGlow', seg=10); m.tube(inner(0.78, 53), 1.6, 'Chrome', seg=8); m.tube(inner(1.0, 52), 1.8, 'Chrome', seg=8)
    m.box((50, -29, 86), (53, 29, 112), 'Sign', bevel=0) if False else m.card([(53.4, 28, 84), (53.4, -28, 84), (53.4, -28, 116), (53.4, 28, 116)], 'Sign', SPOT['juke']); m.box((51, -30, 119), (53, 30, 140), 'Glass', bevel=0.3)
    m.box((50, -31, 81), (56, 31, 84), 'Chrome', bevel=1); m.box((50, -31, 116), (55, 31, 119), 'Chrome', bevel=1)
    for i in range(9): y = -26 + 6.5 * i; m.box((51, y - 1, 12), (54, y + 1, 72), 'Chrome', bevel=0.8); m.box((51, y + 1.6, 14), (52.6, y + 4.4, 70), 'JukeGlow' if i < 8 and i % 2 else 'Plain', RED, 0.3)
    for i in range(10): m.box((53, -26 + 5.4 * i, 75), (56, -22.5 + 5.4 * i, 79), 'Plain', WHITE if i % 5 else RED, 0.5)
    return m

def phone():
    m = Model('Diner_Phone'); m.box((0, -13, 0), (16, 13, 52), 'Plain', DARK, 1.5); m.card([(16.3, 11, 12), (16.3, -11, 12), (16.3, -11, 44), (16.3, 11, 44)], 'Sign', SPOT['phone']); m.box((16, -4, 4), (18, 8, 11), 'Chrome', bevel=0.8); m.box((15, -11, 46), (18, 11, 49), 'Chrome', bevel=0.6)
    m.box((-1, -20, -14), (24, 20, -11), 'Wood', bevel=0.8); m.box((2, -9, -11), (20, 9, -7), 'Plain', (0.5, 0.42, 0.10), 0.6)
    m = Model('Diner_Receiver'); m.tube([(0, 0, 0), (3, 0, 1), (4, 0, 6), (4, 0, 15), (3, 0, 20), (0, 0, 21)], [3.0, 2.0, 1.5, 1.5, 2.0, 3.0], 'Plain', DARK, seg=10)
    m = Model('Diner_Cord'); m.tube([(3 + 1.2 * math.cos(i * 0.9), 1.2 * math.sin(i * 0.9) - 4 * math.sin(math.pi * i / 150) - i * 0.03, -26 * math.sin(math.pi * i / 150) + i * 0.05) for i in range(150)], 0.3, 'Plain', DARK, seg=5)

def coats():
    """The rail, and five coats that hang from it by the collar, each its own kind. Their zero is the hook."""
    m = Model('Diner_CoatRail'); m.box((0, -112, -7), (3, 112, 5), 'Wood', bevel=0.9, along=1); m.box((0, -112, 14), (26, 112, 16.4), 'Wood', bevel=0.9, along=1); [m.box((0, y - 1.4, 0), (24, y + 1.4, 14), 'Wood', bevel=0.5) for y in (-108, 0, 108)]
    for y in HOOKS: m.tube([(2.5, y, -2), (8, y, -3), (11, y, 0), (11, y, 3)], 0.7, 'Chrome'); m.ball((11, y, 3.6), 1.2, 'Chrome', seg=8, rings=6)
    P = ((0, 5.0, 3.5, 2.0), (0.03, 7.5, 5.0, -2.0), (0.09, 12.0, 6.5, -5.5), (0.17, 15.5, 7.5, -12.0), (0.30, 17.0, 8.2, None), (0.6, 18.0, 8.8, None), (1.0, 20.5, 10.0, None))
    # name, surface, colour, length, width, sleeve, what it has
    for k, (n, mat, tint, long, wide, arm, has) in enumerate((('CoatA', 'Wool', (0.060, 0.062, 0.070), 112, 0.96, 62, 'lapel scarf'), ('CoatB', 'Wool', (0.20, 0.105, 0.042), 66, 1.16, 58, 'cord pockets'), ('CoatC', 'Wool', (0.050, 0.062, 0.034), 88, 1.12, 60, 'hood pockets'), ('CoatD', 'Plain', (0.17, 0.024, 0.022), 60, 1.18, 54, 'quilt'), ('CoatE', 'Wool', (0.23, 0.17, 0.105), 104, 0.84, 56, 'lapel belt'))):
        m = Model('Diner_' + n); ph = np.random.default_rng(k + 20).uniform(0, 6.3, 12); quilt = 'quilt' in has; dark = tuple(q * 0.75 for q in tint)
        def at(v):
            i = next(i for i in range(6) if v <= P[i + 1][0] or i == 5); f = (v - P[i][0]) / (P[i + 1][0] - P[i][0]); f = f * f * (3 - 2 * f); z = [q[3] if q[3] is not None else -12 - (long - 12) * (q[0] - 0.17) / 0.83 for q in P]
            return [P[i][j] + (P[i + 1][j] - P[i][j]) * f for j in (1, 2)] + [z[i] + (z[i + 1] - z[i]) * (v - P[i][0]) / (P[i + 1][0] - P[i][0])]
        waist = lambda z: 1 - 0.20 * math.exp(-((z + 48) / 9) ** 2) if 'belt' in has else 1
        def body(u, v):       # it hangs by its collar: everything gathers there, the shoulders slump, deep folds run down and open towards the hem
            a = 2 * math.pi * u; w, dd, z = at(v); g = min(1, v * 3.5); q = lambda t: 1 - 2 * abs(math.sin(t)) ** 0.7
            fold = g * (1.5 * q(2.5 * a + ph[0] + 0.9 * v + 0.35 * math.sin(5 * v + ph[1])) * (0.6 + 0.6 * v) + 0.8 * q(4.5 * a + ph[2] - 1.6 * v) * (0.4 + v) + 0.5 * math.sin(11 * a + ph[3] + 5 * v) * (1 - 0.4 * v) + 0.45 * math.sin(23 * v + 3 * a + ph[4]) * math.sin(2 * a + ph[5]))
            if quilt: fold = 0.35 * fold + g * (2.4 * abs(math.sin(z / 8.0 * math.pi + 0.25 * math.sin(2 * a))) ** 0.55 - 0.6)
            x = (dd * waist(z) + fold) * math.cos(a); y = (w * wide * waist(z) + 0.8 * fold) * math.sin(a); return (max(1.0, 9.5 + 0.9 * x), y, z - 3.5 * abs(math.sin(a)) ** 3 * (v > 0.05) * min(1, v * 6) + 1.4 * math.sin(2 * a + ph[6]) * v ** 4)
        m.sheet(body, 72 if quilt else 84, 56 if quilt else 40, mat, tint, size=(110, long))
        c_tint = (0.075, 0.034, 0.015) if 'cord' in has else dark
        if 'hood' in has:     # it falls back behind the hook and lies on the shoulders, its fur towards the room
            m.sheet(lambda u, v: (11 + (3.0 + 7.5 * math.sin(math.pi * min(1, v * 1.05)) ** 0.8) * math.cos(6.2832 * u) * 0.8, (5 + 8.5 * math.sin(math.pi * min(1, v * 0.95)) ** 0.7) * math.sin(6.2832 * u) + 0.7 * math.sin(9 * u + 4 * v), 5 - 24 * v + 1.4 * math.sin(12.56 * u + ph[7]) * v), 36, 12, mat, tint, size=(50, 28))
            r_ = random.Random(4); fur = [(17.6 + 1.5 * math.sin(t), 9.4 * math.cos(t), -9 - 9.5 * math.sin(t)) for t in np.linspace(-0.5, math.pi + 0.5, 34)]; m.tube(fur, [2.0 + 0.7 * r_.random() for _ in fur], 'Snow', (0.30, 0.23, 0.15), seg=9)
        else: m.sheet(lambda u, v: (9.5 + (3.4 + 4.6 * v + 0.6 * math.sin(6.28 * u * 2 + ph[7])) * math.cos(6.2832 * u), (4.4 + 6.0 * v) * math.sin(6.2832 * u), 3.6 - 1.2 * (1 - 2 * v) ** 2 - (3.5 if quilt else 6.5) * v ** 1.6 - 2.2 * v * abs(math.sin(6.2832 * u))), 36, 8, mat, c_tint, size=(40, 10))
        for s_ in (-1, 1):      # sleeves lie along the body, a little in front
            yy = s_ * 12.2 * wide; L_ = arm; sw = 1.5 * math.sin(ph[8 + (s_ > 0)])
            def sleeve(u, v, s_=s_, yy=yy, sw=sw, L_=L_):
                a = 6.2832 * u; r_ = (1.2 + 4.9 * min(1, v * 5) ** 0.6 - 1.1 * v) * (1 + 0.10 * math.sin(3 * a + ph[9] + 3 * v) + 0.09 * math.sin(26 * v + 2 * math.sin(a + ph[10])) * (0.4 + math.exp(-((v - 0.5) / 0.16) ** 2)))
                if quilt: r_ += 1.1 * min(1, 6 * v) * abs(math.sin(L_ * v / 8 * math.pi)) ** 0.55 - 0.3
                return (13.5 + 2.5 * math.sin(math.pi * v) + r_ * 0.72 * math.cos(a), yy + s_ * (3.6 * min(1, v * 4) ** 0.6 - 0.5 * v) + sw * v + r_ * math.sin(a), -10 - (3 if s_ > 0 else 5) - L_ * v)
            m.sheet(sleeve, 20, 42 if quilt else 30, mat, tint, size=(38, L_)); m.sheet(lambda u, v: tuple(np.array(sleeve(u, 1.0)) + np.array([-(sleeve(u, 1.0)[0] - 13.5) * 0.2 * min(1, 5 * v), 0, 5 * v])), 28, 3, mat, c_tint, size=(38, 8))
        front = lambda z, out: 9.5 + 0.9 * (at(v_(z))[1] * waist(z) + out)
        v_ = lambda z: min(1, 0.17 + 0.83 * (-z - 12) / (long - 12)) if z < -12 else 0.12
        if quilt: m.tube([(front(z, 1.6), 0, z) for z in np.linspace(-9, -long + 1, 24)], 0.6, 'Chrome', seg=6)      # a zip
        else: m.tube([(9.5 + 0.9 * (at(t)[1] * waist(at(t)[2]) + 0.35 + 1.2 * t), -1.6 + 1.2 * t, at(t)[2]) for t in np.linspace(0.12, 0.99, 30)], [0.55] * 30, mat, dark, seg=6)      # the edge that is buttoned over
        for i in range(0 if quilt else 3 if long > 95 else 5): v = 0.24 + (0.13 if long > 95 else 0.16) * i; m.at((9.5 + 0.9 * (at(v)[1] * waist(at(v)[2]) + 1.1), 1.5 + 0.6 * math.sin(i), at(v)[2]), (0, 90, 0)); m.lathe([[1.15, 0], [1.15, 0.5], [0.2, 0.7]], 'Plain', DARK, seg=10)
        m.at()
        if 'pockets' in has:
            for s_ in (-1, 1): z = -long * 0.70; m.box((front(z, -1.6), s_ * 9.5 - 5.5, z - 7), (front(z, 1.5), s_ * 9.5 + 5.5, z + 7), mat, tint, bevel=1.1, seg=3); m.box((front(z, -1), s_ * 9.5 - 6, z + 3.5), (front(z, 2.1), s_ * 9.5 + 6, z + 7.6), mat, dark, bevel=0.8, seg=2)
        if 'lapel' in has:
            for s_ in (-1, 1): m.sheet(lambda u, v, s_=s_: (front(-8 - 22 * v, 1.5 - 0.6 * u), s_ * (0.8 + (6.8 * math.sin(math.pi * min(1, 0.25 + 0.75 * v)) ** 0.8) * u), -7 - 23 * v - 3 * u * (1 - v)), 6, 10, mat, dark, size=(8, 26))
        if 'belt' in has: B_ = [(9.5 + 0.9 * (at(v_(-48))[1] * waist(-48) + 1.6) * math.cos(t), (at(v_(-48))[0] * wide * waist(-48) + 1.4) * math.sin(t), z) for t in np.linspace(-1.9, 1.9, 25) for z in (-50.5, -45.5)]; m.add(B_, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(24)], mat, dark, smooth=True); m.strip([(0, 0, 0, 0.01, 0.01)] * 2, mat) if False else None; m.tube([(front(-48, 2.4), 1, -48), (front(-54, 2.6), 3, -56), (front(-64, 2.2), 2.4, -68)], [1.3, 1.5, 1.2], mat, dark, seg=6)
        if 'scarf' in has:    # hung over the same hook, one end longer
            for s_, e in ((-1, 58), (1, 44)): m.sheet(lambda u, v, s_=s_, e=e: (12.5 + 0.6 * math.sin(9 * v + s_) + min(1, 5 * v) * 7.2 + 1.0 * math.cos(math.pi * (u - 0.5) * 2) + 0.5 * math.sin(14 * u), s_ * (1.0 + 4.2 * min(1, 3 * v)) + (u - 0.5) * (4 + 6 * min(1, 3 * v)), 5 - e * v + 2.5 * math.sin(math.pi * min(1, 4 * v))), 12, 26, 'Wool', (0.20, 0.028, 0.022), size=(10, e))
    m = Model('Diner_Cap'); m.lathe([[10.2, 0], [10.9, 1.6], [10.8, 5.0], [10.1, 5.6], [10.0, 7], [8.6, 11.5], [5.2, 14.4], [0.1, 15.2]], 'Wool', (0.055, 0.085, 0.13), seg=28, cap=False); m.ball((0, 0, 16.6), 2.6, 'Snow', (0.42, 0.38, 0.32), seg=12, rings=8)
    m = Model('Diner_Hat'); m.lathe([[9.6, 0.4], [16.2, 1.2], [16.6, 1.6], [9.9, 1.3], [9.6, 2], [9.4, 8], [8.6, 11.4], [5, 11.0], [0.1, 10.2]], 'Wool', (0.085, 0.066, 0.05), seg=36, cap=False); m.lathe([[9.75, 1.4], [9.7, 4.2]], 'Plain', (0.03, 0.026, 0.024), seg=36, cap=False)

def kitchen():
    m = Model('Diner_Kitchen'); x0, x1, y0, y1 = 420, 1080, W + T, 940
    m.box((x0, y0, -3), (x1, y1, 0), 'Tile', (0.35, 0.33, 0.30), 0); m.box((x0, y1, 0), (x1, y1 + 8, 240), 'Tile', (0.8, 0.85, 0.8), 0, shift=(0, 0)); m.box((x0 - 8, y0, 0), (x0, y1, 240), 'Tile', (0.8, 0.85, 0.8), 0, shift=(0, 0)); m.box((x1, y0, 0), (x1 + 8, y1, 240), 'Tile', (0.8, 0.85, 0.8), 0, shift=(0, 0)); m.box((x0, y0, 240), (x1, y1, 246), 'Enamel', (0.6, 0.6, 0.55), 0)
    # range under its hood, on the far wall in line with the hatch
    m.box((500, 868, 8), (640, 938, 90), 'Steel', (0.7, 0.7, 0.7), 1.2); m.box((498, 864, 90), (642, 938, 94), 'Plain', DARK, 0.6); [m.box((506 + i * 46, 865.5, 20), (546 + i * 46, 868, 62), 'Steel', (0.5, 0.5, 0.5), 1) for i in range(3)]; [m.lathe([[2, 0], [2, 1]], 'Plain', DARK) if False else m.ball((510 + 20 * i, 864, 80), 2.2, 'Plain', DARK, seg=10, rings=6) for i in range(7)]
    m.add([(490, 850, 165), (650, 850, 165), (650, 938, 165), (490, 938, 165), (530, 890, 215), (610, 890, 215), (610, 938, 215), (530, 938, 215)], [[0, 1, 5, 4], [1, 2, 6, 5], [3, 0, 4, 7], [4, 5, 6, 7]], 'Steel', (0.8, 0.8, 0.8)); m.box((488, 848, 158), (652, 940, 166), 'Steel', bevel=1); m.box((550, 900, 210), (590, 938, 240), 'Steel', bevel=0.5)
    for x, r, h in ((524, 13, 22), (570, 11, 14), (616, 14, 26)): m.at((x, 900, 94)); m.lathe([[r, 0], [r + 0.4, 1], [r + 0.4, h], [r, h], [r - 0.6, 2], [0.1, 1.6]], 'Steel', (0.75, 0.75, 0.75), seg=24, cap=False); m.tube([(r, 0, h - 3), (r + 4, 0, h - 3), (r + 4, 0, h - 8), (r, 0, h - 8)], 0.6, 'Chrome')
    m.at(); m.tube([(660, 800, 196), (860, 800, 196)], 1, 'Chrome'); [m.tube([(x, 800, 196), (x, 800, 240)], 0.8, 'Chrome') for x in (670, 850)]
    for i, (x, r) in enumerate(((680, 13), (712, 10), (740, 15), (776, 12), (806, 9), (834, 13))): m.tube([(x, 800, 195), (x, 800, 182), (x, 801, 172)], 0.7, 'Steel'); m.at((x, 803, 172 - r), (90, 0, 0)); m.lathe([[r * 0.8, 0], [r, 4], [r * 0.97, 4], [r * 0.77, 0.6], [0.1, 0.5]], 'Steel' if i % 2 else 'Plain', (0.6, 0.6, 0.6) if i % 2 else (0.03, 0.03, 0.03), seg=24, cap=False); m.at()
    m.box((680, 880, 0), (900, 938, 88), 'Steel', bevel=0.8); m.box((676, 876, 88), (904, 940, 92), 'Steel', bevel=1); [m.box((680, 908, z), (900, 938, z + 2), 'Steel', bevel=0.4) for z in (130, 165)]; r = random.Random(4)
    for z in (132, 167):
        for i in range(13): h = r.uniform(9, 20); q = r.uniform(4, 7); m.at((690 + i * 16.4, 922, z)); m.lathe([[q, 0], [q, h], [q * 0.9, h + 0.5]], r.choice(('Steel', 'Plain')), r.choice(((0.7, 0.7, 0.7), (0.5, 0.4, 0.2), (0.25, 0.05, 0.03), WHITE)), seg=16)
    m.at(); m.box((960, 936, 0), (1046, 940, 205), 'Steel', (0.6, 0.6, 0.6), 0.6); m.box((985, 934, 130), (1021, 937, 180), 'Plain', (0.03, 0.04, 0.05), 0.4); m.box((560, 740, 236), (760, 770, 240), 'Plain', WHITE, 0.5); m.box((566, 745, 233), (754, 765, 236), 'Tube', bevel=0.6)
    for x in (540, 640): m.lathe([[1, 0]], 'Chrome') if False else m.at((x, W + 22, 156)); m.lathe([[9, 0], [8.6, 1], [5, 9], [2, 11]], 'Steel', seg=20, cap=False); m.tube([(0, 0, 10), (0, 0, 26)], 0.5, 'Plain', DARK, seg=6); m.ball((0, 0, 3.5), 2.6, 'NeonAmber', seg=12, rings=8)
    m.at(); return m

def panes():
    m = Model('Diner_Glass'); f = Model('Diner_Frost')
    for a, b in WIN: m.box((a, -6.3, SILL), (b, -5.7, HEAD), 'Glass', bevel=0); f.card([(a + 3, -6.6, SILL + 2), (b - 3, -6.6, SILL + 2), (b - 3, -6.6, HEAD - 2), (a + 3, -6.6, HEAD - 2)], 'Frost')
    s = Model('Diner_SillSnow')
    for k, (a, b) in enumerate(WIN): s.sheet(lambda u, v, a=a, b=b, k=k: (a + (b - a) * u, -T - 5 + 8.5 * v, SILL + (0.5 + (2 + 5 * v) * (0.55 + 0.45 * math.sin(3 + k + u * 4)) * min(1, 12 * u, 12 * (1 - u))) * (v > 0.02) - 0.5), 24, 5, 'Snow', size=(b - a, 9))
    e = Model('Diner_Eaves')        # icicles
    r = random.Random(8)
    for i in range(95): x = r.uniform(-8, L + 8); h = r.uniform(4, 26) * (0.5 + 0.5 * math.sin(x * 0.02) ** 2); e.tube([(x, -T - 7, 239), (x + r.uniform(-.4, .4), -T - 7, 239 - h * 0.5), (x, -T - 7, 239 - h)], [1.3, 0.8, 0.1], 'Glass', seg=6)

def build():
    shell(); facade(); door(); bench(); table(); stool(); counter(); backbar(); things(); fittings(); jukebox(); phone(); coats(); kitchen(); panes()
    letters('Diner_Name', 'LAMPLIGHT', 46, 9, 'Enamel', (0.40, 0.03, 0.02), 'NeonAmber', r=1.0, gap=1.12); letters('Diner_Word', 'DINER', 28, 7, 'Enamel', (0.42, 0.42, 0.38), 'NeonRed', r=0.8, gap=1.5); letters('Diner_Open', 'OPEN', 16, 0, None, None, 'NeonRed', r=0.75, gap=1.1)
    b = Model('Diner_Boards')
    for i in range(3): x = (362, 502, 678)[i]; b.box((x - 60, W - 7, 182), (x + 60, W - 1, 214) if False else (x + 60, W - 1, 256), 'Steel', bevel=1); b.card([(x + 57, W - 7.3, 185), (x - 57, W - 7.3, 185), (x - 57, W - 7.3, 253), (x + 57, W - 7.3, 253)], 'Sign', SPOT['menu%d' % (i + 1)])
    b.box((760, W - 5, 182), (876, W - 1, 256), 'Wood', bevel=1); b.card([(873, W - 5.3, 186), (763, W - 5.3, 186), (763, W - 5.3, 252), (873, W - 5.3, 252)], 'Sign', SPOT['board'])
    def hung(x, y0, z0, w, h, key, s, frame='Wood'):     # on an end wall; s: which way it looks
        b.box((x, y0, z0), (x + s * 2, y0 + w, z0 + h), frame, bevel=0.6); q = 2.4 if frame == 'Wood' else 0.2; a0, a1 = (y0 + w - q, y0 + q) if s > 0 else (y0 + q, y0 + w - q); b.card([(x + s * 2.2, a0, z0 + q), (x + s * 2.2, a1, z0 + q), (x + s * 2.2, a1, z0 + h - q), (x + s * 2.2, a0, z0 + h - q)], 'Sign', SPOT[key])
    hung(L, 246, 218, 98, 28, 'toilets', -1, 'Plain'); hung(L, 60, 130, 44, 34, 'photo1', -1); hung(L, 118, 134, 44, 34, 'photo2', -1); hung(L, 178, 128, 38, 50, 'poster', -1); hung(L, 372, 130, 34, 46, 'calendar', -1); hung(0, 470, 184, 80, 32, 'plate', 1); hung(0, 28, 132, 50, 40, 'photo2', 1)
    # ---- where everything stands
    for n in ('Shell', 'Facade', 'Kitchen', 'Counter', 'BackBar', 'Boards', 'Glass', 'Frost', 'SillSnow', 'Eaves'): place('Diner_' + n)
    place('Diner_Name', (680, -10, 276)); place('Diner_Word', (390, -10, 280)); place('Diner_Open', (228 + 412, -2, 176)) if False else place('Diner_Open', (470, -1.5, 176), id='open_sign')
    place('Diner_Door', (91, -8, 0), 0, 'front_door'); place('Diner_SwingDoor', (941, W + 7, 0), 0, 'kitchen_door')
    for i, x in enumerate(TABLES):
        place('Diner_Table', (x, 75, 0)); place('Diner_Bench', (x, 75, 0)); place('Diner_Bench', (x, 75, 0), 180); place('Diner_Pendant', (x, 75, 158), id='lamp%d' % (i + 1))
        for n, a, b in (('Napkins', 2, 24.5), ('Sugar', 13, 24), ('Salt', 20, 22.5), ('Pepper', 25, 23.5), ('Ketchup', -8, 26)): place('Diner_' + n, (x + a + (i * 7 % 5) - 2, b, 75), (i * 37) % 60 - 30)
        place('Diner_Menu', (x - 22, 21.5, 75), 86 + 2 * i)      # flat before the window, clear of the plates
    for i, x in enumerate(STOOLS): place('Diner_Stool', (x, 350, 0), (i * 47) % 360)
    for i, x in enumerate((370, 505, 665, 800)): place('Diner_Globe' + 'Dead' * (i == 3), (x, 405, 196), id='globe%d' % (i + 1))
    place('Diner_Globe', (118, 240, 206), id='globe5')
    place('Diner_Register', (322, 408, 92), 180); place('Diner_Brewer', (330, 588, 89)); place('Diner_PieCase', (430, 586, 89)); place('Diner_PieCase', (812, 586, 89)); place('Diner_Wheel', (590, W - 14, 158)); place('Diner_Bell', (672, 604, 111), id='hatch_bell')
    c = Model('Diner_ClockStand'); place('Diner_Jukebox', (2, 520, 0)); place('Diner_Phone', (0, 415, 118)); place('Diner_Receiver', (9, 401, 134), id='receiver'); place('Diner_Cord', (10, 402, 134)); MODELS.pop('Diner_ClockStand')
    for i, (h, c) in enumerate(((0, 'B'), (1, 'A'), (2, 'D'), (3, 'C'), (5, 'E'))): place('Diner_Coat' + c, (0, 240 + HOOKS[h], 171), id='coat%d' % (i + 1))      # the fifth hook is free
    place('Diner_Cap', (13, 176, 187.4), 20); place('Diner_Hat', (14, 262, 187.4), 70)
    place('Diner_CoatRail', (0, 240, 171)); place('Diner_Clock', (590, W - 7, 231)); place('Diner_GasCan', (44, 232, 0), 25, 'gas_can')
    # the party's table is laid for one more than sat down; the other tables have a few used things
    for i, (a, b) in enumerate(((-20, 58), (-20, 92), (20, 58), (20, 92), (0, 112))): place('Diner_Plate', (640 + a, b, 75), id='plate%d' % (i + 1)); place('Diner_Pie', (640 + a, b, 75.6), 40 + 70 * i, 'pie%d' % (i + 1)); place('Diner_Mug', (640 + a * 0.62, b + (15 if i < 4 else -3) - 3 + (9 if i == 4 else 0) * 0, 75) if i < 4 else (640 + 13, 116, 75), 50 * i, 'mug%d' % (i + 1)); place('Diner_Fork', (640 + a * 1.0 + (0 if i < 4 else -14), b - (13.5 if i < 4 else 0), 75), 180 if a > 0 else 0, 'fork%d' % (i + 1))
    place('Diner_Mug', (318, 70, 75), 30, 'mug6'); place('Diner_Mug', (454, 402, 92), 200, 'mug7'); place('Diner_Mug', (640, 402, 92), 160, 'mug8'); place('Diner_Plate', (516 - 62 + 14, 396, 92), 0, 'plate6'); place('Diner_Coffee', (560, 412, 92), 30, 'coffee_pot'); place('Diner_Pad', (600, 416, 92), 200, 'order_pad'); place('Diner_Check', (690, 404, 92), 170, 'check')
    for i, x in enumerate((380, 520, 730, 830)): place('Diner_Napkins', (x, 424, 92), 0); place('Diner_Sugar', (x + 14, 425, 92)); place('Diner_Ketchup', (x - 13, 425, 92), 20)
    for i in range(8): place('Diner_Box', (735 + 21.5 * (i % 2), 588 - 0, 89 + 7 * (i // 2)), 0, 'box%d' % (i + 1))

def outside():
    """Only for the pictures: snow, night, a little light on the lot."""
    g = Model('Out'); r = np.random.default_rng(1); ph = r.uniform(0, 6, 6); g.sheet(lambda u, v: (-2500 + 6000 * u, -3600 + 3585 * v ** 0.7, -9 + 5 * math.sin(u * 31 + ph[0]) * math.sin(v * 17 + ph[1]) + 4 * math.sin(u * 77 + ph[2] + v * 30)), 220, 160, 'Snow', size=(6000, 3600)); place('Out')
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.010, 0.020, 0.042, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    lamp((-600, -1500, 900), 260, (0.40, 0.58, 1.0), 200, to=(550, -200, 0), cone=80)
def lamps():
    """The game's own lamps, for the pictures. The brightness is matched by eye (2.4 watts to a candela); cones are measured across here."""
    for l in GAME_LIGHTS: lamp(l['at'], l['cd'] * 2.4, l['color'], 8 if 'to' in l else 12, **({'to': l['to'], 'cone': 2 * l['cone']} if 'to' in l else {}))

# what the acted scene brings itself (WRMoments.cpp): the door that swings, the laid places and the pot in her hand
ACTED = {'front_door', 'coffee_pot', 'check'} | {k + str(i) for k in ('plate', 'pie', 'mug', 'fork') for i in range(1, 6)}
# the same light for the game
# Each table has a hard pool from its shade and a soft lamp without shadow for the faces round it; towards the restrooms it gets darker.
G = lambda at, cd, radius, color, haze=0.2, shadow=False, **k: {'at': at, 'cd': cd, 'radius': radius, 'color': color, 'haze': haze, 'shadow': shadow, **k}
WARM, GLOBE = [1, 0.74, 0.46], [1, 0.72, 0.44]
GAME_LIGHTS = [G([x, 75, 156], c, 700, WARM, 0.6, True, to=[x, 75, 0], cone=62) for x, c in zip(TABLES, (22, 24, 26, 20, 7))] \
    + [G([x, 80, 150], c, 330, WARM, 0.1) for x, c in zip(TABLES, (7, 7, 7.5, 7, 1.6))] \
    + [G([x, 405, 178], c, 700, GLOBE, shadow=x == 505) for x, c in ((370, 3.5), (505, 4), (665, 4))] \
    + [G([118, 240, 188], 3.5, 600, GLOBE), G([660, 755, 225], 14, 600, [0.72, 0.95, 0.82], to=[660, 755, 0], cone=75), G([590, 644, 150], 5, 200, [1, 0.45, 0.14], to=[590, 640, 100], cone=60),
       G([66, 520, 80], 1.6, 350, [1, 0.36, 0.08]), G([470, -14, 182], 0.9, 260, [1, 0.08, 0.04]), G([1330, 300, 215], 0.12, 420, [0.7, 0.8, 0.75]), G([680, -60, 300], 5, 700, [1, 0.45, 0.12]), G([390, -50, 296], 2.5, 500, [1, 0.1, 0.05])]
# what the stage needs beside the room: no snow falls in the kitchen or the passage, trodden snow outside with the way from the car to the door, and thick air
STAGE = {'dry': [[-14, -8, -20, 1100, 960, 300], [1100, 230, -20, 1440, 360, 300]], 'haze': [0.05, 0.056, 0.084],
    'snow': {'from': [-1100, -1200], 'size': [3300, 1190], 'step': 12, 'flat': [{'at': [330, -500], 'r': [190, 290], 'z': 0.8}, {'at': [137, -70], 'r': [70, 150], 'z': 0.6}], 'trails': [[[300, -330], [140, -120]], [[210, -420], [140, -120]]]}}

SHOTS = {'cup': ((642, -34, 135), (632, 196, 118), 54, 0.4), 'coats': ((250, 230, 135), (10, 240, 128), 52, 0.6), 'ceil': ((640, 300, 200), (640, 60, 262), 50, 0.6), 'open': ((1050, -820, 150), (560, 180, 150), 54, 1.0), 'choice': ((190, 330, 150), (620, 100, 108), 58, 0.3), 'end': ((1060, 295, 135), (90, 295, 118), 60, 0.3), 'table': ((585, 165, 122), (645, 62, 80), 62, 0.2), 'counter': ((610, 505, 150), (560, 160, 105), 66, 0.3), 'hatch': ((770, 250, 145), (560, 640, 135), 58, 0.3), 'door': ((330, 300, 140), (20, 200, 120), 62, 0.4), 'pie': ((612, 128, 104), (634, 84, 77), 42, 0.2), 'near': ((640, 140, 95), (640, 78, 78), 60, 0.2)}
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); build()
    if sys.argv[1] == 'look':
        outside(); T_ = assemble(); lamps(); print(sum(T_.values()), sorted(T_.items(), key=lambda q: -q[1])[:12]); os.makedirs(WORK + 'out', exist_ok=True); full = 'full' in sys.argv
        for n in sys.argv[2].split(','): e, l, f, x = SHOTS[n]; shot(WORK + 'out/%s.jpg' % n, e, l, f, (1600, 900) if full else (960, 540), 56 if full else 32, x)
