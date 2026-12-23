"""Everything in the garage that is written or painted: the name on the wall, the tool board with its outlines, the job board, stains and boot
prints. SPOT as in signs.py. The game cuts these pictures out hard (no half-clear pixels), so every edge here is either there or not.
python garage_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from signs import font
S = 2048
BOX = {'peg': (0, 0, 1000, 420), 'name': (0, 424, 1280, 744), 'jobs': (1004, 0, 1504, 420), 'calendar': (1508, 0, 1808, 420), 'keys': (1812, 0, 2048, 300), 'plate': (1812, 304, 2048, 420), 'office': (1284, 424, 1684, 544), 'rates': (1284, 548, 1684, 948),
       'stain1': (0, 748, 500, 1248), 'stain2': (504, 748, 1000, 1248), 'melt': (0, 1252, 1200, 1762), 'foot': (1004, 952, 1104, 1182), 'drum': (1108, 952, 1508, 1248), 'track': (1204, 1252, 2044, 1352), 'line': (1204, 1356, 2044, 1396),
       'oil': (1688, 424, 1988, 724), 'warn': (1688, 728, 2044, 948), 'order': (1512, 952, 1812, 1248), 'belt': (1816, 952, 2044, 1248), 'slip': (1204, 1400, 1404, 1700), 'photo': (1408, 1400, 1808, 1700), 'exit': (1812, 1400, 2044, 1500), 'drawer': (1812, 1504, 2044, 1560), 'can': (1812, 1564, 2044, 1700), 'grime': (0, 1766, 1200, 1896), 'radio': (1204, 1704, 1604, 1864), 'map': (1608, 1704, 2044, 2044)}
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}

# ---- hand tools, flat outlines in centimetres round their own middle: [(points, surface, colour, thickness)]
STEEL, RED, BLACK, HICKORY, YELLOW = ('Steel', (.8, .8, .8)), ('Plain', (.30, .03, .02)), ('Plain', (.03, .03, .032)), ('Pine', (.75, .52, .30)), ('Plain', (.55, .38, .04))
def disc(x, z, r, n=14): return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def rect(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def spanner(l, w): h = l / 2; J = [(-1, -.6), (-1.35, .7), (-1.0, 1.9), (-.5, 2.1), (-.5, 1.0), (.5, .9), (.5, 2.0), (1.0, 1.8), (1.35, .6), (1, -.6)]; return [(rect(-w / 2, -h + w, w / 2, h - w * 1.4), *STEEL, .7), ([(x * w, h - 1.9 * w + z * w) for x, z in J], *STEEL, 1.0), (disc(0, -h + w, w * 1.05), *STEEL, 1.0)]
def shifter(l): return spanner(l, l * .085)[:2] + [(disc(0, -l / 2 + l * .05, l * .06), *STEEL, 1.0), (rect(-l * .09, l * .3, -l * .05, l * .38), *BLACK, 1.5)]
def driver(l, col): return [(rect(-.35, -l * .1, .35, l * .5), *STEEL, .7), ([(-1.5, -l * .5), (1.5, -l * .5), (1.7, -l * .3), (1.3, -l * .13), (-1.3, -l * .13), (-1.7, -l * .3)], *col, 2.6)]
def hammer(l): return [([(-1.1, -l / 2), (1.1, -l / 2), (1.3, -l * .2), (.8, l * .36), (-.8, l * .36), (-1.3, -l * .2)], *HICKORY, 2.0), ([(-4.2, l * .34), (1.6, l * .34), (2.6, l * .37), (5.6, l * .40), (5.4, l * .45), (1.6, l * .47), (-3.4, l * .47), (-4.2, l * .46)], *STEEL, 2.6)]
def pliers(l, col): return [([(-.5, 0), (-2.6, -l * .2), (-2.4, -l / 2), (-1.2, -l / 2), (-1.1, -l * .2), (.7, 0)], *col, 1.2), ([(.5, 0), (2.6, -l * .2), (2.4, -l / 2), (1.2, -l / 2), (1.1, -l * .2), (-.7, 0)], *col, 1.2), ([(-1.5, -.6), (1.5, -.6), (1.7, l * .1), (.5, l * .42), (-.5, l * .42), (-1.7, l * .1)], *STEEL, 1.3)]
def hacksaw(l): h = l / 2; return [(rect(-h, 9, h * .75, 10.6), *STEEL, .8), (rect(-h, 0, -h + 1.4, 10), *STEEL, .8), (rect(h * .75 - 1.4, 0, h * .75, 10), *STEEL, .8), (rect(-h, .1, h * .75, 1.5), *STEEL, .3), ([(h * .75, 11), (h * .75, -1), (h, -5), (h + 3, -4), (h * .9, 2), (h * .98, 11)], *RED, 2.4)]
def snips(l): return pliers(l, YELLOW)
def bar(l): return [([(-1, -l / 2), (1, -l / 2), (1, l / 2 - 4), (3.6, l / 2 - 1), (2.6, l / 2 + .6), (-1, l / 2 - 1.6)], *RED, 1.6)]
def square(l): return [(rect(-l * .3, -l / 2, -l * .3 + 3, l / 2), *STEEL, .4), (rect(-l * .3, l / 2 - 3, l * .45, l / 2), *BLACK, 1.4)]
def ratchet(l): return [(rect(-.9, -l * .2, .9, l * .42), *STEEL, 1.0), (disc(0, l * .42, 2.4), *STEEL, 2.6), (rect(-1.3, -l / 2, 1.3, -l * .18), *BLACK, 2.4)]
# where each hangs on the board (250 x 105): across, up, whether it is still there
TOOLS = [(spanner(16 + 2.6 * i, 1.7 + .17 * i), 12 + 9.5 * i, 78 - 1.3 * i, i not in (4, 7)) for i in range(8)] + [(hammer(33), 100, 74, True), (hammer(38), 117, 72, False), (hammer(30), 134, 75, True), (hacksaw(34), 172, 78, False), (shifter(30), 208, 74, True), (shifter(22), 222, 78, True), (bar(46), 239, 66, False)] \
    + [(driver(16 + 3 * (i % 4), (RED, YELLOW, BLACK)[i % 3]), 12 + 8 * i, 24 + 1.5 * (i % 4), i not in (3,)) for i in range(7)] + [(pliers(19, RED), 76, 25, True), (pliers(17, BLACK), 88, 26, True), (pliers(22, RED), 101, 24, False), (snips(25), 114, 24, True), (ratchet(26), 131, 25, True), (ratchet(20), 141, 28, False), (square(30), 163, 26, True), (spanner(44, 3.6), 184, 28, True), (spanner(50, 4.0), 200, 27, False)]

def paint(folder):
    im = Image.new('RGBA', (S, S), (60, 58, 54, 0)); r = np.random.default_rng(17); INK, BLUE, REDI = (26, 26, 30), (34, 44, 96), (140, 26, 20)
    def field(w, h, cell, k=0): return np.asarray(Image.fromarray((np.random.default_rng(k or int(r.integers(1, 9999))).random((max(3, h // cell), max(3, w // cell))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p), e - a, f - b
    def put(k, p, age=.2, blur=.6, alpha=None):
        w, h = p.size; n = field(w, h, 46); q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); q *= 1 - (age * n)[..., None] * np.array([.7, 1.0, 1.4]); q += r.normal(0, 3, (h, w, 1))
        a = np.ones((h, w)) if alpha is None else alpha; im.paste(Image.fromarray(np.dstack([np.clip(q, 0, 255), 255 * (a > .5)]).astype(np.uint8), 'RGBA'), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    def hand(p, x, y, t, s, c):     # somebody's writing: every letter a little off
        f = font('hand', s)
        for ch in t:
            g = Image.new('L', (int(s * 1.5), int(s * 1.6)), 0); ImageDraw.Draw(g).text((s * .3, s * .2), ch, 255, f); g = g.rotate(r.uniform(-5, 5), 3); p.paste(Image.new('RGB', g.size, c), (int(x - s * .3), int(y - s * .2 + r.uniform(-.05, .05) * s)), g); x += f.getlength(ch) * r.uniform(.96, 1.06)
    # the tool board: holes, white outlines, and the grey shadow of tools that hung there for years
    p, d, w, h = page('peg', (116, 92, 62)); k = 4.0
    for y in range(6, h, 10):
        for x in range(6, w, 10): d.ellipse((x - 1, y - 1, x + 1, y + 1), (34, 24, 16))
    m = Image.new('L', (w, h)); md = ImageDraw.Draw(m)
    for parts, x, z, _ in TOOLS:
        for q in parts: md.polygon([((x + a) * k, h - (z + b) * k) for a, b in q[0]], fill=255)
    fat = m.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(1)); ink = np.asarray(fat).astype(int) > 128; inner = np.asarray(m.filter(ImageFilter.MaxFilter(5))).astype(int) > 128; q = np.asarray(p).astype(float); wear = field(w, h, 9) > .12
    q[inner] *= np.array([.80, .82, .86]); q[ink & ~inner & wear] = (206, 202, 188); p = Image.fromarray(q.astype(np.uint8)); put('peg', p, .3)
    # the name, painted straight on the wall with a brush, thirty winters ago
    p, d, w, h = page('name', (150, 34, 24)); a = Image.new('L', (w, h)); ad = ImageDraw.Draw(a); f1, f2 = font('serif', 178), font('sans', 58); mid(ad, w, 6, 'Orla Finch', f1, 255); ad.rectangle((60, 206, w - 60, 214), fill=255); mid(ad, w, 232, 'REPAIRS  ·  TIRES  ·  TOWING', f2, 255); wear = .62 * field(w, h, 26) + .38 * field(w, h, 5); joint = np.minimum(np.arange(h) % 57, 57 - np.arange(h) % 57)[:, None] < 2; put('name', p, .4, .4, (np.asarray(a) / 255.0) * (wear > .27) * ~(joint & (field(w, h, 7) > .4)))
    # the job board
    p, d, w, h = page('jobs', (30, 38, 34)); [d.ellipse((x - 90, y - 26, x + 90, y + 26), (40, 48, 44)) for x, y in ((120, 300), (330, 210), (410, 350), (250, 120))]; p = p.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(p); CH = (198, 200, 190); d.text((22, 10), 'JOBS', CH, font('sans', 40)); d.line((20, 62, w - 20, 62), CH, 3)
    for i, (a, b, c) in enumerate((('plow truck', 'belts', 1), ('school van', 'chains', 1), ('grey sedan', 'no heat', 1), ('grey sedan', 'no heat', 1), ('grey sedan', 'no heat', 1), ('grey sedan', 'no plates??', 0), ('grey sedan', '', 0))):
        y = 74 + i * 48; hand(p, 24, y, a, 38, CH); hand(p, 262, y, b, 38, CH)
        if c: d.line([(20, y + 26 + r.uniform(-4, 4)), (240, y + 22), (430, y + 27 + r.uniform(-5, 5))], CH, 4)
    put('jobs', p, .15)
    p, d, w, h = page('calendar', (214, 208, 190)); d.rectangle((0, 0, w, 150), (74, 92, 104)); d.polygon([(0, 150), (70, 60), (120, 110), (190, 34), (300, 150)], (196, 204, 210)); mid(d, w, 158, 'DECEMBER', font('serif', 40), INK); f = font('sans', 20)
    for i in range(31): x, y = 12 + (i + 1) % 7 * 40, 212 + (i + 1) // 7 * 40; d.rectangle((x, y, x + 38, y + 38), outline=(150, 146, 134)); d.text((x + 4, y + 3), str(i + 1), INK, f); (d.line((x + 5, y + 5, x + 34, y + 34), REDI, 4) if i < 22 else None)
    put('calendar', p)
    p, d, w, h = page('keys', (70, 52, 36)); mid(d, w, 8, 'KEYS', font('sans', 30), (190, 178, 148)); [d.text((22 + (i % 5) * 42, 46 + (i // 5) * 84), str(i + 1), (190, 178, 148), font('sans', 20)) for i in range(15)]; put('keys', p)
    p, d, w, h = page('plate', (196, 200, 196)); d.rounded_rectangle((6, 6, w - 6, h - 6), 10, outline=(40, 70, 60), width=5); mid(d, w, 26, 'FN 1961', font('sans', 52), (40, 70, 60)); put('plate', p)
    p, d, w, h = page('office', (212, 180, 96)); a = Image.new('L', (w, h)); mid(ImageDraw.Draw(a), w, 4, 'OFFICE', font('serif', 92), 255); put('office', p, .2, .3, np.asarray(a) / 255.0 * (field(w, h, 8) > .14))
    p, d, w, h = page('rates', (206, 200, 182)); d.rectangle((0, 0, w, 78), REDI); mid(d, w, 14, 'LABOR', font('sans', 48), (226, 220, 200))
    for i, (a, b) in enumerate((('One hour', '35'), ('If you watch', '45'), ('If you help', '65'), ('Lift, a day', '20'), ('Tow, in snow', 'ask'))): d.text((22, 100 + 58 * i), a, INK, font('serif', 38)); d.text((w - 24 - d.textlength(b, font('serif', 38)), 100 + 58 * i), b, REDI, font('serif', 38))
    put('rates', p)
    # ---- the floor
    def blob(k, edge, col, lo, seed, run=1.0):
        a, b, e, f = BOX[k]; w, h = e - a, f - b; y, x = np.mgrid[0:h, 0:w]; u, v = (x / w - .5) * 2, (y / h - .5) * 2; d = edge(u, v); n = .5 * field(w, h, 60, seed) + .3 * field(w, h, 18, seed + 1) + .2 * field(w, h, 4, seed + 2); al = (d + run * (n - .5) > lo); p = Image.fromarray((np.array(col) * (.7 + .6 * n[..., None])).clip(0, 255).astype(np.uint8)); im.paste(Image.fromarray(np.dstack([np.asarray(p), 255 * al]).astype(np.uint8), 'RGBA'), (a, b))
    blob('stain1', lambda u, v: 1 - np.hypot(u, v), (30, 28, 26), .42, 31, .9); blob('stain2', lambda u, v: np.maximum(.8 - 2.2 * np.hypot(u + .3, v - .2), np.maximum(.7 - 2.6 * np.hypot(u - .35, v + .3), .5 - 4 * np.hypot(u - .1, v - .6))), (34, 31, 28), .12, 41, .5)
    # what melted off a car: a dark wet edge round a dry middle as long and wide as one, four wheels, and drips under the sills
    def car(u, v): q = np.maximum(np.abs(u) / .80, np.abs(v) / .70); ring = .55 - np.abs(q - 1.0) * 3.2; wheel = np.max([.75 - 6 * np.hypot((u - a) * 1.2, (v - b) * .8) for a in (-.52, .50) for b in (-.62, .62)], 0); return np.maximum(ring, wheel)
    blob('melt', car, (40, 38, 35), .12, 51, 1.1)
    a, b, e, f = BOX['foot']; w, h = e - a, f - b; g = Image.new('L', (w, h)); d = ImageDraw.Draw(g); d.ellipse((14, 4, 90, 140), fill=255); d.rectangle((26, 90, 78, 170), fill=255); d.ellipse((20, 146, 82, 226), fill=255); [d.line((0, y, w, y + 5), 0, 5) for y in range(16, 132, 17)]; [d.line((0, y, w, y), 0, 5) for y in (178, 196, 212)]; d.rectangle((0, 134, w, 146), 0)
    al = (np.asarray(g) / 255.0) * (field(w, h, 12, 61) > .22); im.paste(Image.fromarray(np.dstack([(np.array((50, 38, 27)) * (.75 + .5 * field(w, h, 10, 62))[..., None]).astype(np.uint8), (255 * (al > .5)).astype(np.uint8)]), 'RGBA'), (a, b))
    a, b, e, f = BOX['track']; w, h = e - a, f - b; y, x = np.mgrid[0:h, 0:w]; al = ((np.abs((y + 14 * np.sin((x % 28) / 28 * 6.28) * 0 + (x % 26) * .6) % 25 - 12) > 4) & (np.abs(y - h / 2) < 44) & (field(w, h, 30, 71) + .3 * field(w, h, 6, 72) > .42)); im.paste(Image.fromarray(np.dstack([(np.array((42, 38, 34)) * (.7 + .6 * field(w, h, 20, 73))[..., None]).astype(np.uint8), (255 * al).astype(np.uint8)]), 'RGBA'), (a, b))
    p, d, w, h = page('line', (170, 128, 34)); put('line', p, .5, .5, (field(w, h, 16, 81) * .6 + .4 * field(w, h, 4, 82) > .34).astype(float))
    a, b, e, f = BOX['grime']; w, h = e - a, f - b; y, x = np.mgrid[0:h, 0:w]; al = field(w, h, 40, 91) * .5 + field(w, h, 8, 92) * .5 + (y / h - .75) * 1.1 > .5; im.paste(Image.fromarray(np.dstack([(np.array((36, 33, 28)) * (.8 + .4 * field(w, h, 12, 93))[..., None]).astype(np.uint8), (255 * al).astype(np.uint8)]), 'RGBA'), (a, b))
    # ---- paper and labels
    p, d, w, h = page('drum', (36, 66, 92)); d.rectangle((14, 14, w - 14, h - 14), outline=(200, 196, 180), width=6); mid(d, w, 40, 'NORTHLINE', font('sans', 58), (206, 200, 182)); mid(d, w, 118, 'GEAR OIL', font('sans', 50), (206, 200, 182)); mid(d, w, 190, '55 GAL  80W-90', font('sans', 34), (206, 200, 182)); put('drum', p, .4)
    p, d, w, h = page('oil', (176, 132, 30)); d.ellipse((30, 40, w - 30, 250), (40, 34, 30)); mid(d, w, 96, 'PELTON', font('serif', 58), (222, 190, 90)); mid(d, w, 164, 'motor oil', font('sans', 32), (222, 190, 90)); put('oil', p, .35)
    p, d, w, h = page('warn', (188, 150, 32)); d.rectangle((0, 0, w, 56), INK); mid(d, w, 6, 'STAND CLEAR', font('sans', 40), (200, 160, 40)); [d.text((20, 72 + 34 * i), t, INK, font('sans', 26)) for i, t in enumerate(('Check four pads.', 'Lower onto the locks.', 'Nobody stays in the car.', '7000 lb'))]; put('warn', p, .3)
    p, d, w, h = page('order', (222, 216, 196)); d.text((16, 10), 'WORK ORDER', INK, font('sans', 34)); [d.line((16, 58 + 34 * i, w - 16, 58 + 34 * i), (150, 150, 146), 2) for i in range(7)]; hand(p, 20, 60, 'grey sedan', 32, BLUE); hand(p, 20, 94, 'back again. engine', 30, BLUE); hand(p, 20, 128, 'cold, heater running', 30, BLUE); hand(p, 20, 196, 'customer is waiting', 30, BLUE); hand(p, 20, 230, 'in the office', 32, BLUE); d.line((18, 264, 190, 260), BLUE, 3); put('order', p)
    p, d, w, h = page('belt', (190, 170, 130)); [(d.rectangle((10, 8 + 72 * i, w - 10, 66 + 72 * i), (206, 198, 172), (60, 54, 44), 3), d.text((28, 16 + 72 * i), t, INK, font('sans', 36))) for i, t in enumerate(('A-38', 'A-42', 'B-51', 'B-60'))]; put('belt', p)
    p, d, w, h = page('slip', (216, 218, 198)); [d.line((14, 50 + 26 * i, 14 + int(r.integers(70, 170)), 50 + 26 * i), (70, 70, 84), 4) for i in range(9)]; d.text((14, 10), 'PARTS', INK, font('sans', 24)); put('slip', p)
    p, d, w, h = page('photo', (138, 130, 112)); d.rectangle((0, 210, w, h), (176, 172, 160)); d.rectangle((40, 60, 360, 214), (104, 98, 86)); [d.rectangle((60 + 160 * i, 96, 190 + 160 * i, 214), (50, 46, 42)) for i in (0, 1)]; [(d.rounded_rectangle((x, y, x + b, 262), 8, c), d.ellipse((x + b / 2 - 13, y - 26, x + b / 2 + 13, y + 4), (186, 172, 150))) for x, y, b, c in ((150, 140, 44, (44, 46, 58)), (206, 186, 30, (90, 60, 52)))]; mid(d, w, 66, 'FINCH', font('sans', 24), (180, 172, 150)); put('photo', p, .35, 1.2)
    p, d, w, h = page('exit', (150, 30, 22)); mid(d, w, 6, 'EXIT', font('sans', 76), (190, 176, 160)); put('exit', p)
    p, d, w, h = page('drawer', (200, 194, 176)); d.text((12, 6), '7/16 - 3/4', INK, font('sans', 36)); put('drawer', p)
    p, d, w, h = page('can', (188, 184, 170)); d.rectangle((0, 0, w, 40), (44, 84, 66)); mid(d, w, 48, 'HAND', font('sans', 38), (44, 84, 66)); mid(d, w, 86, 'SOAP', font('sans', 38), (44, 84, 66)); put('can', p)
    p, d, w, h = page('radio', (40, 36, 32)); d.rectangle((10, 90, w - 10, 150), (150, 130, 90)); [d.line((26 + 14 * i, 96, 26 + 14 * i, 112 + 8 * (i % 5 == 0)), INK, 2) for i in range(26)]; d.line((232, 92, 232, 148), REDI, 4); [d.line((10, y, w - 10, y), (18, 16, 14), 4) for y in range(12, 84, 9)]; put('radio', p)
    p, d, w, h = page('map', (196, 198, 176)); [d.line([(x, y) for x, y in zip(np.linspace(0, w, 9), np.cumsum(r.uniform(-40, 40, 9)) + b)], c, t, 'curve') for b, c, t in ((60, (90, 130, 150), 6), (160, (150, 60, 40), 6), (230, (120, 118, 100), 3), (290, (120, 118, 100), 3), (110, (120, 118, 100), 3))]; d.ellipse((196, 140, 232, 176), outline=REDI, width=5); [d.line((x, 0, x, h), (170, 170, 150), 2) for x in (145, 290)]; put('map', p)
    im.save(folder + '/T_Garage_D.png'); return im
if __name__ == '__main__': paint(sys.argv[1])
