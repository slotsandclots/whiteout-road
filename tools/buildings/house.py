"""A plain old wooden house at the edge of the road, outside of the room `back_room`. Also stands for the cabins.
python house.py look front,near,corner,side [full] [lit]"""
from bkit import *
NAME = 'house'
GLOWS = {'WarmPane': ((1.0, .33, .07), .42), 'BulbWarm': ((1.0, .66, .32), 14.0)}
W0, W1, L, H = -230 - T, 230 + T, 620 + 2 * T, 276          # outside of the walls
OUT = (-T, W0, L - T, W1); PITCH = .78
PAINT, TRIM = (.56, .60, .60), (.74, .73, .69)
def u(y): return y - W0                                      # a place along the front wall
def build(moved=False):
    """moved: torn from its cellar and put on a trailer (house_moved.py): no steps, no drifts, no wood pile."""
    N = 'HouseMoved' if moved else 'House'; m = Model(N + '_Shell'); s = Model(N + '_Snow'); dk, lt = Model(N + '_Dark'), Model(N + '_Lit'); W = W1 - W0; rise = W / 2 * PITCH
    front = Face((-T, W0), 90, W, H, gable=rise, holes=[(u(-160), u(-70), 0, 206), (u(20), u(135), 92, 200), (W / 2 - 32, W / 2 + 32, 318, 400)])
    left = Face((L - T, W0), 180, L, H, holes=[(L - T - 388, L - T - 272, 99, 191), (110, 190, 99, 191)])
    right = Face((-T, W1), 0, L, H, holes=[(150, 250, 95, 195), (430, 500, 120, 190)]); back = Face((L - T, W1), 270, W, H, gable=rise, holes=[(W / 2 - 45, W / 2 + 45, 95, 195)])
    for i, F in enumerate((front, left, right, back)): clapboards(F, m, PAINT, 11 + i, fallen=.012)
    m.at(); moved or m.box((-T - 1, W0 - 1, -40), (L - T + 1, W1 + 1, 2), 'Cast', (.8, .8, .8), 1)
    for x in (-T, L - T):
        for y in (W0, W1): m.box((x - 2.6 if x < 0 else x - 10, y - 2.6 if y < 0 else y - 10, 0), (x + 10 if x < 0 else x + 2.6, y + 10 if y < 0 else y + 2.6, H - 6), 'Clap', TRIM, .5, 1, along=2)
    doorframe(front, m, front.holes[0], TRIM)
    for F, h, k in ((front, front.holes[1], 1), (front, front.holes[2], 2), (left, left.holes[0], 3), (left, left.holes[1], 4), (right, right.holes[0], 5), (right, right.holes[1], 6), (back, back.holes[0], 7)):
        window(F, m, h, s, (2, 2) if h[1] - h[0] < 75 else (3, 4), TRIM, (.30, .13, .10), seed=k, broken=((1, 1),) if k == 2 else ()); behind(F, dk, lt, h, drawn=.30 if k != 5 else .52)
    behind(front, dk, lt, front.holes[0], curtain=None)
    door(N + '_Door', 90, 206, (.26, .075, .055), light=118); shut(front, N + '_Door', front.holes[0], id='front_door')
    # stoop and little roof over the door
    y = -115
    for i, z in enumerate((0,) if moved else (0, -15)): m.at(); m.box((-T - 95 - i * 32, y - 80, z - 16), (-T - 2, y + 80, z - 3), 'Pine', (.42, .38, .33), 1, along=1)
    for k in (-1, 1):
        m.box((-T - 92, y + k * 74 - 5, -14), (-T - 82, y + k * 74 + 5, 222), 'Clap', TRIM, .8, 1, along=2); m.tube([(-T - 82, y + k * 74, 190), (-T - 60, y + k * 74, 219)], 2.6, 'Clap', TRIM, 6)
        m.box((-T - 90, y + k * 74 - 2.5, 82), (-T, y + k * 74 + 2.5, 88), 'Clap', TRIM, .6, 1, along=0); [m.box((-T - 80 + 13 * i, y + k * 74 - 1.6, -4), (-T - 76.6 + 13 * i, y + k * 74 + 1.6, 83), 'Clap', TRIM, .3, 1, along=2) for i in range(6) if (i, k) != (3, 1)]
    a, b = -T - 112, -T; z0, z1 = 226, 262; p0, p1 = y - 94, y + 94
    m.box((a + 8, p0 + 8, z0 - 8), (a + 18, p1 - 8, z0 + 3), 'Clap', TRIM, .5, 1, along=1)
    m.add([(a, p0, z0), (a, p1, z0), (b, p1, z1), (b, p0, z1), (a, p0, z0 + 6), (a, p1, z0 + 6), (b, p1, z1 + 6), (b, p0, z1 + 6)], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [0, 3, 7, 4], [1, 2, 6, 5]], 'Asphalt'); blanket(s, [(a, p0, z0 + 6), (a, p1, z0 + 6), (b, p1, z1 + 6), (b, p0, z1 + 6)], 17, 5, hang=7, cell=8)
    icicles(s, (a - 1, p0 + 6, z0 + 2), (a - 1, p1 - 6, z0 + 2), 3, longest=34)
    lampshade(m, (-T, y + 62, 214 - 12), 180, (.045, .05, .05), arm=18)
    Q = gableroof(m, -T, L - T, W0, W1, H, PITCH, 'x', trim=TRIM); s_ = (3, 8)
    for q, k in zip(Q, s_): blanket(s, q, 25, k, bare=.12 if k == 8 else 0)
    for q, k in zip(Q, (1, -1)): e0, e1 = q[0], q[1]; icicles(s, (e0.x + 4, e0.y, e0.z - 9), (e1.x - 4, e1.y, e1.z - 9), 5 + k, longest=52)
    chimney(m, 430, 70, H + 60, H + rise + 78, snow=s); None if moved else meter(right, m, 330)
    if not moved: garden(m, s, y)
    s.at(); [place(n) for n in (N + '_Shell', N + '_Snow', N + '_Dark', N + '_Lit')]
