"""A room of a stop: its models and surfaces into <work>/export/<room>, and the room itself into data/stop_rooms.json (both copies).
python export_stop.py pharmacy   Leaves data/scenes.json alone. Rooms are written one after the other; a second export at the same time waits."""
import sys, os, json, runpy, importlib, fcntl
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'scenes')]
import stopkit, kit
name = sys.argv[1]; room = importlib.import_module(name); room.SCENE = False; stopkit.GLOW.update(room.GLOWS); room.GLOW = room.GLOWS
try: runpy.run_path(os.path.join(HERE, 'export.py'), run_name='__main__')
except SystemExit as e:
    if e.code: raise
import make_rooms
folder = '/Game/Own/%s/' % name.capitalize()
props = [{**({'id': p['id']} if p.get('id') else {}), 'shape': 'model', 'mesh': folder + 'SM_' + p['model'], 'at': p['at'], **({'rot': [0, p['yaw'], 0]} if p['yaw'] else {})} for p in kit.PLACED]
own = {'ready': folder + 'Ready', 'props': props, 'lights': room.GAME_LIGHTS}
J = {**({} if getattr(room, 'INTO', False) else room.STAGE), 'own': own}; files = [os.path.join(make_rooms.ROOT, *p, 'stop_rooms.json') for p in (('data',), ('WhiteoutRoad', 'Content', 'Data'))]
with open(os.path.join(kit.WORK, 'export.lock'), 'w') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX); D = json.load(open(files[0], encoding='utf-8')) if os.path.exists(files[0]) else {'note': 'Rooms of our own for stops and events, written by tools/rooms/export_stop.py. "events": which events play in which room, once all of it is imported; a * at the end stands for any ending.', 'events': {}, 'scenes': {}}
    D['scenes'][name] = J; D['events'] = {**{k: v for k, v in D['events'].items() if v != name}, **{e: name for e in room.EVENTS}}
    t = '{\n "note": %s,\n "events": %s,\n "scenes": {\n' % (json.dumps(D['note']), json.dumps(dict(sorted(D['events'].items())))) + ',\n'.join('  "%s": %s' % (k, make_rooms.write(v)) for k, v in sorted(D['scenes'].items())) + '\n }\n}\n'; json.loads(t)
    for f in files: open(f, 'w', encoding='utf-8', newline='').write(t)
print('data/stop_rooms.json:', name, len(props), 'props')
