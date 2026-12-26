"""A downtown street in Carrow, empty since the first week: five blocks, each a model of its own with zero in the middle of its front at the pavement, so that they can stand in any order on both sides of a street. Every window is dark. Name boards are empty.
Block_A brick, 4 floors, 1400 wide | Block_B pale stone, 3 floors, 1200 | Block_C hotel, 6 floors, 1900 | Block_D offices of the 1930s, 5 floors, 1500 | Block_E yellow brick, burnt out, 4 floors, 1300. All 1400 deep.
python downtown.py look street,a,c,e,backs [full]"""
from city import *
from pharmacy_front import awning
NAME = 'downtown'
GLOWS = {}
L = 1400; X = L - T; WIDTH = {'A': 1400, 'B': 1200, 'C': 1900, 'D': 1500, 'E': 1300}; ORDER = 'ABCDE'; SIGHT = 110
def at(k): return sum(WIDTH[q] for q in ORDER[:ORDER.index(k)]) + WIDTH[k] / 2 - sum(WIDTH.values()) / 2
def block(k, floors, wall, tint, stone, trim, shops, bays, ww, wh, side=2, H0=430, HF=340, seed=1, up=60, broken=.09, boarded=.07, style='brick', door=None, fire=()):
    """shops: [(from, to, kind)] in the front's u; door: (u, width) of the way to the upper floors."""
    W = WIDTH[k]; a = -W / 2; H = H0 + HF * (floors - 1); m, s = Model('Block_%s_Shell' % k), Model('Block_%s_Snow' % k); r = random.Random(seed); zs = [H0 + HF * i + 95 for i in range(floors - 1)]; lv = [H0 + HF * i for i in range(floors - 1)]; us = [W * b for b in bays]; sh = [(p, q, 0, 330) for p, q, _ in shops]; dr = [(door[0] - door[1] / 2, door[0] + door[1] / 2, 0, 270)] if door else []
    F = Face((-T, a), 90, W, H, z0=-30, holes=[*sh, *dr, *grid(us, zs, ww, wh)]); A = Face((X, a), 180, L, H, z0=-30, holes=grid(spread(150, L - 150, side), zs[1:], 95, 160) if side else []); B = Face((-T, -a), 0, L, H, z0=-30, holes=grid(spread(150, L - 150, side), zs[1:], 95, 160) if side else []); n = int(W / 330); C = Face((X, -a), 270, W, H, z0=-30, holes=[(W * .5 - 60, W * .5 + 60, 0, 230), *grid(spread(60, W - 60, n), zs, 100, 165)]); back = tuple(.85 * c for c in tint) if wall == 'Bricks' else (.95, .74, .64)
    T_ = [aged(f, m, storeys(f, m, wall if f is F else 'Bricks', tint if f is F else back, lv, seed * 9 + i, up=up), i + seed * 5, wall if f is F else 'Bricks', H - 30 if f is F else H + up - 1) for i, f in enumerate((F, A, B, C))][0]
    for f in (F, A, B, C):
        for h in f.holes:
            if f is F and h[2] > 100 and (min(range(len(us)), key=lambda i: abs(us[i] - (h[0] + h[1]) / 2)), zs.index(h[2])) in fire: burnt(f, m, s, h, r, stone); soot(f, m, h, r, min(r.uniform(110, 136), H + up - 8 - h[3] - 18), T_)
            elif h[2] > 100: pane(f, m, s, h, r, trim, stone, broken=broken, boarded=boarded, rail=style != 'deco')
    F.on(m); m.box((0, 0, -30), (W, 5, 22), 'Cast', tuple(.7 * c for c in stone), 0)
    for h, (_, _, kind) in zip(sh, shops): shopfront(F, m, s, h, kind, trim, r)
    e = sorted([0, W] + [q for h in sh + dr for q in h[:2]]); F.on(m)
    for p, q in zip(e[::2], e[1::2]): q - p > 8 and (m.box((p + 1, 0, -30), (q - 1, 10, 400), 'Cast' if style != 'brick' else 'Bricks', stone if style != 'brick' else tuple(.88 * c for c in tint), 1, 1), m.box((p - 2, 0, 22), (q + 2, 14, 40), 'Cast', stone, 1, 1), m.box((p - 2, 0, 372), (q + 2, 15, 402), 'Cast', stone, 1, 1))
    m.box((0, 0, 402), (W, 14, 420), 'Cast', stone, 1.2, 1)
    for h in dr:      # the way to the upper floors: a dead double door under a stone hood
        u0, u1, _, z1 = h; m.add([(u0, -T, 0), (u1, -T, 0), (u1, -T, z1), (u0, -T, z1)], [[0, 1, 2, 3]], 'Plain', BLACK); frame(m, u0, u1, 0, z1, -12, -2, 7, 'Clap', trim, bottom=False, bevel=0); mid = (u0 + u1) / 2
        for p, q in ((u0 + 7, mid - .6), (mid + .6, u1 - 7)): frame(m, p, q, 2, z1 - 8, -9, -4, 11, 'Clap', trim, bevel=0); m.box((p + 11, -8, 13), (q - 11, -5, 92), 'Clap', trim, 0); m.add([(p + 11, -6, 92), (q - 11, -6, 92), (q - 11, -6, z1 - 19), (p + 11, -6, z1 - 19)], [[0, 1, 2, 3]], 'Glass'); m.card([(p + 11, -5.6, 92), (q - 11, -5.6, 92), (q - 11, -5.6, z1 - 19), (p + 11, -5.6, z1 - 19)], 'Frost')
        m.box((u0 - 24, 0, z1), (u1 + 24, 34, z1 + 26), 'Cast', stone, 1.5, 1); m.tube([(mid - 14, -2, 100), (mid, 4, 96), (mid + 14, -2, 100)], 1.6, 'Rust', IRON, 6)
    d = C.holes[0]; C.on(m); m.box((d[0], -9, 0), (d[1], -4, 228), 'Rust', (.2, .22, .22), .5, 1); m.tube([(W * .5 + 130, 8, 0), (W * .5 + 130, 8, H)], 6, 'Rust', (.26, .24, .22), 7); m.at(); s.at()
    roof(m, s, -T, X, a, -a, H, up, wall if wall == 'Bricks' else 'Bricks', back, stone, seed); m.at(); s.at(); drifts(s, (-T, a, X, -a), 44, 130, seed + 5, floor=-6, step=30); s.at()
    return m, s, F, A, B, C, H, W, r, us, zs, lv
