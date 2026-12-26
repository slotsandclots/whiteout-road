"""Paints the tiling surfaces of our own rooms: colour, normal (OpenGL) and occlusion/roughness/metal, all seamless.
Usage: python textures.py <folder> [names]"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
N = 1024
FONTS = '/usr/share/fonts/truetype/'

def noise(seed, size, n=N, stretch=(1, 1), rough=1.0):
    """Seamless noise, 0 mean, about -1 to 1. size: how big its largest spots are, as a share of the picture."""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((n, n)))
    y, x = np.meshgrid(np.fft.fftfreq(n) * n / stretch[1], np.fft.fftfreq(n) * n / stretch[0], indexing='ij')
    k = np.hypot(x, y); k0 = 1 / size
    out = np.fft.ifft2(f * 1 / (1 + (k / k0) ** 2) ** (0.5 + 0.5 * rough)).real
    return np.clip((out - out.mean()) / (out.std() * 2.2), -1.6, 1.6)

def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(a) == 3 or np.ndim(b) == 3 or np.ndim(a) == 1 else t)
def flat(c, n=N): return np.ones((n, n, 3)) * np.array(c, float)
def normal(h, strength):
    """h in pixels of height."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    v = np.dstack([-dx, dy, np.ones_like(h)]); return v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
def srgb(c): c = np.clip(c, 0, 1); return np.where(c < 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def save(folder, name, color, h, strength, rough, metal=0.0, ao=1.0):
    """color is linear."""
    n = h.shape[0]; one = np.ones((n, n))
    Image.fromarray((srgb(color) * 255).astype(np.uint8)).save(f'{folder}/T_{name}_D.png')
    Image.fromarray((normal(h, strength) * 255).astype(np.uint8)).save(f'{folder}/T_{name}_N.png')
    Image.fromarray((np.clip(np.dstack([one * ao, one * rough, one * metal]), 0, 1) * 255).astype(np.uint8)).save(f'{folder}/T_{name}_ORM.png')
def grid(n, count):
    """How far every pixel is from the nearest joint of a count x count grid (in pixels), and which tile it is in."""
    p = np.arange(n) + 0.5; w = n / count; d = np.minimum(p % w, w - p % w); i = (p // w).astype(int)
    return np.minimum.outer(d, d), i[:, None], i[None, :]
def scratches(seed, count, n=N, length=(40, 260), slope=None):
    r = np.random.default_rng(seed); im = Image.new('L', (n, n)); d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y = r.uniform(0, n, 2); a = r.uniform(0, 6.28) if slope is None else r.normal(slope, 0.12); l = r.uniform(*length); c = int(r.uniform(60, 255))
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): d.line([x + ox, y + oy, x + ox + np.cos(a) * l, y + oy + np.sin(a) * l], fill=c)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.6))) / 255.0

def floor(f):       # 120 cm: 4 x 4 worn vinyl tiles
    d, i, j = grid(N, 4); r = np.random.default_rng(2); shade = r.uniform(0.82, 1.12, (4, 4))[i, j]
    dark = (i + j) % 2 == 0
    spots = noise(3, 0.02); veins = noise(4, 0.12, stretch=(1, 3))
    c = np.where(dark[..., None], flat([0.022, 0.021, 0.022]), flat([0.40, 0.355, 0.27])) * shade[..., None] * (1 + 0.16 * spots + 0.10 * veins)[..., None]
    joint = 1 - step(0.6, 2.4, d); wear = step(0.1, 1.1, noise(5, 0.4)); dirt = step(-0.1, 1.2, noise(6, 0.25) + 1.0 * np.exp(-d / 12))
    s = scratches(7, 260); c = mix(c, flat([0.13, 0.115, 0.095]), wear * 0.28); c = mix(c, flat([0.035, 0.028, 0.02]), np.clip(dirt * 0.45 + joint * 0.8, 0, 1)); c = c * (1 + 0.5 * s)[..., None]
    h = -2.2 * joint + 0.35 * noise(8, 0.05) + 1.2 * r.uniform(-1, 1, (4, 4))[i, j] * step(0, 5, d) - 0.5 * s
    save(f, 'Floor', c, h, 1.0, 0.30 + 0.30 * wear + 0.22 * dirt + 0.3 * joint + 0.25 * s + 0.05 * spots, 0, 1 - 0.5 * joint)
