"""Everything flat in the school gym: team banners, the list people sign when they walk out at night, how many beds are still full, children's drawings.
SPOT as in signs.py. python school_gym_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
S = 2048
BOX = {'school': (0, 0, 1500, 150), 'list': (0, 440, 420, 990), 'beds': (424, 440, 1024, 840), 'score': (1028, 440, 1728, 740), 'clock': (1732, 440, 2042, 750), 'janitor': (1504, 0, 1804, 70), 'quiet': (1504, 74, 1904, 150), 'coffee': (424, 844, 724, 1044), 'box': (728, 844, 1028, 994), 'board': (0, 994, 420, 1294),
       'map': (1028, 744, 1428, 1044), 'rules': (1432, 754, 1732, 1154), 'gone': (1736, 754, 2042, 954), 'mural': (424, 1048, 1424, 1448), 'vest': (1808, 0, 2042, 70), 'heron': (0, 1300, 420, 1720), 'tape': (1432, 1160, 1732, 1220)}
BOX.update({'flag%d' % i: (256 * i, 154, 256 * i + 252, 436) for i in range(8)}); BOX.update({'art%d' % i: (424 + 240 * (i % 6), 1452 + 180 * (i // 6), 424 + 240 * (i % 6) + 236, 1452 + 180 * (i // 6) + 176) for i in range(12)}); BOX.update({'tag%d' % i: (150 * i, 1824, 150 * i + 146, 1904) for i in range(8)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
INK, NAVY, GOLD, PAPER, PEN = (34, 34, 40), (20, 32, 62), (206, 156, 44), (216, 212, 198), (30, 40, 96)

def bird(d, x, y, s, c):
    """A heron standing on one leg: the school's animal."""
    q = lambda *p: [(x + a * s, y + b * s) for a, b in p]
    d.polygon(q((-30, 10), (-8, -8), (22, -6), (40, 12), (58, 26), (20, 28), (-14, 26)), c); d.line(q((-22, 8), (-34, -18), (-18, -38), (-26, -58)), c, int(8 * s)); d.ellipse((x - 36 * s, y - 70 * s, x - 16 * s, y - 52 * s), c); d.polygon(q((-32, -66), (-70, -58), (-32, -57)), c); d.line(q((-20, -66), (4, -60)), c, max(2, int(3 * s))); d.line(q((6, 26), (4, 76)), c, max(2, int(4 * s))); d.line(q((14, 26), (24, 48), (10, 52)), c, max(2, int(4 * s))); d.line(q((-8, 77), (14, 77)), c, max(2, int(4 * s)))

