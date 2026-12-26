"""The waiting room of a doctor in a small town. x 0 (the glass door) to 800 (exam room, reception), y -380 to 380, z up to 270; centimetres.
python clinic.py look cam0,near_tank   pictures into <work>/out/clinic_<picture>.jpg
Clean, pale and wrong. The light comes from a fish tank that has run dry: its lamp still burns over gravel and dead weed. Six people filled in the same form and all of them stopped at the same line; their shoes
stand under the chairs, toes to the exam room, and wet bare feet went from there to the tank and back."""
from stopkit import *
from clinic_signs import SPOT
from motel import radiator
from farmhouse import shade, coat
from pharmacy import troffer, ceiling, steps, blown
NAME, EVENTS, OUT = 'clinic', ['p_clinic_*'], (-14, -394, 1084, 394)
GLOWS = {'ClinicTube': ((.86, 1.0, .95), 9.0), 'ClinicLamp': ((.80, .92, 1.0), 14.0)}
L, W, H, T = 800, 380, 270, 14
DARK, WHITE, PALE, ALU, SEA, WALL, LOW = (.022, .024, .026), (.74, .77, .74), (.60, .66, .63), (.62, .65, .66), (.10, .25, .255), (.70, .77, .73), (.34, .52, .51)
FLOOR = (1.75, 1.85, 1.80); BIRCH = (.62, .50, .36)
DOOR, WIN, EXAM, HATCH = (-170, -70, 0, 210), [(60, 220, 95, 200), (-330, -230, 95, 200)], (-68, 22, 0, 208), (104, 284, 102, 202)
def CP(m, c, k): m.card(c, 'Clinic', SPOT[k])
def back(m, x, y0, z0, w, h, k): CP(m, [(x, y0, z0), (x, y0 + w, z0), (x, y0 + w, z0 + h), (x, y0, z0 + h)], k)          # read looking to +x
def side(m, s, x, z0, w, h, k, y): a, b = (x - w / 2, x + w / 2) if s < 0 else (x + w / 2, x - w / 2); CP(m, [(a, y, z0), (b, y, z0), (b, y, z0 + h), (a, y, z0 + h)], k)      # s -1: on the wall at -y
def lying(m, x, y, z, w, h, k, yaw=0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); CP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)

# ---------------------------------------------------------------- the building
def shell():
    m = Model('Clinic_Shell'); band = [(0, 96, 'Paint', LOW), (96, 999, 'Paint', WALL)]
    m.sheet(lambda u, v: (-14 + u * (L + 286), -W + v * 2 * W, 0), 40, 28, 'Lino', FLOOR, size=(L + 286, 2 * W), smooth=False, shift=(0, .1)); shade(m, 0, lambda x, y, z: .55 + .45 * min(1, max(0, min(abs(x), abs(L - x), y + W, W - y)) / 34))
    wall(m, 0, -T, 0, -W - T, W + T, H + 40, [DOOR, *WIN], 'Paint', bands=band); wall(m, 0, L, L + T, -W - T, W + T, H + 40, [EXAM, HATCH], 'Paint', bands=band)
    for s in (-1, 1): a, b = (-W - T, -W) if s < 0 else (W, W + T); wall(m, 1, a, b, 0, L + 270, H + 40, [], 'Paint', bands=band)
    m.box((-T, -W - T, H + 38), (L + 284, W + T, H + 50), 'Plain', DARK, 0)
    # the exam room and the office behind the hatch
    wall(m, 0, L + 270, L + 284, -W - T, W + T, H + 40, [], 'Paint', bands=band); wall(m, 1, 40, 52, L + T, L + 270, H + 40, [], 'Paint', bands=band); wall(m, 1, -262, -250, L + T, L + 270, H + 40, [], 'Paint', bands=band); m.box((L + T, -250, 256), (L + 270, W, 264), 'Acoustic', (.80, .80, .74), 0)
    def runs(z0, z1, d, mat, tint, bev, seg=1):
        for s in (-1, 1): m.box((0, s * W, z0), (L, s * (W - d), z1), mat, tint, bev, seg=seg, along=0)
        for x, s, hs in ((0, 1, [DOOR, *WIN]), (L, -1, [EXAM, HATCH])):
            p = -W
            for a, b in sorted((h[0] - 6, h[1] + 6) for h in hs if h[2] < z1 and h[3] > z0) + [(W, W)]:
                if a - p > 1: m.box((x, p, z0), (x + s * d, a, z1), mat, tint, bev, seg=seg, along=1)
                p = b
    runs(0, 10, 1.2, 'Plain', (.10, .13, .13), .4); runs(84, 97, 3.0, 'Enamel', (.50, .56, .53), 1.4, 3)       # a rail that spares the wall from chair backs
    for y0, y1, z0, z1, x, s in ((*DOOR, 0, 1), *[(*w, 0, 1) for w in WIN], (*EXAM, L, -1), (*HATCH, L, -1)):
        st, mat = ((.60, .63, .62), 'Steel') if s > 0 or z0 > 1 else ((.46, .55, .54), 'Enamel'); lo = z0 if z0 < 1 else z0 - 4
        for a, b in ((y0 - 5, y0 + .3), (y1 - .3, y1 + 5)): m.box((x - .3 * s, a, lo), (x + 1.8 * s, b, z1 + .3), mat, st, .5, along=2)
        m.box((x - .3 * s, y0 - 5, z1), (x + 1.9 * s, y1 + 5, z1 + 5), mat, st, .5, along=1)
        for a, b in ((y0 - .3, y0 + 1), (y1 - 1, y1 + .3)): m.box((x + .1 * s, a, z0), (x - s * T, b, z1), mat, st, .2, along=2)
        m.box((x + .1 * s, y0, z1 - 1), (x - s * T, y1, z1 + .3), mat, st, .2, along=1)
    for a, b, c, d in WIN: m.box((-T - 4, a - 7, c - 3.6), (12, b + 7, c + .3), 'Enamel', (.62, .66, .62), 1, seg=3)
    m.box((-T - 4, DOOR[0], -2), (2, DOOR[1], 1.2), 'Steel', (.5, .52, .52), .4); m.box((L - .5, EXAM[0], -.5), (L + T, EXAM[1], .6), 'Steel', (.5, .52, .52), .2)
    return m

def windows():
    m = Model('Clinic_Frames'); g = Model('Clinic_Glass'); f = Model('Clinic_Frost'); s = Model('Clinic_SillSnow'); r = random.Random(8)
    for k, (a, b, c, d) in enumerate(WIN):
        mids = [(a + b) / 2] if k == 0 else []
        for y0, y1, z0, z1 in ((a, a + 4, c, d), (b - 4, b, c, d), (a, b, c, c + 4), (a, b, d - 4, d), *[(q - 2.5, q + 2.5, c, d) for q in mids]): m.box((-11, y0, z0), (-6, y1, z1), 'Steel', (.60, .63, .62), .4, seg=1, along=1 if y1 - y0 > 20 else 2)
        g.box((-8.7, a, c), (-8.3, b, d), 'Glass', bevel=0)
        for y0, y1 in zip([a + 4] + [q + 2.5 for q in mids], [q - 2.5 for q in mids] + [b - 4]): f.card([(-8.0, y0, c + 4), (-8.0, y1, c + 4), (-8.0, y1, d - 4), (-8.0, y0, d - 4)], 'Frost')
        s.sheet(lambda u, v, a=a, b=b, k=k: (-24 + 12 * v, a + (b - a) * u, c - .5 + (1 + (4 + 5 * v) * (.6 + .4 * math.sin(3 + k * 2 + u * 7)) * min(1, 14 * u, 14 * (1 - u))) * (v > .02)), 22, 5, 'Snow', size=(b - a, 14))
        # a blind, half up; some slats have been bent by somebody who looked out
        m.box((.6, a - 2, d - 1), (5.4, b + 2, d + 4), 'Enamel', (.66, .70, .66), .4); n = 17 if k == 0 else 25; sp = .2
        for i in range(n):
            z = d - 3.2 - 3.3 * i; t = -.45 if k == 0 else -.9; bent = 7 if (k == 0 and i in (11, 12, 13)) else 0; w = b - a
            m.sheet(lambda u, v: (3 + (v - .5) * 2.6 * math.cos(t), a + w * u, z + (v - .5) * 2.6 * math.sin(t) + .3 * math.sin(math.pi * v) - (bent - 2.2 * (i - 11)) * math.exp(-((u - .30) / .07) ** 2) * (bent > 0) + (i - n) * .10 * u * (i > n - 6)), 22 if bent else 4, 2, 'Enamel', (.62, .67, .63), size=(w, 3), two=True)
        zb = d - 3.2 - 3.3 * n; m.box((1.6, a, zb - 1.4), (4.4, b, zb), 'Enamel', (.60, .64, .60), .4); [m.tube([(3, a + w * q, d), (3, a + w * q, zb)], .1, 'Plain', PALE, seg=4) for q in (.15, .85)]; m.tube(curve([(5.4, a + 9, d), (6, a + 9, d - 40), (6.2, a + 10, d - 84)], 4), .14, 'Plain', PALE, seg=4); m.ball((6.2, a + 10, d - 85), (.7, .7, 1.4), 'Plain', PALE, seg=8, rings=6)

