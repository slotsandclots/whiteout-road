"""The little that is printed in the ranger's cabin: labels of the food, strips of tape on the shelf that count it down, the face of the dead radio, the box the solar
panel feeds, striped ticking. SPOT as in signs.py. python ranger_cabin_signs.py <folder>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
S = 2048
BOX = {'tick': (0, 0, 1000, 500), 'radio': (1004, 0, 1804, 300), 'solar': (1004, 304, 1304, 604), 'bucket': (1308, 304, 1908, 604), 'oats': (0, 504, 500, 904), 'coffee': (504, 504, 1000, 904), 'patch': (1004, 608, 1304, 908)}
BOX.update({'can%d' % i: (504 * i, 908, 504 * i + 500, 1208) for i in range(4)}); BOX.update({'tape%d' % i: (0, 1212 + 104 * i, 900, 1312 + 104 * i) for i in range(5)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
INK, PEN, TAPE = (34, 32, 34), (28, 30, 62), (196, 182, 142)

def paint(folder):
    im = Image.new('RGBA', (S, S), (90, 82, 70, 255)); r = np.random.default_rng(52)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p), e - a, f - b
    def put(k, p, age=.18, blur=.7, edge=.2):
        w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 60), max(3, w // 60))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); y, x = np.mgrid[0:h, 0:w]
        q *= 1 - (age * n + edge * np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 12.))[..., None] * np.array([.8, 1., 1.25]); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    p, d, w, h = page('tick', (176, 174, 162)); [(d.rectangle((x, 0, x + 13, h), (66, 82, 100)), d.rectangle((x + 20, 0, x + 23, h), (66, 82, 100))) for x in range(8, w, 50)]; d.ellipse((560, 180, 760, 360), (158, 146, 118)); d.ellipse((580, 196, 742, 344), (170, 164, 146)); put('tick', p, .22, 1.6, .05)
    # the radio: a grille, a window that is dark, knobs are real
    p, d, w, h = page('radio', (46, 48, 48)); d.rounded_rectangle((10, 10, w - 10, h - 10), 14, outline=(74, 76, 74), width=4); [d.rectangle((40, y, 300, y + 7), (16, 17, 17)) for y in range(44, 250, 17)]; d.rectangle((344, 46, 610, 140), (12, 18, 15)); d.text((362, 60), '- - . - -', (24, 36, 30), font('mono', 56))
    for i, t in enumerate(('VOL', 'SQL', 'CHAN')): d.text((352 + 150 * i, 258), t, (176, 176, 166), font('sans', 24))
    d.text((640, 46), 'HALVERD', (190, 190, 180), font('sans', 30)); d.text((640, 84), 'VHF BASE', (150, 150, 142), font('sans', 22)); put('radio', p, .2, .7, .1)
    p, d, w, h = page('solar', (54, 74, 78)); d.rectangle((26, 26, 273, 130), (176, 184, 170)); d.text((42, 40), 'SOLAR IN', INK, font('sans', 32)); d.text((42, 82), '12 V   0.0 A', INK, font('mono', 28)); [d.text((30 + 88 * i, 262), t, (200, 204, 196), font('sans', 19)) for i, t in enumerate(('PANEL', 'BATT', 'LOAD'))]; d.text((60, 160), 'charge controller', (200, 204, 196), font('sans', 22)); put('solar', p, .15)
    p, d, w, h = page('bucket', (206, 202, 188)); d.rectangle((0, 40, w, 150), (40, 84, 108)); mid(d, w, 52, 'JOINT COMPOUND', font('sans', 62), (220, 220, 210)); mid(d, w, 170, 'ALL PURPOSE   4.5 GAL', font('sans', 34), INK); mid(d, w, 226, 'NOT water!!', font('hand', 52), PEN); put('bucket', p, .22)
    p, d, w, h = page('oats', (150, 48, 38)); d.ellipse((90, 60, 410, 300), (214, 202, 164)); mid(d, w, 110, 'OLD MILL', font('serif', 50), INK); mid(d, w, 172, 'OATS', font('serif', 72), (130, 34, 28)); mid(d, w, 330, 'NET WT 42 OZ', font('sans', 30), (214, 202, 164)); put('oats', p)
    p, d, w, h = page('coffee', (38, 58, 50)); d.rectangle((0, 110, w, 270), (186, 150, 76)); mid(d, w, 124, 'BLACK PINE', font('serif', 66), INK); mid(d, w, 200, 'ground coffee', font('hand', 48), INK); mid(d, w, 320, 'NET WT 24 OZ', font('sans', 28), (200, 180, 120)); put('coffee', p, .3)
    p, d, w, h = page('patch', (120, 104, 66)); put('patch', p, .3, 1, .1)
    for i, (a, t, c, c2) in enumerate((('TARN', 'BAKED BEANS', (150, 74, 30), (222, 204, 150)), ('TARN', 'TOMATO SOUP', (128, 34, 28), (220, 208, 180)), ('HARLOW', 'CUT CORN', (58, 92, 58), (226, 200, 90)), ('HARLOW', 'PEACHES', (178, 116, 42), (232, 220, 190)))):
        p, d, w, h = page('can%d' % i, c); d.rectangle((0, 120, w, 236), c2); mid(d, w, 26, a, font('serif', 72), c2); mid(d, w, 146, t, font('sans', 48), INK); mid(d, w, 250, 'NET WT 15 OZ', font('sans', 24), c2); put('can%d' % i, p)
    # what there was, and what there is
    for i, (t, n, last) in enumerate((('beans', (14, 12, 11, 9, 7, 6), 4), ('soup', (9, 8, 6, 5), 3), ('corn', (6, 5, 4), 2), ('peaches', (3, 2), 1), ('oats', ('full', '1/2'), '1/4'))):
        p, d, w, h = page('tape%d' % i, TAPE); f = font('hand', 62); d.text((22, 12), t, PEN, f); x = 22 + d.textlength(t, f) + 34
        for q in n: e = d.textlength(str(q), f); d.text((x, 12), str(q), PEN, f); d.line([(x - 8, 62), (x + e + 8, 42)], PEN, 6); x += e + 30
        d.text((x, 10), str(last), PEN, f); put('tape%d' % i, p, .2, .8, .15)
    im.convert('RGB').save(folder + '/T_Ranger_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1])