def vinyl(f):       # 50 cm of oxblood vinyl
    g = noise(11, 0.012); g2 = noise(12, 0.03); wear = step(0.35, 1.3, noise(13, 0.35)); cr = np.abs(noise(14, 0.10)); crack = (1 - step(0.0, 0.035, cr)) * step(0.2, 0.9, noise(15, 0.3))
    c = flat([0.215, 0.016, 0.014]) * (1 + 0.10 * g + 0.10 * noise(16, 0.3))[..., None]; c = mix(c, flat([0.33, 0.07, 0.05]), wear * 0.35); c = mix(c, flat([0.045, 0.01, 0.008]), crack * 0.75)
    save(f, 'Vinyl', c, g * 0.9 + g2 * 0.9 - crack * 2.2, 0.55, 0.36 + 0.10 * g + 0.18 * wear + 0.25 * crack)
def steel(f):       # 60 cm, brushed along u
    b = noise(21, 0.5, stretch=(0.02, 14), rough=0.4); b2 = noise(22, 0.3, stretch=(0.03, 40), rough=0.3); smudge = step(0, 1.3, noise(23, 0.3)); s = scratches(24, 90, slope=0.0)
    c = flat([0.50, 0.50, 0.49]) * (1 + 0.07 * b + 0.05 * b2)[..., None]; c = mix(c, flat([0.30, 0.28, 0.25]), smudge * 0.35)
    save(f, 'Steel', c, 0.35 * b + 0.3 * b2 - 0.6 * s, 0.35, 0.24 + 0.05 * b + 0.20 * smudge + 0.15 * s, 1.0)
def quilt(f):       # 40 cm: stainless steel pressed in diamonds, 5 across
    y, x = np.mgrid[0:N, 0:N] / N * 5; u = (x + y) % 1; v = (x - y) % 1
    a, b = np.minimum(u, 1 - u), np.minimum(v, 1 - v); e = np.minimum(a, b); puff = np.sqrt(np.clip(np.sin(np.pi * u) * np.sin(np.pi * v), 0, 1))
    grease = step(0.0, 1.2, noise(31, 0.3)); c = flat([0.52, 0.52, 0.50]) * (1 + 0.05 * noise(32, 0.05))[..., None]; seam = 1 - step(0.0, 0.05, e); c = mix(c, flat([0.12, 0.09, 0.06]), np.clip(seam * 0.55 + grease * 0.28, 0, 1))
    save(f, 'Quilt', c, puff * 17, 0.8, 0.20 + 0.26 * grease + 0.3 * seam, 1.0, 1 - 0.4 * seam)
def formica(f):     # 60 cm of pale laminate with a fine fleck
    r = np.random.default_rng(41); im = Image.new('L', (N, N), 128); d = ImageDraw.Draw(im)
    for _ in range(2600):
        x, y = r.uniform(0, N, 2); a = r.uniform(0, 6.28); l = r.uniform(4, 13); v = int(r.choice([70, 95, 180, 205]))
        for ox in (-N, 0, N):
            for oy in (-N, 0, N): d.line([x + ox, y + oy, x + ox + np.cos(a) * l, y + oy + np.sin(a) * l], fill=v, width=2)
    fl = np.asarray(im.filter(ImageFilter.GaussianBlur(0.7))) / 128.0 - 1; s = scratches(42, 240); wear = step(0.2, 1.3, noise(43, 0.35)); ring = np.zeros((N, N)); y, x = np.mgrid[0:N, 0:N]
    for _ in range(7):
        cx, cy = r.uniform(120, N - 120, 2); q = np.hypot(x - cx, y - cy); ang = np.arctan2(y - cy, x - cx); ring = np.maximum(ring, np.exp(-((q - 62) / 3.0) ** 2) * step(-0.8, 0.5, np.sin(ang + r.uniform(0, 6)))*r.uniform(.4, 1))
    c = flat([0.50, 0.455, 0.36]) * (1 + 0.24 * fl)[..., None]; c = mix(c, flat([0.34, 0.28, 0.19]), wear * 0.35); c = mix(c, flat([0.13, 0.075, 0.035]), ring * 0.4); c = c * (1 - 0.22 * s)[..., None]
    save(f, 'Formica', c, -0.5 * s, 0.6, 0.22 + 0.25 * wear + 0.3 * s + 0.15 * ring)
