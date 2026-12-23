"""Everything flat in the summer cottage: game boxes, the closing list, a map of the lake, photographs, key tags, the quilt.
SPOT as in signs.py. python cottage_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
from textures import noise, step
S = 2048
BOX = {'game0': (0, 0, 508, 340), 'game1': (512, 0, 1020, 340), 'game2': (1024, 0, 1532, 340), 'side0': (0, 344, 508, 404), 'side1': (512, 344, 1020, 404), 'side2': (1024, 344, 1532, 404), 'side3': (0, 408, 508, 468), 'side4': (512, 408, 1020, 468), 'side5': (1024, 408, 1532, 468),
       'list': (1536, 0, 1936, 560), 'lake': (0, 472, 700, 952), 'photo0': (704, 472, 1084, 752), 'photo1': (1088, 472, 1468, 752), 'photo2': (704, 756, 1084, 1036), 'calendar': (1088, 756, 1428, 1206), 'plate': (0, 956, 500, 1056), 'house': (0, 1060, 640, 1260), 'jar': (644, 1060, 904, 1210),
       'quilt': (0, 1264, 780, 2044), 'rug': (784, 1264, 1284, 1764), 'tick': (1288, 1264, 1688, 1664), 'gauge': (1692, 564, 2032, 904), 'guest': (1432, 908, 2032, 1258), 'soup0': (1692, 1264, 1952, 1404), 'soup1': (1692, 1408, 1952, 1548), 'soup2': (1692, 1552, 1952, 1692), 'puzzle': (784, 1768, 1284, 2044)}
BOX.update({'tag%d' % i: (1288 + 104 * i, 1668, 1288 + 104 * i + 100, 1728) for i in range(4)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
INK, RED, BLUE, PAPER = (36, 32, 34), (130, 34, 26), (40, 70, 92), (212, 204, 180)

def paint(folder):
    im = Image.new('RGBA', (S, S), (70, 60, 48, 255)); r = np.random.default_rng(31)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.18, blur=.6, edge=.25):
        w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); y, x = np.mgrid[0:h, 0:w]
        e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 14.); q *= 1 - (age * n + edge * e)[..., None] * np.array([.7, 1., 1.4]); q += r.normal(0, 3, (h, w, 1)); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    G = (('PORTAGE', 'a race for canoes', (38, 78, 74), (222, 196, 120)), ('NINE LAKES', '2 to 6 players', (150, 62, 34), (230, 214, 170)), ("WHO'S STILL OUT?", 'the last one home counts', (44, 40, 66), (214, 186, 96)), ('CRIB & CHECKERS', '', (90, 30, 26), (220, 208, 170)), ('LOON', 'a card game', (58, 88, 104), (226, 220, 196)), ('1000 PIECES', 'one missing', (120, 104, 60), (34, 30, 28)))
    for i, (a, b, c, c2) in enumerate(G):
        p, d = page('side%d' % i, c); mid(d, 508, 9, a, font('serif', 38), c2); put('side%d' % i, p, .3, .6, .4)
        if i > 2: continue
        p, d = page('game%d' % i, c); d.rectangle((12, 12, 495, 327), outline=c2, width=4)
        if i == 0: d.polygon([(0, 340), (0, 250), (508, 220), (508, 340)], (70, 118, 116)); d.polygon([(110, 236), (400, 226), (370, 262), (140, 268)], c2); [d.ellipse((x, 196, x + 24, 220), INK) for x in (180, 300)]; [d.rectangle((x - 4, 216, x + 28, 244), INK) for x in (180, 300)]
        if i == 1: [d.ellipse((40 + 48 * j, 200 + 34 * math.sin(j * 2), 80 + 48 * j, 226 + 34 * math.sin(j * 2)), (70, 110, 120)) for j in range(9)]
        if i == 2: d.polygon([(190, 290), (190, 210), (250, 160), (310, 210), (310, 290)], INK); d.rectangle((234, 226, 262, 290), c2); d.ellipse((400, 180, 440, 220), c2); d.rectangle((60, 240, 72, 290), INK); d.ellipse((56, 222, 76, 244), INK)
        mid(d, 508, 36, a, font('serif', 62 if len(a) < 12 else 50), c2); mid(d, 508, 112, b, font('hand', 34), c2); put('game%d' % i, p, .3, .7, .5)
    p, d = page('list', PAPER); mid(d, 400, 16, 'CLOSING UP', font('serif', 46), INK); d.line((30, 74, 370, 74), INK, 3)
    for j, (t, k) in enumerate((('Water off, pump drained', 1), ('Stove out, ashes out', 1), ('Shutters', 1), ('Beds stripped', 1), ('Sheets on - THREE', 1), ('Boat up', 1), ('Key in the jar', 1), ('Lock. Look back once.', 1), ('Nobody till May', 0))):
        y = 92 + 50 * j; d.rectangle((26, y + 6, 50, y + 30), outline=INK, width=3); d.text((66, y), t, (40, 40, 78), font('hand', 32))
        if k: d.line([(28, y + 16), (38, y + 28), (58, y - 2)], (40, 40, 78), 5)
    put('list', p, .22)
    p, d = page('lake', (190, 182, 146)); n = np.asarray(Image.fromarray(((noise(401, .5) + 1.6) * 79).astype(np.uint8)).resize((700, 480), 1)) / 79. - 1.6; y, x = np.mgrid[0:480, 0:700]; f = 1 - np.hypot((x - 340) / 270, (y - 250) / 150) + .5 * n; q = np.asarray(p).astype(float).copy()
    for k, c in ((.0, (120, 150, 152)), (.25, (92, 128, 136)), (.5, (64, 100, 116))): q[f > k] = c
    q[np.abs(f) < .012] = (50, 60, 60); q[np.abs(f - .25) < .006] = (70, 96, 104); p = Image.fromarray(q.astype(np.uint8)); d = ImageDraw.Draw(p); mid(d, 700, 18, 'LAKE ABENAUG', font('serif', 48), INK); mid(d, 700, 440, 'soundings in feet - ice is never safe at the narrows', font('hand', 26), INK); [d.text((int(a), int(b)), t, INK, font('thin', 22)) for a, b, t in ((300, 220, '61'), (420, 260, '44'), (230, 280, '38'), (350, 300, '70'), (180, 230, '12'))]; d.rectangle((524, 330, 540, 344), RED); d.text((546, 322), 'us', RED, font('hand', 32)); d.line([(498, 318), (512, 332)], RED, 4); d.line([(512, 318), (498, 332)], RED, 4); put('lake', p, .25)
    sep = lambda v: (int(v), int(v * .93), int(v * .78))
    for i in range(3):      # summers. The faces went first
        p, d = page('photo%d' % i, sep(190)); d.rectangle((0, 120, 380, 280), sep(120)); d.rectangle((0, 96, 380, 122), sep(84)); fig = lambda x, y, h, c: (d.ellipse((x - h * .11, y - h, x + h * .11, y - h * .76), sep(196)), d.rounded_rectangle((x - h * .17, y - h * .76, x + h * .17, y - h * .34), 5, sep(c)), d.rectangle((x - h * .13, y - h * .36, x - h * .02, y), sep(186)), d.rectangle((x + h * .02, y - h * .36, x + h * .13, y), sep(186)))
        if i == 0: d.polygon([(90, 280), (170, 170), (230, 170), (330, 280)], sep(150)); [fig(120 + 44 * j, 240, 96 - 8 * (j % 3), (60, 110, 40, 140, 90)[j]) for j in range(5)]
        if i == 1: d.polygon([(40, 200), (340, 190), (300, 224), (80, 230)], sep(60)); [fig(130 + 70 * j, 205, 84, (150, 60, 100)[j]) for j in range(3)]
        if i == 2: d.rectangle((60, 60, 320, 220), sep(70)); d.polygon([(40, 64), (190, 4), (340, 64)], sep(50)); d.rectangle((170, 110, 214, 220), sep(28)); fig(192, 218, 92, 30); [fig(90 + 62 * j, 262, 90, (130, 90, 150, 70)[j]) for j in range(4)]
        q = np.asarray(p.filter(ImageFilter.GaussianBlur(2.8))).astype(float); fog = np.asarray(Image.fromarray((r.random((5, 7)) * 255).astype(np.uint8)).resize((380, 280), 3)) / 255.; q = q + (np.array([214, 198, 160]) - q) * (.6 * step(.6, 1., fog))[..., None]; q = Image.fromarray(np.clip(q * .9, 0, 255).astype(np.uint8)); put('photo%d' % i, q, .2, .6)
    p, d = page('calendar', (214, 206, 180)); d.rectangle((0, 0, 340, 200), (96, 142, 150)); d.polygon([(0, 200), (0, 120), (120, 80), (220, 116), (340, 90), (340, 200)], (52, 80, 60)); d.rectangle((0, 160, 340, 200), (74, 116, 130)); mid(d, 340, 208, 'AUGUST', font('serif', 40), RED); [d.text((18 + (i + 4) % 7 * 45, 262 + (i + 4) // 7 * 34), str(i + 1), INK, font('sans', 20)) for i in range(31)]; d.ellipse((190, 392, 230, 428), outline=RED, width=4); put('calendar', p, .3)
    p, d = page('plate', (150, 118, 54)); d.rectangle((6, 6, 493, 93), outline=(70, 50, 24), width=3); mid(d, 500, 8, 'NORTHERN PIKE  21 lb', font('serif', 38), INK); mid(d, 500, 52, 'through the ice, 1974', font('hand', 32), INK); put('plate', p)
    p, d = page('house', (60, 66, 54)); d.rectangle((10, 10, 629, 189), outline=(196, 184, 140), width=5); mid(d, 640, 22, 'STAY A WHILE', font('serif', 74), (206, 194, 150)); mid(d, 640, 118, 'the Marrens, summers since 1951', font('hand', 40), (206, 194, 150)); put('house', p, .4)
    p, d = page('jar', PAPER); mid(d, 260, 20, 'KEYS', font('serif', 60), INK); mid(d, 260, 92, 'everybody who has one', font('hand', 25), INK); put('jar', p, .3)
    p, d = page('quilt', (150, 140, 118)); k = 780 / 6; cs = ((96, 40, 34), (52, 66, 84), (120, 100, 60), (70, 84, 60), (150, 134, 104), (84, 60, 72))
    for i in range(6):
        for j in range(6):
            x, y = i * k, j * k; a, b = cs[(i * 5 + j * 3) % 6], cs[(i * 2 + j * 7 + 1) % 6]; d.rectangle((x, y, x + k, y + k), (176, 166, 142)); h = k / 2
            for sx, sy in ((0, 0), (1, 0), (1, 1), (0, 1)): c = (x + h, y + h); P = lambda u, v: (c[0] + (u - .5) * 2 * h, c[1] + (v - .5) * 2 * h); d.polygon([P(.5, .5), P(sx, sy), P(.5, sy)], a); d.polygon([P(sx, .5), P(sx, (sy + .5) / 2), P(.5, .5)], b)
            d.rectangle((x, y, x + k, y + k), outline=(110, 100, 84), width=2)
    q = np.asarray(p).astype(float); q *= (.94 + .06 * np.asarray(Image.fromarray(((noise(402, .03) + 1.6) * 79).astype(np.uint8)).resize((780, 780), 1))[..., None] / 126.); put('quilt', Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), .25, .7, .0)
    p, d = page('rug', (90, 84, 66)); [d.rectangle((0, y, 500, y + 13), ((104, 46, 36), (58, 70, 80), (140, 124, 90), (70, 78, 58), (46, 42, 42))[(y // 13 * 7) % 5]) for y in range(0, 500, 13)]; q = np.asarray(p).astype(float); q *= (.86 + .14 * np.sin(np.arange(500) * 1.6))[None, :, None]; put('rug', Image.fromarray(q.astype(np.uint8)), .3, .6, .1)
    p, d = page('tick', (186, 182, 168)); [(d.rectangle((x, 0, x + 8, 400), (70, 82, 104)), d.rectangle((x + 13, 0, x + 15, 400), (70, 82, 104))) for x in range(0, 400, 40)]; d.ellipse((230, 200, 340, 290), (166, 152, 120)); put('tick', p, .3, 1, .05)
    p, d = page('gauge', (60, 40, 26)); d.ellipse((6, 6, 334, 334), (206, 200, 180)); f = font('sans', 26)
    for t in range(-40, 121, 20): a = math.radians(-135 + (t + 40) * 270 / 160); d.text((170 + 118 * math.sin(a) - d.textlength(str(t), f) / 2, 170 - 118 * math.cos(a) - 14), str(t), INK, f); d.line([170 + 150 * math.sin(a), 170 - 150 * math.cos(a), 170 + 140 * math.sin(a), 170 - 140 * math.cos(a)], INK, 4)
    a = math.radians(-135 + 26 * 270 / 160); d.line([170 - 20 * math.sin(a), 170 + 20 * math.cos(a), 170 + 104 * math.sin(a), 170 - 104 * math.cos(a)], RED, 7); d.ellipse((160, 160, 180, 180), INK); mid(d, 340, 220, 'OUT', font('serif', 34), INK); put('gauge', p, .2, .6, 0)
    p, d = page('guest', (212, 204, 178)); d.line((300, 0, 300, 350), (130, 120, 100), 4); [d.line((16 + 300 * (i // 7), 40 + 42 * (i % 7), 284 + 300 * (i // 7), 40 + 42 * (i % 7)), (160, 156, 146), 1) for i in range(14)]
    for i, t in enumerate(('July 4  the whole crowd', 'July 19  Dot and Lew', 'Aug 2  rain, cards', 'Aug 30  closed up', '', 'Oct 11  came in, warm', 'Oct 12  still here', 'Nov 3  still here', 'Nov 28  still here', 'Dec 9  heard a car', 'Dec 20  stove lit', '', '', '')): d.text((22 + 300 * (i // 7), 6 + 42 * (i % 7)), t, (40, 40, 78) if i < 4 else (60, 30, 30), font('hand', 26))
    put('guest', p, .2)
    for k, c, a, b in (('soup0', (120, 36, 28), 'TARN', 'TOMATO SOUP'), ('soup1', (56, 82, 60), 'HARLOW', 'PEAS'), ('soup2', (176, 142, 60), 'TARN', 'PEACHES')): p, d = page(k, c); d.rectangle((0, 84, 260, 140), (216, 206, 176)); mid(d, 260, 18, a, font('serif', 48), (220, 210, 180)); mid(d, 260, 92, b, font('serif', 32), INK); put(k, p, .3)
    p, d = page('puzzle', (110, 86, 56)); d.polygon([(40, 30), (470, 20), (460, 210), (300, 246), (60, 240)], (84, 120, 128)); d.polygon([(44, 150), (180, 90), (300, 140), (464, 80), (462, 200), (300, 240), (60, 236)], (56, 84, 62)); [d.line([(40 + 36 * i + 5 * math.sin(j), 20 + 9 * j) for j in range(26)], (50, 54, 50), 1) for i in range(13)]; [d.line([(40 + 9 * i, 40 + 32 * j + 4 * math.sin(i)) for i in range(49)], (50, 54, 50), 1) for j in range(7)]; d.ellipse((250, 120, 282, 150), (110, 86, 56)); put('puzzle', p)
    for i, t in enumerate(('boat', 'us', 'Lew', 'Dot')): p, d = page('tag%d' % i, PAPER); mid(d, 100, 6, t, font('hand', 38), INK); put('tag%d' % i, p, .3)
    im.convert('RGB').save(folder + '/T_Cottage_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1])
