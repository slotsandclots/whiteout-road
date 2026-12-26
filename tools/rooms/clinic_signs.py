"""Everything in the doctor's office that is written. SPOT as in signs.py.   python clinic_signs.py <folder>
What is cut out (letters on glass, dirt, wet feet) has alpha 0 or 255: the game cuts prints out, it does not blend them."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motel_signs import font
from textures import noise, srgb, flat
from chapel_signs import grime
S = 2048
BOX = {'eye': (0, 0, 400, 640), 'height': (404, 0, 564, 1024), 'ear': (568, 0, 928, 520), 'hands': (932, 0, 1292, 520), 'hear': (1296, 0, 1656, 520), 'signin': (1660, 0, 2044, 520), 'reception': (568, 524, 1168, 624), 'please': (1172, 524, 1656, 684), 'name': (568, 628, 1168, 788), 'exam': (1172, 688, 1472, 788), 'seat': (1660, 524, 2044, 764),
       'calendar': (0, 644, 300, 1024), 'lime': (0, 1536, 1028, 1628), 'dirtA': (0, 1632, 512, 2048), 'dirtB': (516, 1632, 1028, 2048), 'mag0': (1896, 1052, 2044, 1252), 'mag1': (1896, 1256, 2044, 1456), 'mag2': (304, 644, 400, 774), 'mag3': (1896, 1460, 2044, 1660), 'draw0': (1032, 1536, 1392, 1796), 'draw1': (1396, 1536, 1740, 1796), 'draw2': (1032, 1800, 1392, 2044), 'foot': (1396, 1800, 1476, 1980), 'step': (1480, 1800, 1560, 1980), 'keys': (1564, 1800, 1684, 1980), 'tabs': (568, 792, 1168, 1024), 'number': (1476, 688, 1656, 788), 'hours': (1688, 1800, 2044, 2044), 'food': (1744, 1664, 2044, 1796), 'labels': (1172, 792, 1656, 1024), 'pain': (1660, 768, 2044, 1024)}
BOX.update({'form%d' % i: (i * 316, 1028, i * 316 + 312, 1532) for i in range(6)})
SPOT = {k: ((a + 1.5) / S, 1 - (d - 1.5) / S, (c - 1.5) / S, 1 - (b + 1.5) / S) for k, (a, b, c, d) in BOX.items()}
WHO = [('Joan Linden', '44', 'pen', (34, 44, 110)), ('O. Brandt', '71', 'script', (30, 30, 36)), ('Teagan Marsh', '9', 'round', (120, 60, 120)), ('E. Marlow', '38', 'pen', (30, 30, 36)), ('Vera Stroud', '66', 'script', (34, 44, 110)), ('Sam Pell', '27', 'round', (30, 34, 44))]
SAID = [('no', 'yes', '6 days', 'fine', 'by the sink'), ('no', 'yes', 'Since Sunday', 'fine', 'in the bath'), ('no', 'yes', '5 nights', 'good', 'my bed'), ('no', 'yes', 'a week', 'fine', 'driving'), ('no', 'yes', 'Sunday', 'fine', 'at church'), ('no', 'yes', '6 days', 'fine', 'the boat')]

HEIGHT = (52, 140.8)       # where the children's measure begins above the floor, and how high it is

def paint(folder):
    im = Image.new('RGBA', (S, S), (190, 194, 190, 255)); r = np.random.default_rng(91); INK, BLUE, RED, SEA, PAPER = (34, 38, 42), (38, 62, 116), (156, 44, 38), (52, 112, 112), (214, 217, 210)
    def page(k, c=PAPER): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.08, blur=.4, edge=.10):
        a, b, e, f = BOX[k]; w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float)
        y, x = np.mgrid[0:h, 0:w]; e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 9.); q *= 1 - (age * n + edge * e)[..., None] * np.array([1., 1., 1.1]); q += np.round(r.normal(0, .7, (h, w, 1))); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c, x0=0): d.text((x0 + (w - d.textlength(t, f)) / 2, y), t, c, f)
    # the eye chart
    p, d = page('eye', (222, 225, 218)); y, Y = 10, []
    for t, s in (('E', 150), ('F P', 100), ('T O Z', 74), ('L P E D', 54), ('P E C F D', 42), ('E D F C Z P', 34), ('F E L O P Z D', 27), ('D E F P O T E C', 21), ('L E F O D P C T', 15)): f = font('sans', s); mid(d, 400, y, t, f, INK); y += int(s * .94) + 14; Y.append(y)
    d.line((40, Y[4] - 4, 360, Y[4] - 4), (60, 140, 80), 4); d.line((40, Y[7] - 4, 360, Y[7] - 4), RED, 4); [d.text((12, q), str(i + 1), INK, font('thin', 14)) for i, q in enumerate((80, 200, 300, 385))]; put('eye', p)
    # how tall they are: the marks of one child go down
    p, d = page('height', (206, 214, 204)); d.polygon([(60, 1023), (52, 640), (66, 300), (58, 120), (76, 40), (104, 40), (100, 120), (108, 300), (112, 640), (118, 1023)], (110, 150, 150)); d.ellipse((58, 8, 118, 66), (110, 150, 150)); d.polygon([(110, 26), (156, 38), (112, 46)], (200, 150, 70)); d.ellipse((92, 24, 102, 34), INK)
    Z = lambda inch: 1023 * (1 - (inch * 2.54 - HEIGHT[0]) / HEIGHT[1])      # feet and inches, true to the floor
    for i in range(24, 73):
        y = Z(i)
        if 0 < y < 1023: d.line((0, y, 28 if i % 12 == 0 else 18 if i % 6 == 0 else 10, y), INK, 3 if i % 6 == 0 else 2)
        if i % 12 == 0: d.text((30, min(1000, max(2, y - 11))), "%d'" % (i // 12), INK, font('sans', 24))
        elif i % 6 == 0: d.text((22, y - 8), '6"', INK, font('sans', 14))
    for i, (n, y) in enumerate((('Pip, spring', 470), ('Pip, summer', 506), ('Pip, fall', 560), ('Pip, Monday', 634), ('Pip', 742), ('Tea', 402))): d.line((64, y, 158, y), RED if n[0] == 'P' else BLUE, 4); d.text((58, y - 21), n, INK, font('pen', 18))
    put('height', p)
    p, d = page('ear', (214, 216, 200)); mid(d, 360, 14, 'THE EAR', font('sans', 46), SEA); d.ellipse((60, 90, 220, 330), (206, 164, 140)); d.ellipse((88, 118, 200, 290), (184, 132, 112)); d.ellipse((120, 160, 190, 262), (212, 172, 148)); d.polygon([(190, 196), (290, 206), (290, 226), (190, 230)], (150, 90, 80)); [d.arc((270 - q, 190 - q, 300 + q, 230 + q), 0, 330 - 9 * q, (90, 70, 110), 6) for q in (4, 14, 24, 34)]
    for x0, y0, x1, y1, t in ((90, 100, 30, 372, 'outer'), (240, 216, 150, 372, 'canal'), (310, 200, 262, 372, 'drum')): d.line((x0, y0 + 40, x1 + 24, y1), INK, 2); d.text((x1, y1), t, INK, font('sans', 21))
    mid(d, 360, 420, 'Never put anything', font('pen', 28), INK); mid(d, 360, 456, 'smaller than an elbow in it.', font('pen', 28), INK); put('ear', p)
    p, d = page('hands', (196, 214, 214)); mid(d, 360, 18, 'WASH', font('round', 84), BLUE); mid(d, 360, 100, 'YOUR HANDS', font('round', 58), BLUE); [d.rounded_rectangle((70 + 44 * i, 210 - (0, 22, 30, 16)[i], 106 + 44 * i, 350), 18, (222, 226, 218), BLUE, 4) for i in range(4)]; d.rounded_rectangle((70, 290, 240, 420), 30, (222, 226, 218), BLUE, 4); d.rounded_rectangle((226, 300, 296, 340), 18, (222, 226, 218), BLUE, 4); [d.ellipse((x, y, x + q, y + q), (232, 240, 238), SEA, 2) for x, y, q in ((60, 380, 40), (240, 360, 30), (276, 400, 22), (200, 410, 34))]; mid(d, 360, 452, 'twenty seconds, warm water', font('sans', 21), INK); put('hands', p)
    p, d = page('hear', (40, 74, 80)); mid(d, 360, 26, 'IF YOU', font('sans', 50), (214, 220, 208)); mid(d, 360, 82, 'HEAR IT', font('sans', 70), (232, 226, 170)); [d.arc((180 - q, 250 - q, 180 + q, 250 + q), 200, 340, (150, 196, 190), 7) for q in (30, 56, 82, 108)]; [mid(d, 360, 300 + 38 * i, t, font('sans', 25), (214, 220, 208)) for i, t in enumerate(('Sit down.', 'Tell the front desk.', 'Do not hum along.', 'Somebody will call you.'))]; mid(d, 360, 474, 'County Health', font('thin', 22), (150, 196, 190)); put('hear', p)
    p, d = page('signin'); mid(d, 384, 12, 'PLEASE SIGN IN', font('sans', 34), INK); [d.text((x, 60), t, SEA, font('sans', 18)) for x, t in ((14, 'NAME'), (214, 'TIME'), (300, 'FOR'))]; names = ['J. Linden', 'O. Brandt', 'Teagan M.', 'E. Marlow', 'V. Stroud', 'S. Pell', 'H. Oakes', 'Mrs. Teague', 'R. Sayer', 'Pip', 'M. Oakes', 'June']
    for i in range(16):
        y = 84 + 27 * i; d.line((8, y + 25, 376, y + 25), (150, 164, 168), 1)
        if i < 12: c = BLUE if i % 3 else INK; g = font(('pen', 'script')[i % 2], 22); d.text((14 + r.normal(0, 2), y), names[i], c, g); d.text((214, y), '4:10', c, g); d.text((302, y), 'ears', c, g)
    d.line((206, 58, 206, 516), (150, 164, 168), 1); d.line((292, 58, 292, 516), (150, 164, 168), 1); put('signin', p)
    p, d = page('reception', (52, 104, 106)); mid(d, 600, 14, 'RECEPTION', font('sans', 66), (222, 228, 218)); put('reception', p)
    p, d = page('please', (222, 226, 218)); d.rectangle((6, 6, 477, 153), outline=SEA, width=4); mid(d, 484, 18, 'Slide the glass', font('sans', 44), INK); mid(d, 484, 76, 'and wait to be called', font('sans', 36), INK); put('please', p)
    q = Image.new('RGBA', (600, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(q); mid(d, 600, 0, 'DR. A. HOLLIS', font('sans', 74), (226, 232, 226, 255)); mid(d, 600, 88, 'Family Medicine', font('sans', 46), (226, 232, 226, 255)); im.paste(q, BOX['name'][:2])
    p, d = page('exam', (52, 104, 106)); mid(d, 300, 18, 'EXAM 1', font('sans', 58), (222, 228, 218)); put('exam', p)
    p, d = page('seat', (222, 226, 218)); mid(d, 384, 22, 'PLEASE FILL IN', font('sans', 40), SEA); mid(d, 384, 72, 'EVERY LINE', font('sans', 50), SEA); mid(d, 384, 142, 'The doctor cannot see you', font('sans', 25), INK); mid(d, 384, 174, 'until the form is done.', font('sans', 25), INK); put('seat', p)
    p, d = page('calendar'); d.rectangle((0, 0, 300, 170), (150, 178, 176)); d.polygon([(0, 170), (0, 110), (90, 60), (180, 120), (300, 90), (300, 170)], (96, 128, 128)); mid(d, 300, 176, 'DECEMBER', font('sans', 36), INK); [d.text((16 + 39 * ((i + 2) % 7), 224 + 29 * ((i + 2) // 7)), str(i + 1), INK, font('sans', 19)) for i in range(31)]; put('calendar', p)
    # the forms: six people, six hands, and every one of them stops at the seventh line
    ASK = ['1  Name', '2  Age', '3  Any fever?', '4  Trouble sleeping?', '5  Since when?', '6  How do you feel now?', '7  Where were you when', '    you first heard it?', '8  What does it say?', '9  Who else is coming?']
    for i, (n, a, f, c) in enumerate(WHO):
        p, d = page('form%d' % i, (222, 225, 219)); d.rectangle((0, 0, 312, 44), SEA); mid(d, 312, 8, 'NEW PATIENT', font('sans', 27), (226, 232, 224)); A = [n, a, SAID[i][0], SAID[i][1], SAID[i][2], SAID[i][3]]; g = font(f, 30)
        for j, t in enumerate(ASK):
            y = 54 + 45 * j; d.text((12, y), t, INK, font('sans', 16))
            if j == 6: continue
            d.line((30, y + 42, 300, y + 42), (130, 146, 150), 1)
            if j < 6: d.text((60 + r.normal(0, 8), y + 13 + r.normal(0, 1)), A[j], c, g)
        y = 54 + 45 * 7 + 40; d.line([(34, y), (40 + 4 * i, y - 1)], c, 3); d.ellipse((37 + 4 * i, y - 4, 44 + 4 * i, y + 3), c); put('form%d' % i, p)      # a pen came down on the line, and stayed there
    for i, (t, u, c) in enumerate((('HOME', 'Twelve warm soups', (150, 80, 52)), ('SHORE', 'Walks by the water', (56, 104, 124)), ('QUILTER', 'Winter stars', (90, 74, 116)), ('TRUCKS', 'Chains or no chains', (92, 96, 60)))): p, d = page('mag%d' % i, c); w = p.size[0]; mid(d, w, 8, t, font("serif", 34 if len(t) < 7 else 28 if w > 100 else 18), (226, 224, 206)); d.ellipse((34, 62, 114, 142), tuple(min(255, int(q * 1.5)) for q in c)); d.rectangle((14, 118, 134, 152), tuple(int(q * .7) for q in c)); mid(d, 148, 166, u, font('sans', 13), (226, 224, 206)); put('mag%d' % i, p, .2)
    # drawings from the children's corner: a house; a line of people; the same line, up to the neck in blue
    def crayon(d, P, c, w=5): d.line([(x + r.normal(0, 1.4), y + r.normal(0, 1.4)) for x, y in P], c, w)
    def man(d, x, y, h, c): d.ellipse((x - h * .13, y - h, x + h * .13, y - h * .74), outline=c, width=4); crayon(d, [(x, y - h * .74), (x, y - h * .3)], c); [crayon(d, [(x, y - h * .3), (x + s * h * .14, y)], c) for s in (-1, 1)]; crayon(d, [(x - h * .22, y - h * .56), (x + h * .22, y - h * .56)], c)
    p, d = page('draw0', (224, 226, 216)); crayon(d, [(90, 220), (90, 120), (180, 60), (270, 120), (270, 220), (90, 220)], (170, 60, 50)); crayon(d, [(160, 220), (160, 160), (200, 160), (200, 220)], (110, 80, 50)); [crayon(d, [(10, 224 + 5 * j), (350, 224 + 5 * j)], (80, 140, 80), 4) for j in range(4)]; d.ellipse((290, 20, 336, 66), outline=(220, 180, 60), width=6); man(d, 50, 222, 70, (60, 60, 70)); man(d, 310, 222, 46, (60, 60, 70)); put('draw0', p)
    C = [(170, 60, 50), (70, 90, 160), (90, 130, 80), (150, 100, 50), (110, 70, 130), (60, 60, 70)]
    p, d = page('draw1', (224, 226, 216)); [man(d, 30 + 40 * i, 150 + 9 * i, 74 - 4 * i, C[i % 6]) for i in range(8)]; [crayon(d, [(x, 214 + 9 * j + 5 * np.sin(x * .05 + j)) for x in range(150, 344, 12)], (60, 110, 170), 6) for j in range(5)]; put('draw1', p)
    p, d = page('draw2', (224, 226, 216)); [man(d, 40 + 40 * i, 190, 110, C[i % 6]) for i in range(8)]; [crayon(d, [(x, 118 + 9 * j + 5 * np.sin(x * .05 + j)) for x in range(0, 362, 12)], (60, 110, 170), 7) for j in range(14)]; d.text((120, 12), 'us', (60, 60, 70), font('pen', 44)); put('draw2', p)
    p, d = page('tabs', (206, 200, 172)); x = 0       # folders, seen from the front: their edges and the coloured tabs
    while x < 600: w = int(r.integers(5, 13)); q = r.uniform(.72, 1.05); d.rectangle((x, 0, x + w, 232), tuple(int(c * q) for c in (206, 198, 168))); d.line((x, 0, x, 232), (90, 86, 74), 1); y = int(r.integers(0, 6)) * 30 + 14; d.rectangle((x + 1, y, x + w - 1, y + 26), [(150, 60, 54), (60, 100, 130), (196, 160, 70), (80, 130, 96), (120, 84, 130)][int(r.integers(0, 5))]); x += w + 1
    put('tabs', p, .15)
    p, d = page('number', (30, 32, 34)); mid(d, 180, 6, 'NOW SEEING', font('sans', 18), (190, 196, 190)); mid(d, 180, 26, '41', font('mono', 66), (120, 44, 36)); put('number', p)
    p, d = page('hours', (222, 226, 218)); mid(d, 356, 12, 'OFFICE HOURS', font('sans', 38), SEA); [d.text((40, 70 + 40 * j), t, INK, font('sans', 27)) for j, t in enumerate(('Mon to Fri   8 to 5', 'Saturday     9 to 12', 'Walk in. We are here.'))]; put('hours', p)
    p, d = page('food', (206, 150, 60)); mid(d, 300, 12, 'FISH FLAKES', font('round', 48), (40, 50, 60)); mid(d, 300, 70, 'a pinch a day', font('pen', 30), (40, 50, 60)); put('food', p)
    p, d = page('labels'); [(d.rectangle((6 + 120 * i, 6, 118 + 120 * i, 224), ((190, 206, 210), (214, 200, 180), (196, 212, 190), (212, 190, 192))[i], (110, 120, 120), 2), mid(d, 112, 20, ('GAUZE', 'TAPE', 'SWABS', 'GLOVES')[i], font('sans', 23), INK, 6 + 120 * i), d.rectangle((30 + 120 * i, 70, 94 + 120 * i, 130), SEA)) for i in range(4)]; put('labels', p)
    p, d = page('pain'); mid(d, 384, 10, 'HOW IS IT TODAY?', font('sans', 34), INK)
    for i in range(6): x = 36 + 63 * i; c = [(90, 160, 100), (130, 170, 90), (190, 180, 80), (210, 150, 70), (200, 110, 60), (170, 60, 50)][i]; d.ellipse((x - 27, 84, x + 27, 138), c, INK, 2); [d.ellipse((x + s * 9 - 3, 100, x + s * 9 + 3, 106), INK) for s in (-1, 1)]; d.arc((x - 14, 108, x + 14, 128), 20, 160, INK, 3); mid(d, 0, 148, str(i * 2), font('sans', 24), INK, x)      # they all smile
    mid(d, 384, 200, 'point to your face', font('pen', 28), INK); put('pain', p)
    p, d = page('keys', (190, 194, 188)); [(d.rounded_rectangle((8 + 37 * (i % 3), 10 + 42 * (i // 3), 38 + 37 * (i % 3), 44 + 42 * (i // 3)), 5, (120, 126, 126)), mid(d, 30, 14 + 42 * (i // 3), '123456789*0#'[i], font('sans', 20), INK, 8 + 37 * (i % 3))) for i in range(12)]; put('keys', p)
    for k, sd, col in (('dirtA', 61, (.17, .175, .168)), ('dirtB', 62, (.15, .155, .15))): im.paste(grime(sd, col).resize((512, 416), Image.NEAREST), BOX[k][:2])
    # lime on the glass of the tank: one straight dull line, below it ragged stains that ran down and dried
    w, h = 1028, 92; q = np.random.default_rng(8); y, x = np.mgrid[0:h, 0:w]; nz = lambda c: np.asarray(Image.fromarray((q.random((1, max(3, w // c))) * 255).astype(np.uint8)).resize((w, 1), 3))[0] / 255.; run = 5 + 26 * nz(46) ** 2 + 62 * np.clip(nz(9) - .55, 0, 1) * nz(60) ** 1.5 * 2; line = (y >= 3) & (y < 7 + 2.5 * nz(5)); a = np.where(line, .86, .62 * np.clip(1 - (y - 6) / run, 0, 1) ** 1.3 * (y > 6)); a = q.random((h, w)) < a; c = np.array((132, 131, 120.)) * (.86 + .20 * q.random((h, w, 1)) ** 2); im.paste(Image.fromarray(np.dstack([c, a * 255.]).astype(np.uint8), 'RGBA'), BOX['lime'][:2])
    # a bare foot and a boot, wet, toes up
    q = Image.new('L', (80, 180), 0); d = ImageDraw.Draw(q); d.ellipse((14, 38, 66, 96), 255); d.polygon([(20, 70), (40, 80), (42, 130), (24, 130)], 255); d.ellipse((18, 118, 58, 172), 255); d.ellipse((46, 6, 68, 36), 255); [d.ellipse((x, y, x + w, y + w * 1.2), 255) for x, y, w in ((33, 10, 13), (21, 17, 12), (12, 26, 10), (5, 38, 9))]
    e = Image.new('L', (80, 180), 0); d = ImageDraw.Draw(e); d.ellipse((12, 4, 68, 94), 255); d.rectangle((20, 50, 60, 116), 255); d.rounded_rectangle((18, 118, 62, 174), 16, 255); [d.line((8, y, 72, y + 5), 0, 4) for y in range(14, 176, 13)]
    for k, q, c, o in (('foot', q, (74, 88, 88), .985), ('step', e, (88, 94, 92), .82)): a = (np.asarray(q) > 127) & (np.random.default_rng(4).random((180, 80)) < o); im.paste(Image.fromarray(np.dstack([np.ones((180, 80, 3)) * c, a * 255]).astype(np.uint8), 'RGBA'), BOX[k][:2])
    a = np.asarray(im).copy(); a[..., :3] &= 252; im = Image.fromarray(a, 'RGBA'); im.save(folder + '/T_Clinic_D.png', optimize=True); return im
if __name__ == '__main__': paint(sys.argv[1])
