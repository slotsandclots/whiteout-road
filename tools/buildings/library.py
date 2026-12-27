"""Small town library, room `library`: brick, a stone doorway with two columns, wide steps, tall windows.
python library.py look front,near,side,road [full] [lit]"""
from bkit import *
from pharmacy_front import corbels
NAME = 'library'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'GlobeWarm': ((1.0, .72, .42), 6.0), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -420 - T, 420 + T, 1100 + 2 * T, 440; OUT = (-T, W0, L - T, W1); STONE, TRIM = (1.0, .97, .88), (.62, .60, .53); FL = 62      # the floor stands higher than the street
def column(m, x, y, z0, z1, r, tint):
    m.at((x, y, 0)); m.box((-r - 7, -r - 7, z0), (r + 7, r + 7, z0 + 12), 'Cast', tint, 1.5); m.lathe([[r + 5, z0 + 12], [r + 6, z0 + 17], [r + 1, z0 + 24], [r, z0 + 26], [r * .99, z0 + 26 + (z1 - z0) * .3], [r * .86, z1 - 26], [r * .86, z1 - 24], [r + 1, z1 - 20], [r + 3, z1 - 12]], 'Cast', tint, 24); m.box((-r - 6, -r - 6, z1 - 12), (r + 6, r + 6, z1), 'Cast', tint, 1.2); m.at()
