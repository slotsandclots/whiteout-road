"""The lobby of 212 Alder Street, Carrow: ten stories, built 1930, repaired cheaply since, and held by the people who live in it now. x 0 (street) to 900 (elevator, stairs),
y -350 to 350, 340 high; centimetres. python lobby.py look cam0,cam1   pictures into <work>/out/lobby_<picture>.jpg
What stands before the windows is their own furniture, carried down ten flights. The wardrobe on the four wheels is the gate: one person can roll it before the door ("gate").
Three lights: the lamp of the watch, white; the stairs, amber, where the people are; the street, blue."""
from stopkit import *
import subprocess, cottage
from funeral import put as inside
from library import cushion, armchairs, SAGE
from farmhouse import shade, chairs as farm_chairs, boots as farm_boots, cloth, split, fewer, lantern
from motel import radiator, waited
from school_gym import chair as gym_chair
from wedding import folding_chair
from pharmacy import steps
from lobby_signs import SPOT
kit.PRINTS = PRINTS = tuple(dict.fromkeys((*kit.PRINTS, 'Carrow'))); kit.SIZE.update({'Terrazzo': 120, 'Wallcoat': 240})
NAME, EVENTS = 'lobby', []
L, W, H, T = 900, 350, 340, 14
OUT = (-T, -W - T, L + 700, W + T)
DOOR, WINS = (-80, 80, 0, 225), [(-310, -130, 60, 270), (130, 310, 60, 270)]
LIFT, STAIR = (-180, -80, 0, 214), (24, 190, 0, 262)
GLOWS = {'LobbyLamp': ((.86, 1.0, .88), 5.0), 'LobbyFlame': ((1.0, .60, .22), 40.0)}
GREEN, DEEP, BRASS, IRON, DARK = (.075, .165, .125), (.022, .030, .027), (.62, .46, .22), (.10, .10, .10), (.022, .022, .024)
CREAM, WALNUT, OAK = (.98, .93, .78), (.74, .56, .44), (1.25, 1.02, .78)
def CP(m, c, k): m.card(c, 'Carrow', SPOT[k])
def onback(m, x, y, z, w, h, k): CP(m, [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)], k)       # read looking to +x; y, z its middle
def onfront(m, x, y, z, w, h, k): CP(m, [(x, y + w / 2, z - h / 2), (x, y - w / 2, z - h / 2), (x, y - w / 2, z + h / 2), (x, y + w / 2, z + h / 2)], k)      # read looking to -x
def onside(m, s, x, y, z, w, h, k): a, b = (x - w / 2, x + w / 2) if s < 0 else (x + w / 2, x - w / 2); CP(m, [(a, y, z - h / 2), (b, y, z - h / 2), (b, y, z + h / 2), (a, y, z + h / 2)], k)      # s -1: read looking to -y
def lying(m, x, y, z, w, h, k, yaw=0): c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); CP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)       # its top to +x before it is turned
def turn(x, y, z, rx=0, ry=0, rz=0): return Matrix.Translation((x, y, z)) @ R((rx, ry, rz)).to_4x4()
def stood(name, src, M): m = Model(name); inside(m, src, M); return m       # another model, tipped over
def ring(m, c, r, k, mat, t, seg=24, ax=2):
    o = [i for i in range(3) if i != ax]; P_ = []
    for a in np.linspace(0, 2 * math.pi, seg + 1)[:-1]: p = list(c); p[o[0]] += r * math.cos(a); p[o[1]] += r * math.sin(a); P_.append(tuple(p))
    m.tube(P_, k, mat, t, seg=6, closed=True)

# ---------------------------------------------------------------- the building
def shell():
    m = Model('Lobby_Shell'); q = 12.5
    for i in range(72):       # terrazzo, a dark border, brass strips between the fields
        for j in range(56):
            x, y = i * q, -W + j * q; e = min(x, L - q - x, y + W, W - q - y); c = (.30, .37, .33) if 36 < e < 61 else (1, .98, .92); m.add([(x, y, 0), (x + q, y, 0), (x + q, y + q, 0), (x, y + q, 0)], [[0, 1, 2, 3]], 'Terrazzo', c, shift=(0, 0))
    way = lambda x, y: math.exp(-((y - (0 if x < 200 else 107 * min(1, (x - 200) / 500))) / 60) ** 2)
    shade(m, 0, lambda x, y, z: (.42 + .58 * min(1, max(0, min(x, L - x, y + W, W - y)) / 46)) * (.80 + .26 * way(x, y) + .06 * math.sin(x * .023 + 1) * math.sin(y * .031)))
    for k in range(1, 9): m.box((100 * k - .3, -288, .02), (100 * k + .3, 288, .10), 'Steel', BRASS, 0)
    for k in range(-2, 3): m.box((62, 100 * k - .3, .02), (838, 100 * k + .3, .11), 'Steel', BRASS, 0)
    P_ = [(0, 999, 'Wallcoat', CREAM)]
    wall(m, 0, -T, 0, -W - T, W + T, H + 10, [DOOR, *WINS], 'Wallcoat', bands=P_); wall(m, 0, L, L + T, -W - T, W + T, H + 10, [LIFT, STAIR], 'Wallcoat', bands=P_)
    for a, b in ((-W - T, -W), (W, W + T)): wall(m, 1, a, b, 0, L, H + 10, [], 'Wallcoat', bands=P_)
    m.box((-T, -W - T, H), (L + T, W + T, H + 14), 'Wallcoat', (.86, .82, .70), 0)
    # green glass panels to 96, a brass strip on them; some are cracked, two are gone and show the old glue
    r = random.Random(8); gone = {('L', 5), ('B', 8)}
    def dado(key, ax, at, s, lo, hi, holes):
        n = max(1, round((hi - lo) / 58)); w = (hi - lo) / n; B = lambda a, b, d0, d1, z0, z1, *k, **kk: m.box((at + s * d0, a, z0) if ax == 0 else (a, at + s * d0, z0), (at + s * d1, b, z1) if ax == 0 else (b, at + s * d1, z1), *k, **kk)
        for i in range(n):
            a, b = lo + w * i, lo + w * (i + 1); hit = [h for h in holes if h[0] < b and h[1] > a]
            if hit: a, b = (a, hit[0][0]) if a < hit[0][0] else (hit[0][1], b)
            if b - a < 3 or (hit and hit[0][0] <= lo + w * i and hit[0][1] >= lo + w * (i + 1)): continue
            B(a, b, 0, 2.6, 0, 14, 'Enamel', DEEP, .5); k = r.uniform(.86, 1.12)
            if (key, i) in gone:
                for u, v in ((.22, .25), (.78, .22), (.5, .5), (.24, .78), (.76, .76)): c = a + (b - a) * u; z = 14 + 81 * v; p = [0, 0, z]; p[ax] = at + s * .05; p[1 - ax] = c; m.ball(p, (.5, 6, 6) if ax == 0 else (6, .5, 6), 'Plain', (.09, .065, .04), seg=12, rings=6)
            else: B(a + .15, b - .15, .2, 1.5, 14, 95, 'Enamel', tuple(c * k for c in GREEN), .35)
            B(a - .02, b + .02, 0, 2.4, 95, 98.6, 'Steel', tuple(c * .8 for c in BRASS), .5)
    dado('F', 0, 0, 1, -W, W, [(DOOR[0] - 12, DOOR[1] + 12), *[(-316, -124), (124, 316)]]); dado('B', 0, L, -1, -W, W, [(LIFT[0] - 22, LIFT[1] + 22), (STAIR[0] - 12, STAIR[1] + 12)]); dado('L', 1, -W, 1, 0, L, []); dado('R', 1, W, -1, 0, L, [])
    for a, b, c, d in WINS:
        for k in range(3): y0, y1 = a - 6 + 64 * k, a - 6 + 64 * (k + 1); m.box((0, y0 + .1, 0), (2.6, y1 - .1, 14), 'Enamel', DEEP, .5); m.box((.2, y0 + .15, 14), (1.5, y1 - .15, c - 5), 'Enamel', GREEN, .35)
        m.box((-T + 1, a - 9, c - 5), (7, b + 9, c), 'Terrazzo', (.62, .66, .60), .8)
        for y0, y1, z0, z1 in ((a - 5, a + .3, c, d + 5), (b - .3, b + 5, c, d + 5), (a, b, d - .3, d + 5)): m.box((-1, y0, z0), (2.2, y1, z1), 'Wallcoat', (.80, .76, .62), .6)
    # cornice in three steps, two beams, two pilasters on each side
    def step_(a, b, d, z0, z1, **k):
        for s in (-1, 1): m.box((0, s * W, z0), (L, s * (W - d), z1), 'Wallcoat', CREAM, .7)
        for x, s in ((0, 1), (L, -1)): m.box((x, -W, z0), (x + s * d, W, z1), 'Wallcoat', CREAM, .7)
    for d, z0, z1 in ((4, 306, 318), (9, 316, 329), (16, 327, H + 1)): step_(0, 0, d, z0, z1)
    for x in (300, 600):
        for w, z in ((26, 322), (19, 314)): m.box((x - w, -W, z), (x + w, W, H + 1), 'Wallcoat', (.90, .85, .71), .8)
        for s in (-1, 1): [m.box((x - w, s * W, 0), (x + w, s * (W - d), 316), 'Wallcoat', (.93, .88, .73), .8) for w, d in ((24, 7), (15, 11))]; m.box((x - 25, s * W, 0), (x + 25, s * (W - 13), 15), 'Enamel', DEEP, .8); [m.box((x - 25 + 4 * k, s * W, 290 + 6 * k), (x + 25 - 4 * k, s * (W - 13 - k), 296 + 6 * k), 'Steel', tuple(c * .8 for c in BRASS), .4) for k in range(3)]
    # frames of the doors: steps of dark glass and brass
    for (y0, y1, _, z1), x, s in ((DOOR, 0, 1), (LIFT, L, -1), (STAIR, L, -1)):
        for w, d in ((12, 2.4), (6, 4.6)):
            for a, b in ((y0 - w, y0 + .4), (y1 - .4, y1 + w)): m.box((x - .5 * s, a, 0), (x + d * s, b, z1 + w), 'Enamel', DEEP if w > 6 else (.045, .10, .078), .6)
            m.box((x - .5 * s, y0 - w, z1 - .4), (x + d * s, y1 + w, z1 + w), 'Enamel', DEEP if w > 6 else (.045, .10, .078), .6)
        for a, b in ((y0 - .3, y0 + 1.6), (y1 - 1.6, y1 + .3)): m.box((x + 1 * s, a, 0), (x - T * s, b, z1), 'Steel', tuple(c * .7 for c in BRASS), .3)
        m.box((x + 1 * s, y0, z1 - 1.6), (x - T * s, y1, z1 + .3), 'Steel', tuple(c * .7 for c in BRASS), .3)
    m.box((-T, DOOR[0], -.5), (1, DOOR[1], .5), 'Steel', tuple(c * .6 for c in BRASS), .2)

