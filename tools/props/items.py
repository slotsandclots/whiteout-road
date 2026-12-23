"""Things the events talk about."""
from supplies import *

# ------------------------------------------------------------------ asked for by the new stops
@prop('SM_Can_String', 1024, cam=(12, 16), tag='can_string', fit=.80)
def can_string():
    """empty tins on a cord across a doorway, so that somebody hears who comes. 160 cm wide along y, its ends at z 0, hanging down"""
    twist('twine', (186, 160, 112), (120, 96, 60)); W = 160; sag = lambda y: -13 * (1 - (2 * y / W) ** 2); rope([(0, y, sag(y)) for y in np.linspace(-W / 2, W / 2, 60)], .22, 'twine', 0, 7); r = np.random.default_rng(5); K = ['beans', 'soup', 'peach', 'beans', 'soup', 'peach', 'beans', 'peach', 'soup']
    for i, k in enumerate(K):
        y = -66 + i * 16.5 + r.uniform(-2, 2); d = r.uniform(3, 8); L = tin(k, dent=1.4, seed=20 + i, ring=False)
        with made() as X: lathe([(0, 0), (3.5, 0)], (0, 0, 10.75), (0, 0, 1), 'blackhole', 30, cap=False); lathe([(.35, .01), (.55, .03), (.6, 0)], (0, 0, .23), (0, 0, -1), 'greasy', 12, cap=False)
        L += X; lay(L, (0, 0, -11), (180, 0, 0)) if False else (lay(L, rot=(180, 0, 0)), lay(L, (0, 0, 0))); lay(L, (0, 0, -d), (r.uniform(-14, 14), r.uniform(-12, 12), r.uniform(-60, 60))); lay(L, (0, y, sag(y))); rope([(0, y, sag(y)), (0, y, sag(y) - d - .5)], .18, 'twine', 0, 6)
        tube([(.4 * cos(a), y + .3 * sin(a) * 1.4, sag(y) + .35 * sin(a)) for a in np.linspace(0, T, 11)], .15, 'twine', 0, 5)


stuff('twine', (.35, .26, .15), .95, image='twine', clip=False, dirt=.6)
stuff('clockwood', (.105, .045, .018), .38, grain=('wood_z', 2, .3), edge=((.24, .13, .06), .6, .5, 0), dirt=.6, scratch=.4); stuff('clockwhite', (.58, .56, .48), .5, edge=((.3, .29, .26), .5, .6, .4), dirt=.55, scratch=.4, spots=((.16, .08, .03), .2)); stuff('dialA', (.6, .57, .47), .6, image='dialA', dirt=.45, var=.12); stuff('dialB', (.6, .6, .57), .6, image='dialB', dirt=.4, var=.08); stuff('hand', (.012, .012, .013), .4, dirt=.1); stuff('handred', (.40, .015, .012), .4, dirt=.1); stuff('gold', (.55, .36, .11), .3, 1, dirt=.6)


def dial(name, roman, tint):
    im, p = paint(name, 1024, 1024, tint); ink = (28, 24, 22)
    for i in range(60): a = i * T / 60; r0 = 448 if i % 5 else 430; p.line([(512 + r0 * sin(a), 512 - r0 * cos(a)), (512 + 472 * sin(a), 512 - 472 * cos(a))], fill=ink, width=5 if i % 5 else 14)
    for i in range(12): a = (i + 1) * T / 12; middle(p, (512 + 352 * sin(a), 512 - 352 * cos(a)), ('I II III IV V VI VII VIII IX X XI XII'.split() if roman else [str(k + 1) for k in range(12)])[i], font('serif' if roman else 'sans', 96 if roman else 118), ink)
    middle(p, (512, 330), 'Ansel & Sons' if roman else 'STANDARD', font('serif' if roman else 'sans', 40 if roman else 34), ink); done(name, im)


def hands(R, h, m, x, long_=.80, w=1.0):
    for ang, L, wd in ((360 * (h % 12 + m / 60) / 12, .50, .62 * w), (6 * m, long_, .42 * w)):
        o = extrude([(-wd / 2, -R * .14), (wd / 2, -R * .14), (wd * .36, R * L * .9), (0, R * L), (-wd * .36, R * L * .9)], .12, 'hand', .02, .05, axis='x', at=x); lay(o, rot=(ang, 0, 0)); x -= .22
    lathe([(0, .5), (.45, .45), (.5, 0)], (x + .3, 0, 0), (-1, 0, 0), 'hand', 18, cap=False)


@prop('SM_Clock_Office', 1024, cam=(24, 8), tag='clock', fit=.9)
def clock_office():
    """a round office clock for a wall: its back is at x 0, it looks to -X. Stopped at ten to three"""
    dial('dialB', False, (216, 214, 202)); lathe([(0, 0), (15.2, 0), (15.6, .4), (15.6, 3.6), (15.0, 4.3), (14.2, 4.4), (13.8, 3.9), (13.8, 3.2)], (0, 0, 0), (-1, 0, 0), 'clockwhite', 96, cap=False); sheet(lambda s, t: (-3.25, 13.9 - 27.8 * s, -13.9 + 27.8 * t), 'dialB'); trim_round(13.85); hands(13.8, 2, 50, -3.5); lathe([(13.8, 4.0), (10, 4.35), (5, 4.6), (0, 4.65)], (0, 0, 0), (-1, 0, 0), 'glass', 64, cap=False)


def trim_round(r):
    """cuts the last sheet to a disc"""
    o = bpy.data.objects[-1]; o = max((q for q in bpy.data.objects if len(q.data.polygons) == 1), key=lambda q: q.data.polygons[0].area); c = o.data.vertices[0].co.copy(); x = c.x; m = o.data.materials[0].name; bpy.data.objects.remove(o); n = 72; V = [(x, 0, 0)] + [(x, -r * cos(i * T / n), r * sin(i * T / n)) for i in range(n)]; skin(V, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], [(.5 - y / (2 * r) * 1.0, .5 + z / (2 * r)) for _, y, z in V], m)


@prop('SM_Clock_Wood', 1024, cam=(26, 8), tag='clock', fit=.9)
def clock_wood():
    """an old wooden wall clock with a pendulum. Back at x 0"""
    dial('dialA', True, (212, 200, 164)); box((-4.5, 0, -8), (9, 26, 50), 'clockwood', .5); box((-9.3, 0, -23.5), (.8, 17, 15), 'blackhole', .05)
    for y in (-1, 1): box((-9.4, y * 9.4, -23.5), (1.2, 2.2, 19), 'clockwood', .4)
    for z in (-14.9, -32.0): box((-9.4, 0, z), (1.2, 20.8, 2.2), 'clockwood', .4)
    lathe([(11.2, 0), (13.2, 0), (13.4, .6), (12.8, 1.5), (11.8, 1.9), (11.0, 1.2), (10.8, .2)], (-9, 0, 2.5), (-1, 0, 0), 'clockwood', 72, cap=False); sheet(lambda s, t: (-9.25, 11 - 22 * s, -11 + 22 * t), 'dialA'); trim_round(11.05); D = [bpy.data.objects[-1]]; D = [o for o in bpy.data.objects if o.data.materials[0].name == 'dialA']
    with made() as H: hands(11, 2, 50, -9.55)
    lay(D + H, (0, 0, 2.5)); extrude([(-15, 18), (15, 18), (13, 21.5), (4, 23), (0, 27), (-4, 23), (-13, 21.5)], 8, 'clockwood', .5, .4, axis='x', at=-4.8); box((-5, 0, 17.4), (12, 30, 1.6), 'clockwood', .4); box((-5, 0, -34), (11.5, 29, 2), 'clockwood', .5); extrude([(-11, -35), (11, -35), (6, -39), (0, -42), (-6, -39)], 7, 'clockwood', .5, .4, axis='x', at=-4.5)
    cyl((-9.9, 1.0, -10), (-9.9, 2.6, -25), .16, 'gold', 8, .02); lathe([(0, .45), (2.2, .35), (2.6, .1), (2.6, -.1)], (-10, 2.75, -26.4), (-1, 0, 0), 'gold', 40, cap=False)


stuff('frameblack', (.030, .020, .015), .4, grain=('wood_y', 3, .2), edge=((.30, .20, .10), .7, .6, 0), dirt=.6, scratch=.4); stuff('framegold', (.42, .27, .08), .4, .8, edge=((.12, .04, .02), .6, .7, 0), dirt=.7); stuff('oldphoto', (.4, .38, .34), .35, image='oldphotos', dirt=.3, var=.1); stuff('backing', (.22, .14, .07), .95, grain=('cast', 6, .1), dirt=.4)


