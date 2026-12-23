"""The acted intro of the Hospital in our own models: the ward (round y 0), the corridor of the tracks (y -2000), and the corridor that is
played afterwards (y 2500), which comes from hospital.py as it is. The numbers are those of "props" in data/intro_hospital.json."""
import json, math, os, random
import numpy as np
from kit import *
from diner import wall
from ward_signs import SPOT
import hospital as W
from hospital import GREEN, CREAM, DARK, STEEL, RUB, WHITE, TRIM, H, lin
EXPOSURE = .9
BANDS, PLAIN = [(0, 109, 'Paint', GREEN), (109, 112, 'Paint', (.07, .09, .085)), (112, 999, 'Paint', CREAM)], [(0, 999, 'Paint', (.62, .64, .60))]
FRAME = (.70, .70, .64)
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- walls, windows, ceilings
def side(m, y, s, x0, x1, doors, windows=()):
    """A long wall whose face is at y; s is +1 if the room lies before it (at smaller y). doors: (middle, width). windows: (middle, width, sill, head)."""
    T = 12; holes = [(x - w / 2, x + w / 2, 0, 215) for x, w in doors] + [(x - w / 2, x + w / 2, a, b) for x, w, a, b in windows]
    a, b = sorted((y, y + s * T * .5)); wall(m, 1, a, b, x0, x1, H + 26, holes, 'Paint', bands=BANDS); a, b = sorted((y + s * T * .5, y + s * T)); wall(m, 1, a, b, x0 - 12, x1 + 12, H + 26, holes, 'Paint', bands=PLAIN)
    ends = [x0] + [q for x, w in doors for q in (x - w / 2 - 7, x + w / 2 + 7)] + [x1]
    for a, b in zip(ends[::2], ends[1::2]):
        m.extrude([(y, 0), (y - s * 3.2, 0), (y - s * 1.4, 1.2), (y - s * .8, 3.5), (y - s * .7, 11), (y, 11.4)], 0, a, b, 'Plain', DARK, smooth=False); m.box((a + 1, y, 68), (b - 1, y - s * 1.6, 84), 'Paint', (.20, .27, .25), .5, along=0)
    for x, w in doors:
        for q0, q1, z0, z1 in ((x - w / 2 - 6, x - w / 2 + 3, 0, 218), (x + w / 2 - 3, x + w / 2 + 6, 0, 218), (x - w / 2 - 6, x + w / 2 + 6, 211, 220)): a, b = sorted((y - s * 2.2, y + s * (T + 2.2))); m.box((q0, a, z0), (q1, b, z1), 'Enamel', TRIM, 1.0)
        a, b = sorted((y - s, y + s * T)); m.box((x - w / 2, a, -.2), (x + w / 2, b, .5), 'Steel', (.6, .6, .6), .15)
def end(m, x, s, y0, y1, holes=()):
    """An end wall whose face is at x; s is +1 if the room lies before it."""
    a, b = sorted((x, x + s * 12)); wall(m, 0, a, b, y0 - 12, y1 + 12, H + 26, list(holes), 'Paint', bands=BANDS)
    if not holes: m.extrude([(x, 0), (x - s * 3.2, 0), (x - s * 1.4, 1.2), (x - s * .8, 3.5), (x - s * .7, 11), (x, 11.4)], 1, y0, y1, 'Plain', DARK, smooth=False); a, b = sorted((x, x - s * 1.6)); m.box((a, y0 + 1, 68), (b, y1 - 1, 84), 'Paint', (.20, .27, .25), .5, along=1)
def pane(m, x0, x1, y, z0, z1): m.sheet(lambda a, b: (lin(x0, x1, a), y, lin(z0, z1, b)), 1, 1, 'Frost', size=(100, 100))
def sash(m, x, w, z0, z1, y, zs, broken=False):
    """A steel window in a north wall whose face is at y; the night is at larger y."""
    a, b = x - w / 2, x + w / 2; bars = [(a - 4, a + 3, z0 - 4, z1 + 4), (b - 3, b + 4, z0 - 4, z1 + 4), (a - 4, b + 4, z1 - 3, z1 + 4), (x - 2, x + 2, z0, z1)] + ([(a, b, z - 1.8, z + 1.8) for z in zs])
    for q0, q1, r0, r1 in bars: m.box((q0, y - 1, r0), (q1, y + 9, r1), 'Enamel', FRAME, .7)
    m.box((a - 8, y - 9, z0 - 5), (b + 8, y + 13, z0), 'Enamel', FRAME, .9)
    for q in (a + 3, b - 3): m.box((q - .8, y - 2.4, z0 + 30), (q + .8, y - 1, z0 + 44), 'Steel', (.5, .5, .5), .3)
    if not broken:
        for q0, q1 in ((a + 3, x - 2), (x + 2, b - 3)):
            for r0, r1 in zip([z0] + [z + 1.8 for z in zs], [z - 1.8 for z in zs] + [z1 - 3]): pane(m, q0, q1, y + 4, r0, r1)
    m.sheet(lambda u, v: (lin(a + 1, b - 1, u), lin(y + 4.6, y + 15, v), z0 + (3 + 7 * v * (.7 + .3 * math.sin(7 * u + x)) + 1.4 * math.sin(19 * u + x)) * math.sin(math.pi * min(1, .06 + .94 * u)) ** .3), 20, 5, 'Snow', size=(w, 11))      # snow on the sill outside
