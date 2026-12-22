"""Whiteout Road: makes every storm, engine, step, crash and piece of music in the game. See README.md here.
    python tools/sound/make_sounds.py [name ...]      all of them, or only the named ones
Writes WhiteoutRoad/Content/Audio/Sfx/<name>.wav and index.json (how loud, how wide). Needs numpy and scipy."""
import json, multiprocessing, os, sys
from scipy.signal import resample
from synth import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'WhiteoutRoad', 'Content', 'Audio', 'Sfx')
SOUNDS = {}


def sound(name, level, wide=0.0, loop=False, rate=SR):
    """level: for a loop its loudness in dBFS, for a single sound its loudest moment. wide: 0 in the middle, 1 all around."""
    def deco(fn): SOUNDS[name] = dict(fn=fn, level=level, wide=wide, loop=loop, rate=rate); return fn
    return deco


# ------------------------------------------------------------------ weather
def wind(sec, seed, body, gust, howl, hiss):
    n = int(sec * SR); g = wander(n, seed, .55, .12, 1., 1.3); g2 = wander(n, seed + 1, 3.5, .6, 1.)
    y = cnoise(n, seed + 2, band(45, body, -.35)) * (1 - gust + gust * g) * g2                                  # the weight of it
    y += .55 * cnoise(n, seed + 3, band(220, body * 1.7, -.9)) * (gust * g ** 2.2 + .08) * g2                    # what tears past
    y += hiss * cnoise(n, seed + 4, band(2400, 7000, -.8)) * g ** 4 * wander(n, seed + 5, 9, .2, 1.)             # dry snow in it
    for k, (hz, vol) in enumerate(((310, 1.), (467, .7), (742, .35))):                                          # and it sings in the trees
        y += howl * vol * whistle(n, seed + 10 + k, hz * (.82 + .34 * g), 26 + 14 * k) * g ** 1.8 * wander(n, seed + 20 + k, .5, 0, 1., 1.6)
    return y

@sound('wind1', -39, .9, True)
def _(): return wind(26, 100, 240, .6, .22, .02)
@sound('wind2', -33, .9, True)
def _(): return wind(28, 200, 330, .8, .55, .05)
@sound('wind3', -27, .9, True)
def _(): return wind(30, 300, 420, .85, .85, .11)

@sound('wind_car', -34, .7, True)
def _():
    """The storm from inside a car: the body takes the top off it, the door seal whistles, snow ticks on the glass."""
    n = 27 * SR; g = wander(n, 41, .5, .2, 1., 1.4)
    y = cnoise(n, 42, band(45, 190, -.2)) * (.35 + .65 * g) + .26 * cnoise(n, 43, band(260, 800, -.9)) * g ** 2
    y += .34 * whistle(n, 44, 560 * (.86 + .2 * g), 75) * np.maximum(0, g - .4) * 1.7
    y += .06 * unit(grains(27, 55, 1800, 6500, .001, .005, 45)) * g ** 1.5
    return y

@sound('air', -57, .9, True)
def _():
    """No wind at all. What is left is snow swallowing everything."""
    n = 22 * SR; return cnoise(n, 51, band(35, 130, -.5)) * wander(n, 52, .2, .7, 1.) + .10 * cnoise(n, 53, band(1500, 5000, -.6)) * wander(n, 54, .3, .5, 1.)


# ------------------------------------------------------------------ vehicles
def engine(n, hz, seed, load, rough=.35):
    """A four-stroke: every firing is its own small thud, none quite like the last."""
    r = rng(seed); y = np.zeros(n); fires = int(round(hz * n / SR)); gap = n / fires; each = 1 + rough * r.normal(size=8)
    x = np.arange(int(.09 * SR)) / SR
    for k in range(fires):
        f0 = 62 * r.uniform(.94, 1.06); p = np.sin(TAU * f0 * x + 3.2 * np.exp(-x * 160)) * np.exp(-x * 62) + load * .5 * np.sin(TAU * f0 * 2.7 * x) * np.exp(-x * 95)
        i = (int(k * gap + r.normal() * gap * .02) + np.arange(len(x))) % n
        np.add.at(y, i, p * each[k % 8] * r.uniform(.85, 1.1))
    f = np.fft.rfftfreq(n, 1 / SR); pipe = 1 / np.sqrt(1 + (f / 420) ** 4) * (1 + 1.2 * np.exp(-((f - 118) / 22) ** 2) + .7 * np.exp(-((f - 245) / 40) ** 2))
    return unit(np.fft.irfft(np.fft.rfft(y) * pipe, n))

@sound('idle', -36, .2, True)
def _():
    n = 11 * SR; y = engine(n, 24, 71, .25) + .22 * cnoise(n, 72, band(150, 900, -.5))
    return y + .05 * unit(grains(11, 9, 1800, 3500, .004, .012, 73)) + .06 * csine(n, 1320) * wander(n, 74, 3, .3, 1.)

@sound('drive', -31, .4, True)
def _():
    n = 21 * SR; y = .8 * engine(n, 53, 81, .6) * wander(n, 82, .3, .8, 1.)
    y += .75 * cnoise(n, 83, band(60, 320, -.5)) * wander(n, 84, 1.2, .6, 1.)                                    # tyres on packed snow
    y += .30 * unit(grains(21, 420, 500, 2600, .002, .009, 85)) * wander(n, 86, 2.5, .4, 1.)
    y += .30 * cnoise(n, 87, band(350, 1700, -.6))                                                              # the heater
    k = np.zeros(n)                                                                                             # something loose in the dash
    for at in (3.1, 3.22, 9.7, 9.8, 9.96, 16.4): ring_add(k, modes(.12, [410, 933, 1710], [.05, .04, .03], [1, .6, .4], int(at * 10)), at)
    return y + .35 * k

def wipe(k):
    """One way of the wipers, 0.92 s from knock to knock. The game plays one when the blades turn round. Four, so that it is never the same twice running."""
    r = rng(910 + k); y = zeros(.95); L = int(r.uniform(.8, .88) * SR); u = np.arange(L) / L; add(y, modes(.08, [92 * r.uniform(.92, 1.08), 240, 515 * r.uniform(.9, 1.1)], [.06, .04, .02], [1, .5, .25], 91 + k), 0, .8)
    add(y, bp(r.normal(size=L), 300, r.uniform(1300, 2000)) * np.sin(np.pi * u) ** 1.5 * wander(L, 930 + k, 7, .5, 1.), .05, .32); add(y, whistle(L, 93 + k, 610 + 240 * u, 60) * np.sin(np.pi * u) ** 6, .05, .05 * (k % 2)); return fade(y, .001, .05)
for _k in (1, 2, 3, 4): sound(f'wipe{_k}', .22, .1)(lambda k=_k: wipe(k))