def elevator():
    """Stuck: two leaves, one half open, and a chair between them so that it stays so. In the cab: firewood that was furniture."""
    m = Model('Lobby_Elevator'); y0, y1, _, z1 = LIFT; x0 = L + T
    for a, b in (((x0, y0 - 30, -1), (x0 + 130, y1 + 30, .3)), ((x0 + 124, y0 - 30, 0), (x0 + 130, y1 + 30, 232)), ((x0, y0 - 34, 0), (x0 + 130, y0 - 26, 232)), ((x0, y1 + 26, 0), (x0 + 130, y1 + 34, 232)), ((x0, y0 - 34, 226), (x0 + 130, y1 + 34, 234))): m.box(a, b, 'Pine', (.30, .20, .15) if a[2] >= 0 else (.10, .09, .08), .3, along=2)
    m.tube([(x0 + 120, y0 - 18, 92), (x0 + 120, y1 + 18, 92)], 1.6, 'Steel', BRASS, seg=8); [m.tube([(x0 + 124, y, 92), (x0 + 119, y, 92)], 1, 'Steel', BRASS, seg=6) for y in (y0 - 8, y1 + 8)]
    m.box((L + 1, y0, -.6), (x0 + 2, y1, .4), 'Steel', (.45, .40, .30), .2)
    for a, b, x, t in ((y0 - 24, y0 + 26, L + 8.4, 1.0), (y1 - 25, y1 + 25, L + 5.2, .92)):       # leaves with a pattern of ribs
        m.box((x - 1.3, a, 1), (x + 1.3, b, z1 - .5), 'Enamel', (.115 * t, .19 * t, .155 * t), .4); [m.box((x - 1.9, a + 5 + 6.6 * k, 30 + 10 * abs(k - 3)), (x - 1.2, a + 7 + 6.6 * k, z1 - 12 - 10 * abs(k - 3)), 'Steel', tuple(c * .75 for c in BRASS), .25) for k in range(7)]; m.box((x - 1.8, a, 1), (x - 1.2, b, 24), 'Steel', (.40, .38, .33), .2)
    r = random.Random(4)
    for i in range(20): split(m, (x0 + 84 + r.uniform(-8, 12), y0 + 6 + 17 * (i % 5) + r.uniform(-3, 3), 7 + 10.5 * (i // 5)), (r.uniform(0, 90), r.uniform(-4, 4), r.uniform(-14, 14)), r.uniform(36, 48), r.uniform(6.5, 8.5), i)
    for i in range(9): m.at((x0 + 70 + r.uniform(-12, 12), y1 - 6 - 6 * (i % 3), 3 + 5.4 * (i // 3)), (0, r.uniform(-3, 3), r.uniform(-9, 9))); m.tube([(-22, 0, 0), (-8, 0, 0), (6, 0, 0), (22, 0, 0)], [1.3, 2.4, 1.7, 2.7], 'Wood', (1.2, 1, .9), seg=9); m.at()       # legs of tables
    d = Model('Lobby_Dial'); c = (y0 + y1) / 2; onback(d, L - 4.8, c, z1 + 39, 92, 48, 'dial'); d.box((L - 4.6, c - 47, z1 + 14), (L, c + 47, z1 + 16.5), 'Steel', BRASS, .4)
    d.tube([(L - 5.2, c + 46.5 * math.cos(a), z1 + 15.5 + 47.5 * math.sin(a)) for a in np.linspace(0, math.pi, 33)], .9, 'Steel', BRASS, seg=6); d.add([(L - 4.7, c + 46 * math.cos(a), z1 + 15.5 + 47 * math.sin(a)) for a in np.linspace(0, math.pi, 25)], [list(range(25))], 'Enamel', DEEP)
    a = math.pi * (1 - .70); d.tube([(L - 6, c, z1 + 16.6), (L - 6.2, c + 34 * math.cos(a), z1 + 16.6 + 34 * math.sin(a))], [1.3, .35], 'Steel', (.8, .62, .3), seg=7); d.ball((L - 5.6, c, z1 + 16.8), (1.6, 3, 3), 'Steel', BRASS, seg=14, rings=8)
    p = Model('Lobby_LiftThings'); onback(p, L - .35, y1 + 40, 142, 22, 28.6, 'cert'); [p.box((L - 1.4, y1 + 40 - 12.5 + e0, 142 - 15.8 + f0), (L, y1 + 40 - 12.5 + e1, 142 - 15.8 + f1), 'Steel', tuple(c * .8 for c in BRASS), .3) for e0, e1, f0, f1 in ((0, 25, 0, 1.6), (0, 25, 30, 31.6), (0, 1.6, 0, 31.6), (23.4, 25, 0, 31.6))]
    p.box((L - 1.2, y1 + 34, 98.8), (L, y1 + 46, 120), 'Steel', (.52, .50, .45), .4); [(p.at((L - 1.2, y1 + 40, z), (0, -90, 0)), p.lathe([[2.6, 0], [2.6, .5], [2.2, .8], [.1, .8]], 'Plain', (.05, .05, .05), seg=16)) for z in (106, 113)]; p.at()

def stairs():
    """Sixteen steps up behind the arch. The light is on the landing: the people are up there."""
    m = Model('Lobby_Stairs'); y0, y1 = STAIR[:2]; x0 = L + T; n, run, rise = 16, 28, 17; xe = x0 + n * run
    for i in range(n):
        x, z = x0 + i * run, (i + 1) * rise; t = .92 + .10 * math.sin(i * 2.4); m.box((x, y0, z - rise), (x + run + .5, y1, z - 3), 'Terrazzo', (.72 * t, .72 * t, .66 * t), .2); m.box((x - 2.4, y0, z - 3), (x + run + .4, y1, z), 'Terrazzo', (.95 * t, .93 * t, .86 * t), .9)
        m.box((x - 1.6, y0 + 8, z), (x - .4, y1 - 8, z + .25), 'Steel', tuple(c * .8 for c in BRASS), 0)
    shade(m, 0, lambda x, y, z: 1.0 - .34 * min(1, abs(y - 107) / 75) ** 2)
    m.box((xe, y0, n * rise - 14), (xe + 170, y1 + 120, n * rise), 'Terrazzo', (.8, .78, .7), .6); m.box((x0, y0 - 1, -4), (xe, y1 + 1, .2), 'Plain', DARK, 0)
    P_ = (.86, .72, .48)
    for y, b in ((y0 - T, y0), (y1, y1 + T)):       # the walls of the well; green to the hand, plaster above
        xb = xe + 170 if y < 100 else xe; m.box((x0, y, 0), (xb, b, 600), 'Wallcoat', P_, 0); s = 1 if y < 100 else -1; w = b if y < 100 else y
        m.add([(x0 + .2, w + .8 * s, 0), (xe, w + .8 * s, n * rise), (xe, w + .8 * s, n * rise + 92), (x0 + .2, w + .8 * s, 92)], [[0, 1, 2, 3]], 'Enamel', GREEN); m.box((xe, w, n * rise), (xb, w + .8 * s, n * rise + 92), 'Enamel', GREEN, .2) if xb > xe else None
        m.tube([(x0 + 2, w + 1.4 * s, 93), (xe, w + 1.4 * s, n * rise + 93)], 1.3, 'Steel', tuple(c * .8 for c in BRASS), seg=6)
        m.tube([(x0 - 1, w + 7 * s, 84), (x0 + 6, w + 7 * s, 88), (xe - 8, w + 7 * s, n * rise + 86), (xe + 6, w + 7 * s, n * rise + 88)], 2.2, 'Wood', (.9, .7, .55), seg=9); [m.tube([(x0 + 20 + 105 * k, w, 92 + 64 * k), (x0 + 20 + 105 * k, w + 6 * s, 92 + 64 * k), (x0 + 20 + 105 * k, w + 7 * s, 95 + 64 * k)], .8, 'Steel', IRON, seg=6) for k in range(5)]
    m.box((xe + 170, y0 - T, 0), (xe + 184, y1 + 130, 600), 'Wallcoat', P_, 0); m.box((xe, y1 + 120, n * rise), (xe + 170, y1 + 130, 600), 'Wallcoat', P_, 0); m.box((x0 - T, y0 - T, 590), (xe + 184, y1 + 130, 604), 'Wallcoat', P_, 0); m.box((x0 - 2, y0 - T, 262), (x0 + 6, y1 + T, 600), 'Wallcoat', P_, 0)
    m.box((xe + 169, y0 + 20, n * rise), (xe + 172, y0 + 104, n * rise + 200), 'Paint', (.30, .40, .34), .5, along=2); [m.box((xe + 166.6, y0 + 28 + 36 * i, n * rise + 14 + 92 * j), (xe + 169.2, y0 + 60 + 36 * i, n * rise + 94 + 92 * j), 'Paint', (.33, .44, .37), 1.0, along=2) for i in range(2) for j in range(2)]
    for a, b, c, d in ((y0 + 14, y0 + 20, 0, 206), (y0 + 104, y0 + 110, 0, 206), (y0 + 14, y0 + 110, 200, 206)): m.box((xe + 166, a, n * rise + c), (xe + 171, b, n * rise + d), 'Paint', (.40, .36, .28), .6)
    m.ball((xe + 164, y0 + 96, n * rise + 98), (2, 3, 3), 'Steel', BRASS, seg=12, rings=8)

def windows():
    """Steel windows in twelve panes, one pane of cardboard. Boards were screwed across them later, in a hurry."""
    m, g, f = Model('Lobby_Windows'), Model('Lobby_Glass'), Model('Lobby_Frost'); S_ = (.13, .15, .14); r = random.Random(3); s = Model('Lobby_Outside')
    for k, (a, b, c, d) in enumerate(WINS):
        for y0, y1, z0, z1 in ((a, a + 4, c, d), (b - 4, b, c, d), (a, b, c, c + 4), (a, b, d - 4, d)): m.box((-11, y0, z0), (-6.5, y1, z1), 'Enamel', S_, .5)
        Y = [a + 4 + i * (b - a - 8) / 3 for i in range(4)]; Z = [c + 4 + i * (d - c - 8) / 4 for i in range(5)]
        for y in Y[1:3]: m.box((-10.4, y - 1.2, c), (-7, y + 1.2, d), 'Enamel', S_, .4)
        for z in Z[1:4]: m.box((-10.4, a, z - 1.2), (-7, b, z + 1.2), 'Enamel', S_, .4)
        for i in range(3):
            for j in range(4):
                y0, y1, z0, z1 = Y[i] + 1.1, Y[i + 1] - 1.1, Z[j] + 1.1, Z[j + 1] - 1.1
                if (k, i, j) == (0, 2, 2): m.box((-8.9, y0 - 1, z0 - 1), (-8.4, y1 + 1, z1 + 1), 'Carton', bevel=0); [m.box((-8.4, *p), (-8.2, *q), 'Plain', (.30, .31, .32), 0) for p, q in (((y0 - 2, z0 - 1), (y0 + 3, z1 + 1)), ((y1 - 3, z0 - 1), (y1 + 2, z1 + 1)))]; continue
                g.box((-8.9, y0 - 1, z0 - 1), (-8.5, y1 + 1, z1 + 1), 'Glass', bevel=0); f.card([(-8.2, y1, z0), (-8.2, y0, z0), (-8.2, y0, z1), (-8.2, y1, z1)], 'Frost')
        m.tube([(-6.4, Y[1] + 3, 176), (-3, Y[1] + 3, 176), (-3, Y[1] + 12, 171)], .7, 'Steel', BRASS, seg=6)
        for z, w, a_ in (((104, 21, 1.6), (168, 18, -2.2)) if k == 0 else ((92, 19, -1.2), (150, 23, 2.4))):       # boards
            m.at((3.6, (a + b) / 2, z), (a_, 0, 0)); m.box((-1.4, -106 + r.uniform(-5, 5), -w / 2), (1.4, 105 + r.uniform(-5, 5), w / 2), 'Pine', (.62 * r.uniform(.85, 1.1), .50, .38), .5, along=1); [(m.ball((1.5, y, e), (.25, .7, .7), 'Steel', (.5, .5, .5), seg=8, rings=5)) for y in (-97, 97) for e in (-4, 4)]; m.at()
        s.sheet(lambda u, v, a=a, b=b, c=c, k=k: (-14 - 13 * (1 - v), a + (b - a) * u, c - 6 + (9 + 6 * math.sin(4 * u + k)) * min(1, 9 * u, 9 * (1 - u)) * v), 20, 4, 'Snow', size=(180, 14))
    # outside: two steps, a dead street
    s.box((-150, -120, -12), (-14, 120, -.6), 'Concrete', (.8, .8, .8), .8); s.box((-190, -140, -24), (-140, 140, -8), 'Concrete', (.8, .8, .8), .8); s.sheet(lambda u, v: (-200 + 186 * u, -130 + 260 * v, -4 + 7 * (1 - math.exp(-((v - .42) / .16) ** 2)) * (.7 + .3 * math.sin(9 * u + 7 * v)) - 8 * (1 - u) ** 3), 16, 24, 'Snow', size=(186, 260))

def leaf(name, s):
    """One leaf of the street door, 79 wide: bronze and glass, a sunburst of bars. Zero is the hinge, it reaches to s*y; the inside is +x."""
    m = Model(name); w, h, t = 79, 223, (.085, .070, .050); B = lambda y0, y1, z0, z1, x0=-2.4, x1=2.4, c=t, mat='Enamel', b=.6: m.box((x0, min(s * y0, s * y1), z0), (x1, max(s * y0, s * y1), z1), mat, c, b)
    B(0, 9, .8, h); B(w - 9, w, .8, h); B(9, w - 9, .8, 36); B(9, w - 9, h - 10, h); B(9, w - 9, 98, 106); B(9, w - 9, 36, h - 10, -.4, .0, (1, 1, 1), 'Glass', 0); B(8, w - 8, 5, 30, 2.3, 2.9, tuple(c * .7 for c in BRASS), 'Steel', .2)
    a, b = sorted((s * 9, s * (w - 9))); [m.card([(.3, b, z0), (.3, a, z0), (.3, a, z1), (.3, b, z1)], 'Frost') for z0, z1 in ((36, 98), (106, h - 10))]
    c = (s * (w - 9), 106)
    for k in range(6): q = math.radians(8 + 16 * k); L_ = min(61 / max(.01, math.cos(q)), 107 / max(.01, math.sin(q))); m.tube([(-1.6, c[0], c[1]), (-1.6, c[0] - s * L_ * math.cos(q), c[1] + L_ * math.sin(q))], .8, 'Steel', tuple(e * .7 for e in BRASS), seg=6)
    for R_ in (20, 42): m.tube([(-1.6, c[0] - s * R_ * math.cos(q), c[1] + R_ * math.sin(q)) for q in np.linspace(0, math.pi / 2, 13)], .8, 'Steel', tuple(e * .7 for e in BRASS), seg=6)
    for k in range(5): m.tube([(-1.6, s * (18 + 10.6 * k), 36), (-1.6, s * (18 + 10.6 * k), 98)], .7, 'Steel', tuple(e * .7 for e in BRASS), seg=6)
    m.tube(curve([(2.4, s * (w - 4.6), 92), (7, s * (w - 4.6), 94), (7.4, s * (w - 4.6), 112), (7, s * (w - 4.6), 130), (2.4, s * (w - 4.6), 132)], 4), 1.1, 'Steel', BRASS, seg=8)
    for z in (22, 110, 200): m.tube([(2.8, s * .4, z - 6), (2.8, s * .4, z + 6)], 1.2, 'Steel', IRON, seg=8)
    if s > 0:       # the leaf that goes: two new bolts and brackets for a bar
        for z in (150, 62): B(w - 22, w - 2, z - 2.4, z + 2.4, 2.3, 2.9, (.6, .6, .58), 'Steel', .2); m.tube([(4, s * (w - 24), z), (4, s * (w + 5), z)], .9, 'Steel', (.7, .7, .68), seg=8); m.tube([(4, s * (w - 16), z), (7.5, s * (w - 16), z)], .6, 'Steel', (.7, .7, .68), seg=6)
    return m

# ---------------------------------------------------------------- the wall of names
MX, MZ = 395, 110       # the middle of the mailboxes along the wall, their foot
def mailboxes():
    """Forty of them, ten floors by four doors; one slot for labels runs over every row. The slots are empty: others put the names in."""
    m = Model('Lobby_Mailboxes'); r = random.Random(12); y = -W; x0 = MX - 65; B_ = (.60, .45, .22); pitch = 17.4; out = 6
    for a, b, c, d in ((x0 - 5, x0, MZ - 5, MZ + 4 * pitch + 5), (x0 + 130, x0 + 135, MZ - 5, MZ + 4 * pitch + 5), (x0 - 5, x0 + 135, MZ - 5, MZ), (x0 - 5, x0 + 135, MZ + 4 * pitch, MZ + 4 * pitch + 5)): m.box((a, y, c), (b, y + out + 1.4, d), 'Steel', tuple(q * .72 for q in B_), .7)
    m.box((x0 - 7, y, MZ + 4 * pitch + 4.6), (x0 + 137, y + out + 3, MZ + 4 * pitch + 7), 'Steel', tuple(q * .8 for q in B_), .6); m.box((x0, y, MZ), (x0 + 130, y + .8, MZ + 4 * pitch), 'Plain', (.016, .014, .012), 0)
    for j in range(4):
        z = MZ + (3 - j) * pitch; m.box((x0, y, z + 13.6), (x0 + 130, y + out - .4, z + 17.4), 'Steel', tuple(q * .66 for q in B_), 0); [m.box((x0, y + out - .5, q), (x0 + 130, y + out + .5, q + .5), 'Steel', B_, .15) for q in (z + 13.8, z + 16.7)]      # the slot: 130 x 2.4, between two lips
        for i in range(10):
            x = x0 + 13 * i; bent = {(1, 7): 62, (3, 2): 18, (0, 4): 7, (2, 9): 104}.get((j, i), 0); t = r.uniform(.78, 1.08); c = tuple(q * t for q in B_); m.box((x - .25, y, z), (x + .25, y + out - .6, z + 13.6), 'Steel', tuple(q * .6 for q in B_), 0)
            old = m.M; m.M = Matrix.Translation((x + .5, y + out - .9, z + .4)) @ R((0, 0, bent)).to_4x4()       # the hinge on the left
            m.box((0, 0, 0), (12, .9, 12.9), 'Steel', c, .3, seg=1); m.box((1.4, .85, 7.2), (10.6, 1.35, 11.8), 'Steel', tuple(q * 1.15 for q in c), .25, seg=1); m.box((2.1, 1.3, 7.9), (9.9, 1.42, 11.1), 'Plain', (.022, .024, .024), 0); [m.box((2.4, .88, 1.6 + 1.1 * k), (6.4, 1.05, 2.1 + 1.1 * k), 'Plain', (.02, .016, .01), 0) for k in range(3)]
            m.at(); m.M = Matrix.Translation((x + .5, y + out - .9, z + .4)) @ R((0, 0, bent)).to_4x4(); m.ball((9.4, .95, 3.2), (1.15, .5, 1.15), 'Steel', tuple(q * 1.2 for q in c), seg=10, rings=6); m.box((9.25, 1.3, 2.6), (9.55, 1.55, 3.8), 'Plain', DARK, 0)
            CP(m, [(4.2, .93, 4.5), (6.2, .93, 4.5), (6.2, .93, 6.7), (4.2, .93, 6.7)], 'col%d' % i); CP(m, [(6.0, .93, 4.5), (8.0, .93, 4.5), (8.0, .93, 6.7), (6.0, .93, 6.7)], 'let%d' % j); m.M = old
    x, z = x0 + 13 * 2 + 9.9, MZ + 3.6; m.tube([(x, y + out + 1, z), (x + .3, y + out + 3.4, z)], .3, 'Steel', (.8, .8, .78), seg=5)      # one key still in its lock

# ---------------------------------------------------------------- the furniture that holds the street
def sofa(name, t, w=190):
    """A big soft sofa, bought new once. Whoever sits looks to +x."""
    m = Model(name); dk = tuple(.72 * c for c in t); a = w / 2; M_ = 'Canvas'
    m.box((-40, -a + 3, 9), (40, a - 3, 29), M_, dk, 2.2, seg=3); m.box((-38, -a + 6, 7), (38, a - 6, 9.6), 'Plain', DARK, .3); [m.box((x - 3, y - 3, 0), (x + 3, y + 3, 9), 'Pine', (.12, .08, .055), .7) for x in (-34, 34) for y in (-a + 9, a - 9)]
    for s in (-1, 1): m.box((-40, s * (a - 19), 10), (40, s * (a + .5), 52), M_, dk, 4, seg=3); cushion(m, (0, s * (a - 9), 55), (42, 11, 6.5), M_, t, [(16, 0, 9, 1.6)], nu=32, nv=12, p=.30)
    m.box((-44, -a + 2, 10), (-30, a - 2, 72), M_, dk, 4, seg=3); n = 3; q = (w - 40) / n
    for i in range(n): y = -a + 20 + q * (i + .5); cushion(m, (6, y, 35.5), (35, q / 2 - .6, 8), M_, t, [(-4, 0, 14, 2.6 + (i == 1)), (12, 4, 10, 1.2)], nu=32, nv=12, p=.28); cushion(m, (-24, y, 63), (22, q / 2 - .8, 8), M_, t, [(3, 0, 13, 2.2)], nu=32, nv=12, p=.36, rot=(0, 76, (-3, 2, 4)[i]))
    return m
def handle(m, x, y, z, l=11, c=BRASS): m.tube(curve([(x, y - l / 2, z), (x + 2.4, y - l / 2 + 1, z), (x + 2.8, y, z), (x + 2.4, y + l / 2 - 1, z), (x, y + l / 2, z)], 3), .5, 'Steel', c, seg=6)
def wardrobe():
    """The gate. On a mover's dolly; a rope to pull it by. On its side a family has grown up."""
    m = Model('Lobby_Wardrobe'); t = WALNUT; z0 = 13; w, d, h = 56, 54, 186; B = lambda a, b, c=t, bv=.7, al=2: m.box(a, b, 'Wood', c, bv, along=al)
    for s in (-1, 1): m.box((4, s * 46 - 5, 9), (d - 4, s * 46 + 5, 12.6), 'Pine', (.62, .47, .33), .5, along=0); [(m.box((x - 3, s * 46 - 3, 7.4), (x + 3, s * 46 + 3, 9.2), 'Steel', (.5, .5, .5), .2), m.at((x, s * 46 + 1, 3.7), (90, 0, 0)), m.lathe([[1, -1.6], [3.7, -1.5], [3.7, 1.5], [1, 1.6]], 'Plain', (.05, .05, .055), seg=18), m.at()) for x in (11, d - 11)]
    for x in (9, d - 9): m.box((x - 5, -56, 12.4), (x + 5, 56, 13.4), 'Wool', (.17, .15, .13), .3)
    B((0, -w, z0), (d, w, z0 + 9), tuple(.8 * c for c in t), .8, 1); B((1, -w + 1.4, z0 + 9), (d - 2.4, -w + 3.8, z0 + h - 8)); B((1, w - 3.8, z0 + 9), (d - 2.4, w - 1.4, z0 + h - 8)); B((1, -w + 2, z0 + 9), (2.4, w - 2, z0 + h - 8), (.5, .4, .33), .2); B((0, -w - 1.5, z0 + h - 9), (d + 1.5, w + 1.5, z0 + h - 4), t, 1, 1); B((-0, -w - 3, z0 + h - 4), (d + 3, w + 3, z0 + h), t, 1.2, 1); B((d - 6, -1.6, z0 + 9), (d - 2, 1.6, z0 + h - 8))
    for s in (-1, 1):       # doors, a raised field in each
        a, b = sorted((s * .4, s * (w - 1.4))); x = d - 2.4; z1, z2 = z0 + 9.6, z0 + h - 9.4
        for y0, y1, c0, c1 in ((a, a + 7, z1, z2), (b - 7, b, z1, z2), (a, b, z1, z1 + 9), (a, b, z2 - 9, z2), (a, b, z1 + 62, z1 + 69)): B((x, y0, c0), (x + 2.6, y1, c1), t, .5, 1 if y1 - y0 > 20 else 2)
        for c0, c1 in ((z1 + 9, z1 + 62), (z1 + 69, z2 - 9)): B((x, a + 6, c0 - 1), (x + 1.2, b - 6, c1 + 1), tuple(1.2 * c for c in t), 0); B((x + .6, a + 11, c0 + 4), (x + 2.2, b - 11, c1 - 4), tuple(1.25 * c for c in t), .9)
        m.box((x + 2.4, s * 3 - 1.3, z1 + 60), (x + 3, s * 3 + 1.3, z1 + 74), 'Steel', tuple(.8 * c for c in BRASS), .2); m.ball((x + 4.4, s * 3, z1 + 68), 1.4, 'Steel', BRASS, seg=10, rings=7)
    m.tube(curve([(d + 1, 47, 118), (d + 5, 47, 112), (d + 8, 46.6, 92), (d + 6, 47, 74), (d + 1, 47, 68)], 5), .9, 'Wool', (.42, .34, .20), seg=7); [m.ball((d + 1.4, 47, z), 1.9, 'Wool', (.42, .34, .20), seg=8, rings=6) for z in (118.6, 67.4)]
    onside(m, -1, 30, w - 1.3 + .12, z0 + 93, 34, 128, 'heights')
def dresser():
    m = Model('Lobby_Dresser'); t = (1.02, .92, .80); w, d, h = 51, 48, 98; r = random.Random(5); B = lambda a, b, c=t, bv=.6, al=1: m.box(a, b, 'Pine', c, bv, along=al)
    t = (.60, .55, .44); [B((0, s * w, 0), (d - 2, s * (w - 2.4), h - 3), t, .5, 2) for s in (-1, 1)]; B((0, -w, 4), (1.4, w, h - 3), tuple(.7 * c for c in t), .2); B((-1, -w - 2, h - 3), (d + 2, w + 2, h), t, 1); B((2, -w, 4), (d - 2, w, 6), t, .3); B((d - 5, -w + 2, 0), (d - 2, w - 2, 8), t, .5)
    for i in range(4):
        z = 9 + 21.8 * i; B((2, -w + 2, z - 1.5), (d - 2, w - 2, z), t, .3)
        if i == 2: continue        # one drawer went up to be a cradle
        o = (0, 9, 0, 1.5)[i]; m.at((o, 0, 0)); B((d - 3, -w + 1.6, z + .4), (d, w - 1.6, z + 19.8), tuple(1.06 * c for c in t), .7); B((3, -w + 4, z + 1), (d - 3, w - 4, z + 2), t, .1); [B((3, s * (w - 4), z + 1), (d - 3, s * (w - 5.2), z + 16), t, .1, 0) for s in (-1, 1)]; [handle(m, d, y, z + 11) for y in (-27, 27)]; m.at()
def table():
    """A dining table for six, 146 x 86."""
    m = Model('Lobby_Table'); t = (1.05, .82, .62)
    for i in range(4): m.box((-43 + 21.5 * i + .1, -73, 73), (-21.5 + 21.5 * i - .1, 73, 76), 'Wood', tuple(c * (1, .93, 1.05, .97)[i] for c in t), .5, along=1)
    for s in (-1, 1): m.box((s * 38 - 1.2, -66, 63), (s * 38 + 1.2, 66, 73), 'Wood', t, .4, along=1); m.box((-37, s * 66 - 1.2, 63), (37, s * 66 + 1.2, 73), 'Wood', t, .4, along=0); [m.tube([(s * 37, y, 73), (s * 37, y, 60), (s * 37.6, y * 1.01, 0)], [4.4, 4.2, 2.2], 'Wood', t, seg=4) for y in (-65, 65)]
    return m
def headboard():
    """The iron end of a bed, 136 wide, painted white by somebody's grandmother."""
    m = Model('Lobby_Headboard'); t = (.62, .61, .56)
    for s in (-1, 1): m.tube([(0, s * 66, 0), (0, s * 66, 96)], 1.9, 'Enamel', t, seg=9); m.ball((0, s * 66, 99), 3.4, 'Steel', BRASS, seg=12, rings=8)
    m.tube([(0, s * 66 * math.cos(a), 92 + 26 * math.sin(a)) for s in (1,) for a in np.linspace(0, math.pi, 21)], 1.6, 'Enamel', t, seg=8); m.tube([(0, -66, 34), (0, 66, 34)], 1.4, 'Enamel', t, seg=8); m.tube([(0, -66, 78), (0, 66, 78)], 1.2, 'Enamel', t, seg=8)
    for i in range(9): y = -52 + 13 * i; m.tube([(0, y, 34), (0, y, 92 + 26 * (1 - (y / 66) ** 2) ** .5)], .7, 'Enamel', t, seg=6); m.ball((0, y, 78), 1.7, 'Enamel', t, seg=8, rings=6)
def mattress():
    """190 x 104 x 21, on its end, leaning, its knees gone soft. Zero: the middle of its foot on the floor; its back is towards -x."""
    m = Model('Lobby_Mattress'); w, h, th = 52, 190, 10.5; nu, nv = 40, 60; c1, c2 = (.66, .64, .56), (.30, .36, .42)
    P_ = [(0, 0), (2, 30), (9, 62), (6, 96), (-10, 130), (-22, 160), (-30, 178)]; C = np.array(curve(P_, 8)); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; s_ *= h / s_[-1]
    def mid(v): q = v * h; x, z = np.interp(q, s_, C[:, 0]), np.interp(q, s_, C[:, 1]); x2, z2 = np.interp(min(h, q + 2), s_, C[:, 0]), np.interp(min(h, q + 2), s_, C[:, 1]); x1, z1 = np.interp(max(0, q - 2), s_, C[:, 0]), np.interp(max(0, q - 2), s_, C[:, 1]); d = math.hypot(x2 - x1, z2 - z1); return x, z, (z2 - z1) / d, -(x2 - x1) / d
    def f(u, v, s):
        a, b = 2 * u - 1, 2 * v - 1; x, z, nx, nz = mid(v); e = max(0, (1 - abs(a) ** 14) * (1 - abs(b) ** 16)) ** .5; tuft = min(math.hypot(((u * 5 + .5 * k) % 1 - .5) * 20.8, ((v * 9 + .5 * k) % 1 - .5) * 21.1) for k in (0, 1)); o = s * (th * (.72 + .28 * e) - 2.6 * math.exp(-(tuft / 3.4) ** 2) + .7 * math.sin(5 * a + 9 * b) * e); y = a * w * (1 + .02 * math.sin(9 * v)) + 3 * math.sin(2.6 * v) * v; return (x + nx * o, y, max(.4, z + nz * o + 1.2))
    for s in (1, -1):
        V = [f(i / nu, j / nv, s) for j in range(nv + 1) for i in range(nu + 1)]
        for k, c in enumerate((c1, c2)): Q = [(i, j) for j in range(nv) for i in range(nu) if (i % 4 == 1) == bool(k)]; m.add(V, [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for i, j in Q], 'Canvas', c, uv=[[((i + p) * .108, (j + q) * .132) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))] for i, j in Q], smooth=True)
    E = [(i / 20, 0) for i in range(20)] + [(1, i / 34) for i in range(34)] + [(1 - i / 20, 1) for i in range(20)] + [(0, 1 - i / 34) for i in range(34)]; n = len(E); A, B = [f(*e, 1) for e in E], [f(*e, -1) for e in E]; m.add(A + B, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'Canvas', (.56, .55, .49), uv=[[(i * .22, 0), (i * .22 + .22, 0), (i * .22 + .22, .8), (i * .22, .8)] for i in range(n)], smooth=True); [m.tube(q, .7, 'Canvas', (.42, .44, .44), seg=5, closed=True) for q in (A, B)]
    p = [f(.93, .62, 1), f(.93, .69, 1)]; x = p[0][0] + 1; y = p[0][1]; CP(m, [(x, y + 1, p[0][2]), (x + .6, y - 6, p[0][2]), (x + .2, y - 6, p[1][2]), (x - .4, y + 1, p[1][2])], 'mtag')
    shade(m, 0, lambda x, y, z: .72 + .28 * min(1, z / 40) - .14 * math.exp(-(((y - 9) / 24) ** 2 + ((z - 96) / 26) ** 2)))
def fridge(name='Lobby_Fridge', ajar=0, E=(.80, .80, .77), side=1, notes=((36, 98, 0, .26, 7), (50, 84, .30, .47, 4.6), (22, 76, .54, .71, 4.6), (44, 108, .76, 1, 6)), worn=None):
    """White, 74 wide, 170 high, frost-free. It has not hummed for a while. It looks to +x; zero: the middle of its back on the floor. side: -1 has the handles at -y. worn: another piece of the enamel."""
    m = Model(name); m.box((0, -37, 4), (62, 37, 170), 'Enamel', E, 1.2, seg=2, shift=worn); gy = 37 + 31 * side; m.box((5, -35, 0), (60, 35, 4.4), 'Plain', DARK, .3); [m.box((61, -33 + 6.7 * i, 4), (62.4, -28 + 6.7 * i, 9), 'Plain', (.08, .08, .08), .2) for i in range(10)]
    for z0, z1, a in ((11, 118, ajar), (120, 169.4, 0)):
        m.M = Matrix.Translation((62.4, -37, 0)) @ R((0, 0, -a)).to_4x4(); m.box((-.6, 1, z0 + 1), (.8, 73, z1 - 1), 'Plain', (.30, .30, .29), .3); m.box((.6, 0, z0), (6.6, 74, z1), 'Enamel', E, 1.6, seg=3, shift=worn and (worn[0] + z0 / 300, worn[1]))
        q = (z1 - 40, z1 - 6) if z0 < 50 else (z0 + 5, z0 + 32); m.tube(curve([(6.4, gy, q[0]), (10.4, gy, q[0] + 2), (10.8, gy, (q[0] + q[1]) / 2), (10.4, gy, q[1] - 2), (6.4, gy, q[1])], 4), 1.2, 'Enamel', tuple(.78 * c for c in E), seg=8)
        if z0 > 50: onfront(m, 6.75, 37 - 14 * side, 160, 26, 6.2, 'fridge')
        else: onfront(m, 6.75, 14, 106, 9, 12.5, 'energy') if name == 'Lobby_Fridge' else None; u0, v0, u1, v1 = SPOT['magnet']; [m.card([(6.95, y + b, z), (6.95, y, z), (6.95, y, z + 5), (6.95, y + b, z + 5)], 'Carrow', (u0 + (u1 - u0) * a0, v0, u0 + (u1 - u0) * a1, v1)) for y, z, a0, a1, b in notes]
    m.at(); [m.box((60, -33.5 * side - 3.5, z - 1.6), (70, -33.5 * side + 3.5, z + 1.2), 'Steel', (.6, .6, .58), .4) for z in (119, 170.4)]; m.box((-5, -28, 14), (-.4, 28, 150), 'Plain', (.04, .04, .042), .3)
    shade(m, 0, lambda x, y, z: 1 - .30 * math.exp(-(((y - 31 * side) / 7) ** 2 + ((z - 92) / 22) ** 2)) - .22 * max(0, 1 - z / 26)); return m
def crate():
    """A milk crate, 33 x 33 x 28, open side up or down."""
    m = Model('Lobby_Crate'); c = (.10, .13, .24)
    for s in (-1, 1):
        for ax in (0, 1):
            F = lambda a, b, z0, z1, o0=15.2, o1=16.6: m.box((s * o0, a, z0) if ax == 0 else (a, s * o0, z0), (s * o1, b, z1) if ax == 0 else (b, s * o1, z1), 'Plain', c, .3, seg=1)
            F(-16.5, 16.5, 0, 5); F(-16.5, 16.5, 24, 28); F(-16.5, 16.5, 13, 16); [F(q - 1.1, q + 1.1, 4, 25, 15.4, 16.4) for q in (-15.4, -7.7, 0, 7.7, 15.4)]
    [m.box((-16, -16 + 6.2 * i, 26.4), (16, -13.4 + 6.2 * i, 27.8), 'Plain', c, .2, seg=1) for i in range(6)]; [m.box((-16 + 6.2 * i, -16, 26.2), (-13.4 + 6.2 * i, 16, 27.5), 'Plain', c, .2, seg=1) for i in range(6)]

# ---------------------------------------------------------------- the watch
def under(name): m = Model('Under'); inside(m, 'Library_ArmA') if 'Library_ArmA' in MODELS else (armchairs(), inside(m, 'Library_ArmA')); return m, (128, 168), (4, 24), 14, 4.0       # what the blanket falls on: the club chair
def throw():
    f_ = WORK + 'cloth/Lobby_Throw.npy'
    if not os.path.exists(f_): subprocess.run([sys.executable, os.path.abspath(__file__), 'drape', 'Lobby_Throw'], check=True)
    G_ = cottage.finer(np.load(f_), 1.6, 3); G_[..., 2] = np.maximum(G_[..., 2] + .4, .5); nv, nu = G_.shape[0] - 1, G_.shape[1] - 1; m = Model('Lobby_Throw'); V = [tuple(p) for p in G_.reshape(-1, 3)]; C = ((.42, .39, .31), (.33, .085, .06), (.10, .13, .20))
    kind = lambda i, j: 1 if (j * 40 // nv) in (3, 4, 5, 34, 35, 36) else 2 if (j * 40 // nv) in (7, 8, 31, 32) else 0       # a woven border at both ends
    for k in range(3): Q = [(i, j) for j in range(nv) for i in range(nu) if kind(i, j) == k]; m.add(V, [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for i, j in Q], 'Wool', C[k], uv=[[((i + p) * .085, (j + q) * .085) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))] for i, j in Q], smooth=True)
    f = lambda u, v: tuple(G_[int(round(v * nv)), int(round(u * nu))]); m.tube([f(i / nu, 0) for i in range(nu)] + [f(1, j / nv) for j in range(nv)] + [f(1 - i / nu, 1) for i in range(nu)] + [f(0, 1 - j / nv) for j in range(nv)], .45, 'Wool', (.36, .33, .27), seg=4, closed=True); bmesh.ops.remove_doubles(m.bm, verts=m.bm.verts[:], dist=.0005)
def watch():
    m = Model('Lobby_Lantern')      # a camping lamp, charged by a crank
    m.lathe([[7.6, 0], [8, .6], [8, 5], [7, 6.4], [5.8, 6.8]], 'Plain', (.05, .09, .075), seg=24); m.lathe([[5.4, 6.8], [5.5, 18]], 'LobbyLamp', seg=20, cap=False); [m.tube([(6.7 * math.cos(a), 6.7 * math.sin(a), 6), (6.7 * math.cos(a), 6.7 * math.sin(a), 19)], .35, 'Plain', DARK, seg=5) for a in np.arange(6) * 1.047]; m.lathe([[7, 18], [7.4, 18.8], [7, 21], [4, 23], [.1, 23.4]], 'Plain', (.05, .09, .075), seg=24, cap=False)
    m.tube(curve([(0, -7.4, 20), (0, -8.6, 26), (0, 0, 32), (0, 8.6, 26), (0, 7.4, 20)], 5), .4, 'Steel', (.5, .5, .5), seg=6); m.tube([(8, 0, 3), (10, 0, 3), (10, 0, 7)], .5, 'Plain', DARK, seg=6)
    m = Model('Lobby_Alarm')        # an iron clothes stand; on it the pan and the spoon that wakes ten floors
    m.tube([(0, 0, 4), (0, 0, 168)], 1.5, 'Steel', IRON, seg=9); m.ball((0, 0, 170), 2.4, 'Steel', IRON, seg=10, rings=7); [m.tube(curve([(0, 0, 14), (12 * math.cos(a), 12 * math.sin(a), 10), (24 * math.cos(a), 24 * math.sin(a), 1.4)], 4), 1.3, 'Steel', IRON, seg=7) for a in (.3, 2.39, 4.49)]; [m.tube(curve([(0, 0, z), (9 * math.cos(a), 9 * math.sin(a), z - 1), (15 * math.cos(a), 15 * math.sin(a), z + 6), (13 * math.cos(a), 13 * math.sin(a), z + 10)], 4), .9, 'Steel', IRON, seg=6) for a, z in ((0, 150), (2.09, 150), (4.19, 150))]
    x = 14; m.tube([(x, 0, 154), (x, .8, 142), (x, 0, 131)], .25, 'Wool', (.45, .38, .25), seg=5); old = m.M; m.M = turn(x, 0, 104, 0, 90, 8)      # the pan hangs face to the room; its lip is dented
    m.lathe([[.1, 0], [13, 0], [15.4, 1.4], [18, 6.4], [18.6, 6.6], [18.2, 5.8], [15.4, .9], [13, -.4], [.1, -.5]], 'Steel', (.20, .20, .205), seg=36, cap=False); m.M = old; m.box((x - .5, -1.5, 121), (x + .7, 1.5, 133), 'Steel', (.16, .16, .165), .4)
    a = 2.09; x, y = 13 * math.cos(a), 13 * math.sin(a); m.tube([(x, y, 157), (x, y, 150)], .25, 'Wool', (.45, .38, .25), seg=5); m.tube([(x, y, 150), (x + .4, y, 126), (x, y, 118)], [.9, .8, 1.0], 'Pine', (.75, .56, .38), seg=8); m.ball((x, y, 113), (1.3, 3.2, 5), 'Pine', (.75, .56, .38), seg=12, rings=8)
    m = Model('Lobby_Log')          # the book of the watch, a pencil on a string
    m.box((-10, -14, 0), (10, 14, 1.8), 'Plain', (.70, .67, .58), .2); m.box((-10.3, -14.4, -.3), (10.3, 14.4, .3), 'Plain', (.06, .09, .15), .15); [m.box((-8 + 1.6 * i, -12.5, 1.82), (-7.7 + 1.6 * i, -12.5 + 10 + 3 * math.sin(i * 7), 1.86), 'Plain', (.12, .13, .25), 0) for i in range(9)]; m.tube([(-3, 3, 2.2), (6, 9, 2.2)], .4, 'Pine', (.8, .5, .1), seg=6)

# ---------------------------------------------------------------- small and worn things
def fittings():
    m = Model('Lobby_Fittings'); W_ = (.66, .65, .60)
    for (x, y, a, z) in ((160, -30, 90, H), (460, 0, 90, H), (752, 40, 82, H - 9)):       # cheap strip lights under the old ceiling, dead
        m.at((x, y, z), (0, 4 if z < H else 0, a)); m.box((-62, -7, -6), (62, 7, 0), 'Plain', W_, .8); m.extrude([(-10, -6), (10, -6), (8, -11), (-8, -11)], 0, -60, 60, 'Plain', (.50, .52, .50)); [m.box((e * 60 - 1.6, -10.4, -11.6), (e * 60 + 1.6, 10.4, -3), 'Plain', W_, .5) for e in (-1, 1)]; m.at()
    m.tube([(752, -22, H), (752, -22, H - 5)], .2, 'Steel', IRON, seg=4)
    m.tube([(0, 236, 304), (L, 236, 304)], 2.2, 'Steel', (.46, .10, .08), seg=9); [m.tube([(x, 236, 304), (x, 236, 316 if x in (300, 600) else H)], .6, 'Steel', (.4, .4, .4), seg=5) for x in (60, 200, 300, 440, 600, 740, 860)]
    for x in (130, 370, 520, 690, 820): m.tube([(x, 236, 304), (x, 236, 296)], 1.2, 'Steel', (.6, .5, .3), seg=7); m.at((x, 236, 294)); m.lathe([[.6, 2], [3.2, 0], [3.4, .3], [.6, 2.6]], 'Steel', (.7, .6, .36), seg=12); m.at()
    m.box((560, W - 3, 99), (563, W, 306), 'Plain', W_, .4); m.box((556, W - 5, 150), (567, W, 168), 'Plain', W_, .6)
    old = m.M; m.at((860, 330, 306), (0, 20, 215)); m.box((-9, -5, -5), (12, 5, 5), 'Plain', W_, 1.2); m.at((860 + 0, 330, 306), (0, 110, 215)); m.lathe([[3.6, 12], [3.6, 13.5], [2.8, 13.6], [2.6, 12.6], [.1, 12.4]], 'Plain', DARK, seg=18, cap=False); m.M = old; m.tube([(868, 336, 308), (880, 346, 318)], 1.4, 'Plain', W_, seg=7)      # the camera that sees nothing now
    b = Model('Lobby_Bells'); onfront(b, 1.72, 104, 146, 27, 41, 'bell'); b.box((0, 104 - 14.4, 124.6), (1.6, 104 + 14.4, 167.4), 'Steel', (.62, .61, .58), .4)
    e = Model('Lobby_Extinguisher'); e.lathe([[7.4, 0], [8, .8], [8, 38], [6.6, 43], [3, 45.6], [2.6, 48]], 'Enamel', (.36, .035, .028), seg=24); e.box((-2, -2.4, 47), (2, 2.4, 53), 'Steel', (.5, .5, .5), .5); e.box((-2, -1, 53), (11, 1, 54.6), 'Plain', DARK, .3); e.box((1, -1, 49.6), (10, 1, 51), 'Plain', DARK, .3); e.tube(curve([(0, 2, 50), (0, 9, 48), (1, 11, 34), (0, 9, 14)], 5), 1.0, 'Plain', DARK, seg=7); A = np.linspace(-.7, .7, 7); u0, v0, u1, v1 = SPOT['exting']
    e.add([(8.12 * math.cos(a), 8.12 * math.sin(a), z) for a in A for z in (12, 30)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(6)], 'Carrow', uv=[[(u1 + (u0 - u1) * p, q) for p, q in ((i / 6, v0), ((i + 1) / 6, v0), ((i + 1) / 6, v1), (i / 6, v1))] for i in range(6)], smooth=True)
    d = Model('Lobby_Pendant'); [d.lathe([[r_, z], [r_, z + 9]], 'Enamel', (.66, .64, .54), seg=28) for r_, z in ((13, -44), (19, -35), (25, -26))]; [d.lathe([[r_ + .3, z], [r_ + 1, z + .6], [r_ + .3, z + 1.2]], 'Steel', BRASS, seg=28, cap=False) for r_, z in ((13, -44.6), (19, -35.6), (25, -26.6), (25, -18))]; d.lathe([[5, -17], [8, -14], [3, -10], [3, 0]], 'Steel', BRASS, seg=18)
    s = Model('Lobby_Shovel'); s.tube([(0, 0, 34), (0, 0, 128)], 1.5, 'Pine', (.70, .56, .40), seg=8); s.tube([(0, -7, 134), (0, 7, 134)], 1.4, 'Plain', (.30, .06, .04), seg=7); [s.tube([(0, 0, 127), (0, e * 7, 134)], 1.1, 'Plain', (.30, .06, .04), seg=6) for e in (-1, 1)]; s.sheet(lambda u, v: (4 - 6 * v - 3 * (2 * u - 1) ** 2, -23 + 46 * u, 1 + 37 * v), 12, 6, 'Plain', (.28, .055, .04), size=(46, 37)); s.sheet(lambda u, v: (3.2 - 6 * v - 3 * (2 * u - 1) ** 2, -23 + 46 * u, 1 + 37 * v), 12, 6, 'Plain', (.28, .055, .04), size=(46, 37)); s.tube([(4 - 3 * (2 * u - 1) ** 2, -23 + 46 * u, 1) for u in np.linspace(0, 1, 9)], .7, 'Steel', (.5, .5, .5), seg=5); s.tube([(.4, 0, 28), (0, 0, 40)], 2, 'Plain', (.28, .055, .04), seg=7)
    w = Model('Lobby_Mat'); w.sheet(lambda u, v: (-48 + 96 * u, -74 + 148 * v, (1.1 + .25 * math.sin(16 * u) * math.sin(9 * v) + 3.0 * math.exp(-((u - .1 - .3 * v) / .05) ** 2) * (v > .55) * (v - .55) * 2) * (1 if .02 < u < .98 and .02 < v < .98 else .1)), 30, 30, 'Wool', (.075, .07, .062), size=(96, 148)); shade(w, 0, lambda x, y, z: .6 if abs(x) > 42 or abs(y) > 68 else 1)
def drift():
    """Snow that came in with them, a finger deep, pushed aside by the door: soft heaps that run out flat to nothing, and grains toward the room."""
    m = Model('Lobby_Blown'); r = random.Random(7); H_ = [(2, -62, 13, 20, 3.4), (-4, -36, 11, 16, 2.2), (15, -72, 14, 11, 1.7), (22, -40, 17, 12, .9), (38, -58, 15, 13, .75), (8, -20, 9, 9, .8)]
    z = lambda x, y: sum(h * math.exp(-((x - a) / p) ** 2 - ((y - b) / q) ** 2) for a, b, p, q, h in H_) * (1 + .13 * math.sin(.31 * x + .2 * y) + .08 * math.sin(.45 * y - .33 * x)) + .07 * math.sin(.5 * x + 1 + math.sin(.3 * y)) * math.sin(.43 * y + math.sin(.37 * x)) - .16
    X, Y = np.arange(-13, 90, 1.6), np.arange(-104, 18, 1.6); n = len(X); Z = [[z(x, y) for x in X] for y in Y]; F = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(len(Y) - 1) for i in range(n - 1) if max(Z[j][i], Z[j][i + 1], Z[j + 1][i], Z[j + 1][i + 1]) > 0]
    use = {k: i for i, k in enumerate(sorted({k for f in F for k in f}))}; V = [(X[k % n], Y[k // n], Z[k // n][k % n]) for k in use]; F = [[use[k] for k in f] for f in F]; m.add(V, F, 'Wallcoat', (1.0, 1.05, 1.13), smooth=True)      # matt and plain: the skin of the snow outside is too coarse for a finger's depth
    for _ in range(150):
        q = r.uniform(.12, .5); x, y = -8 + abs(r.gauss(0, 46)), -52 + r.gauss(0, 27)
        if z(x, y) < .1: m.ball((x, y, max(0, z(x, y)) + .1 * q), (q * 1.3, q, q * .6), 'Wallcoat', (1.0, 1.05, 1.13), seg=6, rings=4)
    for _ in range(4000):       # and a dusting along the edge
        x, y = r.uniform(-10, 80), r.uniform(-104, 16)
        if -.15 < z(x, y) < .05 and r.random() < .7: q = r.uniform(.10, .30); m.ball((x, y, .05), (q * 1.4, q, q * .5), 'Wallcoat', (1.0, 1.05, 1.13), seg=5, rings=3)
def underfoot():
    m = Model('Lobby_Wet'); r = random.Random(6)
    lying(m, 108, -70, .16, 150, 115, 'wetA', 20); lying(m, 210, 10, .20, 130, 110, 'wetB', 80); lying(m, 330, 70, .14, 90, 70, 'wetA', 200)
    z = .24; CP(m, [(30, -26, z), (30, -202, z), (160, -202, z), (160, -26, z)][::1], 'arc')       # the arc: from the parking place to the door
    P2 = (SPOT['print'], SPOT['print2']); steps(m, 'Carrow', P2, [(120, -46), (240, -10), (420, 50), (620, 92), (890, 108)], r, 64, .28, (12, 29)); steps(m, 'Carrow', P2[:1], [(140, -20), (300, 60), (520, 118), (880, 128)], r, 60, .30, (11, 26)); steps(m, 'Carrow', P2[1:], [(300, -60), (420, -150), (520, -225)], r, 66, .29, (12, 29))

def build():
    lantern('Lobby_StairLantern', 'LobbyFlame'); shell(); elevator(); stairs(); windows(); leaf('Lobby_DoorL', 1); leaf('Lobby_DoorR', -1); mailboxes(); sofa('Lobby_SofaA', (.40, .19, .11)); sofa('Lobby_SofaB', (.36, .37, .36), 176); wardrobe(); dresser(); table(); mattress(); headboard(); fridge(); crate(); watch(); armchairs(); throw(); fittings(); underfoot(); radiator(); waited(); farm_chairs(); farm_boots(); gym_chair(); folding_chair(); drift()
    fewer({'Vinyl': 'Plain', 'Shingle': 'Wood', 'Carton': 'Pine', 'Chrome': 'Steel', 'Paint': 'Wallcoat', 'Concrete': 'Wallcoat'})
    for n in ('Shell', 'Elevator', 'Stairs', 'Windows', 'Glass', 'Frost', 'Outside', 'LiftThings', 'Fittings', 'Bells', 'Wet', 'Blown'): place('Lobby_' + n)
    place('Lobby_Dial', id='dial'); place('Lobby_Mailboxes', id='mailboxes'); place('Lobby_DoorL', (-7, -79.6, 0), 0, 'front_door'); place('Lobby_DoorR', (-7, 79.6, 0), 0, 'front_door2')
    # the barricade: left of the way in
    stood('Lobby_SofaEnd', 'Lobby_SofaB', turn(0, 0, 89, 90, 0, 0)); place('Lobby_SofaEnd', (56, -146, 0), 4, 'sofa_end')
    stood('Lobby_TableSide', 'Lobby_Table', turn(0, 0, 43.4, 0, 90, 0) @ Matrix.Translation((0, 0, -76))); place('Lobby_TableSide', (12, -266, 0), 3, 'table_side')
    # and right of it: the fridge holds the second leaf
    place('Lobby_Fridge', (12, 46, 0), -5, 'fridge'); place('Lobby_Mattress', (74, 142, 0), -5, 'mattress'); place('Lobby_SofaA', (52, 252, 0), 2, 'sofa')
    stood('Lobby_ChairUp', 'Farm_ChairPlain', turn(0, 0, 92, 180, 0, 0) @ Matrix.Translation((0, 0, 0))); stood('Lobby_ChairLean', 'Farm_ChairSlat', turn(0, 0, 0, 0, 118, 0))
    place('Lobby_ChairUp', (52, 226, 44), 24, 'chair1'); place('Farm_ChairHoop', (56, 296, 44), 14, 'chair2')
    place('Lobby_Dresser', (98, -299, 0), 1, 'dresser'); place('Farm_ChairLadder', (124, -272, 98), -160, 'chair3'); place('Lobby_Crate', (118, -322, 98), 14)
    place('Lobby_Wardrobe', (114, -190, 0), 0, 'gate')
    stood('Lobby_ChairStack', 'Gym_Chair', turn(0, 0, 84, 178, 0, 0)); place('Lobby_ChairStack', (44, 50, 170.6), 20)
    stood('Lobby_BedEnd', 'Lobby_Headboard', turn(0, 0, 0, 0, -9, 0)); place('Lobby_BedEnd', (34, -232, 86), 4, 'bed_end')
    # the watch
    place('Library_ArmA', (628, -268, 0), 152, 'watch_chair'); place('Lobby_Throw', (628, -268, 0), 152, 'blanket'); place('Lobby_Crate', (588, -204, 0), 8); place('Lobby_Lantern', (584, -208, 28), 30, 'lantern'); place('Lobby_Log', (597, -195, 28.2), 130, 'watch_book'); place('Lobby_Alarm', (696, -226, 0), 150, 'alarm'); place('Motel_Flask', (566, -226, 0), 200)
    place('Farm_ChairSlat', (L + 2, -122, .5), 176, 'lift_chair'); place('Motel_Radiator', (736, W, 0), -90)
    for n, x, y, z, a in (('A', 928, 168, 17, 184), ('C', 956, 171, 34, 176), ('D', 957, 146, 34, 190), ('B', 984, 170, 51, 182)): place('Farm_Boots' + n, (x, y, z + .2), a, 'boots' + n)
    place('Lobby_StairLantern', (L + T + 16 * 28 + 34, 78, 272), 0, 'stair_lamp'); place('Lobby_Extinguisher', (884, 232, .2), 200); place('Lobby_Pendant', (450, 118, 340)); place('Lobby_Shovel', (22, 116, 2), 0); place('Lobby_Mat', (126, -46, .1), 5, 'mat')
    place('Gym_Chair', (420, W - 34, 0), -84); place('Wedding_ChairFolded', (520, W - 2, 0), -90); place('Wedding_ChairFolded', (512, W - 12, 0), -90)

AMBER, WHITE_, COLD = (1, .62, .28), (.88, 1, .90), (.40, .56, 1)
GAME_LIGHTS = [light((584, -208, 62), 22, 620, WHITE_, .3, True), light((1384, 100, 360), 120, 1100, AMBER, .6, True, to=[640, 90, 0], cone=36, flicker=.06), light((-230, 260, 330), 190, 950, COLD, .7, True, to=[230, 110, 0], cone=34),
               light((1300, 110, 420), 14, 520, AMBER, .3), light((390, 10, 205), 12, 460, (.96, .97, .90), .1), light((200, 60, 230), 9, 380, (.80, .88, 1), .1), light((470, -250, 215), 3.4, 300, (.90, 1, .92), .1), light((700, 60, 240), 6, 460, (1, .80, .56), .1), light((60, -250, 285), 5, 330, COLD, .3), light((760, -180, 200), 2.4, 320, (.75, .9, .85), .1)]
STAGE = {'on': True, 'origin': [0, 0, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0},
         'player': [211, -9], 'spots': [{'at': [187, 92]}, {'at': [230, -114]}, {'at': [314, -135]}, {'at': [139, -95]}, {'at': [130, 28]}, {'at': [390, -170]}, {'at': [300, -40]}, {'at': [250, 150]}],
         'shots': [{'from': [44, 318, 152], 'look': [560, -118, 150], 'fov': 68}, {'from': [500, -100, 150], 'look': [648, -276, 68], 'fov': 60}, {'from': [580, 100, 150], 'look': [200, -20, 146], 'fov': 64}, {'from': [842, 300, 156], 'look': [250, -120, 128], 'fov': 62}],
         'trees': {'seed': 21, 'count': 0, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1264, 1900, 1264]], 'clear': []}, 'dry': [[-14, -364, -20, 1560, 364, 620]], 'sound': {'wind': .3}}
EXTRA = [((560, -62), 172, None)]
SHOTS = {'near_barricade': ((330, 20, 150), (40, 70, 110), 84, .6), 'near_blown': ((120, -40, 120), (10, -52, 0), 50, .7), 'near_gate': ((330, -30, 140), (120, -170, 100), 62, .6), 'near_boxes': ((420, -190, 150), (432, -350, 146), 66, .4), 'near_watch': ((560, -150, 130), (640, -290, 70), 60, .3), 'near_lift': ((640, -20, 150), (900, -120, 130), 60, .6), 'near_stairs': ((640, 60, 150), (900, 107, 130), 60, .4), 'top': ((880, 330, 296), (300, -120, 0), 84, 1.0), 'left': ((500, -340, 170), (0, 60, 100), 80, .8)}
if __name__ == '__main__' and sys.argv[1:2] == ['drape']: bpy.ops.wm.read_factory_settings(use_empty=True); cottage.under = under; np.save(WORK + 'cloth/%s.npy' % sys.argv[2], cottage.drape(sys.argv[2], 100)); print('blanket', sys.argv[2]); sys.exit()
run(globals())
