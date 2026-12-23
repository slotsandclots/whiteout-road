"""Pawn shop, room `pawn` (`s_pawn`): two storeys of brick, bars before the window, three balls on an arm.
python pawn.py look front,near,road,side [full] [lit]"""
from shops import *
NAME = 'pawn'; GLOWS = {**SHINE, 'CandleFlame': ((1.0, .55, .18), 9.0)}
def build():
    m, s, dk, lt, F, u = shop('Pawn', 280, 800, 640, (-220, -128, 210), [(-70, 230, 70, 236)], trim=(.20, .07, .05), board=(-250, 250, 262, 326), seed=6, upper=[(-210, -130, 400, 540), (-40, 40, 400, 540), (130, 210, 400, 540)])
    F.on(m); [m.box((u(-70) + 6 + 14.4 * i, 4, 66), (u(-70) + 8 + 14.4 * i, 6, 240), 'Rust', IRON, .3, 1) for i in range(21)]; [m.box((u(-74), 3.6, z), (u(234), 6.4, z + 3), 'Rust', IRON, .3, 1) for z in (90, 150, 215)]
    F.on(lt); r = random.Random(2)
    for i in range(9): y, h = -50 + i * 32 + r.uniform(-7, 7), r.uniform(7, 24); lt.tube([(u(y), -T - 7, 84), (u(y), -T - 7, 84 + h)], 2, 'Plain', (.6, .56, .45), 8); lt.ball((u(y), -T - 7, 87.5 + h), (1.1, 1.1, 3.2), 'CandleFlame', seg=8, rings=6)
    for G in (lt, dk): F.on(G); G.box((u(-68), -T - 9, 80), (u(228), -T - 4, 84), 'Pine', (.3, .2, .13), .3); [G.box((u(y), -T - 10.4, 84), (u(y + w), -T - 8.6, 84 + h), 'Plain', (.012, .01, .008), 1) for y, w, h in ((-60, 34, 40), (-6, 12, 66), (22, 50, 28), (92, 20, 80), (130, 60, 36), (204, 18, 58))]
    m.at(); m.tube([(-T, -262, 372), (-T - 78, -262, 372)], 2, 'Rust', IRON, 10); m.tube(curve([(-T, -262, 330), (-T - 30, -262, 340), (-T - 46, -262, 372)], 5), 1.3, 'Rust', IRON, 8); [m.tube([(-T - x, -262, 372), (-T - x, -262, z + 11)], .8, 'Rust', IRON, 6) or m.ball((-T - x, -262, z), 12, 'Steel', (.85, .62, .25), 20, 14) for x, z in ((26, 344), (68, 344), (47, 322))]
OUT = (-T, -294, 814, 294)
LAMPS = [{'at': (-T - 44, y, 320), 'w': 9, 'size': 4} for y in (-150, 150)] + [{'at': (-T - 50, 80, 130), 'w': 6, 'color': (1, .55, .22), 'size': 60, 'lit': True}]
SHOTS = {**views(280, 600), 'near': ((-400, -260, 150), (0, 40, 210), 70, 1.2)}
run(globals())
