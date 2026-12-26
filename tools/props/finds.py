"""The strange finds of the five-night game (`strange` in data/config.json). Lengths in centimetres."""
from base import *
from shapely import affinity
from shapely.ops import unary_union
T = math.tau
sin, cos, rad = math.sin, math.cos, math.radians

stuff('bellbrass', (.42, .235, .070), .34, 1, edge=((.72, .47, .19), .75, .20, 1), spots=((.050, .060, .035), .30), dirt=.8, scratch=.6, smudge=.5, grain=('cast', 3, .10), radius=.10)
stuff('turnedwood', (.115, .040, .014), .36, grain=('wood_z', 3, .25), edge=((.22, .105, .045), .75, .5, 0), dirt=.7, scratch=.4, smudge=.5)
stuff('iron', (.055, .052, .050), .62, .8, spots=((.11, .035, .012), .5), dirt=.6, edge=((.25, .24, .23), .4, .4, 1))


@prop('SM_Bell', cam=(28, 14))
def bell():
    """a school hand bell, mouth down"""
    P = [(0, 8.7), (1.5, 8.72), (2.25, 8.55), (2.75, 8.15), (3.0, 7.5), (3.12, 6.4), (3.30, 5.0), (3.62, 3.7), (4.15, 2.5), (4.80, 1.55), (5.45, .85), (5.95, .40), (6.18, .12), (6.15, 0), (5.95, -.02), (5.55, .28), (4.85, 1.05), (4.1, 2.1), (3.45, 3.5), (3.05, 5.0), (2.85, 6.6), (2.5, 7.7), (0, 8.1)]
    from scipy.interpolate import PchipInterpolator
    d = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(P, P[1:])])]); fr, fz = PchipInterpolator(d, [p[0] for p in P]), PchipInterpolator(d, [p[1] for p in P]); q = np.linspace(0, d[-1], 110)
    groove = lambda z, out: -.05 if out and any(abs(z - g) < .07 for g in (1.35, 1.62, 5.9, 6.15)) else 0
    lathe([(max(0, float(fr(t)) + groove(float(fz(t)), t < d[12])), float(fz(t))) for t in q], (0, 0, 0), (0, 0, 1), 'bellbrass', 96, cap=False)
    lathe([(0, 8.5), (1.35, 8.6), (1.5, 8.75), (1.45, 8.95), (1.0, 9.1), (.92, 9.7), (1.05, 9.85), (1.05, 10.1), (.95, 10.2), (0, 10.2)], (0, 0, 0), (0, 0, 1), 'bellbrass', 48, cap=False)
    lathe([(0, 10.1), (.85, 10.15), (.98, 10.4), (.92, 10.8), (.72, 11.2), (.70, 11.6), (.95, 12.6), (1.28, 14.0), (1.42, 15.3), (1.38, 16.6), (1.15, 17.8), (.88, 18.7), (.80, 19.1), (.95, 19.45), (1.18, 19.9), (1.22, 20.35), (1.05, 20.85), (.6, 21.15), (0, 21.22)], (0, 0, 0), (0, 0, 1), 'turnedwood', 48, cap=False)
    tube([(.0, 0, 8.0), (.25, 0, 6.0), (.9, 0, 2.6)], .16, 'iron', 0, 10); lathe([(0, -.7), (.45, -.6), (.75, 0), (.7, .45), (.35, .8), (0, .9)], (1.0, 0, 2.1), (.2, 0, 1), 'iron', 24, cap=False)


stuff('capeplastic', (.030, .029, .030), .42, edge=((.10, .10, .10), .5, .5, 0), scratch=.7, dirt=.6, grain=('cast', 22, .05), dust=.08, var=.1)
stuff('tapelabel', (.60, .55, .42), .75, image='tape', dirt=.8, scratch=.35, grain=('paper', 14, .10), edge=((.35, .30, .22), .5, .9, 0), var=.2, reach=.4)
stuff('reelwhite', (.60, .58, .52), .5, dirt=.6, reach=.3); stuff('tapebrown', (.045, .022, .012), .22, dirt=.2); stuff('steelbit', (.42, .42, .42), .35, 1, spots=((.10, .04, .015), .2)); stuff('felt', (.12, .07, .04), .95)


