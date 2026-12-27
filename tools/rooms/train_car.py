"""What people brought into the coach of the train, and live with. The coach itself (/Game/Vehicles/Train/SM_Train_Coach, made in tools/vehicles/train.py) is only named here (COACH): it is neither built nor exported.
z 0 is the top of the rails, x along the train, centimetres: inside x -1037 to 1037, y -138 to 138, floor 129, windows 13 a side; the seats all look to +x, their rows are 129 apart. It is lived in from x 0 to the end at +x.
python train_car.py look cam0,near_stove [small]     python train_car.py drape Car_BedA (the bedding anew)     python export_stop.py train_car
For pictures the coach comes from the .blend named in COACH_BLEND, made once from train.py."""
import subprocess
from stopkit import *
kit.PRINTS = PRINTS = tuple(dict.fromkeys((*kit.PRINTS, 'Car')))
import cottage, motel, school_gym
from library import cushion
from farmhouse import shade, kettle, split, boots
from train_car_signs import SPOT
kit.GLOW.clear()
NAME, EVENTS, OUT = 'train_car', [], (-1080, -160, 1080, 160)
COACH = '/Game/Vehicles/Train/SM_Train_Coach'
OTHERS = [{'shape': 'model', 'mesh': COACH, 'at': [0, 0, 0]}]          # models of other workshops that belong in the set
GLOWS = {'CarEmber': ((1.0, .22, .03), 9.0), 'CarBulbW': ((1.0, .66, .30), 9.0), 'CarBulbR': ((1.0, .07, .03), 7.0), 'CarBulbB': ((.10, .28, 1.0), 7.0), 'CarBulbG': ((.10, .85, .20), 5.0)}
F, W, SEAT = 129, 137.6, 180                    # floor, face of the lining, top of the seats
XS = [-740 + 129 * i for i in range(12)]; XW = [-785 + 129 * i for i in range(13)]            # middle of every seat, of every window
RAIL = ((100, 308), (118, 305))                 # the two tubes of the rack: y, z
DARK, IRON, BRASS, CARD = (.022, .021, .022), (.055, .052, .050), (.74, .53, .25), (.92, .88, .82)
def CP(m, c, k): m.card(c, 'Car', SPOT[k])
def onside(m, s, x, z, w, h, k, off=.3, y=None): y = s * (W - off) if y is None else y; a, b = (x - w / 2, x + w / 2) if s < 0 else (x + w / 2, x - w / 2); CP(m, [(a, y, z - h / 2), (b, y, z - h / 2), (b, y, z + h / 2), (a, y, z + h / 2)], k)       # on a side wall, read from the aisle
def lying(m, x, y, z, w, h, k, yaw=0): c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda a, b: (x + a * c - b * s, y + a * s + b * c, z); CP(m, [q(-h / 2, -w / 2), q(-h / 2, w / 2), q(h / 2, w / 2), q(h / 2, -w / 2)], k)

def patched(m, f, nu, nv, tint, reps=1):
    """The patchwork over a surface f(u, v), the picture laid reps times each way."""
    u0, v0, u1, v1 = SPOT['patch']
    for a in range(reps):
        for b in range(reps):
            n, k = nu // reps, nv // reps; V = [f((a + i / n) / reps, (b + j / k) / reps) for j in range(k + 1) for i in range(n + 1)]; m.add(V, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(k) for i in range(n)], 'Car', tint, uv=[[(u0 + (u1 - u0) * (i + p) / n, v0 + (v1 - v0) * (j + q) / k) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(k) for i in range(n)], smooth=True)

# ---------------------------------------------------------------- bedding: real cloth that fell on a bench made longer
def under(name):
    """Zero is the floor under the middle of a seat on the right (y > 0, the aisle at -y); between this seat and the back of the next lie boxes and a board."""
    m = Model('Under'); P_ = 'Plain'; m.box((-23, -50, 0), (87, 50, 54), P_, bevel=5, seg=3); m.box((-37, -51, 40), (-26, 51, 116), P_, bevel=4, seg=3); m.box((90, -51, 40), (101, 51, 112), P_, bevel=4, seg=3)
    if name == 'Car_BedA': m.ball((30, 6, 54), (26, 20, 11), P_); m.ball((62, -20, 54), (17, 15, 8), P_); return m, (112, 138), (36, -12), 4, 3.5
    m.ball((40, 14, 55), (34, 13, 10), P_); m.ball((14, -16, 54), (12, 20, 7), P_); return m, (108, 132), (38, -16), -7, 3.5
BEDS = ('Car_BedA', 'Car_BedB')
def drapes():
    os.makedirs(WORK + 'cloth', exist_ok=True)
    for n in BEDS:
        if not os.path.exists(WORK + 'cloth/%s.npy' % n): subprocess.run([sys.executable, os.path.abspath(__file__), 'drape', n], check=True)

def beds():
    r = random.Random(5); hard = [(.30, .20, .13), (.16, .19, .23), (.33, .27, .18), (.20, .10, .09)]
    for k, (key, s, mat, t, t2) in enumerate((('Car_BedA', 1, 'Plaid', (.60, .70, .78), (.10, .03, .03)), ('Car_BedB', -1, 'Wool', (.10, .17, .27), (.40, .36, .28)), ('Car_BedB', 1, 'Quilt', (.62, .50, .40), (.30, .20, .16)), ('Car_BedA', -1, 'Wool', (.34, .21, .10), (.14, .09, .05)))):
        m = Model('Car_Bed%d' % k); Y = lambda y: s * y
        for i, (x0, x1, h) in enumerate(((29, 57, 41), (60, 87, 40))):         # what fills the gap: a crate, a case on its side
            y0, y1 = -44 + r.uniform(-3, 3), 44
            if (i + k) % 2: m.box((x0, Y(y0), .4), (x1, Y(y1), h), 'Plain', hard[k], 2.2, seg=3); [m.box((x0 + 5 + 14 * j, Y(y0 - .8), 2), (x0 + 8 + 14 * j, Y(y0 + .4), h + .5), 'Plain', tuple(.4 * q for q in hard[k]), .4) for j in (0, 1)]; m.tube(curve([((x0 + x1) / 2 - 6, Y(y0), 26), ((x0 + x1) / 2 - 5, Y(y0 - 3.4), 24), ((x0 + x1) / 2 + 5, Y(y0 - 3.4), 24), ((x0 + x1) / 2 + 6, Y(y0), 26)], 3), .9, 'Plain', DARK, seg=7)
            else: m.box((x0, Y(y0), .3), (x1, Y(y1), h), 'Carton', CARD, .8); m.box((x0 + 11, Y(y0 - .3), 1), (x0 + 16.4, Y(y1), h + .15), 'Plain', (.42, .30, .17), .1)
        for y0 in (-47, -15, 17): m.box((27.5, Y(y0), 41.4), (88, Y(y0 + 30.6), 43.6), 'Pine', tuple(q * r.uniform(.6, .85) for q in (1, .86, .68)), .4, along=0)
        m.sheet(lambda u, v: (26 + 62 * u, Y(-47 + 94 * v), 43.8 + 6.2 * min(1, 9 * u, 9 * (1 - u), 7 * v, 7 * (1 - v)) ** .5 + .4 * math.sin(11 * u + 5 * v)), 12, 14, 'Canvas', (.44, .46, .42), size=(60, 94))
        G_ = cottage.finer(np.load(WORK + 'cloth/%s.npy' % key), 1.25, 3); G_[..., 1] *= s; G_[..., 2] = np.maximum(G_[..., 2] - 1.2, 1); nv, nu = G_.shape[0] - 1, G_.shape[1] - 1; f = lambda u, v: tuple(G_[int(round(v * nv)), int(round(u * nu))]); n0 = len(m.bm.faces); patched(m, f, nu, nv, t) if mat == 'Quilt' else m.sheet(f, nu, nv, mat, t, size=(112, 138)); shade(m, n0, lambda x, y, z: .62 + .38 * min(1, max(0, z - 14) / 40))
        m.tube([f(i / nu, 0) for i in range(nu)] + [f(1, j / nv) for j in range(nv)] + [f(1 - i / nu, 1) for i in range(nu)] + [f(0, 1 - j / nv) for j in range(nv)], .5, 'Wool', t2, seg=5, closed=True)
        school_gym.pillow(m, (-8 if k % 2 else -4, Y(24 if k < 2 else 16), 53.4 if k % 3 else 56), 90 * 0 + s * (74 + 7 * k), ((.62, .60, .54), (.52, .30, .26), (.38, .46, .52), (.60, .55, .40))[k], 2.6, k)

