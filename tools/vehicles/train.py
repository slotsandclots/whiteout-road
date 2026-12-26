"""The slow freight train: a diesel locomotive, a coal car, a mail car and a passenger car with its lamps on. No real railway's name or colours.
Every car stands on its own origin, on the rails (z 0 is the top of the rail), and runs along x. The bogie is a mesh of its own: BOGIES says where it goes under each car.
Built side by side: car k stands at y = k * 10 while it is made, and MOVE brings it home."""
from car import *
import weather
weather.TABLE.update({'locoblue': ((.020, .038, .055), .45, 0, 0, .8, .9, 1.0, .15), 'locostripe': ((.55, .20, .02), .45, 0, 0, .8, .7, .9, .12), 'hopper': ((.030, .029, .028), .7, .1, 0, 1.0, 1.0, .9, .5), 'mailred': ((.13, .022, .016), .6, 0, 0, .9, .95, .9, .25), 'coachgreen': ((.022, .048, .034), .42, 0, 0, .7, .8, .9, .12), 'coal': ((.010, .010, .011), .5, 0, 0, 0, 0, .1, 3.0), 'tankblack': ((.022, .023, .025), .48, 0, 0, .8, 1.0, 1.0, .12), 'railmark': ((.52, .49, .40), .6, 0, 0, .8, .4, .7, 0), 'seatred': ((.13, .022, .018), .85, 0, 0, 0, 0, .1, .5), 'coachwall': ((.30, .26, .18), .55, 0, 0, .1, .1, .2, .1), 'roofgrey': ((.055, .055, .056), .75, 0, 0, .5, .8, 1.0, .3)})
SETS = {'TrLoco': (['loco'], 4096), 'TrCoal': (['coalcar'], 2048), 'TrMail': (['mail'], 2048), 'TrCoach': (['coach'], 4096), 'TrBogie': (['bogie'], 2048), 'TrTank': (['tank'], 2048)}
PARTS = {'SM_Train_Loco': ['TrLoco'], 'SM_Train_Coal': ['TrCoal'], 'SM_Train_Mail': ['TrMail'], 'SM_Train_Coach': ['TrCoach'], 'SM_Train_Bogie': ['TrBogie'], 'SM_Train_Tank': ['TrTank']}
WHEELS = {}; WHEELSETS = (); TRANS = {0: 'SM_Train_Loco_Lit', 2: 'SM_Train_Mail_Lit', 3: 'SM_Train_Coach_Lit'}; FOLDER = 'Train'; PAINT = (.02, .038, .055); LOW = 1.6; SEAMS = ((3.6, .8), (2.6, .5), (1.5, .3)); SPRAY = (); DIRT = 1
# glass, lamps, snow and ice are meshes of their own (..._Lit), so that Unreal can thin out the cars themselves with Nanite
SNOW = {'snow_loco': 'SM_Train_Loco_Lit', 'snow_coal': 'SM_Train_Coal_Lit', 'snow_mail': 'SM_Train_Mail_Lit', 'snow_coach': 'SM_Train_Coach_Lit', 'snow_tank': 'SM_Train_Tank_Lit'}
MOVE = {'SM_Train_Coal': (0, -10, 0), 'SM_Train_Mail': (0, -20, 0), 'SM_Train_Coach': (0, -30, 0), 'SM_Train_Bogie': (0, -40, 0), 'SM_Train_Tank': (0, -50, 0)}; MOVE['SM_Train_Bogie_Frame'] = MOVE['SM_Train_Bogie']; MOVE.update({k + '_Lit': v for k, v in list(MOVE.items())})
# the bogie also comes in pieces, for a train that rolls: a frame and its two axles, each turning round its own middle
MOVING = {1: ('SM_Train_Axle', (.86, 40, .46), (0, 1, 0)), 2: ('SM_Train_Axle_B', (-.86, 40, .46), (0, 1, 0))}; WHOLE = {'SM_Train_Bogie': 'SM_Train_Bogie_Frame'}
BOGIES = {'loco': (5.0, -5.0), 'coalcar': (4.3, -4.3), 'mail': (6.4, -6.4), 'coach': (7.6, -7.6), 'tank': (4.3, -4.3)}; LENGTH = {'tank': 13.4, 'loco': 17.4, 'coalcar': 13.4, 'mail': 18.4, 'coach': 21.6}
FLAT = True; LAMPS = [(8.0, .22, 3.72)]; CABIN = (5.6, 0, 3.2); GLOW = [((x, 30, 3.2), (1, .74, .42)) for x in (-8, -4, 0, 4, 8)]
VIEWS = {'loco': ((19, 9.5, 2.0), (1.0, 0, 2.1), 40), 'locoside': ((0, -26, 2.2), (0, 0, 2.1), 40), 'cab': ((11.5, -4.4, 2.6), (6.4, 0, 2.6), 38), 'coal': ((12, 0, 3.8), (0, 10, 1.9), 42), 'mail': ((15, 8.5, 2.2), (0, 20, 2.1), 42), 'coach': ((15.5, 17.5, 2.0), (0, 30, 2.1), 42), 'bogie': ((3.4, 36.6, 1.2), (0, 40, .5), 45), 'inside': ((-9.2, 30, 2.6), (4, 30, 2.0), 20)}


