"""The Hollow Pine Motel, room `motel` (the office): one storey, an office with a carport and a long row of doors under a walkway roof.
python motel.py look front,near,row,road [full] [lit]"""
from bkit import *
NAME = 'motel'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0), 'NeonMotel': ((1.0, .06, .03), 6.0)}
W0, W1, L, H = -300 - T, 300 + T, 700 + 2 * T, 274; RW, N = 430, 7; RX, RL = 120, 640; Y1 = W1 + N * RW; OUT = (-T, W0, L - T, Y1); PAINT, TRIM, TEAL = (.70, .64, .50), (.70, .69, .64), (.05, .17, .17)     # the row: N rooms, each RW wide, its front at x = RX
def ac(m, F, u): F.on(m); m.box((u - 34, 0, 18), (u + 34, 17, 62), 'Rust', (.44, .42, .36), 1.6); [m.box((u - 29, 16, 24 + 5 * i), (u + 29, 18, 26 + 5 * i), 'Rust', (.22, .21, .19), .4, 1) for i in range(7)]
def roomdoor(name, tint): return door(name, 92, 206, tint, panels=1)
def build():
    m = Model('Motel_Shell'); s = Model('Motel_Snow'); dk, lt = Model('Motel_Dark'), Model('Motel_Lit'); W = W1 - W0; u = lambda y: y - W0
    front = Face((-T, W0), 90, W, H, holes=[(u(-217.5), u(-122.5), 0, 206), (u(20), u(240), 80, 205)], z0=-10); left = Face((L - T, W0), 180, L, H, gable=L / 2 * .30, holes=[(150, 260, 95, 195)], z0=-10); right = Face((-T, W1), 0, RX + T, H, z0=-10); back = Face((L - T, W1), 270, W, H, z0=-10)
    clapboards(front, m, PAINT, 121, step=16); clapboards(right, m, PAINT, 122, step=16); clapboards(back, m, PAINT, 123, step=16); clapboards(left, m, PAINT, 124, step=16)
    front.on(m); [m.box((a, 1, -10), (b, 7, 66), 'Cast', tuple(q * f for q in (.95, .90, .82)), 1.2) for a, b, f in ((0, u(-229), 1), (u(-111), W, .95))]; m.box((0, 1, 66), (u(-229), 10, 72), 'Cast', (.8, .78, .72), 1.2); m.box((u(-111), 1, 66), (W, 10, 72), 'Cast', (.8, .78, .72), 1.2)
    doorframe(front, m, front.holes[0], TRIM); behind(front, dk, lt, front.holes[0], curtain=None); door('Motel_Door', 95, 206, TEAL, light=84, panels=1); shut(front, 'Motel_Door', front.holes[0], id='front_door'); shopwindow(front, m, front.holes[1], 1, metal=TRIM); behind(front, dk, lt, front.holes[1], blind=168, curtain=None); window(left, m, left.holes[0], s, (2, 2), TRIM, seed=2); behind(left, dk, lt, left.holes[0])
    # the rooms: door, wide window with a curtain, heater under it, a lamp, an empty plate for the number, a chair
    row = Face((RX, W1), 90, N * RW, H, holes=[h for i in range(N) for h in ((i * RW + 40, i * RW + 132, 0, 206), (i * RW + 190, i * RW + 360, 88, 200))], z0=-10); clapboards(row, m, PAINT, 125, step=16); r = random.Random(7); roomdoor('Motel_RoomDoor', TEAL); roomdoor('Motel_RoomDoorWorn', (.10, .20, .18)); ch = Model('Motel_Chair')
    end = Face((RX, Y1), 0, RL, H, gable=RL / 2 * .30, z0=-10); clapboards(end, m, PAINT, 126, step=16); rb = Face((RX + RL, Y1), 270, N * RW, H, holes=[(i * RW + 300, i * RW + 360, 130, 190) for i in range(N)], z0=-10); clapboards(rb, m, PAINT, 127, step=16)
    for i in range(N):
        d, w = row.holes[2 * i:2 * i + 2]; doorframe(row, m, d, TRIM, casing=7); window(row, m, w, s, (2, 1), TRIM, seed=i, hung=False, casing=7, broken=((1, 0),) if i == 4 else ()); behind(row, dk, lt if i in (1, 5) else Model('_tmp'), w, curtain=((.16, .11, .05), (.10, .14, .13))[i % 2], drawn=(.5, .40, .5, .22, .34, .46, .5)[i]); ac(m, row, (w[0] + w[1]) / 2)
        if i not in (1, 5): row.on(lt); g = w; [lt.box((a, -T - 8, g[2] - 3), (b, -T - 5, g[3] + 3), 'Wool', (.05, .04, .03), .2) for a, b in ((g[0] - 3, (g[0] + g[1]) / 2 - (20 if i == 3 else 0)), ((g[0] + g[1]) / 2 + (20 if i == 3 else 0), g[1] + 3))]; lt.add([(g[0], -T - 11, g[2]), (g[1], -T - 11, g[2]), (g[1], -T - 11, g[3]), (g[0], -T - 11, g[3])], [[0, 1, 2, 3]], 'Plain', (.004, .004, .005))
        shut(row, 'Motel_RoomDoorWorn' if i in (2, 4) else 'Motel_RoomDoor', d, 38 if i == 4 else 0, 'room_door%d' % (i + 1)); row.on(m); m.box((d[1] + 14, 0, 150), (d[1] + 32, 1.6, 164), 'Rust', (.6, .55, .38), .5); m.box((d[1] + 15, 0, 176), (d[1] + 31, 9, 200), 'Rust', IRON, 1.5)
        if i in (0, 2, 5): place('Motel_Chair', (RX - 46, W1 + i * RW + 172, -2), r.uniform(150, 215))
    row.on(dk); dk.add([(4 * RW + 30, -40, 0), (4 * RW + 140, -40, 0), (4 * RW + 140, -40, 210), (4 * RW + 30, -40, 210)], [[0, 1, 2, 3]], 'Plain', (.003, .003, .004)); row.on(lt); lt.add([(4 * RW + 30, -40, 0), (4 * RW + 140, -40, 0), (4 * RW + 140, -40, 210), (4 * RW + 30, -40, 210)], [[0, 1, 2, 3]], 'Plain', (.003, .003, .004)); MODELS.pop('_tmp', None)
    for y in (-26, 26): ch.tube(curve([(26, y, 1), (-24, y, 1), (-28, y, 8), (-22, y, 38), (14, y, 42), (26, y, 88)], 5), 1.4, 'Steel', (.7, .7, .68), 8)
    ch.sheet(lambda a, b: (-24 + 40 * a, -24 + 48 * b, 41 - 2 * math.sin(math.pi * a)), 6, 6, 'Rust', (.42, .09, .05)); ch.sheet(lambda a, b: (15 + 11 * a + 5 * math.sin(math.pi * b), -24 + 48 * b, 46 + 42 * a), 8, 8, 'Rust', (.42, .09, .05)); ridge(ch.at((-24, 0, 41)), 0, 38, -23, 23, 0, 12, 3); ch.at()
    # walkway, posts, long roof over everything, carport
    m.at(); m.box((RX - 170, W1 - 4, -26), (RX, Y1 + 20, -2), 'Cast', (.85, .85, .82), 2); m.box((-T - 130, W0 - 10, -26), (-T, W1, -2), 'Cast', (.85, .85, .82), 2); e = 150
    for i in range(N + 1): m.box((RX - e + 6, W1 + i * RW - 6 + (20 if i == 0 else 0), -10), (RX - e + 17, W1 + i * RW + 6 + (20 if i == 0 else 0), H - 8), 'Clap', TRIM, 1, 1, along=2)
    m.box((RX - e + 4, W1, H - 10), (RX - e + 19, Y1 + 30, H + 6), 'Clap', TRIM, 1, 1, along=1)
    Q = gableroof(m, RX, RX + RL, W1 + 1, Y1, H + 6, .30, 'y', over=e, rake=30, trim=TEAL); Q2 = gableroof(m, -T, L - T, W0, W1 + 20, H + 6, .30, 'y', over=60, rake=30, trim=TEAL)
    CP = (Q2[0][0].x + T + 32) / (Q2[0][0].x - Q2[0][3].x)      # no snow on the office's eave where the carport covers it
    for q_, k in zip(Q + Q2, (3, 9, 5, 11)): q_ = list(q_) if q_ is not Q2[0] else [q_[0].lerp(q_[3], CP), q_[1].lerp(q_[2], CP), q_[2], q_[3]]; blanket(s, q_, 28, k, hang=9, cell=17)
    for q_, k, l in ((Q[0], 2, 60),): icicles(s, (q_[0].x, q_[0].y + 4, q_[0].z - 8), (q_[1].x, q_[1].y - 4, q_[1].z - 8), k, longest=l)
    cz = H + 14; m.box((-T - 560, -270, cz), (-T - 40, 280, cz + 26), 'Rust', TEAL, 1.5); m.box((-T - 556, -266, cz - 2), (-T - 44, 276, cz + 1), 'Pine', (.66, .60, .50), .4); [m.box((-T - 520, y - 24, -20), (-T - 480, y + 24, 80), 'Cast', (.95, .90, .82), 2) and m.box((-T - 509, y - 9, 80), (-T - 491, y + 9, cz), 'Clap', TRIM, 1, 1, along=2) for y in (-225, 235)]
    s.at(); snowsheet(s, lambda a, b: (lambda x, y: (x, y, cz + 24 + (26 + 8 * n3(x, y, 3, 170) + 3 * n3(x, y, 4, 40)) * math.sqrt(max(0, 1 - (1 - min(1, min(x + T + 568, -T - 34 - x, y + 278, 288 - y) / 24)) ** 2)) - 1))(-T - 568 + 534 * a, -278 + 566 * b), 42, 44); icicles(s, (-T - 561, -268, cz), (-T - 561, 278, cz), 7, longest=54); lampshade(m, (-T, -92, 236), 180, (.05, .06, .055), arm=18)
    # neon in the office window: a word is the signs thread's, here only a red line round it; ice machine and a broom by the door
    front.on(lt); a, b, c, d = front.holes[1]; lt.tube([(a + 14, -T + 5, c + 12), (a + 86, -T + 5, c + 12), (a + 86, -T + 5, c + 38), (a + 14, -T + 5, c + 38)], .9, 'NeonMotel', seg=6, closed=True)
    m.at((RX - 42, W1 + 6 * RW + 395, -2)); m.box((-34, -46, 0), (34, 46, 150), 'Rust', (.40, .47, .50), 3); m.box((-37, -38, 70), (-33, 38, 128), 'Rust', (.50, .55, .56), 2)
    # tall sign by the road: two posts, an empty board, an arrow of bulbs that are out, a smaller board under it
    p = Model('Motel_Post'); [p.box((-9, y - 9, -40), (9, y + 9, 660), 'Rust', (.45, .43, .40), 1.5, along=2) for y in (-100, 100)]; p.box((-15, -170, 440), (15, 170, 620), 'Rust', TEAL, 2); [p.box((x - 1, -158, 452), (x + 1, 158, 608), 'Rust', (.68, .65, .54), .6) for x in (-15.6, 15.6)]; p.box((-11, -130, 340), (11, 130, 420), 'Rust', (.62, .60, .52), 1.5)
    A = [(-10, 645), (190, 645), (230, 560), (250, 575), (244, 500), (178, 535), (200, 548), (172, 625), (-10, 625)]; p.extrude([(y, z) for y, z in A], 0, -9, 9, 'Rust', (.40, .10, .05)); [p.ball((-11, y, z), 3.4, 'Plain', (.42, .40, .34), 8, 6) for y, z in ((10, 635), (50, 635), (90, 635), (130, 635), (170, 634), (196, 602), (212, 566), (220, 534))]; ridge(p.at((0, 0, 645), (0, 0, 90)), -8, 188, -9, 9, 0, 12, 2); ridge(p.at((0, 0, 620), (0, 0, 90)), -168, -12, -15, 15, 0, 13, 4); p.at(); drifts(p, (-9, -109, 9, 109), 40, 100, 3); place('Motel_Post', (-1500, -520, -20), 0)
    drifts(s, (-T, W0, L - T, W1 + 40), 50, 190, 61, clear=[(-T - 80, -170, 170), (-T - 80, 60, 170), (20, W1 + 90, 160)], z=-18); g = Model('Motel_RowDrift'); drifts(g, (RX - 160, W1 + 60, RX + RL, Y1), 40, 190, 63, clear=[(RX - 210, W1 + 200 + i * 200, 170) for i in (0, 2, 3, 7, 11)], lee=(0, 1), z=-18); s.at(); [place(q) for q in ('Motel_Shell', 'Motel_Snow', 'Motel_Dark', 'Motel_Lit', 'Motel_RowDrift')]
GROUND = -20
LAMPS = [{'at': (-T - 26, -92, 216), 'w': 24, 'size': 3}, {'at': (-300, 0, 260), 'w': 16, 'size': 12, 'lit': True}, {'at': (RX - 80, W1 + RW + 275, 150), 'w': 7, 'size': 50, 'lit': True}, {'at': (RX - 80, W1 + 5 * RW + 275, 150), 'w': 7, 'size': 50, 'lit': True}, {'at': (-T - 60, 130, 150), 'w': 6, 'size': 60, 'lit': True}]
SHOTS = {'front': ((-1700, 100, 160), (100, 900, 200), 68, 1.5), 'near': ((-620, -330, 140), (0, 20, 160), 68, 1.2), 'row': ((-330, 3000, 150), (110, 900, 140), 62, 1.6), 'road': ((-2500, -1050, 170), (0, 900, 260), 56, 1.6)}
TREES = [(1000, -400), (1050, 400), (1100, 1100), (1000, 1800), (1100, 2500), (1000, 3200), (300, -900)]
def CLEARING(x, y): return x < 950 and -200 < y < 3700
run(globals())