def doors():
    m = Model('Clinic_Door'); w, st = 97.6, (.60, .63, .62)        # glass in a frame of metal; zero is the hinge, it reaches to +y
    for y0, y1, z0, z1 in ((0, 7, 1, 208), (w - 7, w, 1, 208), (7, w - 7, 1, 23), (7, w - 7, 199, 208), (7, w - 7, 98, 104)): m.box((-2.3, y0, z0), (2.3, y1, z1), 'Steel', st, .5, along=1 if y1 - y0 > 20 else 2)
    m.box((-.35, 7, 23), (.35, w - 7, 199), 'Glass', bevel=0)
    for z0, z1 in ((23, 98), (104, 199)): m.card([(.6, 7, z0), (.6, w - 7, z0), (.6, w - 7, z1), (.6, 7, z1)], 'Frost')
    CP(m, [(-.7, 12, 140), (-.7, w - 12, 140), (-.7, w - 12, 159.6), (-.7, 12, 159.6)], 'name')
    m.tube(curve([(2, 12, 101), (7, 14, 101), (8, 20, 101), (8, w - 20, 101), (7, w - 14, 101), (2, w - 12, 101)], 4), 1.5, 'Chrome', seg=10); m.box((2.2, 30, 200), (7.4, 60, 206), 'Steel', (.4, .42, .42), .8); m.tube([(5, 34, 207), (9, 14, 210), (6, 2, 212)], .8, 'Steel', (.45, .46, .46), seg=6)
    m = Model('Clinic_ExamDoor'); w = 88                           # zero is the hinge; it reaches to -y and opens into the exam room
    m.box((-2.1, -w, 1), (2.1, 0, 205), 'Pine', BIRCH, .5, along=2)
    for s in (-1, 1): m.box((s * 2, -w + 5, 6), (s * 2.5, -5, 34), 'Steel', (.6, .62, .62), .1); m.box((s * 2, -w + 4, 92), (s * 2.6, -w + 9, 112), 'Steel', (.6, .62, .62), .2); m.tube(curve([(s * 2.4, -w + 6.5, 102), (s * 7, -w + 6.5, 102), (s * 7.4, -w + 9, 102), (s * 7.2, -w + 19, 101.6)], 4), 1.0, 'Chrome', seg=8)
    m.box((-2.6, -w / 2 - 17, 150), (-2, -w / 2 + 17, 162), 'Enamel', SEA, .2); back(m, -2.75, -w / 2 - 16.6, 150.4, 33.2, 11.2, 'exam')
    for z in (24, 104, 182): m.tube([(2.4, .2, z), (2.4, .2, z + 9)], .8, 'Steel', (.6, .62, .62), seg=8)