class at:
    """what is made inside stands on track k"""
    def __init__(self, k): self.k = k
    def __enter__(self): self.old = set(bpy.data.objects)
    def __exit__(self, *a):
        for o in bpy.data.objects:
            if o not in self.old: o.data.transform(Matrix.Translation((0, self.k * 10, 0)))


def ribbed(x0, x1, z0, z1, y, m, every, w=.07, d=.05):
    for x in np.arange(x0, x1 + .001, every): box((x, y + math.copysign(d / 2, y), (z0 + z1) / 2), (w, d, z1 - z0), m, .008)


def coupler(x, s):
    """s: which way it looks"""
    box((x + s * .15, 0, .88), (.5, .20, .22), 'steel', .03); box((x + s * .50, .03, .88), (.26, .30, .30), 'steel', .06, seg=3); box((x + s * .62, -.11, .88), (.18, .12, .28), 'steel', .04, seg=3); cyl((x + s * .60, .10, .72), (x + s * .60, .10, 1.06), .035, 'steel', 12)
    tube([(x, .35, .85), (x + s * .25, .36, .62), (x + s * .55, .30, .52), (x + s * .75, .22, .66)], .032, 'rubber', .12, 9); tube([(x + s * .3, -.18, .98), (x + s * .3, -1.2, 1.0)], .014, 'steel')


def ladder(x, y, z0, z1, w=.40, along='x', m='steel', n=None, wall=0):
    """wall: how far to the wall behind it, for rungs that are bent back and fixed there"""
    n = n or int((z1 - z0) / .33)
    for i in range(n + 1): z = z0 + (z1 - z0) * i / n; a, b = ((x - w / 2, y, z), (x + w / 2, y, z)) if along == 'x' else ((x, y - w / 2, z), (x, y + w / 2, z)); c = Vector((0, -math.copysign(wall, y), 0) if along == 'x' else (-math.copysign(wall, x), 0, 0)); tube([Vector(a) + c, a, b, Vector(b) + c] if wall else [a, b], .012, m, .025, n=7)


def frame(L, m, w=1.35, z=1.02):
    for s in (1, -1): box((0, s * w, z), (L - .5, .07, .30), m, .012); box((0, s * .30, z - .06), (L - .3, .10, .34), 'steel', .01)
    box((0, 0, z + .10), (L - .5, 2 * w, .06), 'steel', .01)
    for s in (1, -1): box((s * (L / 2 - .28), 0, z), (.12, 2 * w + .1, .34), m, .012); coupler(s * (L / 2 - .35), s)
    for x in np.arange(-L / 2 + 2.4, L / 2 - 2.2, 1.6): box((x, 0, z - .05), (.09, 2 * w - .1, .24), 'steel', .008)
    cyl((-.9, .55, .72), (.5, .55, .72), .20, 'steel', 22, .05); cyl((1.0, -.5, .74), (1.5, -.5, .74), .15, 'steel', 20, .04); tube([(-L / 2 + .6, .15, .72), (L / 2 - .6, .15, .72)], .022, 'steel')


def bogie():
    grp('bogie')
    with at(4):
        for x in (.86, -.86):
            with part(1 if x > 0 else 2): cyl((x, -.98, .46), (x, .98, .46), .085, 'steel', 16)
            for s in (1, -1):
                with part(1 if x > 0 else 2): lathe([(.09, .12), (.17, .10), (.20, .05), (.36, .045), (.42, .07), (.455, .075), (.462, .0), (.500, -.02), (.505, -.045), (.40, -.05), (.20, -.03), (.10, -.06)], (x, s * .74, .46), (0, s, 0), 'bare', 56, cap=False)
                box((x, s * 1.02, .46), (.26, .22, .24), 'steel', .04, seg=3); lathe([(0, .06), (.08, .055), (.10, 0)], (x, s * 1.13, .46), (0, s, 0), 'steel', 16, cap=False)
        for s in (1, -1):
            P = poly([(-1.18, .36), (-1.18, .62), (-.80, .74), (-.40, .80), (.40, .80), (.80, .74), (1.18, .62), (1.18, .36), (1.02, .34), (.74, .34), (.40, .16), (-.40, .16), (-.74, .34), (-1.02, .34)], .05, [poly([(-.62, .60), (-.36, .66), (-.36, .36)], .03), poly([(.62, .60), (.36, .66), (.36, .36)], .03), rect(-.27, .26, .27, .68, .03)]); plate(list(np.array(P.exterior.coords)[:-1]), 'y', s * 1.10, .13, 'steel', .0, .015, list(map(Polygon, P.interiors))) if s > 0 else plate(list(np.array(P.exterior.coords)[:-1]), '-y', s * 1.10, .13, 'steel', .0, .015, list(map(Polygon, P.interiors)))
            for x in (-.15, 0, .15):
                for k, r in ((s * 1.0, .058),): tube([(x + r * math.cos(a), k + r * math.sin(a), .27 + .36 * a / (2 * math.pi * 5)) for a in np.linspace(0, 2 * math.pi * 5, 80)], .016, 'steel', 0, 7)
            for x in (.30, -.30): box((x, s * .74, .46), (.09, .10, .42), 'steel', .02, (0, x * 30, 0))
        box((0, 0, .62), (.42, 2.05, .20), 'steel', .03); lathe([(.22, 0), (.22, .16), (.16, .18), (0, .18)], (0, 0, .70), (0, 0, 1), 'steel', 28, cap=False)


