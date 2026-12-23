"""Poles and wires. X runs along the line, crossarms lie along Y. Wires hang between insulators at y = -1.05, -.45, .45, 1.05, z = 9.72 m.
SM_Pole_A, _B (with transformer), _C (leaning, guy wire), _Snapped; SM_Wires_30, _40 (origin in the middle of the span, on the ground), SM_Wires_Iced, SM_Wires_Down; SM_Lamp_Road (9 m, arm over -Y, slot `lamp` glows), SM_Lamp_Town (4.2 m), SM_Lamp_Fallen"""
from land import *
YS = (-1.05, -.45, .45, 1.05); ZW = 9.72


def insulator(q, y, x=0, z=9.52): tube(q, [(x, y, z), (x, y, z + .10)], .012, 'galv', 5, 0, False, 1, .4); tube(q, [(x, y, z + h) for h in (.06, .10, .105, .15, .155, .20, .22)], [.030, .052, .034, .046, .030, .034, .012], 'white', 9, .012)


def arm(q, z=9.45, x=.13):
    bar(q, (x, -1.22, z), (x, 1.22, z), .09, .115, 'wood', snow=.06, seed=3); [insulator(q, y, x, z + .06) for y in YS]
    for s in (-1, 1): bar(q, (x - .05, s * .55, z - .04), (x - .05, s * .04, z - .55), .035, .006, 'galv', (1, 0, 0), edge=.001, rust=.4)


def trunk(q, h, seed, z0=-.4, r0=.155, r1=.105): z = np.linspace(z0, h, 12); P = np.stack([.05 * noise(z, 0, 0, .18, seed), .05 * noise(z, 9, 0, .18, seed), z], -1); r = r0 + (r1 - r0) * z / 10.5; tube(q, P, r, 'wood', 14, 0, True, .62, 0, .7, 1); return P, r


def foot(p, r=.2, h=.28, seed=1): X, Y = patch(-.9, 1.8, -.9, .9, .09); d = np.maximum(0, np.hypot(np.where(X > 0, X * .5, X), Y) - r); sheet(p, X, Y, h * np.exp(-(d / .42) ** 1.6) * (1 + .3 * noise(X, Y, 0, 1.6, seed)) - .035)


def pole(n, kind):
    p = Piece(n); q = Piece('q'); trunk(q, 10.4, len(n)); arm(q); bar(q, (-.16, 0, 2.2), (-.16, 0, 2.6), .14, .012, 'galv', (1, 0, 0), edge=.002, rust=.2)
    tube(q, [(.0, .15, 0), (0, .145, 3), (.0, .12, 9.3)], .014, 'galv', 5, 0, False, 1, .5)
    if kind == 'B':
        tube(q, [(-.12, -.42, 7.55), (-.12, -.42, 7.57), (-.12, -.42, 8.42), (-.12, -.42, 8.46), (-.12, -.42, 8.52)], [.20, .235, .235, .245, .12], 'galv', 18, .05, True, 1, .25, .9); [tube(q, [(-.12, -.42 + d, 8.46), (-.12, -.42 + d, 8.74)], [.035, .022], 'white', 8, .02) for d in (-.09, .09)]; [bar(q, (0, 0, z), (-.1, -.25, z), .05, .05, 'galv', rust=.5) for z in (7.75, 8.25)]
        for d, y in ((-.09, -1.05), (.09, -.45)): t = np.linspace(0, 1, 8); P = np.array([-.12, -.42 + d, 8.74]) + (np.array([.13, y, ZW]) - (-.12, -.42 + d, 8.74)) * t[:, None]; P[:, 0] -= .22 * np.sin(np.pi * t); tube(q, P, .008, 'rubber', 4, .01, False)
        t = np.linspace(0, 1, 10)[:, None]; tube(q, np.array([0, .16, 7.2]) + t * (0, .35, -.0) + np.sin(t * 9) * (0, .0, .12), .01, 'rubber', 4)
    if kind == 'C': q.move(turn('y', 9) @ turn('x', 4)); t = np.linspace(0, 1, 3)[:, None]; tube(p, np.array([1.3, .55, 8.4]) * (1 - t) + np.array([-4.2, -.3, -.1]) * t, .009, 'galv', 4, .012, False, 1, .3)
    p.join(q); foot(p); return p


def snapped(n):
    import trees
    p = Piece(n); P, r = trunk(p, 3.7, 5); trees.splinters(p, P[-1], (.2, 0, 1), .13, 34, .6, 4); q = Piece('q'); trunk(q, 6.6, 6, 0, .125, .09); a = Piece('a'); arm(a); q.join(a, shift((0, 0, -3.75))); trees.splinters(q, np.array((0, 0, 0)), (0, 0, -1), .12, 30, .5, 5); q.move(turn('y', 118)); q.move(turn('z', 12)); p.join(q, shift((.22, .04, 3.55))); foot(p)
    for i, y in enumerate((-1.0, -.4, .5)): t = np.linspace(0, 1, 16); X = 5.4 + 5 * t; Y = y + .9 * np.sin(t * 5 + i) + t * (i - 1) * 1.6; tube(p, np.stack([X, Y, .55 * (1 - t) ** 3 + .03 + .02 * np.sin(t * 20)], -1), .009, 'rubber', 4, .012, False)
    return p


