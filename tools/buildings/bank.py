"""Bank, room `bank` (`s_vault`): a small temple of stone on Main Street, two columns, high windows with bars.
python bank.py look front,near,road,side [full] [lit]"""
from shops import *
NAME = 'bank'; GLOWS = SHINE; STONE = (1.75, 1.68, 1.5)
def build():
    m, s, dk, lt, F, u = shop('Bank', 400, 1100, 520, (-75, 75, 240), [(-330, -200, 110, 330), (200, 330, 110, 330)], wall='Cast', tint=STONE, trim=(.07, .10, .08), sill='stone', teeth=False, seed=8, twin=True)
    m.at(); m.box((-T - 70, -210, 372), (-T, 210, 440), 'Cast', STONE, 2); m.box((-T - 80, -222, 440), (4, 222, 456), 'Cast', STONE, 2); m.extrude([(-222, 456), (222, 456), (0, 540)], 0, -T - 76, 2, 'Cast', STONE); m.box((-T - 73, -170, 384), (-T - 69, 170, 430), 'Cast', (1.45, 1.4, 1.25), 1)      # the field for carved letters
    for y in (-160, 160):
        m.at((-T - 38, y, 0)); m.box((-30, -30, -44), (30, 30, 12), 'Cast', STONE, 2); m.box((-29, -29, 354), (29, 29, 372), 'Cast', STONE, 2); n = 60
        P = [((21.5 - (1.7 if i % 5 in (2, 3) else 0)) * math.cos(2 * math.pi * i / n), (21.5 - (1.7 if i % 5 in (2, 3) else 0)) * math.sin(2 * math.pi * i / n)) for i in range(n)]; m.add([(a * k, b * k, z) for z, k in ((18, 1.06), (180, 1.0), (346, .87)) for a, b in P], [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)], 'Cast', STONE, smooth=True); m.lathe([[29, 12], [29, 15], [23, 19]], 'Cast', STONE, 24); m.lathe([[19, 342], [27, 350], [27, 355]], 'Cast', STONE, 24)
    m.at(); m.box((-T - 14, -400, 470), (-T, 400, 486), 'Cast', STONE, 2); [m.box((-T - 72 - i * 34, -215 - 12 * i, -40), (-T, 215 + 12 * i, -2 - 13 * i), 'Cast', STONE, 1.5) for i in range(2)]; F.on(m)
    for a in (-330, 200): [m.box((u(a) + 6 + 17 * i, 4, 106), (u(a) + 9 + 17 * i, 7, 334), 'Rust', IRON, .4, 1) for i in range(8)]; [m.box((u(a) - 4, 3.6, z), (u(a) + 134, 7.4, z + 4), 'Rust', IRON, .4, 1) for z in (130, 220, 312)]
    # the night deposit box in the wall
    m.box((u(120), 0, 96), (u(166), 6, 150), 'Steel', (.8, .8, .8), 1.5); m.box((u(126), 6, 122), (u(160), 9, 142), 'Steel', (.6, .6, .6), 1); lampshade(m, (-T, 0, 332), 180, (.05, .07, .06), arm=24)
    s.at(); [blanket(s, q, 18, 5) for q in ([(-T - 78, -224, 456), (-T - 78, 0, 541), (4, 0, 541), (4, -224, 456)], [(-T - 78, 0, 541), (-T - 78, 224, 456), (4, 224, 456), (4, 0, 541)])]; s.at((-T, 0, 486), (0, 0, 90)); ridge(s, 226, 398, 0, 13, 0, 8, 2); ridge(s, -398, -226, 0, 13, 0, 8, 3)
OUT = (-T, -414, 1114, 414)
LAMPS = [{'at': (-T - 30, 0, 312), 'w': 22, 'size': 4}] + [{'at': (-T - 50, y, 190), 'w': 6, 'size': 60, 'lit': True} for y in (-265, 265)]
SHOTS = {**views(400, 480), 'near': ((-520, -300, 150), (0, 30, 220), 70, 1.2)}
run(globals())