# ---------------------------------------------------------------- the windows
def curtain(name, mat, tint, seed, w=116, h=106, nails=5, hem=None, foil=False, drop=0.):
    """Pinned along its top; it sags between the nails and its folds start at them. Zero: middle of its top on the wall; the room is at -y (right side of the coach)."""
    m = Model(name); q = np.random.default_rng(seed); at = np.linspace(-.5, .5, nails) + np.r_[0, q.uniform(-.05, .05, nails - 2), 0]; ph = q.uniform(0, 6.3, 6); lift = q.uniform(-1.6, 1.6, nails); lift[-1] -= drop
    def f(u, v):
        x = u - .5; i = min(nails - 2, max(0, int(np.searchsorted(at, x) - 1))); t = (x - at[i]) / (at[i + 1] - at[i]); d = min(t, 1 - t); sag = 5.4 * (1 - (2 * t - 1) ** 2) * (1 - .55 * v); z = lift[i] + (lift[i + 1] - lift[i]) * t - sag - h * v * (1 + .012 * math.sin(5 * x + ph[0]))
        deep = 1.0 + (1 + 1.7 * math.sin(3 * x + ph[1]) ** 2) * (.35 + .9 * v) * (.5 + .5 * math.cos(2 * math.pi * t)) * 1.5 + 1.5 * v * (1 + math.sin(21 * x + 2 * math.sin(3 * v) + ph[2])) + (.9 * (1 + math.sin(34 * (z / h) + 12 * abs(d) + ph[3])) * (1 - v) * d * 2)
        if foil: deep += 1.0 * abs(math.sin(31 * x + 19 * v + ph[4])) + .8 * abs(math.sin(23 * v - 27 * x + ph[5])) + .5 * abs(math.sin(61 * x + 7 * v))
        return (x * w * (1 - .02 * math.sin(3 * v)), -deep, z)
    nu, nv = (40, 28) if not foil else (48, 34); n0 = len(m.bm.faces); patched(m, f, nu, nv, tint) if mat == 'Quilt' else m.sheet(f, nu, nv, mat, tint, size=(w, h), smooth=not foil); shade(m, n0, lambda x, y, z: min(1.12, .72 - .085 * y))
    E = [f(0, j / 12) for j in range(12)] + [f(i / 24, 1) for i in range(25)] + [f(1, 1 - j / 12) for j in range(1, 13)]; m.tube([(x, y + .1, z) for x, y, z in E], .45 if not foil else .2, 'Wool' if not foil else mat, hem or tuple(.7 * c for c in tint), seg=5)
    for i, x in enumerate(at): p = f(x + .5, 0); m.tube([(p[0], p[1] + 1.6, p[2] - 1.2), (p[0], p[1] - .7, p[2] - 1.0)], .28, 'Steel', (.5, .5, .5), seg=5); m.at((p[0], p[1] - .4, p[2] - 1.1), (90, 0, 0)); m.lathe([[.8, 0], [.8, .25], [.1, .35]], 'Steel', (.6, .6, .58), seg=8); m.at()
    return m
FREE, OPEN = (12, -1), ((9, 1), (11, 1))       # the window that was left open: the last one, on the left; and two on the right where the blanket is tied back and the night looks in
def windows():
    curtain('Car_WinA', 'Plaid', (.80, .62, .55), 1); curtain('Car_WinB', 'Wool', (.17, .20, .13), 2, 120, 110, 6); curtain('Car_WinC', 'Quilt', (.50, .56, .66), 3, 118, 112, 5); curtain('Car_WinD', 'Wool', (.33, .10, .075), 4, 112, 104, 4, drop=9); curtain('Car_WinE', 'Canvas', (.50, .42, .30), 6, 122, 108, 6); curtain('Car_WinF', 'Chrome', (.92, .72, .34), 7, 118, 104, 5, foil=True); curtain('Car_WinG', 'Wool', (.36, .37, .38), 9, 114, 118, 4)
    curtain('Car_DoorCover', 'Wool', (.20, .13, .085), 11, 112, 212, 6)
    for x, s in ((968, 1), (968, -1)): place('Car_DoorCover', (x, s * (W - 1.5), 344), 0 if s > 0 else 180)
    c = Model('Car_WinCard'); c.box((-56, -1.0, -103), (54, -.4, 1), 'Carton', CARD, .1); c.box((-57, -1.7, -60), (9, -1.1, -2), 'Carton', tuple(.92 * q for q in CARD), .1)       # flattened boxes and tape
    for x0, x1, z0, z1 in ((-60, -50, -20, -14), (48, 58, -30, -24), (-60, -50, -98, -92), (48, 58, -96, -90), (4, 12, -50, -10), (-6, -.5, -4, 5), (-40, -34.5, -4, 5), (30, 35.5, -4, 5)): c.box((x0, -2.0, z0), (x1, -.2, z1), 'Plain', (.30, .31, .32), .15)
    order = 'BCAEDGB' 'FEACD', 'EGDFBAC' 'EBDFA'
    for j, s in enumerate((1, -1)):
        for i, x in enumerate(XW):
            if (i, s) in (FREE, *OPEN): continue
            n = (order[j] + 'G')[i]; place('Car_WinCard' if (i, s) in ((3, 1), (7, -1)) else 'Car_Win' + n, (x + (i * 7 + j * 3) % 5 - 2, s * (W - .2), 299.5 + (i * 5 + j) % 4), 0 if s > 0 else 180)
    g = Model('Car_FreeWindow'); x = XW[FREE[0]]; onside(g, FREE[1], x, 250, 98, 88.2, 'finger', y=-141.2); place('Car_FreeWindow', id='frost_drawing')       # in the frost of the free one: a train
    q = Model('Car_Marks'); onside(q, 1, 823.5, 250, 18, 78, 'marks', .25); place('Car_Marks', id='marks')
    d = Model('Car_Tied'); [d.sheet(lambda u, v, a=a: (x + 58 + 7 * math.cos(6.283 * u) * (.5 + .9 * abs(v - .42)), -W + 5.4 + 4.6 * math.sin(6.283 * u) * (.5 + .9 * abs(v - .42)) + .6 * math.sin(18.85 * u), 304 - 104 * v), 26, 20, 'Wool', (.42, .33, .15), size=(60, 104)) for a in (0,)]; d.tube([(x + 58 + 4.8 * math.cos(t), -W + 5.4 + 3.6 * math.sin(t), 260) for t in np.linspace(0, 6.283, 15)[:-1]], .5, 'Wool', (.60, .55, .42), seg=5, closed=True); [d.tube([(x + 58 + e, -W + 1, 303), (x + 58 + e, -W + 1.0, 306)], .4, 'Steel', (.5, .5, .5), seg=5) for e in (-4, 4)]; place('Car_Tied', id='tied_curtain'); [place('Car_Tied', (x + XW[i], 0, 0), 180, 'tied_curtain%d' % (k + 2)) for k, (i, s) in enumerate(OPEN)]     # its blanket is tied to the post

