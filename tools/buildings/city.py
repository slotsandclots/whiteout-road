"""Cheap parts for tall buildings in the empty city: walls by storeys, plain windows of about 100 triangles, shop fronts, fire escapes, low snow. apartments.py, downtown.py and far_tower.py use it.
Everything here stands on a pavement at z = 0 (the pavement and the street are the landscape thread's)."""
from bkit import *
BLACK = (.004, .004, .005)
def grid(us, zs, w, h): return [(u - w / 2, u + w / 2, z, z + h) for z in zs for u in us]
def spread(a, b, n): return [a + (b - a) * (i + .5) / n for i in range(n)]
def storeys(F, m, mat, tint, levels, seed=1, d=0, up=0):
    """A wall in storeys of slightly different colour, the lowest a little darker. up: how far the wall goes on over the roof. Returns (from, to, colour) of each."""
    r = random.Random(seed); F.on(m); zs = [F.z0, *levels, F.H]
    out = [(a, b, shade(tint, r, .82, .90) if i == 0 else shade(tint, r, .93, 1.03)) for i, (a, b) in enumerate(zip(zs, zs[1:]))]
    for a, b, c in out: quads(F, m, a, b, d, d, mat, c, (F.o[0] / 777 % 1, 0))
    if up: m.add([(0, d, F.H), (F.W, d, F.H), (F.W, d, F.H + up), (0, d, F.H + up)], [[0, 1, 2, 3]], mat, out[-1][2], shift=(F.o[0] / 777 % 1, 0))
    for u0, u1, a, b in F.holes: m.add([(u0, d, a), (u0, -T, a), (u0, -T, b), (u0, d, b), (u1, d, a), (u1, -T, a), (u1, -T, b), (u1, d, b)], [[0, 1, 2, 3], [4, 5, 6, 7], [3, 2, 6, 7], [0, 1, 5, 4]], mat, tuple(.8 * c for c in tint), shift=(0, 0))
    m.at(); return out
def stain(F, m, u0, u1, z0, z1, tints, colour, much, r, mat='Bricks', nu=4, nv=4, fall=True):
    """A mark on the wall, strongest at its top (fall) and gone at its other edges: a net just before the wall with the wall's own picture. Damp is dark under sills, salt is pale under the roof, rust runs from iron."""
    F.on(m); wall = lambda z: [t for a, b, t in tints if a <= z + .1][-1]; V = [(u0 + (u1 - u0) * i / nu, .35, z0 + (z1 - z0) * j / nv) for j in range(nv + 1) for i in range(nu + 1)]; n = nu + 1; f = PALE.get(mat, 1)
    K = [0 if i in (0, nu) or j == (0 if fall else nv) else much * r.uniform(.45, 1) * (j / nv if fall else 1 - j / nv) ** .8 for j in range(nv + 1) for i in range(nu + 1)]; Q = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nv) for i in range(nu)]
    for q, face in zip(Q, m.add(V, Q, mat, shift=(F.o[0] / 777 % 1, 0))):
        for l, i in zip(face.loops, q): l[m.col] = (*(min(1, (a * (1 - K[i]) + b * K[i]) / f) for a, b in zip(wall(V[i][2]), colour)), 1)
    m.at()
def age(F, m, tints, r, mat='Bricks', share=.5, top=None):
    """What decades of water do to a wall: damp under half the sills, salt in patches under the roof, splashed dirt at the foot."""
    dark = tuple(.34 * c for c in tints[0][2]); pale = tuple(min(PALE.get(mat, 1), .45 * c + .95) for c in tints[0][2])
    for h in F.holes:
        if h[2] > 300 and r.random() < share: stain(F, m, h[0] - 14, h[1] + 14, h[2] - 9 - r.uniform(60, 125), h[2] - 9, tints, dark, r.uniform(.35, .75), r, mat)
    top = top or F.H
    for i in range(int(F.W / 420)): u = r.uniform(10, F.W - 330); r.random() < .6 and stain(F, m, u, u + r.uniform(160, 320), top - r.uniform(70, 150), top - 1, tints, pale if r.random() < .6 else dark, r.uniform(.25, .5), r, mat, 7, 4)