@sound('skid', .62, .3)
def _():
    """A bus that no longer goes where it is steered: locked wheels on snow, and the frame shaking."""
    n = int(3.6 * SR); u = np.arange(n) / n; a = np.minimum(1, u * 6) * (.45 + .55 * u); y = cnoise(n, 105, band(90, 700, -.4)) * wander(n, 106, 9, .5, 1.) * a
    y += .35 * whistle(n, 107, 330 - 90 * u + 25 * np.sin(TAU * 5 * u), 40) * u * wander(n, 108, 6, 0, 1.) + .5 * cnoise(n, 109, band(900, 4000, -.7)) * wander(n, 110, 14, .1, 1.) * a
    r = rng(104); k = np.zeros(n)
    for at in np.cumsum(r.uniform(.05, .3, 26)):
        if at < 3.4: add(k, modes(.12, r.uniform([90, 300, 900], [160, 700, 2400]), [.08, .05, .03], [1.4, .8, .5], int(at * 999)), at, r.uniform(.4, 1) * (at / 3.4 + .3))
    return fade(y + 1.1 * k, .15, .02)

@sound('bus', -33, .5, True)
def _():
    n = 19 * SR; y = engine(n, 38, 95, .5, .2) * wander(n, 96, .25, .85, 1.) + .55 * cnoise(n, 97, band(70, 380, -.5)) * wander(n, 98, 1.5, .6, 1.)
    y += .35 * cnoise(n, 99, band(300, 1300, -.7)); k = np.zeros(n); r = rng(94)
    for at in np.cumsum(r.uniform(.35, 1.9, 14)): ring_add(k, modes(.1, r.uniform([300, 800, 1600], [520, 1300, 2700]), [.05, .04, .03], [1, .7, .5], int(at * 99)), at, r.uniform(.2, 1))
    return y + .4 * k

@sound('engines', .55, .3)
def _():
    """Somebody else's engines: too far to see, then not."""
    n = 9 * SR; u = np.arange(n) / n; y = engine(n, 31, 101, .5) + .8 * engine(n, 27, 102, .4)
    near = .12 + .88 * u ** 2.2; a = lp(y, 170) * near; b = lp(y, 900) * u ** 4
    y = a + .8 * b + .25 * cnoise(n, 103, band(120, 500, -.5)) * u ** 3
    return fade(wet(y, 'far', .35, .2)[:n], .8, .9)

@sound('door', .7, .15)
def _():
    y = zeros(.75); add(y, bp(rng(111).normal(size=900), 900, 5200) * env(900, .0006, .02), 0, .5)              # the latch
    add(y, modes(.5, [58, 97, 151, 236, 388], [.28, .2, .13, .1, .07], [1.3, 1, .6, .4, .25], 112, -.05), .016)
    n = int(.35 * SR); add(y, lp(rng(113).normal(size=n), 420) * env(n, .003, .16), .014, 3.)
    add(y, modes(.2, [733, 1240, 2110, 3080], [.07, .06, .04, .03], [.3, .22, .16, .1], 114), .03, .8)
    add(y, grains(.3, 60, 900, 4000, .002, .008, 115, lambda u: 1 - u), .05, .5)
    return fade(wet(drive(y, 1.2), 'room', .12, .1), .0005, .1)


# ------------------------------------------------------------------ the wreck
@sound('crash', .85, .3)
def _():
    """Something heavy hitting something hard. Also used quietly for bodies and falling things."""
    y = zeros(1.9); n = int(.9 * SR); add(y, modes(1., [36, 52, 71, 118], [.6, .5, .35, .2], [1.4, 1.2, .8, .5], 121, .6), 0)
    add(y, lp(rng(122).normal(size=n), 420) * env(n, .003, .3), 0, 2.1); add(y, bp(rng(123).normal(size=n), 500, 3200) * env(n, .003, .07), 0, .5)
    add(y, grains(1.1, 90, 500, 3800, .002, .014, 124, lambda u: (1 - u) ** 2), .05, .55)
    return fade(wet(drive(y, 1.8), 'forest', .14, .5), .0005, .4)

def steel(sec, seed, base, count=26, long=.9):
    r = rng(seed); f = base * np.cumprod(1 + r.uniform(.04, .16, count)); return modes(sec, f, long * r.uniform(.3, 1, count) * (base / f) ** .4, r.uniform(.3, 1, count) * (base / f) ** .5, seed)

def shatter(sec, seed, count, crack=1.0, ring=(.04, .16)):
    """A pane going to pieces. A struck piece has many notes that fit no scale and is dead within a tenth of a second, because it lies against
    the next one: few clear notes that ring on make a bunch of keys of it. `count` is how many pieces fall, `crack` the pane itself."""
    r = rng(seed); y = zeros(sec)
    if crack > 0:
        n = int(.05 * SR); add(y, hp(r.normal(size=n), 1100) * env(n, .0002, .03), 0, 1.2 * crack)              # it lets go
        for _ in range(9): n = int(r.uniform(.006, .02) * SR); add(y, bp(r.normal(size=n), r.uniform(1200, 3000), 13000) * env(n, .0002, n / SR), .09 * r.beta(1, 2), r.uniform(.3, .8) * crack) # the cracks run
        n = int(.35 * SR); rough = lp(np.abs(r.normal(size=n)) ** 3, 420); add(y, bp(r.normal(size=n), 2300, 12500) * rough / rough.max() * env(n, .002, .3), .006, 2.5 * crack)   # a sheet of it comes down
    for k in range(3 * count):
        big = r.uniform() ** 3; f = np.exp(r.uniform(np.log(1900), np.log(5200))) * (1.3 - .5 * big); m = 9; L = r.uniform(*ring) * (.45 + .9 * big)
        hz = f * np.sort(r.uniform(1, 3.4, m)); n = int(L * SR); g = modes(L, hz, L * r.uniform(.35, 1, m), r.uniform(.2, 1, m) / m ** .5, int(r.integers(1 << 30)))
        c = int(.0025 * SR); g[:c] += hp(r.normal(size=c), 2500) * np.linspace(1, 0, c) ** 2 * .7
        add(y, g, .004 + sec * .85 * r.beta(.8, 4.2), (.12 + .88 * big) * r.uniform(.3, 1))
    add(y, grains(sec, 4 * count / sec, 2600, 11000, .0012, .006, seed + 1, lambda u: np.exp(-4.5 * u), 2.), .01, .35)   # crumbs
    return y

def creak(sec, seed, r0, r1, body=1.0):
    """Wood or a dry hinge: separate little cracks that come faster and slower, each one ringing in the board."""
    r = rng(seed); y = zeros(sec + .1); u = 0.; hz = np.array([540, 870, 1430, 2260, 3400]) * body
    while u < 1:
        L = .05; v = r.uniform(.3, 1) * np.sin(np.pi * u) ** .6; j = r.uniform(.97, 1.03)
        add(y, modes(L, hz * j, [.03, .024, .018, .012, .008], [.7, 1, .9, .6, .35], int(r.integers(1 << 30))), u * sec, v)
        u += r.uniform(.6, 1.5) / ((r0 + (r1 - r0) * u) * sec)
    return unit(y[:int(sec * SR)]) * .3