@prop('SM_Bedtime_Tape', cam=(24, 42), fit=1.02)
def tape():
    """a cassette somebody made for a child, lying on its back"""
    im, p = paint('tape', 1024, 512, (214, 200, 160)); r = np.random.default_rng(2)
    for y in range(3): p.line([(40, 118 + y * 58), (984, 118 + y * 58)], fill=(150, 130, 100), width=3)
    p.rectangle([0, 0, 1024, 30], fill=(150, 52, 40)); p.rectangle([0, 395, 1024, 512], fill=(150, 52, 40)); p.text((36, 34), 'A', font=font('sans', 74), fill=(120, 36, 28)); p.text((790, 446), '60 MIN', font=font('sans', 40), fill=(224, 208, 168), anchor='lm')
    p.text((130, 26), 'bedtime story', font=font('caveat', 104), fill=(28, 34, 78)); p.text((330, 128), 'one more, then sleep', font=font('caveat', 62), fill=(40, 44, 82)); done('tape', im)
    w, h, t = 10.2, 6.4, .88
    holes = [Point(s * 2.12, .35).buffer(.52, quad_segs=10) for s in (1, -1)]; win = rect(-1.35, -.25, 1.35, .95, .15); body = rect(-w / 2, -h / 2, w / 2, h / 2, .35)
    for z, s in ((t, 1),): panel(body.difference(unary_union(holes + [win])), lambda u, v: (-v, u, t), t * .49, 'capeplastic', .06, 1.0)
    panel(affinity.scale(body, 1, -1, origin=(0, 0)).difference(unary_union([affinity.scale(q, 1, -1, origin=(0, 0)) for q in holes])), lambda u, v: (v, u, 0), t * .49, 'capeplastic', .06, 1.0)
    trap = poly([(-3.35, -h / 2 + .02), (3.35, -h / 2 + .02), (3.0, -h / 2 + 1.45), (-3.0, -h / 2 + 1.45)], .08); hs = [Point(x, -h / 2 + y).buffer(r_, quad_segs=8) for x, y, r_ in ((-2.2, .45, .20), (2.2, .45, .20), (-1.1, .55, .16), (1.1, .55, .16))]
    panel(trap.difference(unary_union(hs)), lambda u, v: (-v, u, t + .14), .20, 'capeplastic', .05, .8)
    lab = rect(-4.65, -1.45, 4.65, 2.85, .18).difference(unary_union([rect(-3.05, -.42, 3.05, 1.12, .50)])); o = panel(lab, lambda u, v: (-v, u, t + .012), .012, 'tapelabel', .004, .8, back=False)
    u = o.data.uv_layers.new(name='L').data
    for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; u[l.index].uv = (.5 + c.y / 9.3 * -1 * -1, (-c.x + 1.45) / 4.3)
    for s, full in ((1, 1.75), (-1, 1.02)):          # one side nearly wound off
        cy = s * 2.12; lathe([(.50, .72), (full, .72), (full, .30), (.50, .30)], (-.35, cy, 0), (0, 0, 1), 'tapebrown', 64, cap=False)
        lathe([(.62, .80), (.62, .25), (.40, .25), (.40, .80), (.62, .80)], (-.35, cy, 0), (0, 0, 1), 'reelwhite', 36, cap=False)
        for i in range(6): a = i * T / 6 + s * .3; box((-.35 + .33 * cos(a), cy + .33 * sin(a), .52), (.17, .10, .5), 'reelwhite', .02, (0, 0, math.degrees(a)))
    sheet(lambda s, q: (-(-.25 + 1.2 * q), -1.35 + 2.7 * s, t - .10), 'glass')
    box((h / 2 - .08, 0, .45), (.10, 9.0, .40), 'tapebrown', .01); box((h / 2 - .02, 0, .45), (.14, .8, .42), 'felt', .04)
    for x, y in ((-2.75, 4.7), (-2.75, -4.7), (2.75, 4.7), (2.75, -4.7), (1.95, 0)): lathe([(0, .02), (.10, .02), (.13, .05), (.20, .05), (.22, 0)], (x, y, t + (.14 if y == 0 else 0)), (0, 0, 1), 'steelbit', 16, cap=False)
    lay([o for o in bpy.data.objects], rot=(0, 0, 180))


stuff('wax', (.62, .52, .34), .42, var=.10, dirt=.40, dust=.15, grain=('cast', 1.2, .5), smudge=.3, wax=.35); stuff('waxwet', (.66, .50, .26), .12, var=.05, dirt=.1, wax=.5); stuff('wick', (.012, .010, .009), .95); stuff('waxred', (.17, .012, .010), .38, dirt=.5)
stuff('gilt', (.62, .40, .12), .34, 1, edge=((.30, .22, .12), .3, .6, .6), dirt=.2)


