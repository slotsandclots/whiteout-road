"""Pictures: python3 look.py <out.jpg> day|dusk|night [--w n] [--n samples] [--cam x,y,z --to x,y,z --lens f] piece@x,y,yaw[,scale] ...
Pieces come from the .npz files make.py leaves in the work folder."""
import sys
from land import *
import pickle


def world(mode, w, samples):
    import bpy
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = w, w * 9 // 16; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; sky = dict(day=((.50, .56, .64), .85), dusk=((.13, .18, .28), .8), night=((.022, .034, .060), .8))[mode]; bg.inputs[0].default_value = (*sky[0], 1); bg.inputs[1].default_value = sky[1]
    l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.color, l.angle = dict(day=(1.7, (1, .93, .84), .12), dusk=(.55, (1, .72, .50), .10), night=(.16, (.55, .70, 1), .08))[mode]; o = bpy.data.objects.new('sun', l); bpy.context.collection.objects.link(o); from mathutils import Vector; o.rotation_euler = Vector((.62, .55, -.50)).to_track_quat('-Z', 'Y').to_euler()
    if mode != 'day': sc.view_settings.exposure = 1.0


def haze(density, col):
    import bpy
    m = bpy.data.materials.new('haze'); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); v = T.nodes.new('ShaderNodeVolumeScatter'); v.inputs[0].default_value = (*col, 1); v.inputs[1].default_value = density; T.links.new(v.outputs[0], T.nodes.new('ShaderNodeOutputMaterial').inputs[1]); bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 20)); o = bpy.context.object; o.scale = (300, 300, 44); o.data.materials.append(m)


def ground(f=None, r=60, step=.25, road=None):
    X, Y = patch(-r, r, -r, r, step * 2); H = .05 * fbm(X, Y, 0, .25, 900, 3) + .02 * noise(X * .8, Y * 3, 0, 1, 905) - .02
    if f: H = f(X, Y, H)
    p = Piece('ground'); sheet(p, X, Y, H, -99); return p.mesh()


def water(z):
    import bpy
    X, Y = patch(-150, 150, -150, 150, 1.5); p = Piece('water'); sheet(p, X, Y, z + .03 * fbm(X, Y, 0, .4, 950, 3), -99); o = p.mesh(); m = bpy.data.materials.new('water'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.008, .016, .020, 1); b.inputs['Roughness'].default_value = .12; o.data.materials[0] = m


def place(name, x, y, yaw=0, s=1, z=0):
    import bpy
    if name not in bpy.data.meshes: o = pickle.load(open(WORK + 'p/' + name + '.pkl', 'rb')).mesh()
    else: o = bpy.data.objects.new(name, bpy.data.meshes[name]); bpy.context.collection.objects.link(o)
    o.location = (x, y, z); o.rotation_euler.z = math.radians(yaw); o.scale = (s, s, s); return o


def shoot(path, cam, to, lens):
    import bpy; from mathutils import Vector
    c = bpy.data.cameras.new('c'); c.lens = lens; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = cam; o.rotation_euler = (Vector(to) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); s = bpy.context.scene; s.camera = o; s.render.filepath = path; bpy.ops.render.render(write_still=True)


def start():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)


if __name__ == '__main__':
    A = sys.argv[1:]; opt = lambda k, d: A[A.index(k) + 1] if k in A else d; vec = lambda s: tuple(map(float, s.split(','))); start(); world(A[1], int(opt('--w', 1280)), int(opt('--n', 40)))
    if '--water' in A: water(float(opt('--water', 0)))
    else: ground()
    for a in A:
        if '@' in a: n, q = a.split('@'); q = vec(q); place(n, *q)
    shoot(os.path.abspath(A[0]), vec(opt('--cam', '0,-12,1.7')), vec(opt('--to', '0,0,1')), float(opt('--lens', 35)))