def ceiling(name, x0, x1, y0, y1, nx, ny, gone, hang, wet, seed):
    m = Model(name); r = random.Random(seed); w = (x1 - x0) / nx; d = (y1 - y0 - 12) / ny
    for i in range(nx):
        for j in range(ny):
            if (i, j) in gone or (i, j) == hang: continue
            x, y, t = x0 + i * w, y0 + 6 + j * d, r.uniform(.72, 1.0); q = (i, j) in wet; k = (t, t * (.80 if q else .99), t * (.55 if q else .95)); sag = r.uniform(0, .5) + 1.6 * q
            m.sheet(lambda u, v: (x + u * w, y + (1 - v) * d, H + .8 - sag * math.sin(math.pi * u) * math.sin(math.pi * v)), 4 if q else 1, 4 if q else 1, 'Acoustic', k, size=(61, 61))
    for j in range(ny + 1): y = y0 + 6 + j * d; m.box((x0, y - 1.2, H - .4), (x1, y + 1.2, H + .3), 'Enamel', (.80, .80, .74), .12); m.box((x0, y - .15, H), (x1, y + .15, H + 4), 'Steel', (.5, .5, .5), 0)
    for i in range(nx + 1): x = x0 + i * w; m.box((x - 1.2, y0 + 6, H - .3), (x + 1.2, y1 - 6, H + .2), 'Enamel', (.80, .80, .74), .12)
    for y, a in ((y0, 7), (y1, -7)): p, q = sorted((y, y + a)); m.box((x0, p, H - .8), (x1, q, H + .2), 'Enamel', (.76, .76, .70), .2)
    m.at((x0 + hang[0] * w + 1, y0 + 7 + hang[1] * d, H), (0, 58, 3)); m.box((0, 0, -1.6), (w - 3, d - 3, 0), 'Acoustic', (.86, .84, .76), .3); m.at()
    m.box((x0, y0, H + 24), (x1, y1, H + 26), 'Plain', (.05, .05, .05), 0)
    for f, q, t in ((.3, 5, STEEL), (.37, 3, (.42, .22, .12)), (.7, 8, (.5, .5, .46))): m.tube([(x0, lin(y0, y1, f), H + 14), (x1, lin(y0, y1, f), H + 14)], q, 'Plain', t, seg=10)
    return m
def ward():
    m = Model('Ward_Room'); X, Y = 500, 330
    m.sheet(lambda u, v: (lin(-X - 12, X + 12, u), lin(-Y - 12, Y + 12, v), 0), 10, 7, 'Lino', size=(1024, 684), smooth=False)
    side(m, -Y, -1, -X, X, [(350, 100)]); wins = [(x, 120, 92, 264) for x in (-380, -140, 100, 340)]; side(m, Y, 1, -X, X, [], wins); end(m, -X, -1, -Y, Y); end(m, X, 1, -Y, Y)
    for x, w, a, b in wins: sash(m, x, w, a, b, Y, (178,))
    # what there is behind every bed: a duct with sockets and taps for air, and a lamp that nobody will switch on again
    for x in (-380, -140, 100, 340):
        m.box((x - 58, Y - 6, 67), (x + 58, Y - 1.4, 86), 'Enamel', (.62, .66, .62), .8, along=0)
        for i, q in enumerate((-46, -34, -22, 24, 36, 48)): m.box((x + q - 4, Y - 7, 72), (x + q + 4, Y - 5.8, 80), 'Plain', WHITE if i < 4 else (.10, .10, .11), .4); [m.box((x + q + k - .5, Y - 7.3, 75), (x + q + k + .5, Y - 6.9, 77), 'Plain', DARK, 0) for k in (-1.6, 1.6)]
    # the dark passage behind the doorway
    for a, b in (((200, -415, 0), (212, -342, 300)), ((488, -415, 0), (500, -342, 300)), ((200, -425, 0), (500, -415, 300)), ((200, -425, 284), (500, -342, 292)), ((200, -425, -8), (500, -342, 0))): m.box(a, b, 'Paint', (.10, .12, .11), 0)
    # a tannoy above the door
    m.box((331, -Y, 231), (369, -Y + 13, 258), 'Enamel', (.66, .67, .62), 1.6, seg=3); m.at((350, -Y + 13, 244.5), (-90, 0, 0)); m.lathe([[11, -.4], [11, 1], [10, 1.6], [9.4, .6], [.1, .3]], 'Plain', DARK, seg=26, cap=False); m.at(); [m.box((341, -Y + 13.4, 237.5 + 2.6 * i), (359, -Y + 14.6, 238.6 + 2.6 * i), 'Steel', (.4, .4, .4), .2) for i in range(6)]
    m.box((410, -Y, 117), (418, -Y + 1.2, 129), 'Plain', WHITE, .4); m.box((412, -Y + 1, 120), (416, -Y + 1.9, 126), 'Plain', (.6, .6, .56), .3)
    ceiling('Ward_RoomCeiling', -X, X, -Y, Y, 16, 11, {(6, 6), (12, 3), (12, 4), (2, 2)}, (7, 6), {(5, 7), (6, 7), (11, 3), (13, 4), (3, 9), (9, 1)}, 21); return m
