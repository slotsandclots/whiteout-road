"""Draws the tiling surfaces every landscape piece shares: python3 surfaces.py [name...]
Nothing is downloaded. For each: T_Land_<name>_D (colour), _N (normal, OpenGL), _M (red roughness, green height, blue metal), 1024 x 1024.
"""
import os, sys
import math
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
WORK = os.path.expanduser(os.environ.get('LANDSCAPE_WORK', '~/landscape-work')) + '/'
N = 1024
SIZE = dict(rock=3.0, bark=1.2, birch=1.2, wood=1.0, galv=1.0, rust=1.0, concrete=3.0, ice=4.0, asphalt=2.0, snow=2.6, gravel=1.3, rubber=1.0, soil=1.0, white=1.0, stake=1.0, reflect=.2, green=1.5, rail=1.0, lamp=1.0, forest=1.6, moss=1.0, grass=.5, leaf=.3, petal=.3, brook=1.8)        # metres of one tile
BASE = dict(mossrock='rock', mossbark='bark')        # these use the pictures of another surface, with moss in place of ice
SIZE.update({k: SIZE[v] for k, v in BASE.items()})
SECOND = dict(galv='rust', green='rust', rail='rust', forest='moss', mossrock='moss', mossbark='moss')        # what the blue of the vertex colour brings out; ice on everything else


def fractal(seed, beta=2.0, low=1, high=N, sx=1.0, sy=1.0):
    """noise without a seam. beta: how smooth; low/high: waves per tile; sx, sy > 1 stretch it along that axis"""
    R = np.random.default_rng(seed); f = np.fft.fftfreq(N) * N; fx, fy = np.meshgrid(f * sx, f * sy); r = np.hypot(fx, fy); r[0, 0] = 1
    a = r ** (-beta / 2 - .5) * (r >= low) * np.exp(-(r / high) ** 4); a[0, 0] = 0
    z = np.fft.ifft2(np.fft.fft2(R.standard_normal((N, N))) * a).real; return z / z.std()


def cells(n, seed, sx=1.0, sy=1.0, warp=0.0):
    """distance to the edge between cells (0 on the edge), and a random number per cell"""
    R = np.random.default_rng(seed); p = R.random((n, 2)); q = np.concatenate([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); idx = np.tile(np.arange(n), 9)
    x, y = np.meshgrid(np.arange(N) / N, np.arange(N) / N)
    if warp: x = x + warp * fractal(seed + 50, 2.4, 2, 60); y = y + warp * fractal(seed + 51, 2.4, 2, 60)
    d, i = cKDTree(q * (sx, sy)).query(np.stack([x * sx, y * sy], -1).reshape(-1, 2), k=2, workers=-1)
    a, b = q[i[:, 0]] * (sx, sy), q[i[:, 1]] * (sx, sy); e = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(a - b, axis=1) + 1e-9)
    return e.reshape(N, N), R.random(n)[idx[i[:, 0]]].reshape(N, N)


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]
def flat(c): return np.broadcast_to(np.array(c, float), (N, N, 3))
def blur(z, s): return ndi.gaussian_filter(z, s, mode='wrap')


def save(name, col, h, rough, metal=0.0, depth=.01):
    """h in 0..1 stands for `depth` metres"""
    px = SIZE[name] / N; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * depth / (2 * px); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * depth / (2 * px)
    n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=-1, keepdims=True); lin = np.clip(col, 0, 1); s = np.where(lin < .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055)
    put = lambda a, k: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(WORK + 'T_Land_%s_%s.jpg' % (name, k), quality=93, subsampling=0)
    put(s, 'D'); put(n * .5 + .5, 'N'); put(np.dstack([np.broadcast_to(rough, h.shape), h, np.broadcast_to(metal, h.shape)]), 'M')


def unit(h): a, b = np.percentile(h, (.3, 99.7)); return np.clip((h - a) / (b - a), 0, 1)


def rock():
    big, mid, fine = fractal(1, 2.2, 1, 40), fractal(2, 1.7, 6, 200), fractal(3, .9, 60, 500); e, v = cells(26, 4, 1, 1, .035); e2, v2 = cells(170, 5, 1, 1.7, .02); band = fractal(6, 2.2, 1, 90, .35, 1.6)
    crack = ss(.0, .010, e) * .6 + .4 * ss(0, .005, e2); h = unit(.50 * big + .55 * mid + .16 * fine + .7 * band + 1.1 * (v - .5) + .55 * (v2 - .5) + 1.5 * (crack - 1))
    c = mix((.085, .083, .082), (.215, .205, .192), ss(.15, .85, h)); c = mix(c, (.15, .118, .088), ss(.5, 1.8, fractal(8, 2, 2, 60)) * .55); grain = fractal(9, .3, 200, 700); c = c * (1 + .11 * grain[..., None]); c = c * (1 - .55 * (1 - crack))[..., None]
    li = ss(1.05, 1.45, fractal(10, 1.6, 6, 220)) * ss(.35, .6, h); c = mix(c, (.27, .275, .235), li * .7); save('rock', c, h, .82 - .10 * h + .08 * li, 0, .042)


