"""The gym of a primary school, a shelter for a week. x 0 (the double door) to 1800 (the stage), y -800 to 800, 720 high to the steel.
python school_gym.py look <picture,...> [full] [bare]     python school_gym.py cloth  (the blankets anew)     python export_stop.py school_gym
Thirty camp beds, eight with somebody in them. The others are folded and their shoes stand below them: they went without. The list says when: ten past two.
The way out at the side is tied shut with skipping ropes. The blankets over the sleepers are real cloth that fell on plain shapes (under()), kept in <work>/cloth."""
import math, random, subprocess
import numpy as np
from stopkit import *
from farmhouse import shade, cord, fewer, cloth, BRASS
import cottage
from lodge import thin, cup
from school_gym_signs import SPOT
kit.GLOW.clear()
NAME, EVENTS, OUT = 'school_gym', ['s_school'], (-18, -818, 1960, 818)
L, W, H = 1800, 800, 720
GLOWS = {'GymFlood': ((.80, .92, 1.0), 30.0), 'GymExit': ((1.0, .055, .03), 5.0), 'GymHeat': ((1.0, .24, .05), 5.0), 'GymLamp': ((1.0, .80, .52), 14.0), 'GymNight': ((.12, .22, .48), .075), 'GymNightHigh': ((.10, .19, .46), .035), 'GymLed': ((.2, 1.0, .35), 5.0)}
DARK, IRON, NAVY, CREAM, BLUE, GOLD, ALU = (.022, .021, .022), (.05, .05, .052), (.020, .034, .085), (.74, .74, .68), (.24, .36, .42), (.46, .27, .045), (.80, .82, .84)
DOOR, EXIT, JAN, STAGE_ = (-90, 90), (1290, 1450), (-690, -598), (-470, 470, 104, 560)      # y of the way in; x of the side exit in the wall at -y; y of the janitor's door and of the stage, in the far wall
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
SC = lambda m, c, k, back=False: m.card(c, 'School', SPOT[k])
def onfar(m, x, y, z, w, h, k): SC(m, [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)], k)       # read looking to +x
def onside(m, s, x, z, w, h, k, d=.6): y = s * (W - d); a, b = (x - w / 2, x + w / 2) if s < 0 else (x + w / 2, x - w / 2); SC(m, [(a, y, z - h / 2), (b, y, z - h / 2), (b, y, z + h / 2), (a, y, z + h / 2)], k)

# ---------------------------------------------------------------- the hall
def shell():
    m = Model('Gym_Shell'); m.sheet(lambda u, v: (-14 + v * (L + 28), -W - 14 + u * (2 * W + 28), 0), 40, 44, 'Gym', (.92, .90, .88), size=(2 * W + 28, L + 28), smooth=False); worn = lambda x, y: min(abs(y) + max(0, 200 - x) * .0, abs(x - 520) * .8 + 40)
    shade(m, 0, lambda x, y, z: (.62 + .38 * min(1, max(0, min(x, L - x, y + W, W - y)) / 70)) * (1 - .22 * math.exp(-(worn(x, y) / 80) ** 2))); m.box((-20, -W - 20, -14), (L + 20, W + 20, -1), 'Plain', DARK, 0)
    n0 = len(m.bm.faces); B = [(0, 232, 'Brick', BLUE), (232, 250, 'Brick', NAVY), (250, 999, 'Brick', CREAM)]
    wall(m, 0, -14, 0, -W - 14, W + 14, H + 30, [(*DOOR, 0, 215)], 'Brick', bands=B); wall(m, 0, L, L + 14, -W - 14, W + 14, H + 30, [(*JAN, 0, 210), STAGE_], 'Brick', bands=B)
    CL = [(x, x + 230, 500, 632) for x in (150, 560, 970, 1380)]; wall(m, 1, -W - 14, -W, -14, L + 14, H + 30, [(*EXIT, 0, 213), *CL], 'Brick', bands=B); wall(m, 1, W, W + 14, -14, L + 14, H + 30, CL, 'Brick', bands=B)
    shade(m, n0, lambda x, y, z: .60 + .40 * min(1, z / 60) - .10 * (z > 600)); m.box((-14, -W - 14, H + 20), (L + 14, W + 14, H + 32), 'Steel', (.20, .21, .22), 0)
    for y in range(-780, 800, 40): m.box((0, y, H + 14), (L, y + 20, H + 20), 'Steel', (.26, .27, .28), 0)      # the deck
    G = (.30, .33, .35)
    for x in (225, 525, 825, 1125, 1425, 1700):      # light steel beams with a web of rods
        for z in (H - 62, H + 8): m.box((x - 5, -W, z), (x + 5, W, z + 5), 'Steel', G, .4)
        for i in range(20): y = -W + 80 * i; m.tube([(x, y, H - 58), (x, y + 40, H + 8), (x, y + 80, H - 58)], 1.7, 'Steel', G, seg=5)
    for y in (-420, 420): m.box((0, y - 3, H - 70), (L, y + 3, H - 62), 'Steel', G, .4)
    # base board, frames of the doors
    for a, b in (((0, -W, 0), (2, DOOR[0] - 10, 12)), ((0, DOOR[1] + 10, 0), (2, W, 12)), ((0, -W, 0), (EXIT[0] - 8, -W + 2, 12)), ((EXIT[1] + 8, -W, 0), (L, -W + 2, 12)), ((0, W - 2, 0), (L, W, 12)), ((L - 2, -W, 0), (L, JAN[0] - 8, 12)), ((L - 2, JAN[1] + 8, 0), (L, W, 12))): m.box(a, b, 'Plain', DARK, .4)
    F = (.085, .11, .15)
    for p, q, e, f in ((DOOR[0] - 7, DOOR[0], 0, 222), (DOOR[1], DOOR[1] + 7, 0, 222), (DOOR[0] - 7, DOOR[1] + 7, 215, 222)): m.box((-15, p, e), (3, q, f), 'Steel', F, .6)
    for p, q, e, f in ((JAN[0] - 6, JAN[0], 0, 216), (JAN[1], JAN[1] + 6, 0, 216), (JAN[0] - 6, JAN[1] + 6, 210, 216)): m.box((L - 3, p, e), (L + 15, q, f), 'Steel', F, .6)
    for p, q, e, f in ((EXIT[0] - 6, EXIT[0], 0, 219), (EXIT[1], EXIT[1] + 6, 0, 219), (EXIT[0] - 6, EXIT[1] + 6, 213, 219)): m.box((p, -W - 15, e), (q, -W + 3, f), 'Steel', F, .6)
    # high windows with wire before them, blue with night
    def drift(w, x0, x1, y, s, z0, h):      # snow that lies against the glass, and frost over each pane
        w.sheet(lambda u, v: (x0 + (x1 - x0) * u, y + s * (.2 + 2.2 * (1 - v) ** 2), z0 + 3 + h * v * (.62 + .24 * math.sin(7 * u + x0) + .14 * math.sin(17 * u + 2))), 28, 3, 'Snow', (.62, .68, .76), size=(x1 - x0, h))
        for i in range(4):
            a, b = x0 + (x1 - x0) * i / 4 + 2, x0 + (x1 - x0) * (i + 1) / 4 - 2; a, b = (a, b) if s > 0 else (b, a)
            for z, e in ((z0 + 4, z0 + 66), (z0 + 70, z0 + 128)): w.card([(a, y + s * .5, z), (b, y + s * .5, z), (b, y + s * .5, e), (a, y + s * .5, e)], 'Frost')
    w = Model('Gym_HighWindows')
    for s in (-1, 1):
        for x0, x1, z0, z1 in CL:
            y = s * (W + 9); w.box((x0, y - .6, z0), (x1, y + .6, (z0 + z1) / 2), 'GymNight', bevel=0); w.box((x0, y - .6, (z0 + z1) / 2), (x1, y + .6, z1), 'GymNightHigh', bevel=0); drift(w, x0, x1, y - s * .7, -s, z0, 13); w.box((x0 - 4, y + s * 1, z0 - 4), (x1 + 4, y + s * 11, z1 + 4), 'Plain', DARK, 0); [w.box((x0 + (x1 - x0) * i / 4 - 2, s * (W + 5) - 3, z0), (x0 + (x1 - x0) * i / 4 + 2, s * (W + 5) + 3, z1), 'Steel', (.5, .5, .5), .3) for i in range(5)]; [w.box((x0, s * (W + 5) - 3, z), (x1, s * (W + 5) + 3, z + 4), 'Steel', (.5, .5, .5), .3) for z in (z0, (z0 + z1) / 2, z1 - 4)]
            [w.tube([(x, s * (W - 2), z0 - 6), (x, s * (W - 2), z1 + 6)], .35, 'Steel', (.4, .4, .4), seg=4) for x in np.linspace(x0, x1, 16)]; [w.tube([(x0 - 4, s * (W - 2.6), z), (x1 + 4, s * (W - 2.6), z)], .35, 'Steel', (.4, .4, .4), seg=4) for z in np.linspace(z0, z1, 8)]
    return m