def loco():
    grp('loco'); L = 17.4; frame(L, 'locoblue', 1.42, 1.18)
    with at(0):
        box((0, 0, 1.38), (15.6, 2.95, .05), 'steel', .01); box((-.4, 0, .70), (4.2, 2.5, .62), 'steel', .12, seg=3)
        # long hood behind the cab, short hood ahead of it
        def hood(x0, x1, w, h, m, e=.12): box(((x0 + x1) / 2, 0, 1.38 + h / 2), (x1 - x0, 2 * w, h), m, e, seg=4)
        hood(-7.55, 4.25, .86, 2.55, 'locoblue'); hood(6.35, 7.75, .86, 1.50, 'locoblue', .16)
        for s in (1, -1):
            for i in range(14): x = -6.9 + i * .79; z = 2.35; box((x, s * .866, z), (.70, .03, 1.55), 'locoblue', .010); box((x + .24, s * .888, z), (.03, .02, .16), 'steel', .005); [box((x - .30, s * .884, z + q), (.05, .02, .09), 'steel', .004) for q in (-.55, .55)]
            for i in range(16): box((-6.4 + 0 * i, s * .878, 3.24 + i * .032), (1.9, .035, .014), 'black', .003); box((2.6, s * .878, 3.24 + i * .032), (1.7, .035, .014), 'black', .003)
            box((-1.6, s * .869, 1.62), (11.8, .028, .20), 'locostripe', .006); box((7.05, s * .869, 1.62), (1.3, .028, .20), 'locostripe', .006)
            text('4417', .34, 'railmark', lambda u, v, s=s: (5.3 - s * u, s * 1.462, 2.02 + v)); text('ANSEL COAST LINE', .46, 'railmark', lambda u, v, s=s: (-1.4 - s * u, s * .8835, 2.55 + v))
        # cab
        box((5.3, 0, 1.88), (2.1, 2.90, 1.0), 'locoblue', .04); box((5.3, 0, 4.02), (2.35, 2.98, .12), 'roofgrey', .05, seg=3); dome(4.15, 6.48, 1.46, 4.06, .20, 'roofgrey', .2, .5)
        for x in (4.28, 6.32):
            for y in (1.39, .47, -.47, -1.39): box((x, y, 3.18), (.08, .13, 1.62), 'locoblue', .012)
        for s in (1, -1):
            for x in (4.28, 5.3, 6.32): box((x, s * 1.41, 3.18), (.13, .08, 1.62), 'locoblue', .012)
            box((5.3, s * 1.40, 3.86), (2.05, .07, .26), 'locoblue', .01); box((5.3, s * 1.47, 2.50), (1.2, .12, .06), 'vinyl', .02)
            for x in (4.79, 5.81): grp('trans'); box((x, s * 1.41, 3.06), (.90, .008, 1.34), 'glass', .001); grp('loco')
        for x in (4.28, 6.32):
            box((x, 0, 3.86), (.07, 2.8, .26), 'locoblue', .01)
            for y in (.93, 0, -.93): grp('trans'); box((x, y, 3.06), (.008, .80, 1.34), 'glass', .001); grp('loco')
        box((5.3, 0, 2.36), (2.0, 2.7, .03), 'busfloor_', .005); box((6.0, .75, 2.75), (.45, .8, .75), 'plastic', .04); seat(5.05, .80, 2.98, .5, .6, floor=2.38); box((5.75, .75, 3.15), (.02, .4, .1), 'screen', .003); tube([(5.8, .5, 3.13), (5.72, .42, 3.30)], .014, 'chrome')
        # headlights, number boards, horn, bell, exhaust, fans
        for x, s in ((6.45, 1),): box((x, 0, 3.74), (.16, .66, .30), 'black', .05, seg=3); [lamp((x + .085, y, 3.74), .105, 'lens', .05) for y in (.17, -.17)]
        for y in (.82, -.82): box((6.44, y, 3.80), (.10, .56, .22), 'railmark', .02); text('4417', .17, 'markdark', lambda u, v, y=y: (6.492, y + u, 3.80 + v)); lamp((7.78, y * .75, 1.95), .075, 'lens', .04)
        lamp((7.78, 0, 2.55), .06, 'lampred', .03)
        for i, y in enumerate((-.16, 0, .16)): lathe([(.018, 0), (.022, .22), (.05, .30), (.085, .34)], (5.4, y, 4.40), (1, 0, .05), 'chrome', 16, cap=False); box((5.5, 0, 4.33), (.10, .42, .05), 'steel', .01)
        for x in (-1.4, .3): box((x, 0, 4.0), (.70, .42, .20), 'steel', .04); box((x, 0, 4.105), (.56, .28, .02), 'black', .004)
        for x in (-6.6, -5.3, 2.4): lathe([(.52, 0), (.56, .03), (.56, .16), (.50, .18), (.48, .10), (0, .10)], (x, 0, 3.92), (0, 0, 1), 'steel', 40, cap=False); [box((x, 0, 4.09), (1.0, .02, .02), 'steel', .004, (0, 0, a)) for a in range(0, 180, 30)]
        # walkways: rails and posts; steps; snow plough
        for s in (1, -1):
            P = [(-8.0, s * 1.40, 2.42), (4.05, s * 1.40, 2.42)]; tube(P, .02, 'locostripe', n=9)
            for x in np.linspace(-7.9, 3.9, 9): tube([(x, s * 1.40, 1.4), (x, s * 1.40, 2.42)], .017, 'locostripe', n=8)
            for x0, q in ((8.05, 1), (-8.05, -1)):
                for i in range(4): box((x0 - q * .12, s * 1.26, .42 + i * .30), (.26, .46, .035), 'steel', .006)
                for d in (-.235, .235): box((x0 - q * .12, s * 1.26 + d, .87), (.26, .018, 1.0), 'steel', .004)
                tube([(x0 + q * .02, s * 1.46, .5), (x0 + q * .02, s * 1.46, 2.42), (x0 + q * .02, s * .70, 2.42), (x0 + q * .02, s * .70, 1.4)], .02, 'locostripe', .05, 9)
        o = [(-1.45, .16), (1.45, .16), (1.45, .98), (-1.45, .98)]; panel(poly(o, .05), lambda y, z: (8.42 + .50 * (1 - abs(y) / 1.45) * (1.1 - z) + .10, y, z), .03, 'locostripe', .008, .1); box((8.3, 0, .6), (.25, 2.0, .5), 'steel', .02)
        for i in range(9): y = -1.3 + i * .325; box((8.60 + .50 * (1 - abs(y) / 1.45) * .5, y, .57), (.03, .11, .80), 'markdark', .004, (0, 0, 0)) if False else None


