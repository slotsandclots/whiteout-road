"""Whole scenes from the pieces, to judge them together: python3 scenes.py road|ice|bridge|coast out.jpg [width] [samples]"""
import sys
from look import *


def spot(at, to, watts, col, deg=50):
    import bpy; from mathutils import Vector
    l = bpy.data.lights.new('s', 'SPOT'); l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = watts, col, math.radians(deg), .7, .07; o = bpy.data.objects.new('s', l); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()


def flakes(n, box, seed=1):
    """falling snow, blown to +X"""
    R = np.random.default_rng(seed); p = Piece('flakes'); lo, hi = map(np.array, box); C = R.uniform(lo, hi, (n, 3)); r = R.uniform(.006, .014, n); V = C[:, None] + r[:, None, None] * np.array([(2.2, 0, -.7), (-1, 1, .3), (-1, -1, .3), (0, 0, 1.2)]); F = np.array([(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)]); p.add(V.reshape(-1, 3), (np.arange(n)[:, None, None] * 4 + F).reshape(-1, 3), 'snow', np.tile((1, 1, 0), (4 * n, 1))); p.mesh()


def road():
    """the car stops where something went through the rail"""
    ground(lambda X, Y, H: H - .10 * (np.abs(Y) < 4) + .5 * ss(5, 16, Y) - 2.5 * ss(-5.5, -14, Y)); R = np.random.default_rng(3)
    for i in range(-3, 6): place(('SM_Road_Tracks', 'SM_Road_Packed')[i % 3 == 1], i * 10, 0)
    for i, n in enumerate(('SM_Rail_A', 'SM_Rail_B', 'SM_Rail_A', 'SM_Rail_Torn')): place(n, -11.4 + i * 3.81, -4.4, 180 if n != 'SM_Rail_Torn' else 0).scale.y = 1 if n != 'SM_Rail_Torn' else -1
    for x in (7.6, 11.4, 15.2, 19): place('SM_Rail_A', x, -4.4, 180)
    [place(('SM_Pole_A', 'SM_Pole_B', 'SM_Pole_A')[i], -14 + 30 * i, 7.5) for i in range(3)]; place('SM_Wires_30', 1, 7.5); place('SM_Wires_30', 31, 7.5); place('SM_Lamp_Road', 9, 5.2); [place('SM_Stake', x, 4.4) for x in (-8, 4, 16)]; place('SM_PlowWall_B', 19, 5.6); place('SM_PlowWall_A', 27, 5.6); place('SM_Reflector', 6.6, -4.9)
    for n, x, y, s in (('SM_Bare_Maple1', 4, 12, 1), ('SM_Bare_Birch1', 10, 14, 1), ('SM_Bare_Birch2', 12.5, 12, 1), ('SM_Bare_Maple2', 20, 13, 1), ('SM_Snapped', -4, 12, 1), ('SM_Bare_Birch3', 26, 11, 1), ('SM_Bare_Aspen', 15, 17, 1), ('SM_Bare_Aspen', 30, 15, 1), ('SM_Hedge', 8, 9.5, 1), ('SM_Brush1', -1, 8, 1), ('SM_Rock_M1', 2.2, 8.6, 1), ('SM_Rock_S2', 3.4, 6.4, 1), ('SM_Rock_L1', 14.5, 9.6, 1), ('SM_Bare_Birch1', 14, -11, 1), ('SM_Bare_Maple1', 22, -12, 1), ('SM_Snag', 8, -12, 1), ('SM_Bare_Aspen', 30, -10, 1)): place(n, x, y, R.uniform(-15, 15), s, .3 if y > 8 else (-1.7 if y < -9 else 0))
    [spot((-9.6, y, .75), (4, y - .8, .25), 900, (1, .87, .66), 62) for y in (.95, 2.4)]; spot((9, 2.8, 8.8), (9, 2.4, 0), 700, (1, .70, .40), 110); haze(.012, (.72, .82, 1)); flakes(2600, ((-9, -6, 0), (16, 10, 6))); return 'night', (-8.6, .2, 1.75), (6, -1.2, 1.35), 27


def sea(z=-.25):
    water(z)


