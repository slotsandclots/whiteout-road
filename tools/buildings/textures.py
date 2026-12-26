"""Paints the outside surfaces of our buildings, seamless: colour, normal and occlusion/roughness/metal.
Usage: python textures.py <folder> [names]   Uses the painting tools of tools/rooms/textures.py."""
import sys, os, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
_s = importlib.util.spec_from_file_location('room_textures', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rooms', 'textures.py'))
_t = importlib.util.module_from_spec(_s); _s.loader.exec_module(_t)
noise, step, mix, flat, save, scratches, N = _t.noise, _t.step, _t.mix, _t.flat, _t.save, _t.scratches, _t.N

def clap(f):        # 160 cm of old house paint on boards, grain along u; pale, tinted by the vertex colour
    g = noise(301, .5, stretch=(.05, 26), rough=.4); n = noise(302, .09, stretch=(2.6, .5), rough=1.1) + .30 * g + .22 * noise(303, .015); chip = step(1.10, 1.24, n); rim = step(.92, 1.12, n) - chip
    run = step(.2, 1.4, noise(304, .4, stretch=(.6, 2))); split = step(1.0, 1.35, noise(305, .3, stretch=(.08, 18), rough=.4)); bare = flat([.30, .27, .24]) * (1 + .30 * g)[..., None]
    c = flat([.80, .79, .75]) * (1 + .05 * g + .05 * noise(306, .4))[..., None]; c = mix(c, flat([.50, .46, .38]), run * .35); c = c * (1 - .20 * np.clip(rim, 0, 1))[..., None]; c = mix(c, bare, chip); c = mix(c, flat([.07, .06, .05]), split * .6)
    save(f, 'Clap', c, .8 * g - 2.4 * chip + .8 * np.clip(rim, 0, 1) - 2.2 * split, .55, .58 + .25 * chip + .08 * run)
def bricks(f):      # 160 cm: 24 courses of 8 bricks, running bond, sooty; tinted by the vertex colour
    r = np.random.default_rng(311); rows, cols = 24, 8; y, x = np.mgrid[0:N, 0:N] + .5; h, w = N / rows, N / cols; j = (y // h).astype(int); xs = (x + (j % 2) * w / 2) % N; i = (xs // w).astype(int)
    wob = 1.5 * noise(312, .02); d = np.minimum(np.minimum(xs % w, w - xs % w), np.minimum(y % h, h - y % h)) + wob; joint = 1 - step(2.2, 5.0, d); t = r.uniform(-1, 1, (rows, cols))[j, i]; t2 = r.uniform(0, 1, (rows, cols))[j, i]
    c = mix(flat([.25, .085, .055]), flat([.33, .15, .10]), np.clip(.5 + .5 * t, 0, 1)); c = mix(c, flat([.10, .055, .05]), (t2 > .88) * .7); c = c * (1 + .16 * noise(313, .02) + .10 * noise(314, .3))[..., None]
    c = mix(c, flat([.30, .28, .25]) * (1 + .2 * noise(315, .01))[..., None], joint); soot = step(.1, 1.5, noise(316, .5, stretch=(3, .7))); c = mix(c, flat([.05, .045, .045]), soot * .45); salt = step(.9, 1.5, noise(317, .2)); c = mix(c, flat([.48, .45, .42]), salt * .3)
    save(f, 'Bricks', np.clip(2.9 * c, 0, 1), 5 * step(1, 7, d) + 1.2 * t * (d > 4) + 1.2 * noise(318, .012), .8, .86 + .06 * joint, 0, 1 - .45 * joint)
def corrugate(f):   # 160 cm of painted wall sheet, a rib every 20 cm, upright, rusty at the bottom of the runs; tinted
    x = (np.arange(N) + .5) / N * 8 % 1; rib = step(.10, .22, x) - step(.42, .54, x); rib = np.ones((N, 1)) * rib[None, :]; run = step(.5, 1.5, noise(321, .5, stretch=(12, .5))); rust = step(1.05, 1.5, noise(322, .12, stretch=(3, .7)) + .3 * noise(323, .02))
    y = np.arange(N); seam = np.exp(-((y - 20) / 2.0) ** 2)[:, None] * np.ones((1, N)); c = flat([.68, .68, .66]) * (1 + .06 * noise(324, .3) - .10 * (1 - rib))[..., None]; c = mix(c, flat([.33, .24, .15]), run * .35); c = mix(c, flat([.20, .075, .03]) * (1 + .3 * noise(325, .015))[..., None], rust * .85); c = c * (1 - .5 * seam)[..., None]
    save(f, 'Corrugate', c, 14 * rib - 3 * seam + .8 * noise(326, .15) - 1.2 * rust, .7, .42 + .12 * run + .4 * rust, 0, 1 - .2 * (1 - rib))
def asphalt(f):     # 180 cm of roof shingles, 12 courses, dark grit
    r = np.random.default_rng(331); y, x = np.mgrid[0:N, 0:N] + .5; rows = 12; h = N / rows; j = (y // h).astype(int); w = N / 6; o = r.uniform(0, w, rows)[j]; xs = (x + o) % N; i = (xs // w).astype(int); inrow = (y / h) % 1; slot = np.exp(-(np.minimum(xs % w, w - xs % w) / 2.5) ** 2) * (inrow > .1); t = r.uniform(-1, 1, (rows, 6))[j, i]
    grit = noise(332, .004, rough=.3); edge = step(.93, 1, inrow); c = flat([.075, .072, .072]) * (1 + .22 * t + .35 * grit + .15 * noise(333, .3))[..., None]; c = mix(c, flat([.012, .012, .012]), np.clip(slot * .8 + edge * .8, 0, 1))
    save(f, 'Asphalt', c, 5 * inrow * (1 - edge) - 4 * slot + 1.0 * grit, .7, .92)
# Cast and Bricks are painted pale (2 and 2.9 times) and bkit.py darkens them again (PALE): the colours of the corners can't go over 1 in Unreal
def cast(f):        # 240 cm of outdoor concrete: form lines, water stains, pits
    r = np.random.default_rng(341); y, x = np.mgrid[0:N, 0:N]; run = step(.1, 1.4, noise(342, .5, stretch=(9, .5))); pit = step(1.15, 1.35, noise(343, .008)); cr = np.abs(noise(344, .4, rough=1.4)); crack = (1 - step(0, .008, cr)) * step(.4, 1, noise(345, .4)); big = noise(346, .4)
    c = flat([.33, .325, .31]) * (1 + .12 * big + .06 * noise(347, .01))[..., None]; c = mix(c, flat([.12, .115, .11]), run * .45); c = mix(c, flat([.06, .06, .06]), np.clip(pit * .5 + crack * .8, 0, 1))
    save(f, 'Cast', np.clip(2 * c, 0, 1), 1.6 * noise(348, .06) + .5 * noise(349, .008) - 2 * pit - 3 * crack, .6, .86)
def bark(f):        # 200 cm of peeled, weathered log, grain along u
    g = noise(351, .5, stretch=(.05, 18), rough=.5); split = step(.8, 1.15, noise(352, .4, stretch=(.06, 9), rough=.5)); knot = step(1.35, 1.6, noise(353, .035)); big = noise(354, .4, stretch=(.6, 1.5))
    c = mix(flat([.17, .105, .06]), flat([.27, .19, .125]), np.clip(.5 + .4 * g + .25 * big, 0, 1)); c = mix(c, flat([.22, .205, .19]), step(.2, 1.3, noise(355, .3)) * .55); c = mix(c, flat([.03, .022, .017]), np.clip(split * .85 + knot * .6, 0, 1))
    save(f, 'Bark', c, 1.4 * g - 6 * split + 2 * big - knot, .7, .80 + .08 * split, 0, 1 - .5 * split)
def ice(f):         # 60 cm of cloudy ice
    c = flat([.55, .66, .74]) * (1 + .12 * noise(361, .1))[..., None]; save(f, 'Ice', c, 3 * noise(362, .08) + noise(363, .02), .6, .14 + .05 * noise(364, .1))
def rust(f):        # 80 cm of old machine paint gone to rust in places; tinted
    n = noise(371, .22, rough=1.5) + .22 * noise(372, .02); r_ = step(1.16, 1.42, n); halo = step(.75, 1.3, n) - r_; run = step(.5, 1.5, noise(373, .4, stretch=(8, .5))); s = scratches(374, 80)
    c = flat([.72, .72, .70]) * (1 + .05 * noise(375, .3))[..., None]; c = mix(c, flat([.40, .26, .15]), np.clip(run * .4 + halo * .3, 0, 1)); c = mix(c, flat([.21, .085, .035]) * (1 + .35 * noise(376, .02))[..., None], r_); save(f, 'Rust', c * (1 - .25 * s)[..., None], -1.5 * r_ + 1.2 * noise(377, .012) * r_ - .5 * s, .6, .40 + .45 * r_ + .1 * run)
def drift(f):       # 260 cm of windblown snow: long soft ripples, fine grain
    h = 9 * noise(381, .35, stretch=(1.4, .9)) + 1.7 * noise(382, .09, stretch=(1.5, .9)) + .8 * noise(383, .008); save(f, 'Drift', flat([.80, .835, .88]) * (1 + .03 * noise(384, .2))[..., None], h, .6, .70 + .08 * noise(385, .01))

ALL = [clap, bricks, corrugate, asphalt, cast, bark, ice, rust, drift]
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for t in ALL:
        if len(sys.argv) < 3 or t.__name__ in sys.argv[2:]: t(sys.argv[1]); print(t.__name__)