@prop('SM_Framed_Photos', 1024, cam=(20, 12), tag='photos', fit=.9)
def framed():
    """three framed family photographs for a wall or a shelf. Everybody in them has their back to you"""
    from PIL import Image, ImageDraw, ImageFilter
    im, p = paint('oldphotos', 1536, 512, (190, 182, 160)); r = np.random.default_rng(2)
    for k in range(3):
        a = Image.new('RGB', (1024, 1024), (188, 182, 168)); q = ImageDraw.Draw(a); hz = (520, 470, 600)[k]; q.rectangle([0, hz, 1024, 1024], fill=(212, 208, 196))
        if k == 0: q.polygon([(560, hz), (560, 330), (700, 210), (840, 330), (840, hz)], fill=(104, 96, 84)); q.polygon([(530, 340), (700, 190), (870, 340)], fill=(60, 56, 52)); [figure(q, x, 900, h, (46, 42, 40)) for x, h in ((280, 460), (430, 420), (540, 290), (170, 240))]
        if k == 1: q.rectangle([0, hz - 6, 1024, hz + 40], fill=(92, 92, 88)); figure(q, 520, 960, 640, (40, 38, 38))
        if k == 2: [q.polygon([(x, hz - h), (x - h * .22, hz), (x + h * .22, hz)], fill=(80, 82, 76)) for x, h in ((80, 380), (230, 300), (900, 420), (760, 280), (990, 300))]; [figure(q, 330 + i * 90, 880 - (i % 2) * 30, 330 + 40 * (i % 3), (50, 46, 42)) for i in range(5)]
        n = np.asarray(a.filter(ImageFilter.GaussianBlur(4)).resize((512, 512))).astype(float) * (.95, .82, .62) + r.normal(0, 6, (512, 512, 1)) + (12, 6, 0); im.paste(Image.fromarray(np.clip(n, 0, 255).astype('uint8')), (k * 512, 0))
    done('oldphotos', im)
    for k, (y, z, w, h, m) in enumerate(((-13, 1, 20, 26, 'frameblack'), (11.5, 5.5, 17, 17, 'framegold'), (10.5, -12.5, 24, 14, 'frameblack'))):
        c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; O = Polygon(c); extrude(affinity.translate(O.buffer(1.4, join_style=2).difference(O.buffer(-.5, join_style=2)), -y, z), 1.8, m, .35, axis='x', at=-1.0); q = h / w
        u0 = k / 3; ar = min(1, w / h); br = min(1, h / w); sheet(lambda s, t: (-1.1, y + w / 2 - w * s, z - h / 2 + h * t), 'oldphoto', u=(u0 + (1 - ar) / 6, u0 + (1 + ar) / 6), v=((1 - br) / 2, (1 + br) / 2)); box((-.5, y, z), (.6, w, h), 'backing', .05); box((-1.4, y, z), (.08, w, h), 'glass', .01)


stuff('radiowood', (.13, .058, .022), .32, grain=('wood_y', 2.2, .22), edge=((.28, .16, .08), .6, .5, 0), dirt=.55, scratch=.45); stuff('grillcloth', (.24, .19, .11), .95, grain=('weave', 4, .8), dirt=.7); stuff('radiodial', (.7, .5, .25), .3, image='radiodial', dirt=.2); stuff('cream', (.50, .44, .31), .4, dirt=.6, scratch=.4); stuff('needlered', (.55, .03, .02), .4)


@prop('SM_Table_Radio', 1024, cam=(28, 16), tag='radio', fit=.9)
def table_radio():
    """an old table radio, its dial lit"""
    im, p = paint('radiodial', 1024, 256, (226, 176, 92)); f = font('sans', 44)
    for i, s in enumerate(('55', '60', '70', '80', '100', '120', '140', '160')): x = 70 + i * 126; middle(p, (x, 74), s, f, (50, 24, 10)); [p.line([(x + j * 25, 116), (x + j * 25, 150 if j else 166)], fill=(50, 24, 10), width=4) for j in range(5)]
    middle(p, (512, 212), 'WINTERTONE', font('rye', 50), (70, 28, 14)); done('radiodial', im); W, H, D = 34, 21, 16
    extrude([(-W / 2, 1), (W / 2, 1), (W / 2, H - 2), (W / 2 - 4, H + 1), (-W / 2 + 4, H + 1), (-W / 2, H - 2)], D, 'radiowood', .7, 1.6, axis='x', at=0)
    X = -D / 2; panel(rect(-14.2, 7.6, 3.6, 18.4, 1.2), lambda u, v: (X - .05, -u, v), .3, 'grillcloth', .1, 1.0, back=False)
    for i in range(7): box((X - .35, 12.6 - i * 2.45, 13), (.7, .7, 11.0), 'radiowood', .25)
    panel(rect(-14.6, 7.2, 4.0, 18.8, 1.4).difference(rect(-13.8, 8.0, 3.2, 18.0, 1.0)), lambda u, v: (X - .5, -u, v), .6, 'gold', .15, 1.0)
    sheet(lambda s, t: (X - .12, -5.2 - 9.8 * s, 12.6 + 4.6 * t), 'radiodial'); box((X - .06, -10.1, 14.9), (.10, 10.0, 4.8), 'bulb', .02) if False else None; panel(rect(4.6, 11.8, 15.6, 18.0, .7).difference(rect(5.3, 12.6, 14.9, 17.2, .3)), lambda u, v: (X - .6, -u, v), .7, 'gold', .15, 1.0); box((X - .35, -8.6, 14.9), (.10, .14, 4.4), 'needlered', .02); box((X - .5, -10.1, 14.9), (.10, 9.9, 4.8), 'glass', .02); box((X - .2, -10.1, 12.75), (.12, 9.2, .22), 'bulb', .03)
    for y in (-6.6, -13.6): lathe([(2.1, 0), (2.1, .5), (1.85, .7), (1.75, 2.0), (1.5, 2.3), (0, 2.35)], (X, y, 8.6), (-1, 0, 0), 'cream', 40, cap=False); box((X - 2.4, y + .6, 9.4), (.12, .22, 1.3), 'hand', .03, (-38, 0, 0))
    for x in (-5.5, 5.5):
        for y in (-13, 13): lathe([(1.5, 1.2), (1.3, 0), (0, 0)], (x, y, 0), (0, 0, 1), 'hose', 20, cap=False)
    cyl((D / 2, -8, 6), (D / 2 + 1.4, -8, 6), .7, 'hose', 14, .1); tube([(D / 2 + 1, -8, 6), (D / 2 + 4, -8, 5), (D / 2 + 5, -4, .4), (D / 2 + 3, 8, .4), (D / 2 + 8, 16, .4)], .32, 'hose', 3, 8)


stuff('phoneglass', (.010, .011, .013), .08, image='phonescreen', dirt=.05, var=0, smudge=.5, scratch=.25); stuff('phonebody', (.045, .048, .055), .3, .6, edge=((.3, .3, .3), .6, .3, 1), scratch=.5, dirt=.3)
LIT['screen'] = (.55, .70, .95); SHINE['screen'] = 2.2


@prop('SM_Phone_Lit', 512, cam=(26, 46), tag='phone', fit=.92)
def phone():
    """a phone lying face up, its screen lit; the picture on it is a slot of its own, `screen`"""
    extrude(rect(-3.6, -7.4, 3.6, 7.4, .95), .82, 'phonebody', .16, axis='z', at=.41)
    for o in bpy.data.objects: turn(o, (0, 0, 0), (0, 0, 90))
    panel(rect(-7.2, -3.42, 7.2, 3.42, .85), lambda u, v: (u, v, .845), .05, 'phoneglass', .03, 1, back=False); panel(rect(-6.6, -3.2, 6.6, 3.2, .4), lambda u, v: (u, v, .85), .006, 'screen', .001, 2, back=False)
    for i, w in enumerate((3.4, 4.6, 2.6)): box((-2.2 + i * 1.1, 0, .858), (.36, w, .01), 'phoneglass', .001)
    lathe([(0, .012), (.8, .012)], (3.9, 0, .85), (0, 0, 1), 'phoneglass', 28, cap=False); box((2.0, 3.66, .42), (2.0, .14, .26), 'phonebody', .05); tube([(5.0, -3.0, .87), (2.0, -.6, .87), (.8, 1.4, .87), (-1.6, 3.1, .87)], .012, 'hswhite', 0, 4); tube([(2.0, -.6, .87), (1.4, -2.2, .87), (-.4, -3.2, .87)], .010, 'hswhite', 0, 4)


