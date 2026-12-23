"""Cuts the game's sounds from real recordings (list.json and list-3.json, all CC0; fetch.ps1 gets the first list).
    python3 cut.py <folder with the recordings as 32 kHz mono wav> [names]
Writes into the same folder and index.json as make_sounds.py.
Only what an editor does at a table: cut, layer, level, fade, a filter. Nothing is synthesised here.
Several recordings begin with somebody saying the title: the first seconds of `belly` and `windows` are never used."""
import json, os, sys, wave
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from make_sounds import OUT, loud as heard
from synth import SR, bp, add, db, fade, hp, lp, norm, rms, ring_add, rng, wet, wet_loop, write_adpcm, zeros

SOUNDS = {}


def sound(name, level, wide, loop=False):
    """level: for a loop its loudness in dBFS, for a single sound its loudest moment, as in make_sounds.py."""
    def keep(fn): SOUNDS[name] = dict(fn=fn, level=level, wide=wide, loop=loop); return fn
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


# ---------------------------------------------------------------- engines
@sound('bus', -28, .5, True)
def _(): return loop(loud(take('driving', 2, 21), -20) + loud(take('bus_idle', 3, 22), -27))

@sound('drive', -31, .4, True)
def _(): return loop(lp(take('driving', 24, 48), 2600, 1))

@sound('idle', -36, .2, True)
def _(): return loop(take('bus_idle', 2, 22))


# ---------------------------------------------------------------- blows, metal, glass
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

for n, (a, b) in enumerate(((50.5, 52.4), (36.5, 38.2), (42.3, 43.9))):
    @sound('a_metal' + ('' if n == 0 else str(n + 1)), .20, .3)
    def _(a=a, b=b): return lp(take('girders', a, b, .15, .8), 3200)

@sound('ring', .30, .6)
def _():
    """What ears let through after a blow: the last of the crash, from behind a wall."""
    y = zeros(7.); add(y, lp(take('car_crash', 6.5, 11.3, .3, 3.), 260, 4), 0, 1.); add(y, loud(lp(take('storm_inside', 60, 67, .4, 3.), 180, 4), -34), 0); return y

@sound('crash', .85, .3)
def _():
    """Something heavy hitting something hard. Also used quietly for bodies and falling things, so no glass and no car in it."""
    y = zeros(1.8); add(y, lp(take('sweetener', .475, 1.6, .0005, .7), 900), 0, 1.); add(y, take('crunch', .1, .7, .0005, .3), .01, .22); return y

@sound('glass', .5, .3)
def _():
    y = zeros(2.2); add(y, take('pane', 5.52, 7.4, .001, .8), 0, 1.); add(y, take('mirror', .05, 1.2, .0005, .3), .01, .35); add(y, take('debris', .5, 2., .02, .8), .35, .25); return y

@sound('horn', .42, .6)
def _():
    """A real ship, but far out: the distance takes the top, and the hills give it back late."""
    x = lp(take('ship_horn', 0, 8.4, .02, .5), 700); y = zeros(10.5); add(y, x, 0); add(y, lp(x, 350), .9, .3); add(y, lp(x, 250), 1.9, .15); return fade(y, .02, 1.5)


# ---------------------------------------------------------------- the storm
def outdoors(a, sec, cold, trees):
    """Mostly the storm round the house: by itself, the one in the summer trees sounds like the sea. Under it a wind machine for the cold, a little of the trees for the air."""
    even = lambda x: x / rms(x)
    return loop(even(take('storm_inside', a, a + sec)) + cold * even(take('blizzard', 2, 2 + sec)) + trees * even(lp(take('storm_trees', 24, 24 + sec), 5000)), 3.)

@sound('wind1', -39, .9, True)
def _(): return outdoors(4, 30, .3, .10)
@sound('wind2', -33, .9, True)
def _(): return outdoors(34, 33, .45, .15)
@sound('wind3', -27, .9, True)
def _(): return outdoors(76, 34, .6, .22)
@sound('wind_car', -34, .7, True)
def _():
    """The same storm from inside: a car, a bus, the diner."""
    return loop(lp(take('storm_inside', 48, 78), 1100, 1), 3.)

# ---------------------------------------------------------------- trains (from here on: list-3.json, all CC0)
@sound('train_slow', -30, .8, True)
def _():
    """A long freight train at walking pace, right in front of the car."""
    x = loud(take('freight_train_393780', .3, 11.2), -20); return loop(x + loud(lp(take('freight_train_131173', 3, 14), 900), -25)[:len(x)], 1.5)

@sound('train_gone', .5, .7)
def _(): return swell(take('freight_train_87376', 7., 12.5, .8, 1.2), (0, -6), (2, 0), (5.5, -6))

@sound('a_train', .22, .9)
def _():
    """Miles away, across the valley. Nobody has driven a train for days."""
    return lp(take('freight_train_434714', 1., 17.4, 3., 4.), 1600)