def bark():
    e, v = cells(230, 11, 5.0, 1, .012); f = fractal(12, 1.6, 4, 300, .25, 1); h = unit(1.5 * ss(0, .06, e) + .5 * v + .33 * f + .10 * fractal(13, .6, 80, 500))
    c = mix((.030, .024, .020), (.165, .143, .122), h ** 1.2); c = mix(c, (.19, .185, .165), ss(.8, 1.7, fractal(14, 2, 3, 90)) * h * .6); save('bark', c * (1 + .08 * fractal(15, .4, 100, 600))[..., None], h, .92, 0, .022)


def birch():
    R = np.random.default_rng(21); mark = np.zeros((N, N)); x, y = np.meshgrid(np.arange(N), np.arange(N))
    for _ in range(330):
        cx, cy, w, t = R.uniform(0, N), R.uniform(0, N), R.uniform(12, 120) * R.random() + 10, R.uniform(2.5, 8); dx = (x - cx + N / 2) % N - N / 2; dy = (y - cy + N / 2) % N - N / 2; mark = np.maximum(mark, np.exp(-(np.abs(dx) / w) ** 3 - (dy / t) ** 2))
    peel = ss(.9, 1.5, fractal(22, 2, 2, 100, .6, 1.6)); scar = ss(1.25, 1.8, fractal(23, 2.0, 3, 60)); f = fractal(24, 1.4, 4, 300, .35, 1.6)
    c = mix(flat((.40, .385, .35)), (.58, .56, .52), ss(-1, 1, f)); c = mix(c, (.40, .30, .21), peel * .55); c = mix(c, (.045, .040, .037), np.clip(mark * .9 + scar, 0, 1)); save('birch', c, unit(.35 * f - 1.6 * mark - 1.8 * scar + .6 * peel), .62 + .25 * np.clip(mark + scar, 0, 1), 0, .006)


def wood():
    g = fractal(31, 1.5, 6, 400, 1, .045); r = fractal(32, 2, 3, 60, 1, .08); check = ss(1.75, 2.3, fractal(33, 1.7, 6, 200, 1, .035)); h = unit(.6 * g + .5 * r - 2.2 * check)
    c = mix((.085, .070, .057), (.235, .212, .185), h); c = mix(c, (.03, .025, .02), check * .9); save('wood', c * (1 + .06 * fractal(34, .5, 100, 500, 1, .2))[..., None], h, .86, 0, .007)


def galv():
    e, v = cells(2400, 41); f = fractal(42, 2, 2, 100, 1.0, .35); s = fractal(43, 1.4, 5, 300, 1.2, .12); c = flat((.335, .35, .36)) * (1 + .10 * (v - .5) + .06 * f + .05 * s)[..., None]; dirt = ss(.7, 2.2, s + .5 * f); c = mix(c, (.13, .115, .10), dirt * .6)
    save('galv', c, unit(.2 * v + .3 * f), np.clip(.42 + .08 * (v - .5) + .06 * f + .35 * dirt, .2, 1), .85 - .6 * dirt, .0008)


def rust():
    a, b, d = fractal(51, 1.7, 3, 300), fractal(52, .9, 30, 500), ss(.3, 1.3, fractal(53, 1.8, 3, 160)); h = unit(.6 * a + .3 * b); c = mix((.070, .026, .013), (.235, .088, .030), h); c = mix(c, (.040, .026, .022), d * .7); save('rust', c * (1 + .12 * b)[..., None], h, .90, .12, .003)


def concrete():
    f, g = fractal(61, 2, 1, 60), fractal(62, .8, 60, 500); st = fractal(63, 2, 2, 140, .32, 1.2); pit = ss(2.0, 2.6, fractal(64, .9, 60, 260)); y = np.arange(N)[:, None] / N; seam = np.exp(-(((y * 8) % 1 - .5) / .012) ** 2) * (.5 + .4 * ss(-1, 1, f)); e, _ = cells(7, 65, 1, 1, .04); cr = 1 - ss(0, .0018, e)
    h = unit(.25 * f + .2 * g - 1.6 * pit - .8 * seam - 2 * cr) ; c = flat((.27, .262, .245)) * (1 + .10 * f + .05 * g)[..., None]; c = mix(c, (.085, .078, .070), ss(.2, 2.2, st) * .42); c = mix(c, (.05, .047, .043), np.clip(pit * .7 + .3 * seam + cr * .8, 0, 1)); save('concrete', c, h, .88, 0, .008)


