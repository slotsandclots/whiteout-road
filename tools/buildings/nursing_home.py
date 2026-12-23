"""The nursing home, room `day_room` (`s_nursing`): long, low, brick below and boards above; every window of the day room is lit and somebody sits in each. The sitters are shapes on the lit sheet, no people.
python nursing_home.py look front,near,road,side [full] [lit]"""
from bkit import *
NAME = 'nursing_home'; GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -500 - T, 500 + T, 900 + 2 * T, 290; WY = 1700; PAINT, TRIM = (.60, .62, .56), (.74, .73, .68); DW = (-480, -390); WIN = [(-340 + 165 * i, -210 + 165 * i) for i in range(5)]
def build():
    m, s, dk, lt = (Model('NursingHome' + k) for k in ('_Shell', '_Snow', '_Dark', '_Lit')); u = lambda y: y - W0; F2 = [(b, b + 120, 90, 215) for b in range(60, WY - int(W1) - 150, 230)]
    front = Face((-T, W0), 90, W1 - W0, H, holes=[(u(DW[0]), u(DW[1]), 0, 208)] + [(u(a), u(b), 70, 215) for a, b in WIN], z0=-24); wing = Face((160, W1), 90, WY - W1, H, holes=F2, z0=-24); left = Face((L - T, W0), 180, L, H, holes=[(200, 320, 90, 215), (560, 680, 90, 215)], z0=-24); right = Face((160, WY), 0, L - T - 160, H, holes=[(250, 340, 90, 215)], z0=-24); back = Face((L - T, WY), 270, WY - W0, H, z0=-24)
    for i, F in enumerate((front, wing, left, right, back)):
        clapboards(F, m, PAINT, 301 + i, fallen=.006); F.on(m); sp = [(0, F.W)]
        for h in F.holes: sp = [q for a, b in sp for q in ((a, min(b, h[0] - 2)), (max(a, h[1] + 2), b)) if q[1] - q[0] > 1] if h[2] < 30 else sp
        [m.box((a, 0, -24), (b, 6, 62), 'Bricks', (.95, .92, .88), .3) for a, b in sp]; [m.box((a, 0, 62), (b, 9, 67), 'Cast', (1.2, 1.18, 1.1), .8) for a, b in sp]
    r = random.Random(8)
    for i, h in enumerate(front.holes[1:]):
        window(front, m, h, s, (2, 2), TRIM, seed=i, casing=8); behind(front, dk, lt, h, curtain=(.38, .33, .24), drawn=.13); front.on(lt); c = (h[0] + h[1]) / 2 + r.uniform(-9, 9); y = -T - 10; K = (.03, .018, .012)      # a chair's back with a head over it, a lamp
        lt.box((c - 27, y, 64), (c + 27, y + .8, 122), 'Plain', K, .3); lt.ball((c - 20, y, 122), (8, .5, 7), 'Plain', K, 12, 8); lt.ball((c + 20, y, 122), (8, .5, 7), 'Plain', K, 12, 8); lt.ball((c + r.uniform(-4, 4), y, 141 + r.uniform(-4, 5)), (9.5, .6, 12.5), 'Plain', K, 16, 10); lt.ball((c, y, 122), (21, .6, 13), 'Plain', K, 16, 8)
    for F in (wing, left, right):
        for i, h in enumerate(F.holes): window(F, m, h, s, (2, 2), TRIM, seed=i + 9, casing=8); behind(F, dk, None, h, curtain=(.2, .18, .14)); F.on(lt); lt.add([(h[0] - 5, -T - 8, h[2] - 5), (h[1] + 5, -T - 8, h[2] - 5), (h[1] + 5, -T - 8, h[3] + 5), (h[0] - 5, -T - 8, h[3] + 5)], [[0, 1, 2, 3]], 'Plain', (.005, .005, .006))
    d = front.holes[0]; doorframe(front, m, d, TRIM); door('NursingHome_Door', 90, 208, (.10, .16, .20), light=84, panels=1); shut(front, 'NursingHome_Door', d, id='front_door'); behind(front, dk, lt, d, curtain=None)
    Q = gableroof(m, -T, L - T, W0, W1 + 10, H, .30, 'y', over=46, rake=20, trim=TRIM); Q2 = gableroof(m, 160, L - T, W1, WY, H, .30, 'y', over=40, rake=24, trim=TRIM)
    for q, k in zip(Q + Q2, (3, 8, 12, 19)): blanket(s, q, 26, k, cell=18); icicles(s, (q[0].x, q[0].y + 4, q[0].z - 9), (q[1].x, q[1].y - 4, q[1].z - 9), 4 + k, longest=44)
    # a porch for cars before the door, a ramp with rails, benches under the windows, an empty stone for the name
    m.at(); m.box((-T - 420, -640, 262), (-T - 46, -300, 284), 'Clap', TRIM, 2, 1, along=1); m.box((-T - 416, -636, 260), (-T - 50, -304, 263), 'Pine', (.55, .5, .42), .4); A = [(-T - 422, -642, 284), (-T - 422, -298, 284), (-T - 44, -298, 292), (-T - 44, -642, 292)]; blanket(s, A, 26, 6, open_top=False); icicles(s, (-T - 423, -636, 262), (-T - 423, -304, 262), 7, longest=50)
    for y in (-612, -328): m.box((-T - 404, y - 24, -40), (-T - 356, y + 24, 72), 'Bricks', (.95, .92, .88), .4); m.box((-T - 408, y - 28, 72), (-T - 352, y + 28, 78), 'Cast', (1.2, 1.18, 1.1), 1); m.box((-T - 389, y - 9, 78), (-T - 371, y + 9, 262), 'Clap', TRIM, 1, 1, along=2)
    m.box((-T - 150, -520, -40), (-T, -350, -2), 'Cast', (.9, .9, .87), 1.5); m.extrude([(-350, -2), (-60, -26), (-60, -40), (-350, -40)], 0, -T - 150, -T - 30, 'Cast', (.9, .9, .87)); [m.tube([(x, -346, 86), (x, -64, 62)], 2, 'Rust', IRON, 8) for x in (-T - 146, -T - 34)]; [m.tube([(x, y, -30), (x, y, 86 + (-346 - y) * 24 / 282)], 1.8, 'Rust', IRON, 8) for x in (-T - 146, -T - 34) for y in (-346, -205, -64)]
    lampshade(m, (-T, -435, 236), 180, (.05, .06, .055), arm=20); meter(left, m, 440)
    for y in (90, 330): m.at((-T - 48, y, -14)); [m.box((-22 + 11 * i, -80, 42), (-13 + 11 * i, 80, 45), 'Pine', (.5, .42, .32), .6, 1, along=1) for i in range(4)]; [m.box((-22, q - 3, 0), (22, q + 3, 42), 'Rust', IRON, 1) for q in (-66, 66)]; [m.box((20, -80, 54 + 13 * i), (23, 80, 63 + 13 * i), 'Pine', (.5, .42, .32), .6, 1, along=1) for i in range(3)]; ridge(s.at((-T - 48, y, 31), (0, 0, 90)), -78, 78, -20, 20, 0, 15, y)
    w = Model('NursingHome_Stone'); w.box((-20, -170, -40), (20, 170, 96), 'Bricks', (.95, .92, .88), .4); w.box((-25, -176, 96), (25, 176, 104), 'Cast', (1.2, 1.18, 1.1), 1.2); w.box((-23, -146, 18), (-19, 146, 82), 'Cast', (1.6, 1.55, 1.4), 1); place('NursingHome_Stone', (-760, 420, -14), 12); s.at((-760, 420, 90), (0, 0, 102)); ridge(s, -174, 174, -24, 24, 0, 15, 9)
    drifts(s, (-T, W0, 160, W1), 50, 190, 3, clear=[(-T - 70, -435, 230), (-T - 60, -200, 150)], lee=(0, 1), z=-14); drifts(s, (160, W1 + 60, L - T, WY), 60, 200, 31, lee=(0, 1), step=22, z=-14); s.at(); [place('NursingHome' + k) for k in ('_Shell', '_Snow', '_Dark', '_Lit')]
GROUND = -14; OUT = (-T - 100, W0, L - T, WY)
LAMPS = [{'at': (-T - 28, -435, 214), 'w': 20, 'size': 4}, {'at': (-T - 230, -470, 250), 'w': 16, 'size': 10}] + [{'at': (-T - 60, -275 + 165 * i, 150), 'w': 5, 'size': 60, 'lit': True} for i in range(5)]
SHOTS = {'front': ((-1350, -900, 160), (0, 180, 190), 62, 1.4), 'near': ((-560, -160, 150), (0, 120, 150), 66, 1.2), 'road': ((-2100, 1700, 170), (0, 300, 180), 50, 1.4), 'side': ((-700, -1300, 160), (200, -300, 190), 60, 1.4)}
TREES = [(1500, -600), (1600, 200), (1500, 1000), (1500, 1800), (900, 2300)]
def CLEARING(x, y): return x < 1300 and -1200 < y < 2000
run(globals())
