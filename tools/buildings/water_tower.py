"""The railroad's water tower: a wooden tank on heavy legs, frozen over. Zero is the middle of its foot on the ground; the spout points to +y, over the middle of a track 550 away.
WaterTower_Spout is a model of its own, hinged at its zero (id `spout`): as placed it is drawn up, out of the way of a train. Turned down by 55 degrees about its x axis its lower edge hangs 450 over the ground, above the middle of the track; no engine may pass then (id `spout_chains`: hide the chains while it is down).
python water_tower.py look front,under,far [full]"""
from bkit import *
NAME = 'water_tower'
GLOWS = {}
R, LEG, HT = 160, 470, 330; OUT = (-160, -160, 160, 160); WOOD, IR = (.40, .32, .25), (.10, .085, .08)
def build():
    m, s, sp, ch = (Model('WaterTower_' + k) for k in ('Shell', 'Snow', 'Spout', 'Chains')); r = random.Random(4); c = 118
    P = [(-c, -c), (c, -c), (c, c), (-c, c)]
    for x, y in P: m.box((x - 38, y - 38, -30), (x + 38, y + 38, 26), 'Cast', (.8, .77, .72), 3); m.box((x - 15, y - 15, 26), (x + 15, y + 15, LEG - 26), 'Pine', tone(WOOD, r), 2, 1, along=2); m.box((x - 18, y - 18, 24), (x + 18, y + 18, 44), 'Rust', IR, 1)
    for a, b in (((-46, -47), (46, -44)), ((-46, 44), (46, 47)), ((-47, -46), (-44, 46)), ((44, -46), (47, 46))):      # the frost box: boards round the pipe, so that it does not freeze
        q = 0 if b[0] - a[0] > 20 else 1; [m.box([a[0] + i * 11.5, a[1], -20] if q == 0 else [a[0], a[1] + i * 11.5, -20], [a[0] + i * 11.5 + 11, b[1], LEG - 26] if q == 0 else [b[0], a[1] + i * 11.5 + 11, LEG - 26], 'Pine', tone(WOOD, r, .16), .5, 1, along=2) for i in range(8)]
    [m.box((-50, -50, z), (50, 50, z + 9), 'Pine', tone(WOOD, r), 1, 1) for z in (60, 200, 340)]
    for (x, y), (p, q) in zip(P, P[1:] + P[:1]):
        for a, b in ((40, 235), (245, LEG - 34)): m.tube([(x, y, a), (p, q, b)], 3, 'Rust', IR, 6); m.tube([(p, q, a), (x, y, b)], 3, 'Rust', IR, 6)
        k = Vector((p - x, q - y, 0)).normalized() * 14; m.tube([(x - k.x, y - k.y, 240), (p + k.x, q + k.y, 240)], 11, 'Pine', WOOD, 4)
    for i in range(5): y = -128 + 64 * i; m.box((-168, y - 9, LEG - 26), (168, y + 9, LEG), 'Pine', tone(WOOD, r), 1.5, 1, along=0)
    for i in range(12): m.box((-172 + i * 28.7, -172, LEG), (-172 + i * 28.7 + 27.6, 172, LEG + 7), 'Pine', tone(WOOD, r, .14), .8, 1, along=1)
    n = 44; z0, z1 = LEG + 7, LEG + HT
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + .97) / n; q = r.uniform(-.8, .8); c_ = tone(WOOD, r, .2); m.add([((R + q - 6 * v) * math.cos(t), (R + q - 6 * v) * math.sin(t), z) for z, v in ((z0, 0), (z1, 1)) for t in (a, b)], [[0, 1, 3, 2]], 'Pine', c_, along=2)
    m.lathe([[R - 3, z0], [R - 9, z1]], 'Plain', DARK, n, cap=False); [m.lathe([[R + 2.4 - 6 * f, z0 + HT * f - 3], [R + 2.4 - 6 * f, z0 + HT * f + 3]], 'Rust', IR, n, cap=False) for f in (.05, .14, .24, .36, .50, .66, .84)]
    m.lathe([[R - 8, z1 - 4], [R + 18, z1 - 10], [R + 16, z1], [.1, z1 + 118]], 'Shingle', (.62, .58, .54), 32); m.lathe([[9, z1 + 112], [5, z1 + 150], [.1, z1 + 166]], 'Rust', IR, 10); m.at((60, 40, z1 + 66)); m.box((-24, -24, 0), (24, 24, 34), 'Pine', WOOD, 1.5); m.at()
    snowsheet(s, lambda a, b: (lambda t, q: (q * math.cos(t), q * math.sin(t), z1 - 6 + (R + 22 - q) * .66 + 22 * min(1, (R + 22 - q) / 14) ** .5 * (.8 + .4 * n3(math.cos(t) * 2, math.sin(t) * 2 + q / 50, 3))))(2 * math.pi * a, (R + 22) * (1 - b * .97)), 40, 14)
    # ladder up to the hatch, a gauge board with a float
    for y in (-60, -22): m.tube([(-R - 22, y, 10), (-R - 22, y, z1 + 6), (-R + 24, y, z1 + 34)], 2, 'Rust', IR, 6)
    [m.tube([(-R - 22, -60, 34 + 30 * i), (-R - 22, -22, 34 + 30 * i)], 1.3, 'Rust', IR, 5) for i in range(int((z1 - 30) / 30))]; [m.tube([(-R - 22, y, z), (-R, y, z)], 1.4, 'Rust', IR, 5) for y in (-60, -22) for z in (z0 + 30, z0 + 200)]
    m.box((-R - 7, 30, z0 + 40), (-R - 3, 46, z1 - 20), 'Clap', (.62, .60, .52), .5, along=2); [m.box((-R - 8, 30, z0 + 60 + 25 * i), (-R - 6.6, 46 if i % 2 else 39, z0 + 62.5 + 25 * i), 'Plain', DARK, 0) for i in range(9)]; m.box((-R - 11, 27, z0 + 118), (-R - 7, 49, z0 + 126), 'Rust', (.5, .12, .07), .6)
    # the spout: a valve box on the tank, a curved pipe on a hinge, chains to counterweights
    m.at(); m.box((-26, R - 14, z0 + 8), (26, R + 16, z0 + 62), 'Rust', IR, 2); A = (0, R + 20, z0 + 34); [m.tube([(k * 40, R - 6, z0 + 190), (k * 40, R + 60, z0 + 190)], 4, 'Rust', IR, 6) or m.tube([(k * 40, R + 60, z0 + 190), (k * 40, R - 6, z0 + 130)], 2.6, 'Rust', IR, 5) for k in (-1, 1)]; m.box((-46, R + 54, z0 + 184), (46, R + 62, z0 + 196), 'Rust', IR, 1)
    [m.lathe([[.1, -10], [15, -10], [15, 24], [.1, 24]], 'Rust', (.13, .11, .10), 12) for k in (-1, 1) if m.at((k * 40, R + 34, z0 + 118))]; m.at(); [m.tube([(k * 40, R + 34, z0 + 140), (k * 40, R + 34, z0 + 188)], .9, 'Rust', IR, 4) for k in (-1, 1)]
    e = 550 - A[1]; sp.tube(curve([(0, -8, 0), (0, 40, 2), (0, e * .55, -6), (0, e - 60, -14), (0, e - 12, -24), (0, e, -A[2] + 455)], 4), 15, 'Rust', (.17, .15, .14), 14); sp.lathe([[17, 0], [19, 0], [19, 5]], 'Rust', IR, 14, cap=False); sp.at((0, e, -A[2] + 450)); sp.lathe([[17, 0], [19.5, 0], [19.5, 12], [15, 14]], 'Rust', IR, 14, cap=False); sp.at(); UP = math.radians(55); sp.bm.transform(Matrix.Rotation(UP, 4, 'X')); on = lambda y, z: (y * math.cos(UP) - z * math.sin(UP), y * math.sin(UP) + z * math.cos(UP))
    [ch.tube([(k * 17, *on(e * .6, 2)), (k * 40, 40, z0 + 188 - A[2])], .9, 'Rust', IR, 4) for k in (-1, 1)]; icicles(sp, (0, *on(60, -15)), (0, *on(e - 40, -28)), 4, longest=40, gap=.3)
    # frozen leaks: runs down the staves and a pillar of ice under the tank
    for i in range(9):
        t = r.uniform(0, 6.28); w, l = r.uniform(8, 22), r.uniform(70, 270); s.at((R * math.cos(t), R * math.sin(t), z0 + l + 1), (0, 0, math.degrees(t))); s.tube([(1, 0, 0), (3, 0, -l * .3), (4, 0, -l * .7), (4, 0, -l)], [w * .2, w * .55, w * .7, w], 'Ice', (1, 1, 1), 7)
    s.at(); [icicles(s, ((R + 8) * math.cos(a), (R + 8) * math.sin(a), LEG - 2), ((R + 8) * math.cos(a + .5), (R + 8) * math.sin(a + .5), LEG - 2), i, longest=120, gap=.3) for i, a in enumerate(np.arange(0, 6.2, .52))]
    s.at((66, 52, 0)); s.lathe([[62, -10], [44, 14], [26, 50], [17, 130], [13, 260], [18, 380], [30, LEG - 30], [44, LEG]], 'Ice', (1, 1, 1), 14, cap=False); s.at((-70, -40, 0)); s.lathe([[40, -10], [24, 20], [10, 70], [3, 120], [.1, 140]], 'Ice', (1, 1, 1), 10, cap=False)
    s.at(); drifts(s, (-140, -140, 140, 140), 34, 170, 8, z=4, step=18, lee=(1, 0)); snowsheet(s, lambda a, b: (-160 + 320 * a, -160 + 320 * b, 27 + 7 * n3(a * 4, b * 4, 6)), 12, 12); s.at(); [place('WaterTower_' + n) for n in ('Shell', 'Snow')]; place('WaterTower_Spout', A, 0, 'spout'); place('WaterTower_Chains', A, 0, 'spout_chains')
GROUND = 0
LAMPS = []; MOON = .34; SKY = 1.4; SIGHT = 60
SHOTS = {'spout': ((-700, 520, 160), (0, 260, 640), 50, 2.0), 'front': ((-1100, 820, 170), (0, 130, 450), 60, 2.1), 'under': ((-330, 640, 150), (0, 60, 470), 80, 2.2), 'far': ((-900, -1300, 170), (0, 60, 450), 56, 2.1)}
def CLEARING(x, y): return x < 1500
run(globals())