@prop('SM_Navigation_Unit', 512, cam=(24, 16), tag='gps', fit=.92)
def gps():
    """a navigation unit on its sucker foot, lit"""
    with made() as L: extrude(rect(-6.4, -4.0, 6.4, 4.0, .9), 1.7, 'flareblack', .3, axis='x', at=0); panel(rect(-5.5, -3.1, 5.5, 3.1, .3), lambda u, v: (-.90, -u, v), .05, 'phoneglass', .02, 1, back=False); panel(rect(-5.3, -2.9, 5.3, 2.9, .2), lambda u, v: (-.91, -u, v), .006, 'screen', .001, 2, back=False); P = [(-1.6, -2.9), (-1.2, -1.2), (.4, -.4), (.8, .9), (2.6, 2.9)]; sweep([(-.925, -a, b) for a, b in P], [(-.35, 0), (.35, 0), (.35, .01), (-.35, .01)], 'petcap', up=(1, 0, 0)); box((-.93, -2.2, -2.2), (.02, 4.6, 1.0), 'phoneglass', .002)
    lay(L, (0, 0, 10.6), (0, 8, 0)); lathe([(1.2, 0), (1.3, .5), (1.1, 1), (0, 1.1)], (.8, 0, 10.2), (1, 0, 0), 'flareblack', 24, cap=False); tube([(1.4, 0, 10.2), (4.2, 0, 9.4), (4.6, 0, 4.0), (3.0, 0, 1.6)], .62, 'flareblack', 1.6, 12); lathe([(3.6, 0), (3.7, .25), (2.8, .8), (1.4, 1.5), (1.0, 2.2), (0, 2.3)], (3, 0, 0), (0, 0, 1), 'flareblack', 48, cap=False); tube([(1, 3.5, 7.2), (3, 5, 4), (4, 9, .3), (-1, 14, .3)], .22, 'hose', 2.5, 8)


stuff('giftpaper', (.20, .03, .03), .42, image='gift', clip=False, dirt=.35, scratch=.2, grain=('paper', 3, .3), var=.08, edge=((.5, .46, .4), .4, .8, 0)); stuff('satin', (.44, .32, .12), .28, dirt=.4, grain=('brush_x', 9, .1)); stuff('tag', (.55, .50, .38), .85, image='gifttag', dirt=.3)


@prop('SM_Wrapped_Present', 1024, cam=(32, 26), tag='present', fit=.88)
def present():
    im, p = paint('gift', 512, 512, (122, 24, 26)); r = np.random.default_rng(4)
    for i in range(4):
        for j in range(4):
            x, y = 64 + i * 128, 64 + j * 128 + (i % 2) * 64
            for yy in (y, y - 512): [p.line([(x, yy), (x + 34 * cos(a), yy + 34 * sin(a))], fill=(214, 196, 158), width=5) for a in np.arange(6) * T / 6]; [p.line([(x + 22 * cos(a), yy + 22 * sin(a)), (x + 32 * cos(a + .35), yy + 32 * sin(a + .35))], fill=(214, 196, 158), width=4) for a in np.arange(6) * T / 6]; p.ellipse([x + 60, yy + 58, x + 68, yy + 66], fill=(214, 196, 158))
    done('gift', im); im, p = paint('gifttag', 512, 256, (206, 192, 152)); p.text((40, 40), 'for whoever', font=font('caveat', 90), fill=(40, 34, 60)); p.text((40, 130), 'opens this', font=font('caveat', 90), fill=(40, 34, 60)); done('gifttag', im)
    X, Y, H = 12, 15, 13; k = 16; W = lambda x, y, z: Vector((x + .18 * noise3((x * .2, y * .3, z * .3), 1, 1), y + .18 * noise3((x * .3, y * .2, z * .3), 1, 2), z + .16 * noise3((x * .3, y * .3, z * .2), 1, 3)))
    box((0, 0, H / 2), (2 * X - .3, 2 * Y - .3, H - .2), 'backing', .3)
    for f, a, b in ((lambda s, t: W(-X + 2 * X * t, Y - 2 * Y * s, H), 2 * Y, 2 * X), (lambda s, t: W(-X, Y - 2 * Y * s, H * t), 2 * Y, H), (lambda s, t: W(X, -Y + 2 * Y * s, H * t), 2 * Y, H), (lambda s, t: W(-X + 2 * X * s, -Y, H * t), 2 * X, H), (lambda s, t: W(X - 2 * X * s, Y, H * t), 2 * X, H)): sheet(f, 'giftpaper', k, k, (0, a / 14), (0, b / 14))
    for s in (1, -1): sheet(lambda a, t, s=s: (s * (-X + 2 * X * a), -s * (Y + .15 + .12 * t), H * .92 * t * (1 - abs(2 * a - 1)) + .1), 'giftpaper', 12, 6, (0, 1.7), (0, .9))
    e = .14
    for a, b in (((-X - e, 0), (X + e, 0)), ((0, -Y - e), (0, Y + e))): d = Vector((b[0] - a[0], b[1] - a[1], 0)); sweep([(*a, .1), (*a, H + e), (*b, H + e), (*b, .1)], [(-1.2, 0), (1.2, 0), (1.2, .06), (-1.2, .06)], 'satin', up=(0, 1, 0) if a[1] == 0 else (1, 0, 0)) if False else [box(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, H + e), (abs(d.x) or 2.4, abs(d.y) or 2.4, .08), 'satin', .02), box((*a, H / 2), (.08 if d.x else 2.4, .08 if d.y else 2.4, H + .2), 'satin', .02), box((*b, H / 2), (.08 if d.x else 2.4, .08 if d.y else 2.4, H + .2), 'satin', .02)]
    for i in range(8):
        a = i * T / 8 + .2; R = 4.6 if i % 2 else 5.6; P = [(R * t * cos(a + .25 * sin(t * 3)), R * t * sin(a + .25 * sin(t * 3)), H + .4 + h) for t, h in ((.02, .2), (.45, 2.6), (.85, 3.0), (1.0, 1.8), (.75, .7), (.35, .3), (.05, .3))]; sweep(smooth_path(P, 1.5, 4), [(-.95, 0), (.95, 0), (.95, .05), (-.95, .05)], 'satin', up=(-sin(a), cos(a), .01) if False else (0, 0, 1))
    lathe([(0, 1.3), (.8, 1.1), (1.1, .5), (.9, 0)], (0, 0, H + .3), (0, 0, 1), 'satin', 20, cap=False)
    sheet(lambda s, t: (-6.4 - 3.2 * (1 - t) - 1.2 * s * 0, 8.6 - 6.4 * s, H + .35 + .25 * s), 'tag', 4, 2)


stuff('masonite', (.17, .080, .032), .55, grain=('cast', 12, .15), edge=((.30, .19, .10), .7, .8, 0), dirt=.6, scratch=.5); stuff('nameslist', (.6, .58, .5), .88, image='nameslist', dirt=.4, var=.08, grain=('paper', 5, .2))