# ---------------------------------------------------------------- the tank
TX, TY = 768, -246
def tank():
    """140 long, 46 deep, on a white cupboard. Zero: middle, floor; it looks to -x. Empty: dry gravel, brown weed fallen over, a small house, and the line where the water stood."""
    m = Model('Clinic_Tank'); a, d = 70, 23; z0 = 78; z1 = 140
    m.box((-d - 1, -a - 2, 8), (d, a + 2, z0 - 3), 'Enamel', (.62, .68, .65), .8, along=2); m.box((-d + 2, -a + 1, 0), (d - 2, a - 1, 8), 'Plain', DARK, .2); m.box((-d - 3, -a - 4, z0 - 3), (d + 1, a + 4, z0), 'Enamel', (.66, .72, .69), .8, seg=3, along=1)
    for i in range(3): y0 = -a + 1.4 + i * 46.4; m.box((-d - 2.8, y0, 11), (-d - .9, y0 + 44.4, z0 - 6), 'Enamel', (.66, .72, .69), .6, along=2); m.tube(curve([(-d - 2.8, y0 + (38 if i < 2 else 6), 50), (-d - 5.4, y0 + (38 if i < 2 else 6), 51), (-d - 5.4, y0 + (38 if i < 2 else 6), 59), (-d - 2.8, y0 + (38 if i < 2 else 6), 60)], 3), .5, 'Chrome', seg=6)
    m.box((-d, -a, z0), (d, a, z0 + 2), 'Plain', DARK, .3); wl = z1 - 7
    m.box((d - 1.4, -a + .8, z0 + 2), (d - .6, a - .8, z1 - .6), 'Plain', (.27, .29, .27), 0)       # a painted back, blue once, now grey with dust
    for q in (((-d, -a, z0 + 2), (-d + .8, a, z1)), ((-d + .8, -a, z0 + 2), (d, -a + .8, z1)), ((-d + .8, a - .8, z0 + 2), (d, a, z1))): m.box(*q, 'Glass', bevel=0)
    for x in (-d + .1, d - 1): [m.box((x, y - .5, z0 + 1), (x + .9, y + .5, z1), 'Plain', DARK, .1) for y in (-a + .4, a - .4)]
    # lime: one straight chalky line where the water stood, on the back and the sides, stains running down from it; on the front only the ends are left, the rest was wiped
    u0, v0, u1, v1 = SPOT['lime']; cut_ = lambda a_, b_: (u0 + (u1 - u0) * a_, v0, u0 + (u1 - u0) * b_, v1)
    for (x0_, y0_), (x1_, y1_), r_ in (((d - 1.6, -a + .9), (d - 1.6, a - .9), (0, 1)), ((-d + 1, -a + 1), (d - 1.6, -a + 1), (.1, .43)), ((d - 1.6, a - 1), (-d + 1, a - 1), (.5, .83)), ((-d + 1, -a + 1), (-d + 1, -a + 25), (.62, .80)), ((-d + 1, a - 17), (-d + 1, a - 1), (.2, .32))): m.card([(x0_, y0_, wl - 11), (x1_, y1_, wl - 11), (x1_, y1_, wl + .6), (x0_, y0_, wl + .6)], 'Clinic', cut_(*r_))
    gr = lambda x, y: z0 + 5 + 2.2 * math.sin(y * .05 + 1) + 2.4 * (x + d) / (2 * d) + .5 * math.sin(y * .4 + x * .3); m.sheet(lambda u, v: (-d + .9 + (2 * d - 2.4) * v, -a + .9 + (2 * a - 1.8) * u, gr(-d + 2 * d * v, -a + 2 * a * u)), 60, 14, 'Snow', (.25, .215, .16), size=(140, 46)); m.add([(-d + .95, y, z) for y in np.linspace(-a + .9, a - .9, 41) for z in (z0 + 2, gr(-d, y))], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(40)], 'Snow', (.25, .215, .16))
    r = random.Random(5); [m.ball((x, y, gr(x, y) + .3), (q, q * r.uniform(.7, 1.2), q * .7), 'Plain', r.choice(((.44, .40, .33), (.27, .26, .24), (.60, .57, .50))), seg=7, rings=5) for x, y, q in [(r.uniform(-d + 2, d - 4), r.uniform(-a + 3, a - 3), r.uniform(.5, 1.5)) for _ in range(70)]]
    q = random.Random(12)      # mud between the stones that dried and tore
    for P_ in (((-20, -44), (-9, -30), (-12, -14), (-3, -2), (-8, 9), (3, 12)), ((-12, -14), (0, -20), (12, -12)), ((-19, 30), (-10, 40), (-13, 52), (-2, 62)), ((-10, 40), (2, 38), (10, 46))):
        C_ = [(x + q.gauss(0, .5), y + q.gauss(0, .5)) for x, y in curve(P_, 6)]; n = len(C_); V_ = []
        for i, (x, y) in enumerate(C_): (x2, y2), (x1, y1) = C_[min(n - 1, i + 1)], C_[max(0, i - 1)]; l = math.hypot(x2 - x1, y2 - y1); b = (.40 * math.sin(math.pi * (i + .3) / (n - .4)) ** .6 + .05) * q.uniform(.7, 1.2); V_ += [(x + e * b * (y2 - y1) / l, y - e * b * (x2 - x1) / l, gr(x, y) + .3) for e in (-1, 1)]
        m.add(V_, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n - 1)], 'Plain', (.035, .030, .024))
    m.at((2, 22, gr(2, 22) - 1.5), (0, 0, 14))      # a house with a door for something to swim through
    m.box((-7, -9, 0), (7, 9, 13), 'Plain', (.42, .40, .34), 1.2, seg=3); m.extrude([(-10.5, 12.5), (10.5, 12.5), (0, 21)], 0, -8.2, 8.2, 'Plain', (.30, .10, .08)); m.box((-7.3, -2.6, 0), (-6.6, 2.6, 8), 'Plain', DARK, .3); [m.box((-7.3, y, 7), (-6.6, y + 3, 10), 'Plain', DARK, .2) for y in (-7, 4)]; m.at()
    for cy, n, h, t in ((-40, 13, 34, (.22, .115, .045)), (-24, 8, 24, (.15, .085, .035)), (52, 12, 30, (.27, .16, .07))):      # nothing holds the weed up any more: it lies along the gravel
        for i in range(n):
            q, l, x0, y0 = r.uniform(0, 6.28), h * r.uniform(.6, 1), 1 + r.uniform(-5, 5), cy + r.uniform(-5, 5); up = r.uniform(.5, 2.4) if i % 5 else 5; K = min(1, (d - 5 - abs(x0)) / (abs(math.cos(q)) * l * .8 + .01)); c_, s_ = math.cos(q) * max(.12, K), math.sin(q); w_ = r.uniform(.6, 1.0)
            def blade(u, v): s = l * .8 * v ** 1.15; x, y = x0 + s * c_ + 1.0 * math.sin(3 * v + q) * -s_, y0 + s * s_ + 1.0 * math.sin(3 * v + q) * c_; e = (u - .5) * 2 * w_ * math.sin(3.14 * min(1, v * .88 + .12)); x, y = min(d - 2.4, max(-d + 2, x - e * s_)), min(a - 2.2, max(-a + 2.2, y + e * math.cos(q))); return (x, y, gr(x, y) + .25 + up * math.sin(math.pi * min(1, v * 1.25)) ** .8 * (1 - .3 * v) + .35 * abs(u - .5) * 2)
            m.sheet(blade, 2, 11, 'Plain', (lambda k: tuple(c * k for c in t))(r.uniform(.55, 1.3)), size=(2, l), two=True)
    m.at((8, 58, gr(8, 58) + 1)); m.lathe([[1.2, -.9], [1.3, .6], [.5, 1], [.4, 1.8]], 'Plain', (.30, .36, .38), seg=10); m.at()      # the stone the bubbles came from
    m.tube(curve([(9, 60, gr(9, 60)), (12, 63, 100), (14, 64, 139), (16, 67, 143), (22, 76, 130), (22, 78, 90), (20, 77, 40)], 5), .35, 'Plain', (.55, .66, .64), seg=6)
    # hood with the tube under it, half its lid folded back
    for q in (((-d - .6, -a - .6, z1 - 1), (-d + 3, a + .6, z1 + 6)), ((d - 4, -a - .6, z1 - 1), (d + .4, a + .6, z1 + 6)), ((-d + 3, -a - .6, z1 - 1), (d - 4, -a + 3, z1 + 6)), ((-d + 3, a - 3, z1 - 1), (d - 4, a + .6, z1 + 6)), ((-d + 3, -a + 3, z1 + 5), (d - 4, 14, z1 + 6.4))): m.box(*q, 'Plain', DARK, .5)
    m.at((2, 0, z1 + 6.5), (0, 2.5, 5)); m.box((-16, 4, 0), (18, a - 20, 1.2), 'Plain', DARK, .4); m.at()
    m.tube([(-6, -a + 6, z1 + 1.6), (-6, a - 6, z1 + 1.6)], 1.3, 'ClinicTube', seg=10); [m.box((-8, y - 1.5, z1), (-4, y + 1.5, z1 + 5.6), 'Plain', PALE, .3) for y in (-a + 5, a - 5)]
    m.tube(curve([(d - 2, 30, z1 + 5), (d + 2, 34, z1 - 10), (d + 3, 38, 90), (d + 3, 60, 30), (d + 4, a + 6, 12)], 5), .4, 'Plain', DARK, seg=6)
    # a net left across the corner and the tin of food with its lid off
    n = Model('Clinic_Net'); n.tube([(0, 0, 0), (0, 26, 3)], .45, 'Plain', (.12, .30, .22), seg=6); n.tube([(-6, 0, 0), (-6, -13, -1.6), (6, -13, -1.6), (6, 0, 0)], .3, 'Chrome', seg=6, closed=True); g = lambda u, v: (-6 + 12 * u, -13 * v, -1.6 * v - 9 * math.sin(math.pi * u) ** .6 * math.sin(math.pi * v) ** .6); [n.tube([g(k / 12, j / 10) for j in range(11)], .09, 'Plain', (.08, .26, .18), seg=3) for k in range(1, 12)]; [n.tube([g(j / 10, k / 12) for j in range(11)], .09, 'Plain', (.08, .26, .18), seg=3) for k in range(1, 12)]
    f = Model('Clinic_Food'); f.lathe([[4, 0], [4.2, .3], [4.2, 9.6], [3.9, 9.8], [3.8, 3], [.1, 2.6]], 'Plain', (.50, .30, .07), seg=22, cap=False); u0, v0, u1, v1 = SPOT['food']; A = [math.pi - 1.5 + 3 * i / 9 for i in range(10)]; f.add([(4.28 * math.cos(q), 4.28 * math.sin(q), z) for q in A for z in (1, 8.6)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(9)], 'Clinic', uv=[[(u1 + (u0 - u1) * i / 9, v0), (u1 + (u0 - u1) * (i + 1) / 9, v0), (u1 + (u0 - u1) * (i + 1) / 9, v1), (u1 + (u0 - u1) * i / 9, v1)] for i in range(9)], smooth=True); f.at((-9, 6, 0)); f.lathe([[4.5, 0], [4.5, 1.6], [4.2, 1.8], [4.2, .4], [.1, .4]], 'Plain', DARK, seg=20, cap=False); f.at()