def aged(F, m, tints, seed, mat, top): age(F, m, tints, random.Random(seed), mat, top=top); return tints
def soot(F, m, h, r, up, tints):
    """Smoke marks over a burnt window: a fine net just in front of the bricks with their own picture, its corner colours going from black to the wall's."""
    F.on(m); u0, u1, z0, z1 = h; nu, nv = 10, 10; z = z1 + 18; lean = r.uniform(-14, 14); wall = lambda q: [t for a, b, t in tints if a <= q + .1][-1]
    base, top, wide = z, z + up, 46
    V = [(u0 - wide + (u1 - u0 + 2 * wide) * i / nu, .5, base + (top - base) * j / nv) for j in range(nv + 1) for i in range(nu + 1)]; made = m.add(V, [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv) for i in range(nu)], 'Bricks', shift=(F.o[0] / 777 % 1, 0)); seed = r.random() * 99
    for n, q in enumerate(made):
        j, i = divmod(n, nu)
        for l, (dj, di) in zip(q.loops, ((0, 0), (0, 1), (1, 1), (1, 0))):
            a, b = (i + di) / nu, (j + dj) / nv; x = abs(a - .5 - lean / 200 * b) * 2 * (u1 - u0 + 2 * wide) / (u1 - u0 + 26); edge = 0 < i + di < nu and j + dj < nv
            k = max(0, 1 - b) ** .7 * max(0, min(1, (1.25 - x + .3 * n3(a * 5, b * 5, seed)) * 1.6)) * min(1, 1.15 + .5 * n3(a * 7, b * 4, seed)) if edge else 0; k = .95 * min(1, max(0, k)); c = wall(V[(j + dj) * (nu + 1) + i + di][2]); l[m.col] = (*(min(1, t * (1 - k) / PALE['Bricks']) for t in c), 1)
    m.at()
def burnt(F, m, s, h, r, stone):
    """A window the fire came out of: no glass, charred bits of its frame, a dead room behind."""
    F.on(m); u0, u1, z0, z1 = h; c = (.03, .027, .025); m.box((u0 - 8, -2, z0 - 9), (u1 + 8, 6, z0), 'Cast', tuple(.45 * q for q in stone), 0); m.box((u0 - 8, -2, z1), (u1 + 8, 3, z1 + 18), 'Cast', tuple(.22 * q for q in stone), 0); m.add([(u0 - 1, -T, z0), (u1 + 1, -T, z0), (u1 + 1, -T, z1), (u0 - 1, -T, z1)], [[0, 1, 2, 3]], 'Wool', BLACK)
    m.box((u0, -12, z0), (u0 + 5, -5, z1), 'Pine', c, 0, along=2); m.box((u1 - 5, -12, z0 + (z1 - z0) * r.uniform(0, .5)), (u1, -5, z1), 'Pine', c, 0, along=2); m.box((u0, -12, z1 - 5), (u1, -5, z1), 'Pine', c, 0, along=0)
    if r.random() < .6: a = r.uniform(.2, .5); m.tube([(u0 + 3, -8, z0 + (z1 - z0) * a), (u1 - 4, -8, z0 + (z1 - z0) * (a - r.uniform(.1, .2)))], 2.6, 'Pine', c, 4)
    F.on(s); low(s, u0 - 6, u1 + 6, -10, 6, z0, r.uniform(6, 13), r.random() * 9, 40); s.at(); m.at()