def tracks_hall():
    m = Model('Ward_Passage'); x0, x1, y0, y1 = -60, 1688, -2120, -1880; south, north = [(910, 100), (1380, 100)], [(230, 100), (1130, 100)]
    m.sheet(lambda u, v: (lin(x0 - 12, x1 + 12, u), lin(y0 - 12, y1 + 12, v), 0), 18, 3, 'Lino', size=(1772, 264), smooth=False)
    side(m, y0, -1, x0, x1, south); side(m, y1, 1, x0, x1, north, [(640, 160, 92, 220)]); end(m, x0, -1, y0, y1); end(m, x1, 1, y0, y1, [(-2083, -1917, 0, 212)])
    for a, b, z0, z1 in ((-2090, -2081, 0, 216), (-1919, -1910, 0, 216), (-2090, -1910, 209, 219)): m.box((x1 - 4, a, z0), (x1 + 15, b, z1), 'Enamel', TRIM, 1)
    m.box((x1 + 40, -2110, -6), (x1 + 44, -1890, 260), 'Plain', (.006, .007, .008), 0)
    for y, s, doors in ((y0, -1, south), (y1, 1, north)):
        for x, w in doors: a, b = sorted((y + s * 13, y + s * 15)); m.box((x - 56, a, -4), (x + 56, b, 222), 'Plain', (.006, .007, .008), 0)
    # the window has burst; what is left of it stands in the frame
    sash(m, 640, 160, 92, 220, y1, (), True); y = y1 + 4
    for P in ([(563, 217), (638, 217), (638, 209), (621, 204), (607, 211), (590, 197), (576, 203), (563, 186)], [(642, 217), (717, 217), (717, 199), (701, 206), (684, 196), (660, 211), (642, 206)], [(563, 92), (563, 150), (571, 139), (580, 108), (592, 97), (600, 92)], [(717, 92), (717, 138), (709, 126), (704, 104), (694, 92)], [(638, 92), (638, 116), (629, 101), (622, 92)]):
        m.add([(x, y, z) for x, z in P], [list(range(len(P)))], 'Frost', uv=[[((x - 560) / 100, (z - 92) / 100) for x, z in P]]); [m.tube([(P[i][0], y, P[i][1]), (P[(i + 1) % len(P)][0], y, P[(i + 1) % len(P)][1])], .14, 'Plain', (.70, .80, .82), seg=4) for i in range(len(P))]
    ceiling('Ward_PassageCeiling', x0, x1, y0, y1, 29, 4, {(6, 2), (7, 2), (13, 0), (22, 3)}, (8, 1), {(7, 1), (9, 3), (10, 3), (12, 0), (17, 1), (23, 3)}, 22); return m

# ---------------------------------------------------------------- lamps, board, clock
def tube_lamp():
    """The housing of a strip light under the ceiling; zero is the middle of its back. Its two tubes are glowing props of the intro."""
    m = Model('Ward_Strip'); m.box((-63, -11, -4), (63, 11, 0), 'Enamel', (.75, .75, .70), .5); m.extrude([(-10.6, -4), (10.6, -4), (4, -5.6), (-4, -5.6)], 0, -60, 60, 'Enamel', (.82, .82, .78), smooth=False)
    for s in (-1, 1): [m.box((s * 61 - 1.6, y - 1.8, -9.4), (s * 61 + 1.6, y + 1.8, -3.6), 'Plain', WHITE, .4) for y in (-6, 6)]
    for a in (-31, 0, 31): [m.box((a - 1, y - .3, -9.6), (a + 1, y + .3, -4), 'Steel', (.6, .6, .6), 0) for y in (-8.6, 8.6)]
    n = Model('Ward_StripDead'); put_ = lambda y: n.tube([(-59, y, -7), (59, y, -7)], 1.5, 'Plain', (.50, .52, .50), seg=10)
    n.box((-63, -11, -4), (63, 11, 0), 'Enamel', (.70, .70, .65), .5); n.extrude([(-10.6, -4), (10.6, -4), (4, -5.6), (-4, -5.6)], 0, -60, 60, 'Enamel', (.6, .6, .56), smooth=False); put_(-6); [n.box((s * 61 - 1.6, y - 1.8, -9.4), (s * 61 + 1.6, y + 1.8, -3.6), 'Plain', WHITE, .4) for s in (-1, 1) for y in (-6, 6)]
    b = Model('Ward_Battery'); b.box((-13, -6, -3), (13, 6, 0), 'Enamel', (.62, .62, .56), .8); [b.box((x - .4, -5.4, -7.4), (x + .4, 5.4, -3), 'Steel', (.5, .5, .5), .1) for x in (-10.5, -3.5, 3.5, 10.5)]      # the lamp that comes on when the power goes