def enamel(f):      # 150 cm of old painted metal, stained; tinted by the vertex colour
    big = noise(51, 0.5); run = step(0.2, 1.4, noise(52, 0.5, stretch=(9, 0.6))); spots = step(1.0, 1.25, noise(53, 0.04)); rust = step(1.12, 1.5, noise(54, 0.10) + 0.25 * noise(55, 0.02))
    c = flat([0.70, 0.66, 0.56]) * (1 + 0.07 * big + 0.02 * noise(56, 0.02))[..., None]; c = mix(c, flat([0.40, 0.31, 0.19]), run * 0.38); c = mix(c, flat([0.20, 0.16, 0.12]), spots * 0.25); c = mix(c, flat([0.17, 0.075, 0.035]), rust * 0.75)
    save(f, 'Enamel', c, 0.8 * noise(57, 0.02) + 1.2 * noise(58, 0.15) - 2.5 * rust, 0.28, 0.34 + 0.18 * run + 0.4 * rust + 0.05 * big)
def tile(f):        # 100 cm: 8 x 8 glazed wall tiles
    d, i, j = grid(N, 8); r = np.random.default_rng(61); t = r.uniform(0.86, 1.08, (8, 8))[i, j]; joint = 1 - step(2.0, 4.0, d); cr = (1 - step(0, 0.03, np.abs(noise(62, 0.12)))) * (r.uniform(0, 1, (8, 8))[i, j] > 0.72)
    c = flat([0.55, 0.56, 0.50]) * t[..., None] * (1 + 0.03 * noise(63, 0.1))[..., None]; g = step(-0.2, 1.2, noise(64, 0.3) + 0.9 * np.exp(-d / 9)); c = mix(c, flat([0.24, 0.19, 0.12]), g * 0.35); c = mix(c, flat([0.10, 0.085, 0.065]), np.clip(joint + 0.6 * cr, 0, 1))
    save(f, 'Tile', c, 4 * step(1, 11, d) + 1.3 * r.uniform(-1, 1, (8, 8))[i, j] * (d > 4) - cr, 0.8, 0.14 + 0.22 * g + 0.65 * joint, 0, 1 - 0.5 * joint)
def wood(f):        # 100 cm of dark varnished wood, grain along u
    w = noise(71, 0.6, stretch=(0.25, 1)); y = np.arange(N)[:, None] / N; ring = np.sin(2 * np.pi * (y * 11 + 0.55 * w)); fibre = noise(72, 0.4, stretch=(0.05, 20), rough=0.4); pore = step(0.7, 1.3, noise(73, 0.12, stretch=(0.08, 10), rough=0.4))
    c = mix(flat([0.075, 0.027, 0.012]), flat([0.135, 0.055, 0.023]), 0.5 + 0.22 * ring + 0.22 * fibre); c = mix(c, flat([0.02, 0.009, 0.005]), pore * 0.6); wear = step(0.5, 1.4, noise(74, 0.2)); c = mix(c, flat([0.26, 0.15, 0.08]), wear * 0.3)
    save(f, 'Wood', c, 0.5 * fibre - 1.4 * pore, 0.6, 0.30 + 0.08 * fibre + 0.2 * pore + 0.25 * wear)
def plain(f):       # 40 cm, nearly white: its colour is the vertex colour
    n = noise(81, 0.02); g = step(0.1, 1.3, noise(82, 0.3)); s = scratches(83, 120)
    save(f, 'Plain', flat([0.94, 0.94, 0.94]) * (1 - 0.14 * g - 0.08 * s + 0.03 * n)[..., None], 0.5 * n - 0.4 * s, 0.35, 0.34 + 0.20 * g + 0.2 * s)
