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
    place('SM_Steps_Bare', 3.6, -2.6, -28, 1, .07); [spot((-9.6, y, .75), (4, y - .8, .25), 900, (1, .87, .66), 62) for y in (.95, 2.4)]; spot((9, 2.8, 8.8), (9, 2.4, 0), 700, (1, .70, .40), 110); haze(.012, (.72, .82, 1)); flakes(2600, ((-9, -6, 0), (16, 10, 6))); return 'night', (-8.6, .2, 1.75), (6, -1.2, 1.35), 27


def sea(z=-.25):
    water(z)


def ice():
    sea(); [place('SM_IceField', x, y) for x in (-20, 0, 20) for y in (10, 30, 50)]; [place('SM_IceEdge', x, -1.25, 180) for x in range(-25, 30, 10)]
    for n, x, y, a in (('SM_IceRidge_Big', 7, 9, 12), ('SM_IceRidge_A', -4, 14, -10), ('SM_IceRidge_B', 17, 17, 20), ('SM_IceRidge_A', -14, 24, 0), ('SM_IceRidge_Big', 5, 34, 0), ('SM_IceSlab1', -2.5, 5, 10), ('SM_IceSlab3', 13.5, 4.5, 0), ('SM_IceCrack', -7, 5.5, 14), ('SM_Floe1', -3, -4.5, 0), ('SM_Floe2', 2.4, -4.4, 40), ('SM_Floe3', 8.5, -6, 0), ('SM_Floe4', -11, -7, 0), ('SM_Floe1', 5.4, -8.5, 70)): place(n, x, y, a)
    place('SM_Steps_Boots', -2.6, 4.7, 62, 1, .05); haze(.009, (.75, .82, .95)); flakes(1500, ((-8, -9, -.2), (12, 10, 6))); return 'dusk', (-5.5, -11.5, 1.9), (2.5, 6, .7), 27


def bridge():
    water(-9.6); [place('SM_Bridge_Deck', x, 0) for x in (-25, -15, -5)]; [place('SM_Bridge_Truss', x, 0) for x in (-25, -15)]; place('SM_Bridge_Edge', 5, 0); [place('SM_Bridge_Pier', x, 0) for x in (-20, 0, 25, 45)]; place('SM_Bridge_Drop', 20, 0, 180); [place('SM_Bridge_Deck', x, 0) for x in (30, 40, 50)]; [place('SM_Bridge_Truss', x, 0) for x in (40, 50)]
    for x in (-5, 30): place('SM_Bridge_Rail', x, 3.95, 0, 1, .17); place('SM_Bridge_Rail', x, -3.95, 180, 1, .17)
    [place('SM_IceField', x, y, 0, 1, -9.45) for x in (-20, 40, 60) for y in (-20, 0, 20, 40)]; place('SM_Bridge_Rubble2', 9, -1, 0, 1.3, -9.7); R = np.random.default_rng(5); [place('SM_Floe%d' % R.integers(1, 5), R.uniform(-6, 30), R.uniform(-22, 30), R.uniform(0, 360), 1, -9.45) for _ in range(26)]
    [spot((-13, y, .8), (3, y, .1), 1500, (1, .87, .66), 60) for y in (-2.5, -1)]; haze(.010, (.75, .82, .95)); flakes(1500, ((-14, -14, -4), (10, 6, 6))); return 'dusk', (-9.5, -11.5, 2.4), (8, 0, -2.2), 24


def coast():
    sea(); [place(n, x, 0) for n, x in (('SM_SeaCliff', -16), ('SM_SeaCliff', 0), ('SM_SeaCliff', 16), ('SM_SeaCliff', 32))]
    for n, x, y, a, s in (('SM_ShoreRock2', -6, -5, 0, 1.3), ('SM_ShoreRock1', -2, -7.5, 0, 1), ('SM_ShoreRock3', -8.5, -8, 0, 1), ('SM_ShoreRock2', 6, -3.5, 10, 1.6), ('SM_ShoreRock1', 11, -5, 0, 1.4), ('SM_IceFall', -4.5, -.9, 0, 1.5), ('SM_IceFall', 9, -.9, 0, 1.2), ('SM_Floe1', 2, -8, 0, 1), ('SM_Floe2', 9, -10, 0, 1), ('SM_Floe3', -13, -10, 0, 1), ('SM_Floe1', 14, -8.5, 0, 1)): place(n, x, y, a, s, -.2 if 'Rock' in n else 0)
    [place(n, x, 4.6, a, 1, 10.2) for n, x, a in (('SM_Bare_Birch3', -5, 0), ('SM_Bare_Aspen', 3, 0), ('SM_Bare_Maple2', 12, 0), ('SM_Brush2', 0, 0))]; haze(.008, (.75, .82, .95)); flakes(1500, ((-15, -14, 0), (12, 0, 8))); return 'dusk', (-15, -16, 2.2), (4, 0, 4.6), 26


if __name__ == '__main__':
    A = sys.argv[1:]; start(); W, n = int(A[2]) if len(A) > 2 else 1280, int(A[3]) if len(A) > 3 else 64; import bpy; world('day', W, n); mode, cam, to, lens = globals()[A[0]](); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('sun')]; world(mode, W, n); bpy.context.scene.cycles.volume_bounces = 0; shoot(os.path.abspath(A[1]), cam, to, lens)
