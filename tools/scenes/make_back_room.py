#!/usr/bin/env python3
"""Writes the scene "back_room" in data/scenes.json: one room with an iron stove, two doors and a kitchen table, for the nights
n_above, n_chimney and n_chair, and a flat roof beside it for n_above. Plain boxes until it is modelled (tools/rooms); the places
of the doors, the stove and the table are repeated in WRNights.inl (RoStove, RoDoor, RoFront, RoTable, RoRoof): keep them, or change both.

Usage: python3 make_back_room.py ; then copy data/scenes.json to WhiteoutRoad/Content/Data
"""
import json, os, re
WOOD, DARK, PLASTER, IRON, SNOW, TIN = [0.11, 0.068, 0.04], [0.06, 0.036, 0.022], [0.27, 0.25, 0.2], [0.022, 0.022, 0.025], [0.72, 0.78, 0.86], [0.2, 0.21, 0.23]
P, L = [], []
def box(at, size, color, **k): P.append(dict(shape='box', at=at, size=size, color=color, **k))
def rod(at, wide, high, color, **k): P.append(dict(shape='cylinder', at=at, size=[wide, wide, high], color=color, **k))
def ball(at, size, color, **k): P.append(dict(shape='sphere', at=at, size=size, color=color, **k))
W, H, UP = 620, 230, 262 # x from 0 to W, y from -H to H
box([W / 2, 0, -4], [W, 2 * H, 8], WOOD)
for i in range(1, 11): box([W / 2, -H + 42 * i, 0.2], [W, 1.2, 0.6], DARK)
box([W / 2, 0, UP + 4], [W + 24, 2 * H + 24, 8], PLASTER)
for x in range(80, W, 150): box([x, 0, UP - 6], [14, 2 * H, 12], DARK)
# west, with the front door in it; north, with the bedroom door; east; south, with the window
box([-6, -195, UP / 2], [12, 70, UP], PLASTER); box([-6, 80, UP / 2], [12, 300, UP], PLASTER); box([-6, -115, 234], [12, 90, UP - 206], PLASTER)
box([52, H + 6, UP / 2], [104, 12, UP], PLASTER); box([408, H + 6, UP / 2], [424, 12, UP], PLASTER); box([150, H + 6, 234], [92, 12, UP - 206], PLASTER)
box([W + 6, 0, UP / 2], [12, 2 * H + 24, UP], PLASTER)
box([W / 2, -H - 6, UP / 2], [W, 12, UP], PLASTER)
for x, y, s in ((-6, -162, [16, 7, 208]), (-6, -68, [16, 7, 208]), (-6, -115, [16, 100, 7]), (102, H + 6, [7, 16, 208]), (198, H + 6, [7, 16, 208]), (150, H + 6, [100, 16, 7])): box([x, y, 208 if s[2] == 7 else 104], s, DARK)
box([330, -H, 145], [116, 3, 92], [0.03, 0.045, 0.075]); box([330, -H + 2, 145], [116, 4, 4], DARK); box([330, -H + 2, 145], [4, 4, 92], DARK)
for z in (97, 193): box([330, -H + 3, z], [130, 8, 7], DARK)
for x in (270, 390): box([x, -H + 3, 145], [7, 8, 100], DARK)
# the bedroom behind the door: a bed, and that is all
box([150, 350, -4], [320, 240, 8], WOOD); box([150, 476, UP / 2], [320, 12, UP], PLASTER); box([-14, 350, UP / 2], [12, 240, UP], PLASTER); box([314, 350, UP / 2], [12, 240, UP], PLASTER); box([150, 350, UP + 4], [340, 260, 8], PLASTER)
box([240, 390, 24], [100, 160, 48], DARK); box([240, 384, 52], [96, 150, 12], [0.2, 0.22, 0.28]); ball([240, 442, 62], [62, 34, 16], [0.5, 0.48, 0.42])
# the stove: its door faces the room, and the pipe goes up through the ceiling
box([505, 150, 52], [64, 56, 66], IRON); box([505, 150, 87], [72, 64, 5], IRON)
for x in (480, 530):
    for y in (128, 172): box([x, y, 10], [6, 6, 20], IRON)
