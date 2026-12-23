"""Sounds of the new stops and events.
    python3 places.py <folder with the recordings as 32 kHz mono wav> <folder with voice takes> [names]
Writes into the same folder and index.json as make_sounds.py. Cut and layered from the recordings where there is one; what no recording has (clocks, a hand bell,
small motors) is made here. People are our own voice takes and our own humming (sleeper.py). Needs what sleeper.py needs."""
import os, sys
import numpy as np
import make_sounds as M, sleeper as Z
from sleeper import TUNE, bowed, hum, recording as rec
from synth import SR, TAU, add, band, bp, cnoise, csine, fade, grains, hp, lp, modes, norm, ring_add, rng, unit, wander, wet, wet_loop, zeros

SOUNDS = {}
def sound(name, level, wide=0., loop=False):
    def keep(fn): SOUNDS[name] = dict(fn=fn, level=level, wide=wide, loop=loop); return fn
    return keep

def lap(x, over=1.5):
    """The end laid over the beginning."""
    n = int(over * SR); u = np.linspace(0, np.pi / 2, n); y = x[:-n].copy(); y[:n] = x[:n] * np.sin(u) + x[-n:] * np.cos(u); return y

def slow(name, a, b, k): x = rec(name, a, b); return bowed(x, np.full(int(len(x) / k), k))
def swells(x, *points): s, v = zip(*points); return x * np.interp(np.arange(len(x)) / SR, s, v)
def tape(x, seed, wow=.006):
    """Played on something small and old: the speed wanders, there is no bottom and no top, and it hisses."""
    n = len(x); y = np.interp(np.arange(n) + wow * SR * np.cumsum(wander(n, seed, 1.2, -1, 1)) / SR * .4, np.arange(n), x); y = np.tanh(1.6 * unit(bp(y, 260, 3400)) * .5); return y + .035 * bp(rng(seed + 1).normal(size=n), 900, 7000)


# Not here, because without a real recording they sounded like something else: train, cable ferry, creaking house, rope, barn door, tin cans, many feet in snow, dog, skates.

# ---------------------------------------------------------------- doors and ice
@sound('shutter_up', .6, .3)
def _():
    """The door of a storage unit goes up."""
    y = zeros(3.4); x = rec('rolling', 1., 3.2); add(y, fade(unit(bp(x, 150, 5000)), .06, .4) * .12, .1); cl = fade(norm(bp(rec('crunch', .1, .4), 300, 4200)), .001, .12); r = rng(90)
    for k in range(26): add(y, cl, .12 + 1.9 * (k / 26) ** .85 + r.uniform(0, .02), .32 * r.uniform(.5, 1.))
    add(y, norm(lp(rec('sweetener', .475, 1.2), 900)), 2.1, .7); return fade(wet(y, 'metal', .5, .8), .005, .5)

@sound('ice_under', .8, .8)
def _():
    """The river ice goes, from one bank to the other, under the car."""
    y = zeros(6.); x = slow('girders', 42.2, 43.6, .35); add(y, fade(lp(x, 500) / np.abs(x).max(), .2, 1.5), .5, .5)
    for at, v, k in ((0, 1., 1.), (.22, .6, .8), (.9, .75, 1.3), (1.9, .5, .7)):
        s = np.arange(int(1.4 * SR)) / SR; z = np.sin(TAU * (75 * k * s + 60 * k * (1 - np.exp(-s * 7)))) * np.exp(-s * 4.2); add(y, z, at, .8 * v); add(y, fade(norm(hp(rec('pane', 5.52, 6.1), 500)), .0005, .3), at, .28 * v); add(y, grains(.5, 220, 700, 5200, .001, .007, 91 + int(at * 10), lambda u: 1 - u), at + .02, .35 * v)
    return fade(wet(y, 'far', .7, 2.), .001, 1.8)

# ---------------------------------------------------------------- rooms
@sound('hut', -42, .3, True)
def _():
    """A radio hut: the storm outside the boards, a transformer, a set with nobody on it."""
    w = lap(lp(rec('storm_inside', 48, 66), 420), 2.); n = len(w); t = np.arange(n); return unit(w) + .16 * (csine(n, 120) + .5 * csine(n, 240) + .25 * csine(n, 360)) + .30 * unit(bp(cnoise(n, 110, band(500, 2600)), 400, 3000)) * wander(n, 111, 2.5, .12, 1., 2.)