# ---------------------------------------------------------------- stove and kitchen
SX, SY = 880, 34
def drumstove():
    """A small oil drum laid on legs and given a door, a flat plate on its back and a pipe through the roof. Zero: its middle on the floor; the door looks to -x."""
    m = Model('Car_Stove'); P_ = 'Plain'; B = (.048, .036, .030); r = random.Random(2); m.box((-58, -46, 0), (46, 46, .8), 'Steel', (.42, .40, .36), .2); [m.box((-58 + 26 * i, -46, .7), (-57 + 26 * i, 46, 1.2), 'Steel', (.40, .38, .34), .2) for i in range(5)]
    m.at((0, 0, 44), (0, 90, 0)); m.lathe([[1, -33], [22.6, -33], [23.4, -34], [24.2, -33], [24, -31], [24, -13], [25, -11.6], [24, -10], [24, 10], [25, 11.6], [24, 13], [24, 31], [24.2, 33], [23.4, 34], [22.6, 33], [1, 33]], P_, B, seg=44, cap=False); m.at(); shade(m, 0, lambda x, y, z: (.75 + .5 * max(0, (z - 30) / 40), .70 + .3 * max(0, (z - 30) / 40), .7) if z > 5 else (1, 1, 1))
    for x in (-22, 22): m.tube([(x, -24, 1), (x, -15, 27), (x, 15, 27), (x, 24, 1)], 1.5, 'Steel', (.20, .15, .12), seg=8); m.tube([(x, -21, 10), (x, 21, 10)], 1, 'Steel', (.20, .15, .12), seg=7)
    m.box((-27, -17, 66.4), (16, 17, 67.6), 'Steel', (.13, .12, .115), .3); [m.box((-26 + 0 * s, s * 13 - .5, 60), (15, s * 13 + .5, 66.6), 'Steel', (.13, .12, .115), .2) for s in (-1, 1)]
    # the door: a plate cut from the drum, hinges of strap iron, three slots with the fire behind them
    m.box((-36.2, -13, 32), (-34.0, 13, 55), P_, (.066, .05, .042), .9, seg=2); m.box((-35, -14.6, 30.4), (-33.4, 14.6, 56.6), P_, (.050, .042, .038), .4)
    for i in range(4): m.box((-36.5, -8.6, 36 + 4.6 * i), (-36.0, 8.6, 37.9 + 4.6 * i), 'CarEmber', bevel=0)
    for z in (37, 50): m.box((-37, 7, z - 1.4), (-36, 17, z + 1.4), 'Steel', (.20, .16, .13), .3); m.tube([(-36.4, 16.6, z - 2.6), (-36.4, 16.6, z + 2.6)], .9, 'Steel', (.3, .25, .2), seg=7)
    m.tube(curve([(-36.4, -10.4, 45), (-40, -11, 45), (-41.6, -12, 43), (-41.6, -13, 38)], 4), .75, 'Steel', (.45, .42, .38), seg=7); [m.tube(curve([(-41.6 + 1.3 * math.cos(30 * t), -12.6 + 1.3 * math.sin(30 * t), 36 + 6 * t) for t in np.linspace(0, 1, 26)], 1), .3, 'Steel', (.6, .58, .55), seg=5)]
    m.box((-52, -12, 29), (-34, 12, 30), 'Steel', (.17, .15, .14), .3); [m.box((-52, s * 12 - .3, 29.5), (-34, s * 12 + .3, 32), 'Steel', (.17, .15, .14), .1) for s in (-1, 1)]; [m.ball((r.uniform(-50, -38), r.uniform(-10, 10), 30.4), (r.uniform(.6, 1.8), r.uniform(.5, 1.6), .6), P_, r.choice(((.20, .19, .18), (.03, .03, .03))), seg=6, rings=4) for _ in range(16)]
    # the pipe, a sheet round it where it goes through the ceiling, wires that hold it
    m.tube([(25, 0, 62), (25, 0, 281)], 6.2, P_, (.070, .062, .058), seg=20); [m.tube([(25, 0, z), (25, 0, z + 1.8)], 6.7, P_, (.13, .085, .06), seg=20) for z in (66, 122, 180, 236)]; m.box((3, -22, 272), (47, 22, 273.2), 'Steel', (.46, .44, .40), .3); m.at(); m.tube([(25, 6, 200), (25, 78, 252)], .2, 'Steel', (.5, .5, .48), seg=4); m.tube([(25, -6, 200), (-20, -40, 274)], .2, 'Steel', (.5, .5, .48), seg=4)
    k = Model('Car_Kettle'); kettle(k, (.10, .20, .24), 'Plain')
    p = Model('Car_Pot'); a = (.62, .63, .62); p.lathe([[13, 0], [14.4, .8], [14.6, 21], [15.6, 21.4], [15.6, 22], [14, 21.8], [13.6, 1.4], [.1, 1.2]], 'Steel', a, seg=36, cap=False); p.lathe([[13.8, 15.4], [9, 15.8], [.1, 15.6]], P_, (.26, .13, .045), seg=30, cap=False); [p.tube(curve([(x_, s * 14.4, 17), (x_ * 1.0, s * 18.6, 17.6), (-x_, s * 18.6, 17.6), (-x_, s * 14.4, 17)], 4), .6, 'Steel', a, seg=7) for s in (-1, 1) for x_ in (4,)]
    p.tube(curve([(6, 4, 9), (12, 5, 22), (17, 6, 34), (18.4, 6.2, 37)], 4), .55, 'Steel', a, seg=7); [p.ball((r.uniform(-9, 5), r.uniform(-9, 9), 15.7), (r.uniform(1, 2), r.uniform(1, 1.8), .8), P_, r.choice(((.62, .24, .05), (.55, .50, .32), (.12, .22, .06))), seg=8, rings=5) for _ in range(12)]
    place('Car_Stove', (SX, SY, F), 0, 'stove'); place('Car_Kettle', (SX + 7, SY + 7, F + 67.6), 150, 'kettle'); place('Car_Pot', (SX - 13, SY - 1, F + 67.6), 24, 'pot')

