#!/usr/bin/env python3
"""Writes the rooms of the Avalanche, Hospital and Funeral openings into data/scenes.json.

Usage: python3 tools/scenes/make_rooms.py        (then copy data/scenes.json with CopyData.bat)

The rooms are the last place of each acted intro (data/intro_<opening>.json) as its last picture leaves it: what has been
switched off is gone, what has moved lies where it came to rest, and everybody holds the pose of that moment. Run it again
whenever one of those intros changes; it replaces its scenes and leaves the rest of the file alone. What belongs to
the room only while it is played (where the player stands, the cameras) is written below.
"""
import json, math, os, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, 'tools', 'anim'))
import check_game_moves as moves

def load(name): return json.load(open(os.path.join(ROOT, 'data', name), encoding='utf-8-sig'))
def near(v): return [round(x, 2) if x != int(x) else int(x) for x in v]

# "part": which things of the intro belong to its last place. "drop": what only made sense while the intro ran
ROOMS = {
    'avalanche': {
        'origin': [0, 360000, 0], 'until': 'car', 'moon': 0.13, 'fill': [-24, 60, 0.35],
        'part': lambda at: 7000 < at[0] < 13000, 'player': [8330, 230],
        'shots': [
            {'from': [8008, 10, 40], 'look': [8740, 24, 176], 'fov': 50},
            {'from': [8395, -200, 142], 'look': [8752, -76, 118], 'fov': 50},
            {'from': [8130, -20, 165], 'look': [8760, 8, 146], 'fov': 50},
            {'from': [9060, -50, 156], 'look': [8560, 40, 128], 'fov': 58}],
        'sound': {'wind': 0.5, 'calls': [
            {'sound': 'av_knock', 'who': 'gus', 'first': 2.5, 'every': 7.5, 'vol': 0.6},
            {'sound': 'av_horn', 'who': 'walt', 'first': 5.6, 'every': 11, 'vol': 0.42}]},
        'dry': [[7660, -560, 0, 9340, -5, 450]]},
    'hospital': {
        'origin': [0, 390000, 900], 'until': 'car', 'moon': 0.13, 'fill': [-30, 10, 0.25],
        'part': lambda at: at[1] > 2050, 'player': [-70, 2596],
        'shots': [
            {'from': [-130, 2508, 152], 'look': [420, 2504, 176], 'fov': 55},
            {'from': [206, 2530, 146], 'look': [470, 2486, 132], 'fov': 56},
            {'from': [40, 2466, 146], 'look': [330, 2536, 146], 'fov': 58},
            {'from': [880, 2446, 162], 'look': [330, 2520, 140], 'fov': 52}],
        'sound': {'wind': 0.35, 'calls': [{'sound': 'in_cough', 'first': 14, 'every': 23, 'vol': 0.22}]},
        'dry': [[-300, 2070, -20, 1300, 2930, 400]]},
    'funeral': {
        'origin': [0, 420000, 4], 'until': 'dilemma', 'then': 'church_steps', 'moon': 0.13, 'fill': [-30, 20, 0.3],
        'part': lambda at: True, 'player': [-146, -14],
        'shots': [
            {'from': [-66, -18, 98], 'look': [330, 24, 72], 'fov': 70},
            {'from': [40, 74, 138], 'look': [240, -50, 100], 'fov': 56},
            {'from': [10, 40, 150], 'look': [360, -20, 146], 'fov': 58},
            {'from': [560, -120, 172], 'look': [120, 40, 140], 'fov': 62}],
        'sound': {'wind': 0.7, 'loop': 'fire', 'vol': 0.2, 'calls': [{'sound': 'in_crumble', 'first': 6, 'every': 19, 'vol': 0.35}, {'sound': 'in_toll', 'first': 12, 'every': 26, 'vol': 0.35}]},
        'dry': [[-654, -346, -20, 668, -30, 680], [190, -31, -20, 668, 346, 680]]},
}

# The Ice Road starts in the truck out on the lake, not in a room: the player and Joss in the tilted cab, the trailer going
# under. The others are on the shore, 300 yards off; the landing ('iceroad' in scenes.json) comes once the choice is made.
LAKE_AT = 0 # where the truck ends in the intro, so that the cameras below keep to it; lake() reads it
LAKE_SHOTS = [
    {'from': [1010, -150, 300], 'look': [392, 60, 334], 'fov': 42},
    {'from': [603, 373, 243], 'look': [392, 84, 332], 'fov': 54},      # behind the plow's mirror, through the side window
    {'from': [1240, -560, 320], 'look': [230, 0, 292], 'fov': 54},      # this one and the next look over the plow's bonnet and its lamps
    {'from': [1500, 40, 150], 'look': [420, 85, 300], 'fov': 42}]

