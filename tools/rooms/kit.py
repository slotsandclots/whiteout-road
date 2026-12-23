"""Shapes, surfaces and pictures for our own rooms. Everything is written in the game's centimetres (x, y, z; left-handed) and
turned over once, on its way into Blender, so a layout number here is the same number in data/scenes.json."""
import bpy, bmesh, math, os, json
import numpy as np
from mathutils import Vector, Matrix, Euler
WORK = os.path.expanduser(os.environ.get('ROOM_WORK', '~/room-work')) + '/'
TEX = WORK + 'tex/'
# surface: centimetres one picture covers
SIZE = {'Floor': 120, 'Vinyl': 50, 'Steel': 60, 'Quilt': 40, 'Formica': 60, 'Enamel': 150, 'Tile': 100, 'Wood': 100, 'Plain': 40, 'Chrome': 60, 'Snow': 200, 'Wool': 30,
        'Planks': 160, 'Bead': 80, 'Plaid': 36, 'Knit': 12, 'Pine': 120, 'Plaster': 240, 'Shingle': 160,
        'Paint': 200, 'Lino': 200, 'Acoustic': 61}
PRINTS = ('Sign', 'Paper', 'Hall', 'Ward')       # pictures with writing on them, one atlas each
MODELS, PLACED = {}, []

def curve(P, n=4):
    """A smooth line through the points (or through any numbers that go with them)."""
    P = [np.atleast_1d(np.asarray(p, float)) for p in P]; Q = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        for t in np.arange(n) / n: a, b, c, d = Q[i - 1:i + 3]; out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-1]); return [tuple(p) if len(p) > 1 else float(p[0]) for p in out]

def R(rot):         # game rotation [pitch, yaw, roll] is not needed for shapes: yaw about z, plus tilts about x and y, in degrees
    return Euler([math.radians(a) for a in rot]).to_matrix()

