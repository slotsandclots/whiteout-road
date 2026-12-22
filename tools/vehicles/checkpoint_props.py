"""What the soldiers left at the Checkpoint: a helmet, a guard hut and the barrier. No real army's pattern or badge.

Groups (one mesh each): helmet, hut, barrier, trans (the hut's panes), snow (on the hut and the barrier), roofsnow and mound (snow used by itself).
The helmet's origin is the head bone, X where the face looks; the hut stands on its origin with its door to +X; the barrier's pole runs along Y at 1.05.
"""
from kit import *
from shapely.geometry import Polygon
import weather
weather.TABLE.update({
    'helmcloth': ((.052, .056, .036), .92, 0, 0, 0, 0, .10, 1.4), 'webbing': ((.030, .032, .022), .85, 0, 0, 0, 0, .1, .8), 'pad': ((.012, .012, .012), .9, 0, 0, 0, 0, 0, .6),
    'hutwall': ((.23, .25, .22), .55, 0, 0, .5, .6, .9, .2), 'huttrim': ((.055, .062, .045), .5, 0, 0, .7, .6, .9, .2),
    'poleband': ((.40, .018, .012), .45, 0, 0, .3, .3, .7, .15), 'polewhite': ((.60, .60, .57), .45, 0, 0, .3, .4, .8, .15)})
WHEELS = {}; WHEELSETS = (); FOLDER = 'Checkpoint'; PAINT = (.10, .11, .08)
SETS = {'ArmyHelmet': (['helmet'], 1024), 'ArmyHut': (['hut'], 1024), 'ArmyBarrier': (['barrier'], 1024)}
PARTS = {'SM_Army_Helmet': ['ArmyHelmet'], 'SM_Army_Hut': ['ArmyHut'], 'SM_Army_Barrier': ['ArmyBarrier']}
TRANS = 'SM_Army_HutGlass'; SNOW = {'snow': 'SM_Army_HutSnow', 'polesnow': 'SM_Army_BarrierSnow', 'roofsnow': 'SM_Snow_Roof', 'mound': 'SM_Snow_Mound'}


def grp(n): GROUP[0] = n


