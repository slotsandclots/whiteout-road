"""Every building in one go, for the export: the models of all of them share one folder and one set of surfaces, which saves space.
python buildings.py [name ...]     writes <work>/export/buildings/ (FBX, textures, room.json as tools/rooms/import_room.py wants it) and buildings.json here: where each model stands"""
import sys, os, json, runpy, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'rooms')]
import kit
ALL = ['house', 'house_moved', 'gas_station', 'pharmacy_front', 'motel', 'garage', 'depot', 'library', 'hardware', 'clinic', 'farmhouse', 'chapel', 'sawmill', 'lodge', 'cottage', 'boatshed', 'school_gym', 'rink', 'winch_hut', 'laundromat', 'pawn', 'bank', 'market', 'vet', 'sheriff', 'storage', 'radio_hut', 'greenhouse', 'nursing_home', 'barn', 'ranger_cabin', 'apartments', 'downtown', 'far_tower', 'engine_shed', 'water_tower', 'tunnel', 'station']
GLOW, SCENE, ACTED, LIST = {}, False, (), {}
def build():
    for n in ALL:
        G = importlib.import_module(n); had, first = set(kit.MODELS), len(kit.PLACED); G.build()
        kit.GLOW.update(G.GLOWS)
        for k, v in G.GLOWS.items():
            if GLOW.setdefault(k, v) != v: sys.exit('%s: %s shines differently in another building' % (n, k))
        put = kit.PLACED[first:]; double = {p['model'] for p in put} & had
        if double: sys.exit('%s: model names already taken: %s' % (n, double))
        LIST[n] = {'ground': G.GROUND if hasattr(G, 'GROUND') else 0, 'place': [{**p, 'at': [round(a, 1) for a in p['at']], **({'when': 'dark' if p['model'].endswith('_Dark') else 'lit'} if p['model'].endswith(('_Lit', '_Dark', '_Rooms', '_Window')) else {})} for p in put], 'lamps': [{**{k: v for k, v in l.items() if k in ('w', 'color', 'size', 'to', 'cone')}, 'at': [round(a, 1) for a in l['at']], **({'when': 'lit'} if l.get('lit') else {})} for l in getattr(G, 'LAMPS', [])]}
if __name__ == '__main__':
    sys.modules['buildings'] = sys.modules['__main__']; ALL[:] = sys.argv[1:] or ALL; whole = len(sys.argv) == 1
    sys.argv = ['export.py', 'buildings']
    try: runpy.run_path(os.path.join(HERE, '..', 'rooms', 'export.py'), run_name='__main__')
    except SystemExit as e:
        if e.code: raise
    if whole: open(os.path.join(HERE, 'buildings.json'), 'w').write('{\n' + ',\n'.join(' "%s": {"folder": "/Game/Own/Buildings/SM_", "ground": %s, "lamps": %s, "place": [\n  %s]}' % (n, json.dumps(b['ground']), json.dumps(b['lamps']), ',\n  '.join(json.dumps(p) for p in b['place'])) for n, b in LIST.items()) + '\n}\n')