def tin(m, r, h, k):
    m.lathe([[r, 0], [r + .2, .3], [r, .7], [r, h - .7], [r + .2, h - .3], [r, h], [r - .3, h - .4], [.1, h - .5]], 'Steel', (.72, .72, .70), seg=20, cap=False)
    if k: n = 20; u0, v0, u1, v1 = SPOT[k]; V = [((r + .12) * math.cos(6.283 * i / n), -(r + .12) * math.sin(6.283 * i / n), z) for z in (.9, h - .9) for i in range(n + 1)]; m.add(V, [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], 'Car', uv=[[(u0 + (u1 - u0) * (1 - i / n), v0), (u0 + (u1 - u0) * (1 - (i + 1) / n), v0), (u0 + (u1 - u0) * (1 - (i + 1) / n), v1), (u0 + (u1 - u0) * (1 - i / n), v1)] for i in range(n)], smooth=True)
def kitchen():
    """Along the left wall behind the free window: two crates and a door laid over them; water, tins, bowls, one bowl more than there are spoons."""
    m = Model('Car_Kitchen'); r = random.Random(9); x0, x1, y0, y1 = 838, 920, -136, -100; P = lambda c, k: tuple(q * r.uniform(1 - k, 1 + k) for q in c)
    for cx in (853, 905):
        for z in (0, 34):         # fruit crates on their sides, open to the aisle: they are the shelves
            a, b, c, d = cx - 15.5, cx + 15.5, F + z + .3, F + z + 33.6
            for (p0, p1) in (((a, y0, c), (b, y1, c + 1.2)), ((a, y0, d - 1.2), (b, y1, d)), ((a, y0, c), (b, y0 + 1, d))): m.box(p0, p1, 'Pine', P((.80, .66, .48), .1), .3, along=0)
            for x in (a, b - 1.4):
                for q in (0, 1, 2): m.box((x, y0 + 12.2 * q, c), (x + 1.4, y0 + 12.2 * q + 11, d), 'Pine', P((.80, .66, .48), .12), .3, along=2)
            for n_ in range(3): m.at((a + 6 + 8.2 * n_ + r.uniform(-.5, .5), y1 - 7 - r.uniform(0, 4), c + 1.25), (0, 0, 90 + r.uniform(-40, 40))); tin(m, 3.7, 11, 'tin%d' % r.randrange(4)); r.random() < .5 and (m.at((a + 6 + 8.2 * n_, y1 - 8, c + 12.3), (0, 0, 90 + r.uniform(-60, 60))), tin(m, 3.7, 11, 'tin%d' % r.randrange(4)))
            m.at()
    m.box((x0 - 4, y0 + .5, F + 67.8), (x1 + 6, y1 + 4, F + 70.6), 'Pine', (.60, .47, .34), .8, along=0); z = F + 70.7
    m.box((846, -128, z), (874, -106, z + 1.8), 'Pine', (.95, .78, .58), .6, along=0); [m.at((852 + 5.4 * i, -118 + 3 * (i % 2), z + 1.8), (0, 0, 40 * i)) and m.ball((0, 0, 2.2), (2.9, 2.5, 2.2), 'Plain', (.42, .27, .13), seg=12, rings=8) for i in range(3)]; m.at((866, -111, z + 1.9), (0, 0, 14)); m.box((-9, -1.2, 0), (4, 1.3, .3), 'Steel', (.75, .76, .76), .1); m.box((4, -1.1, 0), (13, 1.1, 1.5), 'Plain', DARK, .5); m.at()
    for i in range(6): m.at((888 + r.uniform(-.4, .4), -120 + r.uniform(-.4, .4), z + 1.5 * i)); m.lathe([[3.4, 0], [3.8, .3], [6.8, 4.6], [7, 5], [6.6, 4.8], [3.5, .8], [.1, .7]], 'Plain', ((.55, .57, .55), (.13, .22, .30), (.55, .50, .36), (.55, .57, .55), (.34, .08, .06), (.52, .54, .52))[i], seg=26, cap=False)
    m.at((888, -103.4, z)); m.lathe([[3.7, 0], [3.7, 10], [3.5, 10], [3.4, .6], [.1, .5]], 'Steel', (.72, .72, .70), seg=18, cap=False); [m.tube([(.8 * math.cos(a), .8 * math.sin(a), 1), (3.0 * math.cos(a), 3.0 * math.sin(a), 16 + i)], .28, 'Steel', (.7, .7, .7), seg=5) or m.ball((3.2 * math.cos(a), 3.2 * math.sin(a), 17.6 + i), (1.5, 1.5, 2.3), 'Steel', (.7, .7, .7), seg=9, rings=6) for i, a in enumerate((.4, 1.7, 2.9, 4.1, 5.3))]
    m.at((910, -117, z)); b = (.24, .42, .55); m.lathe([[12.6, 0], [13.4, 1], [13.4, 24], [12, 29], [6, 33], [3, 34], [3, 38], [3.4, 38.2], [3.4, 41], [.1, 41.2]], 'Plain', b, seg=32, cap=False); [m.lathe([[13.4, q], [14, q + 1], [13.4, q + 2]], 'Plain', b, seg=32, cap=False) for q in (4, 21)]; m.at((910, -117, z), (0, 0, 0)); CP(m, [(-8, 13.9, 7), (8, 13.9, 7), (8, 13.9, 20), (-8, 13.9, 20)], 'water'); m.at()
    # pans on nails, a towel, a rope with an enamel sign below the ceiling
    for x, q, l in ((866, 10.4, 17), (893, 8, 15)): m.at((x, -W + .4, 288 - q), (-90, 0, 0)); m.lathe([[q - 1.4, 0], [q - .6, .6], [q, 3.8], [q - .5, 3.8], [q - 1.6, 1], [.1, .9]], 'Plain', (.035, .033, .032), seg=30, cap=False); m.at(); m.box((x - 1.2, -W + 2.2, 288 - .6), (x + 1.2, -W + 3.4, 288 + l), 'Plain', (.035, .033, .032), .5, seg=3); m.tube([(x, -W, 288 + l - 1.6), (x, -W + 4.6, 288 + l - 1)], .3, 'Steel', (.5, .5, .5), seg=5)
    onside(m, 1, 905, 318, 40, 6.5, 'cord', .4); m.box((884.5, W - .3, 314), (925.5, W + .4, 322), 'Plain', DARK, .1); m.tube(curve([(912, 131, 326), (870, 130, 322), (828, 131, 326)], 6), .5, 'Wool', (.34, .06, .05), seg=6)
    w = Model('Car_Firewood')         # split logs along the right wall behind the stove, some of it was a chair
    for j in range(4):
        for i in range(5 - (j > 2)): split(w, (r.uniform(-2, 2), -14 + 7.6 * i + 3 * (j % 2), 4.6 + 7.4 * j), (90 + r.uniform(-14, 14) + 90 * r.randrange(4), r.uniform(-1, 1), r.uniform(-5, 5)), r.uniform(28, 34), r.uniform(5.6, 7), i + 9 * j)
    w.at((3, -20, 2), (0, -62, 8)); w.lathe([[1.4, 0], [2, 4], [1.5, 7], [2.1, 20], [1.6, 34], [1.9, 40]], 'Pine', (.42, .16, .10), seg=12); w.at((-8, -22, 2), (0, -66, -6)); w.lathe([[1.4, 0], [2, 4], [1.5, 7], [2.1, 20], [1.6, 32]], 'Pine', (.42, .16, .10), seg=12); w.at(); [w.box((r.uniform(-20, 16), r.uniform(-34, -22), .2), (r.uniform(-20, 16), r.uniform(-34, -22), .7), 'Pine', (.8, .62, .45), 0) for _ in range(6)]
    place('Car_Kitchen'); place('Car_Firewood', (782, 116, F), 0, 'firewood')