# ---------------------------------------------------------------- chairs, and what was left on them
def seatz(x): return 45.5 - .045 * (x + 20)
def chairs():
    """A moulded shell on four steel legs; it looks to +x. The arms are joined to the legs."""
    for name, t in (('Clinic_Chair', (.20, .36, .37)), ('Clinic_ChairB', (.52, .57, .54))):
        m = Model(name)
        def shellp(u, v):       # v from the front edge of the seat over the bend to the top of the back
            P = [(24, 43), (22, 45.6), (10, 44.4), (-8, 43.4), (-17, 45.6), (-21.5, 53), (-24, 64), (-27, 76), (-28.6, 83), (-29.4, 84.4)]; q = v * (len(P) - 1); i = min(len(P) - 2, int(q)); C = P; f = q - i; f2 = f * f * (3 - 2 * f) * .35 + f * .65; x, z = (C[i][k] + (C[i + 1][k] - C[i][k]) * f2 for k in (0, 1)); y = (u - .5) * 2; wd = 23.5 * (1 - .10 * max(0, v - .5) * 2) * (1 - .25 * max(0, v - .9) * 10 * abs(y) ** 4 * .3); lift = 2.6 * abs(y) ** 3; return (x + (lift * 1.3 if v > .5 else 0), y * wd, z + (lift if v <= .5 else 0))
        for o in (0, 1): m.sheet(lambda u, v: (lambda p: (p[0] - (.9 if v > .5 else 0) * o, p[1] * (1 - .002 * o), p[2] - (.9 if v <= .5 else .2) * o))(shellp(u, v)), 14, 27, 'Plain', tuple(c * (1 - .25 * o) for c in t), size=(47, 90))
        E = [shellp(i / 14, 0) for i in range(14)] + [shellp(1, i / 27) for i in range(27)] + [shellp(1 - i / 14, 1) for i in range(14)] + [shellp(0, 1 - i / 27) for i in range(27)]; m.tube([(x - .3, y, z - .4) for x, y, z in E], .7, 'Plain', tuple(.85 * c for c in t), closed=True, seg=6)
        # a thin pad, creased where people sit
        m.sheet(lambda u, v: (lambda p, e: (p[0] + (1.6 * e if v > .5 else 0), p[1] * .9, p[2] + (2.0 * e if v <= .5 else .3 * e)))(shellp(u, .06 + .36 * v), min(1, 9 * u, 9 * (1 - u), 9 * v, 9 * (1 - v)) ** .5 * (1 - .35 * math.exp(-((u - .5) / .3) ** 2 - ((v - .55) / .3) ** 2))), 18, 14, 'Wool', tuple(.8 * c for c in t), size=(42, 38))
        for s in (-1, 1):
            m.tube(curve([(25, s * 23, 0), (22, s * 23, 40), (20, s * 24.5, 64), (16, s * 25, 66.5), (-14, s * 25, 66), (-24, s * 24, 63)], 4), 1.1, 'Chrome', seg=8); m.tube([(-31, s * 23, 0), (-24, s * 23, 42), (-23, s * 24, 63)], 1.1, 'Chrome', seg=8); m.box((-16, s * 25 - 2.6, 66.4), (17, s * 25 + 2.6, 68.8), 'Plain', DARK, 1.1, seg=3); [m.ball((x, s * 23, .8), (1.7, 1.7, .9), 'Plain', DARK, seg=10, rings=6) for x in (25, -31)]
            m.tube([(22, s * 23, 41), (-24.5, s * 23, 40)], .9, 'Chrome', seg=6)
        for x in (12, -14): m.tube([(x, -23, 40.6), (x, 23, 40.6)], .9, 'Chrome', seg=6)
    for i in range(6):          # clipboard: read from the front of the chair. Zero: middle, it lies with its head to -x
        c = Model('Clinic_Form%d' % i); c.box((-16, -11.5, 0), (16, 11.5, .4), 'Pine', (.40, .27, .16), .15); c.box((-14, -10.4, .42), (15, 10.4, .55), 'Plain', PALE, 0); CP(c, [(15, 10.4, .62), (15, -10.4, .62), (-14, -10.4, .62), (-14, 10.4, .62)], 'form%d' % i)
        c.box((-15.4, -4.6, .5), (-12.2, 4.6, 1.3), 'Chrome', bevel=.3); c.tube([(-15, -3, 1.2), (-16, 0, 2), (-15, 3, 1.2)], .5, 'Chrome', seg=6); q = 6.6 if i % 2 else 6.0; c.tube([(q, 7.5, 1), (q + .4, -5.6, 1.05), (q + .4, -7, .8)], [.45, .45, .1], 'Plain', ((.03, .05, .16), DARK, (.16, .04, .12))[i % 3], seg=7)      # the pen lies on the line

def coat_left():
    """A long coat left on a chair: it still sits there, with its sleeves in its lap. The coat of the farmhouse, laid along the back, the seat and over the edge. Zero as the chair's."""
    m = coat('Clinic_Coat', 'Wool', (.27, .20, .13), 92, 61, lining=(.10, .06, .05), sleeve=54); hang = [f for f in m.bm.faces if m.mats[f.material_index] in ('Wood', 'Steel')]; bmesh.ops.delete(m.bm, geom=hang, context='FACES'); m.mats[:] = [x if x not in ('Wood', 'Steel') else 'Plain' for x in m.mats]; C = curve([(-30.5, 88), (-27.4, 82), (-24.4, 72), (-21.2, 60), (-17.6, 51), (-10, 47.4), (4, 47.4), (17, 47.6), (23.4, 46.4), (26.2, 41), (26.8, 30), (27, 14), (27, 2)], 8); D = [0]
    for i in range(1, len(C)): D.append(D[-1] + math.dist(C[i], C[i - 1]))
    for f in m.bm.faces:       # the front of the lining lies hard against the cloth here: it takes the colour of the coat
        if f.calc_center_median().y < -13:
            for l in f.loops:
                if abs(l[m.col][0] - .10) < .001: l[m.col] = (.27, .20, .13, 1)
    for v in m.bm.verts:
        d = min(D[-1] - .5, max(0, 1.5 - v.co.z)); i = max(1, min(len(C) - 2, int(np.searchsorted(D, d)))); p = [np.interp(d, D, [c[k] for c in C]) for k in (0, 1)]; tx, tz = C[i + 1][0] - C[i - 1][0], C[i + 1][1] - C[i - 1][1]; q = math.hypot(tx, tz); tx, tz = tx / q, tz / q; th = 1.0 + .62 * max(0, -v.co.y - .6); th = 9 + (th - 9) * .5 if th > 9 else th
        v.co = Vector((p[0] - tz * th, v.co.x * 1.16, p[1] + tx * th + max(0, -1.5 + v.co.z) * .8))

def shoes():
    """Pairs that stand side by side, toes to +x: heavy ones, flat ones, a child's, rubber boots. Zero: middle, floor."""
    def shoe(m, y, k, t, high, sole=(.03, .03, .03), w=1.):
        m.at((0, y, 0)); prof = [(-13, .62), (-11, .92), (-5, .86), (0, .84), (6, 1.02), (10, .92), (12.6, .62), (13.6, .2)]; X = lambda u: np.interp(u, np.linspace(0, 1, 8), [p[0] for p in prof]) * k; Wd = lambda u: np.interp(u, np.linspace(0, 1, 8), [p[1] for p in prof]) * 4.6 * k * w; top = lambda u: np.interp(u, (0, .1, .32, .48, .7, .9, 1), (high, high + .6, high * .96, high * .72 + .8, 5.0, 4.2, 2.2)) * k
        m.sheet(lambda u, v: (X(u), Wd(u) * math.cos(math.pi * v) * (1 - .25 * math.sin(math.pi * v) * (high > 9 and u < .5)), 1.3 * k + (top(u) - 1.3 * k) * math.sin(math.pi * v) ** .55), 18, 14, 'Plain', t, size=(27, 20)); m.add([(X(u), Wd(u) * 1.06 * s, z) for z in (0, 1.6 * k) for u, s in [(q, 1) for q in np.linspace(0, 1, 12)] + [(q, -1) for q in np.linspace(1, 0, 12)]], [list(range(24))[::-1], list(range(24, 48))] + [[i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i] for i in range(24)], 'Plain', sole)
        m.ball((-7 * k, 0, high * k + .1), (4.9 * k, 2.7 * k * w, .7), 'Plain', (.012, .012, .012), seg=14, rings=6); m.at()
    m = Model('Clinic_ShoesA'); [shoe(m, s * 6, 1.08, (.10, .065, .04), 10) for s in (-1, 1)]; [m.tube(curve([(1 + 2.6 * i, s * 6 - 2, 8.0 - 1.1 * i), (1.4 + 2.6 * i, s * 6, 8.9 - 1.1 * i), (1 + 2.6 * i, s * 6 + 2, 8.0 - 1.1 * i)], 3), .3, 'Wool', (.05, .04, .03), seg=5) for s in (-1, 1) for i in range(3)]
    m = Model('Clinic_ShoesB'); [shoe(m, s * 5, .92, (.05, .06, .085), 5.6, w=.85) for s in (-1, 1)]
    m = Model('Clinic_ShoesC'); [shoe(m, s * 4.4, .66, (.40, .10, .12), 8, (.55, .56, .52)) for s in (-1, 1)]
    m = Model('Clinic_ShoesD'); [shoe(m, s * 6.2, 1.04, (.05, .09, .06), 26, (.10, .09, .05)) for s in (-1, 1)]

