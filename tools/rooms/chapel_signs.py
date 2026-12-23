"""Everything in the chapel that is written, and its dirt. SPOT as in signs.py.   python chapel_signs.py <folder>
What is cut out (letters on the wall, dirt) has alpha 0 or 255: the game cuts prints out, it does not blend them."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motel_signs import font
from textures import noise, step, flat, srgb
S = 2048
BOX = {'peace': (0, 0, 1640, 200), 'lost': (0, 204, 700, 1104), 'roll': (704, 204, 1104, 804), 'notice': (1108, 204, 1488, 704), 'open': (1492, 204, 2044, 564), 'sheet': (1492, 568, 2044, 928), 'hymns': (704, 808, 1104, 908),
       'dirtA': (0, 1536, 512, 2048), 'dirtB': (516, 1536, 1028, 2048), 'scrape': (1032, 1536, 2044, 2044), 'cover': (1108, 708, 1488, 1204), 'photo': (0, 1108, 520, 1498), 'plate': (524, 1108, 924, 1208)}
BOX.update({'num%d' % i: (704 + i * 130, 912, 704 + i * 130 + 126, 1092) for i in range(3)}); BOX.update({'pew%d' % i: (524 + i * 92, 1212, 524 + i * 92 + 88, 1300) for i in range(6)})
BOX.update({'tag%d' % i: (524 + i * 160, 1304, 524 + i * 160 + 156, 1384) for i in range(6)})
SPOT = {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in BOX.items()}
LOST = [('1887', 'Amos Trewin'), ('', 'Edw. Trewin'), ('1893', 'Jn. Maddock'), ('1902', 'Crew of the Hopewell'), ('1911', 'Saml. Pell'), ('', 'Ruth Pell'), ('1938', 'Walter Coombe'), ('1956', 'Alden Maddock'), ('1978', 'Two, unknown')]

def grime(sd, col, n=512):
    """Dirt off boots on a floor, cut out: scuffs that run up the picture, along the way people walk, and only a few crumbs."""
    y, x = np.mgrid[0:n, 0:n] / (n / 2.) - 1; g = np.exp(-(x / .50) ** 2 - (y / .62) ** 2) + .22 * noise(sd, .3, n); s = noise(sd + 2, .09, n, stretch=(.30, 3.2), rough=.8) + .30 * noise(sd + 3, .015, n)
    a = (s > 1.62 - .95 * np.clip(g, 0, 1)) & (g > .12); a |= (np.random.default_rng(sd).random((n, n)) < np.clip(g - .4, 0, 1) * .03) | (noise(sd + 5, .016, n) > 1.42 - .5 * np.clip(g, 0, 1)); a &= np.hypot(x, y) < .97
    c = srgb(flat(col, n) * (1 + .3 * noise(sd + 1, .05, n))[..., None]) * 255; return Image.fromarray(np.dstack([c, a * 255.]).clip(0, 255).astype(np.uint8), 'RGBA')

def paint(folder):
    im = Image.new('RGBA', (S, S), (120, 118, 110, 255)); r = np.random.default_rng(71); INK, BLUE = (38, 33, 34), (74, 96, 108)
    def page(k, c): a, b, e, f = BOX[k]; p = Image.new('RGB', (e - a, f - b), c); return p, ImageDraw.Draw(p)
    def aged(p, age, blur, edge):
        w, h = p.size; n = np.asarray(Image.fromarray((r.random((max(3, h // 50), max(3, w // 50))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.; q = np.asarray(p.convert('RGB').filter(ImageFilter.GaussianBlur(blur))).astype(float)
        y, x = np.mgrid[0:h, 0:w]; e = np.exp(-np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 14.); q *= 1 - (age * n + edge * e)[..., None] * np.array([.7, 1., 1.4]); q += np.round(r.normal(0, .8, (h, w, 1))); return Image.fromarray(np.clip(q, 0, 255).astype(np.uint8))
    def put(k, p, age=.18, blur=.5, edge=.25): im.paste(aged(p, age, blur, edge), BOX[k][:2])
    def mid(d, w, y, t, f, c, x0=0): d.text((x0 + (w - d.textlength(t, f)) / 2, y), t, c, f)
    # painted straight on the boards a hundred years ago, flaking off
    a, b, e, f = BOX['peace']; w, h = e - a, f - b; q = Image.new('L', (w, h)); d = ImageDraw.Draw(q); t = 'PEACE,  BE  STILL'; g = font('serif', 158); d.text(((w - d.textlength(t, g)) / 2, 8), t, 255, g); n = noise(72, .05, 2048)[:h, :w] + .5 * noise(73, .012, 2048)[:h, :w]
    q = np.asarray(q); q = np.where((q > 120) & (n < .72), 255, 0); c = np.ones((h, w, 3)) * np.array([62, 84, 98]) * (1 + .14 * noise(74, .2, 2048)[:h, :w, None]); im.paste(Image.fromarray(np.dstack([c, q]).clip(0, 255).astype(np.uint8), 'RGBA'), (a, b))
    p, d = page('lost', (44, 52, 58)); d.rectangle((18, 18, 681, 881), outline=(168, 160, 130), width=6); mid(d, 700, 44, 'LOST AT SEA', font('serif', 76), (204, 196, 166)); mid(d, 700, 134, 'from this parish', font('hand', 40), (204, 196, 166))
    for j, (y_, n_) in enumerate(LOST): d.text((60, 206 + 60 * j), y_, (190, 182, 152), font('serif', 42)); d.text((200, 204 + 60 * j), n_, (204, 196, 166), font('thin', 46))
    put('lost', p, .3)
    p, d = page('roll', (60, 44, 32)); d.rectangle((14, 14, 385, 585), outline=(150, 124, 80), width=4); mid(d, 400, 34, 'ATTENDANCE', font('serif', 46), (206, 190, 146))
    for j, (x, y) in enumerate((('On the roll', '38'), ('Last Sunday', '38'), ('Today', '38'), ('Offering', '$0.00'))): d.text((36, 134 + 108 * j), x, (206, 190, 146), font('serif', 34)); d.rectangle((234, 120 + 108 * j, 368, 192 + 108 * j), (214, 206, 180)); f_ = font('serif', 52 if j < 3 else 40); d.text((301 - d.textlength(y, f_) / 2, 126 + 108 * j + (j == 3) * 8), y, INK, f_)
    put('roll', p, .25)
    p, d = page('notice', (216, 210, 188)); mid(d, 380, 26, 'EVENING SERVICE', font('serif', 38), INK)
    for j, t in enumerate(('will face the water', 'until further notice.', '', 'Please leave your', 'keys in the plate.', 'You will not need them.')): mid(d, 380, 104 + 58 * j, t, font('pen', 38), (34, 36, 74))
    put('notice', p, .2)
    for k in ('open', 'sheet'):       # two pages of a hymn book, music and words
        p, d = page(k, (218, 210, 182))
        for s in (0, 1):
            x0 = 24 + s * 276; d.text((x0 + (0 if s == 0 else 182), 10), '214', INK, font('serif', 26)); mid(d, 228, 12, 'EVENTIDE' if s == 0 else '', font('serif', 20), INK, x0)
            for j in range(5):
                y = 48 + j * 62; [d.line((x0, y + 5 * q, x0 + 228, y + 5 * q), (70, 64, 60), 1) for q in range(5)]
                for i in range(15): u, v = x0 + 14 + i * 14.4, y + int(r.integers(0, 9)) * 2.5; d.ellipse((u - 3, v - 2.4, u + 3, v + 2.4), INK); d.line((u + 3, v, u + 3, v - 14), INK, 1)
                [d.line((x0 + 6 + i * 32, y + 32, x0 + 6 + i * 32 + int(r.integers(12, 27)), y + 32), (90, 84, 80), 3) for i in range(7)]
        d.rectangle((273, 0, 279, 360), (150, 140, 112)); put(k, p, .2)
    p, d = page('hymns', (52, 40, 30)); mid(d, 400, 14, 'HYMNS', font('serif', 66), (206, 194, 156)); put('hymns', p, .25)
    for i in range(3): p, d = page('num%d' % i, (222, 216, 192)); f_ = font('serif', 66); d.text((63 - d.textlength('214', f_) / 2, 50), '214', (26, 24, 26), f_); put('num%d' % i, p, .3)
    for i in range(6): p, d = page('pew%d' % i, (150, 116, 58)); f_ = font('serif', 62); t = str((3, 4, 5, 6, 7, 8)[i]); d.ellipse((3, 3, 85, 85), outline=(80, 58, 24), width=3); d.text((44 - d.textlength(t, f_) / 2, 8), t, (50, 34, 16), f_); put('pew%d' % i, p, .3)
    for i, t in enumerate(('Pell', 'Maddock', 'boathouse', 'No. 11', 'school', 'Trewin')): p, d = page('tag%d' % i, (196, 180, 140)); mid(d, 156, 18, t, font('pen', 34), INK); put('tag%d' % i, p)
    p, d = page('cover', (22, 30, 38)); d.rectangle((26, 26, 353, 469), outline=(150, 126, 70), width=4); mid(d, 380, 150, 'HYMNS', font('serif', 74), (176, 150, 88)); mid(d, 380, 240, 'for those', font('hand', 40), (176, 150, 88)); mid(d, 380, 290, 'at sea', font('hand', 40), (176, 150, 88)); put('cover', p, .3)
    p, d = page('photo', (150, 146, 132)); d.rectangle((0, 250, 520, 390), (112, 110, 100)); d.polygon([(150, 250), (150, 130), (260, 50), (370, 130), (370, 250)], (206, 204, 192)); d.rectangle((240, 176, 280, 250), (60, 58, 54)); d.rectangle((246, 14, 274, 70), (206, 204, 192)); d.line((0, 236, 520, 232), (84, 84, 80), 3)
    for i in range(16): x = 30 + i * 29 + r.uniform(-4, 4); y = 262 + r.uniform(-8, 8); g_ = int(r.integers(30, 80)); d.rounded_rectangle((x, y + 14, x + 20, y + 70), 6, (g_, g_, g_)); d.ellipse((x + 4, y, x + 17, y + 15), (120, 116, 104))      # all with their backs to the camera
    put('photo', p, .3, 1.0)
    p, d = page('plate', (150, 116, 58)); mid(d, 400, 22, 'GIVEN BY THE FLEET', font('serif', 34), (44, 30, 14)); put('plate', p, .3)
    for k, sd, col in (('dirtA', 81, (.105, .098, .09)), ('dirtB', 82, (.20, .20, .195))): im.paste(grime(sd, col), BOX[k][:2])
    # what the feet of the pews scratched into the floor when they were dragged round
    q = Image.new('L', (1012, 508)); d = ImageDraw.Draw(q)
    for R_, w_ in ((420, 5), (430, 3), (412, 2), (300, 4), (309, 2), (180, 3)): d.arc((506 - R_ - 60, 500 - R_, 506 + R_ - 60, 500 + R_), 186, 352, 255, w_)
    q = (np.asarray(q) > 100) & (noise(85, .06, 1024)[:508, :1012] < .55); im.paste(Image.fromarray(np.dstack([np.ones((508, 1012, 3)) * np.array([176, 160, 134]), q * 255.]).astype(np.uint8), 'RGBA'), BOX['scrape'][:2])
    im.save(folder + '/T_Chapel_D.png')
if __name__ == '__main__': paint(sys.argv[1])
