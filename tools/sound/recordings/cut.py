"""Cuts the game's sounds from real recordings (list.json, all CC0; fetch.ps1 gets them).
    python3 cut.py <folder with the recordings as 32 kHz mono wav> <folder for the results> [names]
Only what an editor does at a table: cut, layer, level, fade, a filter. Nothing is synthesised here.
Several recordings begin with somebody saying the title: the first seconds of `belly` and `windows` are never used."""
import json, os, sys, wave
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from synth import SR, add, bp, db, fade, hp, lp, norm, rms, write_adpcm, zeros

SOUNDS = {}


def sound(name, gain, wide):
    def keep(fn): SOUNDS[name] = (fn, gain, wide); return fn
    return keep


def take(name, a, b, i=.004, o=.05):
    """Seconds a to b of a recording, at its own level."""
    with wave.open(os.path.join(SRC, name + '.wav')) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1, name
        w.setpos(int(a * SR)); x = np.frombuffer(w.readframes(int((b - a) * SR)), np.int16) / 32768
    return fade(hp(x, 28), i, o)


def loud(x, level): return x * db(level) / rms(x)  # to an average level in dB


def swell(x, *points):
    """A volume line drawn by hand: (seconds, dB) ..."""
    s, v = zip(*points); return x * db(np.interp(np.arange(len(x)) / SR, s, v))


def loop(x, over=2.):
    """The end laid over the beginning, so that it goes round without a seam."""
    n = int(over * SR); u = np.linspace(0, np.pi / 2, n); y = x[:-n].copy()
    y[:n] = x[:n] * np.sin(u) + x[-n:] * np.cos(u); return y


def soft(x, top=.97):
    """Peaks rounded, as tape does."""
    a = np.abs(x); k = .7 * top; return np.where(a > k, np.sign(x) * (k + (top - k) * np.tanh((a - k) / (top - k))), x)


# ---------------------------------------------------------------- the bus
@sound('bus', .30, .5)
def _():
    y = loud(take('driving', 2, 21), -20); return loop(y + loud(take('bus_idle', 3, 22), -27))

@sound('skid', .62, .3)
def _():
    y = swell(take('skid_dirt', 2.5, 6.2, .05, .8), (0, -4), (.5, 0), (3, 0), (3.7, -6)); return y

@sound('bank', .78, .4)
def _():
    y = zeros(2.6); add(y, lp(take('sweetener', .47, 1.5, .001, .5), 1400), 0, 1.); add(y, take('crunch', 1.6, 2.5, .01, .4), .06, .35)
    add(y, lp(take('belly', 3.6, 5.2, .1, 1.), 2600), .12, .8); add(y, take('debris', .5, 2., .02, .8), .5, .18); return y

@sound('crash_bus', 1.0, .55)
def _():
    """The blow, then the metal gives, then everything that was in it comes down, then it slides and stops."""
    y = zeros(8.); h = .10
    # the blow: short and heavy, all the glass goes with it, and then for a moment less, or nobody hears how hard it was
    add(y, take('sweetener', .475, 1.3, .0005, .5), h, 2.6); add(y, lp(take('sweetener', .475, 1.6, .0005, .6), 200), h, 2.6); add(y, take('car_crash', .08, .75, .0005, .4), h, 1.7)
    add(y, swell(take('windows', 1.35, 3.0, .001, .9), (0, 4), (.5, 0), (1.6, -12)), h + .02, 2.6); add(y, take('mirror', .05, 1.2, .0005, .3), h + .015, .8)
    # it rolls: the roof, the side
    for at, a, v in ((1.05, .47, 1.5), (2.15, .47, .9)): add(y, lp(take('sweetener', a, 1.4, .001, .5), 1500), h + at, v)
    add(y, take('crunch', 1.6, 2.6, .002, .5), h + 1.02, 1.3); add(y, take('crunch', 3.75, 5., .002, .6), h + 2.12, .9)
    add(y, take('pane', 5.52, 7.6, .001, .9), h + 1.1, 1.7); add(y, swell(take('car_crash', 1.5, 3.4, .06, .9), (0, -8), (.5, -8), (.6, -4)), h + .55, .6)
    add(y, take('rolling', 1.0, 4.2, .2, 1.4), h + .9, .35)
    # it slides on its side, slower and slower, and the last things fall
    add(y, take('belly', 5.2, 8.2, .3, .9), h + 2.5, .75); add(y, take('debris', .5, 2.8, .01, .4), h + 3.3, .6)
    add(y, take('crunch', 8.85, 9.6, .003, .3), h + 4.5, .45); add(y, take('windows', 11.3, 13.4, .01, .7), h + 4.9, .3)
    y = soft(norm(y) * 2.2); y[:int((h - .002) * SR)] = 0; return fade(y, .0005, 1.4)

@sound('settle', .55, .4)
def _():
    y = zeros(5.); add(y, take('girders', 49.8, 53.2, .3, 1.2), 0, .8); add(y, take('debris', 1.4, 2.8, .01, .4), 2.7, .3); return y

for n, (a, b) in enumerate(((50.5, 52.4), (36.5, 38.2), (42.3, 43.9)), 1):
    @sound(f'creak{n}', .3, .3)
    def _(a=a, b=b): return lp(take('girders', a, b, .15, .8), 3200)

@sound('after', .30, .6)
def _():
    """What ears let through after a blow: the last of the crash, from behind a wall."""
    y = zeros(7.); add(y, lp(take('car_crash', 6.5, 11.3, .3, 3.), 260, 4), 0, 1.); add(y, loud(lp(take('storm_inside', 60, 67, .4, 3.), 180, 4), -34), 0); return y


# ---------------------------------------------------------------- the storm
@sound('storm_bus', .42, .8)
def _(): return loop(take('storm_inside', 50, 80), 3.)

@sound('storm_out', .42, .9)
def _():
    x = take('storm_trees', 24, 56); return loop(.75 * lp(x, 2200, 1) + .25 * x + .5 * loud(take('storm_inside', 10, 42), 20 * np.log10(rms(x))), 3.)


if __name__ == '__main__':
    SRC, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); path = os.path.join(out, 'index.json'); index = json.load(open(path)) if os.path.exists(path) else {}
    for name in sys.argv[3:] or SOUNDS:
        fn, peak, wide = SOUNDS[name]; y = norm(fn(), .95); write_adpcm(os.path.join(out, name + '.wav'), y, SR)
        index[name] = dict(gain=round(peak / .95, 4), wide=wide); print(f'{name:10s} {len(y) / SR:5.1f} s  {20 * np.log10(rms(y)) + 20 * np.log10(peak / .95):6.1f} dB average')
    with open(path, 'w', newline='\n') as f: json.dump(index, f, indent=0); f.write('\n')
