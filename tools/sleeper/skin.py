"""What the Sleeper is covered in: wet dark hide, pale growth in patches, salt running down, snow and ice on everything that faces up."""
import bpy
D = bpy.data


def tree(name):
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; return m, t, t.nodes['Principled BSDF']


def node(t, kind, **kw):
    n = t.nodes.new('ShaderNode' + kind)
    for k, v in kw.items():
        if k[0] == 'i': i = n.inputs[int(k[1:])]; i.default_value = v if not isinstance(v, bpy.types.NodeSocket) else i.default_value; (t.links.new(v, i) if isinstance(v, bpy.types.NodeSocket) else None)
        else: setattr(n, k, v)
    return n


def ramp(t, x, a, b): n = node(t, 'MapRange', i0=x, i1=a, i2=b); n.interpolation_type = 'SMOOTHSTEP'; return n.outputs[0]
def math(t, op, a, b): return node(t, 'Math', operation=op, i0=a, i1=b).outputs[0]
def blend(t, k, a, b):
    n = t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; t.links.new(k, n.inputs[0])
    for s, v in ((6, a), (7, b)): t.links.new(v, n.inputs[s]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[s], 'default_value', (*v, 1))
    return n.outputs[2]
def value(t, k, a, b):
    n = t.nodes.new('ShaderNodeMix'); t.links.new(k, n.inputs[0])
    for s, v in ((2, a), (3, b)): t.links.new(v, n.inputs[s]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[s], 'default_value', v)
    return n.outputs[0]
def grain(t, P, scale, detail=6, stretch=None):
    if stretch: P = node(t, 'Mapping', i0=P, i3=stretch).outputs[0]
    n = t.nodes.new('ShaderNodeTexNoise'); t.links.new(P, n.inputs['Vector']); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = .6; return n.outputs[0]


def hide(name='hide', s=1.):
    """s: size of its marks, 1 for the parts that are seen from 2 km. Snow, growth and cracks come with the shape (field.weather)"""
    m, t, b = tree(name); g = t.nodes.new('ShaderNodeNewGeometry'); P = node(t, 'TexCoord').outputs['Object']; snow, grown, crack = (node(t, 'Attribute', attribute_name=k).outputs['Fac'] for k in ('snow', 'grown', 'crack'))
    big, mid, fine, dust = grain(t, P, .012 / max(s, .2)), grain(t, P, .09 / s, 9), grain(t, P, .55 / s, 10), grain(t, P, 2.6 / s, 6); drip = grain(t, P, .22 / s, 8, (1, 1, .07))
    c = blend(t, ramp(t, mid, .35, .65), (.010, .015, .018), (.052, .058, .055)); c = blend(t, math(t, 'MULTIPLY', ramp(t, big, .45, .62), .6), c, (.048, .043, .036)); c = blend(t, math(t, 'MULTIPLY', ramp(t, fine, .48, .66), .55), c, (.105, .112, .105))
    edge = ramp(t, g.outputs['Pointiness'], .51, .58); deep = ramp(t, g.outputs['Pointiness'], .49, .42); c = blend(t, math(t, 'MULTIPLY', edge, .5), c, (.15, .155, .14))
    pale = blend(t, ramp(t, fine, .40, .62), (.17, .155, .12), (.42, .40, .34)); c = blend(t, ramp(t, grown, .06, .45), c, pale); salt = math(t, 'MULTIPLY', ramp(t, drip, .57, .68), .55); c = blend(t, salt, c, (.34, .38, .41))
    c = blend(t, math(t, 'MAXIMUM', deep, math(t, 'MULTIPLY', crack, .85)), c, (.003, .005, .006)); white = blend(t, ramp(t, mid, .35, .7), (.60, .67, .76), (.80, .83, .87)); c = blend(t, ramp(t, math(t, 'ADD', snow, math(t, 'MULTIPLY', math(t, 'SUBTRACT', fine, .5), .7)), .35, .60), c, white); t.links.new(c, b.inputs['Base Color'])
    t.links.new(value(t, ramp(t, snow, .35, .6), value(t, ramp(t, grown, .06, .45), value(t, fine, .18, .62), .8), .72), b.inputs['Roughness'])
    h = math(t, 'ADD', math(t, 'MULTIPLY', fine, 1.3 * s), math(t, 'ADD', math(t, 'MULTIPLY', dust, .40 * s), math(t, 'MULTIPLY', drip, .5 * s))); n = t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value = .85; n.inputs['Distance'].default_value = 1.; t.links.new(value(t, snow, h, math(t, 'MULTIPLY', fine, .45 * s)), n.inputs['Height']); t.links.new(n.outputs[0], b.inputs['Normal']); return m


