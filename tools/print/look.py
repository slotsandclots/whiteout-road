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
def road(id, at=(0, 0, 0), eye=(-190, -560, 150), to=(0, 0, 205), fov=46, yaw=6, name=None, more=()):
    """A sign beside the road at night, in the headlights of the car that has stopped in front of it."""
    snowfield(); trees(60, (-22, 24), (9, 40), 4); put(id, at, yaw); [put(i, a, y) for i, a, y in more]; world((.05, .08, .14), .35); lamp('SPOT', (-330, -1100, 85), (10, 0, 215), 2600, (1, .87, .68), .09, 38, .7); lamp('SPOT', (-190, -1100, 85), (60, 0, 190), 2300, (1, .87, .68), .09, 38, .7)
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
def woods():
    """The picture in the clipping about Dale: the trees above the pass before it was light."""
    f = lambda x, y: .5 * noise.noise((x * .09, y * .09, 1)) + .07 * noise.noise((x * .9, y * .9, 4)) + .03 * y; snowfield(f); trees(46, (-20, 20), (13, 48), 9); trees(3, (-9, -4), (5, 9), 2); world((.5, .56, .66), .5); fog(.02); camera((60, -300, 175), (-60, 1500, 260), 44); render('woods', (900, 620), 48, .4); os.replace(WORK + 'look/woods.jpg', WORK + 'photo/woods.jpg')
def street(name='shops'):
    """Signs over the doors, early in the morning."""
    w = P['wall_boards']; W = w['real'][0]; [put('wall_boards', (x * W, 6, 60 + z * W)) for x in range(-5, 6) for z in range(6)]; y = 0
    for id, x, z in (('shop_kessler', -235, 330), ('shop_pharmacy', 215, 330), ('shop_hardware', -265, 235), ('shop_boats', 90, 232), ('sign_chapel', 330, 215), ('shop_lodge', -300, 135), ('board_are_you_cold', -80, 140), ('no_fuel', 90, 135), ('board_gone_ferry', 290, 95), ('shop_police', 130, 45)): put(id, (x, 2.5, z))
    world((.42, .52, .68), .55); lamp('SPOT', (-500, -900, 420), (-60, 0, 220), 5200, (1, .82, .6), .2, 60, .8); camera((30, -1010, 215), (5, 0, 226), 52); render(name, (1800, 1000), exposure=.2)
def shelf(name='shelf'):
    """The numbered tins of the kitchen in Carrow, with the labels on plain cylinders."""
    [put('wall_boards', (x, 14, 150)) for x in (-120, 0, 120)]; bm = bmesh.new(); M.box(bm, (-90, -12, 137), (90, 12, 140), 0); M.finish(bm, 'plank', [M.material('wood_bare')], False)
    for i, k in enumerate(('peaches', 'beans', 'corn', 'soup', 'pears', 'stew')):
        x = -30 + 12 * i; put('can_' + k, (x, 0, 140), yaw=(6, -9, 4, 12, -5, 8)[i]); bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.0375, depth=.11, location=(x / 100, 0, 1.455)); bpy.context.object.data.materials.append(M.material('ClipSteel', **M.PLAIN['ClipSteel'])); bpy.ops.object.shade_smooth_by_angle(angle=.6)
    world((.10, .15, .25), .2); lamp('SPOT', (-50, -120, 190), (0, 0, 146), 90, (1, .86, .66), .03, 46, .75); camera((4, -72, 156), (0, 0, 146), 54); render(name)
SCENES = {
    'shops': street, 'cora': lambda: table('cora', [('cora_boat', -24, 14, 24), ('railroad_page_crossed', 17, 13, -14), ('cora_school', -17, -6, 7), ('cora_farm', 0, -3, -4), ('cora_last', 17, -7, -9)], eye=(0, -36, 52), to=(0, 0, 0), fov=52, power=8), 'chart': lambda: table('chart', [('find_chart', 0, 2, 3)], eye=(0, -46, 60), fov=50, power=8),
    'notes': lambda: wall('notes', [('map_pins', 0, 152, 0), ('missing_ruth', -44, 158, 2), ('note_ruth_noon', -20, 126, -3), ('note_ruth_dark', -8, 125, 4), ('note_ruth_water', 5, 127, -2), ('list_names', 44, 150, 1), ('missing_cole', -43, 128, -3), ('drawing_mountain', 24, 124, 3)], eye=(8, -118, 146), to=(0, 0, 144), fov=48, light=((-40, -200, 185), (0, 0, 148), 330)),
    'verse': lambda: wall('verse', [('wall_verse', 0, 160, 0)], eye=(40, -260, 150), to=(8, 0, 158), fov=48, light=((-80, -330, 150), (0, 0, 160), 900)),
    'signs': lambda: road('sign_evac', name='signs', more=[('town_cold_spring', (-330, 190, 0), 14), ('sign_thin_ice', (90, 330, 0), -4)], eye=(-60, -680, 160), to=(-20, 0, 185), fov=52),
    'ansel': lambda: road('road_ansel_112'),
    'first_wall': lambda: wall('first_wall', [('evacuation_order', 0, 152, -1.5), ('missing_ruth', 25, 149, 2)]),
    'lobby': lambda: wall('lobby', [('list_doors', -20, 152, .5), ('house_rules', 14, 158, -1.5), ('list_supper', 40, 150, 1), ('list_tower', 72, 156, 0), ('board_knock', -88, 160, -1)], eye=(-22, -200, 154), to=(-22, 0, 154), fov=62, light=((-70, -260, 185), (-14, 0, 152), 520)),
    'post': lambda: road('post_trail', name='post', eye=(-60, -260, 150), to=(10, 0, 118), fov=50, yaw=-14),
    'carrow': lambda: road('street_union', name='carrow', more=[('street_alder', (-150, 140, 0), 12), ('bus_stop', (120, 60, 0), -8), ('town_carrow', (-420, 420, 0), 14)], eye=(-60, -620, 160), to=(-10, 0, 200), fov=54),
    'yard': lambda: road('station_stillwell', name='yard', more=[('station_cutler', (-420, 380, 0), 14)], eye=(-40, -560, 150), to=(-20, 0, 190), fov=52),
    'train': lambda: table('train', [('map_line', -8, 2, 4), ('list_count', 24, -4, -11)], eye=(4, -46, 58), to=(4, -1, 0), fov=52, power=8),
    'finds': lambda: table('finds', [('map_hollow', -7, 2, 4), ('bus_ticket_carrow', 34, 9, -12), ('bus_ticket_carrow_back', 35, -4, 9)], eye=(5, -46, 64), to=(5, 0, 0), fov=60, power=11),
    'shelf': shelf,
    'woods': woods, 'first_table': lambda: table('first_table', [('news_front', -4, 2, 6)]),
}
if __name__ == '__main__': SCENES[sys.argv[1]]()
