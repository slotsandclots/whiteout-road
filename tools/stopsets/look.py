"""What an event's place looks like, before anything is in Unreal: python3 look.py s_train [shot 0 to 3, w = watched] [--t seconds] [--w width] [--n samples]
Run check.sh first: it writes the finished places. Models are looked for as SM_X.fbx in the folders of STOPSETS_FBX (separated by :), then in the work
folders of tools/vehicles and tools/landscape. What is not found is a red box. People are grey figures of 178 cm, the party's car is a grey box, and
trees are cones. Colours are only roughly right; this is for sizes, distances and cameras."""
import sys, os, json, math, glob, pickle, random
import bpy, numpy as np
from mathutils import Matrix, Euler, Vector
A = sys.argv[1:]; opt = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('STOPSETS_WORK', '/tmp/wr-stopsets') + '/'
FBX = [p for p in os.environ.get('STOPSETS_FBX', '').split(':') if p]; VEH = os.path.expanduser('~/vehicle-work/'); LAND = os.path.expanduser('~/landscape-work/p/')
# mesh -> file of tools/vehicles, the groups that make it, how far they were moved aside when they were modelled
OURS = {'SM_Train_Loco': ('train', ['loco'], 0), 'SM_Train_Loco_Lit': ('train', ['snow_loco', 'trans'], 0), 'SM_Train_Coal': ('train', ['coalcar'], 10), 'SM_Train_Coal_Lit': ('train', ['snow_coal'], 10), 'SM_Train_Mail': ('train', ['mail'], 20), 'SM_Train_Mail_Lit': ('train', ['snow_mail', 'trans'], 20), 'SM_Train_Coach': ('train', ['coach'], 30), 'SM_Train_Coach_Lit': ('train', ['snow_coach', 'trans'], 30),
        'SM_Train_Bogie': ('train', ['bogie'], 40), 'SM_Train_Tank': ('train', ['tank'], 50), 'SM_Train_Tank_Lit': ('train', ['snow_tank'], 50), 'SM_Bus_Body': ('school_bus', ['body', 'wheel'], 0), 'SM_Bus_Inside': ('school_bus', ['inside'], 0), 'SM_Bus_Trans': ('school_bus', ['trans'], 0), 'SM_Bus_Snow': ('school_bus', ['snow'], 0),
        'SM_Ferry': ('ferry', ['ferry', 'snow', 'trans'], 0), 'SM_Ferry_Cable': ('ferry', ['cable'], 14), 'SM_Mover_Truck': ('house_mover', ['body', 'wheel', 'snow', 'trans'], 0), 'SM_Mover_Trailer': ('house_mover', ['trailer', 'twheel'], 0),
        'SM_Boat': ('boat', ['boat', 'snow'], 0), 'SM_Boat_Trailer': ('boat', ['trailer', 'wheel'], 0)}
BOX = {'minivan': (480, 190, 180), 'truck': (900, 250, 330), 'pickup': (560, 200, 190)}
CACHE, MATS = {}, {}


def mat(name, c, glow=0):
    if name in MATS: return MATS[name]
    m = MATS[name] = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .75
    if glow: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = glow
    return m


COL = {'snow': (.75, .8, .88), 'glass': (.03, .04, .05), 'rail': (.25, .25, .26), 'gravel': (.2, .19, .18), 'wood': (.13, .085, .05), 'rock': (.18, .18, .18), 'soil': (.12, .09, .06), 'rust': (.16, .06, .03), 'locoblue': (.02, .038, .055), 'yellow': (.55, .3, .02),
       'white': (.45, .45, .42), 'black': (.012, .012, .013), 'green': (.03, .075, .06), 'steel': (.2, .2, .21), 'rubber': (.015, .015, .016)}
def paint(me, kind):
    """rough colours by the names of the materials"""
    for i, m in enumerate(me.materials):
        n = (m.name if m else '').lower(); c = next((v for k, v in COL.items() if k in n), None)
        if c is None: c = {'school_bus': (.5, .24, .01), 'train': (.05, .035, .03), 'boat': (.3, .3, .28)}.get(kind, (.22, .2, .18))
        if any(k in n for k in ('lamp', 'glow', 'bulb', 'warm', 'lit')) and kind != 'school_bus': me.materials[i] = mat('glow', (1, .62, .25), 6)
        elif m and m.node_tree and any(x.type == 'TEX_IMAGE' for x in m.node_tree.nodes): continue
        else: me.materials[i] = mat('c_%s_%s' % (kind, n), c)


