"""Everything in the church hall that is written: the names on the chairs, the boards, the register. SPOT as in signs.py.
python hall_signs.py <folder>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
S = 2048
NAMES = ['Thomas Ware', 'Marion Ware', 'Edna Coyle', 'Peter Lund', 'Ruth Askey', 'Wm. Tarrant', 'Clara Voss', 'Jos. Pruitt', 'Hester Boyle', 'Arthur Nye', 'Ida Sorley', 'Little Ben',
         'Nora Pruitt', 'Silas Coyle', 'Ada Lund', 'John Boyle', 'Mercy Nye', 'Emmett Voss', 'Cora Tarrant', 'Eli Sorley', 'Martha Askey', 'Geo. Haskell', 'Alma Haskell', 'Old Mr. Bell']
BOX = {'name%d' % i: ((i % 4) * 512, (i // 4) * 260, (i % 4) * 512 + 508, (i // 4) * 260 + 256) for i in range(12)}
BOX.update({'name%d' % (12 + i): (1776, 784 + i * 105, 2044, 784 + i * 105 + 103) for i in range(12)})       # the second dozen is drawn smaller
BOX.update({'home': (0, 784, 620, 1484), 'rota': (624, 784, 1004, 1284), 'count': (1008, 784, 1388, 1284), 'supper': (1392, 784, 1772, 1284), 'door': (0, 1488, 1020, 1708), 'book': (624, 1288, 1324, 1484 + 0), 'banner': (0, 1712, 1240, 2044), 'photo1': (1328, 1288, 1768, 1588), 'photo2': (1328, 1592, 1768, 1892), 'page': (1024, 1488, 1324, 1708)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}

def paint(folder):
    im = Image.new('RGBA', (S, S), (70, 60, 48, 255)); r = np.random.default_rng(9)
    def page(k, c): a, b, e, f = BOX[k] if k[:4] != 'name' else BOX['name0']; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=0.18, blur=0.6):
        a, b, e, f = BOX[k]; p = p.resize((e - a, f - b), 1) if p.size != (e - a, f - b) else p; w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float)
        y, x = np.mgrid[0:h, 0:w]; e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 14.0); q *= 1 - (age * n + 0.25 * e)[..., None] * np.array([0.7, 1.0, 1.5]); q += r.normal(0, 3, (h, w, 1)); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    INK = (34, 26, 30)
    for i, n in enumerate(NAMES):       # one hand wrote them all
        p, d = page('name%d' % i, (214, 204, 178)); mid(d, 508, 74, n, font('hand', 88), INK); d.line((70, 184, 438, 182), (120, 96, 80), 3); [d.ellipse((x, 16, x + 12, 28), (60, 50, 44)) for x in (24, 470)]; put('name%d' % i, p, 0.3)
    p, d = page('home', (44, 27, 17)); d.rectangle((16, 16, 603, 683), outline=(120, 92, 50), width=6); mid(d, 620, 44, 'ALL HOME', font('serif', 84), (196, 172, 120))
    for j, (a, b) in enumerate((('On the roll', '40'), ('Chairs', '40'), ('Home last night', '40'), ('Home tonight', ''), ('Still out', ''))): y = 176 + j * 98; d.text((50, y + 8), a, (190, 170, 130), font('serif', 46)); d.rectangle((446, y - 4, 570, y + 76), (206, 196, 168)); f = font('serif', 66); d.text((508 - d.textlength(b, f) / 2, y), b, (30, 24, 24), f)
    put('home', p, 0.25)
    p, d = page('rota', (216, 208, 186)); mid(d, 380, 22, 'LAMPS', font('serif', 56), INK); [(d.text((26, 108 + 54 * j), a, INK, font('thin', 34)), d.text((190, 104 + 54 * j), 'T. Ware' if j != 3 else 'M. Ware', (40, 36, 80), font('hand', 40)), d.line((22, 150 + 54 * j, 358, 150 + 54 * j), (150, 140, 120), 2)) for j, a in enumerate(('Mon.', 'Tues.', 'Wed.', 'Thurs.', 'Fri.', 'Sat.', 'Sun.'))]; put('rota', p)
    p, d = page('count', (208, 198, 170)); mid(d, 380, 24, 'COUNT', font('serif', 60), INK); mid(d, 380, 92, 'WHEN THEY COME IN', font('serif', 32), INK); mid(d, 380, 132, 'COUNT AGAIN', font('serif', 32), INK)
    for j in range(5):
        for i in range(5): x, y = 34 + i * 66, 200 + j * 56; [d.line((x + 10 * k, y, x + 10 * k + 2, y + 38), INK, 4) for k in range(4)]; d.line((x - 6, y + 30, x + 38, y + 6), INK, 4)
    put('count', p)
    p, d = page('supper', (222, 212, 184)); mid(d, 380, 30, 'SUPPER', font('serif', 66), (110, 26, 20)); [mid(d, 380, y, t, font('hand', s), INK) for y, t, s in ((130, 'every night', 50), (200, 'after the names', 50), (300, 'There is a chair', 46), (356, 'for you', 46))]; put('supper', p)
    p, d = page('door', (52, 58, 52)); d.rectangle((12, 12, 1007, 207), outline=(190, 180, 150), width=5); mid(d, 1020, 28, 'PINEGATE CHURCH HALL', font('serif', 74), (206, 196, 164)); mid(d, 1020, 124, 'everybody counted', font('hand', 60), (206, 196, 164)); put('door', p, 0.3)
    p, d = page('banner', (120, 26, 22)); d.rectangle((22, 22, 1217, 309), outline=(206, 172, 96), width=8); mid(d, 1240, 60, 'NOBODY IS LEFT OUTSIDE', font('serif', 84), (222, 198, 140)); mid(d, 1240, 184, '1911', font('serif', 84), (222, 198, 140)); put('banner', p, 0.35, 1.0)
    p, d = page('book', (222, 212, 184)); [d.line((20, 14 + 12 * j, 680, 14 + 12 * j), (176, 178, 168), 1) for j in range(15)]; [d.line((x, 4, x, 192), (186, 120, 104), 2) for x in (60, 300, 400, 640)]; d.rectangle((345, 0, 354, 196), (150, 138, 112)); put('book', p, 0.15)
    p, d = page('page', (214, 206, 182)); [d.line((24, 40 + 20 * j, 24 + int(r.integers(150, 250)), 40 + 20 * j), (70, 64, 70), 4) for j in range(8)]; put('page', p)
    for k, n in (('photo1', 13), ('photo2', 11)):      # the whole town before the hall, year after year
        p, d = page(k, (146, 134, 110)); d.rectangle((0, 190, 440, 300), (176, 168, 148)); d.polygon([(90, 190), (90, 90), (220, 24), (350, 90), (350, 190)], (112, 102, 84)); d.rectangle((200, 110, 240, 190), (40, 34, 28))
        for row in (0, 1):
            for i in range(n): x = 20 + i * 400 / n + r.uniform(-3, 3) + row * 9; y = 226 + row * 26 - r.uniform(50, 66); d.rounded_rectangle((x, y + 14, x + 22, y + 74), 6, tuple(int(q) for q in r.integers(30, 62, 1)) * 3); d.ellipse((x + 4, y, x + 18, y + 17), (190, 176, 150))
        put(k, p, 0.3, 1.2)
    im.convert('RGB').save(folder + '/T_Hall_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1])
