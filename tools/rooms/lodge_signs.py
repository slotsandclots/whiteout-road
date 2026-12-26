"""Everything flat in the hunting lodge: the cards and the score of a game that stopped, a tag for every hat, brass plates, the guest book, rag rugs, a red plaid;
and the one surface only this room has, the short winter hair of a deer (Lodgehide). SPOT as in signs.py. python lodge_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
from textures import noise, step, mix, flat, save, N
S = 2048
BOX = {'rug': (0, 0, 700, 700), 'plaid': (704, 0, 1104, 400), 'map': (1108, 0, 1808, 500), 'rules': (704, 404, 1064, 884), 'score': (1068, 504, 1408, 954), 'guest': (1412, 504, 2032, 924), 'runner': (0, 704, 700, 1104), 'house': (0, 1108, 900, 1268), 'back': (1812, 0, 1932, 168),
       'photo0': (0, 1272, 420, 1572), 'photo1': (424, 1272, 844, 1572), 'photo2': (848, 1272, 1268, 1572), 'paint': (1272, 960, 1932, 1420), 'banner': (0, 1576, 1200, 1756), 'room': (704, 888, 1060, 948)}
BOX.update({'tag%d' % i: (1272 + 250 * (i % 3), 1424 + 154 * (i // 3), 1272 + 250 * (i % 3) + 246, 1424 + 154 * (i // 3) + 150) for i in range(5)})
BOX.update({'plate%d' % i: (320 * i, 1760, 320 * i + 316, 1840) for i in range(6)})
BOX.update({'face%d' % i: (124 * i, 1844, 124 * i + 120, 2012) for i in range(8)}); BOX.update({'key%d' % i: (1000 + 84 * i, 1844, 1000 + 84 * i + 80, 1924) for i in range(6)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
INK, RED, PAPER, PEN = (36, 32, 34), (134, 28, 22), (212, 204, 180), (34, 40, 84)

def hide(f):        # 14 cm of short hair, lying along v: each hair pale at the root, a dark band, a pale tip
    a = noise(301, .30, stretch=(26, .10), rough=.35); b = noise(302, .12, stretch=(9, .16), rough=.5); c = noise(303, .25); lock = noise(304, .05, stretch=(3, .4)); tip = step(.4, 1.3, noise(305, .05, stretch=(20, .7), rough=.2))
    k = .80 + .17 * a + .12 * b + .07 * c + .10 * lock; col = flat([.80, .77, .72]) * np.clip(k, .25, 1.2)[..., None]; col = mix(col, flat([.95, .90, .80]), .45 * tip); save(f, 'Lodgehide', np.clip(col, 0, 1), 2.6 * a + 2.0 * b + 2.4 * lock, .7, np.clip(.72 + .10 * a - .05 * tip, 0, 1), 0, np.clip(.82 + .16 * a, 0, 1))
    for k in ('D', 'N', 'ORM'): p = '%s/T_Lodgehide_%s.png' % (f, k); Image.open(p).resize((512, 512), 1).save(p)      # it lies on heads only

def braid(w, h, cols, r, round_=True):
    """Rags in many colours, plaited and sewn round and round."""
    y, x = np.mgrid[0:h, 0:w]; u, v = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2); q = np.hypot(u, v) if round_ else np.maximum(np.abs(u) * w - (w - h), np.abs(v) * h) / h; n = 15; t = np.clip(q, 0, .9999) * n; i = t.astype(int); f = t - i; a = np.arctan2(v, u) * (w / 2) * np.maximum(q, .05) / 13; side = np.sin(a * 2 + 6.28 * (f > .5) * .25 + i * 1.7)
    pick = r.integers(0, len(cols), (n, 40)); g = pick[i, ((np.arctan2(v, u) / 6.2832 + .5) * 5 + i * .37).astype(int) % 40]; base = np.array(cols, float)[g]; alt = np.array(cols, float)[(g + 1) % len(cols)]; m = (side > .25)[..., None]
    c = np.where(m, base, .55 * base + .45 * alt); c = c * (.50 + .50 * np.sin(np.pi * f) ** .6)[..., None] * (.80 + .20 * np.abs(side))[..., None]; c *= 1 - .3 * np.clip(noise(311, .3)[:h, :w] if h <= N and w <= N else 0, 0, 1)[..., None]; c += r.normal(0, 7, (h, w, 1)); return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))

def paint(folder):
    im = Image.new('RGBA', (S, S), (70, 60, 48, 255)); r = np.random.default_rng(41)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.18, blur=.6, edge=.25):
        w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); y, x = np.mgrid[0:h, 0:w]
        e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 14.); q *= 1 - (age * n + edge * e)[..., None] * np.array([.7, 1., 1.4]); q += r.normal(0, 3, (h, w, 1)); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    cols = [(112, 24, 20), (74, 16, 16), (60, 60, 62), (120, 112, 100), (36, 36, 42), (140, 40, 28), (88, 84, 80)]
    im.paste(braid(700, 700, cols, r), BOX['rug'][:2]); im.paste(braid(700, 400, [cols[i] for i in (2, 4, 0, 6, 1, 3)], r, False), BOX['runner'][:2])
    y, x = np.mgrid[0:400, 0:400]; s = lambda q: ((q // 50) % 2 == 0).astype(float); t = (x + y) % 6 < 3; a, b = s(x), s(y); q = np.where(t, a, b)[..., None]; c = np.array([128, 22, 18.]) * (1 - q) + np.array([20, 17, 18.]) * q; c *= (.86 + .14 * np.sin(x * 2.1) * np.sin(y * 2.1))[..., None]; im.paste(Image.fromarray(np.clip(c + r.normal(0, 4, (400, 400, 1)), 0, 255).astype(np.uint8)), BOX['plaid'][:2])
    # the ridge and the way down to the water; somebody drew the way they went
    p, d = page('map', (190, 184, 156)); g = np.asarray(Image.fromarray(((noise(312, .45) + 1.6) * 79).astype(np.uint8)).resize((700, 500), 1)) / 79. - 1.6; q = np.asarray(p).astype(float).copy(); q[(np.abs(g * 6 % 1 - .5) < .035)] = (140, 104, 70); q[:, 560:][g[:, 560:] < 5] = q[:, 560:][g[:, 560:] < 5] * .0 + (110, 134, 142); p = Image.fromarray(q.astype(np.uint8)); d = ImageDraw.Draw(p)
    d.text((26, 18), 'HARROW NOTCH & THE COAST', INK, font('serif', 34)); d.rectangle((150, 236, 172, 254), fill=INK); d.text((90, 262), 'lodge', INK, font('hand', 28)); d.text((586, 60), 'THE\nSEA', (40, 60, 80), font('hand', 34)); [d.line([(174 + 80 * i, 246 + 16 * math.sin(i)), (214 + 80 * i, 246 + 16 * math.sin(i + .5))], RED, 6) for i in range(5)]; d.text((330, 180), 'why this way?', RED, font('hand', 34)); [d.text(z, t_, INK, font('thin', 20)) for z, t_ in (((300, 380), '2210'), ((420, 110), '1840'), ((120, 420), '1655'))]; put('map', p, .25)
    p, d = page('rules', PAPER); mid(d, 360, 18, 'HOUSE RULES', font('serif', 40), INK); d.line((30, 72, 330, 72), INK, 3)
    for j, t_ in enumerate(('Boots off at the door.', 'Guns in the rack, unloaded.', 'Supper is at six.', 'Whoever burns the last log', '   brings in the next ten.', 'The deer keep your hat', '   until you go home.')): d.text((28, 92 + 50 * j), t_, INK, font('hand', 29))
    put('rules', p, .25)
    # the score: five players, four rounds, and nobody wrote down the fifth
    p, d = page('score', (218, 212, 190)); [d.line((0, 62 + 46 * j, 340, 62 + 46 * j), (150, 160, 180), 1) for j in range(9)]; names = ('Dot', 'Walt', 'Amir', 'Lou', 'Ted'); F = font('hand', 28)
    for i, t_ in enumerate(names): d.text((12 + 66 * i, 24), t_, PEN, font('hand', 30)); i and d.line((4 + 66 * i, 14, 4 + 66 * i, 440), (120, 110, 120), 2)
    for j, row in enumerate(((12, 4, 9, 20, 3), (8, 15, 2, 6, 11), (21, 7, 5, 14, 9), (3, '-', 16, 8, 2), (10, '-', '-', 5, 7), (6, '-', '-', '-', 13))): [d.text((24 + 66 * i, 70 + 46 * j), str(t_), PEN, F) for i, t_ in enumerate(row)]
    d.text((24, 70 + 46 * 6), '9', PEN, F); d.text((24, 388), 'my deal', PEN, font('hand', 32)); put('score', p, .15)
    p, d = page('guest', (222, 214, 190)); d.line((310, 0, 310, 420), (150, 140, 120), 4)
    for j, (n_, t_) in enumerate((('Dot Farley', 'three nights'), ('Walt Farley', 'three nights'), ('Amir S.', 'until the road opens'), ('Lou Pelkey', 'my birthday!'), ('+ Teddy, 8', 'his too'), ('', ''), ('', ''))): y0 = 60 + 48 * j; d.line((16, y0 + 34, 604, y0 + 34), (160, 170, 184), 1); d.text((24, y0), n_, PEN, font('hand', 30)); d.text((330, y0), t_, PEN, font('hand', 28))
    d.text((24, 14), 'GUESTS', INK, font('serif', 28)); d.text((330, 14), 'STAYING', INK, font('serif', 28)); put('guest', p, .15)
    p, d = page('house', (44, 16, 14)); d.rectangle((10, 10, 889, 149), outline=(190, 160, 104), width=4); mid(d, 900, 24, 'HARROW NOTCH LODGE', font('serif', 66), (206, 178, 120)); mid(d, 900, 100, 'hunting parties since 1931', font('hand', 36), (206, 178, 120)); put('house', p, .35)
    p, d = page('banner', (108, 20, 18)); mid(d, 1200, 30, 'HAPPY BIRTHDAY LOU & TED', font('sans', 78), (226, 214, 180)); [d.ellipse((30 + 60 * i, 140, 50 + 60 * i, 160), fill=(206, 178, 120)) for i in range(20)]; put('banner', p, .2)
    p, d = page('back', (120, 22, 20)); d.rectangle((6, 6, 113, 161), outline=(226, 216, 190), width=4); [d.line((x, 12, x + 40, 156), (190, 90, 70), 2) for x in range(12, 72, 9)]; [d.line((x + 40, 12, x, 156), (190, 90, 70), 2) for x in range(12, 72, 9)]; put('back', p, .1, .5, .1)
    for i, (t_, c, k) in enumerate((('7', RED, 'h'), ('Q', INK, 's'), ('2', INK, 'c'), ('K', RED, 'd'), ('9', INK, 's'), ('A', RED, 'h'), ('5', RED, 'd'), ('J', INK, 'c'))):
        p, d = page('face%d' % i, (226, 220, 204)); d.text((10, 4), t_, c, font('serif', 38)); f = font('serif', 38); g = p.crop((0, 0, 50, 50)).rotate(180); p.paste(g, (70, 118)); d = ImageDraw.Draw(p); x0, y0, z = 60, 84, 24
        if k == 'h': d.ellipse((x0 - z, y0 - z, x0, y0), fill=c); d.ellipse((x0, y0 - z, x0 + z, y0), fill=c); d.polygon([(x0 - z, y0 - 8), (x0 + z, y0 - 8), (x0, y0 + 28)], c)
        if k == 'd': d.polygon([(x0, y0 - 32), (x0 + 22, y0), (x0, y0 + 32), (x0 - 22, y0)], c)
        if k == 's': d.polygon([(x0, y0 - 32), (x0 + z, y0 + 6), (x0 - z, y0 + 6)], c); d.ellipse((x0 - z, y0 - 6, x0, y0 + 18), fill=c); d.ellipse((x0, y0 - 6, x0 + z, y0 + 18), fill=c); d.polygon([(x0, y0), (x0 + 9, y0 + 32), (x0 - 9, y0 + 32)], c)
        if k == 'c': [d.ellipse((x0 + a_ - 14, y0 + b_ - 14, x0 + a_ + 14, y0 + b_ + 14), fill=c) for a_, b_ in ((0, -16), (-15, 6), (15, 6))]; d.polygon([(x0, y0), (x0 + 9, y0 + 32), (x0 - 9, y0 + 32)], c)
        put('face%d' % i, p, .12, .5, .12)
    for i, (a_, b_) in enumerate((('Dot', 'went Tues. night'), ('Walt', 'Sun. night'), ('Amir', 'Mon. night'), ('Lou', 'Tues. night'), ('Teddy', 'his dad has him'))): p, d = page('tag%d' % i, (206, 184, 134)); d.ellipse((10, 62, 30, 82), fill=(60, 44, 30)); d.text((48, 14), a_, PEN, font('hand', 60)); d.text((48, 94), b_, PEN, font('hand', 27)); put('tag%d' % i, p, .3)
    for i, t_ in enumerate(('NOTCH BROOK 1961', 'NORTH SLASH 1948', 'EAST BOG 1974', 'THE OLD BURN 1957', 'HARROW POND 1983', 'KEPT FOR NEXT YEAR')): p, d = page('plate%d' % i, (150, 118, 62)); d.rectangle((5, 5, 310, 74), outline=(70, 50, 26), width=3); mid(d, 316, 24, t_, font('serif', 26), (40, 28, 16)); put('plate%d' % i, p, .35)
    for i in range(6): p, d = page('key%d' % i, (196, 172, 116)); mid(d, 80, 8, str(i + 1), font('serif', 56), INK); put('key%d' % i, p, .3)
    p, d = page('room', (44, 16, 14)); mid(d, 356, 12, 'GUESTS  1 - 6', font('serif', 34), (206, 178, 120)); put('room', p, .3)
    sep = lambda v: (int(v), int(v * .93), int(v * .78))
    for i in range(3):      # hunting parties, a hat on everybody
        p, d = page('photo%d' % i, sep(176)); d.rectangle((0, 170, 420, 300), sep(196)); [d.polygon([(x0, 176), (x0 + 22, 60 + 13 * (x0 * 7 % 5)), (x0 + 44, 176)], sep(70 + (x0 * 3) % 30)) for x0 in range(-10, 420, 34)]
        for j in range((6, 4, 7)[i]): x0 = 60 + (300 // (6, 4, 7)[i]) * j + 20; h = 108 - 9 * (j * 5 % 3); y0 = 262; c = sep((52, 90, 40, 110, 66, 80, 46)[j]); d.rectangle((x0 - 11, y0 - 40, x0 - 2, y0), sep(40)); d.rectangle((x0 + 2, y0 - 40, x0 + 11, y0), sep(40)); d.rounded_rectangle((x0 - 16, y0 - h + 24, x0 + 16, y0 - 34), 6, c); d.ellipse((x0 - 9, y0 - h, x0 + 9, y0 - h + 24), sep(190)); d.rectangle((x0 - 15, y0 - h + 2, x0 + 15, y0 - h + 6), sep(44)); d.rectangle((x0 - 9, y0 - h - 8, x0 + 9, y0 - h + 4), sep(44))
        put('photo%d' % i, p, .3, 1.0, .5)
    # a dark oil painting of the notch with the sea behind it
    p, d = page('paint', (60, 70, 82)); [d.rectangle((0, 8 * j, 660, 8 * j + 8), (52 + j * 2, 60 + j * 2, 76 + j)) for j in range(30)]; d.rectangle((0, 236, 660, 270), (40, 58, 70)); d.polygon([(0, 460), (0, 120), (120, 90), (250, 262), (330, 460)], (40, 38, 38)); d.polygon([(660, 460), (660, 70), (560, 110), (420, 250), (330, 460)], (30, 30, 32)); d.polygon([(200, 460), (330, 270), (350, 270), (470, 460)], (150, 154, 158)); [d.polygon([(x0, 460), (x0 + 16, 330 + (x0 * 7 % 60)), (x0 + 32, 460)], (18, 24, 22)) for x0 in list(range(0, 210, 22)) + list(range(470, 660, 22))]; [d.line((336 + 3 * j, 292 + 14 * j, 336 + 3 * j, 304 + 14 * j), (16, 16, 18), 4) for j in range(5)]
    put('paint', p, .3, 2.0, .5)
    im.save(folder + '/T_Lodge_D.png')
if __name__ == '__main__': paint(sys.argv[1]); hide(sys.argv[1])