@prop('SM_Name_Clipboard', 1024, cam=(14, 50), tag='names', fit=.92)
def clipboard():
    """a list somebody keeps at the road: names, most of them crossed out"""
    im, p = paint('nameslist', 800, 1100, (218, 210, 184)); r = np.random.default_rng(21); p.text((60, 34), 'WHO CAME THROUGH', font=font('special-elite', 52), fill=(40, 36, 36)); N_ = ['Halloran, R.', 'the Teague boys', 'Pike, Dorothy', 'a man, no coat', 'Okafor + 3', 'Marsh family (5)', 'Lindqvist', 'girl w/ sled', 'Burdett', 'same man again', 'Moreau x2', 'Finch, Ada', 'Rourke', 'no coat again', 'Keane']
    for i, s in enumerate(N_):
        y = 126 + i * 62; p.line([(40, y + 50), (760, y + 50)], fill=(140, 156, 176), width=2); f = font('homemade-apple' if i % 4 == 3 else 'cedarville-cursive', 32 if i % 4 == 3 else 38); p.text((70, y - 4), s, font=f, fill=(24, 30, 66)); p.text((600, y - 2), '%d:%02d' % (4 + i // 2, r.integers(0, 60)), font=font('cedarville-cursive', 34), fill=(24, 30, 66))
        if i in (0, 2, 4, 5, 6, 8, 10, 11, 12): w = p.textlength(s, font=f); p.line([(60, y + 24 + r.integers(-5, 5)), (80 + w, y + 22 + r.integers(-5, 5))], fill=(110, 20, 20), width=5)
    done('nameslist', im); extrude(rect(-11.5, -16, 11.5, 16, 1.0), .35, 'masonite', .1, axis='z', at=.18); [turn(o, (0, 0, 0), (0, 0, 90)) for o in list(bpy.data.objects)]; [turn(o, (0, 0, 0), (0, 0, 180)) for o in list(bpy.data.objects)]
    for i in range(3): sheet(lambda s, t, i=i: (-14.6 + 28 * t, (10.4 - 20.8 * s) + .3 * i, .40 + .05 * (3 - i) + (.9 * max(0, .25 - t) ** 1.5 * 8 * s if i == 0 else 0)), 'nameslist' if i == 0 else 'hswhite', 10, 14)
    box((14.0, 0, .9), (3.0, 10, .35), 'steelbit', .12); cyl((14.8, -4.6, 1.2), (14.8, 4.6, 1.2), .5, 'steelbit', 16, .1); tube([(14.6, -2.4, 1.4), (17.4, -2.2, 1.7), (17.4, 2.2, 1.7), (14.6, 2.4, 1.4)], .22, 'steelbit', 1.0, 8); twist('twine', (186, 160, 112), (120, 96, 60)); rope([(15.5, 4, 1.2), (12, 9, .9), (6, 13, .3), (-2, 14, .3), (-8, 12.8, .4)], .14, 'twine', 3, 6)
    with made() as P: lathe([(0, 0), (.10, .3), (.38, 1.7), (.38, 14), (.40, 14), (.40, 15.2), (.34, 15.6), (0, 15.7)], (0, 0, 0), (0, 1, 0), 'pencil', 6, cap=False)
    lay(P, (-8, 12.4, .45), (0, 0, 28))


stuff('pencil', (.50, .27, .03), .45, dirt=.4, scratch=.5)


stuff('tarpgreen', (.040, .062, .048), .52, grain=('weave', 5, .25), dirt=.5, var=.25, edge=((.12, .15, .13), .5, .7, 0), reach=3.5, radius=.25)


@prop('SM_Fuel_Under_Tarp', 2048, cam=(30, 22), ground='snow', tag='fuel_tarp', fit=.84)
def fuel_tarp():
    """five cans in a row, a tarp thrown over most of them"""
    L = []
    for i, (m, w) in enumerate((('canred', 'GASOLINE'), ('canolive', 'FUEL'), ('canred', 'GASOLINE'), ('canolive', 'FUEL'), ('canred', 'GASOLINE'))): q = jerry(m, w); lay(q, (.8 * sin(i * 3), -38 + i * 18.5, 0), (0, 0, 3 * sin(i * 2.1))); L += q
    k = .01; me = bpy.data.meshes.new('cols'); V = []; F = []
    for i in range(5):
        y = -38 + i * 18.5; b = len(V); V += [(x, y + s * 7.6, z) for x, z in ((-16.8, 0), (16.8, 0), (16.8, 37), (12, 45.5), (-7, 45.5), (-16.8, 37)) for s in (1, -1)]; F += [(b + 2 * a, b + 2 * ((a + 1) % 6), b + 2 * ((a + 1) % 6) + 1, b + 2 * a + 1) for a in range(6)] + [tuple(b + 2 * a for a in range(6)), tuple(b + 2 * a + 1 for a in range(6))[::-1]]
    b = len(V); V += [(-120, -160, 0), (120, -160, 0), (120, 160, 0), (-120, 160, 0)]; F += [(b, b + 1, b + 2, b + 3)]; o = cloth_over([tuple(a * k for a in v) for v in V], F, (118, 140), (12, 10, 50), 58, 'tarpgreen', 1.7); 


def cloth_over(V, F, size, at, yaw, m, step, frames=90, k=.01, thick=.18, stiff=.4):
    """lets a sheet fall over something and keeps it"""
    gm = bpy.data.meshes.new('g'); gm.from_pydata(V, [], F); go = bpy.data.objects.new('g', gm); bpy.context.collection.objects.link(go); bm = bmesh.new(); bm.from_mesh(gm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() < 1], cuts=3, use_grid_fill=True); bm.to_mesh(gm); bm.free(); go.modifiers.new('x', 'COLLISION'); go.collision.thickness_outer = .004; go.collision.cloth_friction = 12
    nx, ny = int(size[0] / step), int(size[1] / step); th = rad(yaw); P = []
    for i in range(nx + 1):
        for j in range(ny + 1): x, y = (i / nx - .5) * size[0], (j / ny - .5) * size[1]; P.append(((at[0] + x * cos(th) - y * sin(th)) * k, (at[1] + x * sin(th) + y * cos(th)) * k, (at[2] + 1.6 * noise3((x * .05, y * .05, 0), 1, 3)) * k))
    me = bpy.data.meshes.new('c'); me.from_pydata(P, [], [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]); o = bpy.data.objects.new('c', me); bpy.context.collection.objects.link(o); me.materials.append(mat(m))
    c = o.modifiers.new('c', 'CLOTH'); q = c.settings; q.quality = 8; q.mass = .35; q.tension_stiffness = 25; q.compression_stiffness = 22; q.shear_stiffness = 12; q.bending_stiffness = stiff; q.air_damping = 1; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .004; c.collision_settings.distance_min = .005; c.collision_settings.collision_quality = 4; c.point_cache.frame_start = 1; c.point_cache.frame_end = frames; sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames
    for i in range(1, frames + 1): sc.frame_set(i)
    me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me2; bpy.data.objects.remove(go); W = np.array([a.co for a in me2.vertices]) / k; me2.vertices.foreach_set('co', W.ravel().astype('f')); me2.update(); o['group'] = GROUP[0]; so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = thick; so.offset = 0; su = o.modifiers.new('u', 'SUBSURF'); su.levels = 1; su.render_levels = 1; return o


# ------------------------------------------------------------------ tools, light and weapons
stuff('torchblack', (.022, .022, .024), .42, .5, edge=((.42, .41, .40), .7, .3, 1), scratch=.8, dirt=.6, var=.12); stuff('mirrorcup', (.7, .7, .7), .1, 1, dirt=.1); stuff('gunblue', (.030, .032, .038), .32, .9, edge=((.38, .37, .36), .8, .3, 1), spots=((.10, .035, .013), .35), scratch=.6, dirt=.6, var=.2, radius=.05); stuff('stock', (.125, .046, .016), .38, grain=('wood_x', 1.7, .25), edge=((.27, .14, .06), .7, .6, 0), dirt=.6, scratch=.6, var=.25, radius=.12); stuff('brass', (.52, .34, .12), .28, 1, dirt=.5, scratch=.4)


def ribs(r, z0, z1, n, m, k=30, ax=(1, 0, 0), at=(0, 0, 0), depth=.06):
    """a grip cut into small squares"""
    d = Vector(ax)
    for i in range(n): z = z0 + (z1 - z0) * (i + .5) / n; w = (z1 - z0) / n; lathe([(r, z - w * .42), (r + depth, z - w * .28), (r + depth, z + w * .28), (r, z + w * .42)], at, d, m, k, cap=False)


@prop('SM_Flashlight', 512, cam=(40, 26), tag='flashlight', fit=.88)
def flashlight():
    """lying on its side, on. It shines to -X"""
    A = (-11, 0, 2.6); lathe([(2.0, .9), (2.35, .55), (2.55, 0), (2.62, .3), (2.62, 3.2), (2.4, 3.8), (1.75, 5.4), (1.6, 6.0), (1.6, 6.3), (1.68, 6.4), (1.68, 17), (1.6, 17.1), (1.6, 17.4), (1.75, 17.5), (1.75, 21), (1.55, 21.5), (0, 21.6)], A, (1, 0, 0), 'torchblack', 56, cap=False); ribs(1.68, 7, 16.6, 26, 'torchblack', 48, (1, 0, 0), A, .07); ribs(2.62, .8, 2.9, 5, 'torchblack', 48, (1, 0, 0), A, .08)
    lathe([(2.3, .7), (1.7, 2.2), (.6, 3.2), (.3, 3.3)], A, (1, 0, 0), 'mirrorcup', 48, cap=False); lathe([(0, 1.9), (.28, 2.0), (.34, 2.4), (.28, 3.2)], A, (1, 0, 0), 'bulb', 16, cap=False); lathe([(2.4, .75), (0, .68)], A, (1, 0, 0), 'glass', 40, cap=False); lathe([(0, .42), (.42, .40), (.55, .2), (.6, 0)], (-4.2, 0, 4.22), (0, 0, 1), 'waxred', 20, cap=False); tube([(10.6, 0, 2.6), (11.6, 1.0, 1.8), (12.2, 3.4, .3), (9.5, 7.2, .3), (13, 9.6, .3), (15.8, 5.6, .3), (13, 2.6, .4), (10.8, .2, 2.4)], .16, 'hose', 1.6, 7)


def barrel(x0, x1, y, z, r0, r1, m, bore, n=28): lathe([(bore * 1.0, .02), (r1 - .06, 0), (r1, .08), (r1 + (r0 - r1) * .5, (x1 - x0) * .55), (r0, x1 - x0), (0, x1 - x0)], (x0, y, z), (1, 0, 0), m, n, cap=False); lathe([(bore, 0), (bore * .95, 4), (0, 4)], (x0, y, z), (1, 0, 0), 'blackhole', 20, cap=False)


def stock_(P, w, m):
    """rows (x, z of the top, z of the underside, half width): a wooden stock, rounded"""
    from scipy.interpolate import PchipInterpolator
    P = sorted(P); x = [p[0] for p in P]; f = [PchipInterpolator(x, [p[i] for p in P]) for i in (1, 2, 3)]; X = np.linspace(x[0], x[-1], 90); n = 28; V = []
    for q in X:
        t, b, h = [float(g(q)) for g in f]
        for i in range(n): a = i * T / n; s = lambda c: math.copysign(abs(c) ** .82, c); V.append((q, h * s(cos(a)), (t + b) / 2 + (t - b) / 2 * s(sin(a))))
    k = len(X); return add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)] + [list(range(n))[::-1], [(k - 1) * n + i for i in range(n)]], m)


