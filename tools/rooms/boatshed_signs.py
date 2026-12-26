"""Everything in the boat shed that is written or painted: the name of the boat, the board with the ice, the black ice itself. SPOT as in
signs.py. The game cuts these pictures out hard (no half-clear pixels). python boatshed_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
S = 2048
BOX = {'bow': (0, 0, 900, 160), 'port': (0, 164, 700, 284), 'board': (904, 0, 1504, 860), 'ice': (0, 288, 800, 1088), 'chart': (1508, 0, 2044, 760), 'rules': (904, 864, 1304, 1164), 'motor': (704, 164, 900, 224), 'salt': (0, 1092, 760, 1852), 'foot': (764, 1168, 884, 1428), 'print': (888, 1168, 1008, 1428),
       'sail': (1012, 1168, 1312, 1428), 'shave': (1308, 864, 1708, 1264), 'photo': (1712, 764, 2044, 1014), 'label0': (704, 228, 800, 284), 'label1': (804, 228, 900, 284), 'wet': (764, 1432, 1264, 1932), 'list': (1712, 1018, 2012, 1438), 'plate': (1316, 1268, 1696, 1428), 'tag': (1268, 1432, 1408, 1652)}
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}

def paint(folder):
    im = Image.new('RGBA', (S, S), (60, 62, 62, 0)); r = np.random.default_rng(41); INK, BLUE, RED, CH = (28, 28, 32), (34, 44, 100), (150, 26, 20), (206, 212, 208)
    def field(w, h, cell, k=0): return np.asarray(Image.fromarray((np.random.default_rng(k or int(r.integers(1, 9999))).random((max(3, h // cell), max(3, w // cell))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p), e - a, f - b
    def put(k, p, age=.2, blur=.5, alpha=None):
        w, h = p.size; n = field(w, h, 46); q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); q *= 1 - (age * n)[..., None] * np.array([.8, 1.0, 1.2]); a = np.ones((h, w)) if alpha is None else alpha; im.paste(Image.fromarray(np.dstack([np.clip(q, 0, 255), 255 * (a > .5)]).astype(np.uint8), 'RGBA'), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    def hand(p, x, y, t, s, c):
        f = font('hand', s)
        for ch in t: g = Image.new('L', (int(s * 1.5), int(s * 1.6)), 0); ImageDraw.Draw(g).text((s * .3, s * .2), ch, 255, f); g = g.rotate(r.uniform(-6, 6), 3); p.paste(Image.new('RGB', g.size, c), (int(x - s * .3), int(y - s * .2 + r.uniform(-.05, .05) * s)), g); x += f.getlength(ch) * r.uniform(.96, 1.06)
    def letters(k, t, f, c):        # only the letters, worn
        a_, b_, e_, f_ = BOX[k]; w, h = e_ - a_, f_ - b_; g = Image.new('L', (w, h)); mid(ImageDraw.Draw(g), w, (h - f.size * 1.15) / 2, t, f, 255); put(k, Image.new('RGB', (w, h), c), .3, .3, np.asarray(g) / 255.0 * (.55 + .75 * field(w, h, 8)))
    letters('bow', 'MARTHA ANN', font('serif', 124), (24, 30, 38)); letters('port', 'PORT ANSEL', font('serif', 92), (214, 210, 196)); letters('motor', 'NORTHWAY 15', font('sans', 26), (214, 210, 196)); letters('sail', '417', font('sans', 150), (30, 52, 92))
    # the ice, measured every morning, and what it holds
    p, d, w, h = page('board', (24, 32, 30)); [d.ellipse((x - 130, y - 40, x + 130, y + 40), (34, 42, 40)) for x, y in ((150, 420), (420, 280), (380, 640), (180, 700))]; p = p.filter(ImageFilter.GaussianBlur(24)); d = ImageDraw.Draw(p); d.text((28, 16), 'ICE', CH, font('sans', 72)); d.text((330, 34), 'at the hole', CH, font('hand', 46)); d.line((24, 108, w - 24, 108), CH, 4)
    for i, (a, b, c) in enumerate((('Dec 10', '4 in', 'one man'), ('Dec 12', '6 in', 'the sled'), ('Dec 14', '9 in', 'a truck'), ('Dec 15', '14 in', 'a house'), ('Dec 16', '31 in', ''), ('Dec 17', 'no end', ''), ('Dec 18', 'no end', ''))): y = 124 + 76 * i; hand(p, 30, y, a, 50, CH); hand(p, 216, y, b, 50, CH); c and hand(p, 390, y, c, 48, CH)
    d = ImageDraw.Draw(p); d.line((24, 668, w - 24, 668), CH, 3); hand(p, 30, 686, 'let out more rope', 62, (226, 208, 150)); hand(p, 30, 766, '900 ft   1400 ft', 56, (226, 208, 150)); put('board', p, .15)
    # black ice: clear in places, else full of cracks, bubbles that stand in columns, snow dust
    w = h = 800; y, x = np.mgrid[0:h, 0:w]; base = np.zeros((h, w, 3)); n1, n2 = field(w, h, 130, 3), field(w, h, 40, 4); base[:] = (7, 15, 19); base += (n1 * n2)[..., None] * np.array([10, 24, 28]); q = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(q)
    for i in range(15):
        px, py = r.uniform(0, w), r.uniform(0, h); a = r.uniform(0, 6.3); c = int(r.uniform(60, 130)); pts = [(px, py)]
        for _ in range(int(r.integers(6, 18))): a += r.normal(0, .35); px += 34 * math.cos(a); py += 34 * math.sin(a); pts.append((px, py))
        d.line(pts, (int(c * .75), c, c), int(r.integers(1, 4))); off = [(u + 5, v + 9) for u, v in pts]; d.line(off, (int(c * .25), int(c * .4), int(c * .42)), 7)
    for i in range(90): px, py, s = r.uniform(0, w), r.uniform(0, h), r.uniform(3, 17); c = int(r.uniform(70, 150)); d.ellipse((px - s, py - s * .8, px + s, py + s * .8), (int(c * .7), c, c)); d.ellipse((px - s * .7, py - s * .7, px + s * .8, py + s * .55), (int(c * .25), int(c * .42), int(c * .45)))
    clear = field(w, h, 160, 9) * .7 + field(w, h, 50, 10) * .3; put('ice', q, 0, .8, (clear + .10 * np.random.default_rng(3).random((h, w)) < .74).astype(float))
    p, d, w, h = page('chart', (196, 206, 204)); C = (44, 70, 100); d.rectangle((12, 12, w - 12, h - 12), outline=C, width=3); mid(d, w, 24, 'LAKE ANSEL', font('serif', 46), C); mid(d, w, 80, 'soundings in feet', font('hand', 26), C)
    for k in range(7): s = 1 - k / 7.6; pts = [(268 + 210 * s * math.cos(t) * (1 + .13 * math.sin(3 * t + 1) + .08 * math.sin(5 * t)), 430 + 270 * s * math.sin(t) * (1 + .1 * math.sin(2 * t))) for t in np.linspace(0, 6.2832, 60)]; d.line(pts, C, 2 if k else 4)
    for i, t in enumerate(('12', '30', '55', '90', '140', '210')): d.text((268 + 14 * i - 60, 668 - 40 * i), t, C, font('sans', 20))
    d.ellipse((250, 412, 286, 448), outline=RED, width=5); hand(p, 296, 396, '500 +', 40, RED); put('chart', p, .3)
    p, d, w, h = page('rules', (214, 208, 190)); d.rectangle((0, 0, w, 70), (36, 78, 104)); mid(d, w, 10, 'BEFORE YOU ROW', font('sans', 40), (230, 228, 214)); [d.text((22, 88 + 48 * i), t, INK, font('sans', 27)) for i, t in enumerate(('1  Jacket on. All of you.', '2  Oars in. Count them.', '3  Plug in.'))]; hand(p, 22, 238, '4  Home by dark.', 38, RED); put('rules', p, .3)
    w = h = 760; y, x = np.mgrid[0:h, 0:w]; e = np.maximum(np.abs(x - 380), np.abs(y - 380)) + 40 * field(w, h, 70, 12) + 18 * field(w, h, 20, 13); den = .95 * np.exp(-((e - 318) / 9.0) ** 2) + .55 * np.exp(-((e - 290) / 34) ** 2); put('salt', Image.new('RGB', (w, h), (196, 204, 200)), .2, 0, (np.random.default_rng(14).random((h, w)) < den * (.4 + .8 * field(w, h, 26, 15))).astype(float))
    w = h = 400; y, x = np.mgrid[0:h, 0:w]; q = Image.new('L', (w, h)); d = ImageDraw.Draw(q)
    for i in range(150): px, py = 200 + r.normal(0, 72), 200 + r.normal(0, 72); a = r.uniform(0, 360); s = r.uniform(4, 13); d.arc((px - s, py - s, px + s, py + s), a, a + r.uniform(120, 320), 255, int(r.integers(2, 5)))
    put('shave', Image.new('RGB', (w, h), (206, 164, 110)), .4, .3, np.asarray(q) / 255.0)
    p, d, w, h = page('photo', (150, 150, 140)); d.rectangle((0, 120, w, h), (96, 104, 104)); d.polygon([(0, 120), (80, 70), (190, 104), (332, 50), (332, 120)], (112, 116, 110)); d.polygon([(50, 170), (290, 160), (268, 206), (80, 210)], (60, 62, 62)); [(d.ellipse((88 + 34 * i, 112 + 5 * (i % 2), 106 + 34 * i, 134), (190, 176, 158)), d.rounded_rectangle((84 + 34 * i, 134, 110 + 34 * i, 172), 6, (52 + 9 * i, 56, 60))) for i in range(5)]; put('photo', p, .3, 1.1)
    for i, t in enumerate(('VARNISH', 'TURPS')): p, d, w, h = page('label%d' % i, (210, 200, 170) if i else (150, 60, 34)); mid(d, w, 18, t, font('sans', 17), INK if i else (232, 224, 200)); put('label%d' % i, p, .2)
    p, d, w, h = page('list', (216, 210, 190)); hand(p, 20, 14, 'Seats', 56, BLUE); [hand(p, 20, 84 + 52 * i, t, 44, BLUE) for i, t in enumerate(('Mother, bow', 'Ansel  Jo', 'Pete  Ida', 'me, oars', 'one spare'))]; d.line((16, 384, 240, 372), BLUE, 3); put('list', p, .2)
    p, d, w, h = page('plate', (40, 70, 92)); d.rectangle((8, 8, w - 8, h - 8), outline=(210, 206, 190), width=4); mid(d, w, 22, 'ANSEL BOATS', font('serif', 48), (214, 210, 194)); mid(d, w, 92, 'built  mended  stored', font('hand', 34), (214, 210, 194)); put('plate', p, .3)
    p, d, w, h = page('tag', (196, 180, 140)); d.ellipse((60, 10, 80, 30), (40, 34, 28)); hand(p, 14, 50, 'line 3', 36, BLUE); hand(p, 14, 98, '1400', 40, BLUE); hand(p, 14, 148, 'feet', 36, BLUE); put('tag', p, .2)
    def cut(k, draw, c): a_, b_, e_, f_ = BOX[k]; g = Image.new('L', (e_ - a_, f_ - b_)); draw(ImageDraw.Draw(g)); g = np.asarray(g.filter(ImageFilter.GaussianBlur(2))) / 255.0; put(k, Image.new('RGB', (e_ - a_, f_ - b_), c), .3, .3, g * (.62 + .6 * field(e_ - a_, f_ - b_, 9)))
    cut('foot', lambda d: (d.ellipse((34, 178, 84, 250), 255), d.polygon([(38, 210), (30, 120), (22, 84), (92, 70), (84, 140), (80, 210)], 255), d.ellipse((16, 50, 94, 130), 255), [d.ellipse(q, 255) for q in ((66, 10, 96, 50), (48, 14, 66, 44), (33, 22, 49, 48), (20, 34, 34, 56), (10, 50, 22, 68))]), (30, 36, 36))
    # snow off a boot: the whole sole, its ribs only just seen, most of it gone
    a_, b_, e_, f_ = BOX['print']; w, h = e_ - a_, f_ - b_; q = Image.new('L', (w, h)); d = ImageDraw.Draw(q); d.polygon([(60 + 38 * math.cos(t) * (1.0 if math.sin(t) < 0 else .82) + 4 * math.sin(t), 92 + 80 * math.sin(t)) for t in np.linspace(0, 6.2832, 40)], 255); d.ellipse((33, 172, 87, 252), 255); d.polygon([(34, 120), (90, 120), (82, 200), (38, 200)], 200); [d.line((14, 24 + 22 * j, 106, 30 + 22 * j), 110, 5) for j in range(11)]
    q = np.asarray(q.filter(ImageFilter.GaussianBlur(2.5))) / 255.0; put('print', Image.new('RGB', (w, h), (150, 158, 162)), .3, .3, (q * (.18 + .62 * field(w, h, 26, 31) + .42 * np.random.default_rng(8).random((h, w))) > .60).astype(float))
    w = h = 500; y, x = np.mgrid[0:h, 0:w]; e = np.hypot(x - 250, y - 250) / 250 + .5 * (field(w, h, 60, 21) - .5) + .2 * (field(w, h, 18, 22) - .5); put('wet', Image.new('RGB', (w, h), (34, 36, 34)), .3, .5, (e < .72).astype(float))
    im.save(folder + '/T_Boat_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1])