def squeak(sec, seed, f0, f1):
    """A dry chain or hinge: one thin note that bends, with grit in it."""
    n = int(sec * SR); u = np.arange(n) / n; f = (f0 + (f1 - f0) * np.sin(np.pi * u * .8)) * (1 + .02 * wander(n, seed, 12, -1, 1)); y = sum(v * whistle(n, seed + h, f * h, 9 * h) for h, v in ((1, 1.), (2, .7), (3, .5), (4, .25)))
    return unit(y * wander(n, seed + 9, 25, .1, 1.)) * .3 * np.sin(np.pi * u) ** 1.5

def groan(sec, seed, f0, f1):
    """A steel frame under load: a few high, sour tones sliding together, rough all the way through."""
    n = int(sec * SR); u = np.arange(n) / n; f = f0 + (f1 - f0) * u ** .7; slide = 1 + .06 * wander(n, seed, 3 / sec, -1, 1); y = np.zeros(n)
    for k, (m, v) in enumerate(((1, .5), (1.47, .8), (2.09, 1.), (2.56, .8), (3.39, .6), (4.93, .4))): y += v * whistle(n, seed + 1 + k, f * m * slide, 16 + 9 * k) * wander(n, seed + 10 + k, 6 / sec, .1, 1.)
    y *= .35 + np.abs(cnoise(n, seed + 30, band(8, 26)))
    y += .35 * cnoise(n, seed + 31, band(900, 4200, -.4)) * wander(n, seed + 32, 14 / sec, 0, 1., 2.)
    return unit(y) * .3 * np.sin(np.pi * u) ** .5

