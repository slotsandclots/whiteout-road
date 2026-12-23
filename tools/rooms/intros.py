"""The acted intro of a room, in our own models. Beside <room>.py there is <room>_intro.py with models() (what only the intro needs) and
props(J) (the list that stands in for "props" of data/intro_<room>.json; a mesh may be written "@Church_Shell").
python intros.py write <room>                    puts that list into data/intro_<room>.json as "own" (export.py does it too)
python intros.py look <room> <second,...> [full] pictures at those seconds, with everything where the game has it then. Needs INTRO_PREVIEW,
                                                 the folder with the built preview program (project files, intro-preview/, build.sh)"""
import sys, json, math, os, importlib, subprocess
from kit import *
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DATA = [os.path.join(ROOT, *p, '') for p in (('data',), ('WhiteoutRoad', 'Content', 'Data'))]

def module(name):
    return importlib.import_module(name + '_intro') if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), name + '_intro.py')) else None
def path(name): return DATA[0] + 'intro_%s.json' % name
def full(v, folder):
    if isinstance(v, str): return folder + v[1:] if v[:1] == '@' else v
    return [full(x, folder) for x in v] if isinstance(v, list) else {k: full(x, folder) for k, x in v.items()} if isinstance(v, dict) else v
def props(name):
    J = json.load(open(path(name), encoding='utf-8')); J.pop('own', None); return full(module(name).props(J), '/Game/Own/%s/SM_' % name.capitalize())
def used(name): return {p['mesh'].split('SM_', 1)[1] for p in props(name) if '/Own/%s/' % name.capitalize() in p.get('mesh', '')}
def write(name):
    text = open(path(name), encoding='utf-8', newline='').read(); a = text.find(',\n "own": {')
    if a >= 0: text = text[:a] + text[text.index('\n }', a) + 3:]
    j = lambda v: json.dumps(v, ensure_ascii=False); P = props(name); text = text.rstrip(); assert text.endswith('\n}')
    text = text[:-2] + ',\n "own": {\n  "ready": "/Game/Own/%s/Ready",\n  "props": [\n' % name.capitalize() + ',\n'.join('   ' + j(p) for p in P) + '\n  ]\n }\n}\n'; json.loads(text)
    for d in DATA: open(d + 'intro_%s.json' % name, 'w', encoding='utf-8', newline='').write(text)
    print('data/intro_%s.json: %d props of our own' % (name, len(P)))

# ---------------------------------------------------------------- pictures
def turned(o, x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1)):      # a place of the game as a Blender matrix
    return Matrix([[x[i], y[i], z[i], o[i]] for i in range(3)] + [[0, 0, 0, 1]])
F_ = Matrix.Diagonal((1, -1, 1, 1))
def person(m, c, moves, pose, shades):
    """Somebody as grey bars, in the pose the game has them in."""
    q = dict(hips=[0, 0, 94], neck=[0, 2, 148], head=[0, 5, 163], shL=[18, 2, 143], shR=[-18, 2, 143], elL=[24, -2, 116], elR=[-24, -2, 116], haL=[23, 8, 92], haR=[-23, 8, 92], hpL=[9, 0, 91], hpR=[-9, 0, 91], knL=[10, 4, 50], knR=[-10, 4, 50], ftL=[11, 0, 9], ftR=[-11, 0, 9])
    if c.get('sit'): q.update(hips=[0, 0, 94], neck=[0, -8, 150], head=[0, -4, 165], knL=[12, 42, 98], knR=[-12, 42, 98], ftL=[12, 48, 58], ftR=[-12, 48, 58])
    for n, t, w, mir in (('hv', 'ht', 'hw', 'hir'), ('mv', 'mt', 'mw', 'mir')):
        if not c.get(n) or c[w] < .02: continue
        b = pose(moves[c[n]]['tracks'], max(0, min(c[t], moves[c[n]]['length'])))
        if c[mir]: b = {(k[:-1] + {'L': 'R', 'R': 'L'}[k[-1]] if k[:-1] in ('sh', 'el', 'ha', 'hp', 'kn', 'ft') else k): [-p[0], p[1], p[2]] for k, p in b.items() if isinstance(p, (list, tuple))}
        q = {k: [q[k][i] + (b[k][i] - q[k][i]) * c[w] for i in range(3)] if k in b else q[k] for k in q}
    x, y = c['x'], c['y']; X = math.hypot(*x[:2]) or 1; q = {k: [c['o'][i] + x[i] * p[1] - y[i] * p[0] + (p[2] * X if i == 2 else 0) for i in range(3)] for k, p in q.items()}; col = shades[sum(map(ord, c['who'])) % len(shades)]
    for a, d, r in (('hips', 'neck', 17), ('hpL', 'knL', 8.5), ('knL', 'ftL', 6), ('hpR', 'knR', 8.5), ('knR', 'ftR', 6), ('shL', 'elL', 5.5), ('elL', 'haL', 4.2), ('shR', 'elR', 5.5), ('elR', 'haR', 4.2), ('neck', 'head', 6)):
        if math.dist(q[a], q[d]) > .5: m.tube([q[a], q[d]], r, 'Wool', col, seg=12)
        for k in (a, d): m.ball(q[k], r, 'Wool', col, seg=12, rings=8)
    m.ball(q['head'], (9, 9, 11.5), 'Plain', (.45, .28, .2))
