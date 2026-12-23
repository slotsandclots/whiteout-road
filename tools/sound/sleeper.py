"""The Sleeper's call and the people who hum it.
    python3 sleeper.py <folder with the recordings as 32 kHz mono wav> <folder with voice takes> [names]
Writes into the same folder and index.json as make_sounds.py. Needs numpy, scipy, pyworld and ffmpeg.

THE TUNE: D A Bb F E, and then it stops. The last step home, down to D, is never heard until the dawn. The storm sings it, the
called hum it, and the music (music.py) grows out of it.
The call is a real ship's horn and real bending steel, read slowly along the tune, in a real storm. The humming is made from the m and n of our own
voice takes: the sound of the closed mouth is theirs, moment by moment; only how high and how long is new."""
import functools, json, os, subprocess, sys, wave
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import fftconvolve, resample_poly
from make_sounds import OUT, loud as heard
from synth import SR, TAU, add, bp, db, fade, hp, lp, norm, rng, ring_add, unit, wet, wet_loop, wander, write_adpcm, zeros

TUNE = [(0, 2.), (7, 3.), (8, 1.), (3, 3.), (2, 4.)]   # half tones above D, beats
HOME = (0, 6.)                                         # only at the dawn
SOUNDS = {}


def sound(name, level, wide=0., loop=False):
    """level: for a loop its loudness in dBFS, for a single sound its loudest moment, as in make_sounds.py."""
    def keep(fn): SOUNDS[name] = dict(fn=fn, level=level, wide=wide, loop=loop); return fn
    return keep


def recording(name, a, b):
    with wave.open(os.path.join(REC, name + '.wav')) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1, name
        w.setpos(int(a * SR)); return hp(np.frombuffer(w.readframes(int((b - a) * SR)), np.int16) / 32768, 24)


