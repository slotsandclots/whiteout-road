"""The radio hut, room `radio_hut` (`s_tower`): a hut of blocks under a lattice mast with a red lamp, high up. The lamp is a model of its own (`red_lamp`), so that it can blink.
python radio_hut.py look front,near,mast [full] [lit]"""
from bkit import *
NAME = 'radio_hut'; GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0), 'BeaconRed': ((1.0, .03, .01), 22.0)}
W0, W1, L, H = -200 - T, 200 + T, 400 + 2 * T, 262; BL = (1.7, 1.72, 1.66); MX, MY, MH = 260, 560, 4600; RED, WHITE = (.42, .06, .03), (.62, .62, .60)
def build():
    m = Model('RadioHut_Shell'); s = Model('RadioHut_Snow'); dk, lt = Model('RadioHut_Dark'), Model('RadioHut_Lit'); u = lambda y: y - W0
    front = Face((-T, W0), 90, W1 - W0, H, holes=[(u(-130), u(-40), 0, 205), (u(40), u(130), 100, 185)], z0=-24); left = Face((L - T, W0), 180, L, H, holes=[(150, 230, 150, 210)], z0=-24); right = Face((-T, W1), 0, L, H, holes=[(200, 262, 150, 205)], z0=-24); back = Face((L - T, W1), 270, W1 - W0, H, z0=-24)
    for F in (front, left, right, back):
        flatwall(F, m, 'Cast', BL); F.on(m)
        for i, z in enumerate(range(0, H - 10, 20)):
            sp = [(0, F.W)]
            for h in F.holes: sp = [q for a, b in sp for q in (((a, min(b, h[0] - 6)), (max(a, h[1] + 6), b)) if h[2] - 6 < z < h[3] + 6 else ((a, b),)) if q[1] - q[0] > 1]
            [m.box((a, -.4, z), (b, .4, z + 1), 'Plain', (.17, .17, .16), 0) for a, b in sp]
    doorframe(front, m, front.holes[0], (.26, .28, .28), casing=5, mat='Rust'); door('RadioHut_Door', 90, 205, (.12, .20, .17), mat='Rust', metal=True); shut(front, 'RadioHut_Door', front.holes[0], id='front_door'); behind(front, dk, lt, front.holes[0], curtain=None)
    window(front, m, front.holes[1], s, (2, 1), (.3, .32, .32), casing=0, hung=False, seed=3); behind(front, dk, lt, front.holes[1], curtain=None); front.on(m); h = front.holes[1]; [m.box((h[0] + 8 + 14 * i, 3, h[2] - 4), (h[0] + 10 + 14 * i, 5, h[3] + 4), 'Rust', IRON, .3, 1) for i in range(6)]
    window(left, m, left.holes[0], s, (2, 1), (.3, .32, .32), casing=0, hung=False, seed=4); behind(left, dk, lt, left.holes[0], curtain=None); right.on(m); h = right.holes[0]; m.box((h[0], -T, h[2]), (h[1], -6, h[3]), 'Plain', DARK, 0); [m.box((h[0], -6, h[2] + 7 * i), (h[1], 1 + i % 2, h[2] + 7 * i + 5), 'Rust', ZINC, .4) for i in range(8)]
    m.at(); m.box((-T - 24, W0 - 24, H), (L + 10, W1 + 24, H + 16), 'Cast', (1.5, 1.5, 1.45), 2); A = [(-T - 25, W0 - 25, H + 16), (-T - 25, W1 + 25, H + 16), (L + 11, W1 + 25, H + 16), (L + 11, W0 - 25, H + 16)]; blanket(s, A, 27, 3, open_top=False); icicles(s, (-T - 24, W0 - 20, H), (-T - 24, W1 + 20, H), 5, longest=46); lampshade(m, (-T, -85, 240), 180, (.05, .06, .06), arm=22); m.box((-T - 6, 30, 206), (-T, 140, 240), 'Rust', (.6, .6, .57), .8)
    m.box((-T - 80, -150, -30), (-T, -20, -3), 'Cast', (.85, .85, .82), 2); m.box((200, W1 + 6, -24), (330, W1 + 90, 86), 'Rust', (.16, .24, .20), 3); [m.box((210 + i * 16, W1 + 89, 10), (220 + i * 16, W1 + 92, 70), 'Rust', (.12, .18, .15), .6) for i in range(7)]; ridge(s.at((200, W1 + 48, 86)), 2, 128, -40, 40, 0, 16, 5); m.tube(curve([(216, W1 + 30, 86), (216, W1 + 30, 150), (200, W1 + 30, 164)], 5), 4, 'Rust', IRON, 10)
    # the mast: three legs, horizontals, diagonals in bands of red and white, a ladder, guy wires, dishes
    t = Model('RadioMast'); R = lambda z: 52 - 26 * z / MH; leg = lambda i, z: (R(z) * math.cos(i * 2.0944), R(z) * math.sin(i * 2.0944), z); n = 46; st = MH / n
    for k in range(n):
        c = RED if (k // 6) % 2 == 0 else WHITE; z0, z1 = k * st, (k + 1) * st
        for i in range(3): t.tube([leg(i, z0), leg(i, z1)], 3, 'Rust', c, 6); t.tube([leg(i, z1), leg((i + 1) % 3, z1)], 1.2, 'Rust', c, 4); t.tube([leg(i, z0), leg((i + 1) % 3, z1)] if k % 2 else [leg((i + 1) % 3, z0), leg(i, z1)], 1.2, 'Rust', c, 4)
    [t.tube([(R(0) * .45, d, 40), (R(MH) * .45, d, MH - 60)], 1, 'Rust', ZINC, 4) for d in (-13, 13)]; [t.tube([(R(z) * .45, -13, z), (R(z) * .45, 13, z)], .8, 'Rust', ZINC, 4) for z in range(50, 1300, 32)]
    for i in range(3):
        a = i * 2.0944 + 1.0472
        for z in (1500, 3000, 4400): t.tube([(R(z) * .6 * math.cos(a), R(z) * .6 * math.sin(a), z), (1500 * math.cos(a), 1500 * math.sin(a), 0)], 1, 'Rust', IRON, 4)
        t.at((1500 * math.cos(a), 1500 * math.sin(a), 0)); t.box((-40, -40, -40), (40, 40, 22), 'Cast', (.85, .85, .8), 3); t.at()
    for z, a in ((2300, 200), (2700, 150), (3500, 230)): t.at((40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a)), z), (0, 0, a)); t.M = t.M @ Matrix.Rotation(math.pi / 2, 4, 'Y'); t.lathe([[.1, 0], [40, 8], [62, 26], [62, 44], [60, 44], [60, 27], [.1, 10]], 'Rust', WHITE, 20); t.at()
    t.box((-60, -60, -40), (60, 60, 14), 'Cast', (.85, .85, .8), 3); t.tube([(0, 0, MH - 10), (0, 0, MH + 260)], 3, 'Rust', WHITE, 8); place('RadioMast', (MX, MY, -14))
    b = Model('RadioMast_Lamp'); b.ball((0, 0, 0), (15, 15, 20), 'BeaconRed', seg=14, rings=10); place('RadioMast_Lamp', (MX, MY, MH + 260), 0, 'red_lamp'); [place('RadioMast_Lamp', (MX + 40 * math.cos(a), MY + 40 * math.sin(a), 2350), 0, 'red_lamp%d' % (i + 2)) for i, a in enumerate((1, 4))]
    m.tube(curve([(250, W1, 232), (252, W1 + 160, 216), (MX, MY - 30, 226)], 5), 2.4, 'Plain', DARK, 6); m.tube([(250, W1, 238), (252, MY - 24, 238)], 2, 'Rust', ZINC, 6)      # cables under an ice bridge
    drifts(s, (-T, W0, L - T, W1), 56, 170, 13, clear=[(-T - 70, -85, 130)], lee=(0, -1), z=-14); s.at(); [place(q) for q in ('RadioHut_Shell', 'RadioHut_Snow', 'RadioHut_Dark', 'RadioHut_Lit')]
GROUND = -14
OUT = (-T, W0, L - T, W1)
LAMPS = [{'at': (-T - 30, -85, 220), 'w': 18, 'size': 4}, {'at': (MX, MY, 4830), 'w': 900, 'color': (1, .03, .01), 'size': 30}, {'at': (MX - 60, MY, 2350), 'w': 160, 'color': (1, .03, .01), 'size': 20}, {'at': (-70, 85, 140), 'w': 4, 'size': 40, 'lit': True}]
SHOTS = {'front': ((-900, -560, 130), (60, 130, 210), 62, 1.6), 'near': ((-380, 40, 150), (0, -10, 140), 62, 1.2), 'mast': ((-3300, -1500, 160), (200, 200, 2000), 74, 1.6)}
TREES = [(900, -300), (1000, 400), (700, -700), (1100, 1100), (500, 1300)]
run(globals())