def ice():
    sea(); [place('SM_IceField', x, y) for x in (-20, 0, 20) for y in (10, 30, 50)]; [place('SM_IceEdge', x, -1.25, 180) for x in range(-25, 30, 10)]
    for n, x, y, a in (('SM_IceRidge_Big', 7, 9, 12), ('SM_IceRidge_A', -4, 14, -10), ('SM_IceRidge_B', 17, 17, 20), ('SM_IceRidge_A', -14, 24, 0), ('SM_IceRidge_Big', 5, 34, 0), ('SM_IceSlab1', -2.5, 5, 10), ('SM_IceSlab3', 13.5, 4.5, 0), ('SM_IceCrack', -7, 5.5, 14), ('SM_Floe1', -3, -4.5, 0), ('SM_Floe2', 2.4, -4.4, 40), ('SM_Floe3', 8.5, -6, 0), ('SM_Floe4', -11, -7, 0), ('SM_Floe1', 5.4, -8.5, 70)): place(n, x, y, a)
    haze(.009, (.75, .82, .95)); flakes(1500, ((-8, -9, -.2), (12, 10, 6))); return 'dusk', (-5.5, -11.5, 1.9), (2.5, 6, .7), 27


def bridge():
    water(-9.6); [place('SM_Bridge_Deck', x, 0) for x in (-25, -15, -5)]; [place('SM_Bridge_Truss', x, 0) for x in (-25, -15)]; place('SM_Bridge_Edge', 5, 0); [place('SM_Bridge_Pier', x, 0) for x in (-20, 0, 25, 45)]; place('SM_Bridge_Drop', 20, 0, 180); [place('SM_Bridge_Deck', x, 0) for x in (30, 40, 50)]; [place('SM_Bridge_Truss', x, 0) for x in (40, 50)]
    for x in (-5, 30): place('SM_Bridge_Rail', x, 3.95, 0, 1, .17); place('SM_Bridge_Rail', x, -3.95, 180, 1, .17)
    [place('SM_IceField', x, y, 0, 1, -9.45) for x in (-20, 40, 60) for y in (-20, 0, 20, 40)]; place('SM_Bridge_Rubble2', 9, -1, 0, 1.3, -9.7); R = np.random.default_rng(5); [place('SM_Floe%d' % R.integers(1, 5), R.uniform(-6, 30), R.uniform(-22, 30), R.uniform(0, 360), 1, -9.45) for _ in range(26)]
    [spot((-13, y, .8), (3, y, .1), 1500, (1, .87, .66), 60) for y in (-2.5, -1)]; haze(.010, (.75, .82, .95)); flakes(1500, ((-14, -14, -4), (10, 6, 6))); return 'dusk', (-9.5, -11.5, 2.4), (8, 0, -2.2), 24


def coast():
    sea(); [place(n, x, 0) for n, x in (('SM_SeaCliff', -16), ('SM_SeaCliff', 0), ('SM_SeaCliff', 16), ('SM_SeaCliff', 32))]
    for n, x, y, a, s in (('SM_ShoreRock2', -6, -5, 0, 1.3), ('SM_ShoreRock1', -2, -7.5, 0, 1), ('SM_ShoreRock3', -8.5, -8, 0, 1), ('SM_ShoreRock2', 6, -3.5, 10, 1.6), ('SM_ShoreRock1', 11, -5, 0, 1.4), ('SM_IceFall', -4.5, -.9, 0, 1.5), ('SM_IceFall', 9, -.9, 0, 1.2), ('SM_Floe1', 2, -8, 0, 1), ('SM_Floe2', 9, -10, 0, 1), ('SM_Floe3', -13, -10, 0, 1), ('SM_Floe1', 14, -8.5, 0, 1)): place(n, x, y, a, s, -.2 if 'Rock' in n else 0)
    [place(n, x, 4.6, a, 1, 10.2) for n, x, a in (('SM_Bare_Birch3', -5, 0), ('SM_Bare_Aspen', 3, 0), ('SM_Bare_Maple2', 12, 0), ('SM_Brush2', 0, 0))]; haze(.008, (.75, .82, .95)); flakes(1500, ((-15, -14, 0), (12, 0, 8))); return 'dusk', (-15, -16, 2.2), (4, 0, 4.6), 26