def low(s, u0, u1, d0, d1, z, h, seed=0, step=45):
    """A long low roll of snow with few points, in the frame the model is in."""
    n = max(1, round((u1 - u0) / step)); V = []
    for i in range(n + 1): u = u0 + (u1 - u0) * i / n; k = (.75 + .5 * n3(u * .013, seed * 3.1)) * (1 if 0 < i < n else .6); V += [(u, d0, z - .5), (u, d0 + (d1 - d0) * .2, z + h * k * .8), (u, d0 + (d1 - d0) * .6, z + h * k), (u, d1, z - .5)]
    s.add(V, [[i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4] for i in range(n) for j in range(3)] + [[0, 1, 2, 3], [n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4]], 'Drift', smooth=True, shift=(0, 0))
def boards(m, h, r, d=2, n=None):
    u0, u1, z0, z1 = h; n = n or max(3, int((z1 - z0) / 32)); k = (z1 - z0) / n
    for i in range(n):
        if r.random() < .12: continue
        a, b = r.uniform(-4, 4), r.uniform(-4, 4); m.add([(u0 - 9, q, z0 + i * k + a + e) for q in (d, d + 2.6) for e in (1, k - 3)] + [(u1 + 9, q, z0 + i * k + b + e) for q in (d, d + 2.6) for e in (1, k - 3)], [[2, 3, 7, 6], [1, 3, 7, 5], [0, 2, 6, 4], [0, 1, 3, 2], [4, 5, 7, 6]], 'Pine', tone((.52, .45, .36), r, .2), along=0)
def pane(F, m, s, h, r, trim, stone, broken=.07, boarded=.05, blinds=.55, lintel=True, sill=True, rail=True, snow=True, w=5):
    """One window of an upper floor: sill, lintel, frame, glass, a black sheet; some broken, some boarded up, many with a blind or a curtain."""
    F.on(m); u0, u1, z0, z1 = h; k = r.random()
    if sill: m.box((u0 - 8, -2, z0 - 9), (u1 + 8, 6, z0), 'Cast', stone, 0)
    if lintel: m.box((u0 - 8, -2, z1), (u1 + 8, 3, z1 + 18), 'Cast', stone, 0)
    frame(m, u0, u1, z0, z1, -12, -5, w, 'Clap', trim, bevel=0); mid = (z0 + z1) / 2
    if rail: m.box((u0 + w, -11, mid - 2.5), (u1 - w, -6, mid + 2.5), 'Clap', trim, 0)
    q = lambda a, b, c, e, d, mat, t=(1, 1, 1): m.add([(a, d, c), (b, d, c), (b, d, e), (a, d, e)], [[0, 1, 2, 3]], mat, t)
    q(u0, u1, z0, z1, -T, 'Plain', BLACK)
    if k < broken: q(u0 + w, u1 - w, mid, z1 - w, -8, 'Glass'); m.add([(u0 + w, -8, z0 + w), (u0 + w + 22, -8, z0 + w), (u0 + w, -8, z0 + w + 34)], [[0, 1, 2]], 'Glass')
    else: q(u0 + w, u1 - w, z0 + w, z1 - w, -8, 'Glass')
    if k > 1 - boarded: boards(m, h, r)
    elif r.random() < blinds:
        t = tone(r.choice(((.42, .40, .34), (.34, .30, .26), (.24, .15, .12), (.18, .22, .24), (.50, .48, .42))), r, .15)
        if r.random() < .6: q(u0, u1, z1 - (z1 - z0) * r.choice((.2, .35, .5, .5, 1)), z1, -T + .8, 'Wool', t)
        else: g = (u1 - u0) * r.uniform(.15, .45); q(u0, u0 + g, z0, z1, -T + .8, 'Wool', t); q(u1 - g * .8, u1, z0, z1, -T + .8, 'Wool', t)
    if snow and s: F.on(s); low(s, u0 - 6, u1 + 6, -4, 6, z0, r.uniform(3, 7), r.random() * 9, 70); s.at()
    m.at()