def build():
    S, P = (1.5, 1.4, 1.2), (.85, .80, .70)
    m, s, F, A, B, C, H, W, r, us, zs, lv = block('A', 4, 'Bricks', (1.15, .74, .60), S, (.10, .17, .14), [(40, 620, 'glass'), (780, 1360, 'boards')], [.09, .24, .40, .60, .76, .91], 108, 175, seed=2, door=(700, 120)); cornice(m, s, -W / 2, W / 2, H - 10, S, out=50, tall=74); escape(C, m, s, 160, [430 + 340 * i + 70 for i in range(3)], top=H); awning(m, s, -W / 2 + 44, -W / 2 + 616, 326, 105, 52, (.12, .24, .17), 5, torn=(6, 7, 13)); m.at(); s.at()
    F.on(m); [m.box((u - 74, 0, zs[-1] + 175), (u + 74, 7, zs[-1] + 200), 'Cast', S, 1, 1) for u in us]; m.box((0, 0, lv[2] - 12), (W, 8, lv[2] + 6), 'Cast', S, 1, 1); m.at()
    # B: a stone house with tall pilasters
    m, s, F, A, B, C, H, W, r, us, zs, lv = block('B', 3, 'Cast', (1.35, 1.27, 1.1), (1.7, 1.6, 1.38), (.16, .13, .10), [(70, 440, 'glass'), (760, 1130, 'broken')], [.15, .383, .617, .85], 130, 210, seed=3, door=(600, 170), H0=430, HF=350, style='stone')
    F.on(m); [(m.box((u - 32, 0, 422), (u + 32, 16, H - 70), 'Cast', (1.6, 1.5, 1.3), 1.5, 1), m.box((u - 40, 0, 422), (u + 40, 22, 456), 'Cast', (1.7, 1.6, 1.38), 1.5, 1), m.box((u - 40, 0, H - 96), (u + 40, 22, H - 70), 'Cast', (1.7, 1.6, 1.38), 1.5, 1)) for u in (36, W * .267, W * .5, W * .733, W - 36)]; m.at(); cornice(m, s, -W / 2, W / 2, H - 70, (1.7, 1.6, 1.38), out=60, tall=110, brackets=48)
    # C: a hotel: a canopy, a tall upright board for its name
    m, s, F, A, B, C, H, W, r, us, zs, lv = block('C', 6, 'Bricks', (.80, .56, .46), S, (.14, .12, .10), [(40, 560, 'boards'), (1340, 1860, 'shutter')], [.07, .18, .31, .42, .58, .69, .82, .93], 100, 170, seed=4, door=(950, 220)); cornice(m, s, -W / 2, W / 2, H - 14, S, out=70, tall=110); escape(C, m, s, 180, [430 + 340 * i + 70 for i in range(5)], top=H)
    F.on(m); [m.box((q, 0, 420), (q + 40, 6, H - 14), 'Bricks', (.72, .50, .42), 0) for q in (0, W * .365 - 20, W * .635 - 20, W - 40)]; m.box((0, 0, lv[4] - 14), (W, 11, lv[4] + 8), 'Cast', S, 1, 1); [m.box((u - 62, 0, lv[1] - 6), (u + 62, 5, lv[1] + 10), 'Cast', S, 0) for u in us]
    m.box((700, 0, 330), (1200, 260, 352), 'Rust', (.10, .16, .14), 1.5, 1); m.box((694, -2, 346), (1206, 266, 362), 'Rust', (.34, .26, .13), 1, 1); m.box((740, 260, 362), (1160, 266, 412), 'Clap', (.50, .48, .42), .6, 1, along=0); [m.tube([(q, 240, 360), (q, 4, 520)], 1.8, 'Rust', IRON, 6) for q in (720, 1180)]; F.on(s); low(s, 698, 1202, 4, 262, 362, 26, 7, 50); s.at(); icicles(s, (-T - 265, -245, 345), (-T - 265, 245, 345), 8, longest=44)
    F.on(m); m.box((1262, 20, 700), (1280, 130, 1500), 'Rust', (.13, .12, .12), 1, 1); [m.box((d, 26, 712), (d + 2, 124, 1488), 'Clap', (.42, .14, .10), 0, along=2) for d in (1260, 1280)]; [m.box((1267, 0, z), (1275, 24, z + 8), 'Rust', IRON, 0) for z in (760, 1100, 1440)]; F.on(s); low(s, 1258, 1284, 20, 130, 1500, 16, 4, 12); s.at(); m.at(); tank(m, s, 420, -480, H, 130, 260, 220)
    # D: offices of the thirties: piers run up between the windows, metal fields under them
    m, s, F, A, B, C, H, W, r, us, zs, lv = block('D', 5, 'Cast', (1.15, 1.10, 1.0), (1.45, 1.38, 1.24), (.20, .22, .22), [(60, 640, 'glass'), (860, 1440, 'glass')], [.075, .16, .245, .33, .415, .585, .67, .755, .84, .925], 92, 215, seed=5, door=(750, 160), style='deco', up=70)
    F.on(m); e = [0] + [(p + q) / 2 for p, q in zip(us, us[1:])] + [W]
    for i, u in enumerate(e): w = 24 if i in (0, len(e) - 1) else 45 if i == 5 else 15; p, q = max(0, u - w), min(W, u + w); m.box((p, 0, 420), (q, 15, H + 40 + (60 if i in (0, 5, 10) else 0)), 'Cast', (1.45, 1.38, 1.24), 1.5, 1); m.box((p + 5, 15, 420), (q - 5, 19, H + 10), 'Cast', (1.45, 1.38, 1.24), 0)
    for u in us: [(m.box((u - 46, 0, z + 233), (u + 46, 5, z + 318), 'Rust', (.17, .21, .20), 0), [m.box((u - 34 + 20 * j, 5, z + 240), (u - 28 + 20 * j, 8, z + 311), 'Rust', (.20, .25, .23), 0) for j in range(4)]) for z in zs[:-1]]; m.box((u - 46, 0, zs[-1] + 233), (u + 46, 8, H + 20), 'Cast', (1.3, 1.22, 1.08), 0)
    m.at()
    # E: burnt out: no glass, smoke marks, a hole where the shop was, planks over the door
    m, s, F, A, B, C, H, W, r, us, zs, lv = block('E', 4, 'Bricks', (1.55, 1.18, .74), (1.35, 1.25, 1.05), (.05, .05, .045), [(40, 700, 'broken'), (900, 1260, 'boards')], [.10, .26, .42, .58, .74, .90], 104, 175, seed=6, door=(800, 120), broken=.3, boarded=.12, fire={(0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2), (3, 2), (2, 0), (1, 0), (4, 2)}, up=80)
    F.on(m); m.box((0, 0, H - 26), (W, 14, H - 6), 'Cast', (1.35, 1.25, 1.05), 1, 1); m.box((0, 0, H + 20), (W, 8, H + 34), 'Cast', (1.35, 1.25, 1.05), 1, 1); boards(m, (740, 860, 16, 250), r, 3, 5); m.at()
    for i in range(7): a = r.uniform(0, 6); m.at((r.uniform(-90, -40), r.uniform(-560, 0), 4), (r.uniform(-8, 8), r.uniform(-12, 12), r.uniform(0, 180))); m.box((-70, -7, -5), (70, 7, 5), 'Pine', tone((.05, .045, .04), r, .3), 1, along=0)      # burnt beams on the pavement
    m.at()
    for k in ORDER: [place('Block_%s_%s' % (k, q), (0, at(k), 0), 0, 'block_%s' % k.lower() if q == 'Shell' else None) for q in ('Shell', 'Snow')]
OUT = (-T, -sum(WIDTH.values()) / 2, X, sum(WIDTH.values()) / 2)
GROUND = 0; LAMPS = []; MOON = .34; SKY = 1.5
SHOTS = {'roofs': ((-1100, 2150, 160), (0, 2750, 1350), 62, 2.2), 'street': ((-900, -4300, 190), (-60, -600, 520), 66, 2.4), 'a': ((-1500, -2600, 170), (0, -2700, 720), 80, 2.2), 'c': ((-1500, -300, 170), (0, 150, 900), 84, 2.3), 'e': ((-1500, 2300, 170), (0, 2600, 700), 80, 2.2), 'backs': ((3600, -1800, 700), (900, 300, 900), 76, 2.6), 'over': ((-4600, 600, 1500), (300, 100, 800), 70, 2.2)}
def CLEARING(x, y): return True
run(globals())