def round_off(P, n=2):
    for _ in range(n): P = [P[0]] + [tuple(a + (b - a) * t for a, b in zip(p, q)) for p, q in zip(P, P[1:]) for t in (.25, .75)] + [P[-1]] if len(P) > 2 else P
    return P
def written(m, lines, at, wide, tint):      # with a felt pen on a wall that faces +y: right for the reader is +x
    m.M = Matrix.Translation(at) @ Matrix.Diagonal((1, .10, 1, 1))
    for i, L in enumerate(lines): m.tube([(x, .35 * i % 1, z) for x, z in round_off(L)], wide / 2, 'Plain', tint, seg=8)
    m.at()
def board():
    J = json.load(open(os.path.join(HERE, '..', '..', 'data', 'intro_hospital.json'), encoding='utf-8')); S = [p for p in J['props'] if p.get('shape') == 'strokes']
    m = Model('Ward_Board'); x, y = -190, -330       # placed at zero: everything has the numbers of the room
    m.box((x - 100, y, 113), (x + 100, y + 2.4, 211), 'Enamel', (.74, .76, .74), .1)
    for a, b, z0, z1 in ((-103, -99, 110, 214), (99, 103, 110, 214), (-103, 103, 110, 114), (-103, 103, 210, 214)): m.box((x + a, y, z0), (x + b, y + 4, z1), 'Steel', (.75, .75, .75), .6)
    m.box((x - 60, y, 106.5), (x + 60, y + 11, 108), 'Steel', (.7, .7, .7), .3); m.box((x - 60, y + 10, 106.5), (x + 60, y + 11, 110), 'Steel', (.7, .7, .7), .3)
    for q, c in ((-215, (.02, .03, .14)), (-168, (.30, .02, .02))): m.tube([(q - 6, y + 7, 109), (q + 3, y + 7.4, 109)], .8, 'Plain', WHITE, seg=10); m.tube([(q + 3, y + 7.4, 109), (q + 6.4, y + 7.5, 109)], .85, 'Plain', c, seg=10)
    m.box((x + 36, y + 4.6, 108.1), (x + 50, y + 9.4, 111), 'Wool', (.10, .11, .16), .6)      # the sponge
    for s in S[:3]: written(m, s['lines'], (s['at'][0], y + 2.55, s['at'][2]), s['wide'], (.35, .02, .02) if s['color'][0] > .1 else (.012, .016, .07))
    c = Model('Ward_Clock'); c.at((0, 0, 0), (-90, 0, 0)); c.lathe([[17, 0], [18.6, .6], [19, 2.4], [18.4, 4.6], [17.2, 5], [16.6, 4.2]], 'Plain', (.05, .05, .05), seg=44, cap=False); c.lathe([[17.4, 1.6], [.1, 1.6]], 'Enamel', (.84, .84, .78), seg=44, cap=False); c.at()
    P = S[3]['lines']
    for i in range(60): t = i * math.pi / 30; r0 = 15.2 if i % 5 else 13.6; c.at((0, 1.75, 0), (0, math.degrees(t), 0)); c.box((-.45 if i % 5 == 0 else -.14, 0, r0), (.45 if i % 5 == 0 else .14, .12, 16), 'Plain', (.02, .02, .02), 0)
    c.at()
    for (a, b), w, d in ((P[0], 1.0, 2.3), (P[1], .7, 2.7)): g = math.degrees(math.atan2(b[0], b[1])); L = math.hypot(*b); c.at((0, d, 0), (0, g, 0)); c.box((-w, 0, -2.6), (w, .2, L), 'Plain', (.02, .02, .02), .05)
    c.at((0, 2.2, 0), (-90, 0, 0)); c.lathe([[1.3, 0], [1.3, .9], [.4, 1.1]], 'Plain', (.02, .02, .02), seg=14); c.at()
    c.at((0, 0, 0), (-90, 0, 0)); c.lathe([[17, 4.4], [9, 4.9], [.1, 5.1]], 'Glass', seg=30, cap=False); c.at()

