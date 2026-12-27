"""Everything in the motel office that is written, and its two own surfaces: wall panelling and carpet. SPOT as in signs.py.
python motel_signs.py <folder>
The two pictures of dirt have holes in them (alpha 0 or 255): the game cuts prints out, it does not blend them."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from signs import font as F_
from textures import noise, step, mix, flat, save, scratches, srgb, N
S = 2048
def font(n, s):
    own = {'script': 'freefont/FreeSerifBoldItalic.ttf', 'round': 'crosextra/Carlito-Bold.ttf', 'pen': 'crosextra/Caladea-Italic.ttf', 'type': 'freefont/FreeMonoBold.ttf'}
    return ImageFont.truetype('/usr/share/fonts/truetype/' + own[n], s) if n in own else F_(n, s)
BOX = {'book': (0, 0, 1000, 660), 'plan': (1004, 0, 1504, 380), 'calendar': (1508, 0, 1848, 460), 'face': (1004, 384, 1404, 784), 'tag': (1852, 0, 2044, 240), 'ring': (1408, 464, 1688, 624), 'private': (1408, 628, 1688, 708), 'rates': (1692, 464, 2044, 864), 'back': (0, 664, 500, 1024), 'back2': (504, 664, 1000, 1024), 'back3': (600, 1372, 822, 1532),
       'tileA': (1004, 788, 1304, 1088), 'tileB': (1308, 788, 1608, 1088), 'tileC': (1612, 868, 1912, 1168), 'dirtA': (0, 1536, 512, 2048), 'dirtB': (516, 1536, 1028, 2048), 'office': (1032, 1880, 1544, 2044), 'news': (1032, 1500, 1392, 1876), 'mag1': (1396, 1500, 1636, 1820), 'mag2': (1640, 1500, 1880, 1820), 'card': (1548, 1824, 1808, 1984), 'phone': (1884, 1500, 2044, 1700), 'slip': (1884, 1704, 2044, 1924)}
BOX.update({'city%d' % i: (1408 + 0, 712 + 0, 1688, 784) if i == 0 else (1004 + (i - 1) * 226, 1092, 1004 + (i - 1) * 226 + 222, 1152) for i in range(3)})
BOX.update({'city3': (1916, 868, 2044, 908), 'city4': (1916, 912, 2044, 952)})
BOX.update({'no%d' % (i + 1): (1004 + (i % 8) * 76, 1172 + (i // 8) * 52, 1004 + (i % 8) * 76 + 72, 1172 + (i // 8) * 52 + 48) for i in range(16)})
BOX.update({'leaf%d' % i: (i * 164, 1028, i * 164 + 160, 1368) for i in range(6)})
BOX.update({'key': (1620, 1172, 1800, 1292), 'wake': (1804, 1172, 2044, 1492), 'towel': (1620, 1296, 1800, 1396)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
CITY = ['NEW YORK', 'CHICAGO', 'DENVER', 'LOS ANGELES', 'HERE']
GUESTS = ['R. Dunmore', 'Alice Pell + 1', 'Farrow, all four', 'J. Okafor', 'Mr. & Mrs. Lisk', 'Wade Tennant', 'Sr. Bernadette', 'C. Holloway', 'Dana Voigt', 'P. Marsh', 'the Farrow boy', 'T. Reyes', 'Lena Strand', 'H. Quill', 'N. Abbot', 'me']

def paint(folder):
    im = Image.new('RGBA', (S, S), (70, 60, 48, 255)); r = np.random.default_rng(31); INK, BLUE, RED = (34, 28, 30), (32, 38, 92), (138, 30, 22)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.18, blur=.5, edge=.25):
        a, b, e, f = BOX[k]; w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float)
        y, x = np.mgrid[0:h, 0:w]; e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 14.); q *= 1 - (age * n + edge * e)[..., None] * np.array([.7, 1., 1.5]); q += np.round(r.normal(0, .8, (h, w, 1))); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c, x0=0): d.text((x0 + (w - d.textlength(t, f)) / 2, y), t, c, f)
    # the guest book: everybody came in, nobody went out, two lines are left
    p, d = page('book', (222, 212, 184)); f = font('sans', 20)
    for s in (0, 1):
        x0 = 14 + s * 526; d.rectangle((x0, 22, x0 + 446, 56), outline=(120, 90, 80), width=2); [d.text((x0 + a, 30), t, (110, 60, 50), f) for a, t in ((8, 'NAME'), (238, 'ROOM'), (318, 'IN'), (390, 'OUT'))]
        for j in range(9):
            y = 66 + j * 64; d.line((x0, y + 56, x0 + 446, y + 56), (160, 170, 176), 2); i = s * 9 + j
            if i < 16: g = font('pen', 34); d.text((x0 + 6, y + 14), GUESTS[i], BLUE if i % 4 else INK, g); c = BLUE if i % 4 else INK; d.text((x0 + 250, y + 14), str(i * 5 % 16 + 1) if i < 15 else '-', c, g); d.text((x0 + 312, y + 14), '%d:%02d' % divmod(305 + 19 * i + i * i % 13, 60), c, g)
        [d.line((x0 + x, 22, x0 + x, 640), (186, 120, 104), 2) for x in (230, 310, 384)]
    [d.rectangle((494 - i, 0, 506 + i, 660), None, (190 + 3 * i, 180 + 3 * i, 154 + 3 * i)) for i in range(6, 0, -1)]; put('book', p, .15)
    # the plan by the door: sixteen rooms, fifteen crossed through
    p, d = page('plan', (214, 210, 194)); mid(d, 500, 14, 'IN CASE OF FIRE', font('sans', 34), RED); mid(d, 500, 344, 'YOU ARE HERE', font('sans', 22), RED); d.rectangle((40, 176, 110, 268), outline=INK, width=4); mid(d, 70, 206, 'OFFICE', font('sans', 14), INK, 40); d.ellipse((66, 300, 84, 318), RED); d.line((75, 300, 75, 250), RED, 4)
    for i in range(16):
        a = i % 8; x = 40 + a * 53 if i < 8 else 118 + (a % 8) * 43.4; y = 80 if i < 8 else 176; w = 53 if i < 8 else 43.4; d.rectangle((x, y, x + w, y + (76 if i < 8 else 92)), outline=INK, width=3); mid(d, w, y + 8, str(i + 1), font('sans', 18), INK, x)
        if i != 11: q = r.uniform(-4, 4, 4); d.line((x + 9 + q[0], y + 32, x + w - 8, y + 66 + q[1]), (60, 60, 78), 4); d.line((x + w - 9 + q[2], y + 30, x + 8, y + 68 + q[3]), (60, 60, 78), 4)
    put('plan', p, .25)
    p, d = page('calendar', (222, 214, 194)); d.rectangle((0, 0, 340, 200), (60, 84, 96)); d.polygon([(0, 200), (0, 130), (80, 62), (150, 128), (220, 48), (340, 150), (340, 200)], (196, 204, 208)); [d.polygon([(x, 200), (x + 14, 140 + x % 23), (x + 28, 200)], (28, 44, 40)) for x in range(6, 330, 26)]; mid(d, 340, 208, 'DECEMBER', font('serif', 34), RED)
    for i in range(31):
        x, y = 14 + ((i + 1) % 7) * 45, 254 + ((i + 1) // 7) * 40; d.rectangle((x, y, x + 44, y + 39), outline=(150, 140, 126)); d.text((x + 5, y + 3), str(i + 1), INK, font('sans', 17))
        if i < 19: d.line((x + 8, y + 34, x + 38, y + 8), BLUE, 3)
    put('calendar', p)
    p, d = page('face', (228, 222, 204))
    for m in range(60): a = m * np.pi / 30; q = 176 if m % 5 else 158; d.line([200 + q * np.sin(a), 200 - q * np.cos(a), 200 + 188 * np.sin(a), 200 - 188 * np.cos(a)], INK, 3 if m % 5 else 9)
    for m in range(1, 13): a = m * np.pi / 6; g = font('round', 50); t = str(m); d.text((200 + 130 * np.sin(a) - d.textlength(t, g) / 2, 200 - 130 * np.cos(a) - 30), t, INK, g)
    put('face', p, .3, edge=0)
    p, d = page('tag', (124, 34, 22)); d.rectangle((0, 0, 192, 240), (128, 36, 24)); mid(d, 192, 34, '12', font('round', 116), (232, 214, 180)); mid(d, 192, 150, 'HOLLOW PINE', font('round', 26), (232, 214, 180)); mid(d, 192, 178, 'MOTEL', font('round', 26), (232, 214, 180)); put('tag', p, .15, edge=0)
    p, d = page('ring', (218, 208, 180)); mid(d, 280, 16, 'RING BELL', font('round', 50), RED); mid(d, 280, 70, 'we are just', font('script', 36), INK); mid(d, 280, 106, 'in the back', font('script', 36), INK); put('ring', p)
    p, d = page('private', (30, 26, 24)); mid(d, 280, 14, 'PRIVATE', font('sans', 50), (206, 194, 160)); put('private', p, .2)
    p, d = page('rates', (40, 52, 46)); d.rectangle((10, 10, 341, 389), outline=(190, 176, 134), width=4); mid(d, 352, 26, 'ROOMS', font('serif', 56), (212, 200, 162))
    for j, (a, b) in enumerate((('Single', '79.'), ('Double', '94.'), ('Weekly', 'ask'), ('Ice', 'free'), ('Extra towel', 'free'))): y = 110 + j * 44; d.text((32, y), a, (212, 200, 162), font('serif', 30)); d.text((318 - d.textlength(b, font('serif', 30)), y), b, (212, 200, 162), font('serif', 30))
    mid(d, 352, 340, 'check out by eleven', font('script', 28), (212, 200, 162)); put('rates', p, .3)
    # the backs of the pictures
    for k, t, q in (('back', 'the lake, 1961', (-1, 1)), ('back2', 'all of us, first winter', (1, -1)), ('back3', 'road, before', (1, -1))):
        p = Image.new('RGB', (496, 360)); d = ImageDraw.Draw(p); w, h = p.size; z = 42; d.rectangle((0, 0, w, h), (206, 180, 132)); d.rectangle((z, z, w - z, h - z), (170, 134, 90)); [d.line(q_, (92, 66, 42), 4) for q_ in ((0, 0, z, z), (w, 0, w - z, z), (0, h, z, h - z), (w, h, w - z, h - z))]; d.rectangle((z, z, w - z, h - z), outline=(104, 76, 48), width=3)       # raw stretcher, brown paper glued on
        [d.line((int(r.integers(60, w - 60)), int(r.integers(60, h - 60)), int(r.integers(60, w - 60)), int(r.integers(60, h - 60))), (146, 112, 74), 2) for _ in range(6)]; [d.ellipse((x - 4, y - 4, x + 4, y + 4), (70, 60, 52)) for x in range(24, w, 60) for y in (21, h - 21)]
        a = q[0]; X = (lambda x: x) if a > 0 else (lambda x: w - x); d.polygon([(X(z), z), (X(z + 118), z), (X(z + 84), z + 30), (X(z + 62), z + 24), (X(z + 34), z + 66), (X(z), z + 92)], (52, 44, 38)); d.polygon([(X(z + 118), z), (X(z + 84), z + 30), (X(z + 112), z + 44)], (214, 190, 146))       # a corner has torn
        d.text((66, h - 108), t, (44, 36, 40), font('pen', 44)); x = w - 190 if a > 0 else 70; d.rectangle((x, 62, x + 120, 122), (222, 210, 178)); d.text((x + 12, 76), 'FRAMED', INK, font('type', 24)); put(k, p.resize((BOX[k][2] - BOX[k][0], BOX[k][3] - BOX[k][1]), 1), .22)
    # ceiling tiles that got wet
    base = np.asarray(Image.open(folder + '/T_Acoustic_D.png').convert('RGB').resize((300, 300), 1)).astype(float)
    for k, sd, cx, cy, q in (('tileA', 5, .35, .4, .30), ('tileB', 6, .9, .7, .52), ('tileC', 7, .5, .55, .40)):
        y, x = np.mgrid[0:300, 0:300] / 300.; n = noise(sd, .4, 512)[:300, :300]; e = np.hypot(x - cx, y - cy) + .10 * n; c = base.copy(); full = 1 - step(q - .01, q + .012, e)
        for j, rr in enumerate((q, q * .8, q * .55)): ring = np.exp(-((e - rr) / .012) ** 2) * (.75 - .15 * j); c *= (1 - ring[..., None] * np.array([.45, .66, .86]))
        c *= (1 - full[..., None] * np.array([.18, .32, .52]) * (.8 + .3 * noise(sd + 9, .2, 512)[:300, :300, None])); im.paste(Image.fromarray(np.clip(c * .93, 0, 255).astype(np.uint8)), BOX[k][:2])
    # dirt that is carried in: a few crumbs; the worn way itself is in the colour of the floor (motel.worn)
    for k, sd, col in (('dirtA', 41, (.045, .034, .024)), ('dirtB', 42, (.05, .042, .034))):
        y, x = np.mgrid[0:512, 0:512] / 256. - 1; g = np.exp(-(x / .52) ** 2 - (y / .52) ** 2) + .32 * noise(sd, .25, 512); a = (np.random.default_rng(sd).random((512, 512)) < np.clip(g - .35, 0, 1) * .14) | (noise(sd + 5, .018, 512) > 2.0 - .75 * np.clip(g, 0, 1)); a &= np.hypot(x, y) < .97
        c = srgb(flat(col, 512) * (1 + .3 * noise(sd + 1, .05, 512))[..., None]) * 255; im.paste(Image.fromarray(np.dstack([c, a * 255.]).clip(0, 255).astype(np.uint8), 'RGBA'), BOX[k][:2])
    # on the glass of the front door, to be read from outside
    a, b, e, f = BOX['office']; p = Image.new('RGBA', (e - a, f - b), (0, 0, 0, 0)); d = ImageDraw.Draw(p); mid(d, 512, 6, 'OFFICE', font('serif', 112), (196, 162, 84, 255)); mid(d, 512, 118, 'HOLLOW PINE MOTEL', font('sans', 32), (196, 162, 84, 255)); im.paste(p, (a, b))
    p, d = page('news', (196, 190, 172)); mid(d, 360, 8, 'The County Ledger', font('serif', 40), INK); d.line((8, 58, 352, 58), INK, 3); mid(d, 360, 66, 'ROAD OPEN', font('serif', 54), INK); mid(d, 360, 124, 'UNTIL TONIGHT', font('serif', 44), INK); d.rectangle((14, 184, 230, 330), (110, 106, 98)); d.polygon([(14, 330), (100, 230), (160, 262), (230, 330)], (176, 172, 162)); [d.line((242, 188 + 9 * j, 242 + int(r.integers(80, 106)), 188 + 9 * j), (90, 86, 82), 3) for j in range(20)]; [d.line((14, 340 + 9 * j, 230, 340 + 9 * j), (90, 86, 82), 3) for j in range(4)]; put('news', p)
    for k, c, t, u in (('mag1', (52, 92, 104), 'ANGLER', 'ice, and what is under it'), ('mag2', (150, 92, 36), 'HOMELY', 'supper for a full house')):
        p, d = page(k, c); mid(d, 240, 12, t, font('round', 62), (232, 222, 196)); d.ellipse((40, 110, 200, 260), tuple(int(q * .6) for q in c)); d.rectangle((70, 170, 170, 270), (206, 190, 156)); mid(d, 240, 284, u, font('hand', 20), (232, 222, 196)); put(k, p)
    for k, t in (('card', 'REGISTRATION'), ('key', 'KEY OUT')): p, d = page(k, (214, 204, 172) if k == 'card' else (188, 150, 100)); w, h = p.size; mid(d, w, 8, t, font('sans', 26 if k == 'card' else 30), RED); [d.line((14, 60 + 24 * j, w - 14, 60 + 24 * j), (140, 130, 112), 2) for j in range((h - 60) // 24)]; put(k, p)
    p, d = page('phone', (30, 30, 30)); [(d.rounded_rectangle((14 + 48 * (i % 3), 12 + 46 * (i // 3), 50 + 48 * (i % 3), 48 + 46 * (i // 3)), 6, (206, 200, 184)), mid(d, 36, 16 + 46 * (i // 3), '123456789*0#'[i], font('sans', 24), INK, 14 + 48 * (i % 3))) for i in range(12)]; put('phone', p, .1, edge=0)
    p, d = page('slip', (222, 216, 196)); [d.text((12, 18 + 40 * j), t, BLUE, font('pen', 30)) for j, t in enumerate(('6 towels', '6 glasses', 'heat on', 'in 12'))]; put('slip', p)
    p, d = page('wake', (212, 206, 186)); mid(d, 240, 14, 'WAKE-UP CALLS', font('sans', 28), INK); [d.line((12, 62 + 30 * j, 228, 62 + 30 * j), (150, 150, 146), 2) for j in range(9)]; [d.text((20, 60 + 30 * j), 'Room %d' % n, BLUE, font('pen', 25)) for j, n in enumerate((1, 2, 3, 4, 5, 6, 7, 8))]; [d.text((150, 60 + 30 * j), 'none', BLUE, font('pen', 25)) for j in range(8)]; put('wake', p)
    p, d = page('towel', (190, 182, 160)); mid(d, 180, 28, 'HOLLOW PINE', font('round', 30), RED); put('towel', p, .1)
    for i, c in enumerate(CITY): p, d = page('city%d' % i, (188, 158, 92)); w, h = p.size; q = 13; g = font('sans', q); g = next(font('sans', z) for z in range(60, 8, -1) if d.textlength(c, font('sans', z)) < w * .86 and z < h * .72); mid(d, w, (h - g.size * 1.15) / 2, c, g, (36, 26, 16)); put('city%d' % i, p, .3, edge=.1)
    for i in range(16): p, d = page('no%d' % (i + 1), (196, 166, 98)); mid(d, 72, 3, str(i + 1), font('sans', 36), (30, 22, 14)); put('no%d' % (i + 1), p, .25, edge=.1)
    A = [('STONE MILL', 'see it turn', (44, 84, 78)), ('BLACK LAKE', 'boats by the hour', (36, 58, 104)), ('ECHO CAVE', 'it answers', (74, 48, 84)), ('FOX RIDGE', 'chair lift', (120, 62, 28)), ('DOLL HOUSE', 'over 900', (128, 48, 66)), ('SUGAR BUSH', 'pancakes', (108, 84, 32))]
    for i, (t, u, c) in enumerate(A):
        p, d = page('leaf%d' % i, c); d.rectangle((0, 0, 160, 62), (224, 214, 186)); g = font('round', 28 if len(t) < 11 else 26); mid(d, 160, 16, t, g, c); l = tuple(min(255, int(q * 1.7)) for q in c); k = tuple(int(q * .5) for q in c)
        if i == 0: d.rectangle((50, 130, 130, 250), l); d.polygon([(40, 134), (90, 84), (140, 134)], k); d.ellipse((14, 180, 84, 250), outline=k, width=8); [d.line((49, 215, 49 + 32 * np.cos(a), 215 + 32 * np.sin(a)), k, 5) for a in np.arange(0, 6.3, .785)]
        elif i == 1: d.rectangle((0, 180, 160, 290), k); d.polygon([(30, 200), (130, 200), (112, 222), (48, 222)], l); d.line((80, 200, 80, 100), l, 4); d.polygon([(84, 104), (84, 186), (126, 186)], (224, 214, 186))
        elif i == 2: d.ellipse((20, 100, 140, 290), k); d.ellipse((46, 140, 114, 290), (8, 6, 10))
        elif i == 3: d.polygon([(0, 280), (70, 110), (160, 280)], k); d.line((0, 150, 160, 90), l, 4); [(d.line((x, 144 - x * .36, x, 172 - x * .36), l, 3), d.rectangle((x - 10, 172 - x * .36, x + 10, 184 - x * .36), l)) for x in (40, 110)]
        elif i == 4: [(d.ellipse((x - 20, 120, x + 20, 164), (222, 196, 170)), d.polygon([(x - 28, 270), (x, 160), (x + 28, 270)], l), d.ellipse((x - 11, 136, x - 5, 144), INK), d.ellipse((x + 5, 136, x + 11, 144), INK)) for x in (44, 116)]
        else: [d.ellipse((30, y, 130, y + 34), (206, 150, 70), outline=k, width=3) for y in range(230, 130, -18)]; d.rectangle((66, 128, 96, 144), (236, 220, 140))
        mid(d, 160, 302, u, font('hand', 22), (230, 220, 196)); put('leaf%d' % i, p, .12)
    a = np.asarray(im).copy(); a[..., :3] &= 252; im = Image.fromarray(a, 'RGBA'); im.save(folder + '/T_Motel_D.png', optimize=True); return im      # 64 steps a colour: a third smaller, nobody sees it

def panel(f):       # 122 cm: one sheet of printed wall panelling, grooves at uneven distances, grain upright
    x = (np.arange(N) + .5) / N * 122; g = np.array([0, 9.5, 24, 40.7, 49, 66, 81.3, 94, 112]); d = np.abs((x[:, None] - g[None] + 61) % 122 - 61).min(1); i = np.searchsorted(g, x, 'right') % 9; r = np.random.default_rng(301); tone = r.uniform(.80, 1.14, 9)[i]
    w = noise(302, .6, stretch=(2.2, .28)); xx = np.arange(N)[None, :] / N; ring = np.sin(2 * np.pi * (xx * 19 + r.uniform(0, 1, 9)[i][None] + .8 * w)); fib = noise(303, .4, stretch=(20, .05), rough=.4); gr = np.ones((N, 1)) * (1 - step(.18, .42, d))[None]; edge = np.ones((N, 1)) * np.exp(-((d - .55) / .2) ** 2)[None]; wear = step(.55, 1.5, noise(304, .3)); s = scratches(305, 60)
    c = mix(flat([.15, .084, .046]), flat([.285, .178, .100]), np.clip(.5 + .24 * ring + .26 * fib, 0, 1)) * tone[None, :, None]; c = mix(c, flat([.27, .18, .105]), .16 * wear + .22 * edge + .25 * s); c = mix(c, flat([.012, .007, .005]), gr * .92); save(f, 'Motelpanel', c, -5 * gr + .4 * fib - .4 * s, .6, np.clip(.36 + .07 * fib + .16 * wear + .3 * gr, 0, 1), 0, 1 - .5 * gr)
def carpet(f):      # 120 cm of printed loop carpet: pointed ovals in four browns, eight to a sheet
    y, x = np.mgrid[0:N, 0:N] / N * 2 * np.pi; j = .10 * noise(311, .02) + .05 * noise(312, .006); a = np.cos(4 * x) + np.cos(3 * y) * 1.0; b = np.cos(4 * x) - np.cos(3 * y); t = a + j; c = flat([.050, .026, .016])
    for lo, col in ((.18, [.27, .155, .052]), (.42, [.185, .046, .018]), (1.15, [.075, .070, .030]), (1.62, [.30, .19, .075])): c = mix(c, flat(col), step(lo - .02, lo + .02, t))
    u = -a + j
    for lo, col in ((.18, [.21, .115, .042]), (.40, [.080, .038, .020]), (1.10, [.20, .055, .022]), (1.62, [.05, .026, .016])): c = mix(c, flat(col), step(lo - .02, lo + .02, u))
    loop = np.sin(np.arange(N) / N * 2 * np.pi * 170)[None] * np.sin(np.arange(N) / N * 2 * np.pi * 150)[:, None]; dirt = step(0, 1.5, noise(313, .3)); lint = step(1.2, 1.5, noise(314, .006))
    c = c * (.86 + .20 * loop + .16 * noise(315, .01))[..., None]; c = c * .85; c = c.mean((0, 1), keepdims=True) + .72 * (c - c.mean((0, 1), keepdims=True)); c = c + (c.mean(2, keepdims=True) * np.array([1.25, .95, .72]) - c) * .30; c = mix(c, flat([.05, .040, .030]), .5 * dirt); c = mix(c, flat([.24, .20, .15]), .3 * lint); save(f, 'Motelcarpet', c, 1.6 * loop + 1.2 * noise(316, .012), .7, .95, 0, .72 + .24 * loop.clip(-1, 1))
def light_relief(f):      # the loops of the carpet do not need a big picture: half the size, a quarter of the megabytes
    q = f + '/T_Motelcarpet_N.png'; Image.open(q).convert('RGB').resize((512, 512), 4).save(q)
if __name__ == '__main__': paint(sys.argv[1]); panel(sys.argv[1]); carpet(sys.argv[1]); light_relief(sys.argv[1])