def wool(f):        # 30 cm of heavy cloth
    y, x = np.mgrid[0:N, 0:N] / N * 2 * np.pi; w = np.sin(x * 60 + 0.6 * np.sin(y * 60)) * np.sin(y * 60); n = noise(85, 0.015); lint = step(0.9, 1.4, noise(86, 0.008))
    save(f, 'Wool', flat([0.95, 0.94, 0.92]) * (0.86 + 0.10 * w + 0.12 * n + 0.10 * noise(87, 0.2) + 0.5 * lint)[..., None], 0.8 * w + 1.4 * n, 0.5, 0.93)
def snow(f):        # 200 cm
    h = 14 * noise(91, 0.3) + 5 * noise(92, 0.08) + 1.0 * noise(93, 0.01)
    save(f, 'Snow', flat([0.80, 0.84, 0.90]) * (1 + 0.04 * noise(94, 0.2))[..., None], h, 0.55, 0.72 + 0.08 * noise(95, 0.01))
def frost(f):       # one pane: colour with how thick the frost is in alpha
    y, x = np.mgrid[0:N, 0:N] / N; e = np.minimum(np.minimum(x, 1 - x), 1 - y) ; low = 1 - y
    fern = np.abs(noise(101, 0.10)) + 0.5 * np.abs(noise(102, 0.03)); a = step(0.30, 0.0, 1) * 0 + np.clip(1.15 - (np.minimum(np.minimum(x, 1 - x) * 8.0, (1 - y) * 5.0)) - 0.85 * fern + 0.35 * noise(103, 0.3), 0, 1)
    a = np.clip(a + 0.03 + 0.02 * noise(104, 0.2), 0.01, 0.97)
    Image.fromarray(np.dstack([(srgb(flat([0.72, 0.80, 0.90]) * (1 + 0.1 * noise(105, 0.02))[..., None]) * 255).astype(np.uint8), (a * 255).astype(np.uint8)])).save(f'{f}/T_Frost_D.png')

def pine(f):        # 120 cm of an old dry softwood board, grain along u; pale, so that the vertex colour can make it anything
    w = noise(111, 0.6, stretch=(0.22, 1)); y = np.arange(N)[:, None] / N; ring = np.sin(2 * np.pi * (y * 14 + 0.7 * w)); fibre = noise(112, 0.4, stretch=(0.05, 22), rough=0.4); split = step(0.95, 1.35, noise(113, 0.3, stretch=(0.10, 14), rough=0.4)); worn = step(0.1, 1.2, noise(114, 0.3))
    knot = np.zeros((N, N)); r = np.random.default_rng(115); yy, xx = np.mgrid[0:N, 0:N]
    for _ in range(9):
        a, b, q = r.uniform(0, N), r.uniform(0, N), r.uniform(7, 17); dx, dy = (xx - a + N / 2) % N - N / 2, (yy - b + N / 2) % N - N / 2; knot = np.maximum(knot, np.exp(-((dx / (q * 1.5)) ** 2 + (dy / q) ** 2) ** 1.5))
    c = mix(flat([0.46, 0.33, 0.22]), flat([0.62, 0.48, 0.34]), np.clip(0.5 + 0.30 * ring + 0.28 * fibre, 0, 1)); c = mix(c, flat([0.40, 0.37, 0.33]), worn * 0.45); c = mix(c, flat([0.20, 0.11, 0.06]), knot * 0.8); c = mix(c, flat([0.09, 0.06, 0.045]), split * 0.8)
    save(f, 'Pine', c, 0.7 * ring + 1.1 * fibre - 3.2 * split - 0.8 * knot, 0.55, 0.60 + 0.08 * fibre + 0.16 * worn + 0.15 * split)
def plaster(f):     # 240 cm of old lime plaster, trowelled, cracked and stained from above
    cr = np.abs(noise(121, 0.35, rough=1.3)); crack = (1 - step(0.0, 0.010, cr)) * step(0.1, 0.8, noise(122, 0.4)); fine = (1 - step(0, 0.02, np.abs(noise(123, 0.12, rough=1.2)))) * step(0.6, 1.2, noise(124, 0.3))
    run = step(0.1, 1.3, noise(125, 0.5, stretch=(3.2, 0.5), rough=1.4)); big = noise(126, 0.5); chip = step(1.22, 1.30, noise(127, 0.09) + 0.35 * noise(128, 0.02))
    c = flat([0.60, 0.565, 0.48]) * (1 + 0.09 * big + 0.03 * noise(129, 0.03))[..., None]; c = mix(c, flat([0.34, 0.27, 0.18]), run * 0.24); c = mix(c, flat([0.12, 0.10, 0.08]), np.clip(crack * 0.75 + fine * 0.3, 0, 1)); c = mix(c, flat([0.42, 0.36, 0.28]), chip)
    save(f, 'Plaster', c, 2.2 * noise(130, 0.10, stretch=(2, 1)) + 0.5 * noise(131, 0.01) - 3 * crack - fine - 2.2 * chip, 0.5, 0.82 + 0.06 * big - 0.12 * run)
