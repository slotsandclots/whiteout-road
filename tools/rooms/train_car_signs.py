"""What is written or worn in the coach people live in: a train drawn with a finger into the frost, marks on the window post that say how tall somebody is, labels of tins, wet soles. SPOT as in signs.py.
The game cuts these pictures out hard. python train_car_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
S = 2048
BOX = {'finger': (0, 0, 1000, 900), 'marks': (1004, 0, 1264, 860), 'tin0': (1268, 0, 1668, 180), 'tin1': (1268, 184, 1668, 364), 'tin2': (1268, 368, 1668, 548), 'tin3': (1268, 552, 1668, 732), 'water': (1672, 0, 1972, 300), 'print': (1672, 304, 1792, 564), 'small': (1796, 304, 1876, 474), 'wet': (1268, 736, 1668, 1136),
       'seat0': (1880, 304, 1960, 384), 'seat1': (1964, 304, 2044, 384), 'seat2': (1880, 388, 1960, 468), 'seat3': (1964, 388, 2044, 468), 'box': (1672, 568, 2042, 768), 'cord': (1672, 772, 2042, 832), 'soot': (0, 904, 700, 1604), 'patch': (704, 1140, 1604, 2040)}
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}

def paint(folder):
    im = Image.new('RGBA', (S, S), (90, 92, 92, 0)); r = np.random.default_rng(23); INK, PEN, RED = (26, 26, 30), (30, 40, 96), (150, 30, 22)
    def field(w, h, cell): return np.asarray(Image.fromarray((r.random((max(3, h // cell), max(3, w // cell))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p), e - a, f - b
    def put(k, p, age=.2, blur=.5, alpha=None):
        w, h = p.size; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); q *= 1 - (age * field(w, h, 50))[..., None] * np.array([.8, 1.0, 1.25]); a = np.ones((h, w)) if alpha is None else alpha
        im.paste(Image.fromarray(np.dstack([np.clip(q, 0, 255), 255 * (a > .5)]).astype(np.uint8), 'RGBA'), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    # the free window: frost, and in it a train with smoke, a sun, three people of different size; two small hands
    w, h = 1000, 900; g = Image.new('L', (w, h), 255); d = ImageDraw.Draw(g); wob = lambda P, t=15: [d.line([(x + 3 * math.sin(i * 1.7 + x * .05), y + 3 * math.cos(i * 2.1 + y * .04)) for i, (x, y) in enumerate(P)], 0, t, 'curve'), [d.ellipse((x - t / 2, y - t / 2, x + t / 2, y + t / 2), 0) for x, y in (P[0], P[-1])]]
    ring = lambda x, y, a, b=None, n=26: [(x + a * math.cos(t), y + (b or a) * math.sin(t)) for t in np.linspace(0, 6.5, n)]
    wob([(150, 560), (150, 420), (250, 420), (250, 480), (380, 480), (386, 560), (150, 560)]); wob([(330, 480), (330, 430), (360, 430), (360, 478)]); wob([(176, 445), (224, 445), (224, 480), (176, 480), (176, 445)], 10)
    for x0 in (430, 620): wob([(x0, 560), (x0, 446), (x0 + 156, 446), (x0 + 156, 560), (x0, 560)]); [wob([(x0 + q, 470), (x0 + q + 34, 470), (x0 + q + 34, 506), (x0 + q, 506), (x0 + q, 470)], 10) for q in (18, 100)]; wob([(x0 - 40, 548), (x0, 548)], 10)
    for x in (190, 250, 344, 466, 550, 656, 740): wob(ring(x, 588, 22), 11)
    wob([(110, 622), (400, 616), (640, 624), (830, 618)], 12)
    for x, y, q in ((350, 384, 20), (384, 330, 28), (440, 280, 38)): wob(ring(x, y, q), 11)
    wob(ring(760, 210, 54), 14); [wob([(760 + 74 * math.cos(a), 210 + 74 * math.sin(a)), (760 + 112 * math.cos(a), 210 + 112 * math.sin(a))], 11) for a in np.linspace(.2, 6.0, 8)]
    for x, k in ((250, 1.0), (330, .84), (398, .56)): y = 830; hh = 160 * k; wob(ring(x, y - hh, 22 * k), 10); wob([(x, y - hh + 22 * k), (x, y - 50 * k)], 10); wob([(x - 30 * k, y - 84 * k), (x + 34 * k, y - 90 * k)], 10); wob([(x - 22 * k, y), (x, y - 50 * k), (x + 22 * k, y)], 10)
    for x, y, a in ((620, 760, -.2), (770, 744, .25)):       # a child's hands, held there until it melted
        d.ellipse((x - 36, y - 32, x + 36, y + 42), 0); [d.line([(x + 24 * math.sin(b), y - 24 * math.cos(b)), (x + l * math.sin(b), y - l * math.cos(b))], 0, 20) or d.ellipse((x + l * math.sin(b) - 10, y - l * math.cos(b) - 10, x + l * math.sin(b) + 10, y - l * math.cos(b) + 10), 0) for b, l in zip(np.array([-.55, -.2, .12, .45]) + a, (78, 90, 86, 72))]; b = (1.25 if a < 0 else -1.25) + a; d.line([(x, y), (x + 66 * math.sin(b), y - 66 * math.cos(b))], 0, 20)
    dr = Image.new('L', (w, h), 255); e = ImageDraw.Draw(dr); [e.line([(x, y), (x + r.uniform(-3, 3), y + l)], 0, 6) for x, y, l in ((330, 616, 120), (612, 624, 86), (760, 270, 90), (640, 800, 80), (444, 318, 60))]      # where drops ran
    a = np.minimum(np.asarray(g.filter(ImageFilter.GaussianBlur(3))), np.asarray(dr.filter(ImageFilter.GaussianBlur(2)))) / 255.; y, x = np.mgrid[0:h, 0:w]; edge = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 120.; n = field(w, h, 5) * .5 + field(w, h, 16) * .5
    fr = np.array([176, 192, 206]) * (.62 + .30 * field(w, h, 70) + .16 * n)[..., None]; put('finger', Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)), 0, .3, a)
    # how tall: pencil on cream paint. One name, a line for every day; the days are close, the lines are not
    w, h = 260, 860; g = Image.new('L', (w, h), 0); d = ImageDraw.Draw(g)
    for i, (t, y) in enumerate((('Dec 9', 800), ('Dec 10', 770), ('Dec 11', 722), ('Dec 12', 652), ('Dec 13', 560), ('Dec 14', 440), ('Dec 15', 280), ('Dec 16', 60))): d.line((14, y + 3 * (i % 2), 150, y), 255, 5); d.text((160, y - 18), t, 255, font('hand', 32)); i % 3 == 0 and d.text((22, y - 38), 'Josie', 255, font('hand', 36))
    put('marks', Image.new('RGB', (w, h), (44, 42, 60)), .2, .2, np.asarray(g) / 255.)
    for i, (n_, c, c2, s) in enumerate((('SPLIT PEA', (54, 92, 44), (226, 214, 160), 'SOUP'), ('TOMATO', (158, 34, 22), (236, 226, 196), 'SOUP'), ('BEANS', (34, 48, 92), (228, 196, 92), 'IN SAUCE'), ('PEACHES', (214, 150, 60), (60, 34, 22), 'IN SYRUP'))):
        p, d, w, h = page('tin%d' % i, c); d.rectangle((0, 116, w, h), c2); [(d.text((x0 + (200 - d.textlength(n_, font('sans', 28))) / 2, 40), n_, c2, font('sans', 28)), d.text((x0 + (200 - d.textlength(s, font('sans', 22))) / 2, 130), s, c, font('sans', 22))) for x0 in (0, 200)]; [d.rectangle((0, y, w, y + 5), c2) for y in (12, 22)]; put('tin%d' % i, p, .2)
    p, d, w, h = page('water', (196, 210, 214)); mid(d, w, 24, 'DRINKING', font('sans', 46), (24, 60, 110)); mid(d, w, 78, 'WATER', font('sans', 66), (24, 60, 110)); mid(d, w, 170, '7 GALLONS', font('sans', 36), INK); mid(d, w, 224, 'BOIL IT', font('hand', 56), RED); put('water', p, .15)
    p, d, w, h = page('box', (182, 134, 84)); d.text((16, 20), 'KITCHEN', INK, font('hand', 74)); d.text((16, 106), 'take first', INK, font('hand', 56)); put('box', p, .2, .4)
    p, d, w, h = page('cord', (30, 30, 32)); mid(d, w, 8, 'PULL IN EMERGENCY', font('sans', 34), (220, 212, 190)); put('cord', p, .2)
    for i in range(4): p, d, w, h = page('seat%d' % i, (212, 204, 176)); d.ellipse((3, 3, 77, 77), None, INK, 3); mid(d, 80, 18, str((21, 22, 23, 24)[i]), font('serif', 38), INK); y, x = np.mgrid[0:80, 0:80]; put('seat%d' % i, p, .3, .3, (np.hypot(x - 40, y - 40) < 38).astype(float))
    for k, w, h in (('print', 120, 260), ('small', 80, 170)): y, x = np.mgrid[0:h, 0:w]; u, v = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2); sole = (np.abs(u) < .74 - .22 * np.exp(-((v - .28) / .2) ** 2)) & (np.hypot(u * .8, np.maximum(0, np.abs(v) - .55) * 2.2) < .95) & ((y // 13) % 2 == 0); put(k, Image.new('RGB', (w, h), (14, 13, 13)), .3, .4, sole.astype(float))
    for k, n, c in (('wet', 400, (15, 14, 14)), ('soot', 700, (16, 14, 13))): y, x = np.mgrid[0:n, 0:n] / n - .5; put(k, Image.new('RGB', (n, n), c), .4, .5, 1.15 - 2.7 * np.hypot(x, y) + .7 * (field(n, n, n // 6) - .5))
    # a patchwork quilt: nine by nine, printed cottons, faded unevenly
    p, d, w, h = page('patch', (150, 130, 104)); C = ((168, 84, 66), (92, 112, 130), (196, 176, 134), (112, 122, 88), (150, 108, 124), (74, 84, 108), (188, 140, 78), (206, 196, 172)); q = np.random.default_rng(8)
    for i in range(9):
        for j in range(9):
            x0, y0 = 100 * i, 100 * j; c = C[int(q.integers(8))]; c2 = tuple(int(v * .72) for v in c); d.rectangle((x0 + 1, y0 + 1, x0 + 98, y0 + 98), c); k = int(q.integers(4))
            if k == 0: [d.ellipse((x0 + a - 4, y0 + b - 4, x0 + a + 4, y0 + b + 4), c2) for a in range(14, 98, 18) for b in range(14, 98, 18)]
            if k == 1: [d.line((x0 + a, y0 + 1, x0 + a, y0 + 98), c2, 4) for a in range(8, 98, 14)]
            if k == 2: [(d.line((x0 + a, y0 + 1, x0 + a, y0 + 98), c2, 5), d.line((x0 + 1, y0 + a, x0 + 98, y0 + a), c2, 5)) for a in range(16, 98, 27)]
    for i in range(1, 9): [d.line((a, 100 * i - 6, a + 7, 100 * i - 6), (222, 214, 196), 2) or d.line((100 * i - 6, a, 100 * i - 6, a + 7), (222, 214, 196), 2) for a in range(4, 900, 15)]
    put('patch', p, .3, .5)
    im.save(folder + '/T_Car_D.png')
if __name__ == '__main__': paint(sys.argv[1])