def ice():
    f, g = fractal(71, 2.1, 2, 50), fractal(72, 1.6, 8, 300); e, _ = cells(16, 73, 1, 1, .05); e2, _ = cells(60, 74, 1, 1, .04); cr = (.55 * np.exp(-(e / .0016) ** 2) + .22 * np.exp(-(e2 / .0011) ** 2)) * ss(-.6, .9, f); halo = np.exp(-e / .02) * .25; bub = ss(1.5, 2.3, fractal(75, 1.0, 40, 320)); milk = np.clip((.38 + .50 * ss(-1.6, 1.8, f + .25 * g)) + halo + cr * .8 + bub * .35, 0, 1)
    c = mix((.105, .165, .190), (.52, .585, .625), milk); save('ice', c, unit(.4 * f + .25 * g - .8 * cr), np.clip(.13 + .42 * milk, 0, 1), 0, .012)


def asphalt():
    e, v = cells(24000, 81); f, wear = fractal(82, 2, 1, 40), fractal(84, 1.8, 2, 60); stone = ss(0, .0028, e); h = unit(.30 * stone * (.5 + .7 * v) + .55 * wear + .25 * f); c = mix((.026, .026, .027), (.066, .064, .061), stone * v); e2, _ = cells(6, 83, 1, 1, .06); cr = 1 - ss(.0004, .0022, e2); c = mix(c * (1 + .14 * wear + .06 * f)[..., None], (.010, .010, .010), cr * .8); save('asphalt', c, np.clip(h - .5 * cr, 0, 1), .86, 0, .005)


def snow():
    f, g, w, k = fractal(91, 2.4, 1, 50), fractal(92, 1.0, 40, 500), fractal(93, 2.4, 3, 40, .7, 1.2), fractal(94, 1.5, 12, 160, 1.6, .55); h = unit(.62 * f + .10 * g + .34 * w + .20 * k); c = mix((.70, .745, .80), (.80, .825, .85), h); save('snow', c * (1 + .012 * g)[..., None], h, .78 - .08 * ss(1, 2.5, g), 0, .019)


def gravel():
    """broken stone, thrown on a heap: every stone is its own block with flat faces, the upper ones cover the lower"""
    R = np.random.default_rng(95); H, V, D = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N)); px = N / SIZE['gravel']
    for i in range(3000):
        r = px * R.uniform(.013, .034); q = int(r * 1.5) + 2; cx, cy = R.integers(0, N, 2); y, x = np.mgrid[-q:q + 1, -q:q + 1].astype(float); k = R.integers(5, 8); a = np.sort(R.uniform(0, 6.283, k)) if 0 else (np.arange(k) + R.uniform(-.35, .35, k)) * 6.283 / k; d = np.max([x * math.cos(t) + y * math.sin(t) - r * R.uniform(.62, 1.0) for t in a], 0); top = np.min([1.0 + (x * math.cos(t) + y * math.sin(t)) / r * R.uniform(.15, .75) for t in R.uniform(0, 6.283, 4)], 0)
        z = R.uniform(.25, .75) + .30 * top * ss(.5, -r * .34, d); z = np.where(d < 0, z, 0); iy, ix = np.ix_((cy + np.arange(-q, q + 1)) % N, (cx + np.arange(-q, q + 1)) % N); up = z > H[iy, ix]; H[iy, ix] = np.where(up, z, H[iy, ix]); V[iy, ix] = np.where(up, R.random(), V[iy, ix]); D[iy, ix] = np.where(up, ss(0, -4.5, d) * np.clip(.35 + .65 * top, .3, 1.1), D[iy, ix])
    f, w = fractal(96, 1.4, 20, 400), fractal(97, 2.2, 1, 12); hid = ss(.25, .80, H) * (.12 + .88 * D); c = mix((.012, .011, .010), (.235, .225, .210), hid * (.30 + .70 * V)); c = mix(c, (.16, .105, .070), (V > .86) * .45 * hid); save('gravel', c * (1 + .10 * f)[..., None], unit(.55 * unit(H) + .22 * w), .9, 0, .040)


def soil():
    f, g = fractal(111, 1.6, 4, 300), fractal(112, .8, 60, 500); st = ss(1.5, 1.9, fractal(113, 1.2, 14, 120)); h = unit(.6 * f + .25 * g + .8 * st); save('soil', mix(mix((.022, .016, .012), (.088, .072, .058), h), (.16, .15, .14), st * .8), h, .95, 0, .03)