# ---------------------------------------------------------------- the child's corner, the line, the racks
def child():
    """Under the free window, near the stove: a nest of cushions, a train of tins on a string, a lamp of stars nobody lit tonight."""
    m = Model('Car_Nest'); x, y = 758, -100; m.box((706, -137, F), (816, -66, F + .6), 'Carton', CARD, .1); ph = (1.2, 3.4, 5.0)
    f = lambda u, v: (708 + 104 * u + 2 * math.sin(9 * v), -135 + 66 * v + 2.2 * math.sin(7 * u + 1), F + .8 + (min(1, 9 * u, 9 * (1 - u), 7 * v, 7 * (1 - v)) ** .5) * (7.4 + 1.5 * math.sin(8 * u + 4 * v + ph[0]) + 1.2 * math.sin(13 * v - 5 * u + ph[1]) + .7 * math.sin(23 * u + 9 * v + ph[2]))); patched(m, f, 44, 30, (1, 1, 1))
    def g(u, v): a = 6 * u; e = min(1, 6 * v, 6 * (1 - v)) ** .5; return (742 + 66 * u + 4 * math.sin(6 * v), -130 + 50 * v + 3 * math.sin(5 * u), F + 9.4 + 2.6 * abs(math.sin(5.5 * u + 2.2 * math.sin(3 * v))) + 1.4 * math.sin(8 * v + 3 * u) + 1.6 * e)
    m.sheet(g, 40, 28, 'Wool', (.17, .32, .38), size=(70, 54)); m.tube([g(i / 30, 1) for i in range(31)] + [g(1, 1 - j / 20) for j in range(1, 21)], .5, 'Wool', (.50, .46, .34), seg=5)
    for at, s, t, rot in (((720, -125, F + 17), (12, 17, 6), (.40, .10, .08), (4, -14, 8)), ((717, -98, F + 16), (11, 15, 5.4), (.44, .34, .14), (0, -18, -14))): cushion(m, at, s, 'Wool', t, dents=((0, 0, 8, 2.2),), nu=28, nv=14, rot=rot)
    b = Model('Car_Bear'); t = (.36, .22, .11)       # sits against the cushions; one arm is a sock
    b.ball((0, 0, 8), (6.4, 6.6, 8), 'Wool', t, seg=18, rings=12); b.ball((.6, 0, 19.6), (5.4, 5.8, 5.2), 'Wool', t, seg=18, rings=12); b.ball((5.2, 0, 18.4), (2.4, 2.6, 2.1), 'Wool', (.52, .38, .22), seg=12, rings=8); b.ball((7.4, 0, 19), (.8, 1, .7), 'Plain', DARK, seg=8, rings=6)
    for s in (-1, 1): b.ball((-.4, s * 5, 24), (1.4, 2.4, 2.4), 'Wool', t, seg=12, rings=8); b.ball((5.0, s * 2.2, 21.2), (.5, .7, .7), 'Plain', DARK, seg=8, rings=6); b.tube(curve([(1, s * 3.6, 3.4), (7, s * 6, 2.8), (12.6, s * 7.6, 3.2)], 4), curve([3.4, 3.1, 2.9], 4), 'Wool', t, seg=11); b.ball((13, s * 7.8, 3.6), (2.6, 3.2, 3.6), 'Wool', (.52, .38, .22), seg=12, rings=8); b.tube(curve([(0, s * 5, 14), (3, s * 8.6, 11), (6.4, s * 8.6, 7.4)], 4), curve([2.5, 2.4, 2.3], 4), 'Wool', t if s > 0 else (.46, .47, .48), seg=11)
    v = Model('Car_TinTrain')          # engine and three cars: tins on their sides, bottle caps for wheels, string between
    for i, (k, l, c) in enumerate(((None, 12, None), ('tin1', 11, 1), ('tin0', 11, 1), ('tin3', 11, 1))):
        X = -17 * i; v.at((X - 5.5, 0, 5.8), (0, 90, 0)); tin(v, 3.7, l, k); v.at()
        for wx in (-3.6, 3.6):
            v.tube([(X + wx, -4.4, 2), (X + wx, 4.4, 2)], .2, 'Steel', (.5, .5, .5), seg=5)
            for s in (-1, 1): v.at((X + wx, s * 4.2, 2), (s * -90, 0, 0)); v.lathe([[1.5, 0], [1.9, .3], [1.9, .7], [1.6, 1.0], [.1, 1.0]], 'Plain', ((.45, .05, .04), (.05, .16, .34), (.50, .40, .10), (.06, .26, .12))[(i + (wx > 0)) % 4], seg=14, cap=False); v.at()
        i and v.tube([(X + 5.6, 0, 5), (X + 8.4, 0, 3.6), (X + 11.4, 0, 5)], .15, 'Wool', (.62, .56, .40), seg=4)
    v.at((2.6, 0, 9.2)); v.lathe([[1.3, 0], [1.3, 3.4], [1.7, 4], [1.2, 4], [1.1, .2]], 'Steel', (.7, .6, .35), seg=12, cap=False); v.at(); v.box((-5.4, -3, 8), (-1.4, 3, 13), 'Carton', CARD, .2); v.box((-6, -3.6, 13), (-.8, 3.6, 13.5), 'Carton', CARD, .1); v.tube(curve([(6.6, 0, 5), (14, 1, .6), (24, 7, .4), (30, 2, .4)], 5), .15, 'Wool', (.62, .56, .40), seg=4)
    c = Model('Car_Crayons'); r = random.Random(3)
    for i in range(7): c.at((r.uniform(-9, 9), r.uniform(-7, 7), .5), (0, 90, r.uniform(0, 360))); c.lathe([[.45, 0], [.45, 6.6], [.15, 7.6]], 'Plain', ((.6, .05, .04), (.05, .12, .5), (.65, .45, .05), (.05, .35, .10), (.35, .08, .35), (.7, .28, .05), (.04, .04, .04))[i], seg=7)
    c.at()
    place('Car_Nest', id='child_nest'); place('Car_Bear', (731, -106, F + 9.6), 28, 'bear'); place('Car_TinTrain', (806, -72, F + .8), 14, 'tin_train'); place('Car_Crayons', (795, -96, F + 11), 10)