def lines():
    """The court runs along y; its paint is thick from many summers."""
    m = Model('Gym_Lines'); z = .22; WH, BL, RE = (.72, .72, .68), (.05, .11, .26), (.34, .05, .035); x0, x1, y0, y1 = 330, 1590, -770, 770; X = (x0 + x1) / 2
    def flat_(P_, c, h=z): m.add([(x, y, h) for x, y in P_], [list(range(len(P_)))], 'Enamel', c)
    def bar(a, b, w=5, c=WH, h=z): d = Vector(b) - Vector(a); n = Vector((-d.y, d.x)).normalized() * w / 2; flat_([(a[0] + n.x, a[1] + n.y), (b[0] + n.x, b[1] + n.y), (b[0] - n.x, b[1] - n.y), (a[0] - n.x, a[1] - n.y)], c, h)
    def ring(cx, cy, r, a0, a1, c=WH, w=5, h=z):
        n = 40; A = np.linspace(a0, a1, n + 1); m.add([(cx + q * math.cos(a), cy + q * math.sin(a), h) for a in A for q in (r - w / 2, r + w / 2)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)], 'Enamel', c)
    for a, b in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)), ((x0, 0), (x1, 0))): bar(a, b)
    ring(X, 0, 180, 0, 6.2832, h=z + .05); ring(X, 0, 60, 0, 6.2832, h=z + .05); SC(m, [(X - 88, 88, z + .1), (X - 88, -88, z + .1), (X + 88, -88, z + .1), (X + 88, 88, z + .1)][::1] if False else [(X - 80, -80, z + .1), (X - 80, 80, z + .1), (X + 80, 80, z + .1), (X + 80, -80, z + .1)], 'heron')
    for s in (-1, 1): flat_([(X - 180, s * 770), (X + 180, s * 770), (X + 180, s * 290), (X - 180, s * 290)], NAVY, z - .1); [bar((X + q, s * 770), (X + q, s * 290), h=z + .04) for q in (-180, 180)]; bar((X - 182, s * 290), (X + 182, s * 290), h=z + .04); ring(X, s * 290, 180, 0 if s < 0 else math.pi, math.pi if s < 0 else 2 * math.pi, h=z + .06); ring(X, s * 640, 560, *((.24, math.pi - .24) if s < 0 else (math.pi + .24, 2 * math.pi - .24)), RE, h=z + .08)
    bar((x0 + 90, y0), (x0 + 90, y1), 4, BL, z + .1); bar((x1 - 90, y0), (x1 - 90, y1), 4, BL, z + .1)
    [m.tube([(X + r_ * math.cos(a), r_ * math.sin(a), 0), (X + r_ * math.cos(a), r_ * math.sin(a), .1)], .5, 'Plain', DARK, seg=4) for r_, a in ((30, 1), (40, 4))] if False else None
def doorleaf(name, w, h, tint, glass=True):
    """One leaf of a steel door, with a bar to push on the side of the room (+x). Zero is the hinge, it reaches to +y."""
    m = Model(name); m.box((-2.2, 0, 0), (2.2, w, h), 'Plain', tint, .5, along=2)
    if glass: m.box((-2.5, w - 34, 130), (2.5, w - 14, 186), 'Plain', DARK, .4); m.box((-2.9, w - 31, 133), (2.9, w - 17, 158), 'GymNight', bevel=0); m.box((-2.9, w - 31, 158), (2.9, w - 17, 183), 'GymNightHigh', bevel=0); m.card([(3.0, w - 31, 133), (3.0, w - 17, 133), (3.0, w - 17, 183), (3.0, w - 31, 183)], 'Frost'); m.sheet(lambda u, v: (2.95 + .5 * (1 - v), w - 31 + 14 * u, 133 + 7 * v * (.6 + .3 * math.sin(5 * u + 1))), 8, 2, 'Snow', (.62, .68, .76), size=(14, 7)); [m.tube([(3.1, w - 31, z), (3.1, w - 17, z)], .12, 'Steel', (.3, .3, .3), seg=3) for z in range(138, 183, 6)]
    m.box((2.2, 4, 96), (5.4, w - 4, 104), 'Steel', (.6, .6, .6), .7); m.tube([(9, 6, 100), (9, w - 6, 100)], 1.7, 'Chrome', ALU, seg=10); [m.box((4, y - 3, 95), (10.6, y + 3, 105), 'Steel', (.4, .4, .4), .8) for y in (6, w - 6)]; m.box((2.2, 3, 2), (2.8, w - 3, 26), 'Steel', (.62, .62, .6), .2)
    for z in (24, 104, h - 24): m.tube([(2.6, -.6, z - 6), (2.6, -.6, z + 6)], 1.0, 'Steel', (.5, .5, .5), seg=8)
    m.box((2.2, w * .3, h - 13), (7, w * .3 + 26, h - 7), 'Steel', (.4, .4, .4), .8); shade(m, 0, lambda x, y, z: (.7 + .3 * min(1, z / 30))); return m
def doors():
    doorleaf('Gym_DoorA', 89, 213, (.045, .085, .125)); doorleaf('Gym_DoorB', 79, 210, (.045, .085, .125)); m = Model('Gym_JanitorDoor'); m.box((-2.2, 0, 0), (2.2, 91, 208), 'Pine', (.42, .36, .30), .5, along=2); [m.box((s * 2.2 if s > 0 else -2.9, 6, 4), (2.9 if s > 0 else -2.2, 85, 24), 'Steel', (.6, .6, .58), .2) for s in (-1, 1)]
    m.at((-2.2, 82, 102), (0, -90, 0)); m.lathe([[3, 0], [3, .6], [1.2, 1], [1.2, 3.4], [2.7, 4.6], [2.6, 6.8], [.1, 7.4]], 'Chrome', ALU, seg=18); m.at(); SC(m, [(-2.35, 26, 150), (-2.35, 66, 150), (-2.35, 66, 160), (-2.35, 26, 160)], 'janitor')
    # the side exit is tied: skipping ropes round and round both bars, a bell on them, and a chair in front
    r = Model('Gym_Ropes'); q = random.Random(4); X = (EXIT[0] + EXIT[1]) / 2; y = -W - 6 + 12.5
    for k, c in enumerate(((.60, .06, .05), (.10, .20, .48), (.62, .44, .06))):
        for i in range(3): z = 97 + 2.2 * i + 1.0 * k; a, b = X - 15 - 5 * k + q.uniform(-2, 2), X + 14 + 5 * k + q.uniform(-2, 2); r.tube(curve([(a, y - 5, z - 1), (a - 1.5, y, z - 1), (a, y + 2.8 + .5 * k, z), (X, y + 3.4 + .6 * k + q.uniform(0, 1), z + q.uniform(-1.6, .6)), (b, y + 2.8 + .5 * k, z), (b + 1.5, y, z - 1), (b, y - 5, z - 1)], 4), .55, 'Wool', c, seg=6)
        P_ = curve([(X - 4 + 4 * k, y + 4.6, 99), (X - 6 + 5 * k, y + 6.6, 92), (X - 5 + 5 * k, y + 5, 78 - 7 * k), (X - 9 + 9 * k, y + 5.6, 64 - 6 * k)], 5); r.tube(P_, .55, 'Wool', c, seg=6); e = Vector(P_[-1]); r.tube([e, e + Vector((0, .4, -7)), e + Vector((.3, .6, -14))], [1.5, 1.7, 1.3], 'Wood', (1.6, 1.3, 1), seg=9)
    r.ball((X, y + 5.6, 99), (3.4, 2.2, 3.4), 'Wool', (.60, .06, .05), seg=10, rings=7); r.at((X + 7, y + 6.4, 84)); r.lathe([[4.8, 0], [4.4, 1], [3.6, 5], [2.4, 7.4], [.5, 8.4]], 'Steel', BRASS, seg=18, cap=False); r.tube([(0, 0, 8), (-3, -1, 15)], .25, 'Wool', (.6, .06, .05), seg=5); r.at(); SC(r, [(X - 22, -W - 6 + 3.4, 118), (X + 8, -W - 6 + 3.4, 117), (X + 8.2, -W - 6 + 3.4, 123), (X - 21.8, -W - 6 + 3.4, 124)], 'tape')
    e = Model('Gym_Exit'); e.box((-24, 0, 0), (24, 9, 20), 'Plain', (.05, .05, .052), 1); e.box((-22.6, 9, 1.6), (22.6, 9.4, 18.4), 'Plain', (.32, .30, .28), .1)      # looks to +y; from the front one reads it from right to left of x
    let = {'E': ((0, 0, 1.5, 11), (0, 0, 6, 1.6), (0, 4.7, 5, 6.3), (0, 9.4, 6, 11)), 'I': ((2.2, 0, 3.8, 11),), 'T': ((2.2, 0, 3.8, 11), (0, 9.4, 6, 11))}
    for i, c in enumerate('EXIT'):
        x = -17 + 9.2 * i
        if c == 'X': [e.tube([(x + 3 - s * 2.7, 9.5, 4.8), (x + 3 + s * 2.7, 9.5, 15)], .85, 'GymExit', seg=6) for s in (-1, 1)]
        else: [e.box((x + a, 9.3, 4.4 + b), (x + p, 10, 4.4 + q_), 'GymExit', bevel=0) for a, b, p, q_ in let[c]]

# ---------------------------------------------------------------- the stage, the bleachers, the hoops
def stage():
    a, b, c, d = STAGE_; m = Model('Gym_Stage'); O = (.62, .50, .38); m.box((L - 5, a - 26, 0), (L + 1, b + 26, 12), 'Plain', DARK, .5); m.box((L - 4, a - 26, 12), (L, b + 26, c - 7), 'Pine', O, .5, along=1); m.box((L - 12, a - 28, c - 7), (L + 150, b + 28, c), 'Pine', (.46, .36, .27), 1, along=1)
    for i in range(9): y = a - 20 + (b - a + 40) * i / 8; m.box((L - 6, y - 4, 12), (L - 3, y + 4, c - 7), 'Pine', tuple(.86 * q for q in O), .6, along=2)
    for p, q, e, f in ((a - 26, a, c, d + 26), (b, b + 26, c, d + 26), (a - 26, b + 26, d, d + 26)): m.box((L - 5, p, e), (L + 16, q, f), 'Pine', O, 1.2, along=1 if q - p > 60 else 2)
    m.box((L + 14, a - 60, -2), (L + 150, a - 30, H), 'Plain', DARK, 0); m.box((L + 14, b + 30, -2), (L + 150, b + 60, H), 'Plain', DARK, 0); m.box((L + 145, a - 60, -2), (L + 157, b + 60, H), 'Plain', DARK, 0); m.box((L + 14, a - 60, d + 40), (L + 157, b + 60, d + 52), 'Plain', DARK, 0)
    for s in (-1, 1):       # three steps up at each side
        for i in range(3): y = s * 540; m.box((L - 34 * (3 - i), y - 46, 0), (L - 34 * (2 - i) - .4 if i < 2 else L - .3, y + 46, 26 * (i + 1)), 'Pine', tuple((.9 + .06 * i) * q for q in O), 1.2, along=1)
    k = Model('Gym_Curtain'); T = GOLD; r = np.random.default_rng(6)
    for s, (y0, y1) in ((-1, (a - 20, 12)), (1, (b + 20, 20))):       # shut, and one hem pulled aside where somebody looks out of an evening
        def cu(u, v, s=s, y0=y0, y1=y1): p = y0 + (y1 - y0) * u; pull = 34 * math.exp(-((u - 1) / .10) ** 2) * v ** 2; f = 7.0 * math.sin(p * .145 + .5 * math.sin(3 * v + s)) + 2.2 * math.sin(p * .31 + 2 * v); return (L + 45 + s * 7 + f * (.7 + .3 * v), p + s * pull * (1 if s > 0 else 1) + 1.5 * math.sin(7 * v + p * .1), d + 30 - (d + 26 - c - 2.5 * math.sin(p * .02)) * v)
        k.sheet(cu, 130, 12, 'Wool', T, size=(900, 470)); shade(k, 0, lambda x, y, z: 1) 
    shade(k, 0, lambda x, y, z: (.78 + .22 * min(1, (z - c) / 60)) * (.62 + .38 * st(L + 55, L + 37, x)))
    n0 = len(k.bm.faces); va = lambda u, v: (L + 18 + (4.4 * math.sin(u * 150) + 1.4 * math.sin(u * 311)) * (.6 + .4 * v), a - 12 + (b - a + 24) * u, d + 24 - (78 + 13 * abs(math.sin(u * math.pi * 6))) * v); k.sheet(va, 170, 6, 'Wool', NAVY, size=(960, 90)); k.tube([(lambda p: (p[0] - .6, p[1], p[2]))(va(i / 170, 1)) for i in range(171)], 1.2, 'Wool', GOLD, seg=5)
    s = Model('Gym_SchoolName'); s.box((L - 8, -330, d + 32), (L - 1, 330, d + 100), 'Plain', NAVY, .8); onfar(s, L - 8.3, 0, d + 66, 650, 65, 'school')
