"""Everything in the diner that is printed or written, on one picture with clear gaps. SPOT gives each its place (u0, v0, u1, v1)."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = 2048; F = '/usr/share/fonts/truetype/'
BOX = {'menu1': (0, 0, 680, 420), 'menu2': (684, 0, 1364, 420), 'menu3': (1368, 0, 2048, 420), 'clock': (0, 424, 400, 824), 'slip1': (404, 424, 564, 744), 'slip2': (568, 424, 728, 744), 'slip3': (732, 424, 892, 744), 'check': (896, 424, 1116, 824),
       'cover': (1120, 424, 1400, 824), 'calendar': (1404, 424, 1704, 824), 'toilets': (1708, 424, 2048, 544), 'please': (1708, 548, 2048, 824), 'juke': (0, 828, 640, 1328), 'phone': (644, 828, 1004, 1328), 'board': (1008, 828, 1528, 1328), 'poster': (1532, 828, 1912, 1328),
       'keys': (0, 1332, 520, 1652), 'pack': (524, 1332, 784, 1652), 'news': (788, 1332, 1248, 1912), 'photo1': (1252, 1332, 1592, 1592), 'photo2': (1596, 1332, 1936, 1592), 'plate': (1252, 1596, 1764, 1796), 'open': (1252, 1800, 1764, 2040), 'box': (0, 1656, 400, 2040)}
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
def font(n, s): return ImageFont.truetype(F + {'serif': 'liberation/LiberationSerif-Bold.ttf', 'thin': 'liberation/LiberationSerif-Regular.ttf', 'sans': 'liberation/LiberationSans-Bold.ttf', 'mono': 'liberation/LiberationMono-Regular.ttf', 'hand': 'liberation/LiberationSerif-Italic.ttf'}[n], s)
def paint(folder):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); r = np.random.default_rng(5)
    def page(k, col):
        a, b, c, d = BOX[k]; p = Image.new('RGBA', (c - a, d - b), (*col, 255)); return p, ImageDraw.Draw(p)
    def put(k, p, age=0.12, blur=0.0):
        a, b, c, d = BOX[k]; w, h = p.size; n = Image.fromarray((r.random((max(2, h // 40), max(2, w // 40))) * 255).astype(np.uint8)).resize((w, h), 3); g = np.asarray(n) / 255.0; q = np.asarray(p).astype(float); q[..., :3] *= (1 - age * g[..., None] * np.array([0.8, 1.0, 1.4])); q[..., :3] += r.normal(0, 3, (h, w, 1)); p = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), 'RGBA')
        im.paste(p.filter(ImageFilter.GaussianBlur(blur)) if blur else p, (a, b))
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    foods = [('BREAKFAST', [('Two eggs, any way', '3.25'), ('Short stack', '3.50'), ('Hash and egg', '4.75'), ('Oatmeal', '2.25'), ('Toast, two slices', '1.25')]), ('SUPPER', [('Meat loaf, gravy', '6.50'), ('Hot turkey plate', '6.75'), ('Chowder, cup', '2.95'), ('Grilled cheese', '3.75'), ('Liver and onions', '5.95')]), ('PIE & COFFEE', [('Apple', '2.50'), ('Sour cherry', '2.50'), ('Custard', '2.25'), ('Coffee', '.75'), ('Second cup', 'no charge')])]
    for i, (t, rows) in enumerate(foods):
        p, d = page('menu%d' % (i + 1), (236, 226, 196)); w, h = p.size; d.rectangle((0, 0, w, 84), (120, 22, 18)); mid(d, w, 14, t, font('serif', 54), (240, 228, 196))
        for j, (a, b) in enumerate(rows): f = font('sans', 38); y = 112 + j * 59; d.text((36, y), a, (42, 30, 26), f); d.text((w - 36 - d.textlength(b, f), y), b, (120, 22, 18), f)
        put('menu%d' % (i + 1), p, 0.10)
    p, d = page('clock', (0, 0, 0)); p.putalpha(0); d = ImageDraw.Draw(p); d.ellipse((4, 4, 396, 396), (232, 224, 200, 255))
    for m in range(60): a = m * np.pi / 30; q = 168 if m % 5 else 156; d.line([200 + q * np.sin(a), 200 - q * np.cos(a), 200 + 182 * np.sin(a), 200 - 182 * np.cos(a)], (30, 26, 24, 255), 3 if m % 5 else 8)
    for m in range(1, 13): a = m * np.pi / 6; f = font('serif', 44); t = str(m); d.text((200 + 128 * np.sin(a) - d.textlength(t, f) / 2, 200 - 128 * np.cos(a) - 26), t, (30, 26, 24, 255), f)
    mid(d, 400, 246, 'LAMPLIGHT', font('sans', 22), (120, 22, 18, 255)); a, b, _, _ = BOX['clock']; im.paste(p, (a, b))
    for i, rows in enumerate((['4 coff', '4 pie appl', 'bth 3'], ['2 eggs ov', 'hash', 'toast', 'ctr 6'], ['1 coff', '1 pie', 'bth 1', '+1'])):
        p, d = page('slip%d' % (i + 1), (214, 228, 206)); d.text((14, 10), 'GUEST CHECK', (70, 90, 80), font('sans', 18)); [d.line((8, 60 + 40 * j, 152, 60 + 40 * j), (130, 160, 150), 2) for j in range(6)]; [d.text((14, 58 + 40 * j), t, (30, 34, 80), font('hand', 32)) for j, t in enumerate(rows)]; put('slip%d' % (i + 1), p)
    p, d = page('check', (222, 232, 212)); mid(d, 220, 10, 'LAMPLIGHT', font('serif', 30), (120, 22, 18)); mid(d, 220, 44, 'DINER', font('serif', 26), (120, 22, 18)); [d.line((10, 100 + 42 * j, 210, 100 + 42 * j), (130, 160, 150), 2) for j in range(7)]; f = font('hand', 34); d.text((16, 100), '5 coffee', (30, 34, 80), f); d.text((16, 142), '5 pie', (30, 34, 80), f); d.text((16, 310), 'Thank you', (30, 34, 80), f); put('check', p)
    p, d = page('cover', (110, 18, 16)); d.rectangle((14, 14, 266, 386), outline=(226, 200, 130), width=4); mid(d, 280, 110, 'Lamplight', font('hand', 58), (232, 214, 160)); mid(d, 280, 180, 'DINER', font('serif', 40), (232, 214, 160)); mid(d, 280, 320, 'always a place', font('hand', 28), (232, 214, 160)); put('cover', p, 0.3)
    p, d = page('calendar', (228, 220, 200)); d.rectangle((0, 0, 300, 160), (62, 84, 92)); d.polygon([(0, 160), (90, 60), (160, 130), (220, 70), (300, 160)], (196, 206, 210)); mid(d, 300, 168, 'FEBRUARY', font('serif', 34), (120, 22, 18))
    for j in range(28): x, y = 14 + (j % 7) * 40, 214 + (j // 7) * 44; d.text((x + 6, y), str(j + 1), (40, 34, 30), font('sans', 22)); (d.line((x, y + 26, x + 32, y), (60, 60, 140), 3) if j < 17 else None)
    put('calendar', p)
    p, d = page('toilets', (30, 26, 24)); mid(d, 340, 30, 'RESTROOMS', font('sans', 50), (226, 214, 180)); put('toilets', p)
    p, d = page('please', (232, 222, 190)); d.rectangle((8, 8, 332, 268), outline=(120, 22, 18), width=6); mid(d, 340, 40, 'PLEASE', font('serif', 52), (120, 22, 18)); mid(d, 340, 108, 'SEAT', font('serif', 52), (120, 22, 18)); mid(d, 340, 176, 'YOURSELF', font('serif', 52), (120, 22, 18)); put('please', p)
    p, d = page('juke', (206, 176, 112)); 
    for i in range(4):
        for j in range(9): x, y = 14 + i * 157, 14 + j * 53; d.rectangle((x, y, x + 148, y + 46), (236, 228, 204)); d.line((x, y + 23, x + 148, y + 23), (160, 30, 26), 2); [d.line((x + 10, y + 9 + 24 * q, x + 30 + int(r.integers(50, 105)), y + 9 + 24 * q), (50, 44, 60), 5) for q in (0, 1)]
    put('juke', p, 0.25)
    p, d = page('phone', (26, 26, 28)); d.rectangle((20, 20, 340, 130), (180, 176, 160)); mid(d, 360, 34, 'TELEPHONE', font('sans', 44), (30, 30, 34)); mid(d, 360, 86, 'deposit before dialing', font('sans', 24), (30, 30, 34))
    for i in range(12): x, y = 90 + (i % 3) * 66, 180 + (i // 3) * 62; d.rounded_rectangle((x, y, x + 48, y + 46), 8, (190, 190, 186)); d.text((x + 14, y + 4), '123456789*0#'[i], (24, 24, 26), font('sans', 34))
    put('phone', p, 0.2)
    p, d = page('board', (28, 33, 30)); 
    for y, t, s in ((24, 'TODAY', 64), (130, 'sour cherry pie', 52), (210, 'chowder', 52), (290, 'road closed,', 48), (350, 'so stay a while', 48)): mid(d, 520, y, t, font('hand', s), (214, 212, 196))
    put('board', p, 0.4, 0.8)
    p, d = page('poster', (206, 190, 150)); mid(d, 380, 24, 'PINEGATE', font('serif', 62), (60, 34, 24)); mid(d, 380, 96, 'WINTER FAIR', font('serif', 46), (120, 22, 18)); d.rectangle((40, 170, 340, 380), (92, 104, 106)); d.polygon([(40, 380), (40, 300), (120, 220), (190, 300), (260, 210), (340, 310), (340, 380)], (214, 212, 200)); mid(d, 380, 398, 'everybody counted', font('hand', 40), (60, 34, 24)); mid(d, 380, 446, 'supper at the church hall', font('hand', 28), (60, 34, 24)); put('poster', p, 0.4)
    p, d = page('keys', (54, 44, 36)); 
    for i in range(24): x, y = 22 + (i % 6) * 82, 20 + (i // 6) * 72; d.ellipse((x, y, x + 60, y + 60), (226, 220, 202) if i % 6 != 5 else (150, 30, 26), (150, 148, 140), 5); t = ['5', '10', '25', '50', '$1', '$5'][i % 6]; f = font('sans', 24); d.text((x + 30 - d.textlength(t, f) / 2, y + 16), t, (30, 30, 30), f)
    put('keys', p)
    p, d = page('pack', (150, 32, 24)); mid(d, 260, 40, 'TOMATO', font('serif', 46), (240, 226, 190)); mid(d, 260, 96, 'KETCHUP', font('serif', 46), (240, 226, 190)); put('pack', p)
    p, d = page('news', (206, 200, 184)); mid(d, 460, 14, 'The County Lamp', font('serif', 56), (34, 32, 32)); d.line((16, 88, 444, 88), (34, 32, 32), 4); mid(d, 460, 98, 'ROADS TO CLOSE', font('serif', 50), (34, 32, 32)); mid(d, 460, 152, 'BY NIGHTFALL', font('serif', 50), (34, 32, 32)); d.rectangle((20, 220, 280, 390), (110, 110, 108)); d.polygon([(20, 390), (110, 270), (180, 340), (280, 250), (280, 390)], (176, 176, 172))
    for i in range(38): x = 296 if i < 17 else 20 + ((i - 17) % 3) * 146; y = 224 + (i * 11 if i < 17 else 184 + (i - 17) // 3 * 22); d.line((x, y, x + int(r.integers(100, 136)), y), (90, 88, 84), 4)
    put('news', p, 0.25)
    for k, n in (('photo1', 7), ('photo2', 12)):
        p, d = page(k, (150, 140, 118)); d.rectangle((0, 170, 340, 260), (188, 182, 164)); d.rectangle((60, 40, 280, 170), (104, 94, 78)); [d.rectangle((76 + 36 * i, 80, 100 + 36 * i, 120), (200, 190, 160)) for i in range(6)]
        for i in range(n): x = 24 + i * 292 / n + r.uniform(-4, 4); h = r.uniform(58, 78); d.ellipse((x + 3, 200 - h, x + 17, 216 - h), (196, 178, 150)); d.rounded_rectangle((x, 216 - h, x + 20, 226), 5, tuple(int(q) for q in r.integers(28, 70, 3)))
        put(k, p, 0.3, 1.1)
    p, d = page('plate', (150, 118, 60)); mid(d, 512, 50, 'THE LAMP IS LIT', font('serif', 48), (40, 28, 16)); mid(d, 512, 110, 'SOMEBODY IS HOME', font('serif', 40), (40, 28, 16)); put('plate', p, 0.3)
    p, d = page('open', (20, 18, 18)); mid(d, 512, 30, 'OPEN', font('sans', 170), (220, 60, 40)); put('open', p, 0.1)
    p, d = page('box', (226, 222, 212)); mid(d, 400, 150, 'Thank you', font('hand', 64), (120, 22, 18)); put('box', p, 0.1)
    # clear pixels keep the colour beside them, so that no dark rim shows
    im.save(folder + '/T_Sign_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1])
