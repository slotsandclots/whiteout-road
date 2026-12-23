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
        'part': lambda at: 7000 < at[0] < 13000, 'player': [8330, 230], 'haze': [0.036, 0.045, 0.066],
        # where they are not quite as the last picture leaves them: Dale beside Priya, not behind her, and at work; faces to the camera
        'place': {'priya': {'move': 'probe_up'}, 'dale': {'at': [8866, 266], 'yaw': 196, 'move': 'dig_kneel'}, 'irene': {'yaw': 158, 'move': 'sit_jar'}},
        # those who are only heard: the board over the boiler room, the snow over the shuttle
        'voices': [{'who': 'gus', 'from': [8440, 20, 46], 'look': [8566, -70, 10], 'fov': 44}, {'who': 'walt', 'from': [8540, 60, 150], 'look': [8860, 620, 262], 'fov': 50}],
        'shots': [
            {'from': [8008, 10, 40], 'look': [8740, 24, 176], 'fov': 50},
            {'from': [8395, -200, 142], 'look': [8752, -76, 118], 'fov': 50},
            {'from': [8130, -20, 165], 'look': [8760, 8, 146], 'fov': 50},
            {'from': [9060, -50, 156], 'look': [8560, 40, 148], 'fov': 58}],
        'sound': {'wind': 0.5, 'calls': [
            {'sound': 'av_knock', 'who': 'gus', 'first': 2.5, 'every': 7.5, 'vol': 0.6},
            {'sound': 'av_horn', 'who': 'walt', 'first': 5.6, 'every': 11, 'vol': 0.42}]},
        'dry': [[7660, -560, 0, 9340, -5, 450]]},
    'hospital': {
        'origin': [0, 390000, 900], 'until': 'car', 'moon': 0.13, 'fill': [-30, 10, 0.1],
        'part': lambda at: at[1] > 2050, 'player': [-160, 2632],
        'shots': [
            {'from': [-236, 2516, 150], 'look': [420, 2478, 184], 'fov': 56},
            {'from': [206, 2530, 146], 'look': [470, 2486, 164], 'fov': 56},
            {'from': [-63, 2467, 146], 'look': [336, 2488, 176], 'fov': 62},
            {'from': [880, 2446, 162], 'look': [330, 2520, 154], 'fov': 52}],
        'sound': {'wind': 0.35, 'calls': [{'sound': 'in_cough', 'first': 14, 'every': 23, 'vol': 0.22}]},
        'dry': [[-300, 2070, -20, 1300, 2930, 400]]},
    'funeral': {
        'origin': [0, 420000, 4], 'until': 'dilemma', 'then': 'church_steps', 'moon': 0.13, 'fill': [-30, 20, 0.3],
        'part': lambda at: True, 'player': [-146, -14],
        'shots': [
            {'from': [-110, -30, 150], 'look': [290, 20, 170], 'fov': 72},
            {'from': [40, 74, 138], 'look': [240, -50, 115], 'fov': 56},
            {'from': [-29, -53, 150], 'look': [335, 112, 172], 'fov': 64},
            {'from': [560, -120, 172], 'look': [120, 40, 140], 'fov': 62}],
        'sound': {'wind': 0.7, 'loop': 'fire', 'vol': 0.2, 'calls': [{'sound': 'in_crumble', 'first': 6, 'every': 19, 'vol': 0.35}, {'sound': 'in_toll', 'first': 12, 'every': 26, 'vol': 0.35}]},
        'dry': [[-654, -346, -20, 668, -30, 680], [190, -31, -20, 668, 346, 680]]},
}

# The Ice Road starts in the truck out on the lake, not in a room: the player and Joss in the tilted cab, the trailer going
# under. The others are on the shore, 300 yards off; the landing ('iceroad' in scenes.json) comes once the choice is made.
STOP = 88500 # where it stops on the ice before the ice gives (STOP4 of the intro's generator); the shore is measured from it
LAKE_AT = 0 # where the truck ends in the intro, so that the cameras below keep to it; lake() reads it
# 'cab': measured from the truck, and tilted with it
LAKE_SHOTS = [
    {'cab': [426, -52, 243], 'look': [420, 74, 291], 'fov': 74},        # inside, from the wheel: Joss at his door, the lights of the shore in his window
    {'cab': [600, 325, 285], 'look': [457, -12, 332], 'fov': 54},      # behind the plow's mirror, through the side window
    {'cab': [1376, -463, 39], 'look': [305, -115, 297], 'fov': 54},      # this one and the next look over the plow's bonnet and its lamps
    {'cab': [1504, 198, -16], 'look': [478, 1, 297], 'fov': 42}]
# Those who shout from the shore are too far off for a close-up from here. Each has a picture of their own while they speak;
# measured from S, the shore of the intro.
SHORE_FROM_STOP = 7600
SHORE_VOICES = [
    {'who': 'tove', 'from': [-1180, -330, 92], 'look': [-1740, -548, 108], 'fov': 44},
    {'who': 'dale', 'from': [-1985, -128, 34], 'look': [-1640, 6, 40], 'fov': 40, 'always': True},
    {'who': 'irene', 'from': [-905, 118, 150], 'look': [-648, 262, 150], 'fov': 40, 'always': True},
    {'who': 'mara', 'from': [-745, -110, 62], 'look': [-700, -290, 84], 'fov': 50, 'always': True},
    {'who': 'toby', 'from': [-1410, -196, 132], 'look': [-1130, -112, 156], 'fov': 40, 'always': True}]

