"""Pictures: python3 look.py <prop> [more props] [--baked] [--n samples] [--w width] [--az degrees] [--el degrees] [--near 0.7]"""
import sys
from base import *
import allprops


def ground(kind, size):
    from kit import noise3
    if kind == 'wood':
        stuff('tabletop', (.095, .052, .026), .62, grain=('wood_y', .9, .8), var=.3, dirt=0); w = max(12, size * .32); GROUP[0] = 'ground'
        for i in range(-6, 7): box((i * w + .3 * math.sin(i * 7), 5 * math.sin(i * 3), -1.5), (w - .25, size * 9, 3), 'tabletop', .25)
    else:
        n = 150; e = size * 5; V = []
        for i in range(n):
            for j in range(n):
                x, y = -e + 2 * e * i / (n - 1), -e + 2 * e * j / (n - 1); q = min(1, max(0, (math.hypot(x, y) - size * .55) / size)); V.append((x, y, -.15 + q * size * (.10 * noise3((x / size, y / size, 0), 1.1, 3) + .05 * noise3((x / size, y / size, 0), 3, 4)) + .012 * size * noise3((x / size, y / size, 0), 7, 1)))
        stuff('snowground', (.62, .67, .74), .85, var=.06, dirt=0, grain=('cast', 40 / size, 3)); add(V, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)], 'snowground')


DIM = 1


def light(kind, loc, to, size, power, col):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def shoot(path, box_, cam, w, n, near=1.0, lens=75, aspect=9 / 16):
    lo, hi = box_; c = (lo + hi) / 2; r = (hi - lo).length / 2; az, el = [math.radians(a) for a in cam]; d = r * near * lens / (18 * aspect) * 1.03
    v = Vector((-math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); cd = bpy.data.cameras.new('c'); cd.lens = lens; cd.clip_start = .1; cd.clip_end = 1e5; o = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(o)
    o.location = c + v * d; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); cd.dof.use_dof = True; cd.dof.focus_distance = d - r * .35; cd.dof.aperture_fstop = max(.08, 30 / d); cd.dof.aperture_fstop = 900 / d if d > 30 else 30
    P = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]; Q = o.rotation_euler.to_matrix().inverted(); hw = 18 / lens; hh = hw * aspect
    for _ in range(6):          # just far enough to see all of it
        q = [Q @ (p - o.location) for p in P]; k = max(max(abs(p.x) / (-p.z * hw), abs(p.y) / (-p.z * hh)) for p in q); mx = [(max(p[i] / -p.z for p in q) + min(p[i] / -p.z for p in q)) / 2 for i in (0, 1)]; o.location += Q.inverted() @ Vector((mx[0] * d, mx[1] * d, 0)); d *= k * 1.14 * near; o.location = o.location + v * (d - d / (k * 1.14 * near))
    side = Vector((-v.y, v.x, 0)).normalized(); s = r / 10 * DIM * DIM
    light('key', c + side * r * 3.0 + v * r * 1.2 + Vector((0, 0, r * 2.6)), c, r * .9, 20000 * s * s, (1, .74, .46)); light('rim', c - side * r * 3 - v * r * 2.2 + Vector((0, 0, r * 2.6)), c, r * 1.4, 17000 * s * s, (.50, .68, 1)); light('fill', c + v * r * 5 - side * r * 2, c, r * 4, 13000 * s * s, (.62, .74, 1))
    sc = bpy.context.scene; sc.camera = o; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x = w; sc.render.resolution_y = int(w * aspect); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; sc.render.filepath = path
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; b = wd.node_tree.nodes['Background']; b.inputs[0].default_value = (.05, .07, .11, 1); b.inputs[1].default_value = .55
    bpy.ops.render.render(write_still=True)


def baked(m, name):
    m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new; e = N('ShaderNodeOutputMaterial'); B = N('ShaderNodeBsdfPrincipled'); L(B.outputs[0], e.inputs[0]); t = {}
    for k in 'D', 'ORM', 'N': n = N('ShaderNodeTexImage'); n.image = bpy.data.images.load(WORK + 'out/%s/T_%s_%s.png' % (name, name[3:], k)); n.image.colorspace_settings.name = 'sRGB' if k == 'D' else 'Non-Color'; t[k] = n.outputs[0]
    s = N('ShaderNodeSeparateColor'); L(t['ORM'], s.inputs[0]); L(t['D'], B.inputs['Base Color']); L(s.outputs[1], B.inputs['Roughness']); L(s.outputs[2], B.inputs['Metallic']); n = N('ShaderNodeNormalMap'); L(t['N'], n.inputs[1]); L(n.outputs[0], B.inputs['Normal'])


if __name__ == '__main__':
    A = sys.argv[1:]; opt = lambda k, d: float(A[A.index(k) + 1]) if k in A else d; bk = '--baked' in A; names = [a if a.startswith('SM_') else 'SM_' + a for a in A if (a if a.startswith('SM_') else 'SM_' + a) in PROPS]
    for name in names:
        fn, size, cam, gr, fit, tag = PROPS[name]; DIM = .85 if gr == 'snow' else 1
        if bk: bpy.ops.wm.open_mainfile(filepath=WORK + name + '_baked.blend'); o = bpy.data.objects[name]
        else: o = build(name)
        co = np.array([v.co for v in o.data.vertices]); lo, hi = Vector(co.min(0)), Vector(co.max(0)); print(name, tris(o), 'tris', [round(x, 1) for x in lo], [round(x, 1) for x in hi], flush=True); ground(gr, max(hi - lo)); drop = 0 if lo.z > -.6 else lo.z - (.15 if gr == 'snow' or lo.z > -14 else 12)      # what is held or hangs is seen above the floor
        for q in bpy.data.objects:
            if drop and q != o and q.type == 'MESH': q.location.z = drop
        for m in bpy.data.materials:
            if bk and m.name == 'M_prop': baked(m, name)
            else:
                if m.name.startswith('M_'): m.name = m.name[2:]
                if m.name in LIT or m.name.startswith(('tabletop', 'snowground')) or not bk: nodes(m)
        shoot('%s%s%s.jpg' % (WORK, name, '_baked' if bk else ''), (lo, hi), (opt('--az', cam[0]), opt('--el', cam[1])), int(opt('--w', 1000)), int(opt('--n', 48)), opt('--near', 1))
