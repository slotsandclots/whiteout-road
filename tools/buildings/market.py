"""Mini-market, room `market` (`s_market`): lights off, its double doors wedged open with a trolley. The doors are models of their own, buildings.json stands them shut.
python market.py look front,near,road,side [full] [lit]"""
from shops import *
NAME = 'market'; GLOWS = SHINE
def build():
    m, s, dk, lt, F, u = shop('Market', 450, 1000, 360, (-85, 85, 215), [(-410, -120, 62, 240), (120, 410, 62, 240)], tint=(1.25, 1.12, .95), trim=(.09, .22, .11), glow='ColdPane', board=(-400, 400, 296, 344), awn=(110, 420, 290, (.10, .24, .12), (4,)), teeth=False, seed=9, twin=True, metal=True)
    m.at()      # crates before the window, a rack for trolleys, a freezer for ice
    r = random.Random(5)
    for i, (y, z) in enumerate(((150, 0), (212, 0), (274, 0), (181, 26), (243, 26))): m.at((-T - 34, y, z - 14), (0, 0, r.uniform(-4, 4))); [m.box((x, -28, q), (x + 1.6, 28, q + 7), 'Pine', (.62, .54, .40), .3, 1, along=1) for x in (-20, 18.4) for q in (1, 9.5, 18)]; [m.box((-20, y_, q), (20, y_ + 1.6, q + 7), 'Pine', (.62, .54, .40), .3, 1, along=0) for y_ in (-28, 26.4) for q in (1, 9.5, 18)]; m.box((-19, -27, 0), (19, 27, 1.5), 'Pine', (.5, .43, .32), .2); m.M and s.at((-T - 34, y, z + 8), (0, 0, 90)); (i > 2 or i == 0) and ridge(s, -26, 26, -17, 17, 0, 9, i)
    m.at((-T - 44, -270, -14)); m.box((-36, -70, 0), (36, 70, 150), 'Rust', (.62, .66, .68), 3); [m.box((-39, y - 31, 14), (-35, y + 31, 138), 'Rust', (.52, .57, .60), 2) for y in (-34, 34)]; [m.tube([(-42, y, 70), (-42, y, 100)], 1.4, 'Steel', seg=8) for y in (-6, 6)]; m.box((-37.5, -66, 142), (-35, 66, 149), 'Rust', (.05, .16, .35), .4); s.at((-T - 44, -270, 136), (0, 0, 90)); ridge(s, -69, 69, -35, 35, 0, 15, 3)
OUT = (-T, -464, 1014, 464)
LAMPS = [{'at': (-T - 44, y, 338), 'w': 9, 'size': 4} for y in (-240, 240)] + [{'at': (-T - 60, y, 140), 'w': 9, 'color': (.72, .86, 1), 'size': 100, 'lit': True} for y in (-265, 265)]
SHOTS = views(450, 360)
run(globals())