def shopfront(F, m, s, h, kind, trim, r, sign=60):
    """A dark shop at the street: glass, boards, a rolled-down shutter or a broken window. Its board stays empty for the signs thread. Its door is only a picture."""
    u0, u1, _, z1 = h; dw = 96; left = r.random() < .5; a, b = (u0, u0 + dw) if left else (u1 - dw, u1); g = (u0 + dw + 8, u1 - 6, 48, z1 - 6) if left else (u0 + 6, u1 - dw - 8, 48, z1 - 6); F.on(m)
    q = lambda p, t, c, e, d, mat, k=(1, 1, 1): m.add([(p, d, c), (t, d, c), (t, d, e), (p, d, e)], [[0, 1, 2, 3]], mat, k); q(u0, u1, 0, z1, -T - 5, 'Plain', BLACK); m.add([(u0, -T - 5, .8), (u1, -T - 5, .8), (u1, 0, .8), (u0, 0, .8)], [[0, 1, 2, 3]], 'Cast', (.5, .5, .5))
    if kind == 'shutter': q(u0 + 4, u1 - 4, 0, z1 - 10, -7, 'Corrugate', (.36, .38, .38)); m.box((u0, -10, z1 - 26), (u1, 3, z1), 'Rust', trim, .6, 1); m.box((u0, -8, 0), (u0 + 7, 1, z1), 'Rust', trim, 0); m.box((u1 - 7, -8, 0), (u1, 1, z1), 'Rust', trim, 0)
    else:
        m.box((g[0] - 6, -10, 0), (g[1] + 6, 1, 42), 'Clap', trim, .6, 1, along=0); m.box((g[0] - 8, -11, 42), (g[1] + 8, 5, 48), 'Clap', trim, .8, 1, along=0); n = max(1, round((g[1] - g[0]) / 190)); frame(m, *g, -10, -2, 6, 'Clap', trim, bevel=0); [m.box((g[0] + (g[1] - g[0]) * i / n - 3, -10, 48), (g[0] + (g[1] - g[0]) * i / n + 3, -2, z1 - 6), 'Clap', trim, 0) for i in range(1, n)]
        for i in range(n):
            p, t = g[0] + (g[1] - g[0]) * i / n + 4, g[0] + (g[1] - g[0]) * (i + 1) / n - 4
            if kind == 'broken' and i == n // 2: shards(m, p, t, 54, z1 - 12, -6, r)
            else: q(p, t, 54, z1 - 12, -6, 'Glass'); m.card([(p, -5.6, 54), (t, -5.6, 54), (t, -5.6, z1 - 12), (p, -5.6, z1 - 12)], 'Frost')
        m.box((g[1] - 1, -10, 0) if not left else (b - 4, -10, 0), (a + 4, -2, z1 - 6) if not left else (g[0] + 1, -2, z1 - 6), 'Clap', trim, 0)
        frame(m, a + 2, b - 2, 0, z1 - 6, -10, -2, 7, 'Clap', trim, bottom=False, bevel=0); m.box((a + 9, -9, 216), (b - 9, -3, 222), 'Clap', trim, 0); q(a + 9, b - 9, 222, z1 - 13, -6, 'Glass'); frame(m, a + 9, b - 9, 2, 216, -8.5, -4, 10, 'Clap', tuple(.85 * c for c in trim), bevel=0); q(a + 19, b - 19, 66, 206, -6, 'Glass'); m.box((a + 19, -8, 12), (b - 19, -5, 66), 'Clap', tuple(.8 * c for c in trim), 0); m.box((a + 22, -4, 100), (a + 25, 0, 122), 'Rust', IRON, 0)
        if kind == 'boards': boards(m, (g[0], g[1], 50, z1 - 8), r, 2); boards(m, (a + 6, b - 6, 20, 200), r, 1, 4)
    m.box((u0 - 4, 0, z1), (u1 + 4, 9, z1 + sign + 12), 'Clap', trim, .8, 1, along=0); m.box((u0 + 6, 9, z1 + 6), (u1 - 6, 10.5, z1 + sign + 6), 'Clap', (.50, .48, .42), .4, 1, along=0); m.box((u0 - 8, 0, z1 + sign + 12), (u1 + 8, 20, z1 + sign + 20), 'Clap', trim, 1, 1, along=0)
    if s: F.on(s); low(s, u0 - 8, u1 + 8, 0, 20, z1 + sign + 20, 11, r.random() * 9); s.at()
    m.at()
