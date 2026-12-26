"""A room of a stop: its models and surfaces into <work>/export/<room>, and the room itself into data/stop_sets.json (both copies; docs/stop-sets.md).
python export_stop.py pharmacy [data]   With "data" only the list is written, the models stay. A room with INTO = True stands in for the boxes of a place
that data/scenes.json already has, as "own" there. Two exports at the same time wait for each other."""
import sys, os, json, runpy, importlib, fcntl
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'scenes')]
import stopkit, kit
name = sys.argv[1]; room = importlib.import_module(name); room.SCENE = False; stopkit.GLOW.update(room.GLOWS); room.GLOW = room.GLOWS
if sys.argv[2:3] == ['data']: room.build()
else:
    try: runpy.run_path(os.path.join(HERE, 'export.py'), run_name='__main__')
    except SystemExit as e:
        if e.code: raise
import make_rooms
folder = '/Game/Own/%s/' % name.capitalize(); root = make_rooms.ROOT
own = {'ready': folder + 'Ready', 'props': [{**({'id': p['id']} if p.get('id') else {}), 'shape': 'model', 'mesh': folder + 'SM_' + p['model'], 'at': p['at'], **({'rot': [0, p['yaw'], 0]} if p['yaw'] else {})} for p in kit.PLACED], 'lights': room.GAME_LIGHTS}
own['props'] += getattr(room, 'OTHERS', [])          # models of other workshops that stand in this room
into = getattr(room, 'INTO', False)
if not into and not room.EVENTS: print('no event plays here yet: nothing written'); sys.exit()
file = 'scenes.json' if into else 'stop_sets.json'
with open(os.path.join(kit.WORK, 'export.lock'), 'w') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX); text = open(os.path.join(root, 'data', file), encoding='utf-8', newline='').read(); J = json.loads(text)
    if into:
        J = {**J['scenes'][name], **getattr(room, 'CHANGES', {}), 'own': own}; a = text.index('  "%s": {' % name); b = text.index('\n  }', a) + 4; text = text[:a] + '  "%s": %s' % (name, make_rooms.write(J)) + text[b:]
    else:       # one entry, at the end of the list or where it was; what others wrote stays as it is
        S = {k: v for k, v in room.STAGE.items() if k not in ('on', 'origin')}; S['shots'] = (S['shots'] * 2)[:max(4, len(S['shots']))]
        E = ('    "room_%s": ' % name) + make_rooms.write({'events': room.EVENTS, 'like': 'back_room', 'without': ['set'], **S, 'set': own}).replace('\n', '\n  ')
        a = text.find('    "room_%s": {' % name)
        if a >= 0: text = text[:a] + E + text[text.index('\n    }', a) + 6:]
        else: a = text.rindex('\n  }\n}'); text = text[:a] + ',\n' + E + text[a:]
    json.loads(text)
    for p in (('data',), ('WhiteoutRoad', 'Content', 'Data')): open(os.path.join(root, *p, file), 'w', encoding='utf-8', newline='').write(text)
print('data/%s:' % file, name, len(own['props']), 'props')
