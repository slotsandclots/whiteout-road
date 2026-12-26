"""The far tower of Carrow: 32 floors of concrete and dark glass, seen over the roofs from the street, with a single window lit high up. That window is a model of its own, id `lit_window`, so that it can go out.
Made to be seen from 150 m and more. python far_tower.py look far,mid,foot [full] [lit]"""
from city import *
NAME = 'far_tower'
GLOWS = {'FarPane': ((1.0, .52, .18), 5.0)}
W, L, H0, HF, N = 3000, 3000, 640, 325, 31; H = H0 + HF * N; X = L - T; OUT = (-T, -W / 2, X, W / 2); STONE = (1.25, 1.2, 1.1); SIGHT = 230; BAYS = 20; LIT = (13, 23)      # bay, floor
def build():
    m, s, w = Model('FarTower_Shell'), Model('FarTower_Snow'), Model('FarTower_Window'); r = random.Random(3); a = W / 2; faces = [Face((-T, -a), 90, W, H), Face((X, -a), 180, L, H), Face((-T, a), 0, L, H), Face((X, a), 270, W, H)]; k = W / BAYS; q = lambda M, p, t, c, e, d, mat, tint=(1, 1, 1): M.add([(p, d, c), (t, d, c), (t, d, e), (p, d, e)], [[0, 1, 2, 3]], mat, tint)
    for j, F in enumerate(faces):
        F.on(m); q(m, 0, W, H0, H, -40, 'Plain', BLACK); q(m, 0, W, H0, H, -22, 'Glass'); [m.box((2, -44, H0 + HF * i - 55), (W - 2, -14, H0 + HF * i + 62), 'Cast', shade(STONE, r, .60, .68), 0) for i in range(N + 1)]
        for i in range(BAYS + 1): m.box((max(0, i * k - 13), -30, H0 - 60), (min(W, i * k + 13), 16, H + 120), 'Cast', shade(STONE, r, .94, 1.03), 0)
        for i in range(BAYS):
            for f in range(N):
                if (j, i, f) == (0, *LIT): continue
                g = r.random(); z = H0 + HF * f + 62; t = H0 + HF * (f + 1) - 55
                if g < .28: q(m, i * k + 13, (i + 1) * k - 13, t - (t - z) * r.choice((.3, .5, .7, 1)), t, -34, 'Wool', tone((.26, .26, .24), r, .3))
                elif g < .33: q(m, i * k + 13, (i + 1) * k - 13, z, t, -21.5, 'Pine', (.42, .37, .30))
        # the foot: stone columns, dark glass set back, a thick slab above
        q(m, 260, W - 260, -30, H0, -260, 'Plain', BLACK); q(m, 240, W - 240, 0, H0, -240, 'Glass'); [m.box((i * k - 4, -246, 0), (i * k + 4, -234, H0), 'Rust', (.2, .2, .2), 0) for i in range(2, BAYS - 1)]; m.box((236, -246, 300), (W - 236, -234, 318), 'Rust', (.2, .2, .2), 0); [m.box((max(0, i * k * 4 - 45), -90, -30), (min(W, i * k * 4 + 45), 0, H0 - 60), 'Cast', STONE, 0) for i in range(6)]; m.box((-10, -270, H0 - 90), (W + 10, 22, H0 - 50), 'Cast', STONE, 1, 1); m.box((-8, -44, H + 90), (W + 8, 20, H + 150), 'Cast', STONE, 1, 1)
        F.on(s); low(s, -8, W + 8, -44, 20, H + 150, 22, j, 150); [low(s, i * k + 14, (i + 1) * k - 14, -20, -14, H0 + HF * f + 62, 5, i + f, 200) for i in range(BAYS) for f in range(N) if r.random() < .3]
    F = faces[0]; F.on(w); z, t = H0 + HF * LIT[1] + 62, H0 + HF * (LIT[1] + 1) - 55; p, e = LIT[0] * k + 13, (LIT[0] + 1) * k - 13; q(w, p, e, z, t, -21, 'FarPane'); [q(w, u, u + 5, z, t, -20.4, 'Clap', DARK) for u in ((p + e) / 2 - 2.5,)]; w.add([(e - 52, -20.6, z), (e - 34, -20.6, z), (e - 30, -20.6, z + 70), (e - 43, -20.6, z + 84), (e - 56, -20.6, z + 70)], [[0, 1, 2, 3, 4]], 'Plain', BLACK)      # a plant on the sill, or somebody standing there
    m.at(); s.at(); w.at(); m.box((X * .3, -500, H), (X * .7, 500, H + 420), 'Cast', tuple(.7 * c for c in STONE), 0); m.add([(0, -a, H), (X, -a, H), (X, a, H), (0, a, H)], [[0, 1, 2, 3]], 'Asphalt'); s.add([(10, -a + 40, H + 30), (X - 10, -a + 40, H + 30), (X - 10, a - 40, H + 30), (10, a - 40, H + 30)], [[0, 1, 2, 3]], 'Drift'); s.at((X * .3, 0, H + 420), (0, 0, 90)); low(s, -500, 500, -X * .4, 0, 0, 30, 5, 200); s.at()
    c = X * .5; [m.tube([(c + 60 * math.cos(t), 60 * math.sin(t), H + 420), (c, 0, H + 1500)], 7, 'Rust', IRON, 5) for t in (0, 2.1, 4.2)]; m.tube([(c, 0, H + 1450), (c, 0, H + 2000)], 5, 'Rust', IRON, 6); [m.box((c - 60 + 9 * i, -4, H + 700 + 190 * i), (c + 60 - 9 * i, 4, H + 706 + 190 * i), 'Rust', IRON, 0) for i in range(4)]
    [place('FarTower_' + n) for n in ('Shell', 'Snow')]; place('FarTower_Window', id='lit_window')
def EXTRA():
    if 'lit' not in sys.argv: PLACED[:] = [p for p in PLACED if p['model'] != 'FarTower_Window']
GROUND = 0; LAMPS = []; MOON = .3; SKY = 1.3
SHOTS = {'far': ((-19000, -5200, 400), (0, -400, 6600), 44, 2.2), 'mid': ((-7000, 3600, 600), (0, 300, 5600), 74, 2.2), 'foot': ((-1700, -2300, 170), (0, -500, 900), 74, 2.4)}
def CLEARING(x, y): return True
run(globals())
