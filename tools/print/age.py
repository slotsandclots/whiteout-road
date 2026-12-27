"""Turns the ink of press.py into worn paper, metal or wood: colour (with torn edges in alpha), normal and ORM. python3 age.py [ids]
Colour carries no light or shadow; relief is in the normal picture only."""
import os, sys, cv2, zlib, numpy as np
from scipy.interpolate import LinearNDInterpolator
from press import WORK
cv2.setNumThreads(1)
F = np.float32
class Dice:
    """Everything random about one piece, the same at every run."""
    def __init__(s, id, W, H): s.r = np.random.default_rng(zlib.crc32(id.encode())); s.W, s.H = W, H
    def noise(s, cell, octaves=4, rough=.5, stretch=(1, 1)):      # 0 to 1, features about cell pixels across
        out = np.zeros((s.H, s.W), F); a = 1; t = 0
        for o in range(octaves):
            cx, cy = max(1.5, cell * stretch[0] / 2 ** o), max(1.5, cell * stretch[1] / 2 ** o); g = s.r.random((int(s.H / cy) + 4, int(s.W / cx) + 4)).astype(F)
            big = cv2.resize(g, (int(g.shape[1] * cx), int(g.shape[0] * cy)), interpolation=cv2.INTER_CUBIC); out += a * big[int(cy):int(cy) + s.H, int(cx):int(cx) + s.W]; t += a; a *= rough
        return np.clip((out / t - .5) * 1.5 + .5, 0, 1)
    def crumple(s, cell):       # flat facets that meet in sharp creases, as crushed paper does
        w, h = max(2, s.W // 4), max(2, s.H // 4); n = max(8, int(s.W * s.H / cell ** 2)); pts = np.concatenate([s.r.random((n, 2)) * 1.3 - .15, [[-.3, -.3], [1.3, -.3], [-.3, 1.3], [1.3, 1.3]]]) * [s.W, s.H]
        f = LinearNDInterpolator(pts, s.r.random(len(pts))); y, x = np.mgrid[0:h, 0:w]; g = f(x * s.W / w, y * s.H / h).astype(F); return cv2.resize(np.nan_to_num(g, nan=.5), (s.W, s.H), interpolation=cv2.INTER_LINEAR) * cell
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def soft(a, s): return a if s < .3 else cv2.GaussianBlur(a, (0, 0), s) if s < 12 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (max(1, a.shape[1] // 4), max(1, a.shape[0] // 4)), interpolation=cv2.INTER_AREA), (0, 0), s / 4), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
def over(d, c, t): return d + (np.array(c, F) / 255 - d) * t[..., None]
def normal(h, k): h = h.astype(F); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * k; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * k; n = np.dstack([-gx, gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)      # green up, Blender's way
STOCK = {'bond': (228, 224, 211), 'cheap': (218, 208, 178), 'news': (201, 192, 170), 'old': (208, 186, 146), 'chart': (205, 184, 142), 'card': (216, 206, 182), 'yellow': (226, 205, 120), 'pink': (222, 176, 170), 'blue': (178, 196, 208), 'green': (190, 206, 178), 'photo': (236, 233, 224), 'kraft': (168, 130, 88)}
def paper(p, ink, S):
    H, W = ink.shape[:2]; s = Dice(p['id'] + p.get('seed', ''), W, H); u = max(W, H) / 1536; mm = max(W, H) / max(p['size']); yy, xx = np.mgrid[0:H, 0:W].astype(F); age, wet, dirt = p.get('age', .4), p.get('wet', 0), p.get('dirt', .3)
    edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / mm; low = s.noise(420 * u, 4); mid = s.noise(90 * u, 4); fine = s.noise(5 * u, 2); fib = s.noise(9 * u, 3, stretch=(3, .5)) * .5 + s.noise(9 * u, 3, stretch=(.5, 3)) * .5
    d = np.ones((H, W, 3), F) * np.array(STOCK[p.get('stock', 'bond')], F) / 255; d *= (1 + (fib - .5) * .09 + (fine - .5) * .05)[..., None]
    d = over(d, (150, 112, 62), age * .55 * np.clip(ss(26, 0, edge + (mid - .5) * 26) * .8 + ss(.45, .95, low) * .55, 0, 1))
    if p.get('stock') in ('news', 'cheap', 'old', 'kraft'): d *= (1 - .10 * ss(.84, .97, s.noise(2.6 * u, 2, .7)))[..., None]
    spots = ss(.86, .98, s.noise(26 * u, 5, .6)) * ss(.45, .8, low); d = over(d, (128, 82, 40), spots * age * .55)       # foxing
    # relief: folds, then crushing
    h = (fib - .5) * .5 * u + (fine - .5) * .3 * u; wear = np.zeros((H, W), F)
    for ax, at, k in p.get('folds', []):
        a = np.abs((yy / H if ax == 'h' else xx / W) - at) * (H if ax == 'h' else W) / mm + (s.noise(60 * u, 3) - .5) * .7; h -= k * 9 * u * np.exp(-a / 1.6); along = s.noise(50 * u, 4); wear = np.maximum(wear, np.exp(-(a / (.35 + .5 * age)) ** 2) * ss(.62 - .5 * age * abs(k), .95 - .3 * age, along))
    if p.get('weave'): h += (np.sin(xx * 1.9 / u) + np.sin(yy * 1.9 / u)) * .35 * u; d *= (1 + .035 * (s.noise(4 * u, 2, stretch=(6, .6)) + s.noise(4 * u, 2, stretch=(.6, 6)) - 1))[..., None]
    c = p.get('crumple', .15); cr = s.crumple(150 * u) * .32 + s.crumple(52 * u) * .22; h += cr * c; lap = np.abs(cv2.Laplacian(cv2.GaussianBlur(cr, (0, 0), 1.2 * u), cv2.CV_32F)); wear = np.maximum(wear, np.clip(lap / u * c * 1.6 - .25, 0, .75) * ss(.3, .7, mid))
    # ink: uneven, thin along folds, run where it got wet
    a = ink[..., 3:].astype(F) / 255; col = ink[..., :3].astype(F) / 255; press = p.get('press', .25); tooth = 1 - press * (ss(.45, .95, s.noise(3 * u, 3, .7)) * .8 + ss(.4, .8, mid) * .35)
    if p.get('soak'): spread = soft(a[..., 0], 5 * u) * ss(.25, .7, s.noise(14 * u, 4)); col = np.where(a > .4, col, np.median(col[ink[..., 3] > 200], 0)); a = np.maximum(a, (spread * p['soak'])[..., None])      # paint creeps along the threads
    fade = 1 - p.get('fade', .08) * (0.6 + .8 * low); a = a * (tooth * fade * (1 - p.get('rub', .85) * wear))[..., None]
    if wet:
        blot = ss(.62 - .3 * wet, .74 - .3 * wet, s.noise(330 * u, 5)); run = cv2.GaussianBlur(np.dstack([col * a, a]), (0, 0), sigmaX=2.2 * u, sigmaY=9 * u); ra = run[..., 3:]; rc = run[..., :3] / np.maximum(ra, 1e-3); b = (blot * .75)[..., None]
        col = col * (1 - b) + rc * b; a = a * (1 - b * .75) + np.clip(ra * 1.15, 0, 1) * b * .8; rim = np.exp(-((soft(blot, 1.5 * u) - .5) / .2) ** 2); d = over(d, (134, 100, 58), rim * .42 * wet); d *= (1 - blot * .07 * wet)[..., None]
    if p.get('damp'): m = ss(.62 - .3 * p['damp'], .74 - .3 * p['damp'], s.noise(330 * u, 5)); d = over(d, (120, 86, 48), np.exp(-((soft(m, 1.5 * u) - .5) / .2) ** 2) * .5 * p['damp']); d *= (1 - m * .16 * p['damp'])[..., None]      # wet paper is darker; pencil stays
    d = d * (1 - a) + np.minimum(d * 1.0, 1) * col * a * .45 + col * a * .55
    for x, y, rr in p.get('cups', []):      # a ring left by a mug, in millimetres
        dist = np.hypot(xx / mm - x, yy / mm - y) + (s.noise(40 * u, 3) - .5) * 1.6; ang = np.arctan2(yy / mm - y, xx / mm - x); d = over(d, (96, 58, 26), np.clip(np.exp(-((dist - rr) / .9) ** 2) * (.45 + .4 * np.sin(ang * 1.3 + rr)) + ss(rr, rr - 3, dist) * .06, 0, 1) * .62)
    d = over(d, (70, 60, 48), dirt * .5 * ss(.55, .95, s.noise(150 * u, 5)) * (.35 + .65 * mid)); d = over(d, (58, 48, 38), dirt * .5 * ss(.90, 1.0, s.noise(16 * u, 4, .6)) * ss(.4, .7, low)); d = over(d, (236, 230, 214) if p.get('stock') != 'old' else (214, 196, 158), wear * .55 * min(1, .15 + p.get('rub', .85)))
    # edges: worn, torn, corners gone
    t = p.get('torn', .25); e = edge - t * (ss(.45, 1, s.noise(170 * u, 5)) * 9 + (s.noise(30 * u, 4) - .4) * 2.2) - (fine - .5) * .35 * t
    for i, (cx, cy) in enumerate([(0, 0), (W, 0), (0, H), (W, H)]):
        if i in p.get('gone', []): e = np.minimum(e, (np.abs(xx - cx) + np.abs(yy - cy)) / mm * .7 - s.r.uniform(7, 15) + (s.noise(40 * u, 4) - .5) * 9)
    for x, y in p.get('pins', []): q = np.hypot(xx / mm - x, yy / mm - y); e = np.minimum(e, (q - .7) * 2); d = over(d, (110, 58, 26), np.exp(-(q / 2.4) ** 2) * .5)
    al = np.clip(e * mm * .8 + .5, 0, 1); d = over(d, (232, 226, 212) if p.get('stock') != 'old' else (208, 184, 140), ss(1.1, 0, e) * min(1, t * 2) * .55)
    for q in p.get('tape', []):      # x, y, length, degrees; yellowed adhesive tape
        x, y, L, g = q; g = np.radians(g); X = (xx / mm - x) * np.cos(g) + (yy / mm - y) * np.sin(g); Y = -(xx / mm - x) * np.sin(g) + (yy / mm - y) * np.cos(g); m = np.clip((L / 2 - np.abs(X) + .5 * np.sin(Y * 5)) * 4, 0, 1) * np.clip((8 - np.abs(Y)) * 4, 0, 1); d = over(d, (196, 164, 96), m * (.42 + .2 * mid)); S['tape'] = np.maximum(S.get('tape', 0), m)
    rough = np.clip(.88 - (.45 if p.get('gloss') else 0) - (S['tape'] * .5 if 'tape' in S else 0) + (mid - .5) * .1, .2, 1); return d, al, h, rough, np.zeros_like(rough), 1.0
def panel(p, ink, S):
    """A metal sheet or board. The ink carries its paint too."""
    H, W = ink.shape[:2]; s = Dice(p['id'] + p.get('seed', ''), W, H); u = max(W, H) / 1536; mm = max(W, H) / max(p['size']); yy, xx = np.mgrid[0:H, 0:W].astype(F); age, dirt = p.get('age', .4), p.get('dirt', .4); wood = p.get('stock') == 'wood'; steel = p.get('stock') == 'steel'
    a = ink[..., 3].astype(F) / 255; col = ink[..., :3].astype(F) / 255; low = s.noise(420 * u, 4); mid = s.noise(80 * u, 5); fine = s.noise(5 * u, 2); inside = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5) / mm if not wood else np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / mm
    metal = np.zeros((H, W), F)
    if wood:
        n = p.get('boards', 1); bh = H / n; b = np.minimum((yy // bh).astype(int), n - 1); tone = s.r.uniform(.82, 1.1, n).astype(F)[b]; ply = p.get('ply'); line = s.r.random(4096).astype(F); wob = s.noise(420 * u, 3, stretch=(3.5, 1)) * 60 + s.noise(120 * u, 3, stretch=(4, 1)) * 9 + b * 517
        def grain(k, o): q = (yy / u + wob) * k + o; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); return line[i % 4096] * (1 - t) + line[(i + 1) % 4096] * t      # fibres run along x and bend together
        g1 = grain(.05, 0) * .4 + grain(.16, 900) * .32 + grain(.55, 2100) * .28; g1 = np.clip(g1 * .82 + .18 * s.noise(9 * u, 2, stretch=(12, .5)), 0, 1); g2 = grain(.025, 3300)
        base = np.array((182, 146, 98) if ply else (134, 108, 80), F) / 255; d = np.ones((H, W, 3), F) * base * (tone * (.62 + .42 * g1 + .16 * g2))[..., None]; grey = .75 if not ply else .3; d = d * (1 - grey * age) + np.mean(d, 2, keepdims=True) * np.array((.98, .97, .93), F) * grey * age
        gap = np.abs(yy - np.round(yy / bh) * bh) / mm; gap = np.where((yy < bh * .5) | (yy > H - bh * .5), 99, gap) if n > 1 else gap * 0 + 99; h = (g1 * 3 + g2 * 1.2) * u - 14 * u * np.exp(-(gap / 1.8) ** 2); d *= (1 - .75 * np.exp(-(gap / 1.6) ** 2))[..., None]
        flake = ss(.92 - .26 * age, .99 - .25 * age, g1 * .45 + mid * .35 + low * .3); pa = a * (1 - flake) * (1 - .8 * np.exp(-(gap / 1.6) ** 2));
        if p.get('carved'):      # cut into the wood: old cuts are dark and catch some snow at the bottom edge
            deep = soft(a, .9 * u); left = ss(.56, .76, s.noise(38 * u, 5) * .6 + low * .4); d *= (1 - .74 * deep * (.85 + .3 * g1))[..., None]; d = over(d, p.get('filled', (188, 170, 118)), deep * left * .42); k = max(2, int(2.6 * u)); ax = 1 if p['kind'] == 'trailpost' else 0; up = np.roll(a, -k if ax == 0 else k, ax); down = np.roll(a, k if ax == 0 else -k, ax)
            if ax == 0: up, down = down, up      # the page of a post lies on its side: its right end is the top
            else: up, down = down, up
            d *= (1 - .45 * soft(np.clip(a - up, 0, 1), .8 * u))[..., None]; d = over(d, (206, 188, 150), soft(np.clip(a - down, 0, 1), .8 * u) * .5); h -= deep * 14 * u; pa = pa * 0
        else: d = d * (1 - pa[..., None]) + col * (.86 + .14 * g1 + .06 * fine)[..., None] * pa[..., None]; h += pa * 2.2 * u
        rough = .86 - pa * .22; al = np.ones_like(a)
        for x, y in p.get('nails', []): q = np.hypot(xx / mm - x, yy / mm - y); d = over(d, (84, 44, 24), np.exp(-((q / 6) ** 2)) * .5 + .4 * np.exp(-((xx / mm - x) / 2) ** 2) * ss(0, 3, yy / mm - y) * ss(60, 5, yy / mm - y)); d = over(d, (70, 66, 62), ss(3.6, 3, q)); h += ss(3.8, 2.5, q) * 5 * u
    else:
        al = np.clip(a * 1.02, 0, 1); d = col.copy(); h = np.zeros((H, W), F); cells = p.get('sheeting', not steel)
        if cells: hx, hy = xx / mm / 3.2, yy / mm / 3.2; hh = np.cos(hx * 2 * np.pi) + 2 * np.cos(hx * np.pi) * np.cos(hy * np.pi * 1.732); d *= (1 - .035 * ss(-1.0, -1.45, hh))[..., None]      # the honeycomb of reflecting film
        sun = p.get('fade', .25) * (.5 + .7 * low); g = d.mean(2, keepdims=True); d = d + (g * .55 + .30 - d * .55) * sun[..., None] * .5
        chip = ss(.80 - .22 * age, .86 - .22 * age, s.noise(70 * u, 6, .62) * .8 + ss(26, 0, inside) * .22 * (.6 + mid));
        for x, y in p.get('bolts', []): q = np.hypot(xx / mm - x, yy / mm - y); chip = np.maximum(chip, ss(9, 8, q + (mid - .5) * 16))
        chip = np.clip(chip, 0, 1) * (1 if steel else .75); rustc = np.dstack([.30 + .22 * mid, .13 + .11 * mid, .055 + .05 * mid]).astype(F) * (.75 + .5 * fine)[..., None]
        if not steel: rustc = np.ones((H, W, 3), F) * np.array((.50, .51, .52), F) * (.75 + .4 * mid)[..., None]; metal = chip * .85      # aluminium shows, not rust
        d = d * (1 - chip[..., None]) + rustc * chip[..., None]; h -= chip * (3 if steel else 1.1) * u
        src = chip * ss(.35, .75, mid) if steel else np.zeros_like(chip); streak = np.zeros_like(chip)
        for x, y in p.get('bolts', []): src = np.maximum(src, ss(9, 6, np.hypot(xx / mm - x, yy / mm - y)) * .9)
        k = int(max(W, H) * .16); ker = np.exp(-np.arange(k) / (k / 3.2)).astype(F); ker = np.concatenate([np.zeros(k - 1, F), ker]) / ker.sum(); streak = cv2.filter2D(cv2.GaussianBlur(src, (0, 0), 1.5 * u), -1, ker[::-1][:, None], borderType=cv2.BORDER_CONSTANT) * (.5 + s.noise(14 * u, 3, stretch=(.6, 40)))
        d = over(d, (112, 58, 26), np.clip(streak * (3.2 if steel else 1.7) * age, 0, .7)); rough = .42 + .25 * mid + chip * .35 - (.15 if not steel else 0)
        for i in range(int(26 * age)):       # scratches
            x, y = s.r.random() * W, s.r.random() * H; g = s.r.normal(0, .5); L = s.r.uniform(20, 170) * mm * .6; m = np.zeros((H, W), np.uint8); cv2.line(m, (int(x), int(y)), (int(x + L * np.cos(g)), int(y + L * np.sin(g))), 255, max(1, int(round(.8 * u))), cv2.LINE_AA); m = m.astype(F) / 255 * (.3 + .7 * fine); d = over(d, (188, 186, 180), m * .45); h -= m * 1.5 * u
        for x, y, rr in p.get('shots', []):      # bullet holes: a dent, bare metal and a dark hole
            q = np.hypot(xx / mm - x, yy / mm - y) / rr * (1 + .12 * (mid - .5)); d = over(d, (150, 146, 140), ss(2.0, 1.5, q)); d = over(d, (96, 50, 24), ss(3.4, 1.7, q + (mid - .5)) * .6 * ss(1.0, 1.7, q)); h -= 26 * u * np.exp(-(q / 1.9) ** 2); al = np.minimum(al, ss(.9, 1.02, q)); metal = np.maximum(metal, ss(2, 1.5, q) * .7)
    drip = s.noise(46 * u, 4, stretch=(.5, 9)); d = over(d, (74, 66, 54), dirt * (.2 if wood else .55) * ss(.5, .95, drip * .5 + low * .3 + mid * .3)); d = over(d, (90, 82, 70), dirt * .5 * ss(.35 * H, H, yy + (mid - .5) * .3 * H) * (.4 + .6 * mid)); rough = np.clip(rough + dirt * .2 * low, .2, 1)
    sn = p.get('snow', 0)
    if sn:      # what the wind has pressed against it: thick low down and on one side, holes in the middle
        near = ss(130, 0, H / mm - yy / mm) * .52 + ss(.55 * W, 0, xx) * .28 + ss(16, 0, inside) * .12; field = s.noise(260 * u, 6, .58) * .75 + near * sn * 1.5; m = ss(1.02 - .42 * sn, 1.12 - .42 * sn, field + (fine - .5) * .06); frost = ss(.62, 1.05, field + (fine - .5) * .5) * .34; al2 = al
        d = over(d, (224, 230, 238), np.maximum(m, frost)); rough = rough * (1 - m) + .9 * m; metal *= 1 - m; h += soft(m, 9 * u) * 16 * u + soft(m, 4 * u) * (s.noise(16 * u, 3) * 3 + s.noise(60 * u, 3) * 9) * u; S['snow'] = m
    return d, al, h, rough, metal, 1.0
def decal(p, ink, S):
    """Paint, chalk or marker straight on a wall: only the strokes, everything else is clear."""
    H, W = ink.shape[:2]; s = Dice(p['id'] + p.get('seed', ''), W, H); u = max(W, H) / 1536; a = ink[..., 3].astype(F) / 255; col = ink[..., :3].astype(F) / 255; age = p.get('age', .4); fine, mid = s.noise(3 * u, 3, .7), s.noise(60 * u, 5)
    if p.get('over'): a = np.maximum(soft(a, p['over'] * u), soft(a, 22 * u) * .34 * ss(.45, .9, s.noise(2.6 * u, 2, .8)))      # spray: soft edges and dust around the stencil
    full = np.zeros_like(col) + np.median(col[ink[..., 3] > 200], 0); d = np.where(a[..., None] > .5, col, full) * (.86 + .28 * mid)[..., None]      # no dark rim where the picture gets small
    al = np.clip(a * (1 - .85 * ss(.60 - .3 * age, .95 - .3 * age, fine * .6 + mid * .4)), 0, 1); return d, al, al * 2 * u, .8 - .1 * mid, np.zeros_like(al), 1.0
def make(p):
    ink = cv2.cvtColor(cv2.imread(WORK + 'ink/%s.png' % p['id'], cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); S = {}
    d, al, h, rough, metal, ao = (decal if p.get('stock') == 'decal' else panel if p.get('stock') in ('sheet', 'steel', 'wood') else paper)(p, ink, S); out = WORK + 'tex/T_%s_' % p['id']; os.makedirs(WORK + 'tex', exist_ok=True)
    H, W = h.shape; half = (W // 2, H // 2); n = normal(h, 2.0); n = cv2.resize(n, half, interpolation=cv2.INTER_AREA); n /= np.linalg.norm(n, axis=2, keepdims=True); orm = np.dstack([np.ones_like(h), rough, metal]); b8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    rgba = b8(np.dstack([d, al])); cv2.imwrite(out + 'D.png', cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)); cv2.imwrite(out + 'N.png', b8(n * .5 + .5)[..., ::-1]); cv2.imwrite(out + 'ORM.png', b8(cv2.resize(orm, half, interpolation=cv2.INTER_AREA))[..., ::-1]); return p['id']
if __name__ == '__main__':
    from pieces import PIECES
    import concurrent.futures as cf
    want = [p for p in PIECES if not sys.argv[1:] or p['id'] in sys.argv[1:]]
    with cf.ProcessPoolExecutor(3) as ex:
        for i in ex.map(make, want): print(i, flush=True)
