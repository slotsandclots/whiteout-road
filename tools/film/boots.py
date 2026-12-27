"""Our own pair of winter boots that somebody took off and put down side by side: SM_LeftBoots, one mesh, the toes to -y, the middle of the pair at 0.
python3 boots.py out-folder    writes the FBX for Unreal and a picture"""
import sys, math, os
import numpy as np


def blob(P, a, b, ra, rb):
    a, b = np.array(a), np.array(b); d = b - a; t = np.clip((P - a) @ d / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)


def melt(d, k): d = np.stack(d); return -k * np.log(np.exp(-d / k).sum(0))


def boot(h=.003, slack=0.):
    """one boot, x out of the body, y to the toes. Points, faces, colours. slack: how far the open shaft sinks to the side"""
    from skimage.measure import marching_cubes
    lo, hi = np.array((-.085, -.10, -.004)), np.array((.085, .225, .315)); ax = [np.arange(lo[i], hi[i], h) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); x, y, z = G[..., 0], G[..., 1], G[..., 2]
    sag = np.clip((z - .13) / .16, 0, 1); S = G.copy(); S[..., 0] = x - slack * sag ** 1.6; S[..., 1] = y + .012 * sag; fold = .0021 * (np.sin(z * 118 + 34 * x + 22 * y) + .8 * np.sin(z * 71 - 41 * x + 30 * y + 1)) * np.clip((z - .10) / .03, 0, 1) * np.clip((.235 - z) / .03, 0, 1)
    foot = melt([blob(S, (0, -.020, .055), (.002, .075, .050), .047, .044), blob(S, (.002, .080, .044), (.008, .140, .042), .046, .041), blob(S, (0, -.025, .060), (0, -.018, .150), .047, .050)], .012); foot = np.maximum(foot, .016 - z)
    shaft = np.sqrt((S[..., 0] / .92) ** 2 + ((S[..., 1] + .012) / 1.10) ** 2) - (.049 + .012 * np.clip((z - .12) / .17, 0, 1)); shaft = np.maximum(shaft, z - .285); shaft = np.maximum(shaft, .08 - z); out = melt([foot, shaft], .010) + fold
    seam = np.abs(blob(S, (0, .02, .20), (.004, .20, .060), .001, .001)); toe = np.linalg.norm((S - np.array((.008, .150, .030))) / np.array((1, 1.05, 1)), axis=-1); out -= .0022 * np.clip((.062 - toe) / .006, 0, 1)                    # the toe cap lies on top
    inner = np.sqrt((S[..., 0] / .92) ** 2 + ((S[..., 1] + .012) / 1.10) ** 2) - (.0415 + .012 * np.clip((z - .12) / .17, 0, 1)); inner = np.maximum(inner, .07 - z); cuff = np.maximum(np.sqrt((S[..., 0] / .92) ** 2 + ((S[..., 1] + .012) / 1.10) ** 2) - .0665, np.abs(z - .272) - .016); f = np.maximum(melt([out, cuff], .004), -inner)
    base = np.minimum(blob(G * (1, 1, 0), (0, -.030, 0), (.001, .02, 0), .046, .040), blob(G * (1, 1, 0), (.003, .06, 0), (.008, .138, 0), .046, .0455)); tread = np.where((np.sin(y * 300) > .2) & (z < .007), .004, 0) + np.where((y > .012) & (y < .040) & (z < .009), .02, 0); sole = np.maximum(base - .003 + tread, np.maximum(z - .024, .001 - z)); f = np.minimum(f, sole)
    V, F, _, _ = marching_cubes(f, 0, spacing=(h,) * 3); V = V + lo
    e = np.unique(np.sort(np.concatenate([F[:, (0, 1)], F[:, (1, 2)], F[:, (2, 0)]]), 1), axis=0); n = np.zeros(len(V)); np.add.at(n, e.ravel(), 1)
    for _ in range(2): Q = np.zeros_like(V); np.add.at(Q, e[:, 0], V[e[:, 1]]); np.add.at(Q, e[:, 1], V[e[:, 0]]); V = V * .5 + Q / n[:, None] * .5
    i = np.clip(((V - lo) / h).round().astype(int), 0, np.array(f.shape) - 1); at = lambda A: A[i[:, 0], i[:, 1], i[:, 2]]; R = np.random.default_rng(1); C = np.tile((.105, .058, .030), (len(V), 1)); worn = np.clip((V[:, 1] - .11) / .06, 0, 1) * .5; C = C * (1 - worn[:, None]) + np.array((.17, .11, .07)) * worn[:, None]
    C[V[:, 2] < .024] = (.018, .018, .020); C[(V[:, 2] > .254)] = (.30, .27, .22); C[at(inner) < .003] = (.10, .085, .065); C[(at(inner) < .003) & (V[:, 2] < .2)] = (.012, .010, .008); wet = np.clip((.075 - V[:, 2]) / .05, 0, 1)[:, None]; C = C * (1 - .45 * wet); T = F[:, ::-1]; front = V[V[:, 1] > .0]
    # the laces, crossed, loose at the top, over the front of the boot
    def on(px, pz): d = np.hypot(front[:, 0] - px, front[:, 2] - pz); q = front[np.argsort(d)[:40]]; return np.array((px, q[:, 1].max() + .0012, pz))
    ways = [[on(sg * .021 * (1 - 2 * t), .098 + .021 * i + .021 * t) for t in np.linspace(0, 1, 9)] for i in range(6) for sg in (1, -1)]; k = on(.004, .235)
    for sg in (1, -1): ways.append([on(sg * .021, .224), k]); ways.append([k, k + (sg * .018, .010, -.006), k + (sg * .030, .010, -.030), k + (sg * .026, .006, -.056), k + (sg * .031, .007, -.082)])
    for w in ways:
        w = np.array(w); n0 = len(V); n_ = len(w); d = np.gradient(w, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); s_ = np.cross(d, (0, 1, .01)); s_ /= np.linalg.norm(s_, axis=1, keepdims=True); q = np.cross(s_, d); ring = np.stack([w + .0021 * (s_ * math.cos(g) + q * math.sin(g)) for g in np.arange(6) * math.pi / 3], 1).reshape(-1, 3); V = np.concatenate([V, ring]); C = np.concatenate([C, np.tile((.30, .24, .16), (len(ring), 1))]); T = np.concatenate([T, [t for i in range(n_ - 1) for j in range(6) for t in ((n0 + i * 6 + j, n0 + i * 6 + (j + 1) % 6, n0 + i * 6 + 6 + j), (n0 + i * 6 + (j + 1) % 6, n0 + i * 6 + 6 + (j + 1) % 6, n0 + i * 6 + 6 + j))]])
    return V, T, C


