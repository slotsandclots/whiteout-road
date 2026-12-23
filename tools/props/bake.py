"""Builds, bakes and exports: python3 bake.py <prop> [more] | all      writes out/<prop>/ (FBX, D, N, ORM) and <prop>_baked.blend
and a prop.json that import_props.py reads."""
import sys, time, json
from base import *
import allprops

MOST = 20000


def split(o):
    """the parts that stay plain materials"""
    ids = {i for i, m in enumerate(o.data.materials) if m.name.split('.')[0] in LIT}
    if not ids: return None
    c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c)
    for x, out in ((o, True), (c, False)):
        bm = bmesh.new(); bm.from_mesh(x.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index in ids) == out], context='FACES'); bm.to_mesh(x.data); bm.free(); act(x); bpy.ops.object.material_slot_remove_unused()
    return c


def bake(name, size):
    t0 = time.time(); o = build(name); size = size or PROPS[name][1]; lit = split(o); OUT = WORK + 'out/%s/' % name; os.makedirs(OUT, exist_ok=True)
    if lit: lit.hide_render = True
    if tris(o) > MOST:         # nobody sees more than this on a thing held in a hand; it keeps the files and the frame light
        act(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = MOST / tris(o); bpy.ops.object.modifier_apply(modifier='d')
    act(o); has = len(o.data.polygons)
    if 'UVMap' not in o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    o.data.uv_layers.active = o.data.uv_layers['UVMap']; o.data.uv_layers['UVMap'].active_render = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=.5, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    mo = o.modifiers.new('w', 'WEIGHTED_NORMAL'); mo.weight = 70; mo.keep_sharp = True; bpy.ops.object.modifier_apply(modifier='w')
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'; sc.render.bake.margin = 8
    w = bpy.data.worlds.new('w'); sc.world = w
    for out, n in (('color', 6), ('rm', 6), ('normal', 3)):
        k = {'color': 'D', 'rm': 'ORM', 'normal': 'N'}[out]; img = bpy.data.images.new(k, size, size); img.colorspace_settings.name = 'sRGB' if k == 'D' else 'Non-Color'
        for m in o.data.materials: nodes(m, out); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; m.node_tree.nodes.active = t
        sc.cycles.samples = n; act(o); bpy.ops.object.bake(type='NORMAL' if k == 'N' else 'EMIT', margin=8, margin_type='EXTEND', use_clear=True); img.filepath_raw = OUT + 'T_%s_%s.png' % (name[3:], k); img.file_format = 'PNG'; img.save()
    o.data.materials.clear(); o.data.materials.append(bpy.data.materials.new('M_prop')); o.data.polygons.foreach_set('material_index', [0] * has)
    if 'L' in o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers['L'])
    if lit:
        lit.hide_render = False
        for q in list(lit.data.uv_layers): lit.data.uv_layers.remove(q)
        lit.data.uv_layers.new(name='UVMap')
        for m in lit.data.materials: m.name = 'M_' + m.name.split('.')[0]
        act(o, lit); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name
    for i in list(bpy.data.images): bpy.data.images.remove(i)
    bpy.ops.wm.save_as_mainfile(filepath=WORK + name + '_baked.blend')
    co = np.array([v.co for v in o.data.vertices]); json.dump({'mesh': name, 'tris': tris(o), 'min': co.min(0).round(2).tolist(), 'max': co.max(0).round(2).tolist(), 'slots': [m.name for m in o.data.materials], 'size': size}, open(OUT + 'prop.json', 'w'))
    bpy.context.scene.unit_settings.scale_length = .01; act(o)
    bpy.ops.export_scene.fbx(filepath=OUT + name + '.fbx', use_selection=True, object_types={'MESH'}, axis_forward='Y', axis_up='Z', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, use_triangles=True)
    print('BAKED', name, tris(o), 'tris', size, [m.name for m in o.data.materials], '%.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    A = sys.argv[1:]; size = int(A[A.index('--size') + 1]) if '--size' in A else 0; L = list(PROPS) if 'all' in A else [a if a.startswith('SM_') else 'SM_' + a for a in A if not a.startswith('--') and not a.isdigit()]
    for n in L:
        try: bake(n, size)
        except Exception as e:
            import traceback; traceback.print_exc(); print('FAILED', n, e, flush=True)