def rest(prop):
    """The prop as the last picture has it: its keys and levels come to an end, and its times go."""
    p = {k: v for k, v in prop.items() if k not in ('keys', 'on', 'off', 'levels', 'flicker', 'phase', 'swing', 'grow')}
    scale = [1, 1, 1]
    for key in prop.get('keys', []):
        for name in ('at', 'rot'):
            if name in key: p[name] = near(key[name])
        scale = key.get('scale', scale)
    if scale != [1, 1, 1] and 'size' not in p: p['grown'] = scale
    elif scale != [1, 1, 1]: p['size'] = near([a * b for a, b in zip(p['size'], scale)])
    level = prop.get('levels', [[0, 1]])[-1][1]
    if level != 1:
        if 'cd' in p: p['cd'] = round(p['cd'] * level, 2)
        elif 'glow' in p: p['glow'] = round(p['glow'] * level, 3)
    return p

def settle(props):
    """A holder that has grown: BuildSet knows no scale, so what hangs on it takes it over (none of that is turned)."""
    grown = {p['id']: p.pop('grown') for p in props if 'grown' in p and 'id' in p}
    for p in props:
        if p.get('in') in grown:
            for key in ('at', 'size'):
                if key in p: p[key] = near([a * b for a, b in zip(p[key], grown[p['in']])])
    return props

def gone(thing):
    return 'off' in thing and thing['off'] != 'ring.end' or thing.get('cd') == 0 or thing.get('glow') == 0

def world(person, p):
    """A point of a posed body (right, forward, up as the movements write it) in the room."""
    y = math.radians(person['yaw']); at = person['at'] + [0, 0, 0]
    fwd, left = p[1], p[0]
    return [at[0] + math.cos(y) * fwd + math.sin(y) * left, at[1] + math.sin(y) * fwd - math.cos(y) * left, at[2] + p[2]]

def mirrored(body):
    """The same pose with left and right swapped."""
    swap = {'L': 'R', 'R': 'L'}
    other = lambda k: k[:-1] + swap[k[-1]] if k[-1] in swap and k[:-1] + swap[k[-1]] in body else k
    flip = lambda v: [-v[0], *v[1:]] if isinstance(v, (list, tuple)) and len(v) >= 3 else v
    return {k: flip(body[other(k)]) for k in body}

# which joints a bone lies between, and how far along the middle of what is worn on it is
BONES = {'calf_l': ('knL', 'ftL'), 'calf_r': ('knR', 'ftR'), 'thigh_l': ('hpL', 'knL'), 'thigh_r': ('hpR', 'knR'), 'spine_04': ('hips', 'neck'), 'neck_01': ('neck', 'head')}

def worn(person, body):
    """What somebody wears is a shape that hangs on a bone in the intro. Here they hold still, so it stands where the bone is."""
    for w in person.get('wears', []):
        a, b = (world(person, body[k]) for k in BONES[w['bone']])
        part = {'spine_04': 0.62, 'neck_01': 0.15}.get(w['bone'], 0.55)
        mid = [a[i] + (b[i] - a[i]) * part for i in range(3)]
        x, y, z = w['size']
        if w['bone'] == 'spine_04': rot, size = [0, person['yaw'], 0], [y, z, x]
        else:
            # z runs along the limb
            d = moves.unit(moves.sub(b, a))
            rot = near([math.degrees(math.asin(max(-1, min(1, d[2])))) - 90, math.degrees(math.atan2(d[1], d[0])), 0])
            size = [x, y, z] if 'rot' in w else [y, z, x]
        yield {'shape': w.get('shape', 'sphere'), 'at': near(mid), 'rot': rot, 'size': size, 'color': w['color']}