def paint(folder):
    im = Image.new('RGBA', (S, S), (90, 90, 92, 255)); r = np.random.default_rng(51)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def put(k, p, age=.14, blur=.6, edge=.15):
        w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); y, x = np.mgrid[0:h, 0:w]
        e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 10.); q *= 1 - (age * n + edge * e)[..., None]; q += r.normal(0, 3, (h, w, 1)); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    p, d = page('school', NAVY); mid(d, 1500, 26, 'HARLOW ELEMENTARY SCHOOL', font('serif', 92), GOLD); put('school', p, .3)
    for i, (a, b, c1, c2) in enumerate((('HERONS', 'county 1987', NAVY, GOLD), ('HERONS', 'county 1994', GOLD, NAVY), ('RELAY', 'first 2003', NAVY, (210, 206, 196)), ('HERONS', 'runners-up 2009', GOLD, NAVY), ('TUG OF WAR', 'never beaten', NAVY, GOLD), ('ROPE CLIMB', 'M. Osei  6.2 s', (210, 206, 196), NAVY), ('HERONS', 'county 2016', NAVY, GOLD), ('GOOD SPORTS', 'every year', GOLD, NAVY))):
        p, d = page('flag%d' % i, c1); d.rectangle((8, 8, 243, 273), outline=c2, width=4); bird(d, 128, 104, .95, c2); mid(d, 252, 186, a, font('sans', 38 if len(a) < 8 else 30), c2); mid(d, 252, 232, b, font('sans', 24), c2); put('flag%d' % i, p, .3)
    # the list: everybody who went, and when. The handwriting is hers from the ninth line on
    p, d = page('list', PAPER); mid(d, 420, 12, 'SIGN OUT', font('sans', 40), INK); d.text((16, 62), 'NAME', INK, font('sans', 20)); d.text((214, 62), 'WHERE TO', INK, font('sans', 20)); d.text((346, 62), 'TIME', INK, font('sans', 20))
    N_ = (('R. Haskell', 'my sister\'s', '4:10 pm'), ('The Lunds', 'home', '5:00 pm'), ('Mr. Abara', 'walk', '1:52'), ('Joy Pike', 'walk', '1:55'), ('T. Voss', 'the water', '2:10'), ('Ana + Luis', 'the water', '2:10'), ('B. Crane', 'the water', '2:10'), ('Nell', 'water', '2:11'), ('Room 4 lady', '- asked twice', '2:11'), ('Mr. Dietz', '- kept going', '2:11'), ('boy, red shoes', '- caught him', '2:12'), ('boy, red shoes', '-', '2:40'), ('4 more', 'didn\'t see', '3 ?'), ('', '', ''))
    for j, (a, b, c) in enumerate(N_): y = 90 + 32 * j; d.line((12, y + 30, 408, y + 30), (150, 154, 170), 1); k = PEN if j < 8 else (120, 24, 24); [d.text((x, y), t, k, font('hand', 24 if x < 200 else 22)) for x, t in ((16, a), (206, b), (346, c))]
    [d.line((x, 60, x, 540), (150, 154, 170), 1) for x in (200, 340)]; put('list', p)
    p, d = page('beds', (212, 214, 210)); d.text((26, 18), 'BEDS  30', (30, 40, 90), font('sans', 56)); d.text((26, 96), 'HERE TONIGHT', (30, 40, 90), font('sans', 34)); x = 30
    for t in ('30', '26', '19', '12'): d.text((x, 150), t, (30, 30, 34), font('hand', 84)); d.line((x - 8, 210, x + 92, 186), (150, 30, 26), 8); x += 118
    d.text((x, 142), '8', (150, 30, 26), font('hand', 110)); d.text((26, 280), 'side door: ROPE.  both: a bell', (30, 30, 34), font('hand', 34)); d.text((26, 324), 'if they stand up, SIT WITH THEM', (150, 30, 26), font('hand', 38)); put('beds', p, .12)
    p, d = page('score', (16, 18, 24)); d.rectangle((6, 6, 693, 293), outline=(150, 150, 146), width=5); [d.text((x, 26), t, GOLD, font('sans', 44)) for x, t in ((60, 'HERONS'), (490, 'GUEST'))]; mid(d, 700, 26, 'TIME', font('sans', 40), GOLD)
    for x in (60, 170, 480, 590): [d.rectangle(z, (34, 26, 24)) for z in ((x, 100, x + 70, 112), (x, 176, x + 70, 188), (x, 252, x + 70, 264), (x, 100, x + 12, 264), (x + 58, 100, x + 70, 264))]
    [d.rectangle(z, (34, 26, 24)) for x in (290, 370) for z in ((x, 110, x + 44, 118), (x, 158, x + 44, 166), (x, 206, x + 44, 214), (x, 110, x + 8, 214), (x + 36, 110, x + 44, 214))]; put('score', p, .2)
    p, d = page('clock', (222, 220, 210)); d.ellipse((4, 4, 305, 305), outline=INK, width=8)
    for i in range(12): a = math.radians(30 * (i + 1) - 90); t = str(i + 1); f = font('sans', 34); d.text((155 + 116 * math.cos(a) - d.textlength(t, f) / 2, 155 + 116 * math.sin(a) - 20), t, INK, f)
    for a, l, w in ((65, 74, 9), (60, 108, 6)): b = math.radians(a - 90); d.line((155, 155, 155 + l * math.cos(b), 155 + l * math.sin(b)), INK, w)      # ten past two
    d.ellipse((147, 147, 163, 163), INK); put('clock', p, .1)
    p, d = page('janitor', (28, 30, 36)); mid(d, 300, 14, 'JANITOR', font('sans', 40), (206, 204, 196)); put('janitor', p); p, d = page('quiet', PAPER); mid(d, 400, 10, 'people are sleeping', font('hand', 46), (30, 40, 90)); put('quiet', p); p, d = page('vest', (214, 220, 40)); mid(d, 234, 16, 'VOLUNTEER', font('sans', 34), INK); put('vest', p)
    p, d = page('coffee', PAPER); mid(d, 300, 16, 'COFFEE', font('sans', 58), INK); mid(d, 300, 88, 'help yourself', font('hand', 42), PEN); d.line((40, 116, 262, 108), (150, 30, 26), 6); mid(d, 300, 138, 'one cup, please', font('hand', 40), (150, 30, 26)); put('coffee', p)
    p, d = page('box', (166, 122, 74)); mid(d, 300, 20, 'BLANKETS', font('sans', 48), INK); mid(d, 300, 86, 'clean', font('hand', 44), INK); put('box', p, .25); p, d = page('tape', (196, 192, 176)); d.text((12, 8), 'do not untie', (150, 30, 26), font('hand', 40)); put('tape', p)
    p, d = page('gone', PAPER); d.text((18, 14), 'Shoes stay with the bed.', PEN, font('hand', 27)); d.text((18, 58), 'They will want them', PEN, font('hand', 27)); d.text((18, 96), 'when they come back.', PEN, font('hand', 27)); d.text((190, 146), '- M.', PEN, font('hand', 32)); put('gone', p)
    p, d = page('board', (128, 96, 62)); put('board', p, .3)
    p, d = page('map', (206, 208, 190)); d.polygon([(300, 0), (330, 90), (290, 170), (340, 300), (400, 300), (400, 0)], (120, 150, 164)); [d.line(z, (120, 110, 100), 5) for z in (((0, 60), (120, 90), (210, 70), (300, 120)), ((60, 300), (110, 190), (120, 90)), ((110, 190), (230, 210), (310, 190)), ((230, 210), (240, 300)))]
    for x, y in ((70, 76), (170, 200), (238, 262)): d.line((x - 16, y - 16, x + 16, y + 16), (160, 24, 20), 7); d.line((x - 16, y + 16, x + 16, y - 16), (160, 24, 20), 7)
    d.ellipse((104, 178, 124, 198), INK); d.text((66, 206), 'school', INK, font('hand', 24)); d.text((286, 194), 'harbor', INK, font('hand', 24)); put('map', p)
    p, d = page('rules', PAPER); mid(d, 300, 14, 'IN THIS GYM', font('sans', 38), NAVY)
    for j, t in enumerate(('We share.', 'We wait our turn.', 'We don\'t run', '  toward the doors.', 'We hold hands', '  in a line.', 'We listen.')): d.text((24, 74 + 44 * j), t, NAVY, font('hand', 34))
    put('rules', p)
    # what the first year painted for the wall: the sea, the school and a long row of people holding hands
    p, d = page('mural', (196, 210, 214)); d.rectangle((0, 300, 1000, 400), (226, 226, 222)); d.polygon([(700, 400), (740, 250), (1000, 230), (1000, 400)], (58, 104, 140)); [d.arc((730 + 60 * i, 262 + 22 * (i % 3), 800 + 60 * i, 300 + 22 * (i % 3)), 180, 360, (210, 224, 228), 6) for i in range(5)]; d.rectangle((40, 170, 210, 330), (190, 90, 60)); d.polygon([(24, 174), (125, 96), (226, 174)], (110, 60, 50)); [d.rectangle((62 + 50 * i, 200, 94 + 50 * i, 236), (240, 214, 90)) for i in range(3)]; d.ellipse((860, 24, 940, 104), (236, 232, 200))
    for i in range(11): x = 250 + 44 * i; y = 330 - 6 * (i % 3); c = ((190, 40, 40), (40, 90, 160), (220, 160, 40), (60, 130, 70), (130, 60, 130))[i % 5]; d.ellipse((x - 12, y - 58, x + 12, y - 34), (206, 160, 126)); d.polygon([(x, y - 36), (x - 17, y), (x + 17, y)], c); d.line((x - 7, y, x - 7, y + 24), INK, 5); d.line((x + 7, y, x + 7, y + 24), INK, 5); d.line((x - 22, y - 14, x + 22, y - 14), (206, 160, 126), 5); d.point((x - 4, y - 48), INK)
    d.text((250, 40), 'WE ALL GO TO THE BEACH', (40, 70, 130), font('sans', 40)); put('mural', p, .2, 1.4)
    p, d = page('heron', GOLD); bird(d, 220, 200, 2.2, NAVY); put('heron', p, .2)
    for i in range(12):
        p, d = page('art%d' % i, ((226, 224, 214), (210, 220, 226), (228, 216, 190))[i % 3]); k = i % 6; c = ((190, 40, 40), (40, 90, 160), (60, 130, 70), (220, 150, 30))[i % 4]
        if k == 0: [d.ellipse((90 - z, y - z, 90 + z, y + z), (246, 246, 244), INK, 3) for z, y in ((34, 132), (25, 82), (17, 44))]; d.polygon([(90, 44), (120, 50), (90, 52)], (230, 120, 30)); d.rectangle((72, 14, 108, 30), INK)
        if k == 1: d.rectangle((50, 80, 150, 160), c); d.polygon([(40, 82), (100, 30), (160, 82)], INK); d.rectangle((88, 116, 112, 160), (230, 210, 90))
        if k == 2: [d.line((118 - 60 * math.cos(a), 88 - 60 * math.sin(a), 118 + 60 * math.cos(a), 88 + 60 * math.sin(a)), (60, 100, 170), 6) for a in np.linspace(0, math.pi, 7)[:-1]]
        if k == 3: [d.line([(x, 60 + 26 * j + 8 * math.sin(x * .09 + j)) for x in range(8, 230, 6)], (50, 100, 150), 7) for j in range(4)]; d.ellipse((150, 12, 190, 44), (240, 210, 80))
        if k == 4: [(d.ellipse((x - 12, 40, x + 12, 64), (206, 160, 126)), d.line((x, 64, x, 116), c, 9), d.line((x, 116, x - 12, 150), INK, 5), d.line((x, 116, x + 12, 150), INK, 5), d.line((x - 24, 84, x + 24, 84), c, 6)) for x in (50, 98, 146, 194)]
        if k == 5: d.rectangle((20, 90, 210, 170), (70, 90, 110)); bird(d, 118, 84, .9, INK)
        put('art%d' % i, p, .2, 1.0)
    for i, t in enumerate(('T. VOSS', 'JOY P.', 'ANA', 'LUIS', 'MR. DIETZ', 'NELL', 'B. CRANE', 'SAM (7)')): p, d = page('tag%d' % i, (214, 208, 190)); mid(d, 146, 22, t, font('sans', 26), INK); put('tag%d' % i, p, .2)
    im.save(folder + '/T_School_D.png')
if __name__ == '__main__': paint(sys.argv[1])