@sound('greenhouse', -44, .8, True)
def _():
    """The glass keeps it out. Water, a heater, and no wind at all: only here can nobody hear it."""
    n = 26 * SR; y = .5 * cnoise(n, 120, band(90, 420, -.5)) * wander(n, 121, .3, .8, 1.); r = rng(122)
    for k in range(30):
        f = r.uniform(900, 2300); s = np.arange(int(.09 * SR)) / SR; d = np.sin(TAU * (f * s + f * 2.2 * s ** 2)) * np.exp(-s * r.uniform(45, 90)); ring_add(y, d, r.uniform(0, 26), r.uniform(.5, 2.6))
    for k in range(9): ring_add(y, modes(.12, [r.uniform(2400, 4100), r.uniform(5000, 6500)], [.03, .015], [1, .4], 130 + k), r.uniform(0, 26), r.uniform(.3, .8))
    return wet_loop(y, 'room', .35)

@sound('clocks', -40, .8, True)
def _():
    """Six clocks. No two of them agree."""
    n = 20 * SR; y = .04 * cnoise(n, 140, band(80, 500, -.6)); r = rng(141)
    for c, (every, f, v) in enumerate(((1., 1900, 1.), (.5, 3100, .45), (20 / 21, 1450, .8), (20 / 37, 2600, .4), (20 / 19, 1150, .9), (.4, 4100, .25))):
        a, b = [modes(.07, [f * q, f * q * 1.7, f * q * 2.63, 210], [.016, .010, .006, .02], [1, .6, .4, .5], 142 + 2 * c + k) for k, q in enumerate((1., .93))]; at = r.uniform(0, every)
        for k in range(round(20 / every)): ring_add(y, a if k % 2 else b, at + k * every, v * r.uniform(.9, 1.05))
    return wet_loop(y, 'room', .5)

@sound('clocks_stop', .32, .7)
def _():
    """They all stop. Not at the same time."""
    y = zeros(4.2); r = rng(150)
    for f, every, last, v in ((1900, .5, 1.1, 1.), (3100, .25, 1.6, .5), (1450, .48, 2.1, .8), (1150, .53, 3.2, .9)):
        for at in np.arange(r.uniform(0, .3), last, every): add(y, modes(.07, [f, f * 1.7, 210], [.016, .01, .02], [1, .6, .5], int(f)), at, v)
    return fade(wet(y, 'room', .5, .4), .002, .4)

@sound('water_room', -42, .7, True)
def _():
    """The floor is wet and it is still dripping, slowly, into something deep."""
    n = 22 * SR; y = .10 * cnoise(n, 160, band(60, 300, -.4)); r = rng(161); at = 0
    while at < 21:
        f = r.uniform(420, 950); s = np.arange(int(.16 * SR)) / SR; ring_add(y, np.sin(TAU * (f * s + f * 1.6 * s ** 2)) * np.exp(-s * 26) + .3 * np.exp(-s * 300) * rng(int(f)).normal(size=len(s)), at, r.uniform(.5, 1.)); at += r.choice([.8, 1.6, 1.7, 2.9])
    return wet_loop(y, 'hall', .8)

@sound('crowd_shut', -36, .8, True)
def _():
    """A full hockey rink behind closed doors. The crowd is only heard."""
    import subprocess
    n = 18 * SR; y = zeros(18); r = rng(170); root = os.path.join(Z.VOICES, 'picks-energy'); takes = [np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(root, f), '-ac', '1', '-ar', str(SR), '-f', 'f64le', '-'], capture_output=True, check=True).stdout, np.float64) for f in sorted(os.listdir(root)) if f.endswith('.wav')]
    for k in range(260): x = takes[k % len(takes)]; q = r.uniform(.86, 1.16); x = np.interp(np.arange(0, len(x) - 1, q), np.arange(len(x)), x)[::r.choice([1, -1])]; ring_add(y, unit(x) * r.uniform(.3, 1.), r.uniform(0, 18))
    y = unit(lp(y, 620)) * wander(n, 171, .35, .45, 1.); y += .35 * unit(bp(cnoise(n, 172, band(200, 900, -.4)), 150, 900)) * wander(n, 173, .5, .1, 1., 2.); return wet_loop(y, 'hall', .9)


# ---------------------------------------------------------------- one at a time
@sound('handbell', .5, .3)
def _():
    """The hand bell from the school. For miles they hear it."""
    y = zeros(4.4)
    for k, (at, v) in enumerate(((0, .8), (.42, 1.), (.86, .85), (1.31, 1.))): add(y, modes(3., [1244, 1251, 2510, 3745, 5190, 7010], [1.5, 1.4, .8, .5, .25, .12], [1, .7, .55, .4, .25, .12], 180 + k), at, v); add(y, modes(.05, [3300, 6100], [.01, .006], [1, .7], 190 + k), at, .5 * v)
    return fade(wet(y, 'forest', .45, 1.4), .0005, 1.)