def garden(m, s, y):
    pipe(m, [(300, W1 + 6, 0), (300, W1 + 6, 60)], 2.4)
    # firewood against the right wall, under a sheet of tin
    r = random.Random(5); m.at()
    for i in range(13):
        for j in range(6 if i % 5 else 5): q = r.uniform(5.2, 7.6); m.at((170 + i * 14.5 + r.uniform(-1, 1) + (7 if j % 2 else 0), W1 + 26, 8 + j * 12.6), (0, 0, 0)); m.M = m.M @ Matrix.Rotation(math.pi / 2, 4, 'X'); m.lathe([[q, -20], [q, -20], [q * .97, 20], [q * .97, 20]], 'Bark', tone((.95, .9, .85), r, .2), 8)
    m.at(); m.box((158, W1 + 2, 86), (372, W1 + 54, 87.5), 'Corrugate', (.7, .7, .7), .2); s.at((158, W1 + 28, 87.5)); ridge(s, 0, 214, -27, 27, 0, 17, 9); s.at()
    drifts(s, OUT, 52, 190, 2, clear=[(-T - 70, y, 120)], lee=(0, 1)); s.at()
    for i, z in enumerate((-3, -18)): s.at((-T - 6 - 90 * i, y, z), (0, 0, 90)); ridge(s, -80, 80, 30 if i == 0 else 4, 92 if i == 0 else 32, 0, 5, 20 + i)
LAMPS = [{'at': (-T - 18, -53, 188), 'w': 20, 'size': 3}, {'at': (-90, 78, 150), 'w': 7, 'size': 40, 'lit': True}, {'at': (330, W0 - 80, 150), 'w': 5, 'size': 40, 'lit': True}]
SHOTS = {'front': ((-920, -330, 165), (60, 20, 205), 52, 1.1), 'near': ((-330, 20, 160), (0, -90, 150), 62, 1.0), 'corner': ((-620, 640, 160), (150, 40, 200), 55, 1.25), 'side': ((-420, -760, 170), (230, -100, 190), 55, 1.25), 'road': ((-1900, -900, 170), (200, 60, 260), 40, 1.2)}
TREES = [(300, -640), (720, -420), (820, 330), (150, 720), (620, 760), (980, 20)]
run(globals())