def icicle(): m, t, b = tree('MI_Sleeper_Ice'); b.inputs['Base Color'].default_value = (.46, .60, .68, 1); b.inputs['Roughness'].default_value = .12; return m


def eyeball():
    """milky, with fibres running to a long pupil that lies along the slit and widens at both ends"""
    m, t, b = tree('eyeball'); P = node(t, 'TexCoord').outputs['Object']; q = node(t, 'SeparateXYZ', i0=P); x, y = q.outputs[0], q.outputs[1]; ax = math(t, 'ABSOLUTE', x, 0); ay = math(t, 'ABSOLUTE', y, 0); L = node(t, 'VectorMath', operation='LENGTH', i0=node(t, 'CombineXYZ', i0=math(t, 'MULTIPLY', x, .80), i1=y, i2=0.).outputs[0]).outputs['Value']
    ang = math(t, 'ARCTAN2', y, x); ray = node(t, 'CombineXYZ', i0=math(t, 'MULTIPLY', node(t, 'Math', operation='SINE', i0=ang).outputs[0], 9.), i1=math(t, 'MULTIPLY', node(t, 'Math', operation='COSINE', i0=ang).outputs[0], 9.), i2=math(t, 'MULTIPLY', L, .10)).outputs[0]; fib, vein, blot = grain(t, ray, 2.2, 7), grain(t, P, .30, 8), grain(t, P, .07, 4)
    knob = math(t, 'SUBTRACT', 13., math(t, 'POWER', math(t, 'SUBTRACT', ax, 10.2), 2.)); half = math(t, 'MAXIMUM', math(t, 'ADD', 2.1, math(t, 'MULTIPLY', math(t, 'MULTIPLY', ax, ax), math(t, 'MULTIPLY', ramp(t, ax, 13., 9.), .021))), math(t, 'SQRT', math(t, 'MAXIMUM', knob, 0.), 0)); inside = math(t, 'MULTIPLY', ramp(t, math(t, 'ADD', math(t, 'SUBTRACT', ay, half), math(t, 'MULTIPLY', math(t, 'SUBTRACT', fib, .5), 1.6)), .35, -.35), ramp(t, ax, 15.0, 13.6))
    iris = ramp(t, math(t, 'ADD', L, math(t, 'MULTIPLY', math(t, 'SUBTRACT', fib, .5), 5.)), 22., 19.5); c = blend(t, ramp(t, fib, .36, .66), (.05, .10, .10), (.50, .62, .55)); c = blend(t, ramp(t, L, 5., 17.), (.74, .70, .42), c); w = blend(t, ramp(t, vein, .50, .60), (.40, .43, .40), (.17, .12, .11)); w = blend(t, ramp(t, L, 22., 31.), w, (.02, .03, .03))
    c = blend(t, iris, w, c); c = blend(t, math(t, 'MULTIPLY', ramp(t, L, 23.5, 21.), ramp(t, L, 18.5, 20.5)), c, (.012, .02, .022)); c = blend(t, math(t, 'MULTIPLY', ramp(t, blot, .5, .7), .35), c, (.60, .66, .66)); c = blend(t, inside, c, (.0015, .002, .003)); t.links.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .2
    t.links.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .30; n = t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value = .15; n.inputs['Distance'].default_value = .4; t.links.new(fib, n.inputs['Height']); t.links.new(n.outputs[0], b.inputs['Normal']); return m