def escape(F, m, s, u, zs, w=330, out=110, top=None):
    """An iron fire escape: a landing at each height in zs, slanting ladders between them, the lowest ladder pulled up."""
    F.on(m); t = (.055, .05, .048); B = lambda a, b: m.box(a, b, 'Rust', t, 0)
    for i, z in enumerate(zs):
        for k in range(7): B((u, 6 + k * (out - 12) / 6, z), (u + w, 13 + k * (out - 12) / 6, z + 3))      # slats
        for q in (u, u + w - 4): B((q, 0, z - 6), (q + 4, out, z)); m.tube([(q + 2, 2, z - 70), (q + 2, out - 6, z - 6)], 1.8, 'Rust', t, 5); B((q, out - 4, z), (q + 4, out, z + 102)); [B((q, 0, z + e), (q + 3, out, z + e + 3)) for e in (50, 99)]
        [B((u, out - 4, z + e), (u + w, out - 1, z + e + 3)) for e in (50, 99)]; [B((u + w * j / 11, out - 3.4, z), (u + w * j / 11 + 1.4, out - 1.8, z + 100)) for j in range(1, 11)]
        if i + 1 < len(zs):
            a, b = (u + 30, u + w - 60) if i % 2 else (u + w - 30, u + 60); zz = zs[i + 1]; n = 11
            for d in (40, 84): m.tube([(a, d, z + 2), (b, d, zz)], 2.6, 'Rust', t, 4)
            for j in range(1, n): f = j / n; x = a + (b - a) * f; B((x - 9, 40, z + (zz - z) * f - 1), (x + 9, 84, z + (zz - z) * f + 1))
        if s: F.on(s); low(s, u + 2, u + w - 2, 4, out - 6, z + 3, 7, i + u, 80); F.on(m)
    a = u + 40; [m.tube([(a + e, out - 14, zs[0] + 60), (a + e, out - 14, zs[0] - 130)], 1.8, 'Rust', t, 5) for e in (0, 40)]; [B((a, out - 15, zs[0] - 120 + j * 28), (a + 40, out - 13, zs[0] - 118 + j * 28)) for j in range(6)]
    if top: [m.tube([(u + 24 + e, 12, zs[-1]), (u + 24 + e, 12, top + 60)], 1.8, 'Rust', t, 5) for e in (0, 44)]; [B((u + 24, 11, zs[-1] + 26 + j * 30), (u + 68, 13, zs[-1] + 28 + j * 30)) for j in range(int((top + 50 - zs[-1]) / 30))]
    m.at(); s and s.at()
def cornice(m, s, y0, y1, z, stone, out=46, mat='Cast', brackets=70, x=-T, tall=70):
    """The big ledge at the head of a front."""
    m.at(); m.box((x - out * .3, y0 - 3, z), (x + 8, y1 + 3, z + tall * .25), mat, stone, 1, 1); m.box((x - out * .7, y0 - 6, z + tall * .55), (x + 8, y1 + 6, z + tall * .75), mat, stone, 1, 1); m.box((x - out, y0 - 9, z + tall * .75), (x + 8, y1 + 9, z + tall), mat, stone, 1.4, 1); n = int((y1 - y0) / brackets); m.box((x - 4, y0, z + tall * .2), (x + 8, y1, z + tall * .6), mat, tuple(.85 * c for c in stone), 0)
    for i in range(n + 1): y = y0 + 8 + (y1 - y0 - 26) * i / n; m.box((x - out * .62, y, z + tall * .22), (x, y + 13, z + tall * .56), mat, stone, 0)
    s.at((x, 0, z + tall), (0, 0, 90)); low(s, y0 - 6, y1 + 6, -6, out - 2, 0, 15, z); s.at()