# ---------------------------------------------------------------- reception
def reception():
    m = Model('Clinic_Hatch'); a, b, c, d = HATCH; x = L; mid = (a + b) / 2
    m.box((x - 34, a - 10, c - 4), (x + 60, b + 10, c), 'Formica', (.86, .90, .84), 1.2, seg=3, along=1); [m.extrude([(x - 26, c - 4), (x + .5, c - 4), (x + .5, c - 28), (x - 3, c - 28)], 1, y - 1.4, y + 1.4, 'Enamel', (.60, .66, .63)) for y in (a + 6, mid, b - 6)]
    for z in (c, d - 2.6): m.box((x + 1, a, z), (x + 9, b, z + 2.6), 'Steel', ALU, .3, along=1); [m.box((x + q, a, z + (2.6 if z == c else -.5)), (x + q + .7, b, z + (3.2 if z == c else 0)), 'Steel', ALU, .1) for q in (1.6, 4.6, 7.6)]
    for y0, y1, xx in ((a + 1, mid + 5, x + 3.3), (mid - 31, b - 36, x + 6.3)):      # two panes that slide; the second has been pushed open
        m.box((xx - .3, y0, c + 3), (xx + .3, y1, d - 3), 'Glass', bevel=0); [m.box((xx - .9, y - 1.1, c + 2.6), (xx + .9, y + 1.1, d - 2.4), 'Steel', ALU, .3, along=2) for y in (y0 + 1.1, y1 - 1.1)]; m.at((xx - .8, y1 - 9 if xx < x + 5 else y1 - 9, 148), (0, -90, 0)); m.lathe([[3, -.3], [3.4, .2], [2.6, .3], [2.4, -.2], [.1, -.2]], 'Chrome', seg=20); m.at()
    m.box((x - 2.6, a + 6, d + 9), (x, b - 6, d + 9 + 26), 'Enamel', SEA, .6, along=1); back(m, x - 2.8, a + 8, d + 10.6, 164, 22.8 + 0, 'reception')
    m.box((x + 2.2, a + 16, 160), (x + 2.6, a + 60, 174.6), 'Plain', PALE, 0); back(m, x + 2.05, a + 16, 160, 44, 14.6, 'please')
    o = Model('Clinic_OnHatch'); z = c + .05        # the list, a pen on a chain, a plant, a bell
    lying(o, x - 18, 150, z + .75, 21, 28.4, 'signin', 6); o.at((x - 18, 150, z), (0, 0, 6)); o.box((-15.4, -11.6, 0), (15.4, 11.6, .6), 'Pine', (.40, .27, .16), .15); o.at(); o.tube([(x - 24, 172, z + .5), (x - 11, 167, z + .6)], .42, 'Plain', DARK, seg=7); [o.ball((x - 11 + 1.1 * i + .6 * math.sin(i), 167 + 1.4 * math.sin(i * .7) + .7 * i, z + .3), .28, 'Chrome', seg=5, rings=4) for i in range(16)]
    o.at((x - 17, 262, c)); o.lathe([[5, 0], [6.4, .6], [7.6, 9], [7.8, 10], [7.2, 10], [6.6, 8.6], [.1, 8.4]], 'Plain', WHITE, seg=22, cap=False); q = random.Random(3)
    for i in range(15): t, l = i * .419 * 2.4, q.uniform(12, 24); o.sheet(lambda u, v: ((l * (.55 * v + .25 * v * v)) * math.cos(t) - (u - .5) * 3.4 * math.sin(math.pi * min(1, .1 + v * .9)) * math.sin(t), (l * (.55 * v + .25 * v * v)) * math.sin(t) + (u - .5) * 3.4 * math.sin(math.pi * min(1, .1 + v * .9)) * math.cos(t), 8 + l * (1.0 * v - .75 * v * v) + 1.0 * abs(u - .5)), 2, 7, 'Plain', tuple(c * q.uniform(.7, 1.3) for c in (.06, .16, .08)), size=(3, l), two=True)
    o.at((x - 14, 208, c)); o.lathe([[4, 0], [4.3, .5], [4.2, 1.2], [3.8, 1.6], [3.4, 3.4], [1.9, 5.2], [.5, 5.7], [.5, 6.6], [.9, 7.2], [.1, 7.8]], 'Chrome', seg=22); o.at()
    # the office: a desk, a dead screen, a phone with its receiver lying, shelves of folders
    f = Model('Clinic_Office'); f.box((x + 14, a - 40, 70), (x + 74, W - 2, 73.4), 'Formica', (.80, .84, .78), .8, along=1); f.box((x + 15, 60, 0), (x + 72, 64, 70), 'Enamel', (.55, .60, .58), .4)
    f.box((x + 246, 60, 0), (x + 268, W, 6), 'Plain', DARK, .1)
    for i in range(6): z = 6 + 38 * i; f.box((x + 240, 58, z), (x + 270, W, z + 2.4), 'Enamel', (.56, .62, .60), .3, along=1)
    for i in range(5):
        z = 8.6 + 38 * i
        for j in range(3): y0 = 62 + 106 * j; yy = y0 + (100 if (i + j) % 4 else 66); f.box((x + 246.4, y0, z), (x + 266, yy, z + 29), 'Plain', (.60, .58, .47), 0); u0, v0, u1, v1 = SPOT['tabs']; f.card([(x + 246, y0, z), (x + 246, yy, z), (x + 246, yy, z + 29), (x + 246, y0, z + 29)], 'Clinic', (u0, v0, u0 + (u1 - u0) * (yy - y0) / 100, v1))
        [f.box((x + 241, y - .8, z - 2), (x + 270, y + .8, z + 36), 'Enamel', (.56, .62, .60), .2) for y in (58.8, 165, 271, W - 1)]
    f.at((x + 50, 226, 73.4), (0, 0, 24)); f.box((-9, -13, 0), (9, 13, 1.4), 'Plain', DARK, .5); f.box((-1.4, -3, 1), (1.4, 3, 14), 'Plain', DARK, .5); f.box((-2.4, -26, 11), (1.4, 26, 44), 'Plain', DARK, .8); f.box((1.3, -24.6, 12.6), (1.6, 24.6, 42.6), 'Glass', bevel=0)
    f.at((x + 40, 156, 73.4), (0, 0, 172)); f.box((-11, -9, 0), (11, 9, 5), 'Plain', DARK, 1.2); CP(f, [(-6, -1, 5.1), (6, -1, 5.1), (6, 8, 5.1), (-6, 8, 5.1)][::-1], 'keys'); f.at(); f.tube(curve([(x + 30, 178, 75), (x + 32, 184, 77.4), (x + 35, 192, 77.4), (x + 37, 198, 75)], 4), 1.7, 'Plain', DARK, seg=10); f.at((x + 58, 184, 73.4)); f.lathe([[3.4, 0], [4, .4], [4.2, 8.6], [4, 8.8], [3.7, 1], [.1, .9]], 'Plain', (.16, .32, .33), seg=20, cap=False); f.at()
    f.at((x + 116, 196, 0), (0, 0, 205)); f.lathe([[4, 6], [3, 8], [2.4, 42]], 'Chrome', seg=12); [f.tube([(0, 0, 8), (27 * math.cos(q), 27 * math.sin(q), 5), (27 * math.cos(q), 27 * math.sin(q), 1)], [2, 1.7, 2.2], 'Plain', DARK, seg=8) for q in np.arange(5) * 1.2566]; f.box((-22, -22, 42), (22, 22, 49), 'Wool', (.12, .22, .23), 3, seg=3); f.box((-27, -20, 58), (-21, 20, 96), 'Wool', (.12, .22, .23), 3, seg=3); f.box((-28, -3, 44), (-25, 3, 62), 'Plain', DARK, .6); f.at()