def rest(prop):
    """The prop as the last picture has it: its keys and levels come to an end, and its times go."""
    p = {k: v for k, v in prop.items() if k not in ('keys', 'on', 'off', 'levels', 'grow')}     # what flickers or swings goes on doing so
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
BONES = {'hand_r': ('elR', 'haR'), 'hand_l': ('elL', 'haL'), 'calf_l': ('knL', 'ftL'), 'calf_r': ('knR', 'ftR'), 'thigh_l': ('hpL', 'knL'), 'thigh_r': ('hpR', 'knR'), 'spine_04': ('hips', 'neck'), 'neck_01': ('neck', 'head')}

def worn(person, body):
    """What somebody wears is a shape that hangs on a bone in the intro. Here they hold still, so it stands where the bone is."""
    for w in person.get('wears', []):
        a, b = (world(person, body[k]) for k in BONES[w['bone']])
        part = {'spine_04': 0.62, 'neck_01': 0.15, 'hand_r': 1.5, 'hand_l': 1.5}.get(w['bone'], 0.55)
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
    for who, new in spec.get('place', {}).items(): end[who] = {**{k: v for k, v in end[who].items() if k in ('at', 'yaw')}, **new}
    # those who are still caught somewhere out of sight come in here once they are free
    free = {'avalanche': {'gus': {'at': [8640, 215], 'yaw': 200}, 'walt': {'at': [8700, -290, 4], 'yaw': 60}}, 'hospital': {'walt': {'at': [905, 2392], 'yaw': 165}}, 'funeral': {'walt': {'at': [150, 90], 'yaw': -72}}}[name]
    spots = [end.pop(who, None) or free[who] for who in crew]
    scene = {'on': True, 'opening': name, 'until': spec['until'], **({'then': spec['then']} if 'then' in spec else {}), 'sound': spec['sound'], 'origin': spec['origin'], 'moon': spec['moon'], 'exposure': 0.9, 'fill': spec['fill'], **({'haze': spec['haze']} if 'haze' in spec else {}), **({'voices': [raised(v) for v in spec['voices']]} if 'voices' in spec else {}),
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

def raised(v):
    """The game tips every play picture down by an eighth of its lens, to make room for the text. Most of that is given back here."""
    a, b = v['from'], v['look']
    return {**v, 'look': near([b[0], b[1], b[2] + math.hypot(b[0] - a[0], b[1] - a[1]) * math.tan(math.radians(v['fov'] * 0.08))])}

def along(d):
    """The turn that lays a cylinder along d."""
    d = moves.unit(d)
    return near([math.degrees(math.asin(max(-1, min(1, d[2])))) - 90, math.degrees(math.atan2(d[1], d[0])), 0])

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
        if t.get('in') in ('truck', 'tow'): return True
        if t.get('in') in ids: return here(ids[t['in']])
        return 'in' not in t and 84500 < t['at'][0] < 99500
    def moved(t):
        t = rest(t)
        if 'in' not in t:
            t['at'] = near([t['at'][0] - LAKE_AT] + t['at'][1:])
            if 'to' in t: t['to'] = near([t['to'][0] - LAKE_AT] + t['to'][1:])
        return t
    wreck = rest(next(c for c in intro['cars'] if c['id'] == 'tow'))
    wreck_at = near([wreck['at'][0] - LAKE_AT] + wreck['at'][1:])
    props = [{'id': 'truck', 'shape': 'group', 'at': truck, 'rot': lean}, {'id': 'tow', 'shape': 'group', 'at': wreck_at, 'rot': wreck['rot']}] + settle([moved(p) for p in intro['props'] if p.get('shape') != 'puff' and here(p)])
    lights = [moved(l) for l in intro['lights'] if here(l)]
    # the light that shows the open water goes out with that shot of the intro; here the water is still in the picture
    lights += [{'at': [500, -1500, 900], 'to': [-150, 0, 60], 'cd': 150, 'radius': 4200, 'cone': 34, 'haze': 0.5, 'color': [0.45, 0.6, 1]}]
    joss = {'at': in_truck([393, 67, 157]), 'yaw': lean[1], 'pitch': lean[0], 'roll': lean[2], 'move': 'sit_door', 'moveAt': round(mv['sit_door']['length'] - 0.01, 2)}
    shore = STOP + SHORE_FROM_STOP - LAKE_AT
    on_shore = {}
    for person in intro['cast']:
        if person.get('from') != 'ring' or 'in' in person: continue
        act = [d for d in person['does'] if 'move' in d]
        end = person['does'][0]['go'][-1] if 'go' in person['does'][0] else person['at']
        on_shore[person['who']] = {'at': near([end[0] - LAKE_AT, *end[1:]]), 'yaw': person['yaw'], **({'move': act[-1]['move']} if act else {})}
    on_shore['toby'].update(yaw=196, move='rope_ready')
    # her arm stops where the ladle meets the pot: both hang on her hands in the intro, and stand still here
    on_shore['irene']['moveAt'] = 0.4
    irene = on_shore['irene']
    body = moves.pose(mv['beat_pot']['tracks'], 0.4)
    pot, ladle = world(irene, body['haL']), world(irene, body['haR'])
    props += [{'shape': 'cylinder', 'at': near([pot[0], pot[1], pot[2] + 5]), 'size': [25, 25, 15], 'color': [0.3, 0.31, 0.33]},
              {'shape': 'cylinder', 'at': near([(pot[i] + ladle[i]) / 2 + (4 if i == 2 else 0) for i in range(3)]), 'rot': along(moves.sub(pot, ladle)), 'size': [2.6, 2.6, 34], 'color': [0.3, 0.31, 0.33]}]
    # a lantern's worth of light on those who shout
    lights += [{'at': [shore - 1300, -30, 70], 'cd': 1.6, 'radius': 420, 'color': [1, 0.62, 0.28]}, {'at': [shore - 800, 190, 130], 'cd': 1.8, 'radius': 420, 'color': [1, 0.62, 0.28]}, {'at': [shore - 1770, -170, 40], 'cd': 1.3, 'radius': 360, 'color': [1, 0.62, 0.28]}]
    crew = [c['id'] for c in load('opening_iceroad.json')['crew']]
    spots = [joss if who == 'joss' else on_shore.get(who, {'at': [300 + 90 * i, -400]}) for i, who in enumerate(crew)]
    crowd = [{'who': as_who, **on_shore[who]} for who, as_who in (('camp_woman', 'rider4'), ('by_man', 'rider1'))]
    shots = [{'from': in_truck(s['cab']), 'look': in_truck(s['look']), 'fov': s['fov']} if 'cab' in s else s for s in LAKE_SHOTS]
    corners = [in_truck([x, y, z]) for x in (335, 500) for y in (-112, 112) for z in (160, 318)] # no snow falls in the cab
    cab = near([min(c[i] for c in corners) for i in range(3)] + [max(c[i] for c in corners) for i in range(3)])
    voices = [{**raised(v), 'from': near([v['from'][0] + shore, *v['from'][1:]]), 'look': near([v['look'][0] + shore, *raised(v)['look'][1:]])} for v in SHORE_VOICES]
    return {'on': True, 'opening': 'iceroad', 'until': 'choice', 'then': 'iceroad', 'sound': {'wind': 0.55, 'loop': 'ic_water', 'vol': 0.5, 'calls': [{'sound': 'ic_groan', 'first': 5, 'every': 16, 'vol': 0.45}]}, 'only': [w for w in crew if w != 'tove'], 'nobodies': True, 'origin': [0, 450000, 0], 'moon': 0.14, 'exposure': 0.9, 'fill': [-26, 200, 0.7],
            'dry': [cab], 'haze': [0.034, 0.043, 0.064], 'voices': voices, 'crowd': crowd,
            'car': {'at': [0, 0], 'yaw': 0, 'lamps': 0, 'cabin': 0}, 'player': [393, 18], 'playerseat': {'at': in_truck([393, -67, 207]), 'yaw': lean[1], 'pitch': lean[0], 'roll': lean[2]}, 'spots': spots, 'shots': shots,
            'vehicles': [{'v': 'hauler', 'at': truck[:2], 'z': truck[2], 'yaw': lean[1], 'pitch': lean[0], 'roll': lean[2], 'lamps': 28}, {'v': 'pickup', 'at': wreck_at[:2], 'z': wreck_at[2], 'yaw': wreck['rot'][1], 'pitch': wreck['rot'][0], 'roll': wreck['rot'][2]}], 'set': {'props': props, 'lights': lights}}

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
        else: out.append('   %s: %s' % (j(key), rows(v, '   ') if key in ('spots', 'shots', 'crowd', 'voices') else j(v)))
    return '{\n' + ',\n'.join(out) + '\n  }'

if __name__ == '__main__':
    path = os.path.join(ROOT, 'data', 'scenes.json')
    text = open(path, encoding='utf-8', newline='').read()
    mark = ',\n  "avalanche": {'
    before = json.loads(text)['scenes']; text = text.split(mark)[0] if mark in text else text[:text.rindex('\n }\n}')]
    def keep(name, scene): return {**scene, **{k: before[name][k] for k in ('own',) if k in before.get(name, {})}}      # our own models stay (tools/rooms/export.py writes them)
    for name, spec in ROOMS.items(): text += ',\n  "%s": %s' % (name, write(keep(name, room(name, spec))))
    text += ',\n  "iceroad_lake": %s' % write(keep('iceroad_lake', lake()))
    text += '\n }\n}\n'
    json.loads(text)
    open(path, 'w', encoding='utf-8', newline='').write(text)
    print('written:', ', '.join(ROOMS) + ', iceroad_lake')
