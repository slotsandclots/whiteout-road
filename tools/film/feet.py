"""Our own bare feet, for people who walk off without their boots: SM_BareFoot_L and SM_BareFoot_R.
Everything is measured from the ankle bone, x out of the body, y to the toes, z up, in metres. The shape (foot.json) is the foot of the MakeHuman base mesh, which its makers gave away under CC0 (free for every use), turned and brought to size.
python3 feet.py out-folder    writes the two FBX files for Unreal and a picture"""
import sys, math, os, json
import numpy as np

ANKLE = .082                    # the ankle bone above the sole
SIZE = .95
NAILS = [(-.0215, .1670, .0085), (.0005, .1690, .0056), (.0155, .1600, .0054), (.0300, .1480, .0050), (.0420, .1330, .0046)]          # x, y and half the width


def foot(bpy):
    """points and faces of a left foot; x is out of the body"""
    J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'foot.json'))); V = np.array(J['points']) * 1e-5; V[:, 2] = (V[:, 2] + ANKLE) * SIZE - ANKLE; V[:, :2] *= SIZE
    me = bpy.data.meshes.new('foot'); me.from_pydata(V.tolist(), [], J['faces']); o = bpy.data.objects.new('foot', me); bpy.context.collection.objects.link(o); d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co[:] for v in m.vertices]); F = [tuple(p.vertices) for p in m.polygons]; o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return V, F


def bend(V):
    """how much of a point goes with the toes, and how much with the shin"""
    s = lambda x: x * x * (3 - 2 * x); return s(np.clip((V[:, 1] - .095) / .035, 0, 1)), s(np.clip((V[:, 2] - .015) / .07, 0, 1))


def nail(V):
    """1 on the five nails: the upper side of every toe just behind its tip"""
    w = np.zeros(len(V))
    for x, y, r in NAILS: z = V[np.hypot(V[:, 0] - x, V[:, 1] - y) < r * .6, 2].max(initial=-.065); q = (V - (x, y, z)) / (r, r * 1.15, .006); w = np.maximum(w, np.clip(4 * (1 - np.linalg.norm(q, axis=1)), 0, 1))
    return w


def skin(bpy, dark=.0):
    m = bpy.data.materials.new('M_BareFoot'); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .55; b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.010, .004, .002); b.inputs['Subsurface Scale'].default_value = 1
    a = T.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; T.links.new(a.outputs[0], b.inputs['Base Color']); return m


def colour(V, tone):
    """the skin of the person, redder where the cold bites: toes, heel and edges"""
    cold = np.clip((V[:, 1] - .09) / .06, 0, 1) * .8 + np.clip((-.035 - V[:, 1]) / .03, 0, 1) * .5 + np.clip((-.05 - V[:, 2]) / .03, 0, 1) * .4; cold = np.clip(cold, 0, 1)[:, None]
    c = np.array(tone) * (1 - cold) + np.array(tone) * np.array((1.12, .62, .62)) * cold; n = nail(V)[:, None]; return c * (1 - n) + (np.array(tone) * np.array((1.15, 1.0, .98)) + .02) * n


def build(bpy, name, side, tone):
    """side 1: left (+x in Blender, the toes to -y)"""
    V, F = foot(bpy); P = np.c_[V[:, 0] * side, -V[:, 1], V[:, 2]]; F = [f[::-1] for f in F] if side > 0 else F
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[colour(V, tone), np.ones(len(V))].ravel()); me.materials.append(skin(bpy)); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o, V


if __name__ == '__main__':
    import bpy
    out = os.path.abspath(sys.argv[1]) + '/'; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    L, _ = build(bpy, 'SM_BareFoot_L', 1, (.42, .24, .17)); R, _ = build(bpy, 'SM_BareFoot_R', -1, (.42, .24, .17)); print(len(L.data.vertices), 'points', L.dimensions[:])
    for o in (L, R):
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .22; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=out + o.name + '.fbx', use_selection=True, use_mesh_modifiers=True, mesh_smooth_type='FACE', colors_type='LINEAR', axis_forward='-Z', axis_up='Y')
    L.location = (.09, 0, .082); R.location = (-.09, .10, .082); sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 900, 500
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .14, .18, 1)
    l = bpy.data.lights.new('k', 'AREA'); l.energy = 12; l.size = .5; k = bpy.data.objects.new('k', l); k.location = (-.8, -.8, .9); from mathutils import Vector; k.rotation_euler = (Vector((0, 0, 0)) - k.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(k)
    bpy.ops.mesh.primitive_plane_add(size=5); c = bpy.data.cameras.new('c'); c.lens = 60; co = bpy.data.objects.new('c', c); co.location = (.35, -.75, .45); co.rotation_euler = (Vector((0, -.03, .06)) - co.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(co); sc.camera = co; sc.render.filepath = out + 'feet.png'; bpy.ops.render.render(write_still=True)