# ---------------------------------------------------------------- the exam room
def exam():
    """The couch under its paper; somebody lay on it, and the paper went with them."""
    m = Model('Clinic_Couch'); x0, x1, y0, y1 = 862, 1036, -136, -74; t = (.16, .33, .34)
    m.box((x0 + 6, y0 + 5, 8), (x1 - 6, y1 - 5, 58), 'Enamel', (.62, .68, .66), 1.4, seg=3, along=2); m.box((x0 + 10, y0 + 8, 0), (x1 - 10, y1 - 8, 8), 'Plain', DARK, .3)
    for i in range(3): a = x0 + 9 + i * 52; m.box((a, y1 - 5.4, 12), (a + 49, y1 - 3.6, 54), 'Enamel', (.66, .72, .70), .6); m.box((a + 18, y1 - 3.8, 46), (a + 31, y1 - 2.4, 48.4), 'Chrome', bevel=.4)
    m.box((x0, y0, 58), (x0 + 112, y1, 68), 'Plain', t, 3, seg=4); m.at((x0 + 112, 0, 63), (0, -24, 0)); m.box((0, y0, -5), (64, y1, 5), 'Plain', t, 3, seg=4); m.at()
    top = lambda x: 68.3 if x < x0 + 111 else 68.3 + (x - x0 - 111) * math.tan(math.radians(24)); r = random.Random(4)
    def pap(u, v):       # crumpled where a back and two heels lay
        x, y = x0 - 1 + (x1 - x0 - 6) * u, y0 + 6 + 50 * v + 2 * math.sin(4 * u); q = math.exp(-((x - x0 - 96) / 26) ** 2 - ((v - .5) / .3) ** 2) + .7 * math.exp(-((x - x0 - 20) / 9) ** 2); return (x, y, top(x) + .3 + (.6 + 1.0 * q) * abs(math.sin(23 * u + 3 * math.sin(7 * v)) * math.sin(9 * v + 11 * u)) + .5 * abs(math.sin(41 * u + 9 * v)) * q)
    m.sheet(pap, 90, 24, 'Plain', (.80, .84, .82), size=(170, 50), smooth=False, two=True)
    m.sheet(lambda u, v: (x0 - 1.2 - 3.4 * math.sin(math.pi * min(1, u * 1.3)) - 34 * max(0, u - .55) ** 1.2 * 1.5 + .6 * math.sin(11 * v + 5 * u), y0 + 6 + 50 * v - 9 * u + 3 * u * math.sin(5 * v), max(.5 + .8 * abs(math.sin(9 * u + 4 * v)), 68.4 - 106 * u) + (.9 * abs(math.sin(8 * v + 3 * u)) if u > .6 else 0)), 40, 18, 'Plain', (.80, .84, .82), size=(120, 50), smooth=False, two=True)
    m.tube([(x1 - 3, y0 + 4, 97), (x1 - 3, y1 - 4, 97)], 5, 'Plain', (.78, .82, .80), seg=16); m.tube([(x1 - 3, y0, 97), (x1 - 3, y1, 97)], .8, 'Chrome', seg=8)
    n = Model('Clinic_ExamLamp'); lx, ly = 988, -168        # on a foot with wheels, bent over the couch, still on
    for q in np.arange(5) * 1.2566: n.tube([(lx, ly, 9), (lx + 25 * math.cos(q), ly + 25 * math.sin(q), 5)], [1.8, 1.3], 'Steel', ALU, seg=8); n.ball((lx + 25 * math.cos(q), ly + 25 * math.sin(q), 2.4), 2.4, 'Plain', DARK, seg=10, rings=8)
    n.tube([(lx, ly, 8), (lx, ly, 150)], 1.5, 'Chrome', seg=10); n.tube(curve([(lx, ly, 150), (lx, ly + 2, 176), (lx - 6, ly + 20, 190), (lx - 16, ly + 44, 186), (lx - 20, ly + 56, 176)], 6), .9, 'Chrome', seg=8)
    n.at((lx - 21, ly + 58, 173), (14, 8, 0)); n.lathe([[14, -11], [14.3, -10.6], [13.6, -6], [9, -1], [4, 2.6], [2.4, 5], [.1, 5.2]], 'Enamel', (.66, .72, .70), seg=30, cap=False); n.lathe([[13.4, -10.4], [12.6, -6], [8, -2], [.1, -.6]], 'Plain', WHITE, seg=30, cap=False); n.lathe([[.1, -8.6], [9, -8.2], [9.4, -7], [.1, -6.4]], 'ClinicLamp', seg=24, cap=False); n.at()
    c = Model('Clinic_ExamThings'); c.box((1070 - 42, -249, 0), (1069, -150, 86), 'Enamel', (.62, .68, .66), .8, along=2); c.box((1070 - 45, -250, 86), (1070, -148, 89.4), 'Formica', (.84, .88, .82), .9, along=1); [c.box((1070 - 43.6, -247 + 48.6 * i, 5), (1070 - 41.8, -200 + 48.6 * i, 83), 'Enamel', (.66, .72, .70), .6) for i in range(2)]; c.tube(curve([(1062, -200, 89), (1062, -200, 112), (1054, -200, 118), (1046, -200, 112)], 5), 1.1, 'Chrome', seg=10)
    for i in range(4): c.at((1052, -168 + 9.6 * i - 60, 89.4)); c.lathe([[3.8, 0], [4, .4], [4, 11], [3.4, 11.6]], 'Glass', seg=18); c.lathe([[3.4, .6], [3.4, 6 + i]], 'Snow', (.8, .82, .8), seg=12); c.lathe([[4.2, 11.6], [4.2, 13.4], [.8, 13.8], [1, 15.4], [.1, 15.8]], 'Chrome', seg=18); c.at()
    c.box((1050, -246, 142), (1069.6, -80, 200), 'Enamel', (.62, .68, .66), .6, along=2); [c.box((1048.4, -244 + 55 * i, 144), (1050.2, -191 + 55 * i, 198), 'Enamel', (.66, .72, .70), .5) for i in range(3)]; back(c, 1069.7, -40, 120, 46, 66, 'ear')