def hut():
    """a plain stand-in for the cabin, only for the pictures; the real one is the buildings' SM_Cabin"""
    p = Piece('hut')
    for i in range(10): z = .46 + i * .25; [bar(p, (-.14, y, z), (6.54, y, z), .24, .27, 'wood', edge=.03, seed=i) for y in (-3.0, 3.0)]; [bar(p, (x, -3.14, z + .1), (x, 3.14, z + .1), .27, .24, 'wood', (1, 0, 0), .03, i + 20) for x in (0, 6.4)]
    for s in (-1, 1):
        for k, (x0, x1) in enumerate(((-1.9, 7.1),)): V = np.array([(x0, s * 3.9, 2.45), (x1, s * 3.9, 2.45), (x1, 0, 4.9), (x0, 0, 4.9)]); V = np.concatenate([V, V + (0, 0, .28)]); F = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2), (3, 2, 6), (3, 6, 7), (0, 3, 7), (0, 7, 4)]; F = np.array(F) if s < 0 else np.array(F)[:, ::-1]; p.add(V, F, 'snow' if SNOWY[0] else 'mossbark', np.tile((float(SNOWY[0]), 1, .5), (8, 1)))
    [bar(p, (-.14, -w, 2.7 + (3.3 - w) * .63), (-.14, w, 2.7 + (3.3 - w) * .63), .16, .27, 'wood', edge=.02, seed=int(w * 9)) for w in np.arange(3.2, .2, -.42)]
    [bar(p, (x, y, -.2), (x, y, 2.6), .16, .16, 'wood', (1, 0, 0), .02, 3) for x in (-1.75,) for y in (-3, -1, 1, 3)]; bar(p, (-1.84, 0, .28), (0, 0, .28), 6.2, .10, 'wood', seed=5); bar(p, (-2.16, -.7, .12), (-2.16, .7, .12), .32, .08, 'wood', seed=6); bar(p, (-.16, 0, .4), (-.16, 0, 2.4), .9, .05, 'wood', (0, 1, 0), seed=8); return p.mesh()


SNOWY = [True]


def wood(kind):
    """the clearing with its trees"""
    os.environ['PINES'] = kind; import pines, forest; T = pines.T; T.shade(); have = {}; other = {'Lean': 'Old2'} if kind == 'spring' else {}
    for k, x, y, a, s in forest.layout():
        n = ('SM_Deep_' if kind == 'deep' else 'SM_Spring_') + other.get(k, k); z = float(forest.earth(np.array([x]), np.array([y]))[0])
        if n not in have: have[n] = o = T.tree(n)
        else: o = bpy_copy(have[n])
        o.location = (x, y, z - .12); o.rotation_euler.z = math.radians(a); o.scale = (s, s, s)


def ring(kind):
    """the wood goes on behind the clearing: trees round it, and plain ground"""
    import pines, forest; T = pines.T; N = [k for k in T.TREES if 'Young' not in k]; T.shade('M_ConiferFar', 'T_ConiferFar_'); have = {n: T.card(n) for n in N}; [setattr(o, 'location', (0, 0, -90)) for o in have.values()]
    for k, x, y, a, s in forest.outside(): o = bpy_copy(have[N[k % len(N)]]); o.location = (x, y, float(forest.beyond(np.array([x]), np.array([y]))[0]) - .1); o.rotation_euler.z = math.radians(a); o.scale = (s, s, s)
    place('SM_Clearing_%sAround' % ('Winter' if kind == 'deep' else 'Spring'), 0, 0)


def light(energy, col, way, sky, strength, exposure):
    import bpy; from mathutils import Vector
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('sun')]; l = bpy.data.lights.new('sol', 'SUN'); l.energy, l.color, l.angle = energy, col, .03; o = bpy.data.objects.new('sol', l); bpy.context.collection.objects.link(o); o.rotation_euler = Vector(way).to_track_quat('-Z', 'Y').to_euler(); bg = bpy.context.scene.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (*sky, 1); bg.inputs[1].default_value = strength; bpy.context.scene.view_settings.exposure = exposure


LIGHT = []


def bpy_copy(o):
    import bpy; c = bpy.data.objects.new(o.name, o.data); bpy.context.collection.objects.link(c); return c


def on(n, x, y, a=0, s=1, dz=0): import forest; return place(n, x, y, a, s, float(forest.earth(np.array([x]), np.array([y]))[0]) + dz)


