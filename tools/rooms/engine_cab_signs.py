"""What is printed in the cab of the engine: the dials, the plates of the levers, small worn labels. SPOT as in signs.py.
The game cuts these pictures out hard (no half-clear pixels). python engine_cab_signs.py <folder>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
S = 2048
BOX = {'speed': (0, 0, 640, 640), 'main': (644, 0, 1054, 410), 'pipe': (1058, 0, 1468, 410), 'cylinder': (1472, 0, 1882, 410), 'load': (644, 414, 1054, 824), 'water': (1058, 414, 1468, 824), 'notch': (1472, 414, 1882, 824),
       'reverser': (0, 644, 320, 724), 'l_brake': (0, 728, 420, 798), 'l_engine': (0, 802, 420, 872), 'l_horn': (424, 728, 640, 798), 'l_bell': (424, 802, 640, 872), 'plate': (644, 828, 1244, 1128), 'shut': (1248, 828, 1848, 988), 'cards': (0, 876, 640, 1396), 'lcd': (1248, 992, 1648, 1112),
       'switches': (644, 1132, 1444, 1272), 'hot': (1448, 1132, 1848, 1292), 'number': (0, 1400, 560, 1580), 'wet': (564, 1400, 1064, 1900), 'print': (1068, 1296, 1188, 1556), 'heat': (1192, 1296, 1512, 1376), 'phone': (1516, 1296, 1696, 1656)}
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
# every dial: from, to, how many steps, how many small ones in each; its needle turns from -135 to 135 degrees, 0 is straight up
DIALS = {'speed': (0, 100, 10, 5, 'MILES PER HOUR', 'SPEED'), 'main': (0, 200, 8, 5, 'POUNDS', 'MAIN RESERVOIR'), 'pipe': (0, 160, 8, 4, 'POUNDS', 'TRAIN BRAKE'), 'cylinder': (0, 100, 5, 4, 'POUNDS', 'BRAKE CYLINDER'), 'load': (0, 1200, 6, 4, 'AMPERES', 'LOAD'), 'water': (80, 220, 7, 4, 'DEG F', 'ENGINE WATER')}
RED = {'speed': (.79, 1), 'main': (.8, 1), 'pipe': (.82, 1), 'load': (.72, 1), 'water': (.83, 1)}

def paint(folder):
    im = Image.new('RGBA', (S, S), (40, 42, 42, 0)); r = np.random.default_rng(12); INK, IVORY, BRASS = (22, 22, 24), (214, 206, 178), (170, 128, 66)
    def field(w, h, cell): return np.asarray(Image.fromarray((r.random((max(3, h // cell), max(3, w // cell))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p), e - a, f - b
    def put(k, p, age=.2, blur=.6, alpha=None):
        w, h = p.size; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); q *= 1 - (age * field(w, h, 60))[..., None] * np.array([.8, 1.0, 1.25]); a = np.ones((h, w)) if alpha is None else alpha
        im.paste(Image.fromarray(np.dstack([np.clip(q, 0, 255), 255 * (a > .5)]).astype(np.uint8), 'RGBA'), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    for k, (lo, hi, n, sub, unit, name) in DIALS.items():
        p, d, w, h = page(k, (18, 19, 19)); c = w / 2; R_ = c - 4; f = w / 410; d.ellipse((4, 4, w - 4, h - 4), (24, 25, 24)); at = lambda t, q: (c + R_ * q * math.sin(math.radians(-135 + 270 * t)), c - R_ * q * math.cos(math.radians(-135 + 270 * t)))
        if k in RED: a, b = RED[k]; d.arc((c - R_ * .93, c - R_ * .93, c + R_ * .93, c + R_ * .93), 135 + 270 * a, 135 + 270 * b, (172, 40, 26), int(13 * f))
        for i in range(n * sub + 1): t = i / (n * sub); d.line((*at(t, .94), *at(t, .80 if i % sub == 0 else .87)), IVORY, int((5 if i % sub == 0 else 2) * f))
        for i in range(n + 1):
            t = i / n; x, y = at(t, .64); s = '%d' % (lo + (hi - lo) * t); g = font('sans', int(34 * f * (.8 if hi > 999 else 1))); d.text((x - d.textlength(s, g) / 2, y - 20 * f), s, IVORY, g)
        mid(d, w, h * .30, unit, font('sans', int(17 * f)), (150, 146, 128)); mid(d, w, h * .80, name, font('sans', int(20 * f)), IVORY)
        y, x = np.mgrid[0:h, 0:w]; put(k, p, .22, .7, (np.hypot(x - c, y - c) < R_).astype(float))
    # the throttle's quadrant: a brass plate with eight notches, the paint rubbed off where the pointer runs
    p, d, w, h = page('notch', (150, 112, 58)); q = np.asarray(p).astype(float) * (.75 + .35 * field(w, h, 30))[..., None]; p = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(p); c = w / 2
    for i, t in enumerate(('STOP', 'IDLE', '1', '2', '3', '4', '5', '6', '7', '8')):
        a = math.radians(-72 + 16 * i); x, y = c + 158 * math.sin(a), h * .62 - 158 * math.cos(a); g = font('sans', 20 if i < 2 else 40); d.text((x - d.textlength(t, g) / 2, y - (10 if i < 2 else 22)), t, (30, 22, 14), g); a2 = (c + 118 * math.sin(a), h * .62 - 118 * math.cos(a), c + 96 * math.sin(a), h * .62 - 96 * math.cos(a)); d.line(a2, (30, 22, 14), 4)
    mid(d, w, h * .82, 'THROTTLE', font('sans', 30), (30, 22, 14)); put('notch', p, .3)
    def label(k, t, size, bg=(20, 20, 21), fg=IVORY, fr=True):
        p, d, w, h = page(k, bg); mid(d, w, (h - size * 1.18) / 2, t, font('sans', size), fg); fr and d.rectangle((5, 5, w - 6, h - 6), None, fg, 2); put(k, p, .3)
    label('reverser', 'REV  OFF  FWD', 34); label('l_brake', 'TRAIN BRAKE', 44, (120, 26, 20)); label('l_engine', 'ENGINE BRAKE', 44); label('l_horn', 'HORN', 42); label('l_bell', 'BELL', 42); label('heat', 'CAB HEAT', 46); label('number', '4417', 150, (24, 24, 25), (214, 206, 178), False)
    p, d, w, h = page('plate', (128, 96, 50)); d.rectangle((10, 10, w - 11, h - 11), None, (44, 32, 18), 5); K = (40, 30, 18); mid(d, w, 28, 'HALVORSEN LOCOMOTIVE WORKS', font('serif', 30), K); mid(d, w, 78, 'SCHUYLER, NEW YORK', font('serif', 28), K); d.line((60, 126, w - 60, 126), K, 3); mid(d, w, 142, 'NO. 11806      2000 HP', font('sans', 32), K); mid(d, w, 192, 'BUILT NOVEMBER 1949', font('sans', 30), K); mid(d, w, 240, 'REBUILT 1978', font('sans', 24), K); put('plate', p, .4)
    p, d, w, h = page('shut', (196, 188, 160)); mid(d, w, 18, 'KEEP THIS DOOR SHUT', font('sans', 48), (140, 26, 18)); mid(d, w, 84, 'WHILE ENGINE IS RUNNING', font('sans', 38), INK); put('shut', p, .35)
    p, d, w, h = page('hot', (196, 150, 40)); mid(d, w, 14, 'CAUTION', font('sans', 60), INK); mid(d, w, 88, 'HOT SURFACES', font('sans', 42), INK); put('hot', p, .35)
    # the crew's own stickers and tape: a strip of numbers written by hand
    p, d, w, h = page('cards', (206, 198, 170)); mid(d, w, 16, 'SPEED OVER BRIDGES', font('sans', 46), INK); d.line((26, 82, w - 26, 82), INK, 4)
    for i, (a, b) in enumerate((('Mill Creek', '25'), ('Route 9 overpass', '40'), ('Ansel River', '15'), ('Tannery trestle', '10'), ('Lake causeway', '30'), ('Birch Valley yard', '10'))): y = 98 + 66 * i; d.text((34, y), a, INK, font('thin', 46)); d.text((w - 120, y), b, INK, font('sans', 48)); d.line((26, y + 60, w - 26, y + 60), (150, 144, 122), 2)
    put('cards', p, .35)
    p, d, w, h = page('lcd', (18, 30, 16)); d.text((18, 14), '160.590', (150, 235, 120), font('mono', 76)); d.text((22, 86), 'CH 32   NO SIGNAL', (110, 180, 90), font('mono', 26)); put('lcd', p, 0, .4)
    p, d, w, h = page('switches', (26, 27, 27)); d.line((0, 6, w, 6), IVORY, 2)
    for i, t in enumerate(('HEADLIGHT', 'NUMBER', 'CAB', 'GAUGE', 'STEP', 'FAN', 'WIPER', 'DEFROST')): x = i * w / 8; g = font('sans', 15); d.text((x + (w / 8 - d.textlength(t, g)) / 2, 22), t, IVORY, g); d.text((x + 38, 52), 'ON', IVORY, font('sans', 17)); d.text((x + 34, 108), 'OFF', IVORY, font('sans', 17))
    put('switches', p, .3)
    # a phone with a map: the line, a dot, no bars
    p, d, w, h = page('phone', (16, 22, 28)); d.line([(30, 340), (54, 270), (50, 200), (96, 140), (128, 60), (150, 0)], (92, 104, 112), 9); d.line([(0, 230), (180, 180)], (44, 54, 60), 6); d.polygon([(110, 230), (180, 210), (180, 330), (130, 320)], (20, 44, 66)); d.ellipse((40, 188, 66, 214), (70, 150, 230)); d.rectangle((0, 0, 180, 26), (10, 12, 14)); d.text((8, 3), '5:12', (220, 224, 226), font('sans', 17)); d.text((104, 3), 'No service', (190, 150, 120), font('sans', 13)); put('phone', p, 0, .4)
    # wet on the floor, one wet sole: hard edges, as the game cuts them
    y, x = np.mgrid[0:500, 0:500] / 500 - .5; a = 1.15 - 2.6 * np.hypot(x, y) + .5 * (field(500, 500, 90) - .5); put('wet', Image.new('RGB', (500, 500), (30, 31, 30)), .3, .5, a)
    y, x = np.mgrid[0:260, 0:120]; u, v = (x - 60) / 60, (y - 130) / 130; sole = (np.abs(u) < .74 - .22 * np.exp(-((v - .28) / .2) ** 2)) & (np.hypot(u * .8, np.maximum(0, np.abs(v) - .55) * 2.2) < .95) & ((y // 13) % 2 == 0); put('print', Image.new('RGB', (120, 260), (34, 35, 34)), .3, .4, sole.astype(float))
    im.save(folder + '/T_Engine_D.png')
if __name__ == '__main__': paint(sys.argv[1])
