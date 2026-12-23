"""Everything in the library that is written, and its floor of slate. SPOT as in signs.py.
python library_signs.py <folder>
What is cut out (dirt, letters on glass) has alpha 0 or 255: the game cuts prints out, it does not blend them."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motel_signs import font
from textures import noise, step, mix, flat, save, scratches, srgb, grid, N
S = 2048
BOX = {'quiet': (1636, 304, 2044, 584), 'ledger': (0, 712, 520, 1072), 'due': (524, 712, 784, 1072), 'story': (788, 712, 1088, 1072), 'portrait': (1092, 712, 1392, 1092), 'returns': (1396, 712, 1796, 792), 'archive': (1396, 796, 1796, 876), 'clock': (1800, 712, 2044, 956),
       'map': (0, 1096, 1024, 1608), 'news': (1148, 1096, 1448, 1476), 'calendar': (1452, 1096, 1712, 1476), 'hours': (1716, 1096, 2044, 1400), 'text': (1148, 1480, 1448, 1900), 'town': (1452, 1480, 1852, 1860), 'dirtA': (0, 1612, 436, 2048), 'dirtB': (440, 1612, 876, 2048), 'step': (880, 1612, 960, 1772), 'card': (964, 1612, 1144, 1732), 'tape': (880, 1776, 1140, 1816)}
BOX.update({'spine%d' % i: (i * 42, 0, i * 42 + 40, 300) for i in range(48)}); BOX.update({'cover%d' % i: (i * 204, 304, i * 204 + 200, 584) for i in range(8)}); BOX.update({'class%d' % i: (i * 204, 588, i * 204 + 200, 708) for i in range(10)})
BOX.update({'drawer%d' % i: (1396 + (i % 6) * 66, 880 + (i // 6) * 44, 1396 + (i % 6) * 66 + 62, 880 + (i // 6) * 44 + 40) for i in range(24)})
SPOT = {k: ((a + 1.5) / S, 1 - (d - 1.5) / S, (c - 1.5) / S, 1 - (b + 1.5) / S) for k, (a, b, c, d) in BOX.items()}
TITLES = ['THE TIDES', 'SALT', 'KNOTS AND SPLICES', 'Bees in Winter', 'COUNTY RECORDS IV', 'THE DROWNED BELL', 'Bread', 'HARBOR LAW', 'A Quiet Man', 'ICE', 'Birds of the Shore', 'THE LONG ROOM', 'Atlas', 'ALGEBRA II', 'Small Engines', 'THE ORCHARD', 'Hymns', 'WELLS & PUMPS', 'Her Second Coat', 'NAVIGATION', 'The Lodger', 'FEVER', 'Sheep', 'LETTERS HOME', 'Moon Tables', 'THE DEEP', 'Quilts', 'MEDICINE', 'The Ferryman', 'SOIL', 'Grammar', 'CHOIR MUSIC', 'Snow', 'THE LISTENERS', 'Roofing', 'COUNTY RECORDS V']
PAL = [(28, 48, 40), (24, 34, 54), (58, 64, 66), (74, 26, 26), (98, 84, 58), (36, 32, 30), (84, 92, 84), (44, 62, 70), (112, 104, 84), (62, 44, 30), (30, 56, 58), (52, 30, 44), (128, 118, 92), (40, 44, 48)]
_r = np.random.default_rng(12); COLOR = [tuple(int(c) for c in np.clip(np.array(PAL[i % 14]) * _r.uniform(.8, 1.2) + _r.normal(0, 4, 3), 8, 180)) for i in range(48)]
COVER = [(24, 46, 58), (34, 58, 50), (70, 74, 70), (84, 34, 30), (26, 32, 44), (104, 92, 64), (44, 62, 74), (30, 30, 32)]
linear = lambda c: tuple((q / 255) ** 2.2 for q in c)
CLASS = [('000', 'GENERAL', 'WORKS'), ('200', 'RELIGION', 'HYMNS'), ('300', 'LAW', 'CUSTOMS'), ('500', 'WEATHER', 'THE SEA'), ('600', 'MEDICINE', 'FARMING'), ('700', 'MUSIC', 'CHOIR'), ('800', 'STORIES', 'A - M'), ('800', 'STORIES', 'N - Z'), ('900', 'THE COUNTY', ''), ('J', 'CHILDREN', '')]

def paint(folder):
    im = Image.new('RGBA', (S, S), (60, 62, 58, 255)); r = np.random.default_rng(71); INK, BLUE, RED, GOLD, PAPER = (30, 30, 34), (34, 42, 92), (128, 34, 28), (188, 158, 92), (206, 204, 186)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.18, blur=.4, edge=.25, soft=14.):
        a, b, e, f = BOX[k]; w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float)
        y, x = np.mgrid[0:h, 0:w]; e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / soft); q *= 1 - (age * n + edge * e)[..., None] * np.array([.8, 1., 1.3]); q += np.round(r.normal(0, .8, (h, w, 1))); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c, x0=0): d.text((x0 + (w - d.textlength(t, f)) / 2, y), t, c, f)
    def fit(d, t, n, s, w):
        while d.textlength(t, font(n, s)) > w: s -= 1
        return font(n, s)
    # spines: drawn lying, then turned, so that the title runs from top to bottom; a class number on a white label at the foot
    for i in range(48):
        c = COLOR[i]; p = Image.new('RGB', (300, 40), c); d = ImageDraw.Draw(p); pale = sum(c) > 250; g = (34, 30, 26) if pale else ((186, 158, 96) if i % 3 else (196, 194, 180)); k = i % 5; t = TITLES[i % len(TITLES)]
        if k == 0: d.rectangle((18, 0, 21, 40), g); d.rectangle((26, 0, 27, 40), g); d.rectangle((214, 0, 217, 40), g)
        elif k == 1: d.rectangle((40, 2, 190, 37), tuple(int(q * .5) for q in c)); d.rectangle((44, 5, 186, 34), outline=g)
        elif k == 2: [d.line((x, 0, x, 40), tuple(int(q * 1.5) for q in c), 3) for x in (12, 70, 130, 190, 232)]
        elif k == 3: d.rectangle((0, 0, 60, 40), tuple(int(q * .6 + 40) for q in c))
        x0, w = (48, 134) if k in (1, 2) else (34, 170) if k != 3 else (68, 140); f = fit(d, t, ('serif', 'sans', 'round', 'thin')[i % 4], 25, w); d.text((x0, 19 - f.size * .62), t, g, f)
        if i % 4: d.rectangle((248, 5, 282, 35), (198, 194, 178)); q = Image.new('RGB', (30, 34), (198, 194, 178)); e = ImageDraw.Draw(q); e.text((3, 2), str(100 + 37 * i % 900), INK, font('type', 13)); e.text((3, 17), 'ABCDEFGHKLMN'[i % 12] + 'aeiou'[i % 5], INK, font('type', 13)); p.paste(q.rotate(90, expand=True).crop((0, 0, 34, 30)), (248, 5))
        a = np.asarray(p).astype(float); x = np.linspace(-1, 1, 40)[:, None, None]; a *= .86 + .2 * np.random.default_rng(i).random((40, 1, 1)) * .5; e = np.minimum(np.arange(300), 299 - np.arange(300))[None, :, None]; a = a * (1 + .5 * np.exp(-e / 3.)) + 10 * np.exp(-e / 4.); a *= 1 - .22 * x ** 4
        im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).rotate(-90, expand=True), BOX['spine%d' % i][:2])
    for i, (t, u) in enumerate((('THE\nTIDES', 'a table for every day'), ('THE\nLISTENERS', 'a novel'), ('MOON\nTABLES', ''), ('THE\nDROWNED\nBELL', 'and other stories'), ('HARBOR\nLIGHTS', ''), ('THE\nFERRYMAN', 'a novel'), ('ICE', 'how to walk on it'), ('HYMNS\nFOR THOSE\nAT SEA', ''))):
        c = COVER[i]; p, d = page('cover%d' % i, c); g = (190, 178, 140); d.rectangle((9, 9, 190, 270), outline=tuple(int(q * 1.6 + 14) for q in c), width=2)
        if i in (0, 2, 5): [d.line([(x, 190 + 16 * j + 6 * np.sin(x * .07 + j)) for x in range(16, 184, 4)], tuple(int(q * 1.8 + 20) for q in c), 3) for j in range(4)]
        elif i in (1, 6): d.ellipse((60, 150, 140, 230), outline=g, width=3); d.ellipse((76, 166, 124, 214), outline=g, width=2)
        elif i == 3: d.polygon([(74, 236), (126, 236), (116, 172), (84, 172)], g)
        for j, q in enumerate(t.split('\n')): mid(d, 200, 26 + 36 * j, q, fit(d, q, 'serif', 36, 164), g)
        if u: mid(d, 200, 244, u, font('pen', 15), g)
        put('cover%d' % i, p, .3, .6, -.35, 4.)
    p, d = page('quiet', (30, 52, 44)); d.rectangle((9, 9, 398, 270), outline=GOLD, width=4); mid(d, 408, 26, 'QUIET', font('serif', 100), GOLD); mid(d, 408, 128, 'PLEASE', font('serif', 66), GOLD); q = Image.new('RGBA', (340, 60), (0, 0, 0, 0)); ImageDraw.Draw(q).text((8, 4), 'so we can hear it', (222, 220, 206, 255), font('pen', 42)); q = q.rotate(2.5, 3, expand=True); p.paste(q, (34, 200), q); put('quiet', p, .2)
    # the book of loans: other names at first, then one name, over and over, in a hand that grows
    p, d = page('ledger', PAPER); d.line((260, 0, 260, 360), (120, 112, 96), 3); [d.line((x, 34, x, 350), (150, 80, 70), 1) for x in (40, 200, 300, 460)]; f = font('pen', 19); names = ['R. Sayer', 'Mrs. Teague', 'June Pell', 'O. Brandt', 'E. Marlow', 'June Pell', 'Pip L.', 'June Pell', 'June Pell', 'June Pell'] + ['June Pell'] * 14; books = ['Bread', 'Quilts', 'The Tides', 'Soil', 'Sheep', 'The Tides', 'Snow', 'The Tides'] + ['The Tides'] * 16
    for i in range(24):
        x0, y = (8, 40 + 26 * i) if i < 12 else (268, 40 + 26 * (i - 12)); d.line((x0, y + 23, x0 + 244, y + 23), (150, 160, 168), 1); g = f if i < 14 else font('pen', 19 + (i - 14)); d.text((x0 + 36, y + r.normal(0, 1) - max(0, i - 14)), names[i], BLUE if i % 3 else INK, g); 
        if i < 20: d.text((x0 + 142, y + 1), books[i], BLUE if i % 3 else INK, f)
    d.text((44, 8), 'Lent', RED, font('serif', 20)); d.text((304, 8), 'Lent', RED, font('serif', 20)); put('ledger', p, .22)
    p, d = page('due', (204, 198, 172)); mid(d, 260, 10, 'DATE DUE', font('sans', 34), INK); [d.line((10, 54 + 27 * j, 250, 54 + 27 * j), (130, 122, 104), 1) for j in range(12)]; d.line((130, 54, 130, 350), (130, 122, 104), 1); [d.text((20 + 122 * (j // 11) + r.normal(0, 3), 57 + 27 * (j % 11) + r.normal(0, 1.5)), 'DEC 19', (110, 34, 60) if j % 3 else (80, 40, 90), font('type', 24)) for j in range(19)]; put('due', p)
    p, d = page('story', (190, 200, 188)); mid(d, 300, 14, 'STORY', font('round', 74), (34, 74, 66)); mid(d, 300, 82, 'HOUR', font('round', 74), (34, 74, 66)); d.ellipse((110, 172, 190, 252), (222, 214, 176)); d.ellipse((134, 162, 206, 236), (190, 200, 188)); mid(d, 300, 262, 'Saturday at ten', font('script', 30), INK); mid(d, 300, 300, 'bring a pillow', font('script', 24), INK); d.line((30, 288, 262, 278), RED, 4); put('story', p, .25)
    p, d = page('portrait', (30, 32, 28)); d.ellipse((40, 40, 260, 340), (44, 48, 42)); d.polygon([(40, 380), (70, 264), (126, 236), (178, 236), (232, 264), (262, 380)], (16, 17, 19)); d.polygon([(128, 236), (150, 300), (174, 236)], (150, 146, 130)); d.polygon([(144, 252), (150, 300), (158, 252)], (20, 20, 22)); d.ellipse((108, 102, 194, 224), (142, 116, 94)); d.pieslice((102, 84, 200, 190), 180, 360, (104, 102, 94)); d.ellipse((112, 130, 190, 206), (142, 116, 94)); [d.ellipse((x - 7, 152, x + 7, 160), (40, 32, 28)) for x in (133, 168)]; d.line((150, 158, 146, 182, 154, 184), (104, 80, 64), 4); d.line((134, 200, 168, 200), (92, 60, 50), 4); d.polygon([(108, 190), (118, 232), (150, 246), (184, 232), (194, 190), (170, 214), (132, 214)], (112, 110, 102))
    a = np.asarray(p.filter(ImageFilter.GaussianBlur(2.6))).astype(float); x = np.mgrid[0:380, 0:300][1]; a *= (.75 + .5 * (1 - x / 300.))[..., None]; put('portrait', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), .3, .3, .5)
    p, d = page('returns', (30, 52, 44)); d.rectangle((5, 5, 394, 74), outline=GOLD, width=3); mid(d, 400, 12, 'R E T U R N S', font('serif', 46), GOLD); put('returns', p, .2)
    q = Image.new('RGBA', (400, 80), (0, 0, 0, 0)); mid(ImageDraw.Draw(q), 400, 4, 'ARCHIVE', font('serif', 66), (190, 182, 150, 255)); im.paste(q, BOX['archive'][:2])
    p, d = page('clock', (206, 206, 192))
    for m in range(60): a = m * np.pi / 30; q = 102 if m % 5 else 92; d.line([122 + q * np.sin(a), 122 - q * np.cos(a), 122 + 112 * np.sin(a), 122 - 112 * np.cos(a)], INK, 2 if m % 5 else 6)
    for m, t in zip(range(1, 13), 'I II III IIII V VI VII VIII IX X XI XII'.split()): a = m * np.pi / 6; mid(d, 0, 122 - 74 * np.cos(a) - 13, t, font('serif', 24), INK, 122 + 74 * np.sin(a))
    put('clock', p, .2, edge=0)
    for i, (n, a, b) in enumerate(CLASS): p, d = page('class%d' % i, (196, 194, 176)); d.rectangle((5, 5, 194, 114), outline=(40, 66, 56), width=3); mid(d, 200, 8, n, font('serif', 46), (40, 66, 56)); mid(d, 200, 58, a, fit(d, a, 'sans', 24, 180), INK); mid(d, 200, 86, b, font('sans', 18), INK); put('class%d' % i, p)
    for i, t in enumerate('A-Am An-Az B-Be Bi-By C-Ch Ci-Cy D E F G H-Ha He-Hy I-J K L M-Me Mi-My N O P-Q R S-Se Sh-Sy T-Z'.split()): p, d = page('drawer%d' % i, (204, 198, 172)); mid(d, 62, 9, t, font('type', 18), INK); put('drawer%d' % i, p, .2, edge=.1)
    # the globe: land in faded ochre and green; one place in the sea is rubbed white by a finger
    n = noise(81, .5, 512); n2 = noise(82, .12, 512); L = np.hstack([n, n[:, ::-1]]) + .35 * np.hstack([n2, n2[:, ::-1]]); y = np.linspace(-1, 1, 512)[:, None]; L = L - .25 * np.abs(y) + .9 * (np.abs(y) > .88); land = step(.28, .32, L); sea = np.array([74, 104, 104.]); c = sea * (1 + .08 * n.repeat(2, 1))[..., None]; c = c * (1 - land[..., None]) + np.array([150, 138, 96.]) * (1 + .22 * np.hstack([n2, n2]))[..., None] * land[..., None]; c = c * (1 - .5 * np.exp(-((L - .30) / .03) ** 2))[..., None]
    g = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(g); [d.line((x, 0, x, 512), (92, 92, 78), 1) for x in range(0, 1024, 64)]; [d.line((0, q, 1024, q), (92, 92, 78), 2 if q == 256 else 1) for q in range(64, 512, 64)]; d.ellipse((560, 176, 616, 226), (206, 200, 180)); im.paste(g.filter(ImageFilter.GaussianBlur(.6)), BOX['map'][:2])
    def lines(d, x0, x1, y0, n, dy, c=(84, 82, 78), w=3): [d.line((x0, y0 + dy * j, x1 - (int(r.integers(4, 60)) if j % 7 == 6 else int(r.integers(0, 6))), y0 + dy * j), c, w) for j in range(n)]
    p, d = page('news', (190, 188, 174)); mid(d, 300, 8, 'The County Ledger', font('serif', 34), INK); d.line((8, 52, 292, 52), INK, 3); mid(d, 300, 60, 'LIBRARY TO', font('serif', 46), INK); mid(d, 300, 106, 'STAY OPEN', font('serif', 50), INK); d.rectangle((14, 172, 180, 280), (106, 108, 104)); d.rectangle((40, 206, 156, 280), (150, 150, 142)); d.polygon([(34, 206), (98, 180), (162, 206)], (134, 134, 126)); lines(d, 192, 288, 176, 20, 9); lines(d, 14, 180, 292, 7, 9); put('news', p)
    p, d = page('calendar', (208, 206, 194)); d.rectangle((0, 0, 260, 150), (54, 84, 92)); [d.line([(x, 90 + 14 * j + 5 * np.sin(x * .06 + j)) for x in range(0, 262, 4)], (120, 150, 150), 3) for j in range(4)]; mid(d, 260, 156, 'DECEMBER', font('sans', 34), INK)
    for i in range(31): x, y = 12 + 34 * ((i + 2) % 7), 204 + 32 * ((i + 2) // 7); d.text((x + 6, y), str(i + 1), INK, font('sans', 18)); i < 19 and d.line((x, y + 22, x + 26, y), RED, 3)
    d.ellipse((12 + 34 * (20 % 7) - 6, 204 + 32 * 2 - 6, 12 + 34 * (20 % 7) + 30, 204 + 64 + 28), outline=BLUE, width=3); put('calendar', p)
    p, d = page('hours', (30, 52, 44)); mid(d, 328, 14, 'HOURS', font('serif', 48), GOLD); [(d.text((26, 80 + 36 * j), a, (210, 206, 188), font('sans', 24)), d.text((180, 80 + 36 * j), b, (210, 206, 188), font('sans', 24))) for j, (a, b) in enumerate((('Mon', '10 to 6'), ('Tue', '10 to 6'), ('Wed', '1 to 8'), ('Thu', '10 to 6'), ('Fri', '10 to 5'), ('Sat', '9 to 1')))]; put('hours', p)
    p, d = page('text', (212, 206, 184)); mid(d, 300, 16, 'CHAPTER NINE', font('serif', 20), INK); lines(d, 28, 276, 58, 34, 10, (70, 68, 66), 3); put('text', p, .2)
    p, d = page('town', (196, 196, 172)); [d.line([(q * 40, 210 + 60 * np.sin(q * .5 + k) + 50 * k) for q in range(11)], (92, 100, 92), 5) for k in (-2, 0, 1)]; [d.line([(60 + 80 * k + 12 * q, q * 40) for q in range(11)], (92, 100, 92), 4) for k in range(4)]; d.polygon([(250, 380), (400, 250), (400, 380)], (100, 130, 134)); [d.rectangle((x, y, x + 12, y + 9), (70, 60, 54)) for x, y in r.uniform(20, 340, (60, 2))]; d.text((16, 10), 'The town, 1911', INK, font('script', 32)); put('town', p, .35, edge=.4)
    p, d = page('card', (206, 200, 176)); d.line((0, 26, 180, 26), RED, 1); [d.line((0, 44 + 16 * j, 180, 44 + 16 * j), (150, 164, 172), 1) for j in range(5)]; d.text((10, 6), 'TIDES, THE', INK, font('type', 17)); d.text((10, 30), 'see: SINGING', INK, font('type', 15)); put('card', p, .15)
    p, d = page('tape', (188, 184, 160)); d.text((8, 4), 'do not move the books', BLUE, font('pen', 26)); put('tape', p, .15)
    for k, sd, col in (('dirtA', 61, (.045, .044, .04)), ('dirtB', 62, (.030, .031, .030))):
        n = 436; y, x = np.mgrid[0:n, 0:n] / (n / 2) - 1; g = np.exp(-(x / .52) ** 2 - (y / .52) ** 2) + .32 * noise(sd, .25, n); a = (np.random.default_rng(sd).random((n, n)) < np.clip(g - .4, 0, 1) * .4) | (noise(sd + 5, .018, n) > 1.3 - .7 * np.clip(g, 0, 1)); a &= np.hypot(x, y) < .97
        c = srgb(flat(col, n) * (1 + .3 * noise(sd + 1, .05, n))[..., None]) * 255; im.paste(Image.fromarray(np.dstack([c, a * 255.]).clip(0, 255).astype(np.uint8), 'RGBA'), BOX[k][:2])
    # one wet boot, toe up
    q = Image.new('L', (80, 160), 0); d = ImageDraw.Draw(q); d.ellipse((12, 4, 68, 84), 255); d.rectangle((20, 44, 60, 100), 255); d.rounded_rectangle((18, 104, 62, 156), 16, 255); [d.line((8, y, 72, y + 5), 0, 4) for y in range(14, 156, 13)]; a = (np.asarray(q) > 127) & (np.random.default_rng(4).random((160, 80)) < .86); im.paste(Image.fromarray(np.dstack([np.ones((160, 80, 3)) * [36, 40, 42], a * 255]).astype(np.uint8), 'RGBA'), BOX['step'][:2])
    a = np.asarray(im).copy(); a[..., :3] &= 252; im = Image.fromarray(a, 'RGBA'); im.save(folder + '/T_Books_D.png', optimize=True); return im

def slate(f):       # 240 cm: riven slabs of 60 x 60, blue-grey and green, laid without a pattern, worn smooth on their high places
    g, i, j = grid(N, 4); r = np.random.default_rng(301); t = r.uniform(.72, 1.18, (4, 4))[i, j]; hue = r.random((4, 4))[i, j]; joint = 1 - step(1.2, 3.4, g + .8 * noise(302, .02)); cleft = noise(303, .22, stretch=(1, 2.4)); fine = noise(304, .03); ph = (i * 97 + j * 41) % 64 / 64.
    lay = np.floor((cleft + ph) * 5) / 5; edge = np.abs((cleft + ph) * 5 % 1 - .5); rim = step(.42, .5, edge); wear = step(-.2, 1.1, noise(305, .4)); s = scratches(306, 240); dust = step(.2, 1.4, noise(307, .3))
    c = mix(flat([.072, .086, .094]), flat([.066, .092, .078]), step(.45, .7, hue)); c = mix(c, flat([.085, .075, .085]), step(.86, .92, hue)); c = c * (t * (1 + .10 * lay + .10 * fine))[..., None]; c = mix(c, flat([.13, .145, .145]), .35 * wear); c = mix(c, flat([.035, .036, .034]), np.clip(.8 * joint + .35 * rim * .5 + .25 * dust, 0, 1)); c = c * (1 + .35 * s)[..., None]
    save(f, 'Slate', c, 1.7 * lay + .35 * fine - 3.5 * joint - .4 * s, .7, np.clip(.50 - .22 * wear + .18 * dust + .3 * joint + .1 * s, .1, 1), 0, 1 - .45 * joint)
if __name__ == '__main__': paint(sys.argv[1]); slate(sys.argv[1])