def shingle(f):     # 160 cm of split wooden shingles, ten rows, each row over the one below it
    r = np.random.default_rng(141); y, x = np.mgrid[0:N, 0:N]; row = (y * 10 // N); inrow = (y * 10 / N) % 1; ident = np.zeros((N, N)); gap = np.zeros((N, N))
    for j in range(10):
        e = np.cumsum(r.uniform(0.6, 1.4, 13)); e = (e / e[-1] * N + r.uniform(0, N)) % N; e = np.sort(e); m = row == j; xs = x[m]; k = np.searchsorted(e, xs) % 13; d = np.min([np.abs((xs - q + N / 2) % N - N / 2) for q in e], axis=0); gap[m] = np.exp(-(d / 2.2) ** 2); ident[m] = r.uniform(-1, 1, 13)[k]
    fibre = noise(142, 0.4, stretch=(20, 0.05), rough=0.4); moss = step(0.5, 1.3, noise(143, 0.12)); edge = step(0.90, 1.0, inrow)
    c = flat([0.20, 0.185, 0.17]) * (1 + 0.30 * ident + 0.16 * fibre)[..., None]; c = mix(c, flat([0.10, 0.11, 0.06]), moss * 0.35); c = mix(c, flat([0.02, 0.018, 0.016]), np.clip(gap + edge * 0.8, 0, 1))
    save(f, 'Shingle', c, 9 * inrow * (1 - edge) + 1.4 * ident + fibre - 4 * gap, 0.6, 0.85)
def planks(f):      # 160 cm of worn pine floor, 12 boards, grain along u
    r = np.random.default_rng(111); y = np.arange(N) + 0.5; w = N / 12; i = (y // w).astype(int); d = np.minimum(y % w, w - y % w)[:, None] * np.ones((1, N)); x = np.arange(N)[None, :]
    tone = r.uniform(0.74, 1.16, 12)[i][:, None]; ends = np.abs((x - r.uniform(0, N, 12)[i][:, None] + N / 2) % N - N / 2); gap = np.maximum(1 - step(0.8, 2.6, d), 1 - step(0.6, 2.0, ends))
    g = noise(112, 0.5, stretch=(0.06, 14), rough=0.4); warp = noise(113, 0.5, stretch=(0.3, 2)); ring = np.sin(2 * np.pi * (y[:, None] / N * 48 + r.uniform(0, 1, 12)[i][:, None] * 9 + 1.5 * warp)); wear = step(-0.1, 1.1, noise(114, 0.35)); dirt = step(0.2, 1.4, noise(115, 0.2)); s = scratches(116, 220, slope=0.1)
    c = flat([0.215, 0.125, 0.062]) * (tone * (1 + 0.20 * g + 0.10 * ring))[..., None]; c = mix(c, flat([0.27, 0.205, 0.145]), wear * 0.55); c = mix(c, flat([0.05, 0.034, 0.022]), np.clip(dirt * 0.5 + gap * 0.92, 0, 1)); nail = np.exp(-((ends - 9) / 2.2) ** 2 - ((d - 16) / 2.2) ** 2); c = mix(c, flat([0.03, 0.025, 0.022]), nail * 0.8)
    save(f, 'Planks', c * (1 + 0.25 * s)[..., None], -5 * gap + 0.7 * g + 2.2 * (r.uniform(-1, 1, 12)[i])[:, None] * (d > 3) - 0.5 * s - nail, 0.7, np.clip(0.50 + 0.16 * wear + 0.12 * dirt - 0.05 * g, 0, 1), 0, 1 - 0.55 * gap)
def bead(f):        # 80 cm of painted matchboard, 8 boards side by side along u, upright; tinted by the vertex colour
    r = np.random.default_rng(121); x = np.arange(N) + 0.5; w = N / 8; i = (x // w).astype(int); q = x % w; groove = np.exp(-((q - 5) / 2.0) ** 2) + 0.8 * np.exp(-((q - 21) / 2.2) ** 2); groove = np.ones((N, 1)) * groove[None, :]; tone = r.uniform(0.93, 1.05, 8)[i][None, :]
    g = noise(122, 0.5, stretch=(16, 0.08), rough=0.4); run = step(0.3, 1.4, noise(123, 0.5, stretch=(7, 0.7))); chip = step(1.10, 1.28, noise(124, 0.05, stretch=(1.6, 0.6)) + 0.35 * g + 0.25 * groove); y = np.arange(N)[:, None]
    c = flat([0.74, 0.72, 0.64]) * (tone * (1 + 0.035 * g))[..., None]; c = mix(c, flat([0.42, 0.35, 0.24]), run * 0.35); c = mix(c, flat([0.16, 0.11, 0.07]), np.clip(groove * 0.62, 0, 1)); c = mix(c, flat([0.20, 0.135, 0.085]), chip * 0.85)
    save(f, 'Bead', c, -6 * groove + 0.6 * g - 1.6 * chip + 0.8 * noise(125, 0.02), 0.6, 0.52 + 0.14 * run + 0.25 * chip, 0, 1 - 0.45 * np.clip(groove, 0, 1))
def plaid(f):       # 36 cm of heavy checked cloth, red and black
    y, x = np.mgrid[0:N, 0:N] / N; b = lambda t: step(0.0, 0.04, 0.25 - np.abs(((t * 3) % 1) - 0.5)); tw = np.sin(2 * np.pi * (x + y) * 90); v = np.clip(b(x) * (0.86 + 0.14 * tw) * 0.5 + b(y) * (0.86 - 0.14 * tw) * 0.5, 0, 1); n = noise(131, 0.015)
    c = mix(flat([0.24, 0.022, 0.018]), flat([0.012, 0.011, 0.012]), v) * (0.9 + 0.12 * n + 0.10 * noise(132, 0.2) + 0.05 * tw)[..., None]; save(f, 'Plaid', c, 0.8 * tw + 1.6 * n, 0.5, 0.93)
def knit(f):        # 12 cm of ribbed wool, upright ribs of stitches
    y, x = np.mgrid[0:N, 0:N] / N; k = 12; u = (x * k) % 1; v = y * 16; s = np.abs(np.sin(np.pi * (v + np.abs(u - 0.5) * 1.4))); body = np.sin(np.pi * u) ** 0.6; h = body * (0.55 + 0.45 * s); fuzz = noise(141, 0.02)
    save(f, 'Knit', flat([0.95, 0.95, 0.93]) * (0.42 + 0.58 * h + 0.08 * fuzz)[..., None], 11 * h + 1.2 * fuzz, 0.7, 0.95, 0, 0.55 + 0.45 * h)

def paint(f):       # 200 cm of old gloss paint on plaster: tinted by the vertex colour, bare and stained in places
    flake = noise(151, 0.045, rough=1.2) + 0.30 * noise(152, 0.02) - 0.25 * step(-0.6, 0.6, noise(163, 0.5)); chip = step(1.10, 1.20, flake); rim = step(0.90, 1.13, flake) - chip;     # small flakes: a big one is known again every time the picture repeats
    run = step(0.35, 1.5, noise(153, 0.5, stretch=(8, 0.5))); hand = step(0.5, 1.5, noise(154, 0.10)); big = noise(155, 0.6)
    cr = np.abs(noise(156, 0.4, rough=1.3)); crack = (1 - step(0.0, 0.007, cr)) * step(0.3, 0.9, noise(157, 0.4)); s = scratches(158, 70)
    c = flat([0.72, 0.71, 0.66]) * (1 + 0.06 * big + 0.02 * noise(159, 0.02))[..., None]; c = mix(c, flat([0.40, 0.31, 0.18]), run * 0.30); c = mix(c, flat([0.34, 0.31, 0.26]), hand * 0.12); c = c * (1 - 0.18 * s - 0.25 * np.clip(rim, 0, 1))[..., None]; c = mix(c, flat([0.46, 0.43, 0.37]) * (1 + 0.12 * noise(160, 0.02))[..., None], chip * 0.9); c = mix(c, flat([0.10, 0.09, 0.07]), crack * 0.7)
    save(f, 'Paint', c, -3.2 * chip + 1.2 * np.clip(rim, 0, 1) + 0.35 * noise(161, 0.05) + 1.6 * noise(162, 0.2) - 2 * crack, 0.45, np.clip(0.46 + 0.10 * run + 0.14 * hand + 0.5 * chip + 0.04 * big, 0, 1))
def lino(f):        # 200 cm of hospital linoleum: two welded lengths, flecked, polished in the middle, wheel marks
    y, x = np.mgrid[0:N, 0:N]; seam = np.minimum(y % 512, 512 - y % 512).astype(float); joint = 1 - step(0.8, 2.2, seam); fl = noise(171, 0.006); fl2 = noise(172, 0.010); fleck = step(0.75, 1.0, fl) * 0.6 - step(0.75, 1.0, fl2) * 0.6
    wear = step(-0.2, 1.3, noise(173, 0.4)); dirt = step(0.1, 1.4, noise(174, 0.25) + 0.5 * np.exp(-seam / 14)); im = Image.new('L', (N, N)); d = ImageDraw.Draw(im); r = np.random.default_rng(175)
    for _ in range(16):
        a, b, l, k = r.uniform(0, N), r.uniform(0, N), r.uniform(80, 420), r.uniform(-60, 60); pts = [(a + l * t, b + k * t * t) for t in np.linspace(0, 1, 12)]; v = int(r.uniform(60, 190))
        for ox in (-N, 0, N):
            for oy in (-N, 0, N): d.line([(p + ox, q + oy) for p, q in pts], fill=v, width=int(r.integers(2, 6)))
    mark = np.asarray(im.filter(ImageFilter.GaussianBlur(1.4))) / 255.0; s = scratches(176, 200)
    c = flat([0.245, 0.27, 0.245]) * (1 + 0.30 * fleck + 0.06 * noise(177, 0.3))[..., None]; c = mix(c, flat([0.30, 0.29, 0.25]), wear * 0.25); c = mix(c, flat([0.07, 0.062, 0.05]), np.clip(dirt * 0.42 + joint * 0.8, 0, 1)); c = mix(c, flat([0.03, 0.03, 0.03]), mark * 0.55)
    save(f, 'Lino', c, -1.2 * joint + 0.9 * noise(178, 0.10) - 0.3 * s, 0.35, np.clip(0.20 + 0.16 * wear + 0.26 * dirt + 0.2 * joint + 0.2 * s + 0.15 * mark, 0, 1))
def acoustic(f):    # 61 cm: one mineral ceiling tile, pitted
    r = np.random.default_rng(181); im = Image.new('L', (N, N)); d = ImageDraw.Draw(im); y, x = np.mgrid[0:N, 0:N]
    for _ in range(5200): a, b, q = r.uniform(0, N), r.uniform(0, N), r.exponential(1.0) + 0.7; w = r.uniform(1, 2.6); d.ellipse((a - q * w, b - q, a + q * w, b + q), fill=int(r.uniform(120, 255)))
    pit = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8))) / 255.0; e = np.minimum(np.minimum(x, N - x), np.minimum(y, N - y))
    c = flat([0.62, 0.60, 0.54]) * (1 + 0.05 * noise(183, 0.3) + 0.03 * noise(184, 0.01))[..., None]; c = mix(c, flat([0.10, 0.095, 0.085]), pit * 0.7)
    save(f, 'Acoustic', c, -4 * pit + 0.5 * noise(185, 0.008) - 6 * (1 - step(0, 12, e)), 0.6, 0.94, 0, 1 - 0.4 * pit)

ALL = [floor, vinyl, steel, quilt, formica, enamel, tile, wood, plain, wool, snow, frost, planks, bead, plaid, knit, pine, plaster, shingle, paint, lino, acoustic]
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for t in ALL:
        if len(sys.argv) < 3 or t.__name__ in sys.argv[2:]: t(sys.argv[1]); print(t.__name__)