def parts(name):
    """[(mesh, matrix)] in metres"""
    if name in CACHE: return CACHE[name]
    out = []; f = next((p for d in FBX for p in glob.glob(d + '/' + name + '.fbx')), None)
    if f:
        bpy.ops.import_scene.fbx(filepath=f); new = list(bpy.context.selected_objects)
        for o in new:
            if o.type == 'MESH': me = o.data.copy(); me.transform(o.matrix_world); paint(me, 'fbx'); out.append(me)
        [bpy.data.objects.remove(o) for o in new]
        CACHE[name] = out; return out
    if name in OURS and os.path.exists(VEH + OURS[name][0] + '.blend'):
        kind, groups, off = OURS[name]
        with bpy.data.libraries.load(VEH + kind + '.blend') as (src, dst): dst.meshes = [m for m in src.meshes]; dst.objects = [o for o in src.objects if o in groups]
        for o in dst.objects:
            me = o.data.copy(); V = np.array([v.co for v in me.vertices]); import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            if kind == 'train': bmesh.ops.delete(bm, geom=[v for v in bm.verts if round(v.co.y / 10) * 10 != off], context='VERTS')
            bm.to_mesh(me); me.transform(Matrix.Translation({'SM_Mover_Trailer': (7.6, 0, 0), 'SM_Boat': (-.35, 0, -.62)}.get(name, (0, -off if kind == 'train' else 0, 0)))); paint(me, kind); out.append(me)
    elif os.path.exists(LAND + name + '.pkl'):
        sys.path.insert(0, os.environ.get('LANDSCAPE', '')); p = pickle.load(open(LAND + name + '.pkl', 'rb')); V, F = np.concatenate(p.V), np.concatenate(p.F); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist())
        ms = sorted(set(p.M)); red = np.concatenate(p.C)[:, 0]; [me.materials.append(mat('l_' + m, COL.get(m, (.2, .2, .2)))) for m in ms]; me.materials.append(mat('snow', COL['snow'])); idx = np.array([ms.index(m) for m in p.M]); idx[red[F].mean(1) > .5] = len(ms); me.polygons.foreach_set('material_index', idx.astype(np.int32)); out.append(me)
    CACHE[name] = out; return out


def M_(at, rot=(0, 0, 0)):
    """centimetres and [pitch, yaw, roll] of Unreal -> metres of Blender, whose y points the other way"""
    p, y, r = [math.radians(a) for a in rot]; return Matrix.Translation((at[0] / 100, -at[1] / 100, (at[2] if len(at) > 2 else 0) / 100)) @ Matrix.Rotation(-y, 4, 'Z') @ Matrix.Rotation(-p, 4, 'Y') @ Matrix.Rotation(r, 4, 'X')


def put(me, M): o = bpy.data.objects.new('o', me); o.matrix_world = M; bpy.context.collection.objects.link(o); return o
def shape(kind, size, M, m):
    key = ('shape', kind)
    if key not in CACHE:
        (bpy.ops.mesh.primitive_cube_add(size=1) if kind == 'box' else bpy.ops.mesh.primitive_cylinder_add(radius=.5, depth=1, vertices=20) if kind == 'cylinder' else bpy.ops.mesh.primitive_uv_sphere_add(radius=.5) if kind == 'sphere' else bpy.ops.mesh.primitive_cone_add(radius1=.5, radius2=0, depth=1, vertices=9))
        o = bpy.context.object; CACHE[key] = o.data; bpy.data.objects.remove(o)
    me = CACHE[key].copy(); me.materials.clear(); me.materials.append(m); return put(me, M @ Matrix.Diagonal((size[0] / 100, size[1] / 100, size[2] / 100, 1)))


def lamp(M, l, W):
    spot = 'to' in l; d = bpy.data.lights.new('l', 'SPOT' if spot else 'POINT'); d.energy = l.get('cd', 5) * 12.57 / 683 * 60 * (1 if spot else 1); d.color = l.get('color', (.72, .84, 1)); d.shadow_soft_size = .06; o = bpy.data.objects.new('l', d); bpy.context.collection.objects.link(o)
    at = M @ M_(l['at']); o.location = at.translation
    if spot: d.spot_size = math.radians(l.get('cone', 40) * 2); d.spot_blend = .5; o.rotation_euler = ((M @ M_(l['to'])).translation - o.location).to_track_quat('-Z', 'Y').to_euler()


