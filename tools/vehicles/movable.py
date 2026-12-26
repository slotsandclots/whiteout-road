"""Takes the wheels off a finished vehicle, so that the game can turn and steer them: python3 movable.py snowplow|ambulance|army_truck [folder with <name>_baked.blend]
Writes out/<name>/: SM_X_No_Wheel, one SM_Wheel_Front_L_... mesh for every wheel (as in City Sample: every mesh keeps the origin of the car, the hub is the middle of its box) and vehicle.json with everything.
Nothing is baked again: the parts keep the car's own textures. The snowplow gets its two wipers here too."""
import sys, json, glob, shutil
from kit import *
CARS = {'snowplow': ('SM_Plow_Truck', 'M_PlowWheel', 'Plow'), 'ambulance': ('SM_Amb_Body', 'M_AmbWheel', 'Amb'), 'army_truck': ('SM_Army_Truck', 'M_ArmyWheel', 'Army')}


def cut(o, keep, name):
    """a copy of o with only the faces for which keep(face) holds"""
    c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); c.name = c.data.name = name
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context='FACES'); bm.to_mesh(c.data); bm.free()
    bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.context.view_layer.objects.active = c; bpy.ops.object.material_slot_remove_unused(); return c


def out(o, folder):
    c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); n = o.name; o.name = n + '_'; c.name = n; c.data.transform(Matrix.Scale(100, 4)); bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.context.view_layer.objects.active = c; bpy.context.scene.unit_settings.scale_length = .01
    bpy.ops.export_scene.fbx(filepath=folder + n + '.fbx', use_selection=True, object_types={'MESH'}, axis_forward='Y', axis_up='Z', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, use_triangles=True)
    v = np.array([x.co for x in c.data.vertices]); print(n, sum(len(p.vertices) - 2 for p in c.data.polygons), 'tris', v.min(0).round(1), v.max(0).round(1), [m.name for m in c.data.materials], flush=True); bpy.data.objects.remove(c); o.name = n


def wipers(body, tag):
    """two arms with blades on the snowplow's windscreen, dark like the rubber round it: every point takes its colour from one spot of the cab's textures"""
    from snowplow import wind
    im = bpy.data.images.load(WORK + 'T_PlowCab_D.png'); px = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4); uv = body.data.uv_layers['UVMap'].data; slot = [m.name for m in body.data.materials].index('M_PlowCab'); best = None
    for p in body.data.polygons:
        if p.material_index != slot or p.area < 2e-4: continue
        u = np.mean([uv[l].uv for l in p.loop_indices], 0); c = px[int(u[1] * im.size[1]) % im.size[1], int(u[0] * im.size[0]) % im.size[0], :3]; k = c.max()
        if .02 < k < .09 and (best is None or p.area > best[0]): best = (p.area, u)
    pivots = {}
    for side_, y in (('L', .62), ('R', -.28)):
        reset_ = set(bpy.data.objects); a, b, piv = Vector(wind(y - .10, 2.33, .022)), Vector(wind(y - .72, 2.44, .022)), Vector((4.90, y, 2.24)); m = (a + b) / 2
        blade = [tube([a, b], .007, 'plastic', n=6), tube([a - Vector((.010, 0, .004)), b - Vector((.010, 0, .004))], .004, 'plastic', n=6), tube([piv, piv + (m - piv) * .5 + Vector((.02, 0, .01)), m + Vector((.008, 0, 0))], .008, 'plastic', .05, 8), cyl(piv - Vector((.01, 0, .03)), piv + Vector((.006, 0, .02)), .017, 'plastic', 14), box(m + Vector((.006, 0, 0)), (.014, .05, .018), 'plastic', .004)]
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in blade]; bpy.context.view_layer.objects.active = blade[0]
        for o in blade:
            for mo in list(o.modifiers): bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=mo.name)
        bpy.context.view_layer.objects.active = blade[0]; bpy.ops.object.join(); o = blade[0]; o.name = o.data.name = 'SM_Wiper_%s_%s' % (side_, tag); o.data.materials.clear(); o.data.materials.append(bpy.data.materials['M_PlowCab'])
        for p in o.data.polygons: p.material_index = 0
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        l = o.data.uv_layers.new(name='UVMap').data
        for q in l: q.uv = best[1]
        n = Vector((.907, 0, .42)); pivots[o.name] = {'pivot_cm': [round(100 * v, 1) for v in piv], 'axis': [round(v, 3) for v in n], 'degrees': 78}
    return pivots


if __name__ == '__main__':
    name = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else WORK; whole, wheel, tag = CARS[name]; folder = WORK + 'out/%s_movable/' % name; os.makedirs(folder, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, name + '_baked.blend')); body = bpy.data.objects[whole]; k = [m.name for m in body.data.materials].index(wheel); others = [o for o in bpy.data.objects if o.type == 'MESH' and o != body]
    C = np.array([p.center for p in body.data.polygons if p.material_index == k]); axles = []
    for x in sorted(C[:, 0], reverse=True):          # a gap in the length of the car parts one axle from the next
        if not axles or axles[-1][0] - x > .10: axles.append([x, x])
        axles[-1][0] = x
    # wheels of two axles that touch come out as one run: they are parted at its middle
    runs = []
    for lo, hi in axles: n = max(1, round((hi - lo) / 1.12)); runs += [(hi - (hi - lo) * (i + 1) / n, hi - (hi - lo) * i / n) for i in range(n)]
    new = [cut(body, lambda f: f.material_index != k, whole + '_No_Wheel')]; back = 0
    for lo, hi in runs:
        front = (lo + hi) / 2 > 0; back += not front
        for s, sg in (('L', 1), ('R', -1)):
            nm = 'SM_Wheel_%s_%s%s_%s' % ('Front' if front else 'Rear', s, '' if back < 2 else back, tag); new.append(cut(body, lambda f: f.material_index == k and lo - 1e-4 <= f.calc_center_median().x < hi + 1e-4 and f.calc_center_median().y * sg > 0, nm))
    wip = wipers(body, tag) if name == 'snowplow' else {}; new += [bpy.data.objects[n] for n in wip]
    assert sum(len(o.data.polygons) for o in new if o.name not in wip) == len(body.data.polygons), 'faces lost or doubled'
    for o in new + others: out(o, folder)
    import importlib; V = importlib.import_module(name); luma = lambda st: json.load(open(WORK + 'luma_%s.json' % st)) if os.path.exists(WORK + 'luma_%s.json' % st) else json.load(open('/mnt/project-files/vehicles/%s/import/vehicle.json' % name))['sets'][st]
    old = {'folder': '/Game/Vehicles/' + getattr(V, 'FOLDER', {'snowplow': 'Plow'}.get(name, name.capitalize())), 'paint': getattr(V, 'PAINT', (.47, .125, .012)), 'gamesnow': hasattr(V, 'GAMESNOW'), 'sets': {st: luma(st) for st in V.SETS}}; old['meshes'] = [o.name for o in new + others]; old['moving'] = wip; json.dump(old, open(folder + 'vehicle.json', 'w'), indent=1)
    for o in [body]: bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=WORK + name + '_movable_baked.blend')