@prop('SM_Hunting_Rifle', 2048, cam=(76, 16), tag='rifle', fit=.80)
def rifle():
    """a bolt action hunting rifle with a sling, standing on its belly for the picture: muzzle to -X, up is +Z, the grip at the origin"""
    barrel(-76, -8, 0, 4.6, 1.35, .82, 'gunblue', .42); extrude([(-14, 3.6), (8.5, 3.6), (9.5, 4.6), (8.5, 6.1), (3, 6.0), (2.4, 5.4), (-4, 5.4), (-4.6, 6.2), (-14, 6.2)], 2.7, 'gunblue', .4, .3); cyl((-5, 0, 4.9), (11.5, 0, 4.9), .82, 'steelbit', 24, .15); cyl((6.5, 0, 4.9), (7.2, -4.4, 3.0), .38, 'steelbit', 14, .05); lathe([(.4, -.3), (.95, .2), (1.05, .8), (.8, 1.4), (0, 1.6)], (7.2, -4.4, 3.0), (.12, -.92, -.40), 'gunblue', 24, cap=False)
    stock_([(-52, 3.6, 1.6, 1.0), (-50, 4.2, 1.0, 1.5), (-34, 4.3, -.2, 1.9), (-14, 4.2, -1.2, 2.3), (-2, 4.1, -1.3, 2.3), (6, 4.0, -.6, 2.0), (11, 3.4, -2.2, 1.75), (15, 2.6, -4.4, 1.7), (22, 2.6, -5.6, 1.9), (34, 1.8, -8.6, 2.1), (44, 1.0, -11.4, 2.15), (45, .8, -11.6, 2.1)], 2, 'stock'); stock_([(45, .8, -11.6, 2.1), (47, .5, -11.8, 2.05)], 2, 'hose')
    tube([(-1.5, 0, -1.2), (-.6, 0, -4.6), (4.6, 0, -4.8), (7.4, 0, -2.2)], .34, 'gunblue', 1.8, 10); extrude([(2.0, -.6), (3.0, -.6), (2.7, -2.4), (1.8, -3.9), (1.4, -3.7), (2.0, -2.2)], .6, 'steelbit', .12, .15); box((-5, 0, -1.4), (8, 2.2, .4), 'gunblue', .15)
    lathe([(1.5, 0), (1.95, .1), (1.95, 5), (1.35, 7), (1.3, 7.4), (1.3, 18), (1.75, 21), (1.8, 25.6), (1.5, 25.8)], (-13, 0, 9.6), (1, 0, 0), 'gunblue', 40, cap=False); lathe([(0, .5), (1.8, .5)], (-13, 0, 9.6), (1, 0, 0), 'blueglass', 32, cap=False); lathe([(0, 25.3), (1.6, 25.3)], (-13, 0, 9.6), (1, 0, 0), 'blueglass', 32, cap=False)
    for x in (-4, 3.2): lathe([(1.3, 0), (1.62, 0), (1.62, 1.6), (1.3, 1.6)], (x, 0, 9.6), (1, 0, 0), 'gunblue', 32, cap=False); box((x + .8, 0, 7.2), (1.6, 1.5, 2.2), 'gunblue', .2); box((x + .8, 1.75, 9.6), (.8, .5, .8), 'steelbit', .1)
    lathe([(.9, 0), (1.05, .2), (1.05, 1.2), (.9, 1.4), (0, 1.4)], (-.2, 0, 10.7), (0, 0, 1), 'gunblue', 24, cap=False); box((-73, 0, 6.0), (1.4, .3, 1.3), 'gunblue', .1); [lathe([(.5, 0), (.5, .4), (0, .4)], (x, 0, z), (0, 0, -1), 'steelbit', 12, cap=False) for x, z in ((-40, .1), (37, -9.4))]
    sweep(smooth_path([(-40, 0, -.5), (-36, 1, -5), (-18, 3, -9.5), (8, 3.4, -11.2), (26, 2, -11.6), (37, 0, -9.9)], 9, 8), [(-.12, -1.35), (.12, -1.35), (.12, 1.35), (-.12, 1.35)], 'strapleather')


@prop('SM_Shotgun', 2048, cam=(76, 16), tag='shotgun', fit=.80)
def shotgun():
    """the old owner's double-barrelled gun, muzzle to -X"""
    for y in (-1.18, 1.18): barrel(-71, 0, y, 5.0, 1.45, 1.12, 'gunblue', .95)
    box((-35, 0, 6.0), (70, .8, .4), 'gunblue', .1); lathe([(0, .35), (.25, .3), (.3, 0)], (-70, 0, 6.2), (0, 0, 1), 'brass', 14, cap=False); stock_([(-30, 4.3, 3.4, 1.4), (-28, 4.5, 2.4, 2.0), (-14, 4.5, 1.6, 2.4), (-2, 4.5, 1.6, 2.4), (-1, 4.4, 2.0, 2.2)], 2, 'stock')
    extrude([(-2, 1.6), (4, .6), (10, .2), (12, 1.0), (12, 4.6), (9, 6.4), (6, 6.6), (-2, 6.4)], 4.0, 'gunblue', .5, .5); extrude([(6, 6.4), (12.6, 7.3), (13, 6.9), (9, 6.0)], .9, 'gunblue', .15, .2)
    for y in (-1.1, 1.1): extrude([(7.6, 5.6), (9.4, 5.8), (10.2, 8.2), (11.6, 9.0), (11.2, 9.7), (9.0, 8.9), (8.0, 7.2)], .7, 'steelbit', .12, .2, at=y); extrude([(6.0 + y * .8, .8), (6.9 + y * .8, .8), (6.6 + y * .8, -1.6), (5.6 + y * .8, -2.7), (5.2 + y * .8, -2.4), (6.0 + y * .8, -1.4)], .5, 'steelbit', .1, .12, at=y * .3)
    tube([(2.6, 0, .9), (3.4, 0, -3.2), (9.4, 0, -3.4), (12.4, 0, -.2)], .33, 'gunblue', 1.8, 10); stock_([(11, 5.0, .8, 1.9), (14, 4.4, -.4, 1.8), (18, 3.2, -1.6, 1.65), (26, 2.8, -3.4, 1.85), (38, 1.8, -7.8, 2.1), (48, .8, -11.4, 2.15), (49, .6, -11.6, 2.1)], 2, 'stock'); stock_([(49, .6, -11.6, 2.1), (49.6, .5, -11.6, 2.05)], 2, 'gunblue')
    for i, (x, y) in enumerate(((-18, -11), (-12, -14))):
        with made() as S: lathe([(0, 0), (1.12, 0), (1.12, .25), (1.0, .3), (1.0, 1.5)], (0, 0, 0), (1, 0, 0), 'brass', 28, cap=False); lathe([(.99, 1.5), (.98, 6.2), (.8, 6.5), (0, 6.4)], (0, 0, 0), (1, 0, 0), 'shellred', 28, cap=False)
        lay(S, (x, y, -10.4), (0, 0, 30 + i * 70))


stuff('keysteel', (.45, .44, .41), .3, 1, edge=((.62, .6, .56), .5, .2, 1), scratch=.6, dirt=.6, spots=((.12, .05, .02), .15)); stuff('keybrass', (.46, .31, .10), .32, 1, scratch=.6, dirt=.6, edge=((.68, .5, .22), .6, .2, 1)); stuff('fobtag', (.16, .035, .02), .4, image='fob', dirt=.5, scratch=.6)


