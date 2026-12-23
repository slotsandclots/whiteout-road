"""Animal clinic, room `vet` (`s_vet`): white boards, a low porch roof, a fenced run for dogs at the side.
python vet.py look front,near,road,side [full] [lit]"""
from shops import *
NAME = 'vet'; GLOWS = SHINE
def build():
    m, s, dk, lt, F, u = shop('Vet', 330, 900, 336, (-240, -145, 208), [(-70, 60, 92, 210), (150, 280, 92, 210)], wall='Clap', tint=(.70, .72, .70), trim=(.07, .19, .20), board=(-80, 290, 246, 306), seed=12, sill=None, curtain=(.20, .30, .28))
    F.on(lt)      # cages stand before the windows
    for a in (-70, 150):
        for i in range(3): y = a + 4 + i * 42; lt.box((u(y), -T - 8, 86), (u(y + 38), -T - 7, 90), 'Plain', DARK, 0); [lt.box((u(y + 1 + 6 * j), -T - 8, 90), (u(y + 1.8 + 6 * j), -T - 7, 130), 'Plain', DARK, 0) for j in range(7)]; lt.box((u(y), -T - 8, 128), (u(y + 38), -T - 7, 131), 'Plain', DARK, 0); lt.ball((u(y + 14 + 5 * i), -T - 8.6, 98), (12, .4, 9), 'Plain', DARK, 12, 8); lt.ball((u(y + 25 - 3 * i), -T - 8.8, 111), (6, .4, 6), 'Plain', DARK, 12, 8)
    m.at(); g = Model('Vet_Run'); gs = Model('Vet_RunSnow'); y0, y1, x0, x1 = 350, 640, 120, 760
    for a, b in (((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y1), (x1, y0))):
        n = max(2, round(math.dist(a, b) / 160)); d_ = math.dist(a, b); q = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        for i in range(n + 1): g.tube([(*q(i / n), -40), (*q(i / n), 176)], 2.6, 'Rust', ZINC, 8); gs.at((*q(i / n), 176)); gs.lathe([[4, 0], [3.4, 4], [.1, 6]], 'Drift', seg=10); gs.at()
        g.tube([(*a, 172), (*b, 172)], 2, 'Rust', ZINC, 8); k = int(d_ / 16)
        for i in range(-10, k):
            lo, hi = max(0, i * 16), min(d_, i * 16 + 164)
            if hi - lo < 4: continue
            for sgn in (1, -1): zz = [(-20 + (e - i * 16) * 1.16) if sgn > 0 else (170 - (e - i * 16) * 1.16) for e in (lo, hi)]; g.tube([(*q(lo / d_), zz[0]), (*q(hi / d_), zz[1])], .28, 'Rust', ZINC, 3)
    for x in (300, 520): g.at((x, 420, -14)); g.box((-45, -40, 0), (45, 40, 62), 'Pine', (.45, .38, .30), 1, 1, along=0); g.box((-14, 40, 4), (14, 41, 46), 'Plain', DARK, 0); g.box((-52, -48, 62), (52, 48, 67), 'Asphalt', bevel=1); gs.at((x, 420, 53)); ridge(gs, -50, 50, -46, 46, 0, 18, x)
    g.at(); gs.at(); drifts(gs, (x0, y0 + 6, x1, y1), 26, 90, 5, floor=-20, z=-14); gs.at(); place('Vet_Run'); place('Vet_RunSnow')
OUT = (-T, -344, 914, 344)
LAMPS = [{'at': (-T - 44, y, 300), 'w': 10, 'size': 4} for y in (-6, 216)] + [{'at': (-T - 50, 80, 150), 'w': 7, 'size': 80, 'lit': True}]
SHOTS = {**views(330, 336), 'side': ((-500, 1050, 160), (300, 400, 130), 58, 1.4)}
run(globals())
