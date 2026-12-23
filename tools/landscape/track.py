"""Railway, 10 m pieces along X, gauge 1.435 m. The top of the rails is z = .55 over the field; the middle of the track is y = 0.
SM_Track, SM_Track_Buried, SM_Track_Crossing (7 m of planks for the road that crosses along Y)"""
from land import *
PROF = np.array([(-.07, 0), (.07, 0), (.07, .012), (.012, .03), (.010, .125), (.036, .135), (.036, .165), (.030, .172), (-.030, .172), (-.036, .165), (-.036, .135), (-.010, .125), (-.012, .03), (-.07, .012)])


def rails(p, L=10, snow=0):
    for s in (-1, 1):
        y0, z0 = s * .7535, .378
        for i in range(len(PROF)):
            a, b = PROF[i], PROF[(i + 1) % len(PROF)]; g = np.array((0, (b - a)[1], -(b - a)[0])); V = np.array([[x, y0 + q[0], z0 + q[1]] for x in (-L / 2, L / 2) for q in (a, b)]); top = i in (6, 7, 8); F = np.array([(0, 2, 3), (0, 3, 1)]); F = F if np.cross(V[2] - V[0], V[3] - V[0]) @ g > 0 else F[:, ::-1]; p.add(V, F, 'galv' if i == 7 else 'rail', np.tile((snow, 1, .12 if top else 0), (4, 1)), np.tile(g, (4, 1)), np.array([(0, 0), (0, .05), (L, 0), (L, .05)]) * (1, 1))
        for x in np.arange(-L / 2 + .3, L / 2, .6): [bar(p, (x, y0 + d * .085, .385), (x, y0 + d * .085, .41), .06, .05, 'rust', (1, 0, 0)) for d in (-1, 1)]


def track(n, kind):
    p = Piece(n); L = 10; R = np.random.default_rng(3); rails(p, L, 0)
    for i, x in enumerate(np.arange(-L / 2 + .3, L / 2, .6)): a = R.normal(0, .012); bar(p, (x + a, -1.28 + R.normal(0, .03), .29), (x - a, 1.28 + R.normal(0, .03), .29), .23, .17, 'wood', edge=.012, seed=i, snow=0)
    wide = 7.2 if kind == 'cross' else 3.4; X, Y = patch(-L / 2, L / 2, -wide, wide, .11 if kind == 'cross' else .085); a = 2 * np.pi * X / L; q = lambda s, k, z=0: noise(np.cos(a) * 1.59, np.sin(a) * 1.59, Y, s, k); tie = np.exp(-(((X + L / 2) % .6 - .3) / .15) ** 4) * (np.abs(Y) < 1.3); bed = .34 * ss(2.75, 1.45, np.abs(Y) + .10 * q(1.4, 1)) - .02
    def look(kind):
        d = {'track': .30 + .5 * q(.9, 2) - .5 * (np.abs(np.abs(Y) - .75) < .12) + .8 * ss(1.5, 2.3, np.abs(Y)), 'buried': 1.0 + 0 * X, 'cross': .9 + 0 * X}[kind]; d = np.clip(d, 0, 1); stones = .035 * q(6, 3) * (1 - d)
        return d, bed + stones + .055 * d + {'track': .03 * tie * d, 'buried': (.13 + .05 * q(.7, 4)) * (1 - .8 * np.exp(-((np.abs(Y) - .66) / .10) ** 2)) + .05 * ss(2, 3, np.abs(Y)), 'cross': .10 * ss(1.5, 2.5, np.abs(Y))}[kind]
    j = ss(3.6, 4.95, np.abs(X)); (d, H), (d0, H0) = look(kind), look('track'); d = d * (1 - j) + d0 * j; H = H * (1 - j) + H0 * j; rim = ss(3.4, 2.9, np.abs(Y)); H = H * rim - .10 * (1 - rim)
    if kind == 'cross': H = np.where((np.abs(X) < 3.5) & (np.abs(Y) < 1.5), .30, H)
    H = np.maximum(H, (.52 * ss(5.6, .1, np.abs(Y) - 1.48) * ss(4.95, 3.4, np.abs(X)) - .10 * ss(3.4, 4.9, np.abs(X))) if kind == 'cross' else -9); H = np.where((kind == 'cross') & (np.abs(X) < 2.95) & (np.abs(Y) > 1.5), -.12, H + .015 * (kind == 'cross') * ss(4.6, 3.9, np.abs(X)) * ss(3.25, 3.75, np.abs(X)) * (np.abs(Y) > 1.55)) - .35 * (kind == 'cross') * ss(6.0, 7.1, np.abs(Y)); sheet(p, X, Y, H, -99, 'gravel', np.stack([ss(.25, .75, d), np.ones_like(d), d * 0], -1))
    if kind == 'cross':
        for i, y in enumerate((-1.36, -1.12, -.90, -.50, -.25, 0, .25, .50, .90, 1.12, 1.36)): bar(p, (-3.5 + R.normal(0, .02), y, .46), (3.5, y + R.normal(0, .008), .46), .225, .16, 'wood', edge=.012, seed=i + 40, rough=.01, n=6)
        for s in (-1, 1): X, Y = patch(-3.5, 3.5, 0, 5.6, .1); lane = np.minimum(*[np.abs(np.abs(X - c) - .78) for c in (-1.75, 1.75)]); wheel = ss(4.4, 2.6, Y) * (1 - ss(.10, .50, lane + .13 * noise(X, Y, 0, .8, 8) + .08 * noise(X, Y, 0, 2.6, 9))); d = np.maximum(.92 - .60 * wheel * np.clip(.8 + .5 * noise(X, Y, 0, .6, 10), .3, 1.1), np.maximum(ss(2.7, 3.4, np.abs(X)), ss(2.3, 4.0, Y + .5 * noise(X, Y, 0, .9, 11)))); c = Piece('c'); sheet(c, X, Y, .535 * ss(5.6, .1, Y) + .028 * d - .018 - .20 * ss(5.0, 5.6, Y) - .05 * ss(2.9, 3.5, np.abs(X)), -99, 'asphalt', np.stack([ss(.02, .92, d), 1 - .28 * wheel, X * 0], -1)); c.move(turn('z', 0 if s > 0 else 180)); p.join(c, shift((0, s * 1.48, 0)))
    return p


BUILD = {'SM_Track': lambda n: track(n, 'track'), 'SM_Track_Buried': lambda n: track(n, 'buried'), 'SM_Track_Crossing': lambda n: track(n, 'cross')}
