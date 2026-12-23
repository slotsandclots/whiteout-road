"""A shop on Main Street, made from a list of sizes. laundromat.py, pawn.py, bank.py, market.py, vet.py and sheriff.py use it and add what is theirs."""
from bkit import *
from pharmacy_front import corbels, awning
SHINE = {'ColdPane': ((.62, .80, 1.0), .5), 'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
def shop(name, half, L, H, door_, windows, wall='Bricks', tint=(1, 1, 1), trim=(.10, .17, .14), up=0, glow='WarmPane', board=None, teeth=True, awn=None, seed=1, sill='panels', upper=(), glass_door=True, metal=False, pave=True, double=False, step=14):
    """half: half the room's width; L: its depth; H: the wall's height over the floor, all outside sizes follow. door_ (y0, y1, top), windows [(y0, y1, z0, z1)], upper: windows of the floor above.
    Returns the models and faces, so that the caller can add to them, and the corners of the building."""
    m, s, dk, lt = (Model(name + k) for k in ('_Shell', '_Snow', '_Dark', '_Lit')); W0, W1, X = -half - T, half + T, L + T; W = W1 - W0; u = lambda y: y - W0; r = random.Random(seed)
    front = Face((-T, W0), 90, W, H, holes=[(u(door_[0]), u(door_[1]), 0, door_[2])] + [(u(a), u(b), c, d) for a, b, c, d in (*windows, *upper)], z0=-30); left = Face((X, W0), 180, L + 2 * T, H, holes=[(L * .3, L * .3 + 90, 150, 230)], z0=-30); right = Face((-T, W1), 0, L + 2 * T, H, holes=[(L * .6, L * .6 + 90, 150, 230)], z0=-30); back = Face((X, W1), 270, W, H, holes=[(W * .6, W * .6 + 96, 0, 208)], z0=-30)
    for F in (front, left, right, back): (flatwall if wall in ('Bricks', 'Cast', 'Corrugate') else clapboards)(F, m, wall, tint) if wall != 'Clap' else clapboards(F, m, tint, seed)
    flatroof(m, -T + .5, X - .5, W0 + .5, W1 - .5, H - 36, 36 + 24, mat='Bricks' if wall == 'Clap' else wall, tint=tint if wall != 'Clap' else (.8, .8, .8), cap=(.7, .69, .64), capmat='Cast'); m.at(); top = H + 24
    if teeth: corbels(m, W0, W1, H - 2, tint) if wall == 'Bricks' else m.box((-T - 12, W0 - 6, H - 6), (0, W1 + 6, H + 14), 'Clap', trim, 2, 1, along=1)
    for y0, y1 in ((W0, W0 + 34), (W1 - 34, W1)): m.box((-T - 6, y0, -30), (-T, y1, H - 14), wall if wall != 'Clap' else 'Clap', tuple(.9 * c for c in tint) if wall != 'Clap' else trim, .5)
    d = front.holes[0]; doorframe(front, m, d, trim, casing=8, mat='Rust' if metal else 'Clap'); behind(front, dk, lt, d, glow, curtain=None); w = d[1] - d[0]; n = name + '_Door'
    if double:
        for k in (0, 1): door(n + 'LR'[k], w / 2 + (2 if k == 0 else 2), d[3], trim, light=60 if glass_door else None, mat='Rust' if metal else 'Clap', metal=metal, panels=1)
        shut(front, n + 'L', (d[0], d[0] + w / 2, 0, d[3]), id='front_door'); shut(front, n + 'R', (d[0] + w / 2, d[1], 0, d[3]), id='front_door_2')
    else: door(n, w, d[3], trim, light=66 if glass_door else None, mat='Rust' if metal else 'Clap', metal=metal, panels=1 if glass_door else 2); shut(front, n, d, id='front_door')
    for i, h in enumerate(front.holes[1:1 + len(windows)]):
        front.on(m)
        if sill == 'panels' and h[2] > 30:
            m.box((h[0] - 10, 0, -8), (h[1] + 10, 4, h[2] - 3), 'Clap', trim, .5, 1, along=0); q = max(2, int((h[1] - h[0]) / 75)); w_ = (h[1] - h[0]) / q; [m.box((h[0] + j * w_ + 6, 3, 8), (h[0] + (j + 1) * w_ - 6, 6, h[2] - 11), 'Clap', tuple(1.3 * c for c in trim), 1.2, 1, along=0) for j in range(q)]
        elif sill == 'stone': m.box((h[0] - 8, 0, h[2] - 14), (h[1] + 8, 9, h[2] - 2), 'Cast', (.85, .83, .76), 1.2)
        shopwindow(front, m, h, max(0, int((h[1] - h[0]) / 170)), metal=trim, transom=h[3] - 36 if h[3] - h[2] > 140 else None); behind(front, dk, lt, h, glow, curtain=None)
        s.at((-T, 0, h[2]), (0, 0, 90)); ridge(s, h[0] + W0, h[1] + W0, 0, 6, 0, 5, i + seed)
    for i, h in enumerate(front.holes[1 + len(windows):]): window(front, m, h, s, (2, 2), trim, seed=i + seed, casing=0, broken=((0, 1),) if (i + seed) % 4 == 0 else ()); front.on(m); m.box((h[0] - 8, 0, h[3]), (h[1] + 8, 5, h[3] + 16), 'Cast', (.85, .83, .76), 1); m.box((h[0] - 8, 0, h[2] - 10), (h[1] + 8, 8, h[2]), 'Cast', (.85, .83, .76), 1); behind(front, dk, lt if (i + seed) % 3 == 0 else dk if False else None, h, curtain=(.32, .26, .2)); (i + seed) % 3 == 0 or (lt.at() and None) or (front.on(lt), lt.add([(h[0] - 5, -T - 8, h[2] - 5), (h[1] + 5, -T - 8, h[2] - 5), (h[1] + 5, -T - 8, h[3] + 5), (h[0] - 5, -T - 8, h[3] + 5)], [[0, 1, 2, 3]], 'Plain', (.005, .005, .006)))
    for F in (left, right):
        window(F, m, F.holes[0], s, (2, 1), (.3, .3, .3), casing=0, hung=False, seed=seed); behind(F, dk, lt, F.holes[0], glow, curtain=None); F.on(m); h = F.holes[0]; [m.box((h[0] + 6 + 13 * i, 3, h[2] - 4), (h[0] + 8 + 13 * i, 5, h[3] + 4), 'Rust', IRON, .3, 1) for i in range(7)]
    d = back.holes[0]; doorframe(back, m, d, (.28, .28, .29), casing=5, mat='Rust'); m.box((d[0] + 3, -8, 2), (d[1] - 3, -4, d[3] - 3), 'Rust', (.26, .27, .27), .5); meter(left, m, L * .7, 150)
    left.on(m); m.tube([(L - 20, 7, -20), (L - 20, 7, H)], 5, 'Rust', (.40, .41, .40), 10); m.at(); [m.box((L * a, y, H - 36), (L * a + 120, y + 100, H + 60), 'Rust', ZINC, 1.5) for a, y in ((.4, -half * .4), (.7, half * .3))]
    if board:
        y0, y1, z0, z1 = board; m.box((-T - 6, y0, z0), (-T, y1, z1), 'Clap', (.55, .53, .46), 1, 1, along=1); frame(m.at((-T, y0, 0), (0, 0, 90)), 0, y1 - y0, z0, z1, 0, 10, 5, 'Clap', trim); s.at((-T, 0, z1), (0, 0, 90)); ridge(s, y0, y1, 0, 10, 0, 6, seed + 3)
        [lampshade(m, (-T - 3, y0 + (y1 - y0) * k, z1 + 8), 180, (.05, .07, .06), arm=40) for k in ((.2, .8) if y1 - y0 > 260 else (.5,))]
    if awn: awning(m, s, *awn[:2], awn[2], 92, 42, awn[3], seed, torn=awn[4]); icicles(s, (-T - 94, awn[0] + 3, awn[2] - 57), (-T - 94, awn[1] - 3, awn[2] - 57), seed, longest=26, gap=.5)
    m.at(); y = (door_[0] + door_[1]) / 2; m.box((-T - 54, door_[0] - 20, -30), (-T, door_[1] + 20, -2), 'Cast', (.85, .83, .76), 1.5); pave and m.box((-T - 330, W0 - 40, -44), (-T, W1 + 40, -14), 'Cast', (.8, .8, .8), 3)
    s.at((-T + 6, 0, top + 5), (0, 0, 90)); ridge(s, W0 - 2, W1 + 2, -13, 14, 0, 17, seed); [ridge(s.at((0, k, top + 5)), -T, X, -13, 13, 0, 15, seed + 1) for k in (W0 + 9, W1 - 9)]; s.at((X - 9, 0, top + 5), (0, 0, 90)); ridge(s, W0, W1, -13, 13, 0, 15, seed + 2); s.at(); s.sheet(lambda a, b: (-T + 20 + (X - T - 6) * a, W0 + 20 + (W - 40) * b, H - 12 + 9 * n3(a * 9, b * 6, seed)), 20, 14, 'Drift', size=(L, W))
    icicles(s, (-T - 12, W0 + 2, H - 4), (-T - 12, W1 - 2, H - 4), seed + 4, longest=26, gap=.4); drifts(s, (-T, W0, X, W1), 46, 190, seed + 5, clear=[(-T - 70, y, 150)], lee=(0, 1 if seed % 2 else -1), floor=-20, z=-14); s.at(); m.at()
    [place(name + k) for k in ('_Shell', '_Snow', '_Dark', '_Lit')]
    return m, s, dk, lt, front, u
GROUND = -14
TREES = [(1500, -700), (1600, 0), (1500, 700), (1300, -1200), (1300, 1200)]
def views(half, H): return {'front': ((-1000 - half * .3, -half * .8, 160), (0, 0, H * .52), 58, 1.4), 'near': ((-380, -half * .7, 155), (0, half * .2, 160), 66, 1.2), 'road': ((-1500, 1100, 170), (0, 0, H * .5), 46, 1.4), 'side': ((-700, -half - 700, 160), (300, -half * .5, H * .5), 56, 1.4)}