@prop('SM_Keys', 512, cam=(26, 52), tag='keys', fit=.9)
def keys():
    """a ring with three keys and a motel tag, room 9"""
    im, p = paint('fob', 512, 256, (92, 30, 20)); middle(p, (270, 84), 'PINE REST MOTEL', font('serif', 42), (222, 200, 150)); middle(p, (270, 178), '9', font('serif', 118), (222, 200, 150)); done('fob', im)
    tube([(1.6 * cos(a), 1.6 * sin(a), .3 + .10 * sin(a * 2)) for a in np.linspace(0, T * 1.6, 60)], .10, 'keysteel', 0, 8); r = np.random.default_rng(3)
    for ang, m, L, z in ((200, 'keysteel', 5.6, .22), (238, 'keybrass', 5.0, .42), (165, 'keysteel', 4.4, .5)):
        hd = Point(1.3, 0).buffer(1.25, quad_segs=10).difference(Point(.55, 0).buffer(.32, quad_segs=8)); P = [(2.2, -.42), (2.2, .42), (L + .5, .42), (L + 1.0, 0)]; q = L + .8
        while q > 3.2: P += [(q, -.42 + r.uniform(0, .30)), (q - .28, -.42 + r.uniform(.05, .34))]; q -= .56
        with made() as K: extrude(hd.union(Polygon(P).buffer(0)), .22, m, .05, axis='z'); box((L * .62 + .4, .12, .13), (L - 1.8, .16, .05), m, .02)
        lay(K, (0, 0, z), (0, r.uniform(-3, 3), 0)); lay(K, (1.3 * cos(rad(ang)), 1.3 * sin(rad(ang)), 0), (0, 0, ang))
    F = poly([(-1, 0), (0, -1.9), (6.8, -1.9), (7.9, -.8), (7.9, .8), (6.8, 1.9), (0, 1.9)], .4, [Point(.2, 0).buffer(.36)])
    with made() as K: extrude(F, .42, 'fobtag_', .10, axis='z', at=.22); sheet(lambda s, t: (.9 + 6.6 * s, -1.6 + 3.2 * t, .435), 'fobtag', u=(.1, 1))
    lay(K, (1.2, .6, .1), (0, 0, 24)); lay([o for o in bpy.data.objects], rot=(0, 0, -100))


stuff('fobtag_', (.105, .013, .007), .4, dirt=.5, scratch=.6, edge=((.3, .12, .08), .5, .6, 0))
stuff('thermosgreen', (.030, .075, .055), .42, .2, edge=((.40, .39, .37), .8, .35, 1), scratch=.8, dirt=.6, grain=('cast', 9, .12), var=.12); stuff('enamel', (.045, .085, .125), .22, edge=((.012, .012, .013), .9, .6, 0), dirt=.6, scratch=.2, image=None); stuff('enamelwhite', (.62, .61, .56), .22, edge=((.015, .014, .014), .9, .6, 0), dirt=.6, scratch=.25); stuff('coffee', (.018, .008, .004), .06, dirt=0)


@prop('SM_Thermos', 512, cam=(24, 16), tag='thermos', fit=.9)
def thermos():
    lathe([(0, 0), (4.5, 0), (4.8, .3), (4.8, 1.6), (4.65, 1.8), (4.65, 21.5), (4.5, 22.6), (3.8, 24.0), (3.6, 24.4)], (0, 0, 0), (0, 0, 1), 'thermosgreen', 64, cap=False); lathe([(4.70, 1.7), (4.86, 1.9), (4.86, 2.7), (4.68, 2.9)], (0, 0, 0), (0, 0, 1), 'steelbit', 64, cap=False); lathe([(3.7, 24.1), (4.1, 24.2), (4.15, 24.6), (4.05, 30.2), (3.7, 31.2), (2.9, 31.6), (0, 31.6)], (0, 0, 0), (0, 0, 1), 'steelbit', 64, cap=False)
    tube([(0, 4.6, 8.4), (0, 7.8, 8.8), (0, 7.8, 18.6), (0, 4.6, 19.0)], .55, 'latch', 1.6, 12); [box((0, 4.9, z), (1.6, .8, 2.0), 'latch', .3) for z in (8.4, 19.0)]


@prop('SM_Mug', 512, cam=(38, 30), tag='mug', fit=.92)
def mug():
    """an enamel mug of coffee"""
    lathe([(0, .25), (3.3, .2), (3.7, 0), (4.0, .2), (4.15, .8), (4.2, 7.6), (4.35, 7.9), (4.35, 8.15), (4.15, 8.2), (4.0, 7.8), (3.95, 1.0), (3.6, .6), (0, .6)], (0, 0, 0), (0, 0, 1), 'enamel', 72, cap=False); lathe([(4.21, 7.55), (4.38, 7.88), (4.40, 8.10), (4.2, 8.24), (4.02, 8.0)], (0, 0, 0), (0, 0, 1), 'hand', 72, cap=False); lathe([(3.99, 6.6), (3.8, 6.55), (0, 6.52)], (0, 0, 0), (0, 0, 1), 'coffee', 48, cap=False); P = smooth_path([(0, -4.1, 6.9), (0, -6.9, 7.0), (0, -7.0, 2.6), (0, -4.1, 2.2)], 2.0, 8); sweep(P, [(-.62, -.10), (.62, -.10), (.62, .10), (-.62, .10)], 'enamel', bevel=.05)


@prop('SM_Coffee_Pot', 1024, cam=(66, 18), tag='coffee_pot', fit=.9)
def coffee_pot():
    lathe([(0, 0), (8.0, 0), (8.6, .4), (8.7, 1.4), (7.6, 9), (6.2, 15.5), (5.9, 17.4), (6.2, 17.7), (6.0, 18.0)], (0, 0, 0), (0, 0, 1), 'enamelwhite', 72, cap=False); lathe([(6.3, 17.7), (6.4, 18.0), (5.6, 18.7), (3.0, 20.0), (1.0, 20.5), (0, 20.55)], (0, 0, 0), (0, 0, 1), 'enamelwhite', 64, cap=False); lathe([(.6, 20.4), (.55, 21), (1.1, 21.5), (1.2, 22.1), (.9, 22.6), (0, 22.8)], (0, 0, 0), (0, 0, 1), 'hand', 28, cap=False)
    V = []; n = 18; k = 18
    for j in range(k + 1): t = j / k; c = Vector((-6.6 - 7.0 * t, 0, 9.0 + 8.4 * t ** 1.15)); r = 2.6 * (1 - t) + 1.0; V += [c + Vector((sin(a) * r * .5 * .6, cos(a) * r * .8, sin(a) * r)) for a in np.arange(n) * T / n]
    add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], 'enamelwhite'); lathe([(0, 0), (.7, 0)], (-13.75, 0, 17.6), (-.7, 0, .7), 'blackhole', 16, cap=False)
    sweep(smooth_path([(5.9, 0, 16.0), (11.6, 0, 16.4), (12.4, 0, 9.4), (8.2, 0, 4.6)], 3.2, 8), [(-1.0, -.13), (1.0, -.13), (1.0, .13), (-1.0, .13)], 'enamelwhite', up=(0, 1, 0) if False else (0, 0, 1), bevel=.06); lathe([(8.62, .3), (8.8, .5), (8.75, 1.4)], (0, 0, 0), (0, 0, 1), 'hand', 72, cap=False)


stuff('crust', (.36, .17, .055), .75, grain=('cast', 4, .7), var=.4, dirt=.6, edge=((.16, .060, .018), .8, .8, 0), radius=.3, reach=.8); stuff('cherry', (.17, .008, .010), .12, var=.3, dirt=.3); stuff('piepan', (.42, .42, .41), .35, 1, scratch=.6, dirt=.6, spots=((.08, .04, .02), .3)); stuff('icing', (.66, .63, .56), .5, dirt=.3, var=.06, grain=('cast', 2, .3), wax=.2); stuff('sponge', (.42, .25, .09), .92, grain=('cast', 7, 1.0), dirt=.3); stuff('icingpink', (.55, .22, .22), .5, dirt=.2, wax=.2)


