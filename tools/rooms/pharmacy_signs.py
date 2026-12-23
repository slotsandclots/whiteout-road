"""Everything in the pharmacy that is printed or written: packs, labels, cards, bags with names, signs, scratches and wet boot prints.
Also the tools for it (rows, Atlas, front, hand), which gas_shop_signs.py uses too. SPOT as in signs.py.   python pharmacy_signs.py <folder>"""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = 2048; F = '/usr/share/fonts/'
FACE = {'sans': 'truetype/liberation/LiberationSans-Bold.ttf', 'plain': 'truetype/liberation/LiberationSans-Regular.ttf', 'black': 'opentype/inter/InterDisplay-ExtraBold.otf', 'it': 'opentype/inter/InterDisplay-BoldItalic.otf', 'light': 'opentype/inter/InterDisplay-Medium.otf',
        'serif': 'truetype/liberation/LiberationSerif-Bold.ttf', 'slab': 'truetype/crosextra/Caladea-Regular.ttf', 'round': 'truetype/crosextra/Carlito-Bold.ttf', 'mono': 'truetype/liberation/LiberationMono-Bold.ttf', 'hand': 'truetype/crosextra/Carlito-BoldItalic.ttf', 'script': 'truetype/liberation/LiberationSerif-Italic.ttf'}
def font(n, s): return ImageFont.truetype(F + FACE[n], max(6, int(s)))
INK, PAPER, WHITE = (34, 34, 46), (226, 222, 208), (238, 238, 232)

def rows(sizes, S=S, gap=4):
    """Puts pictures of all sizes in rows on one sheet, the tall ones first. Gives {name: (x0, y0, x1, y1)}."""
    B = {}; x = y = h = 0
    for k, (w, t) in sorted(sizes.items(), key=lambda q: (-q[1][1], -q[1][0], q[0])):
        if x + w > S: x = 0; y += h + gap; h = 0
        B[k] = (x, y, x + w, y + t); x += w + gap; h = max(h, t)
    assert y + h <= S, 'sheet is full: %d' % (y + h); return B
def spots(B, S=S): return {k: ((a + 2) / S, 1 - (d - 2) / S, (c - 2) / S, 1 - (b + 2) / S) for k, (a, b, c, d) in B.items()}