def build(bpy, name='SM_LeftBoots'):
    P, T, K, n = [], [], [], 0
    for sg, turn, fwd, sl in ((1, 5, 0, .016), (-1, -3, .012, -.006)):
        V, F, C = boot(slack=sl); a = math.radians(turn * sg); q = np.c_[V[:, 0] * sg, -V[:, 1] + .05, V[:, 2]]; q = np.c_[q[:, 0] * math.cos(a) - q[:, 1] * math.sin(a), q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a), q[:, 2]] + (sg * .062, -fwd, 0); P.append(q); T.append((F[:, ::-1] if sg > 0 else F) + n); K.append(C); n += len(V)
    P, T, K = np.concatenate(P), np.concatenate(T), np.concatenate(K); me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], T.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(T)); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[K, np.ones(len(K))].ravel())
    m = bpy.data.materials.new('M_LeftBoots'); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .62; a = N.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; N.links.new(a.outputs[0], b.inputs['Base Color']); t = N.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 160; t.inputs['Detail'].default_value = 5; u = N.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .35; u.inputs['Distance'].default_value = .0015; g = N.nodes.new('ShaderNodeTexCoord'); N.links.new(g.outputs['Object'], t.inputs[0]); N.links.new(t.outputs[0], u.inputs['Height']); N.links.new(u.outputs[0], b.inputs['Normal']); me.materials.append(m); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


if __name__ == '__main__':
    import bpy; from mathutils import Vector
    out = os.path.abspath(sys.argv[1]) + '/'; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; o = build(bpy); print(len(o.data.vertices), 'points', o.dimensions[:]); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .16; o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=out + o.name + '.fbx', use_selection=True, use_mesh_modifiers=True, mesh_smooth_type='FACE', colors_type='LINEAR', axis_forward='-Z', axis_up='Y'); o.modifiers.clear()
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 700, 500; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .14, .18, 1); l = bpy.data.lights.new('k', 'AREA'); l.energy = 14; l.size = .5; k = bpy.data.objects.new('k', l); k.location = (-.9, -.7, .9); k.rotation_euler = (-k.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(k)
    bpy.ops.mesh.primitive_plane_add(size=5); c = bpy.data.cameras.new('c'); c.lens = 60; co = bpy.data.objects.new('c', c); co.location = (.45, -.85, .45); co.rotation_euler = (Vector((0, 0, .13)) - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(co); sc.camera = co; sc.render.filepath = out + 'boots.png'; bpy.ops.render.render(write_still=True)
