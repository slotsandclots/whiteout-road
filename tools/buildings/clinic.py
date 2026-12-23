"""Small-town doctor's office, room `clinic`: a low yellow-brick building with a ramp, a glass-block corner and a lamp over the door.
python clinic.py look front,near,side [full] [lit]"""
from bkit import *
NAME = 'clinic'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'ColdPane': ((.62, .80, 1.0), .5), 'BlockGlow': ((.70, .85, 1.0), .35), 'BulbWarm': ((1.0, .66, .32), 14.0), 'RedLamp': ((1.0, .05, .02), 5.0)}
W0, W1, L, H = -380 - T, 380 + T, 800 + 2 * T, 292; OUT = (-T, W0, L - T, W1); BR, TRIM, STEEL = (2.3, 2.9, 2.6), (.34, .36, .33), (.52, .53, .53); G0 = -36
def build():
    m = Model('Clinic_Shell'); s = Model('Clinic_Snow'); dk, lt = Model('Clinic_Dark'), Model('Clinic_Lit'); W = W1 - W0; u = lambda y: y - W0
    front = Face((-T, W0), 90, W, H, holes=[(u(-170), u(-70), 0, 210), (u(60), u(220), 95, 200), (u(-330), u(-230), 95, 200)], z0=G0 - 10); side = [(120, 260, 105, 200), (420, 520, 120, 200)]
    left = Face((L - T, W0), 180, L, H, holes=side, z0=G0 - 10); right = Face((-T, W1), 0, L, H, holes=side + [(620, 720, 0, 208)], z0=G0 - 10); back = Face((L - T, W1), 270, W, H, z0=G0 - 10)
    for F in (front, left, right, back): flatwall(F, m, 'Bricks', BR); F.on(m); m.box((-1, -2, G0 - 10), (F.W + 1, 3, -2), 'Cast', (.8, .8, .78), 1, along=0)
    front.on(m); y = u(300)      # a pier of glass blocks at the corner
    for i in range(3):
        for j in range(10):
            for q in (m,): q.box((y + i * 20.4, 0, 20 + j * 20.4), (y + 19.6 + i * 20.4, 3.4, 39.6 + j * 20.4), 'Ice', (.75, .9, .85), 2.2)
    m.box((y - 4, -1, 14), (y + 65, 1.4, 228), 'Cast', (.9, .9, .88), .6)
    for F, hs in ((front, front.holes[1:]), (left, side), (right, side)):
        for i, h in enumerate(hs): window(F, m, h, s, (2, 2), STEEL, seed=i + int(F.yaw), casing=0, mat='Rust', hung=False); behind(F, dk, lt, h, 'ColdPane' if F is front else 'WarmPane', curtain=None, blind=h[2] + 34 + 20 * i); F.on(m); m.box((h[0] - 8, 0, h[2] - 9), (h[1] + 8, 8, h[2] - 3), 'Cast', (.9, .9, .88), 1, along=0)
    doorframe(front, m, front.holes[0], STEEL, casing=5, mat='Rust'); behind(front, dk, lt, front.holes[0], 'ColdPane', curtain=None); door('Clinic_Door', 100, 210, (.33, .36, .37), light=92, mat='Rust', metal=True); shut(front, 'Clinic_Door', front.holes[0], id='front_door')
    d = right.holes[2]; doorframe(right, m, d, TRIM, casing=5, mat='Rust'); right.on(m); m.box((d[0] + 3, -8, 2), (d[1] - 3, -4, d[3] - 3), 'Rust', (.28, .30, .30), .5)
    # deep flat eave with a metal edge
    e = 62; m.at(); m.box((-T - e, W0 - 34, H), (L - T + 30, W1 + 34, H + 4), 'Pine', (.55, .52, .46), .5, along=1); m.box((-T - e - 3, W0 - 37, H - 3), (L - T + 33, W1 + 37, H + 24), 'Rust', (.24, .32, .31), 1.2)
    s.at(); snowsheet(s, lambda a, b: (lambda x, y: (x, y, H + 22 + (30 + 9 * n3(x, y, 3, 170) + 3 * n3(x, y, 4, 40)) * math.sqrt(max(0, 1 - (1 - min(1, min(x + T + e + 9, L - T + 42 - x, y - W0 + 46, W1 + 46 - y) / 26)) ** 2)) - 1))(-T - e - 9 + (L + e + 51) * a, W0 - 46 + (W + 92) * b), 62, 62)
    icicles(s, (-T - e - 3, W0 - 34, H - 2), (-T - e - 3, W1 + 34, H - 2), 6, longest=48); icicles(s, (0, W1 + 37, H - 2), (L, W1 + 37, H - 2), 3, longest=40)
    # landing, step, ramp with rails
    m.box((-T - 150, -200, G0 - 14), (-T, -40, -2), 'Cast', (.85, .85, .82), 2); [m.box((-T - 150 - 32 * (i + 1), -200, G0 - 14), (-T - 150 - 32 * i, -40, -14 - 12 * i), 'Cast', (.85, .85, .82), 1.5) for i in range(2)]
    R = [(-T - 150, -40), (-T - 30, -40), (-T - 30, 420), (-T - 150, 420)]; m.add([(*R[0], -2), (*R[1], -2), (*R[2], G0), (*R[3], G0), (*R[0], G0 - 20), (*R[1], G0 - 20), (*R[2], G0 - 20), (*R[3], G0 - 20)], [[0, 1, 2, 3], [0, 3, 7, 4], [1, 2, 6, 5]], 'Cast', (.82, .82, .80))
    for x in (-T - 146, -T - 34): m.tube(curve([(x, -36, 86), (x, 100, 76), (x, 300, 61), (x, 412, 53), (x, 424, 40), (x, 412, 28)], 4), 2.1, 'Rust', STEEL, 8); [m.tube([(x, y, G0 - 10), (x, y, 86 - (y + 36) * .0737)], 1.8, 'Rust', STEEL, 8) for y in (-36, 114, 264, 408)]
    m.tube([(-T - 146, -198, G0), (-T - 146, -198, 88), (-T - 8, -198, 88)], 2.1, 'Rust', STEEL, 8)
    s.at(); snowsheet(s, lambda a, b: (-T - 148 + 116 * b, -38 + 456 * a, -2 - (G0 * -1 - 2) * a + 9 * math.sin(math.pi * b) ** .5 * (.7 + .5 * n3(a * 9, b * 3, 2)) - .5), 40, 8)
    s.at((-T, 0, -2), (0, 0, 90)); ridge(s, -198, -42, 20, 148, 0, 5, 7); lampshade(m, (-T, -42, 232), 180, (.05, .05, .055), arm=20); m.at(); m.box((-T - 9, -178, 222), (-T, -62, 252), 'Rust', (.60, .60, .56), 1); meter(left, m, 330)
    # an arm with a small empty board, a bin of clothes left out, a cot frame leaning on the wall, a wheelchair under snow
    p = Model('Clinic_Post'); p.box((-5, -5, -60), (5, 5, 230), 'Clap', (.66, .65, .60), 1, along=2); p.box((-4, -5, 216), (4, 122, 224), 'Clap', (.66, .65, .60), 1, along=1); p.box((-2, 14, 134), (2, 116, 204), 'Clap', (.62, .61, .55), .8, along=1); [p.tube([(0, y, 204), (0, y, 217)], .8, 'Rust', IRON, 6) for y in (28, 102)]; p.at((0, 0, 224), (0, 0, 90)); ridge(p, -4, 120, -4, 4, 0, 7, 3); p.at(); place('Clinic_Post', (-420, -560, G0))
    c = Model('Wheelchair_Snowed'); r_ = .9
    for y in (-27, 27): c.tube([(29 * math.cos(a), y, 30 + 29 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 1.7, 'Plain', DARK, 8, closed=True); c.tube([(26 * math.cos(a), y * 1.09, 30 + 26 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .8, 'Steel', seg=6, closed=True); [c.tube([(0, y, 30), (28 * math.cos(a), y, 30 + 28 * math.sin(a))], .28, 'Steel', seg=4) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]; c.tube([(-40 + 9 * math.cos(a), y * .8, 9 + 9 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], 1.6, 'Plain', DARK, 6, closed=True); k = y * .85; c.tube([(22, k, 104), (17, k, 98), (17, k, 22), (-30, k, 22), (-52, k, 10)], 1.2, 'Steel', seg=8); c.tube([(17, k, 72), (-22, k, 72), (-26, k, 66), (-26, k, 24)], 1.2, 'Steel', seg=8); c.box((-20, k - 2.5, 72), (12, k + 2.5, 76), 'Plain', DARK, 1); c.tube([(17, k, 98), (30, k, 100)], 1.7, 'Plain', DARK, 8); c.box((-66, k * .5 - 7, 7), (-50, k * .5 + 7, 9), 'Steel', bevel=.8)
    c.sheet(lambda a, b: (17 - 41 * a, -22 + 44 * b, 50 - 3 * math.sin(math.pi * b)), 6, 6, 'Plain', (.05, .07, .12)); c.sheet(lambda a, b: (17 + 3 * math.sin(math.pi * b), -22 + 44 * b, 52 + 44 * a), 6, 6, 'Plain', (.05, .07, .12)); c.at((17, 0, 49)); ridge(c, -42, 0, -21, 21, 0, 12, 4); c.at(); drifts(c, (-20, -28, 24, 28), 20, 70, 5); place('Wheelchair_Snowed', (-T - 330, 30, G0 - 3), 24)
    m.at((-T - 30, -300, G0)); m.box((-26, -40, 0), (26, 40, 104), 'Rust', (.40, .42, .42), 3); m.box((-28, -42, 104), (28, 42, 110), 'Rust', (.32, .33, .33), 1.5); s.at((-T - 30, -300, G0 + 110), (0, 0, 90)); ridge(s, -41, 41, -27, 27, 0, 14, 9)
    drifts(s, OUT, 56, 200, 23, clear=[(-T - 130, -120, 210), (-T - 90, 200, 160), (-T - 90, 380, 120), (670, W1 + 60, 110)], lee=(0, 1), z=G0); s.at(); [place(q) for q in ('Clinic_Shell', 'Clinic_Snow', 'Clinic_Dark', 'Clinic_Lit')]
GROUND = G0
LAMPS = [{'at': (-T - 20, -42, 216), 'w': 20, 'size': 3}, {'at': (-T - 70, 140, 150), 'w': 7, 'color': (.66, .82, 1), 'size': 80, 'lit': True}, {'at': (190, W1 + 60, 150), 'w': 6, 'size': 80, 'lit': True}]
SHOTS = {'front': ((-1050, -420, 130), (0, 20, 160), 56, 1.4), 'near': ((-520, 60, 120), (0, -130, 130), 64, 1.2), 'side': ((-680, 820, 130), (250, 150, 160), 56, 1.5)}
TREES = [(1050, -500), (1100, 100), (1050, 600), (400, -800), (500, 1000), (100, -1000)]
run(globals())
