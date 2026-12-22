"""The snow in the corridor of the acted Hospital intro: what blew in or was carried in, trodden by the beds and boots that went out,
the heap under the broken window, and the wet marks of bare feet.
    python intro_snow.py look             pictures from the intro's two cameras
    python export.py intro_snow           FBX, surfaces and room.json (writes nothing into data/scenes.json)
Then import_room.py intro_snow. x runs along the corridor, y to the right of somebody who looks along x, z up; the snow's zero is the
floor in the middle of the trail where it begins."""
import sys
import numpy as np
from kit import *

SCENE = False
ACTED = ()
LONG = 1512                    # as far as the double doors
WHEELS = (-18.0, 5.0)          # one bed after another, in the same two lines
r_ = np.random.default_rng(5)
BOOTS = [(31 + i * 66 + r_.uniform(-4, 4), (17 if i % 2 else -6) + r_.uniform(-2, 2), r_.uniform(-7, 7), 1 if i % 2 else -1) for i in range(22)] \
      + [(66 + i * 71, (22 if i % 2 else 10), r_.uniform(-9, 9), 1 if i % 2 else -1) for i in range(9)]


def noise(x, y, size, seed):
    """Smooth value noise, about -1 to 1."""
    r = np.random.default_rng(seed); T = r.uniform(-1, 1, (256, 256)); u, v = x / size + 7.3, y / size + 91.7
    i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); g = lambda p, q: T[p % 256, q % 256]
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b
step = lambda d, soft: np.clip(.5 - d / (2 * soft), 0, 1) ** 2 * (3 - 2 * np.clip(.5 - d / (2 * soft), 0, 1))        # 1 inside, 0 outside
def oval(x, y, cx, cy, a, b): return (np.hypot((x - cx) / a, (y - cy) / b) - 1) * min(a, b)
def union(*d, k=1.2):          # rounded where two shapes meet
    e = d[0]
    for f in d[1:]: h = np.clip(.5 + .5 * (f - e) / k, 0, 1); e = f * (1 - h) + e * h - k * h * (1 - h)
    return e

def boot(H, x, y, wet):
    """Boots pressed into the snow: sole and heel deep, bars between, a little rim pushed up around them."""
    for bx, by, yaw, side in BOOTS:
        m = (abs(x - bx) < 26) & (abs(y - by) < 16)
        if not m.any(): continue
        a = math.radians(yaw); u, v = x[m] - bx, y[m] - by; u, v = u * math.cos(a) + v * math.sin(a), (-u * math.sin(a) + v * math.cos(a)) * side
        sole = union(oval(u, v, 6.5, 0, 9.0, 5.6), oval(u, v, -1, .6, 7, 4.2), k=2.5); heel = oval(u, v, -11, .2, 5.0, 4.4); d = np.minimum(sole, heel)
        deep = np.where(sole < heel, .55 + .05 * u / 6, .35) + .28 * (np.sin(u * 2 * math.pi / 3.2) > .1); wet[m] = np.maximum(wet[m], step(d + .3, .5)); H[m] = H[m] * (1 - step(d, .7)) + np.minimum(H[m], deep) * step(d, .7) + .42 * np.exp(-((d - 1.5) / 1.1) ** 2) * (H[m] > .3)
    return H

def trail():
    near = np.arange(0, 270, .85); far = [near[-1]]
    while far[-1] < LONG: far.append(far[-1] + min(5.0, .85 + (far[-1] - 268) * .012))
    xs = np.concatenate([near, far[1:]]); ys = np.linspace(-58, 58, 124); x, y = np.meshgrid(xs, ys, indexing='ij')
    mid = 3.5 * noise(x, 0 * y, 170, 1); wide = 25 + 6.5 * noise(x, np.sign(y) * 40, 62, 2) + 4.5 * noise(x, np.sign(y) * 90, 19, 3) + 2.4 * noise(x, y, 7, 4) + 1.0 * noise(x, y, 3, 14)
    wide = wide * np.clip((x + 6) / 26, 0, 1) ** .5; d = abs(y - mid) - wide                          # how far outside the edge
    H = 2.3 * np.clip(-d / 7, 0, 1) ** .55 + .9 * np.exp(-((d + 6) / 4.5) ** 2) - .35 * np.clip(d, 0, 4)
    H += np.where(d < 0, .45 * noise(x, y, 15, 5) + .24 * noise(x, y, 4.6, 6) + .10 * noise(x, y, 1.9, 7), 0)
    # clods that rolled off the edge
    crumbs = noise(x, y, 5.2, 8) * .6 + noise(x, y, 2.6, 9) * .6 - .50 - np.clip(d, 0, 40) * .021; H = np.where(d > .5, np.maximum(H, np.clip(crumbs, -.5, 1) * 3.2), H)
    wet = np.zeros_like(H)
    for w in WHEELS:                     # the wheels went over it again and again: hard, narrow, shiny
        e = abs(y - w - 1.1 * noise(x, 0 * y, 120, 10)) - 1.5; k = step(e, .6); wet = np.maximum(wet, step(e + .3, .4)); H = H * (1 - k) + np.minimum(H, .5 + .06 * noise(x, y, 6, 11)) * k + .35 * np.exp(-((e - 1.2) / .9) ** 2) * (H > .4)
    H = boot(H, x, y, wet); H[0] = H[-1] = -.3; H[:, 0] = H[:, -1] = -.3
    grid('Trail', xs, ys, H, wet=wet); return H

