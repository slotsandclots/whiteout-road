"""The pieces as models. Metres in Blender, one unit = 1 cm in the game after export.
Every face looks toward -Y, x is right, z up. Papers and boards have their origin in the middle, papers on the plane they hang or lie on, road signs on the ground between their posts."""
import bpy, bmesh, math, os, random, sys, zlib
from mathutils import Vector, Matrix, noise
from press import WORK
TEX = WORK + 'tex/'
def material(name, folder=TEX, plain=None, rough=.6, metal=0, alpha=False, back=None):
    """The same three pictures as in the game. back: colour of the unprinted side."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if plain: b.inputs['Base Color'].default_value = (*plain, 1); return m
    def pic(k, data):
        f = [folder + 'T_%s_%s%s' % (name, k, e) for e in ('.png', '.jpg')]; f = [x for x in f if os.path.exists(x)]
        if not f: return None
        n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f[0], check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return n
    d, n, o = pic('D', 0), pic('N', 1), pic('ORM', 1); col = d.outputs['Color']
    if back:
        g = t.nodes.new('ShaderNodeNewGeometry'); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; t.links.new(g.outputs['Backfacing'], x.inputs['Factor']); t.links.new(col, x.inputs['A']); x.inputs['B'].default_value = (*back, 1); col = x.outputs['Result']
    t.links.new(col, b.inputs['Base Color'])
    if alpha: t.links.new(d.outputs['Alpha'], b.inputs['Alpha'])
    if n: q = t.nodes.new('ShaderNodeNormalMap'); t.links.new(n.outputs['Color'], q.inputs['Color']); t.links.new(q.outputs['Normal'], b.inputs['Normal'])
    if o: s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(o.outputs['Color'], s.inputs['Color']); t.links.new(s.outputs['Green'], b.inputs['Roughness']); t.links.new(s.outputs['Blue'], b.inputs['Metallic'])
    return m
PLAIN = {      # surfaces without a picture
    'PostSteel': dict(plain=(.27, .28, .28), rough=.55, metal=.75),
    'SnowCap': dict(plain=(.80, .84, .90), rough=.85),
    'SignBack': dict(plain=(.36, .37, .38), rough=.5, metal=.6),
    'BackBoard': dict(plain=(.23, .15, .08), rough=.9),
    'HardBoard': dict(plain=(.16, .085, .04), rough=.5),
    'ClipSteel': dict(plain=(.55, .55, .56), rough=.28, metal=1)}
def steel(): return material('PostSteel', **PLAIN['PostSteel'])
def snow(): return material('SnowCap', **PLAIN['SnowCap'])
def finish(bm, name, mats, smooth=True):
    me = bpy.data.meshes.new('SM_Print_' + name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o)
    if smooth: me.shade_smooth() if hasattr(me, 'shade_smooth') else [setattr(f, 'use_smooth', True) for f in me.polygons]
    return o
LAY = {   # how a sheet hangs or lies: bend along its height and width (radians in all), lifted corners (cm)
    'wall': dict(bend=(.10, .0), lift=(0, 0, 2.6, 1.6)), 'loose': dict(bend=(.32, .12), lift=(1.0, 0, 4.2, 2.2)), 'flat': dict(bend=(.05, .03), lift=(.5, .2, .4, .8)), 'stiff': dict(bend=(.02, .02), lift=(0, 0, 0, 0)), 'roll': dict(bend=(.1, 1.4), lift=(0, 0, 0, 0))}
def paper(p):
    w, h = p['real']; L = LAY[p.get('lay', 'wall')]; q = max(w, h); nx, ny = max(6, round(18 * w / q)), max(6, round(18 * h / q)); fx = sorted({i / nx for i in range(nx + 1)} | {a for k, a, _ in p.get('folds', []) if k == 'v'}); fy = sorted({i / ny for i in range(ny + 1)} | {1 - a for k, a, _ in p.get('folds', []) if k == 'h'})
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); seed = zlib.crc32(p['id'].encode()) % 997
    def at(u, v):
        x, z = (u - .5) * w, (v - .5) * h; y = 0
        for k, a, f in p.get('folds', []): d = abs((u if k == 'v' else 1 - v) - a) * (w if k == 'v' else h); y -= max(0, 1 - d / ((w if k == 'v' else h) * .45)) * f * p.get('open', .045) * min(w, h)      # a fold never lies quite flat again
        by, bx = L['bend']; y -= by * h * (1 - v) ** 2 * .5; y -= bx * w * (u - .5) ** 2 * .5
        for (cu, cv), c in zip(((0, 1), (1, 1), (0, 0), (1, 0)), L['lift']): r = max(0, 1 - math.hypot((u - cu) * w, (v - cv) * h) / (min(w, h) * .55)); y -= c * r * r * min(1, q / 28)
        y += noise.noise(Vector((x * .09, z * .09, seed))) * p.get('crumple', .15) * .9; return Vector((x, y, z)) / 100
    Q = [[at(u, v) for u in fx] for v in fy]; deep = max(q.y for r in Q for q in r); V = [[bm.verts.new(q - Vector((0, deep, 0))) for q in r] for r in Q]      # nothing goes behind the wall or into the table
    for j in range(len(fy) - 1):
        for i in range(len(fx) - 1):
            f = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])); [setattr(l[uv], 'uv', (fx[a], fy[b])) for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))]
    from age import STOCK; back = tuple((c / 255 * .88) ** 2.2 for c in STOCK[p.get('stock', 'bond')]); return finish(bm, p['id'], [material(p['id'], alpha=True, back=back)])
def outline(w, h, r, n=5):
    P = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)): P += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)] if r else [(cx, cz)]
    return P
def slab(bm, uv, P, w, h, t, up=0, mats=(0, 1), lean=0):
    """Front with the print, sides and back without. P goes round against the clock as seen from the front (x right, z up)."""
    M = Matrix.Rotation(lean, 4, 'Y'); T = lambda x, y, z: Vector((0, 0, up / 100)) + M @ Vector((x / 100, y / 100, z / 100)); F = [bm.verts.new(T(x, -t / 2, z)) for x, z in P]; B = [bm.verts.new(T(x, t / 2, z)) for x, z in P]
    f = bm.faces.new(F); f.material_index = mats[0]; [setattr(l[uv], 'uv', (x / w + .5, z / h + .5)) for l, (x, z) in zip(f.loops, P)]
    f = bm.faces.new(B[::-1]); f.material_index = mats[1]; [setattr(l[uv], 'uv', (x / 60, z / 60)) for l, (x, z) in zip(f.loops, P[::-1])]
    for i in range(len(P)): j = (i + 1) % len(P); f = bm.faces.new((F[j], F[i], B[i], B[j])); f.material_index = mats[1]; [setattr(l[uv], 'uv', c) for l, c in zip(f.loops, ((0, 0), (.1, 0), (.1, .03), (0, .03)))]
def box(bm, a, b, mi, M=Matrix()):
    vs = [bm.verts.new(M @ (Vector((x, y, z)) / 100)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    for i in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([vs[k] for k in i]).material_index = mi
def cap(bm, w, z, t, mi, seed, thick=5):
    """Snow lying on an upper edge: lumpy, thicker in the middle of each heap, hanging a little over the front."""
    n = max(6, int(w / 7)); rows = []
    for i in range(n + 1):
        x = -w / 2 + w * i / n; e = min(1, min(i, n - i) / 1.6); k = thick * (.35 + .9 * abs(noise.noise(Vector((x * .045, seed, 0)))) + .3 * noise.noise(Vector((x * .2, seed, 4)))) * e + .25; d = t / 2 + 1.1 + .4 * k; dy = .5 * noise.noise(Vector((x * .1, seed, 9)))
        rows.append([bm.verts.new(Vector((x, y + dy, z + q)) / 100) for y, q in ((-d * .75, -.5 - .12 * k), (-d, .32 * k), (-d * .62, .8 * k), (0, k), (d * .62, .78 * k), (d, .3 * k), (d * .7, -.4))])
    for a, b in zip(rows, rows[1:]):
        for k in range(6): bm.faces.new((a[k], b[k], b[k + 1], a[k + 1])).material_index = mi
        bm.faces.new((a[6], b[6], b[0], a[0])).material_index = mi
    bm.faces.new(rows[0]).material_index = mi; bm.faces.new(rows[-1][::-1]).material_index = mi
def sign(p):
    """A road sign with its posts: U-shaped galvanised steel, holes left out."""
    w, h = p['real']; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); clear = p.get('clear', 150 if w < 100 else 170); up = clear + h / 2; seed = zlib.crc32(p['id'].encode()) % 997; mats = [material(p['id'], alpha=True), material('SignBack', **PLAIN['SignBack']), steel(), snow()]
    P = p['shape'] if 'shape' in p else outline(w, h, min(w, h) * .07); P = [(x * w, z * h) for x, z in P] if 'shape' in p else P; slab(bm, uv, P, w, h, .35, up)
    posts = p.get('posts', [0] if w < 100 else [-w * .28, w * .28])
    for x in posts:
        z1 = up + h / 2 - 4 if 'shape' not in p else up + h * .3; y0 = .2
        box(bm, (x - 2.2, y0, -40), (x + 2.2, y0 + .5, z1), 2); box(bm, (x - 2.7, y0, -40), (x - 2.2, y0 + 3, z1), 2); box(bm, (x + 2.2, y0, -40), (x + 2.7, y0 + 3, z1), 2); box(bm, (x - 4, y0 + 2.6, -40), (x - 2.7, y0 + 3, z1), 2); box(bm, (x + 2.7, y0 + 2.6, -40), (x + 4, y0 + 3, z1), 2)
    s = 1 if 'shape' in p else max(w, h) / max(p['size'])
    for bx, by in ([(x + w / 2, k * h) for x in posts for k in (.1, .9)] if 'shape' not in p else [(w / 2, h * .25), (w / 2, h * .75)]):
        M = Matrix.Translation(Vector((bx - w / 2, -.35, up + h / 2 - by)) / 100) @ Matrix.Rotation(math.pi / 2, 4, 'X'); r = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=.0095, radius2=.0085, depth=.006, matrix=M); [setattr(f, 'material_index', 2) for v in r['verts'] for f in v.link_faces]
    if p.get('cap', 1): cap(bm, w * (.96 if 'shape' not in p else p.get('capw', .3)), up + h / 2, .4, 3, seed, 3 + min(w, 250) * .018)
    o = finish(bm, p['id'], mats, False); return o
def board(p):
    """A board or sign without anything to hold it: whoever builds the house hangs it."""
    w, h = p['real']; t = p.get('thick', 1.8 if p.get('stock') == 'wood' else .4); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); side = material('wood_bare') if p.get('stock') == 'wood' else material('SignBack', **PLAIN['SignBack'])
    P = [(x * w, z * h) for x, z in p['shape']] if 'shape' in p else outline(w, h, p.get('round', 0)); slab(bm, uv, P, w, h, t); return finish(bm, p['id'], [material(p['id'], alpha=p.get('stock') != 'wood'), side], False)
def flat(bm, uv, w, h, y, mi):
    f = bm.faces.new([bm.verts.new(Vector((x * w, y, z * h)) / 100) for x, z in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]); f.material_index = mi; [setattr(l[uv], 'uv', c) for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1)))]
def decal(p):
    """Only the paint, two millimetres in front of the wall."""
    w, h = p['real']; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); flat(bm, uv, w, h, -.2, 0); return finish(bm, p['id'], [material(p['id'], alpha=True)], False)
def frame(p):
    """A picture in a wooden frame. Origin in the middle of the back, so that it hangs on y = 0. The back is brown board, for frames turned to the wall."""
    w, h = p['real']; k, t = 2.2, 1.8; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); flat(bm, uv, w, h, -t * .55, 0); W, H = w / 2, h / 2
    ring = lambda q, y: [bm.verts.new(Vector((x * (W + q), y, z * (H + q))) / 100) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; R = [ring(q, y) for q, y in ((k, 0), (k, -t * .7), (k * .72, -t), (k * .3, -t * .82), (-.3, -t * .7), (-.3, -t * .5))]
    for a, b in zip(R, R[1:]):
        for i in range(4):
            j = (i + 1) % 4; f = bm.faces.new((a[i], a[j], b[j], b[i])); f.material_index = 1; L = (2 * W if i % 2 == 0 else 2 * H) / 60; [setattr(l[uv], 'uv', c) for l, c in zip(f.loops, ((0, .1), (L, .1), (L, .16), (0, .16)))]
    f = bm.faces.new([bm.verts.new(Vector((x * (W + k * .9), -.1, z * (H + k * .9))) / 100) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))]); f.material_index = 2; return finish(bm, p['id'], [material(p['id'], alpha=True), material('wood_bare'), material('BackBoard', **PLAIN['BackBoard'])], False)
def clipboard(p):
    """The sheet on a brown hardboard clipboard with a steel clip."""
    o = paper(p); w, h = p['real']; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); slab(bm, uv, outline(w + 1.6, h + 3.4, 1.2, 4), w + 1.6, h + 3.4, .32, 1.0, (0, 0)); [setattr(v.co, 'y', v.co.y + .0017) for v in bm.verts]
    top = h / 2 + 1.9; low = min(v.co.y for v in o.data.vertices if v.co.z > (h / 2 - 5) / 100) * 100; y = min(-.5, low - .15)
    box(bm, (-5.2, y - .12, top - 3.4), (5.2, y, top - .4), 1); box(bm, (-5.2, y, top - .5), (5.2, 0, top - .4), 1); box(bm, (-1.7, y - .3, top - .5), (1.7, y - .12, top + 1.1), 1); M = Matrix.Translation(Vector((0, y - .25, top - 1.5)) / 100) @ Matrix.Rotation(math.pi / 2, 4, 'Y'); r = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=.0045, radius2=.0045, depth=.098, matrix=M); [setattr(f, 'material_index', 1) for v in r['verts'] for f in v.link_faces]
    b = finish(bm, p['id'] + '_board', [material('HardBoard', **PLAIN['HardBoard']), material('ClipSteel', **PLAIN['ClipSteel'])], False); [x.select_set(False) for x in bpy.context.selected_objects]; b.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); return o
def cloth(p):
    """A bed sheet tied at its corners: it sags between them and folds run in from each knot. Lies or hangs on y = 0, open to both sides."""
    w, h = p['real']; nx, ny = 26, 16; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); seed = zlib.crc32(p['id'].encode()) % 997; V = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny; x, z = (u - .5) * w, (v - .5) * h; g = p.get('sag', 16); z -= g * 4 * u * (1 - u) * (.35 + .65 * v); x += math.copysign(g * .56, .5 - u) * 4 * v * (1 - v) * abs(2 * u - 1); y = 0
            for cu, cv in ((0, 1), (1, 1), (0, 0), (1, 0)): dx, dz = (u - cu) * w, (v - cv) * h; r = math.hypot(dx, dz); y += 5 * math.sin(math.atan2(dz, dx) * 9) * math.exp(-r / 85) * min(1, r / 25)
            y += 7 * noise.noise(Vector((x * .012, z * .02, seed))); V.append(Vector((x, y, z)) / 100)
    deep = max(q.y for q in V); V = [bm.verts.new(q - Vector((0, deep, 0))) for q in V]; n = nx + 1
    for j in range(ny):
        for i in range(nx):
            a = j * n + i; f = bm.faces.new((V[a], V[a + 1], V[a + n + 1], V[a + n])); [setattr(l[uv], 'uv', ((i + s) / nx, (j + t) / ny)) for l, (s, t) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1)))]
    return finish(bm, p['id'], [material(p['id'], alpha=True, back=(.55, .54, .50))])
def label(p):
    """The paper round a tin (SM tins of tools/props/supplies.py: radius 3.75, height 11). Origin at the foot of the tin, the print looks at the reader."""
    L, h = p['real']; r = L / 2 / math.pi; n = 24; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); R = [[bm.verts.new(Vector((r * math.sin(2 * math.pi * (i / n - .5)), -r * math.cos(2 * math.pi * (i / n - .5)), z)) / 100) for i in range(n)] for z in (.7, .7 + h)]
    for i in range(n): j = (i + 1) % n; f = bm.faces.new((R[0][i], R[0][j], R[1][j], R[1][i])); [setattr(l[uv], 'uv', c) for l, c in zip(f.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)))]
    return finish(bm, p['id'], [material(p['id'], alpha=True)])
def trailpost(p):
    """A square post of old wood with a pointed top, carved on the front. The page lies on its side, because the wood grain runs along x."""
    h, w = p['real']; w /= 2; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); R = [[bm.verts.new(Vector((x * k, y * k, z)) / 100) for x, y in ((-w, -w), (w, -w), (w, w), (-w, w))] for z, k in ((-45, 1), (0, 1), (h - 2, .985), (h, .93), (h + 8, .06))]
    for r, (a, b) in enumerate(zip(R, R[1:])):
        z0, z1 = (-45, 0, h - 2, h, h + 8)[r:r + 2]
        for i in range(4):
            j = (i + 1) % 4; f = bm.faces.new((a[i], a[j], b[j], b[i])); f.material_index = 0 if i == 0 and r == 1 else 1
            for l, (s, z) in zip(f.loops, ((0, z0), (1, z0), (1, z1), (0, z1))): l[uv].uv = (z / h, 1 - s) if f.material_index == 0 else (z / 60, s * w / 30 + i * .23)
    bm.faces.new(R[-1]).material_index = 1; ring = [[bm.verts.new(Vector((x * (w + q) + 1.6 * noise.noise(Vector((x * 3, y * 5, z))), y * (w + q), z + 2.4 * noise.noise(Vector((x * 7, y * 4, z * .3))))) / 100) for x, y in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))] for q, z in ((.6, h - 1), (1.0, h + 2), (-w * .55, h + 9.5), (-w * .98, h + 11))]
    for a, b in zip(ring, ring[1:]): [setattr(bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i])), 'material_index', 2) for i in range(8)]
    return finish(bm, p['id'], [material(p['id']), material('wood_bare'), snow()], False)
KINDS = {'cloth': cloth, 'label': label, 'trailpost': trailpost, 'paper': paper, 'sign': sign, 'board': board, 'decal': decal, 'frame': frame, 'clipboard': clipboard}
def build(p): return KINDS[p['kind']](p)