# ---------------------------------------------------------------- the children's corner
def children():
    m = Model('Clinic_Beads'); m.box((-19, -13, 0), (19, 13, 2.4), 'Pine', BIRCH, .8, seg=3, along=0); r = random.Random(6); C = [(.45, .07, .05), (.06, .18, .40), (.55, .36, .05), (.08, .28, .12), (.30, .10, .30)]
    W_ = [[(-15, -8, 2), (-14, -8, 18), (-6, -4, 31), (2, -8, 14), (8, -8, 27), (15, -8, 18), (15.4, -8, 2)], [(-15, 0, 2), (-15, 0, 24), (-8, 5, 30), (-6, -3, 18), (0, -5, 12), (5, 4, 20), (1, 6, 32), (9, 1, 34), (15, 0, 18), (15, 0, 2)], [(-15, 8, 2), (-14, 9, 13), (-7, 8, 21), (-1, 9, 9), (5, 9, 9), (9, 9, 22), (15, 9, 15), (15, 8, 2)]]
    for k, P_ in enumerate(W_):
        Q = curve(P_, 9); m.tube(Q, .38, 'Enamel', C[(k * 2) % 5], seg=6)
        for i in range(9): j = 3 + i * 2 if k != 1 else len(Q) - 4 - 2 * i; q = Q[j]; m.ball(q, 1.35 if i % 3 else 1.7, 'Plain', C[(i + k) % 5], seg=10, rings=7)      # on the middle wire they all hang at the end, pushed there one by one
    m = Model('Clinic_LowTable'); m.box((-44, -32, 45), (44, 32, 48), 'Pine', BIRCH, 1.2, seg=3, along=0); [m.at((x, y, 0)).lathe([[1.8, 0], [2.6, 45]], 'Enamel', c, seg=12) for x, y, c in ((-38, -26, C[0]), (38, -26, C[1]), (38, 26, C[2]), (-38, 26, C[3]))]; m.at(); m.box((-40, -28, 40), (40, 28, 45), 'Pine', tuple(.8 * c for c in BIRCH), .4)
    lying(m, -20, 12, 48.2, 36, 26, 'draw0', 160); lying(m, -22, -14, 48.3, 34, 25.6, 'draw1', 196); [m.tube([(x, y, 48.6), (x + 7 * math.cos(a), y + 7 * math.sin(a), 48.6)], [.5, .42], 'Plain', c, seg=6) for x, y, a, c in ((-2, 4, .4, C[1]), (0, -6, 2.2, C[1]), (4, 18, 4, C[1]), (-34, -26, 1, C[0]))]
    for k, t in enumerate(((.45, .10, .07), (.07, .20, .38))):
        c = Model('Clinic_Small%d' % k); c.box((-14, -14, 26), (14, 14, 28.4), 'Pine', BIRCH, 1, seg=3); [c.tube([(x * .86, y * .86, 26), (x, y, 0)], [1.5, 1.2], 'Enamel', t, seg=8) for x in (-13, 13) for y in (-12, 12)]; [c.tube([(-12.4, y, 27), (-16, y, 54)], 1.2, 'Enamel', t, seg=8) for y in (-10, 10)]; c.box((-17, -14, 44), (-14.6, 14, 55), 'Pine', BIRCH, .9, seg=3); c.box((-15.6, -14, 34), (-13.6, 14, 38), 'Pine', BIRCH, .7)
    b = Model('Clinic_Blocks')         # a line of blocks, laid out by size, that leads away from the table
    for i in range(9): s = 7.4 - .55 * i; b.at((-i * 13, 3 * math.sin(i * .9), 0), (0, 0, 8 * math.sin(i * 2.3))); b.box((-s / 2, -s / 2, .1), (s / 2, s / 2, s), 'Pine', tuple(1.6 * c + .08 for c in C[i % 5]), .5)
    b.at(); g = Model('Clinic_Mat')
    for i in range(3):
        for j in range(3): g.box((-90 + 60 * i, -90 + 60 * j, .1), (-30.6 + 60 * i, -30.6 + 60 * j, 1.3), 'Wool', ((.16, .30, .31), (.34, .38, .34), (.11, .20, .26))[(i + 2 * j) % 3], .4)

def walls():
    m = Model('Clinic_Walls')
    def frame(s, x, z, w, h, k): y = s * W; m.box((x - w / 2 - 1.6, y, z - 1.6), (x + w / 2 + 1.6, y - s * 1.6, z + h + 1.6), 'Steel', ALU, .4); side(m, s, x, z, w, h, k, y - s * 1.75)
    frame(-1, 252, 128, 44, 63.6, 'hands'); frame(-1, 412, 126, 46, 66.4, 'hear'); frame(-1, 574, 128, 44, 63.6, 'ear'); side(m, -1, 340, 142, 34, 21.4, 'seat', -W + .3); side(m, -1, 496, 136, 34, 22.6, 'pain', -W + .3)
    side(m, 1, 520, 112, 32, 23.4, 'draw2', W - .3); side(m, 1, 474, 120, 28, 20.2, 'draw0', W - .32); side(m, 1, 610, 118, 30, 22.6, 'draw1', W - .3); side(m, 1, 690, 130, 28, 35.4, 'calendar', W - .3)
    m.box((L - .8, 40, 108), (L, 82, 175.4), 'Plain', PALE, .1); back(m, L - .95, 40.6, 108.4, 41, 65.6, 'eye'); m.box((L - 1.6, 39, 174.4), (L, 83, 176.6), 'Steel', ALU, .3); m.box((L - 3.9, 311, 51), (L, 335, 193.6), 'Pine', BIRCH, .3, along=2); back(m, L - 4.1, 312, 52, 22, 140.8, 'height'); m.box((L - 3, 120 - 90, 215), (L, 120 - 38, 236), 'Plain', DARK, .5); back(m, L - 3.15, 33, 216.6, 46, 18, 'number') 
    for x in (380, 640): m.box((x - 2.4, W - .8, 28), (x + 2.4, W, 38), 'Plain', PALE, .2)
    m.box((0, -52, 120), (.7, -44, 132), 'Plain', PALE, .2); m.box((.6, -49, 124), (1.6, -47, 128), 'Plain', PALE, .15); CP(m, [(.3, 34, 136), (.3, 0, 136), (.3, 0, 159.4), (.3, 34, 159.4)], 'hours')
    # a small table between the chairs, with magazines that all lie closed, edge to edge
    t = Model('Clinic_Side'); t.box((-24, -24, 40), (24, 24, 43), 'Pine', BIRCH, 1, seg=3); [t.tube([(x, y, 0), (x, y, 40)], 1.2, 'Chrome', seg=8) for x in (-20, 20) for y in (-20, 20)]; t.tube([(-20, -20, 14), (20, -20, 14), (20, 20, 14), (-20, 20, 14)], .8, 'Chrome', seg=6, closed=True)
    for i, (x, y) in enumerate(((-11, -9), (-11, 9), (11, -9), (11, 9))): z = 43.1; t.box((x - 10.4, y - 7.8, z), (x + 10.4, y + 7.8, z + .6), 'Plain', (.5, .52, .5), .05); lying(t, x, y, z + .7, 15.4, 20.6, 'mag%d' % i, 180)
    c = Model('Clinic_Clock'); c.at((0, 0, 0), (0, -90, 0)); c.lathe([[15, 0], [16, .6], [16, 3], [15, 4], [14.4, 3.2]], 'Plain', DARK, seg=36); c.lathe([[14.6, 3.1], [.1, 3.1]], 'Plain', WHITE, seg=36, cap=False); [c.box((12 * math.cos(q) - .5, 12 * math.sin(q) - .5, 3.1), (12 * math.cos(q) + .5, 12 * math.sin(q) + .5, 3.35), 'Plain', DARK, 0) for q in np.arange(12) * math.pi / 6]; c.at()
    for q, l, w in ((4 * 30 + 5, 7.6, .55), (10 * 6, 11.4, .4)): q = math.radians(q); d = (math.sin(q), math.cos(q)); c.tube([(-3.8, -d[0] * 2, -d[1] * 2), (-3.8, d[0] * l, d[1] * l)], w, 'Plain', DARK, seg=6)      # ten past four, as on the list