def grid(name, xs, ys, H, mat='Snow', tint=(1, 1, 1), low=-.12, wet=None):
    """Only what is above the floor, or touches it."""
    m = Model(name); nx, ny = H.shape; up = H > low; keep = up[:-1, :-1] | up[1:, :-1] | up[1:, 1:] | up[:-1, 1:]; no = -np.ones((nx, ny), int); use = np.zeros((nx, ny), bool)
    for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)): use[a:nx - 1 + a, b:ny - 1 + b] |= keep
    I, J = np.nonzero(use); no[I, J] = np.arange(len(I)); s = SIZE.get(mat, 100); V = [(float(xs[i]), float(ys[j]), float(max(H[i, j], -.6))) for i, j in zip(I, J)]
    trod = np.zeros(keep.shape, int) if wet is None else np.rint((wet[:-1, :-1] + wet[1:, 1:]) * 2.5).astype(int)
    for k in range(6):      # trodden snow is ice: darker, and more so in the middle of a print
        part, t = keep & (trod == k), tuple(a * (1 + (b - 1) * k / 5) for a, b in zip(tint, (.62, .68, .76)))
        F, U = [], []
        for i, j in zip(*np.nonzero(part)): q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); F.append([int(no[p]) for p in q]); U.append([(float(xs[a]) / s, float(ys[b]) / s) for a, b in q])
        if F: m.add(V, F, mat, t, uv=U, smooth=True)
    bmesh.ops.remove_doubles(m.bm, verts=m.bm.verts[:], dist=.001); bmesh.ops.delete(m.bm, geom=[v for v in m.bm.verts if not v.link_faces], context='VERTS'); return m

def heap():
    """Under the broken window: y 0 is the wall, the snow lies on the side of -y. It came in gusts, so it lies in soft tongues."""
    xs, ys = np.arange(-135, 136, 1.7), np.arange(-112, 1.8, 1.7); x, y = np.meshgrid(xs, ys, indexing='ij'); q = -y
    reach = 66 + 24 * noise(x, 0 * y, 46, 21) + 10 * noise(x, y, 15, 22) + 3 * noise(x, y, 5, 23); reach = reach * np.exp(-(x / 88) ** 4); d = q - reach
    H = 33 * np.clip(1 - q / np.maximum(reach, 1), 0, 1) ** 1.2 * (np.exp(-((x + 20) / 42) ** 2) + .55 * np.exp(-((x - 40) / 34) ** 2)) + 2.6 * np.clip(-d / 9, 0, 1) ** .6 - .35 * np.clip(d, 0, 4)
    H += np.where(d < 0, (4.2 * noise(x, y, 24, 24) + 1.5 * noise(x, y, 9, 25) + .3 * noise(x, y, 3.4, 26)) * np.clip(H / 9, 0, 1), 0)
    crumbs = noise(x, y, 7, 27) * .6 + noise(x, y, 3.6, 28) * .6 - .52 - np.clip(d, 0, 60) * .016; H = np.where(d > 1, np.maximum(H, np.clip(crumbs, -.5, 1) * 5), H)
    grid('Heap', xs, ys, H)

def bare(name, side):
    """The wet mark of a bare foot, a left one with side 1, toes towards x: water that stands on the lino, thicker at its edge."""
    xs, ys = np.arange(-15, 16, .42), np.arange(-8, 8.1, .42); x, y = np.meshgrid(xs, ys, indexing='ij'); y = y * side
    # heel, the outer edge, the ball, and five toes; the big toe is on the inner side, +y for a left foot
    d = union(oval(x, y, -9.2, -.4, 3.6, 3.0), oval(x, y, -2.5, -1.7, 7.4, 2.4), oval(x, y, 4.0, -.2, 3.9, 4.3), k=3)
    toes = [oval(x, y, *t) for t in ((10.9, 2.6, 2.0, 1.6), (11.3, -.1, 1.35, 1.0), (10.5, -2.0, 1.2, .9), (9.3, -3.6, 1.1, .85), (7.8, -4.9, 1.0, .8))]
    d = np.minimum(d, np.min(toes, 0)) + .28 * noise(x, y, 2.6, 31) + .16 * noise(x, y, 1.1, 32); H = .16 * np.clip(-d / .7, 0, 1) ** .5 + .05 * np.exp(-((d + .7) / .5) ** 2) - .3 * np.clip(d, 0, 1)
    grid(name, xs, ys, H, 'Enamel', (.075, .095, .095), low=-.04)

GLOW = {}
def build():
    trail(); heap(); bare('Bare_L', 1); bare('Bare_R', -1)
    place('Trail', (0, 0, 0)); place('Heap', (456, 128, 0))
    for i in range(9): place('Bare_R' if i % 2 else 'Bare_L', (-106 + i * 46, (70 if i % 2 else 53) - i * .8, .1), 180 + (6 if i % 2 else -7))

if __name__ == '__main__' and sys.argv[1:2] == ['look']:
    bpy.ops.wm.read_factory_settings(use_empty=True); build(); f = Model('Ground'); f.box((-300, -112, -3), (1600, 128, 0), 'Plain', (.13, .15, .14)); f.box((-300, 128, 0), (1600, 131, 280), 'Plain', (.3, .32, .28)); f.box((-300, -115, 0), (1600, -112, 280), 'Plain', (.3, .32, .28)); place('Ground', (0, 0, 0)); print(assemble())
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .13, .18, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .12
    lamp((286, 8, 262), 40, (.85, 1, .92), 30); lamp((946, 8, 262), 60, (.85, 1, .92), 30); lamp((456, 300, 240), 0, (.5, .65, 1), 20)
    out = WORK + 'intro_snow_%s.jpg'
    shot(out % 'low', (-20, 2, 43), (900, 2, 44), 74, samples=24, exposure=1)
    shot(out % 'down', (-25, 17, 129), (109, 35, 0), 58, samples=24, exposure=1)
    shot(out % 'heap', (260, 10, 120), (456, 90, 10), 60, samples=24, exposure=1)
