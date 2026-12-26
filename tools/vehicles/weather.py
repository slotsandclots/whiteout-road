"""Materials with wear worked out from the shape: chipped edges, rust, road salt low down, streaks. Used to look at a vehicle and to bake it."""
import bpy

# colour, roughness, metal, painted?, chips on edges, rust, salt and dirt, bump size
TABLE = {
    'paint':      ((.47, .125, .012), .42, 0, 1, .80, .85, 1.25, .14),
    'bladepaint': ((.62, .30, .015), .48, 0, 0, 1.0, .85, .8, .25),
    'hitch':      ((.045, .045, .05), .55, .2, 0, .8, .8, .9, .3),
    'steel':      ((.022, .022, .025), .62, .2, 0, .5, .7, 1.0, .3),
    'bare':       ((.34, .33, .32), .42, .9, 0, .3, .75, .5, .5),
    'alu':        ((.50, .51, .53), .36, .95, 0, 0, 0, 1.0, .15),
    'chrome':     ((.62, .63, .65), .13, 1, 0, 0, .18, .38, .04),
    'mirror':     ((.75, .78, .80), .05, 1, 0, 0, 0, .15, 0),
    'rim':        ((.52, .52, .50), .45, .1, 0, .5, .6, 1.0, .2),
    'rubber':     ((.018, .018, .019), .82, 0, 0, 0, 0, .75, .35),
    'plastic':    ((.022, .023, .025), .60, 0, 0, 0, 0, .22, .30),
    'black':      ((.006, .006, .007), .85, 0, 0, 0, 0, .3, 0),
    'vinyl':      ((.050, .036, .026), .52, 0, 0, 0, 0, .15, .45),
    'liner':      ((.16, .15, .135), .85, 0, 0, 0, 0, .15, .5),
    'blanket':    ((.13, .035, .030), .95, 0, 0, 0, 0, 0, 1.0),
    'pillow':     ((.42, .40, .36), .95, 0, 0, 0, 0, .1, .6),
    'paper':      ((.62, .60, .54), .9, 0, 0, 0, 0, .1, 0),
    'tyreletter': ((.055, .054, .052), .7, 0, 0, 0, 0, .3, .1),
    'packsnow':   ((.60, .62, .65), .85, 0, 0, 0, 0, .28, 1.6),
    'gaugeplate': ((.045, .042, .038), .45, 0, 0, 0, 0, .1, .1),
    'gauge':      ((.012, .012, .012), .25, 0, 0, 0, 0, 0, 0),
    'needle':     ((.80, .22, .05), .5, 0, 0, 0, 0, 0, 0),
    'screen':     ((.02, .05, .035), .2, 0, 0, 0, 0, 0, 0),
    'white':      ((.62, .62, .60), .4, 0, 0, 0, .1, .8, 0),
    'tapered':    ((.45, .012, .010), .4, 0, 0, 0, .1, .8, 0),
    'signplate':  ((.62, .60, .52), .5, 0, 0, .3, .4, .6, 0),
    'markwhite':  ((.68, .67, .62), .5, 0, 0, 0, .5, .6, 0),
    'markdark':   ((.012, .012, .012), .5, 0, 0, 0, .2, .5, 0),
    'amberpaint': ((.70, .22, .01), .4, 0, 0, 0, 0, .4, 0),
    'flag':       ((.55, .05, .008), .9, 0, 0, 0, 0, .3, .6),
    'markorange': ((.60, .115, .008), .4, 0, 0, 0, .15, .9, 0),
    'markred':    ((.42, .010, .010), .4, 0, 0, 0, .15, .8, 0),
    'cabinet':    ((.55, .56, .54), .5, 0, 0, .15, .1, .1, .1),
    'frost':      ((.60, .63, .64), .6, 0, 0, 0, 0, .2, .1),
    'oxygen':     ((.05, .20, .09), .4, 0, 0, .3, .1, .1, .1),
    'wood':       ((.085, .035, .014), .25, 0, 0, 0, 0, 0, .15),
    'curtain':    ((.20, .19, .17), .95, 0, 0, 0, 0, 0, .8),
    'coffin':     ((.060, .022, .010), .22, 0, 0, 0, 0, 0, .1),
    'lily':       ((.70, .70, .62), .7, 0, 0, 0, 0, 0, .2),
    'leaf':       ((.030, .055, .022), .6, 0, 0, 0, 0, 0, .3),
    'velvet':     ((.048, .010, .014), .95, 0, 0, 0, 0, 0, .4),
    'carpet':     ((.030, .028, .028), .98, 0, 0, 0, 0, .25, 1.0),
    'vinylroof':  ((.012, .012, .013), .55, 0, 0, 0, 0, .35, .5),
    'canvas':     ((.105, .100, .060), .92, 0, 0, 0, 0, .25, 2.2),
    'rope':       ((.26, .22, .15), .95, 0, 0, 0, 0, .2, 1.5),
    'woodraw':    ((.21, .13, .065), .85, 0, 0, 0, 0, .3, 1.2),
    'salt':       ((.19, .135, .085), .95, 0, 0, 0, 0, 0, 2.5),
}
LIT = {'reverse': (.75, .75, .72), 'lens': (1, .86, .62), 'lamplit': (1, .80, .50), 'amber': (1, .36, .02), 'lampred': (.8, .012, .008), 'lamp': (.9, .035, .015)}