def wires(n, L, sag=.95, ice=False, down=False):
    p = Piece(n); R = np.random.default_rng(int(L)); t = np.linspace(-1, 1, 26)
    for i, y in enumerate(YS):
        s = sag * R.uniform(.88, 1.12) * (1.7 if ice else 1); P = np.stack([t * L / 2 + .13, np.full(26, y), ZW - s * (1 - t * t)], -1)
        if down and i in (1, 2): u = (t + 1) / 2; P = np.stack([.13 - L / 2 + u * L * .62, y + (i - 1.5) * 2.4 * u ** 2 + .4 * np.sin(u * 7 + i) * u, np.maximum(.03 + .015 * np.sin(u * 30), ZW * (1 - np.minimum(1, u / .55)) ** 2 * 1.0)], -1)
        tube(p, P, .022 if ice else .010, 'ice' if ice else 'rubber', 6 if ice else 4, .014, False)
        if ice:
            for x in R.uniform(-.94, .94, int(L * 1.6)): z = ZW - s * (1 - x * x); l = R.uniform(.05, .30) ** 1.2; tube(p, [(x * L / 2 + .13, y, z - .01), (x * L / 2 + .15, y, z - l * .5), (x * L / 2 + .18, y, z - l)], [.013, .008, .001], 'ice', 4, 0, False)
    return p


def lamp(n, kind):
    p = Piece(n); q = Piece('q')
    if kind == 'road':
        z = np.linspace(-.1, 8.2, 8); tube(q, np.stack([z * 0, z * 0, z], -1), .095 - .004 * z, 'galv', 12, 0, True, 1, .12, .6); t = np.linspace(0, 1, 10); tube(q, np.stack([t * 0, -2.3 * t, 8.1 + .85 * np.sin(t * 1.5)], -1), .038, 'galv', 8, .03, True, 1, .1); e = np.array((0, -2.35, 8.95)); bar(q, e + (0, .12, 0), e + (0, -.62, .05), .26, .13, 'galv', snow=.09, edge=.04); bar(q, e + (0, -.12, -.07), e + (0, -.52, -.045), .19, .03, 'lamp', edge=.01); bar(q, (0, 0, .02), (0, 0, .10), .32, .32, 'galv', (1, 0, 0), rust=.4)
        bar(q, (-.09, 0, .55), (-.09, 0, .85), .10, .02, 'galv', (1, 0, 0), rust=.3)
    else:
        P = [(0, 0, z) for z in (-.1, 0, .05, .28, .32, .8, .9, 3.4, 3.45, 3.5, 3.6)]; tube(q, P, [.17, .17, .16, .13, .085, .07, .052, .045, .07, .07, .04], 'green', 14, 0, True, 1, .1, .6); tube(q, [(0, 0, z) for z in (3.60, 3.63, 3.95, 3.98)], [.10, .125, .165, .15], 'lamp', 12); tube(q, [(0, 0, z) for z in (3.98, 4.0, 4.10, 4.18, 4.24)], [.21, .215, .13, .04, .008], 'green', 14, .09); [tube(q, [(math.cos(a) * .128, math.sin(a) * .128, 3.62), (math.cos(a) * .172, math.sin(a) * .172, 3.98)], .008, 'green', 4) for a in (.4, 1.97, 3.54, 5.11)]
    if n.endswith('Fallen'):
        for i, m in enumerate(q.M):
            if m == 'lamp': q.M[i] = 'white'
        q.move(turn('x', 86)); q.move(turn('y', 90) @ shift((0, 0, 0))) if False else None; q.move((0, 4.0, .13)); p.join(q); X, Y = patch(-.8, 1.5, -5.4, 4.8, .12); sheet(p, X, Y, .20 * np.exp(-((X - .08) / np.where(X < 0, .26, .55)) ** 2) * ss(-5.3, -4.6, Y) * ss(4.8, 4.0, Y) * (1 + .5 * noise(X, Y, 0, 1, 8)) - .03)
    else: p.join(q); foot(p, .15)
    return p


BUILD = {'SM_Pole_A': lambda n: pole(n, 'A'), 'SM_Pole_B': lambda n: pole(n, 'B'), 'SM_Pole_C': lambda n: pole(n, 'C'), 'SM_Pole_Snapped': snapped, 'SM_Wires_30': lambda n: wires(n, 30), 'SM_Wires_40': lambda n: wires(n, 40, 1.4), 'SM_Wires_Iced': lambda n: wires(n, 30, ice=True), 'SM_Wires_Down': lambda n: wires(n, 30, down=True), 'SM_Lamp_Road': lambda n: lamp(n, 'road'), 'SM_Lamp_Town': lambda n: lamp(n, 'town'), 'SM_Lamp_Fallen': lambda n: lamp(n, 'road')}
