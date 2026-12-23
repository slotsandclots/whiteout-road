"""Sheriff's office, room `sheriff` (`s_cells`): brick, a stone door case, small barred windows of the cells at the side.
python sheriff.py look front,near,road,side [full] [lit]"""
from shops import *
NAME = 'sheriff'; GLOWS = {**SHINE, 'GlobeBlue': ((.03, .12, 1.0), .7)}
def build():
    m, s, dk, lt, F, u = shop('Sheriff', 350, 900, 380, (-55, 55, 214), [(-280, -130, 88, 226), (130, 280, 88, 226)], tint=(.95, .86, .74), trim=(.09, .11, .15), sill='stone', board=(-190, 190, 286, 340), seed=15, blind=168)
    F.on(m); [m.box((u(a), 0, -14), (u(b), 9, 236), 'Cast', (1.5, 1.45, 1.3), 1.5) for a, b in ((-88, -64), (64, 88))]; m.box((u(-96), 0, 236), (u(96), 13, 262), 'Cast', (1.5, 1.45, 1.3), 2)
    m.at()      # two globes on iron arms, an aerial
    for y in (-76, 76): m.tube(curve([(-T - 9, y, 176), (-T - 34, y, 172), (-T - 34, y, 188)], 4), 1.5, 'Rust', IRON, 8); m.ball((-T - 34, y, 202), 12, 'GlobeBlue', seg=18, rings=12)
    m.tube([(200, 0, 344), (200, 0, 900)], 3, 'Rust', ZINC, 8); [m.tube([(200, 0, z), (200 + 60 * a, 60 * b, z)], 1, 'Rust', ZINC, 6) for z in (720, 800, 880) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; [m.tube([(200, 0, 700), (x, y, 350)], .5, 'Rust', IRON, 4) for x, y in ((40, -250), (40, 250), (600, 0))]
OUT = (-T, -364, 914, 364)
LAMPS = [{'at': (-T - 44, y, 334), 'w': 9, 'size': 4} for y in (-114, 114)] + [{'at': (-T - 60, y, 202), 'w': 3, 'color': (.15, .3, 1), 'size': 24} for y in (-76, 76)] + [{'at': (-T - 50, y, 150), 'w': 6, 'size': 80, 'lit': True} for y in (-205, 205)]
SHOTS = views(350, 380)
run(globals())