def look(name, times, big=False, width=(960, 402)):
    bpy.ops.wm.read_factory_settings(use_empty=True); room = importlib.import_module(name); room.build(); mod = module(name); mod.models(); write(name)
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'anim')); import check_game_moves as G
    moves = json.load(open(DATA[0] + 'moves_%s.json' % name)); base = json.load(open(path(name), encoding='utf-8'))['origin']; out = subprocess.run(['./prev', name, times], cwd=os.environ['INTRO_PREVIEW'], env={**os.environ, 'MESH': '1'}, capture_output=True, text=True).stdout
    room.outside(); fixed = set(bpy.data.objects); meshes = {}; prim = {}; os.makedirs(WORK + 'out', exist_ok=True); lost = set()
    for k in ('box', 'sphere', 'cylinder'):
        m = Model('_' + k); m.box((-1, -1, -1), (1, 1, 1), 'Plain', bevel=0) if k == 'box' else m.ball((0, 0, 0), 1, 'Plain', seg=20) if k == 'sphere' else m.lathe([[1, -1], [1, 1]], 'Plain', seg=20); prim[k] = m
    for line in out.split('\n'):
        if line[:1] != '{': continue
        f = json.loads(line); f['p'], f['l'] = ([a - b for a, b in zip(f[k], base)] for k in 'pl'); here = Model('People%d' % id(f))
        for c in f['c']:
            k = c['k']; c['o'] = [a - b for a, b in zip(c['o'], base)]
            if k == 'model':
                n = c['mesh'].rsplit('.', 1)[-1][3:]
                if n not in MODELS: lost.add(n); continue
                if n not in meshes: meshes[n] = MODELS[n].build()
                o = bpy.data.objects.new(n, meshes[n]); o.matrix_world = F_ @ turned([v / 100 for v in c['o']], *[[v / 100 for v in c[a]] for a in 'xyz']) @ F_; bpy.context.collection.objects.link(o)
            elif k in prim:
                col = tuple(round(v, 3) for v in c['col']); key = (k, col, c['em'])
                if key not in meshes:
                    me = prim[k].build(); mat = bpy.data.materials.new('p'); mat.use_nodes = True; b = mat.node_tree.nodes['Principled BSDF']; peak = max(1e-6, *col)
                    b.inputs['Base Color'].default_value = (*(min(1, v) for v in col), 1); b.inputs['Roughness'].default_value = .85
                    if c['em']: b.inputs['Emission Color'].default_value = (*(v / peak for v in col), 1); b.inputs['Emission Strength'].default_value = peak
                    me.materials.clear(); me.materials.append(mat); meshes[key] = me
                o = bpy.data.objects.new(k, meshes[key]); o.matrix_world = F_ @ turned([v / 100 for v in c['o']], *[c[a] for a in 'xyz']) @ F_; bpy.context.collection.objects.link(o)
                if c['em']: o.visible_shadow = False
            elif k == 'person': person(here, c, moves, G.pose, [(.20, .22, .28), (.05, .05, .055), (.32, .12, .12), (.12, .10, .08), (.26, .12, .25), (.1, .14, .1), (.18, .17, .15)])
            elif k in ('point', 'spot') and c['cd'] > 0: at = c['o']; lamp(at, c['cd'] * 2.4 * (.55 if c['cd'] > 200 else 1), c['col'], 30 if c['cd'] > 200 else 8, **({'to': [at[i] + c['d'][i] * 100 for i in range(3)], 'cone': 2 * c['cone']} if k == 'spot' else {}))
        if len(here.bm.verts): o = bpy.data.objects.new('people', here.build()); bpy.context.collection.objects.link(o)
        shot(WORK + 'out/intro_%s_%s.jpg' % (name, ('%.1f' % f['t']).replace('.', '_')), f['p'], f['l'], f['fov'], (1600, 670) if big else width, 40 if big else 26, getattr(mod, 'EXPOSURE', .5))
        for o in list(bpy.data.objects):
            if o not in fixed: bpy.data.objects.remove(o)
    if lost: print('no such models:', *sorted(lost))
if __name__ == '__main__':
    if sys.argv[1] == 'write': write(sys.argv[2])
    else: look(sys.argv[2], sys.argv[3], 'full' in sys.argv)
