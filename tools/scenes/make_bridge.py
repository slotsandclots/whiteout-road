#!/usr/bin/env python3
"""Writes the scene "narrows" in data/scenes.json: the last bridge. Two banks with black water between them, the winch hut, the
frame the deck hangs in, the lamp on the far side. What moves is not here: the deck, the handle and whoever waits are built by
WRBridge.inl, which repeats the places in capitals below: keep them, or change both. Plain boxes until it is modelled.

x runs along the road, 0 is the near edge, FAR the far one; y negative is the side of the hut; the road is at 0.
There is no snowfield under this place ("nofield"): the banks are its ground.

Usage: python3 make_bridge.py ; then copy data/scenes.json to WhiteoutRoad/Content/Data
"""
import json, os, re
FAR, WATER = 1426, -430
WOOD, INSIDE, DARK, IRON, SNOW, STONE = [0.075, 0.07, 0.058], [0.16, 0.12, 0.08], [0.035, 0.03, 0.026], [0.03, 0.031, 0.034], [0.72, 0.78, 0.86], [0.16, 0.165, 0.17]
RUST, RED, YELLOW = [0.1, 0.045, 0.025], [0.3, 0.03, 0.02], [0.45, 0.28, 0.03]
P, L = [], []
def box(at, size, color, **k): P.append(dict(shape='box', at=at, size=size, color=color, **k))
def rod(at, wide, high, color, **k): P.append(dict(shape='cylinder', at=at, size=[wide, wide, high], color=color, **k))
def ball(at, size, color, **k): P.append(dict(shape='sphere', at=at, size=size, color=color, **k))
def light(at, cd, radius, color, **k): L.append(dict(at=at, cd=cd, radius=radius, color=color, **k))

# the two banks, their stone edges, the water
for x0, x1 in ((-11000, -16), (FAR + 16, 13000)): box([(x0 + x1) / 2, 0, -253], [x1 - x0, 15000, 500], SNOW, surface='snow_ground', tile=40)
for x, s in ((0, -1), (FAR, 1)):
    box([x + s * 40, 0, -221], [80, 860, 440], STONE) # where the bridge stands: just under the road
    for y in (-2215, 2215): box([x + s * 34, y, -240], [60, 3560, 470], STONE)
    box([x + s * 7, 0, -2], [14, 780, 6], IRON)
box([FAR / 2, 0, WATER], [FAR + 40, 15000, 10], [0.004, 0.008, 0.013])
for i, (x, y, r, w) in enumerate(((250, 640, 20, 240), (560, 930, -35, 320), (920, 560, 60, 210), (1130, -720, 10, 300), (420, -640, 75, 260), (800, -1040, -20, 380), (1210, 260, 40, 170), (180, -1250, 12, 300), (700, 1500, 48, 420), (1000, 1900, -10, 360))):
    box([x, y, WATER + 9], [w, w * 0.7, 12], [0.5, 0.6, 0.68], rot=[0, r, 0]) # ice
    box([x + 8, y - 5, WATER + 17], [w * 0.8, w * 0.52, 8], SNOW, rot=[0, r + 14, 0])

