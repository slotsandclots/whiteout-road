"""Small things seen from close by: how they are built, coloured, looked at, baked and exported. One unit is one real centimetre, Z up.

A prop is a function with @prop(...) above it. Everything it adds becomes one mesh with one texture set (D, N, ORM: R is shade in corners, G roughness, B metal).
Parts whose material is in LIT stay plain slots, because they are see-through or glow. The shape helpers come from tools/vehicles/kit.py.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vehicles'))
os.environ.setdefault('VEHICLE_WORK', os.environ.get('PROP_WORK', '~/prop-work'))
import kit
from kit import *
_cut = kit.delaunay_2d_cdt


def _cut_big(P, ed, fc, kind, eps, *a):
    """kit.py works in metres; the same shapes in centimetres are too big for its tolerance"""
    v, *rest = _cut([Vector((p[0] * .01, p[1] * .01)) for p in P], ed, fc, kind, eps, *a); n = len(P); same = len(v) == n and all(o == [i] for i, o in enumerate(rest[2]))
    return ([Vector((p[0], p[1])) for p in P] if same else [q * 100 for q in v], *rest)


kit.delaunay_2d_cdt = delaunay_2d_cdt = _cut_big; kit.ROUND_IN = True

PROPS = {}          # name -> (function, texture size, camera, ground)
STUFF = {}          # material name -> how it looks
LIT = {'glass': (.80, .88, .88), 'water': (.30, .42, .42), 'seawater': (.10, .19, .17), 'flame': (1, .45, .10), 'glow': (1, .22, .03), 'led': (.9, .03, .02), 'ledgreen': (.05, .9, .15), 'bulb': (1, .80, .50), 'amberglass': (.55, .20, .03), 'blueglass': (.25, .45, .62)}
CLEAR = {'glass': .14, 'water': .32, 'seawater': .62, 'amberglass': .55, 'blueglass': .40}          # how much of it hides what is behind
SHINE = {'flame': 25, 'glow': 7, 'led': 12, 'ledgreen': 12, 'bulb': 3}
IMAGES = {}


def prop(name, size=1024, cam=(35, 24), ground='wood', fit=1.0, tag=None):
    """cam: how far round (degrees from -X, so 0 looks at the front) and how high the camera stands"""
    def f(fn): PROPS[name] = (fn, size, cam, ground, fit, tag); return fn
    return f


def stuff(name, col, rough=.5, metal=0, **k):
    """var: blotches. edge: (colour, how much, rough, metal) where it is worn. dirt: how much gathers in corners. spots: (colour, how much).
    grain: (kind, scale, depth) with kind one of wood_x wood_y wood_z weave leather cast brush_x brush_z paper knit fur. scratch, smudge, dust: 0 to 1. image: picture on the UV layer L"""
    STUFF[name] = dict(dict(col=col, rough=rough, metal=metal, var=.18, edge=None, dirt=.5, spots=None, grain=None, scratch=0, smudge=.3, dust=0, image=None, radius=.06, reach=1.2), **k); return name


def nodes(m, out='look'):
    m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new; name = m.name.split('.')[0]
    end = N('ShaderNodeOutputMaterial'); B = N('ShaderNodeBsdfPrincipled'); L(B.outputs[0], end.inputs[0])
    if name in LIT:
        c = LIT[name]; B.inputs['Base Color'].default_value = (*c, 1); B.inputs['Roughness'].default_value = .04
        if name in SHINE: B.inputs['Emission Color'].default_value = (*c, 1); B.inputs['Emission Strength'].default_value = SHINE[name]
        else: B.inputs['Alpha'].default_value = CLEAR[name]          # the way the game draws it: no light is bent
        return
    s = STUFF[name]; hot = lambda x: hasattr(x, 'links')
    def math_(op, a, b=0, c=0, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, x in enumerate((a, b, c)):
            if hot(x): L(x, n.inputs[i])
            else: n.inputs[i].default_value = x
        return n.outputs[0]
    mul = lambda a, b: math_('MULTIPLY', a, b); plus = lambda a, b: math_('ADD', a, b); inv = lambda a: math_('SUBTRACT', 1, a, clamp=True)
    def ramp(x, a, b): n = N('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; L(x, n.inputs[0]); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return n.outputs[0]
    def mix(f, a, b):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'
        for i, x in ((0, f), (6, a), (7, b)):
            if hot(x): L(x, n.inputs[i])
            elif i: n.inputs[i].default_value = (*x, 1)
            else: n.inputs[0].default_value = x
        return n.outputs[2]
    geo = N('ShaderNodeNewGeometry'); pos = geo.outputs['Position']; nor = geo.outputs['Normal']; sp = N('ShaderNodeSeparateXYZ'); L(pos, sp.inputs[0]); sn = N('ShaderNodeSeparateXYZ'); L(nor, sn.inputs[0])
    def noise(sc, d=4, st=(1, 1, 1), off=0, rough=.6):
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; mp.inputs['Location'].default_value = (off, off * .7, off * .3); L(pos, mp.inputs[0])
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = rough; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    big, mid, fine = noise(.16, 4), noise(.9, 6, off=3), noise(6, 5, off=9)
    c = s['col']; rough = s['rough']; metal = s['metal']; h = 0; inked = 0
    if s['image']:
        uv = N('ShaderNodeUVMap'); uv.uv_map = 'L'; t = N('ShaderNodeTexImage'); t.image = IMAGES[s['image']]; t.extension = 'CLIP' if s.get('clip', True) else 'REPEAT'; L(uv.outputs[0], t.inputs[0]); c = mix(t.outputs[1], c, t.outputs[0]); inked = t.outputs[1]
    dark = N('ShaderNodeHueSaturation'); dark.inputs['Value'].default_value = 1 - s['var'] * 1.4; dark.inputs['Saturation'].default_value = 1.05
    if hot(c): L(c, dark.inputs['Color'])
    else: dark.inputs['Color'].default_value = (*c, 1)
    if s['grain']:
        kind, k, depth = s['grain']
        if kind[:4] in ('wood', 'brus'):
            ax = 'xyz'.index(kind[-1]); st = [1, 1, 1]; st[ax] = .045; w = noise(k, 6, st, 5, .65)
            if kind[:4] == 'wood':
                st[ax] = .10; ring_ = math_('SINE', mul(noise(k * .22, 3, st, 8), 70)); w2 = ramp(plus(mul(w, .8), mul(ring_, .14)), .30, .62); c = mix(mul(inv(w2), .62), c, dark.outputs[0]); c = mix(mul(ramp(noise(k * 2.2, 3, [a * (.35 if a < .5 else 1) for a in st], 2), .60, .68), .55), c, [q * .35 for q in s['col']]); h = mul(w2, depth)
            else: rough = plus(rough, mul(math_('SUBTRACT', w, .5), .5)); h = mul(w, depth)
        elif kind in ('weave', 'knit'):
            q = 2 * math.pi * k; a = plus(sp.outputs[0], mul(sp.outputs[2], .97)); b = plus(sp.outputs[1], mul(sp.outputs[2], .23)); w = mul(plus(math_('SINE', mul(a, q)), math_('SINE', mul(b, q * (1 if kind == 'weave' else .5)))), .25); w = plus(w, mul(fine, .6)); h = mul(w, depth); c = mix(mul(ramp(w, .5, .0), .55), c, dark.outputs[0])
        elif kind == 'leather':
            v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = k; L(pos, v.inputs['Vector']); w = ramp(v.outputs[0], 0, .22); h = plus(mul(w, depth), mul(mid, depth * 1.5)); c = mix(mul(inv(w), .4), c, dark.outputs[0])
        elif kind == 'fur':
            w = noise(k, 5, (1, 1, .25), 6, .7); h = mul(w, depth); c = mix(ramp(w, .62, .38), c, dark.outputs[0])
        else: w = noise(k, 5, off=6); h = mul(w, depth)
    c = mix(mul(ramp(plus(mul(big, .55), mul(mid, .45)), .40, .66), .85), c, dark.outputs[0])
    rough = plus(rough, mul(math_('SUBTRACT', plus(mul(mid, .6), mul(fine, .4)), .5), s['smudge']))
    if s['spots']:
        sc, a = s['spots'][:2]; q = mul(ramp(plus(mul(mid, .6), mul(fine, .4)), .66 - a * .25, .72 - a * .22), min(1, .4 + a)); c = mix(q, c, sc); rough = mix_num(math_, rough, .85, q); metal = mul(metal, inv(q)) if metal else 0; h = plus(h, mul(q, .25))
    if s['edge'] or s['scratch']:
        ec, ea, er, em = s['edge'] or (tuple(min(1, q * 1.6 + .05) for q in s['col']), 0, s['rough'], s['metal'])
        bv = N('ShaderNodeBevel'); bv.samples = 4; bv.inputs['Radius'].default_value = s['radius']; dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L(bv.outputs[0], dt.inputs[0]); L(nor, dt.inputs[1])
        e = mul(ramp(math_('SUBTRACT', 1, dt.outputs['Value']), .015, .12), ramp(plus(mul(fine, .5), mul(mid, .6)), .68 - ea * .3, .80 - ea * .3)); e = mul(e, min(1, ea * 1.5))
        if s['scratch']:
            for st, o, w in (((.05, 1.3, .3), 11, .0045), ((1, .05, .35), 17, .004), ((.3, .10, 1.5), 23, .004), ((.9, .30, .05), 29, .003)):
                hair = math_('SUBTRACT', 1, math_('DIVIDE', math_('ABSOLUTE', math_('SUBTRACT', noise(.8, 2, st, o), .5)), w), clamp=True); e = math_('MAXIMUM', e, mul(hair, mul(ramp(noise(.5, 3, off=o + 2), .50, .64), s['scratch'])))
        c = mix(e, c, ec); rough = mix_num(math_, rough, er, e); metal = mix_num(math_, metal, em, e); h = plus(h, mul(e, -.15))
    if s['dirt'] or out == 'rm': ao = N('ShaderNodeAmbientOcclusion'); ao.samples = 6; ao.only_local = False; ao.inputs['Distance'].default_value = s['reach']; shade = ao.outputs['AO']
    if s['dirt']: q = mul(ramp(plus(inv(shade), mul(math_('SUBTRACT', mid, .5), .5)), .22, .85), s['dirt']); c = mix(q, c, (.022, .017, .012)); rough = mix_num(math_, rough, .9, q); metal = mul(metal, inv(q)) if hot(metal) or metal else 0
    if s['dust']: q = mul(mul(ramp(sn.outputs[2], .2, .9), ramp(plus(mul(mid, .6), mul(fine, .4)), .38, .62)), s['dust']); c = mix(q, c, (.32, .30, .27)); rough = mix_num(math_, rough, .95, q)
    bp = N('ShaderNodeBump'); bp.inputs['Distance'].default_value = .05; bp.inputs['Strength'].default_value = .9; L(plus(plus(h, 0), mul(fine, .06)), bp.inputs['Height'])
    if out == 'look':
        for v, i in ((c, 'Base Color'), (rough, 'Roughness'), (metal, 'Metallic')):
            if hot(v): L(v, B.inputs[i])
            else: B.inputs[i].default_value = (*v, 1) if i == 'Base Color' else v
        L(bp.outputs[0], B.inputs['Normal'])
        if s.get('wax'): B.inputs['Subsurface Weight'].default_value = s['wax']; B.inputs['Subsurface Radius'].default_value = (1, .6, .3); B.inputs['Subsurface Scale'].default_value = .8
        return
    if out == 'normal': L(bp.outputs[0], B.inputs['Normal']); return
    em = N('ShaderNodeEmission'); L(em.outputs[0], end.inputs[0])
    if out == 'color':
        if hot(c): L(c, em.inputs[0])
        else: em.inputs[0].default_value = (*c, 1)
    else:
        cb = N('ShaderNodeCombineXYZ'); L(cb.outputs[0], em.inputs[0]); L(ramp(shade, 0, .9), cb.inputs[0])
        for v, i in ((rough, 1), (metal, 2)):
            if hot(v): L(math_('ADD', v, 0, clamp=True), cb.inputs[i])
            else: cb.inputs[i].default_value = v


def mix_num(math_, a, b, f): return math_('ADD', math_('MULTIPLY', a, math_('SUBTRACT', 1, f)), math_('MULTIPLY', b, f))


# ------------------------------------------------------------------ pictures printed on things
FONT = {'sans': '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 'plain': '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', 'serif': '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 'mono': '/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf'}
HANDS = os.path.expanduser('~/fonts/')           # open handwriting and poster fonts (README); only used to draw pictures


def font(k, size):
    from PIL import ImageFont
    p = FONT.get(k) or HANDS + k + '.ttf'
    return ImageFont.truetype(p if os.path.exists(p) else FONT['plain'], size)


def paint(name, w, h, bg=None):
    """an empty picture to draw on: returns (picture, pen). Call done(name, picture) after"""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0) if bg is None else (*bg, 255)); return im, ImageDraw.Draw(im)


def done(name, im):
    os.makedirs(WORK + 'img', exist_ok=True); p = WORK + 'img/' + name + '.png'; im.save(p); IMAGES[name] = bpy.data.images.load(p, check_existing=False); IMAGES[name].pack(); return name


def middle(pen, xy, s, f, fill): pen.text(xy, s, font=f, fill=fill, anchor='mm')


def skin(verts, faces, uvs, m):
    """like add, with a place on a picture for every point"""
    me = bpy.data.meshes.new('p'); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(f) for f in faces]); o = bpy.data.objects.new('p', me); bpy.context.collection.objects.link(o); me.materials.append(mat(m)); u = me.uv_layers.new(name='L').data
    for l in me.loops: u[l.index].uv = uvs[l.vertex_index]
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o['group'] = GROUP[0]; return o


def sheet(place, m, nu=1, nv=1, u=(0, 1), v=(0, 1)):
    """a picture laid over place(s, t), s and t from 0 to 1: s to the right as you read it, t up"""
    V = [place(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; Q = [(u[0] + (u[1] - u[0]) * i / nu, v[0] + (v[1] - v[0]) * j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    return skin(V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], Q, m)


def wrap(r, z0, z1, m, at=(0, 0), n=64, a0=0, a1=360, u=(0, 1)):
    """a label round a tin; its middle looks to -X. r may be a function of height 0 to 1"""
    R = r if callable(r) else (lambda t: r)
    def f(s, t): a = math.radians(180 - (a0 + (a1 - a0) * s) + (a0 + a1) / 2) if True else 0; a = math.radians(180) + math.radians((s - .5) * (a1 - a0)); q = R(t); return (at[0] + q * math.cos(a), at[1] + q * math.sin(a), z0 + (z1 - z0) * t)
    return sheet(f, m, n, 6 if callable(r) else 1, u)


def lay(o, loc=(0, 0, 0), rot=(0, 0, 0)):
    for x in (o if isinstance(o, (list, tuple, set)) else [o]): move(x, loc, rot)


class made:
    """what was made inside, to move it as one"""
    def __enter__(self): self.old = set(bpy.data.objects); self.all = []; return self.all
    def __exit__(self, *a): self.all += [o for o in bpy.data.objects if o not in self.old]


def turn(o, about, rot):
    """turns things round a point"""
    M = Matrix.Translation(about) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Translation(-Vector(about))
    for x in (o if isinstance(o, (list, tuple, set)) else [o]): x.data.transform(M)


def extrude(pts, t, m, r=.1, corner=.2, axis='y', at=0, holes=()):
    """a flat outline (x, z) with thickness t across `axis`, rounded all round"""
    from shapely import affinity
    p = poly(pts, corner, holes) if not hasattr(pts, 'exterior') else pts; e = min(r, t * .49); st = max(1, max(p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1]) / 14)
    f = {'y': lambda s: (lambda u, v: (s * u, at - s * t / 2, v)), 'x': lambda s: (lambda u, v: (at - s * t / 2, -s * u, v)), 'z': lambda s: (lambda u, v: (u, s * v, at + s * t / 2))}[axis]
    flip = {'y': (1, 1), 'x': (1, 1), 'z': (1, 1)}
    a = panel(p, f(1), t / 2, m, e, st, back=False); q = affinity.scale(p, *((1, -1) if axis == 'z' else (-1, 1)), origin=(0, 0)); b = panel(q, f(-1), t / 2, m, e, st, back=False); return a, b


def tidy(o, angle=42):
    """hard corners stay hard, the rest is smooth"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
    for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle))
    bm.to_mesh(o.data); bm.free()


def build(name):
    reset(); IMAGES.clear(); GROUP[0] = name; PROPS[name][0](); return join_all(name)


def act(*L):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]


def join_all(name):
    dg = bpy.context.evaluated_depsgraph_get(); L = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in L:
        if o.modifiers: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
        o.data.transform(o.matrix_world); o.matrix_world = Matrix(); tidy(o)
    act(*L)
    if len(L) > 1: bpy.ops.object.join()
    L[0].name = name; L[0].data.name = name; return L[0]


def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
