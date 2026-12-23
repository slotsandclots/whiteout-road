"""Laundromat, room `laundromat` (`s_dryers`): a low shop with a wall of glass; steam comes from the dryers' pipes at the side.
python laundromat.py look front,near,road,side [full] [lit]"""
from shops import *
NAME = 'laundromat'; GLOWS = {**SHINE, 'TubeCold': ((.78, .90, 1.0), 9.0)}
def build():
    m, s, dk, lt, F, u = shop('Laundromat', 400, 900, 350, (-50, 50, 212), [(-350, -80, 46, 236), (80, 350, 46, 236)], wall='Cast', tint=(1.5, 1.55, 1.5), trim=(.08, .20, .26), glow='ColdPane', board=(-330, 330, 262, 332), teeth=False, seed=11, metal=True)
    F.on(lt)      # rows of round doors behind the glass, a bench
    for a, b in ((-350, -80), (80, 350)):
        for k in range(3):
            for z in (84, 156): c = a + 45 + k * 90; lt.box((u(c - 40), -T - 9.4, z - 33), (u(c + 40), -T - 9, z + 33), 'Plain', (.50, .52, .52), 0); lt.add([(u(c + 25 * math.cos(q)), -T - 8.8, z + 25 * math.sin(q)) for q in [i * math.pi / 10 for i in range(20)]], [list(range(20))], 'Plain', (.05, .06, .07))
    m.at(); [m.tube(curve([(150 + i * 110, 414, 210), (150 + i * 110, 436, 210), (150 + i * 110, 440, 260), (150 + i * 110, 440, 330)], 4), 9, 'Rust', ZINC, 14) for i in range(4)]
    F.on(m); m.box((u(200), 3, -14), (u(330), 40, 24), 'Pine', (.4, .37, .32), 1, 1, along=0); s.at((-T - 21, 0, 24), (0, 0, 90)); ridge(s, 202, 328, -18, 18, 0, 11, 6)
OUT = (-T, -414, 914, 414)
LAMPS = [{'at': (-T - 44, y, 326), 'w': 9, 'size': 4} for y in (-198, 198)] + [{'at': (-T - 60, y, 140), 'w': 9, 'color': (.72, .86, 1), 'size': 100, 'lit': True} for y in (-215, 215)]
SHOTS = views(400, 350)
run(globals())
