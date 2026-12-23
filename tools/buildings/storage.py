"""Storage units, room `storage` (`s_storage`): two rows of tin with roller doors. Number twelve in the front row is open, with a light in it. Its inside is part of the shell when no room stands there: `Storage_Unit12`.
python storage.py look front,near,road [full] [lit]"""
from bkit import *
from gas_station import shutter
NAME = 'storage'; GLOWS = {'BulbWarm': ((1.0, .66, .32), 14.0)}
N, PITCH_, DW, DH = 12, 320, 270, 230; TIN, DOOR = (.60, .61, .58), (.42, .13, .04); Y = [(i - 8) * PITCH_ for i in range(N)]      # unit 12 is the ninth from the left, its middle is y = 0
W0, W1, L, H = Y[0] - PITCH_ / 2, Y[-1] + PITCH_ / 2, 600 + 2 * T, 280
def row(name, twelve):
    m = Model(name); s = Model(name + 'Snow'); hs = [(y - DW / 2 - W0, y + DW / 2 - W0, 0, DH) for y in Y]; front = Face((-T, W0), 90, W1 - W0, H + 34, holes=hs, z0=-20); right = Face((-T, W1), 0, L, H, z0=-20); left = Face((L - T, W0), 180, L, H, z0=-20); back = Face((L - T, W1), 270, W1 - W0, H - 20, z0=-20)
    for F in (front, left, right, back): flatwall(F, m, 'Corrugate', TIN)
    for i, h in enumerate(hs):
        open_ = twelve and i == 8; frame(front.on(m), *h, -T, 2, -9, 'Rust', (.40, .41, .41), bottom=False)
        if not open_: shutter(m, front, h, DOOR, 0, seed=i + (0 if twelve else 40), dents=.8); front.on(m); m.box((h[0] + 120, -3, 14), (h[0] + 150, 1, 20), 'Steel', bevel=.5); m.box((h[1] - 26, -4, 100), (h[1] - 16, 2, 116), 'Steel', bevel=1)
        else: front.on(m); m.box((h[0] + 2, -T - 26, DH - 8), (h[1] - 2, -T + 2, DH + 22), 'Corrugate', DOOR, 10)
        front.on(m); m.box((h[0] + DW / 2 - 24, 0, DH + 14), (h[0] + DW / 2 + 24, 2.5, DH + 44), 'Rust', (.66, .66, .62), .6)      # a plate for the number
    A = [(-T - 34, W0 - 16, H + 38), (-T - 34, W1 + 16, H + 38), (L + 6, W1 + 16, H - 14), (L + 6, W0 - 16, H - 14)]; m.at(); m.add(A + [(p[0], p[1], p[2] + 6) for p in A], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4], [1, 2, 6, 5], [2, 3, 7, 6]], 'Corrugate', (.40, .42, .42), shift=(0, 0)); blanket(s, [(p[0], p[1], p[2] + 6) for p in A], 24, 9 if twelve else 4, cell=22); icicles(s, (-T - 35, W0, H + 38), (-T - 35, W1, H + 38), 6, longest=34, gap=.5)
    m.at(); m.box((-T - 70, W0 - 10, -40), (4, W1 + 10, -2), 'Cast', (.8, .8, .78), 2); s.at(); drifts(s, (-T, W0, L - T, W1), 50, 170, 7 if twelve else 23, clear=[(-T - 60, 0, 230)] if twelve else [], lee=(0, 1), step=24, z=-14, floor=-24); s.at()
def build():
    row('Storage_Row', True); row('Storage_RowB', False); [place(q) for q in ('Storage_Row', 'Storage_RowSnow')]; [place(q, (-1900, 640, 0), 180) for q in ('Storage_RowB', 'Storage_RowBSnow')]
    k = Model('Storage_Unit12'); w = PITCH_ / 2 - 5
    for y in (-w, w): k.add([(0, y, 0), (596, y, 0), (596, y, 262), (0, y, 262)], [[0, 1, 2, 3]], 'Corrugate', (.62, .63, .60))
    k.add([(596, -w, 0), (596, w, 0), (596, w, 262), (596, -w, 262)], [[0, 1, 2, 3]], 'Corrugate', (.62, .63, .60)); k.add([(-T, -w, 0), (596, -w, 0), (596, w, 0), (-T, w, 0)], [[0, 1, 2, 3]], 'Cast', (.9, .9, .88)); k.add([(0, -w, 262), (596, -w, 262), (596, w, 262), (0, w, 262)], [[0, 1, 2, 3]], 'Pine', (.4, .37, .33)); k.tube([(240, 0, 262), (240, 0, 212)], .6, 'Plain', DARK, 6); k.ball((240, 0, 206), (4, 4, 5.4), 'BulbWarm', seg=14, rings=10)
    r = random.Random(12)      # boots, lined up
    b = Model('Storage_Boot'); b.lathe([[4.9, 7], [5.2, 14], [5.6, 24], [5.6, 25], [4.8, 25], [4.6, 12]], 'Wool', (.20, .13, .09), 12, cap=False); b.at((-6, 0, 4.4)); b.ball((0, 0, 0), (12.5, 4.9, 6), 'Wool', (.20, .13, .09), 14, 8); b.at(); b.box((-19, -5, -1), (6, 5, 1.6), 'Plain', DARK, 1)
    for i in range(9):
        for j in range(11):
            y = -128 + j * 25.6; [place('Storage_Boot', (90 + i * 46 + r.uniform(-1.5, 1.5), y + d, 1), r.uniform(-4, 4)) for d in (-6, 6)]
    place('Storage_Unit12'); g = Model('Storage_Fence')

    for x0, x1, y in ((-1900, 640, W0 - 260),):
        for i in range(9): x = x0 + (x1 - x0) * i / 8; g.tube([(x, y, -40), (x, y, 220)], 3, 'Rust', ZINC, 8); g.tube([(x, y, 216), (x, y - 24, 240)], 1.4, 'Rust', ZINC, 6)
        for z in (-6, 100, 214): g.tube([(x0, y, z), (x1, y, z)], 1.6, 'Rust', ZINC, 6)
        for z in (222, 230, 239): g.tube([(x0, y - (z - 216), z), (x1, y - (z - 216), z)], .5, 'Rust', IRON, 4)
    place('Storage_Fence')
GROUND = -14
def track(x, y): return (6 + 2 * n3(x, y, 9, 60)) * sum(math.exp(-((x - k + 20 * math.sin(y / 420)) / 15) ** 4) for k in (-860, -700))
OUT = (-T, W0, L - T, W1)
LAMPS = [{'at': (240, 0, 196), 'w': 26, 'size': 5}, {'at': (-T - 60, -900, 330), 'w': 0.01, 'size': 5}]
SHOTS = {'front': ((-880, -760, 160), (0, 120, 130), 60, 1.2), 'near': ((-430, -120, 150), (100, 10, 90), 62, 1.3), 'road': ((-800, -3300, 260), (-500, 0, 120), 56, 1.4)}
def CLEARING(x, y): return x < 700 and y > W0 - 400
TREES = [(900, -900), (900, 0), (900, 800), (1000, 1500)]
run(globals())