def strokes(n, seed, length, width, curl=.3):
    """n short lines strewn over the tile: which one lies on top (height), and a random number for each"""
    R = np.random.default_rng(seed); h, v = np.zeros((N, N)), np.zeros((N, N))
    for i in range(n):
        x, y, a, l, t = R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.283), length * R.uniform(.6, 1.3), np.linspace(-.5, .5, int(length * 1.6)); b = a + curl * R.normal() * t; X, Y, z, r = x + l * t * np.cos(b), y + l * t * np.sin(b), .35 + .65 * i / n, R.random()
        for d in np.arange(-width, width + .5): u, w = (X - d * np.sin(a)).astype(int) % N, (Y + d * np.cos(a)).astype(int) % N; h[w, u] = z * (1 - .5 * abs(d) / (width + .5)); v[w, u] = r
    return h, v


def forest():
    """the floor of a spruce wood: brown needles, bits of bark, dark earth between"""
    h, v = strokes(15000, 121, 26, 1.1); f, g = fractal(122, 1.8, 2, 200), fractal(123, .8, 60, 500); c = mix((.020, .014, .009), (.125, .072, .036), ss(.15, 1, h) * (.45 + .55 * v)); c = mix(c, (.165, .135, .095), ss(.86, .95, v) * (h > 0) * .8); c = c * (1 + .16 * f)[..., None]; bit = ss(1.7, 2.1, fractal(124, 1.3, 12, 120)); c = mix(c, (.060, .045, .035), bit * .8)
    save('forest', c, unit(.8 * h + .35 * f + .1 * g + .8 * bit), .93, 0, .022)


def moss():
    e, v = cells(2600, 131, 1, 1, .01); f, g = fractal(132, 2.0, 2, 90), fractal(133, .9, 50, 500); s = ss(0, .012, e); h = unit(s * (.6 + .5 * v) + .5 * f + .16 * g); c = mix((.018, .030, .008), (.115, .150, .030), h); c = mix(c, (.150, .150, .045), ss(.5, 1.8, fractal(134, 1.9, 2, 60)) * .55); save('moss', c * (1 + .10 * g)[..., None], h, .95, 0, .025)


def blade(name, a, b, seed): f, g = fractal(seed, 1.5, 4, 300, 1.6, .10), fractal(seed + 1, 2, 1, 30); save(name, mix(a, b, unit(.6 * f + .7 * g)), unit(f), .62, 0, .001)
def grass(): blade('grass', (.060, .105, .018), (.215, .235, .070), 141)
def leaf(): blade('leaf', (.090, .165, .022), (.230, .310, .060), 143)
def petal(): blade('petal', (.62, .62, .56), (.80, .80, .74), 145)


def brook():
    """clear melt water over dark stones: the stones are painted, the ripples are real"""
    e, v = cells(420, 151, 1, 1, .02); s = ss(0, .018, e); f, w = fractal(152, 2, 1, 40), fractal(153, 2.3, 3, 60, .55, 1.5); c = mix((.008, .012, .010), (.052, .054, .040), s * v * ss(-1.2, 1.2, f)); foam = ss(2.1, 2.8, w); save('brook', mix(c, (.30, .34, .34), foam * .35), unit(w), .06 + .3 * foam, 0, .0065)


def rubber():
    f = fractal(97, 1.4, 3, 400); save('rubber', flat((.020, .020, .021)) * (1 + .15 * f)[..., None], unit(f), .7, 0, .002)


def painted(name, c, seed, wear):
    f, s = fractal(seed, 1.8, 3, 200), ss(wear, wear + .5, fractal(seed + 1, 1.5, 5, 300)); save(name, mix(flat(c) * (1 + .06 * f)[..., None], (.11, .10, .09), s * .8), unit(f - 2 * s), .5 + .3 * s, 0, .001)
def white(): painted('white', (.60, .60, .57), 101, 1.5)
def green(): painted('green', (.050, .092, .078), 107, 1.35)
def rail(): f = fractal(114, 1.6, 4, 300, .1, 1); save('rail', flat((.085, .058, .045)) * (1 + .2 * f)[..., None], unit(f), .8, .3, .002)
def lamp(): pass
def stake(): painted('stake', (.62, .16, .025), 104, 1.7)
def reflect():
    x, y = np.meshgrid(np.arange(N) / N * 24, np.arange(N) / N * 24); h = np.maximum(np.abs((x + y / 2) % 1 - .5), np.abs((x - y / 2) % 1 - .5)) * 2; save('reflect', mix((.55, .22, .02), (.75, .42, .06), h), h, .22, .3, .0008)


if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True); [globals()[k]() for k in sys.argv[1:] or SIZE if k not in BASE]
