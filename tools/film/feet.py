"""Our own bare feet, for people who walk off without their boots: SM_BareFoot_L and SM_BareFoot_R.
Everything is measured from the ankle bone, x out of the body, y to the toes, z up, in metres. A foot is a set of soft blobs melted together, then meshed.
python3 feet.py out-folder    writes the two FBX files for Unreal and a picture"""
import sys, math, os
import numpy as np

ANKLE = .082                    # the ankle bone above the sole
# a, b: ends of a blob; ra, rb: its radii. x is towards the little toe
BONES = [
    ((0, -.012, .16), (0, -.004, .06), .041, .037),            # shin into ankle
    ((0, -.030, .13), (0, -.044, .035), .022, .027),           # tendon and heel
    ((0, -.040, -.050), (.002, -.012, -.046), .033, .033),     # heel
    ((0, .010, .010), (-.010, .075, -.026), .034, .026),       # instep
    ((.016, .000, -.036), (.026, .085, -.054), .026, .024),    # outer edge
    ((-.022, .080, -.054), (-.024, .108, -.058), .027, .024),  # ball of the big toe
    ((.004, .085, -.052), (.026, .096, -.058), .025, .022),    # ball
    ((-.027, .115, -.062), (-.024, .152, -.067), .0175, .0155)] # big toe
TOES = [((-.003, .116, -.064), (-.002, .147, -.0715), .0125, .0105), ((.012, .112, -.065), (.014, .138, -.0725), .0118, .0098), ((.026, .105, -.066), (.028, .127, -.0735), .011, .0092), ((.038, .094, -.067), (.040, .112, -.0745), .0105, .0088)]
MALLEOLI = [((-.026, -.006, .012), .0125), ((.026, -.014, .004), .012)]


def blob(P, a, b, ra, rb):
    a, b = np.array(a), np.array(b); d = b - a; t = np.clip((P - a) @ d / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)


def melt(d, k): d = np.stack(d); return -k * np.log(np.exp(-d / k).sum(0))


def foot(h=.0028):
    """points and faces of a left foot; x is out of the body"""
    from skimage.measure import marching_cubes
    lo, hi = np.array((-.075, -.095, -.095)), np.array((.075, .185, .175)); ax = [np.arange(lo[i], hi[i], h) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    main = melt([blob(G, *b) for b in BONES] + [np.linalg.norm(G - np.array(c), axis=-1) - r for c, r in MALLEOLI], .0065); toes = np.stack([blob(G, *b) for b in TOES]).min(0)
    f = melt([main, toes], .0022)
    f = np.maximum(f, -(G[..., 2] + ANKLE - .001))                                        # flat where it stands
    arch = np.linalg.norm((G - np.array((-.050, .030, -.088))) / np.array((.030, .042, .024)), axis=-1) - 1; f = np.maximum(f, -arch * .02)
    f = np.maximum(f, G[..., 2] - .150)
    V, F, _, _ = marching_cubes(f, 0, spacing=(h,) * 3); V = V + lo
    e = np.unique(np.sort(np.concatenate([F[:, (0, 1)], F[:, (1, 2)], F[:, (2, 0)]]), 1), axis=0); n = np.zeros(len(V)); np.add.at(n, e.ravel(), 1)
    for _ in range(4): S = np.zeros_like(V); np.add.at(S, e[:, 0], V[e[:, 1]]); np.add.at(S, e[:, 1], V[e[:, 0]]); V = V * .5 + S / n[:, None] * .5
    return V, F[:, ::-1]


def bend(V):
    """how much of a point goes with the toes, and how much with the shin"""
    s = lambda x: x * x * (3 - 2 * x); return s(np.clip((V[:, 1] - .085) / .035, 0, 1)), s(np.clip((V[:, 2] - .015) / .07, 0, 1))


def nail(V):
    """1 on the five nails"""
    w = np.zeros(len(V))
    for a, b, ra, rb in BONES[-1:] + TOES: b = np.array(b); q = (V - b - np.array((0, .003, rb * .92))) / np.array((rb * .72, rb * .85, rb * .5)); w = np.maximum(w, np.clip(3 * (1 - np.linalg.norm(q, axis=1)), 0, 1))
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
    V, F = foot(); P = np.c_[V[:, 0] * side, -V[:, 1], V[:, 2]]; F = F[:, ::-1] if side > 0 else F
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[colour(V, tone), np.ones(len(V))].ravel()); me.materials.append(skin(bpy)); me.update()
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
