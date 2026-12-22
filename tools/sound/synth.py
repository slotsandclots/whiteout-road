"""Building blocks for make_sounds.py. Everything is made from noise and sines: no recordings, so no licences.
Loops are built on a circle (filters by FFT, slow movements that fit a whole number of times), so they close without a seam."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter

SR = 32000
TAU = 2 * np.pi


def rng(seed): return np.random.default_rng(seed)
def t(sec): return np.arange(int(round(sec * SR))) / SR
def zeros(sec): return np.zeros(int(round(sec * SR)))
def db(v): return 10 ** (v / 20)
def norm(x, peak=1.0): return x * (peak / max(1e-9, np.abs(x).max()))
def rms(x): return float(np.sqrt(np.mean(x ** 2)) + 1e-12)
def unit(x): return x / rms(x)


# ---- one-shots: ordinary filters
def lp(x, hz, order=2): return sosfilt(butter(order, min(hz, SR * .49), 'low', fs=SR, output='sos'), x)
def hp(x, hz, order=2): return sosfilt(butter(order, hz, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, order=2): return hp(lp(x, hi, order), lo, order)


def add(dst, src, at, vol=1.0):
    i = int(round(at * SR))
    n = min(len(src), len(dst) - i)
    if n > 0: dst[i:i + n] += src[:n] * vol
    return dst


def env(n, attack, decay):
    """Rises in `attack` seconds, then dies by 60 dB in `decay` seconds."""
    x = np.arange(n) / SR
    return np.minimum(1, x / max(attack, 1e-4)) * np.exp(-6.9 * np.maximum(0, x - attack) / decay)


def fade(x, a=0.004, b=0.03):
    n = len(x); y = x.copy(); i, o = max(1, int(a * SR)), max(1, int(b * SR))
    y[:i] *= np.linspace(0, 1, i); y[-o:] *= np.linspace(1, 0, o)
    return y


def modes(sec, freqs, decays, amps, seed=0, bend=0.0):
    """A struck thing: each frequency rings and dies by itself."""
    x = t(sec); r = rng(seed); y = np.zeros(len(x))
    for f, d, a in zip(freqs, decays, amps):
        ph = TAU * f * (x + bend * (1 - np.exp(-x * 9)) / 9)
        y += a * np.sin(ph + r.uniform(0, TAU)) * np.exp(-6.9 * x / d)
    return y * np.minimum(1, x / 0.0008)


def grains(sec, rate, lo, hi, dlo, dhi, seed, shape=None, power=2.5):
    """Many tiny breaks: snow crushing, glass, ice, sparks. `rate` a second, `shape(u)` their density along the sound."""
    r = rng(seed); n = int(sec * SR); y = np.zeros(n + SR // 4); count = r.poisson(rate * sec)
    at = r.uniform(0, 1, count)
    if shape is not None: at = at[r.uniform(0, 1, count) < shape(at)]
    for u in at:
        i = int(u * n); L = int(r.uniform(dlo, dhi) * SR) + 8; f = np.exp(r.uniform(np.log(lo), np.log(hi)))
        x = np.arange(L) / SR
        g = (0.45 * np.sin(TAU * f * x + r.uniform(0, TAU)) + 0.8 * r.normal(size=L) * np.sin(TAU * f * x)) * np.exp(-5 * np.arange(L) / L)
        y[i:i + L] += g * r.uniform(0, 1) ** power
    return y[:n]


def drive(x, k): return np.tanh(x * k) / np.tanh(k)


# ---- places
_ir = {}
def room(kind):
    """What a place gives back, as an impulse response without the direct sound."""
    if kind in _ir: return _ir[kind]
    sec, bands, early, seed = {
        #        length  (low, high, seconds to die, level)                                    early reflections
        'hall':   (4.2, [(60, 300, 4.0, .9), (300, 1500, 3.4, 1.), (1500, 5000, 1.7, .55)], [(.021, .5), (.034, .45), (.052, .35), (.071, .3)], 1),
        'forest': (2.6, [(80, 400, 2.2, .7), (400, 1800, 1.6, .7), (1800, 4500, .8, .25)], [(.31, .30), (.47, .22), (.82, .16), (1.24, .10)], 2),
        'room':   (0.7, [(120, 600, .5, .8), (600, 4000, .4, .8)], [(.006, .6), (.011, .5), (.017, .4)], 3),
        'metal':  (1.1, [(150, 900, .9, .9), (900, 5000, .6, .8)], [(.004, .7), (.009, .6), (.013, .5)], 4),
        'far':    (3.4, [(60, 250, 3.2, 1.), (250, 900, 2.2, .6)], [(.6, .25), (1.1, .2), (1.7, .12)], 5),
    }[kind]
    x = t(sec); y = np.zeros(len(x)); r = rng(900 + seed)
    for lo, hi, d, a in bands: y += a * unit(bp(r.normal(size=len(x)), lo, hi)) * np.exp(-6.9 * x / d) * np.minimum(1, x / .02)
    y *= .05
    for at, a in early: y[int(at * SR)] += a
    _ir[kind] = y / np.sqrt(np.sum(y ** 2))
    return _ir[kind]


def wet(x, kind, mix, tail=None):
    ir = room(kind); y = fftconvolve(x, ir)
    n = len(x) + int((tail if tail is not None else len(ir) / SR) * SR); out = np.zeros(max(n, len(x))); out[:len(x)] = x
    m = min(len(y), len(out)); out[:m] += mix * y[:m]
    return fade(out, .001, .15)


def wet_loop(x, kind, mix):
    """The same for a loop: the tail comes round to the beginning."""
    ir = room(kind); n = len(x); k = np.zeros(n)
    for i in range(0, len(ir), n): part = ir[i:i + n]; k[:len(part)] += part
    return x + mix * np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(k), n)


# ---- loops: noise on a circle
def cnoise(n, seed, curve):
    """Noise that closes on itself. `curve(f)` is how loud each frequency is."""
    f = np.fft.rfftfreq(n, 1 / SR); r = rng(seed)
    return unit(np.fft.irfft(curve(np.maximum(f, 1)) * np.exp(1j * r.uniform(0, TAU, len(f))), n))


def band(lo, hi, slope=0.0, edge=4):
    return lambda f: (f / lo) ** slope / np.sqrt(1 + (lo / f) ** edge) / np.sqrt(1 + (f / hi) ** edge)


def wander(n, seed, fastest, lo, hi, bend=1.0):
    """A slow random movement between lo and hi that ends where it began. `fastest` in changes a second."""
    f = np.fft.rfftfreq(n, 1 / SR); r = rng(seed); c = np.where((f > 0) & (f <= fastest), 1 / np.sqrt(np.maximum(f, .02)), 0)
    y = np.fft.irfft(c * r.normal(size=len(f)) * np.exp(1j * r.uniform(0, TAU, len(f))), n)
    rank = .5 + .5 * np.tanh(1.1 * y / (y.std() + 1e-9))
    return lo + (hi - lo) * rank ** bend


def whistle(n, seed, hz, width):
    """Air singing in a gap: a narrow band of noise that follows `hz`."""
    f = np.fft.fftfreq(n, 1 / SR); r = rng(seed)
    c = np.fft.ifft(np.exp(-(f / width) ** 2) * np.exp(1j * r.uniform(0, TAU, n)))
    turns = np.cumsum(hz) / SR; turns += (np.round(turns[-1]) - turns[-1]) * np.arange(n) / n
    return unit(np.real(c * np.exp(1j * TAU * turns)))


def csine(n, hz, phase=0.0):
    k = round(hz * n / SR); return np.sin(TAU * k * np.arange(n) / n + phase)


def ring_add(dst, src, at, vol=1.0):
    i = (int(at * SR) + np.arange(len(src))) % len(dst); np.add.at(dst, i, src * vol); return dst


# ---- files: mono IMA ADPCM, a quarter of the size, in the layout the game already reads for voices
STEP = [7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
IDX = [-1, -1, -1, -1, 2, 4, 6, 8]
BLOCK = 1024; PER = (BLOCK - 4) * 2 + 1


def write_adpcm(path, x, rate):
    import struct
    pcm = np.clip(np.round(x * 32767), -32768, 32767).astype(int); n = len(pcm); blocks = -(-n // PER)
    pcm = np.concatenate([pcm, np.zeros(blocks * PER - n, int)]).tolist(); out = bytearray(blocks * BLOCK); idx = 0
    for b in range(blocks):
        at = b * BLOCK; p = pcm[b * PER]; struct.pack_into('<h', out, at, p); out[at + 2] = idx
        for k in range(1, PER):
            s = STEP[idx]; d = pcm[b * PER + k] - p; c = 0
            if d < 0: c = 8; d = -d
            v = s >> 3
            if d >= s: c |= 4; d -= s; v += s
            if d >= s >> 1: c |= 2; d -= s >> 1; v += s >> 1
            if d >= s >> 2: c |= 1; v += s >> 2
            p = max(-32768, min(32767, p - v if c & 8 else p + v)); idx = max(0, min(88, idx + IDX[c & 7]))
            out[at + 4 + ((k - 1) >> 1)] |= c << 4 if (k - 1) & 1 else c
    h = b'RIFF' + struct.pack('<I', 52 + len(out)) + b'WAVEfmt ' + struct.pack('<IHHIIHHHH', 20, 0x11, 1, rate, round(rate * BLOCK / PER), BLOCK, 4, 2, PER) + b'fact' + struct.pack('<II', 4, n) + b'data' + struct.pack('<I', len(out))
    open(path, 'wb').write(h + bytes(out))