def coalcar():
    grp('coalcar'); frame(13.4, 'hopper', 1.42, 1.06)
    with at(0):
        pass
    old = set(bpy.data.objects)
    for s in (1, -1):
        plate([(-6.2, 1.25), (6.2, 1.25), (6.2, 3.35), (-6.2, 3.35)], 'y' if s > 0 else '-y', s * 1.48, .03, 'hopper', .01, .005); ribbed(-6.15, 6.15, 1.22, 3.35, s * 1.48, 'hopper', 1.23, .10, .09); box((0, s * 1.52, 3.36), (12.5, .14, .12), 'hopper', .02); box((0, s * 1.52, 1.28), (12.5, .12, .14), 'hopper', .02)
        text('A C L', .40, 'railmark', lambda u, v, s=s: (-3.075 - s * u, s * 1.4835, 2.5 + v)); text('70338', .30, 'railmark', lambda u, v, s=s: (-3.075 - s * u, s * 1.4835, 2.0 + v)); text('LD LMT 164300 LB', .11, 'railmark', lambda u, v, s=s: (3.1 - s * u, s * 1.4835, 1.7 + v))
        for q in (1, -1): plate([(-1.46, 1.25), (1.46, 1.25), (1.46, 3.35), (-1.46, 3.35)], 'x' if q > 0 else '-x', q * 6.2, .03, 'hopper', .01, .005) if s > 0 else None; ladder(q * 5.9, s * 1.62, .8, 3.3)
    for x in (-3.2, 0, 3.2):
        for s in (1, -1): box((x, s * .62, .78), (1.7, .06, .70), 'hopper', .01, (s * 38, 0, 0))
    n, k = 120, 30; V = []
    for i in range(n):
        for j in range(k): x, y = -6.15 + 12.3 * i / (n - 1), -1.42 + 2.84 * j / (k - 1); h = .42 * (1 - (y / 1.42) ** 2) * (.72 + .28 * math.cos(x * 1.55)) * min(1, (6.2 - abs(x)) / .8); V.append((x, y, 3.08 + h + .07 * noise3((x, y, 0), 5, 1) + .045 * noise3((x, y, 0), 13, 2)))
    add(V, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)], 'coal', smooth=False)
    for o in bpy.data.objects:
        if o not in old: o.data.transform(Matrix.Translation((0, 10, 0)))