# the frame at the near edge: two towers, a beam across, a red lamp on each
for y in (-352, 352):
    for x in (-74, -20): box([x, y, 380], [16, 20, 760], RUST)
    for z in range(60, 760, 116): box([-47, y, z], [66, 9, 9], RUST, rot=[44 if (z // 116) % 2 else -44, 0, 0])
    ball([-47, y, 786], [24, 24, 26], [1, 0.07, 0.03], glow=9)
box([-47, 0, 748], [44, 724, 40], RUST); box([-47, 0, 771], [50, 724, 8], SNOW)
light([-47, -330, 730], 12, 1500, [1, 0.12, 0.05], haze=1.4, shadow=False); light([-47, 330, 730], 12, 1500, [1, 0.12, 0.05], haze=1.4, shadow=False)

# the hut: x -330 to -60, y -640 to -400. The doorway looks at the road, the window at the bridge
box([-195, -520, 1], [278, 248, 6], DARK)
box([-195, -640, 122], [280, 10, 244], WOOD); box([-330, -520, 122], [10, 250, 244], WOOD)
box([-262, -400, 122], [132, 10, 244], WOOD); box([-74, -400, 122], [38, 10, 244], WOOD); box([-144, -400, 227], [110, 10, 34], WOOD)
box([-60, -520, 47], [10, 250, 94], WOOD); box([-60, -520, 219], [10, 250, 50], WOOD); box([-60, -616, 144], [10, 58, 104], WOOD); box([-60, -424, 144], [10, 58, 104], WOOD)
box([-60, -520, 95], [22, 142, 4], DARK); box([-60, -520, 144], [4, 4, 100], DARK)
box([-195, -633, 122], [262, 3, 240], INSIDE); box([-323, -520, 122], [3, 232, 240], INSIDE)
box([-195, -520, 250], [316, 292, 12], DARK); box([-195, -520, 268], [326, 302, 26], SNOW)
for x in (-203, -87): box([x, -396, 105], [10, 8, 212], INSIDE)
box([-226, -380, 105], [106, 5, 206], WOOD, rot=[0, 4, 0]) # the door, open, against the wall
box([-144, -372, 7], [120, 46, 14], STONE) # the step
# the winch: a frame, a drum, two wheels, a cable out through the wall. The handle itself is in WRBridge.inl
for y in (-588, -460): box([-100, y, 52], [16, 8, 104], IRON); box([-92, y, 5], [60, 14, 10], IRON)
rod([-84, -524, 74], 34, 112, RUST, rot=[0, 0, 90])
for y in (-578, -470): rod([-88, y, 80], 58, 6, IRON, rot=[0, 0, 90])
box([-62, -524, 76], [44, 3, 3], IRON)
box([-300, -430, 20], [40, 34, 40], WOOD); box([-306, -600, 88], [30, 60, 4], WOOD); rod([-306, -604, 98], 12, 16, RED)
rod([-196, -520, 236], 3, 24, DARK); ball([-196, -520, 219], [11, 11, 14], [1, 0.7, 0.36], glow=7)

# signs, and the lamp on the far side
box([-760, 470, 120], [8, 8, 240], STONE); box([-764, 470, 210], [4, 110, 110], YELLOW, rot=[0, 0, 45])
for y in (-470, 470): box([-60, y, 60], [10, 10, 120], STONE); box([-60, y, 110], [12, 12, 20], RED)
rod([1640, -470, 260], 14, 520, IRON); box([1640, -420, 516], [22, 110, 12], IRON); box([1640, -380, 507], [30, 44, 8], [1, 0.74, 0.42], glow=8)
light([1640, -384, 496], 150, 1900, [1, 0.72, 0.42], to=[1560, 20, 0], cone=66, haze=1.0, shadow=True)
rod([2080, 500, 130], 10, 260, STONE); box([2076, 500, 230], [6, 260, 90], [0.02, 0.12, 0.05]); box([2072, 500, 230], [3, 244, 5], [0.6, 0.62, 0.6])
# Port Ansel, a long way off: a few windows
for i in range(16): box([7000 + 260 * (i % 4), 1500 + 330 * i, 60 + 46 * (i % 3)], [10, 30, 26], [1, 0.7, 0.4], glow=6)
# where the banks end the sound begins; the ferry lies out there with everything lit
box([FAR / 2, -17600, WATER - 1], [30000, 20200, 10], [0.004, 0.008, 0.013])
FX, FY = 2300, -13200
box([FX, FY, WATER + 150], [4300, 900, 300], [0.012, 0.013, 0.016]); box([FX - 120, FY, WATER + 420], [3500, 760, 240], [0.1, 0.105, 0.115]); box([FX - 200, FY, WATER + 640], [2500, 620, 200], [0.1, 0.105, 0.115]); box([FX + 760, FY, WATER + 830], [420, 520, 180], [0.1, 0.105, 0.115]); rod([FX - 700, FY, WATER + 900], 230, 340, [0.02, 0.02, 0.024])
for z, x0, n in ((400, -1700, 17), (620, -1280, 11)):
    for i in range(n): box([FX + x0 + 200 * i, FY + 384, WATER + z], [110, 10, 62], [1, 0.8, 0.52], glow=7)
box([FX + 760, FY + 264, WATER + 850], [360, 8, 60], [1, 0.8, 0.52], glow=4); ball([FX - 700, FY, WATER + 1180], [40, 40, 40], [1, 0.9, 0.7], glow=10)
box([FX, FY + 620, WATER + 5.4], [3300, 420, 1], [0.5, 0.33, 0.16], glow=0.5) # and on the water
# the light in the hut: it falls out of the door across the snow, and that is most of what there is
light([-196, -520, 204], 9, 700, [1, 0.6, 0.3], haze=0.4, shadow=True)
# a work lamp on a nail beside the window: without it a face in the window is only a shape
box([-70, -462, 186], [9, 9, 14], [0.05, 0.05, 0.055]); light([-80, -464, 180], 4, 330, [1, 0.66, 0.36], haze=0.2, shadow=False)
light([-160, -600, 200], 170, 1500, [1, 0.6, 0.3], to=[-120, -120, 0], cone=58, haze=0.9, shadow=True)

S = dict(on=True, origin=[0, 620000, 0], nofield=True, nobodies=True, moon=0.17, exposure=1.0, fill=[-22, 118, 1.3], car=dict(at=[-900, 70], yaw=0, lamps=0.7, cabin=1.1, shadows=True), player=[-96, -196],
    spots=[dict(at=a) for a in ([-236, -262], [-92, -306], [-300, -168], [-354, -270], [-118, -62], [-404, -126], [-330, -52], [-440, -240])],
    shots=[{'from': [-270, 306, 150], 'look': [-136, -300, 140], 'fov': 62}, {'from': [-80, 40, 150], 'look': [-230, -290, 120], 'fov': 58}, {'from': [-560, -300, 150], 'look': [-60, -170, 130], 'fov': 56}],
    roads=[{'from': [-9250, 0], 'to': [-1550, 0]}, {'from': [FAR + 6, 0], 'to': [FAR + 7706, 0]}],
    rails=[{'from': [-2600, 398], 'to': [-110, 398]}, {'from': [-2600, -398], 'to': [-1000, -398]}, {'from': [FAR + 40, 398], 'to': [FAR + 2600, 398]}, {'from': [FAR + 260, -398], 'to': [FAR + 2600, -398]}],
    trees=dict(seed=1911, count=150, gap=340, size=[0.42, 0.9], area=[-4600, -3600, 6200, 3600], keep=[[-220, -9000, FAR + 220, 9000], [-9000, -560, 9000, 560], [-1700, -1000, 0, 0], [-1500, 0, 0, 1100], [FAR, -1100, FAR + 1100, 1100]], clear=[]),
    snow=[dict([('from', [-900, -396]), ('size', [840, 330]), ('step', 12), ('flat', [{'at': [-145, -372], 'r': [60, 130], 'z': 0.6}]), ('trails', [[[-560, -60], [-150, -330]], [[-150, -330], [-20, -120]]])])],
    dry=[[-330, -640, -10, -60, -400, 250]], sound=dict(wind=0.85), set=dict(props=P, lights=L))
one = lambda v: json.dumps(v)
rows = lambda name, v, pad: ['%s"%s": [' % (pad, name)] + ['%s %s%s' % (pad, one(x), ',' if i < len(v) - 1 else '') for i, x in enumerate(v)] + [pad + ']']
out = ['  "narrows": {'] + ['   "%s": %s,' % (k, one(S[k])) for k in ('on', 'origin', 'nofield', 'nobodies', 'moon', 'exposure', 'fill', 'car', 'player')]
for k in ('spots', 'shots', 'roads', 'rails'): r = rows(k, S[k], '   '); r[-1] += ','; out += r
out += ['   "%s": %s,' % (k, one(S[k])) for k in ('trees', 'snow', 'dry', 'sound')] + ['   "set": {'] + rows('props', P, '    ')
out[-1] += ','; out += rows('lights', L, '    ') + ['   }', '  },', '']
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'scenes.json')
raw = open(path, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in raw else '\n'; t = raw.replace('\r\n', '\n')
t = re.sub(r'  "narrows": \{\n.*?\n  \},\n', '', t, flags=re.S)
at = t.index('  "gas_stop": {\n'); t = t[:at] + '\n'.join(out) + t[at:]
json.loads(t.lstrip('\ufeff')); open(path, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl)); print('narrows:', len(P), 'parts')