SEAMS = ((2.25, .55), (2.085, .30), (3.03, .25), (1.30, .12))              # height of a seam that leaks rust, and how far it runs
SPRAY = ((4.9, 1.9, 1.75), (-.75, 2.4, 1.75), (6.3, .9, 1.1))               # where a wheel's spray starts, how far back it goes, how high


WEAR = DIRT = 1        # how much chipping and dirt the paint has
LOW = 2.6              # below this height salt gathers
CHIP = None            # what shows where paint is worn off; rust if None
SCRATCH = 0            # hairline scratches, 0 to 1


def use(V):
    """a vehicle may say where its own seams and wheels are"""
    global SEAMS, SPRAY, WEAR, DIRT, LOW, CHIP, SCRATCH
    CHIP, SCRATCH = getattr(V, 'CHIP', None), getattr(V, 'SCRATCH', 0)
    DIRT, LOW = getattr(V, 'DIRT', 1), getattr(V, 'LOW', 2.6)
    WEAR = getattr(V, 'WEAR', 1)
    SEAMS, SPRAY = getattr(V, 'SEAMS', SEAMS), getattr(V, 'SPRAY', SPRAY)


def nodes(m, out='look', paint=None, lit=0):
    """out: look | color | mask | rm (roughness, metal) | normal"""
    m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new; name = m.name.split('.')[0]
    end = N('ShaderNodeOutputMaterial'); B = N('ShaderNodeBsdfPrincipled'); L(B.outputs[0], end.inputs[0])
    def val(v): n = N('ShaderNodeValue'); n.outputs[0].default_value = v; return n.outputs[0]
    def math(op, a, b=0, c=0, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, x in enumerate((a, b, c)):
            if hasattr(x, 'links'): L(x, n.inputs[i])
            else: n.inputs[i].default_value = x
        return n.outputs[0]
    def ramp(x, a, b): return math('SMOOTH_MIN', math('SMOOTH_MAX', math('DIVIDE', math('SUBTRACT', x, a), b - a), 0, .05), 1, .05, True)
    pos = N('ShaderNodeNewGeometry').outputs['Position']
    def noise(s, d=5, st=(1, 1, 1), off=0):
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; mp.inputs['Location'].default_value = (off, off * .7, off * .3); L(pos, mp.inputs[0])
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = .62; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def mix(f, a, b):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'
        if hasattr(f, 'links'): L(f, n.inputs[0])
        else: n.inputs[0].default_value = f
        for i, x in ((6, a), (7, b)):
            if hasattr(x, 'links'): L(x, n.inputs[i])
            else: n.inputs[i].default_value = (*x, 1)
        return n.outputs[2]
    if name == 'headglass':
        B.inputs['Base Color'].default_value = (.92, .95, .95, 1); B.inputs['Roughness'].default_value = .04; B.inputs['Transmission Weight'].default_value = 1; B.inputs['IOR'].default_value = 1.25; return
    if name in ('glass',):
        B.inputs['Base Color'].default_value = (.75, .85, .83, 1); B.inputs['Roughness'].default_value = .04; B.inputs['Transmission Weight'].default_value = 1; B.inputs['IOR'].default_value = 1.12
        d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.35, .37, .38, 1); s = N('ShaderNodeMixShader')
        L(math('MULTIPLY', ramp(noise(3.5, 6), .50, .80), .30), s.inputs[0]); L(B.outputs[0], s.inputs[1]); L(d.outputs[0], s.inputs[2]); L(s.outputs[0], end.inputs[0]); return
    if name in LIT:
        c = LIT[name]; B.inputs['Base Color'].default_value = (*[a * .8 for a in c], 1); B.inputs['Roughness'].default_value = .12
        B.inputs['Emission Color'].default_value = (*c, 1); B.inputs['Emission Strength'].default_value = {'reverse': 0, 'lampred': .14}.get(name, 1) * lit
        if out not in ('look',): bake_out(T, end, out, c, .12, 0, None)
        return
    if name == 'ice':
        B.inputs['Base Color'].default_value = (.80, .88, .93, 1); B.inputs['Roughness'].default_value = .12; B.inputs['Transmission Weight'].default_value = .93; B.inputs['IOR'].default_value = 1.31; return
    if name == 'snow':
        B.inputs['Base Color'].default_value = (.80, .84, .90, 1); B.inputs['Roughness'].default_value = .75; B.inputs['Subsurface Weight'].default_value = .25; B.inputs['Subsurface Radius'].default_value = (.03, .045, .06); B.inputs['Subsurface Scale'].default_value = 1
        b = N('ShaderNodeBump'); b.inputs['Distance'].default_value = .012; b.inputs['Strength'].default_value = .7; L(noise(26, 6), b.inputs['Height']); L(b.outputs[0], B.inputs['Normal']); return
    col, ro, me, painted, chip, rust, dirt, bump = TABLE[name]; metalish = me > .5 or name == 'rim'
    if painted: chip, rust, dirt = chip * WEAR, rust * WEAR, dirt * DIRT
    if painted and paint: col = paint
    sep = N('ShaderNodeSeparateXYZ'); L(pos, sep.inputs[0]); z = sep.outputs[2]
    nor = N('ShaderNodeNewGeometry').outputs['Normal']; sn = N('ShaderNodeSeparateXYZ'); L(nor, sn.inputs[0])
    big, mid, fine = noise(1.3, 5), noise(7, 7, off=3), noise(42, 6, off=9)
    streak = noise(5, 5, (1.6, 1.6, .10), 5)
    # edges, from how much the shading normal turns near them
    bv = N('ShaderNodeBevel'); bv.samples = 6; bv.inputs['Radius'].default_value = .022
    dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L(bv.outputs[0], dt.inputs[0]); L(nor, dt.inputs[1])
    edge = ramp(math('SUBTRACT', 1, dt.outputs['Value']), .012, .10)
    base = mix(math('MULTIPLY', ramp(mid, .35, .75), .12 if painted else .30), col, [c * .62 for c in col])
    base = mix(math('MULTIPLY', ramp(big, .42, .70), .22), base, [min(1, c * 1.15 + .02) for c in col]) if name not in ('plastic', 'black', 'gauge') else base
    # rust: on worn edges, in spots, running down
    low = ramp(math('SUBTRACT', LOW, z), 0, LOW * .85)
    spots = ramp(math('ADD', math('MULTIPLY', mid, .6), math('MULTIPLY', fine, .5)), .66, .72)
    e = math('MULTIPLY', edge, ramp(math('ADD', math('MULTIPLY', fine, .6), math('MULTIPLY', mid, .6)), .56, .68))
    thin = noise(30, 4, (1, 1, .035), 7); under = 0          # rust runs start at a seam and fade on the way down
    for top, L_ in SEAMS: under = math('MAXIMUM', under, math('MULTIPLY', ramp(math('SUBTRACT', top, z), -.01, .01), ramp(math('SUBTRACT', z, top - L_), 0, L_)))
    runs = math('MULTIPLY', ramp(thin, .56, .68), math('MULTIPLY', under, ramp(mid, .40, .60)))
    r1 = math('MAXIMUM', math('MULTIPLY', e, min(1, chip * 1.3)), math('MULTIPLY', spots, math('MULTIPLY', rust, math('ADD', .35, math('MULTIPLY', low, .75)))), clamp=True)
    r2 = math('MULTIPLY', runs, min(1, rust * .95))
    rcol = mix(ramp(fine, .35, .65), (.115, .035, .012), (.035, .013, .007))
    if name == 'bladepaint' or name == 'bare':     # the snow keeps the face of the blade scoured
        sc = noise(9, 4, (1, .12, 5), 2); face = math('MULTIPLY', ramp(sn.outputs[0], .3, .7), ramp(math('ADD', math('MULTIPLY', sc, .8), math('SUBTRACT', .62, math('MULTIPLY', z, .55))), .62, .80))
        base = mix(math('MULTIPLY', face, .85), base, (.23, .22, .21))
    if CHIP: rcol = mix(math('MULTIPLY', ramp(mid, .50, .66), min(1, rust)), CHIP, rcol)        # a small thing that was handled, not left in the rain
    if SCRATCH and chip:
        for st, o, w in (((.05, 1.3, .07), 11, .006), ((1, .05, .35), 17, .005), ((.06, .10, 1.5), 23, .005), ((.9, .30, .05), 29, .004)):
            hair = math('SUBTRACT', 1, math('DIVIDE', math('ABSOLUTE', math('SUBTRACT', noise(6, 2, st, o), .5)), w), clamp=True); r1 = math('MAXIMUM', r1, math('MULTIPLY', hair, math('MULTIPLY', ramp(noise(3, 3, off=o + 2), .50, .62), SCRATCH * chip)), clamp=True)
    c = mix(r1, mix(r2, base, (.13, .05, .02)), rcol)
    # road salt and slush: heavy low down, thrown back from the wheels, dried in streaks
    salt = math('MULTIPLY', ramp(math('ADD', math('ADD', math('MULTIPLY', mid, .45), math('MULTIPLY', streak, .35)), math('MULTIPLY', low, .55)), .52, 1.0), dirt * .80, clamp=True)
    # thrown up behind every wheel: a fan of droplets, brown near the wheel and dried white further out
    x = sep.outputs[0]; ay = math('ABSOLUTE', sep.outputs[1]); fan = 0; drops = noise(75, 3, (.55, 1, 1.25), 4); dry = noise(12, 6, (.45, 1, 1), 6)
    for wx, L_, top in SPRAY:
        d = math('SUBTRACT', wx, x); f = math('MULTIPLY', ramp(d, -.55, -.05), ramp(math('SUBTRACT', L_, d), 0, L_ * .8)); f = math('MULTIPLY', f, ramp(math('SUBTRACT', math('ADD', top, math('MULTIPLY', dry, .5)), z), .1, .95)); fan = math('MAXIMUM', fan, f)
    fan = math('MULTIPLY', fan, ramp(ay, .55, .95)); film = math('MULTIPLY', fan, ramp(math('ADD', dry, math('MULTIPLY', fan, .45)), .52, .95)); spots2 = math('MULTIPLY', ramp(math('ADD', drops, math('MULTIPLY', fan, .20)), .70, .76), ramp(fan, .05, .3))
    if painted: salt = math('MULTIPLY', salt, .55)
    s = math('MAXIMUM', salt, math('MULTIPLY', math('MAXIMUM', math('MULTIPLY', film, .85), math('MULTIPLY', spots2, .8)), min(1, dirt / (DIRT if painted else 1))), clamp=True)
    c = mix(s, c, mix(math('MULTIPLY', ramp(math('ADD', math('MULTIPLY', dry, .5), math('MULTIPLY', fine, .5)), .38, .66), .85), (.105, .080, .058), (.42, .41, .39) if painted or metalish else (.17, .163, .152)))
    rough = math('ADD', math('ADD', ro, math('MULTIPLY', r1, .4)), math('ADD', math('MULTIPLY', s, .45), math('MULTIPLY', math('SUBTRACT', mid, .5), .25)), clamp=True)
    metal = math('MULTIPLY', me, math('SUBTRACT', 1, math('MAXIMUM', r1, s)), clamp=True)
    h = math('ADD', math('MULTIPLY', noise(160 if name in ('vinyl', 'plastic', 'liner', 'rubber') else 60, 3), bump * .35), math('ADD', math('MULTIPLY', s, .35), math('MULTIPLY', r1, -.30 if painted or name == 'bladepaint' else .2)))
    bp = N('ShaderNodeBump'); bp.inputs['Distance'].default_value = .0022; bp.inputs['Strength'].default_value = .8; L(h, bp.inputs['Height'])
    if out == 'look':
        L(c, B.inputs['Base Color']); L(rough, B.inputs['Roughness']); L(metal, B.inputs['Metallic']); L(bp.outputs[0], B.inputs['Normal'])
        if name == 'screen': B.inputs['Emission Color'].default_value = (.1, .9, .5, 1); B.inputs['Emission Strength'].default_value = .4 if lit else 0
        return
    if out == 'normal': L(bp.outputs[0], B.inputs['Normal']); return
    em = N('ShaderNodeEmission'); L(em.outputs[0], end.inputs[0])
    if out == 'color': L(c, em.inputs[0])
    else:
        cb = N('ShaderNodeCombineXYZ'); L(cb.outputs[0], em.inputs[0])
        L(math('MULTIPLY', painted, math('MULTIPLY', math('SUBTRACT', 1, r1), math('SUBTRACT', 1, s))), cb.inputs[0]); L(rough, cb.inputs[1]); L(metal, cb.inputs[2])


def bake_out(T, end, out, c, r, me, _):
    if out == 'normal': return
    em = T.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*c, 1) if out == 'color' else (0, r, me, 1); T.links.new(em.outputs[0], end.inputs[0])
