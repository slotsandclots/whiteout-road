"""Everything small that is printed, scratched or worn in the apartment house in Carrow: lobby, shared kitchen and roof use this one picture, T_Carrow_D.png.
It also paints the terrazzo of the lobby. SPOT as in signs.py. python lobby_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
from textures import noise, step, mix, flat, scratches, save, N
S = 2048
BOX = {'dial': (0, 0, 900, 470), 'cert': (910, 0, 1310, 520), 'heights': (1320, 0, 1560, 900), 'bell': (1570, 0, 1990, 640), 'arc': (0, 480, 900, 1100), 'wetA': (910, 530, 1310, 930), 'wetB': (910, 940, 1310, 1340),
       'soot': (0, 1110, 440, 1550), 'drip': (450, 1110, 900, 1550), 'print': (1320, 910, 1460, 1190), 'print2': (1470, 910, 1610, 1190), 'fridge': (1620, 650, 2040, 750), 'energy': (1620, 760, 1800, 1010), 'exting': (1810, 760, 2040, 1010), 'roofdoor': (1620, 1020, 2040, 1240),
       'plate': (1320, 1200, 1610, 1290), 'aptdoor': (1320, 1300, 1610, 1420), 'range': (1620, 1250, 2040, 1310), 'mtag': (1620, 1320, 1760, 1500), 'burn': (1770, 1320, 2040, 1590)}
BOX.update({'col%d' % i: (910 + 66 * i, 1350, 972 + 66 * i, 1410) for i in range(6)}); BOX.update({'col%d' % i: (910 + 66 * (i - 6), 1420, 972 + 66 * (i - 6), 1480) for i in range(6, 10)}); BOX.update({'let%d' % i: (1174 + 66 * i, 1420, 1236 + 66 * i, 1480) for i in range(2)}); BOX.update({'let%d' % i: (910 + 66 * (i - 2), 1490, 972 + 66 * (i - 2), 1550) for i in range(2, 4)})
BOX.update({'date%d' % i: ((i % 4) * 300, 1560 + (i // 4) * 80, (i % 4) * 300 + 294, 1634 + (i // 4) * 80) for i in range(8)})
BOX.update({'mark%d' % i: ((i % 11) * 184, 1840, (i % 11) * 184 + 180, 2040) for i in range(11)}); BOX['tally'] = (1210, 1600, 1760, 1830); BOX['hands'] = (1770, 1600, 2040, 1830); BOX['news'] = (0, 1725, 600, 1835); BOX['magnet'] = (610, 1725, 1200, 1835)
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}

def paint(folder):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); r = np.random.default_rng(31)
    def page(k, c=None): a, b, e, f = BOX[k]; p = Image.new('RGBA', (e - a, f - b), (*c, 255) if c else (0, 0, 0, 0)); return p, ImageDraw.Draw(p), e - a, f - b
    def put(k, p, age=.16, blur=.6):
        w, h = p.size; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur)) if blur else p).astype(float); n = np.asarray(Image.fromarray((r.random((max(3, h // 45), max(3, w // 45))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.
        q[..., :3] *= 1 - age * n[..., None] * np.array([.7, 1, 1.35]); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), 'RGBA'), BOX[k][:2])
    def field(k, f, c, blur=0):       # a stain: f(x, y) from 0 to 1 is how much of colour c is there
        a, b, e, g = BOX[k]; w, h = e - a, g - b; y, x = np.mgrid[0:h, 0:w]; al = np.clip(f(x / w, y / h, w, h), 0, 1); q = np.dstack([np.full((h, w), v) for v in c] + [al * 255]).astype(np.uint8); im.paste(Image.fromarray(q, 'RGBA'), (a, b))
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    cloud = lambda w, h, s, seed: np.asarray(Image.fromarray(((noise(seed, s) * .5 + .5).clip(0, 1) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.
    BR, INK = (190, 150, 82), (28, 25, 26)
    # the half round dial over the elevator: ten floors
    p, d, w, h = page('dial'); d.pieslice((10, 10, w - 10, 2 * h - 30), 180, 360, (20, 30, 27), (150, 116, 62), 10); d.pieslice((300, 300, w - 300, 2 * h - 330), 180, 360, (150, 116, 62), None)
    for i in range(10):
        a = math.pi * (1 - (i + .5) / 10); x, y = w / 2 + 350 * math.cos(a), h - 10 - 350 * math.sin(a); t = 'L' if i == 0 else str(i + 1); f = font('sans', 58); q = Image.new('RGBA', (110, 90), (0, 0, 0, 0)); ImageDraw.Draw(q).text((55 - f.getlength(t) / 2, 10), t, BR, f); q = q.rotate(math.degrees(a) - 90, resample=3); p.alpha_composite(q, (int(x - 55), int(max(0, y - 45)))); d.line([(w / 2 + k * math.cos(math.pi * (1 - i / 10)), h - 10 - k * math.sin(math.pi * (1 - i / 10))) for k in (285, 430)], (110, 86, 48), 3) if i else None
    put('dial', p, .3)
    p, d, w, h = page('cert', (206, 204, 188)); d.rectangle((12, 12, w - 12, h - 12), outline=(60, 80, 74), width=4); mid(d, w, 34, 'CITY OF CARROW', font('serif', 36), INK); mid(d, w, 80, 'Bureau of Buildings', font('thin', 26), INK); mid(d, w, 130, 'ELEVATOR INSPECTION', font('sans', 27), INK)
    for j, (a, b) in enumerate((('Device', 'PE 0417'), ('Capacity', '1,500 lb / 8 pers.'), ('Address', '212 Alder Street'))): d.text((34, 186 + 40 * j), a, (70, 70, 70), font('thin', 24)); d.text((150, 184 + 40 * j), b, INK, font('mono', 20))
    for j, (a, b, c) in enumerate((('03/14/24', 'R. Oduya', 'PASS'), ('09/19/24', 'R. Oduya', 'PASS'), ('04/02/25', 'L. Marsh', 'PASS'), ('10/08/25', 'L. Marsh', 'SEE NOTE'), ('', '', ''))): y = 322 + 34 * j; d.line((30, y + 30, w - 30, y + 30), (120, 124, 118), 1); d.text((34, y), a, (30, 34, 90), font('hand', 24)); d.text((160, y), b, (30, 34, 90), font('hand', 26)); d.text((282, y), c, (30, 34, 90) if c == 'PASS' else (130, 30, 24), font('hand', 24 if c == 'PASS' else 20))
    put('cert', p, .25)
    # how tall the children were, in pencil and pen, on the side of the wardrobe
    p, d, w, h = page('heights')
    for y, n, t in ((820, 'Mia 3', 0), (742, 'Mia 4', 0), (700, 'Theo 3', 1), (668, 'Mia 5', 0), (628, 'Theo 4', 1), (590, 'Mia 6', 0), (548, 'Theo 5', 1), (520, 'Mia 7', 0), (446, 'Mia 8', 0), (424, 'Theo 7', 1), (372, 'Mia 9', 0)): c = (40, 34, 32, 225) if not t else (36, 44, 104, 225); s = int(r.integers(-5, 6)); d.line((20 + 6 * t, y, 130 - 6 * t, y + s), c, 4); d.text((140, y - 20 + s), n, c, font('hand', 32))
    put('heights', p, 0, .8)
    # the bell board: four columns of buttons, most of the names long gone
    p, d, w, h = page('bell', (150, 148, 142)); d.rectangle((8, 8, w - 9, h - 9), outline=(96, 94, 90), width=3); d.rounded_rectangle((120, 24, 300, 104), 8, (46, 46, 47)); [d.line((130, 34 + 9 * i, 290, 34 + 9 * i), (84, 84, 84), 3) for i in range(8)]
    for i in range(10):
        for j in range(4): x, y = 22 + 98 * j, 122 + 50 * i; d.ellipse((x, y + 6, x + 22, y + 28), (56, 56, 58), (30, 30, 30), 2); d.rectangle((x + 28, y + 6, x + 90, y + 28), (208, 206, 194) if r.random() < .55 else (120, 118, 112)); d.text((x + 31, y + 7), '%d%s' % (10 - i, 'ABCD'[j]), (60, 58, 56), font('mono', 17))
    put('bell', p, .3)
    # where something heavy on small wheels is rolled in front of the door each night: four arcs, white in the polish
    p, d, w, h = page('arc')
    for k, (q, a) in enumerate(((840, 150), (800, 190), (470, 150), (430, 170))):
        for j in range(5): o = r.uniform(-7, 7); d.arc((30 - q + o, h - 20 - q + o, 30 + q + o, h - 20 + q + o), 272 + r.uniform(0, 12), 352 - r.uniform(0, 20), (196, 196, 184, int(a * r.uniform(.25, .75))), int(r.integers(2, 6)))
    put('arc', p, 0, 1.6)
    for k, s in (('wetA', 71), ('wetB', 72)): field(k, lambda x, y, w, h, s=s: .62 * step(.0, .34, .5 - np.hypot(x - .5, y - .5) - .30 * cloud(w, h, .3, s) + .08), (18, 20, 20))
    field('soot', lambda x, y, w, h: .8 * np.exp(-((x - .5) / .22) ** 2) * step(0, .9, y) * step(0, .12, 1 - y) * (.5 + .8 * cloud(w, h, .3, 73)), (14, 12, 11)); field('drip', lambda x, y, w, h: .5 * cloud(w, h, .12, 74) * step(.35, .75, noise(75, .16, stretch=(.5, 14))[:h, :w] + .4 - .5 * y) * step(0, .08, x) * step(0, .08, 1 - x) * step(0, .2, 1 - y), (96, 74, 44))
    field('burn', lambda x, y, w, h: .8 * step(0, .2, .42 - np.hypot(x - .5, y - .5) + .10 * cloud(w, h, .2, 76)), (22, 14, 9))
    for k, sole in (('print', 0), ('print2', 1)):      # a wet boot, toe up
        p, d, w, h = page(k); c = (24, 25, 25, 200); d.rounded_rectangle((26, 12, 112, 178), 40, c); d.rounded_rectangle((34, 190, 104, 268), 24, c)
        for i in range(9): y = 26 + 28 * i; d.line([(20, y + (8 if sole else 0)), (70, y + (0 if sole else 10)), (120, y + 8)], (0, 0, 0, 0), 9)
        q = np.asarray(p.filter(ImageFilter.GaussianBlur(2.2))).astype(float); q[..., 3] *= .35 + .75 * cloud(w, h, .3, 77 + sole); im.paste(Image.fromarray(q.clip(0, 255).astype(np.uint8), 'RGBA'), BOX[k][:2])
    p, d, w, h = page('fridge'); d.text((14, 18), 'Norvane', (112, 114, 116, 255), font('hand', 72)); d.text((300, 46), 'FROST-FREE', (112, 114, 116, 255), font('sans', 17)); put('fridge', p, 0)
    p, d, w, h = page('energy', (206, 172, 40)); d.rectangle((0, 0, w, 34), (24, 24, 24)); mid(d, w, 6, 'ENERGY GUIDE', font('sans', 20), (206, 172, 40)); mid(d, w, 70, '$71', font('sans', 62), INK); mid(d, w, 140, 'est. yearly cost', font('thin', 20), INK); d.line((14, 190, w - 14, 190), INK, 5); d.polygon([(96, 178), (84, 160), (108, 160)], INK); put('energy', p, .3)
    p, d, w, h = page('exting', (150, 24, 20)); d.rectangle((14, 14, w - 14, 74), (222, 218, 206)); mid(d, w, 22, 'FIRE', font('sans', 40), (150, 24, 20)); [d.text((20, 90 + 38 * j), t, (226, 222, 210), font('sans', 21)) for j, t in enumerate(('1  PULL PIN', '2  AIM LOW', '3  SQUEEZE', '4  SWEEP'))]; put('exting', p, .2)
    p, d, w, h = page('roofdoor', (138, 26, 22)); d.rectangle((9, 9, w - 10, h - 10), outline=(214, 208, 192), width=4); mid(d, w, 28, 'ROOF', font('sans', 66), (218, 212, 196)); mid(d, w, 116, 'KEEP DOOR CLOSED', font('sans', 30), (218, 212, 196)); mid(d, w, 160, 'ALARM WILL SOUND', font('sans', 30), (218, 212, 196)); put('roofdoor', p, .3)
    p, d, w, h = page('plate', (126, 98, 52)); d.rectangle((5, 5, w - 6, h - 6), outline=(70, 52, 26), width=3); mid(d, w, 22, 'ELEVATOR', font('serif', 42), (40, 30, 16)); put('plate', p, .3)
    p, d, w, h = page('aptdoor'); mid(d, w, 4, '6C', font('serif', 104), (176, 138, 72, 255)); put('aptdoor', p, .2)
    p, d, w, h = page('range', (30, 30, 31)); [d.text((22 + 100 * i, 18), t, (190, 188, 180), font('sans', 18)) for i, t in enumerate(('L FRONT', 'L REAR', 'R REAR', 'R FRONT'))]; put('range', p, .1)
    p, d, w, h = page('mtag', (214, 212, 204)); [mid(d, w, 12 + 26 * i, t, font('sans', 13), INK) for i, t in enumerate(('UNDER PENALTY', 'OF LAW THIS TAG', 'NOT TO BE', 'REMOVED EXCEPT', 'BY THE', 'CONSUMER'))]; put('mtag', p, .2)
    for i in range(10): p, d, w, h = page('col%d' % i); mid(d, w, 6, str(i + 1), font('serif', 42), (52, 38, 18, 255)); put('col%d' % i, p, 0, .4)
    for i in range(4): p, d, w, h = page('let%d' % i); mid(d, w, 6, 'ABCD'[i], font('serif', 42), (52, 38, 18, 255)); put('let%d' % i, p, 0, .4)
    for i, t in enumerate(('SUN 12/20', 'SUN 12/20', 'MON 12/21', 'MON 12/21', 'TUE 12/22', 'TUE 12/22', 'WASH ONLY', 'BOIL FIRST')):       # tape on the jugs, one black marker, two hands
        p, d, w, h = page('date%d' % i, (212, 200, 160) if i < 6 else (170, 188, 200)); d.text((16 + int(r.integers(0, 12)), 10), t, (26, 24, 30, 255), font('hand' if i % 2 else 'sans', 46 if i % 2 else 41)); p = p.rotate(float(r.uniform(-1.2, 1.2)), resample=3, fillcolor=(212, 200, 160, 255) if i < 6 else (170, 188, 200, 255)); put('date%d' % i, p, .2)
    # eleven bowls, eleven people: everybody paints a mark of their own
    C = [(170, 40, 30), (34, 74, 140), (30, 104, 70), (190, 120, 24), (90, 48, 120), (24, 24, 28), (24, 116, 130), (160, 54, 90), (120, 78, 40), (50, 90, 40), (24, 24, 28)]
    for i in range(11):
        p, d, w, h = page('mark%d' % i); c = (*C[i], 255); X, Y = 90, 100; L = lambda P, t=11: d.line(P, c, t, joint='curve')
        if i == 0: d.ellipse((60, 70, 120, 130), c); [L([(X + 42 * math.cos(a), Y + 42 * math.sin(a)), (X + 66 * math.cos(a), Y + 66 * math.sin(a))]) for a in np.arange(8) * .785]
        if i == 1: d.ellipse((36, 72, 124, 128), c); d.polygon([(116, 100), (156, 66), (150, 134)], c); d.ellipse((56, 88, 68, 100), (220, 220, 210, 255))
        if i == 2: L([(90, 170), (90, 70)]); d.polygon([(90, 24), (44, 96), (136, 96)], c); d.polygon([(90, 60), (36, 140), (144, 140)], c)
        if i == 3: [L([(24, y), (57, y - 26), (90, y), (123, y - 26), (156, y)], 12) for y in (84, 128)]
        if i == 4: d.text((52, 24), 'R', c, font('serif', 130))
        if i == 5: d.ellipse((50, 68, 130, 148), c); d.polygon([(52, 88), (50, 36), (86, 68)], c); d.polygon([(128, 88), (130, 36), (94, 68)], c); [d.ellipse((x, 94, x + 12, 108), (210, 200, 90, 255)) for x in (68, 100)]
        if i == 6: [d.ellipse((x, y, x + 34, y + 34), c) for x, y in ((40, 50), (106, 50), (40, 116), (106, 116), (73, 83))]
        if i == 7: d.ellipse((40, 50, 92, 102), c); d.ellipse((88, 50, 140, 102), c); d.polygon([(43, 88), (137, 88), (90, 156)], c)
        if i == 8: d.ellipse((44, 40, 100, 96), None, c, 13); L([(92, 90), (142, 146)], 13); L([(142, 146), (156, 128)], 11); L([(122, 124), (136, 108)], 11)
        if i == 9: d.text((38, 30), 'Jo', c, font('hand', 118))
        if i == 10: L([(40, 50), (140, 150)], 14); L([(140, 50), (40, 150)], 14)
        put('mark%d' % i, p, 0, 1.0)
    p, d, w, h = page('tally'); [[d.line((20 + 105 * i + 18 * k, 20 + 105 * j + int(r.integers(-4, 5)), 24 + 105 * i + 18 * k, 90 + 105 * j), (52, 44, 40, 200), 5) for k in range(4)] + [d.line((12 + 105 * i, 78 + 105 * j, 92 + 105 * i, 34 + 105 * j), (52, 44, 40, 200), 5)] for j in range(2) for i in range(5 if j == 0 else 1)]; put('tally', p, 0, 1)
    field('hands', lambda x, y, w, h: .5 * step(0, .3, .4 - np.hypot((x - .5) * .9, y - .5) + .16 * cloud(w, h, .2, 79)), (46, 38, 28))
    p, d, w, h = page('news', (170, 166, 150)); d.text((14, 6), 'CARROW LEDGER', INK, font('serif', 40)); [d.line((14 + 145 * c, 56 + 8 * j, 14 + 145 * c + int(r.integers(90, 134)), 56 + 8 * j), (90, 88, 84), 3) for c in range(4) for j in range(6)]; put('news', p, .3)
    p, d, w, h = page('magnet'); d.rounded_rectangle((6, 10, 150, 100), 10, (30, 90, 60, 255)); d.text((20, 24), "Lou's", (230, 226, 210, 255), font('hand', 42)); d.text((22, 70), 'PIZZA 555-0142', (230, 226, 210, 255), font('sans', 15)); d.ellipse((190, 14, 280, 104), (170, 40, 30, 255)); d.ellipse((330, 14, 420, 104), (30, 60, 130, 255)); d.rounded_rectangle((460, 20, 580, 96), 8, (200, 160, 40, 255)); mid(d, 1040, 40, 'CPR', font('sans', 34), INK); put('magnet', p, .1)
    im.save(folder + '/T_Carrow_D.png')

def terrazzo(f):       # 120 cm: marble chips in pale cement, ground smooth, ninety years of wax. Tinted by the vertex colour
    r = np.random.default_rng(301); im = Image.new('RGB', (N, N), (0, 0, 0)); d = ImageDraw.Draw(im); hm = Image.new('L', (N, N)); dh = ImageDraw.Draw(hm); C = [(226, 220, 204), (206, 196, 176), (150, 148, 140), (96, 98, 94), (52, 54, 52), (166, 128, 100), (122, 136, 122)]; PR = [.30, .24, .16, .10, .07, .05, .08]
    for s0, n in ((9.5, 1900), (5.5, 5200), (2.8, 9000)):
        for _ in range(n):
            x, y = r.uniform(0, N, 2); q = s0 * r.uniform(.6, 1.35); k = r.integers(4, 7); a = np.sort(r.uniform(0, 6.283, k)); e = r.uniform(.6, 1); t = r.uniform(0, 6.283); P = [(q * math.cos(b), q * e * math.sin(b)) for b in a]; P = [(u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t)) for u, v in P]; c = tuple(int(v * r.uniform(.88, 1.08)) for v in C[r.choice(7, p=PR)])
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    if -20 < x + ox < N + 20 and -20 < y + oy < N + 20: d.polygon([(x + ox + u, y + oy + v) for u, v in P], c); dh.polygon([(x + ox + u, y + oy + v) for u, v in P], 255)
    chip = np.asarray(im.filter(ImageFilter.GaussianBlur(.5))).astype(float) / 255; chip = np.clip(chip, 0, 1) ** 2.2 * .72; m = np.asarray(hm.filter(ImageFilter.GaussianBlur(.6))) / 255.; dirt = step(.2, 1.5, noise(302, .4)); s = scratches(303, 150); base = flat([.30, .29, .255]) * (1 + .06 * noise(304, .01))[..., None]
    c = mix(base, chip, m * .92); c = mix(c, flat([.13, .12, .10]), .40 * dirt); save(f, 'Terrazzo', c * (1 - .10 * s)[..., None], .22 * m - .3 * s, .5, np.clip(.20 + .22 * dirt + .10 * (1 - m) + .22 * s, .08, 1))
def wallcoat(f):       # 240 cm of plaster under ninety years of paint: smooth, a few hairlines, the roller, old water from above
    cr = np.abs(noise(311, .5, rough=1.25)); crack = (1 - step(0, .007, cr)) * step(.35, .9, noise(312, .4)); big = noise(313, .5); run = step(.5, 1.4, noise(314, .45, stretch=(3, .4), rough=1.3)); edge = np.exp(-((run - .5) / .16) ** 2) * step(.1, .5, run)
    c = flat([.60, .58, .53]) * (1 + .05 * big + .015 * noise(315, .02))[..., None]; c = mix(c, flat([.42, .34, .23]), .20 * run + .10 * edge); c = mix(c, flat([.24, .21, .17]), .6 * crack)
    save(f, 'Wallcoat', c, .9 * noise(316, .22) + .16 * noise(317, .006) - 1.1 * crack, .45, .56 + .06 * big + .16 * run)
if __name__ == '__main__': 'nofloor' in sys.argv or wallcoat(sys.argv[1]); paint(sys.argv[1]); 'nofloor' in sys.argv or terrazzo(sys.argv[1])
