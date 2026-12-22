"""Single things for the acted intros of the Hospital and the Funeral, modelled instead of put together from boxes:
the blanket over Sam's knees, the drip bag, Irene's tray, Vivian's case, broken rafters and planks.
    python intro_props.py look            a picture of all of them
    python export.py intro_props          FBX, surfaces and room.json (writes nothing into data/scenes.json)
Then import_room.py intro_props, as for a room. The intros name the models: "shape": "model", "mesh": "/Game/Own/Intro_props/SM_...".
Every model faces x and stands on, or hangs from, its own zero; y is to the right of somebody who faces x."""
import sys
import numpy as np
from kit import *

SCENE = False       # not a place of its own
ACTED = ()


# ---------------------------------------------------------------- cloth
def blanket(seed=4):
    """A wool blanket laid over somebody in a wheelchair: 118 cm from the waist down over the knees, 112 cm across, hanging at the
    sides. Points on springs that fall on a plain copy of legs and chair."""
    rng = np.random.default_rng(seed); step = 2.4; nx, ny = 50, 47
    u, v = np.meshgrid(np.arange(nx) * step, (np.arange(ny) - (ny - 1) / 2) * step, indexing='ij')
    X = np.stack([4 + u, v * .97, 78 + 0 * u + rng.normal(0, .25, u.shape)], -1); X[..., 2] += 1.2 * np.sin(u / 9 + v / 13)
    V = np.zeros_like(X); pin = np.zeros((nx, ny), bool); pin[0, abs(v[0]) < 20] = True
    home = X.copy(); home[0, :, 2] = 73 - .012 * v[0] ** 2; home[0, :, 0] = 7 - .010 * v[0] ** 2; X[pin] = home[pin]
    # legs, lap and chair as rounded bars: from, to, thickness
    bars = [((-4, s * 11, 60), (68, s * 14, 61), 8.6) for s in (-1, 1)] + [((69, s * 14, 60), (46, s * 12, 12), 7) for s in (-1, 1)] + [((0, -10, 62), (0, 10, 62), 11)]
    bars += [((-20, s * 26, 67), (20, s * 26, 67), 2.6) for s in (-1, 1)] + [((-22, s * 27, z), (14, s * 27, z), 4) for s in (-1, 1) for z in (52, 40, 26)]
    pairs = []
    for di, dj in ((1, 0), (0, 1), (1, 1), (1, -1), (2, 0), (0, 2)):
        for k in range(2 * max(di, 1)):
            i, j = np.meshgrid(np.arange(nx - di), np.arange(max(0, -dj), ny - max(0, dj)), indexing='ij'); m = ((i // max(di, 1) if di else j // max(dj, 1)) % 2 == k % 2) & ((k < 2) or False)
            if k > 1: continue
            pairs.append((i[m], j[m], i[m] + di, j[m] + dj, step * math.hypot(di, dj), (1, 1, .55, .55, .16, .16)[[(1, 0), (0, 1), (1, 1), (1, -1), (2, 0), (0, 2)].index((di, dj))]))
    dt = 1 / 60
    for t in range(170):
        V[..., 2] -= 981 * dt; V *= .94; old = X.copy(); X = X + V * dt
        for _ in range(26):
            for a, b, c, d, rest, stiff in pairs:
                e = X[c, d] - X[a, b]; l = np.linalg.norm(e, axis=-1, keepdims=True) + 1e-9; q = e * (1 - rest / l) * .5 * stiff; np.add.at(X, (a, b), q); np.add.at(X, (c, d), -q)
            for a, b, r in bars:
                a, b = np.array(a, float), np.array(b, float); s = np.clip(((X - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[..., None]; n = X - (a + s * (b - a)); l = np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; X = np.where(l < r + .8, X + n * ((r + .8 - l) / l), X)
            X[..., 2] = np.maximum(X[..., 2], 3); X[pin] = home[pin]
        rests = np.zeros((nx, ny, 1), bool)
        for a, b, r in bars:
            a, b = np.array(a, float), np.array(b, float); s = np.clip(((X - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[..., None]; rests |= np.linalg.norm(X - (a + s * (b - a)), axis=-1, keepdims=True) < r + 1
        X = np.where(rests, old + (X - old) * .35, X)      # wool does not slide on wool
        V = (X - old) / dt; V[pin] = 0
    for _ in range(3): Y = np.pad(X, ((1, 1), (1, 1), (0, 0)), mode='edge'); X = .5 * X + .125 * (Y[2:, 1:-1] + Y[:-2, 1:-1] + Y[1:-1, 2:] + Y[1:-1, :-2])
    m = Model('Blanket'); N = np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    red, dark = (.27, .017, .020), (.10, .009, .012)
    idx = lambda i, j: i * ny + j
    for side in (.55, -.55):
        P = (X + N * side).reshape(-1, 3)
        for part in (0, 1):     # two darker bands near each end, as on hospital blankets
            band = lambda i: part == int(i in (4, 5, 7, nx - 9, nx - 8, nx - 6))
            F, U = [], []
            for i in range(nx - 1):
                if not band(i): continue
                for j in range(ny - 1): F.append([idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)]); U.append([(a * step / 30, b * step / 30) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
            m.add([tuple(p) for p in P], F, 'Wool', dark if part else red, uv=U, smooth=True)
    rim = [(i, 0) for i in range(nx)] + [(nx - 1, j) for j in range(1, ny)] + [(i, ny - 1) for i in range(nx - 2, -1, -1)] + [(0, j) for j in range(ny - 2, 0, -1)]
    m.tube([tuple(X[i, j]) for i, j in rim], .75, 'Wool', (.20, .014, .016), seg=6, closed=True)
    m.bm.verts.ensure_lookup_table(); bmesh.ops.delete(m.bm, geom=[w for w in m.bm.verts if not w.link_faces], context='VERTS')
    return X


# ---------------------------------------------------------------- broken wood
def snow_on(m, a, b, wide, top, seed, deep=3.4):
    """Snow that stayed on top of a beam along y, in patches."""
    r = np.random.default_rng(seed); w = [r.uniform(0, 6.28) for _ in range(4)]
    def f(u, v):
        y = a + (b - a) * u; x = (v - .5) * wide; k = .55 + .5 * math.sin(y / 17 + w[0]) + .35 * math.sin(y / 7.3 + w[1] + x / 5); edge = math.sin(math.pi * v) ** .5 * min(1, 12 * u, 12 * (1 - u))
        return (x, y, top - .8 + max(0, deep * k * edge + .4 * math.sin(x * 1.3 + y * .7)))
    m.sheet(f, int(abs(b - a) / 2) + 2, 12, 'Snow')
def beam(name, long, wide, high, ends, seed, tint=(1, .88, .78), snow=True, core=(.40, .26, .145)):
    """An old rafter along y, its middle at zero. ends: how it stops at -y and +y, 0 sawn, otherwise how long the splinters are."""
    m = Model(name); r = np.random.default_rng(seed); a, b = -long / 2 + ends[0], long / 2 - ends[1]
    # worn, slightly crooked sides
    n = max(3, int((b - a) / 14)); ring = lambda t: [(sx * (wide / 2 - c), sz * (high / 2 - c2)) for sx, sz, c, c2 in ((-1, -1, 0, 1), (-1, -1, 1, 0), (1, -1, 1, 0), (1, -1, 0, 1), (1, 1, 0, 1.2), (1, 1, 1.2, 0), (-1, 1, 1.2, 0), (-1, 1, 0, 1.2))]
    V = []
    for i in range(n + 1): y = a + (b - a) * i / n; V += [(x + r.normal(0, .16), y, z + r.normal(0, .16)) for x, z in ring(y)]
    F = [[i * 8 + k, i * 8 + (k + 1) % 8, i * 8 + 8 + (k + 1) % 8, i * 8 + 8 + k] for i in range(n) for k in range(8)]
    m.add(V, F, 'Wood', tint, along=1); m.add(V[:8], [list(range(8))[::-1]], 'Plain', core); m.add(V[-8:], [list(range(8))], 'Plain', core)
    for s, e, y0 in ((-1, ends[0], a), (1, ends[1], b)):
        if not e: continue
        cx, cz = max(3, round(wide / 2.6)), max(1, round(high / 3.0)); lean = r.uniform(-.5, .5)
        for i in range(cx):
            for j in range(cz):
                x0, x1 = -wide / 2 + wide * i / cx, -wide / 2 + wide * (i + 1) / cx; z0, z1 = -high / 2 + high * j / cz, -high / 2 + high * (j + 1) / cz
                l = e * np.clip(r.beta(1.3, 1.6) * (.55 + lean * (j / max(1, cz - 1) - .5) * 1.4 + .45), .06, 1.15); q = r.uniform(.1, .5); dx, dz = r.normal(0, .06 * l), r.normal(0, .06 * l); mx, mz = (x0 + x1) / 2 + dx, (z0 + z1) / 2 + dz; hx, hz = (x1 - x0) / 2 * q, (z1 - z0) / 2 * q * .5
                P = [(x0, y0 - s * .6, z0), (x1, y0 - s * .6, z0), (x1, y0 - s * .6, z1), (x0, y0 - s * .6, z1), (mx - hx, y0 + s * l, mz - hz), (mx + hx, y0 + s * l * .93, mz - hz), (mx + hx, y0 + s * l * .9, mz + hz), (mx - hx, y0 + s * l * .97, mz + hz)]
                k = r.uniform(.75, 1.15); outer = i in (0, cx - 1) and r.random() < .5
                m.add(P, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'Wood' if outer else 'Plain', tuple(min(1, c * k) for c in (tint if outer else core)), along=1)
    if snow: snow_on(m, a + 4, b - 2, wide * .86, high / 2, seed + 50, 3.6 if wide > 9 else 1.6)
    return m


# ---------------------------------------------------------------- the rest
def drip_bag():
    m = Model('Drip_Bag'); film, water = (.62, .70, .68), (.50, .60, .58)
    def half(side, y0, y1, z0, z1, thick, tint):
        def f(u, v):
            y = y0 + (y1 - y0) * u; z = z0 + (z1 - z0) * v; e = (math.sin(math.pi * u) * min(1, 3.2 * math.sin(math.pi * v))) ** .6
            return (side * (.12 + thick * e * (1.25 - .6 * v)), y * (1 - .06 * math.sin(math.pi * v)), z)
        m.sheet(f, 14, 20, 'Plain', tint)
    for s in (-1, 1): half(s, -6.8, 6.8, -25, -4.5, 1.9, film if s > 0 else water)
    for y in (-7.1, 7.1): m.box((-.15, y - .5, -25.5), (.15, y + .5, -2), 'Plain', film, bevel=.1)
    m.box((-.15, -7.5, -4.6), (.15, 7.5, -1.6), 'Plain', film, bevel=.1); m.box((-.15, -7.5, -26.6), (.15, 7.5, -24.9), 'Plain', film, bevel=.1)
    m.tube([(0, -.9, -1.6), (0, -1, .2), (0, 0, 1.1), (0, 1, .2), (0, .9, -1.6)], .22, 'Steel')
    lab = lambda y0, y1, z0, z1, t: m.sheet(lambda u, v: (2.55 - .9 * abs(2 * u - 1) ** 3 - .35 * abs(2 * v - 1) ** 2, y0 + (y1 - y0) * u, z0 + (z1 - z0) * v), 6, 6, 'Plain', t)
    m.at((.06, 0, 0)); lab(-4.2, 4.2, -18.5, -8.5, (.80, .81, .78)); m.at((.16, 0, 0)); lab(-3.6, 3.6, -11.2, -9.6, (.08, .12, .30))
    for i in range(4): lab(-3.6, (1.6, 2.8, .4, 2.0)[i], -12.9 - i * 1.4, -12.5 - i * 1.4, (.10, .11, .13))
    m.at(); m.lathe([[.9, -30.5], [1.0, -30], [1.0, -26.8], [.5, -26.4]], 'Plain', (.70, .76, .74), seg=12); m.tube([(0, 3.2, -26.5), (0, 3.2, -28.4)], .5, 'Plain', (.75, .75, .70)); m.tube([(0, 0, -30.4), (.6, .2, -44), (-.4, -.3, -62), (.2, 0, -84), (0, .5, -116)], .28, 'Plain', (.72, .78, .76), seg=6)

def tray():
    """An enamel tray, 46 x 32, with what is left of eighty people's sandwiches."""
    m = Model('Tray'); T = (.055, .075, .070); hx, hy = 16, 23
    def outline(x, y, n=6, c=4):
        P = []
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for i in range(n + 1): a = math.radians(a0 + 90 * i / n); P.append((sx * (x - c) + c * math.cos(a), sy * (y - c) + c * math.sin(a)))
        return P
    R0 = [outline(hx - 2.2, hy - 2.2), outline(hx - .7, hy - .7), outline(hx, hy), outline(hx + .5, hy + .5), outline(hx + .4, hy + .4), outline(hx - 1, hy - 1)]; Z = (0, .4, 2.2, 2.4, 1.9, -.4); n = len(R0[0])
    V = [(x, y, z) for P, z in zip(R0, Z) for x, y in P]; m.add(V, [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(5) for i in range(n)], 'Enamel', T, smooth=True)
    m.add(V[:n], [list(range(n))], 'Enamel', T); m.add(V[-n:], [list(range(n))[::-1]], 'Enamel', T)
    r = np.random.default_rng(3); crust, crumb = (.34, .17, .07), (.74, .62, .44)
    def half(at, yaw, tilt=(0, 0)):
        """A sandwich cut corner to corner, cut side towards x."""
        m.at(at, (tilt[0], tilt[1], yaw)); s = 10.6; z = 0
        for h, tint, grow, edge in ((1.5, crumb, 0, crust), (.45, (.30, .42, .12), .35, None), (.7, (.52, .20, .17), .1, None), (.3, (.78, .60, .22), .3, None), (1.5, crumb, 0, crust)):
            g = grow; P = [(0 + g * .4, -s * .707 - g, 0), (0 + g * .4, s * .707 + g, 0), (-s * .707 - g, 0, 0)]; Q = [(x, y, z) for x, y, _ in P] + [(x, y, z + h) for x, y, _ in P]
            m.add(Q, [[2, 1, 0], [3, 4, 5], [0, 1, 4, 3]], 'Wool' if edge else 'Plain', tint); m.add(Q, [[1, 2, 5, 4], [2, 0, 3, 5]], 'Wool' if edge else 'Plain', edge or tint); z += h
    for x, y, a in ((3, -12, 6), (4, 1, -4), (2.5, 13.5, 8), (-7, -7, 176), (-6.5, 7, 188)): half((x + r.normal(0, .4), y, .1), a + r.normal(0, 4))
    for x, y, a in ((1.5, -11, 24), (.5, 3, -16)): half((x, y, 4.6), a, (r.normal(0, 2), r.normal(0, 3)))
    half((-2, 13, 5.6), 66, (0, 24)); m.at()

def case():
    """Vivian's steel case, 38 wide, 27 high, 13 deep; its middle is zero, the handle on top."""
    m = Model('Case'); S = (.48, .50, .52); D = (.10, .105, .11)
    m.box((-6.5, -19, -13.5), (-.25, 19, 13.5), 'Steel', S, bevel=1.4, seg=3); m.box((.25, -19, -13.5), (6.5, 19, 13.5), 'Steel', S, bevel=1.4, seg=3); m.box((-.5, -18.4, -12.9), (.5, 18.4, 12.9), 'Plain', (.02, .02, .022), bevel=.2)
    for x in (-6.7, 6.7):
        for y in (-13, -6.5, 0, 6.5, 13): m.box((x - .35, y - .7, -11.5), (x + .35, y + .7, 11.5), 'Steel', S, bevel=.3)
    for y in (-18.6, 18.6):
        for z in (-13.1, 13.1):
            for x in (-6.1, 6.1): m.ball((x, y, z), (1.6, 1.6, 1.6), 'Steel', D, seg=10, rings=6)
    for y in (-11, 11): m.box((-1.5, y - 1.8, 13.2), (2.2, y + 1.8, 14.2), 'Steel', D, bevel=.25); m.box((1.6, y - 1.2, 12), (2.6, y + 1.2, 14.4), 'Steel', S, bevel=.2)
    m.tube([(0, -5.6, 13.4), (0, -5.4, 15.6), (0, -4.4, 16.6), (0, 0, 16.9), (0, 4.4, 16.6), (0, 5.4, 15.6), (0, 5.6, 13.4)], .8, 'Plain', (.02, .02, .022), seg=10)


def build():
    blanket(); drip_bag(); tray(); case()
    beam('Rafter_Long', 392, 16, 22, (22, 34), 11); beam('Rafter_Half', 176, 14, 19, (0, 38), 12); beam('Rafter_Stub', 128, 14, 19, (30, 0), 13)
    beam('Plank_A', 138, 11, 2.6, (24, 14), 14); beam('Plank_B', 96, 10, 2.4, (12, 26), 15)
    for n, at in (('Blanket', (0, -160, 0)), ('Drip_Bag', (20, -80, 90)), ('Tray', (20, -30, 60)), ('Case', (20, 40, 60)), ('Rafter_Half', (-60, 90, 12)), ('Rafter_Stub', (10, 100, 12)), ('Rafter_Long', (-130, 0, 14)), ('Plank_A', (50, 80, 3)), ('Plank_B', (76, 60, 3))): place(n, at)

if __name__ == '__main__' and sys.argv[1:2] == ['look']:
    bpy.ops.wm.read_factory_settings(use_empty=True); build(); print(assemble())
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .13, .18, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
    f = Model('Ground'); f.box((-400, -400, -3), (400, 400, 0), 'Plain', (.10, .10, .10)); o = bpy.data.objects.new('g', f.build()); bpy.context.collection.objects.link(o)
    lamp((160, -200, 230), 90, (1, .75, .5), 20); lamp((60, 260, 260), 60, (.7, .85, 1), 30)
    out = WORK + 'intro_props_%s.jpg'
    shot(out % 'all', (330, -20, 170), (-20, -20, 40), 62, samples=24, exposure=.6)
    shot(out % 'blanket', (190, -90, 120), (30, -160, 48), 40, samples=24, exposure=.6)
    shot(out % 'small', (140, 0, 100), (20, -20, 66), 62, samples=24, exposure=.6)
    shot(out % 'wood', (150, 190, 90), (-20, 90, 10), 50, samples=24, exposure=.6)
