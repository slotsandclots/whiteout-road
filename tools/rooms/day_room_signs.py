"""Everything in the day room of the home that is written or drawn. SPOT as in signs.py.   python day_room_signs.py <folder>
What is cut out (dirt, wet steps, paper snowflakes) has alpha 0 or 255."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motel_signs import font
from textures import noise, srgb, flat
S = 2048
BOX = {'sea': (0, 0, 640, 480), 'lid': (644, 0, 1044, 300), 'today': (1048, 0, 1448, 560), 'calendar': (1452, 0, 2044, 560), 'bingo': (0, 484, 800, 784), 'cards': (804, 564, 1204, 864), 'plan': (1208, 564, 1508, 764), 'border': (0, 868, 1024, 932), 'rooms': (1512, 564, 1812, 644), 'four': (1816, 564, 1916, 664), 'nurse': (1512, 648, 1812, 728),
       'wish': (1512, 732, 1812, 932), 'hymn': (1048, 868, 1248, 1068), 'drawer': (1252, 768, 1508, 832), 'names': (1816, 668, 2044, 768), 'exit': (1816, 772, 2044, 852), 'pills': (1816, 856, 2044, 956), 'tv': (1048, 1072, 1248, 1186), 'chart': (1252, 868, 1452, 1128), 'flakeA': (0, 940, 256, 1196), 'flakeB': (260, 940, 516, 1196), 'flakeC': (520, 940, 776, 1196),
       'dirtA': (0, 1536, 512, 2048), 'dirtB': (516, 1536, 1028, 2048), 'step': (1032, 1536, 1112, 1716), 'drag': (1116, 1536, 1628, 1600), 'mag0': (1460, 940, 1660, 1200), 'mag1': (1664, 960, 1864, 1220), 'xmas0': (1032, 1720, 1192, 1940), 'xmas1': (1196, 1720, 1356, 1940), 'xmas2': (1360, 1720, 1520, 1940)}
BOX.update({'photo%d' % i: (i * 164, 1204, i * 164 + 160, 1404) for i in range(8)})
SPOT = {k: ((a + 1.5) / S, 1 - (d - 1.5) / S, (c - 1.5) / S, 1 - (b + 1.5) / S) for k, (a, b, c, d) in BOX.items()}

def paint(folder):
    im = Image.new('RGBA', (S, S), (200, 192, 178, 255)); r = np.random.default_rng(57); INK, RED, BLUE, MINT, PEACH, PAPER = (44, 42, 46), (168, 48, 44), (44, 70, 128), (104, 158, 140), (222, 160, 128), (224, 219, 204)
    def page(k, c=PAPER): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.07, blur=.4, edge=.08):
        w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); y, x = np.mgrid[0:h, 0:w]; e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 9.)
        q *= 1 - (age * n + edge * e)[..., None] * np.array([1., 1.05, 1.2]); q += np.round(r.normal(0, .7, (h, w, 1))); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c, x0=0): d.text((x0 + (w - d.textlength(t, f)) / 2, y), t, c, f)
    # the jigsaw: 32 x 24 pieces of grey sea; five are not in yet
    w, h = 640, 480; y, x = np.mgrid[0:h, 0:w].astype(float); hz = 150; sea = np.zeros((h, w, 3)); sky = np.clip(y / hz, 0, 1)[..., None]; sea[:] = np.array([96, 110, 122]) * (1 - sky) + np.array([170, 172, 166]) * sky; q = np.clip((y - hz) / (h - hz), 0, 1)
    wv = np.sin(y * .9 / (1 + q * 6) + 3 * np.sin(x * .013 + y * .02) + 1.7 * np.sin(x * .031 - y * .05)) * .5 + .5; body = np.array([52, 88, 100]) * (1 - q[..., None]) + np.array([18, 40, 52]) * q[..., None] + (wv ** 5)[..., None] * np.array([80, 88, 84]) * (.3 + .7 * q[..., None]); sea = np.where((y > hz)[..., None], body, sea); n = np.asarray(Image.fromarray((r.random((60, 80)) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; sea *= (.9 + .2 * n)[..., None]
    p = Image.fromarray(np.clip(sea, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(p); C, R_ = 32, 24; cw, ch = w / C, h / R_; dk = (20, 26, 30)
    def knob(x0, y0, x1, y1, s): n = 14; t = np.linspace(0, 1, n); b = np.array([0, .02, .03, 0, -.03, .10, .22, .24, .22, .10, -.03, 0, .02, 0]) * s * 1.1; k = np.array([0, .12, .24, .38, .42, .36, .42, .5, .58, .64, .58, .62, .8, 1]); L = [(x0 + (x1 - x0) * a - (y1 - y0) * c, y0 + (y1 - y0) * a + (x1 - x0) * c) for a, c in zip(k, b)]; d.line(L, dk, 1)
    for i in range(C):
        for j in range(R_):
            if i: knob(i * cw, j * ch, i * cw, (j + 1) * ch, 1 if (i * 7 + j * 3) % 2 else -1)
            if j: knob(i * cw, j * ch, (i + 1) * cw, j * ch, 1 if (i * 5 + j * 11) % 3 else -1)
    for i, j in ((17, 11), (18, 11), (18, 12), (17, 12), (19, 12)): d.rectangle((i * cw, j * ch, (i + 1) * cw, (j + 1) * ch), (112, 84, 58))
    put('sea', p, .04, .3, .05)
    # what its box promises
    p, d = page('lid', (190, 206, 214)); d.rectangle((0, 120, 400, 300), (150, 160, 84)); d.polygon([(0, 130), (120, 90), (260, 126), (400, 96), (400, 160), (0, 160)], (112, 140, 84)); d.polygon([(230, 150), (230, 104), (264, 74), (300, 104), (300, 150)], (160, 60, 48)); d.polygon([(222, 108), (264, 68), (308, 108), (300, 114), (264, 82), (230, 114)], (90, 84, 80)); [d.ellipse((x, y, x + 9, y + 7), c) for x, y, c in [(r.uniform(0, 400), r.uniform(166, 290), [(214, 170, 60), (200, 80, 70), (228, 222, 210)][int(r.integers(0, 3))]) for _ in range(260)]]
    d.rectangle((0, 0, 400, 44), (60, 84, 72)); mid(d, 400, 6, 'SUMMER MEADOW', font('sans', 27), (232, 226, 206)); d.ellipse((322, 232, 392, 294), (222, 190, 90)); mid(d, 70, 244, '768', font('sans', 24), INK, 322); mid(d, 70, 266, 'pieces', font('sans', 13), INK, 322); put('lid', p, .14)
    # the board that says what day it is
    p, d = page('today', (232, 226, 210)); d.rectangle((0, 0, 400, 84), MINT); mid(d, 400, 14, 'TODAY IS', font('round', 54), (244, 240, 226))
    for i, (a, b, c) in enumerate((('The day is', 'TUESDAY', RED), ('The weather is', 'SNOW', BLUE), ('The next meal is', 'SUPPER', INK), ('For dessert', 'PIE', RED))): yy = 100 + 114 * i; d.text((24, yy), a, INK, font('sans', 24)); d.rounded_rectangle((20, yy + 32, 380, yy + 98), 6, (250, 248, 238), (150, 150, 140), 3); mid(d, 360, yy + 38, b, font('sans', 46), c, 20)
    put('today', p)
    # the calendar of activities: struck out one after another; today is ringed and struck out too
    p, d = page('calendar', (232, 228, 214)); d.rectangle((0, 0, 592, 66), PEACH); mid(d, 592, 8, 'DECEMBER  ACTIVITIES', font('round', 44), (70, 44, 40)); A = ['Chair yoga', 'Bingo', 'Sing-along', 'Hair day', 'Crafts', 'Church', 'Movie', 'Cards', 'Visitors', 'Bible study', 'Baking', 'Balloon ball', 'Memory hour', 'School choir']
    for i, t in enumerate('SMTWTFS'): mid(d, 84, 68, t, font('sans', 22), INK, 2 + 84 * i)
    for k in range(31):
        c, w_ = (k + 2) % 7, (k + 2) // 7; x0, y0 = 2 + 84 * c, 96 + 92 * w_; d.rectangle((x0, y0, x0 + 84, y0 + 92), outline=(150, 146, 136), width=2); d.text((x0 + 5, y0 + 2), str(k + 1), INK, font('sans', 19)); a = A[(k * 5 + c) % 14].split(' ')
        [mid(d, 84, y0 + 28 + 20 * i, t, font('sans', 14), BLUE if (k + i) % 3 else INK, x0) for i, t in enumerate(a)]
        if k < 22: z = r.normal(0, 3, 8); d.line((x0 + 8 + z[0], y0 + 30 + z[1], x0 + 76 + z[2], y0 + 80 + z[3]), RED, 4); d.line((x0 + 76 + z[4], y0 + 28 + z[5], x0 + 8 + z[6], y0 + 82 + z[7]), RED, 4)
        if k == 21: d.ellipse((x0 + 2, y0 + 2, x0 + 82, y0 + 90), outline=RED, width=3)
    put('calendar', p)
    # the bingo board: called numbers are turned over to red
    p, d = page('bingo', (62, 96, 88)); called = {4, 11, 9, 17, 22, 30, 28, 36, 41, 33, 45, 48, 52, 60, 59, 47, 63, 70, 75, 68}
    for i, t in enumerate('BINGO'):
        d.rectangle((6, 6 + 58 * i, 66, 60 + 58 * i), (232, 206, 120)); mid(d, 60, 7 + 58 * i, t, font('sans', 46), RED, 6)
        for j in range(15): v = i * 15 + j + 1; x0 = 72 + 48.4 * j; on = v in called; d.rounded_rectangle((x0, 9 + 58 * i, x0 + 44, 57 + 58 * i), 5, (196, 60, 48) if on else (222, 218, 200)); mid(d, 44, 17 + 58 * i, str(v), font('sans', 27), (246, 236, 214) if on else (120, 122, 114), x0)
    put('bingo', p, .12)
    p, d = page('cards', (150, 150, 140))      # four bingo cards
    for q in range(4):
        x0, y0 = 4 + 200 * (q % 2), 4 + 150 * (q // 2); d.rectangle((x0, y0, x0 + 192, y0 + 142), (232, 226, 210)); d.rectangle((x0, y0, x0 + 192, y0 + 24), [(170, 60, 50), (60, 90, 140), (80, 130, 90), (150, 100, 50)][q]); [mid(d, 38, y0, t, font('sans', 20), (240, 236, 224), x0 + 1 + 38 * i) for i, t in enumerate('BINGO')]
        for i in range(5):
            for j in range(5): cx, cy = x0 + 1 + 38 * i, y0 + 25 + 23.2 * j; d.rectangle((cx, cy, cx + 38, cy + 23), outline=(150, 146, 136)); mid(d, 38, cy, 'free' if (i, j) == (2, 2) else str(int(r.integers(1, 15)) + 15 * i), font('sans', 12 if (i, j) == (2, 2) else 18), INK, cx)
    put('cards', p)
    p, d = page('plan', (230, 230, 222)); d.rectangle((0, 0, 300, 30), RED); mid(d, 300, 2, 'IN CASE OF FIRE', font('sans', 22), (240, 236, 226)); d.rectangle((20, 50, 110, 150), outline=INK, width=4); d.rectangle((110, 66, 280, 134), outline=INK, width=3); d.line((110, 100, 280, 100), INK, 2); [d.line((130 + 24 * i, 66, 130 + 24 * i, 134), INK, 2) for i in range(7)]; d.ellipse((52, 90, 66, 104), RED); d.line([(60, 96), (30, 70), (14, 70)], (60, 150, 80), 5); mid(d, 300, 160, 'You are here. Walk, do not run.', font('sans', 17), INK); put('plan', p)
    # a paper border along the walls: shells and ribbons
    p, d = page('border', (226, 206, 184)); d.rectangle((0, 0, 1024, 6), MINT); d.rectangle((0, 58, 1024, 64), MINT)
    for i in range(16):
        x0 = 32 + 64 * i; [d.line((x0, 48, x0 + 20 * math.sin(a), 48 - 32 * math.cos(a)), (204, 136, 112), 5) for a in np.linspace(-.95, .95, 7)]; d.ellipse((x0 - 5, 44, x0 + 5, 54), (190, 120, 98)); d.arc((x0 + 14, 22, x0 + 50, 50), 20, 160, (130, 170, 152), 4)
    put('border', p, .05, .5, 0)
    p, d = page('rooms', (84, 130, 114)); mid(d, 300, 14, 'ROOMS 1 - 12', font('sans', 38), (236, 230, 214)); put('rooms', p)
    p, d = page('four', (236, 232, 220)); d.rectangle((3, 3, 96, 96), outline=MINT, width=5); mid(d, 100, 4, '4', font('sans', 78), INK); put('four', p)
    p, d = page('nurse', (236, 232, 220)); mid(d, 300, 6, 'PLEASE RING', font('sans', 32), INK); mid(d, 300, 42, 'somebody is always here', font('pen', 23), INK); put('nurse', p)
    p, d = page('wish', (180, 50, 44)); d.rectangle((8, 8, 292, 192), (232, 226, 210)); mid(d, 300, 18, 'Merry Christmas', font('script', 36), (60, 110, 70)); mid(d, 300, 64, 'to our friends at', font('round', 26), INK); mid(d, 300, 94, 'WINTER STREET', font('round', 34), RED); mid(d, 300, 142, 'from Grade 2', font('pen', 27), BLUE); put('wish', p)
    p, d = page('hymn', (226, 220, 200)); mid(d, 200, 6, 'Rock of Ages', font('serif', 19), INK)
    for j in range(5): [d.line((12, 40 + 31 * j + 4 * k, 188, 40 + 31 * j + 4 * k), (90, 88, 84), 1) for k in range(5)]; [(d.ellipse((x_, y_, x_ + 5, y_ + 4), INK), d.line((x_ + 5, y_ + 2, x_ + 5, y_ - 11), INK, 1)) for x_, y_ in [(20 + 13 * i + r.uniform(-2, 2), 38 + 31 * j + r.uniform(0, 15)) for i in range(13)]]
    put('hymn', p)
    p, d = page('drawer', (236, 230, 214)); mid(d, 256, 10, 'COTTON WOOL', font('sans', 34), INK); put('drawer', p, .1)
    p, d = page('names', (228, 220, 196)); [(d.line((38 * i, 0, 38 * i, 100), (170, 160, 140), 1), d.text((4 + 38 * (i % 6), 8 + 48 * (i // 6)), t, BLUE, font('pen', 15))) for i, t in enumerate(('Harold', 'Doris', 'Mr. B', 'Alma', 'Ruth', 'Len', 'Win', 'Otto', 'Peg', 'Jean', 'Abe', 'mine'))]; put('names', p, .05)
    p, d = page('exit', (30, 10, 8)); mid(d, 228, 4, 'EXIT', font('sans', 62), (200, 40, 28)); put('exit', p, 0, .4, 0)
    p, d = page('pills', (230, 228, 220)); [(d.rectangle((4 + 56 * (i % 4), 4 + 48 * (i // 4), 56 + 56 * (i % 4), 48 + 48 * (i // 4)), [(196, 214, 226), (226, 206, 190), (204, 222, 200), (226, 218, 180)][i % 4], (120, 120, 116), 2), mid(d, 52, 14 + 48 * (i // 4), str(i + 1), font('sans', 22), INK, 4 + 56 * (i % 4))) for i in range(8)]; put('pills', p)
    p, d = page('tv', (10, 12, 15)); d.text((14, 88), 'no signal', (70, 80, 90), font('sans', 13)); put('tv', p, 0)
    p, d = page('chart', (236, 234, 224)); mid(d, 200, 6, 'NIGHT ROUND', font('sans', 21), INK); [d.line((8, 38 + 18 * i, 192, 38 + 18 * i), (150, 156, 156), 1) for i in range(12)]; [d.text((12, 39 + 18 * i), t, BLUE, font('pen', 15)) for i, t in enumerate(('1  up, at window', '2  up, at window', '3  up, at window', '4  asleep', '5  up, at window', '6  up, at window', '7  up, at window', '8  up', '9  up'))]; put('chart', p)
    for k, (t, u, c) in {'mag0': ('GOOD YARN', 'Six mittens by Sunday', (150, 90, 96)), 'mag1': ('LARGE PRINT', 'Word search no. 40', (200, 180, 90))}.items(): p, d = page(k, c); mid(d, 200, 10, t, font("serif", 24), (246, 242, 228)); d.ellipse((50, 70, 150, 170), tuple(min(255, int(q * 1.3)) for q in c)); [d.arc((56 + 8 * i, 76 + 5 * i, 144 - 8 * i, 164 - 5 * i), 20 * i, 200 + 20 * i, (240, 232, 214), 3) for i in range(5)]; mid(d, 200, 214, u, font('sans', 17), (246, 242, 228)); put(k, p, .15)
    for i, c in enumerate(((52, 96, 74), (164, 48, 44), (70, 92, 140))):
        p, d = page('xmas%d' % i, c)
        if i == 0: [d.polygon([(80, 40 + 34 * j), (80 - 30 - 9 * j, 90 + 34 * j), (80 + 30 + 9 * j, 90 + 34 * j)], (196, 206, 170)) for j in range(3)]
        elif i == 1: d.ellipse((40, 60, 120, 140), (232, 222, 200)); d.ellipse((52, 140, 108, 150), (232, 222, 200)); d.rectangle((50, 60, 110, 70), (60, 90, 70))
        else: d.polygon([(80, 40), (92, 84), (136, 88), (100, 112), (114, 158), (80, 130), (46, 158), (60, 112), (24, 88), (68, 84)], (236, 214, 130))
        mid(d, 160, 176, ('Peace', 'Noel', 'Joy')[i], font('script', 32), (236, 230, 210)); put('xmas%d' % i, p)
    # eight who live here, photographed at a window
    for i in range(8):
        q = r.uniform(.8, 1.1); p, d = page('photo%d' % i, tuple(int(c * q) for c in ((150, 166, 170), (170, 150, 128), (128, 146, 128), (160, 136, 140))[i % 4])); s = (206, 164, 140) if i not in (2, 5) else (126, 84, 62); hr = [(214, 212, 206), (190, 186, 178), (228, 226, 222)][i % 3]; t = [(120, 60, 66), (70, 84, 110), (150, 140, 110), (90, 110, 90)][(i * 3) % 4]
        d.ellipse((14, 136, 146, 280), t); d.rectangle((68, 116, 92, 146), tuple(int(.85 * c) for c in s)); w_ = 38 + (i % 3) * 3
        if i % 2: d.ellipse((80 - w_ - 8, 34, 80 + w_ + 8, 126), hr)
        d.ellipse((80 - w_, 44, 80 + w_, 136), s); d.pieslice((80 - w_ - 3, 36, 80 + w_ + 3, 124), 190, 350, hr); [d.ellipse((80 + e * 15 - 3, 84, 80 + e * 15 + 3, 89), INK) for e in (-1, 1)]; d.arc((66, 96, 94, 118), 25, 155, (120, 60, 54), 3)
        if i in (0, 3, 6): [d.ellipse((80 + e * 15 - 11, 76, 80 + e * 15 + 11, 97), outline=(60, 56, 54), width=2) for e in (-1, 1)]
        d.rectangle((0, 172, 160, 200), (236, 230, 214)); mid(d, 160, 175, ('Harold', 'Doris', 'Otto', 'Alma', 'Ruth', 'Abe', 'Peg', 'Win')[i], font('round', 20), INK); put('photo%d' % i, p, .06, .9)
    # paper snowflakes, cut by children
    for k, sd in (('flakeA', 3), ('flakeB', 8), ('flakeC', 14)):
        g = np.random.default_rng(sd); n = 256; y, x = np.mgrid[0:n, 0:n] / 128. - 1; rad, a = np.hypot(x, y), np.arctan2(y, x); f = np.abs((a / (np.pi / 3)) % 1 - .5) * 2; a_ = rad < .72 + .24 * np.abs(np.cos(3 * a)) ** (1.5 + sd % 3)
        for _ in range(9): c, e, s1, s2 = g.uniform(.2, .85), g.uniform(0, 1), g.uniform(.04, .10), g.uniform(.12, .3); a_ &= ((rad - c) / s1) ** 2 + ((f - e) / s2) ** 2 > 1
        im.paste(Image.fromarray(np.dstack([np.ones((n, n, 3)) * (214, 220, 222), a_ * 255]).astype(np.uint8), 'RGBA'), BOX[k][:2])
    for k, sd, col in (('dirtA', 61, (.085, .080, .070)), ('dirtB', 62, (.065, .062, .056))):
        n = 512; y, x = np.mgrid[0:n, 0:n] / (n / 2) - 1; g = np.exp(-(x / .52) ** 2 - (y / .52) ** 2) + .32 * noise(sd, .25, n); a = (np.random.default_rng(sd).random((n, n)) < np.clip(g - .4, 0, 1) * .3) | (noise(sd + 5, .018, n) > 1.4 - .6 * np.clip(g, 0, 1)); a &= np.hypot(x, y) < .97; c = srgb(flat(col, n) * (1 + .3 * noise(sd + 1, .05, n))[..., None]) * 255; im.paste(Image.fromarray(np.dstack([c, a * 255.]).clip(0, 255).astype(np.uint8), 'RGBA'), BOX[k][:2])
    e = Image.new('L', (80, 180), 0); d = ImageDraw.Draw(e); d.ellipse((12, 4, 68, 94), 255); d.rectangle((20, 50, 60, 116), 255); d.rounded_rectangle((18, 118, 62, 174), 16, 255); [d.line((8, y, 72, y + 5), 0, 4) for y in range(14, 176, 13)]; a = (np.asarray(e) > 127) & (np.random.default_rng(4).random((180, 80)) < .82); im.paste(Image.fromarray(np.dstack([np.ones((180, 80, 3)) * (92, 90, 84), a * 255]).astype(np.uint8), 'RGBA'), BOX['step'][:2])
    # the line a rubber foot leaves when a chair is pulled over the floor
    y, x = np.mgrid[0:64, 0:512]; a = np.random.default_rng(9).random((64, 512)) < np.exp(-((y - 32 - 5 * np.sin(x * .011)) / 6.) ** 2) * (.35 + .5 * np.abs(np.sin(x * .05 + np.sin(x * .013) * 4))) * np.minimum(1, np.minimum(x, 511 - x) / 60.); im.paste(Image.fromarray(np.dstack([np.ones((64, 512, 3)) * (60, 56, 52), a * 255]).astype(np.uint8), 'RGBA'), BOX['drag'][:2])
    a = np.asarray(im).copy(); a[..., :3] &= 252; im = Image.fromarray(a, 'RGBA'); im.save(folder + '/T_Home_D.png', optimize=True); return im
if __name__ == '__main__': paint(sys.argv[1])
