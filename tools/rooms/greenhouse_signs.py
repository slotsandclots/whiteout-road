"""Everything in the greenhouse that is drawn: tomato leaves cut out of nothing, labels, the grower's notes, dirt. SPOT as in signs.py.   python greenhouse_signs.py <folder>
Alpha is 0 or 255: the game cuts prints out, it does not blend them."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motel_signs import font
from textures import noise, srgb, flat
S = 2048
BOX = {'leaf%d' % i: ((i % 4) * 300, (i // 4) * 460, (i % 4) * 300 + 296, (i // 4) * 460 + 456) for i in range(8)}      # the stalk comes in at the bottom, the tip is at the top
BOX.update({'seed%d' % i: (1204 + (i % 4) * 200, (i // 4) * 200, 1204 + (i % 4) * 200 + 196, (i // 4) * 200 + 196) for i in range(4)})       # a seedling from above
BOX.update({'basil': (1204, 204, 1500, 500), 'lettuce': (1504, 204, 1800, 500), 'yellow': (1804, 204, 2044, 580), 'notes': (1204, 504, 1604, 920), 'soil': (1608, 584, 2044, 920), 'feed': (0, 924, 300, 1124), 'therm': (304, 924, 464, 1324), 'rule': (468, 924, 868, 1124), 'heater': (872, 924, 1172, 1044), 'crate': (872, 1048, 1272, 1148), 'days': (1176, 924, 1596, 1044), 'tagT': (468, 1128, 628, 1228), 'tagB': (632, 1128, 792, 1228), 'tagP': (796, 1152, 956, 1252), 'news': (1600, 924, 2044, 1324),
            'dirtA': (0, 1536, 512, 2048), 'dirtB': (516, 1536, 1028, 2048), 'step': (1032, 1536, 1112, 1716), 'drops': (1116, 1332, 1628, 1844), 'runs': (1632, 1332, 2044, 1844), 'litter': (0, 1332, 464, 1532), 'fallen': (468, 1332, 768, 1532)})
SPOT = {k: ((a + 1.5) / S, 1 - (d - 1.5) / S, (c - 1.5) / S, 1 - (b + 1.5) / S) for k, (a, b, c, d) in BOX.items()}

def paint(folder):
    Z = 2; im = Image.new('RGBA', (S, S), (20, 34, 16, 0)); r = np.random.default_rng(77); INK, RED, PAPER = (40, 40, 38), (160, 44, 34), (214, 206, 180)
    def cut(k, col, al):         # colours keep going under the cut, or a pale rim shows
        a, b, e, f = BOX[k]; w, h = e - a, f - b; al = np.asarray(al.resize((w, h), Image.LANCZOS)) > 110; c = np.asarray(col.resize((w, h), Image.LANCZOS)).astype(float); c += r.normal(0, 3, (h, w, 1)); im.paste(Image.fromarray(np.dstack([c.clip(0, 255), al * 255.]).astype(np.uint8), 'RGBA'), (a, b))
    def leaflet(dc, da, dv, x, y, ang, l, w, g, teeth=6):
        """One leaflet from (x, y): toothed, with veins; g its green."""
        n = 40; t = np.linspace(0, 1, n); half = w * np.sin(np.pi * t ** .72) ** .9 * (1 + .17 * np.abs(np.sin(np.pi * teeth * t ** .85)) - .12); bend = r.normal(0, .10); ca, sa = math.cos(ang), math.sin(ang); at = lambda u, v: (x + ca * u - sa * (v + bend * u * u / l), y + sa * u + ca * (v + bend * u * u / l))
        L_ = [at(l * q, h) for q, h in zip(t, half)]; R_ = [at(l * q, -h) for q, h in zip(t, half * r.uniform(.85, 1.1))]; da.polygon(L_ + R_[::-1], 255); M = [at(l * q, 0) for q in t]; hi, lo = tuple(int(c * 1.16) for c in g), tuple(int(c * .82) for c in g); dc.polygon(L_ + M[::-1], hi); dc.polygon(R_ + M[::-1], lo); vein = tuple(min(255, int(c * 1.55 + 10)) for c in g); dv.line(M, (*vein, 200), 4)
        for q in np.linspace(.14, .84, 7): [dv.line([at(l * q, 0), at(l * min(1, q + .13), s * .86 * float(np.interp(min(1, q + .10), t, half)))], (*vein, 120), 2) for s in (-1, 1)]; [dv.line([at(l * (q + .05), 0), at(l * min(1, q + .18), s * .8 * float(np.interp(min(1, q + .15), t, half)))], (12, 22, 10, 90), 3) for s in (-1, 1)]
    def sheet_(k): a, b, e, f = BOX[k]; w, h = (e - a) * Z, (f - b) * Z; c = Image.new('RGB', (w, h), (30, 50, 22)); al = Image.new('L', (w, h), 0); v = Image.new('RGBA', (w, h), (0, 0, 0, 0)); return c, al, v, ImageDraw.Draw(c), ImageDraw.Draw(al), ImageDraw.Draw(v), w, h
    for i in range(8):           # compound leaves: a stalk, three or four pairs of leaflets, small ones between, a big one at the end; the last two are going yellow
        c, al, v, dc, da, dv, w, h = sheet_('leaf%d' % i); sick = i >= 6; cx = w / 2; stem = [(cx + 22 * math.sin(q * 3 + i) * q, h - 4 - q * h * .66) for q in np.linspace(0, 1, 20)]; [(d.line(stem, f, 13)) for d, f in ((dc, (74, 96, 44)), (da, 255))]; n = 3 + i % 2
        for j in range(n):
            q = .20 + .72 * j / n; x, y = stem[int(q * 19)]
            for s in (-1, 1):
                l = h * (.27 + .06 * math.sin(j * 2.1 + i)) * r.uniform(.85, 1.1) * (1 - .10 * (j == 0)); l = min(l, w * .52); g = (44, 78, 30) if not sick else [(128, 120, 40), (92, 104, 36), (108, 74, 34)][int(r.integers(0, 3))]; g = tuple(int(p * r.uniform(.82, 1.22)) for p in g); a_ = -math.pi / 2 + s * r.uniform(.85, 1.15); x1, y1 = x + 26 * math.cos(a_), y + 26 * math.sin(a_); dc.line((x, y, x1, y1), (74, 96, 44), 7); da.line((x, y, x1, y1), 255, 7); leaflet(dc, da, dv, x1, y1, a_, l * .92, l * .25, g)
                if j < n - 1: x2, y2 = stem[int((q + .36 / n) * 19)]; leaflet(dc, da, dv, x2, y2, -math.pi / 2 + s * 1.2, l * .30, l * .10, g, 3)
        x, y = stem[-1]; leaflet(dc, da, dv, x, y, -math.pi / 2 + r.normal(0, .1), h * .335, h * .105, tuple(int(p * r.uniform(.9, 1.15)) for p in ((48, 84, 32) if not sick else (140, 128, 46))), 7); c.paste(v, (0, 0), v); cut('leaf%d' % i, c.filter(ImageFilter.GaussianBlur(1.0)), al)
    for i in range(4):
        c, al, v, dc, da, dv, w, h = sheet_('seed%d' % i); n = 6 + i
        for j in range(n): a_ = j * 6.283 / n * (1 if i % 2 else 2.4) + r.uniform(-.2, .2); l = w * r.uniform(.30, .47); leaflet(dc, da, dv, w / 2, h / 2, a_, l, l * .24, tuple(int(p * r.uniform(.8, 1.2)) for p in (52, 92, 36)), 3)
        c.paste(v, (0, 0), v); cut('seed%d' % i, c.filter(ImageFilter.GaussianBlur(1)), al)
    c, al, v, dc, da, dv, w, h = sheet_('basil')
    for j in range(30): a_ = j * 2.4; d = w * .30 * (1 - j / 29.5); l = w * .19 * (1 - .4 * j / 26); leaflet(dc, da, dv, w / 2 + d * .8 * math.cos(a_), h / 2 + d * .8 * math.sin(a_), a_, l, l * .36, tuple(int(p * (.7 + .5 * j / 26)) for p in (48, 96, 34)), 1)
    c.paste(v, (0, 0), v); cut('basil', c.filter(ImageFilter.GaussianBlur(1)), al)
    c, al, v, dc, da, dv, w, h = sheet_('lettuce')
    for j in range(22): a_ = j * 2.4; l = w * .47 * (1 - j / 28); leaflet(dc, da, dv, w / 2, h / 2, a_, l, l * .42, tuple(int(p * (.65 + .7 * j / 22)) for p in (70, 112, 44)), 9)
    c.paste(v, (0, 0), v); cut('lettuce', c.filter(ImageFilter.GaussianBlur(1)), al)
    def page(k, c=PAPER): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.16, blur=.4, edge=.2):
        w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 40), max(3, w // 40))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); y, x = np.mgrid[0:h, 0:w]; e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 9.); q *= 1 - (age * n + edge * e)[..., None] * np.array([1., 1.05, 1.25]); q += r.normal(0, 1, (h, w, 1)); a = np.full((h, w), 255.); im.paste(Image.fromarray(np.dstack([q.clip(0, 255), a]).astype(np.uint8), 'RGBA'), BOX[k][:2])
    def mid(d, w, y, t, f, c, x0=0): d.text((x0 + (w - d.textlength(t, f)) / 2, y), t, c, f)
    p, d = page('yellow', (206, 176, 40)); [d.ellipse((x, y, x + q, y + q), (40, 34, 20)) for x, y, q in [(r.uniform(4, 230), r.uniform(4, 366), r.uniform(1, 3.4)) for _ in range(210)]]; put('yellow', p)
    p, d = page('notes', (206, 200, 178)); G = font('pen', 27); d.text((20, 12), 'GLASS', INK, font('sans', 30))
    for i, t in enumerate(('Row 1  sealed, Sat.', 'Row 2  sealed, Sat.', 'Door side  sealed, Sun.', 'Pane 14  it found a gap.', '            cotton. fixed.', 'Sea side  twice over', 'Vents  screwed shut', 'Chimes  taken down', 'Check them all, every hour.')): d.text((20, 56 + 38 * i), t, (40, 60, 110) if i != 3 else RED, G); i < 8 and i != 3 and i != 4 and d.line([(330, 72 + 38 * i), (342, 84 + 38 * i), (366, 58 + 38 * i)], RED, 4)
    put('notes', p)
    p, d = page('soil', (54, 74, 44)); d.rectangle((20, 20, 416, 130), (214, 200, 150)); mid(d, 436, 34, 'POTTING SOIL', font('sans', 50), (54, 60, 36)); mid(d, 436, 92, 'for beds and tubs', font('pen', 27), (54, 60, 36)); d.ellipse((148, 160, 288, 300), (160, 52, 36)); [d.polygon([(218, 176), (218 + 46 * math.cos(a) - 8 * math.sin(a), 176 + 24 * math.sin(a)), (218 + 46 * math.cos(a) + 8, 170 + 24 * math.sin(a))], (86, 130, 56)) for a in np.linspace(.2, 6, 6)]; put('soil', p, .3)
    p, d = page('feed', (196, 190, 170)); d.rectangle((0, 0, 300, 60), (54, 96, 60)); mid(d, 300, 8, 'TOMATO FEED', font('sans', 37), (226, 222, 200)); mid(d, 300, 76, '1 cap to a can', font('sans', 26), INK); mid(d, 300, 116, 'every other day', font('sans', 26), INK); d.ellipse((130, 150, 176, 194), RED); put('feed', p)
    p, d = page('therm', (206, 202, 186)); d.rectangle((70, 40, 88, 320), (236, 234, 226), INK); d.rectangle((74, 90, 84, 330), RED); d.ellipse((60, 318, 98, 356), RED); [(d.line((92, 50 + 25 * i, 112 if i % 2 == 0 else 102, 50 + 25 * i), INK, 2), i % 2 == 0 and d.text((116, 40 + 25 * i), str(100 - 10 * i), INK, font('sans', 18))) for i in range(11)]; mid(d, 160, 366, '\u00b0F', font('sans', 24), INK); put('therm', p)
    p, d = page('rule', (190, 60, 44)); d.rectangle((8, 8, 391, 191), outline=(228, 220, 200), width=5); mid(d, 400, 22, 'SHUT THE DOOR', font('sans', 43), (232, 226, 206)); mid(d, 400, 88, 'You are letting', font('sans', 38), (232, 226, 206)); mid(d, 400, 134, 'it in.', font('sans', 38), (232, 226, 206)); put('rule', p, .3)
    p, d = page('heater', (190, 84, 40)); mid(d, 300, 16, 'WARM AIR', font('sans', 50), (232, 222, 200)); mid(d, 300, 76, 'keep clear   110 V', font('sans', 25), (232, 222, 200)); put('heater', p)
    p, d = page('crate', (158, 118, 74)); mid(d, 400, 12, "HALE'S TOMATOES", font('sans', 40), (110, 34, 26)); mid(d, 400, 60, 'grown in the snow', font('pen', 28), (60, 60, 40)); put('crate', p)
    p, d = page('days', (206, 200, 178)); [d.line((16 + 14 * i + (i // 5) * 12 - (62 if i % 5 == 4 else 0), 100 if i % 5 < 4 else 84, 18 + 14 * i + (i // 5) * 12 - (0 if i % 5 < 4 else -2), 22), (40, 60, 110), 4) for i in range(23)]; put('days', p)
    for k, t, u in (('tagT', 'BEEFSTEAK', 'row 2'), ('tagB', 'CHERRY', 'row 3'), ('tagP', 'BASIL', 'table')): p, d = page(k, (224, 220, 200)); mid(d, 160, 16, t, font('sans', 25), INK); mid(d, 160, 52, u, font('pen', 28), (40, 60, 110)); put(k, p)
    p, d = page('news', (190, 184, 166)); mid(d, 444, 8, 'THE COUNTY LEDGER', font('serif', 35), INK); d.line((10, 60, 434, 60), INK, 3); mid(d, 444, 70, 'Shore road to stay shut', font('serif', 32), INK); [d.line((14 + 144 * c, 120 + 9 * i, 14 + 144 * c + (128 if i % 6 else 80), 120 + 9 * i), (96, 92, 84), 3) for c in range(3) for i in range(30)]; d.rectangle((158, 118, 430, 250), (120, 118, 110)); d.polygon([(158, 250), (158, 200), (240, 180), (330, 206), (430, 190), (430, 250)], (70, 70, 68)); put('news', p)
    def scatter(k, col, a): b = BOX[k]; h, w = a.shape; c = srgb(flat(col, max(h, w))[:h, :w] * (1 + .3 * noise(5, .05, 512)[:h, :w])[..., None]) * 255; im.paste(Image.fromarray(np.dstack([c, a * 255.]).clip(0, 255).astype(np.uint8), 'RGBA'), b[:2])
    for k, sd, col in (('dirtA', 61, (.050, .036, .022)), ('dirtB', 62, (.030, .024, .017))): n = 512; y, x = np.mgrid[0:n, 0:n] / (n / 2) - 1; g = np.exp(-(x / .52) ** 2 - (y / .52) ** 2) + .32 * noise(sd, .25, n); a = (np.random.default_rng(sd).random((n, n)) < np.clip(g - .3, 0, 1) * .4) | (noise(sd + 5, .018, n) > 1.3 - .7 * np.clip(g, 0, 1)); scatter(k, col, a & (np.hypot(x, y) < .97))
    e = Image.new('L', (80, 180), 0); d = ImageDraw.Draw(e); d.ellipse((12, 4, 68, 94), 255); d.rectangle((20, 50, 60, 116), 255); d.rounded_rectangle((18, 118, 62, 174), 16, 255); [d.line((8, y, 72, y + 5), 0, 4) for y in range(14, 176, 13)]; a = (np.asarray(e) > 127) & (np.random.default_rng(4).random((180, 80)) < .82); scatter('step', (.035, .026, .017), a)
    # drops on the inside of the glass: each with a lit lower rim; and the runs of those that let go
    def wet(k, w, h, n, long): c = Image.new('RGB', (w * Z, h * Z), (120, 130, 128)); al = Image.new('L', c.size, 0); dc, da = ImageDraw.Draw(c), ImageDraw.Draw(al); return c, al, dc, da
    c, al, dc, da = wet('drops', 512, 512, 0, 0)
    for _ in range(1500): x, y, q = r.uniform(0, 1024), r.uniform(0, 1024), 2.2 + 9 * r.random() ** 6; da.ellipse((x - q, y - q, x + q, y + q * 1.15), 255); dc.ellipse((x - q, y - q, x + q, y + q * 1.15), (58, 70, 70)); dc.ellipse((x - q * .7, y, x + q * .7, y + q), (170, 180, 178))
    cut('drops', c, al); c, al, dc, da = wet('runs', 412, 512, 0, 0)
    for _ in range(34):
        x, y, l = r.uniform(10, 814), r.uniform(-100, 700), r.uniform(150, 800); P_ = [(x + 6 * math.sin(q * 5 + x) * q, y + l * q) for q in np.linspace(0, 1, 14)]; da.line(P_, 255, 3); dc.line(P_, (84, 96, 96), 3); X, Y = P_[-1]; da.ellipse((X - 7, Y - 9, X + 7, Y + 8), 255); dc.ellipse((X - 7, Y - 9, X + 7, Y + 8), (60, 72, 72)); dc.ellipse((X - 4, Y, X + 4, Y + 7), (180, 190, 186))
    cut('runs', c, al)
    c = Image.new('RGB', (928, 400), (60, 60, 26)); al = Image.new('L', c.size, 0); v = Image.new('RGBA', c.size, (0, 0, 0, 0)); dc, da, dv = (ImageDraw.Draw(q) for q in (c, al, v)); [leaflet(dc, da, dv, r.uniform(80, 850), r.uniform(60, 340), r.uniform(0, 6.3), r.uniform(40, 80), r.uniform(9, 17), [(120, 110, 40), (90, 62, 30), (62, 82, 32)][j % 3], 4) for j in range(44)]; c.paste(v, (0, 0), v); cut('litter', c, al)
    c = Image.new('RGB', (600, 400), (60, 60, 26)); al = Image.new('L', c.size, 0); v = Image.new('RGBA', c.size, (0, 0, 0, 0)); dc, da, dv = (ImageDraw.Draw(q) for q in (c, al, v)); [leaflet(dc, da, dv, r.uniform(90, 500), r.uniform(80, 320), r.uniform(0, 6.3), r.uniform(60, 110), r.uniform(14, 24), [(70, 86, 34), (110, 100, 40)][j % 2], 5) for j in range(11)]; c.paste(v, (0, 0), v); cut('fallen', c, al)
    a = np.asarray(im).copy(); a[..., :3] &= 252; im = Image.fromarray(a, 'RGBA'); im.save(folder + '/T_Grow_D.png', optimize=True); return im
if __name__ == '__main__': paint(sys.argv[1])