def tank():
    """a tank car: people can fill their cans from the valve under it"""
    R, Z, H = 1.40, 2.56, 6.0
    with at(5):
        grp('tank'); frame(13.4, 'tankblack', 1.30, 1.02); lathe([(0, -H - .42), (.5, -H - .39), (.95, -H - .28), (1.25, -H - .12), (R, -H + .10), (R, H - .10), (1.25, H + .12), (.95, H + .28), (.5, H + .39), (0, H + .42)], (0, 0, Z), (1, 0, 0), 'tankblack', 96, cap=False)
        for x in (-3.9, 0, 3.9): lathe([(R, -.06), (R + .014, -.055), (R + .014, .055), (R, .06)], (x, 0, Z), (1, 0, 0), 'tankblack', 96, cap=False)
        for x in (-4.3, 4.3): plate([(-1.25, 1.12), (1.25, 1.12), (1.18, 1.95), (.75, 1.45), (0, 1.22), (-.75, 1.45), (-1.18, 1.95)], 'x', x, .16, 'tankblack', .02, .008)
        lathe([(.55, 0), (.55, .42), (.62, .42), (.62, .48), (.40, .56), (0, .60)], (0, 0, Z + R - .06), (0, 0, 1), 'tankblack', 48, cap=False); [lathe([(.022, 0), (.022, .05), (0, .055)], (.585 * math.cos(a), .585 * math.sin(a), Z + R + .42), (0, 0, 1), 'steel', 8, cap=False) for a in np.arange(12) * math.pi / 6]
        for s in (1, -1):
            box((0, s * .98, Z + 1.16), (2.6, .42, .03), 'steel', .006); [tube([(x, s * 1.17, Z + 1.16), (x, s * 1.17, Z + 2.0)], .016, 'locostripe', n=7) for x in (-1.25, 0, 1.25)]; tube([(-1.25, s * 1.17, Z + 2.0), (1.25, s * 1.17, Z + 2.0)], .018, 'locostripe', n=8); [tube([(x, s * .80, Z + 1.15), (x, s * 1.02, Z + .96)], .02, 'steel', n=6) for x in (-1.1, 1.1)]
            ladder(1.0, s * 1.50, .85, Z + 1.14, m='steel'); tube([(-6.4, s * 1.36, 1.62), (6.4, s * 1.36, 1.62)], .018, 'locostripe', n=8); [tube([(x, s * 1.36, 1.05), (x, s * 1.36, 1.62)], .016, 'locostripe', n=7) for x in (-6.3, -5.1, 5.1, 6.3)]
            on = lambda x, v, s=s: (x, s * (R + .0035) * math.cos(v / R), Z + (R + .0035) * math.sin(v / R))
            text('A C L', .42, 'railmark', lambda u, v, s=s: on(-2.0 - s * u, .34 + v)); text('20117', .28, 'railmark', lambda u, v, s=s: on(-2.0 - s * u, -.12 + v)); text('GASOLINE', .36, 'railmark', lambda u, v, s=s: on(2.5 - s * u, .30 + v)); text('FLAMMABLE   KEEP FIRE AWAY', .11, 'locostripe', lambda u, v, s=s: on(2.5 - s * u, -.05 + v))
            box((-.35, s * 1.12, .62), (.10, .10, .12), 'steel', .01); tube([(0, 0, 1.16), (0, 0, .80), (-.35, s * .30, .62), (-.35, s * 1.14, .62), (-.35, s * 1.24, .50)], .045, 'steel', .12, 12); lathe([(.09, -.006), (.105, 0), (.09, .006)], (-.35, s * 1.12, .75), (0, 0, 1), 'markred', 24); tube([(-.35, s * 1.12, .66), (-.35, s * 1.12, .75)], .010, 'steel'); [tube([(-.35 - .1 * math.cos(a), s * 1.12 - .1 * math.sin(a), .75), (-.35 + .1 * math.cos(a), s * 1.12 + .1 * math.sin(a), .75)], .007, 'markred', n=5) for a in (0, 1.57)]


def body_(L, m, w, z0, z1, wins, door, sill=None):
    """the two sides of a mail or passenger car. wins and door: (x0, x1, z0, z1)"""
    for s in (1, -1):
        H = [rect(-b if s > 0 else a, c, -a if s > 0 else b, d, .06) for a, b, c, d in wins]; D = [rect(-b if s > 0 else a, c, -a if s > 0 else b, d, .03) for a, b, c, d in door]; O = rect(-L / 2, z0, L / 2, z1, .02); f = lambda off=0, s=s: (lambda u, v: (-s * u, s * (w + off), v))
        for h in H + D: O = O.difference(h)
        panel(O, f(), .05, m, .006, .4)
        for h in H: pane(h, lambda off, f=f: f(off), w=.025, body=GROUP[0]); x0, _, x1, _ = h.bounds; box((-s * (x0 + x1) / 2, s * (w + .02), h.bounds[1] - .035), (x1 - x0 + .10, .06, .035), m, .008)


