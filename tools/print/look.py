"""Pictures of the pieces in a scene. python3 look.py <scene> [draft]   Scenes are at the bottom."""
import sys, os, random, math, bpy, bmesh
from mathutils import Vector, Matrix, noise
from press import WORK
import models as M
from pieces import PIECES
P = {p['id']: p for p in PIECES}; DRAFT = 'draft' in sys.argv; EXT = WORK + 'ext/'
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def put(id, at=(0, 0, 0), yaw=0, pitch=0, roll=0, scale=1):
    """at in cm; pitch -90 lays a sheet on its back; roll turns it in its own plane"""
    o = M.build(P[id]); o.matrix_world = Matrix.Translation(Vector(at) / 100) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Scale(scale, 4); return o
def lamp(kind, at, to, power, color, size=.1, cone=40, blend=.5):
    l = bpy.data.lights.new('l', kind); l.energy = power; l.color = color; o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.location = Vector(at) / 100; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    if kind == 'SPOT': l.spot_size = math.radians(cone); l.spot_blend = blend; l.shadow_soft_size = size
    if kind == 'AREA': l.size = size
    return o
def world(c, k): w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = k
def camera(at, to, fov=40, focus=None, stop=2.8):
    c = bpy.data.cameras.new('c'); c.angle = math.radians(fov); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); o.location = Vector(at) / 100; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); S.camera = o; c.clip_start = .01
    if focus: c.dof.use_dof = True; c.dof.focus_distance = focus / 100; c.dof.aperture_fstop = stop
def grid(name, x0, x1, y0, y1, n, f, mat, uv=2.0):
    bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); V = [[bm.verts.new((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, f(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n))) for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n): q = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])); [setattr(l[L], 'uv', (l.vert.co.x / uv, l.vert.co.y / uv)) for l in q.loops]
    return M.finish(bm, name, [mat])
def flakes(n, x, y, z, r=(.0016, .005), seed=3):
    R = random.Random(seed); bm = bmesh.new()
    for i in range(n): q = Vector((R.uniform(*x), R.uniform(*y), R.uniform(*z))); s = R.uniform(*r); d = Vector((R.uniform(.5, 1.5), 0, R.uniform(-1, -.4))) * s * R.uniform(1, 3); a = Vector((0, 0, s)); bm.faces.new([bm.verts.new(q + k) for k in (-a, d * .5 - a * .3, a + d, a * .3 - d * .4)])
    m = M.material('Flake', plain=(.9, .92, .95), rough=.9); return M.finish(bm, 'flakes', [m])
def fog(k, color=(.6, .68, .8)):
    b = bpy.data.meshes.new('fog'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 20, 8)) @ Matrix.Diagonal((90, 90, 24, 1))); bm.to_mesh(b); m = bpy.data.materials.new('fog'); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); v = t.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = k; v.inputs['Color'].default_value = (*color, 1); v.inputs['Anisotropy'].default_value = .6; t.links.new(v.outputs[0], t.nodes['Material Output'].inputs['Volume']); b.materials.append(m); S.collection.objects.link(bpy.data.objects.new('fog', b))