def build():
    m = Model('Library_Shell'); s = Model('Library_Snow'); dk, lt = Model('Library_Dark'), Model('Library_Lit'); W = W1 - W0; u = lambda y: y - W0; BR = (.98, .92, .86)
    front = Face((-T, W0), 90, W, H, holes=[(u(-70), u(70), 0, 230), (u(-350), u(-150), 90, 300), (u(150), u(350), 90, 300)], z0=-FL - 10); side = [(130 + i * 260, 230 + i * 260, 100, 300) for i in range(4)]
    left = Face((L - T, W0), 180, L, H, holes=side, z0=-FL - 10); right = Face((-T, W1), 0, L, H, holes=side, z0=-FL - 10); back = Face((L - T, W1), 270, W, H, z0=-FL - 10)
    for F in (front, left, right, back): flatwall(F, m, 'Bricks', BR); F.on(m); m.box((-3, -2, -FL - 12), (F.W + 3, 7, -4), 'Cast', STONE, 1.5, along=0); m.box((-3, -2, 330), (F.W + 3, 6, 342), 'Cast', STONE, 1, along=0)
    flatroof(m, -T + .5, L - T - .5, W0 + .5, W1 - .5, H - 40, 90, mat='Bricks', tint=BR, cap=STONE, capmat='Cast'); m.at(); corbels(m, W0, W1, H + 2, BR)
    for F, hs in ((front, front.holes[1:]), (left, side), (right, side)):
        for i, h in enumerate(hs):
            window(F, m, h, s, (4, 6) if F is front else (2, 6), TRIM, (.10, .13, .11), casing=0, seed=i + int(F.yaw), broken=((2, 1),) if (F is front and i == 1) else ()); F.on(m); m.box((h[0] - 14, 0, h[3]), (h[1] + 14, 5, h[3] + 24), 'Cast', STONE, 1, along=0); m.box(((h[0] + h[1]) / 2 - 9, 0, h[3] - 2), ((h[0] + h[1]) / 2 + 9, 8, h[3] + 28), 'Cast', STONE, 1); behind(F, dk, lt, h, curtain=None)
            F.on(lt); r = random.Random(i + 7); x = h[0] + 4      # book cases close to the glass
            if F is not front:
                while x < h[1] - 6: w, q = r.uniform(2.5, 6), r.uniform(17, 27); lt.box((x, -T - 9, h[2] + 2), (x + w - .4, -T - 5, h[2] + 2 + q), 'Plain', (.02, .017, .015), .3, 1); lt.box((x, -T - 9, h[2] + 36), (x + w - .4, -T - 5, h[2] + 36 + q * .9), 'Plain', (.02, .017, .015), .3, 1); x += w
                lt.box((h[0], -T - 9, h[2] + 31), (h[1], -T - 4, h[2] + 35), 'Plain', (.02, .017, .015), .3)
    front.on(lt)
    for h in front.holes[1:]:      # a case of books across the window, a lamp and a plant on it
        r = random.Random(int(h[0])); x = h[0]; lt.box((x, -T - 9, 168), (h[1], -T - 4, 173), 'Plain', (.02, .017, .015), .3)
        while x < h[1] - 5: w, q = r.uniform(3, 7), r.uniform(20, 32); lt.box((x, -T - 9, 173), (x + w - .5, -T - 5, 173 + q), 'Plain', (.02, .017, .015), .3, 1); x += w * (1 if r.random() > .06 else 4)
        lt.box((h[0], -T - 9, 85), (h[1], -T - 8, 168), 'Plain', (.03, .022, .017), .2); c = h[0] + 60; [lt.tube(curve([(c, -T - 7, 215), (c + 14 * math.cos(a), -T - 7, 236 + 6 * math.sin(a)), (c + 27 * math.cos(a), -T - 7, 226 + 24 * math.sin(a))], 4), [2.4, 2.2, 2, 3, 3.6, 3, 2, 1, .2], 'Plain', (.012, .02, .012), 6) for a in np.linspace(.2, 2.9, 8)]; lt.box((c - 9, -T - 9, 204), (c + 9, -T - 5, 218), 'Plain', (.02, .017, .015), 1)
    doorframe(front, m, front.holes[0], TRIM, casing=0); behind(front, dk, lt, front.holes[0], curtain=None)
    for k, i in ((0, 'front_door'), (1, 'front_door_2')):
        n = 'Library_Door' + 'LR'[k]; q = door(n, 72.6, 230, (.16, .075, .035), light=112, mat='Wood', panels=1)
        if k: q.bm.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        place(n, (-T + 4.5, -67.2 if k == 0 else 67.2, 0), 90, i)
    # porch: columns, a gable of stone with an empty tablet, steps, iron rails, globes
    x0 = -T - 128; m.at(); m.box((x0 - 8, -152, -FL - 10), (-T, 152, 0), 'Cast', STONE, 2)
    for y in (-122, 122): column(m, x0 + 22, y, 0, 262, 16, STONE); m.box((-T - 10, y - 17, 0), (-T, y + 17, 262), 'Cast', STONE, 1)
    m.box((x0 - 4, -150, 262), (-T, 150, 304), 'Cast', STONE, 1.5); m.box((x0 - 14, -160, 304), (-T, 160, 314), 'Cast', STONE, 1.5); m.box((x0 - 5.5, -112, 270), (x0 - 3, 112, 296), 'Cast', tuple(.8 * c for c in STONE), .6)
    m.add([(x0 - 2, -152, 314), (x0 - 2, 152, 314), (x0 - 2, 0, 382)], [[0, 1, 2]], 'Cast', tuple(.9 * c for c in STONE), shift=(0, 0)); P = []
    for k in (-1, 1): a, b = (x0 - 16, k * 170, 312), (x0 - 16, 0, 388); V = [a, b, (-T, 0, 388), (-T, k * 170, 312)]; V2 = [(p[0], p[1], p[2] + 9) for p in V]; m.add(V + V2, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4]], 'Cast', STONE); blanket(s, [V2[0], V2[3], V2[2], V2[1]], 15, 4 + k, hang=6, cell=9)
    for i in range(4): m.box((x0 - 30 * (i + 1), -168 - 4 * i, -FL - 14), (x0, 168 + 4 * i, -15 * (i + 1)), 'Cast', STONE, 1.6); s.at((x0, 0, -15 * (i + 1)), (0, 0, 90)); ridge(s, -164 - 4 * i, 164 + 4 * i, 30 * i + 2, 30 * (i + 1), 0, 5, i + 40)
    for y in (-198, 198): m.at(); m.box((x0 - 118, y - 24, -FL - 14), (x0 + 6, y + 24, 6), 'Cast', STONE, 2); m.at((x0 - 88, y, 6)); m.lathe([[12, 0], [13, 5], [6, 11], [4.4, 16], [3.6, 120], [7, 126], [8, 131]], 'Rust', (.05, .075, .06), 16); q = lt if y > 0 else m; q.at((x0 - 88, y, 6)); q.ball((0, 0, 150), 19, 'GlobeWarm' if y > 0 else 'Plain', (.55, .55, .5), 20, 12); s.at((x0 - 88, y, 6)); s.lathe([[17, 158], [15, 168], [8, 173], [.1, 175]], 'Drift', seg=16); s.at((x0 - 40, y, 6)); ridge(s, -28, 40, -22, 22, 0, 13, int(y))
    m.at()
    for y in (-60, 60): m.tube([(x0 + 2, y, 90), (x0 - 118, y, 30), (x0 - 128, y, 28)], 2, 'Rust', (.05, .06, .055), 8); [m.tube([(x, y, z - 95), (x, y, z)], 1.6, 'Rust', (.05, .06, .055), 6) for x, z in ((x0, 89), (x0 - 60, 60), (x0 - 118, 30))]
    # book return box, bench, bicycle stand, drainpipes
    m.at((x0 - 30, 300, -FL), (0, 0, 8)); m.box((-36, -32, 0), (36, 32, 128), 'Rust', (.06, .13, .22), 5); m.box((-39, -24, 92), (-35, 24, 108), 'Steel', bevel=1); m.box((-37.5, -25, 30), (-35.5, 25, 78), 'Rust', (.40, .40, .37), .6); s.at((x0 - 30, 300, -FL + 128), (0, 0, 98)); ridge(s, -31, 31, -34, 34, 0, 17, 3)
    m.at((x0 - 10, -320, -FL)); [m.box((-20 + 11 * i, -80, 40), (-11 + 11 * i, 80, 44), 'Pine', (.42, .36, .28), .7, along=1) for i in range(4)]; [m.box((24, -80, 52 + 13 * i), (27, 80, 62 + 13 * i), 'Pine', (.42, .36, .28), .7, along=1) for i in range(3)]; [m.box((-18, y - 3, -5), (27, y + 3, 40), 'Rust', IRON, 1) for y in (-66, 66)]; s.at((x0 - 10, -320, -FL + 44), (0, 0, 90)); ridge(s, -78, 78, -22, 22, 0, 16, 5)
    for F, q in ((left, 20), (right, 20), (left, 1090), (right, 1090)): F.on(m); m.tube([(q, 8, -FL), (q, 8, H + 10)], 5, 'Rust', (.10, .13, .11), 10)
    chimney(m, 900, -250, H - 45, H + 170, 60, 60, snow=s); s.at((-T + 6, 0, H + 55), (0, 0, 90)); ridge(s, W0 - 2, W1 + 2, -13, 14, 0, 17, 11)
    for y, k in ((W0 + 8, 1), (W1 - 8, 2)): s.at((0, y, H + 55)); ridge(s, -T, L - T, -13, 13, 0, 15, k)
    s.at((-T, 0, 342), (0, 0, 90)); ridge(s, W0, -170, 0, 6, 0, 5, 14); ridge(s, 170, W1, 0, 6, 0, 5, 15); icicles(s, (x0 - 15, -158, 304), (x0 - 15, 158, 304), 3, longest=36); icicles(s, (-T - 14, W0, H + 16), (-T - 14, W1, H + 16), 6, longest=26, gap=.1)
    drifts(s, OUT, 70, 230, 14, clear=[(x0 - 60, 0, 240), (x0 - 60, 200, 120)], lee=(0, 1), z=-FL); s.at(); [place(q) for q in ('Library_Shell', 'Library_Snow', 'Library_Dark', 'Library_Lit')]
GROUND = -62
LAMPS = [{'at': (-T - 216, 198, 156), 'w': 34, 'size': 20, 'lit': True}, {'at': (-T - 60, 0, 240), 'w': 16, 'size': 8}] + [{'at': (-T - 60, y, 200), 'w': 6, 'size': 80, 'lit': True} for y in (-250, 250)]
SHOTS = {'front': ((-1250, -330, 100), (0, 20, 200), 56, 1.4), 'near': ((-560, 220, 90), (-60, -20, 150), 64, 1.2), 'road': ((-1500, 1150, 110), (100, 0, 200), 48, 1.5), 'side': ((-500, -900, 110), (420, -330, 210), 60, 1.5)}
TREES = [(1300, -500), (1350, 100), (1300, 600), (300, -1000), (800, -1000), (500, 1100)]
run(globals())