class Model:
    """One mesh of the game. Its own zero is where it is placed."""
    def __init__(self, name):
        self.name, self.bm = name, bmesh.new(); self.uv = self.bm.loops.layers.uv.new('UVMap'); self.col = self.bm.loops.layers.float_color.new('Tint'); self.mats = []
        self.M = Matrix.Identity(4); self.boxes = 0; MODELS[name] = self
    def slot(self, mat):
        if mat not in self.mats: self.mats.append(mat)
        return self.mats.index(mat)
    def at(self, pos=(0, 0, 0), rot=(0, 0, 0)):
        """Everything after this is built around that point, until the next at()."""
        self.M = Matrix.Translation(pos) @ R(rot).to_4x4(); return self
    def add(self, V, F, mat, tint=(1, 1, 1), uv=None, smooth=False, along=None, scale=1.0, shift=None):
        """V: points, F: faces. uv: per face corner, or None for a picture that lies flat on whichever side the face is on.
        along: the axis (0, 1, 2) in which the grain runs."""
        s = self.slot(mat); size = SIZE.get(mat, 100) * scale; vs = [self.bm.verts.new(self.M @ Vector(v)) for v in V]; made = []
        shift = shift if shift is not None else (0.37 * len(self.bm.faces) % 1, 0.61 * len(self.bm.faces) % 1) if mat not in ('Floor', 'Tile', 'Quilt') else (0, 0)
        for i, f in enumerate(F):
            f = list(dict.fromkeys(f))
            if len(f) < 3: continue
            try: q = self.bm.faces.new([vs[k] for k in f])
            except ValueError: continue
            q.material_index = s; q.smooth = smooth; made.append(q)
            if uv is not None: c = [uv[i][k] for k in range(len(f))] if len(uv[i]) == len(f) else uv[i]
            else:
                P = [Vector(V[k]) for k in f]; n = Vector((0, 0, 0))
                for a in range(len(P)): n += P[a].cross(P[(a + 1) % len(P)])
                ax = max(range(3), key=lambda k: abs(n[k])); u, w = [(1, 2), (0, 2), (0, 1)][ax]
                if along is not None and along == w: u, w = w, u
                c = [(p[u] / size + shift[0], p[w] / size + shift[1]) for p in P]
            for l, t in zip(q.loops, c): l[self.uv].uv = t; l[self.col] = (*tint, 1)
        return made
    # ---- shapes
    def box(self, a, b, mat, tint=(1, 1, 1), bevel=0.6, seg=2, **k):
        """From corner a to corner b, with worn edges."""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        if float(min(b - a)) > 1.5: self.boxes += 1; e = 0.03 * (self.boxes % 5); a -= e; b += e      # two boxes that meet never share a face, or they would flicker
        for v in bm.verts: v.co = Vector([(a[i] + b[i]) / 2 + v.co[i] * (b[i] - a[i]) for i in range(3)])
        bevel = min(bevel, 0.45 * float(min(b - a)))
        if bevel > 0.05: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, profile=0.5, affect='EDGES')
        big = {f.index for f in bm.faces}; bm.verts.index_update(); V = [v.co[:] for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
        return self.add(V, F, mat, tint, smooth=bevel > 0.05, **k)
    def lathe(self, prof, mat, tint=(1, 1, 1), seg=24, cap=True, tile=None, **k):
        """prof: [radius, height] from the bottom up, turned round z. A point given twice is a sharp edge."""
        size = SIZE.get(mat, 100); V, F, U = [], [], []; n = len(prof); L = [0]
        for i in range(1, n): L.append(L[-1] + math.dist(prof[i], prof[i - 1]))
        turns = max(1, round(2 * math.pi * max(p[0] for p in prof) / size)) if tile is None else tile
        for r, z in prof: V += [(r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg), z) for j in range(seg)]
        for i in range(n - 1):
            if math.dist(prof[i], prof[i + 1]) < 1e-6: continue
            for j in range(seg):
                j2 = (j + 1) % seg; F.append([i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j]); U.append([(j / seg * turns, L[i] / size), ((j + 1) / seg * turns, L[i] / size), ((j + 1) / seg * turns, L[i + 1] / size), (j / seg * turns, L[i + 1] / size)])
        self.add(V, F, mat, tint, uv=U, smooth=True, **k)
        if cap:
            for (r, z), up in ((prof[0], False), (prof[-1], True)):
                if r > 0.05:
                    P = [(r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg), z) for j in range(seg)]; self.add(P, [list(range(seg)) if up else list(range(seg))[::-1]], mat, tint)
    def tube(self, pts, r, mat, tint=(1, 1, 1), seg=8, closed=False, **k):
        """A pipe through the points, r a number or one for each point."""
        P = [Vector(p) for p in pts]; n = len(P); rr = [r] * n if np.ndim(r) == 0 else list(r); size = SIZE.get(mat, 100); V, F, U = [], [], []; up = None; L = 0; Ls = []
        for i in range(n):
            a = P[(i - 1) % n] if closed or i else P[0]; b = P[(i + 1) % n] if closed or i < n - 1 else P[-1]; t = (b - a).normalized()
            if up is None: up = t.orthogonal().normalized()
            up = (up - t * up.dot(t)).normalized(); s = t.cross(up); V += [tuple(P[i] + rr[i] * (math.cos(2 * math.pi * j / seg) * up + math.sin(2 * math.pi * j / seg) * s)) for j in range(seg)]
            if i: L += (P[i] - P[i - 1]).length
            Ls.append(L / size)
        for i in range(n if closed else n - 1):
            for j in range(seg):
                i2, j2 = (i + 1) % n, (j + 1) % seg; F.append([i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j]); u0 = Ls[i]; u1 = Ls[i + 1] if i + 1 < n else Ls[i] + 0.1; U.append([(u0, j / seg), (u0, (j + 1) / seg), (u1, (j + 1) / seg), (u1, j / seg)])
        self.add(V, F, mat, tint, uv=U, smooth=True, **k)
        if not closed: self.add(V[:seg], [list(range(seg))[::-1]], mat, tint); self.add(V[-seg:], [list(range(seg))], mat, tint)
    def strip(self, S, mat, tint=(1, 1, 1), seg=8):
        """A flat bar with round edges, bent up and down. S: [x, y, z, half width, half height] along it."""
        n = len(S); V = [(x, y + w * math.cos(2 * math.pi * j / seg), z + h * math.sin(2 * math.pi * j / seg)) for x, y, z, w, h in S for j in range(seg)]
        self.add(V, [[i * seg + (j + 1) % seg, i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg] for i in range(n - 1) for j in range(seg)] + [list(range(seg)), list(range((n - 1) * seg, n * seg))[::-1]], mat, tint, smooth=True)
    def extrude(self, prof, axis, a, b, mat, tint=(1, 1, 1), smooth=False, closed=True, cuts=1, bend=None, **k):
        """A flat outline (the other two axes, in order) pulled along axis from a to b."""
        o = [i for i in range(3) if i != axis]; n = len(prof); size = SIZE.get(mat, 100); L = [0]
        for i in range(1, n + 1): L.append(L[-1] + math.dist(prof[i % n], prof[i - 1]))
        V, F, U = [], [], []
        for c in range(cuts + 1):
            t = a + (b - a) * c / cuts
            for p in prof: v = [0, 0, 0]; v[axis] = t; v[o[0]], v[o[1]] = p; V.append(bend(v) if bend else tuple(v))
        for c in range(cuts):
            u0, u1 = (a + (b - a) * c / cuts) / size, (a + (b - a) * (c + 1) / cuts) / size
            for i in range(n if closed else n - 1): i2 = (i + 1) % n; F.append([c * n + i, c * n + i2, (c + 1) * n + i2, (c + 1) * n + i]); U.append([(u0, L[i] / size), (u0, L[i + 1] / size), (u1, L[i + 1] / size), (u1, L[i] / size)])
        self.add(V, F, mat, tint, uv=U, smooth=smooth, **k)
        if closed: self.add(V[:n], [list(range(n))[::-1]], mat, tint); self.add(V[-n:], [list(range(n))], mat, tint)
    def sheet(self, fn, nu, nv, mat, tint=(1, 1, 1), size=None, smooth=True, two=False, **k):
        """fn(u, v) with u and v from 0 to 1 gives a point. size: centimetres it measures along u and v."""
        s = SIZE.get(mat, 100); size = size or (s, s); V = [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]; F, U = [], []
        for j in range(nv):
            for i in range(nu): a = j * (nu + 1) + i; F.append([a, a + 1, a + nu + 2, a + nu + 1]); U.append([((i + di) / nu * size[0] / s, (j + dj) / nv * size[1] / s) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))])
        self.add(V, F, mat, tint, uv=U, smooth=smooth, **k)
    def card(self, corners, mat, rect=(0, 0, 1, 1), tint=(1, 1, 1)):
        """A picture. corners as the reader sees them: bottom left, bottom right, top right, top left. rect: u0, v0, u1, v1."""
        u0, v0, u1, v1 = rect; self.add(corners, [[0, 1, 2, 3]], mat, tint, uv=[[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]])
    def ball(self, c, r, mat, tint=(1, 1, 1), seg=20, rings=12, **k):
        r = (r, r, r) if np.ndim(r) == 0 else r; old = self.M; self.M = old @ Matrix.Translation(c) @ Matrix.Diagonal((*r, 1))
        self.lathe([[max(1e-4, math.sin(math.pi * i / rings)), -math.cos(math.pi * i / rings)] for i in range(rings + 1)], mat, tint, seg, cap=False, **k); self.M = old
    def build(self):
        """Into Blender: metres, the y axis turned over."""
        bm = self.bm.copy(); bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if self.mats[f.material_index] not in ('Glass', 'Frost', *PRINTS)])
        for v in bm.verts: v.co = Vector((v.co.x, -v.co.y, v.co.z)) / 100
        bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if self.mats[f.material_index] not in ('Frost', *PRINTS)]); me = bpy.data.meshes.new('SM_' + self.name); bm.to_mesh(me); bm.free()
        for m in self.mats: me.materials.append(material(m))
        return me

