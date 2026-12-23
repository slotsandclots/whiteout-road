"""Everything at the wedding that is written or printed, and its dirt. SPOT as in signs.py.   python wedding_signs.py <folder>
What is cut out has alpha 0 or 255: the game cuts prints out, it does not blend them."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motel_signs import font
from textures import noise, flat, srgb
S = 2048
BOX = {'banner': (0, 0, 1500, 300), 'chart': (0, 304, 560, 1064), 'guests': (564, 304, 1104, 664), 'drum': (1108, 304, 1508, 704), 'menu': (1512, 304, 1772, 664), 'coats': (564, 668, 864, 768), 'music': (564, 772, 1004, 1062), 'wrapA': (1504, 0, 1772, 300), 'wrapB': (1776, 0, 2044, 300), 'wrapC': (1776, 304, 2044, 604),
       'dirtA': (0, 1536, 512, 2048), 'dirtB': (516, 1536, 1028, 2048), 'dirtC': (1032, 1536, 1544, 2048), 'amp': (868, 668, 1104, 768), 'ticket': (1512, 668, 1692, 768), 'case': (1108, 708, 1508, 808)}
BOX.update({'card%d' % i: ((i % 5) * 266, 1068 + (i // 5) * 134, (i % 5) * 266 + 262, 1068 + (i // 5) * 134 + 130) for i in range(15)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
CARDS = ['Uncle Ray', 'Aunt Lou', 'Grandma', 'Mr. Teller', 'June', 'Coach', 'Father Dan', 'Peg', 'Little Sam', 'Cousin Al', 'the Hales', 'Marcy', 'Doc', 'Bride', 'You']

def paint(folder):
    im = Image.new('RGBA', (S, S), (150, 146, 138, 255)); r = np.random.default_rng(91); INK, ROSE, GOLD = (52, 44, 48), (164, 78, 84), (164, 128, 70)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.10, blur=.5, edge=.12):
        a, b, e, f = BOX[k]; w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float)
        y, x = np.mgrid[0:h, 0:w]; e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 14.); q *= 1 - (age * n + edge * e)[..., None] * np.array([.8, 1., 1.2]); q += np.round(r.normal(0, .8, (h, w, 1))); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c, x0=0): d.text((x0 + (w - d.textlength(t, f)) / 2, y), t, c, f)
    p, d = page('banner', (226, 220, 208)); mid(d, 1500, 6, 'Nora & Wes', font('script', 178), ROSE); mid(d, 1500, 206, 'TODAY  AND  EVERY  DAY', font('thin', 58), GOLD); put('banner', p)
    p, d = page('chart', (228, 224, 214)); d.rectangle((16, 16, 543, 743), outline=GOLD, width=3); mid(d, 560, 30, 'Please find your name', font('script', 46), ROSE)
    for i, n in enumerate(CARDS[:13]): d.text((56 + 250 * (i % 2), 118 + 66 * (i // 2)), n, INK, font('pen', 34)); d.text((236 + 250 * (i % 2), 118 + 66 * (i // 2)), str(i + 1), GOLD, font('thin', 32))
    mid(d, 560, 620, 'and you', font('pen', 58), INK); put('chart', p)
    p, d = page('guests', (226, 220, 204)); d.rectangle((266, 0, 274, 360), (176, 168, 150))       # the guest book: everybody came at the same minute
    for s in (0, 1):
        for j in range(8): y = 28 + 40 * j; d.line((20 + 276 * s, y + 32, 246 + 276 * s, y + 32), (178, 172, 160), 1); d.text((26 + 276 * s, y), CARDS[(j + 8 * s) % 13] if s == 0 or j < 5 else '', (40, 40, 80), font('pen', 24)); d.text((192 + 276 * s, y + 2), '7:15' if s == 0 or j < 5 else '', (40, 40, 80), font('pen', 22))
    put('guests', p)
    p, d = page('drum', (222, 214, 196)); d.ellipse((14, 14, 386, 386), outline=(60, 74, 92), width=7); mid(d, 400, 104, 'THE', font('serif', 32), (60, 74, 92)); mid(d, 400, 144, 'LOW TIDE', font('serif', 64), (60, 74, 92)); mid(d, 400, 222, 'FIVE', font('serif', 64), (60, 74, 92)); put('drum', p, .3)
    p, d = page('menu', (230, 226, 216)); mid(d, 260, 20, 'Supper', font('script', 44), ROSE); [mid(d, 260, 96 + 42 * j, t, font('pen', 25), INK) for j, t in enumerate(('Clam chowder', 'Roast chicken', 'Green beans', 'Rolls', 'Cake'))]; mid(d, 260, 318, 'stay for the dancing', font('pen', 22), GOLD); put('menu', p)
    p, d = page('coats', (58, 48, 40)); mid(d, 300, 18, 'COATS', font('serif', 58), (214, 198, 160)); put('coats', p, .2)
    p, d = page('ticket', (170, 92, 84)); mid(d, 180, 8, 'COAT CHECK', font('sans', 22), INK); mid(d, 180, 34, '88', font('serif', 54), INK); put('ticket', p)
    p, d = page('music', (222, 214, 190)); d.text((20, 8), '88', INK, font('serif', 26)); mid(d, 440, 8, 'EVENTIDE', font('serif', 26), INK)       # the hymn of the chapel up the road
    for s in (0, 1):
        for j in range(4):
            x0, y = 18 + s * 214, 54 + j * 58; [d.line((x0, y + 5 * q, x0 + 194, y + 5 * q), (70, 64, 60), 1) for q in range(5)]
            for i in range(13): u, v = x0 + 14 + i * 14, y + int(r.integers(0, 9)) * 2.5; d.ellipse((u - 3, v - 2.4, u + 3, v + 2.4), INK); d.line((u + 3, v, u + 3, v - 14), INK, 1)
    put('music', p)
    p, d = page('amp', (24, 24, 26)); [d.ellipse((18 + 36 * i, 46, 42 + 36 * i, 70), (190, 184, 170)) for i in range(5)]; [d.line((30 + 36 * i, 58, 30 + 36 * i + 8 * (i % 3 - 1), 48), (30, 30, 30), 3) for i in range(5)]; d.text((16, 8), 'NORTHLINE', (206, 190, 140), font('sans', 24)); put('amp', p)
    p, d = page('case', (30, 28, 30)); mid(d, 400, 26, 'LOW TIDE FIVE', font('sans', 44), (206, 200, 184)); put('case', p, .3)
    for k, c0, c1, m_ in (('wrapA', (206, 190, 180), (176, 98, 100), 0), ('wrapB', (96, 122, 138), (212, 208, 196), 1), ('wrapC', (214, 204, 178), (170, 136, 74), 2)):
        p, d = page(k, c0); [d.rectangle((i * 30, 0, i * 30 + 11, 300), c1) for i in range(10)] if m_ == 0 else [d.ellipse((i * 34 + 17 * (j % 2) - 7, j * 26 - 7, i * 34 + 17 * (j % 2) + 7, j * 26 + 7), c1) for i in range(10) for j in range(13)] if m_ == 1 else [d.line((i * 40 - 300, 0, i * 40, 300), c1, 5) or d.line((i * 40, 0, i * 40 - 300, 300), c1, 5) for i in range(16)]; put(k, p, edge=0)
    for i, n in enumerate(CARDS): p, d = page('card%d' % i, (234, 230, 222)); d.rectangle((7, 7, 254, 122), outline=GOLD, width=2); f = font('pen', 50); mid(d, 262, 34, n, f, INK); put('card%d' % i, p)
    for k, sd, col in (('dirtA', 101, (.052, .044, .036)), ('dirtB', 102, (.50, .52, .55))):
        y, x = np.mgrid[0:512, 0:512] / 256. - 1; g = np.exp(-(x / .52) ** 2 - (y / .52) ** 2) + .32 * noise(sd, .25, 512); a = (np.random.default_rng(sd).random((512, 512)) < np.clip(g - .4, 0, 1) * .35) | (noise(sd + 5, .018, 512) > 1.3 - .6 * np.clip(g, 0, 1)); a &= np.hypot(x, y) < .97
        c = srgb(flat(col, 512) * (1 + .3 * noise(sd + 1, .05, 512))[..., None]) * 255; im.paste(Image.fromarray(np.dstack([c, a * 255.]).clip(0, 255).astype(np.uint8), 'RGBA'), BOX[k][:2])
    # the marks of a hundred turns on one spot: heels, in rings
    q = Image.new('L', (512, 512)); d = ImageDraw.Draw(q)
    for i in range(210): t = r.uniform(0, 6.28); R_ = abs(r.normal(150, 45)); x, y = 256 + R_ * np.cos(t), 256 + R_ * np.sin(t); a = np.degrees(t) + r.uniform(60, 120); l = r.uniform(5, 26); d.arc((x - l, y - l, x + l, y + l), a, a + r.uniform(30, 90), 255, int(r.integers(1, 4)))
    q = (np.asarray(q) > 100) & (noise(105, .05, 512) < .6); im.paste(Image.fromarray(np.dstack([np.ones((512, 512, 3)) * np.array([40, 32, 28]), q * 255.]).astype(np.uint8), 'RGBA'), BOX['dirtC'][:2])
    im.save(folder + '/T_Wedding_D.png')
if __name__ == '__main__': paint(sys.argv[1])