@prop('SM_Altar_Candle', cam=(20, 14), size=1024)
def candle():
    """a church candle that has burned a third of the way: a cross with five wax nails, runs down the side"""
    R = 3.6; H = 19.0; n = 96; k = 70; V = []; F = []
    def rim(a): return H + .55 * noise3((cos(a) * 1.3, sin(a) * 1.3, 0), 1) + (-1.3 if abs((a - 2.2 + math.pi) % T - math.pi) < .22 else 0) * cos(min(1, abs((a - 2.2 + math.pi) % T - math.pi) / .22) * math.pi / 2)
    runs = [(2.2, 13.5, .55, .50), (2.75, 7.0, .36, .34), (1.75, 9.5, .30, .30), (4.6, 5.5, .42, .36), (5.3, 10.0, .30, .28), (.35, 4.0, .30, .30), (3.35, 3.2, .25, .25)]
    for j in range(k + 1):
        t = j / k
        for i in range(n):
            a = i * T / n; top = rim(a); z = top * t; q = R * (1 - .012 * sin(z * .9)) + .035 * noise3((3 * cos(a), 3 * sin(a), z * .4), 1.2)
            for ra, L_, w, h in runs:
                da = abs((a - ra - .05 * sin(z * 1.1) + math.pi) % T - math.pi) * R; end = top - L_
                if da < w * 2 and z > end - w: f = math.exp(-(da / (w * .62)) ** 2) * min(1, max(0, (z - end + w) / w)) ** .5 * (1 + .9 * math.exp(-((z - end - w * .4) / (w * 1.1)) ** 2)); q += h * f * (.75 + .25 * noise3((z, ra, 0), 1.3))
            V.append((q * cos(a), q * sin(a), z))
    for r_, dz in ((.93, .16), (.84, .05), (.76, -.35), (.70, -.75)):
        for i in range(n): a = i * T / n; V.append((R * r_ * cos(a), R * r_ * sin(a), (rim(a) if r_ > .8 else H - .1) + dz))
    m = k + 5; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [list(range(n))[::-1]]; add(V, F, 'wax')
    lathe([(2.6, .0), (1.6, -.10), (.8, -.06), (.25, .10), (0, .2)], (0, 0, H - .80), (0, 0, 1), 'waxwet', 64, cap=False)
    tube([(0, 0, H - 1), (.02, 0, H - .1), (.12, .03, H + .45), (.30, .05, H + .75)], .075, 'wick', 0, 8)
    fl = lathe([(0, 0), (.20, .12), (.38, .5), (.44, .95), (.36, 1.6), (.20, 2.5), (.08, 3.2), (0, 3.7)], (.18, .02, H + .35), (0, 0, 1), 'flame', 20, cap=False)
    on = lambda u, v, d=0: (-(R + d) * cos(u / R), (R + d) * sin(u / R), v)           # u to the right, seen from the front
    for a, b in ((rect(-.32, 3.2, .32, 14.2, .05), 0), (rect(-2.4, 9.6, -.30, 10.24, .05), 0), (rect(.30, 9.6, 2.4, 10.24, .05), 0)): panel(a, lambda u, v: on(u, v, .05), .25, 'gilt', .05, .25)
    for u, v in ((0, 9.92), (0, 13.0), (0, 5.0), (-1.9, 9.92), (1.9, 9.92)): c = Vector(on(u, v, .08)); lathe([(.36, 0), (.36, .10), (.28, .22), (0, .26)], c, (c.x, c.y, 0), 'waxred', 20, cap=False)


stuff('bookcloth', (.055, .085, .062), .78, edge=((.30, .27, .20), .85, .9, 0), dirt=.6, grain=('weave', 5, .35), scratch=.35, var=.25, radius=.14)
stuff('pageedge', (.52, .45, .31), .9, grain=('brush_x', 14, .7), dirt=.55, var=.2); stuff('page', (.62, .56, .42), .88, image='register', dirt=.55, var=.12, grain=('paper', 5, .12), reach=.8)
stuff('ribbon', (.16, .014, .016), .6, grain=('weave', 7, .2)); stuff('penblack', (.012, .012, .014), .22, scratch=.4, dirt=.4); stuff('penmetal', (.55, .42, .18), .25, 1, dirt=.4)


