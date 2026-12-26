"""Everything in the sawmill's office that is written or painted: the punch cards, the board with the days, the saw blade somebody painted.
SPOT as in signs.py. The game cuts these pictures out hard (no half-clear pixels), so dust is made of single grains.
python sawmill_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
S = 2048
NAMES = ['HARLAN D.', 'OKAFOR J.', 'REYES M.', 'TULLY P.', 'BRANDT K.', 'SOUCY R.', 'VANCE L.', 'DUPREE A.']
BOX = {'card%d' % i: (i * 150, 0, i * 150 + 146, 316) for i in range(8)}
BOX.update({'safety': (1204, 0, 2044, 560), 'dial': (0, 320, 340, 660), 'wear': (344, 320, 744, 600), 'racks': (748, 320, 1200, 380), 'danger': (748, 384, 1200, 700), 'book': (0, 704, 700, 1164), 'plan': (704, 704, 1404, 1204),
            'name': (1408, 564, 2044, 704), 'crew': (1408, 708, 1908, 1068), 'calendar': (1408, 1072, 1708, 1492), 'art': (0, 1168, 600, 1768), 'dust': (604, 1208, 1116, 1720), 'dust2': (1120, 1496, 1632, 2008), 'foot': (1716, 1072, 1836, 1332), 'print': (1840, 1072, 1960, 1332),
            'tag': (1120, 1208, 1260, 1488), 'slip': (1264, 1208, 1404, 1488), 'digits': (1716, 1340, 2044, 1490), 'grime': (1636, 1496, 2044, 1904)})
BOX['foot2'] = (604, 1724, 724, 1984)
BOX.update({'who%d' % i: (0 + (i % 4) * 150, 1772 + (i // 4) * 60, 146 + (i % 4) * 150, 1828 + (i // 4) * 60) for i in range(8)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}

def paint(folder):
    im = Image.new('RGBA', (S, S), (60, 58, 54, 0)); r = np.random.default_rng(31); INK, BLUE, RED = (28, 28, 32), (34, 44, 100), (150, 26, 20)
    def field(w, h, cell, k=0): return np.asarray(Image.fromarray((np.random.default_rng(k or int(r.integers(1, 9999))).random((max(3, h // cell), max(3, w // cell))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p), e - a, f - b
    def put(k, p, age=.2, blur=.5, alpha=None):
        w, h = p.size; n = field(w, h, 46); q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); y, x = np.mgrid[0:h, 0:w]; e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 10.0) if alpha is None else 0; q *= 1 - (age * n + .18 * e)[..., None] * np.array([.7, 1.0, 1.4])
        a = np.ones((h, w)) if alpha is None else alpha; im.paste(Image.fromarray(np.dstack([np.clip(q, 0, 255), 255 * (a > .5)]).astype(np.uint8), 'RGBA'), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    def hand(p, x, y, t, s, c):
        f = font('hand', s)
        for ch in t: g = Image.new('L', (int(s * 1.5), int(s * 1.6)), 0); ImageDraw.Draw(g).text((s * .3, s * .2), ch, 255, f); g = g.rotate(r.uniform(-6, 6), 3); p.paste(Image.new('RGB', g.size, c), (int(x - s * .3), int(y - s * .2 + r.uniform(-.05, .05) * s)), g); x += f.getlength(ch) * r.uniform(.96, 1.06)
    # cards: IN every morning, OUT every evening, until the last line
    for i, n in enumerate(NAMES):
        p, d, w, h = page('card%d' % i, (206, 190, 146)); d.rectangle((0, 0, w, 40), (178, 74, 44) if i % 3 else (64, 92, 84)); d.text((8, 10), n, (240, 230, 205), font('sans', 19)); d.text((8, 46), 'DEC', INK, font('sans', 14)); d.text((52, 46), 'IN', INK, font('sans', 14)); d.text((102, 46), 'OUT', INK, font('sans', 14))
        for j in range(10):
            y = 66 + 24 * j; d.line((4, y + 21, w - 4, y + 21), (150, 130, 96), 1); d.text((10, y + 3), str(10 + j), INK, font('mono', 15))
            if j < 7: jit = r.integers(-2, 3); d.text((44 + jit, y + 3 + jit * .5), '5:5%d' % r.integers(1, 10) if j < 6 else '6:02', BLUE if j < 6 else RED, font('mono', 16)); j < 6 and d.text((98 - jit, y + 3), '3:3%d' % r.integers(0, 6), BLUE, font('mono', 16))
        [d.line((x, 44, x, h - 8), (150, 130, 96), 1) for x in (40, 94)]; d.polygon([(w - 20, 0), (w, 0), (w, 20)], (120, 100, 70)); put('card%d' % i, p, .2, .3)
        p, d, w, h = page('who%d' % i, (208, 200, 176)); d.text((8, 14), n, INK, font('sans', 21)); put('who%d' % i, p, .3)
    p, d, w, h = page('safety', (22, 74, 52)); d.rectangle((10, 10, w - 10, h - 10), outline=(214, 210, 194), width=6); d.rectangle((24, 24, w - 24, 118), (214, 210, 194)); mid(d, w, 38, 'SAFETY IS NOBODY ELSE\'S JOB', font('sans', 46), (22, 74, 52)); W_ = (222, 218, 200)
    d.text((44, 160), 'DAYS SINCE THE LAST', W_, font('sans', 40)); d.text((44, 208), 'LOST-TIME ACCIDENT', W_, font('sans', 40)); d.text((44, 292), 'OUR BEST', W_, font('sans', 40)); d.rectangle((536, 148, 800, 262), (12, 14, 14)); d.rectangle((536, 280, 800, 356), (12, 14, 14)); mid(ImageDraw.Draw(p), 1336, 284, '211', font('sans', 62), (226, 200, 60))
    d.line((40, 384, w - 40, 384), W_, 3); mid(d, w, 412, 'REPORT EVERY NEAR MISS', font('sans', 40), W_); mid(d, w, 466, 'to the office, the same day', font('sans', 32), W_); put('safety', p, .25)
    p, d, w, h = page('digits', (14, 15, 15)); [d.text((14 + 108 * i, 4), c, (232, 206, 66), font('sans', 124)) for i, c in enumerate('000')]; [d.line((108 * i, 0, 108 * i, h), (60, 58, 50), 4) for i in (1, 2)]; put('digits', p, .1)
    p, d, w, h = page('dial', (212, 206, 186)); d.ellipse((6, 6, w - 6, h - 6), outline=INK, width=6)
    for i in range(60): t = math.radians(6 * i); q = (142, 156) if i % 5 else (132, 156); d.line([(170 + k * math.sin(t), 170 - k * math.cos(t)) for k in q], INK, 5 if i % 5 == 0 else 2)
    for i in range(12): t = math.radians(30 * i); f = font('serif', 36); s = str(i or 12); d.text((170 + 108 * math.sin(t) - d.textlength(s, f) / 2, 170 - 108 * math.cos(t) - 20), s, INK, f)
    mid(d, w, 92, 'WARDELL', font('serif', 20), INK); mid(d, w, 224, 'TIME CLOCK CO.', font('serif', 15), INK)
    for a, l, q in ((181, 76, 9), (12, 118, 6)): t = math.radians(a); d.line((170 - 18 * math.sin(t), 170 + 18 * math.cos(t), 170 + l * math.sin(t), 170 - l * math.cos(t)), INK, q)
    d.ellipse((160, 160, 180, 180), INK); put('dial', p, .2)
    p, d, w, h = page('wear', (214, 196, 92)); mid(d, w, 14, 'EARS ON', font('sans', 66), INK); mid(d, w, 92, 'past this door', font('sans', 32), INK); d.line((30, 140, w - 30, 140), INK, 3); hand(p, 28, 154, 'yes, you too,', 50, (120, 20, 16)); hand(p, 28, 208, 'Pete', 54, (120, 20, 16)); put('wear', p, .3)
    p, d, w, h = page('racks', (36, 40, 40)); d.text((40, 8), 'IN', (220, 214, 196), font('sans', 40)); d.text((300, 8), 'OUT', (220, 214, 196), font('sans', 40)); put('racks', p, .3)
    p, d, w, h = page('danger', (220, 214, 198)); d.rectangle((0, 0, w, 100), (160, 28, 20)); mid(d, w, 14, 'DANGER', font('sans', 68), (236, 230, 216)); [mid(d, w, y, t, font('sans', 40), INK) for y, t in ((122, 'SAW FLOOR'), (174, 'BLADE RUNS DOWN'), (226, 'FOR FOUR MINUTES'))]; put('danger', p, .3)
    # the log book
    p, d, w, h = page('book', (216, 208, 184)); [d.line((16, 60 + 26 * j, w - 16, 60 + 26 * j), (150, 160, 168), 1) for j in range(15)]; [d.line((x, 30, x, h - 12), (180, 110, 96), 1) for x in (110, 236, 460, 590)]; d.rectangle((345, 0, 355, h), (150, 138, 112))
    for j in range(12): hand(p, 20, 60 + 26 * j, 'Dec %d' % (5 + j), 24, BLUE); hand(p, 122, 60 + 26 * j, ('white pine', 'spruce', 'hemlock', 'red oak')[int(r.integers(0, 4))], 23, BLUE); hand(p, 256, 60 + 26 * j, str(int(r.integers(40, 180))), 23, BLUE)
    for j, t in enumerate(('one log, Dec 16', 'same log', 'same log', 'it is a long log', 'nobody is tired')): hand(p, 368, 60 + 52 * j, t, 34, BLUE)
    put('book', p, .15)
    p, d, w, h = page('plan', (170, 186, 192)); C = (40, 66, 110); d.rectangle((14, 14, w - 14, h - 14), outline=C, width=3); d.rectangle((240, 150, 480, 330), outline=C, width=5); d.rectangle((150, 200, 240, 290), outline=C, width=4); d.text((262, 160), 'SAW FLOOR', C, font('sans', 24)); d.text((162, 232), 'OFFICE', C, font('sans', 16))
    [d.rounded_rectangle((60 + 90 * i, 370, 136 + 90 * i, 450), 6, outline=C, width=2) or [d.line((64 + 90 * i, 380 + 10 * j, 132 + 90 * i, 380 + 10 * j), C, 1) for j in range(7)] for i in range(6)]; d.line([(20, 90), (180, 110), (400, 80), (680, 120)], C, 6); d.text((430, 48), 'county road', C, font('hand', 28)); d.line((500, 240, 660, 240), C, 3); d.text((520, 204), 'pond', C, font('hand', 28)); d.ellipse((560, 230, 672, 330), outline=C, width=3); d.text((420, 460), 'HOLLIN RIDGE  yard plan 3', C, font('sans', 17)); put('plan', p, .25)
    p, d, w, h = page('name', (196, 150, 34)); d.rectangle((8, 8, w - 8, h - 8), outline=INK, width=5); mid(d, w, 20, 'HOLLIN RIDGE', font('serif', 62), INK); mid(d, w, 92, 'LUMBER  &  TIES', font('sans', 30), INK); put('name', p, .4)
    # the crew before the biggest log, 8 of them and a dog
    p, d, w, h = page('crew', (150, 142, 122)); d.rectangle((0, 240, w, h), (112, 104, 86)); d.polygon([(0, 150), (120, 60), (300, 90), (500, 40), (500, 240), (0, 240)], (106, 100, 86)); d.ellipse((330, 60, 486, 240), (74, 60, 46)); d.ellipse((346, 78, 470, 226), (176, 150, 112)); [d.ellipse((408 - q, 152 - q, 408 + q, 152 + q), outline=(130, 104, 74), width=1) for q in range(8, 60, 9)]
    for i in range(8): x = 22 + i * 56; y = 170 + (i % 3) * 12; c = int(r.integers(30, 70)); d.rounded_rectangle((x, y + 24, x + 42, y + 150), 8, (c, c, c - 4)); d.ellipse((x + 9, y - 8, x + 33, y + 24), (186, 162, 134)); d.pieslice((x + 5, y - 18, x + 37, y + 14), 180, 360, (206, 190, 120))
    d.ellipse((440, 290, 490, 326), (50, 40, 32)); hand(p, 24, 320, 'the crew, last day before snow', 28, (230, 224, 206)); put('crew', p, .25, 1.0)
    p, d, w, h = page('calendar', (208, 202, 186)); d.rectangle((0, 0, w, 170), (72, 96, 100)); d.polygon([(0, 170), (90, 60), (150, 120), (220, 30), (300, 170)], (196, 204, 208)); mid(d, w, 176, 'DECEMBER', font('sans', 32), RED)
    for i in range(31): x, y = 16 + (i % 7) * 39, 220 + (i // 7) * 38; d.text((x, y), str(i + 1), INK, font('sans', 20)); i < 16 and d.line((x - 2, y + 20, x + 24, y + 2), RED, 3)
    put('calendar', p, .2)
    # a worn-out blade, painted by somebody at noon breaks
    p, d, w, h = page('art', (40, 60, 86))
    for y in range(h): d.line((0, y, w, y), tuple(int(a + (b - a) * min(1, y / 330)) for a, b in zip((26, 40, 74), (214, 150, 104))))
    d.polygon([(0, 300), (110, 170), (200, 250), (330, 130), (470, 260), (600, 190), (600, 600), (0, 600)], (70, 84, 110)); d.polygon([(0, 380), (200, 330), (420, 360), (600, 320), (600, 600), (0, 600)], (206, 214, 222)); d.polygon([(210, 400), (210, 330), (290, 280), (370, 330), (370, 400)], (110, 44, 30)); d.polygon([(200, 334), (290, 272), (380, 334), (370, 340), (290, 288), (210, 340)], (232, 236, 240)); d.rectangle((270, 350, 306, 400), (240, 196, 90)); d.rectangle((370, 356, 450, 400), (96, 40, 28))
    [d.polygon([(x - 22, y), (x, y - 90), (x + 22, y)], (24, 50, 42)) for x, y in ((60, 400), (120, 390), (480, 400), (540, 420), (500, 440), (90, 450))]; d.polygon([(290, 400), (330, 460), (240, 540), (300, 600), (380, 600), (320, 540), (380, 460), (308, 400)], (160, 176, 196)); put('art', p, .2, 1.4)
    # dust: grains, thick at the edges of a pane, thin where the heat of a face or a sleeve has been
    for k, wipe in (('dust', (300, 250, 105)), ('dust2', (120, 400, 60))):
        w = h = 512; y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)); low = 1 - np.clip((y - 300) / 212, 0, 1); den = .085 + .25 * np.exp(-e / 26) + .34 * (1 - low) ** 2 + .10 * field(w, h, 60); den *= .10 + .90 * np.clip((np.hypot((x - wipe[0]) * .8, y - wipe[1]) - wipe[2]) / 24, 0, 1); a = np.random.default_rng(len(k)).random((h, w)) < den; a |= np.roll(a, 1, 1) & (np.random.default_rng(5).random((h, w)) < .4)
        put(k, Image.new('RGB', (w, h), (176, 146, 100)), .3, 0, a.astype(float))
    w = h = 408; y, x = np.mgrid[0:h, 0:w]; d_ = np.hypot(x - 204, y - 204) / 204; put('grime', Image.new('RGB', (w, h), (150, 108, 62)), .4, 0, (np.random.default_rng(8).random((h, w)) < .62 * np.clip(1 - d_, 0, 1) ** 1.1 * (.35 + 1.0 * field(w, h, 40))).astype(float))
    def cut(k, draw, c): a_, b_, e_, f_ = BOX[k]; g = Image.new('L', (e_ - a_, f_ - b_)); draw(ImageDraw.Draw(g)); g = np.asarray(g.filter(ImageFilter.GaussianBlur(2))) / 255.0; put(k, Image.new('RGB', (e_ - a_, f_ - b_), c), .3, .3, g * (.62 + .6 * field(e_ - a_, f_ - b_, 9)))
    # a bare foot, big toe to the right: heel, ball and five toes clear, along the outer side only a trace, no arch. Its colour is the floor's own, a little lighter: pale dust from the soles, broken over a third of it
    def cut2(k, draw, c, keep=.60):
        a_, b_, e_, f_ = BOX[k]; w, h = e_ - a_, f_ - b_; g = Image.new('L', (w, h)); draw(ImageDraw.Draw(g)); g = np.asarray(g.filter(ImageFilter.GaussianBlur(2.6))) / 255.0; n = .16 * field(w, h, 18) + .20 * field(w, h, 5) + .64 * field(w, h, 1); n = np.argsort(np.argsort(n.ravel())).reshape(h, w) / n.size; put(k, Image.new('RGB', (w, h), c), .08, .3, ((g > .42) & (n < keep * (.55 + .55 * np.clip((g - .42) / .45, 0, 1)))).astype(float))
    def bare(d): d.ellipse((34, 184, 86, 252), 255); d.polygon([(20, 110), (46, 118), (58, 198), (36, 206)], 190); d.ellipse((18, 64, 66, 124), 255); d.ellipse((46, 54, 100, 118), 255); [d.ellipse(q, 235) for q in ((72, 10, 102, 50), (54, 20, 69, 46), (39, 28, 52, 51), (25, 39, 37, 60), (12, 53, 24, 72))]
    cut2('foot', bare, (156, 148, 126), .64); cut2('foot2', bare, (134, 112, 84), .66)
    def sole(d): d.ellipse((22, 12, 98, 150), 255); d.polygon([(30, 110), (90, 110), (84, 176), (38, 176)], 200); d.ellipse((32, 166, 90, 250), 255); [d.line([(14, y + 9), (60, y - 5), (106, y + 9)], 0, 6) for y in range(22, 252, 17) if not 128 < y < 176]
    cut2('print', sole, (84, 88, 84), .66)
    p, d, w, h = page('tag', (206, 60, 30)); d.ellipse((58, 10, 82, 34), (30, 26, 24)); mid(d, w, 46, 'LOCKED', font('sans', 27), (240, 232, 214)); mid(d, w, 76, 'OUT', font('sans', 40), (240, 232, 214)); d.rectangle((8, 130, w - 8, h - 10), (224, 216, 196)); hand(p, 16, 144, 'by', 26, INK); hand(p, 16, 176, 'Brandt', 28, INK); hand(p, 16, 210, 'Dec 16', 25, INK); put('tag', p, .2)
    p, d, w, h = page('slip', (222, 216, 200)); [d.line((10, 40 + 22 * j, w - 10, 40 + 22 * j), (150, 160, 168), 1) for j in range(10)]; hand(p, 14, 40, 'Lou --', 26, BLUE); hand(p, 14, 84, 'order', 28, BLUE); hand(p, 14, 128, '2 belts', 26, BLUE); hand(p, 14, 172, 'today', 28, BLUE); put('slip', p, .15)
    im.save(folder + '/T_Mill_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1])
