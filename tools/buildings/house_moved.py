"""The wooden house of house.py, lifted off its cellar for a truck trailer (`s_house`). Its zero is the middle of the walls, on top of the trailer's beams, 105 above the road, its porch looks to -x.
python house_moved.py look front,side,below [full] [lit]"""
from bkit import *
import house
NAME = 'house_moved'
GLOWS = house.GLOWS
UP = 20; MID = house.T - house.L / 2; OUT = (-250, house.W0, house.L, house.W1)      # the floor lies this high over the sill; the middle of the walls is x = 0
def build():
    house.build(moved=True)
    for p in PLACED: p['at'][2] += UP
    b = Model('HouseMoved_Sill'); r = random.Random(3); W0, W1, L = house.W0, house.W1, house.L
    for i in range(12): x = -T + 14 + i * (L - 28) / 11; b.box((x - 3, W0 + 3, 4), (x + 3, W1 - 3, 19), 'Pine', tone((.50, .44, .36), r, .15), .5, 1, along=1)
    b.box((-T, W0, 0), (-T + 9, W1, 20), 'Pine', (.45, .40, .33), .6, 1, along=1); b.box((L - T - 9, W0, 0), (L - T, W1, 20), 'Pine', (.45, .40, .33), .6, 1, along=1); [b.box((-T, y, 0), (L - T, y + 8, 20), 'Pine', (.45, .40, .33), .6, 1, along=0) for y in (W0, W1 - 8)]
    # what was cut off: pipes, a drain, wires, insulation hanging in rags
    b.tube(curve([(180, 40, 18), (180, 40, -10), (184, 46, -26), (190, 60, -30)], 4), 2.4, 'Rust', (.45, .22, .10), 8); b.tube([(420, -60, 18), (420, -60, -30)], 5, 'Rust', IRON, 10); b.tube([(440, -70, 18), (440, -70, -24)], 1.4, 'Rust', (.45, .22, .10), 8)
    for i in range(16):
        x, y, l, w = r.uniform(20, L - 60), r.choice((W0 + 2, W1 - 2)), r.uniform(12, 32), r.uniform(12, 40); q = r.uniform(0, 6); b.sheet(lambda a, c: (x + w * a + 3 * math.sin(4 * c + q), y + 3 * math.sin(3 * c + q + 2 * a), 8 - (l * (.7 + .3 * math.sin(7 * a + q))) * c), 6, 5, 'Wool', tone((.34, .25, .22), r, .2), size=(w, l))
    # crossed boards on the big window
    m = MODELS['HouseMoved_Shell']; m.at(); [m.tube([(-T - 5, 8, z0), (-T - 5, 147, z1)], 5, 'Pine', (.62, .52, .38), 4) for z0, z1 in ((104, 188), (188, 104))]
    m.at((-T, 178, 240), (0, 0, 180)); m.box((0, -34, -16), (3, 34, 16), 'Clap', (.40, .30, .05), .5); m.at()      # OVERSIZE LOAD goes here, by the signs thread
    s = MODELS['HouseMoved_Snow']; [icicles(s, (-T, y, 2), (L - T, y, 2), int(abs(y)) + k, longest=26) for k, y in enumerate((W0, W1))]; s.at(); place('HouseMoved_Sill')
    for p in PLACED: p['at'][0] += MID
GROUND = -105
def flat():
    """Beams and wheels to stand in for the trailer (tools/vehicles makes it) in the pictures. Never exported."""
    d = Model('Stand_In'); [d.box((-560, y - 10, z0), (460, y + 10, z1), 'Rust', (.30, .11, .05), .5) for y in (-150, 150) for z0, z1 in ((-30, -27), (-3, 0))]; [d.box((-560, y - 1.5, -27), (460, y + 1.5, -3), 'Rust', (.30, .11, .05), .3) for y in (-150, 150)]
    for x in (40, 155, 270):
        d.at(); d.box((x - 9, -170, -62), (x + 9, 170, -30), 'Rust', (.12, .12, .13), 2)
        for y in (-150, 150): d.at((x, y, -56)); d.M = d.M @ Matrix.Rotation(math.pi / 2, 4, 'X'); d.lathe([[.1, -20], [26, -20], [30, -26], [46, -26], [48, -22], [48, 22], [46, 26], [30, 26], [26, 20], [.1, 20]], 'Plain', (.022, .022, .024), 28)
    d.at(); place('Stand_In')
EXTRA = flat
LAMPS = [{'at': (MID - T - 18, -53, 188 + UP), 'w': 22, 'size': 3}, {'at': (MID - 90, 78, 170), 'w': 6, 'size': 40, 'lit': True}, {'at': (MID + 330, house.W0 - 80, 170), 'w': 5, 'size': 40, 'lit': True}]
SHOTS = {'front': ((-1500, -560, 40), (-60, 10, 140), 52, 1.5), 'side': ((-650, -1350, 40), (-60, -100, 130), 52, 1.6), 'below': ((-900, 620, -50), (-150, 120, 40), 60, 1.5)}
TREES = [(1000, -900), (1100, 0), (900, 800), (100, 1000), (400, 1000)]
run(globals())