def forest_winter():
    wood('deep'); SNOWY[0] = True; [place('SM_Clearing_Winter' + k, 0, 0) for k in ('', 'Creek', 'Stones')]; hut()
    for n, x, y, a in (('SM_Tree_Fallen', 8, 16.5, 20), ('SM_Snag', -17.5, 7, 0), ('SM_Bare_Birch1', -8.2, 7.5, 0), ('SM_Bare_Birch3', -7.6, -6.5, 0), ('SM_Bare_Aspen', 14, -13, 0), ('SM_Rock_M1', -4.6, 6.2, 0), ('SM_Brush1', -5.4, 8.6, 0)): on(n, x, y, a, 1, .12)
    ring('deep'); LIGHT[:] = [3.2, (1, .90, .78), (.55, .50, -.42), (.52, .60, .74), 1.5, 1.0]; haze(.007, (.75, .82, .95)); return 'day', CAM[0], CAM[1], CAM[2]


def forest_spring():
    wood('spring'); SNOWY[0] = False; [place('SM_Clearing_Spring' + k, 0, 0) for k in ('', 'Creek', 'Stones', 'Plants')]; hut()
    for n, x, y, a in (('SM_Moss_Log', -6.4, 8.8, 35), ('SM_Moss_Stump', -6.2, -6.8, 0), ('SM_Moss_Rock1', -7.6, 5.0, 0), ('SM_Moss_Rock2', -8.6, -3.8, 0), ('SM_Spring_Birch1', -8.2, 7.5, 0), ('SM_Spring_Birch2', -7.6, -6.5, 0), ('SM_Fern', -5.2, 7.2, 0), ('SM_Flowers', -6.2, 2.4, 0)): on(n, x, y, a)
    ring('spring'); LIGHT[:] = [7.5, (1, .90, .72), (.60, .48, -.58), (.55, .70, .92), 1.7, 1.15]; haze(.004, (.85, .90, .95)); return 'day', CAM[0], CAM[1], CAM[2]