@sound('phone_buzz', .3)
def _():
    """A phone in a coat pocket. There is no signal here."""
    y = zeros(3.4); n = int(.9 * SR); t = np.arange(n) / SR; b = np.tanh(2.5 * np.sin(TAU * 162 * t)) * (1 + .3 * np.sin(TAU * 27 * t)); b = fade(bp(b, 140, 2600) + .2 * bp(rng(210).normal(size=n), 600, 3000) * (np.sin(TAU * 162 * t) > 0), .03, .05); add(y, b, 0); add(y, b, 1.7); return fade(wet(y, 'room', .2, .1), .01, .1)

@sound('scissors', .22, .1)
def _():
    y = zeros(2.6)
    for k, at in enumerate((0, .55, 1.5, 1.95)): n = int(.13 * SR); add(y, hp(rng(230 + k).normal(size=n), 2600) * np.linspace(.2, 1, n) ** 1.5 * .5, at); add(y, modes(.12, [3900, 6350, 8800], [.03, .02, .012], [1, .8, .5], 240 + k), at + .125, .9)
    return fade(y, .002, .08)

@sound('frost', .25, .6)
def _():
    """Frost runs across a window."""
    y = zeros(3.6); add(y, hp(grains(3., 420, 2600, 9000, .0008, .004, 290, lambda u: np.sin(np.pi * u) ** .7 * u), 1800), 0, 1.); add(y, hp(M.squeak(1.2, 291, 2100, 2900), 1500), 1.2, .12); return fade(wet(y, 'room', .2, .2), .05, .5)


# ---------------------------------------------------------------- the tune, where it should not be
def played(who):
    """The tune on an instrument, once, slowly, with nobody in a hurry to finish."""
    import music as P
    low = '3' if who == 'harmonium' else '5'
    P.PIECES['_tune'] = dict(fn=lambda: [(who, P.seq(f'D{low}:2 A{low}:3 Bb{low}:1 F{low}:3 E{low}:4'), .7)], bpm=74, beats=14, level=0, loop=False, lid=9000, hall=.1); return unit(P.render('_tune')[:int(11.5 * SR)])

@sound('tape_song', -40, .1, True)
def _():
    """The bedtime tape. It was always this one."""
    return lap(tape(played('box'), 301), .8)

@sound('radio_tune', .4, .2)
def _():
    """Between two stations, on every radio there is."""
    x = played('harmonium'); n = len(x); t = np.arange(n) / SR; x = np.tanh(3 * unit(bp(x, 170, 2700)) * .5) * wander(n, 321, 3., .2, 1.); return fade(x + .14 * unit(bp(rng(322).normal(size=n), 500, 5200)) * wander(n, 323, 5., .3, 1., 2.) + .02 * np.sin(TAU * (900 * t + 260 * np.sin(TAU * .21 * t) / TAU)), .15, .4)

@sound('hum_door', .3, .2)
def _():
    """Six of them, on the other side of a door."""
    y = zeros(12.); [add(y, hum(w, TUNE, .72, 330 + k) * v, .12 * k) for k, (w, v) in enumerate((('old', 1.), ('woman', .8), ('man', 1.), ('low', .6), ('high', .5), ('woman', .7)))]; return fade(lp(wet(y, 'room', .6, .5), 380), .1, 1.)


def make(job):
    name, REC_, VOICES_ = job; vars(Z).update(REC=REC_, VOICES=VOICES_); s = SOUNDS[name]; y = s['fn'](); assert np.isfinite(y).all(), name
    gain = (Z.db(s['level']) / Z.heard(y) * np.abs(y).max() if s['loop'] else s['level']) / .95; Z.write_adpcm(os.path.join(Z.OUT, name + '.wav'), norm(y, .95), SR); return name, len(y) / SR, round(float(gain), 4), s['wide']


if __name__ == '__main__':
    import json
    from concurrent.futures import ProcessPoolExecutor
    names = sys.argv[3:] or list(SOUNDS); path = os.path.join(Z.OUT, 'index.json')
    with ProcessPoolExecutor(4) as pool: done = list(pool.map(make, [(n, sys.argv[1], sys.argv[2]) for n in names]))
    index = json.load(open(path))
    for name, sec, gain, wide in done: index[name] = dict(gain=gain, wide=wide); print(f"{name:12s} {sec:5.1f} s  gain {gain:.3f}{'  TOO LOUD' if gain > 1.06 else ''}")
    with open(path, 'w', newline='\n') as f: json.dump(index, f, indent=0); f.write('\n')
