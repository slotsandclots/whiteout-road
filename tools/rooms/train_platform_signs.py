"""Small plates on the open ends of the coaches, and what boots leave in the snow of a deck. SPOT as in signs.py. python train_platform_signs.py <folder>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs import font
S = 1024
BOX = {'step': (0, 0, 420, 90), 'moving': (0, 94, 420, 274), 'num0': (424, 0, 664, 120), 'num1': (424, 124, 664, 244), 'brake': (668, 0, 1008, 90), 'number': (0, 278, 520, 438), 'print': (524, 278, 644, 538), 'pin': (668, 94, 1008, 244), 'rust': (0, 542, 460, 1002)}
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
def paint(folder):
    im = Image.new('RGBA', (S, S), (60, 62, 62, 0)); r = np.random.default_rng(31); INK, IV = (24, 24, 26), (214, 206, 178)
    def field(w, h, cell): return np.asarray(Image.fromarray((r.random((max(3, h // cell), max(3, w // cell))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p), e - a, f - b
    def put(k, p, age=.3, blur=.5, alpha=None):
        w, h = p.size; q = np.asarray(p.filter(ImageFilter.GaussianBlur(blur))).astype(float); q *= 1 - (age * field(w, h, 40))[..., None] * np.array([.8, 1.0, 1.25]); a = np.ones((h, w)) if alpha is None else alpha; im.paste(Image.fromarray(np.dstack([np.clip(q, 0, 255), 255 * (a > .5)]).astype(np.uint8), 'RGBA'), BOX[k][:2])
    def mid(d, w, y, t, f, c): d.text(((w - d.textlength(t, f)) / 2, y), t, c, f)
    p, d, w, h = page('step', (188, 142, 36)); mid(d, w, 22, 'WATCH YOUR STEP', font('sans', 42), INK); put('step', p)
    p, d, w, h = page('moving', (200, 192, 166)); d.rectangle((6, 6, w - 7, h - 7), None, (140, 28, 20), 4); [mid(d, w, 22 + 46 * i, t, font('sans', s), c) for i, (t, s, c) in enumerate((('DO NOT STAND HERE', 38, (140, 28, 20)), ('WHILE THE TRAIN', 34, INK), ('IS MOVING', 34, INK)))]; put('moving', p)
    for i, t in enumerate(('2107', '2112')): p, d, w, h = page('num%d' % i, (22, 34, 28)); mid(d, w, 8, t, font('serif', 92), IV); put('num%d' % i, p, .2)
    p, d, w, h = page('brake', (120, 26, 20)); mid(d, w, 20, 'HAND BRAKE', font('sans', 46), IV); put('brake', p)
    p, d, w, h = page('pin', (196, 150, 40)); mid(d, w, 16, 'LIFT PIN ONLY', font('sans', 42), INK); mid(d, w, 80, 'WITH SLACK IN', font('sans', 38), INK); put('pin', p)
    y, x = np.mgrid[0:260, 0:120]; u, v = (x - 60) / 60, (y - 130) / 130; sole = (np.abs(u) < .74 - .22 * np.exp(-((v - .28) / .2) ** 2)) & (np.hypot(u * .8, np.maximum(0, np.abs(v) - .55) * 2.2) < .95) & ((y // 13) % 2 == 0); put('print', Image.new('RGB', (120, 260), (118, 128, 142)), .2, .4, sole.astype(float))
    im.save(folder + '/T_Plat_D.png')
if __name__ == '__main__': paint(sys.argv[1])