def house(x0, x1, y, h, deep=14, door=None, seed=0):
    """a plain stand-in for a building, front at y, looking to the street"""
    p = Piece('house%d' % seed); s = 1 if y > 0 else -1; bar(p, ((x0 + x1) / 2, y + s * .30, h / 2 - .3), ((x0 + x1) / 2, y + s * deep, h / 2 - .3), x1 - x0, h + .6, 'concrete', edge=.05, seed=seed); n = int((x1 - x0) / 3.2); w = (x1 - x0) / n
    for f in range(int(h // 3.6)):
        z = .15 + f * 3.6
        for i in range(n):
            c = x0 + (i + .5) * w; lit = door is not None and f == 0 and abs(c - door) < w; bar(p, (c, y + s * .24, z + (.05 if f == 0 else .9)), (c, y + s * .24, z + 2.9), w * (.80 if f == 0 else .5), .10, 'lamp' if lit else 'rubber', (0, 1, 0)); [bar(p, (c + e * w / 2, y + s * .12, z), (c + e * w / 2, y + s * .12, z + 3.6), .5, .36, 'concrete', (0, 1, 0), seed=i + f) for e in (-1, 1)]
            if f: ridge(p, (c - w * .3, y + s * .1, z + .88), (c + w * .3, y + s * .1, z + .88), .13, .12, i + 7 * f)
        bar(p, (x0, y + s * .08, z + 3.4), (x1, y + s * .08, z + 3.4), .34, .30, 'concrete', snow=.10, seed=f)
    ridge(p, (x0, y + s * .2, h), (x1, y + s * .2, h), .4, .35, seed); return p.mesh()


def city():
    [place(('SM_City_Street_Ruts', 'SM_City_Street_Ruts', 'SM_City_Street_RutsDoor', 'SM_City_Street_RutsEnd', 'SM_City_Street')[i], -15 + 10 * i, 0) for i in range(5)]; place('SM_City_Cross', 39.5, 0); [place(('SM_City_Street', 'SM_City_Street_Drift')[i % 2], 54 + 10 * i, 0) for i in range(4)]; [place('SM_PlowWall_A', 90, y, 90) for y in (-8, -4, 0, 4, 8)]; house(93, 120, -14, 25, 28, seed=11); [place(('SM_City_Street', 'SM_City_Street_Drift')[i % 2], 39.5, s * (14.5 + 10 * i), 90) for i in range(4) for s in (-1, 1)]; [place('SM_City_WalkDrift', 39.5, s * (14.5 + 10 * i), a) for i in range(4) for s in (-1, 1) for a in (90, 270)]
    for i, x in enumerate((-15, -5, 5, 15, 25, 54, 64, 74, 84)): place('SM_City_WalkDoor' if x == 5 else ('SM_City_Walk', 'SM_City_WalkDrift')[i % 2], x, 0); place(('SM_City_WalkDrift', 'SM_City_Walk')[i % 2], x, 0, 180)
    house(-14, 0, 9.5, 14.4, seed=1); house(0, 11, 9.5, 21.6, door=5, seed=2); house(11, 30, 9.5, 10.8, seed=3); house(-10, 4, -9.5, 18, seed=4); house(4, 18, -9.5, 10.8, seed=5); house(18, 30, -9.5, 25.2, seed=6); house(49, 66, 9.5, 28, seed=7); house(49, 62, -9.5, 18, seed=8); house(66, 90, 9.5, 14.4, seed=9); house(62, 90, -9.5, 21.6, seed=10); house(49, 75, 24, 21.6, 26, seed=12); house(49, 75, -24, 25.2, 26, seed=13); house(4, 30, 24, 18, 26, seed=14); house(4, 30, -24, 14.4, 26, seed=15); house(18, 62, 57, 25, 10, seed=16); house(18, 62, -57, 18, 10, seed=17)
    place('SM_City_Car_Pickup', 13.6, 4.75, 180); place('SM_City_Car_Van', 20, -4.7); place('SM_City_Car', 26, 4.8, 184); place('SM_City_Car', -7, -4.75, 2); place('SM_City_Car', 15.6, 1.75).location.z = -.12; place('SM_City_Signal', 31.0, 6.7, 0, 1, .15); place('SM_City_Signal', 48.2, -6.7, 180, 1, .15); [place('SM_Lamp_Town', x, 6.6, -90, 1, .15) for x in (-4, 22, 60)]; place('SM_Lamp_Town', 9, -6.6, 90, 1, .15); [place('SM_Bare_Sapling', x, y, 0, 1, .15) for x, y in ((-1, 7.2), (17, 7.2), (14, -7.2))]
    haze(.010, (.72, .80, .95)); flakes(1800, ((-12, -6, 0), (12, 8, 6))); LIGHT[:] = [.9, (1, .80, .62), (.75, .25, -.32), (.34, .42, .55), .9, 1.1]; V = {'creek': ((-9.5, -2.6, 1.8), (12, 1.2, 1.6), 24), 'door': ((1.0, -1.6, 2.3), (6.0, 8, .3), 22), 'side': ((27, -2, 2.2), (40, 3, 1.4), 22)}; return ('day', *V[VIEWED])


VIEWED = os.environ.get('VIEW', 'creek')


def pines_at(kind, L, ground=lambda x, y: 0):
    os.environ['PINES'] = kind; import pines; T = pines.T; T.shade(); N = [k for k in T.TREES if 'Young' not in k]; have = {}
    for i, (x, y) in enumerate(L):
        n = N[i * 7 % len(N)]
        if n not in have: have[n] = o = T.tree(n)
        else: o = bpy_copy(have[n])
        o.location = (x, y, ground(x, y)); o.rotation_euler.z = i * 2.1


def yard():
    place('SM_Yard_Ground', 0, 0); place('SM_Yard_Rails', 0, 0); place('SM_Buffer_Snow', 38, -5); place('SM_Switch_Stand', -42, -2.2); place('SM_Switch_Stand', -46, 2.4); [place('SM_Track_Buried', x, 0) for x in (55, 65, -55, -65)]; p = Piece('shed')
    for s in (-1, 1): bar(p, (20, 11 + s * 4.3, 2.6), (46, 11 + s * 4.3, 2.6), .35, 6.0, 'rust'); bar(p, (20.1, 11 + s * 3.3, 2.6), (20.1, 11 + s * 3.31, 2.6), .2, 6.0, 'rust') if 0 else bar(p, (20.1, 11 + s * 3.35, -.3), (20.1, 11 + s * 3.35, 5.6), 2.2, .2, 'wood', (1, 0, 0))
    bar(p, (20.1, 8.8, 6.4), (20.1, 13.2, 6.4), .2, 1.7, 'wood'); bar(p, (19.6, 11, 7.6), (46.4, 11, 7.6), 9.6, .5, 'snow'); bar(p, (46, 6.6, 2.6), (46, 15.4, 2.6), .3, 6, 'rust'); [tube(p, [(x, 5.5 + y, -.2), (x, 5.5 + y, 6)], .13, 'wood', 8) for x in (-1.4, 1.4) for y in (-1.4, 1.4)]; tube(p, [(0, 5.5, 6), (0, 5.5, 9.4)], 2.1, 'wood', 24); tube(p, [(0, 5.5, 9.4), (0, 5.5, 10.6)], [2.4, .2], 'snow', 24); tube(p, [(0, 3.6, 6.4), (0, 3.0, 9.2)], .16, 'rust', 10); bar(p, (-20.2, -15.7, 1.9), (-9.8, -15.7, 1.9), 5.4, 3.4, 'wood'); bar(p, (-21.4, -15.6, 4.0), (-8.6, -15.6, 4.0), 8.6, .6, 'snow'); bar(p, (-21.4, -11.3, .3), (-8.6, -11.3, .3), 3.4, .2, 'wood'); p.mesh()
    pines_at('deep', [(x, y) for i in range(46) for x, y in [(-60 + i * 2.9, 27 + 7 * math.sin(i * 1.7)), (-60 + i * 2.9, -27 - 6 * math.cos(i * 2.3))]]); place('SM_Pole_A', -30, -7.6); place('SM_Pole_B', 0, -7.6); place('SM_Pole_A', 30, -7.6); place('SM_Wires_30', -15, -7.6); place('SM_Wires_30', 15, -7.6); [place('SM_Far_Hills' + '2' * (x > 0), x, 150, 0) for x in (-90, 60)]; place('SM_Far_Hills2', 190, 0, -90); ground(lambda X, Y, H: H - .3 - .8 * ((np.abs(X) < 48) & (np.abs(Y) < 28)), 90, .6)
    haze(.006, (.75, .82, .95)); flakes(1500, ((-40, -12, 0), (-10, 10, 7))); LIGHT[:] = [2.2, (1, .86, .70), (.55, -.62, -.36), (.45, .54, .68), 1.2, 1.0]; V = {'creek': ((-33, -7.5, 2.6), (10, 6, 2.2), 26), 'door': ((8, 3.4, 1.8), (20, 10.6, 1.6), 22), 'side': ((-8, -9.5, 1.75), (14, 3, 1.4), 22)}; return ('day', *V[VIEWED])


def mountain():
    for i in range(6): x = -10 - 20 * i; place(('SM_Pass_A', 'SM_Pass_B')[i % 2], x, 0)
    [place('SM_Track_Buried', -5 - 10 * i, 0) for i in range(12)]; [place('SM_Track', 5 + 10 * i, 0) for i in range(2)]; place('SM_Pass_Tunnel', 0, 0); place('SM_Pass_Drift', -27, 0); [place('SM_Cliff_%s' % 'AB'[i % 2], -11.4 - 16 * i, -4.6, 180) for i in range(7)]; p = Piece('gate')
    for s in (-1, 1): bar(p, (.4, s * 4.05, -.4), (.4, s * 4.05, 10), 2.9, .8, 'concrete', (1, 0, 0), .05)
    a = np.linspace(0, np.pi, 15); [bar(p, (.35, 2.7 * math.cos(q), 3.9 + 2.5 * math.sin(q)), (.35, 3.5 * math.cos(q), 3.9 + 3.2 * math.sin(q)), .62, .9, 'concrete', (1, 0, 0), .03, seed=i) for i, q in enumerate(a)]; bar(p, (.5, -5.4, 8.4), (.5, 5.4, 8.4), .7, 3.0, 'concrete', snow=.3); tube(p, [(1, 0, 3.4), (15, 0, 3.4)], 3.4, 'rubber', 20, 0, False); q = p.F[-1]; p.F[-1] = q[:, ::-1]; p.mesh()
    pines_at('deep', [(-6 - i * 3.7, 8.5 + 3 * math.sin(i * 2.7)) for i in range(26)] + [(-4 - i * 4.7, 15 + 4 * math.sin(i * 1.9)) for i in range(20)], lambda x, y: -.95 * (y - 4.2)); [place('SM_Far_Hills', x, 150, 0, 1, -40) for x in (-120, 60)]; X, Y = patch(-200, 200, 20, 260, 4); g = Piece('g'); sheet(g, X, Y, -21 - .1 * (Y - 20) + 2 * fbm(X, Y, 0, .03, 5, 3), -99); g.mesh()
    haze(.005, (.75, .82, .95)); LIGHT[:] = [3.0, (1, .88, .74), (.55, -.45, -.45), (.48, .58, .74), 1.3, 1.0]; V = {'creek': ((-44, .8, 3.2), (-4, .4, 3.6), 26), 'door': ((-15, 2.6, 1.9), (0, -.6, 4.2), 22), 'side': ((-38, 3.6, 2.0), (-24, -1.5, 1.4), 22)}; return ('day', *V[VIEWED])


def line_end():
    import train; place('SM_End_Ground', 0, 0); place('SM_End_Plants', 0, 0); [place('SM_Track_Spring', x, 0) for x in (-25, -15, -5, 5)]; place('SM_Buffer', 10, 0); h = lambda x, y: float(train.meadow(np.array([float(x)]), np.array([float(y)]))[0]); R = np.random.default_rng(8); L = [(R.uniform(-29, 14), s * R.uniform(15, 29)) for s in (-1, 1) for _ in range(26)]; pines_at('spring', L, h); on2 = lambda n, x, y, a=0: place(n, x, y, a, 1, h(x, y))
    for n, x, y in (('SM_Spring_Birch1', 4, 8.5), ('SM_Spring_Birch2', 8, 10.5), ('SM_Spring_Birch1', -9, -9.5), ('SM_Moss_Rock1', 7.5, 6.0), ('SM_Moss_Rock2', -2, 6.4), ('SM_Moss_Log', -6, -6.6), ('SM_Spring_Birch2', 15, -8)): on2(n, x, y, 20)
    X, Y = patch(-120, 200, -160, 160, 2.5); g = Piece('far'); r = np.maximum(np.abs(X), np.abs(Y)); sheet(g, X, Y, -1.2 - .09 * np.maximum(0, X - 29) - 4 * (r < 27) + .6 * fbm(X, Y, 0, .05, 5, 3), -99, 'forest', np.stack([ss(.2, .5, fbm(X, Y, 0, .05, 6, 3)), X * 0 + 1, X * 0 + .9], -1)); g.mesh(); [place('SM_Far_HillsSpring' + ('2' if round(a / 37) % 2 else ''), 210 * math.cos(math.radians(a)), 210 * math.sin(math.radians(a)), a - 90, s, -18) for a, s in ((-75, 1), (-38, 1.1), (0, 1), (38, 1.15), (75, 1), (112, 1))]
    haze(.0022, (.90, .92, .95)); LIGHT[:] = [9, (1, .88, .68), (.62, .50, -.42), (.30, .52, .95), 1.2, .45]; V = {'creek': ((-9.5, -2.4, 1.9), (12, 1.0, 1.2), 24), 'door': ((3.5, -3.6, 1.2), (10, .6, .9), 28), 'side': ((-4, -14, 2.6), (4, 3, 1.0), 24)}; return ('day', *V[VIEWED])


VIEW = {'creek': ((-14.6, -3.6, 1.8), (-1, 1.6, 1.5), 22), 'door': ((-1.2, .5, 2.0), (-12, 1.0, .3), 24), 'above': ((-13, -13, 26), (0, 0, 0), 24), 'side': ((-6.5, -9.5, 1.7), (3, 4, 1.4), 24)}
CAM = VIEW[VIEWED]


if __name__ == '__main__':
    A = sys.argv[1:]; start(); W, n = int(A[2]) if len(A) > 2 else 1280, int(A[3]) if len(A) > 3 else 64; import bpy; world('day', W, n); mode, cam, to, lens = globals()[A[0]](); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('sun')]; world(mode, W, n); LIGHT and light(*LIGHT); bpy.context.scene.cycles.volume_bounces = 0; shoot(os.path.abspath(A[1]), cam, to, lens)