@sound('crash_bus', .98, .55)
def _():
    """The whole bus going over. A tenth of a second of nothing before it, one hit, then everything that was in it."""
    y = zeros(6.2); h = .10; n = int(1.4 * SR); r = rng(130)
    add(y, modes(1.6, [29, 41, 58, 83], [1.1, .8, .6, .4], [1.7, 1.5, 1., .6], 131, .9), h)
    add(y, lp(rng(132).normal(size=n), 900) * env(n, .001, .5), h, 2.); add(y, bp(rng(133).normal(size=n), 900, 7000) * env(n, .0008, .16), h, 1.5)
    add(y, steel(.8, 134, 170, 26, .16), h, .13); add(y, shatter(2.4, 135, 330), h + .02, .55); m = int(1.1 * SR); add(y, bp(rng(136).normal(size=m), 300, 4200) * env(m, .004, .7) * (.4 + 1.6 * rng(137).uniform(size=m // 500 + 1).repeat(500)[:m]), h + .03, 1.1)
    for at, v, s in ((.62, .85, 1), (1.18, .65, 2), (1.95, .42, 3)):                                          # it rolls: roof, side, stop
        add(y, modes(1., [34, 55, 88, 140], [.6, .5, .3, .2], [1.4, 1.1, .7, .4], 140 + s, .5), h + at, v); m = int(.7 * SR)
        add(y, lp(rng(150 + s).normal(size=m), 1300) * env(m, .002, .3), h + at, 1.5 * v); add(y, steel(.5, 160 + s, 210 + 60 * s, 26, .12), h + at, .1 * v); add(y, shatter(1.1, 170 + s, 110), h + at, .5 * v); add(y, bp(rng(175 + s).normal(size=m), 900, 6000) * env(m, .001, .13), h + at, 1.2 * v)
    add(y, groan(1.5, 181, 420, 270), h + .25, .25); add(y, groan(2.1, 182, 310, 210), h + 2.3, .16)
    m = int(2.2 * SR); add(y, bp(rng(183).normal(size=m), 180, 1500) * np.linspace(1, 0, m) ** 1.5, h + .2, .8)    # sliding on the snow
    for _ in range(26): add(y, modes(.2, r.uniform([180, 420, 1200], [360, 1100, 3600]), [.05, .04, .025], [1, .8, .6], int(r.integers(1 << 30))), h + r.uniform(.3, 3.4), r.uniform(.1, .5))
    y = drive(norm(y) * 2.4, 1.4); y *= np.where(np.arange(len(y)) < int((h - .001) * SR), 0, 1)
    return fade(wet(y, 'metal', .16, .1), .0005, .9)

@sound('bank', .7, .4)
def _():
    """The back of the bus swings into the snowbank: one dull, heavy blow, the frame answering, and the snow it throws up."""
    y = zeros(2.2); n = int(1.6 * SR); r = rng(186)
    add(y, modes(.8, [38, 57, 86, 131], [.35, .3, .2, .12], [1.6, 1.3, .8, .4], 187, .6), 0); add(y, lp(r.normal(size=n), 420) * env(n, .003, .22), 0, 1.4)
    add(y, bp(r.normal(size=n), 700, 4200) * env(n, .05, .5), .03, .35); add(y, modes(.4, [210, 480, 930, 1700], [.14, .1, .07, .04], [1, .8, .5, .3], 188), .04, .5); add(y, shatter(.5, 189, 9, 0), .1, .06)
    return fade(wet(drive(norm(y) * 1.8, 1.2), 'metal', .12, .1), .001, .5)

@sound('settle', .6, .4)
def _():
    y = zeros(4.4); add(y, groan(1.9, 191, 330, 225), 0, 1.2); add(y, modes(.9, [44, 71, 122], [.5, .4, .2], [1.2, .9, .4], 192, .4), 1.75, .8)
    add(y, shatter(1.3, 193, 26, 0), 1.8, .3); add(y, steel(1.4, 194, 230, 14, 1.2), 1.77, .07); return fade(wet(y, 'forest', .22, .1), .05, .7)

@sound('ring', .24, .6)
def _():
    """Ears after a blow: the world behind a wall, and over it a thin high hiss. No clear tone, or it is a fire alarm."""
    x = t(7.); n = len(x); r = rng(195); y = unit(bp(r.normal(size=n), 2900, 5200)) * .16 + unit(bp(r.normal(size=n), 3850, 4250)) * .14
    return fade(y * np.minimum(1, x / .25) * np.exp(-x * .55) + unit(lp(r.normal(size=n), 110)) * .3 * np.exp(-x * .4), .01, 1.)

@sound('glass', .5, .3)
def _(): y = shatter(1.5, 196, 90); n = 3000; add(y, bp(rng(197).normal(size=n), 1500, 8000) * env(n, .0006, .05), 0, 1.2); return fade(wet(y, 'forest', .1, .2), .0005, .3)


# ------------------------------------------------------------------ people
def snow_step(seed, squeak):
    """Heel, then toe. Cold snow does not thud, it creaks."""
    y = zeros(.46); r = rng(seed)
    add(y, grains(.19, 3800, 350, 2600, .001, .005, seed + 1, lambda u: np.sin(np.pi * u) ** .7), 0, .7); add(y, grains(.22, 3200, 500, 3400, .001, .005, seed + 2, lambda u: np.sin(np.pi * u) ** .7), .16, .55)
    n = int(.13 * SR); add(y, lp(r.normal(size=n), 210) * env(n, .008, .1), .004, 2.2)
    m = int(.15 * SR); u = np.arange(m) / m; add(y, squeak * whistle(m, seed + 3, 520 + 260 * u + 60 * np.sin(20 * u), 45) * np.sin(np.pi * u) ** 2, .15, .13)
    return fade(y, .002, .08)
for _k, _q in ((1, .5), (2, 1.), (3, .2), (4, .75)): sound(f'step{_k}', .3)(lambda k=_k, q=_q: snow_step(200 + 10 * k, q))

def board_step(seed, hz):
    y = zeros(.6); n = int(.1 * SR); add(y, modes(.4, [hz, hz * 1.62, hz * 2.33, hz * 3.7, hz * 5.2], [.07, .055, .045, .03, .02], [.8, .8, .7, .5, .3], seed), 0)
    add(y, bp(rng(seed + 1).normal(size=n), 180, 2600) * env(n, .001, .045), 0, 1.5); m = int(.22 * SR)
    add(y, bp(rng(seed + 2).normal(size=m), 1200, 4200) * np.sin(np.pi * np.arange(m) / m) ** 2, .09, .05); return fade(wet(y, 'room', .2, .1), .001, .1)
sound('board1', .32)(lambda: board_step(251, 92)); sound('board2', .32)(lambda: board_step(255, 104))

def breath(sec, seed, lo, hi, throat):
    n = int(sec * SR); u = np.arange(n) / n; w = rng(seed).normal(size=n); y = bp(w, lo, hi)
    for hz, v in throat: y += v * sosfilt(butter(1, [hz * .85, hz * 1.15], 'band', fs=SR, output='sos'), w) * 2.4
    return y * np.minimum(1, u / .16) * np.minimum(1, (1 - u) / .55) ** 1.3 * wander(n, seed + 7, 5 / sec, .8, 1.)

def soft(sec, seed, lo, hi, throat):
    y = breath(sec, seed, lo, hi, throat); return y * np.minimum(1, np.arange(len(y)) / len(y) / .45) ** 1.5

@sound('breath', .3, 0)
def _(): y = zeros(3.); add(y, breath(.75, 261, 900, 5200, ((1650, 1.6), (2900, 1.3))), 0, .6); add(y, breath(.95, 262, 450, 3600, ((760, 2.), (1320, 1.6), (2500, .8))), .95, 1.); return fade(y, .01, .1)

@sound('heart', -39, 0, True)
def _():
    n = int(2.4 * SR); y = np.zeros(n)
    for b in (0, 1.2):
        for off, v, hz in ((0, 1., 47), (.27, .6, 58)): ring_add(y, modes(.3, [hz, hz * 1.9], [.2, .1], [1, .25], int(b * 10 + off * 100), .5), b + off, v)
    return y + .012 * cnoise(n, 263, band(30, 160))

@sound('knock', .5, .15)
def _():
    """Three knocks on a wooden door, evenly. The third is no louder than the first."""
    y = zeros(2.4)
    for k in range(3): add(y, modes(.16, [231, 387, 702, 1180, 1990], [.045, .04, .03, .02, .012], [1, .9, .7, .5, .3], 271 + k), .1 + .62 * k); m = 1500; add(y, bp(rng(275 + k).normal(size=m), 300, 3000) * env(m, .0006, .02), .1 + .62 * k, .9)
    return fade(wet(y, 'room', .35, .1), .001, .2)

# ------------------------------------------------------------------ threats
@sound('shot', .97, .4)
def _():
    y = zeros(3.6); n = int(.5 * SR); add(y, rng(281).normal(size=n) * env(n, .0003, .11), .002, 4.5); add(y, lp(rng(282).normal(size=n), 900) * env(n, .001, .26), .002, 2.6)
    add(y, lp(rng(283).normal(size=n), 130) * env(n, .002, .3), .002, 1.6); return fade(wet(drive(y, 1.6), 'forest', .2), .0002, .8)

@sound('wolves', .34, .5)
def _():
    """Three of them, not together, on the other side of the valley."""
    y = zeros(9.5)
    for at, base, L, v, s in ((.2, 340, 3.9, 1., 1), (2.9, 415, 3.3, .7, 2), (4.6, 372, 4.2, .85, 3)):
        x = t(L); u = x / L; r = rng(290 + s); f = base * (.62 + .5 * np.minimum(1, u * 4.5) ** .7 - .05 * u - .3 * np.maximum(0, u - .75) ** 1.2 * 2) * (1 + .007 * np.sin(TAU * 4.6 * x + s) * u)
        f *= 1 + .004 * wander(len(x), 295 + s, 6, -1, 1); ph = TAU * np.cumsum(f) / SR; e = np.minimum(1, u * 6) * np.minimum(1, (1 - u) * 3.2)
        add(y, (np.sin(ph) + .42 * np.sin(2 * ph) + .2 * np.sin(3 * ph) + .08 * np.sin(4 * ph) + .06 * bp(r.normal(size=len(x)), 300, 1500) + .3 * whistle(len(x), 297 + s, f, 22) + .15 * whistle(len(x), 299 + s, 2 * f, 40)) * e, at, v)
    return fade(lp(wet(y, 'far', 1.1, .3), 1500), .05, .8)

@sound('tick', .3)
def _(): return modes(.16, [2140, 3370, 5120], [.09, .06, .03], [1, .5, .25], 301)
@sound('click', .28)
def _(): y = zeros(.09); add(y, modes(.08, [340, 1150], [.04, .02], [1, .3], 302), 0); return fade(y, .0005, .02)
@sound('hover', .10)
def _(): return fade(modes(.05, [760], [.03], [1], 303), .001, .02)


# ------------------------------------------------------------------ radio
def static(n, seed, loop=True):
    r = rng(seed); y = cnoise(n, seed, band(700, 3100, .1, 8)) * wander(n, seed + 1, 9, .72, 1.)
    pops = np.zeros(n); pops[r.integers(0, n, max(1, int(n / SR * 9)))] = r.uniform(-1, 1, max(1, int(n / SR * 9))) * 12
    f = np.fft.rfftfreq(n, 1 / SR); return y + np.fft.irfft(np.fft.rfft(pops) * band(500, 2600)(np.maximum(f, 1)), n)

@sound('radio', -40, .1, True)
def _():
    """Nobody on it. A whistle that slides, and something under the noise with the rhythm of talking that is never a word."""
    n = 23 * SR; y = static(n, 311) + .42 * whistle(n, 313, wander(n, 314, .16, 700, 1900), 3) * wander(n, 315, .4, 0, 1., 2.5)
    talk = wander(n, 316, 4.5, 0, 1., 3.) * (wander(n, 317, .22, 0, 1.) > .72); talk = np.convolve(talk, np.ones(900) / 900, 'same')
    y += .5 * (whistle(n, 318, wander(n, 319, 2.5, 420, 780), 90) + .6 * whistle(n, 320, wander(n, 321, 2.5, 1100, 1900), 130)) * talk
    return y

@sound('static', .28, .1)
def _(): n = int(.55 * SR); y = static(n, 325); x = np.arange(n) / SR; return fade(y * np.where(x < .34, 1, .25), .03, .15)


# ------------------------------------------------------------------ shelter
@sound('fire', -37, .4, True)
def _():
    n = 23 * SR; y = .5 * cnoise(n, 331, band(60, 260, -.2)) * wander(n, 332, 3.5, .5, 1.) + .16 * cnoise(n, 333, band(500, 3000, -.6)) * wander(n, 334, 9, .2, 1.)
    r = rng(335); k = np.zeros(n)
    for _ in range(520): L = r.uniform(.003, .02); ring_add(k, fade(grains(L + .01, 700, 1200, 9000, .0006, .003, int(r.integers(1 << 30))), .0003, .003), r.uniform(0, 23), r.uniform(.15, 1) ** 2.2 * 5)
    for at in (4.2, 13.9, 19.1): ring_add(k, modes(.2, [210, 530, 1240], [.09, .05, .03], [1, .6, .5], int(at)), at, 2.2)
    return y + .9 * k


# ------------------------------------------------------------------ the diner
@sound('diner', -46, .5, True)
def _():
    """Mains hum, a neon tube, a refrigerator, coffee. Every machine works, and nobody is talking."""
    n = 24 * SR; y = .5 * csine(n, 60) + .4 * csine(n, 120, 1) + .22 * csine(n, 180, 2) + .10 * csine(n, 240)
    buzz = sum(csine(n, 120 * h, h) / h ** .6 for h in range(9, 34)); y += .075 * buzz * wander(n, 341, 6, .7, 1.)
    y += .16 * cnoise(n, 342, band(90, 420, -.6)) + .05 * cnoise(n, 343, band(1500, 5200, -.5)) * wander(n, 344, 3, .3, 1.)
    r = rng(345); k = np.zeros(n)
    for at in np.cumsum(r.uniform(.5, 1.6, 21)): f = r.uniform(620, 1150); x = t(.07); ring_add(k, np.sin(TAU * (f * x + 2600 * x ** 2)) * np.exp(-x * 60) * np.minimum(1, x / .004), at, r.uniform(.3, 1))
    return y + .30 * k

@sound('diner_tune', -41, .15, True, 24000)
def _():
    """A slow waltz on an old organ, out of one small loudspeaker behind the counter. It never gets to its last bar."""
    beat = .74; bars = 14; n = int(beat * 3 * bars * SR); y = np.zeros(n)
    def tone(m, L, soft): x = t(L); f = 440 * 2 ** ((m - 69) / 12); vib = .0035 * np.sin(TAU * 5.6 * x) / 5.6; return sum(a * np.sin(TAU * f * h * (x + vib)) for h, a in ((1, 1), (2, .5), (3, .28), (4, .2), (6, .07))) * np.minimum(1, x / .02) * np.minimum(1, (L - x) / .06) * soft
    chords = [(48, 64, 67, 72), (48, 64, 67, 72), (53, 65, 69, 72), (53, 65, 69, 72), (55, 65, 71, 74), (55, 65, 71, 74), (48, 64, 67, 72), (45, 64, 69, 72), (50, 65, 69, 74), (50, 65, 69, 74), (55, 62, 67, 71), (55, 65, 71, 74), (48, 64, 67, 72), (55, 65, 71, 74)]
    tune = [(0, 79, 2), (2, 76, 1), (3, 79, 3), (6, 81, 2), (8, 77, 1), (9, 81, 3), (12, 83, 2), (14, 79, 1), (15, 77, 2), (17, 74, 1), (18, 76, 3), (21, 72, 3), (24, 74, 2), (26, 77, 1), (27, 81, 3), (30, 79, 2), (32, 74, 1), (33, 77, 2), (35, 74, 1), (36, 76, 3)]
    for b, c in enumerate(chords):
        ring_add(y, tone(c[0], beat * .9, .8), b * 3 * beat)
        for q in (1, 2):
            for m in c[1:]: ring_add(y, tone(m, beat * .45, .2), (b * 3 + q) * beat)
    for at, m, L in tune: ring_add(y, tone(m, beat * L * .96, .55), at * beat)
    f = np.fft.rfftfreq(n, 1 / SR); y = np.fft.irfft(np.fft.rfft(y) * band(330, 2300)(np.maximum(f, 1)), n); y = np.tanh(y * 1.3)
    turns = np.arange(n) + 26 * np.sin(TAU * 11 * np.arange(n) / n); y = np.interp(turns % n, np.arange(n + 1), np.append(y, y[0]))   # the belt slips a little
    return wet_loop(y, 'room', .5) + .02 * cnoise(n, 348, band(800, 4000))

@sound('diner_bell', .34, .3)
def _(): y = modes(2.2, [2093, 2110, 4710, 7830], [1.6, 1.5, .7, .3], [1, .6, .35, .15], 351); add(y, modes(1.6, [2093, 4710], [1.1, .5], [.5, .2], 352), .13); return fade(wet(y, 'room', .3, .1), .0005, .4)

@sound('turn', .30, .6)
def _():
    """Three people on stools turning round at the same moment. Cloth, one spring, and then not a sound."""
    y = zeros(1.5)
    for k in range(3): n = int(.42 * SR); add(y, bp(rng(355 + k).normal(size=n), 500, 4200) * np.sin(np.pi * np.arange(n) / n) ** 2.5, .01 * k, .5)
    add(y, creak(.3, 358, 26, 60, 1.5), .04, .35); add(y, modes(.2, [170, 390], [.05, .03], [1, .4], 359), .40, .2); return fade(wet(y, 'room', .25, .1), .01, .2)

@sound('cup', .32, .2)
def _(): y = modes(.7, [1730, 2960, 4480, 6900], [.32, .2, .12, .06], [1, .7, .4, .2], 361); add(y, modes(.3, [2380, 5200], [.14, .07], [.6, .3], 362), .06, .6); add(y, modes(.2, [180], [.08], [1], 363), 0, .5); return fade(wet(y, 'room', .25, .1), .0005, .1)


# ------------------------------------------------------------------ the church hall
@sound('hall', -46, 0, True)
def _():
    """A big cold room with the doors open, and everybody in it breathing in time."""
    n = 26 * SR; g = wander(n, 371, .2, .3, 1.); y = cnoise(n, 372, band(30, 110, -.3)) * (.6 + .4 * g) + .22 * whistle(n, 373, 196 * (.96 + .08 * g), 5) * g ** 2 + .10 * whistle(n, 374, 294 * (.96 + .08 * g), 6) * g ** 3
    k = np.zeros(n); each = 6.5
    for b in range(4):
        for p in range(9): r = rng(380 + p); ring_add(k, breath(1.9, 400 + 10 * b + p, 600, 3600, ((1300 + 90 * p, 1.4), (2500 + 60 * p, 1.))), b * each + .05 * r.normal() + .3, .10); ring_add(k, breath(2.5, 500 + 10 * b + p, 420, 2600, ((640 + 30 * p, 1.8), (1150 + 40 * p, 1.3))), b * each + 2.7 + .05 * r.normal(), .16)
    return wet_loop(y + .6 * unit(k), 'hall', .28)

def murmur(sec, seed, f0, f1, vowel):
    """A closed throat letting go: a voice with no word in it, on its way down."""
    n = int(sec * SR); u = np.arange(n) / n; r = rng(seed); f = (f0 + (f1 - f0) * u ** 1.4) * (1 + .012 * wander(n, seed, 7, -1, 1)) * (1 + .006 * np.sin(TAU * 5.1 * u * sec + seed))
    ph = np.cumsum(f) / SR; y = np.zeros(n); w = r.normal(size=n)
    for h in range(1, 26):
        hz = f0 * h; y += np.sin(TAU * h * ph + h) / h * sum(v / (1 + ((hz - c) / (b * .5)) ** 2) for c, b, v in vowel)
    y = y / rms(y) + .5 * unit(sum(v * sosfilt(butter(1, [c * .85, c * 1.15], 'band', fs=SR, output='sos'), w) for c, b, v in vowel)) * (.4 + u)
    return y * np.minimum(1, u / .22) ** 1.5 * np.minimum(1, (1 - u) / .5) ** 1.4 * .3

@sound('all_home', .34, .9)
def _():
    """What goes along the rows when a name has been answered: thirty people, content, at once."""
    y = zeros(3.6); r = rng(391)
    for p in range(30):
        k = r.uniform(.9, 1.18); f = r.uniform(98, 140) if p % 2 else r.uniform(176, 240)
        add(y, murmur(r.uniform(1.5, 2.3), 600 + p, f, f * r.uniform(.72, .84), ((560 * k, 90, 1.), (980 * k, 120, .55), (2500 * k, 200, .16))), .035 * p + .05 * r.uniform(), .2)
    return fade(wet(y, 'hall', .4, 1.2), .02, .8)

@sound('phone', -30, .2, True)
def _():
    """A pay phone nobody should be able to ring: two brass bells and a clapper, two seconds of it and four without."""
    n = 6 * SR; k = np.zeros(n); r = rng(801)
    for i in range(40): f = (1096, 2790, 4480) if i % 2 else (1318, 3350, 5210); ring_add(k, modes(.9, f, [.42, .2, .09], [1, .55, .3], 802 + i % 2) * r.uniform(.85, 1.), .05 + i / 20.)
    return wet_loop(k, 'forest', .2)

@sound('dryers', -37, .5, True)
def _():
    """Six dryers in a warm room: motors, the drums going round, and a zip that comes over the top each time."""
    n = 12 * SR; y = .35 * csine(n, 58) + .25 * csine(n, 117, 1) + .8 * cnoise(n, 811, band(60, 500, -.6)) * wander(n, 812, 1., .75, 1.) + .2 * cnoise(n, 813, band(500, 2600, -.8)); k = np.zeros(n); r = rng(814)
    for d, turns in enumerate((10, 11, 9)):
        for i in range(turns): at = 12. * i / turns + .3 * d; ring_add(k, modes(.25, [74 + 9 * d, 148, 260], [.08, .05, .03], [1.4, .7, .3], 815 + d) * r.uniform(.6, 1.), at); ring_add(k, modes(.05, [2100 + 300 * d, 4100], [.012, .008], [.5, .3], 818 + d) * r.uniform(.1, .7), at + .09)
    return y / rms(y) + 1.1 * k / rms(k)

@sound('belt', -34, .2, True)
def _():
    """The other noise the car makes: a belt that has begun to go, slapping once a turn, with a dry chirp now and then."""
    n = 8 * SR; k = np.zeros(n); r = rng(821)
    for i in range(44):
        at = 8. * i / 44 + r.uniform(-.008, .008); m = int(.05 * SR); ring_add(k, bp(rng(822 + i).normal(size=m), 500, 3200) * env(m, .001, .012) * r.uniform(.6, 1.), at)
        if r.uniform() < .4: ring_add(k, .5 * squeak(.09, 870 + i, 1500, 1750), at + .02)
    return k

@sound('bell', .6, .3)
def _():
    """A church bell close by, in a tower with snow on it. One stroke."""
    y = modes(7., [147, 294, 352, 441, 588, 882, 1190], [3.4, 2.6, 1.9, 1.7, 1.3, .8, .5], [.8, 1., .7, .5, .6, .35, .2], 831); n = int(.05 * SR); add(y, bp(rng(832).normal(size=n), 400, 3500) * env(n, .001, .012), 0, .7)
    return fade(wet(y, 'forest', .35, .5), .001, 1.5)

@sound('chair', .36, .4)
def _(): y = zeros(1.1); add(y, creak(.62, 395, 130, 165, .8), 0, 1.); n = int(.6 * SR); add(y, bp(rng(396).normal(size=n), 700, 3200) * np.sin(np.pi * np.arange(n) / n) ** .5 * wander(n, 3961, 30, .2, 1.), 0, .3); add(y, board_step(397, 100), .6, .6); return fade(wet(y, 'hall', .5, 1.5), .01, .6)

@sound('page', .22, .3)
def _(): y = zeros(1.3); n = int(.55 * SR); u = np.arange(n) / n; add(y, bp(rng(398).normal(size=n), 1400, 7500) * np.sin(np.pi * u) ** 1.2 * wander(n, 3981, 22, .15, 1., 1.5), 0, .7); add(y, grains(.16, 260, 2500, 6500, .001, .004, 399), .85, .35); return fade(wet(y, 'hall', .3, 1.2), .01, .5)


# ------------------------------------------------------------------ sounds of a place, one at a time, minutes apart
@sound('a_trunk', .42, .7)
def _(): y = zeros(1.); n = 2600; add(y, bp(rng(401).normal(size=n), 400, 4200) * env(n, .0004, .035), 0, 2.); add(y, modes(.5, [138, 251, 420, 690], [.05, .04, .03, .02], [1, .8, .7, .5], 402), 0, 1.1); return fade(lp(wet(y, 'forest', .9), 2600), .0005, .8)
@sound('a_snowfall', .34, .6)
def _(): y = zeros(2.2); n = int(1.2 * SR); u = np.arange(n) / n; add(y, bp(rng(405).normal(size=n), 300, 3400) * u ** 2 * (1 - u) ** .4, 0, .5); m = int(.6 * SR); add(y, lp(rng(406).normal(size=m), 190) * env(m, .012, .4), 1.06, 3.5); return fade(wet(y, 'forest', .3, .1), .02, .4)
@sound('a_far', .20, .8)
def _():
    """It could be the wind. It has too much shape for the wind."""
    x = t(5.2); u = x / 5.2; f = 216 + 40 * np.sin(np.pi * u) ** 1.4 - 26 * u ** 3; n = len(x)
    y = (whistle(n, 411, f, 4) + .45 * whistle(n, 412, f * 2.01, 7) + .2 * whistle(n, 413, f * 2.98, 10)) * np.sin(np.pi * u) ** 1.6; return fade(lp(wet(y, 'far', 1.6, 1.), 900), .3, .8)
@sound('a_wire', .24, .7)
def _():
    """A telephone wire in the frost: one tick, and the zing running away along it, high notes first."""
    n = int(1.5 * SR); f = np.fft.rfftfreq(n, 1 / SR); late = .30 * (1 - np.minimum(f, 6000) / 6000) ** 1.5 + .01
    y = np.fft.irfft(np.exp(-2j * np.pi * np.cumsum(late) * (f[1] - f[0])) * band(500, 4200, -.4)(np.maximum(f, 1)), n)
    return fade(wet(unit(y) * .3 * np.exp(-t(1.5) * 4), 'forest', .5, .3), .001, .5)
@sound('a_metal', .20, .3)
def _(): y = zeros(1.4); [add(y, modes(.3, [1480 + 90 * k, 2710, 4330], [.16, .1, .05], [1, .6, .3], 420 + k), at, v) for k, (at, v) in enumerate(((0, 1), (.42, .5), (1.05, .7)))]; return fade(wet(y, 'metal', .3, .1), .0005, .2)
@sound('a_board', .26, .5)
def _(): y = zeros(1.6); add(y, creak(1.1, 431, 9, 24, 1.5), 0, .8); add(y, modes(.2, [210, 480], [.1, .06], [1, .5], 432), 1.08, .35); return fade(wet(y, 'room', .5, .2), .03, .3)
@sound('a_sign', .26, .6)
def _():
    """A road sign on its bolts in the wind: a tin plate that knocks twice and shivers, then once more."""
    y = zeros(3.); [add(y, modes(.9, np.array([318, 547, 861, 1343, 2087, 3120]) * (1 + .01 * k), [.09, .085, .07, .055, .04, .03], [.6, 1, .8, .7, .5, .3], 461 + k), at, v) for k, (at, v) in enumerate(((0, 1.), (.19, .45), (1.7, .6)))]
    add(y, grains(.5, 60, 1500, 5000, .001, .004, 467, lambda u: 1 - u), .02, .25); return fade(wet(hp(y, 200), 'forest', .4, .5), .001, .6)
@sound('a_shutter', .36, .7)
def _(): y = zeros(1.6); add(y, board_step(451, 118), 0, 1.); add(y, board_step(452, 131), .34, .45); return fade(wet(y, 'forest', .5, 1.), .001, .6)
@sound('a_ice', .40, .7)
def _(): x = t(2.6); y = np.sin(TAU * (70 * x + 34 * (1 - np.exp(-x * 5.5)))) * np.exp(-x * 2.6) + .35 * np.sin(TAU * (190 * x + 150 * (1 - np.exp(-x * 9)))) * np.exp(-x * 5); add(y, grains(.3, 160, 900, 5000, .001, .006, 461, lambda u: 1 - u), 0, .5); return fade(wet(y, 'far', .8, .5), .002, .7)
@sound('a_buoy', .28, .7)
def _(): y = zeros(6.); [add(y, modes(3.2, [392, 787, 1083, 1571, 2210], [2.6, 1.9, 1.2, .7, .4], [1, .6, .5, .3, .15], 470 + k), at, v) for k, (at, v) in enumerate(((0, 1.), (1.7, .55)))]; return fade(lp(wet(y, 'far', .7, .3), 2200), .002, 1.2)
@sound('a_pew', .26, .7)
def _(): y = zeros(.9); add(y, creak(.6, 481, 26, 11, 1.25), 0, .8); add(y, modes(.2, [160, 350], [.1, .06], [1, .4], 482), .47, .5); return fade(wet(y, 'hall', .7, 2.2), .02, .8)


# ------------------------------------------------------------------ the endings
@sound('horn', .42, .6, rate=16000)
def _():
    """A ship's horn from across the water: one low note, rough with air, that sinks when the valve shuts; and the hills giving it back."""
    n = int(3.4 * SR); x = np.arange(n) / SR; y = np.zeros(n); shut = np.maximum(0, (x - x[-1] + .25) / .25)
    for k, (hz, v) in enumerate(((130, 1.), (130.8, .8))):
        turns = np.cumsum(hz * (1 - .05 * np.exp(-x / .1) - .05 * shut) * (1 + .004 * wander(n, 601 + k, 9, -1, 1))) / SR
        y += v * sum(np.sin(TAU * h * turns + 1.7 * h * h) / h ** .4 for h in range(1, 30))
    y = unit(y); y += .4 * unit(bp(rng(603).normal(size=n), 250, 3000)) * (1 + .27 * y)
    y *= np.minimum(1, x / .12) * np.minimum(1, (x[-1] - x) / .2) * (1 + .1 * wander(n, 604, 14, -1, 1))
    return fade(lp(wet(y, 'far', .3, 3.2), 2000), .01, 1.8)

@sound('strike', .34, .2)
def _():
    """A pen drawn once through a line: the nib is put down, and the paper's tooth goes by. The scene draws it in 0.7 seconds."""
    y = zeros(1.15); f = .7; n = int(f * SR); press = np.sin(np.pi * np.arange(n) / n) ** .6
    tooth = unit(grains(f, 1500, 1300, 6000, .001, .004, 611, lambda u: np.sin(np.pi * u), 1.5))
    drag = unit(bp(rng(613).normal(size=n), 1300, 6000) * np.abs(lp(rng(614).normal(size=n), 60)))
    add(y, (tooth + .7 * drag) * press, .04); add(y, modes(.06, [310, 720, 1650], [.03, .02, .01], [1, .6, .3], 612), .02, 1.5)
    return fade(y, .002, .2)

@sound('ship', -34, .3, True, 24000)
def _():
    """On the deck of a ferry: the diesel comes up through the plates, and now and then the water slaps past below. No hiss in it, or it is wind."""
    n = 12 * SR; y = engine(n, 24, 621, .6, .12) + .6 * engine(n, 36, 622, .4, .1); w = np.zeros(n)
    y = unit(np.fft.irfft(np.fft.rfft(y) / (1 + (np.fft.rfftfreq(n, 1 / SR) / 500) ** 2), n)); y += .15 * unit(cnoise(n, 627, band(500, 2200, -.4)) * np.maximum(0, y) ** 2)
    for k in range(9):
        r = rng(630 + k); m = int(r.uniform(.7, 1.6) * SR); ring_add(w, bp(r.normal(size=m), 260, 1500) * np.sin(np.pi * (np.arange(m) / m) ** .5) ** 2, r.uniform(0, 12), r.uniform(.4, 1))
    return y + .12 * unit(w)


# ------------------------------------------------------------------ music: as little as possible
def note(m): return 440 * 2 ** ((m - 69) / 12)

def bowed(n, hz, seed, slow=.12, air=.25):
    """A string that is barely touched: the tone comes and goes, and never sits quite still."""
    y = np.zeros(n)
    for h in range(1, 7): y += whistle(n, seed + h, hz * h * (1 + .0016 * wander(n, seed + 40 + h, .5, -1, 1)), .5 + .25 * h) * wander(n, seed + 20 + h, slow * h ** .5, .05, 1.) / h ** 1.35
    return unit(y + air * whistle(n, seed + 60, np.full(n, hz * 3.), hz * .5))

def felt(hz, sec, seed):
    """A piano with the lid shut, played very softly in the next room."""
    r = rng(seed); hs = np.arange(1, 9); f = hz * hs * np.sqrt(1 + .0004 * hs ** 2); y = modes(sec, np.r_[f, f * 1.0007], np.r_[sec / hs ** .55, sec * .8 / hs ** .55], np.r_[np.exp(-.75 * (hs - 1)), .6 * np.exp(-.75 * (hs - 1))], seed)
    n = int(.05 * SR); add(y, lp(r.normal(size=n), 380) * env(n, .003, .04), 0, .22); return fade(y * np.minimum(1, np.arange(len(y)) / SR / .008), .001, .3)

def piece(sec, drones, notes, mix=.8, seed=0):
    n = int(sec * SR); y = np.zeros(n)
    for k, (m, v) in enumerate(drones): y += v * bowed(n, note(m), seed + 100 * k)
    for k, (at, m, v) in enumerate(notes): ring_add(y, felt(note(m), 6., seed + 7 * k + 1), at, v * 5)
    return wet_loop(y, 'hall', mix)

@sound('m_road', -39, .8, True, 24000)
def _(): return piece(46, [(38, 1.), (45, .5), (57, .16)], [(3, 62, .5), (5.6, 65, .42), (13, 57, .5), (15.4, 64, .34), (24, 62, .46), (26.6, 69, .3), (35, 58, .46), (37.5, 57, .4)], seed=5000)
@sound('m_tense', -46, .9, True, 24000)
def _():
    """Hardly music. Two low strings a quarter tone apart, and a bow on the edge of something metal."""
    n = 34 * SR; y = bowed(n, note(33), 6000, .1) + .8 * bowed(n, note(33.5), 6100, .1)
    for k, m in enumerate((74.3, 75.1, 81.6)): y += .10 * whistle(n, 6200 + k, np.full(n, note(m)) * (1 + .003 * wander(n, 6210 + k, .3, -1, 1)), 1.5) * wander(n, 6220 + k, .13, 0, 1., 3.)
    return wet_loop(y, 'hall', .9)
@sound('m_warm', -39, .7, True, 24000)
def _(): return piece(44, [(41, .7), (48, .6), (57, .3), (60, .2)], [(2, 65, .5), (4.4, 69, .4), (6.8, 72, .36), (15, 64, .46), (17.4, 67, .4), (25, 62, .46), (27.4, 65, .4), (29.8, 69, .34), (36, 60, .46), (38.4, 64, .34)], seed=7000)
@sound('m_still', -47, .9, True, 24000)
def _(): n = 32 * SR; return wet_loop(bowed(n, note(69), 8000, .08, .1) + .5 * bowed(n, note(76.06), 8100, .08, .1) + .35 * bowed(n, note(45), 8200, .08), 'hall', 1.1)
@sound('m_arrival', -35, .8, True, 24000)
def _(): return piece(46, [(38, .9), (45, .7), (54, .4), (62, .3)], [(2, 62, .5), (5, 66, .46), (8, 69, .46), (11, 74, .4), (20, 61, .46), (23, 64, .42), (26, 69, .42), (34, 59, .46), (37, 62, .42), (40, 66, .4)], seed=9000)


def loud(x):
    """How loud a loop is to an ear: the very low and very high counts less."""
    f = np.fft.rfftfreq(len(x), 1 / SR); a = (12194 ** 2 * f ** 4) / ((f ** 2 + 20.6 ** 2) * np.sqrt((f ** 2 + 107.7 ** 2) * (f ** 2 + 737.9 ** 2)) * (f ** 2 + 12194 ** 2)) * 1.2589
    return rms(np.fft.irfft(np.fft.rfft(x) * np.sqrt(a), len(x)))   # halfway between flat and A


def render(name):
    s = SOUNDS[name]; x = np.nan_to_num(np.asarray(s['fn'](), float))
    if s['loop']: x -= x.mean()
    gain = db(s['level']) / loud(x) * np.abs(x).max() if s['loop'] else s['level']
    if s['rate'] != SR: x = resample(x, int(len(x) * s['rate'] / SR))
    write_adpcm(os.path.join(OUT, name + '.wav'), norm(x, .95), s['rate'])
    return name, len(x) / s['rate'], round(float(gain / .95), 4), s['wide']


def main():
    os.makedirs(OUT, exist_ok=True); names = sys.argv[1:] or list(SOUNDS); path = os.path.join(OUT, 'index.json')
    unknown = [n for n in names if n not in SOUNDS]
    if unknown: sys.exit('No such sound: ' + ', '.join(unknown))
    old = json.load(open(path)) if os.path.exists(path) else {}; index = dict(old) if sys.argv[1:] else {}
    with multiprocessing.Pool() as pool:
        for name, sec, gain, wide in pool.imap_unordered(render, names):
            index[name] = dict(gain=gain, wide=wide); print(f"{name:12s} {sec:6.2f} s  gain {gain:.3f}{'  TOO LOUD' if gain > 1.06 else ''}", flush=True)
    index = {**{k: index[k] for k in SOUNDS if k in index}, **{k: v for k, v in old.items() if k not in SOUNDS and os.path.exists(os.path.join(OUT, k + '.wav'))}} # the ones that are not made here stay
    with open(path, 'w', newline='\n') as f: json.dump(index, f, indent=0); f.write('\n')
    print(f"{len(index)} sounds, {sum(os.path.getsize(os.path.join(OUT, k + '.wav')) for k in index) / 1e6:.1f} MB")


if __name__ == '__main__': main()
