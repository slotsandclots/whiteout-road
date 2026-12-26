"""Pictures and a short film of the dog. python dog_film.py WORK_FOLDER still OUT.jpg | film OUT_FOLDER"""
import bpy, math, os, sys; from mathutils import Vector
W, kind, OUT = sys.argv[1:4]; bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'dog.blend')); S = bpy.context.scene; A = bpy.data.objects['dog']
for t in A.animation_data.nla_tracks: t.mute = True
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .15, .26, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
def lamp(n, kind, power, colour, at, to, size): l = bpy.data.lights.new(n, kind); l.energy = power; l.color = colour; l.size = size; o = bpy.data.objects.new(n, l); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
lamp('door', 'AREA', 75, (1, .62, .30), (1.9, -1.5, 1.5), (0, 0, .3), .7); lamp('sky', 'AREA', 60, (.55, .72, 1), (-2.2, 2.2, 2.6), (0, 0, .3), 1.6)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=14); g = bpy.context.object; t = bpy.data.textures.new('n', 'CLOUDS'); t.noise_scale = .9; d = g.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = .025; d.mid_level = .38; bpy.ops.object.shade_smooth(); m = bpy.data.materials.new('snow'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.72, .76, .82, 1); g.data.materials.append(m)
S.render.engine = 'CYCLES'; S.cycles.transparent_max_bounces = 16; S.cycles.max_bounces = 4; S.cycles.use_denoising = True; c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92; S.view_settings.exposure = .6
def play(n, f):
    A.animation_data.action = bpy.data.actions['Dog_' + n]; A.animation_data.action_slot = A.animation_data.action.slots[0]; S.frame_set(int(f))
def look(at, to, lens): co.location = at; co.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens
if kind == 'still':
    S.cycles.samples = 160; S.render.resolution_x, S.render.resolution_y = 1600, 1050; play("growl", 12); look((1.55, -1.5, .46), (-.02, 0, .32), 58); S.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else:
    os.makedirs(OUT, exist_ok=True); S.cycles.samples = 10; S.render.resolution_x, S.render.resolution_y = 720, 480; i = 0; look((1.0, -2.1, .55), (-.03, 0, .30), 52)
    for n, a, b in (('idle', 0, 60), ('idle_to_growl', 0, 22), ('growl', 0, 40), ('bark', 0, 34), ('walk', 0, 60), ('eat', 0, 46), ('wag', 0, 46), ('lie_down', 0, 56), ('lie', 0, 40)):
        for f in range(a, b, 2):
            play(n, f % 30 if n == 'walk' else f); A.location.x = 0; S.render.filepath = os.path.join(OUT, '%04d.jpg' % i); i += 1; os.path.exists(S.render.filepath) or bpy.ops.render.render(write_still=True)