class Atlas:
    def __init__(self, box, seed): self.B, self.im, self.r = box, Image.new('RGBA', (S, S), (90, 88, 82, 255)), np.random.default_rng(seed)
    def page(self, k, c):
        """A clean page, twice as large as it will be."""
        a, b, e, f = self.B[k]; p = Image.new('RGBA', (2 * (e - a), 2 * (f - b)), (*c[:3], c[3] if len(c) > 3 else 255)); return p, ImageDraw.Draw(p), p.size[0], p.size[1]
    def put(self, k, p, age=.10, edge=.12, blur=0):
        a, b, e, f = self.B[k]; w, h = e - a, f - b; p = p.resize((w, h), 1)
        if blur: p = p.filter(ImageFilter.GaussianBlur(blur))
        n = np.asarray(Image.fromarray((self.r.random((max(3, h // 40), max(3, w // 40))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0; q = np.asarray(p).astype(float).copy(); y, x = np.mgrid[0:h, 0:w]; rim = np.exp(-np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / 3.0)
        q[..., :3] *= 1 - (age * n + edge * rim)[..., None] * np.array([.8, 1.0, 1.25]); q[..., :3] += self.r.normal(0, 1.2, (h, w, 1)); q = np.clip(q, 0, 255).astype(np.uint8); q[..., :3] &= 0xFC; self.im.paste(Image.fromarray(q, 'RGBA'), (a, b))      # little noise and steps of four: the file is a third smaller

def mid(d, w, y, t, f, c, x0=0): d.text((x0 + (w - d.textlength(t, f)) / 2, y), t, c, f)
def fit(d, w, t, face, s):
    """The largest letters, up to s, with which t is no wider than w."""
    f = font(face, s)
    while d.textlength(t, f) > w and s > 8: s *= .94; f = font(face, s)
    return f
def hand(p, x, y, t, s, c=INK, r=None, lean=3):
    """Written by hand: every letter sits and leans a little differently."""
    r = r or random.Random(t); f = font('hand', s)
    for ch in t:
        w = f.getlength(ch)
        if ch != ' ':
            g = Image.new('RGBA', (int(w + s), int(s * 1.7)), (*c, 0)); ImageDraw.Draw(g).text((s * .4, s * .2), ch, (*c, 255), f); g = g.rotate(r.uniform(-lean, lean + 2), 3); p.alpha_composite(g, (max(0, int(x - s * .4)), max(0, int(y - s * .2 + r.uniform(-.05, .05) * s))))
        x += w * r.uniform(.92, 1.06) + s * .02
    return x

def grime(A, k, c, most=.62, seed=3):
    """A trodden, dried stain: fine grains, thinner and thinner to its edge. The game cuts at one alpha, so it fades by having fewer grains, and their colour is close to the floor's."""
    a, b, e, f = A.B[k]; n = e - a; r = np.random.default_rng(seed); G = Image.fromarray((r.random((n, n)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)); g = np.asarray(G).astype(float).ravel(); g = (np.argsort(np.argsort(g)) / g.size).reshape(n, n)
    cloud = sum(w * np.asarray(Image.fromarray((r.random((q, q)) * 255).astype(np.uint8)).resize((n, n), 3)) / 255.0 for q, w in ((5, .5), (13, .3), (34, .2))); y, x = np.mgrid[0:n, 0:n] / (n / 2) - 1; d = most * np.clip(1.15 - np.hypot(x, y) * 1.2, 0, 1) ** 1.3 * np.clip(.25 + 1.5 * (cloud - .25), 0, 1.2)
    q = np.zeros((n, n, 4), np.uint8); q[..., :3] = np.clip(np.array(c) * (1.12 - .3 * cloud[..., None]), 0, 255); q[..., 3] = 255 * np.clip((d - g) * 7 + .5, 0, 1) * (d > .01); A.im.paste(Image.fromarray(q, 'RGBA'), (a, b))
def smears(A, k, c, most=.5, seed=3):
    """Dirt drawn out along the way people go: thin streaks along the width of the picture, a few grains between them. Lay it with its width along the walk."""
    a, b, e, f = A.B[k]; w, h = e - a, f - b; r = np.random.default_rng(seed); g = r.random((h, w)); q = np.zeros((h, w))
    for i, s in ((44, .5), (18, .38)): c0 = np.cumsum(np.pad(np.concatenate([g, g], 1), ((0, 0), (1, 0))), 1); m = (c0[:, i:i + w] - c0[:, :w]) / i; q += s * (np.argsort(np.argsort(m.ravel())).reshape(h, w) / m.size); g = r.random((h, w))
    q = np.asarray(Image.fromarray((np.clip(q / .88, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.7))) / 255.0; q = np.argsort(np.argsort((q + 1e-6 * g).ravel())).reshape(h, w) / q.size
    cloud = sum(v * np.asarray(Image.fromarray((r.random((n, max(2, n // 3))) * 255).astype(np.uint8)).resize((w, h), 3)) / 255.0 for n, v in ((9, .6), (24, .4))); y, x = np.mgrid[0:h, 0:w]; x, y = x / (w / 2) - 1, y / (h / 2) - 1
    d = most * np.clip(1.1 - np.hypot(x, y) * 1.12, 0, 1) ** .8 * np.clip(2.4 * (cloud - .32), 0, 1.2); al = np.maximum(np.clip((d - q) * 9 + .5, 0, 1) * (d > .01), (g < .05 * d)); p = np.zeros((h, w, 4), np.uint8); p[..., :3] = np.clip(np.array(c) * (1.10 - .22 * cloud[..., None]), 0, 255); p[..., 3] = 255 * al; A.im.paste(Image.fromarray(p, 'RGBA'), (a, b))
def worn(p, r, n=900, most=9):
    """Takes grains out of a print, so that it looks trodden off and dried."""
    d = ImageDraw.Draw(p); w, h = p.size
    for _ in range(n): x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(2, most) * (1.6 if r.random() < .1 else 1); d.ellipse((x, y, x + q, y + q * r.uniform(.4, 1)), (90, 85, 75, 0))

def dark(c, k=.6): return tuple(int(v * k) for v in c)
def motif(d, kind, x, y, s, c, c2):
    """A small picture for a pack. x, y: its middle, s: half its size."""
    e = lambda q, col: d.ellipse(q, col)
    if kind == 'cross': d.rectangle((x - s * .32, y - s, x + s * .32, y + s), c); d.rectangle((x - s, y - s * .32, x + s, y + s * .32), c)
    elif kind == 'leaf': d.polygon([(x + s * math.cos(t) * (.45 + .25 * math.sin(t)), y + s * math.sin(t)) for t in np.linspace(0, 6.2, 30)], c); d.line((x, y - s, x, y + s * 1.2), c2, max(2, int(s * .08)))
    elif kind == 'drop': d.polygon([(x, y - s)] + [(x + s * .62 * math.cos(t), y + s * .35 + s * .62 * math.sin(t)) for t in np.linspace(-.5, math.pi + .5, 24)], c); e((x - s * .3, y + s * .2, x - s * .05, y + s * .55), c2)
    elif kind == 'moon': e((x - s, y - s, x + s, y + s), c); e((x - s * .4, y - s * 1.05, x + s * 1.3, y + s * .65), c2)
    elif kind == 'bear': [e((x + k * s * .7 - s * .35, y - s, x + k * s * .7 + s * .35, y - s * .3), c) for k in (-1, 1)]; e((x - s * .9, y - s * .75, x + s * .9, y + s), c); e((x - s * .4, y, x + s * .4, y + s * .7), c2); [e((x + k * s * .38 - s * .09, y - s * .22, x + k * s * .38 + s * .09, y - s * .04), (30, 24, 20)) for k in (-1, 1)]; e((x - s * .13, y + s * .1, x + s * .13, y + s * .3), (30, 24, 20))
    elif kind == 'eye': d.polygon([(x + s * 1.2 * math.cos(t), y + s * .6 * math.sin(t) * abs(math.sin(t)) ** .3) for t in np.linspace(0, 6.2, 40)], c); e((x - s * .42, y - s * .42, x + s * .42, y + s * .42), c2)
    elif kind == 'pill': d.rounded_rectangle((x - s, y - s * .4, x + s, y + s * .4), s * .4, c); d.rounded_rectangle((x - s, y - s * .4, x, y + s * .4), s * .4, c2); d.rectangle((x - s * .4, y - s * .4, x, y + s * .4), c2)
    elif kind == 'strip': [(d.rounded_rectangle((x - s, y + (i - 1) * s * .6 - s * .2, x + s, y + (i - 1) * s * .6 + s * .2), s * .2, c), d.rectangle((x - s * .3, y + (i - 1) * s * .6 - s * .2, x + s * .3, y + (i - 1) * s * .6 + s * .2), c2)) for i in range(3)]
    elif kind == 'sun': [d.polygon([(x + s * .5 * math.cos(t - .2), y + s * .5 * math.sin(t - .2)), (x + s * 1.1 * math.cos(t), y + s * 1.1 * math.sin(t)), (x + s * .5 * math.cos(t + .2), y + s * .5 * math.sin(t + .2))], c) for t in np.linspace(0, 6.283, 13)[:-1]]; e((x - s * .55, y - s * .55, x + s * .55, y + s * .55), c)
    elif kind == 'wave': [d.line([(x - s + 2 * s * i / 20, y + (k - 1) * s * .5 + s * .18 * math.sin(i * .95)) for i in range(21)], c, max(3, int(s * .16))) for k in range(3)]
    elif kind == 'tooth': d.polygon([(x - s * .7, y - s * .8), (x, y - s * .6), (x + s * .7, y - s * .8), (x + s * .75, y), (x + s * .4, y + s), (x + s * .15, y + s * .2), (x - s * .15, y + s * .2), (x - s * .4, y + s), (x - s * .75, y)], c)
    elif kind == 'peak': d.polygon([(x - s * 1.2, y + s * .7), (x - s * .3, y - s * .8), (x + s * .15, y - s * .1), (x + s * .5, y - s * .5), (x + s * 1.2, y + s * .7)], c); d.polygon([(x - s * .3, y - s * .8), (x - s * .55, y - s * .35), (x - s * .25, y - s * .45), (x - s * .05, y - s * .4)], c2)
    elif kind == 'bean': e((x - s, y - s * .62, x + s, y + s * .62), c); d.line([(x - s * .8, y + s * .1), (x - s * .2, y - s * .12), (x + s * .2, y + s * .12), (x + s * .8, y - s * .1)], c2, max(3, int(s * .13)))
    elif kind == 'nuts': [(e((x + a * s - s * .42, y + b * s - s * .55, x + a * s + s * .42, y + b * s + s * .55), c), d.arc((x + a * s - s * .25, y + b * s - s * .4, x + a * s + s * .25, y + b * s + s * .4), 90, 270, c2, 3)) for a, b in ((-.55, .2), (.5, .3), (0, -.35))]
    elif kind == 'bolt': d.polygon([(x + s * .3, y - s), (x - s * .6, y + s * .15), (x - s * .05, y + s * .15), (x - s * .3, y + s), (x + s * .6, y - s * .2), (x + s * .05, y - s * .2)], c)
    elif kind == 'chip': [e((x + a * s - s * .55, y + b * s - s * .4, x + a * s + s * .55, y + b * s + s * .4), c if i % 2 else c2) for i, (a, b) in enumerate(((-.4, .3), (.4, .2), (0, -.2), (-.5, -.35), (.45, -.4)))]
    elif kind == 'square': d.rectangle((x - s * .9, y - s * .6, x + s * .3, y + s * .6), c); d.rectangle((x - s * .2, y - s * .4, x + s, y + s * .8), c2)
    elif kind == 'fish': d.polygon([(x - s, y), (x - s * .4, y - s * .45), (x + s * .4, y - s * .35), (x + s * .7, y), (x + s * 1.1, y - s * .45), (x + s * 1.1, y + s * .45), (x + s * .7, y), (x + s * .4, y + s * .35), (x - s * .4, y + s * .45)], c)

def front(A, k, base, ink, name, sub, kind='cross', style=0, c2=WHITE, foot='', name2=None):
    """The face of a pack. A rim of plain colour goes round it: the sides of the box take theirs from there."""
    p, d, w, h = A.page(k, base); e = 14; face = ('black', 'it', 'serif', 'round')[style % 4]; tall = h > w * 1.1
    if style in (0, 4): d.rectangle((e, h * .60, w - e, h - e), ink); d.line((e, h * .60, w - e, h * .60), c2, 6)
    if style in (1, 5): d.polygon([(e, h * .34), (w - e, h * .12), (w - e, h * .62), (e, h * .80)], ink)
    if style in (2, 6): d.rectangle((e, e, w - e, h * .30), ink); d.rectangle((e, h - e - h * .10, w - e, h - e), ink)
    if style in (3, 7): d.ellipse((w * .10, h * .30, w * .90, h * .30 + min(w * .8, h * .6)), ink)
    lum = lambda c: c[0] * .3 + c[1] * .6 + c[2] * .1; on = WHITE if lum(ink) < 130 else INK; off = WHITE if lum(base) < 130 else INK
    ny = {0: .08, 1: .36, 2: .06, 3: .07}[style % 4] * h; nc = {0: ink if abs(lum(ink) - lum(base)) > 50 else off, 1: on, 2: on, 3: ink if abs(lum(ink) - lum(base)) > 50 else off}[style % 4]
    f = fit(d, w - 5 * e, name, face, h * (.17 if tall else .24)); mid(d, w, ny, name, f, nc); t = f.size
    if name2: mid(d, w, ny + t * 1.02, name2, f, nc); t *= 2
    if style % 4 == 1: motif(d, kind, w * .5, h * .20, min(w, h) * (.13 if tall else .14), ink, c2); mid(d, w, h * .82, sub, fit(d, w - 5 * e, sub, 'light', h * .075), off)
    elif style % 4 == 3: motif(d, kind, w * .5, h * .30 + min(w * .8, h * .6) * .5, min(w, h) * .19, c2, base); mid(d, w, h * .90, sub, fit(d, w - 5 * e, sub, 'light', h * .065), off)
    elif style % 4 == 2: motif(d, kind, w * .5, h * .60 - (0 if tall else h * .05), min(w, h) * (.21 if tall else .17), ink, c2); mid(d, w, h * .32, sub, fit(d, w - 5 * e, sub, 'light', h * .075), off)
    else: mid(d, w, ny + t * 1.18, sub, fit(d, w - 5 * e, sub, 'light', h * (.07 if tall else .10)), off); motif(d, kind, w * (.5 if tall else .24), h * .79, min(w, h) * .13, c2, ink)
    if foot: mid(d, w, h * .925 if style % 4 != 0 else h * .905, foot, fit(d, w * .7, foot, 'plain', h * .05), on if style % 4 in (0, 2) else off)
    A.put(k, p, .10, .10)

# ---------------------------------------------------------------- the pharmacy
RED, BLUE, GREEN, TEAL, GOLD, PINK, NAVY, ORANGE, VIOLET, CREAM = (176, 34, 30), (36, 82, 156), (30, 112, 66), (18, 116, 122), (206, 154, 34), (206, 96, 120), (22, 34, 78), (212, 102, 26), (92, 56, 128), (232, 224, 200)
TALL = {     # packs that stand, 170 x 240: base, ink, name, line below, picture, style, second name
    'cough': (WHITE, RED, 'Husherel', 'cough syrup  ·  cherry', 'drop', 0), 'child': ((248, 214, 120), ORANGE, 'Little Bear', "children's fever & pain", 'bear', 3), 'cold': (WHITE, BLUE, 'Coldrun', 'day · cold & flu relief', 'sun', 1), 'night': (NAVY, VIOLET, 'Coldrun', 'night · cold & flu', 'moon', 3),
    'sleep': ((44, 40, 92), (120, 130, 200), 'Dormivel', 'sleep aid  ·  24 tablets', 'moon', 2), 'allergy': (WHITE, GREEN, 'Pollenine', 'allergy  ·  non-drowsy', 'leaf', 1), 'stomach': ((222, 236, 226), TEAL, 'Settlemint', 'antacid  ·  chewable', 'wave', 0), 'vita': ((240, 190, 60), ORANGE, 'Sundaily', 'vitamin D  ·  winter', 'sun', 2),
    'sooth': (WHITE, PINK, 'Ointrel', 'skin & burn cream', 'drop', 3), 'pain': (WHITE, RED, 'Ombrexin', 'pain relief  ·  500 mg', 'pill', 0), 'hair': ((60, 34, 40), GOLD, 'Marlowe', 'hair colour  ·  chestnut', 'wave', 2), 'joint': ((210, 222, 234), NAVY, 'Hingewell', 'joint support', 'cross', 1)}
WIDE = {     # packs that lie, 236 x 130
    'plaster': (WHITE, RED, 'Holdfast', '40 plasters', 'strip', 0), 'gauze': ((206, 222, 236), BLUE, 'Whitefold', 'sterile gauze · 10', 'cross', 2), 'paste': (WHITE, TEAL, 'Brightwell', 'toothpaste', 'tooth', 1), 'eye': ((226, 240, 246), BLUE, 'Clarivue', 'eye drops', 'eye', 0), 'tape': (CREAM, GREEN, 'Tack & Mend', 'surgical tape', 'strip', 2), 'soap': ((232, 206, 212), VIOLET, 'Quillan', 'plain soap', 'wave', 1), 'lozenge': ((236, 210, 90), RED, 'Throaties', 'honey & lemon', 'drop', 0), 'tissue': ((160, 196, 214), WHITE, 'Softly', '120 tissues', 'leaf', 2)}
LABEL = {'lab1': (WHITE, RED, 'OMBREXIN', '100 tablets'), 'lab2': ((240, 196, 70), ORANGE, 'SUNDAILY', 'multivitamin'), 'lab3': (GREEN, WHITE, 'POLLENINE', 'syrup'), 'lab4': (BLUE, WHITE, 'RINSEWELL', 'mouthwash'), 'lab5': (WHITE, TEAL, 'SETTLEMINT', 'liquid'), 'lab6': ((90, 60, 44), CREAM, 'MARLOWE', 'shampoo')}
PEOPLE = [('WHITLOCK', 'Edith', 'Rx 40718'), ('BARROWS', 'Leon', 'Rx 40722'), ('TANNER', 'Baby', 'Rx 40725'), ('OYELARAN', 'Grace', 'Rx 40731'), ('MACREADY', 'Paul', 'Rx 40733'), ('SORLEY', 'Ida', 'Rx 40736'), ('FENWICK', 'June', 'Rx 40740'), ('DELACROIX', 'Amos', 'Rx 40741')]
CARDS = [('Get Well', 'Soon', (214, 232, 214), GREEN, 'leaf'), ('Thinking', 'of You', (224, 214, 236), VIOLET, 'wave'), ('Happy', 'Birthday', (250, 220, 120), RED, 'sun'), ('With', 'Sympathy', (214, 216, 222), NAVY, 'leaf'), ('Season\'s', 'Greetings', (150, 28, 30), CREAM, 'peak'), ('Miss', 'You', (206, 224, 240), BLUE, 'moon'), ('It\'s a', 'Girl', (244, 206, 214), PINK, 'bear'), ('Come', 'Home Soon', (232, 224, 206), (110, 70, 40), 'peak')]
SIZES = {**{k: (170, 240) for k in TALL}, **{k: (236, 130) for k in WIDE}, **{k: (250, 100) for k in LABEL}, **{'bag%d' % i: (200, 220) for i in range(8)}, **{'card%d' % i: (150, 210) for i in range(8)},
         'staff': (360, 240), 'rx': (900, 96), 'dropoff': (420, 100), 'pickup': (420, 100), 'cat1': (560, 74), 'cat2': (560, 74), 'cat3': (560, 74), 'aisle1': (300, 170), 'aisle2': (300, 170), 'hours': (250, 330), 'back10': (300, 210), 'serving': (240, 130), 'bp': (260, 250), 'poster': (330, 460), 'privacy': (330, 220),
         'prices': (500, 44), 'keys': (420, 140), 'ticket': (90, 130), 'steps': (200, 330), 'steps2': (200, 330), 'steps3': (200, 330), 'leaflet': (150, 200), 'clock': (240, 240), 'store': (620, 110), 'sale': (200, 120), 'pad': (150, 200), 'grime': (420, 420), 'blank': (40, 40)}
BOX = rows(SIZES); SPOT = spots(BOX)

def paint(folder):
    A = Atlas(BOX, 31); r = random.Random(12); page, put = A.page, A.put
    for k, (b, i, n, s, m, st) in TALL.items(): front(A, k, b, i, n, s, m, st, CREAM if b == WHITE else WHITE)
    for k, (b, i, n, s, m, st) in WIDE.items(): front(A, k, b, i, n, s, m, st)
    for k, (b, i, n, s) in LABEL.items(): p, d, w, h = page(k, b); d.rectangle((0, 0, w, 16), i); d.rectangle((0, h - 16, w, h), i); mid(d, w, 40, n, fit(d, w * .5, n, 'black', 64), i); mid(d, w, 116, s, font('light', 34), i); [d.rectangle((q, 40 + 12 * j, q + 90 - 7 * (j * j % 5), 44 + 12 * j), i) for q in (20, w - 120) for j in range(9)]; put(k, p, .1, .05)
    for i, (a, b, c) in enumerate(PEOPLE):       # white paper bags, folded over, a label stapled on
        p, d, w, h = page('bag%d' % i, (232, 230, 222)); d.rectangle((0, 60, w, 64), (196, 194, 186)); [d.line((r.uniform(0, w), r.uniform(70, h), r.uniform(0, w), r.uniform(70, h)), (214, 212, 204), 3) for _ in range(9)]
        x, y = 50 + r.randint(-14, 14), 116; d.rectangle((x, y, x + 300, y + 210), (250, 248, 240), (170, 170, 164), 2); d.rectangle((x, y, x + 300, y + 30), GREEN); d.text((x + 10, y + 3), 'HOLLIN & DAUGHTER', WHITE, font('sans', 22)); f = fit(d, 280, a, 'mono', 58); d.text((x + 10, y + 40), a, INK, f); d.text((x + 10, y + 98), b, INK, font('mono', 40)); d.text((x + 10, y + 144), c, INK, font('mono', 26)); [d.rectangle((x + 10 + 7 * j, y + 176, x + 10 + 7 * j + r.choice((2, 3, 5)), y + 202), INK) for j in range(30)]
        d.line((w / 2 - 14, 40, w / 2 + 14, 42), (120, 120, 126), 5)
        if i == 2: motif(d, 'bear', w - 64, h - 60, 40, (222, 150, 60), CREAM)      # somebody drew on this one
        put('bag%d' % i, p, .14, .12)
    for i, (a, b, c, k, m) in enumerate(CARDS): p, d, w, h = page('card%d' % i, c); d.rectangle((16, 16, w - 16, h - 16), None, k, 4); motif(d, m, w / 2, h * .36, 62, k, c); mid(d, w, h * .60, a, fit(d, w - 50, a, 'script', 66), k); mid(d, w, h * .76, b, fit(d, w - 50, b, 'script', 66), k); put('card%d' % i, p, .08, .15)
    p, d, w, h = page('staff', (226, 222, 206)); d.rectangle((14, 14, w - 14, h - 14), None, RED, 10); mid(d, w, 44, 'DISPENSARY', fit(d, w - 80, 'DISPENSARY', 'black', 110), RED); mid(d, w, 176, 'AUTHORIZED STAFF ONLY', fit(d, w - 80, 'AUTHORIZED STAFF ONLY', 'sans', 60), INK); mid(d, w, 266, 'This door is locked at all times.', font('plain', 36), INK); mid(d, w, 322, 'No narcotics are kept in the front.', font('plain', 36), INK); mid(d, w, 386, 'H. HOLLIN, R.Ph.', font('mono', 40), INK); put('staff', p, .3, .3)
    p, d, w, h = page('rx', (30, 88, 62)); mid(d, w, 34, 'PRESCRIPTIONS', font('black', 126), WHITE); put('rx', p, .2, .2)
    for k, t in (('dropoff', 'DROP OFF'), ('pickup', 'PICK UP')): p, d, w, h = page(k, (232, 228, 212)); d.rectangle((0, 0, w, 14), GREEN); mid(d, w, 36, t, font('black', 118), (24, 84, 58)); put(k, p, .2, .2)
    for k, t in (('cat1', 'COUGH  ·  COLD  ·  FEVER'), ('cat2', 'VITAMINS  &  REST'), ('cat3', 'FIRST AID  &  SKIN')): p, d, w, h = page(k, (34, 96, 70)); mid(d, w, 26, t, fit(d, w - 80, t, 'light', 88), (226, 226, 208)); put(k, p, .25, .2)
    for k, n, t in (('aisle1', '1', ('Pain & fever', 'Stomach', 'Sleep')), ('aisle2', '2', ('First aid', 'Eyes & teeth', 'Soap'))): p, d, w, h = page(k, (228, 226, 212)); d.rectangle((0, 0, 170, h), (30, 88, 62)); mid(d, 170, 70, n, font('black', 190), WHITE); [d.text((200, 40 + 92 * j), a, INK, font('light', 62)) for j, a in enumerate(t)]; put(k, p, .2, .2)
    p, d, w, h = page('hours', (24, 30, 30)); mid(d, w, 30, 'HOURS', font('black', 90), CREAM); [(d.text((40, 170 + 74 * j), a, CREAM, font('light', 46)), d.text((w - 40 - d.textlength(b, font('light', 46)), 170 + 74 * j), b, CREAM, font('light', 46))) for j, (a, b) in enumerate((('Mon-Fri', '8 - 8'), ('Saturday', '9 - 6'), ('Sunday', '10 - 4'), ('Holidays', 'call')))]; mid(d, w, 520, 'We deliver to', font('script', 56), CREAM); mid(d, w, 580, 'the whole valley.', font('script', 56), CREAM); put('hours', p)
    p, d, w, h = page('back10', (238, 232, 206)); hand(p, 60, 60, 'BACK IN', 120, (28, 40, 120)); hand(p, 60, 190, '10 MINUTES', 100, (28, 40, 120)); hand(p, 330, 320, '- Joan', 70, (28, 40, 120)); [d.rectangle((q, 0, q + 90, 34), (200, 190, 150, 255)) for q in (40, w - 130)]; put('back10', p, .1, .2)
    p, d, w, h = page('serving', (20, 20, 22)); mid(d, w, 16, 'NOW SERVING', font('sans', 46), CREAM); mid(d, w, 70, '47', font('mono', 170), (92, 26, 20)); put('serving', p)
    p, d, w, h = page('bp', (214, 220, 222)); d.rectangle((20, 20, w - 20, 110), BLUE); mid(d, w, 32, 'CHECK YOUR PRESSURE', fit(d, w - 80, 'CHECK YOUR PRESSURE', 'black', 60), WHITE); d.rectangle((60, 140, w - 60, 330), (16, 20, 18)); [d.text((80, 160 + 54 * j), a, (60, 70, 64), font('mono', 40)) for j, a in enumerate(('SYS  ---', 'DIA  ---', 'PULSE --'))]; mid(d, w, 350, 'Sit still. Feet flat. Breathe.', font('light', 32), INK); d.ellipse((w / 2 - 40, 400, w / 2 + 40, 480), GREEN); mid(d, w, 420, 'START', font('sans', 22), WHITE); put('bp', p, .2)
    p, d, w, h = page('poster', (40, 104, 128)); d.rectangle((0, h * .62, w, h), (228, 224, 208)); motif(d, 'peak', w / 2, h * .36, 210, (210, 224, 230), WHITE); motif(d, 'cross', w / 2, h * .13, 66, WHITE, WHITE); mid(d, w, h * .64, 'WINTER', font('black', 130), (24, 70, 92)); mid(d, w, h * .77, 'IS LONG', font('black', 110), (24, 70, 92)); mid(d, w, h * .90, 'Get your flu shot. Walk in, any day.', fit(d, w - 60, 'Get your flu shot. Walk in, any day.', 'light', 48), INK); put('poster', p, .2, .2)
    p, d, w, h = page('privacy', (232, 230, 218)); mid(d, w, 40, 'PLEASE WAIT HERE', fit(d, w - 60, 'PLEASE WAIT HERE', 'black', 70), GREEN); [mid(d, w, 160 + 60 * j, t, font('light', 44), INK) for j, t in enumerate(('One customer at the', 'counter at a time.', 'Thank you.'))]; put('privacy', p, .2)
    p, d, w, h = page('prices', (206, 206, 196)); x = 0
    while x < w: q = r.randint(90, 130); d.rectangle((x + 8, 6, x + q, h - 6), r.choice((WHITE, WHITE, (244, 220, 90)))); d.text((x + 14, 8), '%d.%d9' % (r.randint(1, 18), r.randint(0, 9)), INK, font('sans', 34)); [d.rectangle((x + 14 + 6 * j, 54, x + 17 + 6 * j, 76), INK) for j in range(12)]; x += q + 10
    put('prices', p, .15, 0)
    p, d, w, h = page('keys', (30, 31, 34)); [d.rounded_rectangle((14 + 54 * i + 12 * (j % 3), 14 + 52 * j, 60 + 54 * i + 12 * (j % 3), 60 + 52 * j), 7, (62, 63, 66)) for j in range(5) for i in range(15) if 60 + 54 * i + 12 * (j % 3) < w]; put('keys', p, .1, 0)
    p, d, w, h = page('ticket', (240, 206, 200)); mid(d, w, 20, 'NO.', font('sans', 36), RED); mid(d, w, 70, '48', font('mono', 120), INK); put('ticket', p)
    p, d, w, h = page('steps', (34, 33, 32, 0))      # one wet boot print, toes up
    d.ellipse((90, 40, 310, 380), (88, 83, 73, 255)); d.ellipse((116, 420, 284, 630), (88, 83, 73, 255)); d.polygon([(130, 330), (270, 330), (262, 460), (138, 460)], (88, 83, 73, 255)); [d.line((70, 80 + 44 * j, 330, 96 + 44 * j), (30, 29, 28, 0), 13) for j in range(13)]; [d.ellipse((x, y, x + q, y + q), (30, 29, 28, 0)) for x, y, q in ((r.uniform(80, 300), r.uniform(50, 600), r.uniform(8, 34)) for _ in range(26))]; worn(p, r); put('steps', p, .1, 0)
    for k in ('steps2', 'steps3'):      # the heel hardly touched, or only the heel did; both are dragged along the way
        t = k == 'steps2'; c = (88, 83, 73, 255); p, d, w, h = page(k, (34, 33, 32, 0)); d.ellipse((94, 50, 306, 370) if t else (120, 424, 280, 626), c); [d.line((70, 80 + 44 * j, 330, 96 + 44 * j), (30, 29, 28, 0), 13) for j in range(13)]
        for _ in range(20): x = r.gauss(200, 50); y = r.uniform(150, 360) if t else r.uniform(400, 560); d.line((x, y, x + r.gauss(0, 12), y + (r.uniform(30, 120) if t else -r.uniform(30, 130))), c, r.choice((6, 9, 14, 20)))
        [d.ellipse((x, y, x + q, y + q), (30, 29, 28, 0)) for x, y, q in ((r.uniform(80, 300), r.uniform(50, 600), r.uniform(8, 44)) for _ in range(34))]; worn(p, r, 1300, 11); put(k, p, .1, 0)
    p, d, w, h = page('leaflet', (240, 238, 230)); d.text((16, 14), 'READ FIRST', INK, font('sans', 34)); [d.rectangle((16, 66 + 13 * j, 16 + r.randint(170, 266), 70 + 13 * j), (130, 130, 134)) for j in range(24)]; put('leaflet', p)
    p, d, w, h = page('clock', (30, 30, 30)); d.ellipse((8, 8, w - 8, h - 8), (228, 226, 214)); [d.line((w / 2 + 200 * math.sin(a), h / 2 - 200 * math.cos(a), w / 2 + 222 * math.sin(a), h / 2 - 222 * math.cos(a)), INK, 8 if i % 5 == 0 else 3) for i, a in enumerate(np.linspace(0, 2 * math.pi, 61)[:-1])]
    for i in range(1, 13): a = i * math.pi / 6; f = font('sans', 50); d.text((w / 2 + 160 * math.sin(a) - d.textlength(str(i), f) / 2, h / 2 - 160 * math.cos(a) - 28), str(i), INK, f)
    put('clock', p, .12, 0)
    p, d, w, h = page('store', (24, 74, 52)); mid(d, w, 20, 'HOLLIN & DAUGHTER', fit(d, w - 60, 'HOLLIN & DAUGHTER', 'serif', 110), CREAM); mid(d, w, 146, 'PHARMACISTS SINCE 1951', font('light', 46), CREAM); put('store', p, .2)
    p, d, w, h = page('sale', (240, 208, 50)); mid(d, w, 24, '2 for 1', font('black', 110), RED); mid(d, w, 160, 'while they last', font('it', 44), INK); put('sale', p)
    p, d, w, h = page('pad', (240, 238, 224)); [d.line((20, 60 + 40 * j, w - 20, 60 + 40 * j), (170, 190, 210), 2) for j in range(8)]; [hand(p, 24, 24 + 40 * j, t, 40, (28, 40, 120)) for j, t in enumerate(('Whitlock x3', 'no answer', 'Tanner x5', 'no answer', 'CALL AGAIN'))]; put('pad', p)
    smears(A, 'grime', (128, 121, 107), .42)
    p, d, w, h = page('blank', (230, 228, 220)); put('blank', p, .1, 0)
    A.im.save(folder + '/T_Pharm_D.png'); return A.im
if __name__ == '__main__': paint(sys.argv[1])