def place(name, at=(0, 0, 0), yaw=0, id=None, **k):
    """id: a thing the acted scene moves or counts."""
    PLACED.append({'model': name, 'at': [round(float(a), 2) for a in at], 'yaw': yaw, **({'id': id} if id else {}), **k})

GLOW = {}           # surfaces that shine: name -> (colour, strength)
def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new; L = nt.links.new
    def image(kind, raw):
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + 'T_%s_%s.png' % (name if name != 'Chrome' else 'Steel', kind), check_existing=True)
        if raw: t.image.colorspace_settings.name = 'Non-Color'
        return t
    tint = N('ShaderNodeVertexColor'); tint.layer_name = 'Tint'
    if name in GLOW:
        c, s = GLOW[name]; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = s; return m
    if name == 'Glass':
        for i in nt.nodes[:]: 
            if i.type != 'OUTPUT_MATERIAL': nt.nodes.remove(i)
        out = nt.nodes['Material Output']; g = N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = 0.03; t = N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (0.90, 0.93, 0.92, 1); w = N('ShaderNodeLayerWeight'); q = N('ShaderNodeMath'); q.operation = 'POWER'; q.inputs[1].default_value = 4; L(w.outputs[1], q.inputs[0]); f = N('ShaderNodeMath'); f.operation = 'MULTIPLY_ADD'; f.inputs[1].default_value = 0.7; f.inputs[2].default_value = 0.045; L(q.outputs[0], f.inputs[0]); x = N('ShaderNodeMixShader'); L(f.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(g.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0]); return m
    if name in ('Frost', *PRINTS):
        t = image('D', False); L(t.outputs[0], b.inputs['Base Color']); L(t.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 0.6 if name != 'Frost' else 0.8
        if name == 'Frost': b.inputs['Transmission Weight'].default_value = 0.0; b.inputs['Subsurface Weight'].default_value = 0
        return m
    d, n, o = image('D', False), image('N', True), image('ORM', True); mul = N('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; L(d.outputs[0], mul.inputs[6]); L(tint.outputs[0], mul.inputs[7]); L(mul.outputs[2], b.inputs['Base Color'])
    nm = N('ShaderNodeNormalMap'); L(n.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal']); s = N('ShaderNodeSeparateColor'); L(o.outputs[0], s.inputs[0]); L(s.outputs[2], b.inputs['Metallic'])
    if name == 'Chrome': r = N('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = 0.38; L(s.outputs[1], r.inputs[0]); L(r.outputs[0], b.inputs['Roughness']); nm.inputs['Strength'].default_value = 0.25
    else: L(s.outputs[1], b.inputs['Roughness'])
    if name == 'Snow': b.inputs['Subsurface Weight'].default_value = 0.15
    return m

def assemble():
    me = {}
    for p in PLACED:
        n = p['model']; me[n] = me.get(n) or MODELS[n].build(); o = bpy.data.objects.new(p.get('id', n), me[n]); bpy.context.collection.objects.link(o)
        o.location = (p['at'][0] / 100, -p['at'][1] / 100, p['at'][2] / 100); o.rotation_euler = (0, 0, -math.radians(p['yaw']))
    tri = lambda n: sum(len(f.vertices) - 2 for f in me[n].polygons)
    return {n: tri(n) for n in me}

def P(v): return Vector((v[0], -v[1], v[2])) / 100
def lamp(at, watts, color=(1, 0.72, 0.42), size=6, to=None, cone=None, kind=None):
    k = kind or ('SPOT' if to else 'POINT'); l = bpy.data.lights.new('lamp', k); l.energy = watts; l.color = color
    if k == 'AREA': l.shape = 'RECTANGLE'; l.size, l.size_y = [s / 100 for s in size]
    else: l.shadow_soft_size = size / 100
    if cone: l.spot_size = math.radians(cone); l.spot_blend = 0.6
    o = bpy.data.objects.new('lamp', l); bpy.context.collection.objects.link(o); o.location = P(at)
    if to: o.rotation_euler = (P(to) - P(at)).to_track_quat('-Z', 'Y').to_euler()
    return o
def shot(path, eye, look, fov=60, res=(1280, 720), samples=48, exposure=0.0, focus=None):
    sc = bpy.context.scene; c = bpy.data.cameras.new('c'); c.angle = math.radians(fov); c.clip_start = 0.02; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = P(eye); o.rotation_euler = (P(look) - P(eye)).to_track_quat('-Z', 'Y').to_euler()
    if focus: c.dof.use_dof = True; c.dof.focus_distance = focus / 100; c.dof.aperture_fstop = 2.0
    sc.camera = o; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 7; sc.cycles.transparent_max_bounces = 16; sc.cycles.sample_clamp_indirect = 6; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = exposure
    sc.render.use_persistent_data = True; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; sc.render.filepath = path; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