@prop('SM_Pie', 1024, cam=(24, 34), tag='pie', fit=.92)
def pie():
    """Irene's kind of pie: cherry, one slice gone"""
    lathe([(0, .3), (8.8, .3), (9.2, .1), (9.4, 0), (11.8, 3.6), (12.6, 3.7), (12.7, 3.9), (12.5, 4.05), (11.6, 3.95), (9.1, .5), (0, .5)], (0, 0, 0), (0, 0, 1), 'piepan', 84, cap=False); a0, a1 = rad(150), rad(195); V = []; F = []; n = 60; k = 14
    for j in range(k + 1):
        for i in range(n + 1): a = a1 + (T - (a1 - a0)) * i / n; r = 11.2 * j / k; V.append((r * cos(a), r * sin(a), 3.0 + .5 * noise3((r * cos(a) * .5, r * sin(a) * .5, 0), 1) + .5 * (1 - (r / 11.2) ** 4)))
    add(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], 'cherry')
    for a in (a0, a1): c, s = cos(a), sin(a); add([(0, 0, .55), (9.2 * c, 9.2 * s, .55), (11.4 * c, 11.4 * s, 3.6), (0, 0, 3.5)], [(0, 1, 2, 3)], 'cherry'); box((4.8 * c, 4.8 * s, .75), (9.4, .5, .5), 'crust', .15, (0, 0, math.degrees(a)))
    inside = lambda x, y: not (a0 < math.atan2(y, x) % T < a1) and math.hypot(x, y) < 11.3
    for d in (0, 1):
        for i in range(-4, 5):
            t = np.linspace(-11, 11, 50); run = []
            for q in list(t) + [99]:
                x, y = (i * 2.5, q) if d else (q, i * 2.5)
                if q != 99 and inside(x, y): run.append((x, y, 3.75 + .55 * (1 - ((x * x + y * y) / 125) ** 2) + .16 * sin(q * T / 5 + (i % 2) * math.pi + d * math.pi)))
                else:
                    if len(run) > 3: sweep(run, [(-.72, -.14), (-.5, .16), (.5, .16), (.72, -.14)], 'crust')
                    run = []
    m = 150; V = []; q = 10
    for i in range(m + 1):
        a = a1 + (T - (a1 - a0)) * i / m; w = 1 + .16 * abs(sin(i * T / 7.5)); 
        for j in range(q): b = j * T / q; r = 11.7 + 1.15 * cos(b) * w; V.append((r * cos(a), r * sin(a), 4.2 + .75 * sin(b) * w))
    add(V, [(i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j) for i in range(m) for j in range(q)] + [list(range(q)), [m * q + j for j in range(q)]], 'crust'); r = np.random.default_rng(2)
    for i in range(60):
        x, y = r.uniform(-10, 10, 2)
        if inside(x, y): lathe([(0, 1), (.55, .8), (.75, .3), (.7, 0)], (x, y, 3.1), (0, 0, 1), 'cherry', 12, cap=False)


@prop('SM_Wedding_Cake', 1024, cam=(24, 14), tag='cake', fit=.9)
def cake():
    """three tiers, a piece cut out of the lowest, nobody on top"""
    lathe([(0, 0), (18, 0), (18.4, .4), (18.2, .9), (0, .9)], (0, 0, 0), (0, 0, 1), 'piepan', 84, cap=False); z = .9
    for R, H in ((15, 10), (10.5, 9), (6.5, 8)):
        cut = R == 15; a0, a1 = rad(158), rad(190); n = 90; A = np.linspace(a1, a0 + T, n) if cut else np.linspace(0, T, n); prof = [(0, 0), (R, 0), (R + .05, .3), (R, H - .9), (R - .35, H - .2), (R - 1.0, H), (0, H)]; V = [(r * cos(a) * (1 + .006 * sin(a * 9)), r * sin(a) * (1 + .006 * sin(a * 9)), z + h + (.10 * noise3((r * cos(a) * .4, r * sin(a) * .4, 0), 1) if h == H else 0)) for a in A for r, h in prof]; k = len(prof); add(V, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)], 'icing')
        if cut:
            for a in (a0, a1):
                c, s = cos(a), sin(a); add([(r * c, r * s, z + h) for r, h in ((0, 0), (R - .5, 0), (R - .5, H - .6), (0, H - .6))], [(0, 1, 2, 3)], 'sponge'); add([(r * c * 1.0, r * s, z + h) for r, h in ((R - .5, 0), (R, 0), (R, H - .5), (R - 1, H), (0, H), (0, H - .6), (R - .5, H - .6))], [(0, 1, 2, 3, 4, 5, 6)], 'icing'); [add([(r * c - s * (.02 if a == a1 else -.02) , r * s + c * (.02 if a == a1 else -.02), z + h) for r, h in ((0, q), (R - .5, q), (R - .5, q + .55), (0, q + .55))], [(0, 1, 2, 3)], 'icingpink') for q in (3.0, 6.2)]
        for i, a in enumerate(np.arange(int(R * 3.0)) * T / int(R * 3.0)):
            for zz, q in ((z + .55, .62), (z + H, .5)):
                if cut and rad(152) < a < rad(196): continue
                lathe([(q, 0), (q * .95, q * .4), (q * .6, q * .9), (0, q * 1.5)], (R * cos(a) * (1 if zz < z + 2 else .95), R * sin(a) * (1 if zz < z + 2 else .95), zz - .2), (0, 0, 1), 'icing', 8, cap=False)
        for i in range(int(R)): 
            a = (i + .5) * T / int(R)
            if cut and rad(140) < a < rad(206): continue
            P = [((R + .25) * cos(a + q * .5 * T / int(R)), (R + .25) * sin(a + q * .5 * T / int(R)), z + H - 1.6 - 1.9 * (1 - q * q)) for q in np.linspace(-1, 1, 11)]; tube(P, .22, 'icingpink', 0, 6)
        z += H
    for a in (.4, 2.6, 4.4):
        for k_ in range(5): b = a + k_ * T / 5 * .16; lathe([(0, .7), (.7, .5), (.9, 0)], (3.6 * cos(b) + .5 * cos(k_ * 2.4), 3.6 * sin(b) + .5 * sin(k_ * 2.4), z - .1), (cos(k_), sin(k_), 2), 'icingpink', 10, cap=False)


stuff('stovegreen', (.045, .085, .050), .4, .1, edge=((.30, .28, .26), .7, .4, .9), spots=((.11, .036, .013), .4), dirt=.7, scratch=.6, var=.2); stuff('burner', (.045, .042, .040), .6, .7, spots=((.12, .045, .018), .5), dirt=.6)
LIT['gasflame'] = (.12, .32, 1.0); SHINE['gasflame'] = 6


@prop('SM_Camp_Stove', 1024, cam=(28, 32), ground='snow', tag='stove', fit=.88)
def camp_stove():
    """a two-burner folding stove, one burner on"""
    X, Y = 17, 30; box((0, 0, 4), (2 * X, 2 * Y, 8), 'stovegreen', .6); box((0, 0, 8.05), (2 * X - 2, 2 * Y - 2, .3), 'burner', .1); f = [box((0, 0, 0), (1.0, 2 * Y, 2 * X - 2), 'stovegreen', .4), box((-.55, 0, 0), (.1, 2 * Y - 4, 2 * X - 6), 'piepan', .03)]; lay(f, (X + 2.0, 0, 8 + X - .5), (0, 9, 0))
    for s in (1, -1):
        f = [box((0, 0, 0), (2 * X - 5, .5, 16), 'stovegreen', .2)]; lay(f, (0, s * (Y - .6), 16), (s * -5, 0, 0)); y = s * 14.5; on = s > 0
        lathe([(0, 1.7), (2.8, 1.7), (3.6, 1.2), (3.7, .4), (5.0, .1), (5.2, 0)], (0, y, 8.2), (0, 0, 1), 'burner', 40, cap=False); lathe([(1.2, 2.3), (2.0, 2.3), (2.0, 1.6)], (0, y, 8.2), (0, 0, 1), 'brass', 28, cap=False)
        if on: [lathe([(.28, 0), (.36, .5), (.2, 1.3), (0, 2.1)], (3.4 * cos(a), y + 3.4 * sin(a), 9.6), (cos(a) * .5, sin(a) * .5, 1), 'gasflame', 8, cap=False) for a in np.arange(20) * T / 20]
        lathe([(1.9, 0), (1.9, 1.2), (1.6, 1.5), (0, 1.6)], (-X, y, 4.2), (-1, 0, 0), 'waxred', 32, cap=False); box((-X - 1.7, y, 4.9 if not on else 4.2), (.2, .3 if not on else 1.6, 1.6 if not on else .3), 'flareprint', .03)
    for x in (-13, -6.5, 0, 6.5, 13): cyl((x, -Y + 1.4, 12.2), (x, Y - 1.4, 12.2), .32, 'piepan', 8, .05)
    for y in (-Y + 1.6, -1.2, 1.2, Y - 1.6): cyl((-15, y, 12.0), (15, y, 12.0), .32, 'piepan', 8, .05); [cyl((x, y, 8.1), (x, y, 12.1), .30, 'piepan', 8, .05) for x in (-14.5, 14.5)]
    lathe([(0, 0), (3.4, .2), (3.8, 1), (3.8, 12), (3.2, 13.4), (1.4, 14.2), (1.3, 15.2)], (0, 38, 4.0), (0, 1, 0), 'stovegreen', 36, cap=False) if False else None; lathe([(0, -7), (3.0, -6.6), (3.8, -5.6), (3.8, 6), (3.0, 7.6), (1.3, 8.2), (1.2, 9.4), (0, 9.4)], (-7, -Y - 7, 4.0), (.0, 0, 1), 'canolive', 36, cap=False); tube([(-7, -Y - 7, 13.4), (-7, -Y - 7, 15.6), (-7, -Y - 2, 15), (-7, -Y - 1, 6), (-7, -Y + .5, 5)], .42, 'brass', 2.2, 10)


