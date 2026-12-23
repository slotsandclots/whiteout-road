"""Develops the pictures of film.py: exposure, the glow round bright things, falling snow, the curve of film, grain. Then puts them together.
python3 grade.py folder out.mp4 [sound.wav] [fps=24]     or: python3 grade.py folder still.png s0_0005"""
import sys, os, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf, zoom
EXPO = float(os.environ.get('EXPO', 5.5))


def glow(a):
    h, w = a.shape[:2]; s = a[:h // 4 * 4, :w // 4 * 4].reshape(h // 4, 4, w // 4, 4, 3).mean((1, 3)); b = np.minimum(np.maximum(s - .9, 0), 12); g = sum(k * np.stack([gf(b[..., c], r * w / 960) for c in range(3)], -1) for k, r in ((.35, 1.5), (.22, 5), (.13, 16)))
    return np.stack([np.asarray(Image.fromarray(g[..., c].astype(np.float32)).resize((w, h), 2)) for c in range(3)], -1)


def film(x):
    """a soft shoulder, a little blue in the shadows, warm highlights kept warm"""
    x = np.maximum(x, 0); l = x @ np.array((.25, .6, .15), np.float32); x = x * .92 + l[..., None] * .08; y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); return np.clip(y, 0, 1) ** (1 / 2.2)


class Snow:
    """flakes between the camera and the scene, in the space of the camera; the wind goes across the picture"""
    def __init__(s, n=1500): r = np.random.default_rng(2); s.p = r.uniform((-6, -3, .6), (6, 3, 11), (n, 3)); s.v = np.c_[r.uniform(.5, 1.0, n), r.uniform(-.95, -.6, n), r.uniform(-.1, .1, n)]; s.f = r.uniform(0, 6.3, n)
    def draw(s, a, t, fov, seed):
        h, w = a.shape[:2]; foc = w / 2 / math.tan(math.radians(fov / 2)); off = np.random.default_rng(seed).uniform(0, 6, 3); p = s.p + s.v * t + off * (1, .5, 0) + np.c_[.12 * np.sin(1.7 * t + s.f), .05 * np.sin(2.3 * t + s.f), 0 * s.f]
        p[:, 0] = (p[:, 0] + 6) % 12 - 6; p[:, 1] = (p[:, 1] + 3) % 6 - 3; z = p[:, 2]; x, y = w / 2 + foc * p[:, 0] / z, h / 2 - foc * p[:, 1] / z; r = np.maximum(.0035 * foc / z, .45); blur = np.abs(1 / z - 1 / 5.) * foc * .010; R = r + blur; al = (r / R) ** 2 * .62 * np.minimum(1, (r / .8)); lay = Image.new('L', (w * 2, h * 2)); ok = (x > -20) & (x < w + 20) & (y > -20) & (y < h + 20) & (al > .012); d = ImageDraw.Draw(lay)
        for i in np.nonzero(ok)[0][np.argsort(al[ok])]: X, Y, q = x[i] * 2, y[i] * 2, R[i] * 2; dx = s.v[i, 0] / 48 * foc / z[i]; d.ellipse((X - q - dx, Y - q, X + q + dx, Y + q), fill=int(255 * min(1, al[i] * 1.0)))
        m = np.asarray(lay.resize((w, h), Image.BOX), np.float32)[..., None] / 255; l = gf(a @ np.array((.3, .5, .2), np.float32), w / 40)[..., None]; return a * (1 - m * .8) + m * (l * np.array((1.0, 1.0, 1.05)) * 1.6 + np.array((.010, .014, .022)) * EXPO * .5)


SN = Snow()
def develop(folder, name, meta, fps=24):
    a = np.load(folder + '/' + name + '.npy').astype(np.float32) * EXPO; h, w = a.shape[:2]; a += glow(a) ; a = SN.draw(a, meta['t'], meta['fov'], meta['shot']); y, x = np.mgrid[0:h, 0:w]; v = 1 - .34 * (((x / w - .5) * 2) ** 2 * .7 + ((y / h - .5) * 2) ** 2 * .3) ** 1.3; b = film(a * v[..., None]); g = np.random.default_rng(int(meta['t'] * 1000)).normal(0, .011, (h, w, 1)).astype(np.float32); b = b + g * (1 - b * .6); b *= 1 - meta['fade']; return Image.fromarray((np.clip(b, 0, 1) * 255 + .5).astype(np.uint8))


if __name__ == '__main__':
    D, out = sys.argv[1], sys.argv[2]
    if out.endswith('.png') or out.endswith('.jpg'):
        ims = []
        for n in sys.argv[3].split(','): s, i = n[1:].split('_'); m = json.load(open(D + '/s%s.json' % s))[int(i)]; ims.append(develop(D, n, m))
        w, h = ims[0].size; k = 1 if len(ims) == 1 else int(os.environ.get('COLS', 2)); O = Image.new('RGB', (w * k, h * ((len(ims) + k - 1) // k))); [O.paste(m, (i % k * w, i // k * h)) for i, m in enumerate(ims)]; O.save(out, quality=92) if out.endswith('.jpg') else O.save(out)
