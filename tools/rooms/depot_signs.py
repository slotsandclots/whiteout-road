"""Everything in the bus depot that is written, and its floor: poured terrazzo. SPOT as in signs.py.
python depot_signs.py <folder>
What is cut out (gold letters on glass, dirt) has alpha 0 or 255: the game cuts prints out, it does not blend them."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font as F_
from motel_signs import font
from textures import noise, step, mix, flat, save, scratches, srgb, grid, N
S = 2048
BOX = {'clock': (0, 0, 640, 640), 'board': (644, 0, 1644, 520), 'dirtA': (0, 1536, 512, 2048), 'dirtB': (516, 1536, 1028, 2048), 'glass': (1032, 1880, 1544, 2044), 'staff': (1548, 1960, 1868, 2044), 'tickets': (644, 524, 1244, 640), 'buses': (1248, 524, 1644, 640),
       'poster1': (0, 644, 360, 1164), 'poster2': (364, 644, 724, 1164), 'poster3': (728, 644, 1088, 1164), 'times': (1092, 644, 1492, 1244), 'back5': (1496, 644, 1776, 824), 'phone': (1648, 0, 1908, 260), 'rules': (1496, 828, 1776, 1188), 'lost': (1780, 644, 2044, 1004), 'ticket': (1648, 264, 1908, 384), 'wicket1': (1648, 388, 1768, 468), 'wicket2': (1772, 388, 1892, 468), 'nosmoke': (1032, 1700, 1432, 1800), 'dial': (1912, 0, 2044, 132), 'plate': (1912, 136, 2044, 256), 'news': (1436, 1500, 1736, 1876), 'pay': (1740, 1500, 2040, 1700), 'roll': (1740, 1704, 2040, 1764)}
BOX.update({'loc%d' % (i + 1): (1032 + (i % 9) * 68, 1500 + (i // 9) * 52, 1032 + (i % 9) * 68 + 64, 1500 + (i // 9) * 52 + 48) for i in range(18) if (i % 9) < 5}); BOX.update({'loc%d' % (i + 1): (1032 + ((i * 1) % 9 - 5) * 68, 1604 + (i // 9) * 48, 1032 + ((i * 1) % 9 - 5) * 68 + 64, 1604 + (i // 9) * 48 + 46) for i in range(18) if (i % 9) >= 5})
BOX.update({'tag%d' % i: ((i % 5) * 206, 1168 + (i // 5) * 122, (i % 5) * 206 + 202, 1168 + (i // 5) * 122 + 118) for i in range(10)}); BOX.update({'sticker%d' % i: (1096 + i * 150, 1250, 1096 + i * 150 + 146, 1396) for i in range(5)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
PEOPLE = ['M. Oakes', 'the Lindens', 'Vera Stroud', 'Cpl. Hatch', 'Joan & Pip', 'E. Marlow', 'Mrs. Teague', 'O. Brandt', 'Pip', 'R. Sayer']
BOARD = [('TIME', 'TO', 'GATE', ''), ('4:15', 'WHITELAW', '1', 'DELAYED'), ('5:40', 'FAIR HAV N', '2', 'DELAYED'), ('6:05', 'COLD SPR  G', '1', 'DELAYED'), ('7:30', 'BIRCH VAL EY', '3', 'DELAYED'), ('9:10', 'STA   Y', '2', 'DELAYED'), ('    ', '     W     A  I T', '', '')]

def paint(folder):
    im = Image.new('RGBA', (S, S), (70, 60, 48, 255)); r = np.random.default_rng(51); INK, BLUE, RED, GOLD = (34, 28, 30), (32, 38, 92), (138, 30, 22), (206, 170, 92)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.18, blur=.5, edge=.25):
        a, b, e, f = BOX[k]; w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float)
        y, x = np.mgrid[0:h, 0:w]; e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 14.); q *= 1 - (age * n + edge * e)[..., None] * np.array([.7, 1., 1.5]); q += np.round(r.normal(0, .8, (h, w, 1))); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c, x0=0): d.text((x0 + (w - d.textlength(t, f)) / 2, y), t, c, f)
    p, d = page('clock', (222, 214, 190))
    for m in range(60): a = m * np.pi / 30; q = 280 if m % 5 else 252; d.line([320 + q * np.sin(a), 320 - q * np.cos(a), 320 + 302 * np.sin(a), 320 - 302 * np.cos(a)], INK, 4 if m % 5 else 15)
    for m in range(1, 13): a = m * np.pi / 6; g = font('round', 84); t = str(m); d.text((320 + 208 * np.sin(a) - d.textlength(t, g) / 2, 320 - 208 * np.cos(a) - 50), t, INK, g)
    mid(d, 640, 400, 'BIRCH VALLEY LINES', font('sans', 20), RED); put('clock', p, .3, edge=0)
    # white letters pushed into a grooved board; many have dropped out
    p, d = page('board', (17, 18, 20)); [d.line((0, y, 1000, y), (7, 8, 9), 3) for y in range(6, 520, 13)]; f = font('sans', 44); mid(d, 1000, 10, 'DEPARTURES', font('sans', 60), (216, 210, 190))
    for j, (a, b, c, e) in enumerate(BOARD):
        y = 84 + j * 60
        for t, x, col in ((a, 30, 26), (b, 190, 33), (c, 664, 33), (e, 740, 34)):
            for i, ch in enumerate(t):
                w = d.textlength(ch, f); tilt = r.normal(0, 1.2) if r.random() > .08 else r.choice([-14, 11]); q = Image.new('RGBA', (60, 60), (0, 0, 0, 0)); ImageDraw.Draw(q).text((30 - w / 2, 4), ch, (218, 212, 194, 255), f); q = q.rotate(tilt, 3); p.paste(q, (int(x + i * col - 14), int(y + r.normal(0, 1.2))), q)
    put('board', p, .15)
    for k, sd, col in (('dirtA', 61, (.05, .042, .034)), ('dirtB', 62, (.035, .031, .028))):
        y, x = np.mgrid[0:512, 0:512] / 256. - 1; g = np.exp(-(x / .52) ** 2 - (y / .52) ** 2) + .32 * noise(sd, .25, 512); a = (np.random.default_rng(sd).random((512, 512)) < np.clip(g - .4, 0, 1) * .4) | (noise(sd + 5, .018, 512) > 1.3 - .7 * np.clip(g, 0, 1)); a &= np.hypot(x, y) < .97
        c = srgb(flat(col, 512) * (1 + .3 * noise(sd + 1, .05, 512))[..., None]) * 255; im.paste(Image.fromarray(np.dstack([c, a * 255.]).clip(0, 255).astype(np.uint8), 'RGBA'), BOX[k][:2])
    for k, t, u in (('glass', 'BUS DEPOT', 'BIRCH VALLEY LINES'), ('staff', 'STAFF', '')):
        a, b, e, f = BOX[k]; p = Image.new('RGBA', (e - a, f - b), (0, 0, 0, 0)); d = ImageDraw.Draw(p); w = e - a
        if u: mid(d, w, 8, t, font('serif', 82), (*GOLD, 255)); mid(d, w, 112, u, font('sans', 34), (*GOLD, 255))
        else: mid(d, w, 0, t, font('sans', 74), (22, 20, 20, 255))
        im.paste(p, (a, b))
    p, d = page('tickets', (26, 44, 40)); d.rectangle((8, 8, 591, 107), outline=GOLD, width=4); mid(d, 600, 10, 'T I C K E T S', font('serif', 84), GOLD); put('tickets', p, .2)
    p, d = page('buses', (26, 44, 40)); d.rectangle((8, 8, 387, 107), outline=GOLD, width=4); mid(d, 396, 28, 'TO ALL BUSES', font('serif', 48), GOLD); put('buses', p, .2)
    for k, t, u, sky, hill in (('poster1', 'THE LAKES', 'an hour from here', (196, 168, 112), (52, 92, 104)), ('poster2', 'THE COAST', 'go and see it once', (132, 160, 160), (170, 112, 62)), ('poster3', 'HOME', 'any day of the week', (54, 62, 88), (28, 34, 50))):
        p, d = page(k, (214, 204, 176)); d.rectangle((16, 16, 343, 420), sky); d.ellipse((230, 50, 300, 120), (232, 214, 160))
        if k == 'poster1': d.polygon([(16, 300), (110, 150), (190, 270), (260, 180), (343, 290), (343, 420), (16, 420)], hill); d.rectangle((16, 330, 343, 420), (92, 140, 146)); d.polygon([(120, 370), (220, 370), (204, 388), (136, 388)], RED)
        elif k == 'poster2': d.rectangle((16, 290, 343, 420), (60, 104, 116)); d.polygon([(16, 420), (16, 250), (130, 300), (200, 420)], hill); d.rectangle((62, 160, 92, 262), (226, 218, 196)); d.rectangle((56, 146, 98, 164), RED)
        else: d.polygon([(16, 420), (16, 330), (343, 300), (343, 420)], (186, 192, 204)); d.polygon([(110, 330), (110, 240), (180, 190), (250, 240), (250, 330)], hill); d.rectangle((150, 262, 178, 292), (240, 190, 92)); d.rectangle((196, 262, 224, 292), (240, 190, 92))
        mid(d, 360, 428, t, font('round', 60 if len(t) > 5 else 66), RED); mid(d, 360, 486, u, font('script', 26), INK); put(k, p, .35, .8)
    p, d = page('times', (216, 208, 186)); mid(d, 400, 14, 'TIME TABLE', font('serif', 48), INK); mid(d, 400, 68, 'winter', font('script', 30), RED); [d.line((x, 110, x, 580), (120, 110, 100), 2) for x in (20, 170, 246, 322, 384)]
    for j in range(16): y = 112 + 29 * j; d.line((20, y, 384, y), (150, 140, 126), 1); d.text((26, y + 3), ['Whitelaw', 'Fair Haven', 'Cold Spring', 'Birch Valley', 'Stanley', 'Upper Mill', 'Hale', 'Orrin'][j % 8], INK, font('thin', 21)); [d.text((x, y + 4), '%d:%02d' % (r.integers(5, 12), 5 * r.integers(0, 12)), INK, font('mono', 18)) for x in (178, 254, 328)]
    d.line((26, 580, 384, 114), (150, 34, 26), 7); d.line((26, 114, 384, 580), (150, 34, 26), 7); put('times', p, .3)
    p, d = page('back5', (222, 214, 190)); mid(d, 280, 26, 'BACK IN', font('round', 60), RED); mid(d, 280, 84, '5 MINUTES', font('round', 60), RED); mid(d, 280, 146, 'wait here please', font('pen', 26), BLUE); put('back5', p)
    p, d = page('phone', (34, 34, 36)); [(d.rounded_rectangle((44 + 60 * (i % 3), 16 + 58 * (i // 3), 92 + 60 * (i % 3), 62 + 58 * (i // 3)), 7, (190, 190, 184)), mid(d, 48, 22 + 58 * (i // 3), '123456789*0#'[i], font('sans', 28), INK, 44 + 60 * (i % 3))) for i in range(12)]; put('phone', p, .1, edge=0)
    p, d = page('pay', (30, 56, 84)); mid(d, 300, 14, 'TELEPHONE', font('sans', 42), (220, 214, 196)); [d.text((22, 74 + 28 * j), t, (220, 214, 196), font('sans', 20)) for j, t in enumerate(('Lift receiver', 'Wait for tone', 'Two coins', 'Somebody will answer'))]; put('pay', p)
    p, d = page('rules', (212, 204, 180)); mid(d, 280, 16, 'LUGGAGE', font('sans', 44), RED); [mid(d, 280, 84 + 40 * j, t, font('serif', 27), INK) for j, t in enumerate(('One piece each.', 'Stand it in line.', 'Put your name on it.', 'It goes first.', '', 'You go after.'))]; put('rules', p, .25)
    p, d = page('lost', (206, 196, 160)); mid(d, 264, 16, 'FOUND', font('round', 66), INK); [d.text((22, 96 + 38 * j), t, BLUE, font('pen', 30)) for j, t in enumerate(('1 glove, left', '1 glove, left', '1 shoe, child', 'keys (11)', '1 glove, left', 'reading glasses'))]; put('lost', p)
    p, d = page('ticket', (196, 150, 96)); d.rectangle((6, 6, 253, 113), outline=RED, width=3); mid(d, 260, 12, 'ONE WAY', font('sans', 38), INK); mid(d, 260, 58, 'to: HOME', font('type', 32), INK); mid(d, 260, 92, 'not refundable', font('sans', 14), RED); put('ticket', p, .15)
    p, d = page('roll', (196, 150, 96)); [(d.rectangle((3 + 100 * i, 3, 96 + 100 * i, 56), outline=RED, width=2), mid(d, 94, 8, 'ONE WAY', font('sans', 17), INK, 3 + 100 * i), mid(d, 94, 30, '0041%d' % (6 + i), font('type', 20), INK, 3 + 100 * i)) for i in range(3)]; put('roll', p, .1, edge=0)
    for k, t in (('wicket1', '1'), ('wicket2', '2')): p, d = page(k, (188, 150, 78)); mid(d, 120, 0, t, font('serif', 70), INK); put(k, p)
    p, d = page('nosmoke', (206, 198, 176)); d.rectangle((6, 6, 393, 93), outline=RED, width=5); mid(d, 400, 18, 'NO SLEEPING', font('sans', 54), RED); put('nosmoke', p, .3)
    p, d = page('dial', (200, 196, 180)); [d.line((66 + 42 * np.cos(a), 66 + 42 * np.sin(a), 66 + 56 * np.cos(a), 66 + 56 * np.sin(a)), INK, 4) for a in np.linspace(2.4, 7, 9)]; d.line((66, 66, 30, 90), RED, 5); put('dial', p, edge=0)
    p, d = page('plate', (150, 140, 116)); mid(d, 132, 20, 'COIN', font('sans', 34), INK); mid(d, 132, 62, 'RETURN', font('sans', 28), INK); put('plate', p)
    p, d = page('news', (196, 190, 172)); mid(d, 300, 6, 'The County Ledger', font('serif', 34), INK); d.line((8, 50, 292, 50), INK, 3); mid(d, 300, 56, 'EVERY BUS', font('serif', 48), INK); mid(d, 300, 112, 'IS LATE', font('serif', 54), INK); d.rectangle((14, 178, 190, 300), (110, 106, 98)); d.rounded_rectangle((36, 216, 168, 272), 8, (170, 166, 156)); [d.rectangle((44 + 20 * i, 224, 58 + 20 * i, 242), (40, 40, 42)) for i in range(6)]; [d.line((200, 182 + 9 * j, 200 + int(r.integers(66, 88)), 182 + 9 * j), (90, 86, 82), 3) for j in range(20)]; [d.line((14, 312 + 9 * j, 190, 312 + 9 * j), (90, 86, 82), 3) for j in range(6)]; put('news', p)
    for i in range(18): p, d = page('loc%d' % (i + 1), (186, 156, 90)); mid(d, 64, 1, str(i + 1), font('sans', 36), INK); put('loc%d' % (i + 1), p, .2, edge=.1)
    for i, n in enumerate(PEOPLE):
        p, d = page('tag%d' % i, (206, 188, 144)); w, h = p.size; d.ellipse((8, h / 2 - 9, 26, h / 2 + 9), (60, 50, 44)); d.text((36, 12), 'NAME', RED, font('sans', 13)); d.text((36, 26), n, BLUE if i % 3 else INK, font('pen', 32)); d.text((36, 66), 'TO', RED, font('sans', 13)); d.text((36, 78), 'home' if i != 8 else 'with Joan', BLUE if i % 3 else INK, font('pen', 28)); put('tag%d' % i, p, .3)
    for i, (t, c) in enumerate((('LAKES', (44, 92, 104)), ('COAST', (150, 92, 36)), ('CAPITOL', (110, 30, 30)), ('FAIR HAVEN', (44, 84, 56)), ('1958', (70, 58, 96)))): p, d = page('sticker%d' % i, c); d.rectangle((8, 8, 137, 137), outline=(214, 204, 172), width=4); mid(d, 146, 54, t, font('round', 32 if len(t) < 8 else 24), (214, 204, 172)); d.ellipse((58, 18, 88, 48), (214, 204, 172)); d.polygon([(30, 124), (73, 92), (116, 124)], (214, 204, 172)); put('sticker%d' % i, p, .3)
    a = np.asarray(im).copy(); a[..., :3] &= 252; im = Image.fromarray(a, 'RGBA'); im.save(folder + '/T_Depot_D.png', optimize=True); return im      # 64 steps a colour: a third smaller, nobody sees it

def terrazzo(f):    # 200 cm: four fields of marble chips in cement, brass strips between them, polished by feet
    r = np.random.default_rng(401); im = Image.new('RGB', (N, N), (150, 142, 122)); d = ImageDraw.Draw(im); pal = [(196, 188, 168), (178, 170, 150), (120, 108, 90), (84, 92, 80), (150, 104, 78), (212, 206, 190), (62, 58, 54)]
    for i in range(15000):
        x, y = r.uniform(0, N, 2); s = r.uniform(1.2, 5.4) * (1 if i % 3 else .6); q = r.uniform(0, 6.28); k = int(r.integers(4, 7)); P = [(s * r.uniform(.65, 1.15) * np.cos(q + 6.28 * j / k), s * r.uniform(.65, 1.15) * np.sin(q + 6.28 * j / k)) for j in range(k)]; c = pal[int(r.choice(7, p=[.26, .22, .14, .10, .08, .12, .08]))]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -9 < x + ox < N + 9 and -9 < y + oy < N + 9: d.polygon([(x + ox + a, y + oy + b) for a, b in P], c)
    c = (np.asarray(im) / 255.) ** 2.2; g, i, j = grid(N, 2); c = c * np.where((i + j) % 2 == 0, 1.0, .62)[..., None]; strip = 1 - step(1.0, 1.9, g); dirt = step(0, 1.5, noise(402, .35)); wax = step(.2, 1.3, noise(403, .5)); s = scratches(404, 220); cr = (1 - step(0, .006, np.abs(noise(405, .6, rough=1.3)))) * step(.4, 1, noise(406, .4))
    c = c * .62; c = mix(c, flat([.06, .052, .042]), .45 * dirt); c = mix(c, flat([.30, .20, .08]), strip); c = mix(c, flat([.03, .028, .024]), np.clip(.6 * np.exp(-((g - 3.2) / 1.4) ** 2) + .8 * cr, 0, 1)); save(f, 'Depotfloor', c, -.5 * s - 2 * cr, .35, np.clip(.26 + .28 * dirt + .12 * wax + .2 * s - .02 * strip, .06, 1), .9 * strip, 1)
if __name__ == '__main__': paint(sys.argv[1]); terrazzo(sys.argv[1])