def floor_():
    m = blown('Clinic_Blown', DOOR[0] + 4, DOOR[1] - 4, 105, x0=1, seed=6, high=.85); n = Model('Clinic_MatDoor'); n.box((14, -164, .1), (78, -76, 1.0), 'Plain', DARK, .3); [n.box((15.5 + 4.2 * i, -162, .9), (17.6 + 4.2 * i, -78, 1.6), 'Wool', (.05, .06, .06), .2, seg=1) for i in range(15)]
    d = Model('Clinic_Dirt')
    for i, (x, y, w, k, q) in enumerate(((130, -120, 170, 'dirtA', 20), (240, -130, 160, 'dirtB', 80), (420, -90, 150, 'dirtA', 140), (640, 120, 170, 'dirtB', 10), (700, -30, 120, 'dirtA', 60), (440, -300, 150, 'dirtB', 200))): lying(d, x, y, .12 + .02 * i, w, w, k, q % 24 - 12 + 180 * (i % 2))
    r = random.Random(5); steps(d, 'Clinic', SPOT['foot'], [(905, -56), (840, -36), (770, -40), (716, -110), (706, -190), (716, -236)], r, gap=66, z=.34, size=(9.4, 23)); steps(d, 'Clinic', SPOT['foot'], [(690, -270), (650, -210), (660, -110), (720, -10), (800, -14), (880, -50)], r, gap=66, z=.34, size=(9.4, 23)); steps(d, 'Clinic', SPOT['step'], [(110, -110), (240, -90), (380, 0), (560, 110), (690, 170)], r, gap=78, z=.40, size=(11, 28))
    w = Model('Clinic_Puddle'); k = [r.uniform(0, 6.3) for _ in range(4)]
    for x, y, a, b in ((716, -262, 26, 34), (694, -214, 9, 12), (884, -52, 18, 14)): o = [(x + a * math.cos(t) * (1 + .16 * math.sin(3 * t + k[0]) + .12 * math.sin(5 * t + k[1])), y + b * math.sin(t) * (1 + .16 * math.sin(3 * t + k[2]) + .1 * math.sin(4 * t + k[3])), .22) for t in np.linspace(0, 6.2832, 31)[:-1]]; w.add(o, [list(range(30))], 'Glass'); w.add([(p, q, .16) for p, q, _ in o], [list(range(30))], 'Lino', tuple(.55 * c for c in FLOOR), shift=(0, .1))

ROW = [(296, 0, 'Clinic_Chair', None, 'A'), (354, 1, 'Clinic_ChairB', 0, None), (412, -2, 'Clinic_Chair', 1, 'B'), (470, 2, 'Clinic_Chair', 2, 'C'), (586, -1, 'Clinic_ChairB', 3, 'D'), (644, 3, 'Clinic_Chair', None, None)]
def build():
    shell(); windows(); doors(); tank(); chairs(); coat_left(); shoes(); reception(); exam(); children(); walls(); floor_(); radiator('Clinic_Radiator')
    nx = math.ceil(L / 61); ny = math.ceil(2 * W / 61); X, D = L / nx, 2 * W / ny; dead = [(3, 3), (3, 9), (9, 3), (9, 9)]; ceiling('Clinic_Ceiling', L, W, H, holes=[(i + k, j) for i, j in dead for k in (0, 1)], gone=((6, 6),), wet=((6, 5), (7, 6)), seed=4, dirt=1.1); troffer('Clinic_Troffer', w=2 * X - 2, d=D - 2); troffer('Clinic_TrofferB', hang=True, w=2 * X - 2, d=D - 2)
    for n in ('Shell', 'Frames', 'Glass', 'Frost', 'SillSnow', 'Hatch', 'OnHatch', 'Office', 'Couch', 'ExamLamp', 'ExamThings', 'Walls', 'Blown', 'MatDoor', 'Dirt', 'Puddle', 'Ceiling'): place('Clinic_' + n)
    for k, (i, j) in enumerate(dead): place('Clinic_Troffer' + ('B' if k == 3 else ''), ((i + 1) * X, -W + (j + .5) * D, H), 0, 'ceiling_lamp%d' % (k + 1))
    place('Clinic_Door', (-7, DOOR[0] + 1.2, 0), 0, 'front_door'); place('Clinic_ExamDoor', (L + T - 2.5, EXAM[1] - 1.4, 0), 72, 'exam_door'); place('Clinic_Tank', (TX + 3, TY, 0), 0, 'fish_tank'); place('Clinic_Net', (TX - 14, TY + 52, 148.4), -60, 'net'); place('Clinic_Food', (TX - 4, TY - 34, 146.5), 20)
    for i, (x, a, name, form, sh) in enumerate(ROW):
        y = -W + 40; place(name, (x, y, 0), 90 + a, 'chair%d' % (i + 1))
        if form is not None: place('Clinic_Form%d' % form, (x + 2 - 3 * (i % 2), y + 5, 47.6), 90 + (i * 37 % 34) - 17, 'form%d' % (form + 1))
        if sh: place('Clinic_Shoes' + sh, (x + (i * 5 % 4) - 1, y + (18 if i % 2 else 21), 0), math.degrees(math.atan2(-24 - y, L - x)), 'shoes%d' % (i + 1))
    place('Clinic_Coat', (296, -W + 40, 0), 90, 'coat'); place('Clinic_Side', (528, -W + 34, 0), 90)
    place('Clinic_ChairB', (330, W - 42, 0), -88, 'chair7'); place('Clinic_Chair', (390, W - 40, 0), -93, 'chair8'); place('Clinic_Form4', (331, W - 47, 47.6), -80, 'form5'); place('Clinic_Form5', (392, W - 45, 47.6), -104, 'form6')
    place('Clinic_Mat', (580, 270, 0), 0); place('Clinic_LowTable', (588, 288, 1.3), 4); place('Clinic_Beads', (606, 284, 49.4), 24, 'bead_maze'); place('Clinic_Small0', (520, 262, 1.3), 14, 'small_chair1'); place('Clinic_Small1', (596, 226, 1.3), 96, 'small_chair2'); place('Clinic_Blocks', (690, 196, 1.3), 128, 'blocks'); place('Clinic_Clock', (L - .1, -112, 226), 0, 'clock')
    place('Clinic_Radiator', (2, 140, 0))

TANK, SOFT, COLD, LAMP = (.78, 1, .95), (.84, 1, .97), (.42, .60, 1), (.78, .91, 1)
GAME_LIGHTS = [light((TX - 34, TY, 128), 23, 620, TANK, .4, flicker=.12), light((TX - 6, TY, 138), 50, 700, TANK, .4, True, to=(500, -190, 0), cone=62, flicker=.10), light((966, -108, 160), 70, 420, LAMP, .4, True, to=(950, -104, 40), cone=58), light((930, -70, 150), 46, 900, LAMP, .5, True, to=(420, 90, 20), cone=30), light((310, -60, 200), 6.5, 420, SOFT, .05), light((140, -140, 205), 6, 380, SOFT, .05),
               light((-150, 140, 250), 70, 1000, COLD, .5, True, to=(330, 200, 0), cone=32), light((600, 230, 220), 7, 420, SOFT, .05), light((900, 220, 200), 5, 300, SOFT, .05)]
STAGE = {'on': True, 'origin': [0, 710000, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-620, -520], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [206, -170],
         'spots': [{'at': p} for p in ([176, -8], [142, -282], [262, -226], [94, -56], [100, -172], [152, -86], [44, -222], [52, -310])],
         'shots': [{'from': [34, 338, 156], 'look': [780, -142, 156], 'fov': 68}, {'from': [520, -150, 146], 'look': [404, -372, 70], 'fov': 62}, {'from': [446, -36, 150], 'look': [130, -140, 146], 'fov': 66}, {'from': [270, 80, 154], 'look': [800, -160, 144], 'fov': 62}],
         'trees': {'seed': 73, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-914, -1294, 1984, 1294]], 'clear': []}, 'dry': [[-14, -394, -20, 1084, 394, 330]], 'sound': {'wind': .35}}
EXTRA = [((424, -128), 176, None)]
SHOTS = {'near_tank': ((640, -200, 140), (775, -250, 112), 66, .5), 'near_form': ((430, -250, 130), (412, -345, 46), 60, .8), 'near_coat': ((380, -200, 140), (296, -350, 50), 60, .8), 'near_beads': ((500, 170, 120), (600, 290, 44), 62, .9), 'near_hatch': ((620, 160, 150), (810, 200, 140), 70, .8), 'near_wall': ((600, 10, 150), (800, 60, 140), 62, .7),
         'exam': ((790, -20, 150), (960, -110, 80), 74, .4), 'near_door': ((360, -120, 150), (0, -110, 120), 70, 1.0), 'right': ((330, -100, 150), (560, 380, 110), 80, .9), 'ceil': ((100, 0, 130), (600, 0, 270), 74, 1.2), 'left': ((420, 120, 160), (460, -380, 90), 84, .9)}
run(globals())