def peg(m, x, y, z): [m.box((x - .5, y + s * .35 - .3, z - 5), (x + .5, y + s * .35 + .3, z + 1.8), 'Pine', (1, .82, .6), .1, seg=1, along=2) for s in (-1, 1)]
def washing():
    """Two lines: one over the left seats along the rack, one across. Zero is the coach's."""
    m = Model('Car_Washing'); L_ = [((248, -92, 313), (640, -92, 311), 12), ((-150, 104, 322), (-20, -104, 322), 9)]
    def on(k, t): a, b, d = L_[k]; return tuple(a[i] + (b[i] - a[i]) * t - (4 * d * t * (1 - t) if i == 2 else 0) for i in range(3))
    for k in (0, 1): m.tube([on(k, t) for t in np.linspace(0, 1, 40)], .32, 'Wool', (.60, .56, .46), seg=5); [m.tube([(p[0] + 1.6 * math.cos(q) * .2, p[1] + 1.4 * math.cos(q), p[2] + 1.6 * math.sin(q) - 0) for q in np.linspace(0, 6.283, 11)], .4, 'Wool', (.60, .56, .46), seg=5) for p in (L_[k][0], L_[k][1])]
    def cloth_(k, t0, t1, h, mat, tint, seed, shape=None):
        ph = np.random.default_rng(seed).uniform(0, 6.3, 5); a, b = on(k, t0), on(k, t1); d = np.array(b) - a; w = np.linalg.norm(d[:2]); n = np.array((-d[1], d[0])) / w
        def f(u, v):
            q = shape(u, v) if shape else (u, v); p = on(k, t0 + (t1 - t0) * q[0]) if 0 <= q[0] <= 1 else tuple(np.array(a) + d * q[0]); s = (1.0 + 2.6 * q[1]) * math.sin(7.5 * q[0] * w / 46 + ph[0] + .8 * q[1]) + .8 * q[1] * math.sin(17 * q[0] + ph[1]) - 2.2 * (1 - (2 * min(1, max(0, q[0])) - 1) ** 2) * 0; sag = 2.2 * (1 - (2 * min(1, max(0, q[0])) - 1) ** 2) * (1 - q[1]); return (p[0] + n[0] * s, p[1] + n[1] * s, p[2] - .4 - sag - h * q[1])
        m.sheet(f, 22, 22, mat, tint, size=(w, h)); [peg(m, *on(k, t)) for t in (t0 + .012, t1 - .012)]
        return f
    cloth_(0, .03, .20, 62, 'Wool', (.44, .42, .36), 1); cloth_(0, .23, .33, 46, 'Plaid', (.8, .9, .9), 2)
    # a child's sweater hung by its hem, sleeves down; long johns; socks
    def body(u, v): return (u, v)
    cloth_(0, .38, .49, 40, 'Wool', (.44, .30, .05), 3); a, b = on(0, .38), on(0, .49)
    for p, s in ((a, -1), (b, 1)): m.tube(curve([(p[0] + s * -2, p[1], p[2] - 34), (p[0] + s * 6, p[1] + .6, p[2] - 46), (p[0] + s * 7.6, p[1], p[2] - 66)], 4), curve([5.0, 4.4, 3.2], 4), 'Wool', (.44, .30, .05), seg=10)
    c = on(0, .56); [m.tube(curve([(c[0] + s * 7, c[1], c[2] + .4), (c[0] + s * 8, c[1] + 1, c[2] - 30), (c[0] + s * 7.4, c[1], c[2] - 66)], 5), curve([6.6, 5.6, 3.6], 5), 'Wool', (.40, .07, .06), seg=12) for s in (-1, 1)]; [peg(m, c[0] + e, c[1], c[2]) for e in (-9, 9)]
    for i, (t, col, s) in enumerate(((.66, (.34, .36, .38), 1), (.70, (.34, .36, .38), 1), (.75, (.12, .20, .32), .7), (.785, (.12, .20, .32), .7), (.84, (.42, .09, .07), .85), (.93, (.36, .30, .20), 1.05), (.965, (.36, .30, .20), 1.05))): p = on(0, t); m.tube(curve([(p[0], p[1], p[2] + .3), (p[0], p[1] + .5, p[2] - 14 * s), (p[0] + 1 * s, p[1], p[2] - 24 * s), (p[0] + 8 * s, p[1] - .4, p[2] - 28 * s), (p[0] + 13 * s, p[1], p[2] - 27 * s)], 4), curve([4.0 * s, 3.6 * s, 3.5 * s, 3.2 * s, 1.5 * s], 4), 'Wool', col, seg=10); peg(m, *p)
    cloth_(1, .10, .36, 58, 'Wool', (.22, .30, .34), 5); cloth_(1, .60, .82, 44, 'Canvas', (.62, .60, .54), 6)
    place('Car_Washing', id='washing')

def racks():
    r = random.Random(12); motel.suitcase('Car_Case0', (.20, .11, .055), 62, 42, 19); motel.suitcase('Car_Case1', (.07, .11, .10), 54, 38, 18); motel.suitcase('Car_Case2', (.28, .05, .045), 42, 30, 14, False)
    def duffel(name, t, l, q):
        m = Model(name); f = lambda u, v: (lambda e, a: (-l / 2 + l * u, q * 1.05 * e * math.cos(a) * (1 + .03 * math.sin(5 * a + 9 * u)), max(.1, q * .86 + q * .9 * e * math.sin(a) * (1 - .12 * math.sin(math.pi * u) * (math.sin(a) > 0)) + .5 * math.sin(14 * u + 3 * a))))(min(1, 7 * u, 7 * (1 - u)) ** .4 if 0 < u < 1 else 0.001, 6.283 * v)
        m.sheet(f, 30, 24, 'Canvas', t, size=(l, 80)); [m.tube([f(.5 + e, v) for v in np.linspace(-.06, .56, 16)], 1.0, 'Plain', tuple(.4 * c for c in t), seg=6) for e in (-.2, .2)]; m.tube(curve([(-l * .2, -2, q * 1.7), (-l * .1, -4, q * 2.2), (l * .1, -4, q * 2.2), (l * .2, -2, q * 1.7)], 4), .9, 'Plain', tuple(.4 * c for c in t), seg=6)
    duffel('Car_DuffelA', (.12, .20, .14), 68, 15); duffel('Car_DuffelB', (.10, .12, .20), 54, 13)
    m = Model('Car_Pack'); t = (.42, .15, .05)       # a hiker's rucksack with a mat rolled under its lid
    cushion(m, (0, 0, 13), (27, 14, 12.4), 'Canvas', t, nu=36, nv=18, p=.42); cushion(m, (22, 0, 15), (9, 13, 11), 'Canvas', tuple(.8 * c for c in t), nu=24, nv=12, p=.42); [m.tube([(-25, y, 10), (-10, y, 27.4), (12, y, 27.4), (26, y, 20)], .8, 'Plain', DARK, seg=6) for y in (-6, 6)]; m.at((-32, 0, 9), (90, 0, 0)); m.lathe([[.5, -18], [7.6, -18], [8, -17.4], [8, 17.4], [7.6, 18], [.5, 18]], 'Plain', (.08, .20, .32), seg=22); m.at()
    m = Model('Car_Roll'); m.at((0, 0, 9.4), (0, 90, 0)); m.lathe([[1, -21], [7, -21.6], [9, -20], [9.4, -12], [8.8, -9], [9.4, -6], [9.4, 6], [8.8, 9], [9.4, 12], [9, 20], [7, 21.6], [1, 21]], 'Canvas', (.12, .16, .30), seg=26); m.at(); [m.tube([(x, 9.1 * math.cos(a), 9.4 + 9.1 * math.sin(a)) for a in np.linspace(0, 6.283, 21)[:-1]], .6, 'Plain', DARK, seg=5, closed=True) for x in (-9, 9)]
    m = Model('Car_Box'); m.box((-24, -15, 0), (24, 15, 26), 'Carton', CARD, .5); m.box((-24.1, -3, .5), (24.1, 3, 26.2), 'Plain', (.42, .30, .17), .1); CP(m, [(-17, -15.3, 7), (17, -15.3, 7), (17, -15.3, 22), (-17, -15.3, 22)], 'box')
    L_ = (('Case0', 30), ('DuffelA', 104), ('Box', 172), ('Roll', 226), ('Case1', 300), ('Pack', 380), ('DuffelB', 450), ('Case2', 512), ('Box', 578), ('Roll', 634), ('Case1', 706), ('DuffelA', 784)); R_ = (('DuffelB', 60), ('Roll', 122), ('Case2', 170), ('Pack', 240), ('Case0', 320), ('Box', 392), ('DuffelA', 470), ('Case1', 548), ('Case2', 606), ('DuffelB', 668), ('Case0', 742))
    for s, Q in ((-1, L_), (1, R_)):
        for n, x in Q: place('Car_' + n, (x, s * (117 if 'Case' in n else 116), 309.2), (180 if s > 0 else 0) + (180 if n == 'Box' and s < 0 else 0) + r.uniform(-4, 4))
    for x, s in ((-240, 1), (-460, -1)): place('Car_Case0', (x, s * 117, 309.2), 3)       # and far back what nobody has claimed