def roof_(L, w, z, h, m='roofgrey'):
    n = 26; V = []; X = [-L / 2 - .12, -L / 2 - .12, L / 2 + .12, L / 2 + .12]
    pr = [((w + .06) * math.cos(a), z + h * math.sin(a) ** .8) for a in np.linspace(0, math.pi, n)]; V = [(x, y, q) for x in (-L / 2 - .12, L / 2 + .12) for y, q in pr]; add(V, [(j, n + j, n + j + 1, j + 1) for j in range(n - 1)] + [list(range(n)), [n + j for j in range(n)]], m)
    for x in np.arange(-L / 2 + .6, L / 2, 1.2): tube([(x, y * 1.004, q + .008) for y, q in pr], .012, m, 0, 5)


def mail():
    grp('mail'); L = 18.4; frame(L, 'mailred', 1.40, 1.10); old = set(bpy.data.objects); w = 1.45; d = [(-3.3, -1.3, 1.28, 3.45), (2.6, 4.6, 1.28, 3.45)]
    body_(17.6, 'mailred', w, 1.2, 3.75, [(-7.6, -6.7, 2.5, 3.2), (-5.9, -5.0, 2.5, 3.2), (.2, 1.1, 2.5, 3.2), (6.2, 7.1, 2.5, 3.2)], d); roof_(17.6, w, 3.73, .62)
    for s in (1, -1):
        for k_, (a, b, c, e) in enumerate(d):
            op = 1.15 if (s > 0 and k_ == 0) else 0; box(((a + b) / 2 + op, s * (w + .05), (c + e) / 2), (b - a + .12, .06, e - c + .04), 'mailred', .012); [box(((a + b) / 2 + op, s * (w + .085), c + .3 + i * .5), (b - a, .03, .06), 'mailred', .008) for i in range(5)]; box((a + op + .16, s * (w + .10), 2.2), (.05, .05, .34), 'steel', .01); box(((a + b) / 2 + .55, s * (w + .10), e + .08), (b - a + 1.4, .07, .06), 'steel', .01); box(((a + b) / 2 + .55, s * (w + .10), c - .06), (b - a + 1.4, .07, .06), 'steel', .01)
        text('RAILWAY MAIL', .29, 'railmark', lambda u, v, s=s: (1.28 - s * u, s * (w + .0035), 1.95 + v)); text('ANSEL COAST LINE', .20, 'railmark', lambda u, v, s=s: (1.2 - s * u, s * (w + .0035), 3.52 + v)); text('108', .28, 'railmark', lambda u, v, s=s: (7.9 - s * u, s * (w + .0035), 1.6 + v))
        for x in np.arange(-8.6, 8.7, .1): lathe([(0, .008), (.010, .006), (.014, 0)], (x, s * w, 1.26), (0, s, 0), 'mailred', 6, cap=False) if int(x * 10) % 2 == 0 else None
        for q in (1, -1):
            if s > 0: plate([(-w, 1.2), (w, 1.2), (w, 3.75), (-w, 3.75)], 'x' if q > 0 else '-x', q * 8.8, .05, 'mailred', .01, .006); box((q * 8.83, 0, 2.3), (.06, .85, 2.0), 'mailred', .02); box((q * 8.87, 0, 2.75), (.01, .5, .6), 'black', .003); lamp((q * 8.86, 1.1, 3.3), .07, 'lampred', .04) if q < 0 else None
            ladder(q * 8.4, s * 1.60, .9, 3.6)
    box((0, 0, 1.28), (17.4, 2.8, .05), 'woodraw', .005); r = np.random.default_rng(3)          # sacks seen through the open door
    for i in range(16): cushion((-3.0 + r.uniform(-1.4, 2.0), r.uniform(-1.0, 1.0), 1.45 + .24 * (i // 6)), (.85, .5, .34), (r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(0, 180)), 'canvas', tufts=1)
    for y in (-1.1,): [box((x, y, 1.9), (1.0, .45, 1.2), 'woodraw', .01) for x in (0, 1.1, -4.6)]
    for x in (-5, 0, 5): lathe([(.16, 0), (.16, .18), (.26, .20), (.26, .24), (0, .32)], (x, 0, 4.30), (0, 0, 1), 'roofgrey', 20, cap=False)
    for o in bpy.data.objects:
        if o not in old: o.data.transform(Matrix.Translation((0, 20, 0)))


def coach():
    grp('coach'); L = 21.6; frame(L, 'coachgreen', 1.40, 1.10); old = set(bpy.data.objects); w = 1.46; W = [(-8.35 + i * 1.29, -8.35 + i * 1.29 + 1.0, 2.05, 2.95) for i in range(13)]; D = [(-10.1, -9.25, 1.3, 3.35), (9.25, 10.1, 1.3, 3.35)]
    body_(20.8, 'coachgreen', w, 1.2, 3.62, W, D); roof_(20.8, w, 3.60, .66)
    for s in (1, -1):
        for a, b, c, e in D: o = rect(-b if s > 0 else a, c, -a if s > 0 else b, e, .03); wi = rect(o.bounds[0] + .16, 2.2, o.bounds[2] - .16, 3.1, .05); f = lambda off, s=s: (lambda u, v: (-s * u, s * (w - .03 + off), v)); panel(o.buffer(-.006).difference(wi), f(0), .05, 'coachgreen', .008, .3); pane(wi, f, body='coach'); [box(((a + b) / 2, s * (w - .05 + i * .11), 1.1 - i * .28), (.85, .26, .04), 'steel', .008) for i in range(3)]; [tube([(q, s * (w + .03), 1.5), (q, s * (w + .08), 1.55), (q, s * (w + .08), 2.6), (q, s * (w + .03), 2.65)], .014, 'chrome', .03, 8) for q in (a - .07, b + .07)]
        box((0, s * (w + .012), 1.92), (20.7, .03, .05), 'railmark', .008); box((0, s * (w + .012), 3.18), (20.7, .03, .05), 'railmark', .008); text('ANSEL COAST LINE', .30, 'railmark', lambda u, v, s=s: (0 - s * u, s * (w + .0035), 3.40 + v)); text('SEA VIEW', .24, 'railmark', lambda u, v, s=s: (0 - s * u, s * (w + .0035), 1.60 + v))
    for q in (1, -1):
        plate([(-w, 1.2), (w, 1.2), (w, 3.62), (-w, 3.62)], 'x' if q > 0 else '-x', q * 10.4, .05, 'coachgreen', .01, .006, [rect(-.36, 1.35, .36, 3.2, .04)] if False else ()); box((q * 10.46, 0, 2.3), (.10, 1.0, 2.1), 'rubber', .03); box((q * 10.52, 0, 2.3), (.04, .80, 1.9), 'black', .01); lamp((q * 10.45, 1.05, 3.2), .08, 'lampred', .05); lamp((q * 10.45, -1.05, 3.2), .08, 'lampred', .05)
        box((q * 9.1, 0, 2.4), (.05, 2.8, 2.35), 'coachwall', .008) if False else None
    # inside: floor, lined walls and ceiling, seats in rows, lamps, racks
    box((0, 0, 1.26), (20.6, 2.8, .06), 'carpet', .005); 
    for s in (1, -1): box((0, s * (w - .07), 1.68), (20.4, .02, .72), 'coachwall', .004); box((0, s * (w - .07), 3.30), (20.4, .02, .66), 'coachwall', .004); tube([(-9, s * 1.0, 3.08), (9, s * 1.0, 3.08)], .015, 'chrome', n=8); tube([(-9, s * 1.18, 3.05), (9, s * 1.18, 3.05)], .010, 'chrome', n=7); [box((-7.78 + i * 1.29 + .65, s * (w - .065), 2.5), (.29, .02, .95), 'coachwall', .004) for i in range(-1, 13)]
    pr = [((w - .05) * math.cos(a), 3.56 + .56 * math.sin(a) ** .8) for a in np.linspace(0, math.pi, 20)]; add([(x, y, z) for x in (-10.3, 10.3) for y, z in pr], [(j + 1, 20 + j + 1, 20 + j, j) for j in range(19)], 'coachwall', fix=False)
    for i in range(12):
        x = -7.4 + i * 1.29
        for s in (1, -1):
            y = s * .86; cushion((x, y, 1.72), (.52, 1.02, .16), (0, -4, 0), 'seatred', tufts=2); cushion((x - .30, y, 2.10), (.74, 1.02, .13), (0, 79, 0), 'seatred', tufts=2); box((x - .02, y, 1.48), (.42, .92, .36), 'steel', .02); box((x - .1, s * .36, 1.92), (.44, .06, .06), 'wood', .02)
    for x in np.arange(-8, 8.1, 2.0): lathe([(.13, .10), (.14, .06), (.10, 0)], (x, 0, 4.02), (0, 0, 1), 'chrome', 22, cap=False); grp('trans'); lathe([(0, -.09), (.08, -.07), (.12, 0), (.12, .05)], (x, 0, 4.0), (0, 0, 1), 'lamplit', 20, cap=False); grp('coach')
    # the stove that the porter feeds: his coal box beside it, its pipe through the roof
    lathe([(.24, 0), (.27, .03), (.25, .10), (.27, .16), (.29, .40), (.27, .66), (.30, .70), (.30, .74), (.10, .80), (0, .80)], (-8.62, -.98, 1.33), (0, 0, 1), 'steel', 36, cap=False); cyl((-8.62, -.98, 2.10), (-8.62, -.98, 4.62), .07, 'steel', 20, .004); lathe([(.17, 0), (.10, .06), (0, .08)], (-8.62, -.98, 4.70), (0, 0, 1), 'steel', 22, cap=False); [cyl((-8.62 + a, -.98 + b, 4.58), (-8.62 + a, -.98 + b, 4.72), .008, 'steel', 6) for a, b in ((.06, 0), (-.06, 0), (0, .06), (0, -.06))]; box((-8.36, -.98, 1.68), (.03, .20, .18), 'steel', .008)
    [box((-8.62 + a, .98 + b, 1.47), s_, 'hopper', .006) for a, b, s_ in ((.24, 0, (.03, .5, .36)), (-.24, 0, (.03, .5, .36)), (0, .25, (.5, .03, .36)), (0, -.25, (.5, .03, .36)))]; r_ = np.random.default_rng(5); [box((-8.62 + r_.uniform(-.17, .17), .98 + r_.uniform(-.17, .17), 1.52 + r_.uniform(0, .10)), tuple(r_.uniform(.06, .12, 3)), 'coal', .012, tuple(r_.uniform(0, 90, 3))) for i in range(40)]
    # a coat left on a seat, a hat on another; nobody
    cushion((-2.0, .7, 1.86), (.40, .55, .12), (6, 5, 30), 'blanket', tufts=1); lathe([(.17, 0), (.18, .01), (.10, .03), (.095, .11), (.06, .13), (0, .125)], (1.95, -.8, 1.83), (0, 0, 1), 'hat_', 28, cap=False)
    for x in np.arange(-8, 8.1, 4): lathe([(.20, 0), (.20, .16), (.30, .19), (.28, .24), (0, .30)], (x, 0, 4.22), (0, 0, 1), 'roofgrey', 22, cap=False)
    for o in bpy.data.objects:
        if o not in old: o.data.transform(Matrix.Translation((0, 30, 0)))


weather.TABLE['hat_'] = ((.020, .018, .017), .95, 0, 0, 0, 0, 0, .5); weather.TABLE['busfloor_'] = ((.030, .030, .032), .8, 0, 0, 0, 0, .5, .5)


def snow():
    for k, g, (x0, x1, w) in ((0, 'loco', (-7.4, 4.1, .74)), (1, 'coalcar', (-6.0, 6.0, 1.35)), (2, 'mail', (-8.7, 8.7, 1.15)), (3, 'coach', (-10.2, 10.2, 1.15)), (5, 'tank', (-5.8, 5.8, .62))):
        top = onto(g); grp('snow_' + g if g != 'coalcar' else 'snow_coal')
        for i in range(3): a, b = x0 + (x1 - x0) * i / 3, x0 + (x1 - x0) * (i + 1) / 3; drift(rough(rect(a - .05, k * 10 - w, b + .05, k * 10 + w, .15), .16, 1.2, i + k), top, h=.12 if g != 'coalcar' else .07, seed=i + 5 * k, edge=.25, step=.11)
        if g == 'loco': drift(rect(6.78, -.70, 7.66, .70, .1), top, h=.09, seed=9, edge=.15, step=.05); [drift(rect(-7.5, s * 1.15 - .22, 3.8, s * 1.15 + .22, .05), lambda x, y: (x, y, 1.405), h=.10, seed=11, edge=.12, step=.09) for s in (1, -1)]; drift(rect(4.3, -1.3, 6.35, 1.3, .1), top, h=.10, seed=13, edge=.2, step=.08)
        z = {'loco': 1.03, 'coalcar': .92, 'mail': .95, 'coach': .95, 'tank': .87}[g]; icicles([((x0, k * 10 + s * 1.40, z), (x1 - x0, 0, 0), 14, 1.1) for s in (1, -1)]); [o.__setitem__('group', 'snow_' + g if g != 'coalcar' else 'snow_coal') for o in bpy.data.objects if o['group'] == 'snow']


if __name__ == '__main__':
    reset(); loco(); old = set(bpy.data.objects); coalcar(); fix = [o for o in bpy.data.objects if o not in old]; frames = [o for o in fix if abs(np.mean([v.co.y for v in o.data.vertices])) < 5]; [o.data.transform(Matrix.Translation((0, 10, 0))) for o in frames]
    for f, k in ((mail, 2), (coach, 3)):
        old = set(bpy.data.objects); f(); [o.data.transform(Matrix.Translation((0, 10 * k, 0))) for o in bpy.data.objects if o not in old and abs(np.mean([v.co.y for v in o.data.vertices])) < 5]
    bogie(); tank(); snow()
    # bogies under every car, only for the pictures
    finish('train')