def bleachers():
    """Seven rows, pushed back into the wall: a cliff of boards. Zero is the wall side of its near end; it looks to +x and runs along +y, 620 long."""
    m = Model('Gym_Bleachers'); O = (.86, .62, .40); r = random.Random(4); l = 620
    for i in range(7):
        z = 26 * i; x = 66 - 1.6 * i; m.box((8, 2, z + 4), (x - 5, l - 2, z + 16), 'Plain', DARK, .4)
        for j, (a, b) in enumerate(((2, l / 3 - .6), (l / 3 + .6, 2 * l / 3 - .6), (2 * l / 3 + .6, l - 2))): g = r.uniform(.85, 1.1); m.box((x - 5, a, z + 5), (x, b, z + 21), 'Pine', tuple(q * g for q in O), .9, along=1); m.box((x - 30, a, z + 21.4), (x + 1.6 + (3.5 if (i, j) == (2, 1) else 0), b, z + 25), 'Pine', tuple(q * g * .95 for q in O), 1.1, along=1)
    for y in (0, l): m.box((4, y - 3, 0), (68, y + 3, 176), 'Steel', (.18, .22, .28), .6); m.box((2, y - 4, 176), (64, y + 4, 183), 'Steel', (.4, .4, .4), .8)
    m.box((0, -2, 182), (60, l + 2, 185), 'Pine', tuple(.8 * q for q in O), .8, along=1); [m.box((60, l * k / 3 + 90, 52), (66.5, l * k / 3 + 116, 60), 'Plain', DARK, .5) for k in range(3)]; [m.tube([(70, y, 1.6), (66, y, 1.6)], 3.2, 'Plain', DARK, seg=10) for y in (40, 200, 330, 460, 590)]
def hoop():
    """Zero on the wall, the ring 305 above the floor; it looks to +x."""
    m = Model('Gym_Hoop'); S_ = (.30, .32, .34); o = [(-64, 292), (-91, 318), (-91, 352)] + [(-91 * math.cos(t), 352 + 50 * math.sin(t)) for t in np.linspace(.05, math.pi - .05, 15)] + [(91, 352), (91, 318), (64, 292)]; m.extrude(o, 0, 120, 124, 'Enamel', (.86, .86, .82))
    def bd(y0, z0, y1, z1, w=4.6, c=(.42, .045, .03)): m.box((124, min(y0, y1) - w / 2 * (y0 == y1), min(z0, z1) - w / 2 * (z0 == z1)), (124.3, max(y0, y1) + w / 2 * (y0 == y1), max(z0, z1) + w / 2 * (z0 == z1)), 'Enamel', c, 0)
    for a in ((-30, 314, -30, 358), (30, 314, 30, 358), (-32, 314, 32, 314), (-32, 358, 32, 358)): bd(*a)
    m.tube([(122, y, z) for y, z in o], 1.8, 'Steel', (.42, .06, .05), seg=6, closed=True)
    for s in (-1, 1): m.tube([(0, s * 60, 400), (118, s * 44, 384)], 3, 'Steel', S_, seg=8); m.tube([(0, s * 60, 250), (118, s * 40, 312)], 3, 'Steel', S_, seg=8); m.box((0, s * 60 - 6, 236), (3, s * 60 + 6, 414), 'Steel', S_, .5)
    m.tube([(1, -60, 250), (118, 40, 384)], 1.4, 'Steel', S_, seg=6); m.tube([(60, -52, 392), (60, 52, 392)], 2, 'Steel', S_, seg=7); c = 124 + 38; R_ = 23; OR = (.62, .13, .02); m.tube([(c + R_ * math.cos(t), R_ * math.sin(t), 305) for t in np.linspace(0, 6.2832, 29)[:-1]], 1.1, 'Enamel', OR, seg=7, closed=True); m.box((124, -8, 296), (127, 8, 311), 'Enamel', OR, .5); [m.tube([(126, s * 6, 299), (c - R_ + 3, s * 7, 304.4)], .9, 'Enamel', OR, seg=6) for s in (-1, 1)]
    n = 12; rr = lambda k: R_ * (1 - .48 * (k / 5) ** .7)
    for i in range(n):
        for d in (1, -1): m.tube([(c + rr(k) * math.cos(6.2832 * (i + .5 * d * k) / n), rr(k) * math.sin(6.2832 * (i + .5 * d * k) / n), 304 - 8.4 * k - (2 if (i, k) == (3, 5) else 0)) for k in range(6)], .32, 'Wool', (.75, .74, .70), seg=3)
    p = Model('Gym_Pads'); [p.box((0, -150 + 100 * i + .6, 14), (6, -50 + 100 * i - .6, 196), 'Plain', NAVY, 2.4, seg=3) for i in range(3)]; [p.box((-.2, -150 + 100 * i, 13), (1, -50 + 100 * i, 197), 'Plain', DARK, .1) for i in range(3)]
def ropes():
    """Four climbing ropes, drawn up and tied to one another out of reach. Zero is the beam."""
    m = Model('Gym_ClimbRopes'); T = (.55, .42, .26); r = random.Random(5); m.box((-6, -170, -6), (6, 170, 2), 'Steel', (.3, .33, .35), .5)
    for i in range(4):
        y = -150 + 100 * i; m.box((-5, y - 5, -14), (5, y + 5, -5), 'Steel', (.4, .4, .4), .8); e = -26 + 17 * i; P_ = curve([(0, y, -12), (0, y * .97, -70), (2, y * .7, -170), (3, e * .7, -262), (0, e * .45, -300), (4, e * .5 + 12 * (-1) ** i, -346), (8 - 3 * i, e * .6, -300), (6 - 2 * i, e * .5 - 9 * (-1) ** i, -258), (4 - 5 * i, e * .6, -330 - 8 * i), (4 - 5 * i, e * .62, -392 - 9 * i)], 6); m.tube(P_, 1.9, 'Wool', T, seg=7); q = Vector(P_[-1]); m.tube([q + Vector((0, 0, 3)), q - Vector((0, 0, 9))], [2.6, 3.1], 'Plain', (.05, .04, .035), seg=9)
    [m.tube([(9.5 * math.cos(t) + 2, 13 * math.sin(t), -300 + 1.8 * k + 1.2 * math.sin(3 * t)) for t in np.linspace(0, 6.2832, 15)[:-1]], 1.0, 'Wool', (.6, .06, .05), seg=5, closed=True) for k in range(4)]
def highbay():
    m = Model('Gym_DeadLamp'); m.tube([(0, 0, 0), (0, 0, -40)], .5, 'Steel', (.4, .4, .4), seg=5); m.lathe([[9, -58], [10, -56], [10, -42], [6, -40]], 'Steel', (.5, .52, .54), seg=18); m.lathe([[27, -92], [26, -90], [15, -66], [8, -57]], 'Steel', (.46, .48, .50), seg=26, cap=False); m.lathe([[25, -91], [14, -66], [7, -58]], 'Steel', (.7, .7, .7), seg=22, cap=False); m.ball((0, 0, -74), (5, 5, 9), 'Plain', (.55, .56, .55), seg=12, rings=8)
    for t in np.linspace(0, 6.2832, 9)[:-1]: m.tube([(27 * math.cos(t), 27 * math.sin(t), -92), (16 * math.cos(t), 16 * math.sin(t), -103), (0, 0, -106)], .3, 'Steel', (.4, .4, .4), seg=4)
    m.tube([(16 * math.cos(t), 16 * math.sin(t), -103) for t in np.linspace(0, 6.2832, 15)[:-1]], .3, 'Steel', (.4, .4, .4), seg=4, closed=True)
