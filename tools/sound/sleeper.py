"""The Sleeper's call and the people who hum it.
    python3 sleeper.py <folder with the recordings as 32 kHz mono wav> <folder with voice takes> [names]
Writes into the same folder and index.json as make_sounds.py. Needs numpy, scipy and ffmpeg.

THE TUNE: D A Bb F E, and then it stops. The last step home, down to D, is never heard until the dawn. The storm sings it, the
called hum it, and the music (music.py) grows out of it.
The call is the cry of an animal nobody knows, far over the storm but not a horn (Noble: "just sounds like orchestral horns", and El Gran Maja as the example):
real cows, lions and an elk, all CC0 (project files, sound/recordings/cc0-4), read up to three times as slowly and drawn out. It has no notes; the tune is only in the storm and in the people. The humming is real
people too: see `the called` below."""
import json, os, sys, wave
import numpy as np
from scipy.signal import fftconvolve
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


THROATS = {   # one cry each: recording, from, to. All CC0
    'cow': ('cow_365134', 9.58, 11.45), 'cow2': ('cow_365134', 4.52, 5.88), 'cow3': ('cow_365134', .75, 1.98), 'cow4': ('cow_365134', 18.5, 19.9),
    'lion': ('lion_223978', 3.3, 5.7), 'lion2': ('lion_223978', 7.1, 9.1), 'lion3': ('lion_223978', 10.4, 12.5), 'elk': ('elk_263488', 1.15, 3.35),
}


def longer(x, much):
    """Lasts `much` times as long at the same height: short pieces laid over each other where they fit best."""
    k = int(.09 * SR); step = k // 2; seek = int(.018 * SR); w = np.hanning(k); n = int(len(x) * much); x = np.pad(x, (seek, k + 2 * seek)); y = np.zeros(n + 2 * k); last = None
    for at in range(0, n, step):
        c = min(int(at / much) + seek, len(x) - k - seek)
        if last is not None:
            want = x[last + step:last + step + k]; near = x[c - seek:c + seek + k]
            if len(want) == k:
                e = np.sqrt(np.maximum(np.convolve(near ** 2, np.ones(k), 'valid'), 1e-9)); c += int(np.argmax(fftconvolve(near, want[::-1], 'valid') / e)) - seek
        y[at:at + k] += x[c:c + k] * w; last = c
    return y[:n]


def slowly(who, sec, bend, seed, size):
    """One cry of a real animal, `size` times as big as it was: read that much more slowly, and then drawn out until it lasts `sec`. bend: how far
    it falls towards the end, in half tones; and it is never quite steady, because it is a throat."""
    x = unit(recording(*THROATS[who])); x = fade(x, .03, .06); n = int(sec * SR); x = longer(x, max(1., n / size / len(x))); t = np.linspace(0, 1, n)
    tone = -5 * np.exp(-t / .07) - bend * np.clip((t - .55) / .45, 0, 1) ** 1.6 + .5 * wander(n, seed, .7, -1, 1) + .22 * wander(n, seed + 1, 4., -1, 1)
    p = np.cumsum(2 ** (tone / 12)); return np.interp(p * (len(x) - 1) / p[-1], np.arange(len(x)), x)


def bellow(sec, seed, parts, bend=5., top=3500):
    """One long cry: several throats at once, none of them in step, so that it is one animal nobody knows. parts: who, how loud, how much of the length, how late, how big."""
    y = np.zeros(int((sec + 1.) * SR))
    for k, (who, v, much, late, size) in enumerate(parts):
        z = slowly(who, sec * much, bend, seed + 7 * k, size)
        if who == 'elk': z = lp(z, 1100)                                                      # only its long high note, not the hiss of the recording
        add(y, fade(unit(z), sec * .06, sec * .12), late * sec, v)
    n = len(y); y = lp(y, top); return y + .5 * hp(y, 200)      # a little more of what a phone can play


def loudly(y):
    """The highest peaks are rounded, the rest is left alone."""
    y = y / np.sort(np.abs(y))[int(len(y) * .9985)] * .8; a = np.abs(y); y = y[:np.flatnonzero(a > .003)[-1] + 1]; a = a[:len(y)]; return np.where(a > .7, np.sign(y) * (.7 + .3 * np.tanh((a - .7) / .3)), y)


def cries(sec, room, *parts):
    """The cries one after the other, and the coast that gives each back twice, duller. Little room: in too much of it a throat turns into a gong."""
    y = np.zeros(int(sec * SR))
    for at, z, v in parts:
        for late, back, dull in ((0, 1, 0), (1.3, .26, 900), (2.9, .13, 500)): add(y, lp(z, dull) if dull else z, at + late, v * back)
    return wet(y, 'far', room, 3.)