# ---------------------------------------------------------------- the player's bed, small things
def my_bed():
    """Seen by the one who lies in it: legs under a blanket. Nothing of it may reach the eye at y 10 to 28, 5 above the mattress."""
    m = W.bed('Ward_BedMine', seed=3, thrown=False); ph = np.random.default_rng(8).uniform(0, 6.28, 8)
    def cover(u, v):
        x, y = lin(-62, 62, u), lin(-90, -8 + 5 * math.sin(3 * u + ph[0]), v); e = max(0, abs(x) - 44); leg = lambda c, w: math.exp(-((x - c) / w) ** 2)
        body = 13 * max(leg(-12 + 3 * math.sin(.03 * y), 10), leg(12 + 2 * v, 10)) * (1 - .35 * v) + 7 * math.exp(-((y + 78) / 9) ** 2) * max(leg(-12, 8), leg(13, 8)); z = 62.6 + body + 1.0 * math.sin(.11 * x + .07 * y + ph[1]) + .8 * math.sin(.05 * x - .19 * y + ph[2]) + 1.4 * abs(math.sin(.045 * x + .06 * y + ph[3])) ** 3
        if e > 0: return (math.copysign(45.2 + 1.8 * math.sin(.10 * y + ph[4]) * min(1, e / 10) + 1.4 * min(1, e / 4), x), y, 63.4 + 1.2 * math.sin(.07 * y + ph[5]) - e * 1.25)
        return (x, y, max(62.3, z))
    m.sheet(cover, 64, 44, 'Wool', (.24, .30, .36), size=(124, 84)); m.sheet(lambda u, v: tuple(np.array(cover(u, .95 + .05 * v)) + np.array([0, .8 * v, .5])), 64, 3, 'Wool', (.62, .62, .56), size=(124, 6))
def suitcase():
    m = Model('Ward_Suitcase'); c = (.15, .07, .035); m.box((-24, -16, 0), (24, 16, 6.6), 'Vinyl', c, 1.6, seg=3); m.box((-24, -16, 7), (24, 16, 13.6), 'Vinyl', c, 1.6, seg=3); m.box((-24.3, -16.3, 6.4), (24.3, 16.3, 7.2), 'Steel', (.5, .42, .28), .2)
    for x in (-14, 14): m.box((x - 1.6, -16.5, -.1), (x + 1.6, 16.5, 13.9), 'Vinyl', (.08, .035, .02), .3); m.box((x - 2.2, -17.2, 5.4), (x + 2.2, -16.2, 9), 'Chrome', bevel=.3)
    m.tube(curve([(-7, -16.4, 7), (-6.4, -19.6, 7), (0, -20.4, 7), (6.4, -19.6, 7), (7, -16.4, 7)], 4), .9, 'Vinyl', (.08, .035, .02), seg=8); m.sheet(lambda u, v: (lin(-4, 13, u), -16.2 - 1.6 * math.sin(math.pi * v), 7.4 - 6 * v), 8, 4, 'Wool', (.40, .42, .44))
def ledger():
    """Agnes's book in two halves that turn at the fold, so that she can shut it. Together they are the open book of the room after this."""
    for s, k, name in ((-1, 'left', 'Ward_LedgerLeft'), (1, 'right', 'Ward_LedgerRight')):
        m = Model(name); a, b = sorted((s * .2, s * 19)); m.box((-14, a, -1.1), (14, b, -.7), 'Vinyl', (.6, .8, .8), .15)
        if s > 0: m.box((-14, -1.2, -1.6), (14, 1.2, -1.12), 'Vinyl', (.6, .8, .8), .2)
        n = 10; g = lambda t: 1.7 * math.sin(math.pi * min(1, t * 1.15 + .05)) ** .7 * (1 - .55 * t); th = 1.4 if s < 0 else .9
        V = [(x, s * 18 * i / n, -.6 + (g(i / n) + th * .4) * (1 if i else .15)) for i in range(n + 1) for x in (-13.4, 13.4)]; u0, v0, u1, v1 = SPOT[k]; uv = lambda i, j: (lin(u0, u1, 1 - i / n) if s < 0 else lin(u0, u1, i / n), v1 if j else v0)
        m.add(V, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)], 'Ward', uv=[[uv(i, 0), uv(i, 1), uv(i + 1, 1), uv(i + 1, 0)] for i in range(n)], smooth=True)
        for x in (-13.4, 13.4): m.add([(x, s * 18 * i / n, z) for i in range(n + 1) for z in (-.7, V[2 * i][2] - .02)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], 'Plain', (.70, .66, .54))
        m.add([(-13.4, s * 18, -.7), (13.4, s * 18, -.7), (13.4, s * 18, V[-1][2]), (-13.4, s * 18, V[-1][2])], [[0, 1, 2, 3]], 'Plain', (.70, .66, .54))