stuff('lampred_', (.34, .022, .015), .38, .1, edge=((.32, .30, .27), .8, .4, .9), spots=((.11, .036, .013), .4), dirt=.7, scratch=.6, var=.2)


@prop('SM_Lantern', 1024, cam=(26, 14), tag='lantern', fit=.9)
def lantern():
    """a barn lantern, lit"""
    lathe([(0, 0), (7.6, 0), (8.0, .4), (8.0, 1.2), (7.6, 1.6), (7.5, 5.2), (6.6, 6.4), (4.0, 7.2), (3.6, 8.0), (4.4, 8.4), (4.6, 9.2), (4.0, 9.6), (0, 9.6)], (0, 0, 0), (0, 0, 1), 'lampred_', 72, cap=False); lathe([(3.6, 9.6), (3.9, 10.2), (5.4, 13), (5.9, 15.4), (5.4, 18.4), (4.1, 21.4), (3.7, 23)], (0, 0, 0), (0, 0, 1), 'glass', 64, cap=False); lathe([(3.4, 22.8), (4.4, 23.0), (4.5, 24.0), (3.8, 24.4), (3.6, 27.0), (4.4, 27.4), (4.3, 28.2), (3.0, 29.6), (0, 30.2)], (0, 0, 0), (0, 0, 1), 'lampred_', 56, cap=False)
    for i in range(12): a = i * T / 12; box((3.72 * cos(a), 3.72 * sin(a), 25.6), (.2, .7, 1.4), 'blackhole', .05, (0, 0, math.degrees(a)))
    for s in (1, -1): tube([(0, s * 7.4, 3.6), (0, s * 9.8, 6), (0, s * 9.0, 20), (0, s * 6.6, 26.4), (0, s * 3.6, 26.8)], .85, 'lampred_', 4, 14); tube([(0, s * 4.4, 9), (0, s * 7.0, 12.5), (0, s * 7.0, 19), (0, s * 4.4, 23)], .15, 'steelbit', 2, 7)
    for z in (12.6, 17.8): tube([(6.6 * cos(a), 6.9 * sin(a), z) for a in np.linspace(0, T, 41)], .14, 'steelbit', 0, 6)
    tube([(0, 8.8, 22), (0, 10.4, 27), (0, 7.0, 37), (0, 0, 40.4), (0, -7.0, 37), (0, -10.4, 27), (0, -8.8, 22)], .18, 'steelbit', 6, 8); box((0, 0, 9.9), (.35, 1.7, .9), 'wick', .05); lathe([(0, 0), (.55, .3), (.75, 1.2), (.55, 2.4), (.2, 3.6), (0, 4.2)], (0, 0, 10.2), (0, 0, 1), 'flame', 16, cap=False); lathe([(1.5, 0), (1.5, .7), (1.1, .9), (0, .9)], (-4.6, 3.2, 5.9), (-.2, .15, 1), 'steelbit', 24, cap=False); cyl((-3.4, 0, 8.8), (-8.4, 0, 8.8), .16, 'steelbit', 8, .02); lathe([(.9, 0), (.9, .3), (0, .3)], (-8.4, 0, 8.8), (-1, 0, 0), 'steelbit', 16, cap=False)


stuff('bladesteel', (.19, .19, .19), .42, .9, edge=((.52, .51, .50), .8, .25, 1), spots=((.12, .042, .015), .55), dirt=.6, scratch=.8, var=.25, radius=.15); stuff('ash', (.30, .185, .090), .55, grain=('wood_x', 2.2, .35), edge=((.42, .31, .19), .6, .7, 0), dirt=.6, scratch=.5, var=.25); stuff('gripred', (.28, .020, .015), .5, dirt=.5, scratch=.7, edge=((.30, .19, .10), .8, .7, 0))


@prop('SM_Shovel', 1024, cam=(78, 24), ground='snow', tag='shovel', fit=.80)
def shovel():
    """a snow shovel lying down: the blade to -X"""
    n, k = 22, 18; f = lambda s, t: Vector((-66 + 36 * t, -19 + 38 * s, 1.2 + 6.5 * (2 * s - 1) ** 6 * .8 + 5.5 * max(0, t - .62) ** 1.6 * 4 + .35 * sin(s * T * 5) * (1 - t) * min(1, t * 6)))
    for d, fl in ((0, 0), (-.35, 1)): add([f(i / n, j / k) + Vector((0, 0, d)) for j in range(k + 1) for i in range(n + 1)], [((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))[::-1 if fl else 1] for j in range(k) for i in range(n)], 'bladesteel', fix=False)
    box((-66, 0, 1.0), (1.4, 38.4, .8), 'bladesteel', .2); add([f(i / n, 1) + Vector((0, 0, q)) for q in (0, -.35) for i in range(n + 1)], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], 'bladesteel'); lathe([(1.4, 0), (2.0, 1.5), (2.05, 16), (1.9, 17)], (-44, 0, 4.0), (1, 0, .20), 'bladesteel', 24, cap=False); a = Vector((-40, 0, 4.8)); b = Vector((58, 0, 12.0)); cyl(a, b, 1.7, 'ash', 24, .3)
    d = (b - a).normalized(); c = b + d * 1; tube([b - d * 3, b + d * 2 + Vector((0, 5.2, 0)), b + d * 11 + Vector((0, 6.4, 0))], 1.1, 'gripred', 3, 12); tube([b - d * 3, b + d * 2 + Vector((0, -5.2, 0)), b + d * 11 + Vector((0, -6.4, 0))], 1.1, 'gripred', 3, 12); cyl(b + d * 11 + Vector((0, -7, 0)), b + d * 11 + Vector((0, 7, 0)), 1.5, 'gripred', 20, .4)


@prop('SM_Axe', 1024, cam=(78, 26), ground='snow', tag='axe', fit=.84)
def axe():
    """lying down, its head to -X"""
    H = 78; stock_([(-34, 2.6, -2.6, 1.15), (-30, 2.5, -2.4, 1.15), (-10, 2.1, -1.9, 1.35), (15, 1.9, -1.7, 1.3), (32, 1.6, -1.9, 1.3), (40, 1.2, -2.9, 1.35), (44, .8, -4.2, 1.4), (45, .2, -4.4, 1.2)], 1, 'ash')
    S = [(-3.6, 5.2), (-3.2, -4.4), (-2.6, -6.4), (4.6, -14.5), (5.4, -14.6), (2.6, -8), (2.0, -4.2), (2.6, 5.0)]; S = [(-3.2, 5.4), (3.0, 5.4), (2.7, -3.8), (3.2, -8), (5.6, -13.6), (0, -14.8), (-5.4, -13.8), (-3.4, -8), (-3.0, -3.8)]; P = poly(S, .35)
    for s in (1, -1): panel(affinity.scale(P, s, 1, origin=(0, 0)), lambda u, v, s=s: (-30 + s * u, -s * max(.04, 1.95 * min(1, (v + 14.9) / 9.5) ** .75), v), .06 if False else .05, 'bladesteel', .02, .6, back=False)
    n = ring(P.exterior, .8); V = []; 
    for a, b in n: h = max(.04, 1.95 * min(1, max(0, (b + 14.9)) / 9.5) ** .75); V += [(-30 + a, -h, b), (-30 + a, h, b)]
    m = len(n); add(V, [(2 * i, 2 * ((i + 1) % m), 2 * ((i + 1) % m) + 1, 2 * i + 1) for i in range(m)], 'bladesteel'); lay([o for o in bpy.data.objects], (0, 0, 2.0), (90, 0, 0)); z = min(v.co.z for o in bpy.data.objects for v in o.data.vertices); lay([o for o in bpy.data.objects], (0, 0, -z))