def room(name, spec):
    intro, mv = load('intro_%s.json' % name), load('moves_%s.json' % name)
    crew = [c['id'] for c in load('opening_%s.json' % name)['crew']]
    ids = {p['id']: p for p in intro['props'] if 'id' in p}
    def here(thing):
        if gone(thing): return False
        if thing.get('in') in ids: return here(ids[thing['in']])
        return 'in' not in thing and spec['part'](thing['at'])
    props = settle([rest(p) for p in intro['props'] if p.get('shape') != 'puff' and here(p)])
    lights = [rest(l) for l in intro['lights'] if here(l)]
    end = {}
    shot = intro['shots'][-1]
    # the last picture lasts as long as what is said in it (WRIntro.cpp reckons the same way while a line has no voice yet)
    said = {l['id']: l['text'] for l in load('radio_lines.json')['scenes'].get(name, {}).get('lines', [])}
    talk = sum(l.get('gap', 0.4) + 0.7 + 0.062 * len(l['text'] if 'text' in l else said[l['line']]) for l in shot.get('talk', []) + shot.get('then', []))
    length = max(shot['min'], shot['lead'] + talk + shot['tail'])
    for person in intro['cast']:
        if person.get('from') != 'ring' or person['who'] == 'player': continue
        act = [d for d in person['does'] if d.get('hold')][-1]
        start = str(act['t'])
        since = float(start[4:] or 0) if start.startswith('ring') else -1e3
        at = min(mv[act['move']]['length'] - 0.01, length - since)
        body = moves.pose(mv[act['move']]['tracks'], at)
        if act.get('mirror'): body = mirrored(body)
        props += worn(person, body)
        if 'torch' in person:
            t = person['torch']; lamp = world(person, [-22, 38, 112]); y, q = math.radians(person['yaw'] + t['yaw']), math.radians(t['pitch'])
            lights.append({'at': near(lamp), 'to': near([lamp[0] + 300 * math.cos(y), lamp[1] + 300 * math.sin(y), lamp[2] + 300 * math.tan(q)]), 'cd': t['cd'], 'radius': 2600, 'cone': 15, 'haze': 3, 'color': [1, 0.95, 0.85]})
        end[person['who']] = {'at': person['at'], 'yaw': person['yaw'], 'move': act['move'], 'moveAt': round(at, 2), **({'mirror': True} if act.get('mirror') else {})}
    # those who are still caught somewhere out of sight come in here once they are free
    free = {'avalanche': {'gus': {'at': [8640, 215], 'yaw': 200}, 'walt': {'at': [8700, -290, 4], 'yaw': 60}}, 'hospital': {'walt': {'at': [905, 2392], 'yaw': 165}}, 'funeral': {'walt': {'at': [150, 90], 'yaw': 0}}}[name]
    spots = [end.pop(who, None) or free[who] for who in crew]
    scene = {'on': True, 'opening': name, 'until': spec['until'], **({'then': spec['then']} if 'then' in spec else {}), 'sound': spec['sound'], 'origin': spec['origin'], 'moon': spec['moon'], 'exposure': 0.9, 'fill': spec['fill'],
             'car': {'at': [0, 0], 'yaw': 0, 'lamps': 0, 'cabin': 0}, 'player': spec['player'], 'spots': spots, 'shots': spec['shots'], 'dry': spec['dry']}
    if end: scene['crowd'] = [{'who': 'mourner_' + who[2:], **v} for who, v in end.items() if who in ('m_hurt', 'm_girl', 'm_man2', 'm_woman')]
    if intro.get('trees') and name == 'avalanche': scene['set_trees'] = intro['trees']
    used = {p['kit'] for p in props if 'kit' in p}
    scene['set'] = {**({'trees': scene.pop('set_trees')} if 'set_trees' in scene else {}), **({'kits': {k: v for k, v in intro['kits'].items() if k in used}} if used else {}), 'props': props, 'lights': lights}
    return scene

def turn(rot, p):
    """A point turned by pitch, yaw and roll the way Unreal does it."""
    (cp, sp), (cy, sy), (cr, sr) = ((math.cos(math.radians(a)), math.sin(math.radians(a))) for a in rot)
    x = [cp * cy, cp * sy, sp]
    y = [sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp]
    z = [-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp]
    return [p[0] * x[i] + p[1] * y[i] + p[2] * z[i] for i in range(3)]