def register():
    """two pages of a motel's guest book: everybody has a time in, nobody a time out, and two lines are left"""
    im, p = paint('register', 2048, 1400, (212, 198, 160)); r = np.random.default_rng(11); names = ['R. Halloran', 'Mr & Mrs Teague', 'Lou Vance', 'C. Abbott + 2', 'Dorothy Pike', 'The Marsh family', 'J. Okafor', 'E. Lindqvist', 'Sam Burdett', 'no name given', 'Rose Keane', 'P. & T. Moreau', 'W. Stroud', 'Ada Finch', 'Bill Rourke', 'M. Castellano', 'H. Nyberg', 'Anna, just Anna', 'G. Whitlock', 'the Dorsey boys', 'Frances Hale', 'K. Pruitt']
    towns = ['Pinegate', 'Harlow', 'Cold Spring', 'Pinegate', 'Mercer', 'Ansel', 'Tully', 'Harlow', 'Port Ansel', 'the coast', 'Mercer']; hands = ['caveat', 'cedarville-cursive', 'homemade-apple']; inks = [(26, 32, 74), (30, 28, 30), (24, 40, 90), (70, 24, 26)]
    for side in (0, 1):
        x = 40 + side * 1024; p.text((x + 470, 62), 'GUEST REGISTER' if side == 0 else 'PLEASE SIGN IN AND OUT', font=font('serif', 46), fill=(92, 44, 34), anchor='mm'); p.line([(x, 104), (x + 944, 104)], fill=(92, 44, 34), width=4)
        for c, t in ((10, 'NAME'), (430, 'FROM'), (640, 'IN'), (800, 'OUT')): p.text((x + c, 118), t, font=font('sans', 26), fill=(92, 44, 34))
        for c in (418, 628, 788): p.line([(x + c, 108), (x + c, 1330)], fill=(168, 120, 100), width=2)
        for i in range(14):
            y = 160 + i * 84; p.line([(x, y + 78), (x + 944, y + 78)], fill=(120, 140, 160), width=2); k = side * 14 + i
            if k >= 22 and not k < 26: continue                       # two lines left
            nm = names[k % 22]; h = hands[int(r.integers(3))]; ink = inks[int(r.integers(4))]; sz = {'caveat': 66, 'cedarville-cursive': 46, 'homemade-apple': 38}[h]; dy = int(r.integers(-4, 6)); g = font(h, sz)
            if k >= 22: nm = ['T. Garrity', 'Joan Bell', 'somebody’s wife', 'V. Osk'][k - 22]
            while p.textlength(nm, font=g) > 395: sz -= 2; g = font(h, sz)
            p.text((x + 12, y + 44 + dy), nm, font=g, fill=ink, anchor='lm'); g = font(h, int(sz * .8)); p.text((x + 434, y + 46 + dy), towns[int(r.integers(len(towns)))], font=g if p.textlength('Cold Spring', font=g) < 185 else font(h, int(sz * .6)), fill=ink, anchor='lm'); p.text((x + 652, y + 46 + dy), '%d:%02d' % (r.integers(1, 12), r.integers(0, 12) * 5), font=font('caveat', 52), fill=ink, anchor='lm')
    from PIL import ImageFilter
    st = im.copy(); q = __import__('PIL.ImageDraw', fromlist=['x']).Draw(st); q.ellipse([1500, 1010, 1770, 1280], outline=(150, 118, 70), width=16); st = st.filter(ImageFilter.GaussianBlur(5)); from PIL import Image; im = Image.blend(im, st, .45); done('register', im)