# ---------------------------------------------------------------- the dog
@sound('dog_bark', .5, .3)
def _(): return take('dog_418156', 6.15, 9.3, .01, .2)
@sound('dog_far', .3, .8)
def _(): return lp(take('dog_35296', 11.8, 18., .3, 1.), 1700)      # the birds are above that
@sound('dog_howl', .4, .7)
def _(): return wet(lp(take('dog_208652', 5.7, 10.4, .1, .4), 3500), 'forest', .5, 2.)
@sound('dog_growl', .35, .2)
def _(): return take('dog_337167', 2.9, 5.3, .08, .3)
@sound('dog_whine', .35, .2)
def _(): return take('dog_118969', .5, 4.1, .03, .3)


# ---------------------------------------------------------------- feet
for n, at in enumerate((2.06, 2.75, 3.29, 4.15)):
    @sound('step' + str(n + 1), .30, 0.)
    def _(at=at): return take('feet_in_snow_422630', at - .20, at + .32, .04, .15)

@sound('steps_by', .4, .6)
def _():
    """Somebody walks past, close, and doesn't stop."""
    return take('feet_in_snow_422630', .8, 7.4, .5, .8)

@sound('steps_many', -36, .9, True)
def _():
    """Fifty people in the snow, not hurrying, not in step."""
    y = zeros(22); r = rng(500)
    for k in range(30):
        f, a, b = (('feet_in_snow_422630', 1.6, 6.2), ('feet_in_snow_94370', .6, 9.5), ('feet_in_snow_379212', .1, 6.4), ('feet_in_snow_379207', .1, 9.7))[k % 4]
        far = r.uniform(.15, 1.); x = loud(lp(hp(take(f, a, b, .4, .4), 350, 4), 1200 + 6000 * far ** 2), -20) * far; q = r.uniform(.9, 1.1); x = np.interp(np.arange(0, len(x) - 1, q), np.arange(len(x)), x)
        for turn in range(1 + int(22 * SR // len(x)) // 2): ring_add(y, x, r.uniform(0, 22))
    return wet_loop(y, 'forest', .2)


# ---------------------------------------------------------------- doors, boards, wood
@sound('barn_door', .55, .4)
def _():
    y = zeros(8.5); add(y, take('barn_door_273466', .2, 4.4, .05, .3), 0, 2.2); add(y, take('barn_door_213392', 0, 1.8, .02, .3), 4.5, 1.); return y
@sound('board1', .32, 0.)
def _(): return take('creaking_house_164494', .35, 1.8, .03, .3)
@sound('board2', .32, 0.)
def _(): return take('creaking_house_379288', 3.62, 4.4, .05, .25)
@sound('a_board', .26, .5)
def _(): return wet(take('creaking_house_248258', .1, 1.5, .03, .3), 'room', .4, .3)
@sound('a_trunk', .32, .7)
def _():
    """A dry tree gives a little in the wind."""
    return hp(take('creaking_house_95264', 1.3, 4.2, .3, .8), 120)
@sound('a_trunk2', .32, .7)
def _(): return hp(take('creaking_house_95264', 7.4, 10.1, .3, .8), 120)
@sound('house_creak', .42, .6)
def _():
    """A whole house on a trailer. The ship's timbers in a harbour, slower."""
    x = take('creaking_house_73257', 6.4, 10.4, .3, .8); return np.interp(np.arange(0, len(x) - 1, .7), np.arange(len(x)), x)
@sound('ship_groan', .4, .7)
def _(): return take('creaking_house_73257', 14.4, 19., .5, 1.)


# ---------------------------------------------------------------- metal
@sound('tins', .42, .5)
def _():
    """Something has walked into the string by the door."""
    y = zeros(2.6); r = rng(510); x = take('tin_cans_210083', 0, .9, .001, .2)
    for k in range(9): q = r.uniform(.8, 1.45); add(y, np.interp(np.arange(0, len(x) - 1, q), np.arange(len(x)), x), .05 + 1.3 * (k / 9) ** 1.5, r.uniform(.5, 1.) * (1 - k / 14))
    add(y, take('tin_cans_421154', 8.2, 10.3, .01, .6), .1, 1.6); return y


# ---------------------------------------------------------------- the rink, behind its doors
@sound('crowd_shut', -36, .8, True)
def _(): return loop(lp(loud(take('arena_crowd_397434', 5.5, 17.5), -20), 850, 2), 2.)
@sound('rink_hit', .4, .7)
def _():
    """Somebody goes into the boards, and everybody likes it."""
    return wet(lp(take('ice_skates_161996', 2.4, 11., .8, 2.5), 700, 3), 'hall', .4, 1.)


if __name__ == '__main__':
    SRC = sys.argv[1]; path = os.path.join(OUT, 'index.json'); index = json.load(open(path)); unknown = [n for n in sys.argv[2:] if n not in SOUNDS]
    if unknown: sys.exit('No such sound: ' + ', '.join(unknown))
    for name in sys.argv[2:] or SOUNDS:
        s = SOUNDS[name]; y = s['fn'](); gain = (db(s['level']) / heard(y) * np.abs(y).max() if s['loop'] else s['level']) / .95
        write_adpcm(os.path.join(OUT, name + '.wav'), norm(y, .95), SR); index[name] = dict(gain=round(float(gain), 4), wide=s['wide'])
        print(f"{name:10s} {len(y) / SR:5.1f} s  gain {gain:.3f}{'  TOO LOUD' if gain > 1.06 else ''}")
    with open(path, 'w', newline='\n') as f: json.dump(index, f, indent=0); f.write('\n')