# Noble chose this throat out of three on Dec 23 ("sleeper B"): the deep groan. The others were a roar (lion 1.4, lion2 1.4, cow4 1.9) and a whale (elk 6, cow3 2, lion 1.8)
DEEP = (('cow', 1., 1., 0, 2.6), ('lion3', .8, 1., 0, 2.), ('cow2', .5, .9, .08, 2.2))
RISEN = DEEP + (('lion', .6, .9, .06, 1.9),)


@sound('call_far', .60, .9)
def _():
    """From beyond the horizon: one groan, and the coast gives it back."""
    return fade(loudly(cries(12, .16, (0, bellow(7.5, 21, DEEP, 6., 1500), 1.))), .15, 3.)

@sound('call_near', .70, .9)
def _():
    """Right there. This is the one Noble heard and chose."""
    return fade(loudly(cries(14, .12, (0, bellow(8., 21, DEEP, 6., 2500), 1.))), .03, 3.)

@sound('call_dawn', .80, .9)
def _():
    """It stands up. Three groans, each greater than the one before; the last begins at 19 seconds."""
    return fade(loudly(cries(31, .12, (0, bellow(6.5, 61, DEEP, 7., 1800), .7), (9., bellow(7.5, 21, DEEP, 6., 2500), .85), (19., bellow(9., 21, RISEN, 3., 3000), 1.))), .03, 3.5)

@sound('call_breath', .52, .9)
def _():
    """It only turns over in its sleep: the same throat with the mouth shut."""
    return fade(loudly(cries(9, .12, (0, bellow(5.5, 41, DEEP, 8., 1100), 1.))), .25, 2.5)

@sound('wind_call', -27, .9, True)
def _():
    """The loudest storm, and the gusts have notes. It is the same storm as wind3; the tune is cut out of its own noise."""
    s = line(TUNE + [(2, 1.), (2, 2.)], 1.75, 1.2); n = len(s); storm = unit(recording('storm_inside', 76, 76 + n / SR + 2)[:n]) + .5 * unit(recording('blizzard', 4, 4 + n / SR + 1)[:n]); y = .75 * storm
    gust = wander(n, 21, .3, .25, 1.) * np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (1.5 * SR))
    air = np.pad(recording('blizzard', 1, 1 + n / SR), (0, SR))[:n]
    for h, v, q in ((12, 1., .012), (24, .45, .010), (19, .22, .012)):
        turns = TAU * np.cumsum(146.83 * 2 ** ((s + h) / 12) * (1 + .006 * wander(n, 30 + h, 1.5, -1, 1))) / SR
        z = np.fft.ifft(np.fft.fft(air * np.exp(-1j * turns)) * np.exp(-(np.fft.fftfreq(n, 1 / SR) / (146.8 * 2 ** (h / 12) * q * 2)) ** 2)); y += .85 * v * unit(np.real(z * np.exp(1j * turns))) * gust
    k = int(2.5 * SR); u = np.linspace(0, np.pi / 2, k); out = y[:-k].copy(); out[:k] = y[:k] * np.sin(u) + y[-k:] * np.cos(u); return out


# ------------------------------------------------------------------ the called
# Real people humming (Noble, Dec 26, on the version built from single m and n: "sounds kind of like it's going through a synthesizer").
# HUSH hums an old lullaby whose first three notes are ours; FOLK is another woman, MAN holds single notes. All CC0 (project files, sound/recordings/cc0-3 and cc0-5).
HUSH, FOLK, MAN = 'hum_179928', 'hum_183565', 'men_84913'


def read(rec, a, b, curve):
    """A piece of a recording, read faster or slower by half tones over the seconds of the recording: the breath, the slide and the wobble stay the singer's."""
    x = recording(rec, a, b); t = a + np.arange(len(x)) / SR; out = np.concatenate([[0], np.cumsum(2 ** (-np.interp(t, *zip(*curve)) / 12))])
    return np.interp(np.interp(np.arange(int(out[-1])), out[:-1], np.arange(len(x))), np.arange(len(x)), x)


def joined(parts, over=.05):
    y = parts[0]; k = int(over * SR); w = np.sin(np.linspace(0, np.pi / 2, k))
    for z in parts[1:]: y = np.concatenate([y[:-k], y[-k:] * w[::-1] + z[:k] * w, z[k:]])
    return y


def hush(up=0., second=False):
    """The lullaby, up to its third note, and from there down to where our tune stops, in one breath. up: half tones; 0 is D = 58.3."""
    first = read(HUSH, 14.55, 17.24, [(0, 1 + up), (16.85, 1 + up), (16.95, .4 + up)]) if second else read(HUSH, 5.05, 7.62, [(0, 1 + up), (7.35, 1 + up), (7.45, .4 + up)])
    return [first, read(HUSH, 17.62, 20.95, [(0, -1.15 + up), (18.95, -1.15 + up), (19.22, -2.15 + up)])]