def openbook(w, h, thick, left, m='page', cover='bookcloth', edge='pageedge', lap=.6, arch=1.0):
    """a book lying open, its top away from you: w and h of one page, `left`: how many of the pages have been turned. x goes to the reader"""
    for s in (-1, 1):            # -1 is the left page (reader looks along +x from -x, so left is +y)
        t = thick * (left if s < 0 else 1 - left); N_ = 28
        z = lambda q: .25 + (t * min(1, .18 + q * 6) ** .5 + arch * .55 * (q * 3.2) * math.exp(-q * 4.2)) * (1 - .06 * q)
        Y = lambda q: -s * w * q
        o = sheet(lambda a, b, s=s, z=z: (h / 2 - h * b if False else -h / 2 + h * b, Y(a if s > 0 else 1 - a), z(a if s > 0 else 1 - a) + .03 * noise3((a * 3, b * 3, s), 1.5)), m, 40, 14, (.5, 1) if s > 0 else (0, .5))
        q = np.linspace(0, 1, N_); top = [(Y(a), z(a) - .02) for a in q]; V = [(x, y, zz) for x in (-h / 2, h / 2) for y, zz in top] + [(x, y, .22) for x in (-h / 2, h / 2) for y, zz in top]
        F = [(i, i + 1, 2 * N_ + i + 1, 2 * N_ + i) for i in range(N_ - 1)] + [(N_ + i + 1, N_ + i, 3 * N_ + i, 3 * N_ + i + 1) for i in range(N_ - 1)] + [(N_ - 1, 2 * N_ - 1, 4 * N_ - 1, 3 * N_ - 1)]; add(V, F, edge)
        box((0, -s * (w / 2 + lap / 2 + .25), .11), (h + 2 * lap, w + lap - .1, .24), cover, .09)
    box((0, 0, .08), (h + 2 * lap, 1.4, .16), cover, .06)


@prop('SM_Guest_Book', 2048, cam=(12, 48), fit=.92)
def guest_book():
    register(); openbook(21, 28, 3.0, .62); w = [(14.2, -.6, 2.4), (15.2, -.8, .5), (17.5, -1.2, .1), (20, -.4, .1), (22, .6, .1)]
    sweep(smooth_path([(-13.5, -.35, 1.6), (0, -.35, 1.62), (13.6, -.4, 1.7), (15.2, -.7, .35), (18.2, -1.4, .08), (21.5, -.3, .08)], 2.0), [(-.3, 0), (.3, 0), (.3, .035), (-.3, .035)], 'ribbon')
    with made() as pen:
        lathe([(0, 0), (.05, .02), (.10, .5), (.30, 1.5), (.40, 1.7), (.42, 6.5), (.46, 6.6), (.46, 7.0), (.42, 7.1), (.42, 13.0), (.30, 13.4), (0, 13.5)], (0, 0, 0), (0, 1, 0), 'penblack', 28, cap=False); lathe([(.05, 0), (.10, .5), (.31, 1.5), (.42, 1.68), (.44, 1.9), (.40, 1.95)], (0, 0, 0), (0, 1, 0), 'penmetal', 28, cap=False); lathe([(.47, 6.6), (.50, 6.7), (.50, 6.95), (.47, 7.0)], (0, 0, 0), (0, 1, 0), 'penmetal', 28, cap=False); box((0, 10.6, .55), (.28, 4.2, .10), 'penmetal', .04)
    lay(pen, (-3.5, -16.8, 2.62), (-1.5, 0, 34))


stuff('babywhite', (.60, .60, .57), .42, edge=((.40, .39, .35), .4, .6, 0), dirt=.75, scratch=.45, grain=('cast', 26, .05), smudge=.4, var=.12); stuff('babyblue', (.15, .30, .42), .45, dirt=.6, scratch=.4, grain=('cast', 26, .05)); stuff('blackhole', (.006, .006, .006), .9, dirt=0)
stuff('rubberblack', (.020, .020, .021), .72, grain=('cast', 18, .1), dust=.2); stuff('printed', (.05, .10, .15), .5, dirt=.2)


def grille(cx, cz, r, x, m='blackhole'):
    """rows of small holes on a face that looks to -X"""
    for i in range(-6, 7):
        for j in range(-6, 7):
            y, z = i * .42 + (j % 2) * .21, j * .37
            if math.hypot(y, z) < r: lathe([(0, .012), (.12, .012), (.145, .004), (.15, 0)], (x(cx + y, cz + z) if callable(x) else x, cx + y, cz + z), (-1, 0, 0), m, 10, cap=False)


def face(w, h, d, top, e):
    """where the front of a shell is, at a place y, z on it"""
    def f(y, z):
        t = z / h; r = 1 - (1 - top) * t ** 1.6; c = math.sqrt(max(0, 1 - max(0, (t - .82) / .18) ** 2)) * .75 + .25; s = min(.999, abs(2 * y / (w * c * r)) ** (e / 2)); return -d / 2 * (1 - s * s) ** (1 / e) * c * (r * .4 + .6)
    return f