def world(J, moves, t):
    S = J.get('set', {}); kits = S.get('kits', {}); named = {}; miss = set()
    def add(p, M, depth=0):
        rep = p.get('repeat') or [1, [0, 0, 0]]; nx, ny = rep[0], rep[2] if len(rep) > 2 else 1
        for i in range(nx * ny):
            off = [rep[1][k] * (i % nx) + (rep[3][k] * (i // nx) if len(rep) > 3 else 0) for k in range(3)]; at = [a + b for a, b in zip(p.get('at', (0, 0, 0)), off)]
            if i == 0 and p.get('id') in moves: at = [a + b for a, b in zip(at, moves[p['id']])]
            W = M @ M_(at, p.get('rot', (0, 0, 0)))
            if i == 0 and 'id' in p: named[p['id']] = W
            if 'kit' in p: [add(q, W, depth + 1) for q in kits[p['kit']]]; continue
            k = p.get('shape')
            if k == 'group': continue
            if k == 'model':
                n = p['mesh'].split('/')[-1]; me = parts(n)
                if not me: miss.add(n); shape('box', (100, 100, 100), W @ Matrix.Translation((0, 0, .5)), mat('missing', (.8, .02, .02)))
                for m in me: put(m, W)
            elif k in ('box', 'cylinder', 'sphere'): shape(k, p['size'], W, mat(str((p.get('color'), p.get('glow'))), p.get('color', (.02, .02, .025)), p.get('glow', 0)) if p.get('surface') != 'snow_ground' else mat('snow', COL['snow']))
    I = Matrix.Identity(4)
    for p in S.get('props', []): add(p, named.get(p.get('in'), I))
    for l in S.get('lights', []) + J.get('lights', []): lamp(named.get(l.get('in'), I), l, None)
    if miss: print('not found:', ', '.join(sorted(miss)))
    for v in J.get('vehicles', []): shape('box', BOX['truck' if v['v'] == 'lorry' else 'minivan'], M_((*v['at'][:2], 0), (0, v.get('yaw', 0), 0)) @ Matrix.Translation((0, 0, .9 if v['v'] != 'lorry' else 1.6)), mat('car', (.12, .12, .13)))
    c = J['car']; shape('box', (490, 190, 175), M_((*c['at'][:2], 0), (0, c.get('yaw', 0), 0)) @ Matrix.Translation((0, 0, .9)), mat('party', (.05, .07, .12)))
    for i, s in enumerate([{'at': J['player']}] + J['spots'][:4]):
        W = M_((*s['at'][:2], 0)); m = mat('p%d' % i, [(.1, .13, .2), (.3, .08, .05), (.3, .2, .05), (.08, .16, .1), (.2, .15, .13)][i]); shape('cylinder', (46, 36, 150), W @ Matrix.Translation((0, 0, .75)), m); shape('sphere', (24, 24, 30), W @ Matrix.Translation((0, 0, 1.64)), mat('skin', (.35, .22, .16)))
    for r in J.get('roads', []): a, b = Vector(r['from'] + [0]), Vector(r['to'] + [0]); d = b - a; n = int(d.length // 1540); u = d.normalized(); a, b = a - u * 770, a + u * (n * 1540 + 770); shape('box', ((b - a).length, 820, 4), M_((a + b) / 2, (0, math.degrees(math.atan2(d.y, d.x)), 0)), mat('road', (.2, .21, .23)))
    if not J.get('nofield'): shape('box', (90000, 90000, 10), M_((0, 0, -6)), mat('snow', COL['snow']))
    T = J.get('trees')
    if T:
        R = random.Random(T['seed']); done = []; a = T['area']
        for _ in range(T['count'] * 14):
            if len(done) >= T['count']: break
            x, y = R.uniform(a[0], a[2]), R.uniform(a[1], a[3])
            if any(k[0] < x < k[2] and k[1] < y < k[3] for k in T.get('keep', [])) or any(math.hypot(x - p, y - q) < T.get('gap', 330) for p, q in done): continue
            done.append((x, y)); h = R.uniform(*T['size']) * 1500; shape('cone', (h * .38, h * .38, h), M_((x, y, h / 2)), mat('tree', (.03, .045, .04)))


if __name__ == '__main__':
    ev = A[0]; which = [a for a in A[1:] if a in ('0', '1', '2', '3', 'w', 'top')] or ['0']; J = json.load(open(WORK + 'places.json'))[ev]; t = opt('--t', 0.0)
    raw = next(s for s in json.load(open(HERE + '/../../data/stop_sets.json'))['sets'].values() if ev in s['events']); mv = {}
    for m in raw.get('moves', []):
        s = math.dist((0, 0, 0), m['by']); w = s * t
        w = m['stop'] * (1 - math.exp(-w / m['stop'])) if m.get('stop') else m['first'] + (w - m['first']) % m['every'] if m.get('every') and w > m['first'] else w; mv[m['id']] = [b / s * w for b in m['by']]
    bpy.ops.wm.read_factory_settings(use_empty=True); world(J, mv, t); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = opt('--n', 16); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = 'AgX'
    w = opt('--w', 800); sc.render.resolution_x, sc.render.resolution_y = w, w * 9 // 16; sc.render.image_settings.file_format = 'JPEG'
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.03, .045, .08, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 1.6
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = .5; sun.data.color = (.6, .75, 1); sun.data.angle = .02; sun.rotation_euler = (math.radians(50), 0, math.radians(35)); bpy.context.collection.objects.link(sun)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.camera = cam; bpy.context.collection.objects.link(cam); cam.data.clip_end = 2000
    for k in which:
        s = J.get('watched') if k == 'w' else {'from': [600, -50, 6500], 'look': [600, 0, 0], 'fov': 70} if k == 'top' else J['shots'][int(k)]
        if not s: continue
        a, b = [Vector((p[0] / 100, -p[1] / 100, p[2] / 100)) for p in (s['from'], s['look'])]; cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(s.get('fov', 55)); sc.render.filepath = WORK + '%s_%s%s.jpg' % (ev, k, '_%d' % t if t else ''); bpy.ops.render.render(write_still=True); print(sc.render.filepath)
