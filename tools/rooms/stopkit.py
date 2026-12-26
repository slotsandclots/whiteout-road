"""What the rooms of the stops share: more surfaces, stand-in people, the pictures, and the way into the game.
A room file does `from stopkit import *`, fills NAME, GLOW, ATLAS, STAGE, GAME_LIGHTS and SHOTS, has build(), and ends with `run(globals())`.

    python <room>.py look cam0,cam1,near_x [full] [bare]    pictures into <work>/out/<room>_<picture>.jpg
    python export_stop.py <room>                            models, surfaces, and the room in data/stop_sets.json

cam0, cam1... are the cameras of STAGE['shots']; a picture shows them as the game does, tilted down by 0.12 of the angle."""
import sys, os, math, random
import kit
import numpy as np
kit.SIZE.update({'Carton': 60, 'Shoptile': 120, 'Gym': 240, 'Concrete': 240, 'Brick': 100, 'Canvas': 24})
# every room that has writing brings one picture of its own for all of it: T_<name>_D.png, painted by its *_signs.py
kit.PRINTS = tuple(dict.fromkeys((*kit.PRINTS, 'Back', 'Pharm', 'Shop', 'School', 'Wash', 'Grow', 'Cell', 'Vet', 'Books', 'Bank', 'Motel', 'Farm', 'Garage', 'Depot', 'Clinic', 'Store', 'Lodge', 'Chapel', 'Mill', 'Boat', 'Cottage', 'Wedding', 'Market', 'Home')))
from kit import *
from diner import wall
GLOW.clear()        # the diner's own; a room names its glowing surfaces itself, with names no other room uses for another colour

def light(at, cd, radius, color, haze=.3, shadow=False, **k):
    """A lamp of the game. cd: candela. With to and cone (half its angle, degrees) it is a spot. flicker, phase, stutter: docs/scenes.md."""
    return {'at': list(at), 'cd': cd, 'radius': radius, 'color': list(color), 'haze': haze, 'shadow': shadow, **k}

def person(m, at, yaw=0, tint=(.10, .12, .18), h=176, sit=None):
    """Somebody in a coat, plain, only for judging size, light and what they hide. Never exported."""
    x, y = at[:2]; z = at[2] if len(at) > 2 else 0; m.at((x, y, z), (0, 0, yaw)); s = h / 176; skin = (.45, .29, .21); d = (.035, .036, .045)
    if sit is None:
        for k in (-1, 1): m.tube([(0, k * 9 * s, 92 * s), (1, k * 10 * s, 50 * s), (-1, k * 11 * s, 8)], [9 * s, 7.5 * s, 6 * s], 'Wool', d, 10); m.ball((5, k * 11 * s, 5), (14, 6, 6), 'Plain', d, 12, 8)
        b = 0
    else:
        b = sit - 92 * s
        for k in (-1, 1): m.tube([(0, k * 9 * s, sit + 4), (42 * s, k * 11 * s, sit + 5), (44 * s, k * 11 * s, max(8, sit - 38 * s))], [9 * s, 7.5 * s, 6 * s], 'Wool', d, 10); m.ball((50 * s, k * 11 * s, max(5, sit - 41 * s)), (14, 6, 6), 'Plain', d, 12, 8)
    m.at((x, y, z + b), (0, 0, yaw))
    m.lathe([[1, 74 * s], [21 * s, 75 * s], [21.5 * s, 92 * s], [20 * s, 112 * s], [21 * s, 136 * s], [15 * s, 146 * s], [7 * s, 151 * s]], 'Wool', tint, 20)
    for k in (-1, 1): m.tube([(0, k * 20 * s, 139 * s), (2, k * 26 * s, 113 * s), (12 * s, k * 23 * s, 90 * s)], [7.5 * s, 6.5 * s, 5 * s], 'Wool', tint, 10); m.ball((14 * s, k * 22.5 * s, 85 * s), (5, 4, 6), 'Plain', skin, 10, 8)
    m.ball((2, 0, 163 * s), (10 * s, 8 * s, 12 * s), 'Plain', skin, 16, 12); m.ball((0, 0, 169 * s), (11 * s, 9.5 * s, 9 * s), 'Knit', tuple(.6 * c for c in tint), 16, 10); m.at()

COATS = [(.05, .08, .16), (.16, .10, .06), (.13, .14, .13), (.17, .04, .05), (.05, .11, .08), (.13, .09, .16), (.18, .16, .11), (.05, .05, .06)]
def crowd(G):
    """The player and five others on their spots, and whoever else the room names in EXTRA as (at, yaw, sit)."""
    S = G['STAGE']; m = Model('People'); mid = np.mean([s['at'][:2] for s in S['spots'][:5]], 0); face = lambda p: math.degrees(math.atan2(mid[1] - p[1], mid[0] - p[0]))
    for i, s in enumerate([{'at': S['player']}] + S['spots'][:5]): person(m, s['at'], s.get('yaw', face(s['at']) + (35, -20, 15)[i % 3]), COATS[i], (178, 168, 183, 172, 164, 180)[i], s.get('sit'))
    for i, (at, yaw, sit) in enumerate(G.get('EXTRA', [])): person(m, at, yaw, COATS[(6 + i) % 8], 170, sit)
    place('People')

def night(G):
    """What is outside: deep blue sky and snow. OUT = (x0, y0, x1, y1), the house itself, is kept free of snow."""
    a, b, c, d = G['OUT']; m = Model('Night')
    for x0, y0, x1, y1 in ((-2500, -2500, a, 2500), (c, -2500, c + 2500, 2500), (a, -2500, c, b), (a, d, c, 2500)): m.sheet(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, -9 + 4 * math.sin(u * 31 + v * 7) * math.sin(v * 27)), 60, 60, 'Snow', size=(x1 - x0, y1 - y0))
    place('Night'); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*G.get('SKY', (.010, .018, .038)), 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0

def look(G, names, full=False, bare=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); GLOW.update(G['GLOWS']); G['build']()
    if not bare: crowd(G)
    night(G); T_ = assemble(); count = {}
    for q in PLACED: count[q['model']] = count.get(q['model'], 0) + 1
    own = {k: v for k, v in T_.items() if k not in ('People', 'Night')}; print('models', len(own), 'triangles', sum(own.values()), 'on screen', sum(own[k] * count[k] for k in own), sorted(own.items(), key=lambda q: -q[1])[:8])
    for l in G['GAME_LIGHTS']: lamp(l['at'], l['cd'] * 2.4, l['color'], 8, **({'to': l['to'], 'cone': 2 * l['cone']} if 'to' in l else {}))
    S = dict(G['SHOTS'])
    for i, s in enumerate(G['STAGE']['shots']):
        f = s['fov']; d = np.subtract(s['look'], s['from']).astype(float); p = math.atan2(d[2], math.hypot(d[0], d[1])) - math.radians(.12 * f); r = math.hypot(d[0], d[1]); S['cam%d' % i] = (s['from'], (s['from'][0] + d[0], s['from'][1] + d[1], s['from'][2] + r * math.tan(p)), f, G.get('BRIGHT', .5))
    os.makedirs(WORK + 'out', exist_ok=True); bpy.context.scene.render.threads_mode = 'AUTO'
    for n in names: e, l, f, x = S[n]; shot(WORK + 'out/%s_%s.jpg' % (G['NAME'], n), e, l, f, (1600, 900) if full else (960, 540), 40 if full else 24, x)

def run(G):
    if G['__name__'] == '__main__' and sys.argv[1:2] == ['look']: look(G, sys.argv[2].split(','), 'full' in sys.argv, 'bare' in sys.argv)