def shell(w, h, d, m, top=.7, e=3.2):
    """a moulded case standing up: wider at the foot"""
    V = []; n = 56; k = 26
    for j in range(k + 1):
        t = j / k; z = h * t; r = (1 - (1 - top) * t ** 1.6); c = min(1, math.sqrt(max(0, 1 - (1 - min(1, t / .10)) ** 2)) * .12 + .88, math.sqrt(max(0, 1 - max(0, (t - .82) / .18) ** 2)) * .75 + .25)
        for i in range(n): a = i * T / n; f = lambda q: math.copysign(abs(q) ** (2 / e), q); V.append((d / 2 * f(cos(a)) * c * (r * .4 + .6), w / 2 * f(sin(a)) * c * r, z))
    add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)] + [list(range(n))[::-1], [k * n + i for i in range(n)]], m)


@prop('SM_Monitor_Parent', 1024, cam=(24, 14), tag='monitor')
def monitor_parent():
    """the half that listens: speaker, volume wheel, five lamps"""
    X = face(7.4, 11.5, 3.8, .86, 3.2); shell(7.4, 11.5, 3.8, 'babywhite', .86); panel(rect(-2.3, 6.5, 2.3, 7.5, .3), lambda u, v: (X(u, v) - .06, -u, v), .3, 'printed', .06, .3, back=False); grille(0, 3.6, 2.0, X)
    for i in range(5): lathe([(0, .10), (.13, .08), (.18, 0)], (X(-1.6 + i * .8, 7) - .06, -1.6 + i * .8, 7.0), (-1, 0, 0), 'ledgreen' if i < 2 else 'led' if i == 4 else 'printed', 14, cap=False)
    for y in (1.5, -1.5): box((X(y, 8.5) + .05, y, 8.5), (.5, 1.5, .6), 'babyblue', .22, seg=3)
    text('LISTENING', .50, 'printed', lambda a, c: (X(-a, 7.8 + c) - .012, -a, 7.8 + c * .9)); cyl((.3, -2.1, 10.6), (.45, -2.35, 21.5), .30, 'rubberblack', 18, .1, .20); lathe([(.55, 0), (.55, .8), (.40, 1.1), (0, 1.1)], (.3, -2.1, 10.3), (0, 0, 1), 'rubberblack', 20, cap=False)
    lathe([(0, .35), (1.0, .35), (1.12, .25), (1.12, 0)] , (.2, 3.35, 5.0), (0, 1, 0), 'babyblue', 40, cap=False)


@prop('SM_Monitor_Baby', 1024, cam=(-22, 16), tag='monitor')
def monitor_baby():
    """the half that is left with somebody: a microphone and a night light shaped like a moon"""
    shell(8.6, 9.0, 5.0, 'babywhite', .74, 2.6); X = face(8.6, 9.0, 5.0, .74, 2.6); grille(0, 2.5, 1.3, X); lathe([(0, .10), (.16, .08), (.20, 0)], (X(-2.6, 2.0) + .01, -2.6, 2.0), (-1, 0, 0), 'ledgreen', 14, cap=False)
    moon = Point(0, 5.9).buffer(1.35, quad_segs=16).difference(Point(.62, 6.25).buffer(1.10, quad_segs=16)); panel(moon, lambda u, v: (X(-u, v) - .10, -u, v), .35, 'bulb', .08, .3, back=False)
    cyl((.6, 1.7, 8.0), (1.0, 2.0, 13.5), .28, 'rubberblack', 18, .1, .18); box((-1.2, -1.2, .12), (2.4, 1.4, .24), 'rubberblack', .08)


stuff('slat', (.20, .105, .045), .52, grain=('wood_x', 2.0, .5), edge=((.36, .25, .15), .8, .75, 0), dirt=.65, scratch=.5, var=.25, radius=.14); stuff('slatred', (.24, .022, .016), .48, grain=('wood_x', 2.0, .4), edge=((.30, .18, .09), .9, .8, 0), dirt=.6, scratch=.6, radius=.14, var=.25)
stuff('runner', (.21, .018, .014), .45, .1, edge=((.30, .29, .28), .9, .35, 1), spots=((.10, .034, .013), .55), dirt=.5, scratch=.7, radius=.12); stuff('oldrope', (.30, .24, .15), .95, image='twist', clip=False, dirt=.7, grain=('knit', 3, .3))


