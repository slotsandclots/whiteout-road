"""Models of a room as FBX, its surfaces, and the list Unreal needs, into <work>/export/<room>. python export.py diner"""
import sys, json, shutil, importlib, os
from kit import *
from PIL import Image
import intros
room = importlib.import_module(sys.argv[1]); name = sys.argv[1]; OUT = WORK + 'export/%s/' % name; shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
bpy.ops.wm.read_factory_settings(use_empty=True); room.build(); intro = intros.module(name); intro and intro.models(); bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.unit_settings.scale_length = 0.01
models, used, tris = {}, set(), 0
for n in sorted({p['model'] for p in PLACED} | (intros.used(name) if intro else set())):
    m = MODELS[n]; me = m.build(); me.transform(Matrix.Scale(100, 4)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); tris += len(bm.faces); bm.free()
    o = bpy.data.objects.new('SM_' + n, me); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + 'SM_%s.fbx' % n, use_selection=True, object_types={'MESH'}, axis_forward='Y', axis_up='Z', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, colors_type='LINEAR', bake_anim=False)
    V = [v.co for v in m.bm.verts]; models[n] = {'min': [round(min(v[i] for v in V), 1) for i in range(3)], 'max': [round(max(v[i] for v in V), 1) for i in range(3)], 'slots': m.mats}; used |= set(m.mats); bpy.data.objects.remove(o)
used.add('Plain')      # the shared solid material (import_room.py) starts from this texture, so every folder must bring it
surfaces = {}
for u in sorted(used):
    if u in room.GLOW: surfaces[u] = {'of': 'glow', 'color': room.GLOW[u][0], 'strength': room.GLOW[u][1]}; continue
    if u == 'Glass': surfaces[u] = {'of': 'glass'}; continue
    kind = 'print' if u in PRINTS else 'frost' if u == 'Frost' else 'solid'; src = 'Steel' if u == 'Chrome' else u; surfaces[u] = {'of': kind, 'from': src, 'rough': 0.38 if u == 'Chrome' else 1.0, 'bump': 0.25 if u == 'Chrome' else 1.0}
    for k in ('D',) if kind in ('print', 'frost') else ('D', 'N', 'ORM'):
        im = Image.open(TEX + 'T_%s_%s.png' % (src, k)); f = 'T_%s_%s' % (src, k)
        if (im.mode == 'RGBA' and im.getextrema()[3][0] < 255) or k == 'N': im.save(OUT + f + '.png', optimize=True)
        else: im.convert('RGB').save(OUT + f + '.jpg', quality=93, subsampling=0)
json.dump({'folder': '/Game/Own/' + name.capitalize(), 'models': models, 'surfaces': surfaces}, open(OUT + 'room.json', 'w'), indent=1)
print(len(models), 'models', tris, 'triangles', round(sum(os.path.getsize(OUT + f) for f in os.listdir(OUT)) / 1e6, 1), 'MB')
if not getattr(room, 'SCENE', True): sys.exit()      # single things, not a place
# the set as data/scenes.json wants it
folder = '/Game/Own/%s/SM_' % name.capitalize()
props = [{**({'id': p['id']} if p.get('id') else {}), 'shape': 'model', 'mesh': folder + p['model'], 'at': p['at'], **({'rot': p.get('rot') or [0, p['yaw'], 0]} if p.get('rot') or p['yaw'] else {})} for p in PLACED if p.get('id') not in room.ACTED]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scenes')); import make_rooms
path = os.path.join(make_rooms.ROOT, 'data', 'scenes.json'); text = open(path, encoding='utf-8', newline='').read(); a = text.index(',\n  "%s": {' % name); b = text.index('\n  }', a + 8) + 4
stage = json.loads(text)['scenes'][name]; stage.update(getattr(room, 'STAGE', {})); stage['own'] = {'ready': '/Game/Own/%s/Ready' % name.capitalize(), 'props': props, 'lights': room.GAME_LIGHTS}      # beside the plain "set", which is used until the models are imported
text = text[:a] + ',\n  "%s": %s' % (name, make_rooms.write(stage)) + text[b:]; json.loads(text)
for p in (path, os.path.join(make_rooms.ROOT, 'WhiteoutRoad', 'Content', 'Data', 'scenes.json')): open(p, 'w', encoding='utf-8', newline='').write(text)
print('data/scenes.json: scene', name)
if intro: intros.write(name)