def flags():
    r = np.random.default_rng(8); u_ = lambda k: SPOT['flag%d' % k]
    for k in range(8):      # looks to +y, hangs from a rod; zero is the middle of the rod
        m = Model('Gym_Flag%d' % k); w, h = 104, 118; u0, v0, u1, v1 = u_(k); n, q = 14, 9; ph = r.uniform(0, 6, 3); m.tube([(-w / 2 - 5, 3, 0), (w / 2 + 5, 3, 0)], 1.2, 'Pine', (.7, .5, .35), seg=6); m.tube([(-w / 2 - 3, 3, 0), (0, 1, 22), (w / 2 + 3, 3, 0)], .25, 'Wool', (.7, .68, .6), seg=4)
        f = lambda i, j, d=0: (-w / 2 + w * i / n, 3 + d + (1.5 * math.sin(i * .9 + ph[0]) + 1.0 * math.sin(i * 1.7 + ph[1])) * (1 - j / q) + 2.4 * (1 - j / q) ** 2, -h * (1 - j / q) + 1.2 * math.sin(i * .8 + ph[2]) * (1 - j / q))
        for d, mt, sg in ((0, 'School', 1), (-.35, 'Wool', -1)): V = [f(i, j, d) for j in range(q + 1) for i in range(n + 1)]; F = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i][::sg] for j in range(q) for i in range(n)]; m.add(V, F, mt, (1, 1, 1) if d == 0 else (.12, .12, .14), uv=[[(u1 + (u0 - u1) * (1 - (z % (n + 1)) / n), v0 + (v1 - v0) * (z // (n + 1)) / q) for z in fc] for fc in F] if d == 0 else None, smooth=True)

# ---------------------------------------------------------------- beds and who is in them
def under(name):
    """What a blanket falls on: a camp bed and a sleeper, the head towards -x and outside the blanket. For cottage.drape()."""
    m = Model('Under'); P_ = 'Plain'; m.box((-98, -37, 39), (98, 37, 45), P_, bevel=2)
    if name == 'Gym_SideLow':      # on the side, knees drawn up a little: shoulder, waist, hip, knees, feet
        for c, r in (((-44, -3, 57), (15, 13, 14)), ((-27, -4, 54), (19, 12, 12)), ((-10, -5, 53), (18, 12, 11.5)), ((4, -5, 55), (16, 13, 14))): m.ball(c, r, P_)
        for y, z in ((0, 56), (-3, 50)): m.tube([(6, y - 3, z), (42, y + 17, z - 2)], [9.6, 6.8], P_, seg=12); m.ball((42, y + 17, z - 2), 7, P_); m.tube([(42, y + 17, z - 2), (74, y - 2, z - 4)], [6.6, 4.4], P_, seg=10); m.ball((79, y - 1, z - 3), (8.5, 5, 5), P_)
        m.tube([(-44, 8, 62), (-26, 19, 54), (-46, 23, 50)], [5.6, 4.6, 4], P_, seg=10); return m, (150, 150), (22, 2), 2, 3.6
    for c, r in (((-40, 0, 51), (18, 20, 12)), ((-20, 0, 50), (21, 17, 11.5)), ((2, 0, 49.6), (19, 17, 10.5))): m.ball(c, r, P_)      # on the back, the feet up, one knee a little bent
    for s, k in ((-1, 57), (1, 51)): m.tube([(8, s * 9, 50), (46, s * 12, k)], [9, 6.8], P_, seg=12); m.ball((46, s * 12, k), 7, P_); m.tube([(46, s * 12, k), (82, s * 10, 49)], [6.6, 4.8], P_, seg=10); m.ball((87, s * 12, 53), (5, 4.6, 9), P_)
    for s in (-1, 1): m.tube([(-44, s * 20, 51), (-20, s * 25, 48), (-4, s * 13, 56)], [5.6, 4.6, 4], P_, seg=10)
    return m, (156, 152), (22, 0), -2, 3.6
def tucked(G_, s):
    """One long side pushed in under the bed's edge, s: which. The other one hangs."""
    G_ = G_.copy(); n = len(G_); rows = range(n // 2, n) if s * (G_[-1, 0, 1] - G_[0, 0, 1]) > 0 else range(n // 2, -1, -1)
    for i in range(G_.shape[1]):
        d = None; last = None
        for j in rows:
            p = G_[j, i].copy()
            if d is None and s * p[1] > 37.0: d = 0.
            elif d is not None: d += float(np.linalg.norm(p - last))
            last = p
            if d is not None: e = min(d, 17.); G_[j, i] = (p[0] if e < 17 else G_[j, i][0], s * (38.8 if e < 5.5 else 38.8 - (e - 5.5)), 44.6 - e + .5 * math.sin(p[0] * .31) if e < 5.5 else 39.1 - .02 * j)
    return G_
def settle(G_, side):
    """Wool sinks into the hollows of a sleeper: beside the body, at the waist, between knees and feet."""
    G_ = G_.copy(); x, y, z = G_[..., 0], G_[..., 1], G_[..., 2]; t = np.clip((np.abs(y) - 11) / 26, 0, 1); d = lambda c, w: np.exp(-((x - c) / w) ** 2)
    g = (1 - .50 * np.sin(math.pi * t)) * (1 - (.30 * d(-21, 11) + .26 * d(62, 9) if side else .16 * d(-16, 12) + .24 * d(24, 11) + .30 * d(66, 11))); G_[..., 2] = np.where(z > 45.5, 45.5 + (z - 45.5) * g, z); return G_
COVERS = ('Gym_SideLow', 'Gym_BackLow')
def covers():
    for n in COVERS:
        if not os.path.exists(WORK + 'cloth/%s.npy' % n): subprocess.run([sys.executable, os.path.abspath(__file__), 'drape', n], check=True)
def cot(m, tint, sag=1.2):
    """An army bed: canvas on two poles, three pairs of crossed legs."""
    for s in (-1, 1): m.tube([(-96, s * 34, 42), (96, s * 34, 42)], 1.6, 'Steel', (.62, .64, .65), seg=8); [m.ball((x, s * 34, 42), 1.9, 'Plain', DARK, seg=8, rings=5) for x in (-96, 96)]
    m.sheet(lambda u, v: (-94 + 188 * u, -35 + 70 * v, 43.8 - sag * math.sin(math.pi * v) * (.6 + .4 * math.sin(math.pi * u))), 8, 6, 'Canvas', tint, size=(188, 70)); m.sheet(lambda u, v: (-94 + 188 * u, 35 - 70 * v, 42.6 - sag * math.sin(math.pi * v)), 6, 4, 'Canvas', tuple(.8 * q for q in tint), size=(188, 70)); [m.tube([(-94, s * 35.6, 42.8), (94, s * 35.6, 42.8)], 1.9, 'Canvas', tint, seg=7) for s in (-1, 1)]
    for x in (-78, 0, 78): [m.tube([(x + s * 1.3, s * -33, 41), (x + s * 1.3, s * 27, 1)], 1.3, 'Steel', (.62, .64, .65), seg=7) for s in (-1, 1)]; [m.ball((x + s * 1.3, s * 27, 1.4), 1.9, 'Plain', DARK, seg=7, rings=5) for s in (-1, 1)]; m.tube([(x - 1.6, 0, 20), (x + 1.6, 0, 20)], .8, 'Plain', DARK, seg=6)
    return m
GREEN = (.17, .20, .13)
def pillow(m, at, yaw=0, tint=(.66, .68, .70), dent=0., seed=1):
    m.at(at, (0, 0, yaw)); r = random.Random(seed); ph = r.uniform(0, 6)
    def f(u, v): a = 6.2832 * u; t = math.pi * v; q = math.sin(t) ** .55; x, y = 17 * q * abs(math.cos(a)) ** .7 * np.sign(math.cos(a)), 26 * q * abs(math.sin(a)) ** .7 * np.sign(math.sin(a)); return (x, y, 5.6 - 5.4 * math.cos(t) - dent * math.exp(-((x / 9) ** 2 + (y / 11) ** 2)) * (t > 1.57) + .5 * math.sin(4 * a + ph))
    m.sheet(f, 22, 10, 'Canvas', tint, size=(80, 36)); m.at()
def beds():
    cot(Model('Gym_Cot'), GREEN)
    # folded blanket and pillow, as one was asked to leave them
    for k, (t, c2) in enumerate((((.21, .22, .24), (.55, .52, .46)), ((.10, .15, .26), (.5, .5, .5)), ((.36, .30, .22), (.35, .08, .06)))):
        m = Model('Gym_Folded%d' % k); r = random.Random(k + 3); m.at((-66, 0, 42.6), (0, 0, r.uniform(-4, 4)))
        for i in range(4): e = r.uniform(-.8, .8); m.extrude([(-17 + e, .3 + 2.9 * i), (14 + e, .2 + 2.9 * i)] + [(14 + e + 1.6 * math.sin(q), 1.6 + 2.9 * i - 1.4 * math.cos(q)) for q in np.linspace(.3, 2.8, 5)] + [(14 + e, 3.0 + 2.9 * i), (-17 + e, 2.9 + 2.9 * i)], 1, -25, 25, 'Wool', tuple(q * (1, .94, 1.04, .98)[i] for q in t), smooth=True, cuts=4, bend=lambda v, i=i: (v[0], v[1], v[2] + .5 * math.sin(v[1] * .11 + i) + .35 * math.sin(v[0] * .2)))
        m.box((-16, 12, 11.9), (15.4, 15, 12.5), 'Wool', c2, .2); m.at(); pillow(m, (-66 + r.uniform(-2, 2), r.uniform(-2, 2), 53.4), r.uniform(-9, 9), seed=k)
    for k, (key, t, hat, tilt) in enumerate((('Gym_SideLow', (.24, .25, .27), (.30, .05, .045), 0), ('Gym_BackLow', (.09, .14, .25), (.07, .075, .08), 0), ('Gym_SideLow', (.38, .32, .23), (.10, .16, .13), 1), ('Gym_BackLow', (.26, .10, .08), (.16, .13, .10), 1))):
        m = Model('Gym_Sleeper%d' % k); cot(m, GREEN, .4); G_ = tucked(settle(cottage.finer(np.load(WORK + 'cloth/%s.npy' % key), 1.0, 5), key == 'Gym_SideLow'), 1 if k < 2 else -1); nv, nu = G_.shape[0] - 1, G_.shape[1] - 1; G_[..., 2] = np.maximum(G_[..., 2] + .3, .5); f = lambda u, v: tuple(G_[int(round(v * nv)), int(round(u * nu))]); n0 = len(m.bm.faces); m.sheet(f, nu, nv, 'Wool', t, size=(150, 156))
        E = [f(i / nu, 0) for i in range(nu)] + [f(1, j / nv) for j in range(nv)] + [f(1 - i / nu, 1) for i in range(nu)] + [f(0, 1 - j / nv) for j in range(nv)]; m.tube(E, .55, 'Wool', tuple(.7 * q for q in t), seg=4, closed=True); shade(m, n0, lambda x, y, z: .72 + .28 * min(1, max(0, z - 6) / 34))
        side = key == 'Gym_SideLow'; hx, hy, hz = (-72, 0, 56.6) if side else (-73, 0, 58); pillow(m, (-77, 0, 43.4), 3 * (-1) ** k, dent=4.4, seed=k); SK = ((.42, .27, .20), (.30, .19, .13), (.20, .12, .085), (.46, .32, .25))[k]
        # a head: turned away or a cap down to the eyes, the blanket up to the chin
        m.at((hx, hy, hz), (0, 0, 0)); m.ball((0, 0, 0), (11.6, 9.0 if side else 8.2, 8.2 if side else 9.4), 'Plain', SK, seg=18, rings=12)
        if side: m.ball((3.0, 8.4, -.6), (2.0, 1.6, 1.5), 'Plain', SK, seg=8, rings=6); m.ball((1.4, .5, 8.0), (3.0, 1.9, .8), 'Plain', SK, seg=9, rings=6)
        else: m.ball((3.4, 0, 9.2), (2.2, 1.5, 1.9), 'Plain', SK, seg=8, rings=6); [m.ball((.4, s * 8.0, -.4), (3.0, .9, 1.9), 'Plain', SK, seg=8, rings=6) for s in (-1, 1)]
        ax = (0, 90 if False else -78, 0)
        def cap(u, v, o=0.): a = 6.2832 * u; q = (1 - v ** 2.2) ** .5; w = 1 + .02 * math.cos(24 * a); return ((-1.4 if side else -1.6) - 12.0 * (1 - (1 - v) ** 1.6) * 1.02, (9.9 if side else 9.1) * q * w * math.cos(a), (9.0 if side else 10.3) * q * w * math.sin(a))
        m.sheet(cap, 48, 8, 'Wool', hat, size=(56, 18)); m.tube([(-1.0, (10.0 if side else 9.2) * math.cos(t_), (9.1 if side else 10.4) * math.sin(t_)) for t_ in np.linspace(0, 6.2832, 25)[:-1]], 1.5, 'Wool', tuple(.8 * q for q in hat), seg=7, closed=True); m.at()
def shoe(m, s, tint, high=8.5, sole=(.50, .49, .46)):
    n = 14; T_ = [2 * math.pi * i / n for i in range(n)]; o = lambda t, k=1.: (k * 14 * s * math.cos(t) + (.8 if math.cos(t) > 0 else 0), k * s * (4.8 + .8 * math.cos(t - .4)) * math.sin(t) * (1 - .12 * math.exp(-((math.cos(t) + .15) / .35) ** 2))); m.extrude([o(t) for t in T_], 2, 0, 2.4 * s, 'Plain', sole)
    R_ = [(0, 13.6, 4.8, 2.4), (-.4, 13.2, 4.8, 4.6), (-2.2, 11, 4.5, 7.0), (-5.6, 7.8, 4.1, high), (-6.4, 6.8, 3.9, high + 1.8), (-6.4, 6.0, 3.2, high + 1.4), (-6.0, 5.8, 3.0, 4.2)]
    f = lambda u, v: (lambda q, a: ((q[0] + q[1] * math.cos(a)) * s, q[2] * math.sin(a) * s, (q[3] + (.9 * -math.cos(a) if q[3] > 8 else 0)) * s))(R_[int(round(v * (len(R_) - 1)))], 6.2832 * u); m.sheet(f, n, len(R_) - 1, 'Plain', tint, size=(50, 24)); m.add([f(i / n, 1) for i in range(n)], [list(range(n))], 'Plain', DARK); [m.tube([(x * s, -2 * s, z * s), (x * s, 2 * s, (z + .2) * s)], .3, 'Wool', (.7, .7, .66), seg=3) for x, z in ((5.4, 6.4), (3.6, 7.4), (1.8, 8.3))]
def shoes():
    for i, (s, t, h, sl) in enumerate(((1, (.09, .06, .04), 13, DARK), (.94, (.30, .31, .33), 8.4, (.6, .6, .57)), (.88, (.16, .05, .06), 8.0, DARK), (1.02, (.03, .03, .034), 10, DARK), (.62, (.50, .045, .035), 8.4, (.66, .65, .6)))):
        m = Model('Gym_Shoes%d' % i); [(m.at((0, k * 6.4 * s, 0), (0, 0, k * 3 + 2 * i - 3)), shoe(m, s, t, h, sl)) for k in (-1, 1)]; m.at()

# ---------------------------------------------------------------- lamps, heat, tables
def flood():
    """Two battery floodlights on one stand. Zero on the floor; the heads look to +x and up."""
    m = Model('Gym_Flood'); Y = (.60, .42, .03); m.tube([(0, 0, 26), (0, 0, 178)], 1.7, 'Steel', (.5, .5, .5), seg=9); m.tube([(0, 0, 60), (0, 0, 122)], 2.4, 'Steel', (.06, .06, .065), seg=9); [m.ball((0, 0, z), 3.4, 'Plain', DARK, seg=9, rings=6) for z in (62, 122)]
    for a in (.5, 2.6, 4.7): c, s = math.cos(a), math.sin(a); m.tube([(0, 0, 62), (56 * c, 56 * s, 2)], 1.5, 'Steel', (.06, .06, .065), seg=7); m.tube([(0, 0, 28), (30 * c, 30 * s, 30)], .9, 'Steel', (.5, .5, .5), seg=6); m.ball((56 * c, 56 * s, 2), 2.6, 'Plain', DARK, seg=8, rings=5)
    m.tube([(0, -34, 178), (0, 34, 178)], 1.6, 'Steel', (.06, .06, .065), seg=8)
    for y, t in ((-24, 50), (24, 42)):
        m.at((2, y, 190), (0, -t, 4 * (1 if y > 0 else -1))); m.box((-5, -17, -13), (3, 17, 13), 'Plain', Y, 1.4, seg=2); m.box((3, -15.6, -11.6), (4, 15.6, 11.6), 'Plain', DARK, .3); [m.box((4, a, b), (4.5, a + 13.4, b + 9.6), 'GymFlood', bevel=0) for a in (-14.4, 1) for b in (-10.6, 1)]; [m.box((-8, -14 + 4 * i, -11), (-5, -12.6 + 4 * i, 11), 'Plain', DARK, .2) for i in range(8)]; m.tube([(-1, -18.6, 0), (-1, -18.6, -15), (-1, 18.6, -15), (-1, 18.6, 0)], .9, 'Steel', (.06, .06, .065), seg=6); m.at()
    m.at((-26, 14, 0), (0, 0, 20)); m.box((-15, -10, 0), (15, 10, 21), 'Plain', Y, 1.4, seg=2); m.box((-13, -10.6, 4), (13, 10.6, 17), 'Plain', DARK, .6); m.box((-9, 10.6, 12), (-3, 11, 15), 'GymLed', bevel=0); m.tube(curve([(-10, 0, 21), (-9, 0, 26), (9, 0, 26), (10, 0, 21)], 3), 1.1, 'Plain', DARK, seg=7); m.at(); cord(m, [(-20, 8, 16), (-10, 4, 8), (-4, 2, 40), (-2.4, 1, 110), (-3, 6, 172), (-6, 20, 186)], False, .5)
def heater():
    """A camping heater on its bottle, two bright dishes. It looks to +x."""
    m = Model('Gym_Heater'); m.lathe([[13, 0], [13, 3], [14.6, 6], [14.8, 24], [12, 31], [6, 34], [5, 35]], 'Enamel', (.60, .60, .56), seg=26); m.lathe([[8.6, 32], [9, 33], [9, 41], [8.4, 42]], 'Enamel', (.5, .5, .47), seg=20, cap=False); m.tube([(0, 0, 34), (0, 0, 52)], 1.6, 'Steel', BRASS, seg=8); m.ball((4, 0, 44), (3, 3, 2.6), 'Plain', (.4, .05, .04), seg=9, rings=6)
    for y in (-17, 17):
        m.tube([(0, 0, 50), (-2, y * .6, 56), (-3, y, 62)], 1.2, 'Steel', (.5, .5, .5), seg=7); m.at((0, y, 64), (0, 74, 0)); m.lathe([[3, -7], [5, -6], [12, -1], [14.6, 3], [15, 3.4], [14, 3.2], [11, 0], [4, -4]], 'Chrome', ALU, seg=26, cap=False); m.lathe([[5.4, -4.6], [6.6, -2], [6.2, 1.4], [3, 2.6], [.1, 2.8]], 'GymHeat', seg=20, cap=False); [m.tube([(-14, q, 3.6 + .4 * math.cos(q)), (0, q * 1.05, 5.4), (14, q, 3.6)], .22, 'Steel', (.5, .5, .5), seg=4) for q in (-7, -2.4, 2.4, 7)]; m.at()
    m.box((-24, -26, -.4), (26, 26, .5), 'Steel', (.5, .5, .5), .2)
def table(name, l, top_=(.56, .54, .50)):
    m = Model(name); w = 38; m.box((-w, -l, 71.4), (w, l, 74.6), 'Enamel', top_, 1.0, seg=2); m.box((-w - .5, -l - .5, 72), (w + .5, l + .5, 74), 'Plain', (.05, .05, .055), .9)
    for s in (-1, 1): [m.tube(curve([(x, s * (l - 14), 71), (x * 1.05, s * (l - 12), 30), (x * 1.1, s * (l - 10), 2)], 3), 1.5, 'Steel', (.32, .33, .35), seg=8) for x in (-28, 28)]; m.tube([(-31, s * (l - 10), 3), (31, s * (l - 10), 3)], 1.5, 'Steel', (.32, .33, .35), seg=8); m.tube([(-29, s * (l - 12), 38), (29, s * (l - 12), 38)], 1.1, 'Steel', (.32, .33, .35), seg=7); m.tube([(0, s * (l - 13), 38), (0, s * (l - 60), 70.6)], .9, 'Steel', (.32, .33, .35), seg=6)
    return m
def chair():
    """A folding chair of steel; whoever sits looks to +x."""
    m = Model('Gym_Chair'); S_ = (.34, .32, .28)
    for s in (-1, 1): m.tube([(20, s * 20, 0), (-6, s * 20, 48), (-19, s * 19.4, 80)], 1.3, 'Steel', S_, seg=8); m.tube([(-22, s * 18, 0), (12, s * 18, 44)], 1.3, 'Steel', S_, seg=8); [m.ball((x, s * y, 1), 1.7, 'Plain', DARK, seg=7, rings=5) for x, y in ((20, 20), (-22, 18))]
    m.tube([(-19, -19.4, 80), (-19.6, -14, 82), (-19.6, 14, 82), (-19, 19.4, 80)], 1.3, 'Steel', S_, seg=8); m.tube([(12, -20, 14), (12, 20, 14)], .8, 'Steel', S_, seg=6); m.tube([(-16, -18, 8), (-16, 18, 8)], .8, 'Steel', S_, seg=6); m.sheet(lambda u, v: (-18 + 38 * u, -18.4 + 36.8 * v, 45.6 - 1.4 * math.sin(math.pi * u) * math.sin(math.pi * v) - 1.6 * max(0, u - .85) / .15), 8, 6, 'Steel', S_, size=(38, 37)); m.box((-18, -18.4, 43.4), (19, 18.4, 44), 'Steel', S_, .2)
    for d in (0, -.8): m.sheet(lambda u, v, d=d: (-16.2 - 4.2 * v - 1.8 * math.sin(math.pi * u) + d, -18.6 + 37.2 * u, 62 + 18 * v), 8, 2, 'Steel', S_, size=(37, 18))
def things():
    # her table: the list, a lamp, name tags, a bell, the map
    m = Model('Gym_Desk'); Z = 0; m.at((-14, -8, 0), (0, 0, 5)); m.box((-23, -17, 0), (23, 17, .5), 'Pine', (.42, .30, .2), .2); SC(m, [(-20.6, -16, .62), (-20.6, 16, .62), (21.4, 16, .62), (21.4, -16, .62)], 'list'); m.box((20, -5, .4), (23.6, 5, 2.2), 'Chrome', ALU, .5); m.tube([(-4, 12, 1.2), (9, 19, 1.1)], .42, 'Plain', (.04, .07, .3), seg=6); m.tube(curve([(9, 19, 1.1), (15, 22, .3), (22, 16, .4), (22, 7, 1.6)], 4), .12, 'Wool', (.8, .8, .75), seg=3); m.at()
    m.at((-6, 50, .1), (0, 0, -8)); SC(m, [(-19, -26, .06), (-19, 26, .06), (19, 26, .1), (19, -26, .1)], 'map'); m.at((10, -52, 0), (0, 0, 14)); m.box((-12, -17, 0), (12, 17, 8), 'Carton', (1, 1, 1), .4); r = random.Random(4)
    for i in range(8): m.at((r.uniform(-24, 16), -50 + r.uniform(-14, 26) if i < 4 else -52 + r.uniform(-9, 9), .15 + .1 * i if i < 4 else 8.3 + .15 * i), (0, 0, r.uniform(-50, 50))); (i >= 4 or m.M) and SC(m, [(-3.6, -6.4, 0), (-3.6, 6.4, 0), (3.6, 6.4, 0), (3.6, -6.4, 0)], 'tag%d' % i)
    m.at((16, 26, 0)); m.lathe([[5.4, 0], [5.6, .6], [5.2, 1], [4.4, 3.6], [1, 5.4], [.5, 6.4], [.9, 7]], 'Steel', BRASS, seg=20); m.at((22, 60, 0)); m.lathe([[4.8, 0], [5, .5], [5, 22], [4, 24.6], [3.8, 25], [4.2, 25.4], [4.2, 31], [.1, 31.6]], 'Enamel', (.05, .12, .10), seg=20, cap=False); m.at()
    l = Model('Gym_Lantern'); l.lathe([[8, 0], [8.6, .8], [8.6, 5], [7, 7]], 'Plain', (.10, .16, .08), seg=24); l.lathe([[6.4, 7], [6.6, 8], [6.6, 21], [6.2, 22]], 'GymLamp', seg=22, cap=False); l.lathe([[7.6, 21.6], [8.2, 22.4], [6, 25.6], [.1, 26.4]], 'Plain', (.10, .16, .08), seg=24, cap=False); [l.tube([(7.4 * math.cos(t), 7.4 * math.sin(t), 6), (7.6 * math.cos(t), 7.6 * math.sin(t), 22)], .5, 'Plain', DARK, seg=5) for t in (.4, 1.97, 3.54, 5.11)]; l.tube(curve([(0, -7.4, 23), (0, -8, 30), (0, 0, 34), (0, 8, 30), (0, 7.4, 23)], 4), .4, 'Steel', (.5, .5, .5), seg=5)
    # the other table: urn, paper cups in towers, bread, water
    u = Model('Gym_Urn'); u.lathe([[15, 0], [16, 1], [16, 5], [14.4, 6], [14.6, 7], [14.6, 47], [15.6, 48], [15.4, 50], [10, 54], [3, 56], [2.6, 58], [3.4, 60], [.1, 61.4]], 'Chrome', ALU, seg=36, cap=False); [u.tube(curve([(0, s * 14.4, 42), (0, s * 20, 42), (0, s * 20, 34), (0, s * 14.4, 34)], 3), 1.1, 'Plain', DARK, seg=7) for s in (-1, 1)]; u.tube([(14, 0, 11), (20, 0, 11)], 1.6, 'Chrome', ALU, seg=9); u.tube([(19, 0, 13), (19.4, 0, 7)], [1.6, 1.2], 'Chrome', ALU, seg=9); u.tube([(18.6, 0, 12), (17, 0, 18)], .9, 'Plain', DARK, seg=7); u.tube([(14.9, 0, 18), (16, 0, 20), (16, 0, 40), (14.9, 0, 42)], .8, 'Glass', seg=7); u.box((13.6, -5, 1.4), (16.4, 5, 4.6), 'Plain', DARK, .4)
    def paper(m, x, y, z=0, n=1): 
        for k in range(n): m.at((x, y, z + 1.15 * k)); m.lathe([[2.9, 0], [4.0, 9.4], [4.25, 9.6], [4.1, 9.9]] if k in (0, n - 1) else [[3.75, 7.6], [4.0, 9.4], [4.25, 9.6]], 'Plain', (.78, .77, .72), seg=14, cap=False)
        m.at((x, y, z)); m.add([(3.0 * math.cos(q), 3.0 * math.sin(q), .9 + 1.15 * (n - 1)) for q in np.linspace(0, 6.2832, 13)[:-1]], [list(range(12))], 'Plain', (.70, .69, .65)); m.at()
    c = Model('Gym_Cups'); [paper(c, x, y, 0, n) for x, y, n in ((-9, -8, 16), (0, -10, 9), (-8, 2, 22), (3, 1, 5))]
    c = Model('Gym_CupsUsed'); r = random.Random(6)
    for i in range(7): x, y = r.uniform(-24, 24), r.uniform(-34, 34); paper(c, x, y) if i != 3 else (c.at((x, y, 3.5), (0, 84, 40)), c.lathe([[2.9, 0], [4.0, 9.4], [4.25, 9.6], [4.1, 9.9]], 'Plain', (.78, .77, .72), seg=14, cap=False), c.at())
    b = Model('Gym_Supper'); b.box((-19, -28, 0), (19, 28, .8), 'Plain', (.10, .16, .30), .3); [b.box(p, q, 'Plain', (.10, .16, .30), .3) for p, q in (((-19, -28, 0), (-18, 28, 9)), ((18, -28, 0), (19, 28, 9)), ((-19, -28, 0), (19, -27, 9)), ((-19, 27, 0), (19, 28, 9)))]      # a bread tray, a few rolls left
    for i in range(7): x, y = r.uniform(-12, 12), -20 + 6.4 * i; b.ball((x, y, 4.2), (5.4, 4.2, 3.6), 'Plain', (.42, .24, .10), seg=12, rings=8)
    j = Model('Gym_Jug'); j.lathe([[13, 0], [14, 1.4], [14, 30], [12, 36], [5, 40], [3.4, 42], [3.4, 45], [.1, 45.4]], 'Plain', (.30, .42, .50), seg=20); j.tube(curve([(9, 0, 37), (13, 0, 42), (5, 0, 46), (2, 0, 43)], 4), 1.0, 'Plain', (.2, .3, .4), seg=6); [j.lathe([[14.1, z], [14.5, z + 1], [14.1, z + 2]], 'Plain', (.25, .36, .44), seg=20, cap=False) for z in (9, 18, 27)]
    s = Model('Gym_CoffeeSign'); s.add([(0, -15, 0), (0, 15, 0), (-4, 15, 20), (-4, -15, 20), (-9, 15, 0), (-9, -15, 0)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'Plain', (.7, .69, .64)); SC(s, [(.2, -14.8, .3), (.2, 14.8, .3), (-3.75, 14.8, 19.8), (-3.75, -14.8, 19.8)][::1], 'coffee') if False else SC(s, [(.2, 14.8, .3), (.2, -14.8, .3), (-3.75, -14.8, 19.8), (-3.75, 14.8, 19.8)], 'coffee')
    k = Model('Gym_Cartons'); 
    for x, y, z, a in ((0, 0, 0, 4), (-2, 52, 0, -7), (1, 22, 38.2, 9)): k.at((x, y, z), (0, 0, a)); k.box((-20, -24, 0), (20, 24, 38), 'Carton', (1, 1, 1), .7); k.box((-20.1, -2.6, 37.8), (20.1, 2.6, 38.15), 'Plain', (.40, .28, .14), 0); SC(k, [(-20.3, -14, 12), (-20.3, 14, 12), (-20.3, 14, 26), (-20.3, -14, 26)], 'box')
    k.at()
    w = Model('Gym_Easel'); [w.tube([(0, s * 40, 0), (6, s * 34, 182)], 1.5, 'Steel', (.5, .5, .5), seg=7) for s in (-1, 1)]; w.tube([(46, 0, 0), (7, 0, 176)], 1.4, 'Steel', (.5, .5, .5), seg=7); w.box((1.0, -47, 96), (3.6, 47, 162), 'Plain', (.60, .61, .60), .5); w.box((-3, -47, 93), (3.6, 47, 96), 'Steel', (.6, .6, .6), .5); SC(w, [(.8, -45, 98.4), (.8, 45, 98.4), (.8, 45, 159.6), (.8, -45, 159.6)], 'beds'); [w.tube([(-1.2, y, 96.8), (-1.2, y + 11, 96.8)], .8, 'Plain', t, seg=7) for y, t in ((-20, (.5, .05, .04)), (6, (.05, .06, .2)))]
    # on the bed without a blanket: a vest, folded, and a clock that rings at two
    v = Model('Gym_Vest'); 
    for i in range(3): v.box((-15, -19, .1 + 1.7 * i), (15, 19, 1.7 + 1.7 * i), 'Canvas', (.62, .80, .04), .8, seg=3)
    [v.box((x, -19.2, 5.2), (x + 5, 19.2, 5.5), 'Chrome', ALU, 0) for x in (-9, 5)]; SC(v, [(-2, -12, 5.6), (-2, 12, 5.6), (3.4, 12, 5.6), (3.4, -12, 5.6)], 'vest'); v.at((-2, 30, 0), (0, 0, 24)); v.lathe([[.1, 0]] * 2, 'Plain', DARK, seg=4) if False else None; v.box((-3, -6, 0), (3, 6, 9), 'Plain', (.5, .06, .045), 1.6, seg=3); v.box((-3.2, -4.6, 2), (-2.9, 4.6, 7.4), 'Plain', DARK, .1); [v.box((-3.4, y, 3), (-3.2, y + .5, 6.4), 'GymExit', bevel=0) for y in (-3.4, -1.2, 1.2, 3.2)]; v.at()
def onwalls():
    m = Model('Gym_Walls'); P_ = 'Plain'
    # the painted wall of the first years, and their drawings
    s = -1; m.box((820, -W, 96), (1120, -W + 1.4, 216), 'Pine', (.6, .48, .36), .5, along=0) if False else None; onside(m, 1, 560, 170, 300, 120, 'mural'); [m.box((560 + a - 2.4, W - 1, 170 + b - 2.4), (560 + a + 2.4, W - .4, 170 + b + 2.4), 'Plain', (.6, .56, .4), 0) for a in (-150, 150) for b in (-60, 60)]
    r = random.Random(12)
    for i in range(12): x = 1190 + 62 * (i % 6) + r.uniform(-4, 4); z = 206 - 52 * (i // 6) + r.uniform(-4, 4); onside(m, 1, x, z, 47, 35, 'art%d' % i, .7 + .05 * i)
    onside(m, -1, 1180, 160, 60, 80, 'rules'); onfar(m, L - .6, 640, 160, 61, 41, 'gone'); onside(m, -1, 1238, 212, 0.1, .1, 'tape') if False else None
    b = Model('Gym_Score'); b.box((-110, -14, -48), (110, -1, 48), P_, DARK, 1.2); SC(b, [(107, -14.4, -45), (-107, -14.4, -45), (-107, -14.4, 45), (107, -14.4, 45)][::1], 'score') if True else None
    c = Model('Gym_Clock'); c.at((0, 0, 0), (0, -90, 0)); c.lathe([[24, 0], [25, .6], [25, 5], [23, 7], [22, 5.4]], P_, DARK, seg=36, cap=False); c.at(); c.card([(-5.5, -22, -22), (-5.5, 22, -22), (-5.5, 22, 22), (-5.5, -22, 22)], 'School', SPOT['clock']) if False else None; n = 32; u0, v0, u1, v1 = SPOT['clock']; q = lambda t: (-5.5, 22.6 * math.cos(t), 22.6 * math.sin(t)); c.add([q(6.2832 * i / n) for i in range(n)], [list(range(n))], 'School', uv=[[((u0 + u1) / 2 + (u1 - u0) / 2 * .98 * math.cos(6.2832 * i / n), (v0 + v1) / 2 + (v1 - v0) / 2 * .98 * math.sin(6.2832 * i / n)) for i in range(n)]]); [c.tube([(-7, 22 * math.cos(t), 22 * math.sin(t)), (-10, 12 * math.cos(t), 12 * math.sin(t)), (-10.4, 0, 0)], .3, 'Steel', (.5, .5, .5), seg=4) for t in np.linspace(0, 6.2832, 9)[:-1]]; c.tube([(-7, 23 * math.cos(t), 23 * math.sin(t)) for t in np.linspace(0, 6.2832, 25)[:-1]], .4, 'Steel', (.5, .5, .5), seg=4, closed=True)
    q = Model('Gym_Quiet'); SC(q, [(8.0 if False else 0, 0, 0)] * 4, 'quiet') if False else None; q.box((-.1, -21, -8.5), (.05, 21, 8.5), P_, (.7, .69, .64), 0); q.card([(.12, 20.6, -8), (.12, -20.6, -8), (.12, -20.6, 8), (.12, 20.6, 8)], 'School', SPOT['quiet']); [q.box((.1, s * 20 - 2.4, 5.6), (.2, s * 20 + 2.4, 9), P_, (.5, .46, .3), 0) for s in (-1, 1)]
    k = Model('Gym_Janitor')       # behind the door: shelves, mops, the grey bin
    a0, a1 = JAN; k.box((L + 14, a0 - 30, -2), (L + 150, a1 + 30, 0), 'Concrete', (.8, .8, .8), 0); [k.box(p, q_, 'Brick', (.42, .44, .42), 0) for p, q_ in (((L + 14, a0 - 42, -2), (L + 162, a0 - 30, 262)), ((L + 14, a1 + 30, -2), (L + 162, a1 + 42, 262)), ((L + 150, a0 - 42, -2), (L + 162, a1 + 42, 262)), ((L + 14, a0 - 42, 250), (L + 162, a1 + 42, 262)))]
    for z in (40, 88, 136, 184): k.box((L + 112, a0 - 28, z), (L + 149, a1 + 28, z + 2.4), 'Steel', (.4, .4, .4), .3); y = a0 - 16
    r = random.Random(2)
    for z in (42.6, 90.6, 138.6): 
        y = a0 - 14
        while y < a1 + 14: w = r.uniform(6, 10); k.at((L + 130, y, z)); k.lathe([[w * .8, 0], [w, 1], [w, r.uniform(12, 24)], [w * .5, 27], [.1, 28]], P_, r.choice(((.5, .5, .46), (.10, .2, .35), (.5, .36, .05), (.3, .05, .04))), seg=12, cap=False); y += 2 * w + r.uniform(3, 14)
    k.at()
    # wires on the floor, orange, taped where people walk
    e = Model('Gym_Cords'); O = (.62, .17, .02); e.tube([(p[0], p[1], .7) for p in curve([(L + 20, -640, 0), (1650, -600, 0), (1500, -430, 0), (1290, 36, 0), (980, -20, 0), (800, 60, 0), (560, 110, 0), (500, 128, 0)], 9)], .55, P_, O, seg=6); e.tube([(p[0], p[1], .7 if i > 6 else .7) for i, p in enumerate(curve([(1100, 6, 0), (1010, -170, 0), (800, -190, 0), (640, -300, 0), (540, -400, 0)], 8))], .55, P_, O, seg=6); [e.box((x - 3, y - 9, .2), (x + 3, y + 9, 1.35), P_, (.30, .30, .31), .3) for x, y in ((890, 16), (1170, 12), (700, 82), (905, -186))]
    e.at((500, 132, .1), (0, 0, 20)); e.box((-4, -17, 0), (4, 17, 4), P_, (.62, .62, .58), .8); [e.box((-1.6, -12 + 6 * i, 4), (1.6, -8.6 + 6 * i, 6.4), P_, DARK, .4) for i in (0, 1, 3)]; e.box((-1, 14, 4), (1, 15.6, 4.6), 'GymExit', bevel=0); e.at()
    # snow that came in with people
    w = Model('Gym_Blown'); g = np.random.default_rng(9); ph = g.uniform(0, 6.3, 6)
    def bl(u, v): y = -86 + 172 * v; en = min(1, 7 * v, 7 * (1 - v)) ** .6; reach = 46 + 16 * math.sin(5 * v + ph[0]) + 10 * math.sin(15 * v + ph[1]); return (-3 + reach * u, y, (5 * (1 - u) ** 2 * (1 + .4 * math.sin(8 * v + ph[2])) + .6 * math.sin(9 * u + 14 * v) * (1 - u)) * en + 1.4 * en - .4 - 2.4 * u ** 3)
    w.sheet(bl, 12, 36, 'Snow', size=(60, 172)); [w.ball((26 + abs(g.normal(0, 90)), g.normal(0, 56), .3), (q_ * 1.6, q_ * 1.3, q_ * .5), 'Snow', seg=6, rings=4) for q_ in g.uniform(.4, 1.5, 50)]
    w = Model('Gym_Wet')       # water on varnish: a skin that shines
    for i in range(16): x, y = 60 + 24 * i + g.uniform(-8, 8), g.normal(0, 34); a, b_ = g.uniform(5, 15), g.uniform(4, 9); n = 18; w.add([(x + a * math.cos(t) * (1 + .2 * math.sin(3 * t + i)), y + b_ * math.sin(t) * (1 + .2 * math.sin(2 * t + i)), .3) for t in np.linspace(0, 6.2832, n + 1)[:-1]], [list(range(n))], 'Glass')
ROWS, COLS = (660, 916, 1172, 1428), (-575, -430, -285, -140, 140, 285, 430, 575)
BUSY = {(0, 5): 0, (0, 3): 1, (1, 4): 2, (1, 2): 3, (2, 4): 1, (2, 6): 0, (3, 3): 2, (1, 6): 1}
def build():
    covers(); shell(); lines(); doors(); stage(); bleachers(); hoop(); ropes(); highbay(); flags(); beds(); shoes(); flood(); heater(); table('Gym_TableA', 84); table('Gym_TableB', 90, (.50, .50, .52)); chair(); things(); onwalls()
    for n in ('Shell', 'HighWindows', 'Lines', 'Stage', 'Curtain', 'SchoolName', 'Walls', 'Janitor', 'Cords', 'Blown', 'Wet', 'Ropes'): place('Gym_' + n)
    place('Gym_DoorA', (-6, DOOR[0] + .6, 1), 0, 'front_door'); m = MODELS['Gym_DoorA']; mm = Model('Gym_DoorC'); 
    for v in m.bm.verts: pass
    mm.bm.free(); mm.bm = m.bm.copy(); mm.mats = list(m.mats); mm.uv = mm.bm.loops.layers.uv['UVMap']; mm.col = mm.bm.loops.layers.float_color['Tint']; [setattr(v, 'co', Vector((v.co.x, -v.co.y, v.co.z))) for v in mm.bm.verts]; bmesh.ops.reverse_faces(mm.bm, faces=mm.bm.faces[:]); place('Gym_DoorC', (-6, DOOR[1] - .6, 1), 0, 'front_door2')
    place('Gym_DoorB', (EXIT[1] - .6, -W - 6, 1), 90, 'exit_door'); mm = Model('Gym_DoorD'); m = MODELS['Gym_DoorB']; mm.bm.free(); mm.bm = m.bm.copy(); mm.mats = list(m.mats); mm.uv = mm.bm.loops.layers.uv['UVMap']; mm.col = mm.bm.loops.layers.float_color['Tint']; [setattr(v, 'co', Vector((v.co.x, -v.co.y, v.co.z))) for v in mm.bm.verts]; bmesh.ops.reverse_faces(mm.bm, faces=mm.bm.faces[:]); place('Gym_DoorD', (EXIT[0] + .6, -W - 6, 1), 90, 'exit_door2')
    place('Gym_JanitorDoor', (L + 8, JAN[0] + .6, 1), -64, 'janitor_door'); place('Gym_Exit', ((EXIT[0] + EXIT[1]) / 2, -W, 226), 0, 'exit_sign'); place('Gym_Chair', ((EXIT[0] + EXIT[1]) / 2 + 12, -W + 52, 0), 82)
    place('Gym_Bleachers', (1, 128, 0)); place('Gym_Bleachers', (1, -748, 0)); X = 960; place('Gym_Hoop', (X, -W, 0), 90); place('Gym_Hoop', (X, W, 0), -90); place('Gym_Pads', (X, -W + .3, 0), 90); place('Gym_Pads', (X, W - .3, 0), -90)
    place('Gym_ClimbRopes', (1300, 610, H - 62), 90); [place('Gym_DeadLamp', (x, y, H - 60)) for x in (375, 825, 1275) for y in (-420, 0, 420) if (x, y) != (825, 0)]
    for k, x in enumerate((250, 420, 590)): place('Gym_Flag%d' % k, (x, -W + 1, 470), 0)
    for k, x in enumerate((1250, 1420, 1590)): place('Gym_Flag%d' % (k + 3), (x, -W + 1, 470), 0)
    for k, y in ((6, -640), (7, 640)): place('Gym_Flag%d' % k, (L - 1, y, 440), 90)
    place('Gym_Score', (330, W, 380), 0); place('Gym_Clock', (L, 0 - 640, 520), 0, 'clock') if False else place('Gym_Clock', (L, 690, 300), 0, 'clock'); place('Gym_Quiet', (3.6, 0, 232), 0)
    r = random.Random(21)
    for i, x in enumerate(ROWS):
        for j, y in enumerate(COLS):
            if (i, j) in ((0, 0), (0, 7)): continue
            at = (x + r.uniform(-7, 7), y + r.uniform(-4, 4), 0); a = 180 + r.uniform(-2.5, 2.5)
            if (i, j) in BUSY: place('Gym_Sleeper%d' % BUSY[(i, j)], at, a); (i + j) % 2 or place('Gym_Shoes%d' % ((i + 2 * j) % 4), (at[0] - 66, at[1] + 10, 0), 172); continue
            place('Gym_Cot', at, a)
            if (i, j) == (0, 2): place('Gym_Vest', (at[0] - 10, at[1] + 2, 43.6), 170, 'vest'); continue       # hers. She gave the blanket away
            place('Gym_Folded%d' % ((i * 3 + j) % 3), at, a + r.uniform(-1, 1))
            if r.random() < .82: place('Gym_Shoes%d' % (4 if (i, j) == (1, 5) else r.randrange(4)), (at[0] - 70 + r.uniform(-6, 6), at[1] + r.uniform(-12, 12), 0), 180 + r.uniform(-7, 7))
    TA = (478, 178, 0); place('Gym_TableA', TA, 0, 'desk'); place('Gym_Desk', (TA[0], TA[1], 74.7), 0, 'sign_out'); place('Gym_Lantern', (TA[0] + 12, TA[1] - 30, 74.7), 0, 'lantern'); place('Gym_Chair', (TA[0] + 64, TA[1] + 8, 0), 176)
    TB = (505, -392, 0); place('Gym_TableB', TB, 0); place('Gym_Urn', (TB[0] + 8, TB[1] - 40, 74.7), 180, 'urn'); place('Gym_Cups', (TB[0] - 2, TB[1] - 6, 74.7), 200); place('Gym_CupsUsed', (TB[0] - 6, TB[1] + 46, 74.7), 40); place('Gym_CoffeeSign', (TB[0] - 26, TB[1] - 62, 74.7), 176); [place('Gym_Jug', (TB[0] + x, TB[1] + y, 0), a) for x, y, a in ((6, -30, 20), (10, 2, 190), (-4, 36, 80))]
    place('Gym_Cartons', (560, -560, 0), 6); place('Gym_Supper', (559, -538, 76.8), 14, 'bread')
    place('Gym_Easel', (520, 330, 0), -14, 'beds_board'); place('Gym_Flood', (430, -610, 0), 28, 'flood1'); place('Gym_Flood', (1560, 640, 0), 200, 'flood2'); place('Gym_Heater', (790, 6, 0), 180, 'heater')
    [thin('Gym_Sleeper%d' % i, .55) for i in range(4)]; thin('Gym_Curtain', .7)
    fewer({'Chrome': 'Steel', 'Canvas': 'Wool', 'Wood': 'Pine', 'Carton': 'Pine', 'Enamel': 'Plain', 'Quilt': 'Wool'})

COLD, WARM = (.74, .88, 1), (1, .72, .46)
GAME_LIGHTS = [light((452, -588, 206), 1500, 1800, COLD, .5, True, to=[1000, -330, 720], cone=42), light((1530, 628, 206), 1500, 1800, COLD, .5, True, to=[1500, 60, 720], cone=44),
               light((900, -260, 600), 110, 1700, COLD, .1), light((1480, 160, 560), 90, 1500, COLD, .1), light((488, 146, 134), 11, 650, WARM, .3, True), light((262, -20, 226), 15, 560, (.96, .93, .90), .1),
               light((752, 6, 66), 14, 520, (1, .36, .10), .3, flicker=.05), light((1370, -752, 214), 9, 560, (1, .07, .04), .3), light((300, 236, 230), 16, 620, (.90, .94, 1), .1)]
STAGE = {'on': True, 'origin': [0, 710000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0},
         'player': [252, -132], 'spots': [{'at': [112, 12]}, {'at': [116, -48]}, {'at': [188, 58]}, {'at': [150, -238]}, {'at': [92, -118]}, {'at': [92, 168]}, {'at': [110, 90]}, {'at': [290, 190]}],
         'shots': [{'from': [70, 470, 172], 'look': [900, -60, 250], 'fov': 68}, {'from': [412, 152, 134], 'look': [478, 178, 84], 'fov': 62}, {'from': [446, -62, 152], 'look': [90, -62, 184], 'fov': 66}, {'from': [600, -40, 158], 'look': [180, 20, 190], 'fov': 66}],
         'trees': {'seed': 37, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-918, -1718, 2860, 1718]], 'clear': []}, 'dry': [[-18, -818, -20, 1962, 818, 760]], 'sound': {'wind': .35}}
EXTRA = [((392, 66), 196, None)]
SHOTS = {'near_beds': ((520, 60, 150), (760, 300, 50), 66, .4), 'near_sleeper': ((600, 200, 120), (690, 285, 55), 62, .4), 'near_desk': ((420, 150, 128), (480, 180, 76), 60, .4), 'near_urn': ((400, -330, 130), (505, -410, 85), 62, .4), 'near_exit': ((1290, -560, 140), (1370, -800, 130), 66, .6), 'near_vest': ((560, -230, 120), (650, -285, 48), 62, .5), 'near_board': ((400, 300, 140), (520, 330, 120), 62, .5), 'stage': ((900, 0, 160), (1800, 0, 300), 70, .4), 'hoop': ((700, -350, 160), (960, -800, 300), 70, .5), 'front': ((700, -300, 160), (0, 100, 150), 76, .5), 'top': ((900, 0, 690), (900, 1, 0), 118, .6), 'near_heater': ((660, -40, 100), (790, 6, 50), 60, .4), 'near_shoes': ((800, 200, 70), (850, 140, 10), 66, .5), 'near_janitor': ((1600, -500, 150), (1800, -645, 130), 66, .7), 'near_ropes': ((1100, 420, 160), (1300, 610, 420), 66, .6), 'near_wall': ((700, 480, 150), (760, 800, 170), 76, .5)}
if __name__ == '__main__' and sys.argv[1:2] == ['drape']: bpy.ops.wm.read_factory_settings(use_empty=True); cottage.under = under; os.makedirs(WORK + 'cloth', exist_ok=True); np.save(WORK + 'cloth/%s.npy' % sys.argv[2], cottage.drape(sys.argv[2], 90)); print('blanket', sys.argv[2]); sys.exit()
if __name__ == '__main__' and sys.argv[1:2] == ['cloth']: [os.path.exists(WORK + 'cloth/%s.npy' % n) and os.remove(WORK + 'cloth/%s.npy' % n) for n in COVERS]; covers()
run(globals())