# ---------------------------------------------------------------- what the storm and the feet have left
def field(m, xs, ys, h, kind, tints, low=.05):
    """A skin of snow over a grid. kind(x, y): which of the tints a corner has; a face takes the lowest of its four."""
    P = [[(x, y, h(x, y)) for y in ys] for x in xs]; by = {}
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]
            if max(p[2] for p in q) > low: by.setdefault(min(kind(x, y) for x, y, _ in q), []).append(((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))
    for k, F in by.items():
        ids = {}; [ids.setdefault(v, len(ids)) for f in F for v in f]; m.add([P[i][j] for i, j in ids], [[ids[v] for v in f] for f in F], 'Snow', tints[k], smooth=True, shift=(0, 0))
def sole(u, v):      # inside a shoe print? u along the foot, v across
    return (((u - 5.5) / 8) ** 2 + (v / 5) ** 2 < 1) or (abs(u + 2.5) < 5 and abs(v) < 3.2) or (((u + 9.5) / 4.7) ** 2 + (v / 3.9) ** 2 < 1)
def trail():
    J = json.load(open(os.path.join(HERE, '..', '..', 'data', 'intro_hospital.json'), encoding='utf-8')); shoes = [(p['at'][0], p['at'][1], math.radians(p['rot'][1])) for p in J['props'] if p.get('kit', '').startswith('shoe')]
    m = Model('Ward_Trail'); RUTS = (-2026, -2003); n2 = lambda x, y, s: math.sin(x * .11 * s + y * .07) * math.sin(y * .13 * s - x * .05 + 1.3) + .5 * math.sin(x * .31 * s + 2) * math.sin(y * .37 * s + x * .11)
    top = lambda x: -1975 + 5 * math.sin(x * .061) + 4 * math.sin(x * .147 + 1) + 2.4 * math.sin(x * .33 + 2) + 1.2 * math.sin(x * .81); bot = lambda x: -2041 + 5 * math.sin(x * .053 + 3) + 4 * math.sin(x * .131 + 4) + 2.4 * math.sin(x * .37) + 1.2 * math.sin(x * .77 + 1)
    rut = lambda x, y: min(abs(y - r) for r in RUTS)
    near = {}; [near.setdefault(int(s[0] // 60), []).append(s) for s in shoes]
    def step_(x, y):
        for k in (-1, 0, 1):
            for a, b, t in near.get(int(x // 60) + k, ()):
                u, v = (x - a) * math.cos(t) + (y - b) * math.sin(t), -(x - a) * math.sin(t) + (y - b) * math.cos(t)
                if abs(u) < 15 and sole(u, v): return True
        return False
    def h(x, y):
        e = min(top(x) - y, y - bot(x), (x - 180) * .8, (1690 - x)); base = 2.3 * (1 - math.exp(-max(0, e) / 3.2)) + .28 * n2(x, y, 1) + .16 * n2(x, y, 3) if e > 0 else -.4
        if e <= 0: return -.4
        r = rut(x, y); base = min(base, .45 + .1 * n2(x, y, 4)) if r < 1.7 else base + .7 * math.exp(-((r - 2.6) / 1.1) ** 2)
        return min(base, .75 + .06 * n2(x, y, 5)) if step_(x, y) else base
    across = lambda d: sorted([y for y in np.arange(-2054, -1960, d) if min(abs(y - q) for q in RUTS) > 2.2 + d * .3] + [q + k for q in RUTS for k in (-2.2, -1.5, 0, 1.5, 2.2)])      # so that the wheels cut clean lines
    kind = lambda x, y: 1 if rut(x, y) < 1.7 or step_(x, y) else 0; T = [(.94, .95, .97), (.50, .55, .63)]
    field(m, list(np.arange(178, 560.1, 1.7)), across(1.7), h, kind, T); field(m, list(np.arange(560, 1688.1, 4.0)), across(4.0), h, kind, T)
    for a, b, t in shoes:      # the bars of the soles
        if a > 560: continue
        m.at((a, b, .7), (0, 0, math.degrees(t))); [m.box((u - .5, -w, 0), (u + .5, w, .55), 'Snow', (.30, .34, .42), .15, 1) for u, w in ((10.5, 2.5), (8, 3.6), (5.5, 4), (3, 3.7), (.5, 3), (-7.6, 2.7), (-10, 2.9), (-12.2, 2))]
    m.at(); r = random.Random(3)
    for i in range(110):       # crumbs that fell off wheels and boots
        x = r.uniform(185, 1250); y = r.choice((top(x) + abs(r.gauss(2, 7)), bot(x) - abs(r.gauss(2, 7)))); q = r.uniform(.3, 1.0) ** 1.5 * 1.5; m.at((x, y, q * .3), (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 360))); m.sheet(lambda u, v: tuple(c * q * (1 + .12 * math.sin(9 * u + 5 * v + i)) for c in (1.5 * math.cos(6.2832 * u) * math.sin(math.pi * v), math.sin(6.2832 * u) * math.sin(math.pi * v), .6 * math.cos(math.pi * v))), 7, 4, 'Snow', (.9, .92, .95))
    m.at()
def bare():
    """Wet prints of somebody without shoes, left foot and right foot; they come back towards the camera."""
    J = json.load(open(os.path.join(HERE, '..', '..', 'data', 'intro_hospital.json'), encoding='utf-8')); m = Model('Ward_Bare'); wet = (.10, .12, .13); r = random.Random(6)
    out = curve([(-13, 0), (-11.6, 2.9), (-7, 2.9), (-2, 1.6), (3, 3.2), (7.4, 4.6), (9, 2.6), (9.2, -1), (8, -4.4), (4, -4.8), (0, -3.4), (-5, -2.9), (-11, -3.2), (-13, 0)], 4)[:-1]
    for i, p in enumerate(q for q in J['props'] if q.get('kit') == 'bare'):
        s = 1 if i % 2 else -1; m.at((p['at'][0], p['at'][1], 0), (0, 0, p['rot'][1])); f = lambda P, z=.32: m.add([(sum(a for a, _ in P) / len(P), sum(b for _, b in P) / len(P) * s, z)] + [(a, b * s, .06) for a, b in P] + [(sum(q_ for q_, _ in P) / len(P) * .12 + a * .88, (sum(q_ for _, q_ in P) / len(P) * .12 + b * .88) * s, z) for a, b in P], [[0, len(P) + 1 + k, len(P) + 1 + (k + 1) % len(P)] for k in range(len(P))] + [[1 + k, 1 + (k + 1) % len(P), len(P) + 1 + (k + 1) % len(P), len(P) + 1 + k] for k in range(len(P))], 'Lino', wet, smooth=True)
        f(out); [f([(x + a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(0, 6.2832, 13)[:-1]]) for x, y, a, b in ((12.2, -3, 1.9, 1.75), (12.9, .5, 1.45, 1.25), (12.1, 3.0, 1.25, 1.1), (10.9, 5.0, 1.1, 1.0), (9.0, 6.4, .95, .9))]
        for _ in range(4): x, y, q = r.uniform(-16, 18), r.choice((-1, 1)) * r.uniform(7, 13), r.uniform(.3, .9); f([(x + q * math.cos(t), y + q * math.sin(t)) for t in np.linspace(0, 6.2832, 9)[:-1]], .2)
    m.at()
def blown():
    """The snow below the burst window, and on its sill."""
    m = Model('Ward_Blown'); y1 = -1880; n = lambda x, y: math.sin(x * .09 + 1) * math.sin(y * .11) + .5 * math.sin(x * .21 + y * .16) + .25 * math.sin(x * .47 - y * .39)
    B = [(646, -1880, 66, 40, 36), (604, -1888, 74, 46, 27), (694, -1884, 72, 44, 23), (548, -1888, 60, 36, 11), (640, -1922, 104, 40, 9), (742, -1890, 54, 32, 10), (590, -1944, 60, 24, 4)]
    def h(x, y): q = max(z * max(0, 1 - ((x - a) / u) ** 2 - ((y - b) / v) ** 2) for a, b, u, v, z in B); return q * .95 + min(1, q / 5) * (2.2 * n(x, y) + 1.1 * math.sin(.2 * (x + 1.7 * y) + 2 * math.sin(x * .05))) if q > 0 else -.4
    field(m, list(np.arange(500, 786, 4.5)), list(np.arange(-1964, y1 + .1, 4.2)) + [y1], h, lambda x, y: 0, [(.94, .95, .97)], .02)
    m.sheet(lambda u, v: (lin(560, 720, u), lin(y1 - 8.6, y1 + 12, v), 92.2 + (3.2 + 2.2 * math.sin(9 * u) + 1.2 * math.sin(23 * u + 4 * v)) * math.sin(math.pi * min(1, .04 + .92 * v)) ** .5 + 5 * v), 40, 8, 'Snow', size=(160, 20)); r = random.Random(5)
    for i in range(22): x, y, s, t = r.gauss(640, 60), -1930 - abs(r.gauss(0, 26)), r.uniform(1, 5), r.uniform(0, 6.3); m.add([(x + s * math.cos(t), y + s * math.sin(t), .3), (x + s * math.cos(t + 2.2), y + s * math.sin(t + 2.2), .3), (x + s * .8 * math.cos(t + 4), y + s * .8 * math.sin(t + 4), .3 + .6 * r.random())], [[0, 1, 2]], 'Glass')

def models():
    W.stand_('Ward_StandBare', pump=False); ward(); tracks_hall(); tube_lamp(); board(); my_bed(); suitcase(); ledger(); trail(); bare(); blown(); W.rail('Ward_RailMid', 250); W.door('Ward_Door408', number='room1'); W.door('Ward_Door410', number='room2'); W.door('Ward_Door409', number='room4')

# ---------------------------------------------------------------- where it stands, and when
def props(J):
    old = J['props']; out = []
    if not PLACED: W.build()
    def p(name, x, y, z=0, yaw=0, **k): out.append({**({'id': k.pop('id')} if 'id' in k else {}), 'shape': 'model', 'mesh': '@' + name, 'at': [round(float(v), 2) for v in (x, y, z)], **({'rot': [0, yaw, 0]} if yaw else {}), **k})
    def lit(i, x, y, **k):       # the glowing tubes of the old strip number i, with its levels, flicker and phase
        q = {a: b for a, b in old[i].items() if a in ('color', 'glow', 'levels', 'flicker', 'phase', 'on', 'off')}; out.extend({'shape': 'cylinder', 'at': [x, y + s * 6, H - 7], 'size': [3.2, 3.2, 118], 'rot': [90, 0, 0], **q} for s in (-1, 1))
    assert old[70]['glow'] and old[361]['glow'] and old[431]['id'] == 'cover' and old[369]['glow'], 'the plain set has changed: check the numbers here'
    # ---- the ward
    for n in ('Room', 'RoomCeiling', 'Board'): p('Ward_' + n, 0, 0)
    p('Ward_Clock', -46, -330, 182); p('Ward_BedMine', -140, 210); p('Ward_Bed', -380, 210); p('Ward_BedB', 100, 210); p('Ward_Bed', 340, 210)
    for x in (-260, -20, 220): p('Ward_Locker', x, 300, 0, 180)
    for i, x, y in ((46, 196, 232), (47, -262, 215)): p('Ward_Rail', x, y, 222, 90, swing=old[i]['swing'])
    p('Ward_Sheet1', 60, 20, 0, 24); p('Ward_Sheet2', -60, -60, 0, -40); p('Ward_Sheet3', -210, -130, 0, 70); p('Ward_Linen', 165, -40, 0, 35); p('Ward_Suitcase', -30, -190, 0, 30)
    p('Ward_Wheelchair', 290, -150, 0, 138); p('Blanket', 290, -150, 0, 138); p('Ward_StandBare', -92, 172, 0, 28.6); hook = [-103, 192.2, 187]
    out.append({**old[56], 'at': hook}); out.append({'shape': 'model', 'mesh': '@Drip_Bag', 'at': [0, 0, 0], 'in': 'bag'})
    p('Ward_Strip', -260, 120, H - .4); lit(70, -260, 120); p('Ward_Strip', -180, -160, H - .4); lit(72, -180, -160); p('Ward_StripDead', 240, 0, H - .4)
    p('Ward_Radiator', 160, -330); p('Ward_Evac', 262, -330, 122); p('Ward_Chair', 452, -306, 0, 0); p('Ward_Hamper', 462, -40, 0, 84); p('Ward_Oxygen', 474, 60, 0, 170); p('Ward_Slipper', 20, 96, 0, 200); p('Ward_Slipper', 44, 60, 0, 120)
    # ---- the corridor of the tracks
    for n in ('Passage', 'PassageCeiling', 'Trail', 'Blown'): p('Ward_' + n, 0, 0)
    p('Ward_Bare', 0, 0, on=old[345]['on']); p('Ward_Doors', 1694, -2000); p('Ward_Bed', 1010, -1934, 0, 84); p('Ward_Sheet1', 400, -2070, 0, 24)
    p('Ward_Door408', 910 + 48, -2125, 0, 180); p('Ward_Door410', 1380 + 48, -2125, 2.8, 180); p('Ward_Door409', 230 - 48, -1875); p('Ward_DoorShut', 1130 - 48, -1875)
    for n, x in (('Long', 150), ('Long', 565), ('Mid', 1145), ('Mid', 1560)): p('Ward_Rail' + n, x, -2120, 92)
    for n, x in (('Short', 92), ('Mid', 412), ('Mid', 900), ('Long', 1430)): p('Ward_Rail' + n, x, -1880, 92, 180)
    for x, y, a in ((910, -2120, 0), (230, -1880, 180), (1130, -1880, 180)): p('Ward_CallDead', x, y, 233, a)
    p('Ward_CallDead', 1380, -2120, 231, off=old[367]['off']); p('Ward_CallLamp', 1380, -2120, 231, on=old[368]['on'])
    p('Ward_Evac', 420, -2120, 122); p('Ward_Quiet', 1010, -2120, 150); p('Ward_Way', 1640, -2000, 238); p('Ward_Extinguisher', 1262, -2112, 60, 90); p('Ward_Chair', 1240, -1904, 0, 178); p('Ward_Chair', 1292, -1904, 0, 184)
    for x, tubes, spare in ((470, (357,), None), (1130, (359, 361), 362), (1540, (364,), 365)):
        p('Ward_Strip', x, -2000, H - .4); [lit(i, x, -2000) for i in tubes]
        if spare: p('Ward_Battery', x + 84, -2000, H - .4); out.append({**old[spare], 'at': [x + 84, -2000, H - 5], 'size': [22, 9, 3.6]})
    # light under the door of the empty room, and what walks there
    out.append({**old[369], 'at': [1380, -2128, 2.1], 'size': [96, 2, 3.2]})
    for q in old[370:372]: move = lambda a: [a[0], -2124.4, 1.9]; out.append({**q, 'at': move(q['at']), 'size': [9, 1.6, 3.4], 'keys': [{**k, 'at': move(k['at'])} for k in q['keys']]})
    # ---- the corridor of the five doorways, as it is played afterwards
    for q in PLACED:
        n = q['model']; i = q.get('id')
        if n == 'People': continue
        k = {**({'id': i} if i else {}), 'shape': 'model', 'mesh': '@' + n, 'at': q['at'], **({'rot': q.get('rot') or [0, q['yaw'], 0]} if q.get('rot') or q['yaw'] else {})}
        if i in ('torch', 'call_lamp'): k['on'] = 'ring'
        if i == 'drip_bag': k['swing'] = old[456]['swing']
        if i == 'ledger':
            out.append({**k, 'mesh': '@Ward_LedgerRight', 'on': 'ring'}); out.append({**k, 'id': 'cover', 'mesh': '@Ward_LedgerLeft', 'on': 'ring', 'keys': old[431]['keys']}); continue
        out.append(k)
    return out