def folk(second=False):
    return [read(FOLK, 3.85, 4.42, [(0, -.6)]), read(FOLK, 2.30, 2.68, [(0, -.1)]) if second else read(FOLK, 1.50, 1.88, [(0, 0.)]), read(FOLK, 9.80, 10.05, [(0, -.9)]), read(FOLK, 16.80, 17.45, [(0, 0.)]), read(FOLK, 17.35, 17.95, [(0, -1.2)])]


def man():
    """An octave below. Only for a crowd: alone he is too straight."""
    return [read(MAN, 6.35, 7.72, [(0, -1.7)]), read(MAN, 4.27, 5.47, [(0, -6.9), (4.95, -6.9), (5.02, -5.9)]), read(MAN, 1.2, 3.66, [(0, 1.3), (2.35, 1.3), (2.55, .3)])]


BEATS = {2: (3.5, 4.), 5: (1.1, 1.9, .5, 1.9, 2.1), 3: (1.1, 2.4, 4.)}      # seconds: how long a crowd takes for the notes of each piece
def together(parts, slower=1.):
    """The same person in time with the others."""
    return unit(joined([fade(longer(z, t * slower * SR / len(z)), .02, .03) for z, t in zip(parts, BEATS[len(parts)])], .03))


def crowd(n, turns, voices, seed, late, dull, room, mix):
    """Everybody a little early or late, and drifting: two people who hum the same recording in step would be one synthesizer."""
    r = rng(seed); y = np.zeros(turns * n); kinds = [hush(), folk(), man(), hush(second=True), folk(True), man()]
    for k in range(voices):
        for turn in range(turns):
            x = together(kinds[k % len(kinds)], r.uniform(.94, 1.08)); q = 100 * k + turn; m = len(x)
            x = np.interp(np.cumsum(2 ** ((r.normal() * .12 + .3 * wander(m, seed + q, .8, -1, 1) + .1 * wander(m, seed + q + 50, 4., -1, 1)) / 12)), np.arange(m), x, right=0.)
            x = lp(x, r.uniform(*dull)) * r.uniform(.35, 1.); np.add.at(y, (turn * n + int(r.uniform(0, late) * SR) + np.arange(m)) % len(y), x)
    return wet_loop(y, room, mix)


def close(y): return fade(wet(y, 'room', .05, .3), .02, .3)


@sound('hum_woman', .22)
def _(): return close(joined(hush()))
@sound('hum_man', .26)
def _():
    """You, humming low."""
    return close(joined(hush(-5., True)))
@sound('hum_young', .21)
def _(): return close(joined(hush(1., True)))
@sound('hum_stop', .20)
def _():
    """Four notes, and then somebody has said their name."""
    a, b = hush(1., True); return close(joined([a, fade(b[:int(.75 * SR)], .001, .05)]))

@sound('hum_room', -33, .8, True)
def _():
    """Eleven people in one room, facing the same window. Nobody leads."""
    return crowd(int(9.2 * SR), 2, 8, 51, .8, (1200, 4000), 'room', .3)

@sound('hum_shore', -34, .9, True)
def _():
    """Fifty people on the ice, a long way off, with the wind between."""
    n = int(9.8 * SR); y = crowd(n, 1, 12, 52, 1.8, (1500, 3500), 'forest', .4); y = lp(y, 1200) + .4 * y; return y * wander(n, 53, .4, .35, 1.)


def make(job):
    name, REC_, VOICES_ = job; globals().update(REC=REC_, VOICES=VOICES_); s = SOUNDS[name]; y = s['fn'](); assert np.isfinite(y).all(), name; gain = (db(s['level']) / heard(y) * np.abs(y).max() if s['loop'] else s['level']) / .95
    write_adpcm(os.path.join(OUT, name + '.wav'), norm(y, .95), SR); return name, len(y) / SR, round(float(gain), 4), s['wide']


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    names = sys.argv[3:] or list(SOUNDS); path = os.path.join(OUT, 'index.json')
    with ProcessPoolExecutor(4) as pool: done = list(pool.map(make, [(n, sys.argv[1], sys.argv[2]) for n in names]))
    index = json.load(open(path))
    for name, sec, gain, wide in done: index[name] = dict(gain=gain, wide=wide, **(dict(over=.5) if name.startswith('call_') else {})); print(f"{name:12s} {sec:5.1f} s  gain {gain:.3f}{'  TOO LOUD' if gain > 1.06 else ''}")
    with open(path, 'w', newline='\n') as f: json.dump(index, f, indent=0); f.write('\n')