def roof(m, s, x0, x1, y0, y1, H, up, mat, tint, cap, seed=1):
    """A flat roof with a parapet, low snow, a stair house, vents."""
    flatroof(m, x0 + .6, x1 - .6, y0 + .6, y1 - .6, H, up=up, th=30, mat=mat, tint=tint, cap=cap, capmat='Cast'); s.at(); r = random.Random(seed); n = 16
    snowsheet(s, lambda u, v: (x0 + 30 + (x1 - x0 - 60) * u, y0 + 30 + (y1 - y0 - 60) * v, H + 14 + 12 * n3(u * 6, v * 6, seed) + 26 * max(0, abs(v - .5) * 2 - .86) * 6), n, n)
    for k in (x0 + 15, x1 - 15): s.at((k, 0, H + up + 5), (0, 0, 90)); low(s, y0, y1, -14, 14, 0, 15, k + seed)
    for k in (y0 + 15, y1 - 15): s.at((0, k, H + up + 5)); low(s, x0, x1, -14, 14, 0, 14, k + seed)
    s.at(); a, b = x0 + (x1 - x0) * .62, y0 + (y1 - y0) * r.uniform(.25, .5); m.box((a, b, H), (a + 260, b + 300, H + 240), mat, tuple(.8 * c for c in tint), 0); m.box((a - 8, b - 8, H + 240), (a + 268, b + 308, H + 250), 'Cast', cap, 0); m.box((a - 3, b + 60, H + 10), (a, b + 150, H + 205), 'Rust', (.2, .2, .2), 0); s.at((a, 0, H + 250), (0, 0, 90)); low(s, b - 6, b + 306, -266, 6, 0, 24, seed); s.at()
    for i in range(4): p, q = r.uniform(x0 + 80, x1 - 340), r.uniform(y0 + 80, y1 - 120); m.tube([(p, q, H), (p, q, H + r.uniform(60, 130))], 9, 'Rust', ZINC, 8)
def tank(m, s, x, y, z, R=150, h=300, leg=260):
    """A wooden water tank on steel legs, the kind old city roofs have."""
    m.at((x, y, z)); r = random.Random(4); n = 32
    for a in range(4): t = math.pi / 4 + a * math.pi / 2; c, e = R * .8 * math.cos(t), R * .8 * math.sin(t); t2 = t + math.pi / 2; c2, e2 = R * .8 * math.cos(t2), R * .8 * math.sin(t2); m.box((c - 8, e - 8, 0), (c + 8, e + 8, leg), 'Rust', IRON, 0); m.tube([(c, e, 10), (c2, e2, leg - 20)], 2.4, 'Rust', IRON, 4); m.tube([(c2, e2, 10), (c, e, leg - 20)], 2.4, 'Rust', IRON, 4)
    m.box((-R, -R, leg), (R, R, leg + 14), 'Rust', IRON, 0)
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + .94) / n; q = R * r.uniform(.985, 1.0); m.add([(q * math.cos(t), q * math.sin(t), k) for k in (leg + 14, leg + h) for t in (a, b)], [[0, 1, 3, 2]], 'Pine', tone((.36, .30, .24), r, .2), along=2)
    m.lathe([[R - 5, leg + 14], [R - 5, leg + h]], 'Plain', BLACK, n, cap=False); [m.lathe([[R + 1.5, leg + 40 + i * 46], [R + 1.5, leg + 44 + i * 46]], 'Rust', IRON, n, cap=False) for i in range(6)]; m.lathe([[R + 14, leg + h - 4], [R + 10, leg + h], [.1, leg + h + 90]], 'Shingle', (.6, .55, .5), n)
    s.at((x, y, z)); s.lathe([[R + 13, leg + h - 1], [R + 8, leg + h + 16], [R * .5, leg + h + 66], [.1, leg + h + 108]], 'Drift', (1, 1, 1), 24); m.tube([(0, 0, 0), (0, 0, leg + 10)], 9, 'Rust', ZINC, 8); m.at(); s.at()