def bulbs():
    """A string of battery lights along the right rack and over the way to the child's corner; every third is dead."""
    m = Model('Car_Bulbs'); r = random.Random(21); P = [(300, 98, 303), (430, 97, 302.4), (560, 98, 303), (690, 97, 302.6), (800, 98, 304), (826, 60, 322), (822, 0, 318), (818, -60, 322), (806, -98, 304), (706, -98, 303)]; Q = []
    for a, b in zip(P, P[1:]): d = math.dist(a, b); Q += [tuple(a[i] + (b[i] - a[i]) * t - ((5 if abs(a[1]) > 90 and abs(b[1]) > 90 else 3) * 4 * t * (1 - t) if i == 2 else 0) for i in range(3)) for t in np.arange(0, 1, 6.5 / d)]
    m.tube(Q, .16, 'Plain', (.02, .05, .03), seg=4)
    for i, (x, y, z) in enumerate(Q):
        if i % 2: continue
        k = i // 2; on = k % 3 != 2; m.at((x, y, z), (r.uniform(-25, 25), r.uniform(-25, 25), 0)); m.lathe([[.45, 0], [.45, -1.2]], 'Plain', (.02, .05, .03), seg=6); m.lathe([[.4, -1.1], [.75, -2], [.6, -3], [.05, -3.7]], ('CarBulbW', 'CarBulbR', 'CarBulbW', 'CarBulbB', 'CarBulbW', 'CarBulbG')[k % 6] if on else 'Plain', (.25, .25, .25), seg=7, cap=False)
    m.at(); m.box((292, 94, 300), (301, 101, 304), 'Plain', (.02, .05, .03), .5); place('Car_Bulbs', id='string_lights')

def floorthings():
    m = Model('Car_Mats'); r = random.Random(6)          # cardboard down the aisle, rag rugs, wet soles from the end door
    for i, (x, w, a) in enumerate(((120, 108, 1), (226, 104, -2), (334, 112, 1.5), (446, 106, -1), (554, 110, 2), (662, 100, -1.5))): m.at((x, 1 - 2 * (i % 2), F + .1 + .32 * (i % 2)), (0, 0, a)); m.box((-w / 2, -31, 0), (w / 2, 31, .5), 'Carton', tuple(q * r.uniform(.72, .95) for q in CARD), .1)
    m.at(); m.sheet(lambda u, v: (742 + 78 * u + 1.2 * math.sin(9 * v), -44 + 74 * v + 1.4 * math.sin(7 * u), F + .35 + .75 * min(1, 20 * u, 20 * (1 - u), 20 * v, 20 * (1 - v)) + .5 * math.sin(6 * u + 4 * v) ** 2), 26, 22, 'Plaid', (.55, .50, .42), size=(78, 74))
    for i, (x, y, a, k) in enumerate(((1006, 26, 176, 'print'), (978, -4, 186, 'print'), (948, 22, 174, 'print'), (916, -8, 184, 'print'), (1010, -40, 190, 'small'), (990, -52, 184, 'small'), (972, -42, 188, 'small'), (954, -54, 180, 'small'))): lying(m, x, y, F + .12 + .01 * i, *((10, 24) if k == 'print' else (6.6, 15)), k, a)
    lying(m, 1002, 30, F + .1, 60, 56, 'wet', 30); lying(m, 834, 34, F + 1.3, 34, 30, 'soot', 10); place('Car_Mats')
    # shoes on a plank along the end wall, big to small; the last pair is dry
    p = Model('Car_ShoePlank'); p.box((1012, 44, F), (1036, 136, F + 2.4), 'Pine', (.62, .48, .34), .5, along=1); place('Car_ShoePlank')
    for i, (n, y) in enumerate((('Farm_BootsA', 56), ('Gym_Shoes0', 78), ('Farm_BootsC', 97), ('Gym_Shoes2', 115), ('Gym_Shoes4', 130))): place(n, (1023, y, F + 2.5), 180 + (3, -5, 2, 6, -2)[i], 'shoes%d' % (i + 1))
    # the doors to the next car: a leaf on each end wall, a blanket rolled at its foot
    d = Model('Car_EndDoor'); w = 76; g = (.10, .165, .125)
    for y0, y1, z0, z1 in ((-38, -27, 0, 198), (27, 38, 0, 198), (-27, 27, 0, 100), (-27, 27, 160, 198)): d.box((-2.4, y0, z0), (0, y1, z1), 'Plain', g, .5, along=2)
    for a, b, c, e in ((-46, -38, 0, 206), (38, 46, 0, 206), (-46, 46, 198, 206)): d.box((-3.4, a, c), (.2, b, e), 'Plain', (.52, .46, .33), .8, along=2)
    d.box((-1.2, -27, 100), (-.8, 27, 160), 'Plain', (.012, .016, .024), 0); d.box((-3.0, -24, 12), (-2.2, 24, 88), 'Plain', tuple(1.15 * q for q in g), .8); d.box((-3.4, 28, 92), (-2.2, 35, 112), 'Steel', (.6, .52, .34), .3); d.tube(curve([(-3, 31.5, 104), (-7, 31.5, 104), (-7.4, 27, 103.6), (-7, 20, 103)], 4), .9, 'Steel', (.72, .55, .30), seg=8); [d.tube([(-2.6, -39, z), (-2.6, -39, z + 9)], .9, 'Steel', (.6, .52, .34), seg=7) for z in (20, 94, 172)]
    d.sheet(lambda u, v: (-8.4 + 5.2 * math.cos(6.283 * v) + .8 * math.sin(9 * u), -40 + 80 * u, 5 + (4.7 + .6 * math.sin(15 * u)) * math.sin(6.283 * v)), 34, 14, 'Wool', (.30, .22, .16), size=(80, 30)); place('Car_EndDoor', (1036.6, 0, F + .1), 0, 'end_door'); place('Car_EndDoor', (-1036.6, 0, F + .1), 180, 'end_door_rear')
    n = Model('Car_Numbers'); [onside(n, s, XS[i] + 60, 200, 5, 5, 'seat%d' % ((i * 2 + (s > 0)) % 4), .35) for i in (6, 7, 8, 9, 10, 11) for s in (-1, 1)]; place('Car_Numbers')