def twist(name='twist', a=(196, 176, 130), b=(120, 98, 64), k=3, w=64):
    """three strands laid round each other, to go round a rope"""
    im, p = paint(name, w * 2, w, a); px = np.asarray(im).copy(); y, x = np.mgrid[0:w, 0:w * 2]; q = ((x / w / 2 + y / w) * k) % 1; s = np.clip(np.sin(q * np.pi), 0, 1) ** .6; px[..., :3] = (np.array(b) * .35 + (np.array(a) - np.array(b) * .35) * s[..., None]).astype('uint8'); from PIL import Image; done(name, Image.fromarray(px))


def rope(path, r, m, bend=1.0, n=9, lay_=1.6):
    """a tube with the picture of its strands running along it"""
    P = [Vector(p) for p in (smooth_path(path, bend) if bend else path)]; V, Q, F = [], [], []; u = None; L = 0
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = basis(t)[0] if u is None else (u - t * u.dot(t)).normalized(); w = t.cross(u); L += (p - P[i - 1]).length if i else 0
        for j in range(n + 1): a = j * T / n; V.append(p + (u * cos(a) + w * sin(a)) * r); Q.append((L / (r * 2 * lay_ * 1.6), j / n))
    k = n + 1; F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(P) - 1) for j in range(n)]; o = skin(V, F, Q, m); add([V[j] for j in range(n)], [list(range(n))[::-1]], m); add([V[(len(P) - 1) * k + j] for j in range(n)], [list(range(n))], m); return o


@prop('SM_Child_Sled', 2048, cam=(38, 26), ground='snow', fit=.86)
def sled():
    """a wooden sled on steel runners, its rope thrown on it. The front looks to -X"""
    H = 14.0; L = 96
    for y, w, m, a, b in ((0, 9.0, 'slatred', -47, 44), (9.2, 7.2, 'slat', -36, 44), (-9.2, 7.2, 'slat', -36, 44), (17.0, 6.0, 'slat', -26, 42), (-17.0, 6.0, 'slat', -26, 42)):
        o = poly([(a + 2.5, -w / 2), (b, -w / 2), (b, w / 2), (a + 2.5, w / 2), (a, w / 4), (a, -w / 4)], .8); extrude(affinity.translate(o, 0, y), 1.5, m, .25, axis='z', at=H)
    for x in (-24, 4, 34): box((x, 0, H - 1.9), (4.2, 39 if x > -20 else 36, 2.2), 'slat', .35)
    box((-41, 0, H + 1.9), (4.0, 46, 1.9), 'slat', .6, (0, 0, 7)); lathe([(0, .5), (.7, .45), (1.1, .15), (1.2, 0)], (-41, 0, H + 2.85), (0, 0, 1), 'steelbit', 20, cap=False)
    text('SNOW BIRD', 6.0, 'gilt', lambda a, c: (-2 + a, c, H + .78 + .004))
    for s in (1, -1):
        y = s * 16.5; P = smooth_path([(47, y, 5.5), (45, y, 1.0), (-30, y, .8), (-46, y * .98, 3.2), (-54, y * .92, 9.5), (-51, y * .86, H + 1.0), (-42, y * .9, H + .9)], 9, 10); sweep(P, [(-.22, -.8), (.22, -.8), (.22, .8), (-.22, .8)], 'runner', bevel=.08)
        for x in (-24, 4, 34):
            tube([(x - 5, y, 1.6), (x - 3, y, H - 3.2), (x + 3, y, H - 3.2), (x + 5, y, 1.6)], .55, 'runner', 2.0, 10); bolt((x, y, H + .02), (0, 0, 1), .55, 'steelbit')
    for y in (0, 9.2, -9.2, 17, -17):
        for x in (4, 34): lathe([(0, .16), (.35, .13), (.5, 0)], (x, y, H + .78), (0, 0, 1), 'steelbit', 12, cap=False)
    twist(); r = np.random.default_rng(5); K = [(-41, 21, H + 3.0)]
    for i in range(46): a = i * .42; q = 9.5 + 2.0 * sin(i * 1.7); K.append((12 + q * 1.5 * cos(a), q * sin(a) * .95, H + 1.3 + i * .055 + .4 * sin(i * 2.3) ** 2))
    K += [(-10, -12, H + 1.7), (-28, -17, H + 2.4), (-41, -21, H + 3.0)]; rope(K, .5, 'oldrope', 5)
    for s in (1, -1): rope([(-41 + 1.6 * cos(a), s * 21 + .0, H + 1.9 + 1.7 * sin(a)) for a in np.linspace(0, T * 1.02, 16)], .5, 'oldrope', 0)
