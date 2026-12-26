"""Everything flat in the farmhouse kitchen: the wallpaper (four states of wear, 64 cm each), old photographs, calendar, clock, sampler, labels.
SPOT as in signs.py. python farmhouse_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
from textures import noise, step, save, N
S = 2048
BOX = {'wall%d' % i: (i * 512, 0, i * 512 + 512, 512) for i in range(4)}
BOX.update({'photo%d' % i: (i * 292, 516, i * 292 + 288, 876) for i in range(7)})
BOX.update({'back': (0, 880, 288, 1240), 'calendar': (292, 880, 612, 1330), 'clock': (616, 880, 936, 1200), 'sampler': (940, 880, 1400, 1220), 'dial': (1404, 880, 1804, 1050), 'note': (1404, 1054, 1804, 1354), 'marks': (1808, 880, 1928, 1600), 'seed': (1932, 880, 2044, 1050),
            'tin0': (0, 1244, 288, 1404), 'tin1': (0, 1408, 288, 1568), 'tin2': (0, 1572, 288, 1732), 'news': (292, 1334, 792, 1994), 'almanac': (796, 1224, 1076, 1584), 'recipe': (1080, 1224, 1400, 1424), 'cloth': (796, 1602, 1236, 2042), 'mat': (1240, 1604, 1680, 2044), 'flourbag': (1684, 1604, 2044, 2044)})
BOX.update({'peg%d' % i: (1080 + 162 * (i % 2), 1430 + 56 * (i // 2), 1080 + 162 * (i % 2) + 158, 1430 + 56 * (i // 2) + 52) for i in range(6)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
for i in range(4): a, b, c, d = BOX['wall%d' % i]; SPOT['wall%d' % i] = ((a + 6) / S, 1 - (d - 6) / S, (c - 6) / S, 1 - (b + 6) / S)      # the picture runs on past its edge
INK, RED = (38, 30, 30), (120, 28, 22)

def wallpaper():
    """500 pixels that meet at the edges: a faded stripe, sprigs of small flowers between."""
    k, n = 2, 500; im = Image.new('RGB', (n * k, n * k), (166, 152, 116)); d = ImageDraw.Draw(im); r = np.random.default_rng(3)
    for i in range(8):
        x = i * n * k / 8; d.rectangle((x, 0, x + n * k / 16, n * k), (157, 146, 112)); d.line((x, 0, x, n * k), (124, 118, 92), 2); d.line((x + 4, 0, x + 4, n * k), (142, 132, 102), 1); d.line((x + n * k / 16, 0, x + n * k / 16, n * k), (124, 118, 92), 2)
    def sprig(x, y, f):
        for ox in (-n * k, 0, n * k):
            for oy in (-n * k, 0, n * k):
                P = lambda a, b: (x + ox + f * a * k, y + oy + b * k); d.line([P(0, 17), P(2, 8), P(0, -2), P(-3, -12)], (92, 100, 70), 3); d.line([P(1, 8), P(9, 0)], (92, 100, 70), 2); d.line([P(0, 3), P(-9, -2)], (92, 100, 70), 2)
                for a, b, q in ((6, 11, 4), (-6, 8, 4), (8, 5, 3)): c = P(a, b); d.ellipse((c[0] - q * 1.7 * k / 2, c[1] - q * k / 2, c[0] + q * 1.7 * k / 2, c[1] + q * k / 2), (106, 114, 82))
                for a, b, q in ((-3, -14, 5), (10, -2, 4), (-10, -4, 4)):
                    for t in range(5): c = P(a + q * .62 * math.cos(t * 1.257), b + q * .62 * math.sin(t * 1.257)); e = q * .55 * k; d.ellipse((c[0] - e, c[1] - e, c[0] + e, c[1] + e), (140, 74, 60) if q == 5 else (124, 92, 88))
                    c = P(a, b); d.ellipse((c[0] - 3, c[1] - 3, c[0] + 3, c[1] + 3), (176, 146, 84))
    for i in range(8):
        for j in range(5): sprig((i + .75) * n * k / 8, (j + .5 * (i % 2) + .25) * n * k / 5, 1 if (i + j) % 2 else -1)
    return np.asarray(im.resize((n, n), 1).filter(ImageFilter.GaussianBlur(.5))).astype(float)

def tabletop(folder):
    """Farmtop: the table's own five boards seen from above, and the flour on them. Across the picture runs y from -100 to 100, down it x from -42 to 42."""
    pine = (np.asarray(Image.open(folder + '/T_Pine_D.png').convert('RGB')) / 255.) ** 2.2; X, Y = np.meshgrid((np.arange(N) + .5) / N * 84.5 - 42.25, (np.arange(N) + .5) / N * 200 - 100, indexing='ij'); at = lambda a, b: pine[(b / 120 * N).astype(int) % N, (a / 120 * N).astype(int) % N]
    i = np.clip((X + 42) // 16.8, 0, 4).astype(int); wood = at(Y + 37 * i, X + 23 * i) * np.array([.78, .70, .58]) * np.array([.94, 1.04, .98, 1.06, .92])[i][..., None]; end = np.abs(Y) > 92; wood[end] = (at(X, Y) * np.array([.74, .66, .54]))[end]
    joint = np.exp(-((np.abs((X + 42) % 16.8 - 8.4) - 8.4) / .16) ** 2) * ~end + np.exp(-((np.abs(Y) - 92) / .16) ** 2); wood *= (1 - .75 * np.clip(joint, 0, 1) - .12 * step(0, 1.4, noise(301, .15)))[..., None]
    def line(p, q): t = np.clip(((X - p[0]) * (q[0] - p[0]) + (Y - p[1]) * (q[1] - p[1])) / ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2), 0, 1); return np.hypot(X - p[0] - t * (q[0] - p[0]), Y - p[1] - t * (q[1] - p[1]))
    big, mid_, fine = noise(302, .35, stretch=(.42, 1)), noise(303, .08, stretch=(.42, 1)), noise(304, .006, rough=.4, stretch=(.42, 1)); b = lambda x, y, sx, sy, p=2: np.exp(-(np.abs(X - x) / sx) ** p - (np.abs(Y - y) / sy) ** p)
    f = 1.9 * b(2, -62, 32, 28, 2.6) + .62 * b(2, -38, 38, 34) + .22 * b(-4, 4, 30, 34) + .05 * b(0, 40, 40, 40); f *= 1 + .42 * big + .20 * mid_
    way = np.hypot(X + 4, Y + 88); wipe = np.exp(-((way - 60) / 9) ** 4) * step(0, 1, (X + 38) / 16) * step(0, 1, (28 - X) / 16); f *= 1 - wipe * np.clip(.80 + .16 * np.sin(way * 2.1 + 2 * mid_) + .1 * mid_, 0, .97); f += .5 * np.exp(-((way - 71) / 2.2) ** 2) * step(0, 1, (X + 34) / 16) * step(0, 1, (24 - X) / 16)      # the arm that swept, and what it pushed before it
    for p, q in (((-9, -57), (-43, -63)), ((-8, -61), (-43, -68)), ((-9, -65), (-43, -73)), ((-12, -69), (-41, -77.6))): d = line(p, q) + .18 * mid_; f *= 1 - .90 * np.exp(-(d / .95) ** 4); f += .22 * np.exp(-((d - 1.5) / .4) ** 2) * (f > .1)      # four fingers
    ring = np.hypot(X - 22, Y + 24); f *= 1 - .75 * np.exp(-((ring - 10.4) / .7) ** 4); f *= 1 - .35 * (ring < 9.6); f *= 1 - .72 * np.exp(-((line((-20, -30), (10, -46)) + .4 * mid_) / 3.6) ** 4)      # a bowl, and where the pin rolled
    f = np.clip(f, 0, 2.2); c = 1 - np.exp(-2.6 * f); c = np.clip(c + (1.0 * fine + .30 * noise(305, .02, rough=.6, stretch=(.42, 1))) * np.sqrt(np.clip(c * (1 - c), 0, 1)), 0, 1); r = np.random.default_rng(7); c = np.maximum(c, (r.random((N, N)) < .035 * np.clip(3 * f, 0, 1)) * .8 * (c < .6)); c = c * (1 - .35 * np.clip(joint, 0, 1) * (f < .7))
    col = wood * (1 - c[..., None]) + np.array([.88, .86, .81]) * (1 + .035 * mid_ + .05 * fine)[..., None] * c[..., None]; deep = np.clip(f - .9, 0, 1.0) * (1 + .35 * mid_) * step(0, 1, line((-9, -57), (-43, -63)) / 9) * step(0, 1, line((-12, -69), (-41, -77.6)) / 9); save(folder, 'Farmtop', col, .9 * c * fine + 1.6 * c * mid_ * np.clip(f, 0, 1) - 1.2 * joint * (1 - c), .5, np.clip(.56 + .38 * c, 0, 1)); np.save(folder + '/Farmtop_deep.npy', deep.reshape(256, 4, 256, 4).mean((1, 3)))