BED_AT = ((0, 6, 1), (1, 7, -1), (2, 8, 1), (3, 9, -1), (1, 5, -1), (0, 4, 1))        # which bed, at which row, on which side
def build():
    drapes(); beds(); windows(); drumstove(); kitchen(); child(); washing(); racks(); bulbs(); boots(); school_gym.shoes(); floorthings()
    for k, i, s in BED_AT: place('Car_Bed%d' % k, (XS[i], s * 86, F), 0, 'bed%d%s' % (i, 'r' if s > 0 else 'l'))

GAME_LIGHTS = [
    light((838, 34, 172), 17, 560, (1.0, .42, .14), .4, True, to=(640, 10, 150), cone=74, flicker=.18), light((848, 6, 292), 8, 460, (1.0, .60, .32), .2, flicker=.1),             # the fire at the door's slots; its glow on the pipe and the ceiling
    light((800, -10, 322), 8, 420, (1.0, .78, .54), .1), light((985, 0, 330), 6, 300, (1.0, .76, .52), .1), light((560, 40, 318), 8, 420, (1.0, .74, .48), .1), light((330, -10, 330), 11, 460, (1.0, .74, .48), .1),        # the string
    light((636, 134, 290), 24, 620, (.38, .57, 1.0), .4, True, to=(664, -40, 150), cone=68), light((40, 0, 340), 14, 800, (.42, .58, 1.0), 0), light((378, 134, 288), 20, 620, (.38, .57, 1.0), .4, True, to=(430, -40, 160), cone=68),            # snow light through the far window that is tied open; the cold empty half; the near window
]
STAGE = {'on': True, 'origin': [0, 0, 0], 'moon': .12, 'exposure': .95, 'fill': [-24, 60, .9], 'car': {'at': [-2600, -1900], 'yaw': 20, 'lamps': 0, 'cabin': 0}, 'player': [760, -44, F],
         'spots': [{'at': [676, 96, F], 'yaw': 0, 'sit': 51}, {'at': [985, -98, F]}, {'at': [968, 84, F]}, {'at': [676, -100, F], 'yaw': 0, 'sit': 51}, {'at': [547, 62, F], 'yaw': 0, 'sit': 51}],
         'shots': [{'from': [226, -34, 300], 'look': [860, 6, 270], 'fov': 50}, {'from': [398, -34, 322], 'look': [318, 84, 214], 'fov': 72}, {'from': [1030, -36, 292], 'look': [700, 4, 262], 'fov': 58}, {'from': [600, 62, 296], 'look': [900, 0, 266], 'fov': 58}],
         'trees': {'seed': 45, 'count': 60, 'gap': 340, 'size': [.42, .86], 'area': [-3600, -3600, 4800, 3600], 'keep': [[-4000, -420, 4800, 420]], 'clear': []}, 'dry': [[-1040, -150, 120, 1040, 150, 430]], 'sound': {'wind': .4}}
BRIGHT = 1.25
SHOTS = {'near_stove': ((790, 6, 262), (880, 34, 186), 58, .9), 'near_beds': ((560, -4, 305), (370, 60, 200), 66, 1.25), 'near_window': ((862, -20, 276), (738, -126, 204), 66, 1.1), 'near_kitchen': ((850, -20, 262), (888, -120, 214), 62, 1.1), 'near_shoes': ((960, 60, 230), (1030, 92, 140), 56, 1.1), 'near_marks': ((800, 60, 262), (826, 137, 252), 50, 1.1)}

COACH_BLEND = os.path.expanduser(os.environ.get('COACH_BLEND', WORK + 'train/coach.blend'))
def coach(x=0, turn=False, parts=('TCoach', 'TCoachGlass', 'TBogie')):
    """Only for the pictures: the coach of tools/vehicles, its surfaces made simple."""
    if not any(n in bpy.data.meshes for n in parts):
        with bpy.data.libraries.load(COACH_BLEND) as (a, b): b.objects = [n for n in a.objects if n in parts]
        for m in bpy.data.materials:
            n = m.name.split('.')[0]; c = {'coachwall': (.30, .26, .18), 'seatred': (.13, .022, .018), 'coachgreen': (.022, .048, .034), 'carpet': (.030, .028, .028), 'roofgrey': (.055, .055, .056), 'steel': (.03, .03, .033), 'bare': (.3, .29, .28), 'chrome': (.6, .6, .62), 'railmark': (.45, .42, .34), 'wood': (.085, .035, .014), 'rubber': (.018, .018, .019), 'black': (.006, .006, .007), 'lens': (.6, .56, .46), 'lampred': (.3, .01, .01), 'blanket': (.13, .035, .03), 'hat_': (.02, .018, .017), 'glass': None}.get(n, 0)
            if c == 0: continue
            T_ = m.node_tree; T_.nodes.clear(); o = T_.nodes.new('ShaderNodeOutputMaterial')
            if c is None: g = T_.nodes.new('ShaderNodeBsdfTransparent'); g.inputs[0].default_value = (.85, .9, .92, 1); T_.links.new(g.outputs[0], o.inputs[0]); continue
            b_ = T_.nodes.new('ShaderNodeBsdfPrincipled'); T_.links.new(b_.outputs[0], o.inputs[0]); z = T_.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 5; z.inputs['Detail'].default_value = 6; mx = T_.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*[q * .62 for q in c], 1); mx.inputs[7].default_value = (*[q * 1.25 for q in c], 1); T_.links.new(z.outputs[0], mx.inputs[0]); T_.links.new(mx.outputs[2], b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = {'chrome': .2, 'coachgreen': .42, 'steel': .6}.get(n, .7); b_.inputs['Metallic'].default_value = 1 if n in ('chrome', 'bare') else 0
    bog = {'TBogie': (7.6, -7.6)}
    for n in parts:
        for dx in bog.get(n, (0,)): o = bpy.data.objects.new(n + str(x), bpy.data.meshes[n]); bpy.context.collection.objects.link(o); o.rotation_euler = (0, 0, math.pi if turn else 0); o.location = (x / 100 + (-dx if turn else dx), 0, 0)
def small():
    """While working: smaller pictures, and no reflections of the lamps themselves."""
    import stopkit; old, one = stopkit.shot, stopkit.lamp; q = 'small' in sys.argv
    def lamp_(*a, **k): o = one(*a, **k); o.visible_glossy = False; return o
    stopkit.lamp = lamp_; stopkit.shot = lambda p, e, l, f, res, n, x: old(p, e, l, f, (640, 360) if q else res, 12 if q else n, x)
def preview(): build(); coach()
if __name__ == '__main__':
    if sys.argv[1:2] == ['drape']: bpy.ops.wm.read_factory_settings(use_empty=True); cottage.under = under; np.save(WORK + 'cloth/%s.npy' % sys.argv[2], cottage.drape(sys.argv[2], 70))
    else: small(); run({**globals(), 'build': preview})
