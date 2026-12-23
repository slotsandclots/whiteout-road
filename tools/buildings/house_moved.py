"""The wooden house of house.py, lifted off its cellar for a truck trailer (`s_house`). Its zero is the top of the trailer's deck, its porch looks to -x.
python house_moved.py look front,side,below [full] [lit]"""
from bkit import *
import house
NAME = 'house_moved'
GLOWS = house.GLOWS
UP = 46; OUT = (-250, house.W0, house.L, house.W1)      # the floor lies this high over the deck
def build():
    house.build(moved=True)
    for p in PLACED: p['at'][2] += UP
    b = Model('HouseMoved_Beams'); r = random.Random(3); W0, W1, L = house.W0, house.W1, house.L
    for y in (-150, 150): b.box((-T - 60, y - 9, 0), (L + 50, y + 9, 3), 'Rust', (.32, .12, .05), .4); b.box((-T - 60, y - 9, 27), (L + 50, y + 9, 30), 'Rust', (.32, .12, .05), .4); b.box((-T - 60, y - 1.2, 3), (L + 50, y + 1.2, 27), 'Rust', (.32, .12, .05), .3)
    for i in range(12): x = -T + 14 + i * (L - 28) / 11; b.box((x - 3, W0 + 3, 30), (x + 3, W1 - 3, 45), 'Pine', tone((.50, .44, .36), r, .15), .5, 1, along=1)
    b.box((-T, W0, 30), (-T + 9, W1, 46), 'Pine', (.45, .40, .33), .6, 1, along=1); b.box((L - T - 9, W0, 30), (L - T, W1, 46), 'Pine', (.45, .40, .33), .6, 1, along=1); [b.box((-T, y, 30), (L - T, y + 8, 46), 'Pine', (.45, .40, .33), .6, 1, along=0) for y in (W0, W1 - 8)]
    # what was cut off: pipes, a drain, wires, insulation hanging in rags
    b.tube(curve([(180, 40, 44), (180, 40, 20), (184, 46, 6), (190, 60, 4)], 4), 2.4, 'Rust', (.45, .22, .10), 8); b.tube([(420, -60, 44), (420, -60, 8)], 5, 'Rust', IRON, 10); b.tube([(440, -70, 44), (440, -70, 16)], 1.4, 'Rust', (.45, .22, .10), 8)
    for i in range(16):
        x, y, l, w = r.uniform(20, L - 60), r.choice((W0 + 2, W1 - 2)), r.uniform(12, 32), r.uniform(12, 40); q = r.uniform(0, 6); b.sheet(lambda a, c: (x + w * a + 3 * math.sin(4 * c + q), y + 3 * math.sin(3 * c + q + 2 * a), 34 - (l * (.7 + .3 * math.sin(7 * a + q))) * c), 6, 5, 'Wool', tone((.34, .25, .22), r, .2), size=(w, l))
    # chains over the sills, crossed boards on the big window
    for x in (60, 560):
        for k in (-1, 1): P_ = curve([(x, k * (W1 + 1), 40), (x, k * (W1 + 5), 20), (x, k * (W1 - 6), 0)], 5); b.tube(P_, 1.8, 'Rust', IRON, 6)
    m = MODELS['HouseMoved_Shell']; m.at(); [m.tube([(-T - 5, 8, z0), (-T - 5, 147, z1)], 5, 'Pine', (.62, .52, .38), 4) for z0, z1 in ((104, 188), (188, 104))]
    m.at((-T, 214, 262), (0, 0, 180)); m.box((0, -34, -16), (3, 34, 16), 'Clap', (.40, .30, .05), .5); m.at()      # OVERSIZE LOAD goes here, by the signs thread
    s = MODELS['HouseMoved_Snow']; [icicles(s, (-T, y, 30), (L - T, y, 30), int(abs(y)) + k, longest=26) for k, y in enumerate((W0, W1))]; s.at(); place('HouseMoved_Beams')
GROUND = -118
def flat():
    """A plain deck and wheels to stand in for the trailer in the pictures. Never exported."""
    d = Model('Stand_In'); d.box((-420, -128, -22), (760, 128, 0), 'Rust', (.12, .12, .13), 2); [d.box((-420, y - 7, -56), (760, y + 7, -22), 'Rust', (.12, .12, .13), 1) for y in (-52, 52)]
    for x in (430, 545, 660):
        for y in (-96, 96): M = d.at((x, y, -70)).M.copy(); d.M = M @ Matrix.Rotation(math.pi / 2, 4, 'X'); d.lathe([[.1, -20], [26, -20], [30, -26], [48, -26], [50, -22], [50, 22], [48, 26], [30, 26], [26, 20], [.1, 20]], 'Plain', (.022, .022, .024), 28)
    place('Stand_In')
EXTRA = flat
LAMPS = [{'at': (-T - 18, -53, 188 + UP), 'w': 22, 'size': 3}, {'at': (-90, 78, 190), 'w': 6, 'size': 40, 'lit': True}, {'at': (330, house.W0 - 80, 190), 'w': 5, 'size': 40, 'lit': True}]
SHOTS = {'front': ((-1150, -480, 50), (80, 10, 190), 52, 1.5), 'side': ((-250, -1250, 50), (240, -100, 170), 52, 1.6), 'below': ((-500, 560, -40), (100, 180, 60), 60, 1.5)}
TREES = [(1000, -900), (1100, 0), (900, 800), (100, 1000), (400, 1000)]
run(globals())
