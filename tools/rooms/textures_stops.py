"""More tiling surfaces, for the rooms of the stops. python textures_stops.py <folder> [names]"""
from textures import *
def carton(f):      # 60 cm of brown cardboard
    y, x = np.mgrid[0:N, 0:N]; flute = np.sin(2 * np.pi * x / N * 110); g = noise(201, 0.5, stretch=(0.2, 3)); st = step(.7, 1.4, noise(202, .25)); s = scratches(203, 60); cr = 1 - step(0, .012, np.abs(noise(204, .5)))
    save(f, 'Carton', mix(flat([.36, .235, .125]) * (1 + .03 * flute + .07 * g + .05 * noise(205, .01))[..., None], flat([.17, .11, .06]), st * .5) * (1 + .15 * s - .18 * cr)[..., None], .5 * flute + .5 * g - 1.5 * cr, .35, .82 + .08 * st)
def shoptile(f):    # 120 cm: 4 x 4 pale shop tiles, scuffed grey where people walk
    d, i, j = grid(N, 4); r = np.random.default_rng(211); t = r.uniform(.92, 1.05, (4, 4))[i, j]; joint = 1 - step(.8, 2.4, d); dirt = step(-.1, 1.4, noise(212, .35)); wet = step(.75, 1.05, noise(213, .22)); s = scratches(214, 160); fl = step(.8, 1.1, noise(215, .008))
    c = flat([.46, .45, .40]) * (t * (1 - .16 * fl))[..., None]; c = mix(c, flat([.15, .135, .11]), np.clip(.55 * dirt + .8 * joint, 0, 1)); c = mix(c, flat([.06, .055, .05]), .35 * wet); save(f, 'Shoptile', c * (1 - .15 * s)[..., None], -2.2 * joint - .3 * s, .6, np.clip(.30 + .30 * dirt - .16 * wet + .3 * joint + .2 * s, .06, 1), 0, 1 - .4 * joint)
def gym(f):         # 240 cm of varnished maple strips, grain along u
    k = 36; r = np.random.default_rng(221); y = np.arange(N) + .5; w = N / k; i = (y // w).astype(int); d = np.minimum(y % w, w - y % w)[:, None] * np.ones((1, N)); x = np.arange(N)[None, :]; off = r.uniform(0, N / 2, k)[i][:, None]; seg = (((x + off) % N) // (N / 2)).astype(int); tone = r.uniform(.80, 1.14, (k, 2))[i[:, None], seg]
    e = (x + off) % (N / 2); ends = np.minimum(e, N / 2 - e); gap = np.maximum(1 - step(.3, 1.5, d), 1 - step(.3, 1.3, ends)); g = noise(222, .4, stretch=(.05, 14), rough=.4); wear = step(.1, 1.3, noise(223, .4)); s = scratches(224, 260); m = scratches(225, 30, length=(60, 200))
    c = flat([.40, .245, .115]) * (tone * (1 + .13 * g))[..., None]; c = mix(c, flat([.10, .065, .035]), gap * .8); c = mix(c, flat([.24, .175, .115]), wear * .4); c = mix(c, flat([.03, .03, .03]), m * .5); save(f, 'Gym', c, -1.4 * gap - .3 * s, .5, np.clip(.15 + .30 * wear + .2 * s + .05 * g, .06, 1), 0, 1 - .3 * gap)
def concrete(f):    # 240 cm of poured concrete, stained, cracked
    b = noise(231, .5); st = step(.4, 1.4, noise(232, .3)); cr = (1 - step(0, .010, np.abs(noise(233, .5, rough=1.3)))) * step(.1, .8, noise(234, .4)); pit = step(1.1, 1.4, noise(235, .012)); oil = step(.95, 1.2, noise(236, .16))
    c = flat([.23, .225, .21]) * (1 + .14 * b + .05 * noise(237, .01))[..., None]; c = mix(c, flat([.10, .095, .085]), .55 * st); c = mix(c, flat([.03, .03, .03]), np.clip(.8 * cr + .5 * pit + .45 * oil, 0, 1)); save(f, 'Concrete', c, 1.2 * noise(238, .06) + .6 * noise(239, .008) - 3 * cr - 2 * pit, .5, np.clip(.80 - .30 * oil - .1 * st, .1, 1), 0, 1 - .3 * cr)
def brick(f):       # 100 cm: 13 courses of 4 painted-over bricks; tinted by the vertex colour
    R, C = 14, 4; y, x = np.mgrid[0:N, 0:N]; h = N / R; row = (y // h).astype(int); q = (x + (row % 2) * N / C / 2) % N; w = N / C; col = (q // w).astype(int); d = np.minimum(np.minimum(y % h, h - y % h), np.minimum(q % w, w - q % w)); r = np.random.default_rng(241); t = r.uniform(.72, 1.15, (R, C))[row, col]; j = 1 - step(2.5, 6, d + 1.5 * noise(242, .02)); n = noise(243, .03)
    c = mix(flat([.62, .60, .56]) * (t * (1 + .10 * n))[..., None], flat([.34, .33, .30]), j); c = mix(c, flat([.12, .11, .10]), .45 * step(.4, 1.5, noise(244, .4))); save(f, 'Brick', c, 5 * (1 - j) + 1.0 * n + 1.2 * r.uniform(-1, 1, (R, C))[row, col], .7, .80 + .1 * j, 0, 1 - .4 * j)
def canvas(f):      # 24 cm of plain weave: cots, sacks, awnings; tinted by the vertex colour
    y, x = np.mgrid[0:N, 0:N] / N * 2 * np.pi * 64; w = np.where(np.sin(x) * np.sin(y) > 0, np.abs(np.sin(x)), np.abs(np.sin(y))); n = noise(251, .3); save(f, 'Canvas', flat([.90, .88, .82]) * (.72 + .22 * w + .08 * n + .05 * noise(252, .01))[..., None], 2 * w + .8 * noise(253, .05), .5, .93, 0, .7 + .3 * w)
ALL = [carton, shoptile, gym, concrete, brick, canvas]
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for t in ALL:
        if len(sys.argv) < 3 or t.__name__ in sys.argv[2:]: t(sys.argv[1]); print(t.__name__)
