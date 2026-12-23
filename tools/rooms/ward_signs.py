"""Everything in the hospital corridor that is written: signs, notices, charts, Agnes's ledger, the panel of the machine. SPOT as in signs.py.
python ward_signs.py <folder>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
S = 2048
BOX = {'way': (0, 0, 1200, 300), 'evac': (1204, 0, 1764, 760), 'quiet': (0, 304, 560, 604), 'fire': (564, 304, 864, 604), 'staff': (868, 304, 1198, 604), 'vend': (0, 608, 700, 908), 'panel': (704, 608, 1200, 1108),
       'left': (0, 912, 340, 1412), 'right': (344, 912, 684, 1412), 'cover': (1768, 0, 2048, 400), 'screen': (1204, 764, 1624, 1072), 'sheet1': (0, 1416, 420, 2016), 'sheet2': (424, 1416, 844, 2016), 'chart': (848, 1416, 1268, 2016), 'crisps': (1272, 1416, 1692, 1716), 'crisps2': (1272, 1720, 1692, 2020), 'nuts': (1696, 1416, 2046, 1716), 'choc': (1696, 1720, 2046, 2020), 'label': (704, 1112, 1100, 1412)}
BOX.update({'room%d' % (i + 1): (1628 + (i % 2) * 206, 764 + (i // 2) * 206, 1628 + (i % 2) * 206 + 202, 764 + (i // 2) * 206 + 202) for i in range(6)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}

def paint(folder):
    im = Image.new('RGBA', (S, S), (90, 88, 80, 255)); r = np.random.default_rng(3); INK, BLUE, RED = (26, 28, 34), (30, 40, 92), (150, 26, 20)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p), e - a, f - b
    def put(k, p, age=0.14, blur=0.6):
        w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float)
        q *= 1 - (age * n)[..., None] * np.array([0.7, 1.0, 1.5]); q += r.normal(0, 2.5, (h, w, 1)); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    p, d, w, h = page('way', (24, 62, 78)); f = font('sans', 74)
    for i, (a, t) in enumerate((('<', 'WARD 4   DIALYSIS'), ('<', 'X-RAY   ELEVATORS'), ('>', 'EXIT'))): y = 14 + i * 94; x = 40 if a == '<' else w - 110; d.polygon([(x + 60, y + 10), (x, y + 40), (x + 60, y + 70)] if a == '<' else [(x, y + 10), (x + 60, y + 40), (x, y + 70)], (232, 232, 222)); (d.text((140, y), t, (232, 232, 222), f) if a == '<' else d.text((w - 150 - d.textlength(t, f), y), t, (232, 232, 222), f))
    put('way', p)
    p, d, w, h = page('evac', (226, 222, 204)); d.rectangle((0, 0, w, 110), RED); mid(d, w, 22, "ST. BRENNOCK'S", font('sans', 56), (236, 232, 220)); mid(d, w, 140, 'EVACUATION', font('sans', 76), INK); mid(d, w, 226, 'TODAY', font('sans', 76), INK)
    for i, t in enumerate(('All patients out by SIX.', 'Those on wheels first.', 'Have your shoes on.', 'One bag. Your own name', 'on your own wrist.')): d.text((44, 340 + i * 62), t, INK, font('serif', 44))
    d.text((60, 672), 'Nobody gets left behind.', BLUE, font('hand', 46)); put('evac', p)
    p, d, w, h = page('quiet', (222, 220, 206)); d.rectangle((10, 10, w - 10, h - 10), outline=(24, 62, 78), width=10); mid(d, w, 60, 'QUIET', font('sans', 110), (24, 62, 78)); mid(d, w, 200, 'patients are asleep', font('sans', 42), (24, 62, 78)); put('quiet', p)
    p, d, w, h = page('fire', (156, 24, 18)); mid(d, w, 40, 'FIRE', font('sans', 92), (236, 230, 220)); mid(d, w, 160, 'pull pin', font('sans', 48), (236, 230, 220)); mid(d, w, 216, 'aim low', font('sans', 48), (236, 230, 220)); put('fire', p)
    p, d, w, h = page('staff', (222, 220, 206)); mid(d, w, 70, 'STAFF', font('sans', 84), INK); mid(d, w, 170, 'ONLY', font('sans', 84), INK); put('staff', p)
    for i, t in enumerate(('408', '410', '412', '409', '411', '413')): k = 'room%d' % (i + 1); p, d, w, h = page(k, (214, 214, 202)); mid(d, w, 52, t, font('sans', 90), (24, 62, 78)); put(k, p)
    p, d, w, h = page('vend', (150, 30, 24)); mid(d, w, 60, 'SNACK', font('serif', 130), (240, 214, 120)); mid(d, w, 196, 'exact change only', font('sans', 46), (240, 230, 210)); put('vend', p, .3)
    for k, c, t in (('crisps', (196, 150, 30), 'SALTED'), ('crisps2', (40, 92, 60), 'ONION'), ('nuts', (150, 82, 34), 'NUTS'), ('choc', (92, 26, 50), 'NOUGAT')): p, d, w, h = page(k, c); d.ellipse((w * .12, h * .2, w * .88, h * .8), tuple(min(255, int(q * 1.5)) for q in c)); mid(d, w, h * .36, t, font('serif', 76), (246, 240, 224)); put(k, p, .25)
    p, d, w, h = page('panel', (176, 178, 170)); d.rectangle((24, 24, w - 24, 90), (40, 70, 90)); d.text((40, 34), 'NEPHRON 200', (226, 230, 226), font('sans', 44))
    for i in range(3): x = 90 + i * 158; d.ellipse((x - 62, 130, x + 62, 254), (232, 230, 216), (50, 50, 50), 5); [d.line((x + 44 * np.cos(a), 192 + 44 * np.sin(a), x + 56 * np.cos(a), 192 + 56 * np.sin(a)), INK, 3) for a in np.linspace(2.4, 7.0, 11)]; a = (2.6, 2.5, 3.1)[i]; d.line((x, 192, x + 48 * np.cos(a), 192 + 48 * np.sin(a)), RED, 5); mid(d, 2 * x, 262, ('ARTERIAL', 'VENOUS', 'TEMP')[i], font('sans', 24), INK)
    for i in range(10): x = 40 + (i % 5) * 88; y = 320 + (i // 5) * 80; d.rounded_rectangle((x, y, x + 66, y + 46), 8, [(120, 124, 120), (150, 40, 30), (190, 160, 60)][(i == 4) + 2 * (i == 7)], (60, 60, 60), 3)
    d.text((40, 474 - 4), 'connect to supply only', INK, font('sans', 24)); put('panel', p, .2)
    p, d, w, h = page('screen', (10, 18, 18)); d.line([(x, 150) for x in range(20, w - 20, 10)], (40, 90, 70), 4); [d.line((20, y, w - 20, y), (14, 30, 28), 2) for y in range(30, h, 40)]; put('screen', p, 0, .8)
    p, d, w, h = page('label', (226, 224, 212)); d.text((16, 16), 'SODIUM CHLORIDE', INK, font('sans', 34)); [d.line((16, 80 + 26 * i, 16 + int(r.integers(160, 350)), 80 + 26 * i), (90, 90, 92), 5) for i in range(7)]; put('label', p)
    names = ['E. Marsh', 'T. Okell', 'P. Lunn', 'R. Askey', 'J. Pruitt', 'M. Dunne', 'S. Whitlock', 'I. Kovac', 'A. Bell', 'C. Voss', 'W. Tarrant', 'H. Boyle']
    for k, o in (('left', 0), ('right', 6)):       # two columns: who, and what was given; most lines are struck out
        p, d, w, h = page(k, (216, 206, 178)); [d.line((0, 62 + 36 * i, w, 62 + 36 * i), (150, 170, 176), 2) for i in range(12)]; d.line((214, 0, 214, h), (170, 80, 70), 2)
        for i in range(11 if o == 0 else 7):
            t = names[(i + o) % 12]; y = 32 + 36 * i; d.text((16, y), t, BLUE, font('hand', 30)); d.text((226, y), ('10 mg', '15 mg', '30 mg', '2 x 10')[(i * 7 + o) % 4], BLUE, font('hand', 28))
            if (i * 5 + o) % 7: d.line((10, y + 20 + r.uniform(-3, 3), 206, y + 17 + r.uniform(-3, 3)), INK, 4)
        put(k, p, .3)
    p, d, w, h = page('cover', (52, 20, 18)); d.rectangle((40, 60, w - 40, 170), (210, 200, 172)); mid(d, w, 84, 'LEDGER', font('serif', 44), INK); put('cover', p, .3)
    for k, t in (('sheet1', 'TRANSFER LIST'), ('sheet2', 'DISCHARGE'), ('chart', 'OBSERVATIONS')):
        p, d, w, h = page(k, (222, 220, 208)); d.text((24, 20), t, INK, font('sans', 40)); d.line((24, 72, w - 24, 72), INK, 3)
        if k == 'chart':
            [d.line((24, 100 + 30 * i, w - 24, 100 + 30 * i), (170, 190, 200), 2) for i in range(16)]; [d.line((24 + 31 * i, 100, 24 + 31 * i, 550), (170, 190, 200), 2) for i in range(13)]; d.line([(24 + 31 * i, 330 + int(60 * np.sin(i * 1.3)) - 12 * i) for i in range(9)], RED, 4, 'curve')
        else:
            for i in range(17): y = 96 + 28 * i; d.rectangle((26, y, 42, y + 16), outline=INK, width=2); (d.line((28, y + 8, 34, y + 15, 44, y - 4), BLUE, 4) if i % 5 else None); d.line((58, y + 9, 58 + int(r.integers(120, 210)), y + 9), (80, 80, 86), 5); d.line((300, y + 9, 300 + int(r.integers(40, 90)), y + 9), (80, 80, 86), 5)
        put(k, p, .2)
    im.save(folder + '/T_Ward_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1])
