"""Everything flat in the room at the back: the quilt, the children's heights, newspaper for the cracks, days counted on a board, labels.
SPOT as in signs.py. python back_room_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
from textures import noise
S = 2048
BOX = {'height': (0, 0, 164, 2044), 'quilt': (168, 0, 1192, 640), 'news0': (168, 644, 678, 1284), 'news1': (682, 644, 1192, 1284), 'tick': (168, 1288, 968, 1688), 'calendar': (1196, 0, 1536, 480), 'photo': (1540, 0, 1940, 300), 'tally': (1196, 484, 1896, 744), 'seed': (1196, 748, 1596, 1108), 'flour': (1600, 748, 1900, 1108),
       'soup0': (1196, 1288, 1456, 1428), 'soup1': (1196, 1432, 1456, 1572), 'soup2': (1196, 1576, 1456, 1716), 'note': (972, 1288, 1192, 1588), 'crate': (1460, 1288, 1960, 1488), 'sampler': (1460, 1492, 1860, 1792), 'plaid': (168, 1840, 1168, 2044)}
BOX.update({'card%d' % i: (168 + 104 * i, 1692, 268 + 104 * i, 1836) for i in range(9)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
INK, RED, PAPER, LEAD = (36, 32, 34), (130, 34, 26), (206, 196, 166), (30, 28, 32, 255)
# height above the floor in cm, name, year. HEIGHT: what the strip covers, 10 wide. The last one has no name
HEIGHT = (76, 204)
MARKS = [(83, 'Cal 2', 0), (92, 'Tess 3', 1), (95, 'Cal 3', 0), (101, 'Tess 4', 1), (104, 'Cal 4', 0), (108.5, 'Tess', 1), (111, 'Cal 5', 0), (115, 'Tess 6', 1), (118, 'Cal 6', 0), (121.5, 'T 7', 1), (124, 'Cal 7', 0), (128, 'Tess 8', 1), (134, 'Tess 9', 1), (139, 'T 10', 1)]

def paint(folder):
    im = Image.new('RGBA', (S, S), (70, 60, 48, 255)); r = np.random.default_rng(47)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.18, blur=.6, edge=.25):
        w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); y, x = np.mgrid[0:h, 0:w]
        e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 14.); q *= 1 - (age * n + edge * e)[..., None] * np.array([.7, 1., 1.4]); q += r.normal(0, .5, (h, w, 1)); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    def suit(d, k, x, y, c, z=23):
        if k == 'h': d.ellipse((x - z, y - z, x, y), fill=c); d.ellipse((x, y - z, x + z, y), fill=c); d.polygon([(x - z + 1, y - 7), (x + z - 1, y - 7), (x, y + 28)], c)
        if k == 'd': d.polygon([(x, y - 31), (x + 21, y), (x, y + 31), (x - 21, y)], c)
        if k == 's': d.polygon([(x, y - 31), (x + z, y + 6), (x - z, y + 6)], c); d.ellipse((x - z, y - 6, x, y + 17), fill=c); d.ellipse((x, y - 6, x + z, y + 17), fill=c)
        if k == 'c': [d.ellipse((x + a - 13, y + b - 13, x + a + 13, y + b + 13), fill=c) for a, b in ((0, -16), (-15, 6), (15, 6))]
        if k in 'sc': d.polygon([(x, y), (x + 9, y + 31), (x - 9, y + 31)], c)
    def clear(k): a, b, e, f = BOX[k]; p = Image.new('RGBA', (e - a, f - b), (44, 34, 26, 0)); return p, ImageDraw.Draw(p)
    # pencil on the post; only the pencil is there, the wood is the wood
    p, d = clear('height'); w, h = p.size; Y = lambda z: h * (1 - (z - HEIGHT[0]) / (HEIGHT[1] - HEIGHT[0]))
    for i, (z, t, k) in enumerate(MARKS): y = Y(z); c = (34, 34, 44, 255) if k == 0 else (96, 26, 22, 255); d.line((4, y + r.uniform(-2, 2), 92 + r.uniform(-14, 10), y + r.uniform(-2, 2)), c, 4); d.text((40, y - 31), t, c, font('hand', 31))
    y = Y(198.5); [d.line((2 + r.uniform(-2, 2), y + 3 * j + r.uniform(-3, 3), 158, y + 3 * j + r.uniform(-3, 3)), LEAD, 5) for j in range(3)]; d.text((34, y + 12), 'Dec', LEAD, font('hand', 42)); im.paste(p, BOX['height'][:2])
    # days, scratched in fives with a nail
    p, d = clear('tally'); n = 0
    for row in range(3):
        for g in range((6, 6, 4)[row]):
            x, y = 14 + 112 * g + r.uniform(-6, 6), 12 + 84 * row + r.uniform(-4, 4); k = 5 if (row, g) != (2, 3) else 2
            for j in range(min(4, k)): d.line((x + 18 * j + r.uniform(-3, 3), y, x + 18 * j + r.uniform(-4, 4), y + 56 + r.uniform(-6, 6)), (176, 146, 104, 255), 5)
            if k == 5: d.line((x - 12, y + 46, x + 72, y + 12), (176, 146, 104, 255), 5)
    im.paste(p, BOX['tally'][:2])
    # the quilt: ten blocks by six, flying geese and stars out of old shirts, stitched all over
    p, d = page('quilt', (128, 116, 94)); k = 1024 / 10; cs = ((92, 34, 30), (44, 58, 82), (124, 98, 52), (62, 78, 54), (146, 128, 100), (82, 54, 66), (104, 62, 36))
    for i in range(10):
        for j in range(7):
            x, y = i * k, j * k; a, b, g = cs[(i * 5 + j * 3) % 7], cs[(i * 2 + j * 4 + 1) % 7], ((168, 156, 130), (150, 140, 118))[(i + j) % 2]; d.rectangle((x, y, x + k, y + k), g); h = k / 2
            if (i + j) % 2:
                for q in range(4): d.polygon([(x, y + k * q / 4), (x + k, y + k * q / 4), (x + h, y + k * (q + 1) / 4)] if i % 3 else [(x + k * q / 4, y), (x + k * q / 4, y + k), (x + k * (q + 1) / 4, y + h)], a if q % 2 else b)
            else:
                d.rectangle((x + k * .3, y + k * .3, x + k * .7, y + k * .7), b)
                for sx, sy in ((0, 0), (1, 0), (1, 1), (0, 1)): X = lambda u: x + (u if sx == 0 else 1 - u) * k; Y_ = lambda v: y + (v if sy == 0 else 1 - v) * k; d.polygon([(X(.3), Y_(0)), (X(.3), Y_(.3)), (X(0), Y_(0))], a); d.polygon([(X(0), Y_(.3)), (X(.3), Y_(.3)), (X(0), Y_(0))], a)
            d.rectangle((x, y, x + k, y + k), outline=(96, 86, 70), width=2)
    q = np.asarray(p).astype(float); y, x = np.mgrid[0:640, 0:1024]; st = np.minimum(np.abs((x + y) % 34 - 17), np.abs((x - y) % 34 - 17)); q *= (.80 + .20 * np.clip(st / 9, 0, 1) ** .6)[..., None]; q *= 1 + .05 * np.sin(x * .9)[..., None] * (np.sin(y * .9) > 0)[..., None]; put('quilt', Image.fromarray(np.clip(q * .92, 0, 255).astype(np.uint8)), .35, .5, .1)
    # newspaper, gone brown; it has been in the window for years, and the date has not
    for i, (head, sub) in enumerate((('ROADS CLOSED', 'County asks all to stay where they are'), ('STILL NO WORD', 'Search on the ridge is called off for the night'))):
        p, d = page('news%d' % i, (178, 160, 118)); mid(d, 510, 12, ('THE VALLEY LEDGER', 'THE VALLEY LEDGER')[i], font('serif', 40), INK); d.line((16, 64, 494, 64), INK, 3); mid(d, 510, 74, head, font('serif', 58), INK); mid(d, 510, 144, sub, font('thin', 24), INK)
        for c in range(4):
            x = 18 + 122 * c; y0 = 190 if c not in (1, 2) or i else 360
            for q in range(int((620 - y0) / 11)): d.line((x, y0 + 11 * q, x + 106 - (r.uniform(20, 80) if r.random() < .15 else r.uniform(0, 6)), y0 + 11 * q), (74, 66, 54), 4)
        if not i: d.rectangle((140, 190, 366, 344), (92, 82, 64)); d.polygon([(140, 344), (140, 290), (240, 250), (366, 300), (366, 344)], (150, 138, 110))
        put('news%d' % i, p, .45, .8, .45)
    p, d = page('tick', (172, 164, 142)); [d.rectangle((40 * i + 8, 0, 40 * i + 15, 400), (62, 72, 92)) or d.line((40 * i + 24, 0, 40 * i + 24, 400), (62, 72, 92), 2) for i in range(21)]; [d.ellipse((x, y, x + a, y + b), (140, 118, 82)) for x, y, a, b in ((480, 120, 150, 110), (90, 220, 80, 100))]; put('tick', p, .4, 3, .2)
    p, d = page('calendar', (206, 198, 172)); d.rectangle((0, 0, 340, 190), (70, 88, 92)); d.polygon([(0, 190), (0, 130), (100, 70), (190, 126), (280, 88), (340, 130), (340, 190)], (188, 194, 192)); d.rectangle((210, 130, 250, 164), (90, 34, 26)); d.polygon([(202, 130), (230, 108), (258, 130)], (52, 44, 40)); mid(d, 340, 196, 'PELL & SON  FEED, ROPE, STOVES', font('serif', 17), INK); mid(d, 340, 218, 'DECEMBER', font('serif', 40), RED)
    for i in range(31): x, y = 16 + (i + 2) % 7 * 46, 270 + (i + 2) // 7 * 39; d.text((x, y), str(i + 1), INK, font('sans', 22)); i < 19 and d.line((x - 4, y + 24, x + 28, y + 2), (60, 40, 40), 3)
    put('calendar', p, .3)
    sep = lambda v: (int(v), int(v * .91), int(v * .74)); p, d = page('photo', sep(176)); d.rectangle((0, 170, 400, 300), sep(204)); d.rectangle((96, 84, 304, 214), sep(82)); d.polygon([(74, 90), (200, 22), (326, 90)], sep(60)); d.rectangle((178, 130, 214, 214), sep(34)); d.rectangle((120, 118, 156, 152), sep(150)); d.rectangle((240, 118, 276, 152), sep(26))      # this house. One window is lit
    for x, h, c in ((140, 78, 60), (170, 84, 110), (232, 50, 130), (256, 40, 70)): d.ellipse((x - h * .1, 246 - h, x + h * .1, 246 - h * .78), sep(186)); d.rounded_rectangle((x - h * .16, 246 - h * .78, x + h * .16, 246), 5, sep(c))
    put('photo', p.filter(ImageFilter.GaussianBlur(2.2)), .3, .8)
    p, d = page('seed', (164, 148, 108)); mid(d, 400, 26, "PELL'S", font('serif', 84), RED); mid(d, 400, 126, 'SEED POTATO', font('serif', 46), (34, 52, 40)); d.ellipse((140, 190, 260, 270), (120, 92, 54)); mid(d, 400, 290, '50 LB NET', font('sans', 34), INK); put('seed', p, .35, 1.2)
    p, d = page('flour', (196, 188, 164)); d.ellipse((40, 40, 260, 260), outline=(40, 58, 96), width=8); mid(d, 300, 84, 'SNOW', font('serif', 62), (40, 58, 96)); mid(d, 300, 150, 'LINE', font('serif', 62), (40, 58, 96)); mid(d, 300, 286, 'FLOUR 25 LB', font('sans', 30), RED); put('flour', p, .3, 1.)
    for k, c, a, b in (('soup0', (112, 32, 26), 'TARN', 'BEANS'), ('soup1', (52, 76, 56), 'HARLOW', 'PEAS'), ('soup2', (164, 128, 48), 'TARN', 'PEACHES')): p, d = page(k, c); d.rectangle((0, 84, 260, 140), (206, 196, 164)); mid(d, 260, 18, a, font('serif', 48), (214, 204, 172)); mid(d, 260, 92, b, font('serif', 32), INK); put(k, p, .3)
    p, d = page('note', PAPER); [d.text((16, 18 + 40 * i), t, (40, 40, 78), font('hand', 30)) for i, t in enumerate(('Wood is dry.', 'Shut the damper', 'when you sleep.', 'Leave some for', 'the next ones.', '', "Don't answer"))]; put('note', p, .25)      # torn there
    p, d = page('crate', (150, 116, 74)); mid(d, 500, 22, 'HOLLIS ORCHARDS', font('serif', 50), (120, 30, 24)); mid(d, 500, 92, 'KEEP FROM FROST', font('sans', 44), INK); put('crate', p, .4, 1., .1)
    p, d = page('sampler', (190, 178, 146)); d.rectangle((14, 14, 385, 285), outline=(120, 36, 30), width=5); mid(d, 400, 46, 'COME IN', font('serif', 64), (50, 66, 84)); mid(d, 400, 126, 'and shut the door', font('hand', 42), (50, 66, 84)); [d.polygon([(40 + 46 * i, 250), (54 + 46 * i, 206), (68 + 46 * i, 250)], (52, 80, 58)) for i in range(7)]; put('sampler', p, .35, 1.2)
    y, x = np.mgrid[0:204, 0:1000]; X, Y = (x // 34 % 3 == 0), (y // 34 % 3 == 0); q = np.zeros((204, 1000, 3)) + (112, 26, 22); q[X ^ Y] = (68, 20, 20); q[X & Y] = (24, 14, 16); q *= (1 + .07 * np.sin((x + y) * 1.6))[..., None]; put('plaid', Image.fromarray(q.astype(np.uint8)), .25, .4, .05)
    for i in range(9):
        p, d = page('card%d' % i, (212, 206, 184)); c = RED if i % 2 else INK; t = ('back', '7', 'K', '3', '10', 'J', '5', 'A', '9')[i]
        if i == 0: d.rectangle((8, 8, 91, 135), (96, 34, 30)); [d.line((8, 8 + 16 * j, 91, 8 + 16 * j), (190, 176, 150), 2) for j in range(9)]
        else: d.text((8, 4), t, c, font('serif', 36)); suit(d, 'hsdc'[(i - 1) % 4], 50, 82, c)
        put('card%d' % i, p, .2, .4, .15)
    im.save(folder + '/T_Back_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1])
