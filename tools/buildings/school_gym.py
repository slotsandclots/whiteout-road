"""The school's gym from outside, room `school_gym`: a tall brick hall, high windows, double doors under a concrete roof, low class rooms at the side.
python school_gym.py look front,near,road,side [full] [lit]"""
from bkit import *
NAME = 'school_gym'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'ColdPane': ((.62, .80, 1.0), .5), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -800 - T, 800 + T, 1800 + 2 * T, 740; OUT = (-T, W0, L - T, W1); STONE, STEEL, BR = (1.0, .98, .9), (.36, .40, .40), (1.35, 1.05, .85); WY = 2100       # the class rooms run to the right as far as WY
def bank(F, m, dk, lt, h, seed, n=4, lights=3, broken=()):
    """A row of steel windows with a lit or dark hall behind, some panes gone."""
    window(F, m, h, None, (n, lights), STEEL, casing=0, mat='Rust', hung=False, seed=seed, broken=broken, sill=False); behind(F, dk, lt, h, 'ColdPane', curtain=None); F.on(m); m.box((h[0] - 8, 0, h[2] - 10), (h[1] + 8, 8, h[2]), 'Cast', STONE, 1, along=0); m.box((h[0] - 8, 0, h[3]), (h[1] + 8, 4, h[3] + 16), 'Cast', STONE, 1, along=0)
