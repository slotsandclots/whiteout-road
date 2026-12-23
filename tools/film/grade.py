"""Develops the pictures of film.py: exposure, the glow round bright things, falling snow, the curve of film, grain. Then puts them together.
python3 grade.py cut.json out.mp4     or: python3 grade.py folder still.png s0_0005
cut.json: {"fps": 24, "wide": 1280, "sounds": "folder", "parts": [{"dir": "f1", "from": 0, "to": 24.9, "fade": 0.3}], "gap": 0.6, "tail": 1.0,
"subs": [[13.2, 15.6, "You", "Mara?"]], "sound": [{"file": "fire", "at": 0, "gain": 0.4, "loop": 40, "in": 1, "out": 2, "pan": 0}]}
Times in "subs" and "sound" are times in the finished film. Parts are joined over black."""
import sys, os, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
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


def font(px, bold=False):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans%s.ttf'):
        try: return ImageFont.truetype(p % ('-Bold' if bold else '' if 'dejavu' in p else '-Regular'), px)
        except OSError: pass
    return ImageFont.load_default(px)


def write(im, who, text):
    d = ImageDraw.Draw(im); w, h = im.size; f, b = font(h // 21), font(h // 21, True); a = who + ':  '; x = (w - d.textlength(a, b) - d.textlength(text, f)) / 2; y = h * .885
    for dx, dy, c, e in ((1, 1, (0, 0, 0), (0, 0, 0)), (0, 0, (226, 190, 130), (232, 232, 228))): d.text((x + dx, y + dy), a, c, b); d.text((x + dx + d.textlength(a, b), y + dy), text, e, f)


def sound(cut, length, out, rate=48000):
    """lays the recordings under the film; each is read with ffmpeg, whatever its format"""
    n = int(length * rate); mix = np.zeros((n, 2), np.float32)
    for c in cut.get('sound', []):
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(cut['sounds'], c['file'] + '.wav'), '-ac', '1', '-ar', str(rate), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); want = int(c.get('loop', c.get('cut', len(a) / rate)) * rate)
        if want > len(a):  # loops with its end laid over its beginning, so no seam is heard
            k = min(rate // 2, len(a) // 4); r = np.linspace(0, 1, k); b = a[:-k].copy(); b[:k] = b[:k] * np.sqrt(r) + a[-k:] * np.sqrt(1 - r); a = np.tile(b, want // len(b) + 1)
        a = a[:want] * c.get('gain', 1); i, o = int(c.get('in', .005) * rate), int(c.get('out', .02) * rate); a[:i] *= np.linspace(0, 1, len(a[:i])); a[-o:] *= np.linspace(1, 0, len(a[-o:])); s = int(c['at'] * rate); a = a[:max(0, n - s)]; p = c.get('pan', 0); mix[s:s + len(a)] += a[:, None] * (min(1, 1 - p), min(1, 1 + p))
    mix = np.tanh(mix); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(rate), '-ac', '2', '-i', '-', out], input=mix.astype(np.float32).tobytes(), check=True)


def one(job):
    folder, name, meta, fade, wide, sub = job
    im = Image.new('RGB', (wide, wide * 536 // 1280)) if name is None else develop(folder, name, meta).resize((wide, wide * 536 // 1280), Image.LANCZOS)
    if fade < 1: im = im.point(lambda v: int(v * fade))
    if sub: write(im, *sub)
    return im.tobytes()


def movie(path, out):
    from multiprocessing import Pool
    cut = json.load(open(path)); fps, wide = cut.get('fps', 24), cut.get('wide', 1280); wide -= wide % 2; jobs = []; black = lambda s: jobs.extend([(None, None, None, 1, wide)] * int(s * fps))
    for k, p in enumerate(cut['parts']):
        if k: black(cut.get('gap', .6))
        fr = []
        for s in sorted(int(f[1:-5]) for f in os.listdir(p['dir']) if f[0] == 's' and f.endswith('.json')): fr += [(p['dir'], 's%d_%04d' % (s, i), m) for i, m in enumerate(json.load(open(p['dir'] + '/s%d.json' % s))) if os.path.exists(p['dir'] + '/s%d_%04d.npy' % (s, i))]
        fr = [f for f in fr if p.get('from', 0) <= f[2]['t'] <= p.get('to', 1e9)]; n = len(fr); q = max(1, int(p.get('fade', .4) * fps)); jobs += [(*f, min(1, (i + 1) / q, (n - i) / q), wide) for i, f in enumerate(fr)]
    black(cut.get('tail', 1)); subs = [next(((w, x) for a, b, w, x in cut.get('subs', []) if a <= i / fps < b), None) for i in range(len(jobs))]; wav = out + '.wav'; sound(cut, len(jobs) / fps, wav)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (wide, wide * 536 // 1280), '-r', str(fps), '-i', '-', '-i', wav, '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
    with Pool() as pool:
        for b in pool.imap(one, [(*j, s) for j, s in zip(jobs, subs)], 4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); os.remove(wav); print(out, round(len(jobs) / fps, 1), 's')


if __name__ == '__main__':
    D, out = sys.argv[1], sys.argv[2]
    if out.endswith('.mp4'): movie(D, out)
    elif out.endswith('.png') or out.endswith('.jpg'):
        ims = []
        for n in sys.argv[3].split(','): s, i = n[1:].split('_'); m = json.load(open(D + '/s%s.json' % s))[int(i)]; ims.append(develop(D, n, m))
        w, h = ims[0].size; k = 1 if len(ims) == 1 else int(os.environ.get('COLS', 2)); O = Image.new('RGB', (w * k, h * ((len(ims) + k - 1) // k))); [O.paste(m, (i % k * w, i // k * h)) for i, m in enumerate(ims)]; O.save(out, quality=92) if out.endswith('.jpg') else O.save(out)