def trees(n, x, y, seed=1, lod=1):
    R = random.Random(seed); T = EXT + 'import/snow_trees/'; kinds = []
    for k in ('Pine_A', 'Pine_B', 'Pine_Slim', 'Pine_Dead'):
        bpy.ops.import_scene.fbx(filepath=T + 'SM_%s_LOD%d.fbx' % (k, lod)); o = bpy.context.selected_objects[0]; o.data.materials.clear(); m = M.material('Conifer', T, alpha=True); o.data.materials.append(m); o.hide_render = True; kinds.append(o)
    for i in range(n): k = R.choice(kinds); o = k.copy(); o.hide_render = False; S.collection.objects.link(o); s = R.uniform(.8, 1.3); o.matrix_world = Matrix.Translation((R.uniform(*x), R.uniform(*y), -.1)) @ Matrix.Rotation(R.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(s, 4) @ k.matrix_world
def render(name, res=(1600, 1000), samples=72, exposure=0, look='AgX - Medium High Contrast'):
    if DRAFT: res = (res[0] // 2, res[1] // 2); samples = 24
    S.render.engine = 'CYCLES'; c = S.cycles; c.samples = samples; c.use_denoising = True; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 5; c.transparent_max_bounces = 12; c.volume_bounces = 0; S.render.resolution_x, S.render.resolution_y = res; S.view_settings.view_transform = 'AgX'; S.view_settings.look = look; S.view_settings.exposure = exposure
    S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92; os.makedirs(WORK + 'look', exist_ok=True); S.render.filepath = WORK + 'look/%s.jpg' % name; bpy.ops.render.render(write_still=True)
def snowfield(f=None): return grid('ground', -40, 40, -8, 70, 220, f or (lambda x, y: .22 * noise.noise((x * .25, y * .25, 1)) + .07 * noise.noise((x * .9, y * .9, 4)) + .02 * noise.noise((x * 4, y * 4, 2)) - .0), M.material('Snow', EXT + 'church_hall/'))
def road(id, at=(0, 0, 0), eye=(-190, -560, 150), to=(0, 0, 205), fov=46, yaw=6, name=None):
    """A sign beside the road at night, in the headlights of the car that has stopped in front of it."""
    snowfield(); trees(60, (-22, 24), (9, 40), 4); put(id, at, yaw); world((.05, .08, .14), .35); lamp('SPOT', (-330, -1100, 85), (10, 0, 215), 2600, (1, .87, .68), .09, 38, .7); lamp('SPOT', (-190, -1100, 85), (60, 0, 190), 2300, (1, .87, .68), .09, 38, .7)
    fog(.012); flakes(1500, (-6, 6), (-5, 7), (0, 5)); camera(eye, to, fov); render(name or 'road_' + id, exposure=.3)
def wall(name, items, eye=(26, -78, 156), to=(12, 0, 150), fov=42, light=((-55, -150, 175), (6, 0, 150), 150), cold=.12, **k):
    """Papers on a boarded wall by flashlight."""
    w = P['wall_boards']; [put('wall_boards', (x, 2.0, z)) for x in (-w['real'][0], 0, w['real'][0]) for z in (150 - w['real'][1], 150, 150 + w['real'][1])]
    for i, (id, x, z, r) in enumerate(items): put(id, (x, .9 - .5 * i, z), roll=r)
    world((.10, .15, .25), cold); lamp('SPOT', *light, (1, .86, .66), .025, 46, .75); lamp('AREA', (120, -160, 230), (0, 0, 150), 6, (.45, .62, 1), 1.2); camera(eye, to, fov, math.dist(eye, to), 4); render(name, **k)
def table(name, items, eye=(0, -46, 62), to=(0, 0, 0), fov=44, light=(-38, 26, 46), power=9, **k):
    """Papers on a table, by a lamp."""
    o = grid('table', -1.2, 1.2, -1, 1, 4, lambda x, y: -.004, M.material('Planks', EXT + 'church_hall/'), 1.1)
    for i, it in enumerate(items): put(it[0], (it[1], it[2], -.3 + .4 * i), yaw=it[3], pitch=-90)
    world((.12, .17, .28), .10); l = lamp('AREA', light, (0, 0, 0), power, (1, .74, .44), .16); lamp('AREA', (150, 60, 120), (0, 0, 0), 5, (.42, .6, 1), .9); camera(eye, to, fov, math.dist(eye, to), 5.6); render(name, **k)
SCENES = {
    'ansel': lambda: road('road_ansel_112'),
    'first_wall': lambda: wall('first_wall', [('evacuation_order', 0, 152, -1.5), ('missing_ruth', 25, 149, 2)]),
    'first_table': lambda: table('first_table', [('news_front', -4, 2, 6)]),
}
if __name__ == '__main__': SCENES[sys.argv[1]]()