def build():
    m = Model('SchoolGym_Shell'); s = Model('SchoolGym_Snow'); dk, lt = Model('SchoolGym_Dark'), Model('SchoolGym_Lit'); W = W1 - W0; u = lambda y: y - W0; r = random.Random(3)
    hi = lambda a, n, w, g: [(a + i * (w + g), a + i * (w + g) + w, 470, 640) for i in range(n)]; front = Face((-T, W0), 90, W, H, holes=[(u(-90), u(90), 0, 215)] + hi(120, 2, 230, 60) + hi(W - 640, 2, 230, 60)); side = hi(150, 5, 230, 105)
    left = Face((L - T, W0), 180, L, H, holes=side); right = Face((-T, W1), 0, L, H, holes=side); back = Face((L - T, W1), 270, W, H)
    for F in (front, left, right, back): flatwall(F, m, 'Bricks', BR); F.on(m); m.box((-2, -1, -30), (F.W + 2, 5, 46), 'Cast', STONE, 1, along=0); m.box((-2, -1, 690), (F.W + 2, 6, 706), 'Cast', STONE, 1, along=0)
    for F, hs in ((front, front.holes[1:]), (left, side), (right, side)):
        for i, h in enumerate(hs): bank(F, m, dk, lt, h, i + int(F.yaw), broken=((1, 2), (2, 0)) if i == 3 else ((3, 1),) if i == 1 else ()); F.on(s); ridge(s, h[0] - 8, h[1] + 8, 0, 8, 470, 6, i)
        F.on(m)
        for i in range(int(F.W / 335) + 1): c = min(F.W - 26, i * 335 + (0 if F is front else 90)); m.box((c, 0, 0), (c + 26, 10, 690), 'Bricks', tuple(.94 * q for q in BR), .4) if not (F is front and abs(c + 13 - W / 2) < 260) and not any(q[0] - 14 < c + 26 and c < q[1] + 14 for q in F.holes) else None
    flatroof(m, -T + .5, L - T - .5, W0 + .5, W1 - .5, H, 50, mat='Bricks', tint=BR, cap=STONE, capmat='Cast')
    # the doors, a panel of stone round them for the school's name, the roof over the steps
    front.on(m); [m.box((u(a), 0, 0), (u(b), 9, 300), 'Cast', STONE, 1.5) for a, b in ((-150, -94), (94, 150))]; m.box((u(-150), 0, 218), (u(150), 9, 300), 'Cast', STONE, 1.5); m.box((u(-250), 0, 368), (u(250), 7, 446), 'Cast', STONE, 1.5, along=0); frame(m, u(-250), u(250), 368, 446, 6, 10, 6, 'Cast', STONE)
    doorframe(front, m, front.holes[0], STEEL, casing=0, mat='Rust'); behind(front, dk, lt, front.holes[0], 'ColdPane', curtain=None)
    for k, i in ((0, 'front_door'), (1, 'front_door_2')):
        n = 'SchoolGym_Door' + 'LR'[k]; q = door(n, 92, 215, (.26, .05, .04), light=128, mat='Rust', metal=True, panels=1); q.box((8, 2, 96), (82, 6, 101), 'Steel', bevel=1)
        if k: q.bm.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        place(n, (-T + 4.5, -87.2 if k == 0 else 87.2, 0), 90, i)
    m.at(); m.box((-T - 260, -210, 306), (-T, 210, 324), 'Cast', STONE, 2); [m.tube([(-T - 230, y, -30), (-T - 230, y, 306)], 11, 'Rust', STEEL, 16) for y in (-180, 180)]
    for i in range(3): m.box((-T - 270 - 34 * i, -230 - 6 * i, -52), (-T, 230 + 6 * i, -2 - 14 * i), 'Cast', (.9, .9, .87), 2)
    for y in (-200, 0, 200): m.tube([(-T - 250, y, -4), (-T - 250, y, 88), (-T - 346, y, 46), (-T - 346, y, -44)], 2.2, 'Rust', STEEL, 8)
    lampshade(m, (-T - 4, 0, 290), 180, (.05, .06, .06), arm=30)
    # class rooms: one storey, a long band of windows with paper snowflakes and blinds
    c = Model('SchoolGym_Wing'); cs = Model('SchoolGym_WingSnow'); ch = 350; wl = WY - W1; holes = [(60 + i * 312, 60 + i * 312 + 250, 95, 260) for i in range(4)]; F = Face((280, W1), 90, wl, ch + 40, holes=holes); flatwall(F, c, 'Bricks', BR); G2 = Face((280, WY), 0, 900, ch + 40, holes=[(300, 420, 0, 212)]); flatwall(G2, c, 'Bricks', BR); flatwall(Face((1180, WY), 270, wl, ch + 40), c, 'Bricks', BR); flatroof(c, 280.5, 1179.5, W1 + 4, WY - .5, ch, 40, mat='Bricks', tint=BR, cap=STONE, capmat='Cast')
    for i, h in enumerate(holes):
        window(F, c, h, cs, (4, 3), STEEL, casing=0, mat='Rust', hung=False, seed=i, broken=((2, 1),) if i == 2 else ()); behind(F, dk, lt, h, 'WarmPane' if i == 2 else 'ColdPane', curtain=None, blind=h[2] + (70, 110, 90, 30)[i]); F.on(c)
        for k in range(5):      # stars the children cut from paper, stuck to the glass
            x, z, q = h[0] + r.uniform(20, 230), h[2] + r.uniform(16, 60), r.uniform(6, 11); P = [(x + (q if j % 2 else q * .45) * math.cos(j * math.pi / 6 + k), -6.4, z + (q if j % 2 else q * .45) * math.sin(j * math.pi / 6 + k)) for j in range(12)]; c.add(P, [list(range(12))], 'Plain', (.62, .62, .60))
    doorframe(G2, c, G2.holes[0], STEEL, casing=0, mat='Rust'); G2.on(c); c.box((303, -8, 2), (417, -4, 209), 'Rust', (.20, .22, .22), .5)
    # flag pole, a bicycle rack, a letter board on two posts (faces by the signs thread)
    f = Model('School_Flagpole'); f.lathe([[16, -30], [16, 14], [6, 18]], 'Cast', STONE, 20); f.tube([(0, 0, 10), (0, 0, 500), (0, 0, 860)], [6, 5, 3], 'Steel', (.8, .8, .8), 12); f.ball((0, 0, 866), 7, 'Steel', (.8, .65, .3)); f.tube([(5, 1, 100), (7, 3, 480), (4, 1, 850)], .5, 'Wool', (.6, .6, .55), 5); f.box((3, -2, 98), (8, 2, 112), 'Steel', bevel=.6); drifts(f, (-14, -14, 14, 14), 24, 80, 2); place('School_Flagpole', (-620, -520, -44))
    b = Model('School_Board'); [b.box((-14, y - 14, -40), (14, y + 14, 210), 'Bricks', BR, .4) for y in (-150, 150)]; b.box((-10, -136, 74), (10, 136, 200), 'Rust', (.09, .10, .10), 1.5); frame(b.at((-10, -136, 0), (0, 0, 90)), 0, 272, 74, 200, -2, 3, 6, 'Rust', STEEL); b.at(); b.box((-18, -168, 210), (18, 168, 218), 'Cast', STONE, 1.5); ridge(b.at((0, 0, 218), (0, 0, 90)), -166, 166, -17, 17, 0, 15, 2); b.at(); drifts(b, (-14, -164, 14, 164), 40, 110, 5); place('School_Board', (-700, 560, -44), 10)
    s.at((-T + 6, 0, H + 55), (0, 0, 90)); ridge(s, W0 - 2, W1 + 2, -13, 14, 0, 18, 11); s.at((0, W0 + 8, H + 55)); ridge(s, -T, L - T, -13, 13, 0, 16, 1); s.at((0, W1 - 8, H + 55)); ridge(s, -T, L - T, -13, 13, 0, 16, 2); s.at(); A = [(-T - 262, -212, 324), (-T - 262, 212, 324), (-T, 212, 326), (-T, -212, 326)]; blanket(s, A, 32, 6, hang=6); icicles(s, (-T - 261, -208, 307), (-T - 261, 208, 307), 6, longest=60); front.on(s); ridge(s, u(-250), u(250), 0, 7, 446, 8, 4); s.at((-T, 0, -2), (0, 0, 90)); ridge(s, -225, 225, 150, 268, 0, 8, 3); [ridge(s, -230, 230, 268 + 34 * i, 302 + 34 * i, -16 - 14 * i, 8, 5 + i) for i in range(2)]
    cs.at((286, 0, ch + 45), (0, 0, 90)); ridge(cs, W1 + 4, WY + 2, -13, 14, 0, 17, 4); cs.at((0, WY - 8, ch + 45)); ridge(cs, 280, 1180, -13, 13, 0, 17, 4); icicles(cs, (278, W1 + 10, ch + 40), (278, WY, ch + 40), 6, longest=30); drifts(cs, (280, W1 + 10, 1180, WY), 74, 230, 8, lee=(0, 1), z=-44)
    drifts(s, OUT, 80, 270, 57, clear=[(-T - 330, y, 220) for y in (-120, 120)], lee=(0, -1), z=-44); s.at(); [place(q) for q in ('SchoolGym_Shell', 'SchoolGym_Snow', 'SchoolGym_Dark', 'SchoolGym_Lit', 'SchoolGym_Wing', 'SchoolGym_WingSnow')]
GROUND = -44
LAMPS = [{'at': (-T - 36, 0, 270), 'w': 34, 'size': 4}, {'at': (-T - 90, 0, 120), 'w': 8, 'color': (.66, .82, 1), 'size': 80, 'lit': True}, {'at': (180, 1600, 170), 'w': 14, 'size': 80, 'lit': True}]
SHOTS = {'front': ((-2000, -620, 140), (0, 250, 330), 62, 1.5), 'near': ((-900, -260, 120), (0, 30, 200), 64, 1.4), 'road': ((-2300, 1500, 150), (0, 500, 300), 58, 1.6), 'side': ((-500, 1900, 130), (330, 1250, 190), 62, 1.6)}
TREES = [(2100, -900), (2150, 0), (2100, 900), (1600, 1700), (700, -1500), (1300, -1500), (1200, 2500)]
def CLEARING(x, y): return x < 1300 and -700 < y < 2400
run(globals())
