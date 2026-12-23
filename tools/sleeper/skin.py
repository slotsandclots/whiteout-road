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


def hide(name='hide', s=1., snow=.5):
    """s: size of its marks, 1 for the parts that are seen from 2 km; snow: how steep a slope still holds snow"""
    m, t, b = tree(name); g = t.nodes.new('ShaderNodeNewGeometry'); P = node(t, 'TexCoord').outputs['Object']; up = node(t, 'SeparateXYZ', i0=g.outputs['Normal']).outputs[2]
    big, mid, fine = grain(t, P, .012 / s), grain(t, P, .07 / s), grain(t, P, .5 / s, 8); drip = grain(t, P, .10 / s, 5, (1, 1, .09)); v = t.nodes.new('ShaderNodeTexVoronoi'); t.links.new(P, v.inputs['Vector']); v.inputs['Scale'].default_value = .16 / s
    c = blend(t, big, (.012, .019, .023), (.050, .058, .056)); edge = ramp(t, g.outputs['Pointiness'], .50, .56); deep = ramp(t, g.outputs['Pointiness'], .49, .43)
    c = blend(t, math(t, 'MULTIPLY', edge, .55), c, (.125, .130, .115)); grown = math(t, 'MULTIPLY', ramp(t, big, .52, .62), ramp(t, v.outputs[0], .55, .25)); c = blend(t, math(t, 'MULTIPLY', grown, .75), c, (.27, .26, .22))
    salt = math(t, 'MULTIPLY', ramp(t, drip, .56, .70), .5); c = blend(t, salt, c, (.30, .33, .35)); c = blend(t, deep, c, (.004, .006, .008))
    lies = ramp(t, math(t, 'ADD', up, math(t, 'MULTIPLY', math(t, 'SUBTRACT', mid, .5), 1.1)), snow, snow + .16); c = blend(t, lies, c, (.74, .78, .84)); t.links.new(c, b.inputs['Base Color'])
    t.links.new(value(t, lies, value(t, grown, value(t, fine, .22, .55), .8), .75), b.inputs['Roughness'])
    h = math(t, 'ADD', math(t, 'MULTIPLY', mid, 3.5 * s), math(t, 'ADD', math(t, 'MULTIPLY', fine, .9 * s), math(t, 'MULTIPLY', drip, 1.6 * s))); h = math(t, 'SUBTRACT', h, math(t, 'MULTIPLY', math(t, 'MULTIPLY', v.outputs[0], grown), 2.2 * s)); n = node(t, 'Bump', i0=.9, i1=1., i3=h) if False else t.nodes.new('ShaderNodeBump')
    n.inputs['Strength'].default_value = .8; n.inputs['Distance'].default_value = 1.; t.links.new(value(t, lies, h, math(t, 'MULTIPLY', mid, 2. * s)), n.inputs['Height']); t.links.new(n.outputs[0], b.inputs['Normal']); return m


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
    big, near = hide('hide'), hide('hide_arm', .55, .42); hood = hide('hide_head', 1., .72); c = globals()['clay']() if clay else None
    for o in D.objects:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(c or {'Arm': near, 'Head': hood}.get(o.name, big))