def lake():
    global LAKE_AT
    intro, mv = load('intro_iceroad.json'), load('moves_iceroad.json')
    ids = {p['id']: p for p in intro['props'] if 'id' in p}
    last = rest(next(c for c in intro['cars'] if c['id'] == 'truck'))
    LAKE_AT = last['at'][0]
    truck, lean = near([last['at'][0] - LAKE_AT] + last['at'][1:]), last['rot']
    in_truck = lambda p: near([a + b for a, b in zip(truck, turn(lean, p))])
    def here(t):
        if gone(t): return False
        if t.get('in') == 'truck': return True
        if t.get('in') in ids: return here(ids[t['in']])
        return 'in' not in t and 84500 < t['at'][0] < 93000
    def moved(t):
        t = rest(t)
        if 'in' not in t:
            t['at'] = near([t['at'][0] - LAKE_AT] + t['at'][1:])
            if 'to' in t: t['to'] = near([t['to'][0] - LAKE_AT] + t['to'][1:])
        return t
    props = [{'id': 'truck', 'shape': 'group', 'at': truck, 'rot': lean}] + settle([moved(p) for p in intro['props'] if p.get('shape') != 'puff' and here(p)])
    lights = [moved(l) for l in intro['lights'] if here(l)]
    # the light that shows the open water goes out with that shot of the intro; here the water is still in the picture
    lights += [{'at': [500, -1500, 900], 'to': [-150, 0, 60], 'cd': 150, 'radius': 4200, 'cone': 34, 'haze': 0.5, 'color': [0.45, 0.6, 1]}]
    joss = {'at': in_truck([393, 67, 157]), 'yaw': lean[1], 'pitch': lean[0], 'roll': lean[2], 'move': 'sit_door', 'moveAt': round(mv['sit_door']['length'] - 0.01, 2)}
    crew = [c['id'] for c in load('opening_iceroad.json')['crew']]
    spots = [joss if who == 'joss' else {'at': [300 + 90 * i, -400]} for i, who in enumerate(crew)]
    return {'on': True, 'opening': 'iceroad', 'until': 'choice', 'then': 'iceroad', 'sound': {'wind': 0.55, 'loop': 'ic_water', 'vol': 0.5, 'calls': [{'sound': 'ic_groan', 'first': 5, 'every': 16, 'vol': 0.45}]}, 'only': ['joss'], 'nobodies': True, 'origin': [0, 450000, 0], 'moon': 0.14, 'exposure': 0.9, 'fill': [-26, 200, 0.7],
            'car': {'at': [0, 0], 'yaw': 0, 'lamps': 0, 'cabin': 0}, 'player': [393, 18], 'playerseat': {'at': in_truck([393, -67, 207]), 'yaw': lean[1], 'pitch': lean[0], 'roll': lean[2]}, 'spots': spots, 'shots': LAKE_SHOTS,
            'vehicles': [{'v': 'hauler', 'at': truck[:2], 'z': truck[2], 'yaw': lean[1], 'pitch': lean[0], 'roll': lean[2], 'lamps': 95}], 'set': {'props': props, 'lights': lights}}

def write(scene):
    j = lambda v: json.dumps(v, ensure_ascii=False)
    rows = lambda v, pad: '[\n' + ',\n'.join(pad + ' ' + j(x) for x in v) + '\n' + pad + ']'
    out = []
    for key, v in scene.items():
        if key in ('set', 'own'):
            inner = []
            for k, w in v.items():
                if k == 'kits': inner.append('    "kits": {\n' + ',\n'.join('     %s: %s' % (j(n), rows(p, '     ')) for n, p in w.items()) + '\n    }')
                else: inner.append('    %s: %s' % (j(k), rows(w, '    ') if isinstance(w, list) else j(w)))
            out.append('   "%s": {\n' % key + ',\n'.join(inner) + '\n   }')
        else: out.append('   %s: %s' % (j(key), rows(v, '   ') if key in ('spots', 'shots', 'crowd') else j(v)))
    return '{\n' + ',\n'.join(out) + '\n  }'

if __name__ == '__main__':
    path = os.path.join(ROOT, 'data', 'scenes.json')
    text = open(path, encoding='utf-8', newline='').read()
    mark = ',\n  "avalanche": {'
    text = text.split(mark)[0] if mark in text else text[:text.rindex('\n }\n}')]
    for name, spec in ROOMS.items(): text += ',\n  "%s": %s' % (name, write(room(name, spec)))
    text += ',\n  "iceroad_lake": %s' % write(lake())
    text += '\n }\n}\n'
    json.loads(text)
    open(path, 'w', encoding='utf-8', newline='').write(text)
    print('written:', ', '.join(ROOMS) + ', iceroad_lake')
