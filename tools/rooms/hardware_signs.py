"""Everything in the hardware store that is written: tins, drawers, tags, seed packets, the notes on the counter and the door. SPOT as in
signs.py. The game cuts these pictures out hard, so an edge is either there or not. python hardware_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
S = 2048
SEEDS = [('BEET', (150, 30, 50)), ('CARROT', (214, 110, 30)), ('PEA', (70, 130, 50)), ('SQUASH', (206, 160, 40)), ('ONION', (190, 150, 110)), ('BEAN', (60, 100, 60)), ('ASTER', (120, 90, 160)), ('POPPY', (196, 50, 30))]
PAINTS = [('BARN RED', (128, 30, 22)), ('CREAM', (206, 192, 150)), ('PORCH GREY', (112, 118, 122)), ('SPRUCE', (34, 66, 50)), ('SKY', (96, 134, 158)), ('BLACK', (28, 28, 30))]
LABELS = ['HINGES 2"', 'HINGES 3"', 'HASPS', 'WASHERS', 'WING NUTS', 'EYE BOLTS', 'CUP HOOKS', 'S HOOKS', 'TACKS', 'BRADS', 'STAPLES', 'SCREWS 6', 'SCREWS 8', 'SCREWS 10', 'KNOBS', 'LATCHES', 'WICKS', 'FUSES', 'CASTERS', 'CORKS', 'KEYS', 'BELLS', 'CLAPPERS', 'MISC']
BOX = {'name': (0, 0, 1000, 420), 'soldout': (1004, 0, 1504, 240), 'byfoot': (1004, 244, 1504, 424), 'returns': (1508, 0, 1848, 500), 'note': (1004, 428, 1284, 628), 'axe': (1288, 428, 1504, 528), 'lantern': (1288, 532, 1504, 632), 'scale': (1508, 504, 1808, 804), 'keys': (0, 1500, 400, 1800),
       'salt': (0, 1204, 400, 1496), 'notice': (404, 1204, 704, 1604), 'ledger': (708, 1204, 1208, 1504), 'nails': (708, 1508, 1208, 1608), 'credit': (1212, 1204, 1512, 1504), 'open': (1212, 1508, 1512, 1658), 'sled': (1516, 1204, 2016, 1304), 'foot': (1852, 0, 1952, 230), 'dirt': (1516, 1308, 2016, 1808), 'print': (708, 1612, 1208, 1992), 'price': (1852, 234, 2044, 334), 'rope': (1852, 338, 2044, 438), 'chain': (1852, 442, 2044, 542), 'stock': (1812, 546, 2044, 646), 'seedtop': (0, 1804, 500, 1924)}
BOX.update({'locks': (0, 1930, 330, 2044), 'candles': (334, 1930, 664, 2044), 'lockp': (1212, 1670, 1404, 1770), 'candlep': (1212, 1774, 1404, 1874), 'none': (1212, 1878, 1512, 2044)})
BOX.update({'paint%d' % i: (i % 3 * 334, 424 + i // 3 * 194, i % 3 * 334 + 330, 424 + i // 3 * 194 + 190) for i in range(6)})
BOX.update({'seed%d' % i: (i * 250, 812, i * 250 + 246, 1200) for i in range(8)})
BOX.update({'label%d' % i: (1004 + i % 3 * 168, 636 + i // 3 * 21, 1004 + i % 3 * 168 + 164, 636 + i // 3 * 21 + 19) for i in range(24)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) if k[:5] != 'label' else (a / S, 1 - d / S, c / S, 1 - b / S) for k, (a, b, c, d) in BOX.items()}

def paint(folder):
    im = Image.new('RGBA', (S, S), (60, 56, 50, 0)); r = np.random.default_rng(23); INK, BLUE, RED, PAPER = (28, 26, 28), (36, 44, 96), (140, 28, 20), (218, 208, 180)
    def field(w, h, cell): return np.asarray(Image.fromarray((r.random((max(3, h // cell), max(3, w // cell))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p), e - a, f - b
    def put(k, p, age=.2, blur=.5, alpha=None):
        w, h = p.size; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); q *= 1 - (age * field(w, h, 46))[..., None] * np.array([.7, 1.0, 1.4]); q += 0
        a = np.ones((h, w)) if alpha is None else alpha; im.paste(Image.fromarray(np.dstack([np.clip(q, 0, 255), 255 * (a > .5)]).astype(np.uint8), 'RGBA'), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    def fit(k, s, t, w):
        while font(k, s).getlength(t) > w: s -= 2
        return font(k, s)
    def hand(p, x, y, t, s, c):
        f = font('hand', s)
        for ch in t:
            g = Image.new('L', (int(s * 1.5), int(s * 1.6)), 0); ImageDraw.Draw(g).text((s * .3, s * .2), ch, 255, f); g = g.rotate(r.uniform(-5, 5), 3); p.paste(Image.new('RGB', g.size, c), (int(x - s * .3), int(y - s * .2 + r.uniform(-.05, .05) * s)), g); x += f.getlength(ch) * r.uniform(.96, 1.06)
    p, d, w, h = page('name', (190, 156, 78)); a = Image.new('L', (w, h)); ad = ImageDraw.Draw(a); mid(ad, w, 20, 'TARRANT & LUND', font('serif', 100), 255); ad.rectangle((120, 166, w - 120, 172), fill=255); mid(ad, w, 186, 'HARDWARE', font('serif', 150), 255); mid(ad, w, 352, 'nails · paint · seed · glass cut', font('serif', 46), 255); put('name', p, .3, .3, np.asarray(a) / 255.0 * (.6 * field(w, h, 18) + .4 * field(w, h, 5) > .24))
    p, d, w, h = page('soldout', PAPER); hand(p, 40, 14, 'Sold out', 118, RED); hand(p, 44, 158, 'all of them, Tuesday', 46, INK); put('soldout', p)
    for k, s in (('locks', 'LOCKS'), ('candles', 'CANDLES')): p, d, w, h = page(k, (36, 60, 52)); d.rectangle((7, 7, w - 7, h - 7), outline=(200, 184, 140), width=4); mid(d, w, 22, s, font('serif', 58), (208, 194, 152)); put(k, p, .3)
    p, d, w, h = page('none', PAPER); hand(p, 34, 46, 'Sold out', 62, RED); put('none', p)
    p, d, w, h = page('byfoot', (36, 60, 52)); d.rectangle((8, 8, w - 8, h - 8), outline=(200, 184, 140), width=4); mid(d, w, 24, 'ROPE & CHAIN', font('serif', 60), (208, 194, 152)); mid(d, w, 100, 'sold by the foot', font('hand', 48), (208, 194, 152)); put('byfoot', p, .3)
    p, d, w, h = page('returns', PAPER); hand(p, 20, 12, 'Brought back', 46, INK); d.line((18, 72, w - 24, 70), INK, 3)
    for i, (n, t) in enumerate((('Askey', 'chime'), ('Nye', 'chime'), ('Mrs. Boyle', 'chime'), ('Voss', 'chime'), ('Nye', 'again'), ('the school', '2 chimes'), ('Coyle', 'chime'))): hand(p, 20, 84 + 42 * i, n, 34, BLUE); hand(p, 174, 84 + 42 * i, t, 34, BLUE)
    hand(p, 20, 396, 'no refunds given', 34, INK); hand(p, 20, 436, 'none asked for', 34, INK); put('returns', p)
    p, d, w, h = page('note', (226, 220, 198)); hand(p, 18, 20, 'Keep them', 50, INK); hand(p, 18, 78, 'wrapped.', 50, INK); hand(p, 18, 142, 'all fourteen', 38, RED); put('note', p)
    for k, a, b in (('axe', 'AXE', '34.99'), ('lantern', 'LANTERN', '27.99')): p, d, w, h = page(k, (214, 200, 160)); mid(d, w, 6, a, font('sans', 34), INK); mid(d, w, 44, b, font('serif', 46), RED); d.ellipse((8, 40, 20, 52), (40, 34, 28)); put(k, p)
    p, d, w, h = page('scale', (222, 218, 200)); d.ellipse((6, 6, 294, 294), (222, 218, 200), INK, 5); mid(d, w, 172, 'POUNDS', font('sans', 20), RED)
    for i in range(50): t = i / 50 * 6.283; q = 118 if i % 5 else 106; d.line((150 + q * math.sin(t), 150 - q * math.cos(t), 150 + 132 * math.sin(t), 150 - 132 * math.cos(t)), INK, 2 if i % 5 else 4)
    for i in range(10): t = i / 10 * 6.283; f = font('sans', 26); d.text((150 + 86 * math.sin(t) - f.getlength(str(i)) / 2, 150 - 86 * math.cos(t) - 15), str(i), INK, f)
    put('scale', p)
    p, d, w, h = page('keys', (52, 34, 22))
    for i in range(6):
        for j in range(5): x, y = 36 + i * 66, 34 + j * 58; d.ellipse((x - 24, y - 24, x + 24, y + 24), (222, 214, 190) if i < 5 else (140, 30, 24), (150, 120, 60), 4); t = str((9 - 2 * j + 0) % 10) + ('0' if i % 2 else '') if i < 5 else ('NO', 'SALE', 'PD', 'CH', '+')[j]; f = fit('sans', 24, t, 38); d.text((x - f.getlength(t) / 2, y - 14), t, INK if i < 5 else PAPER, f)
    put('keys', p)
    p, d, w, h = page('salt', (206, 200, 184)); d.rectangle((0, 20, w, 78), (40, 70, 110)); d.rectangle((0, 214, w, 272), (40, 70, 110)); mid(d, w, 86, 'ROCK SALT', font('sans', 62), (40, 70, 110)); mid(d, w, 158, '50 LB', font('sans', 46), RED); put('salt', p, .3)
    p, d, w, h = page('notice', (224, 220, 204)); d.rectangle((0, 0, w, 74), RED); mid(d, w, 14, 'STORM', font('sans', 46), PAPER); mid(d, w, 88, 'HOURS', font('sans', 46), RED); [mid(d, w, 152 + 36 * i, t, font('sans', 27), INK) for i, t in enumerate(('Open while there', 'is stock. Card reader', 'and web orders are', 'down. Cash only.'))]; hand(p, 20, 326, 'E. Lund', 44, BLUE); put('notice', p)
    p, d, w, h = page('ledger', PAPER); [d.line((14, 34 + 22 * i, w - 14, 34 + 22 * i), (170, 176, 172), 1) for i in range(12)]; [d.line((x, 6, x, h - 6), (190, 120, 104), 2) for x in (180, 236, 430, 486)]; d.rectangle((246, 0, 254, h), (150, 138, 112))
    for i in range(9): hand(p, 18, 14 + 22 * i, ('axe', 'axe', 'lantern', 'rope 40 ft', 'axe', 'lantern', 'chain 12 ft', 'lamp oil', 'axe')[i], 22, BLUE); hand(p, 190, 14 + 22 * i, str((35, 35, 28, 36, 35, 28, 33, 9, 35)[i]), 22, BLUE)
    hand(p, 266, 14, 'rope 40 ft', 22, BLUE); hand(p, 266, 36, 'cloth, 14 yd', 22, BLUE); hand(p, 266, 58, 'twine', 22, BLUE); put('ledger', p, .15)
    p, d, w, h = page('nails', (206, 192, 150)); [(d.rectangle((i * 100 + 4, 6, i * 100 + 95, 94), outline=INK, width=3), mid_(d, i, t)) for i, t in enumerate(('4d', '6d', '8d', '10d', '16d')) for mid_ in (lambda d, i, t: d.text((i * 100 + 50 - font('serif', 50).getlength(t) / 2, 20), t, INK, font('serif', 50)),)]; put('nails', p)
    p, d, w, h = page('credit', (48, 40, 32)); mid(d, w, 24, 'NO', font('serif', 80), PAPER); mid(d, w, 108, 'CREDIT', font('serif', 66), PAPER); mid(d, w, 200, 'since 1922', font('hand', 44), PAPER); put('credit', p, .3)
    p, d, w, h = page('open', (150, 30, 24)); d.rectangle((8, 8, w - 8, h - 8), outline=PAPER, width=4); mid(d, w, 26, 'OPEN', font('serif', 84), PAPER); put('open', p)
    p, d, w, h = page('sled', (120, 70, 34)); [d.line((0, y, w, y + r.uniform(-4, 4)), (92, 52, 24), 2) for y in range(6, h, 9)]; mid(d, w, 16, 'SNOWBIRD', font('serif', 62), (150, 26, 20)); put('sled', p, .3)
    a, b, e, f = BOX['foot']; w, h = e - a, f - b; g = Image.new('L', (w, h)); d = ImageDraw.Draw(g); d.ellipse((14, 4, 90, 140), fill=255); d.rectangle((26, 90, 78, 170), fill=255); d.ellipse((20, 146, 82, 226), fill=255); [d.line((0, y, w, y + 5), 0, 5) for y in range(16, 132, 17)]; d.rectangle((0, 134, w, 146), 0)
    al = np.asarray(g) / 255.0 * (field(w, h, 12) > .3); im.paste(Image.fromarray(np.dstack([(np.array((44, 36, 28)) * (.75 + .5 * field(w, h, 10))[..., None]).astype(np.uint8), (255 * (al > .5)).astype(np.uint8)]), 'RGBA'), (a, b))
    a, b, e, f = BOX['dirt']; w, h = e - a, f - b; y, x = np.mgrid[0:h, 0:w]; drag = np.asarray(Image.fromarray((r.random((90, 9)) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0; al = 1 - np.hypot((x / w - .5) * 1.1, (y / h - .5) * 1.5) * 2 + 1.5 * (.8 * drag + .2 * field(w, h, 5) - .5) > .92; im.paste(Image.fromarray(np.dstack([(np.array((70, 50, 34)) * (.7 + .6 * field(w, h, 30))       # smears along the way people go, near the colour of the boards
            [..., None]).astype(np.uint8), (255 * al).astype(np.uint8)]), 'RGBA'), (a, b))
    p, d, w, h = page('print', (150, 142, 120)); d.rectangle((0, 250, w, h), (182, 178, 164)); d.rectangle((70, 70, 430, 260), (96, 88, 74)); d.rectangle((90, 130, 200, 250), (40, 38, 36)); d.rectangle((300, 130, 410, 250), (40, 38, 36)); d.rectangle((220, 120, 280, 260), (52, 46, 40)); mid(d, w, 84, 'TARRANT & LUND', font('serif', 30), (190, 180, 150)); [(d.rounded_rectangle((x, 190, x + 34, 310), 8, (40, 38, 40)), d.ellipse((x + 6, 164, x + 28, 192), (186, 172, 150))) for x in (150, 196, 310)]; put('print', p, .35, 1.2)
    for k, a, b in (('price', 'EACH', '24.99'), ('rope', 'ROPE  ft', '.89'), ('chain', 'CHAIN  ft', '2.79'), ('lockp', 'LOCK', '12.99'), ('candlep', 'CANDLE', '2.49')): p, d, w, h = page(k, (214, 200, 160)); mid(d, w, 6, a, font('sans', 30), INK); mid(d, w, 42, b, font('serif', 46), RED); put(k, p)
    p, d, w, h = page('stock', (36, 60, 52)); mid(d, w, 14, 'STOCK', font('serif', 60), (208, 194, 152)); put('stock', p, .3)
    p, d, w, h = page('seedtop', (60, 96, 52)); mid(d, w, 12, "HOLLOWAY'S SEEDS", fit('serif', 60, "HOLLOWAY'S SEEDS", w - 40), (226, 210, 150)); mid(d, w, 78, 'packed for this spring', font('hand', 32), (226, 210, 150)); put('seedtop', p, .3)
    for i, (t, c) in enumerate(PAINTS): p, d, w, h = page('paint%d' % i, (214, 206, 180)); d.rectangle((0, 0, w, 54), (52, 48, 44)); mid(d, w, 6, 'NORTH HILL', fit('serif', 36, 'NORTH HILL', w - 20), (214, 206, 180)); d.rectangle((14, 64, w - 14, 134), c); mid(d, w, 142, t, font('sans', 32), INK); put('paint%d' % i, p, .3)
    for i, (t, c) in enumerate(SEEDS):
        p, d, w, h = page('seed%d' % i, (222, 212, 176)); d.rectangle((0, 0, w, 84), (60, 96, 52)); mid(d, w, 16, t, fit('serif', 50, t, w - 24), (230, 216, 160)); [d.line((123, 250, 123 + 70 * math.cos(q), 130 + 24 * math.sin(3 * q)), (60, 110, 50), 9) for q in (.6, 1.2, 1.9, 2.5)]
        [d.ellipse((123 + x - q, 270 + y - q, 123 + x + q, 270 + y + q), tuple(int(min(255, z * k)) for z in c)) for x, y, q, k in ((-34, 4, 42, .8), (38, 0, 44, .95), (0, 36, 46, 1.1))]; d.text((16, 352), '2.19', INK, font('sans', 26)); put('seed%d' % i, p, .3)
    for i, t in enumerate(LABELS): p, d, w, h = page('label%d' % i, (214, 204, 172)); f = fit('sans', 17, t, w - 8); d.text(((w - f.getlength(t)) / 2, 0), t, INK, f); put('label%d' % i, p, .3, .2)
    im.save(folder + '/T_Store_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1])