def paint(folder):
    im = Image.new('RGBA', (S, S), (70, 60, 48, 255)); r = np.random.default_rng(14)
    def size(k): a, b, c, d = BOX[k]; return c - a, d - b
    def page(k, c): p = Image.new('RGB', size(k), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.18, blur=.6, edge=.25):
        w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); y, x = np.mgrid[0:h, 0:w]
        e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 14.); q *= 1 - (age * n + edge * e)[..., None] * np.array([.7, 1., 1.5]); q += r.normal(0, 3, (h, w, 1)); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    # ---- the wall. 0: as it was hung, only yellowed; 1: rubbed by shoulders and hands; 2: water came down it; 3: torn to the plaster
    base = wallpaper(); n = 500; yy, xx = np.mgrid[0:n, 0:n] / n; hug = lambda a: np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) * a, 0, 1)
    N = lambda s, z, st=(1, 1): np.asarray(Image.fromarray(((noise(s, z, stretch=st) + 1.6) * 79).astype(np.uint8)).resize((n, n), 1)) / 79. - 1.6
    old = lambda q: q * (1 + .05 * N(301, .4) + .03 * N(302, .02))[..., None]
    for i in range(4):
        q = old(base)
        if i == 1: t = (hug(5) * step(-.5, .7, N(303, .3)) * .75)[..., None]; q = q * (1 - t) + np.array([138, 124, 94]) * t; g = (hug(6) * step(.2, 1.2, N(304, .2)) * .5)[..., None]; q = q * (1 - g) + np.array([74, 62, 44]) * g
        if i == 2: t = (hug(9) ** .5 * step(-.5, 1.3, N(305, .5, (6, .5))) * .5)[..., None]; q = q * (1 - t) + np.array([104, 80, 48]) * t; e = N(305, .5, (6, .5)); rim = (np.exp(-((e - .32) / .07) ** 2) * hug(9) * .22)[..., None]; q = q * (1 - rim) + np.array([58, 38, 20]) * rim
        if i == 3:
            f = (1 - np.hypot((xx - .52) / .40, (yy - .5) / .36)) + .28 * N(306, .22) + .10 * N(307, .04); hole = step(.02, .05, f) * (hug(12) > .2); lip = step(-.09, -.03, f) * (1 - hole) * (hug(12) > .2)
            q = q * (1 - .0 * lip[..., None]); q = q * (1 - lip[..., None]) + np.array([188, 178, 152]) * lip[..., None]; pl = np.array([128, 118, 98]) * (1 + .12 * N(308, .1) + .08 * N(309, .01))[..., None]; older = step(.22, .25, f + .12 * N(310, .1)); pl = np.where((older > .5)[..., None], pl, np.array([92, 108, 104]) * (1 + .1 * N(311, .05))[..., None]); sh = np.roll(f, 5, 0); pl = pl * (1 - .55 * step(.10, .02, sh))[..., None]; q = q * (1 - hole[..., None]) + pl * hole[..., None]
        q = np.pad(q, ((6, 6), (6, 6), (0, 0)), 'wrap'); im.paste(Image.fromarray(np.clip(q + r.normal(0, 2, (512, 512, 1)), 0, 255).astype(np.uint8)), BOX['wall%d' % i][:2])
    # ---- photographs: nobody in them has a face, the plate was moved or the light got in
    def sit(d, x, y, h, dark, wide=1., light=(178, 164, 136), blur=0): w = h * .20 * wide; d.polygon([(x - w * 1.25, y), (x - w * 1.15, y - h * .55), (x - w * .8, y - h * .70), (x + w * .8, y - h * .70), (x + w * 1.15, y - h * .55), (x + w * 1.25, y)], dark); d.rectangle((x - w * .28, y - h * .78, x + w * .28, y - h * .66), light); d.ellipse((x - w * .56, y - h * .99, x + w * .56, y - h * .73), light); d.pieslice((x - w * .64, y - h * 1.03, x + w * .64, y - h * .73), 180, 360, tuple(int(c * .7) for c in dark))
    sep = lambda v: (int(v * 1.0), int(v * .88), int(v * .68)); W, H = 288, 360
    for i in range(7):
        p, d = page('photo%d' % i, sep(172)); d.rectangle((0, 0, W, H), sep((168, 150, 184, 140, 160, 176, 150)[i]))
        if i == 0: d.polygon([(0, 250), (W, 236), (W, H), (0, H)], sep(120)); d.polygon([(50, 246), (50, 130), (140, 66), (232, 130), (232, 240)], sep(98)); d.rectangle((120, 180, 158, 244), sep(48)); [d.rectangle((x, 150, x + 26, 186), sep(56)) for x in (70, 186)]; [sit(d, 74 + 34 * j, 316 - (j % 2) * 5, (88, 96, 84, 62, 50)[j], sep(44 + 8 * (j % 3)), 1, sep(184)) for j in range(5)]          # the house with all of them before it
        if i == 1: d.ellipse((30, 30, 258, 330), sep(196)); sit(d, 144, 372, 300, sep(52), 1.3, sep(178))
        if i == 2: d.rectangle((0, 290, W, H), sep(110)); sit(d, 100, 330, 250, sep(46), 1.1, sep(190)); sit(d, 192, 334, 226, sep(150), 1.15, sep(196))
        if i == 3: d.rectangle((0, 230, W, H), sep(96)); d.rectangle((40, 120, 248, 232), sep(74)); [sit(d, 46 + 40 * j, 322, 118 - 7 * j, sep(52 + 10 * (j % 2)), 1.05, sep(182)) for j in range(6)]                                                              # six in a row, each a little smaller
        if i == 4: d.rectangle((0, 0, W, 200), sep(186)); d.polygon([(0, 210), (W, 190), (W, H), (0, H)], sep(140)); d.polygon([(60, 260), (72, 196), (176, 190), (214, 214), (222, 262)], sep(58)); [d.ellipse((x, 224, x + 60, 284), sep(38)) for x in (56, 168)]; sit(d, 124, 206, 70, sep(48), 1, sep(180))
        if i == 5: sit(d, 144, 380, 260, sep(84), 1.5, sep(196)); sit(d, 160, 372, 130, sep(206), 1.2, sep(206))
        if i == 6: d.rectangle((0, 250, W, H), sep(100)); d.rectangle((96, 60, 194, 292), sep(60)); d.rectangle((108, 74, 182, 292), sep(26)); sit(d, 146, 292, 140, sep(18), 1, sep(120))              # their own back door, open, somebody in it
        q = np.asarray(p.filter(ImageFilter.GaussianBlur(3.2))).astype(float); y, x = np.mgrid[0:H, 0:W]; v = np.hypot((x - W / 2) / W, (y - H / 2) / H); fog = np.asarray(Image.fromarray((r.random((6, 5)) * 255).astype(np.uint8)).resize((W, H), 3)) / 255.; q = q * (1 - .5 * v ** 2)[..., None]; q = q + (np.array([206, 188, 150]) - q) * (.55 * step(.62, 1., fog))[..., None]; put('photo%d' % i, Image.fromarray(np.clip(q * .86, 0, 255).astype(np.uint8)), .25, .8)
    p, d = page('back', (112, 88, 58)); d.rectangle((8, 8, 279, 351), outline=(84, 62, 40), width=3); d.line((20, 60, 268, 60), (60, 58, 54), 3); d.text((60, 180), 'not one', (40, 36, 60), font('hand', 54)); d.text((60, 232), 'of ours', (40, 36, 60), font('hand', 54)); put('back', p, .35)
    p, d = page('calendar', (214, 204, 176)); d.rectangle((0, 0, 320, 190), (96, 110, 112)); d.polygon([(0, 190), (0, 120), (90, 70), (190, 128), (320, 84), (320, 190)], (172, 178, 176)); d.polygon([(130, 160), (130, 130), (158, 110), (186, 130), (186, 160)], (84, 38, 30)); mid(d, 320, 10, 'HOLLIS FEED & SEED', font('serif', 26), (226, 218, 196)); mid(d, 320, 196, 'DECEMBER', font('serif', 34), RED)
    for i in range(31): x, y = 14 + (i + 2) % 7 * 43, 240 + (i + 2) // 7 * 41; d.rectangle((x, y, x + 41, y + 39), outline=(150, 140, 120)); d.text((x + 4, y + 2), str(i + 1), INK, font('sans', 17)); d.line((x + 5, y + 34, x + 36, y + 8), (44, 44, 92), 4)      # every day crossed out, to the end
    put('calendar', p)
    p, d = page('clock', (52, 34, 20)); d.ellipse((6, 6, 314, 314), (214, 202, 168)); d.ellipse((22, 22, 298, 298), outline=(90, 76, 56), width=2)
    for m in range(60): a = m * math.pi / 30; d.line([160 + 138 * math.sin(a), 160 - 138 * math.cos(a), 160 + 130 * math.sin(a), 160 - 130 * math.cos(a)], INK, 2 if m % 5 else 5)
    for m, t in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')): a = m * math.pi / 6; f = font('serif', 32); d.text((160 + 108 * math.sin(a) - d.textlength(t, f) / 2, 160 - 108 * math.cos(a) - 18), t, INK, f)
    put('clock', p, .3, .6, .05)
    p, d = page('sampler', (196, 184, 152)); d.rectangle((14, 14, 445, 325), outline=RED, width=5); [d.text((26 + 26 * i, 24), '+', RED, font('mono', 26)) for i in range(16)]; mid(d, 460, 62, 'BLESS THIS HOUSE', font('mono', 38), (60, 74, 60)); mid(d, 460, 118, 'AND ALL WHO', font('mono', 38), (60, 74, 60)); mid(d, 460, 174, 'COME BACK TO IT', font('mono', 38), (60, 74, 60)); [d.polygon([(x, 296), (x + 14, 250), (x + 28, 296)], (70, 88, 64)) for x in (60, 100, 340, 380)]; d.rectangle((200, 256, 260, 296), RED); d.polygon([(192, 256), (230, 228), (268, 256)], (90, 60, 40)); q = np.asarray(p).copy(); q[::4] = (q[::4] * .84).astype(np.uint8); q[:, ::4] = (q[:, ::4] * .88).astype(np.uint8); put('sampler', Image.fromarray(q), .25, .4)
    p, d = page('dial', (232, 176, 84)); [d.text((20 + 60 * i, 24), t, (60, 26, 10), font('sans', 28)) for i, t in enumerate(('55', '60', '70', '90', '120', '160'))]; [d.line((24 + 12 * i, 70, 24 + 12 * i, 86 if i % 5 else 98), (60, 26, 10), 3) for i in range(30)]; d.line((286, 14, 286, 150), (150, 20, 10), 5); d.text((24, 112), 'KILOCYCLES', (90, 44, 18), font('sans', 24)); put('dial', p, .2, .8, .5)
    p, d = page('note', (206, 196, 166)); [d.line((0, 46 + 42 * i, 400, 46 + 42 * i), (150, 160, 168), 1) for i in range(6)]; [d.text((34, 8 + 42 * i), t, (36, 36, 70), font('hand', 40)) for i, t in enumerate(('Set one more.', 'There is always', 'one more on the', 'road. I will not', 'have it said again.'))]; put('note', p, .2)
    p, d = page('marks', (158, 156, 136))
    for i, (y, t) in enumerate(((640, "Ed '61"), (560, "Ed '63"), (500, "Ruth '64"), (430, "Ed '66"), (340, "Ruth '69"), (250, "Ed '70"), (60, '?'), (52, "'87"), (56, "'99"), (50, "'14"), (54, "'25"))): d.line((0, y, 46 + 7 * i % 30, y - 1), (60, 56, 56), 3); (d.text((50, y - 14), t, (56, 52, 56), font('hand', 22)) if i < 6 else d.text((50, 66 + 24 * (i - 7)) if i > 6 else (52, 30), t, (50, 40, 44), font('hand', 24)))
    put('marks', p, .2, .5, .05)
    p, d = page('seed', (196, 178, 120)); d.rectangle((4, 4, 107, 165), outline=RED, width=3); mid(d, 112, 10, 'BEANS', font('serif', 24), RED); d.ellipse((30, 50, 80, 130), (60, 92, 50)); put('seed', p)
    for k, c, a, b in (('tin0', (106, 30, 24), 'PILOT', 'COFFEE'), ('tin1', (42, 66, 62), 'ALDER HILL', 'BAKING SODA'), ('tin2', (150, 116, 48), 'MAPLE', 'pure syrup')): p, d = page(k, c); d.rectangle((0, 12, 288, 18), (212, 196, 150)); d.rectangle((0, 142, 288, 148), (212, 196, 150)); mid(d, 288, 34, a, font('serif', 40), (222, 208, 166)); mid(d, 288, 88, b, font('serif', 32), (222, 208, 166)); put(k, p, .35)
    p, d = page('news', (170, 160, 134)); mid(d, 500, 10, 'The County Ledger', font('serif', 54), INK); d.line((16, 78, 484, 78), INK, 3); mid(d, 500, 86, 'STORM ENTERS NINTH DAY', font('serif', 36), INK); mid(d, 500, 128, 'Roads north are closed. Families urged to count.', font('thin', 20), INK)
    for c in range(3):
        for j in range(40):
            if c == 1 and j < 15: continue
            d.line((18 + 160 * c, 166 + 12 * j, 18 + 160 * c + int(r.integers(110, 146)), 166 + 12 * j), (92, 86, 78), 4)
    d.rectangle((178, 164, 324, 340), (96, 92, 84)); d.polygon([(178, 340), (178, 270), (240, 230), (324, 280), (324, 340)], (150, 146, 134)); put('news', p, .3)
    p, d = page('almanac', (186, 154, 70)); d.rectangle((10, 10, 269, 349), outline=INK, width=4); mid(d, 280, 24, 'THE', font('serif', 26), INK); mid(d, 280, 56, "COLDFIELD", font('serif', 40), INK); mid(d, 280, 104, 'ALMANAC', font('serif', 46), INK); d.ellipse((80, 176, 200, 296), RED); d.ellipse((100, 170, 216, 286), (186, 154, 70)); put('almanac', p, .3)
    p, d = page('recipe', (208, 198, 168)); [d.text((14, 6 + 30 * i), t, (44, 38, 64), font('hand', 30)) for i, t in enumerate(('Bread, 4 loaves', '- six cups flour', '- lard, salt', '- 4  6  9 loaves'))]; d.line((16, 24, 200, 24), (44, 38, 64), 2); put('recipe', p, .35)
    for i, t in enumerate(('Dad', 'Mother', 'Ed', 'Ruth', 'Grandpa', '')): p, d = page('peg%d' % i, (194, 182, 150) if t else (230, 226, 212)); mid(d, 158, 4, t, font('hand', 36), INK); put('peg%d' % i, p, .3 if t else .03, .5, .3 if t else .05)
    p, d = page('cloth', (186, 178, 160)); k = 440 / 11
    for i in range(11):
        for j in range(11):
            c = (i % 2) + (j % 2); d.rectangle((i * k, j * k, i * k + k, j * k + k), ((186, 178, 160), (140, 92, 82), (108, 36, 30))[c])
    put('cloth', p, .22, .8, .0)
    p, d = page('mat', (70, 60, 50))
    for q in range(20): c = ((92, 40, 32), (60, 70, 82), (120, 104, 74), (48, 44, 42), (84, 88, 62), (128, 88, 48))[(q * 5 + q // 3) % 6]; d.ellipse((q * 11, q * 11, 440 - q * 11, 440 - q * 11), c); [d.arc((q * 11 + 1, q * 11 + 1, 439 - q * 11, 439 - q * 11), a, a + 5, tuple(int(v * .6) for v in c), 9) for a in range(q * 7 % 12, 360, max(10, int(600 / (21 - q))))]
    put('mat', p, .25, .8, .0)
    p, d = page('flourbag', (150, 134, 108))
    for x in (0, 180): d.rectangle((x + 6, 60, x + 173, 250), (196, 184, 152)); d.rectangle((x + 6, 60, x + 173, 92), (44, 62, 92)); d.rectangle((x + 6, 218, x + 173, 250), (44, 62, 92)); d.ellipse((x + 62, 104, x + 118, 160), RED); [d.line((x + 90, 156, x + 90 + q, 112), (222, 206, 150), 3) for q in (-16, -8, 0, 8, 16)]; [d.text((x + 90 - d.textlength(t, font('serif', h)) / 2, y), t, c, font('serif', h)) for t, h, y, c in (('BIRCH HILL', 26, 62, (214, 204, 176)), ('FLOUR', 40, 164, INK), ('NET WT 5 LB', 20, 223, (214, 204, 176)))]; [d.line((x + 20, 290 + 14 * i, x + 160 - 23 * (i % 3), 290 + 14 * i), (110, 88, 62), 2) for i in range(8)]
    [d.line((0, y, 360, y + r.integers(-14, 14)), (150, 124, 88) if y % 2 else (188, 162, 122), 2) for y in r.integers(8, 430, 14)]; put('flourbag', p, .2, .8, .0); im.convert('RGB').save(folder + '/T_Farm_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1]); tabletop(sys.argv[1])