def helmet():
    """a cloth-covered shell: high over the brow, down behind the ears, a band round it and a strap under the chin"""
    grp('helmet'); n, k = 72, 15; C = Vector((.018, 0, .088)); A = (.142, .124, .118)
    def rim(a):                     # how far below the middle the edge runs, by direction: 0 is the brow
        f, s = math.cos(a), abs(math.sin(a)); return .006 + .050 * s ** 3 + (.046 * (-f) ** 2 if f < 0 else 0) + (-.010 * f if f > 0 else 0)
    def at(a, t, off):              # t 0 at the edge, 1 on top
        lo = -math.asin(min(.75, rim(a) / A[2])); e = lo + (math.pi / 2 - lo) * t; flare = .012 * max(0, 1 - t * 5) ** 2
        c = math.cos(e); q = .0016 * noise3((math.cos(a) * 2, math.sin(a) * 2, t * 3), 2.6, 4) * (off > .003)
        return C + Vector((math.cos(a) * c * (A[0] + off + flare + q), math.sin(a) * c * (A[1] + off + flare + q), math.sin(e) * (A[2] + off + q)))
    V = []; F = []
    prof = [(1 - i / (k - 1), .009) for i in range(k)] + [(-.012, .006), (-.012, .001), (0, -.002)] + [(i / 6, -.002) for i in range(1, 7)]; m = len(prof)
    for i in range(n):
        for t, off in prof: V.append(at(2 * math.pi * i / n, t, off))
    for i in range(n):
        for j in range(m - 1): F.append((i * m + j, i * m + j + 1, (i + 1) % n * m + j + 1, (i + 1) % n * m + j))
    add(V, F, 'helmcloth')
    ringp = lambda t, off: [at(2 * math.pi * i / 72, t, off) for i in range(73)]
    # the band: a flat strip, stitched to loops
    B = [ringp(t, o) for t, o in ((.17, .010), (.175, .0125), (.285, .0125), (.29, .010))]; V = [p for i in range(72) for p in (B[0][i], B[1][i], B[2][i], B[3][i])]
    add(V, [(i * 4 + j, i * 4 + j + 1, (i + 1) % 72 * 4 + j + 1, (i + 1) % 72 * 4 + j) for i in range(72) for j in range(3)], 'webbing')
    for d in (28, 75, 105, 152, 208, 255, 285, 332):
        a = math.radians(d); p = [at(a + s, t, .0135) for t in (.14, .32) for s in (-.035, .035)]; add([p[0], p[1], p[3], p[2]] + [at(a + s, t, .009) for t, s in ((.14, -.035), (.14, .035), (.32, .035), (.32, -.035))], [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'helmcloth')
    tube([p for p in ringp(-.012, .004)], .0032, 'webbing', .0001, 6)
    # seams of the cover, front to back and across
    for a in (math.pi / 2, .0): tube([at(a, t, .0095) for t in np.linspace(.32, 1, 9)] + [at(a + math.pi, t, .0095) for t in np.linspace(1, .32, 9)][1:], .0013, 'helmcloth', .0001, 5)
    box(at(0, .40, .013), (.012, .040, .034), 'pad', .004, (0, -28, 0)); box(at(0, .40, .020), (.008, .022, .018), 'steel', .002, (0, -28, 0))
    # straps: from in front of and behind the ear to the chin
    chin = Vector((.095, 0, -.075))
    for s in (1, -1):
        cup = Vector((.082, s * .030, -.070)); jaw = Vector((.030, s * .073, -.030))
        for a in (52, 122):
            p = at(math.radians(a) * s, .02, -.004); sweep(smooth_path([p, p.lerp(jaw, .5) + Vector((0, s * .006, 0)), jaw], .03), [(-.0085, -.0011), (.0085, -.0011), (.0085, .0011), (-.0085, .0011)], 'webbing', up=(0, 1, 0))
        sweep(smooth_path([jaw, jaw.lerp(cup, .5) + Vector((0, s * .009, -.004)), cup, Vector((.088, 0, -.073))], .03), [(-.0085, -.0011), (.0085, -.0011), (.0085, .0011), (-.0085, .0011)], 'webbing', up=(0, 1, .3))
        box(jaw, (.018, .005, .022), 'pad', .002)


def hut():
    """a sheet-metal box on skids, big enough for one man and a heater"""
    grp('hut'); W, D, H = 1.10, 1.00, 2.24        # half sizes (y, x) and the height of the walls
    rib = lambda t: .012 * min(1, max(0, 2.2 * abs(((t / .16) % 1) * 2 - 1) - .55))
    win = rect(-.55, 1.10, .55, 1.78, .03); door = rect(-.40, .16, .40, 2.06, .02); dw = rect(-.24, 1.25, .24, 1.80, .03)
    walls = (((lambda off: lambda u, v: (D + rib(u) + off, u, v)), W, door.buffer(.03)), ((lambda off: lambda u, v: (-D - rib(u) - off, -u, v)), W, win), ((lambda off: lambda u, v: (-u, W + rib(u) + off, v)), D, win), ((lambda off: lambda u, v: (u, -W - rib(u) - off, v)), D, win))
    for f, w, hole in walls:
        panel(rect(-w, .14, w, H, .004).difference(hole), f(0), .03, 'hutwall', .003, .04)
        if hole is win:
            panel(win.buffer(.045).difference(win.buffer(-.012)), f(.016), .05, 'huttrim', .005, .1)
            grp('trans'); panel(win.buffer(-.005), f(-.004), .006, 'glass', .001, .2, back=False); grp('hut')
            panel(rect(-.012, 1.10, .012, 1.78, .002), f(.012), .03, 'huttrim', .003, .1)
    flat = lambda off: lambda u, v: (D + .012 + off, u, v)
    panel(door.buffer(.055).difference(door), flat(.012), .06, 'huttrim', .005, .1); panel(door.buffer(-.008).difference(dw), flat(0), .04, 'huttrim', .006, .1)
    panel(dw.buffer(.02).difference(dw.buffer(-.012)), flat(.008), .02, 'rubber', .003, .1); grp('trans'); panel(dw.buffer(-.004), flat(-.012), .006, 'glass', .001, .2, back=False); grp('hut')
    tube([(D + .012, .30, 1.06), (D + .06, .30, 1.06), (D + .06, .18, 1.06)], .010, 'steel', .02, 8)
    for z in (.4, 1.05, 1.8): cyl((D + .026, -.405, z - .05), (D + .026, -.405, z + .05), .012, 'steel', 10)
    for x in (-1, 1):
        for y in (-1, 1): box((x * (D + .004), y * (W + .004), 1.19), (.075, .075, 2.12), 'huttrim', .012)
    # roof with an overhang, falling to the back; gutter, vent, stove pipe
    r = lambda off: lambda u, v: (u, v, 2.30 + .07 * (u / D) + off)
    panel(rect(-D - .14, -W - .12, D + .22, W + .12, .03), r(.05), .07, 'huttrim', .012, .2)
    cyl((-.55, .55, 2.2), (-.55, .55, 2.88), .055, 'steel', 20); lathe([(.10, 0), (.0, .07)], (-.55, .55, 2.90), (0, 0, 1), 'steel', 20); lathe([(.10, 0), (.10, -.012), (0, -.012)], (-.55, .55, 2.90), (0, 0, 1), 'steel', 20, cap=False)
    box((D + .10, 0, 2.20), (.16, .22, .10), 'plastic', .02, seg=3)
    for y in (-.8, .8): box((0, y, .06), (2.3, .12, .12), 'huttrim', .01)
    box((D + .28, 0, .075), (.42, .9, .04), 'steel', .006); box((D + .28, 0, .04), (.36, .8, .05), 'steel', .006)
    box((0, 0, 2.285), (2 * D + .02, 2 * W + .02, .13), 'huttrim', .006)
    # inside: floor, ceiling, a shelf with a set that nobody answers, a coat hook with a coat
    box((0, 0, .15), (1.94, 2.14, .03), 'plastic', .004); box((0, 0, 2.22), (1.94, 2.14, .02), 'liner', .004); box((-.72, 0, .96), (.44, 2.05, .03), 'liner', .006)
    box((-.75, .35, 1.08), (.26, .34, .2), 'huttrim', .012); box((-.615, .35, 1.09), (.006, .28, .14), 'plastic', .002); tube([(-.78, .47, 1.18), (-.78, .47, 1.75)], .004, 'steel', n=6)
    cushion_ = box((-.25, .1, .62), (.4, .42, .06), 'vinyl', .02); [tube([(-.25 + a, .1 + b, .16), (-.25 + a, .1 + b, .6)], .012, 'steel', n=8) for a in (-.16, .16) for b in (-.17, .17)]
    text('CP 2', .20, 'markwhite', lambda u, v: (D + .0295, .73 + u * .8, 1.92 + v))
    grp('snow'); s = rect(-D - .12, -W - .10, D + .20, W + .10, .08); drift(s, lambda x, y: (x, y, 2.35 + .07 * (x / D)), h=.13, seed=4, edge=.16, step=.05)
    for i, (x, y, w, d) in enumerate(((-D - .2, 0, .34, 1.25), (0, -W - .2, 1.15, .32), (0, W + .18, 1.1, .28), (D + .30, -.75, .30, .42))): drift(rect(x - w, y - d, x + w, y + d, .2), lambda a, b: (a, b, 0), h=.20 if i < 3 else .10, seed=7 + i, edge=.30, step=.06)


def barrier():
    grp('barrier'); z = 1.05; y0, y1 = -3.62, 3.40; b = .62; n = 11
    lim = [y0] + [-3.10 + i * b for i in range(1, n)] + [y1]
    for i, (a, c) in enumerate(zip(lim, lim[1:])): cyl((0, a, z), (0, c, z), .052 - .0012 * i, 'poleband' if i % 2 else 'polewhite', 24, .001)
    lathe([(0, 0), (.040, .0), (.044, .012), (.03, .03), (0, .034)], (0, y1, z), (0, 1, 0), 'plastic', 20)
    # the post it turns on, with a counterweight and a lamp that is out
    box((0, -3.45, .50), (.30, .34, 1.00), 'huttrim', .02); box((0, -3.45, 1.015), (.34, .38, .03), 'huttrim', .008); box((0, -3.45, .02), (.46, .50, .04), 'steel', .006)
    panel(rect(-.11, .22, .11, .80, .02), lambda u, v: (-.152, -3.45 - u, v), .012, 'huttrim', .004, .2); cyl((-.158, -3.45 + .08, .5), (-.172, -3.45 + .08, .5), .014, 'steel', 12)
    for x in (-.085, .085): box((x, -3.45, 1.09), (.022, .16, .20), 'steel', .006)
    cyl((-.12, -3.45, 1.05), (.12, -3.45, 1.05), .022, 'steel', 14); box((0, -3.98, 1.03), (.20, .46, .26), 'huttrim', .02); cyl((0, -3.62, z), (0, -3.80, z), .05, 'steel', 16)
    box((0, 0, 1.13), (.05, .11, .10), 'plastic', .015); lathe([(.034, 0), (.034, .012), (.030, .02), (0, .026)], (-.025, 0, 1.13), (-1, 0, 0), 'poleband', 18)
    # the rest at the far end
    for x in (-.05, .05): box((x, 3.45, .52), (.02, .10, 1.04), 'steel', .005)
    box((0, 3.45, .50), (.10, .10, .98), 'huttrim', .008); box((0, 3.45, .02), (.36, .36, .04), 'steel', .006)
    grp('polesnow'); drift(rect(-.034, -3.4, .034, 3.3, .02), lambda x, y: (x, y, z + .043 - 9 * x * x), h=.030, seed=3, edge=.03, step=.022, lump=1.1); drift(rect(-.16, -3.63, .16, -3.27, .05), lambda x, y: (x, y, 1.03), h=.07, seed=5, edge=.08, step=.03)


def loose():
    """Snow that is used by itself. roofsnow: a cap for a car roof, 2 by 2 m around the middle, the game stretches it to the roof's size; its rim
    hangs lower than its middle, as a roof does. mound: trodden snow for the ground, 5.2 by 2.4 m, thin at the rim."""
    grp('roofsnow'); drift(rect(-1, -1, 1, 1, .3), lambda x, y: (x, y, -.035 * x ** 4 - .085 * y * y), h=.135, edge=.17, step=.045, seed=11, lump=.22)
    a = np.linspace(0, 2 * math.pi, 60, endpoint=False); w = lambda t: 1 + .07 * math.sin(3 * t + 1) + .05 * math.sin(5 * t + 2.4) + .03 * math.sin(9 * t)
    grp('mound'); drift(Polygon([(2.6 * w(t) * math.cos(t), 1.2 * w(t) * math.sin(t)) for t in a]), lambda x, y: (x, y, 0), h=.085, edge=.55, step=.06, seed=21, lump=.6, soft=True)


def build():
    reset(); helmet(); hut(); barrier(); loose(); out = {}
    for o in list(bpy.data.objects): out.setdefault(o['group'], []).append(o)
    for g, L in out.items():
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); L[0].name = g; L[0].data.name = g; out[g] = L[0]
    return out


if __name__ == '__main__':
    for g, o in build().items(): print(g, sum(len(p.vertices) - 2 for p in o.data.polygons), 'tris', [tuple(round(c, 2) for c in b) for b in (o.bound_box[0], o.bound_box[6])])
    bpy.ops.wm.save_as_mainfile(filepath=WORK + 'checkpoint_props.blend')