box([472, 150, 50], [3, 34, 30], [1.0, 0.36, 0.08], glow=5); box([468, 178, 50], [4, 30, 36], IRON, rot=[0, 62, 0])
rod([518, 150, 176], 17, 174, IRON); rod([518, 150, 118], 20, 5, TIN); rod([518, 150, 258], 26, 6, TIN)
box([560, 60, 16], [70, 46, 32], WOOD) # wood for it
for i in range(5): rod([540 + 12 * (i % 3), 60, 38 + 11 * (i // 3)], 11, 50, WOOD, rot=[0, 0, 90])
# the table, a lamp on it, a shelf with jars
box([560, -140, 74], [84, 120, 5], WOOD)
for x in (526, 594):
    for y in (-192, -88): box([x, y, 36], [6, 6, 72], WOOD)
rod([572, -170, 84], 11, 14, TIN); ball([572, -170, 98], [9, 9, 14], [1, 0.72, 0.42], glow=5)
box([606, -20, 150], [24, 110, 4], WOOD); box([606, -20, 186], [24, 110, 4], WOOD)
for i in range(7): rod([606, -64 + 15 * i, 160 + 36 * (i % 2)], 10, 16, [[0.3, 0.05, 0.03], [0.32, 0.2, 0.04], [0.1, 0.14, 0.05]][i % 3])
# where people have been lying
for x, y, r, c in ((372, 58, 12, [0.13, 0.05, 0.04]), (392, 196, -8, [0.06, 0.08, 0.12]), (330, 128, 4, [0.1, 0.1, 0.06])): box([x, y, 4], [176, 62, 7], c, rot=[0, r, 0]); ball([x - 74, y, 12], [34, 46, 15], [0.3, 0.28, 0.24], rot=[0, r, 0])
# snow on it, and round the house
box([W / 2, 0, UP + 24], [W + 90, 2 * H + 90, 34], SNOW); ball([-60, -300, 0], [260, 200, 90], SNOW); ball([-50, 120, 0], [150, 420, 100], SNOW); box([-60, -115, -5], [120, 130, 12], DARK)
# the flat roof, seen from its own edge
box([300, 1900, 140], [900, 640, 280], [0.2, 0.065, 0.045]); box([300, 1900, 284], [900, 640, 10], SNOW)
for y in (1576, 2224): box([300, y, 292], [924, 20, 44], [0.17, 0.06, 0.045]); box([300, y, 317], [930, 28, 7], SNOW)
for x in (-160, 760): box([x, 1900, 292], [20, 660, 44], [0.17, 0.06, 0.045]); box([x, 1900, 317], [28, 668, 7], SNOW)
rod([560, 2060, 330], 24, 90, TIN); ball([560, 2060, 378], [38, 38, 16], SNOW)
def light(at, cd, radius, color, **k): L.append(dict(at=at, cd=cd, radius=radius, color=color, **k))
light([438, 150, 58], 17, 900, [1, 0.5, 0.2], haze=0.5, shadow=True)
light([560, -168, 118], 7, 700, [1, 0.74, 0.45], haze=0.3, shadow=True)
light([330, -300, 220], 9, 900, [0.5, 0.65, 1], haze=0.2, shadow=False)
light([100, 1500, 640], 60, 2200, [0.55, 0.68, 1], haze=0.3, shadow=True)

S = dict(on=True, origin=[0, 600000, 0], moon=0.12, exposure=0.95, fill=[-24, 60, 0.9], car=dict(at=[-620, -520], yaw=20, lamps=0, cabin=0), player=[270, -60],
    spots=[dict(at=a) for a in ([350, -20], [236, 40], [410, -80], [196, -40], [300, 96], [160, 60], [440, -170], [180, -150])],
    shots=[{'from': [40, -190, 150], 'look': [440, 60, 100], 'fov': 66}, {'from': [590, 20, 145], 'look': [200, 0, 105], 'fov': 66}, {'from': [40, 190, 145], 'look': [420, -40, 105], 'fov': 66}],
    trees=dict(seed=2024, count=70, gap=340, size=[0.42, 0.86], area=[-3600, -3600, 4800, 4800], keep=[[-900, -900, 1500, 2600]], clear=[]),
    dry=[[0, -230, -20, 620, 230, 262], [0, 230, -20, 310, 470, 262]], sound=dict(wind=0.35), set=dict(props=P, lights=L))
one = lambda v: json.dumps(v)
rows = lambda name, v, pad: ['%s"%s": [' % (pad, name)] + ['%s %s%s' % (pad, one(x), ',' if i < len(v) - 1 else '') for i, x in enumerate(v)] + [pad + ']']
out = ['  "back_room": {'] + ['   "%s": %s,' % (k, one(S[k])) for k in ('on', 'origin', 'moon', 'exposure', 'fill', 'car', 'player')]
for k in ('spots', 'shots'): r = rows(k, S[k], '   '); r[-1] += ','; out += r
out += ['   "%s": %s,' % (k, one(S[k])) for k in ('trees', 'dry', 'sound')] + ['   "set": {'] + rows('props', P, '    ')
out[-1] += ','; out += rows('lights', L, '    ') + ['   }', '  },', '']
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'scenes.json')
raw = open(path, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in raw else '\n'; t = raw.replace('\r\n', '\n')
t = re.sub(r'  "back_room": \{\n.*?\n  \},\n', '', t, flags=re.S)
at = t.index('  "gas_stop": {\n'); t = t[:at] + '\n'.join(out) + t[at:]
json.loads(t.lstrip('\ufeff')); open(path, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl)); print('back_room:', len(P), 'parts')