def clearice():
    """dark ice to look through, with cracks and blown snow; only for the pictures"""
    m, t, b = tree('clearice'); P = t.nodes.new('ShaderNodeNewGeometry').outputs['Position']; mid, big = grain(t, P, .16, 7), grain(t, P, .035, 5); snow = ramp(t, math(t, 'ADD', math(t, 'MULTIPLY', big, .65), math(t, 'MULTIPLY', mid, .35)), .53, .60); line = 0
    bend = t.nodes.new('ShaderNodeVectorMath'); bend.operation = 'ADD'; q = t.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = .12; t.links.new(P, q.inputs['Vector']); k = t.nodes.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; k.inputs['Scale'].default_value = 9.; t.links.new(q.outputs[1], k.inputs[0]); t.links.new(P, bend.inputs[0]); t.links.new(k.outputs[0], bend.inputs[1])
    L = []
    for s, w, a in ((.055, .012, .9), (.21, .012, .45)): v = t.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = s; t.links.new(bend.outputs[0], v.inputs['Vector']); L.append(math(t, 'MULTIPLY', ramp(t, v.outputs[0], w, 0.), a))
    white = math(t, 'MAXIMUM', snow, math(t, 'MAXIMUM', *L)); b.inputs['Base Color'].default_value = (.66, .72, .78, 1); b.inputs['Roughness'].default_value = .8; see = t.nodes.new('ShaderNodeBsdfTransparent'); see.inputs[0].default_value = (.36, .56, .60, 1); shine = t.nodes.new('ShaderNodeBsdfGlossy'); shine.inputs['Roughness'].default_value = .16; f = t.nodes.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.28
    one = t.nodes.new('ShaderNodeMixShader'); t.links.new(f.outputs[0], one.inputs[0]); t.links.new(see.outputs[0], one.inputs[1]); t.links.new(shine.outputs[0], one.inputs[2]); two = t.nodes.new('ShaderNodeMixShader'); t.links.new(white, two.inputs[0]); t.links.new(one.outputs[0], two.inputs[1]); t.links.new(b.outputs[0], two.inputs[2]); t.links.new(two.outputs[0], t.nodes['Material Output'].inputs[0]); return m


def glow(c, e): m, t, b = tree('glow'); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e; b.inputs['Base Color'].default_value = (0, 0, 0, 1); return m
def cloth(c): m, t, b = tree('cloth'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .9; return m
def clay(): return cloth((.35, .35, .35))


def ice(water=0.):
    m, t, b = tree('ice'); P = t.nodes.new('ShaderNodeNewGeometry').outputs['Position']; big, mid, fine = grain(t, P, .02, 5), grain(t, P, .35, 6), grain(t, P, 6., 6); swept = ramp(t, math(t, 'ADD', math(t, 'MULTIPLY', big, .7), math(t, 'MULTIPLY', mid, .3)), .44, .53)
    crack = t.nodes.new('ShaderNodeTexVoronoi'); crack.feature = 'DISTANCE_TO_EDGE'; crack.inputs['Scale'].default_value = .045; w = t.nodes.new('ShaderNodeVectorMath'); w.operation = 'ADD'; t.links.new(P, w.inputs[0]); q = t.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = .08; t.links.new(P, q.inputs['Vector']); k = t.nodes.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; k.inputs['Scale'].default_value = 14.; t.links.new(q.outputs[1], k.inputs[0]); t.links.new(k.outputs[0], w.inputs[1]); t.links.new(w.outputs[0], crack.inputs['Vector']); line = ramp(t, crack.outputs[0], .018, .004)
    c = blend(t, swept, (.055, .095, .115), (.62, .67, .74)); c = blend(t, line, c, (.020, .035, .045)); r = value(t, swept, .16, .8); n = t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value = .6; n.inputs['Distance'].default_value = .12; t.links.new(math(t, 'ADD', mid, math(t, 'MULTIPLY', fine, .25)), n.inputs['Height']); t.links.new(n.outputs[0], b.inputs['Normal'])
    if water:
        z = node(t, 'SeparateXYZ', i0=P).outputs[2]; sea = ramp(t, z, -.35, -.6); c = blend(t, sea, c, (.006, .012, .016)); r = value(t, sea, r, .10)
    t.links.new(c, b.inputs['Base Color']); t.links.new(r, b.inputs['Roughness']); return m


def dress(clay=False):
    lid, near, skin_, ball, ice_ = hide('hide_eye', .10), hide('hide_near', .5), hide('hide'), eyeball(), icicle(); c = globals()['clay']() if clay else None; own = {'Body': skin_, 'Eye': ball, 'LidTop': lid, 'LidLow': lid, 'Socket': lid}
    for o in D.objects:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(c or (ice_ if o.name.endswith('_ice') else own.get(o.name, near)))