def line(notes, beat, glide, rate=SR):
    """The tune as half tones over time, sliding from note to note like something that has no fingers."""
    s = np.concatenate([np.full(int(b * beat * rate), float(h)) for h, b in notes]); k = max(3, int(glide * rate)); w = np.hanning(k); w /= w.sum()
    return fftconvolve(np.pad(s, (k // 2, k - k // 2 - 1), mode='edge'), w, 'valid')


# ------------------------------------------------------------------ the call
def bowed(x, ratio):
    """Reads a recording along `ratio` (1 = as recorded), to and fro inside it so that it never ends."""
    n = len(x); p = np.cumsum(ratio); m = p % (2 * n - 2); m = np.where(m > n - 1, 2 * n - 2 - m, m); return np.interp(m, np.arange(n), x)


def call(notes, beat, deep, steel, seed):
    """The horn, two octaves under the people; a second one a little off, so that it beats; and steel that gives way under it."""
    s = line(notes, beat, 1.1 * beat); n = len(s); x = np.arange(n) / SR; horn = recording('ship_horn', 1.0, 5.4); y = zeros(0); y = np.zeros(n)
    for off, v, start in ((0, 1., 0), (.13, .7, 9000), (12.05, .35, 40000)):
        y += v * bowed(np.roll(horn, start), 2 ** ((s + off - 12 + .12 * np.sin(TAU * .11 * x + start)) / 12) * 73.42 / 69.2)
    y = unit(lp(y, 420 if deep else 700))
    if steel:
        g = recording('girders', 30.5, 34.5); y += steel * unit(lp(bowed(g, 2 ** ((s - 7) / 12) * .22), 500)) * wander(n, seed, .5, .1, 1.)
    turn = np.concatenate([np.hanning(int(b * beat * SR) + 1)[:-1] ** .35 * .75 + .25 for h, b in notes]); y = y * np.pad(turn, (0, n - len(turn)), mode='edge')
    return fade(y, 1.8, 2.6)


@sound('call_far', .30, .9)
def _():
    """From beyond the horizon. Somebody could still say it was the wind."""
    y = call(TUNE, 1.15, False, 0, 11); return fade(lp(wet(y, 'far', 1.6, 3.), 330), .5, 2.5)

@sound('call_near', .72, .9)
def _():
    """Nobody can say that any more."""
    y = call(TUNE, 1.3, True, .5, 12); w = recording('storm_inside', 50, 50 + len(y) / SR)[:len(y)]
    return fade(wet(y + .18 * unit(w) * np.hanning(len(w)), 'far', .9, 3.), .3, 2.5)

@sound('call_dawn', .92, .9)
def _():
    """It stands up. The tune goes home for the first time."""
    y = call(TUNE + [HOME], 1.45, True, .9, 13); return fade(np.tanh(.42 * wet(y, 'far', .8, 3.)), .3, 3.)

@sound('call_breath', .6, .9)
def _():
    """One note, for when it only turns over in its sleep: the lowest, and the steel of the sea bed."""
    y = call([(0, 3.), (-2, 3.)], 1.5, True, 1.2, 14); return fade(wet(y, 'far', .9, 2.5), .3, 2.)

@sound('wind_call', -27, .9, True)
def _():
    """The loudest storm, and the gusts have notes. It is the same storm as wind3; the tune is cut out of its own noise."""
    s = line(TUNE + [(2, 1.), (2, 2.)], 1.75, 1.2); n = len(s); storm = unit(recording('storm_inside', 76, 76 + n / SR + 2)[:n]) + .5 * unit(recording('blizzard', 4, 4 + n / SR + 1)[:n]); y = .75 * storm
    gust = wander(n, 21, .3, .25, 1.) * np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (1.5 * SR))
    air = np.pad(recording('blizzard', 1, 1 + n / SR), (0, SR))[:n]
    for h, v, q in ((12, 1., .012), (24, .45, .010), (19, .22, .012)):
        turns = TAU * np.cumsum(146.83 * 2 ** ((s + h) / 12) * (1 + .006 * wander(n, 30 + h, 1.5, -1, 1))) / SR
        z = np.fft.ifft(np.fft.fft(air * np.exp(-1j * turns)) * np.exp(-(np.fft.fftfreq(n, 1 / SR) / (146.8 * 2 ** (h / 12) * q * 2)) ** 2)); y += .62 * v * unit(np.real(z * np.exp(1j * turns))) * gust
    k = int(2.5 * SR); u = np.linspace(0, np.pi / 2, k); out = y[:-k].copy(); out[:k] = y[:k] * np.sin(u) + y[-k:] * np.cos(u); return out


# ------------------------------------------------------------------ the called
FR = 24000; STEP = 5.
@functools.lru_cache(None)
def mouth(who):
    """The held m and n of a voice: what the closed mouth does to the sound, frame by frame, and how much breath is in it."""
    import pyworld as pw
    sp, ap = [], []
    for f, a, b in PEOPLE[who][0]:
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(VOICES, f), '-ac', '1', '-ar', str(FR), '-f', 'f64le', '-'], capture_output=True, check=True).stdout, np.float64)
        f0, tm = pw.harvest(x, FR, f0_floor=60, f0_ceil=500); s = pw.cheaptrick(x, f0, tm, FR); p = pw.d4c(x, f0, tm, FR); i, j = int(a * 200), int(b * 200); s = s[i:j]; s = np.exp(gaussian_filter1d(np.log(s + 1e-14), 4, axis=0, mode='nearest')); sp.append(s / s.sum(1, keepdims=True)); ap.append(gaussian_filter1d(p[i:j], 4, axis=0, mode='nearest'))
    size = PEOPLE[who][1]; k = np.arange(FR // 48 + 13) / size; warp = lambda m: np.stack([np.interp(k, np.arange(len(r)), r) for r in m])
    return warp(np.concatenate(sp)), warp(np.concatenate(ap))

AGNES, MAN, TWO = ('picks-energy/18_agnes_1.wav', 1.05, 1.42), ('natural/best/player_breathing__plain.wav', 3.17, 3.54), ('picks-energy/03_player_2.wav', 2.09, 2.37)
PEOPLE = {   # where the m and n are, how much bigger or smaller the head is, the note that is their D in Hz
    'woman': ([AGNES], 1., 146.83), 'young': ([AGNES], .95, 146.83), 'high': ([AGNES], 1.05, 146.83),
    'man': ([AGNES], .84, 98.0), 'old': ([TWO], 1., 146.83), 'low': ([MAN], 1., 73.42),
}

def hum(who, notes, beat, seed, breaths=(), breath=1., rate=1.):
    """Somebody humming who isn't listening to themselves: a little late, a little flat, and never straight."""
    import pyworld as pw
    d = PEOPLE[who][2]; sp, ap = mouth(who); r = rng(seed); fps = 1000 / STEP
    slow = [(h, b * r.uniform(.94, 1.08)) for h, b in notes]; s = line(slow, beat, .16, fps); n = len(s); tm = np.arange(n) / fps
    drift = lambda speed, size: size * np.interp(tm, np.arange(0, tm[-1] + 2 / speed, 1 / speed), np.cumsum(r.normal(size=len(np.arange(0, tm[-1] + 2 / speed, 1 / speed)))) * .0 + r.normal(size=len(np.arange(0, tm[-1] + 2 / speed, 1 / speed))))
    since = np.concatenate([np.arange(int(b * beat * fps)) / fps for h, b in slow]); since = np.pad(since, (0, max(0, n - len(since))), mode='edge')[:n]
    s = s + drift(1.1, .10) + drift(6., .05) - .35 * np.exp(-since / .11) + .13 * np.clip((since - .7) / .8, 0, 1) * np.sin(TAU * np.cumsum(4.7 + drift(1.5, .35)) / fps)
    # the mouth: to and fro through the real frames, slowly, never in step with the notes
    m = len(sp); p = np.cumsum(.10 + .12 * np.abs(drift(2., 1.))) + r.uniform(0, m); q = p % (2 * m - 2); q = np.where(q > m - 1, 2 * m - 2 - q, q); i = np.floor(q).astype(int); w = (q - i)[:, None]; k = np.minimum(i + 1, m - 1)
    env = np.exp((1 - w) * np.log(sp[i] + 1e-14) + w * np.log(sp[k] + 1e-14)); air = np.clip((1 - w) * ap[i] + w * ap[k], 1e-4, 1); fr = np.linspace(0, FR / 2, sp.shape[1]); air = np.clip(air + .10 * breath * np.clip(fr / 3000, 0, 1), 0, 1)
    v = (.72 + .28 * np.minimum(1, since / .25)) * np.exp(-.10 * since) * (1 + drift(5., .06)); v[-int(.5 * fps):] *= np.linspace(1, 0, int(.5 * fps)) ** 1.3; v[:int(.18 * fps)] *= np.linspace(0, 1, int(.18 * fps))
    v = np.maximum(v, .004); air = np.minimum(air, .999)
    y = pw.synthesize(d * 2 ** (s / 12), np.ascontiguousarray(env * (v ** 2)[:, None]), np.ascontiguousarray(air), FR, STEP); y = resample_poly(y, 4, 3); return hp(unit(y), 60)


@sound('hum_woman', .36)
def _(): return fade(wet(hum('woman', TUNE, .62, 41), 'room', .05, .3), .01, .3)
@sound('hum_man', .36)
def _(): return fade(wet(hum('man', TUNE, .66, 42), 'room', .05, .3), .01, .3)
@sound('hum_young', .34)
def _(): return fade(wet(hum('young', TUNE, .60, 43), 'room', .05, .3), .01, .3)
@sound('hum_stop', .34)
def _():
    """Four notes, and then somebody has said their name."""
    y = hum('young', TUNE[:3] + [(3, 1.1)], .60, 44); c = int((len(y) / SR - .42) * SR); return fade(wet(fade(y[:c], .01, .06), 'room', .05, .3), .01, .3)

@sound('hum_room', -33, .8, True)
def _():
    """Eleven people in one room, facing the same window. Nobody leads."""
    beat = .74; n = int((sum(b for h, b in TUNE) + 3) * beat * SR); y = np.zeros(2 * n); r = rng(51); who = ['old', 'woman', 'man', 'high', 'low', 'woman', 'man', 'young', 'old', 'high', 'woman']
    for k, p in enumerate(who):
        for turn in (0, 1):
            x = hum(p, TUNE, beat, 60 + k + 20 * turn, breath=1.6); x = lp(x, r.uniform(900, 3200)) * r.uniform(.35, 1.)
            i = (turn * n + int(r.uniform(.0, .55) * SR) + np.arange(len(x))) % (2 * n); np.add.at(y, i, x)
    for turn in (0, 1):   # and they all breathe in together
        for k in range(9):
            m = int(r.uniform(.7, 1.1) * SR); b = unit(bp(r.normal(size=m), 500, r.uniform(1800, 4200))) * np.hanning(m) ** 1.4 * r.uniform(.05, .16); ring_add(y, b, (turn + 1) * n / SR - 1.75 + r.uniform(0, .35))
    return wet_loop(y, 'room', .5)

@sound('hum_shore', -34, .9, True)
def _():
    """Fifty people on the ice, a long way off, with the wind between."""
    beat = .9; n = int((sum(b for h, b in TUNE) + 3) * beat * SR); y = np.zeros(n); r = rng(52)
    for k in range(26):
        x = hum(['old', 'woman', 'man', 'high', 'man', 'woman'][k % 6], TUNE, beat, 90 + k, breath=1.); i = (int(r.uniform(0, 1.0) * SR) + np.arange(len(x))) % n; np.add.at(y, i, x * r.uniform(.4, 1.))
    y = wet_loop(lp(y, 900), 'forest', 1.3); return y * wander(n, 53, .4, .35, 1.)


def make(job):
    name, REC_, VOICES_ = job; globals().update(REC=REC_, VOICES=VOICES_); s = SOUNDS[name]; y = s['fn'](); assert np.isfinite(y).all(), name; gain = (db(s['level']) / heard(y) * np.abs(y).max() if s['loop'] else s['level']) / .95
    write_adpcm(os.path.join(OUT, name + '.wav'), norm(y, .95), SR); return name, len(y) / SR, round(float(gain), 4), s['wide']


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    names = sys.argv[3:] or list(SOUNDS); path = os.path.join(OUT, 'index.json')
    with ProcessPoolExecutor(4) as pool: done = list(pool.map(make, [(n, sys.argv[1], sys.argv[2]) for n in names]))
    index = json.load(open(path))
    for name, sec, gain, wide in done: index[name] = dict(gain=gain, wide=wide); print(f"{name:12s} {sec:5.1f} s  gain {gain:.3f}{'  TOO LOUD' if gain > 1.06 else ''}")
    with open(path, 'w', newline='\n') as f: json.dump(index, f, indent=0); f.write('\n')
